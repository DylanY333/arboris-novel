#!/usr/bin/env bash
set -euo pipefail
cd /Users/dylanyeh/Dev/Projects/arboris-novel-v1.1.0-enhanced
backend/.venv/bin/python -m pytest --collect-only -q -o addopts="" backend/tests >/dev/null
backend/.venv/bin/python -m pytest -q -o addopts="" backend/tests/test_db_health_matrix.py
export PATH=/Users/dylanyeh/.nvm/versions/node/v22.16.0/bin:$PATH
cd frontend
npm run -s test:unit
npm run -s type-check
