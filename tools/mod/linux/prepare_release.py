"""Stage candidates privately; never overwrite a published package release."""
import json
import os
from pathlib import Path
import re
import subprocess

version = os.environ['PACKAGE_VERSION']
assert re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version), version
tag = '40kart-linux-v' + version
notes_file = Path(os.environ.get('RUNNER_TEMP', '/tmp')) / '40kart-linux-release.md'
notes_file.write_text(Path('tools/mod/linux/RELEASE.md').read_text().replace('0.1.1', version))
result = subprocess.run(['gh','release','view',tag,'--json','isDraft,body'],capture_output=True,text=True)
if result.returncode == 0:
    release = json.loads(result.stdout)
    if not release['isDraft'] or '<!-- 40kart-linux-package-workflow -->' not in release['body']:
        raise SystemExit('Release already exists; use a new version. Published releases are not replaced.')
    subprocess.run(['gh','release','edit',tag,'--target',os.environ['GITHUB_SHA'],
        '--notes-file',str(notes_file)],check=True)
else:
    subprocess.run(['gh','release','create',tag,'--target',os.environ['GITHUB_SHA'],
        '--draft','--prerelease','--title',f'40-K(art) {version} - Linux DEB and RPM',
        '--notes-file',str(notes_file)],check=True)
