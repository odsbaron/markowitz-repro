#!/bin/bash
set -eu
export PYTHONDONTWRITEBYTECODE=1
printf "%s\n" "$@" | xargs -P 7 -n 1 sh -c 'uv run --frozen python -u src/main_run.py "$1" > "logs/main$1.log" 2>&1' _
