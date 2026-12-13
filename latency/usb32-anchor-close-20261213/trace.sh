#!/bin/bash
# Bounded gadget-close trace in an isolated tracefs instance.
# Run as root. Writes the instance trace, gzipped, to stdout; diagnostics to stderr.
#   sudo ./trace.sh > trace.txt.gz
# Setup done:  /tmp/anchorclose-ready is created.
# Stop:        any user creates /tmp/anchorclose-done, or 420 s pass.
# A first ALSA xrun (kprobe snd_pcm:__snd_pcm_xrun) stops this instance only.
# Global trace state is untouched except one own kprobe, added and removed.
# Nothing is probed in u_audio, so it stays unloadable.
set -eu

T=/sys/kernel/tracing
NAME=anchorclose
I=$T/instances/$NAME
GRP=anchorclose_$$
KP="$GRP/xrun"
READY=/tmp/anchorclose-ready
DONE=/tmp/anchorclose-done
LIMIT=420
EVENTS="gadget/usb_gadget_giveback_request gadget/usb_ep_dequeue gadget/usb_ep_disable"

log() { echo "trace.sh: $*" >&2; }
die() { log "$*"; exit 1; }

[ "$(id -u)" -eq 0 ] || die "must run as root"
[ -d "$T/instances" ] || die "$T/instances missing (tracefs not mounted?)"
[ ! -e "$I" ] || die "instance $I exists; refusing"
[ ! -e "$READY" ] || die "$READY exists; remove it first"
[ ! -e "$DONE" ] || die "$DONE exists; remove it first"
for e in $EVENTS; do [ -d "$T/events/$e" ] || die "event $e missing"; done
grep -q "^[pr]:$GRP/" "$T/kprobe_events" && die "kprobe group $GRP exists; refusing"

made_inst=0 made_kp=0 made_ready=0
cleanup() {
  set +e
  if [ "$made_inst" = 1 ]; then
    echo 0 > "$I/tracing_on"
    if [ "$made_kp" = 1 ] && [ -d "$I/events/$KP" ]; then
      echo '!traceoff:1' > "$I/events/$KP/trigger" 2>/dev/null
      echo 0 > "$I/events/$KP/enable"
    fi
    for e in $EVENTS; do echo 0 > "$I/events/$e/enable"; done
    rmdir "$I" || log "could not remove $I"
  fi
  if [ "$made_kp" = 1 ]; then
    echo "-:$KP" >> "$T/kprobe_events" || log "could not remove kprobe $KP"
  fi
  [ "$made_ready" = 1 ] && rmdir "$READY" 2>/dev/null
}
trap cleanup EXIT
trap 'exit 130' INT TERM

mkdir "$I"; made_inst=1
echo 0 > "$I/tracing_on"
echo 8192 > "$I/buffer_size_kb"
echo mono > "$I/trace_clock"
echo "p:$KP snd_pcm:__snd_pcm_xrun" >> "$T/kprobe_events"; made_kp=1
for e in $EVENTS; do echo 1 > "$I/events/$e/enable"; done
echo 1 > "$I/events/$KP/enable"
echo 'traceoff:1' > "$I/events/$KP/trigger"
: > "$I/trace"
echo 1 > "$I/tracing_on"

mkdir "$READY"; made_ready=1
log "ready: instance $NAME, kprobe $KP, waiting for $DONE or ${LIMIT}s"

SECONDS=0
while [ ! -e "$DONE" ] && [ "$SECONDS" -lt "$LIMIT" ]; do sleep 0.2; done
if [ -e "$DONE" ]; then log "done marker after ${SECONDS}s"; else log "timeout after ${SECONDS}s"; fi

on=$(cat "$I/tracing_on")
echo 0 > "$I/tracing_on"
[ "$on" = 0 ] && log "instance was already off: xrun trigger fired"
grep -h . "$I"/per_cpu/cpu*/stats 2>/dev/null | grep -E '^(overrun|dropped)' | sort | uniq -c >&2 || true
gzip -c < "$I/trace"
log "trace written"
