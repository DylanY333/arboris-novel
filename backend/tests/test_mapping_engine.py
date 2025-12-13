import pytest

from app.services.mapping_engine import MappingEngine
from app.schemas.dramatic import RelationEdgeCreate, PlotNodeCreate, PlotEdgeCreate, StorylineMapCreate


class _StubRecord:
    def __init__(self, project_id, extraction_result):
        self.project_id = project_id
        self.extraction_result = extraction_result


class _StubRepo:
    def __init__(self, record):
        self.record = record

    async def get_novel_import(self, import_id: int):
        return self.record


class _StubRelationService:
    def __init__(self):
        self.saved = []

    async def save_relations(self, payloads):
        self.saved = payloads
        return payloads


class _StubPlotService:
    def __init__(self):
        self.saved_nodes = []
        self.saved_edges = []
        self.saved_storylines = []

    async def save_nodes_edges(self, nodes, edges, storylines):
        self.saved_nodes = nodes
        self.saved_edges = edges
        self.saved_storylines = storylines
        return nodes, edges, storylines


@pytest.mark.asyncio
async def test_mapping_engine_maps_relations_and_plot_points():
    extraction_result = {
        "relationships": [
            {"source_name": "甲", "target_name": "乙", "relation_type": "emotion", "intensity": 3, "summary": "喜愛"},
        ],
        "plot_points": [
            {"title": "事件A", "summary": "A->B", "sequence_label": "S1", "storyline": "A"},
            {"title": "事件B", "summary": "B->C", "sequence_label": "S2", "storyline": "A"},
        ],
    }
    record = _StubRecord("p1", extraction_result)
    relation_service = _StubRelationService()
    plot_service = _StubPlotService()
    engine = MappingEngine(
        session=None,
        repo=_StubRepo(record),
        relation_service=relation_service,
        plot_service=plot_service,
    )

    result = await engine.map_import_to_graphs(import_id=1, project_id=None)

    assert result["project_id"] == "p1"
    assert result["relations_written"] == 1
    assert isinstance(relation_service.saved[0], RelationEdgeCreate)
    assert result["plot_nodes_written"] == 2
    assert isinstance(plot_service.saved_nodes[0], PlotNodeCreate)
    assert isinstance(plot_service.saved_edges[0], PlotEdgeCreate)
    assert isinstance(plot_service.saved_storylines[0], StorylineMapCreate)
