#!/usr/bin/env bash
set -euo pipefail
code_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
workspace=$(dirname -- "$code_dir")
# Keep preview scores, ghosts and settings separate from classic races.
profile="$workspace/.local"
if [[ ${1:-} == --faction ]]; then
  export FORTYKART_HANDLING=faction
  shift
elif [[ ${1:-} == --classic ]]; then
  export FORTYKART_HANDLING=classic
  shift
fi
if [[ ${FORTYKART_HANDLING:-} == faction ]]; then
  profile="$profile/faction"
fi
config_dir="${STK_CONFIG_HOME:-$profile/game-config}"
mkdir -p "$config_dir" "$workspace/.local/cache" "${STK_DATA_HOME:-$profile/data}"
export SUPERTUXKART_DATADIR="$code_dir"
export SUPERTUXKART_ASSETS_DIR="$workspace/stk-assets"
export XDG_CONFIG_HOME="$config_dir"
export XDG_CACHE_HOME="$workspace/.local/cache"
export XDG_DATA_HOME="${STK_DATA_HOME:-$profile/data}"
exec "$code_dir/build/mod/bin/supertuxkart" "$@"
