"""Refresh provenance without inferring permissions or relicensing source assets."""
import hashlib
import json
import os
from pathlib import Path

CODE = Path(__file__).resolve().parents[2]
OUT = CODE / 'licenses/provenance.json'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def notices(root, prefix):
    result = []
    for directory, folders, files in os.walk(root):
        folders[:] = sorted(f for f in folders if f not in ('.git', '.svn', '__pycache__', 'build'))
        for name in sorted(files):
            low = name.lower()
            if any(t in low for t in ('license', 'licence', 'copying', 'credits')) or low == 'copyright':
                path = Path(directory) / name
                if path.suffix.lower() in ('.png', '.jpg', '.spm', '.blend'):
                    continue
                result.append(dict(path=prefix + path.relative_to(root).as_posix(), sha256=digest(path)))
    return result

voices = []
for manifest in sorted((CODE / 'data/karts').glob('*/voice-sources.json')):
    info = json.loads(manifest.read_text())
    for source in info['sources']:
        path = manifest.parent / source['file']
        voices.append(dict(path=path.relative_to(CODE).as_posix(), sha256=digest(path),
            game=info['game'], character=info['character'], catalog=info['catalog'],
            source_url=source['url'], source_sha256=source['source_sha256'],
            processing=info['processing'], manifest=manifest.relative_to(CODE).as_posix(),
            license='LicenseRef-DawnOfWar-Permission-Unverified', permission_record=None))
index = dict(schema_version=1, audit_date='2026-12-07', project='40-K(art)',
    repository='https://github.com/sthuizen/40kart',
    code_license='GPL-3.0-or-later; third-party file notices take precedence',
    underlying_warhammer_ip='Games Workshop Limited / applicable rights holders; permission not documented',
    notice_scope='Inventory of source records, not legal clearance. See LICENSE.md and IP_NOTICE.md.',
    notices=sum((notices(CODE / p, p + '/') for p in ('data', 'lib', 'mods/source')), []),
    voice_recordings=voices)
assets = CODE.parent / 'stk-assets'
if assets.exists():
    index['base_assets'] = dict(revision=18627,
        source='https://svn.code.sf.net/p/supertuxkart/code/stk-assets/',
        notices=notices(assets, 'stk-assets@18627/'))
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(json.dumps(index, indent=2, ensure_ascii=False) + '\n')
print(f'Indexed {len(index["notices"])} project/vendor notices and {len(voices)} third-party recordings; permission remains unverified.')
