#!/usr/bin/env bash
set -euo pipefail
code_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
options=()
if command -v ccache >/dev/null; then
  options+=(-DCMAKE_C_COMPILER_LAUNCHER=ccache -DCMAKE_CXX_COMPILER_LAUNCHER=ccache)
  export CCACHE_DIR="${CCACHE_DIR:-$code_dir/../.local/ccache}"
fi
# Respect an existing CMake generator, and allow plain Make on minimal installs.
if [[ ! -f "$code_dir/build/mod/CMakeCache.txt" ]] && command -v ninja >/dev/null; then
  options+=(-G Ninja)
fi
cmake -S "$code_dir" -B "$code_dir/build/mod" \
  -DCMAKE_BUILD_TYPE=RelWithDebInfo -DCMAKE_EXPORT_COMPILE_COMMANDS=ON \
  -DBUILD_RECORDER=OFF "${options[@]}" "$@"
if [[ ! -e "$code_dir/compile_commands.json" && ! -L "$code_dir/compile_commands.json" ]]; then
  ln -s build/mod/compile_commands.json "$code_dir/compile_commands.json"
fi
# Leave memory and CPU time available for the desktop and asset editors.
cmake --build "$code_dir/build/mod" --parallel "${BUILD_JOBS:-4}"
