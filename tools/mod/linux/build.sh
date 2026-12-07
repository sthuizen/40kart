#!/usr/bin/env bash
set -euo pipefail
code_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)
export CCACHE_DIR="${CCACHE_DIR:-$code_dir/.ccache-linux}"
cmake -S "$code_dir" -B "$code_dir/build/linux-package" -G Ninja \
  -DCMAKE_BUILD_TYPE=STKRelease -DCHECK_ASSETS=OFF -DBUILD_RECORDER=OFF \
  -DNO_SHADERC=ON -DUSE_WIIUSE=OFF \
  -DCMAKE_C_COMPILER_LAUNCHER=ccache -DCMAKE_CXX_COMPILER_LAUNCHER=ccache
cmake --build "$code_dir/build/linux-package" --parallel "${BUILD_JOBS:-4}"
