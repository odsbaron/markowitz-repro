#!/usr/bin/env bash
set -euo pipefail
target_dir="$PWD"
run_stage() {
  local name="$1"
  shift
  echo "$(date) $name $*"
  uv run --frozen python -u "src/$name.py" "$@" > "logs/$name$*" 2>&1
}
run_stage reference
cmp inputs.json reference/sources.json
bash main.sh 0 1 2 3 4 5 6 7 9 10 11
run_stage sign
run_stage testcone
bash tune.sh
bash run_merge.sh
run_stage replay2
bash path.sh >logs/exact_path
run_stage tune_exact
run_stage extra
run_stage half
for i in 4 5 6 7; do run_stage sensitivity "$i"; done
run_stage clockcheck
bash scale.sh
run_stage scale 50000 200 1
run_stage big 50000 500 1 faer 4
run_stage verify
run_stage exposures
run_stage compare
uv run --frozen python src/qa.py
echo "复算完成，查看 $target_dir/comparison"
