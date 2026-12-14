#!/bin/bash
# Overnight sequence, part 4 (2026-12-14 UTC): close20 on the dwc2wrap kernel (tryboot, uname #2).
set -u
D=outputs/latency/usb32-closes-20261213
cd ~/Development/USB-AoIP
for b in "d1 96000 40 hb624" "d2 88200 40 hb624"; do
  set -- $b
  echo "=== $(date -u +%FT%TZ) batch $1 rate $2 opens $3 mode $4"
  python3 $D/run2.py $D/$1 $2 $3 $4 close20 > $D/$1.txt 2>&1
  rc=$?; tail -3 $D/$1.txt | cut -c1-200
  if [ $rc != 0 ] || ! grep -q COMPLETE $D/$1.txt; then echo "=== FAILED batch $1 rc=$rc"; exit 1; fi
  sleep 20
done
echo "=== ALL DONE $(date -u +%FT%TZ)"
