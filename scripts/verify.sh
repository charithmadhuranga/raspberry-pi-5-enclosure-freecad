#!/bin/sh
# Runs all acceptance checks at the same time (Flatpak FreeCAD).
cd "$(dirname "$0")/.." || exit 1
T=$(mktemp -d)
GROUPS_="basic pi lift0 lift1 lift2 lift3 lift4 lift5 lift6 lift7 lift8 lower openings export"
total=0
for c in $GROUPS_; do
  total=$((total + 1))
  ( a=$(date +%s)
    flatpak run --env=CHECK="$c" --command=freecadcmd org.freecad.FreeCAD "$PWD/scripts/verify_enclosure.py" > "$T/$c" 2>&1
    echo "TIME $c $(($(date +%s) - a)) s" >> "$T/$c" ) &
done
wait
grep -haoE '(PASS|FAIL|ERROR|DONE|TIME)( |:).*' "$T"/*
n=$(cat "$T"/* | grep -acE 'DONE .*all passed')
rm -r "$T"
echo "$n of $total check groups passed"
[ "$n" = "$total" ]
