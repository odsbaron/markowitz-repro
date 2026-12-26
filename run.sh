#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mode="${1:-smoke}"
case "$mode" in
  smoke|ablation|study) true ;;
  full) command -v pdftotext >/dev/null || { echo 'Install Poppler first' >&2; exit 1; } ;;
  *) echo 'Usage: bash run.sh [smoke|ablation|study|full]' >&2; exit 2 ;;
esac
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
uv sync --frozen --python 3.12
if [[ "$mode" == full ]]; then
  uv run --frozen python scripts/fetch.py --paper
else
  uv run --frozen python scripts/fetch.py
fi
mkdir -p runs
work=$(mktemp -d "$PWD/runs/$mode-XXXXXXXX")
echo "Run directory: $work"
mkdir -p "$work"/{logs,results,reference,comparison,extension}
cp -R src "$work/"
cp scripts/*.sh "$work/"
cp reference/sources.json "$work/inputs.json"
export MARKOWITZ_INPUTS="$PWD/inputs"
cd "$work"
if [[ "$mode" == full ]]; then
  exec bash full.sh
fi
if [[ "$mode" == study ]]; then
  uv run --frozen python src/robustness.py paths --jobs "${JOBS:-4}" | tee logs/batch.log
  uv run --frozen python src/study_tables.py paths evidence | tee logs/study.log
  uv run --frozen python src/scaling.py paths evidence | tee logs/scaling.log
  exit 0
fi
for arm in none mean cov both; do
  uv run --frozen python -u src/ablation.py "$arm" "$mode" | tee "logs/$arm.log"
done
if [[ "$mode" == smoke ]]; then
  uv run --frozen python src/check_smoke.py
else
  uv run --frozen python src/audit_extension.py | tee logs/audit.log
fi
