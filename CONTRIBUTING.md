# Contributing

## Backend tests & coverage
- Install backend dependencies from the repo root: `pip install -r backend/requirements.txt && pip install -r backend/requirements-dev.txt`.
- Unified backend command (local/CI): `PYTHONPATH=backend/app pytest backend/tests` from the repository root. `pytest.ini` enforces backend-only coverage (`--cov=backend/app --cov-report=term-missing --cov-fail-under=85`).
- CI workflows (`backend-tests`, `backend-full-tests`, `dbqa`) reuse the same working directory and `PYTHONPATH` conventions; DB matrix preflight can still run `pytest --no-cov backend/tests/test_db_health_matrix.py -q`.
- Frontend coverage is not yet gated; future Spec updates will extend the scope when ready.

## Universe Pack guardrails
- Universe pack ingestion must flow through the Loader/Normalizer. Run `python tools/universe_pack_bypass_guard.py` to detect raw pack reads outside the allowed modules; `.github/workflows/universe-pack-guard.yml` enforces this in CI.
