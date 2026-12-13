# Cancellation-only playback accounting at 48 kHz

One change on the original highband624 u_audio.c (7120b26e).
Apply history/experiments/usb32/uac2-in-cancel-6.18.34.patch with
patch -F0 -p5. Build a copy with nice -n 19 make -j1 against the
running 6.18.34+rpt-rpi-2712 headers. The usb_f_uac2 module matched
the original hb624 module byte for byte. Only the playback -ECONNRESET
case skips PCM consumption and goes to the existing requeue path.

Offline comparison used test_in_close.py's Completion fixture on the
base and patched sources, both with the timer helper disabled. Along
with the unaffected and startup/restart tests, after a success at 0
and PCM stop/start, four cancellations at 244 ms consumed no frames.
A success at 245 ms copied PCM. A separate 20-expiry burst at 244 ms
matched the base, including the original pointer advancement. See
offline.txt. The fixture uses stand-ins for the kernel and ALSA.

Hardware protocol as in [the combined guard run](../usb32-in-close-live-20261213/README.md),
with only the candidate configuration changed. The comparison uses
the same e30b5639 anchored owner, c6b012ae plugin, e14741c9 harness,
32 channels, 48 kHz, buffer 32, 20 impulses per open and 3 s pauses.
The trace filters out successful givebacks. It cannot count successful
transfers or show all packet timing.

## Results

20 opens with no playback fault. All 400 impulses scored in opens with
correlation 1 and no host discontinuities. Eighteen opens at 354 samples,
two at 353. No block-late start. All 1200 filtered trace records retained,
no overruns or drops. Each ep3in disable had four -ECONNRESET and four
-ESHUTDOWN givebacks. No second return flow.

In mac-stop.txt the second and third timestamps of each group of four
give the Mac 0x83 abort and input manager deinit. Intervals (ms) in order:

    4 3 6 4 4 6 3 2 2 3 3 6 3 2 7 6 3 3 4 3

The five 6–7 ms cases (3, 6, 12, 15, 16) had no brief extra flow, as
with the combined guard. All six such cases in the unmodified short
loop had one. No Mac input delay like the historical 251 ms occurred.
This trial verifies cancellation handling in these closes. It cannot
settle the original rare underrun or exclude a larger IN expiry burst.

Open 7 had a different delay. The Mac took 77.154 ms in performStopIO,
72 ms before the IN abort, then only 3 ms to input manager deinit. The
Pi saw 448 ep1out -ENODATA givebacks in 258 us at 1954610.947190–947448,
followed by three ep3in expiries at .947450–451. The large burst was on
OUT. Another IN expiry came at .963530. No comparable IN burst. The
owner went idle on OUT at t=87.890614, primed again at 87.947062 and
went idle 6.844 ms later. The return stayed flowing until 87.964125.
The next measured open was clean. The trace and owner clocks use
different origins. Event counts do not establish bytes on the wire.

20 flowing, 20 stop_slack, 21 outgoing return_prime records. Service
stopped 02:27:10–02:31:09 UTC (239 s), 48 kHz check ok at 02:32:14,
rate 6012 restarts 0. Mac 16 x 16 at 48000. Candidate inactive, original
loader and installed modules verified. Trace and markers removed, owner
log copied and hash checked. No installation or promotion.
