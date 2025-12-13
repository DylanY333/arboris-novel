from __future__ import annotations

from typing import Iterable, Optional

from sqlalchemy import Select, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import Material, MaterialAttachment, MaterialCategory


class MaterialRepository:
    """素材資料的集中數據訪問層。"""

    def __init__(self, session: AsyncSession):
        self.session = session

    # ---- Categories -----------------------------------------------------
    async def list_categories(self) -> list[MaterialCategory]:
        stmt = select(MaterialCategory).order_by(MaterialCategory.sort_order, MaterialCategory.id)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_category(self, category_id: int) -> Optional[MaterialCategory]:
        return await self.session.get(MaterialCategory, category_id)

    async def get_category_by_slug(self, slug: str) -> Optional[MaterialCategory]:
        stmt = select(MaterialCategory).where(MaterialCategory.slug == slug)
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def create_category(self, **data) -> MaterialCategory:
        category = MaterialCategory(**data)
        self.session.add(category)
        await self.session.flush()
        return category

    async def update_category(self, category: MaterialCategory, **data) -> MaterialCategory:
        for key, value in data.items():
            if hasattr(category, key):
                setattr(category, key, value)
        await self.session.flush()
        return category

    # ---- Materials ------------------------------------------------------
    async def list_materials(
        self,
        *,
        limit: int = 20,
        offset: int = 0,
        search: Optional[str] = None,
        category_ids: Optional[Iterable[int]] = None,
        status: Optional[str] = None,
    ) -> list[Material]:
        stmt: Select[tuple[Material]] = select(Material).order_by(Material.created_at.desc())
        if search:
            pattern = f"%{search.strip()}%"
            stmt = stmt.where(or_(Material.title.ilike(pattern), Material.summary.ilike(pattern)))
        if category_ids:
            stmt = stmt.where(Material.category_id.in_(list(category_ids)))
        if status:
            stmt = stmt.where(Material.status == status)
        stmt = stmt.offset(max(offset, 0)).limit(max(limit, 1))
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_material(self, material_id: int) -> Optional[Material]:
        return await self.session.get(Material, material_id)

    async def create_material(self, **data) -> Material:
        material = Material(**data)
        self.session.add(material)
        await self.session.flush()
        return material

    async def update_material(self, material: Material, **data) -> Material:
        for key, value in data.items():
            if hasattr(material, key):
                setattr(material, key, value)
        await self.session.flush()
        return material

    async def delete_material(self, material: Material) -> None:
        material.status = "archived"
        await self.session.flush()

    async def add_attachment(self, material: Material, **data) -> MaterialAttachment:
        attachment = MaterialAttachment(material=material, **data)
        self.session.add(attachment)
        await self.session.flush()
        return attachment
