# USB 32 x 32: close faults and the frame-number wrap (2026-12-14 UTC)

Owner e30b5639 direct with `--prime-anchor --tie-pitch --starve-floor 41`
(the installed wrapper's depths per rate), plugin c6b012ae, harness e14741c9,
CoreAudio 32 frames, channel 1, load 0.1, 20 impulses an open, 3 s pauses.
Gadget hb624 (32 x 32, 2 x 624) or hb16 (16 x 16 on the same modules), u_audio
cancel-only 0e914bed (D7B1E898), usb_f_uac2 9e62451d. A root tracefs instance
recorded every gadget giveback with status != 0 and froze at the first ALSA xrun.
Nothing installed; the service gadget and owner were restored after every batch
(48 kHz check ok each time).

Runners: `run.py` (first batch), `run2.py` (later batches: the root-owned
`/usr/local/sbin/usb-aoip-close-trace` with a NOPASSWD rule, installed by
`install-close-trace.sh` at 3d0353f6, so no password per batch; continues after
a playback fault; ssh falls back to eth0), `run3.py` (`FLOW_RATES`).
`usb-aoip-close-trace` here is a later version (2e521a20, adds a u_audio table:
cancel / close2 / close20) that is NOT installed: the second sudo timed out.

| dir | rate | gadget | opens | levels | faults (after open) | Mac stops > 200 ms |
|---|---|---|---|---|---|---|
| r48000 | 48 | 32 | 40 | 353 x9, 354 x30, 355 x1 | none | 0 |
| b2/r44100 | 44.1 | 32 | 11 | 347 | 11 (runner stopped) | close 11, 254.7 ms |
| b3/r96000 | 96 | 32 | 40 | 641-643, most opens start 8 low | 20, 37 | closes 20, 37 |
| b4/r88200 | 88.2 | 32 | 30 | 631-633, most start 8 low; open 30 at 654 | 16, 27 | closes 16, 27 |
| b6/r48000 | 48 | 16 | 20 | 353 x5, 354 x12, 355 x3 | 2 | close 2 |
| b7/r96000 | 96 | 16 | 20 | 680 x18 (679-681), 644 x2 (opens 11, 12) | none | 0 |
| b8/r44100 | 44.1 | 32 | 40 | 346 x5, 347 x32, 348 x3 | 38 | close 38 |

b6-failed* and b2's lost tail are runner faults (a 32-only channel check; Wi-Fi
SSH lost for ~40 s during the 48 kHz return, the wlan guard reconnected it).

## 1. The playback fault after a close is the delayed IN expiry burst

Seven slow Mac closes (performStopIO 252-263 ms), seven playback faults, each
after exactly that open; none in the other 194 closes, at every rate and at 16
channels too. b2's trace caught the fault: the Mac closed OUT at .688; 232 ms
later, with IN still enabled, dwc2 gave back 18 IN requests with -ENODATA in
16 us (480/576 bytes, 5-6 frames each at 44.1, ~99 frames), u_audio consumed
PCM for each, the 96-frame idle queue ran dry, xrun. This is the burst predicted
offline on 2026-12-13 (01:32 FOUND); cancel-only (0e914bed) does not touch it.
The owner re-primed within its 100 ms tick each time (rx_primes +1, no other
effect), so the fault is heard only by a reopen inside about a quarter second.

The IN close guard (history/experiments/usb32/uac2-in-close-6.18.34.patch)
silences exactly this. Built here at 20 ms instead of 2 ms
(uac2-in-close20-6.18.34.patch, u_audio 562792bd, srcversion BB768ABE7F31FED94A4600B,
~/usb-16x16-work/in-close20-v7YI6m): every burst seen comes over 230 ms after the
last good IN transfer, and 20 ms keeps a short real stall accounted as before.
test_in_close.py passes 16/16 on both thresholds (it now scales its times to the
patch's constant). Not yet run on hardware.

## 2. The 8-sample step at 88.2 / 96 kHz is dwc2 dropping two microframes at the frame-number wrap

At 96 kHz (b3) every open has one pair of ep1out -ENODATA (two OUT microframes,
24 frames of the Mac's output lost) and, within 6 us, a pair on ep3in. The pairs
are exactly 8.192 or 10.240 s apart (4 or 5 x 2.048 s, the 14-bit microframe
number's period; the residue is the 13 ppm clock offset the servo reports), so
each falls at the first frame-number wrap after the stream starts; the open's
step from 8 low to its level is at that moment (opens whose wrap came before
the first impulse read flat). At 48 kHz (one transaction a microframe) there is
no pair; at 16 channels / 96 kHz two pairs in 20 opens, on opens 11 and 12, the
two that read 644 instead of 680.

Cause, drivers/usb/dwc2/gadget.c dwc2_gadget_target_frame_elapsed() (6.18.34,
same in mainline): frame_overrun is true only while target_frame equals the
value it wrapped to. A target ahead of the bus that has wrapped to 1, 2 while
the bus is still at 16383 fails `current_frame >= target_frame` the wrong way
and its transfer is given back with -ENODATA; the requeue's catch-up then
collapses the lead, so only the first wrap of a stream pays. The 2 x 624 stream
runs two frames ahead and pays two microframes each way, every time.

Fix: history/experiments/usb32/dwc2-isoc-frame-wrap-6.18.34.patch compares
modulo the frame range ((current - target) & limit) < half the range, and keeps
TARGET_FRAME_INITIAL not elapsed. test_dwc2_wrap.py compiles both sides of the
hunk: the old check misjudges lead-1 targets at a wrap, the new one none, and
both agree on every (current, target) within 64 frames away from the wrap.
dwc2 is built into the Pi's kernel, so this needs a kernel build and boot:
operator's decision, not done.

## 4. The 20 ms IN close guard on hardware (2026-12-14, 11:26-12:11 UTC)

`close-trace` a519b34b installed (adds the u_audio table; log text only changed from 2e521a20), `run2.py ... hb624 close20`
(`close20.sh`; `c1-failed*` is the runner still expecting the cancel-only srcversion). u_audio 562792bd (BB768ABE), usb_f_uac2 9e62451d.

| dir | rate | opens | levels | faults | Mac stops > 50 ms | xruns in trace |
|---|---|---|---|---|---|---|
| c1/r96000 | 96 | 40 | 643 x27, 644 x11, 642 x2 | none | 3 (77-79 ms) | 0 |
| c2/r88200 | 88.2 | 40 | 631 x21, 632 x10, 630 x9 | none | 1 (255 ms) | 0 |
| c3/r44100 | 44.1 | 40 | 347 x31, 348 x8, 346 x1 | none | 0 | 0 |
| c4/r48000 | 48 | 40 | 354 x27, 355 x11, 353 x2 | none | 1 (260 ms) | 0 |

Two slow closes, no faults (with cancel-only: 7 of 7). c4's slow close gave the largest expiry burst yet: the four
IN requests requeued and expired 1,928 times in 1.4 ms (dwc2 walking the target frame up one interval at a time to
the bus frame, about 241 ms of microframes) before the endpoint was disabled; the guard sent silence for all of them
and nothing was consumed. Levels as with cancel-only. 88.2 had no +22 open in 40.

Tryboot of the dwc2 kernel: image and `kernel-dwc2wrap/scripts/tryboot-dwc2wrap.sh` (bc032697) staged in
`~/usb-16x16-work/dwc2wrap/` on the Pi; the root step was not run (1Password prompt timed out).

## 5. dwc2wrap tryboot (2026-12-14 12:18 UTC): hung, recovered by power cycle

The tryboot boot never answered (no ARP, Wi-Fi or USB for 30 min, no journal from it). Power cycle returned the
normal kernel, start check ok. Not located; needs a console. The [tryboot] block and image are still on /boot/firmware.

## 6. tryboot fixed; the dwc2 wrap fix on hardware (2026-12-14 13:05-13:40 UTC)

Cause of the hangs in section 5: in tryboot mode the bootloader reads `tryboot.txt` instead of `config.txt`; there was
none. A plain reboot worked (112 s). `scripts/tryboot-select.sh` v2 (7d22a380, root-owned as `/usr/local/sbin/usb-aoip-tryboot`,
NOPASSWD) writes `tryboot.txt` = config.txt + `[all] kernel= / initramfs / cmdline=cmdline_tryboot.txt` (cmdline marked
`usbaoip_tryboot=<which>`); config.txt untouched. `stock` tryboot came back in 113 s, then `dwc2wrap` in 112 s:
uname #2, build-id 87458bf4, installed u_audio 681145C2 / usb_f_uac2 3373101B, services active, start check ok.

On it, close20 hb624, 40 opens each (`dwc2wrap.sh`):

| dir | rate | levels (every open one level, 20 of 20 impulses) | faults | slow stops | xrun |
|---|---|---|---|---|---|
| d1/r96000 | 96 | 680 x22, 681 x16, 679 x2 | none | 0 | 0 |
| d2/r88200 | 88.2 | 663 x33, 664 x5, 662 x2 | none | 1 at 259 ms (+2 at 77-79 ms) | 0 |

Before (same modules, stock kernel, c1 / c2): 96 at 642-644 with most opens starting 8 low; 88.2 at 630-632, same.
With the fix no open has a second level, and 96 kHz / 32 channels reads 680, the same as the 16-channel control (b7).
So the 32-channel deficit (642 vs 680) was the wrap: the two microframes lost each way shortened the round trip by
~38 samples and left it to the wrap's phase. The 88.2 slow close (259 ms) gave a 1,928-giveback IN burst, absorbed
by close20 with no fault. The anchored owner's depths were tuned on the buggy kernel; with the fix the round trip at
96 / 88.2 is ~0.4 ms longer than those runs read, and may be worth retuning.
