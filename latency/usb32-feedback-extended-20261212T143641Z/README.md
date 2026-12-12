# Two feedback requests, extended USB 32 × 32 runs

On 2026-12-12 the development Pi ran hb624 (usb_f_uac2 9e62451d,
u_audio a1fcd6ab), four audio requests, two feedback requests and owner
eba27765 direct. The first two lines of each stopped owner log identify
the build and arguments. No kernel tracing. Logs fetched by Wi-Fi after
rollback and verified against the originals by SHA-256.

Each rate has ten separate 100-impulse opens followed by one 800-impulse
open. CoreAudio buffer 32, channel 1 loop, load 0.1 on other outputs,
eight return channels available. Files use the sample rate in Hz and
open number or “loaded”. The I/O offset was 236 samples at 96 kHz and
222 samples at 88.2 kHz. All delays below exclude that offset.

- 96 kHz stayed at 668 for all 1,800 impulses. Host discontinuities 0/0.
  Playback fault -32 was reported at owner t=98.061 between the third
  stop (stop_slack at 97.761) and fourth start (flowing at 100.530).
  No CHANHOLE events.
- 88.2 kHz short-open modes were 748, 657, 748, 657, 657, 658, 749,
  657, 748 and 657. The first impulse of open 1 measured 740. Open 1
  reported one discontinuity each way and a 96-frame mapped return gap
  (CHANHOLE on channel 2, frame 1314987). The other opens had no
  discontinuities. Loaded measured 745 throughout with no further gaps.

These are bounded tests. They do not cover all 32 return channels.
