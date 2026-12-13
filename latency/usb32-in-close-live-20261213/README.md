# USB32 playback guard hardware trial

Compare with [the same short loop on unmodified hb624](../usb32-anchor-close-20261213/README.md).
See [the candidate build](../usb32-in-close-20261213T0145Z/README.md)
for the patch and offline burst tests. The owner and both anchors stay
unchanged. The trial uses e30b5639, plugin c6b012ae, 32 channels at
48 kHz, CoreAudio buffer 32, 20 impulses per open, channel 1, load 0.1,
three seconds between opens, at most 20 opens. Stop on a playback fault.

The previous loop had six short 24-frame flows in 20 closes and no
playback fault. Both earlier faulting Mac stops took about 260 ms.
Check the Mac input teardown timing independently of owner EVENT polls.
The trace retains nonzero completion statuses, endpoint dequeue and
disable events, and an ALSA xrun trigger. Successful givebacks are
filtered out, so the time since the last success and the driver's
internal guard decision cannot be read directly from it.

For the prior short loop, match the 20:xx local records in mac-stop.txt
by order. From the 0x83 abort to AUAInputTransferManager deinit, the
intervals in ms were 3, 3, 4, 3, 6, 3, 3, 6, 3, 3, 3, 3, 3, 2, 7, 3,
6, 6, 3, 7. The six closes taking 6–7 ms (5, 8, 15, 17, 18, 20)
were exactly the six with a second stop_slack after a 3 ms flow.
This gives a comparison for the cancellation path even if no 251 ms
input teardown occurs. Mac log timestamps have millisecond precision.

## Result

The loaded module IDs are in run.txt and trace-status.txt. The loader
was hash-checked and changed in memory for staging, u_audio hash and
srcversion. The original loader handled rollback. No installation.

All 20 opens scored 1 with zero reported host discontinuities. Two at
353 frames, ten at 354, eight at 355. Each had one lag for all 20
impulses. The prior short loop measured 353 once and 354 nineteen times.
There is no block-late start. These data cannot establish sample-exact
equivalence. The test does not force a midstream stall.

Mac abort to input deinit by open, in ms, from mac-stop.txt in local EST
on Dec 12 (four lines per open, second to third timestamp):

    6 7 4 6 6 6 5 7 3 3 6 6 3 7 6 3 6 6 6 244

There were thirteen 6–7 ms cases. The last stop took 255110 us in
performStopIO, with 29 requests aborted on 0x83. The earlier two faulting
stops aborted 30 and spent 251 ms on the input side. This is a similar
delay, not an exact replay. No further open followed this last close.

All 749 filtered trace records retained, zero overruns or drops. For each
ep3in disable there were two -61 givebacks (start and end), four -104
cancellations and four -108 shutdowns. On close 20 the end -61 was at
1953083.400830, first -104 at 1953083.644025, disable at 1953083.644034
(Pi monotonic seconds). No intervening error givebacks, no expiry burst.
The owner reached stop_slack at t=214.389952, was idle with prime 21 by
214.442 and exited normally at 217.99. No playback fault or xrun trigger.

The cancellation path was exercised. There was no evidence of a delayed
expiry burst to justify the extra 2 ms guard on this run. This does not
identify the givebacks on the two historical faults. A cancellation-only
comparison would isolate that change without introducing midstream silence.

The owner logged 20 flowing, 20 stop_slack and 20 return_prime records.
No extra short flow, including after all thirteen 6–7 ms cases. Service
stopped 01:59:35–02:03:36 UTC (241 s). Check ok at 02:04:41, rate 6012,
zero restarts. Mac 16 x 16 at 48000. Loader hash and installed modules
verified, candidate inactive, trace and markers removed. Owner log
SHA-256 verified and copied on the Pi. No cleanup of owner logs.
