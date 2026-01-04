#!/usr/bin/env bash
set -euo pipefail

python3 -m pytest -q -o addopts= tools/mswea/tests/test_mswea_novel_system_e2e_v1.py
