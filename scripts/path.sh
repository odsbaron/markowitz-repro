#!/bin/bash
set -euo pipefail
uv run --frozen python src/path_exact.py list | xargs -P 4 -n 1 sh -c 'uv run --frozen python src/path_exact.py "$1" > "logs/candidate$1" 2>&1' _
uv run --frozen python src/path_exact.py
