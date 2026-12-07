"""Build DEB/RPM packages from the AlmaLinux 8 binary, with a private runtime.

Graphics drivers, platform integration, libc and compiler runtimes stay native.
Every copied runtime library is recorded together with its RPM licence/source.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys

CODE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(CODE / 'tools/mod'))
from collect_notices import collect_notices, DOCS

parser = argparse.ArgumentParser()
parser.add_argument('--assets', type=Path, required=True)
parser.add_argument('--binary', type=Path, required=True)
parser.add_argument('--work', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('--version', default='0.1.1')
args = parser.parse_args()
assert re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', args.version)
arch = platform.machine()
assert arch in ('x86_64', 'aarch64'), arch
deb_arch = {'x86_64':'amd64','aarch64':'arm64'}[arch]
root = args.work.resolve() / 'root'
if root.exists():
    raise SystemExit('Use a fresh packaging work directory')
game = root / 'opt/40kart'
game.mkdir(parents=True)
shutil.copy2(args.binary, game / 'supertuxkart')
subprocess.run(['strip', str(game/'supertuxkart')], check=True)
shutil.copytree(args.assets, game/'data', ignore=shutil.ignore_patterns('.svn','.git'))
shutil.copytree(CODE/'data', game/'data', dirs_exist_ok=True)
for notice in DOCS:
    shutil.copy2(CODE/notice, game/notice)
collect_notices(game/'source-and-licenses', args.assets)

# Never ship a foreign libc, compiler runtime, GPU driver, or platform plugin stack.
# Native platform libraries prevent private old libraries breaking newer Mesa/audio.
NATIVE = re.compile(r'^(?:ld-linux|lib(?:c|m|dl|pthread|rt|resolv|util|anl|nss_[^.]+'
    r'|thread_db|gcc_s|stdc\+\+|GL[^.]*|OpenGL|EGL|GLES[^.]*|glapi|vulkan|drm[^.]*|gbm'
    r'|X[^.]*|xcb[^.]*|wayland[^.]*|xkbcommon[^.]*|asound[^.]*|pulse[^.]*'
    r'|udev|dbus-1|glib-2\.0|gobject-2\.0|gio-2\.0|gmodule-2\.0|gthread-2\.0'
    r'|fontconfig|systemd|selinux|sepol|mount|blkid|uuid|cap|cap-ng|expat|z|zstd|lzma|pcre2-[0-9]+|gcrypt|gpg-error|keyutils))\.so')

# Debian names for native platform SONAMEs; no guessed dependencies are published.
DEB = {
 'libc.so.6':'libc6 (>= 2.28)', 'libm.so.6':'libc6 (>= 2.28)',
 'libdl.so.2':'libc6 (>= 2.28)', 'libpthread.so.0':'libc6 (>= 2.28)',
 'librt.so.1':'libc6 (>= 2.28)', 'libresolv.so.2':'libc6 (>= 2.28)',
 'libutil.so.1':'libc6 (>= 2.28)', 'libanl.so.1':'libc6 (>= 2.28)',
 'libstdc++.so.6':'libstdc++6 (>= 8)', 'libgcc_s.so.1':'libgcc-s1 | libgcc1',
 'libGL.so.1':'libgl1', 'libGLX.so.0':'libglx0', 'libGLdispatch.so.0':'libglvnd0',
 'libOpenGL.so.0':'libopengl0', 'libEGL.so.1':'libegl1', 'libGLESv2.so.2':'libgles2',
 'libX11.so.6':'libx11-6', 'libX11-xcb.so.1':'libx11-xcb1', 'libXext.so.6':'libxext6',
 'libXcursor.so.1':'libxcursor1', 'libXi.so.6':'libxi6', 'libXfixes.so.3':'libxfixes3',
 'libXrandr.so.2':'libxrandr2', 'libXrender.so.1':'libxrender1', 'libXss.so.1':'libxss1',
 'libXinerama.so.1':'libxinerama1', 'libXxf86vm.so.1':'libxxf86vm1',
 'libXau.so.6':'libxau6', 'libXdmcp.so.6':'libxdmcp6', 'libxcb.so.1':'libxcb1',
 'libxcb-dri3.so.0':'libxcb-dri3-0', 'libxcb-present.so.0':'libxcb-present0',
 'libxcb-sync.so.1':'libxcb-sync1', 'libxcb-xfixes.so.0':'libxcb-xfixes0',
 'libwayland-client.so.0':'libwayland-client0', 'libwayland-cursor.so.0':'libwayland-cursor0',
 'libwayland-egl.so.1':'libwayland-egl1', 'libwayland-server.so.0':'libwayland-server0',
 'libxkbcommon.so.0':'libxkbcommon0', 'libxkbcommon-x11.so.0':'libxkbcommon-x11-0',
 'libasound.so.2':'libasound2 | libasound2t64', 'libpulse.so.0':'libpulse0',
 'libpulse-simple.so.0':'libpulse0', 'libudev.so.1':'libudev1', 'libdbus-1.so.3':'libdbus-1-3',
 'libglib-2.0.so.0':'libglib2.0-0 | libglib2.0-0t64',
 'libgobject-2.0.so.0':'libglib2.0-0 | libglib2.0-0t64',
 'libgio-2.0.so.0':'libglib2.0-0 | libglib2.0-0t64',
 'libgmodule-2.0.so.0':'libglib2.0-0 | libglib2.0-0t64',
 'libgthread-2.0.so.0':'libglib2.0-0 | libglib2.0-0t64',
 'libfontconfig.so.1':'libfontconfig1', 'libsystemd.so.0':'libsystemd0',
 'libselinux.so.1':'libselinux1', 'libsepol.so.1':'libsepol1 | libsepol2',
 'libmount.so.1':'libmount1', 'libblkid.so.1':'libblkid1', 'libuuid.so.1':'libuuid1',
 'libcap.so.2':'libcap2', 'libcap-ng.so.0':'libcap-ng0', 'libdrm.so.2':'libdrm2',
 'libgbm.so.1':'libgbm1', 'libexpat.so.1':'libexpat1', 'libz.so.1':'zlib1g',
 'libzstd.so.1':'libzstd1', 'liblzma.so.5':'liblzma5',
 'libpcre2-8.so.0':'libpcre2-8-0', 'libpcre2-16.so.0':'libpcre2-16-0',
 'libgcrypt.so.20':'libgcrypt20', 'libgpg-error.so.0':'libgpg-error0', 'libkeyutils.so.1':'libkeyutils1',
}
ldd = subprocess.check_output(['ldd', str(args.binary)], text=True)
assert 'not found' not in ldd, ldd
libraries = {}
for name, path in re.findall(r'^\s*(\S+) => (/[\S]+) ', ldd, re.M):
    libraries[name] = Path(path).resolve()
def needed(path):
    dynamic = subprocess.check_output(['readelf', '-d', str(path)], text=True)
    return re.findall(r'Shared library: \[(.+?)\]', dynamic)

# Follow only dependencies of the application and its private libraries. Do not
# bundle dependencies belonging solely to native system libraries/plugins.
selected = set()
pending = needed(args.binary)
while pending:
    name = pending.pop()
    if name in selected:
        continue
    # ldd prints the native ELF loader without the usual 'SONAME => path'.
    # It is supplied by glibc, not copied into the application runtime.
    if name.startswith('ld-linux'):
        continue
    assert name in libraries, 'Unresolved dependency: ' + name
    selected.add(name)
    if not NATIVE.match(name):
        pending.extend(needed(libraries[name]))
libraries = {name:libraries[name] for name in selected}
private = game/'lib'
private.mkdir()
# SDL/OpenAL can dlopen these platform backends without listing them in NEEDED.
native = set(('libGL.so.1', 'libEGL.so.1', 'libX11.so.6', 'libXext.so.6',
    'libXrandr.so.2', 'libXcursor.so.1', 'libXi.so.6', 'libXinerama.so.1',
    'libXss.so.1', 'libXfixes.so.3', 'libXrender.so.1', 'libXxf86vm.so.1',
    'libwayland-client.so.0', 'libwayland-cursor.so.0', 'libwayland-egl.so.1',
    'libxkbcommon.so.0', 'libasound.so.2', 'libpulse.so.0', 'libudev.so.1', 'libdbus-1.so.3'))
records = []
for name, path in sorted(libraries.items()):
    if NATIVE.match(name):
        # libpulsecommon is internal to the native PulseAudio library package.
        if name.startswith('libpulsecommon-'):
            native.add('libpulse.so.0')
        else:
            native.add(name)
        continue
    target = private/name
    shutil.copy2(path,target)
    subprocess.run(['patchelf','--set-rpath','$ORIGIN',str(target)],check=True)
    owner = subprocess.check_output(['rpm','-qf','--qf','%{NAME}\n',str(path)],text=True).strip()
    meta = subprocess.check_output(['rpm','-q','--qf','%{NAME}|%{VERSION}-%{RELEASE}|%{LICENSE}|%{SOURCERPM}|%{URL}',owner],text=True)
    record=dict(soname=name, sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                source_file=str(path), rpm=meta)
    records.append(record)
    for file in subprocess.check_output(['rpm','-ql',owner],text=True).splitlines():
        source = Path(file)
        if source.is_file() and '/usr/share/licenses/' in file:
            dest=game/'source-and-licenses/linux-runtime'/owner/source.relative_to('/usr/share/licenses')
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(source,dest)
subprocess.run(['patchelf','--set-rpath','$ORIGIN/lib',str(game/'supertuxkart')],check=True)
missing = native-set(DEB)
assert not missing, 'Add explicit Debian dependencies for native SONAMEs: '+str(missing)
(game/'source-and-licenses/linux-runtime.json').write_text(json.dumps(dict(
    baseline='AlmaLinux 8 / glibc 2.28', architecture=arch,
    libraries=records, native_libraries=sorted(native),
    modification='Private libraries copied from signed distro packages and given a private $ORIGIN RUNPATH; game binary stripped and given $ORIGIN/lib RUNPATH.',
    source='https://repo.almalinux.org/almalinux/8/; exact source RPM names are recorded per library.'),indent=2)+'\n')
(game/'build-info.json').write_text(json.dumps(dict(project='40-K(art)', version=args.version, source_commit=os.environ.get('CODE_REVISION'), asset_revision=18627, architecture=arch), indent=2)+'\n')
# Runtime resources and preserved source notices are data, not shell programs.
for resource_root in (game/'data', game/'source-and-licenses'):
    for resource in resource_root.rglob('*'):
        if resource.is_file():
            resource.chmod(0o644)
# Application files install without replacing a separately installed SuperTuxKart.
bin_dir=root/'usr/bin';bin_dir.mkdir(parents=True)
shutil.copy2(CODE/'tools/mod/linux/40kart',bin_dir/'40kart')
(bin_dir/'40kart').chmod(0o755)
apps=root/'usr/share/applications';apps.mkdir(parents=True)
(apps/'40kart.desktop').write_text((CODE/'data/supertuxkart.desktop').read_text().replace('Exec=supertuxkart','Exec=40kart'))
for size in (16,32,48,64,128,256,512):
    icon=root/f'usr/share/icons/hicolor/{size}x{size}/apps/40kart.png'
    icon.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(CODE/f'data/40kart_{size}.png',icon)
meta=root/'usr/share/metainfo';meta.mkdir(parents=True)
(meta/'io.github.sthuizen.FortyKart.metainfo.xml').write_text((CODE/'data/io.github.sthuizen.FortyKart.metainfo.xml').read_text().replace('<binary>supertuxkart</binary>','<binary>40kart</binary>'))
doc=root/'usr/share/doc/40kart';doc.mkdir(parents=True)
for notice in DOCS:shutil.copy2(CODE/notice,doc/notice)
# CPack writes both formats on the same baseline; no alien conversion.
deb_deps=', '.join(sorted({DEB[n] for n in native}|{'libgl1'}))
rpm_deps=', '.join(sorted({n+'()(64bit)' for n in native}|{'glibc >= 2.28','libGL.so.1()(64bit)','/bin/sh'}))
args.output.mkdir(parents=True,exist_ok=True)
config_dir=args.work.resolve()/'configuration'
config_dir.mkdir()
config=config_dir/'CMakeLists.txt'
config.write_text(f'''cmake_minimum_required(VERSION 3.12)
project(FortyKartPackages NONE)
set(CPACK_PACKAGE_NAME "40kart")
set(CPACK_PACKAGE_VERSION "{args.version}")
set(CPACK_PACKAGE_VENDOR "sthuizen / 40-K(art)")
set(CPACK_PACKAGE_CONTACT "https://github.com/sthuizen/40kart/issues")
set(CPACK_PACKAGE_DESCRIPTION_SUMMARY "40-K(art), an unofficial hobby kart racer based on SuperTuxKart")
set(CPACK_PACKAGE_DESCRIPTION "Eight faction racers, eight themed tracks, original scores and networking. Mixed licenses and third-party permission qualifications apply; see installed notices.")
set(CPACK_PACKAGE_HOMEPAGE_URL "https://github.com/sthuizen/40kart")
set(CPACK_INSTALLED_DIRECTORIES "{root};/")
set(CPACK_PACKAGE_DIRECTORY "{args.output.resolve()}")
set(CPACK_PACKAGING_INSTALL_PREFIX "/")
set(CPACK_DEBIAN_PACKAGE_ARCHITECTURE "{deb_arch}")
set(CPACK_DEBIAN_PACKAGE_SECTION "non-free/games")
set(CPACK_DEBIAN_PACKAGE_DEPENDS "{deb_deps}")
set(CPACK_DEBIAN_FILE_NAME "40kart_{args.version}_{deb_arch}.deb")
set(CPACK_DEBIAN_COMPRESSION_TYPE "gzip")
set(CPACK_RPM_PACKAGE_ARCHITECTURE "{arch}")
set(CPACK_RPM_PACKAGE_RELEASE "1")
set(CPACK_RPM_PACKAGE_LICENSE "GPL-3.0-or-later AND CC-BY-4.0 AND CC-BY-SA-4.0 AND LicenseRef-ThirdParty-See-Notices")
set(CPACK_RPM_PACKAGE_REQUIRES "{rpm_deps}")
set(CPACK_RPM_PACKAGE_AUTOREQPROV "no")
set(CPACK_RPM_SPEC_MORE_DEFINE "%global _build_id_links none\n%define __spec_install_post /bin/true")
set(CPACK_RPM_FILE_NAME "40kart-{args.version}-1.{arch}.rpm")
set(CPACK_RPM_COMPRESSION_TYPE "gzip")
set(CPACK_RESOURCE_FILE_LICENSE "{CODE / 'COPYING'}")
set(CPACK_THREADS 4)
include(CPack)
''')
config_build=args.work.resolve()/'cpack-build'
subprocess.run(['cmake','-S',str(config_dir),'-B',str(config_build)],check=True)
subprocess.run(['cpack','--config',str(config_build/'CPackConfig.cmake'),'-G','DEB;RPM'],check=True)
shutil.rmtree(args.output/'_CPackPackages', ignore_errors=True)
print('Built DEB and RPM:',arch,'native platform libraries:',','.join(sorted(native)))
