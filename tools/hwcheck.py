#!/usr/bin/env python3
"""Development-only SM-T380 smoke checks. Live checks require an authorized adb host."""
import argparse
import array
import base64
from collections import Counter
from contextlib import ExitStack, contextmanager
from datetime import datetime, timezone
from functools import lru_cache
import io
import ipaddress
import json
import math
import os
import random
import re
import shlex
import signal
import socket
import statistics
import subprocess
import sys
import time
import wave
import zlib


class Human(Exception):
    """Evidence requires a fixture, permission or supported observation path."""


class Failed(Exception):
    """A measured result conflicts with the target."""


class CheckTimeout(Exception):
    """The wall-clock budget expired."""


@contextmanager
def time_limit(seconds):
    def expired(_signum, _frame):
        raise CheckTimeout(f'{seconds}s wall-clock limit')

    previous = signal.signal(signal.SIGALRM, expired)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def require(condition, evidence):
    if not condition:
        raise Failed(evidence)


def need(condition, reason):
    if not condition:
        raise Human(reason)


def invoke(args, data=None, timeout=15):
    try:
        p = subprocess.run(args, input=data or b'', capture_output=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise Human(f'{args[0]} unavailable or timed out ({timeout}s): {type(e).__name__}')
    if p.returncode:
        reason = (p.stderr or p.stdout).decode(errors='replace').strip().splitlines()
        if args[0] == 'adb' and 'shell' in args and p.returncode in (134, 135, 139):
            raise Failed(f'device command terminated by signal {p.returncode-128}')
        raise Human(f'{args[0]} exit {p.returncode}: {reason[-1][:200] if reason else "no detail"}')
    return p.stdout


def words(*args):
    return ' '.join(shlex.quote(str(v)) for v in args)


class Target:
    def __init__(self, args):
        self.opt = args
        self.adb = ['adb']
        if args.serial:
            self.adb += ['-s', args.serial]
        self.results = []

    def command(self, *args, **kwargs):
        return invoke(self.adb + list(args), **kwargs)

    def shell(self, script, **kwargs):
        out = self.command('shell', '-T', script, **kwargs).decode(errors='replace').strip()
        if re.search(r"(?im)^\s*(?:permission denial:|security exception:|can't find service:|unknown command:|error: activity)", out):
            raise Human(out.splitlines()[0][:180])
        return out

    @lru_cache(None)
    def once(self, script):
        return self.shell(script)

    def scratch(self):
        if self.scratch_path is None:
            path = self.shell('mktemp -d /data/local/tmp/hwcheck.XXXXXXXX')
            need(re.fullmatch(r'/data/local/tmp/hwcheck\.[a-zA-Z0-9]+', path), 'mktemp returned an unknown path')
            self.cleanup.callback(self.shell, 'rm -rf ' + path, timeout=4)
            self.scratch_path = path
        return self.scratch_path

    def put(self, name, data):
        path = self.scratch() + '/' + name
        self.shell('cat > ' + path, data=data)
        return path

    def binary(self, name):
        candidates = [name, f'/data/nativetest64/{name}/{name}',
                      f'/data/nativetest/{name}/{name}', f'/data/local/tmp/{name}']
        for candidate in candidates:
            path = self.once('command -v ' + words(candidate) + ' || true')
            if re.fullmatch(r'/[A-Za-z0-9_./-]+', path):
                return path
        raise Human('stage matching userdebug test executable ' + name)


CHECKS = {}


def check(name):
    def register(fn):
        CHECKS[name] = fn
        return fn
    return register


def record(d, name, fn, mode='automatic'):
    start = time.monotonic()
    d.cleanup = ExitStack()
    d.scratch_path = None
    status = evidence = None
    try:
        with time_limit(90):
            evidence = fn(d)
        status = 'pass'
    except (Human, Failed, CheckTimeout) as e:
        status = 'fail' if isinstance(e, Failed) else 'needs-human'
        evidence = e.args[0]
    except (ValueError, IndexError, KeyError, TypeError, OSError, EOFError, SyntaxError, wave.Error) as e:
        status, evidence = 'needs-human', 'unrecognized or incomplete evidence: ' + str(e)[:180]
    finally:
        try:
            with time_limit(20):
                d.cleanup.close()
        except (Human, Failed, CheckTimeout) as e:
            if status is not None:
                evidence = {'observation': evidence, 'cleanup': str(e)}
            if status == 'pass':
                status = 'needs-human'
    row = dict(check=name, mode=mode, status=status, evidence=evidence,
               elapsed_seconds=round(time.monotonic() - start, 2))
    d.results.append(row)
    print(f'{status:11} {name} [{mode}] ' + json.dumps(evidence, ensure_ascii=True), flush=True)
    return status


def target(d):
    serial = d.command('get-serialno').decode().strip()
    need(serial and serial != 'unknown', 'select one authorized tablet with --serial')
    d.adb = ['adb', '-s', serial]
    props = d.once('getprop')
    d.props = dict(re.findall(r'^\[([^\]]+)\]: \[(.*)\]$', props, re.M))
    expected = {
        'ro.product.device': 'gta2swifi', 'ro.product.model': 'SM-T380',
        'ro.boot.revision': '5', 'ro.bootloader': 'T380DXS4CUD3',
        'ro.build.type': 'userdebug', 'ro.build.version.sdk': '37',
    }
    evidence = {key: d.props.get(key) for key in expected}
    require(evidence == expected, evidence)
    version = d.props.get('ro.lineage.version', '')
    require(version.startswith('24.0-'), {'ro.lineage.version': version})
    return evidence


@check('boot.completed')
def boot(d):
    require(d.props.get('sys.boot_completed') == '1', 'sys.boot_completed != 1')
    return {'completed': True, 'boot_id': d.shell('cat /proc/sys/kernel/random/boot_id')}


@check('boot.properties')
def properties(d):
    keys = ('ro.build.fingerprint', 'ro.lineage.version', 'ro.build.version.sdk',
            'ro.build.version.security_patch', 'ro.vendor.build.security_patch', 'ro.bootloader',
            'ro.product.first_api_level', 'ro.zygote', 'ro.product.cpu.abilist32',
            'ro.product.cpu.abilist64')
    p = {key: d.props.get(key, '') for key in keys}
    p['kernel'] = d.shell('uname -r')
    require(p['ro.build.fingerprint'] and p['ro.lineage.version'].startswith('24.0') and
            p['ro.build.version.sdk'] == '37' and p['ro.product.first_api_level'] == '25' and
            re.fullmatch(r'\d{4}-\d\d-\d\d', p['ro.build.version.security_patch']) and
            p['ro.zygote'] == 'zygote64' and not p['ro.product.cpu.abilist32'] and
            'arm64-v8a' in p['ro.product.cpu.abilist64'].split(',') and p['kernel'].startswith('4.19.'), p)
    return p


@check('security.enforcing')
def enforcing(d):
    state = d.shell('getenforce')
    require(state == 'Enforcing', state)
    return state


@check('security.encryption')
def encryption(d):
    evidence = {
        'state': d.props.get('ro.crypto.state'),
        'type': d.props.get('ro.crypto.type'),
    }
    require(evidence == {'state': 'encrypted', 'type': 'file'}, evidence)
    return evidence


@check('security.denials')
def denials(d):
    try:
        log = d.shell('dmesg')
        source = 'kernel ring'
    except Human:
        log = d.shell('logcat -d -b events -s auditd:I')
        source = 'retained auditd events'
    counts = Counter()
    for line in log.splitlines():
        if re.search(r'\bavc:\s*denied\b', line, re.I):
            m = re.search(r'\bscontext=[^:\s]+:[^:\s]+:([^:\s]+)', line)
            counts[m[1] if m else 'unknown'] += 1
    stamps = re.findall(r'\[\s*(\d+\.\d+)\]', log)
    from_boot = source == 'kernel ring' and stamps and float(stamps[0]) < 1
    loss = bool(re.search(r'audit_lost=[1-9]|audit.*(?:backlog limit exceeded|rate limit exceeded)', log, re.I))
    loss = loss or any('callbacks suppressed' in line.lower() and
                       re.search(r'\bk?auditd?(?:_|\b)', line, re.I) for line in log.splitlines())
    obs = dict(source=source, retained_by_domain=dict(counts), total_seen=sum(counts.values()),
               ring_includes_boot=bool(from_boot), suppression_seen=loss, counts_are_lower_bounds=True)
    require(not counts, obs)
    need(from_boot and not loss, obs)
    return obs


# Runtime registries only. lshal's binderized table excludes manifest/passthrough-only entries.
HALS = {
    'composer': r'(?:composer@[\d.]+::IComposer|composer3\.IComposer)',
    'allocator': r'allocator(?:@[\d.]+::|\.)IAllocator', 'wifi': r'wifi(?:@[\d.]+::|\.)IWifi',
    'audio': r'(?:audio@[\d.]+::IDevicesFactory|audio\.core\.IModule)',
    'effects': r'audio\.effect(?:@[\d.]+::IEffectsFactory|\.IFactory)',
    'camera': r'camera\.provider(?:@[\d.]+::|\.)ICameraProvider',
    'bluetooth': r'bluetooth(?:@[\d.]+::|\.)IBluetoothHci',
    'bt_audio': r'bluetooth\.audio(?:@[\d.]+::|\.)IBluetoothAudioProviders?Factory',
    'gnss': r'gnss(?:@[\d.]+::|\.)IGnss', 'sensors': r'sensors(?:@[\d.]+::|\.)ISensors',
    'health': r'health(?:@[\d.]+::|\.)IHealth', 'power': r'power(?:@[\d.]+::|\.)IPower',
    'lights': r'light(?:@[\d.]+::ILight|\.ILights)',
    'key_storage': r'(?:security\.keymint\.IKeyMintDevice|keymaster@[\d.]+::IKeymasterDevice)',
    'gatekeeper': r'gatekeeper(?:@[\d.]+::|\.)IGatekeeper', 'omx': r'media\.omx@[\d.]+::IOmx',
}
FEATURES = 'touchscreen wifi bluetooth bluetooth_le audio.output microphone camera camera.front sensor.accelerometer location.gps'.split()


@check('android.services')
def services(d):
    aidl = d.shell('service list')
    hidl = d.shell('lshal list --types=b -i --neat; echo lshal_exit=$?')
    reg = aidl + '\n' + hidl
    seen = {k: bool(re.search(r'android\.hardware\.(?:graphics\.)?(?:' + p + r')/[\w.-]+', reg))
            for k, p in HALS.items()}
    if not all(seen.values()):
        need(hidl.endswith('lshal_exit=0'), {'registrations': seen, 'reason': 'partial binderized HIDL inventory'})
        raise Failed(seen)
    return seen


@check('android.features')
def features(d):
    declared = set(re.findall(r'^feature:([\w.]+)', d.shell('pm list features'), re.M))
    need(declared, 'PackageManager feature listing unavailable')
    missing = [k for k in FEATURES if 'android.hardware.' + k not in declared]
    require(not missing, {'missing': missing})
    return FEATURES


@check('display.mode')
def display(d):
    dump = d.shell('dumpsys display')
    for line in dump.splitlines():
        if 'DisplayInfo{' not in line or 'displayId 0,' not in line:
            continue
        mode = re.search(r', mode (\d+),', line)
        if mode:
            hit = re.search(r'\{id=' + mode[1] + r',[^{}]*?width=(\d+), height=(\d+), fps=([\d.]+)', line)
            if hit:
                w, h, hz = int(hit[1]), int(hit[2]), float(hit[3])
                info = dict(mode=int(mode[1]), width=w, height=h, hz=hz)
                require(sorted([w, h]) == [800, 1280] and 58 <= hz <= 62, info)
                return info
    raise Human('active mode for internal display 0 unavailable')


@check('display.frames')
def frames(d):
    dump = d.shell('dumpsys gfxinfo com.android.systemui')
    total = re.search(r'Total frames rendered:\s*(\d+)', dump)
    jank = re.search(r'Janky frames:\s*(\d+)', dump)
    p95 = re.search(r'95th percentile: (\d+)ms', dump)
    need(total and jank and int(total[1]) > 0, 'exercise System UI with the screen on and retry')
    return dict(process='com.android.systemui', frames=int(total[1]), janky=int(jank[1]),
                p95_ms=int(p95[1]) if p95 else None)


def inputs(d):
    dump = d.once('getevent -lp')
    need('add device' in dump, 'evdev nodes unavailable to adb shell')
    return dump.split('add device')[1:]


@check('input.touch')
def touch(d):
    for dev in inputs(d):
        if 'ABS_MT_POSITION_X' in dev and 'ABS_MT_POSITION_Y' in dev and 'FTS8' in dev:
            return re.search(r'name:\s*"([^"]+)"', dev)[1]
    raise Failed('no Rev05 FTS8 device with both multitouch axes')


@check('input.keys')
def keys(d):
    devices = [v for v in inputs(d) if re.search(r'name:\s*"[^"]*(?:gpio[_ -]keys|qpnp[_ -]pon)', v, re.I)]
    found = {k: [re.search(r'name:\s*"([^"]+)"', v)[1] for v in devices if k in v]
             for k in ('KEY_POWER', 'KEY_VOLUMEUP', 'KEY_VOLUMEDOWN', 'KEY_HOMEPAGE')}
    require(all(found.values()), found)
    return found


@check('wifi.scan')
def wifi_scan(d):
    need('Wifi is enabled' in d.shell('cmd wifi status'), 'enable Wi-Fi and provide a visible AP')
    start = time.monotonic()
    d.shell('cmd wifi start-scan', timeout=6)
    for _ in range(8):
        time.sleep(1)
        rows = d.shell('cmd wifi list-scan-results', timeout=6)
        ages = re.findall(r'^\s*(?:[\da-f]{2}:){5}[\da-f]{2}\s+\d+\s+-?\d+(?:\([^)]*\))?\s+(\d+\.\d+)\s', rows, re.M | re.I)
        fresh = sum(float(a) < time.monotonic() - start - 0.15 for a in ages)
        if fresh:
            return {'fresh_BSS_entries': fresh}
    raise Human('no post-request AP results; check fixture, throttling and location settings')


@check('wifi.connectivity')
def wifi_link(d):
    need('Wifi is connected to ' in d.shell('cmd wifi status'), 'connect the tablet to the test Wi-Fi network')
    route = d.shell('ip -4 route show table all dev wlan0')
    gw = re.search(r'^default via ([\d.]+)', route, re.M)
    need(gw or d.opt.ping, 'no IPv4 gateway; supply an answering LAN address with --ping')
    peer = d.opt.ping or str(ipaddress.IPv4Address(gw[1]))
    data = d.shell('ping -I wlan0 -c 2 -W 2 ' + words(peer) + ' 2>&1 || true')
    received = re.search(r'(\d+) (?:packets )?received', data)
    need(received, 'no ICMP result on wlan0')
    require(int(received[1]) > 0, 'no reply from Wi-Fi test peer (ICMP must be allowed)')
    return {'interface': 'wlan0', 'echo_replies': int(received[1])}


@check('audio.card')
def soundcard(d):
    cards = d.shell('cat /proc/asound/cards')
    pcm = d.shell('cat /proc/asound/pcm')
    obs = dict(cards=cards.splitlines(), endpoints=pcm.splitlines())
    require(re.search(r'msm8952|msm8917|gta2swifi', cards, re.I) and
            'capture' in pcm and 'playback' in pcm, obs)
    return obs


@check('audio.dsp')
def dsp(d):
    states = d.shell('for d in /sys/bus/msm_subsys/devices/subsys*; do '
                     '[ -r "$d/name" ] && echo "$(cat "$d/name") $(cat "$d/state")"; done; true')
    need(states, 'MSM subsystem name/state files missing or unreadable')
    matches = re.findall(r'^(?:adsp|lpass)\s+(\S+)', states, re.M | re.I)
    require(any(x.upper() == 'ONLINE' for x in matches), {'adsp_states': matches})
    return matches


@check('audio.headset')
def headset(d):
    # getevent -lp truncates long switch labels. Read the actual state mask separately.
    for dev in inputs(d):
        if 'SW_HEADPHONE_INSERT' in dev or 'SW_MICROPHONE_INSERT' in dev:
            path = re.search(r'/dev/input/event\d+', dev)[0]
            state = d.shell('getevent -q -s 0x14 ' + path)
            need(re.fullmatch('[0-9a-fA-F]{4}', state), 'jack switch mask unavailable')
            mask = int(state, 16)
            need(mask & (4 | 16), 'insert a wired headset to check jack detection')
            return {'headphones': bool(mask & 4), 'headset_microphone': bool(mask & 16)}
    legacy = d.shell('cat /sys/class/switch/h2w/state 2>/dev/null || true')
    if legacy in ('0', '1', '2'):
        need(legacy != '0', 'insert a wired headset to check jack detection')
        return {'h2w': int(legacy)}
    raise Human('no readable jack switch; exercise insertion and observe Android routing')


RATE = 16000


def challenge():
    freqs = random.SystemRandom().sample([600, 800, 1000, 1200, 1500, 1800], 3)
    samples = array.array('h', [0] * (RATE // 2))
    for freq in freqs:
        for i in range(RATE):
            fade = min(1, i / 160, (RATE - 1 - i) / 160)
            samples.append(round(2600 * fade * math.sin(2 * math.pi * freq * i / RATE)))
    samples.extend([0] * (RATE // 2))
    if sys.byteorder != 'little':
        samples.byteswap()
    out = io.BytesIO()
    with wave.open(out, 'wb') as w:
        w.setparams((1, 2, RATE, 0, 'NONE', ''))
        w.writeframes(samples.tobytes())
    return freqs, out.getvalue()


def recognize(raw, freqs):
    # Independent non-overlapping 100 ms measurements. Goertzel bins land on
    # integer cycles. Require all three bands in order and quiet lead-in.
    need(len(raw) % 2 == 0, 'partial PCM16 sample')
    samples = array.array('h')
    samples.frombytes(raw)
    if sys.byteorder != 'little':
        samples.byteswap()
    n = RATE // 10
    coeff = [2 * math.cos(2 * math.pi * f / RATE) for f in freqs]
    bins = []
    for i in range(0, len(samples) - n + 1, n):
        frame = samples[i:i+n]
        total = sum(v*v for v in frame) / n
        bands = []
        for c in coeff:
            a = b = 0.
            for v in frame:
                a, b = v + c*a - b, a
            bands.append(max(0, 2 * (a*a + b*b - c*a*b) / n**2))
        bins.append((bands, total))
    stats = dict(hz=freqs, seconds=round(len(samples)/RATE, 2))
    for start in range(2, len(bins) - 29):
        good = []
        for j in range(3):
            baseline = statistics.median(p[j] for p, _ in bins[start-2:start])
            wins = sum(p[j] > max(64, 10*baseline, 0.15*rms2,
                                   4*max(p[:j] + p[j+1:])) for p, rms2 in
                       bins[start+j*10:start+j*10+10])
            good.append(wins)
        if min(good) >= 7:
            return dict(stats, matched_windows=good)
    raise Failed(dict(stats, reason='recording lacks the ordered three-tone challenge'))


def route_present(policy, endpoint, device):
    return bool(re.search(r'\[' + endpoint + r'\s+\d+\]\s+Device Port ID:[^\n]*?\b' +
                          device + r'\b', policy, re.I))


@check('audio.acoustic')
def acoustic(d):
    player = d.binary('stagefright')
    mic = d.binary('slesTest_recBuffQueue')
    freqs, wav = challenge()
    stimulus = d.put('speaker.wav', wav)
    folder = d.scratch()
    # Both processes have finite lifetimes even if the host loses its adb transport.
    d.shell(f'cd {folder} || exit 1; timeout 12 {mic} -c1 -d7 -r{RATE} -2 mic.wav >rec.log 2>&1 & r=$!; '
            f'sleep 1; timeout 8 {player} -a -o {stimulus} >play.log 2>&1 & p=$!; '
            'sleep 1; dumpsys media.audio_policy >policy; wait $p; play_rc=$?; wait $r; rec_rc=$?; '
            'if [ "$play_rc:$rec_rc" != 0:0 ]; then tail -n 1 play.log rec.log; exit 1; fi', timeout=18)
    policy = d.shell('cat ' + folder + '/policy')
    need(route_present(policy, 'sink', 'AUDIO_DEVICE_OUT_SPEAKER') and
         route_present(policy, 'src', 'AUDIO_DEVICE_IN_BUILTIN_MIC'),
         'speaker and built-in mic patches not both observed; disconnect external routes and retry')
    raw = d.command('exec-out', 'cat', folder + '/mic.wav')
    with wave.open(io.BytesIO(raw), 'rb') as w:
        need((w.getnchannels(), w.getsampwidth(), w.getframerate()) == (1, 2, RATE), 'unexpected capture format')
        return recognize(w.readframes(w.getnframes()), freqs)


def bt_on(d):
    state = d.shell('dumpsys bluetooth_manager')
    m = re.search(r'^\s*[Ss]tate:\s*(ON|OFF)\s*$', state, re.M)
    need(m, 'Bluetooth manager absent, transitioning, or state unavailable')
    if m[1] == 'OFF':
        d.cleanup.callback(d.shell, 'cmd bluetooth_manager disable && cmd bluetooth_manager wait-for-state:STATE_OFF', timeout=6)
        d.shell('cmd bluetooth_manager enable')
    d.shell('cmd bluetooth_manager wait-for-state:STATE_ON')
    require(re.search(r'^\s*[Ss]tate:\s*ON\s*$', d.shell('dumpsys bluetooth_manager'), re.M), 'adapter did not reach ON')
    return {'initial': m[1], 'now': 'ON'}


@check('bluetooth.enable')
def bt_enable(d):
    return bt_on(d)


def pairing_page(d):
    bt_on(d)

    def leave_settings():
        # Leave Settings if it is still in front. Do not answer a pairing prompt.
        resumed = d.shell('dumpsys activity activities', timeout=4)
        if re.search(r'mResumedActivity.*com.android.settings|topResumedActivity.*com.android.settings', resumed):
            d.shell('input keyevent KEYCODE_BACK', timeout=4)

    d.shell('am start -W -a android.settings.BLUETOOTH_PAIRING_SETTINGS')
    d.cleanup.callback(leave_settings)


@check('bluetooth.scan')
def bt_scan(d):
    import xml.etree.ElementTree as ET
    active = False
    pairing_page(d)
    for _ in range(5):
        time.sleep(1)
        active |= bool(re.search(r'^\s*Discovering: true', d.shell('dumpsys bluetooth_manager'), re.M | re.I))
        if active and d.opt.bt_name:
            path = d.scratch() + '/ui.xml'
            d.shell('uiautomator dump ' + path)
            root = ET.fromstring(d.shell('cat ' + path))
            if any(node.get('text') == d.opt.bt_name and node.get('package') == 'com.android.settings'
                   for node in root.iter('node')):
                return {'android_discovery': True, 'fixture_visible': True}
        if active and not d.opt.bt_name:
            raise Human({'android_discovery': True, 'fixture': 'supply a named peer with --bt-name'})
    require(not active, 'scan started; named unpaired discoverable peer did not appear')
    raise Human('no live Android discovery state; unlock and open Pair new device')


def bluez(d, *args, timeout=15):
    return invoke(['bluetoothctl', '--timeout', str(timeout), *args],
                  timeout=timeout+3).decode(errors='replace')


@check('bluetooth.pair')
def bt_pair(d):
    peer = d.opt.bluez_peer
    need(peer, 'optional: supply tablet adapter address with --bluez-peer and approve pairing')
    pairing_page(d)
    need('Powered: yes' in bluez(d, 'show'), 'power on the test computer’s BlueZ adapter')
    # "devices" succeeds even when the new peer is not yet in BlueZ's cache.
    known = re.search(r'^Device ' + re.escape(peer) + r' ', bluez(d, 'devices'), re.M | re.I)
    before = bluez(d, 'info', peer) if known else ''
    if 'Paired: yes' not in before:
        if not known:
            bluez(d, 'scan', 'on', timeout=6)
        info = bluez(d, 'info', peer)
        if 'Paired: yes' not in info:
            invoke(['bluetoothctl', '--agent', 'NoInputNoOutput', '--timeout', '30', 'pair', peer], timeout=34)
    after = bluez(d, 'info', peer)
    need('Paired: yes' in after, 'bond incomplete; confirm on tablet and BlueZ host')
    return {'paired': True, 'already_paired': 'Paired: yes' in before}


@check('bluetooth.audio')
def bt_audio(d):
    from concurrent.futures import ThreadPoolExecutor
    peer, src = d.opt.bluez_peer, d.opt.bluez_source
    need(peer and src, 'optional: supply --bluez-peer and its incoming A2DP PCM source via --bluez-source')
    key = peer.replace(':', '_').lower()
    need(key in src.lower().replace(':', '_') and src.startswith(('bluez_input.', 'bluez_source.')),
         'select the incoming BlueZ PCM source for this tablet')
    bt_on(d)
    info = bluez(d, 'info', peer)
    need('Paired: yes' in info, 'pair the tablet and host first')
    connected = 'Connected: yes' in info
    if not connected:
        d.cleanup.callback(bluez, d, 'disconnect', peer, timeout=3)
        bluez(d, 'connect', peer, '0000110a-0000-1000-8000-00805f9b34fb')
    freqs, wav = challenge()
    path = d.put('a2dp.wav', wav)
    player = d.binary('stagefright')

    def capture():
        try:
            raw = subprocess.run(['parec', '--raw', '--format=s16le', '--rate=16000', '--channels=1',
                                  '--device=' + src], stdin=subprocess.DEVNULL, capture_output=True, timeout=8)
        except subprocess.TimeoutExpired as e:
            return e.stdout or b''
        need(raw.returncode == 0, 'host PCM source unavailable; check A2DP sink profile and source')
        return raw.stdout

    with ThreadPoolExecutor(max_workers=1) as pool:
        read = pool.submit(capture)
        time.sleep(1.25)
        policy = d.shell(f'timeout 8 {player} -a -o {path} >/dev/null 2>&1 & p=$!; '
                         'sleep 1; dumpsys media.audio_policy; wait $p')
        need(route_present(policy, 'sink', r'AUDIO_DEVICE_OUT_BLUETOOTH_A2DP(?:_HEADPHONES|_SPEAKER)?'),
             'select Linux host for Android media output and rerun')
        raw = read.result()
    need(raw, 'host received no PCM; check incoming source')
    return recognize(raw, freqs)


@lru_cache(None)
def camera_ids(d):
    dump = d.shell('dumpsys media.camera')
    if 'No camera HAL available' in dump:
        return []
    count = re.search(r'Number of normal camera devices: (\d+)', dump)
    need(count, 'unrecognized CameraService inventory')
    ids = re.findall(r'^\s*Device \d+ maps to "([^"]+)"', dump, re.M)
    need(int(count[1]) == len(set(ids)) == len(ids), 'inconsistent public camera ID listing')
    return ids


@check('camera.inventory')
def cameras(d):
    ids = camera_ids(d)
    require(len(ids) == 2, {'expected': 2, 'public_ids': ids})
    return ids


class ITS:
    def __init__(self, stream):
        self.stream = stream

    def send(self, name, **params):
        self.stream.write(json.dumps(dict(cmdName=name, **params)).encode() + b'\n')
        self.stream.flush()

    def read(self):
        header = self.stream.readline(2**21)
        need(header.endswith(b'\n'), 'ITS service closed or returned an incomplete header')
        obj = json.loads(header)
        size = obj.get('bufValueSize', 0)
        need(0 <= size <= 24 * 1024**2, 'invalid ITS payload size')
        buf = self.stream.read(size)
        need(len(buf) == size, 'short ITS payload')
        return obj, buf

    def request(self, cmd, tag, **params):
        self.send(cmd, **params)
        obj, _ = self.read()
        need(obj['tag'] == tag, 'unexpected ITS reply to ' + cmd + ': ' + obj['tag'])
        return obj.get('objValue', {})


@contextmanager
def its(d):
    pkg = 'com.android.cts.verifier'
    component = pkg + '/.camera.its.ItsService'
    need('package:' in d.once('pm path ' + pkg), 'install matching CtsVerifier.apk and grant CAMERA on test tablet')
    need(not d.shell('pidof ' + pkg + ' || true'), 'close CTS Verifier before starting a dedicated ITS session')
    with ExitStack() as stack:
        out = d.shell('am start-foreground-service --user current -t text/plain -a ' +
                      pkg + '.camera.its.START -n ' + component)
        need('Error' not in out and 'Exception' not in out, 'ITS foreground service could not start')
        d.cleanup.callback(d.shell, 'am force-stop --user current ' + pkg, timeout=4)
        port = d.command('forward', 'tcp:0', 'tcp:6000').decode().strip()
        need(port.isdigit(), 'adb did not allocate a host port')
        d.cleanup.callback(d.command, 'forward', '--remove', 'tcp:' + port, timeout=4)
        for attempt in range(8):
            conn = ExitStack()
            try:
                sock = conn.enter_context(socket.create_connection(('127.0.0.1', int(port)), timeout=2))
                api = ITS(conn.enter_context(sock.makefile('rwb')))
                api.request('checkSensorExistence', 'sensorExistence')
                sock.settimeout(15)
                stack.enter_context(conn.pop_all())
                break
            except (OSError, Human):
                if attempt == 7:
                    raise Human('ITS handshake failed; check matching APK, foreground permission and unlocked screen')
                time.sleep(0.3)
            finally:
                conn.close()
        yield api


def frame_stats(raw, w, h):
    require(len(raw) == w*h*3//2, 'incomplete YUV420 buffer')
    y = raw[:w*h:max(1, w*h//20000)]
    ordered = sorted(y)
    mean = statistics.mean(y)
    sd = statistics.pstdev(y)
    p05, p95 = ordered[len(y)//20], ordered[19*len(y)//20]
    obs = dict(width=w, height=h, mean_Y=round(mean, 1), sd_Y=round(sd, 1), p05=p05, p95=p95)
    require(18 < mean < 240 and sd >= 5 and p95-p05 >= 15, obs)
    return obs


def camera_frame(d, facing):
    ids = camera_ids(d)
    require(ids, 'no enumerated camera')
    with its(d) as api:
        for cam in ids:
            props = api.request('getCameraPropertiesById', 'cameraProperties', cameraId=cam)['cameraProperties']
            if props['android.lens.facing'] == facing:
                break
        else:
            raise Failed('no camera reports the requested facing')
        configs = props['android.scaler.streamConfigurationMap']['availableStreamConfigurations']
        sizes = [(c['width'], c['height']) for c in configs if c['format'] == 35 and not c['input']]
        require(sizes, 'no YUV420 output sizes')
        w, h = min(sizes, key=lambda s: abs(s[0]*s[1]-640*480))
        api.request('open', 'cameraOpened', cameraId=cam)
        req = {'android.control.mode': 1, 'android.control.aeMode': 1, 'android.control.awbMode': 1}
        api.send('doCapture', captureRequests=[req], repeatRequests=[req],
                 outputSurfaces=[{'format': 'yuv', 'width': w, 'height': h}])
        results = {}
        for _ in range(2):
            obj, buf = api.read()
            results[obj['tag']] = buf if obj['tag'] == 'yuvImage' else obj.get('objValue')
        meta = results['captureResults']
        need(meta['outputs'][0]['width'] == w and meta['outputs'][0]['height'] == h,
             'capture metadata dimensions disagree')
        require(meta['captureResult']['android.sensor.timestamp'] > 0, 'no sensor timestamp')
        evidence = dict(camera_id=cam, **frame_stats(results['yuvImage'], w, h))
        api.request('close', 'cameraClosed')
        return evidence


@check('camera.rear')
def rear(d):
    return camera_frame(d, 1)


@check('camera.front')
def front(d):
    return camera_frame(d, 0)


# Original one-second 320x240 AVC baseline color bars. Creation recipe in DOSSIER.md.
AVC_FIXTURE = (
    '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'
)


@lru_cache(None)
def codecs(d):
    tools = d.binary('stagefright')
    listing = d.shell(tools + ' -i', timeout=30)
    need('Decoder infos by media types:' in listing and 'Encoder infos by media types:' in listing,
         'runtime MediaCodecList unavailable')
    result = {}
    for section in re.split(r"Media type '", listing)[1:]:
        if not section.startswith("video/avc':"):
            continue
        for kind, name in re.findall(r'^\s*(Decoder|Encoder) "([\w.-]+)" supports', section, re.M):
            role = kind.lower()
            if name in (f'OMX.qcom.video.{role}.avc', f'c2.qti.avc.{role}', f'c2.qcom.avc.{role}'):
                result.setdefault(kind, []).append(name)
    return result


@check('video.components')
def components(d):
    found = codecs(d)
    require(found.get('Decoder') and found.get('Encoder'), {'hardware_avc': found})
    return found


@check('video.decode')
def decode(d):
    names = codecs(d).get('Decoder', [])
    require(names, 'no Qualcomm AVC decoder registered')
    path = d.put('bars.mp4', zlib.decompress(base64.b64decode(AVC_FIXTURE)))
    out = d.shell(words(d.binary('stagefright'), '-r', '-N', names[0], '-v', path), timeout=25)
    frames = [int(n) for n in re.findall(r'(\d+) sample format:', out)]
    obs = dict(decoder=names[0], nonempty_frames=len(frames), expected_frames=12)
    require(len(frames) == 12 and all(b > a for a, b in zip(frames, frames[1:])), obs)
    return obs


@check('sensors.inventory')
def sensors(d):
    dump = d.shell('dumpsys sensorservice')
    types = sorted(set(re.findall(r'\| type:\s*([\w.]+)\(\d+\)', dump)))
    if not types:
        need(re.search(r'Sensor List|Sensor Device|sensors? found|No Sensors', dump, re.I),
             'unrecognized SensorService inventory')
    require('android.sensor.accelerometer' in types, {'sensor_types': types})
    return types


@check('sensors.stationary')
def stationary(d):
    with its(d) as api:
        api.request('startSensorEvents', 'sensorEventsStarted')
        time.sleep(1.5)
        events = api.request('getSensorEvents', 'sensorEvents')
    stats = {}
    for key, rows in events.items():
        if rows:
            require(all(math.isfinite(r[ax]) for r in rows for ax in 'xyz'), 'non-finite sensor sample: ' + key)
            stats[key] = {ax: [round(min(r[ax] for r in rows), 3), round(max(r[ax] for r in rows), 3)]
                          for ax in ('x', 'y', 'z')}
    accel = events['accel']
    require(len(accel) >= 8, {'accel_count': len(accel)})
    norms = [math.sqrt(sum(e[k]**2 for k in 'xyz')) for e in accel]
    timestamps = [e['time'] for e in accel]
    evidence = dict(samples=len(accel), axis_ranges=stats, gravity_m_s2=[round(min(norms), 2), round(max(norms), 2)])
    require(all(t2 > t1 for t1, t2 in zip(timestamps, timestamps[1:])) and
            min(norms) >= 8 and max(norms) <= 12 and max(norms)-min(norms) <= 1.5 and
            all(b-a <= 1.5 for a, b in stats['accel'].values()), evidence)
    return evidence


def gps_block(dump):
    m = re.search(r'^([ \t]*)gps provider( \[mock\])?:[ \t]*\n', dump, re.M)
    require(m, 'GPS provider absent')
    require(not m[2], 'GPS provider is mocked')
    return re.split(r'\n[ \t]{0,' + str(len(m[1])) + r'}\S', dump[m.end():], maxsplit=1)[0]


@check('radio.services')
def radio_services(d):
    names = ('qrtr-ns', 'rmt_storage', 'tftp_server', 'per_mgr', 'per_proxy')
    props = d.shell('getprop')
    states = dict(re.findall(r'^\[init\.svc\.vendor\.([\w-]+)\]: \[(.*)\]$', props, re.M))
    evidence = {name: states.get(name, 'missing') for name in names}
    require(all(state == 'running' for state in evidence.values()), evidence)
    return evidence


@check('gps.provider')
def gps(d):
    block = gps_block(d.shell('dumpsys location'))
    state = re.findall(r'\benabled=(true|false)', block)
    need(len(state) == 1, 'unrecognized or multi-user GPS provider state')
    need(state == ['true'], 'GPS provider is present; enable location and rerun')
    return {'provider': 'gps', 'enabled': True}


@check('gps.sky')
def satellites(d):
    need(d.opt.outdoors, 'requires clear sky and an active precise GPS request; use --outdoors')
    def snapshot():
        dump = d.shell('dumpsys location', timeout=5)
        block = gps_block(dump)
        need('enabled=true' in block, 'enable GPS')
        need(re.search(r'service:\s*ProviderRequest\[@', block), 'start a real GPS provider request outdoors')
        cn0 = re.search(r'Number of CN0 reports:\s*(\d+)', dump)
        sv = re.search(r'Total number of sv status messages processed:\s*(\d+)', dump)
        need(cn0 and sv, 'GNSS status/CN0 metrics unavailable')
        return int(cn0[1]), int(sv[1])
    start = snapshot()
    for _ in range(10):
        time.sleep(3)
        now = snapshot()
        need(all(a >= b for a, b in zip(now, start)), 'GNSS metrics reset during observation')
        if now != start:
            return {'new_top_four_cn0_reports': now[0]-start[0], 'new_SV_entries_with_carrier_frequency': now[1]-start[1],
                    'minimum_satellites_reported': 4 if now[0] > start[0] else 1}
    raise Human('no fresh GNSS satellite evidence in 30 s; allow cold acquisition and inspect live sky view')


def sd_disks(d):
    rows = d.shell('for b in /sys/class/block/mmcblk[0-9]*; do [ -r "$b/device/type" ] || continue; '
                   'echo "${b##*/} $(cat "$b/device/type") $(cat "$b/dev")"; done')
    need(rows, 'MMC disk attributes unavailable')
    disks = re.findall(r'^(mmcblk\d+) SD (\d+):(\d+)$', rows, re.M)
    if not disks and not d.opt.sd_inserted:
        raise Human('insert a portable microSD and use --sd-inserted')
    require(disks, 'card declared inserted but no MMC disk of type SD')
    return disks


@check('storage.sd')
def sd_detect(d):
    disks = sd_disks(d)
    vold = set(d.shell('sm list-disks').splitlines())
    observed = {name: f'disk:{maj},{minor}' in vold for name, maj, minor in disks}
    require(all(observed.values()), {'kernel_sd_in_vold': observed})
    return observed


@check('storage.roundtrip')
def sd_io(d):
    need(d.opt.sd_inserted, 'use --sd-inserted with a backed-up portable test card')
    disks = sd_disks(d)
    volumes = d.shell('sm list-volumes public')
    found = []
    for maj, minor, uuid in re.findall(r'^public:(\d+),(\d+) mounted ([0-9a-fA-F-]+)$', volumes, re.M):
        path = d.shell('readlink -f /sys/dev/block/' + maj + ':' + minor)
        if any(name in path.split('/') for name, _, _ in disks):
            found.append('/storage/' + uuid)
    need(len(found) == 1, 'need one mounted portable volume backed by the identified SD disk')
    mount = found[0]
    need(any(row.split()[4] == mount for row in d.shell('cat /proc/self/mountinfo').splitlines()),
         'portable volume is not a mount point in the shell namespace')
    data = os.urandom(256*1024)
    # Stay in the mounted directory so removal cannot redirect relative writes to another disk.
    script = (f'cd {mount} || exit 1; dir=$(mktemp -d .hwcheck.XXXXXXXX) || exit 1; '
              """trap 'rm -f "$dir/block" && rmdir "$dir"' EXIT; """
              'cat > "$dir/block" && sync && cat "$dir/block" && rm "$dir/block" && rmdir "$dir" && trap - EXIT')
    back = d.command('shell', '-T', script, data=data, timeout=30)
    require(data == back, {'bytes_sent': len(data), 'bytes_read': len(back), 'data_matches': False})
    return {'bytes': len(back), 'data_matches': True}


@check('usb.functions')
def usb(d):
    cfg = d.shell('getprop sys.usb.config')
    active = d.shell('getprop sys.usb.state')
    udc = d.shell('for p in /sys/class/udc/*/state; do [ ! -r "$p" ] || cat "$p"; done')
    evidence = {'requested': cfg, 'active': active, 'controller': udc or 'unavailable'}
    need(cfg and active, 'USB function properties unavailable')
    require(set(cfg.split(',')) == set(active.split(',')), evidence)
    if udc and 'configured' not in udc.splitlines():
        raise Human(dict(evidence, fixture='attach a USB data host'))
    need(active != 'none', dict(evidence, fixture='select a USB function'))
    return evidence


@check('power.battery')
def battery(d):
    dump = d.shell('dumpsys battery')
    need('UPDATES STOPPED' not in dump.upper(), 'clear simulated battery overrides and rerun')
    fw = {k.strip(): v.strip() for k, v in re.findall(r'^\s*([\w ]+): (.+)$', dump, re.M)}
    need(all(k in fw for k in ('level', 'scale', 'voltage', 'temperature', 'status', 'present',
                               'USB powered', 'AC powered')), 'missing BatteryService fields')
    raw = d.shell('for p in /sys/class/power_supply/*; do echo SUPPLY; cat "$p/uevent" || exit 1; '
                  'if [ -r "$p/type" ]; then echo "POWER_SUPPLY_TYPE=$(cat "$p/type")"; fi; '
                  'if [ -r "$p/scope" ]; then echo "POWER_SUPPLY_SCOPE=$(cat "$p/scope")"; fi; done')
    supplies = [dict(re.findall(r'^POWER_SUPPLY_(\w+)=(.*)$', s, re.M)) for s in raw.split('SUPPLY\n')]
    cells = [s for s in supplies if s.get('TYPE') == 'Battery' and s.get('SCOPE') != 'Device']
    need(cells, 'no readable system battery supply')
    require(len(cells) == 1, 'multiple system battery supplies')
    cell = cells[0]
    inputs = {s['NAME']: int(s['ONLINE']) for s in supplies if 'ONLINE' in s and
              (s.get('TYPE', '').startswith('USB') or s.get('TYPE') == 'Mains')}
    need(inputs, 'USB/AC online state unavailable')
    need(all(k in cell for k in ('VOLTAGE_NOW', 'CURRENT_NOW', 'CAPACITY', 'TEMP', 'STATUS', 'PRESENT')),
         'missing gauge measurement')
    mv, temp, level = int(cell['VOLTAGE_NOW'])/1000, int(cell['TEMP']), int(cell['CAPACITY'])
    current = int(cell['CURRENT_NOW'])
    status = {'Charging': 2, 'Discharging': 3, 'Not charging': 4, 'Full': 5}.get(cell['STATUS'])
    plugged = any(inputs.values())
    evidence = dict(cell=cell.get('NAME'), mV=mv, deci_C=temp, percent=level, current_uA=current,
                    inputs=inputs, status=cell['STATUS'], framework_status=fw['status'],
                    framework_mV=fw['voltage'], framework_deci_C=fw['temperature'], framework_level=fw['level'])
    require(0 <= level <= 100 and 2500 <= mv <= 4550 and -100 <= temp <= 600
            and abs(current) <= 5_000_000 and cell['PRESENT'] == '1' and fw['present'] == 'true'
            and int(fw['scale']) == 100 and abs(int(fw['level'])-level) <= 2
            and abs(int(fw['voltage'])-mv) <= 120 and abs(int(fw['temperature'])-temp) <= 20
            and all(v in (0, 1) for v in inputs.values()) and sum(inputs.values()) <= 1
            and plugged == ('true' in [fw['USB powered'], fw['AC powered']])
            and status == int(fw['status']) and (plugged or status in (3, 4)), evidence)
    return evidence


def sleep_counts(d):
    raw = d.shell('p=/sys/power/suspend_stats; if [ -r "$p/success" ] && [ -r "$p/fail" ]; then '
                  'cat "$p/success" "$p/fail"; else cat /sys/kernel/debug/suspend_stats; fi')
    if re.fullmatch(r'\d+\s+\d+', raw):
        return tuple(map(int, raw.split()))
    fields = dict(re.findall(r'^(success|fail):\s*(\d+)', raw, re.M))
    need(fields.keys() >= {'success', 'fail'}, 'kernel suspend success/fail counters unavailable')
    return int(fields['success']), int(fields['fail'])


@check('power.suspend')
def suspend(d):
    before = sleep_counts(d)
    need(d.opt.suspend, {'success': before[0], 'fail': before[1], 'fixture': 'use --suspend for one forced cycle'})
    udc = d.shell('for p in /sys/class/udc/*/state; do [ ! -r "$p" ] || cat "$p"; done')
    need(udc and 'configured' not in udc.splitlines(),
         'use a separate debug transport with USB data disconnected; active USB blocks deep sleep')
    boot_id = d.shell('cat /proc/sys/kernel/random/boot_id')
    folder = d.scratch()
    if not d.opt.external_wake:
        # sysfs rejects a new alarm if one is already pending. Never clear/replace a charger alarm.
        try:
            d.shell('a=/sys/class/rtc/rtc0/wakealarm; [ -w "$a" ] && [ -z "$(cat "$a")" ] && echo +12 > "$a"')
        except Human as e:
            raise Human('RTC alarm unavailable, busy or restricted; prepare an external wake and use --external-wake: ' + str(e))
    task = f'timeout 50 svc power forcesuspend >{folder}/sleep.log 2>&1; echo $? >{folder}/sleep.done'
    d.shell('nohup sh -c ' + words(task) + ' </dev/null >/dev/null 2>&1 &')
    deadline = time.monotonic()+40
    while time.monotonic() < deadline:
        time.sleep(1)
        try:
            require(d.shell('cat /proc/sys/kernel/random/boot_id', timeout=3) == boot_id, 'device rebooted during suspend')
            done = d.shell(f'cat {folder}/sleep.done 2>/dev/null || true', timeout=3)
        except Human:
            continue
        if re.fullmatch(r'\d+', done):
            break
    else:
        raise Human('tablet did not report resume within 40 s; wake it and inspect kernel counters')
    require(d.shell('cat /proc/sys/kernel/random/boot_id') == boot_id, 'device rebooted during suspend')
    after = sleep_counts(d)
    msg = d.shell('cat ' + folder + '/sleep.log')
    need('SecurityException' not in msg and 'Permission Denial' not in msg, 'forceSuspend permission unavailable')
    obs = {'before': before, 'after': after, 'success_delta': after[0]-before[0], 'fail_delta': after[1]-before[1]}
    require(done == '0' and not msg.strip() and obs['success_delta'] >= 1 and obs['fail_delta'] == 0, obs)
    return obs


@check('memory.headroom')
def memory(d):
    info = dict(re.findall(r'^(MemTotal|MemAvailable):\s+(\d+) kB', d.shell('cat /proc/meminfo'), re.M))
    need(len(info) == 2, 'MemAvailable/MemTotal missing')
    total, avail = (round(int(info[k])/1024, 1) for k in ('MemTotal', 'MemAvailable'))
    obs = dict(total_MiB=total, available_MiB=avail, floor_MiB=d.opt.min_mem)
    require(d.opt.min_mem <= avail <= total, obs)
    return obs


@check('memory.zram')
def zram(d):
    swaps = d.shell('cat /proc/swaps')
    hit = re.search(r'^\S*/zram0\s+\S+\s+(\d+)\s+(\d+)\s+(-?\d+)', swaps, re.M)
    require(hit, 'zram0 is not active swap')
    size = int(d.shell('cat /sys/block/zram0/disksize'))
    obs = dict(disk_bytes=size, active_KiB=int(hit[1]), used_KiB=int(hit[2]), priority=int(hit[3]))
    require(size > 0 and 0 < int(hit[1])*1024 <= size and int(hit[2]) <= int(hit[1]), obs)
    return obs


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--serial', help='adb serial or ANDROID_SERIAL')
    p.add_argument('--only', metavar='GROUP[,ID...]', help='run matching groups/check IDs (see --list)')
    p.add_argument('--list', action='store_true', help='print check IDs without invoking adb')
    p.add_argument('--ping', type=ipaddress.IPv4Address, help='known ICMP responder on test WLAN (default gateway)')
    p.add_argument('--bt-name', help='unique advertised name of a nearby unpaired discovery fixture')
    p.add_argument('--bluez-peer', help='tablet Bluetooth address as seen from Linux; allow persistent bond')
    p.add_argument('--bluez-source', help='incoming BlueZ Pulse/PipeWire source name for this tablet')
    p.add_argument('--outdoors', action='store_true', help='sample GNSS while a GPS client is active outside')
    p.add_argument('--sd-inserted', action='store_true', help='operator confirms a portable microSD is inserted')
    p.add_argument('--suspend', action='store_true', help='force one suspend with 12 s RTC wake')
    p.add_argument('--external-wake', action='store_true', help='use a prepared external wake fixture instead of RTC')
    p.add_argument('--min-mem', type=int, default=64, metavar='MiB', help='minimum available memory, default 64 MiB')
    args = p.parse_args()
    if args.list:
        print('\n'.join(CHECKS))
        return 0
    if args.bluez_peer and not re.fullmatch(r'(?:[\da-fA-F]{2}:){5}[\da-fA-F]{2}', args.bluez_peer):
        p.error('--bluez-peer must be a Bluetooth address')
    if args.min_mem < 1 or (args.external_wake and not args.suspend):
        p.error('use a positive memory floor and supply --suspend with --external-wake')
    groups = args.only.split(',') if args.only else []
    if any(g not in CHECKS and not any(k.split('.')[0] == g for k in CHECKS) for g in groups):
        p.error('unknown check or group; see --list')
    d = Target(args)
    ok = record(d, 'target', target) == 'pass'

    def unavailable(_):
        raise Human('Android boot incomplete; rerun after sys.boot_completed=1' if ok
                    else 'target preflight did not pass')

    for name in sorted(CHECKS, key=lambda k: k == 'security.denials'):
        if groups and name not in groups and name.split('.')[0] not in groups:
            continue
        ready = ok and (name.startswith('boot.') or d.props.get('sys.boot_completed') == '1')
        record(d, name, CHECKS[name] if ready else unavailable)
    counts = Counter(r['status'] for r in d.results)
    print(json.dumps(dict(schema=1, utc=datetime.now(timezone.utc).isoformat(),
                          counts=dict(counts), checks=d.results), allow_nan=False, separators=(',', ':')))
    return 1 if counts['fail'] else 2 if counts['needs-human'] else 0


if __name__ == '__main__':
    sys.exit(main())
