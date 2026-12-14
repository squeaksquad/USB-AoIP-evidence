#!/bin/bash
# Overnight sequence (2026-12-14 UTC), run from the repository root after run-48000 finished.
# Each batch: python3 run2.py DIR RATE OPENS MODE; stops at the first runner failure.
set -u
D=outputs/latency/usb32-closes-20261213
cd ~/Development/USB-AoIP
while pgrep -f "usb32-closes-20261213/run.py" >/dev/null; do sleep 10; done
for b in "b2 44100 60 hb624" "b3 96000 40 hb624" "b4 88200 30 hb624" "b5 48000 60 hb624" "b6 48000 20 hb16" "b7 96000 20 hb16"; do
  set -- $b
  echo "=== $(date -u +%FT%TZ) batch $1 rate $2 opens $3 mode $4"
  python3 $D/run2.py $D/$1 $2 $3 $4 > $D/$1.txt 2>&1
  rc=$?; tail -3 $D/$1.txt | cut -c1-200
  if [ $rc != 0 ] || ! grep -q COMPLETE $D/$1.txt; then echo "=== FAILED batch $1 rc=$rc"; exit 1; fi
  sleep 20
done
echo "=== ALL DONE $(date -u +%FT%TZ)"
