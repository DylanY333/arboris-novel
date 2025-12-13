import asyncio
from pathlib import Path
from typing import Dict, Optional

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from ..data.prompt_blueprints import PROMPT_BLUEPRINTS, PROMPT_BLUEPRINT_INDEX
from ..models import Prompt
from ..repositories.prompt_repository import PromptRepository
from ..repositories.prompt_version_repository import PromptVersionRepository
from ..schemas.prompt import (
    PromptCreate,
    PromptDefaultStatus,
    PromptRead,
    PromptUpdate,
    PromptVersionRead,
)

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts"

_CACHE: Dict[str, PromptRead] = {}
_LOCK = asyncio.Lock()
_LOADED = False


class PromptService:
    """提示词服务，提供缓存加速与 CRUD 能力。"""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = PromptRepository(session)
        self.version_repo = PromptVersionRepository(session)

    async def preload(self) -> None:
        await self._ensure_default_prompts()
        global _CACHE, _LOADED
        prompts = await self.repo.list_all()
        async with _LOCK:
            _CACHE = {item.name: self._with_metadata(PromptRead.model_validate(item)) for item in prompts}
            _LOADED = True

    async def get_prompt(self, name: str) -> Optional[str]:
        await self._ensure_default_prompts()
        global _LOADED
        async with _LOCK:
            if not _LOADED:
                prompts = await self.repo.list_all()
                _CACHE.update({item.name: self._with_metadata(PromptRead.model_validate(item)) for item in prompts})
                _LOADED = True
            cached = _CACHE.get(name)
        if cached:
            return cached.content

        prompt = await self.repo.get_by_name(name)
        if not prompt:
            return None

        prompt_read = self._with_metadata(PromptRead.model_validate(prompt))
        async with _LOCK:
            _CACHE[name] = prompt_read
        return prompt_read.content

    async def list_prompts(self) -> list[PromptRead]:
        await self._ensure_default_prompts()
        prompts = await self.repo.list_all()
        return [self._with_metadata(PromptRead.model_validate(item)) for item in prompts]

    async def audit_prompts(self) -> dict:
        """檢查缺少的預設提示詞與與預設不同步的提示詞。"""
        await self._ensure_default_prompts()
        prompts = await self.repo.list_all()
        prompt_reads = [self._with_metadata(PromptRead.model_validate(item)) for item in prompts]
        existing_names = {p.name for p in prompt_reads}
        missing = [entry["name"] for entry in PROMPT_BLUEPRINTS if entry["name"] not in existing_names]
        out_of_sync = [
            {"id": p.id, "name": p.name, "title": p.title}
            for p in prompt_reads
            if p.default_status and not p.default_status.in_sync
        ]
        return {
            "missing": missing,
            "out_of_sync": out_of_sync,
            "total": len(prompt_reads),
        }

    async def get_prompt_by_id(self, prompt_id: int) -> Optional[PromptRead]:
        instance = await self.repo.get(id=prompt_id)
        if not instance:
            return None
        return self._with_metadata(PromptRead.model_validate(instance))

    async def create_prompt(self, payload: PromptCreate, *, created_by: Optional[str] = None) -> PromptRead:
        data = payload.model_dump()
        tags = data.get("tags")
        if tags is not None:
            data["tags"] = ",".join(tags)
        prompt = Prompt(**data)
        await self.repo.add(prompt)
        await self.session.commit()
        await self.session.refresh(prompt)
        prompt_read = self._with_metadata(PromptRead.model_validate(prompt))
        async with _LOCK:
            _CACHE[prompt_read.name] = prompt_read
            global _LOADED
            _LOADED = True
        await self._record_version(prompt_read, created_by=created_by)
        return prompt_read

    async def update_prompt(self, prompt_id: int, payload: PromptUpdate, *, updated_by: Optional[str] = None) -> Optional[PromptRead]:
        instance = await self.repo.get(id=prompt_id)
        if not instance:
            return None
        update_data = payload.model_dump(exclude_unset=True)
        if "tags" in update_data and update_data["tags"] is not None:
            update_data["tags"] = ",".join(update_data["tags"])
        await self.repo.update_fields(instance, **update_data)
        await self.session.commit()
        await self.session.refresh(instance)
        prompt_read = self._with_metadata(PromptRead.model_validate(instance))
        async with _LOCK:
            _CACHE[prompt_read.name] = prompt_read
        await self._record_version(prompt_read, created_by=updated_by)
        return prompt_read

    async def delete_prompt(self, prompt_id: int) -> bool:
        instance = await self.repo.get(id=prompt_id)
        if not instance:
            return False
        await self.repo.delete(instance)
        await self.session.commit()
        async with _LOCK:
            _CACHE.pop(instance.name, None)
        return True

    async def list_versions(self, prompt_id: int) -> list[PromptVersionRead]:
        versions = await self.version_repo.list_versions(prompt_id)
        return [PromptVersionRead.model_validate(item) for item in versions]

    async def restore_version(self, prompt_id: int, version: int, *, operator: Optional[str] = None) -> Optional[PromptRead]:
        version_row = await self.version_repo.get_version(prompt_id, version)
        if not version_row:
            return None
        prompt = await self.repo.get(id=prompt_id)
        if not prompt:
            return None

        tags_value = version_row.tags or None
        await self.repo.update_fields(
            prompt,
            title=version_row.title,
            content=version_row.content,
            tags=tags_value,
        )
        await self.session.commit()
        await self.session.refresh(prompt)

        prompt_read = self._with_metadata(PromptRead.model_validate(prompt))
        async with _LOCK:
            _CACHE[prompt_read.name] = prompt_read
        await self._record_version(prompt_read, created_by=operator)
        return prompt_read

    async def _record_version(self, prompt: PromptRead, *, created_by: Optional[str]) -> None:
        version = await self.version_repo.get_next_version(prompt.id)
        tags_value = ",".join(prompt.tags) if prompt.tags else None
        version_model = self.version_repo.model(
            prompt_id=prompt.id,
            version=version,
            title=prompt.title,
            content=prompt.content,
            tags=tags_value,
            created_by=created_by,
        )
        await self.version_repo.add(version_model)
        await self.session.commit()

    async def _ensure_default_prompts(self) -> None:
        for entry in PROMPT_BLUEPRINTS:
            exists = await self.repo.get_by_name(entry["name"])
            if exists:
                continue
            file_path = PROMPTS_DIR / entry["filename"]
            if not file_path.exists():
                continue
            content = file_path.read_text(encoding="utf-8")
            prompt = Prompt(
                name=entry["name"],
                title=entry.get("title"),
                content=content,
                tags=",".join(entry.get("tags", [])) if entry.get("tags") else None,
            )
            await self.repo.add(prompt)
            await self.session.commit()

    def _with_metadata(self, prompt: PromptRead) -> PromptRead:
        blueprint = PROMPT_BLUEPRINT_INDEX.get(prompt.name)
        if not blueprint:
            return prompt
        source_path = str((PROMPTS_DIR / blueprint["filename"]).resolve())
        default_status = self._build_default_status(prompt, blueprint)
        return prompt.model_copy(
            update={
                "stage": blueprint.get("stage"),
                "description": blueprint.get("description"),
                "title": prompt.title or blueprint.get("title"),
                "source_path": source_path,
                "default_status": default_status,
            }
        )
        
    def _build_default_status(self, prompt: PromptRead, blueprint: Optional[dict]) -> Optional[PromptDefaultStatus]:
        if not blueprint:
            return None
        try:
            baseline = self._read_blueprint(blueprint)
        except HTTPException:
            return PromptDefaultStatus(has_default=False)
        current_content = prompt.content or ""
        baseline = baseline or ""
        return PromptDefaultStatus(
            has_default=True,
            in_sync=current_content == baseline,
            char_delta=len(current_content) - len(baseline),
            line_delta=current_content.count("\n") - baseline.count("\n"),
            baseline_chars=len(baseline),
            current_chars=len(current_content),
        )

    async def get_default_content(self, prompt_id: int) -> dict:
        prompt = await self.repo.get(id=prompt_id)
        if not prompt:
            raise HTTPException(status_code=404, detail="提示詞不存在")
        entry = self._blueprint_entry(prompt.name)
        if not entry:
            raise HTTPException(status_code=404, detail="此提示詞沒有預設檔案")
        content = self._read_blueprint(entry)
        source_path = str((PROMPTS_DIR / entry["filename"]).resolve())
        return {
            "name": prompt.name,
            "title": entry.get("title") or prompt.title,
            "content": content,
            "source_path": source_path,
        }

    async def reset_to_default(self, prompt_id: int, *, operator: Optional[str]) -> PromptRead:
        prompt = await self.repo.get(id=prompt_id)
        if not prompt:
            raise HTTPException(status_code=404, detail="提示詞不存在")
        entry = self._blueprint_entry(prompt.name)
        if not entry:
            raise HTTPException(status_code=404, detail="此提示詞沒有預設檔案")
        content = self._read_blueprint(entry)
        await self.repo.update_fields(
            prompt,
            title=entry.get("title") or prompt.title,
            content=content,
        )
        await self.session.commit()
        await self.session.refresh(prompt)
        prompt_read = self._with_metadata(PromptRead.model_validate(prompt))
        async with _LOCK:
            _CACHE[prompt_read.name] = prompt_read
        await self._record_version(prompt_read, created_by=operator)
        return prompt_read

    def _blueprint_entry(self, prompt_name: Optional[str]) -> Optional[dict]:
        if not prompt_name:
            return None
        return PROMPT_BLUEPRINT_INDEX.get(prompt_name)

    def _read_blueprint(self, entry: dict) -> str:
        file_path = PROMPTS_DIR / entry["filename"]
        if not file_path.exists():
            raise HTTPException(
                status_code=404,
                detail=f"找不到預設檔案：{entry['filename']}",
            )
        return file_path.read_text(encoding="utf-8")
