#!/usr/bin/env bash
# Run only inside the disposable AlmaLinux 8 build container.
set -euo pipefail
dnf -y install dnf-plugins-core epel-release
dnf config-manager --set-enabled powertools
dnf -y install gcc-c++ cmake make ninja-build pkgconf-pkg-config \
  libcurl-devel freetype-devel harfbuzz-devel libjpeg-turbo-devel libogg-devel \
  openal-soft-devel libpng-devel SDL2-devel libvorbis-devel openssl-devel \
  zlib-devel rpm-build patchelf python39 subversion git ccache zstd which
