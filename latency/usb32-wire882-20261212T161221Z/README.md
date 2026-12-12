# 88.2 kHz Dante return gap, 2026-12-12

The Pi captured good outgoing audio and received 32 frames of zeros in
its place on loop channels 2–4. Channels 5–8 returned intact. This
localizes the event to the path between the Pi's outgoing and incoming
packet capture points. It does not establish which device lost or
discarded the audio.

## Timing

The event on open 5 was 18.732 s after prime. The owner reported
CHANHOLE at wall 1797092194.680243, frame 12988952. The corresponding
zero samples arrive in both return flows at Dante stamp 4397264+3220,
first packet capture time 1797092194.678294. There were no timestamp
breaks on any of the six flows in the retained 2.85 seconds or kernel
capture drops. Host discontinuities and owner PCM faults were zero.

The seven noise channels match at a return offset of 128 frames. At TX
stamp 4397264+3092, the two relevant 32-frame packets were as follows.
Timing is relative to the median of packet time minus Dante sample
position / 88200, separately for each flow.

| TX source port | Loop channels checked | Pi TX time, fractional second | Late vs median | Result |
|---|---|---|---|---|
| 49300 | 5–8 | .677536 | 371.3 µs | Exact return |
| 53000 | 2–4 | .677726 | 555.5 µs | 32 zeros per channel |

All four outgoing flows had their latest relative send time at this stamp.
The affected packet contained nonzero samples in all 96 loaded positions.
The first channel carries occasional impulses and was silent here. Adjacent
256 frames on each side match on all seven noise channels. The offset
never stepped. This pattern is consistent with a missed receive deadline.
A Pi TX capture precedes physical transmission, so neither switch loss
nor device-side handling can be distinguished here. Capture overhead is
also possible. The previous gaps on all seven channels had no capture.

## Replay

Run from the main checkout with the local, gitignored combined.pcap.
The original ring order by packet time was 2, 3, 0, 1. Only the first
file's global header is retained. Raw files and the original owner log
are also in ~/usb-16x16-work/wire882-RfxqGa/ on audio-dev.

- Run timing.py in this directory with Python 3 from the main checkout.
  It uses the recorded event's ports, timestamp and channel mapping.
- Run tools/analysis/channel-zeros.py on combined.pcap with
  `--rate 88200 --min 16` for channels.txt.
- offsets.txt used outputs/latency/ip96-catch-pcap_offsets.py with
  RATE set to 88200 on a temporary copy, Pi 169.254.92.97.
- The first series in ../usb32-wire882-20261212T160437Z had six clean
  opens. Its retained 4.8 seconds had a 127-frame return offset.
  The two shorter zero runs reported there on channel 1 are the leading
  silence of the impulse channel at the capture boundary.
