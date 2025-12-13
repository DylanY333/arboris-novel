import pytest

from app.services.creative_service import CreativeService


@pytest.mark.asyncio
async def test_creative_service_has_meter_metadata_placeholder():
    service = CreativeService(session=None)
    assert service.meter_metadata["stage"] == "creative.graph"
    assert service.meter_metadata["flow"] == "inspiration"
