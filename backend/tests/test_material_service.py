from __future__ import annotations

import pytest

from app.models.user import User
from app.schemas.material import (
    MaterialCategoryCreate,
    MaterialCategoryUpdate,
    MaterialCreate,
    MaterialQuery,
    MaterialUpdate,
)
from app.services.material_service import MaterialService


@pytest.mark.asyncio
async def test_material_crud_flow(db_session):
    user = User(username="material_tester", hashed_password="hashed", is_admin=True)
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    class DummyUser:
        def __init__(self, db_user):
            self.id = db_user.id
            self.is_admin = db_user.is_admin

    schema_user = DummyUser(user)

    service = MaterialService(db_session)

    category = await service.create_category(
        MaterialCategoryCreate(name="武器篇", slug="weapons", description="名劍與神器")
    )
    assert category.id is not None

    material = await service.create_material(
        MaterialCreate(
            title="轩辕剑",
            summary="上古神器",
            content="黃金色的千年古劍…",
            category_id=category.id,
            tags=["武器", "神話"],
        ),
        schema_user,
    )
    assert material.category_id == category.id

    fetched = await service.get_material(material.id, schema_user)
    assert fetched.title == "轩辕剑"

    updated = await service.update_material(
        material.id,
        MaterialUpdate(summary="最強神器"),
        schema_user,
    )
    assert updated.summary == "最強神器"

    published = await service.publish_material(material.id, is_public=True, user=schema_user)
    assert published.status == "published"
    assert published.is_public is True

    listing = await service.list_materials(MaterialQuery(limit=10))
    assert listing

    await service.delete_material(material.id, schema_user)
    archived = await service.get_material(material.id, schema_user)
    assert archived.status == "archived"


@pytest.mark.asyncio
async def test_category_slug_auto_generation(db_session):
    service = MaterialService(db_session)

    first = await service.create_category(MaterialCategoryCreate(name="靈感鉤子"))
    assert first.slug.startswith("靈感鉤子".lower())

    second = await service.create_category(MaterialCategoryCreate(name="靈感鉤子"))
    assert second.slug != first.slug
    assert second.slug.startswith(first.slug.split("-")[0])

    updated = await service.update_category(
        second.id,
        MaterialCategoryUpdate(slug=""),
    )
    assert updated.slug
