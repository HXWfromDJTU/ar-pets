"""Convert a GLB model to an AR Quick Look-compatible USDZ with Blender.

Run through Blender and pass the source and destination after ``--``:

    blender --background --factory-startup --python this_file.py -- in.glb out.usdz
"""

from pathlib import Path
import re
import sys

import bpy


def script_arguments() -> tuple[Path, Path]:
    if "--" not in sys.argv:
        raise SystemExit("Expected arguments after --: <source.glb> <destination.usdz>")

    arguments = sys.argv[sys.argv.index("--") + 1 :]
    if len(arguments) != 2:
        raise SystemExit("Usage: ... -- <source.glb> <destination.usdz>")

    source = Path(arguments[0]).expanduser().resolve()
    destination = Path(arguments[1]).expanduser().resolve()

    if not source.is_file():
        raise SystemExit(f"Source model does not exist: {source}")
    if destination.suffix.lower() != ".usdz":
        raise SystemExit("Destination must end in .usdz")

    destination.parent.mkdir(parents=True, exist_ok=True)
    return source, destination


source_path, destination_path = script_arguments()
root_name = re.sub(r"[^A-Za-z0-9_]", "", destination_path.stem) or "Model"
if root_name[0].isdigit():
    root_name = f"Model{root_name}"

bpy.ops.wm.read_factory_settings(use_empty=True)

if bpy.ops.import_scene.gltf(filepath=str(source_path)) != {"FINISHED"}:
    raise SystemExit(f"Blender could not import {source_path}")

result = bpy.ops.wm.usd_export(
    filepath=str(destination_path),
    export_animation=False,
    export_hair=False,
    export_uvmaps=True,
    export_mesh_colors=True,
    export_normals=True,
    export_materials=True,
    export_armatures=False,
    export_shapekeys=False,
    use_instancing=True,
    generate_preview_surface=True,
    export_textures_mode="NEW",
    overwrite_textures=True,
    relative_paths=True,
    root_prim_path=f"/{root_name}",
    export_custom_properties=False,
    author_blender_name=False,
    allow_unicode=False,
    export_lights=False,
    export_cameras=False,
    triangulate_meshes=False,
    usdz_downscale_size="2048",
    convert_scene_units="METERS",
)

if result != {"FINISHED"}:
    raise SystemExit(f"Blender could not export {destination_path}")

print(f"Exported {destination_path}")
