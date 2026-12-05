#!/usr/bin/env bash
set -euo pipefail
code_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
workspace=$(dirname -- "$code_dir")
mkdir -p "$workspace/.local/game-config" "$workspace/.local/cache" "$workspace/.local/data"
export SUPERTUXKART_DATADIR="$code_dir"
export SUPERTUXKART_ASSETS_DIR="$workspace/stk-assets"
export XDG_CONFIG_HOME="$workspace/.local/game-config"
export XDG_CACHE_HOME="$workspace/.local/cache"
export XDG_DATA_HOME="$workspace/.local/data"
exec "$code_dir/build/mod/bin/supertuxkart" "$@"
