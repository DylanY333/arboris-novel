#!/usr/bin/env bash
set -euo pipefail

python3 -m pytest -q -o addopts= tools/mswea/tests/test_workspace_manager_v1.py
