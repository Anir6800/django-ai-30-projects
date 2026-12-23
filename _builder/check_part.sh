#!/bin/bash
# Usage: check_part.sh p01 7   Runs one part from a clean copy with a new database, then takes its screenshot.
set -eo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; N=$(printf %02d "$2"); PORT=$((8100 + 10#${1#p} * 25 + 10#$N)); PY="${PY:-python}"
meta() { "$PY" -c "import json,sys;print(json.load(open(sys.argv[1]))[sys.argv[2]])" "$HERE/$1/meta.json" "$2"; }
SEED="$(meta $1 seed_line)"; APP="$(meta $1 app)"; SHELL_CODE="$(meta $1 shell_code)"
SRC="$HERE/../$("$PY" -c "import json,sys;print(json.load(open(sys.argv[1]))['folder'])" "$HERE/$1/meta.json")/part-$N"
T=$(mktemp -d); trap 'kill $PID 2>/dev/null || true; rm -rf "$T"' EXIT
cp -r "$SRC/." "$T"; cd "$T"
"$PY" manage.py migrate > mig.txt
[ "$2" -ge 6 ] && { "$PY" manage.py seed_demo > seed.txt; grep -q "$SEED" seed.txt; "$PY" manage.py seed_demo | grep -q "$SEED"; }
[ "$2" -eq 6 ] && DJANGO_SUPERUSER_PASSWORD=learn-django-42 "$PY" manage.py createsuperuser --noinput --username teacher --email t@example.com
if [ "$2" -eq 5 ]; then
  { echo '$ python manage.py migrate'; grep "$APP" mig.txt; echo; echo '$ python manage.py shell'
    M="${SHELL_CODE%%.*}"
    echo ">>> $SHELL_CODE"; "$PY" manage.py shell -v 0 -c "from $APP.models import *; print(repr($SHELL_CODE))"
    echo ">>> $M.objects.all()"; "$PY" manage.py shell -v 0 -c "from $APP.models import *; print($M.objects.all())"; } > term.txt
fi
if [ "$2" -ge 19 ]; then
  { echo '$ python manage.py test'; "$PY" -W ignore manage.py test 2>&1 | grep -v "pdf header\|EOF marker"; } > term.txt; grep -q "^OK" term.txt
fi
"$PY" manage.py runserver --noreload $PORT > server.log 2>&1 & PID=$!
for i in $(seq 40); do curl -s -o /dev/null "127.0.0.1:$PORT/" && break; sleep .25; done
if [ "$2" -eq 21 ]; then
  FP=$((PORT + 1000)); PY_ABS="$(command -v "$PY")"; "$PY_ABS" "$HERE/fake_gemini.py" runserver --noreload $FP > fake.log 2>&1 & FAKE=$!
  trap 'kill $PID $FAKE 2>/dev/null || true; rm -rf "$T"' EXIT
  for i in $(seq 40); do curl -s -o /dev/null "127.0.0.1:$FP/" && break; sleep .25; done
  node "$HERE/chatshot.js" $PORT $FP "$SRC/screenshot.png" || { tail -20 fake.log; exit 1; }
  exit 0
fi
PART_DIR="$T" TERMINAL="$T/term.txt" node "$HERE/$1/shots.js" "$2" $PORT "$SRC/screenshot.png" || { tail -20 server.log; exit 1; }
