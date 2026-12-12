# default882 runner: span882's run.py with the repository's app e14741c9 and one arm, no reserve flag.
# span882 runner: six first opens at 88.2 kHz, --lead-in-ms 750 --trace-impulse-timing,
# reserve off/on alternating. Derived from /private/tmp/mark882.j5w487/control/run.py:
# same owner, plugin, options, settle times and order. Differences: the gadget is started
# by the passwordless /usr/local/sbin/setup-usb-aoip-32-fb (93d34662, identical to
# mark882's wrapped setup text) instead of `sudo -n /bin/bash -c`; all arms in one
# script; owner logs cannot be removed from /dev/shm (root-owned, no general sudo), so
# they are copied to ~/usb-16x16-work/owner-span882/ and left in place.
# Run from the repository root: python3 SCRATCH/span882/run.py OUTDIR
import subprocess as sp, time, pathlib, shlex, datetime, json, collections, gzip, sys, re, hashlib, tempfile
P = pathlib.Path
D = P(__file__).parent
ROOT = P(sys.argv[1])
ROOT.mkdir(parents=True)
BIN = 'tools/latency-harness/.build/USB16x16 Latency.app/Contents/MacOS/usb16x16-latency'
SETRATE = '/private/tmp/claude-501/-Users-bryandimaio-Development-USB-AoIP/394834d3-1c68-4224-9581-cf345159ace9/scratchpad/span882/setrate'
OWNER = '~/usb-16x16-work/dante-mode/owner/usb16x16-dante-owner-txholes.mo8xjV'
MATCH = 'history/experiments/usb32/chanhole-match.py'
ARMS = [('default1', False)]  # no flag: build e14741c9 reserves by default
INSTALLED_STATUS = ['usb_f_uac2 loaded: the installed one (3373101B95DBCD81E04F33F)',
                    'u_audio loaded: 681145C2E4636CAF77983DE (installed 681145C2E4636CAF77983DE',
                    'installed files: usb_f_uac2 505c6ad0 (pinned 505c6ad0) u_audio ed539ca8 (pinned ed539ca8)',
                    'usb16x16-dante=active usb16x16-dante-candidate=inactive']


def say(*msg): print(datetime.datetime.now(datetime.timezone.utc).isoformat(), *msg, flush=True)


def call(args, timeout=60):
    r = sp.run(args, stdout=sp.PIPE, stderr=sp.STDOUT, text=True, timeout=timeout)
    if r.returncode: raise RuntimeError(r.stdout[-1200:])
    return r.stdout.strip()


def ssh(cmd, timeout=60):  # Wi-Fi management path only
    return call(['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=5', '-o', 'HostKeyAlias=audio-dev.local',
                 'bdimaio@192.168.1.201', cmd], timeout)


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
    r = call(args, 100); (out / f'sync-{rate}.txt').write_text(r); say(r.splitlines()[-1]); check(rate)


def restore():
    say('rollback')
    say(ssh('sudo -n /usr/local/sbin/usb16x16-dante-candidate stop; sleep 2; '
            '{ sudo -n /usr/local/sbin/setup-usb-aoip-32 rollback || { echo OLD-ROLLBACK-REFUSED; '
            'sudo -n /usr/local/sbin/setup-usb-aoip-32-fb rollback; }; } && sudo -n systemctl start usb16x16-dante; date -u'))


def inventory(label, out):
    r = sp.run([str(P.home() / '.venvs/netaudio/bin/netaudio'), '--timeout', '3', '--interface', 'en7', '-j', 'device', 'list'],
               capture_output=True, text=True, timeout=55, check=True)
    v = json.loads(r.stdout)['dante']['FF-PULSE-16-DX.local.']
    d = {k: v[k] for k in ['sample_rate_hz', 'configured_latency_ms', 'active_latency_ms', 'receiver_flow_completeness', 'receiver_flow_latency_ns']}
    d['flows'] = [{k: f[k] for k in ('flow_number', 'destination_user_datagram_port', 'latency_nanoseconds', 'sample_rate', 'local_receiver_channel_count', 'status_code')} for f in v['receiver_flows']]
    (out / (label + '-pulse.json')).write_text(json.dumps(d, indent=2) + '\n')
    say(label, d['sample_rate_hz'], d['active_latency_ms'], [(f['destination_user_datagram_port'], f['latency_nanoseconds']) for f in d['flows']])
    assert d['sample_rate_hz'] == 88200 and d['receiver_flow_completeness'] == 'complete' and len(d['flows']) >= 4


def arm(prefix, reserve, out, owner, st):
    plugin = "PLUGIN_DIR=/home/bdimaio/usb-16x16-work/dante-mode/plugins/txorder-YFX2aR"
    rate = 88200; drop = 72
    log = None; summary = ''
    try:
        args = '--wait-tx-summary --log-every 10 --prime-return --tie-pitch --starve-floor 41 --flow-trace --event-trace --chan-holes 8 --chan-holes-out 8 --rate %d --rx-queue 192 --rx-slack 192 --buffer 2048 --tx-lead 256 --guard 512 --usb-period 96 --usb-buffer 960 --prime-drop %d --capture-drain --idle-phase 60 --dante-rx-channels 32 --dante-tx-channels 32 --usb-channels 32 --dante-tx-file "$M/tx-identity" --usb-return-file "$M/ret-identity"' % (rate, drop)
        r = ssh('M=~/usb-16x16-work/owner-usb32-src/maps; sudo -n /usr/local/sbin/usb16x16-dante-candidate start ' + OWNER + ' ' + plugin + ' ' + args)
        log = r.split()[-1]; assert log.startswith('/dev/shm/dante-owner-'); say(log)
        st['log'] = log
        time.sleep(12)
        say(ssh("grep 'USBOPEN .*rate=%d.*host_rate=match.*channels=32' " % rate + shlex.quote(log)))
        start = ssh("head -1 " + log); say(start)
        assert "plugin=15df5101" in start and "owner=" + owner in start
        inventory(prefix, out)
        time.sleep(3)
        f = out / (prefix + '-1.json')
        say('start', f.name)
        st['t0'] = datetime.datetime.now()
        cmd = [BIN, 'measure', '--trace-impulse-timing', '--lead-in-ms', '750']
        if reserve: cmd += ['--reserve-impulse-times']
        cmd += ['--device', 'USB-AoIP 32', '--buffer-frames', '32', '--input-channel', '1', '--output-channel', '1',
                '--impulses', '100', '--other-channel-load-amplitude', '0.1', '--maximum-lag-ms', '200', '--output', str(f)]
        call(cmd, 300)
        st['t1'] = datetime.datetime.now()
        d = json.loads(f.read_text()); c = d['correlation']
        say(f.name, collections.Counter(c['perImpulseDelaySamples']).most_common(5), c['score'], d['inputDiscontinuities'], d['outputDiscontinuities'])
        t = d.get('impulseTiming') or {}
        say('timing', json.dumps({k: t.get(k) for k in ('firstMarkerCallbackIndex', 'firstMarkerCallbackDurationNanoseconds',
            'firstMarkerAppendNanoseconds', 'firstMarkerAppendSinceEntryNanoseconds', 'peakAppendNanoseconds',
            'peakAppendMarkerIndex', 'peakCallbackDurationNanoseconds', 'peakCallbackIndex')}))
        st['event'] = (d['inputDiscontinuities'] > 0 or d['outputDiscontinuities'] > 0
                       or (t.get('firstMarkerCallbackDurationNanoseconds') or 0) > 360000)
        if c['score'] < 0.5: raise RuntimeError('poor return')
        time.sleep(2)
        anomalies = ssh("grep -E '^CHANHOLE .*point=back ch=[2-8] |tx lag of|xrun|playback error|capture error' " + log + " | grep -v 'xrun[s]*=0' | tail -4")
        if anomalies: say(anomalies[:400])
    finally:
        ssh('sudo -n /usr/local/sbin/usb16x16-dante-candidate stop; sleep 2')
        if log:
            summary = ssh("grep -E 'TXORDER|^TXWAIT|^USBSUMMARY|^SUMMARY' " + log)
            say(summary)
    assert re.search(r"TXORDER .*due_wakes: [1-9]", summary) and "state=exited drop=0" in summary and "exit=0 " in summary, "shutdown gate failed"


def after(prefix, out, st):
    log = st.get('log')
    if log:
        data = sp.check_output(['ssh', '-o', 'BatchMode=yes', '-o', 'HostKeyAlias=audio-dev.local', 'bdimaio@192.168.1.201', 'gzip -1c ' + shlex.quote(log)], timeout=90)
        raw = gzip.decompress(data)
        digest = hashlib.sha256(raw).hexdigest()
        assert ssh('sha256sum ' + log).split()[0] == digest
        (out / (prefix + '-owner.log.gz')).write_bytes(data)
        say(prefix, digest)
        ssh('set -e; mkdir -p ~/usb-16x16-work/owner-span882; cd ~/usb-16x16-work/owner-span882; cp ' + log + ' .; cmp ' + log + ' ' + P(log).name)
        with tempfile.NamedTemporaryFile(suffix='.log') as tf:
            tf.write(raw); tf.flush()
            m = sp.run(['python3', MATCH, tf.name, '--len-tol', '0', '--frame-tol', '0'], capture_output=True, text=True)
            (out / 'match.txt').write_text(m.stdout + m.stderr)
            say('match', (m.stdout + m.stderr).strip()[:600])
    if st.get('t0'):
        fmt = '%Y-%m-%d %H:%M:%S'
        a = (st['t0'] - datetime.timedelta(seconds=2)).strftime(fmt)
        b = (st.get('t1') or st['t0'] + datetime.timedelta(seconds=60)) + datetime.timedelta(seconds=2)
        r = sp.run(['/usr/bin/log', 'show', '--style', 'compact', '--start', a, '--end', b.strftime(fmt), '--predicate',
                    'process == "coreaudiod" AND ((eventMessage CONTAINS "IOWorkLoopInit" AND eventMessage CONTAINS "USB-AoIP 32") OR eventMessage CONTAINS "Audio IO Overload thread" OR eventMessage CONTAINS "Overload possibly")'],
                   capture_output=True, text=True, timeout=120)
        (out / 'coreaudio.txt').write_text(r.stdout)
        say('coreaudio', r.stdout.strip()[-700:])


owner = ssh("sha256sum " + OWNER)[:8]
assert owner == 'd898b2d7', owner
events_off = []
for name, reserve in ARMS:
    out = ROOT / name; out.mkdir()
    print(out, 'reserve' if reserve else 'no-reserve', flush=True)
    shm = int(ssh("df --output=pcent /dev/shm | tail -1").strip().rstrip('%'))
    say('/dev/shm', shm, '%')
    if shm > 85: raise SystemExit('/dev/shm over 85%')
    st = {}
    check(48000)
    try:
        sync(88200, out)
        try:
            say('stop service')
            say(ssh('set -e; sudo -n systemctl stop usb16x16-dante; date -u; sudo -n /usr/local/sbin/setup-usb-aoip-32-fb start hb624 4 2>&1')[-350:])
            for i in range(10):
                try:
                    result = call([SETRATE, 'USB-AoIP 32', '88200'])
                    if 'status=0' in result and '88200' in result: break
                except RuntimeError: pass
                time.sleep(1)
            else: raise RuntimeError('no rate match')
            time.sleep(11)
            arm(name, reserve, out, owner, st)
        finally:
            restore()
        check(88200)
    finally:
        sync(48000, out)
        status = ssh('/usr/local/sbin/setup-usb-aoip-32 status'); say(status)
        for s in INSTALLED_STATUS:
            if s not in status: raise RuntimeError('installed state not back: ' + s)
        after(name, out, st)
        say(name, 'done')
    if not reserve: events_off.append(st.get('event', False))
    if reserve and name in ('on2', 'on3') and any(events_off):
        say('early stop: an OFF arm showed the event and off/on x%d are done' % len(events_off))
        break
say('COMPLETE')
