#!/usr/bin/env bash
# Run src/review2.py ITEMS OUT again after an abnormal exit (exit code other
# than 0 and 2), at most 30 times. In run mode a reviewer may kill processes on
# the laptop with its own Bash (`pkill -f ...` against its hung scripts), which
# can take the runner down too; review2.py resumes where it stopped.
# Exit 2 (login or subscription limit) and exit 0 end the loop.
#   CRSP_* variables as for review2.py; WORKERS (default 3);
#   bash src/run_loop.sh ITEMS OUT LOG
items=$1; out=$2; log=$3
for i in $(seq 1 30); do
  python -I src/review2.py "$items" "$out" --workers "${WORKERS:-3}" >> "$log" 2>&1
  rc=$?
  echo "EXIT $rc (pass $i, $(date -u +%FT%TZ))" >> "$log"
  if [ $rc -eq 0 ] || [ $rc -eq 2 ]; then exit $rc; fi
  sleep 30
done
