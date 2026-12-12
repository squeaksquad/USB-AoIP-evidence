# Anchored prime (--prime-anchor) at 48, 44.1 and 96 kHz, 32 channels

USB32 on hb624 (plain setup-usb-aoip-32, no feedback pair), candidate
owner 01ee5956 (main.cpp b02e22ae, prime_anchor.hpp b991ef2d; sources on
the Pi in ~/usb-16x16-work/owner-anchor-src/) with `--prime-anchor
--tie-pitch --starve-floor 41 --flow-trace --event-trace --chan-holes 8`
and the installed wrapper's depths, installed plugin c6b012ae, direct.
Harness e14741c9, CoreAudio 32, channel 1, load 0.1. Ten 100-impulse
opens and one 800-impulse run per rate, one owner start per rate
(run.py, run.txt).

| Rate | Ten opens | Loaded 800 | Disc. | Before (constant drop) |
|---|---|---|---|---|
| 48 kHz | 351, 354 x8, 353 | 354 | 0/0 | 368 on every open |
| 44.1 kHz | 346 x2, 347 x8 | 347 | 0/0 | 352, or 395–396 on the late phase |
| 96 kHz | 643 x7, 644 x3 | 644 | 0/0 | 630, or 726 on the late phase |

No late open in 33. At 44.1 ten of the eleven starts were on the phase
that read 395–396 before (return start after 5 frames pulled, first pair
255–266 us apart): all 346–347. At 96 the phase that read 726 (12 pulled,
34 us) did not occur, so 96 is not shown cured, only unbroken. Each level
now spreads 1 to 3 samples where 48 was exact.

At 96 nine runs have 1 to 6 impulses 8 low (score 0.97–0.998); the
baseline of 03:59 UTC has the same (622 beside 630).

One gadget playback underrun (-32) at 44.1 at t=168.1 s, between opens 5
and 6 with both directions idle; none at 48 or 96, none in the baseline.
tx_reprimes 0, back_holes 0/0, chanhole groups out=0 back=0, exit=0 at
every rate. servo_rejected 42 at 96.
