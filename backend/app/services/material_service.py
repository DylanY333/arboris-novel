from __future__ import annotations

import re
import unicodedata
from pathlib import Path
from typing import List, Optional, Protocol
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..data.material_defaults import DEFAULT_MATERIAL_CATEGORIES
from ..models import Material, MaterialCategory
from ..repositories.material_repository import MaterialRepository
from ..schemas.material import (
    MaterialCategoryCreate,
    MaterialCategoryUpdate,
    MaterialCreate,
    MaterialQuery,
    MaterialUpdate,
)

class _UserAccessor(Protocol):
    id: int
    is_admin: bool


class MaterialService:
    """素材庫核心業務邏輯。"""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = MaterialRepository(session)

    # ---- Categories --------------------------------------------------
    async def list_categories(self) -> List[MaterialCategory]:
        await self._ensure_default_categories()
        return await self.repo.list_categories()

    async def create_category(self, payload: MaterialCategoryCreate) -> MaterialCategory:
        data = payload.model_dump()
        base_slug = data.get("slug") or data["name"]
        data["slug"] = await self._generate_unique_slug(base_slug)
        data["name"] = data["name"].strip()
        category = await self.repo.create_category(**data)
        await self.session.commit()
        await self.session.refresh(category)
        return category

    async def update_category(self, category_id: int, payload: MaterialCategoryUpdate) -> MaterialCategory:
        category = await self.repo.get_category(category_id)
        if not category:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="素材分類不存在")
        update_data = payload.model_dump(exclude_unset=True)
        if "name" in update_data and isinstance(update_data["name"], str):
            update_data["name"] = update_data["name"].strip()
        if "slug" in update_data:
            desired_slug = update_data.get("slug") or category.name
            new_slug = await self._generate_unique_slug(desired_slug, exclude_id=category.id)
            if new_slug == category.slug:
                update_data.pop("slug", None)
            else:
                update_data["slug"] = new_slug
        await self.repo.update_category(category, **update_data)
        await self.session.commit()
        await self.session.refresh(category)
        return category

    # ---- Materials ---------------------------------------------------
    async def list_materials(self, query: MaterialQuery) -> List[Material]:
        return await self.repo.list_materials(
            limit=query.limit,
            offset=query.offset,
            search=query.search,
            category_ids=query.category_ids,
            status=query.status,
        )

    async def create_material(self, payload: MaterialCreate, user: _UserAccessor) -> Material:
        data = payload.model_dump()
        data["user_id"] = user.id
        material = await self.repo.create_material(**data)
        await self.session.commit()
        await self.session.refresh(material)
        return material

    async def upload_material_with_attachment(
        self,
        payload: MaterialCreate,
        file: UploadFile,
        user: _UserAccessor,
    ) -> Material:
        data = payload.model_dump()
        data["user_id"] = user.id
        material = await self.repo.create_material(**data)
        # 儲存檔案
        project_root = Path(__file__).resolve().parents[2]
        storage_root = project_root / "storage" / "materials"
        storage_root.mkdir(parents=True, exist_ok=True)
        safe_name = file.filename or f"upload-{uuid4().hex}"
        target_path = storage_root / f"{uuid4().hex}_{safe_name}"
        content = await file.read()
        target_path.write_bytes(content)
        await self.repo.add_attachment(
            material,
            filename=safe_name,
            file_type=file.content_type,
            storage_path=str(target_path),
            file_size=len(content),
            checksum=None,
        )
        await self.session.commit()
        await self.session.refresh(material)
        return material

    async def get_material(self, material_id: int, user: _UserAccessor) -> Material:
        material = await self.repo.get_material(material_id)
        if not material:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="素材不存在")
        self._ensure_access(material, user)
        return material

    async def update_material(self, material_id: int, payload: MaterialUpdate, user: _UserAccessor) -> Material:
        material = await self.get_material(material_id, user)
        await self.repo.update_material(material, **payload.model_dump(exclude_unset=True))
        await self.session.commit()
        await self.session.refresh(material)
        return material

    async def delete_material(self, material_id: int, user: _UserAccessor) -> None:
        material = await self.get_material(material_id, user)
        await self.repo.delete_material(material)
        await self.session.commit()

    async def publish_material(self, material_id: int, *, is_public: bool, user: _UserAccessor) -> Material:
        material = await self.get_material(material_id, user)
        await self.repo.update_material(material, status="published", is_public=is_public)
        await self.session.commit()
        await self.session.refresh(material)
        return material

    # ---- Helpers -----------------------------------------------------
    def _ensure_access(self, material: Material, user: _UserAccessor) -> None:
        if user.is_admin:
            return
        if material.user_id and material.user_id != user.id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="無權操作該素材")

    async def _ensure_default_categories(self) -> None:
        existing = await self.repo.list_categories()
        if DEFAULT_MATERIAL_CATEGORIES and not existing:
            # 快速路徑：整批建立
            await self._sync_default_categories()
            return

        slug_map = {category.slug: category for category in existing}
        changed = False

        async def ensure_category(entry: dict, parent_id: int | None = None) -> None:
            nonlocal changed
            slug = entry["slug"]
            current = slug_map.get(slug)
            if current is None:
                current = await self.repo.create_category(
                    name=entry["name"],
                    slug=slug,
                    description=entry.get("description"),
                    parent_id=parent_id,
                    sort_order=entry.get("sort_order", 0),
                )
                slug_map[slug] = current
                changed = True
            else:
                updates: dict[str, object] = {}
                if current.name != entry["name"]:
                    updates["name"] = entry["name"]
                desired_desc = entry.get("description")
                if current.description != desired_desc:
                    updates["description"] = desired_desc
                desired_parent = parent_id
                if current.parent_id != desired_parent:
                    updates["parent_id"] = desired_parent
                desired_sort = entry.get("sort_order", current.sort_order)
                if current.sort_order != desired_sort:
                    updates["sort_order"] = desired_sort
                if updates:
                    await self.repo.update_category(current, **updates)
                    changed = True
            for child in entry.get("children", []):
                await ensure_category(child, current.id)

        for entry in DEFAULT_MATERIAL_CATEGORIES:
            await ensure_category(entry, parent_id=None)

        if changed:
            await self.session.commit()

    async def _sync_default_categories(self) -> None:
        slug_map: dict[str, MaterialCategory] = {}
        async def create_all(entries: list[dict], parent_id: int | None = None) -> None:
            for entry in entries:
                category = await self.repo.create_category(
                    name=entry["name"],
                    slug=entry["slug"],
                    description=entry.get("description"),
                    parent_id=parent_id,
                    sort_order=entry.get("sort_order", 0),
                )
                slug_map[entry["slug"]] = category
                for child in entry.get("children", []):
                    await create_all([child], parent_id=category.id)

        await create_all(DEFAULT_MATERIAL_CATEGORIES)
        await self.session.commit()

    async def _generate_unique_slug(self, raw: str, *, exclude_id: Optional[int] = None) -> str:
        base = self._slugify(raw)
        slug = base
        suffix = 1
        while True:
            existing = await self.repo.get_category_by_slug(slug)
            if not existing or (exclude_id and existing.id == exclude_id):
                return slug
            slug = f"{base}-{suffix}"
            suffix += 1

    def _slugify(self, value: str) -> str:
        normalized = unicodedata.normalize("NFKC", value or "").strip().lower()
        normalized = re.sub(r"[^\w-]+", "-", normalized)
        normalized = re.sub(r"-+", "-", normalized).strip("-")
        if not normalized:
            normalized = f"category-{uuid4().hex[:6]}"
        return normalized
