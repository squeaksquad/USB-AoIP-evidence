# USB32 playback EPIPE after close

## Existing evidence

The three usb32-*.txt files are extracts of the named gzip logs with their
SHA-256s. They retain all back flowing, stop and lost lines, the negotiated
sizes, counters around closes 3 and 5 and the enclosing owner summaries.
No back trace loss. Times below are owner seconds.

- 01ee5956 at 44100, open 5. Stop 167.874149, prime 9 by 167.944,
  +4454 idle discards to 168.044 then +2867 and fault by 168.144.
  Prime 10 by 168.245. Maximum wake gap 1085 us.
- e30b5639 at 48000, open 3. Stop 108.722001, prime 5 by 108.766,
  +4800 idle discards to 108.866 then +4464 and fault by 108.966.
  Prime 6 by 109.066. Maximum wake gap 1017 us.
- Reporter samples every ~100 ms. Counting idle discards at nominal rate
  puts the last good service near 168.109 and 108.959, roughly 235 and
  237 ms after stop. These are estimates. The 50-wake holdoff follows
  the fault. Neither stop armed it. No intervening flowing or stop_fault.
- Constant drop fblow 44100, open 5. Stop 167.686032, 22 frames at
  167.689031 leaving 74, stop 167.692031. Same 96-frame starting queue.
  Not every close has a short flow, including clean closes.
- From each original run.txt subtract the start line timestamp from the
  result for each numbered 100-impulse command. The two faulting commands
  took 26.775295 and 26.788412 s, longest in their respective sets of 30
  (runners-up 26.593479 and 26.607362). This is command duration including
  teardown, not a direct USB timestamp.

## Code paths

Development main.cpp service_rx drops and prepares at stop_slack, starts at
target on the next service and calls snd_pcm_avail before distinguishing
the first pull. Only a successful observation of a pull can select the
anchored limit. With no pull the queue stays at 96 in both modes. The gap
maxima are wake-to-wake, not direct ALSA call timings.

Pi gadget-channels32/build/highband624 u_audio.c 7120b26e, module 221fbf10.
u_audio_stop_playback marks inactive and frees the endpoint. It does not
stop ALSA. free_ep dequeues four requests before clearing ep_enabled.
u_audio_iso_complete returns for -ESHUTDOWN but other errors can reach
the running playback path, which synthesizes req->actual from the next
packet length, advances hw_ptr and requeues. Four cancellations account
for about 22 or 24 frames. They alone cannot exhaust 96. The DWC2
[rpi-6.18.y source](https://github.com/raspberrypi/linux/blob/rpi-6.18.y/drivers/usb/dwc2/gadget.c)
returns -ECONNRESET on dequeue and can give back multiple expired requests
as -ENODATA while catching up. Branch reference, not a pinned kernel build.

## Bounded trace at 48 kHz

Opus 5.5 medium runners, ready directory check aligned in review. trace.sh
over Wi-Fi as root before the service stop, run.py from the source root
with this directory as argument, done marker after close 20. No build,
installation or old log cleanup. Owner e30b5639, harness e14741c9.
Service stopped 01:26:33–01:30:32 UTC (239 s), check ok at 01:31:37,
rate 6012 restarts 0. Mac 16 x 16 at 48000. Candidate inactive.

20 x 20 impulses, 353 once and 354 nineteen times, zero host discontinuities,
zero playback faults. Six brief 24-frame flows. No xrun trigger. The ftrace
ring retains the tail only (110285 of 2033061 events, two IN disables).
gzip warned on tracefs file size. gzip -t passes and the decompressed
event count matches the header. No inference about earlier completions.

At close 20 the last successful ep3in giveback was 1951099.820271,
then -61 at .820486. No more IN completions for 6.070 ms. At .826556–558
four -104 givebacks with actual zero, each dequeued and requeued, then
four -108 at disable. No successful IN transfer in that group. Owner
stop_slack 213.864741, flowing 24 at 213.867738,
stop_slack again 3 ms later. At close 19 the four cancellations came
only ~2.69 ms after -61 and there was no second flow. Clocks have different
origins. Compare intervals and order only.

The device can consume PCM frames with no successful host transfer.
A late IN token causing a burst of expired targets would explain how
a 96-frame queue can disappear before the next read (16 callbacks at
48 kHz, about 18 at 44.1). This trace did not capture that burst.

## Mac stop timing

mac-stop.txt is the Mac unified log (local EST, Dec 12), grouped by
run. The 18 h group is 01ee5956 at 44100, 19 h e30b5639 at 48000 and
20 h this trace. Match by order and thread within each stop. On the
two faulting closes, performStopIO took 260050 and 261486 us, with
251 ms from the endpoint 0x83 abort to AUAInputTransferManager deinit
in both cases. The other 40 took 11110–25533 us total. mac-close.txt
adds selected CoreAudio stop records. The older fblow window yielded
no matching Mac records, so it is excluded from the 42. This locates
a shared teardown delay, without establishing why the Mac waited or
which completions advanced the PCM on those two closes.

Next discriminating evidence would be a frozen trace on an actual fault.
If it shows stale IN expiries, test suppressing PCM advancement for the
expired backlog after a stop gap while maintaining USB request cadence.
Separately skip PCM consumption for canceled IN requests during teardown,
preserving request ownership through disable. Do not drop every -61
indiscriminately (one also occurs at startup). No patch tested.
