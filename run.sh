#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd)
case "${1:-}" in
  replay)
    [[ $# -eq 2 && -d "$2" ]] || { echo "Usage: bash run.sh replay PATHS_DIRECTORY" >&2; exit 2; }
    archive=$(cd "$2" && pwd)
    ;;
  *) [[ $# -le 1 ]] || { echo "Unexpected arguments: $*" >&2; exit 2; } ;;
esac
cd "$root"
mode="${1:-smoke}"
case "$mode" in
  check) exec uv run --no-project --python 3.12 python -B -m src.check_evidence ;;
  smoke|ablation|study|estimators|replay) true ;;
  full) command -v pdftotext >/dev/null || { echo 'Install Poppler first' >&2; exit 1; } ;;
  *) echo 'Usage: bash run.sh [check|smoke|ablation|study|estimators|replay PATHS_DIRECTORY|full]' >&2; exit 2 ;;
esac
if [[ "$mode" != replay && ! ${JOBS:-4} =~ ^[1-9][0-9]*$ ]]; then
  echo 'JOBS must be a positive integer' >&2
  exit 2
fi
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE STUDY_DIR STUDY_SEED STUDY_PERCENTILE STUDY_ETA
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
if [[ "$mode" == estimators ]]; then
  for estimator in centered second; do
    for arm in none mean cov both turnover; do
      echo "$estimator $arm"
    done
  done | xargs -P "${JOBS:-4}" -n 2 sh -c '
    export STUDY_DIR="$PWD/paths/$1/$2"
    uv run --frozen python -u src/ablation.py "$2" --estimator "$1" >"logs/$1-$2.log" 2>&1 ||
      { cat "logs/$1-$2.log" >&2; exit 1; }
  ' _
  uv run --frozen python src/estimator_tables.py paths evidence | tee logs/estimators.log
  exit 0
fi
if [[ "$mode" == study ]]; then
  uv run --frozen python src/robustness.py paths --jobs "${JOBS:-4}" | tee logs/batch.log
  archive="$work/paths"
fi
if [[ "$mode" == study || "$mode" == replay ]]; then
  printf '%s\n' "$archive" > paths-location.txt
  uv run --frozen python src/study_tables.py "$archive" evidence | tee logs/study.log
  uv run --frozen python src/scaling.py "$archive" evidence | tee logs/scaling.log
  uv run --frozen python -m src.check_evidence --study evidence
  exit 0
fi
printf '%s\n' none mean cov both | xargs -P "${JOBS:-4}" -n 1 sh -c '
  uv run --frozen python -u src/ablation.py "$2" "$1" > "logs/$2.log" 2>&1 ||
    { cat "logs/$2.log" >&2; exit 1; }
  cat "logs/$2.log"
' _ "$mode"
if [[ "$mode" == smoke ]]; then
  uv run --frozen python src/check_smoke.py
else
  uv run --frozen python src/audit_extension.py | tee logs/audit.log
fi
