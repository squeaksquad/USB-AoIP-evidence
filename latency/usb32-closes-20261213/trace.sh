#!/bin/bash
# Bounded gadget-close trace in an isolated tracefs instance, which also loads the
# cancel-only candidate u_audio (0e914bed) by the installed hb624 loader, changed in memory.
# Run as root. Writes the instance trace, gzipped, to stdout; diagnostics to stderr.
#   sudo ./trace.sh > trace.txt.gz
# Giveback events are filtered to status != 0, so error completions of every close are kept.
# Setup done:  /tmp/anchorclose-ready is created.
# Load:        the runner creates /tmp/anchorclose-start (within 90 s); this script then runs
#              setup-usb-aoip-32 (verified fccccc8f) with only the hb624 stanza's STAGING and
#              candidate u_audio changed, as `bash -s -- start hb624 4`, and creates
#              /tmp/anchorclose-loaded on success. ready and loaded are removed on exit;
#              start and done are left for the operator.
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
START=/tmp/anchorclose-start
LOADED=/tmp/anchorclose-loaded
START_LIMIT=90
LIMIT=${TRACE_LIMIT:-420}
LOADER=/usr/local/sbin/setup-usb-aoip-32
LOADER_SHA=fccccc8f164f6363f172b0d8d7d36d2910cbe883d316d1d136e14e7e9c32952e
NEW_STAGING=/home/bdimaio/usb-16x16-work/in-cancel-kOkzVZ
NEW_U_AUDIO=0e914bedf709cd1f27fcfcb5591b63e49ee8a324a81de94faccb914bbe0d35a3
NEW_U_AUDIO_SRCVERSION=D7B1E89893344FAC5417B27
GIVEBACK=gadget/usb_gadget_giveback_request
EVENTS="gadget/usb_gadget_giveback_request gadget/usb_ep_dequeue gadget/usb_ep_disable"

log() { echo "trace.sh: $*" >&2; }
die() { log "$*"; exit 1; }

[ "$(id -u)" -eq 0 ] || die "must run as root"
[ -d "$T/instances" ] || die "$T/instances missing (tracefs not mounted?)"
[ ! -e "$I" ] || die "instance $I exists; refusing"
[ ! -e "$READY" ] || die "$READY exists; remove it first"
[ ! -e "$DONE" ] || die "$DONE exists; remove it first"
[ ! -e "$START" ] || die "$START exists; remove it first"
[ ! -e "$LOADED" ] || die "$LOADED exists; remove it first"
for e in $EVENTS; do [ -d "$T/events/$e" ] || die "event $e missing"; done
grep -q "^[pr]:$GRP/" "$T/kprobe_events" && die "kprobe group $GRP exists; refusing"

# The loader, read once into memory (bytes kept, trailing newline included), hash-checked,
# and changed only in the hb624 stanza: STAGING, CANDIDATE_U_AUDIO, CANDIDATE_U_AUDIO_SRCVERSION.
[ -f "$LOADER" ] || die "$LOADER missing"
ORIG=$(cat "$LOADER"; echo x); ORIG=${ORIG%x}
[ "$(printf %s "$ORIG" | sha256sum | cut -d' ' -f1)" = "$LOADER_SHA" ] || die "$LOADER is not ${LOADER_SHA:0:8}"
MOD=$(printf %s "$ORIG" | sed "/^\t\thb624)\$/,/^\t\t\t;;\$/{
s|^\t\t\tSTAGING=.*|\t\t\tSTAGING=$NEW_STAGING|
s|^\t\t\tCANDIDATE_U_AUDIO=.*|\t\t\tCANDIDATE_U_AUDIO=$NEW_U_AUDIO|
s|^\t\t\tCANDIDATE_U_AUDIO_SRCVERSION=.*|\t\t\tCANDIDATE_U_AUDIO_SRCVERSION=$NEW_U_AUDIO_SRCVERSION|
}"; echo x); MOD=${MOD%x}
changed=$(diff <(printf %s "$ORIG") <(printf %s "$MOD") | grep -c '^[<>]' || true)
[ "$changed" = 6 ] || die "loader change touched $changed diff lines, expected 6 (3 lines)"
for v in "STAGING=$NEW_STAGING" "CANDIDATE_U_AUDIO=$NEW_U_AUDIO" "CANDIDATE_U_AUDIO_SRCVERSION=$NEW_U_AUDIO_SRCVERSION"; do
  [ "$(printf %s "$MOD" | grep -cxF "$(printf '\t\t\t')$v")" = 1 ] || die "loader change: $v not present once"
done
log "loader ${LOADER_SHA:0:8} changed in memory: hb624 -> $NEW_STAGING, u_audio ${NEW_U_AUDIO:0:8} $NEW_U_AUDIO_SRCVERSION"

made_inst=0 made_kp=0 made_ready=0 made_loaded=0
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
  [ "$made_loaded" = 1 ] && rmdir "$LOADED" 2>/dev/null
  [ "$made_ready" = 1 ] && rmdir "$READY" 2>/dev/null
}
trap cleanup EXIT
trap 'exit 130' INT TERM

mkdir "$I"; made_inst=1
echo 0 > "$I/tracing_on"
echo 8192 > "$I/buffer_size_kb"
echo mono > "$I/trace_clock"
echo "p:$KP snd_pcm:__snd_pcm_xrun" >> "$T/kprobe_events"; made_kp=1
echo 'status != 0' > "$I/events/$GIVEBACK/filter"
for e in $EVENTS; do echo 1 > "$I/events/$e/enable"; done
echo 1 > "$I/events/$KP/enable"
echo 'traceoff:1' > "$I/events/$KP/trigger"
: > "$I/trace"
echo 1 > "$I/tracing_on"

mkdir "$READY"; made_ready=1
log "ready: instance $NAME, kprobe $KP, giveback filter '$(cat "$I/events/$GIVEBACK/filter")', waiting ${START_LIMIT}s for $START"

SECONDS=0
while [ ! -e "$START" ] && [ "$SECONDS" -lt "$START_LIMIT" ]; do sleep 0.2; done
[ -e "$START" ] || die "no $START after ${SECONDS}s; nothing loaded"
log "start marker after ${SECONDS}s; loading hb624 with the cancel-only u_audio"
[ "$(sha256sum "$LOADER" | cut -d' ' -f1)" = "$LOADER_SHA" ] || die "$LOADER changed since it was read; nothing loaded"
if printf %s "$MOD" | bash -s -- start hb624 4 >&2; then
  mkdir "$LOADED"; made_loaded=1
  log "loaded: u_audio $(cat /sys/module/u_audio/srcversion) usb_f_uac2 $(cat /sys/module/usb_f_uac2/srcversion)"
else
  log "loader failed (exit $?); no $LOADED; the trace is kept"
fi
log "waiting for $DONE or ${LIMIT}s"

SECONDS=0
while [ ! -e "$DONE" ] && [ "$SECONDS" -lt "$LIMIT" ]; do sleep 0.2; done
if [ -e "$DONE" ]; then log "done marker after ${SECONDS}s"; else log "timeout after ${SECONDS}s"; fi

on=$(cat "$I/tracing_on")
echo 0 > "$I/tracing_on"
[ "$on" = 0 ] && log "instance was already off: xrun trigger fired"
grep -h . "$I"/per_cpu/cpu*/stats 2>/dev/null | grep -E '^(overrun|dropped)' | sort | uniq -c >&2 || true
cat "$I/trace" | gzip -c
log "trace written"
