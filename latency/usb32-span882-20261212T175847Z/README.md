# Timestamp append on the audio thread at 88.2 kHz

Six first opens at 88.2 kHz, lead-in 750 ms, `--trace-impulse-timing` on
all, `--reserve-impulse-times` alternating off / on. The trace now
brackets the impulse timestamp `append` with two clock reads
(`firstMarkerAppend*`, `peakAppend*`; harness build 6efe34bf, build.txt).

Without the reservation the first append took 224–250 µs every time,
99% of that callback and 62–69% of the 362.812 µs period at 32 frames.
With it the append took 125–625 ns. No open showed the event of
usb32-mark882-20261212T172101Z (827.792 µs callback, +80 samples): no
discontinuity, no overload, no zero run in any arm.

## Procedure

As usb32-mark882-20261212T172101Z: a fresh 48 → 88.2 transition per
arm, 10 s sync settle, 11 s after the CoreAudio rate set, direct hb624
with feedback pair a1fcd6ab, owner d898b2d7, ordered plugin 15df5101,
both channel traces and TXWAIT, Pulse 1 ms, no packet capture. Measure
arguments as there with `--lead-in-ms 750`. Differences: one runner for
all arms (run.py); the gadget is started by the root-owned
`/usr/local/sbin/setup-usb-aoip-32-fb` (93d34662, the copy here: the
installed setup-usb-aoip-32 fccccc8f with the u_audio pin a1fcd6ab and
its staging directory, eight lines) under its own NOPASSWD rule,
installed for this run; the owner logs stayed in /dev/shm (root-owned).

| Arm | Reserve | Round trip | Disc. in/out | First marker callback µs | First append ns | Peak append ns (marker) | Peak callback µs (index) |
|---|---|---|---|---:|---:|---|---|
| off1 | off | 659 ×100 | 0/0 | 252.833 | 250208 | 250208 (0) | 252.833 (2067) |
| on1 | on | 659 ×100 | 0/0 | 3.292 | 625 | 2166 (11) | 39.125 (0) |
| off2 | off | 658 ×100 | 0/0 | 227.250 | 224417 | 224417 (0) | 227.250 (2067) |
| on2 | on | 659 ×100 | 0/0 | 2.750 | 209 | 375 (31) | 41.958 (0) |
| off3 | off | 658 ×100 | 0/0 | 232.041 | 229209 | 229209 (0) | 232.041 (2067) |
| on3 | on | 658 ×100 | 0/0 | 2.542 | 125 | 208 (81) | 43.917 (0) |

First marker in callback 2067 at 749.85–749.87 ms in every arm. Owner
exit 0, zero TX catch-up wakes, no re-prime, chanhole groups out=0
back=0, coreaudiod IOWorkLoopInit only.

## Reading

The allocation is measured: an unreserved first append costs most of a
period on the audio thread in every open. That the mark882 event was
this allocation running long is not shown, since the event did not
recur in three unreserved opens. In mark882's 500 ms control the whole
first-marker callback took 37 µs, so the cost of the same append is not
constant between runs.
