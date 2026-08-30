"""Create animated Xiaomi SU7 GLB and USDZ assets with opening doors.

Run through Blender and pass the source GLB plus both destinations after ``--``:

    blender --background --factory-startup \
      --python scripts/create_su7_door_animation.py -- \
      public/models/Xiaomi-SU7.glb \
      public/models/Xiaomi-SU7-Doors.glb \
      public/models/Xiaomi-SU7-Doors.usdz
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Matrix, Vector


FPS = 30
CLOSED_FRAME = 1
OPEN_FRAME = 61
ANIMATION_NAME = "DoorsOpen"

# The source car points toward +Y. Each hinge rotates around local Z.
DOORS = {
    "DOOR1": {"hinge": (-0.90, 0.96, 0.0), "angle": -62.0},
    "DOOR2": {"hinge": (-0.90, -0.17, 0.0), "angle": -65.0},
    "DOOR3": {"hinge": (0.90, 0.96, 0.0), "angle": 62.0},
    "DOOR4": {"hinge": (0.90, -0.17, 0.0), "angle": 65.0},
}


def script_arguments() -> tuple[Path, Path, Path]:
    if "--" not in sys.argv:
        raise SystemExit(
            "Expected arguments after --: <source.glb> <destination.glb> "
            "<destination.usdz>"
        )

    arguments = sys.argv[sys.argv.index("--") + 1 :]
    if len(arguments) != 3:
        raise SystemExit(
            "Usage: ... -- <source.glb> <destination.glb> <destination.usdz>"
        )

    source, glb_destination, usdz_destination = (
        Path(argument).expanduser().resolve() for argument in arguments
    )

    if not source.is_file():
        raise SystemExit(f"Source model does not exist: {source}")
    if glb_destination.suffix.lower() != ".glb":
        raise SystemExit("GLB destination must end in .glb")
    if usdz_destination.suffix.lower() != ".usdz":
        raise SystemExit("USDZ destination must end in .usdz")
    if source == glb_destination:
        raise SystemExit("Keep the source GLB separate from the animated GLB")

    glb_destination.parent.mkdir(parents=True, exist_ok=True)
    usdz_destination.parent.mkdir(parents=True, exist_ok=True)
    return source, glb_destination, usdz_destination


def parent_keep_world(child: bpy.types.Object, parent: bpy.types.Object) -> None:
    world_transform = child.matrix_world.copy()
    local_transform = parent.matrix_world.inverted() @ world_transform
    child.parent = parent
    child.matrix_parent_inverse = Matrix.Identity(4)
    child.matrix_basis = local_transform


def add_door_animation() -> None:
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start = CLOSED_FRAME
    scene.frame_end = OPEN_FRAME

    missing = [name for name in DOORS if bpy.data.objects.get(name) is None]
    if missing:
        raise SystemExit(f"Source model is missing door objects: {', '.join(missing)}")

    for door_name, settings in DOORS.items():
        door = bpy.data.objects[door_name]
        hinge = bpy.data.objects.new(f"{door_name}_HINGE", None)
        hinge.empty_display_type = "PLAIN_AXES"
        hinge.empty_display_size = 0.12
        hinge.location = Vector(settings["hinge"])
        hinge.rotation_mode = "XYZ"
        bpy.context.scene.collection.objects.link(hinge)
        bpy.context.view_layer.update()

        parent_keep_world(door, hinge)

        hinge.rotation_euler.z = 0.0
        hinge.keyframe_insert(
            data_path="rotation_euler", index=2, frame=CLOSED_FRAME
        )
        hinge.rotation_euler.z = math.radians(settings["angle"])
        hinge.keyframe_insert(data_path="rotation_euler", index=2, frame=OPEN_FRAME)

        action = hinge.animation_data.action
        action.name = f"{door_name}_{ANIMATION_NAME}"

        track = hinge.animation_data.nla_tracks.new()
        track.name = ANIMATION_NAME
        strip = track.strips.new(ANIMATION_NAME, CLOSED_FRAME, action)
        strip.action_frame_start = CLOSED_FRAME
        strip.action_frame_end = OPEN_FRAME
        hinge.animation_data.action = None

    scene.frame_set(CLOSED_FRAME)


def export_glb(destination: Path) -> None:
    result = bpy.ops.export_scene.gltf(
        filepath=str(destination),
        export_format="GLB",
        export_animations=True,
        export_animation_mode="NLA_TRACKS",
        export_merge_animation="NLA_TRACK",
        export_nla_strips=True,
        export_force_sampling=True,
        export_frame_range=True,
        export_frame_step=1,
        export_anim_scene_split_object=False,
        export_optimize_animation_size=True,
        export_optimize_animation_keep_anim_object=True,
        export_cameras=False,
        export_lights=False,
        export_extras=False,
        export_yup=True,
    )
    if result != {"FINISHED"}:
        raise SystemExit(f"Blender could not export {destination}")


def export_usdz(destination: Path) -> None:
    root_name = "XiaomiSU7Doors"
    result = bpy.ops.wm.usd_export(
        filepath=str(destination),
        export_animation=True,
        export_hair=False,
        export_uvmaps=True,
        export_mesh_colors=True,
        export_normals=True,
        export_materials=True,
        export_armatures=False,
        export_shapekeys=False,
        use_instancing=False,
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
        raise SystemExit(f"Blender could not export {destination}")


def glb_animation_summary(path: Path) -> tuple[list[str], list[int]]:
    with path.open("rb") as source:
        magic, version, _length = struct.unpack("<4sII", source.read(12))
        if magic != b"glTF" or version != 2:
            raise SystemExit(f"Unexpected GLB header in {path}")
        chunk_length, chunk_type = struct.unpack("<I4s", source.read(8))
        if chunk_type != b"JSON":
            raise SystemExit(f"First GLB chunk is not JSON in {path}")
        document = json.loads(source.read(chunk_length).decode("utf-8"))

    animations = document.get("animations", [])
    names = [animation.get("name", "") for animation in animations]
    channel_counts = [len(animation.get("channels", [])) for animation in animations]
    return names, channel_counts


source_path, glb_path, usdz_path = script_arguments()

bpy.ops.wm.read_factory_settings(use_empty=True)
if bpy.ops.import_scene.gltf(filepath=str(source_path)) != {"FINISHED"}:
    raise SystemExit(f"Blender could not import {source_path}")

add_door_animation()
export_glb(glb_path)
export_usdz(usdz_path)

animation_names, animation_channels = glb_animation_summary(glb_path)
if animation_names != [ANIMATION_NAME]:
    raise SystemExit(
        f"Expected one {ANIMATION_NAME!r} animation, found {animation_names!r}"
    )
expected_channel_count = len(DOORS) * 3  # sampled translation, rotation, and scale
if animation_channels != [expected_channel_count]:
    raise SystemExit(
        f"Expected {expected_channel_count} animation channels, "
        f"found {animation_channels!r}"
    )

print(f"Animated GLB: {glb_path}")
print(f"Animated USDZ: {usdz_path}")
print(f"Animation: {animation_names[0]} ({animation_channels[0]} channels)")
