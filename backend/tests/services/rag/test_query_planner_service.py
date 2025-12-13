from __future__ import annotations

from app.schemas.rag_author import AuthorSceneRequest
from app.services.rag.orchestrator_v3_service import _legacy_build_query_plan
from app.services.rag.query_planner_service import QueryPlannerService


def test_query_planner_equivalent_normal_case():
    request = AuthorSceneRequest(
        project_id="proj-1",
        scene_type="confrontation",
        stakes_level=5,
        outline_node_brief="heroes clash on the bridge",
        focus_characters=["hero", "villain"],
        world_tags=["bridge", "night"],
        per_query_top_k=10,
    )

    planner_output = QueryPlannerService().plan(request)
    legacy_output = _legacy_build_query_plan(request)

    assert planner_output == legacy_output
    assert all("planner_version" not in step for step in planner_output)


def test_query_planner_equivalent_missing_optionals():
    request = AuthorSceneRequest(
        project_id="proj-2",
        scene_type="reflection",
        outline_node_brief="quiet reflection after battle",
        focus_characters=[],
        world_tags=[],
        per_query_top_k=5,
    )

    planner_output = QueryPlannerService().plan(request)
    legacy_output = _legacy_build_query_plan(request)

    assert planner_output == legacy_output
    assert len(planner_output) == 1
    assert planner_output[0]["label"] == "scene_pulse"


def test_query_planner_equivalent_world_only():
    request = AuthorSceneRequest(
        project_id="proj-3",
        scene_type="exploration",
        outline_node_brief="",
        focus_characters=[],
        world_tags=["forest", "misty path"],
        per_query_top_k=6,
    )

    planner_output = QueryPlannerService().plan(request)
    legacy_output = _legacy_build_query_plan(request)

    assert planner_output == legacy_output
    assert [step["label"] for step in planner_output] == ["scene_pulse", "world_flavor"]
