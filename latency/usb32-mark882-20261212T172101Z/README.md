# Mac first impulse timing at 88.2 kHz

On the 750 ms arm, the callback writing impulse 1 took 827.792 µs and
the next callback reported an 80-sample jump in both directions. Both
USB capture and Dante return had a matching 80-frame span on ch2–8.
The fault followed the first impulse when moved 250 ms later. The
trace measures elapsed time inside the harness process method. It
cannot distinguish allocation from preemption or other work.

## Procedure

One first open per arm, in table order. Between arms restore the stock
gadget and 48 kHz service, wait for the start check, then switch to 88.2
with 10 s sync settling. Use the USB32 experimental setup and wait 11 s
after the CoreAudio rate set. Direct hb624 with feedback pair a1fcd6ab,
owner d898b2d7, ordered plugin 15df5101, both channel traces and TXWAIT.
Pulse 1 ms in each inventory. No packet capture. See run.txt and the
first two owner log lines for settings. All three used the same signed
scratch release (build.txt) and the following measure arguments

    --device "USB-AoIP 32" --buffer-frames 32 --input-channel 1 --output-channel 1
    --impulses 100 --other-channel-load-amplitude 0.1 --maximum-lag-ms 200
    --trace-impulse-timing --lead-in-ms N

Add --reserve-impulse-times only in reserve. Each arm has one JSON
measurement, Pulse readback, compressed owner log, strict match report
and Mac coreaudiod extract (EST). The Mac extract selects USB-AoIP 32
IOWorkLoopInit, Audio IO Overload thread and Overload possibly messages
around the measurement. Owner log retrieval used Wi-Fi after rollback.
Reproduce match.txt by decompressing the log and running
history/experiments/usb32/chanhole-match.py LOG --len-tol 0 --frame-tol 0.

| Arm | N (ms) | First marker µs | Peak µs (index) | Round trip samples | Input/output discontinuities |
|---|---:|---:|---:|---|---|
| control | 500 | 37.167 | 45.750 (0) | 659 ×100 | 0/0 |
| timing | 750 | 827.792 | 827.792 (2067) | 650 ×1, 658 ×99 | 1/1 |
| reserve | 500 | 7.583 | 49.208 (0) | 658 ×100 | 0/0 |

## Event

The 32-frame period is 362.812 µs. At 749.858 ms from the first
callback, index 2067 entered at frame 66144 and wrote marker 66150.
Callback 2068 entered 1276.709 µs later at frame 66176. Its input
and output timestamps both jumped +80 samples. The first two output
markers were 22130 apart instead of 22050. HAL reported overload on
USB32 thread 1aa9822 812 ms after IOWorkLoopInit. Earlier 500 ms
events reported 561–565 ms (see usb32-txholes882-20261212T170221Z).

Outgoing zeros at 67169 for 29 frames and 67201 for 48, separated by
three frames. Return starts 2130953 and 2130985. Exact channel sets,
lengths and spacing, constant offset 2063784. This is 77 zero frames
in an 80-frame span. No TX catch-up in any arm.

One observation per condition. The unreserved 500 ms control was
also clean. The next isolated comparison would hold 750 ms fixed and
alternate preallocation on and off across fresh starts. The separate
one-flow packet reversal remains unresolved.
