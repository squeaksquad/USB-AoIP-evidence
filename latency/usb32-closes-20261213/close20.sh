#!/bin/bash
# Overnight sequence, part 3 (2026-12-14 UTC): the 20 ms IN close guard (u_audio 562792bd, close20).
set -u
D=outputs/latency/usb32-closes-20261213
cd ~/Development/USB-AoIP
for b in "c1 96000 40 hb624" "c2 88200 40 hb624" "c3 44100 40 hb624" "c4 48000 40 hb624"; do
  set -- $b
  echo "=== $(date -u +%FT%TZ) batch $1 rate $2 opens $3 mode $4"
  python3 $D/run2.py $D/$1 $2 $3 $4 close20 > $D/$1.txt 2>&1
  rc=$?; tail -3 $D/$1.txt | cut -c1-200
  if [ $rc != 0 ] || ! grep -q COMPLETE $D/$1.txt; then echo "=== FAILED batch $1 rc=$rc"; exit 1; fi
  sleep 20
done
echo "=== ALL DONE $(date -u +%FT%TZ)"
