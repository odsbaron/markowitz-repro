#!/bin/bash
set -eu
seq 0 21 | xargs -P "${JOBS:-11}" -n 1 sh -c 'test -s "results/fit$1.csv" || uv run --frozen python -u src/refit.py "$1" >"logs/fit$1" 2>&1' _
