import importlib.util
import json
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_agent_metrics_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_agent_metrics_v1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_agent_metrics(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    dashboards = factory_root / "dashboards"
    inbox_dir = factory_root / "artifacts" / "agent_inbox_v1" / "entries"
    approvals_dir = dashboards / "approvals"
    dashboards.mkdir(parents=True)
    inbox_dir.mkdir(parents=True)
    approvals_dir.mkdir(parents=True)

    (inbox_dir / "entry.json").write_text("{}", encoding="utf-8")
    lint_payload = {"schema_version": "agent_output_lint_v1", "matches": []}
    (dashboards / "agent_output_lint_v1.json").write_text(
        json.dumps(lint_payload), encoding="utf-8"
    )
    approval_payload = {"status": "APPROVED"}
    (approvals_dir / "approval.json").write_text(
        json.dumps(approval_payload), encoding="utf-8"
    )
    apply_payload = {"status": "READY"}
    (dashboards / "apply_window_plan_v2.json").write_text(
        json.dumps(apply_payload), encoding="utf-8"
    )

    rc = module.main(["--factory-root", str(factory_root)])
    assert rc == 0

    metrics_path = dashboards / "agent_metrics_v1.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))
    assert metrics["descriptors_total"] == 1
    assert metrics["apply_ready_count"] == 1
