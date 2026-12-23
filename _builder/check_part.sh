#!/bin/bash
# Usage: check_part.sh p01 7   Runs one part from a clean copy with a new database, then takes its screenshot.
set -eo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; N=$(printf %02d "$2"); PORT=$((8100 + 10#$N)); PY="${PY:-python}"
SRC="$HERE/../$("$PY" -c "import json,sys;print(json.load(open(sys.argv[1]))['folder'])" "$HERE/$1/meta.json")/part-$N"
T=$(mktemp -d); trap 'kill $PID 2>/dev/null || true; rm -rf "$T"' EXIT
cp -r "$SRC/." "$T"; cd "$T"
"$PY" manage.py migrate > mig.txt
[ "$2" -ge 6 ] && { "$PY" manage.py seed_demo > seed.txt; grep -q "41 skills, 5 jobs" seed.txt; "$PY" manage.py seed_demo | grep -q "41 skills, 5 jobs"; }
[ "$2" -eq 6 ] && DJANGO_SUPERUSER_PASSWORD=learn-django-42 "$PY" manage.py createsuperuser --noinput --username teacher --email t@example.com
if [ "$2" -eq 5 ]; then
  { echo '$ python manage.py migrate'; grep analyzer mig.txt; echo; echo '$ python manage.py shell'
    echo '>>> Skill.objects.create(name="Python")'; "$PY" manage.py shell -v 0 -c 'from analyzer.models import Skill; print(repr(Skill.objects.create(name="Python")))'
    echo '>>> Skill.objects.all()'; "$PY" manage.py shell -v 0 -c 'from analyzer.models import Skill; print(Skill.objects.all())'; } > term.txt
fi
if [ "$2" -ge 19 ]; then
  { echo '$ python manage.py test'; "$PY" -W ignore manage.py test 2>&1 | grep -v "pdf header\|EOF marker"; } > term.txt; grep -q "^OK" term.txt
fi
"$PY" manage.py runserver --noreload $PORT > server.log 2>&1 & PID=$!
for i in $(seq 40); do curl -s -o /dev/null "127.0.0.1:$PORT/" && break; sleep .25; done
PART_DIR="$T" TERMINAL="$T/term.txt" node "$HERE/$1/shots.js" "$2" $PORT "$SRC/screenshot.png" || { tail -20 server.log; exit 1; }
