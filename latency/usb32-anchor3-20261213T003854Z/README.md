# Anchored prime with the correction timed from wake starts (owner e30b5639)

As usb32-anchor2-20261212T235543Z, candidate e30b5639 (main.cpp cecc4a31,
prime_anchor.hpp 51450166): the correction's time is from the start of
the last wake that wrote to the return to the start of the prime's wake.
Flow trace at 48 and 96 (run.py, run.txt).

| Rate | Ten opens | Loaded 800 | Without the correction | Constant drop |
|---|---|---|---|---|
| 48 kHz | 353 x3, 354 x7 | 354 | 351–354 | 368, exact |
| 44.1 kHz | 347 x2, 348 x8 | 347 | 346–347 | 351–352, or 395–396 late |
| 96 kHz | 642 x2, 643 x7, 644 | 643 | 643–644 | 630–632, or 726 late |

No late open in 33. Corrections applied: 48 kHz 0 or +1 on the common
phases and +5 on the first open (return queue 54, 764 us); 96 kHz -1 or 0.
Discontinuities 0/0, tx_reprimes 0, back_holes 0/0, chanhole groups 0/0,
exit=0. At 96 nine runs have 1–7 impulses 8 low, as every 96 kHz run has.

One gadget playback underrun (-32) at 48 kHz, 0.24 s after the third
open ended (t=108.97 s, both directions idle, where the host's brief pull
after a close usually shows). The second in five owner starts with the
anchored return (44.1 in usb32-anchor), none in the constant-drop runs.
