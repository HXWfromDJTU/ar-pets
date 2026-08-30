"""Convert a GLB model to an AR Quick Look-compatible USDZ with Blender.

Run through Blender and pass the source and destination after ``--``:

    blender --background --factory-startup --python this_file.py -- in.glb out.usdz
"""

from pathlib import Path
import math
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

has_animation = bool(bpy.data.actions)
has_armatures = bool(bpy.data.armatures)
has_shapekeys = any(
    object_.type == "MESH" and object_.data.shape_keys is not None
    for object_ in bpy.data.objects
)

if has_animation:
    animation_ranges = [tuple(action.frame_range) for action in bpy.data.actions]
    for object_ in bpy.data.objects:
        if object_.animation_data is None:
            continue
        for track in object_.animation_data.nla_tracks:
            animation_ranges.extend(
                (strip.frame_start, strip.frame_end) for strip in track.strips
            )

    if animation_ranges:
        bpy.context.scene.frame_start = math.floor(
            min(frame_range[0] for frame_range in animation_ranges)
        )
        bpy.context.scene.frame_end = math.ceil(
            max(frame_range[1] for frame_range in animation_ranges)
        )

result = bpy.ops.wm.usd_export(
    filepath=str(destination_path),
    export_animation=has_animation,
    export_hair=False,
    export_uvmaps=True,
    export_mesh_colors=True,
    export_normals=True,
    export_materials=True,
    export_armatures=has_armatures,
    only_deform_bones=has_armatures,
    export_shapekeys=has_shapekeys,
    use_instancing=not has_animation,
    merge_parent_xform=False,
    xform_op_mode="TRS",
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

print(
    "Preserved: "
    f"animation={has_animation}, armatures={has_armatures}, "
    f"shapekeys={has_shapekeys}, "
    f"frames={bpy.context.scene.frame_start}-{bpy.context.scene.frame_end}"
)
print(f"Exported {destination_path}")
