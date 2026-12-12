# 88.2 kHz early return gap already at USB capture

One open, 100 impulses, 32-frame CoreAudio buffer, channel 1 with 0.1
other-channel load. Direct USB32 hb624, feedback pair a1fcd6ab, owner
d898b2d7, ordered plugin 15df5101. Both traces enabled on channels 1–8.
Pulse 1 ms at 88200 on all five flows. No packet capture. Stopped at
the first return event as planned.

On all seven loaded channels 2–8, 80 zero samples start at outgoing
frame 45125. The previous block ends at count 45125 and the next
100-frame block ends at 45225. The first 80 frames of that read were
zero, before processing or Inferno. Return frame 2107910 has the same
length and channels. End detections were 510.518 and 514.798 ms after
prime. Their 4.280 ms separation includes read granularity and queueing.
It is not a receiver latency measurement. Each point's sequence numbers
are 1–7. One group per point, so no second spacing check.

Reproduce match.txt from the checkout using
`python3 history/experiments/usb32/chanhole-match.py PATH/events.txt --len-tol 0 --frame-tol 0`.
The two points have different frame origins. The first impulse read
649 and the other 99 read 657. Host discontinuities 1/1. No re-prime,
PCM fault or TX catch-up, peak wake lag 2 samples.

## Mac evidence

coreaudio.txt is the Mac unified log in local time (EST, UTC−5) on
2026-12-12 11:04:00–12:05:05, filtered to coreaudiod messages containing
“Audio IO Overload thread” or both “IOWorkLoopInit” and “USB-AoIP 32”.
27 I/O loop starts, three overload messages. Match the reported overload
thread to the I/O loop's thread ID, not the reporter's thread ID.

| UTC start | Thread | Overload after start | Return gap |
|---|---|---:|---|
| 16:37:31.439 | 1a7ee69 | 561 ms | 100 frames, txorder882 control 1 |
| 16:51:36.856 | 1a89fc5 | 561 ms | 27 and 44 frames, txwait882 gate |
| 17:04:35.334 | 1a952d5 | 565 ms | 80 frames, this open |

Only this last open traced individual outgoing runs. The Mac and Pi
wall clocks were not calibrated against one another. The log associates
each overload with an open, without identifying the responsible client
or proving a cause. No corresponding overload message for the earlier
wire882 one-flow event.
