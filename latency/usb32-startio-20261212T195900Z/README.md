# Start-of-IO overload: how often

After usb32-default882-20261212T192258Z (+40 samples between callbacks
0 and 1 on a first open at 88.2 kHz). Harness e14741c9, reserving by
default, `--trace-impulse-timing` on every open.

- `control48/`: 30 opens of 2 impulses on the installed USB-AoIP
  16 × 16 at 48 kHz, service running, no load. 0 discontinuities in 30;
  peak callback 37–49 µs.
- `s1`..`s4`: four fresh 48 → 88.2 sessions on USB32 (setup of
  usb32-span882-20261212T175847Z; run.py), six opens each without
  restarting the owner: 20 impulses, load 0.1, lead-in 750 ms, 3 s
  between opens. 24 opens, 0 discontinuities, no HAL overload message,
  chanhole groups out=0 back=0 in every session. s1 657–658 ×20,
  s2–s4 659 ×20 on every open. First append 166 ns–5.5 µs; peak
  callback 39–62 µs, always callback 0.

With the reserving build so far: first opens after a rate change 1
start event in 5 (the default882 one), later opens 0 in 20, and no
first-impulse event in 25 opens. The numbers are too few to give the
start event a rate or to say it belongs to first opens.
