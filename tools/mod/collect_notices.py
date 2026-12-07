"""Collect existing notices unchanged for installers or a supplemental ZIP."""
import argparse
from pathlib import Path
import shutil
import tempfile
import zipfile

CODE = Path(__file__).resolve().parents[2]
DOCS = ('COPYING', 'LICENSE.md', 'IP_NOTICE.md', 'THIRD_PARTY_NOTICES.md')


def collect_notices(destination, assets=None):
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    for name in DOCS:
        shutil.copy2(CODE / name, destination / name)
    shutil.copytree(CODE / 'licenses', destination / 'licenses', dirs_exist_ok=True)
    # Copy the preserved notices identified by the inventory, not a new blanket licence.
    import json
    inventory = json.loads((CODE / 'licenses/provenance.json').read_text())
    for item in inventory['notices']:
        source = CODE / item['path']
        target = destination / 'preserved' / item['path']
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
    if assets:
        assets = Path(assets)
        for item in inventory.get('base_assets', {}).get('notices', []):
            path = item['path'].split('/', 1)[1]
            target = destination / 'preserved/stk-assets' / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(assets / path, target)
    # Some vendors carry the licence in their headers rather than a named file.
    for path in ('lib/angelscript/include/angelscript.h', 'lib/mcpp/system.H',
                 'lib/graphics_utils/mipmap/imgresize.c'):
        target = destination / 'preserved' / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(CODE / path, target)
    (destination / 'README.txt').write_text(
        '40-K(art) supplemental source, copyright and licence notices, audit 2026-12-07.\n'
        'The v0.1.0 test installer predates this consolidated audit. This supplement does not\n'
        'change that binary or clear Warhammer IP / Dawn of War recording permissions.\n'
        'Read IP_NOTICE.md, LICENSE.md, THIRD_PARTY_NOTICES.md and the preserved notices.\n'
        'Source and issue tracker: https://github.com/sthuizen/40kart\n'
        'The source tag on a binary release identifies its game code; the notices supplement\n'
        'is identified separately and is not a replacement for corresponding source.\n')
    return destination


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path, help='Output ZIP file')
    parser.add_argument('--assets', type=Path, default=CODE.parent / 'stk-assets')
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='40kart-notices-') as folder:
        root = collect_notices(Path(folder), args.assets)
        with zipfile.ZipFile(args.output, 'w', zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(root.rglob('*')):
                if path.is_file():
                    archive.write(path, path.relative_to(root))
    print('Wrote', args.output)
