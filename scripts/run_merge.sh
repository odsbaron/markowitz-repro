#!/bin/bash
set -eu
export PYTHONDONTWRITEBYTECODE=1
uv run --frozen python src/merge.py > logs/merge 2>&1
bash main.sh 8
