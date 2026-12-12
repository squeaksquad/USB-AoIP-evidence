# 88.2 kHz, 32 channels, with the harness reserving by default

One fresh 48 → 88.2 first open, procedure and setup of
usb32-span882-20261212T175847Z (run.py is its runner with one arm), the
repository's app e14741c9, no reserve flag, `--lead-in-ms 750
--trace-impulse-timing`. run.txt prints the arm as "no-reserve": that
is the old runner's label for "no flag"; the JSON says
`reserveImpulseTimes: true`.

- First impulse: append 209 ns, its callback (2067) 2.667 µs. 659 ×100.
- A different event at the start of IO: callback 1 entered 501.167 µs
  after callback 0 (period 362.812 µs; callback 0 took 58.125 µs) and
  reported +40 samples in and out. HAL overload 54 ms after
  IOWorkLoopInit on the device's IO thread. One 40-frame zero run on
  ch2–8 in the gadget read (frame 957), matched exactly in the return
  (offset 2072691, `out_holes=2/925 back_holes=1/40`).
- No TX catch-up, no re-prime, owner exit 0, Pulse 1 ms.

The reservation does what it is for. The overload here is between the
first two callbacks, before any impulse and with no long callback, so
it is not the timestamp append; a 40-frame run was seen once before
(96 kHz, 2026-12-12 04:08 UTC).
