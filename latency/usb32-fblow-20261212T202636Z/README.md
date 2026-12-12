# Feedback pair at 48 and 44.1 kHz, 32 channels

USB32 on hb624 with the feedback pair a1fcd6ab (setup-usb-aoip-32-fb),
owner eba27765 with `--tie-pitch --starve-floor 41 --flow-trace
--event-trace --chan-holes 8` and the installed wrapper's depths
(rx-queue 96, prime-drop 28, capture-drain, idle-phase 60), installed
plugin c6b012ae, direct. Harness e14741c9, CoreAudio 32, channel 1,
load 0.1. Ten 100-impulse opens and one 800-impulse run per rate, one
owner start per rate (run.py, run.txt).

| Rate | Ten opens | Loaded 800 | Disc. | out_holes / back_holes | Baseline without the pair (06:43 UTC and 2026-12-11) |
|---|---|---|---|---|---|
| 48 kHz | 368 ×100 on all ten | 368 ×800 | 0/0 | 11/574, 0/0 | 368 ×100 on ten |
| 44.1 kHz | 352 on four, 395–396 on six | 352 ×800 | 0/0 | 11/551, 0/0 | 351–352 on nine, 395 on one; 352 ×800 |

Score 1 on every run, no re-prime, no PCM fault, chanhole groups out=0
back=0, no HAL overload.

At 44.1 the level follows the prime exactly: the six opens at 395–396
primed at depth 117–118 with the first two blocks 234–248 µs apart;
the four at 352 and the loaded run primed at depth 112, 370–373 µs
apart. At 48 all eleven primes were at depth 102–111, 354–547 µs
apart. The feedback pair does not change either rate's level and does
not remove the 44.1 kHz start spread, which is the close-first-pair
late prime already seen at 96 kHz.
