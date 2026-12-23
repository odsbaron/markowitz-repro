#!/bin/bash
set -eu
export PYTHONDONTWRITEBYTECODE=1
printf '%s\n' '100 10' '500 20' '500 50' '2000 50' '2000 100' '10000 50' '10000 100' | xargs -P 3 -n 2 sh -c 'uv run --frozen python -u src/scale.py "$1" "$2" 30 > "logs/scale$1-$2" 2>&1' _
