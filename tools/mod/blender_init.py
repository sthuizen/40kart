"""Enable the official STK tools for this project-scoped Blender session."""
from pathlib import Path
import sys

import addon_utils
import bpy

workspace = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(workspace / "stk-blender"))
for name in ("io_scene_spm", "io_antarctica_scene"):
    addon_utils.enable(name, default_set=True, persistent=True)
    if not addon_utils.check(name)[1]:
        raise RuntimeError(f"Unable to enable {name}")
bpy.context.preferences.addons["io_antarctica_scene"].preferences.stk_assets_path = str(
    workspace / "stk-assets"
)
print("STK Blender exporters enabled; asset directory:", workspace / "stk-assets")
