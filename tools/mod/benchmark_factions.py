"""Compare local handling modes with paired seeds and rotating start slots."""
import argparse
import csv
import math
import os
from pathlib import Path
import re
import statistics
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
ROSTER = ET.parse(ROOT / 'data/warhammer/roster.xml').getroot()
IDS = [node.attrib['id'] for node in ROSTER]
TRACKS = [t.attrib['id'] for t in ET.parse(
    ROOT / 'data/grandprix/5_warhammer_circuit.grandprix').getroot()]


LINES = ET.parse(ROOT / 'data/warhammer/racing-lines.xml').getroot()


def race(task):
    track, direction, rotation, seed, mode, difficulty, laps = task
    grid = IDS[rotation:] + IDS[:rotation]
    command = [str(ROOT / 'tools/mod/play.sh'), '--no-graphics', '--no-sound',
               '--race-now', '--log=0', '--log=nocolor', '--numkarts=8',
               '--seed=' + str(seed), '--difficulty=' + str(difficulty),
               '--profile-laps=' + str(laps), '--track=' + track,
               '--kart=' + grid[-1], '--ai=' + ','.join(grid[:-1])]
    if direction == 'reverse':
        command.append('--reverse')
    with tempfile.TemporaryDirectory() as home:
        env = dict(os.environ, STK_CONFIG_HOME=home, STK_DATA_HOME=home + '/data',
                   SDL_VIDEODRIVER='offscreen', FORTYKART_HANDLING=mode)
        proc = subprocess.run(command, cwd=ROOT, env=env, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, timeout=120, text=True)
    log = re.sub(r'\x1b\[[0-9;]*m', '', proc.stdout)
    if proc.returncode or '[fatal' in log or '[error' in log:
        raise RuntimeError((task, log[-3000:], [l for l in log.splitlines() if '[error' in l]))
    bends = LINES.findall(f'{track}/{direction}/bend')
    if bends and f'RacingLines: {track} {direction} bends={len(bends)}' not in log:
        raise ValueError((task, 'Missing or incomplete racing line'))
    stats = {}
    traces = []
    for line in log.splitlines():
        if 'RescueTrace: ' in line:
            name, *values = line.partition('RescueTrace: ')[2].split()
            traces.append(dict(track=track, direction=direction, seed=seed, mode=mode,
                               kart=name, **dict(item.split('=') for item in values)))
        if 'Handling: ' in line:
            name, *values = line.partition('Handling: ')[2].split()
            stats[name] = {k: float(v) for k, v in (item.split('=') for item in values)}
    rows = []
    for line in log.splitlines():
        fields = line.partition('profile: ')[2].split()
        if not fields or fields[0] not in IDS:
            continue
        name, _, start, finish, time = fields[:5]
        if (grid[int(start)-1] != name or not 0 < float(time) < 3600 or
                any(not 0 <= float(fields[i]) <= float(time) for i in [8, 11])):
            raise ValueError((task, line))
        rows.append(dict(track=track, direction=direction, seed=seed, mode=mode,
                         difficulty=difficulty, laps=laps, kart=name,
                         start=int(start), finish=int(finish), seconds=float(time),
                         rescues=int(fields[9]), **stats[name]))
    if sorted(r['kart'] for r in rows) != sorted(IDS) or sorted(
            r['finish'] for r in rows) != list(range(1, 9)):
        raise ValueError((task, rows, log[-2000:]))
    if sum(r['rescues'] for r in rows) != len(traces):
        raise ValueError((task, 'Incomplete rescue log'))
    return rows, traces


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jobs', type=int, default=3)
    parser.add_argument('--rotations', type=int, choices=range(1, 9), default=8)
    parser.add_argument('--difficulty', type=int, choices=range(4), default=2)
    parser.add_argument('--laps', type=int, choices=range(1, 10), default=1)
    parser.add_argument('--track', choices=TRACKS)
    parser.add_argument('--output', type=Path, default=Path('balance.csv'))
    parser.add_argument('--direction', choices=['forward', 'reverse', 'both'], default='forward')
    parser.add_argument('--repeats', type=int, default=1)
    parser.add_argument('--traces', type=Path, help='Optional CSV of rescue locations')
    args = parser.parse_args()
    if args.jobs < 1 or args.repeats < 1:
        parser.error('jobs and repeats must be positive')
    if args.traces and args.traces.resolve() == args.output.resolve():
        parser.error('use separate paths for results and traces')
    directions = ['forward', 'reverse'] if args.direction == 'both' else [args.direction]
    tracks = [args.track] if args.track else TRACKS
    tasks = [(track, direction, i, 17 + rep*8 + i, mode, args.difficulty, args.laps)
             for track in tracks for direction in directions for rep in range(args.repeats)
             for i in range(args.rotations) for mode in ('classic', 'faction')]
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        rows, traces = [], []
        for group, events in pool.map(race, tasks):
            rows.extend(group)
            traces.extend(events)
    for kart in ROSTER:
        samples = [r for r in rows if r['kart'] == kart.get('id')]
        # Compare the actual per-kart physics, including the two drift levels.
        checks = [
            ('power', 'engine', 'power', 0),
            ('speed', 'engine', 'max-speed', 0),
            ('plasma', 'nitro', 'consumption', 0),
            ('draft', 'slipstream', 'min-collect-time', 0),
            ('duration', 'nitro', 'duration', 0),
            ('drift', 'skid', 'time-till-bonus', 0),
            ('recovery', 'rescue', 'duration', 0),
            ('surge', 'nitro', 'max-speed-increase', 0),
            ('launch', 'startup', 'boost', 0),
            ('bonus', 'skid', 'bonus-time', -1),
        ]
        for key, path, attr, index in checks:
            node = kart.find(path)
            factor = float(node.get(attr, '*1').split()[index][1:]) if node is not None else 1
            for classic, faction in zip(samples[::2], samples[1::2]):
                if not math.isclose(faction[key], classic[key]*factor, abs_tol=0.001):
                    raise ValueError((key, classic, faction))

        def average(mode):
            return statistics.mean(r['finish'] for r in samples if r['mode'] == mode)
        print(f"{kart.get('id'):22}  {average('classic'):.2f} -> {average('faction'):.2f}")
    if args.traces:
        with args.traces.open('w', newline='') as out:
            fields = 'track direction seed mode kart distance speed x y z tick'.split()
            writer = csv.DictWriter(out, fieldnames=fields)
            writer.writeheader()
            writer.writerows(traces)
    with args.output.open('w', newline='') as out:
        writer = csv.DictWriter(out, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print(len(tasks), 'races,', len(rows), 'finishes,', sum(r['rescues'] for r in rows), 'rescues')


if __name__ == '__main__':
    main()
