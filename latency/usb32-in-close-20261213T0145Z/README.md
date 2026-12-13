# USB32 experimental playback close guard

Build and offline test evidence only. The 20-open trace in
[the preceding investigation](../usb32-anchor-close-20261213/README.md)
used the original module. It did not reproduce the two historical faults.

## Why guard expiries separately from cancellations?

The observed four zero-byte IN cancellations at 48 kHz can spend 24
frames. They cannot exhaust a freshly primed 96-frame queue by themselves.
In the Pi 6.18.34 source, drivers/usb/dwc2/gadget.c:3014 in
dwc2_gadget_handle_nak can give back elapsed IN targets in a loop.
Each giveback can cause u_audio to consume another packet of playback.
The guard addresses this possible burst. Whether it occurred on either
faulting close remains unknown.

prior-expiries.txt retains all three ep3in -ENODATA events in the
previous trace ring with neighboring IN givebacks. The two at close
followed successful transfers by 209 and 215 microseconds. The other
was the first giveback on a new endpoint start. None would meet a
2 ms test measured from a success in the current endpoint lifetime.

## Limits

Two milliseconds is 16 high-speed microframes, the target queue time
at 48 and 96 kHz. It is a heuristic. A genuine midstream transport stall
can also cross it. Silent packets on resumption may be audible. Validation
needs a delayed Mac stop, a trace of the IN completion statuses, ALSA
fault counts, and a check of subsequent starts and steady audio. A run
with only fast closes cannot establish that the intermittent fault is gone.

## Reproducing the base

The Pi's clean 6.18.34 u_audio.c matches kernel/dkms/upstream.sha256
(ab0e4719). Applying just the u_audio.c hunks from rate-report,
rate-request and high-bandwidth-624 in that order reproduces the Pi's
staged highband624 source byte for byte (7120b26e). baseline-tests.txt
is the existing test_out_rate.py suite run with OUT_RATE_BASE set to
that staged source. The active-rate patch itself is absent here.

## Candidate and checks

On a fresh copy of highband624 with only the six inputs listed in
base.txt, apply uac2-in-close-6.18.34.patch with patch -F0 -p5, then
run `nice -n 19 make -j1 -C /lib/modules/$(uname -r)/build M="$PWD" modules`.
The first strict apply rejected an uneven context hunk. After balancing
the context and restoring the base, strict apply passed. build.txt records
the final patch, source and module hashes. usb_f_uac2.ko matched hb624
byte for byte. No modules loaded or installed for the test.

Run test_in_close.py with IN_CLOSE_BASE pointing to the original hb624
u_audio.c. All 16 tests ran. delayed-close.txt is an additional synthetic
check using Completion.both at each rate, with the following fixture input
after endpoint start (timestamps in ns).

    I 0 0
    I -61 215000
    T 0
    T 1
    I -61 235000000    (16 times at 48/96, 18 at 44.1/88.2)
    I -104 235001000   (four times)
    I 0 236000000

Base consumption sums the expired packets' synthesized lengths divided
by 96 bytes per frame. The patched pointer and period count stayed at
zero throughout the burst, each expiry queued silence, the cancellation
group left the pointer unchanged and the next success copied PCM again.
The fixture checks callback behavior with stand-ins. It does not run ALSA
xrun detection or establish the timing or status of the historical faults.
