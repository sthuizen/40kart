"""Assemble a standalone Windows build with the exact base/mod asset set."""
import argparse
from pathlib import Path
import shutil
import sys

CODE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(CODE / 'tools/mod'))
from collect_notices import collect_notices, DOCS
parser = argparse.ArgumentParser()
parser.add_argument('--assets', required=True, type=Path)
parser.add_argument('--bin', required=True, type=Path)
parser.add_argument('--output', required=True, type=Path)
parser.add_argument('--runtime-dir', type=Path, help='LLVM/MinGW target runtime DLL directory')
args = parser.parse_args()
if args.output.exists():
    raise SystemExit('Use a fresh staging directory')
shutil.copytree(args.bin, args.output, ignore=shutil.ignore_patterns('*.pdb', '*.debug', '*.a'))
if args.runtime_dir:
    runtimes = list(args.runtime_dir.glob('*.dll'))
    assert runtimes, 'No target runtime DLLs found'
    for runtime in runtimes:
        shutil.copy2(runtime, args.output / runtime.name)
    assert (args.output / 'libc++.dll').is_file(), 'OpenAL requires the LLVM C++ runtime'
shutil.copytree(args.assets, args.output / 'data', ignore=shutil.ignore_patterns('.svn', '.git'))
shutil.copytree(CODE / 'data', args.output / 'data', dirs_exist_ok=True)
for notice in DOCS:
    shutil.copy2(CODE / notice, args.output / notice)
shutil.copy2(CODE / 'tools/mod/windows/40kart.ico', args.output / '40kart.ico')
shutil.copy2(CODE / 'tools/mod/windows/RELEASE.md', args.output / 'NETWORK-TEST.md')
licenses = args.output / 'source-and-licenses'
collect_notices(licenses, args.assets)
shutil.copy2(CODE / 'mods/README.md', licenses / 'MOD-README.md')
(licenses / 'SOURCE.txt').write_text(
    '40-K(art) source: https://github.com/sthuizen/40kart\n'
    'The release tag identifies the exact corresponding source.\n'
    'Base assets: SVN revision 18627, https://svn.code.sf.net/p/supertuxkart/code/stk-assets\n'
    'Asset and voice credits/licenses are retained alongside their files in data/.\n')
for dll in args.output.glob('*.dll'):
    assert dll.stat().st_size > 0
assert (args.output / 'supertuxkart.exe').is_file()
assert (args.output / 'data/supertuxkart.git').is_file()
print('Standalone game assembled:', args.output)
