"""Run a LAN server and two real ENet clients through a complete faction race.

Uses fresh local profiles and a filtered view of the installed assets to make
the requested circuit the only race choice. No accounts, public services or user saves used.
Works with both the Linux workspace and the installed Windows package.
"""
import argparse
import os
from pathlib import Path
import re
import socket
import subprocess
import time
import xml.etree.ElementTree as ET

CODE = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser()
parser.add_argument('--exe', type=Path, default=CODE / 'build/mod/bin/supertuxkart')
parser.add_argument('--game-dir', type=Path, help='Installed game root when --exe is a launcher wrapper')
parser.add_argument('--work', type=Path, default=CODE.parent / '.local/network-test')
parser.add_argument('--timeout', type=int, default=360)
parser.add_argument('--track', default='macragge_outpost')
args = parser.parse_args()
exe = args.exe.resolve()
work = args.work.resolve()
work.mkdir(parents=True, exist_ok=True)
game_dir = args.game_dir.resolve() if args.game_dir else exe.parent
standalone = (game_dir / 'data/warhammer/roster.xml').is_file()
data = game_dir / 'data' if standalone else CODE / 'data'
assets = None if standalone else CODE.parent / 'stk-assets'


def link(source, target):
    if target.exists():
        return
    if os.name == 'nt' and source.is_dir():
        subprocess.run(['cmd', '/c', 'mklink', '/J', str(target), str(source)],
                       check=True, stdout=subprocess.DEVNULL)
    else:
        target.symlink_to(source, target_is_directory=source.is_dir())


# Override only the track discovery list, keeping all actual meshes/textures intact.
circuit = ET.parse(data / 'grandprix/5_warhammer_circuit.grandprix').getroot()
if args.track not in {t.get('id') for t in circuit}:
    parser.error('choose a track from the Faction Circuit')
fixture = work / ('fixture-' + args.track)
for source, name in ((data, 'data'), (assets, 'assets')):
    if source is None:
        continue
    dest = fixture / name
    dest.mkdir(parents=True, exist_ok=True)
    for entry in source.iterdir():
        if entry.name not in ('tracks', '.svn', '.git'):
            link(entry, dest / entry.name)
trackdir = fixture / 'data/tracks'
trackdir.mkdir(exist_ok=True)
assert (data / 'tracks' / args.track / 'track.xml').is_file()
link(data / 'tracks' / args.track, trackdir / args.track)
roster = ET.parse(data / 'warhammer/roster.xml').getroot()
allowed = {node.get('id') for node in roster}
assert {n.get('name') for n in ET.parse(data / 'official_karts.xml').getroot()} == allowed

with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
    sock.bind(('127.0.0.1', 0))
    port = sock.getsockname()[1]
server_config = work / 'server.xml'
root = ET.Element('server-config', version='6')
for name, value in {'server-name':'40Kart network check', 'wan-server':'false',
        'owner-less':'true', 'start-game-counter':'3', 'min-start-game-players':'2',
        'voting-timeout':'3', 'track-voting':'false', 'auto-game-time-ratio':'0.1',
        'auto-end':'true', 'ai-handling':'false', 'server-difficulty':'2',
        'live-players':'false'}.items():
    ET.SubElement(root, name, value=value)
ET.ElementTree(root).write(server_config, encoding='utf-8', xml_declaration=True)
processes = []
handles = []


def start(name, extra):
    profile = work / name
    config = profile / 'supertuxkart/config-0.10'
    config.mkdir(parents=True, exist_ok=True)
    cfg = ET.Element('stkconfig', version='8')
    ET.SubElement(cfg, 'enable_internet', value='2')
    ET.SubElement(cfg, 'kart', value='ultramarine_trike')
    ET.ElementTree(cfg).write(config / 'config.xml', encoding='utf-8', xml_declaration=True)
    env = dict(os.environ, APPDATA=str(profile), XDG_CONFIG_HOME=str(profile),
        XDG_DATA_HOME=str(profile / 'data'), XDG_CACHE_HOME=str(profile / 'cache'),
        SUPERTUXKART_DATADIR=str(fixture), SUPERTUXKART_ASSETS_DIR=str(fixture / ('assets' if assets else 'data')) + '/')
    # Exercise the local preview's fallback against a classic client and server.
    env['FORTYKART_HANDLING'] = 'faction' if name == 'client1' else 'classic'
    log = work / (name + '.log')
    output = log.open('w')
    handles.append(output)
    proc = subprocess.Popen([str(exe), '--no-graphics', '--no-sound', '--log=0',
        '--log=nocolor', '--stdout-dir=' + str(profile), *extra],
        cwd=exe.parent, env=env, stdout=output, stderr=subprocess.STDOUT)
    processes.append(proc)
    return log


def read(log):
    return re.sub(r'\x1b\[[0-9;]*m', '', log.read_text(errors='replace'))


try:
    server = start('server', ['--server-config='+str(server_config), '--lan-server=40Kart test', '--port='+str(port)])
    time.sleep(2)
    clients = [start('client'+str(i), ['--connect-now=127.0.0.1:'+str(port),
        '--network-ai=1', '--network-client-audit', '--auto-connect']) for i in (1, 2)]
    deadline = time.monotonic() + args.timeout
    while time.monotonic() < deadline:
        logs = [read(p) for p in (server, *clients)]
        if any(p.poll() is not None for p in processes):
            raise AssertionError('A network process exited early: ' + str([p.returncode for p in processes]))
        if all('Server notified that the race is finished.' in t for t in logs[1:]):
            assert 'The game is considered finished.' in logs[0]
            assert all('Player configuration ready.' in t for t in logs)
            assert sum('has finished loading world' in line for line in logs[0].splitlines()) >= 2
            assert all(args.track in t for t in logs)
            assert not any('[fatal' in t.lower() or 'incompatible karts / tracks' in t for t in logs)
            print(f'PASS: LAN server and two clients finished {args.track} with the eight-faction roster.', flush=True)
            break
        time.sleep(1)
    else:
        raise AssertionError('Network race timed out; inspect logs in ' + str(work))
except Exception:
    for path in work.glob('*.log'):
        print('\n' + path.name + '\n' + read(path)[-6000:], flush=True)
    raise
finally:
    for proc in reversed(processes):
        proc.terminate()
    for proc in processes:
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
    for output in handles:
        output.close()
