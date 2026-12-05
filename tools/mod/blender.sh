#!/usr/bin/env bash
set -euo pipefail
code_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
workspace=$(dirname -- "$code_dir")
export BLENDER_USER_CONFIG="$workspace/.local/blender-config"
export BLENDER_USER_SCRIPTS="$workspace/.local/blender-scripts"
mkdir -p "$BLENDER_USER_CONFIG" "$BLENDER_USER_SCRIPTS/addons"
for addon in io_scene_spm io_antarctica_scene; do
  if [[ ! -e "$BLENDER_USER_SCRIPTS/addons/$addon" ]]; then
    ln -s "$workspace/stk-blender/$addon" "$BLENDER_USER_SCRIPTS/addons/$addon"
  fi
done
exec blender "$@" --python "$code_dir/tools/mod/blender_init.py"
