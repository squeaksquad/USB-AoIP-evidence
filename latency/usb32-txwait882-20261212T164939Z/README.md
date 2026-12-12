# Inferno shutdown counters at 88.2 kHz

Development owner 7e75bc67 with --wait-tx-summary. Ordered plugin
15df5101 unchanged. Same hb624 feedback pair a1fcd6ab, direct USB32
routing, --prime-return, CoreAudio 32 and eight-channel loop as
../usb32-txorder882-20261212T163429Z. One 100-impulse loaded open,
then a fresh owner for four more after checking the first summary.
No packet capture. Pulse inventories are selected device and flow
fields from netaudio device list on en7 before each series.

| Owner session | Due wakes | Late ≥1 sample | Peak samples | Catch-up | Wait µs |
|---|---:|---:|---:|---:|---:|
| gate | 130641 | 50996 | 2 | 0 | 24090 |
| repeat | 373705 | 68435 | 7 | 0 | 3022 |

The counters cover the transmitter's lifetime including idle periods.
Both TX waits reported exited and drop=0. Peak wake lag was 22.7 and
79.4 µs. This measures lag when the transmitter reads the clock,
before packet assembly and socket sends. It excludes subsequent
preemption, send delays, egress, switch and receiver behavior.

Gate impulse 1 at 652, next 99 at 660. Host discontinuities 1/1.
Channels 2–8 all had 27 zero frames starting at 2102194 and 44 at
2102226 with five intervening frames. The owner's detection times
were 514.783 and 515.797 ms after the outgoing prime. By t=30.1
out_holes was 3/1013 and back_holes 2/44. The outgoing counters
lack event timestamps and lengths for individual runs. They cannot
establish whether the same zeros were present before Inferno.

Repeat opens 1–4 each 660 x100, score 1, discontinuities 0/0.
No mapped return gap. No catch-up wake in either session, so the
previous 32-frame one-flow backlog was not reproduced.
