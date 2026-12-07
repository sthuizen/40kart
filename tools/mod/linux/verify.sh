#!/usr/bin/env bash
# Run inside a fresh target-distribution container, as its root user.
set -euo pipefail
format=$1
architecture=$2
out=/verification
mkdir -p "$out"
if command -v apt-get >/dev/null; then
  export DEBIAN_FRONTEND=noninteractive
  apt-get update -qq
  apt-get install -y /packages/40kart_*_"$architecture".deb python3 xvfb xauth libgl1-mesa-dri libglx-mesa0
elif command -v dnf >/dev/null; then
  # AlmaLinux 8 needs PowerTools/EPEL for Xvfb on minimal container images.
  if grep -q 'VERSION_ID="8' /etc/os-release; then
    dnf -y install dnf-plugins-core epel-release
    dnf config-manager --set-enabled powertools
  elif grep -q 'AlmaLinux' /etc/os-release; then
    dnf -y install dnf-plugins-core epel-release
    dnf config-manager --set-enabled crb
  fi
  dnf -y install /packages/40kart-*.rpm python3 xorg-x11-server-Xvfb mesa-dri-drivers mesa-libGL
elif command -v zypper >/dev/null; then
  zypper --non-interactive --gpg-auto-import-keys refresh
  zypper --non-interactive --no-gpg-checks install /packages/40kart-*.rpm python3 xorg-x11-server-Xvfb Mesa-dri 'libGL.so.1()(64bit)'
else
  echo 'Unknown package manager' >&2
  exit 1
fi
python3 - <<'PYINFO'
import hashlib, json, os
from pathlib import Path
assert json.loads(Path('/opt/40kart/build-info.json').read_text())['source_commit'] == os.environ['EXPECTED_REVISION']
for item in json.loads(Path('/opt/40kart/source-and-licenses/linux-runtime.json').read_text())['libraries']:
    assert hashlib.sha256((Path('/opt/40kart/lib')/item['soname']).read_bytes()).hexdigest() == item['sha256'], item['soname']
PYINFO
cat /etc/os-release > "$out/os-release.txt"
ldd /opt/40kart/supertuxkart | tee "$out/ldd.txt"
if grep -q 'not found' "$out/ldd.txt"; then exit 1; fi
/opt/40kart/supertuxkart --version | tee "$out/version.txt"
python3 /work/tools/mod/check_network.py --exe /usr/bin/40kart --game-dir /opt/40kart --work /tmp/40kart-network --timeout 300 | tee "$out/network.txt"
Xvfb :99 -screen 0 1024x768x24 > "$out/xvfb.txt" 2>&1 &
xvfb_pid=$!
trap 'kill "$xvfb_pid" 2>/dev/null || true' EXIT
sleep 2
export DISPLAY=:99 LIBGL_ALWAYS_SOFTWARE=1
export XDG_CONFIG_HOME=/tmp/40kart-ui/config XDG_DATA_HOME=/tmp/40kart-ui/data XDG_CACHE_HOME=/tmp/40kart-ui/cache
if ! 40kart --interface-audit=menu --no-sound --gfx-preset=1 --disable-dynamic-lights --screensize=1024x768 --windowed > "$out/menu.log" 2>&1; then
  cat "$out/menu.log"
  # Capture a native backtrace if a new distribution exposes a graphics failure.
  if command -v apt-get >/dev/null; then apt-get install -y gdb;
  elif command -v dnf >/dev/null; then dnf -y install gdb;
  else zypper --non-interactive install gdb; fi
  gdb -batch -ex run -ex 'thread apply all bt' --args /opt/40kart/supertuxkart --interface-audit=menu --no-sound --gfx-preset=1 --disable-dynamic-lights --screensize=1024x768 --windowed > "$out/backtrace.txt" 2>&1 || true
  tail -n 120 "$out/backtrace.txt"
  exit 1
fi
grep -q 'page=menu screen=main_menu.stkgui skin=40kart racers=8' "$out/menu.log"
if grep -q '\[fatal' "$out/menu.log"; then cat "$out/menu.log"; exit 1; fi
cp /tmp/40kart-ui/data/supertuxkart/screenshots/*.png "$out/"
# Confirm exactly one global game launcher and no package-owned faction entries.
test -f /usr/share/applications/40kart.desktop
! find /usr/share/applications -name 'warhammer-kart-*.desktop' | grep -q .
test -f /opt/40kart/source-and-licenses/IP_NOTICE.md
echo 'PASS: installed package, dependencies, two-client LAN race, rendered menu and notices.' | tee "$out/result.txt"
