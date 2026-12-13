# Anchored prime with the return remainder correction, first form (owner 329d277f)

As usb32-anchor-20261212T230759Z, candidate 329d277f (main.cpp 0f94e5c4,
prime_anchor.hpp 51450166): at the outgoing prime the landing is moved by
target - (return queue now + rate x time since the last return write),
the times taken at the queue reads. Flow trace at 48 only (run.py), and
at 96 in the retry (run-96-retry.py).

| Rate | Ten opens | Loaded 800 |
|---|---|---|
| 48 kHz | 354 x5, 355 x5 | 354 |
| 44.1 kHz | 346 x2, 347 x6, 348, and 330 on open 9 | 347 |
| 96 kHz (retry) | 644, 645 x4, 646 x3, 647 x2 | 645 |

- 96 kHz first attempt (r96000-silent/): no return signal, owner
  back_peak 0,0 with out_peak normal: the far loop returned silence. The
  retry 4 minutes later was normal.
- 96 kHz retry: the level follows the correction (-1 to +4 on one phase,
  time since the write 98 to 138 us): the read times jitter by about four
  frames, so this form adds spread at 96. Replaced in e30b5639.
- 44.1 open 9 (330, first five impulses 322): the prime landed as the
  others (found 124, dropped 44); in the third second both depths fell
  (tx 130 to 123, rx 96 to 90.6) with the pitch constant and no owner
  event. Not located; no trace at 44.1 in this run.
- Discontinuities 0/0, tx_reprimes 0, back_holes 0/0, playback_faults 0.
