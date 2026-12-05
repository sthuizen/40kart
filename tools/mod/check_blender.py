"""Smoke-check the actual SPM export/import path using a disposable cube."""
from pathlib import Path
import runpy

import bpy

runpy.run_path(str(Path(__file__).with_name("blender_init.py")))
output = Path(__file__).resolve().parents[3] / "logs" / "export-check.spm"
output.parent.mkdir(exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
bpy.ops.mesh.primitive_cube_add()
material = bpy.data.materials.new("export-check")
material.use_nodes = True
bpy.context.object.data.materials.append(material)
result = bpy.ops.screen.spm_export(filepath=str(output), selection_type="selected")
assert result == {"FINISHED"} and output.stat().st_size > 0
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
assert bpy.ops.screen.spm_import(filepath=str(output)) == {"FINISHED"}
assert any(obj.type == "MESH" and len(obj.data.vertices) > 0 for obj in bpy.context.scene.objects)
print("PASS: SPM mesh exported and imported successfully:", output)
