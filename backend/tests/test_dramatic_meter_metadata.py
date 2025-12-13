import pytest

from app.services.plot_structure_service import PlotStructureService
from app.services.relationship_extraction_service import RelationshipExtractionService


class _StubLLM:
    def __init__(self, payload):
        self.payload = payload
        self.captured = {}

    async def get_llm_response(self, *, meter_metadata=None, flow=None, **kwargs):
        self.captured["meter_metadata"] = meter_metadata
        self.captured["flow"] = flow
        import json

        return json.dumps(self.payload, ensure_ascii=False)


@pytest.mark.asyncio
async def test_relationship_extraction_meter_metadata():
    stub = _StubLLM({"relations": [{"source_name": "甲", "target_name": "乙", "relation_type": "emotion", "intensity": 1}]})
    service = RelationshipExtractionService(session=None)
    service.llm_service = stub  # inject stub

    relations = await service._try_llm_extract(project_id="p1", chapter_id=1, chapter_text="甲喜歡乙。", hints=None)

    assert stub.captured["meter_metadata"]["stage"] == "dramatic.relation_extract"
    assert stub.captured["flow"] == "relation_extract"
    assert len(relations) == 1


@pytest.mark.asyncio
async def test_plot_structure_meter_metadata():
    stub = _StubLLM(
        {
            "nodes": [
                {"title": "事件", "summary": "A->B", "node_type": "event", "sequence_label": "S1", "storyline": "A", "time_marker": "T1"}
            ],
            "edges": [{"src_index": 1, "dst_index": 1, "rel": "causes", "weight": 1.0}],
            "storylines": [{"storyline": "A", "summary": "主線"}],
        }
    )
    service = PlotStructureService(session=None)
    service.llm_service = stub

    nodes, edges, storylines = await service._try_llm_extract(
        project_id="p1", chapter_id=1, chapter_text="事件描述。", hints=None
    )

    assert stub.captured["meter_metadata"]["stage"] == "dramatic.plot_extract"
    assert stub.captured["flow"] == "plot_extract"
    assert len(nodes) == 1
    assert len(edges) == 1
    assert len(storylines) == 1
