#!/usr/bin/env bash
set -euo pipefail
source scripts/guards/_lib/mswea_guard_preamble_v1.sh

python3 -m pytest -q -o addopts= tools/mswea/tests/test_novel_system_adapter_v1.py
