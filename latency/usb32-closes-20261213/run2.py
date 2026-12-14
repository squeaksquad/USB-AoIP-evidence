# run2 (2026-12-13): run.py with the root-owned /usr/local/sbin/usb-aoip-close-trace MODE LIMIT (NOPASSWD, no 1Password),
# MODE hb624 (default) or hb16 (16 channels on the same modules). Usage: python3 run2.py OUTDIR RATE OPENS [MODE [UAUDIO]]; UAUDIO cancel|close2|close20 (2026-12-14)
# closes runner (2026-12-13): cancel-only-live's at one rate per invocation, OPENS opens, which also starts the
# root trace.sh itself over ssh (sudo password from 1Password on stdin, TRACE_LIMIT seconds), creates the done marker
# after the owner arm, fetches the trace, removes the start and done markers, and saves the Mac's stop log.
# --flow-trace at 48 and 96 kHz only. Usage: python3 run.py OUTDIR RATE OPENS
# cancel-only-live runner: anchor-close's with the cancel-only candidate u_audio (0e914bed, D7B1E89893344FAC5417B27)
# on hb624. The runner does not load the gadget: after the ready marker and the service stop it creates
# /tmp/anchorclose-start, and the root trace.sh loads hb624 with that u_audio and creates /tmp/anchorclose-loaded;
# the runner waits up to 35 s for it and checks the loaded srcversions. Rollback, status checks and the
# owner arm are as before. The operator creates /tmp/anchorclose-done and removes start and done.
# anchor-close runner: anchor3 with owner e30b5639 unchanged, 48 kHz only; up to twenty 20-impulse opens,
# each followed by a 3 s pause and a stop when the owner log shows playback_faults>0; no 800-impulse run.
# After the hb624 setup and before the candidate, requires the marker /tmp/anchorclose-ready (set by a separate
# root helper that enables /sys/kernel/tracing/instances/anchorclose/tracing_on); this runner manages no trace.
# Refuses to overwrite: output files are opened exclusively, the rate directory must be new.
# anchor3 runner: anchor2 with owner e30b5639 (correction timed from wake starts); --flow-trace at 48 and 96 kHz.
# anchor2 runner: the anchor runner with owner 329d277f (return remainder correction); --flow-trace at 48 kHz only (/dev/shm room).
# anchor runner: fblow run.py with owner 01ee5956 (--prime-anchor), the plain hb624 gadget (no feedback pair), 48 / 44.1 / 96 kHz.
# fb-lowrates runner: feedback pair a1fcd6ab on hb624 at 48 and 44.1 kHz, owner eba27765 with
# --tie-pitch --starve-floor 41 and the installed wrapper's depths (as rate32.sh), installed plugin;
# ten 100-impulse opens and one 800-impulse run per rate, harness e14741c9.
# startio runner: default882's with four sessions of six 20-impulse opens (first open, five later).
# default882 runner: span882's run.py with the repository's app e14741c9 and one arm, no reserve flag.
# span882 runner: six first opens at 88.2 kHz, --lead-in-ms 750 --trace-impulse-timing,
# reserve off/on alternating. Derived from /private/tmp/mark882.j5w487/control/run.py:
# same owner, plugin, options, settle times and order. Differences: the gadget is started
# by the passwordless /usr/local/sbin/setup-usb-aoip-32-fb (93d34662, identical to
# mark882's wrapped setup text) instead of `sudo -n /bin/bash -c`; all arms in one
# script; owner logs cannot be removed from /dev/shm (root-owned, no general sudo), so
# they are copied to ~/usb-16x16-work/owner-startio/ and left in place.
# Run from the repository root: python3 SCRATCH/span882/run.py OUTDIR
import subprocess as sp, time, pathlib, shlex, datetime, json, collections, gzip, sys, re, hashlib, tempfile
P = pathlib.Path
D = P(__file__).parent
ROOT = P(sys.argv[1])
ROOT.mkdir(parents=True, exist_ok=True)
BIN = 'tools/latency-harness/.build/USB16x16 Latency.app/Contents/MacOS/usb16x16-latency'
SETRATE = '/private/tmp/claude-501/-Users-bryandimaio-Development-USB-AoIP/feadee1d-f0fe-477a-adab-25ce4bb83f7c/scratchpad/setrate'
OWNER = '~/usb-16x16-work/dante-mode/owner/usb16x16-dante-owner-anchor3'
MATCH = 'history/experiments/usb32/chanhole-match.py'
RATES = [int(sys.argv[2])]
OPENS, IMPULSES = int(sys.argv[3]), 20
MODE = sys.argv[4] if len(sys.argv) > 4 else 'hb624'
WIDTH = 16 if MODE == 'hb16' else 32
DEVICE = 'USB-AoIP HB16' if MODE == 'hb16' else 'USB-AoIP 32'
UAUDIO = sys.argv[5] if len(sys.argv) > 5 else 'cancel'
assert UAUDIO in ('cancel', 'close2', 'close20')
TRACE_LIMIT = OPENS * 20 + 300
PI_DIR = '~/usb-16x16-work/closes'
READY = '/tmp/anchorclose-ready'
START = '/tmp/anchorclose-start'
LOADED = '/tmp/anchorclose-loaded'
DONE = '/tmp/anchorclose-done'


def start_trace(rate):
    tag = 'trace-%d-%s' % (rate, datetime.datetime.now(datetime.timezone.utc).strftime('%H%M%S'))
    cmd = ('ssh -o BatchMode=yes -o HostKeyAlias=audio-dev.local bdimaio@169.254.92.97 %s' % shlex.quote(
               'cd %s && sudo -n /usr/local/sbin/usb-aoip-close-trace %s %d %s > %s.txt.gz 2> %s.err' % (PI_DIR, MODE, TRACE_LIMIT, UAUDIO, tag, tag)))
    p = sp.Popen(cmd, shell=True)
    for _ in range(60):
        if ssh('test -d ' + READY + ' && echo yes || echo no', 10) == 'yes': return p, tag
        if p.poll() is not None: break
        time.sleep(1)
    raise RuntimeError('trace did not become ready: ' + ssh('cat %s/%s.err' % (PI_DIR, tag)))


def finish_trace(p, tag, out):
    ssh('mkdir -p ' + DONE)
    p.wait(timeout=120)
    say('trace', ssh('cat %s/%s.err' % (PI_DIR, tag))[-900:])
    data = sp.check_output(['ssh', '-o', 'BatchMode=yes', '-o', 'HostKeyAlias=audio-dev.local', 'bdimaio@192.168.1.201',
                            'cat %s/%s.txt.gz' % (PI_DIR, tag)], timeout=120)
    gzip.decompress(data)
    wx(out / 'trace.txt.gz', data)
    wx(out / 'trace-status.txt', ssh('cat %s/%s.err' % (PI_DIR, tag)) + '\n')
    ssh('rmdir ' + START + ' ' + DONE)
U_AUDIO_SRCVERSION = {'cancel': 'D7B1E89893344FAC5417B27', 'close2': '3D6B6A9BAEFF58124430D45', 'close20': 'BB768ABE7F31FED94A4600B'}[UAUDIO]
F_UAC2_SRCVERSION = '13D601B32A9DDD7D20A3C8B'  # hb624's usb_f_uac2 (9e62451d)
INSTALLED_STATUS = ['usb_f_uac2 loaded: the installed one (3373101B95DBCD81E04F33F)',
                    'u_audio loaded: 681145C2E4636CAF77983DE (installed 681145C2E4636CAF77983DE',
                    'installed files: usb_f_uac2 505c6ad0 (pinned 505c6ad0) u_audio ed539ca8 (pinned ed539ca8)',
                    'usb16x16-dante=active usb16x16-dante-candidate=inactive']


def wx(f, data):  # never overwrite
    with open(f, 'xb' if isinstance(data, bytes) else 'x') as h: h.write(data)


def say(*msg): print(datetime.datetime.now(datetime.timezone.utc).isoformat(), *msg, flush=True)


def call(args, timeout=60):
    r = sp.run(args, stdout=sp.PIPE, stderr=sp.STDOUT, text=True, timeout=timeout)
    if r.returncode: raise RuntimeError(r.stdout[-1200:])
    return r.stdout.strip()


def ssh(cmd, timeout=60):  # Wi-Fi management path; eth0 (169.254.92.97) when Wi-Fi does not answer
    for attempt, host in enumerate(['192.168.1.201', '192.168.1.201', '169.254.92.97']):
        try:
            return call(['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=5', '-o', 'HostKeyAlias=audio-dev.local',
                         'bdimaio@' + host, cmd], timeout)
        except RuntimeError as e:
            if 'ssh: connect to host' not in str(e) or attempt == 2: raise
            say('ssh retry via', host, str(e)[-120:]); time.sleep(5)


def check(rate):
    time.sleep(5)
    s = ''
    for _ in range(70):
        s = ssh('cat /run/usb16x16-dante-startcheck/status')
        if 'state=ok' in s and abs(int(s.split('rate=')[1].split()[0]) - rate / 8) < 60:
            say(s)
            if 'restarts=0 ' not in s + ' ': raise RuntimeError('restarts > 0: ' + s)
            return
        time.sleep(2)
    raise RuntimeError(s)


def sync(rate, out):
    args = [str(P.home() / 'Development/Dante Switcher/.build/arm64-apple-macosx/debug/dante-sync'),
            'sync', '--rate', str(rate), '--interface', 'en7']
    if rate > 48000: args += ['--allow-band-up']
    if rate == 88200: args += ['--usb882-settle', '10']
    say('switch', rate)
    r = call(args, 100); wx(out / f'sync-{rate}.txt', r); say(r.splitlines()[-1]); check(rate)


def restore():
    say('rollback')
    say(ssh('sudo -n /usr/local/sbin/usb16x16-dante-candidate stop; sleep 2; '
            '{ sudo -n /usr/local/sbin/setup-usb-aoip-32 rollback || { echo OLD-ROLLBACK-REFUSED; '
            'sudo -n /usr/local/sbin/setup-usb-aoip-32 rollback; }; } && sudo -n systemctl start usb16x16-dante; date -u'))


def inventory(label, out, rate):
    r = sp.run([str(P.home() / '.venvs/netaudio/bin/netaudio'), '--timeout', '3', '--interface', 'en7', '-j', 'device', 'list'],
               capture_output=True, text=True, timeout=55, check=True)
    v = json.loads(r.stdout)['dante']['FF-PULSE-16-DX.local.']
    d = {k: v[k] for k in ['sample_rate_hz', 'configured_latency_ms', 'active_latency_ms', 'receiver_flow_completeness', 'receiver_flow_latency_ns']}
    d['flows'] = [{k: f[k] for k in ('flow_number', 'destination_user_datagram_port', 'latency_nanoseconds', 'sample_rate', 'local_receiver_channel_count', 'status_code')} for f in v['receiver_flows']]
    wx(out / (label + '-pulse.json'), json.dumps(d, indent=2) + '\n')
    say(label, d['sample_rate_hz'], d['active_latency_ms'], [(f['destination_user_datagram_port'], f['latency_nanoseconds']) for f in d['flows']])
    assert d['sample_rate_hz'] == rate and d['receiver_flow_completeness'] == 'complete' and len(d['flows']) >= 4



ARGS_CMD = r"""/usr/local/libexec/usb16x16-dante/usb16x16-dante-start --print | tail -n +2 | awk '
      skip>0 {skip--; next}
      /^--(rate-request-file|meter-file|dsp-preset|dsp-live-file|dsp-live-status|ppm-file)$/ {skip=1; next}
      /^--log-every$/ {skip=1; next}
      /^--seconds$/ {skip=1; next}
      {print}' | tr '\n' ' '"""


def measure(f, impulses):
    cmd = [BIN, 'measure', '--trace-impulse-timing', '--device', DEVICE, '--buffer-frames', '32', '--input-channel', '1',
           '--output-channel', '1', '--impulses', str(impulses), '--other-channel-load-amplitude', '0.1', '--maximum-lag-ms', '200', '--output', str(f)]
    if f.exists(): raise RuntimeError('exists: %s' % f)
    say('start', f.name)
    call(cmd, 600)
    d = json.loads(f.read_text()); c = d['correlation']
    say(f.name, collections.Counter(c['perImpulseDelaySamples']).most_common(5), c['score'], d['inputDiscontinuities'], d['outputDiscontinuities'])
    if c['score'] < 0.5: raise RuntimeError('poor return')


def arm(prefix, rate, out, owner, st, args):
    log = None; summary = ''
    try:
        r = ssh('M=~/usb-16x16-work/owner-usb32-src/maps; sudo -n /usr/local/sbin/usb16x16-dante-candidate start ' + OWNER
                + ' --log-every 10 --tie-pitch --starve-floor 41 ' + ('--flow-trace ' if rate in (48000, 96000) else '') + '--event-trace --chan-holes 8 --prime-anchor ' + args
                + (' --usb-channels 32 --dante-tx-file /tx-identity --usb-return-file /ret-identity' if WIDTH == 32 else ''))
        log = r.split()[-1]; assert log.startswith('/dev/shm/dante-owner-'); say(log)
        st['log'] = log
        time.sleep(12)
        say(ssh("grep 'USBOPEN .*rate=%d.*host_rate=match' " % rate + shlex.quote(log) + (" | grep 'channels=32'" if WIDTH == 32 else " | grep -v 'channels='")))
        start = ssh("head -1 " + log); say(start)
        assert "owner=" + owner in start
        inventory(prefix, out, rate)
        time.sleep(3)
        st['t0'] = datetime.datetime.now()
        for k in range(1, OPENS + 1):
            measure(out / (prefix + '-%d.json' % k), IMPULSES)
            st['t1'] = datetime.datetime.now()
            time.sleep(3)
            pf = ssh("grep -o 'playback_faults=[0-9]*' " + log + " | tail -1 | cut -d= -f2") or '0'
            say('open', k, 'playback_faults', pf)
            if int(pf) > st.get('faults', 0):
                st['faults'] = int(pf); st.setdefault('fault_opens', []).append(k); say('FAULT', pf, 'after open', k, '(continuing)')
        anomalies = ssh("grep -E '^CHANHOLE|xrun|playback error|capture error' " + log + " | grep -v 'xrun[s]*=0' | tail -6")
        if anomalies: say(anomalies[:900])
    finally:
        ssh('sudo -n /usr/local/sbin/usb16x16-dante-candidate stop; sleep 2')
        if log:
            summary = ssh("grep -E '^USBSUMMARY|^SUMMARY' " + log)
            say(summary)
    assert "exit=0 " in summary, "shutdown gate failed"

def after(prefix, out, st):
    log = st.get('log')
    if log:
        data = sp.check_output(['ssh', '-o', 'BatchMode=yes', '-o', 'HostKeyAlias=audio-dev.local', 'bdimaio@192.168.1.201', 'gzip -1c ' + shlex.quote(log)], timeout=90)
        raw = gzip.decompress(data)
        digest = hashlib.sha256(raw).hexdigest()
        assert ssh('sha256sum ' + log).split()[0] == digest
        wx(out / (prefix + '-owner.log.gz'), data)
        say(prefix, digest)
        ssh('set -e; mkdir -p ~/usb-16x16-work/owner-closes; cd ~/usb-16x16-work/owner-closes; test ! -e ' + P(log).name
            + '; cp -n ' + log + ' .; cmp ' + log + ' ' + P(log).name)
        with tempfile.NamedTemporaryFile(suffix='.log') as tf:
            tf.write(raw); tf.flush()
            m = sp.run(['python3', MATCH, tf.name, '--len-tol', '0', '--frame-tol', '0'], capture_output=True, text=True)
            wx(out / 'match.txt', m.stdout + m.stderr)
            say('match', (m.stdout + m.stderr).strip()[:600])
    if st.get('t0'):
        fmt = '%Y-%m-%d %H:%M:%S'
        a = (st['t0'] - datetime.timedelta(seconds=2)).strftime(fmt)
        b = (st.get('t1') or st['t0'] + datetime.timedelta(seconds=60)) + datetime.timedelta(seconds=2)
        r = sp.run(['/usr/bin/log', 'show', '--style', 'compact', '--start', a, '--end', b.strftime(fmt), '--predicate',
                    'process == "coreaudiod" AND ((eventMessage CONTAINS "IOWorkLoopInit" AND eventMessage CONTAINS "USB-AoIP") OR eventMessage CONTAINS "Audio IO Overload thread" OR eventMessage CONTAINS "Overload possibly")'],
                   capture_output=True, text=True, timeout=120)
        wx(out / 'coreaudio.txt', r.stdout)
        r2 = sp.run(['/usr/bin/log', 'show', '--style', 'compact', '--start', a, '--end', b.strftime(fmt), '--predicate',
                     '(process == "usbaudiod" AND (eventMessage CONTAINS "performStopIO" OR eventMessage CONTAINS "AUAInputTransferManager deinit")) OR (eventMessage CONTAINS "abortGated" AND eventMessage CONTAINS "USB-AoIP")'],
                    capture_output=True, text=True, timeout=180)
        wx(out / 'mac-stop.txt', r2.stdout)
        slow = [l for l in r2.stdout.splitlines() if '<- ' in l and 'performStopIO [' in l and int(l.split('[')[-1].split()[0]) > 50000]
        say('slow stops (>50 ms):', len(slow), slow[:5])
        say('coreaudio', r.stdout.strip()[-700:])



owner = ssh("sha256sum " + OWNER)[:8]
assert owner == 'e30b5639', owner
for rate in RATES:
    name = 'r%d' % rate
    out = ROOT / name; out.mkdir()  # refuses an existing directory
    print(out, flush=True)
    shm = int(ssh("df --output=pcent /dev/shm | tail -1").strip().rstrip('%'))
    say('/dev/shm', shm, '%')
    if shm > 85: raise SystemExit('/dev/shm over 85%')
    st = {}
    check(48000)
    try:
        if rate != 48000: sync(rate, out)
        try:
            args = ssh(ARGS_CMD); say('owner args:', args)
            assert ('--rate %d' % rate) in args or rate == 48000, args
            tp, ttag = start_trace(rate); st['trace'] = (tp, ttag)
            say('trace ready marker', READY, ttag)
            say('stop service')
            say(ssh('set -e; sudo -n systemctl stop usb16x16-dante; date -u; mkdir ' + START + '; date -u'))  # mkdir refuses an existing start
            deadline = time.monotonic() + 35
            while ssh('test -d ' + LOADED + ' && echo yes || echo no', 10) != 'yes':
                if time.monotonic() >= deadline: raise RuntimeError('not loaded: %s missing after 35 s' % LOADED)
                time.sleep(1)
            mods = ssh('cat /sys/module/u_audio/srcversion /sys/module/usb_f_uac2/srcversion').split()
            say('loaded', LOADED, mods)
            if mods != [U_AUDIO_SRCVERSION, F_UAC2_SRCVERSION]: raise RuntimeError('wrong modules loaded: %s' % mods)
            for i in range(10):
                try:
                    result = call([SETRATE, DEVICE, str(rate)])
                    if 'status=0' in result and str(rate) in result: break
                except RuntimeError: pass
                time.sleep(1)
            else: raise RuntimeError('no rate match')
            time.sleep(11)
            arm(name, rate, out, owner, st, args)
        finally:
            if 'trace' in st:
                try: finish_trace(*st['trace'], out)
                except Exception as e: say('TRACE FETCH FAILED', e)
            restore()
        check(rate)
    finally:
        if rate != 48000: sync(48000, out)
        status = ssh('/usr/local/sbin/setup-usb-aoip-32 status'); say(status)
        for s_ in INSTALLED_STATUS:
            if s_ not in status: raise RuntimeError('installed state not back: ' + s_)
        after(name, out, st)
        say(name, 'done', 'all %d opens' % OPENS, 'playback faults after opens', st.get('fault_opens', []))
say('COMPLETE')
