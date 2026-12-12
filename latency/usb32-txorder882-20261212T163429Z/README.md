# Inferno TX scheduling at 88.2 kHz

Five consecutive loaded opens per plugin, control first. 100 impulses
per open on channel 1, noise 0.1 on the other channels, CoreAudio 32,
eight-channel loop. No packet capture. Identical USB32 hb624 feedback
pair a1fcd6ab, owner dd87533a and direct routing. See the first two
owner log lines for hashes and arguments. Each Pulse JSON is a subset
of the read-only netaudio device list on en7 before that arm. All five
flows reported 1 ms at 88200. No per-packet deadline or drop counters.

Control c6b012ae open 1 had a 100-frame mapped return gap on channels
2–8 and host discontinuities 1/1. At t=30.1 the owner had counted two
outgoing zero runs and one return run. There is no per-event TX match.
Opens 2–5 had no further mapped gap or host discontinuity.

Candidate 15df5101 had all 500 impulses at 658 samples, no mapped
return gap and no host discontinuity. No TXORDER line survived owner
exit. The number of catch-up wakes is unknown. This short sequential
test cannot establish a fix for the earlier one-flow gap.
