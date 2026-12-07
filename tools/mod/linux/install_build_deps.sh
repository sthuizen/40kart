#!/usr/bin/env bash
# Run only inside the disposable AlmaLinux 8 build container.
set -euo pipefail
# Use AlmaLinux's HTTPS repository directly rather than a randomly selected
# mirror: a slow mirror can turn a small CI setup into a twenty-minute download.
# Existing repository signing keys and signature checks remain in effect.
/usr/libexec/platform-python - <<'PYREPOS'
import configparser
from pathlib import Path
paths = {'baseos': 'BaseOS', 'appstream': 'AppStream', 'extras': 'extras', 'powertools': 'PowerTools'}
for file in Path('/etc/yum.repos.d').glob('almalinux*.repo'):
    config = configparser.RawConfigParser()
    config.read(str(file))
    for section in config.sections():
        if section in paths:
            config.remove_option(section, 'mirrorlist')
            config.remove_option(section, 'metalink')
            config.set(section, 'baseurl', 'https://repo.almalinux.org/almalinux/$releasever/' + paths[section] + '/$basearch/os/')
    with file.open('w') as output:
        config.write(output)
PYREPOS
dnf() { command dnf --setopt=timeout=30 --setopt=retries=3 --setopt=max_parallel_downloads=10 "$@"; }
dnf -y install dnf-plugins-core epel-release
dnf config-manager --set-enabled powertools
dnf -y install gcc-c++ cmake make ninja-build pkgconf-pkg-config \
  libcurl-devel freetype-devel harfbuzz-devel libjpeg-turbo-devel libogg-devel \
  openal-soft-devel libpng-devel SDL2-devel libvorbis-devel openssl-devel \
  zlib-devel rpm-build patchelf python39 subversion git ccache zstd which
