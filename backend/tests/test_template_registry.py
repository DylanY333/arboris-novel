from __future__ import annotations

from app.services.rag.template_registry import ACTIVE, DEPRECATED, TemplateRegistry


def test_register_and_get_template():
    registry = TemplateRegistry()
    template = {"template_id": "tpl-1", "body": "alpha"}

    record = registry.register(template, "tpl-1", "v1", state=ACTIVE)
    fetched = registry.get("tpl-1", "v1")

    assert record["version"] == "v1"
    assert fetched["template"]["body"] == "alpha"
    assert fetched["state"] == ACTIVE


def test_version_listing_numeric_ordering():
    registry = TemplateRegistry()
    template = {"template_id": "tpl-order"}

    for version_number in range(1, 11):
        registry.register(template, "tpl-order", f"v{version_number}", state=ACTIVE)

    versions_latest_first = registry.list_versions("tpl-order")
    versions_oldest_first = registry.list_versions("tpl-order", order="oldest_first")

    assert versions_latest_first[0]["version"] == "v10"
    assert versions_latest_first[-1]["version"] == "v1"
    assert versions_oldest_first[0]["version"] == "v1"
    assert versions_oldest_first[-1]["version"] == "v10"


def test_active_selection_and_deprecate_updates_state():
    registry = TemplateRegistry()
    template = {"template_id": "tpl-active"}

    registry.register(template, "tpl-active", "v1", state=ACTIVE)
    registry.register(template, "tpl-active", "v2", state=ACTIVE)

    assert registry.get("tpl-active", "v1")["state"] == DEPRECATED
    assert registry.get_active("tpl-active")["version"] == "v2"

    deprecated_record = registry.deprecate("tpl-active", "v2", reason="pattern drift")

    assert deprecated_record["state"] == DEPRECATED
    assert deprecated_record["metadata"]["deprecate_reason"] == "pattern drift"
    assert registry.get_active("tpl-active") is None


def test_regeneration_creates_new_version_and_lineage():
    registry = TemplateRegistry()
    template_v1 = {"template_id": "tpl-reg", "body": "first"}

    registry.register(template_v1, "tpl-reg", "v1", state=ACTIVE)

    timestamp = "2024-01-02T03:04:05Z"
    new_template = {"template_id": "tpl-reg", "body": "second"}
    new_version, new_record = registry.regenerate(
        "tpl-reg",
        from_version="v1",
        template_obj=new_template,
        triggered_by="system",
        drift_reason="pattern_drift",
        timestamp=timestamp,
    )

    assert new_version == "v2"
    assert registry.get("tpl-reg", "v1")["state"] == DEPRECATED
    assert new_record["state"] == ACTIVE
    assert new_record["metadata"]["supersedes"] == "tpl-reg:v1"
    assert new_record["metadata"]["drift_reason"] == "pattern_drift"
    assert new_record["metadata"]["triggered_by"] == "system"
    assert new_record["metadata"]["timestamp"] == timestamp
    assert registry.get_active("tpl-reg")["version"] == "v2"


def test_regeneration_is_deterministic_with_same_inputs():
    timestamp = "2024-03-04T05:06:07Z"
    templates = [
        {"template_id": "tpl-det", "body": "base"},
        {"template_id": "tpl-det", "body": "regenerated"},
    ]

    registry_a = TemplateRegistry()
    registry_b = TemplateRegistry()

    for registry in (registry_a, registry_b):
        registry.register(templates[0], "tpl-det", "v1", state=ACTIVE)
        registry.regenerate(
            "tpl-det",
            from_version="v1",
            template_obj=templates[1],
            triggered_by="human",
            drift_reason="manual",
            timestamp=timestamp,
        )

    active_a = registry_a.get_active("tpl-det")
    active_b = registry_b.get_active("tpl-det")

    assert active_a["version"] == "v2"
    assert active_b["version"] == "v2"
    assert active_a["metadata"] == active_b["metadata"]
