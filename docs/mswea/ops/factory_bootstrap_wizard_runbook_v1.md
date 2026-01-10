# Factory Bootstrap Wizard v1 Runbook

Purpose:
- Onboard a project into a factory in one flow.

What the wizard does:
- Registers the project (including stations).
- Runs healthcheck v1, dashboard v2, decision inbox v1, decision router v1.
- Prints dashboard and inbox pointers.

Non-interactive example:
```bash
python3 scripts/tools/mswea_factory_bootstrap_wizard_v1.py \
  --factory-root "/absolute/factory" \
  --project-id "demo" \
  --repo-root "/absolute/repo" \
  --artifacts-root "/absolute/artifacts/demo" \
  --remote "bshare" \
  --default-branch "main" \
  --station-root "/absolute/station"
```

Multiple stations example:
```bash
python3 scripts/tools/mswea_factory_bootstrap_wizard_v1.py \
  --factory-root "/absolute/factory" \
  --project-id "demo" \
  --repo-root "/absolute/repo" \
  --artifacts-root "/absolute/artifacts/demo" \
  --remote "bshare" \
  --default-branch "main" \
  --station-root "/absolute/station-a" \
  --station-root "/absolute/station-b" \
  --station-id "station-a" \
  --station-id "station-b"
```

If factory root is missing:
- Run the printed next-step init command or pass --init.
