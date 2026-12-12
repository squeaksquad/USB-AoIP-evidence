# USB 32 × 32 startup at 88.2 kHz with --prime-return

Temporary owner dd87533a, hb624 9e62451d and feedback pair a1fcd6ab.
The owner log starts with the command arguments. CoreAudio buffer 32,
load 0.1, channel 1 loop, eight return channels available. No kernel
tracing. The prior run is in ../usb32-feedback-extended-20261212T143641Z.

| Open | Return frames written | Silence withheld | Delay in samples |
|---|---:|---:|---:|
| 1 | 2485 | 0 | 658 |
| 2 | 2573 | 88 | 659 |
| 3 | 2485 | 0 | 658 |
| 4 | 2485 | 0 | 659 |
| 5 | 2485 | 0 | 658 |
| 6 | 2573 | 88 | 658 |
| 7 | 2575 | 90 | 659 |
| 8 | 2485 | 0 | 658 |
| 9 | 2485 | 0 | 658 |
| 10 | 2486 | 1 | 658 |
| Loaded | 2485 | 0 | 658 |

Each short open has 100 impulses and the loaded open has 800. Delay
excludes CoreAudio's 222-sample offset. Every open held its delay for
every impulse and scored 1 with zero input and output discontinuities.

In FLOWTRACE kind=return_prime, count is the number written to the gadget
return before that wake's write, held is the withheld silence, and frames
is the outgoing drop (72 throughout). Exclude the 7.241 ms link at owner
t=69.312704 after open 2 closed. It had count 2297164 and held 0.

The channel 1 result misses two mapped return gaps on channels 2–8.
Open 5 had 64 frames at frame 11490976 (+1.597 s), open 8 had 32 at
20161312 (+14.230 s). Both are visible before service_rx. There was no
packet capture to identify their origin. No gap during the loaded run.
