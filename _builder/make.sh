#!/bin/bash
# Usage: make.sh p02 [build|check|decks|demo|all]    Needs PY (python), NODE_PATH (pptxgenjs), APPLY_THEME, VALIDATE.
set -eo pipefail
cd "$(dirname "$0")"; P=$1; STEP=${2:-all}; export WORK=${WORK:-/tmp/django30} EXTRA=${WORK:-/tmp/django30}/$1-extra; mkdir -p "$EXTRA"
FOLDER=$("$PY" -c "import json;print(json.load(open('$P/meta.json'))['folder'])")
[[ $STEP =~ build|all ]] && "$PY" -B build.py $P
if [[ $STEP =~ check|all ]]; then
  env -u NODE_PATH true; N=$("$PY" -c "import json;print(json.load(open('$P/meta.json'))['parts'])"); rm -f $EXTRA/check-*.log; seq 1 $N | NODE_PATH=${PLAYWRIGHT_NODE_PATH:-} xargs -P ${JOBS:-3} -I{} sh -c "./check_part.sh $P {} > $EXTRA/check-{}.log 2>&1 || true"
  OK=$(cat $EXTRA/check-*.log | grep -c "checked$" || true); echo "browser check: $OK of $N passed"
  [ "$OK" = $N ] || { grep -L "checked$" $EXTRA/check-*.log | while read f; do echo "== $f"; grep -v static "$f" | grep -m1 -A3 FAILED || tail -8 "$f"; done; exit 1; }
fi
if [[ $STEP =~ decks|all ]]; then
  for r in "0 6" "7 13" "14 21"; do node deck.js $WORK/$P/decks.json $P/final.json $r & done; for j in $(jobs -p); do wait $j; done
  ls ../$FOLDER/part-*/lesson*.pptx ../$FOLDER/final*.pptx | xargs -P 3 -I{} sh -c "python3 $VALIDATE {} 2>&1 | tail -1" | sort | uniq -c
fi
if [[ $STEP =~ demo|all ]]; then "$PY" -B demo.py $P | tail -1; fi
