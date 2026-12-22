"""Render one studio inspection view per release model in GitHub Actions."""
import math
from pathlib import Path

import bpy
from mathutils import Vector


def inspect_car(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    path = Path(name + ".glb").resolve()
    print(f"Checking {path}", flush=True)
    if bpy.ops.import_scene.gltf(filepath=str(path)) != {"FINISHED"}:
        raise ValueError(f"Cannot import {name}")
    meshes = [obj for obj in scene.objects if obj.type == "MESH"
              and obj.data.polygons and not obj.hide_render]
    if not meshes or any(img.source == "FILE" and not img.has_data and not img.packed_file
                         and not Path(bpy.path.abspath(img.filepath)).is_file()
                         for img in bpy.data.images):
        raise ValueError(f"Missing geometry or textures in {name}")
    points = [obj.matrix_world @ Vector(p) for obj in meshes for p in obj.bound_box]
    if not all(math.isfinite(x) for p in points for x in p):
        raise ValueError(f"Invalid coordinates in {name}")
    low = Vector(map(min, zip(*points)))
    high = Vector(map(max, zip(*points)))
    size = high - low
    if min(size) <= 0:
        raise ValueError(f"Empty bounds in {name}")
    center = (high + low) / 2
    length = max(size)
    print(name, len(meshes), "meshes", size, flush=True)

    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.render.resolution_x = 1440
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.color = (0.46, 0.51, 0.59)

    view = Vector((1, -0.85, 0.37) if size.x > size.y else (0.85, -1, 0.37))
    bpy.ops.object.camera_add(location=center + view * length * 1.6)
    camera = scene.camera = bpy.context.object
    camera.rotation_euler = (-view).to_track_quat("-Z", "Y").to_euler()
    camera.data.clip_start = length * 0.001
    camera.data.clip_end = length * 20
    bpy.context.view_layer.update()
    position, _ = camera.camera_fit_coords(
        bpy.context.evaluated_depsgraph_get(), [x for p in points for x in p])
    camera.location = position + view.normalized() * length * 0.14

    bpy.ops.mesh.primitive_plane_add(size=length * 30, location=(*center.xy, low.z - length * 0.001))
    floor = bpy.data.materials.new("Slate")
    floor.diffuse_color = (0.13, 0.15, 0.19, 1)
    bpy.context.object.data.materials.append(floor)
    for offset, power in [((-0.6, -0.7, 1.2), 65), ((0, 1, 0.8), 90), ((1, -0.2, 0.5), 30)]:
        direction = Vector(offset)
        bpy.ops.object.light_add(type="AREA", location=center + direction * length)
        light = bpy.context.object
        light.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
        light.data.energy = power * length ** 2
        light.data.size = length
    scene.render.filepath = str(Path(name + ".png").resolve())
    if bpy.ops.render.render(write_still=True) != {"FINISHED"}:
        raise RuntimeError(f"Render failed for {name}")


for car in ("Gti", "rs4", "Porsche"):
    inspect_car(car)
