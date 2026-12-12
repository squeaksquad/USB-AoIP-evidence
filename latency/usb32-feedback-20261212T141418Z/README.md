# USB feedback interrupt test

Each compressed TSV is the CPU 0 tracefs event sequence from
`history/experiments/usb32/trace-irq.sh` with task names removed and
request tokens relabeled by order of appearance. Times are monotonic
microseconds. Entry and exit refer to individual shared USB IRQ handlers.
Giveback rows record endpoint, request ID, actual bytes, armed length
and signed status. Initial -61 on an endpoint can be normal. Look for
consecutive -61 during streaming. The trace has no USB frame number.
The corresponding trace.err contains the per-CPU ring statistics.

Control uses the original hb624 build. The owner log gives the full
arguments. The 50-impulse run uses channel 1, 32 CoreAudio frames and
load amplitude 0.1. The first long handler starts at 1910631909708 us.

Pair uses u_audio a1fcd6ab, otherwise the same hb624 and owner. The
first open (pair-test.json) has the trace. The five repeat files are
untraced. The feedback endpoint alternated between two request IDs.
The first -61 per endpoint precedes successful streaming. There were
no subsequent -61 in the pair trace. Pair each entry with its exit and
select handlers containing ep2in to compare maximum duration (216 us
control, 43 us pair). Neither trace contains the target frame numbers.

The trace dump began after five seconds of capture plus six seconds of
waiting, while the host was still open. The first open has nine groups
of mapped return gaps in channels 2–8 at 10.625–10.941 s after prime,
outside the trace window. All six JSON files report zero input/output
discontinuities. The per-channel owner log is needed to see those gaps.
