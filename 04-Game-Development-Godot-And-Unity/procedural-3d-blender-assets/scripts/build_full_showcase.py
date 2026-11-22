import bpy
import math
import os
import random

def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for block in bpy.data.meshes:
        bpy.data.meshes.remove(block)
    for block in bpy.data.materials:
        bpy.data.materials.remove(block)

def create_mat(name, color, roughness=0.8, metallic=0.0, emission_color=None, emission_strength=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    if bsdf:
        bsdf.inputs['Base Color'].default_value = color
        bsdf.inputs['Roughness'].default_value = roughness
        bsdf.inputs['Metallic'].default_value = metallic
        if emission_color and 'Emission Color' in bsdf.inputs:
            bsdf.inputs['Emission Color'].default_value = emission_color
            if 'Emission Strength' in bsdf.inputs:
                bsdf.inputs['Emission Strength'].default_value = emission_strength
    return mat

def create_ground(mat_grass, mat_path):
    # Main landscape terrain plane
    bpy.ops.mesh.primitive_plane_add(size=35.0, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "Terrain_Grass"
    ground.data.materials.append(mat_grass)

    # Cobblestone / Dirt Path in front of houses
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    path = bpy.context.active_object
    path.name = "Village_DirtPath"
    path.scale = (24.0, 3.5, 0.05)
    path.location = (0, -6.5, 0.02)
    path.data.materials.append(mat_path)

def import_and_place_cabin(x_offset, y_offset):
    cabin_path = os.path.abspath("blender_files/rustic_cabin.blend")
    with bpy.data.libraries.load(cabin_path) as (data_from, data_to):
        data_to.objects = [name for name in data_from.objects if name not in ["RenderCamera", "Sun", "FillLight"]]
    for obj in data_to.objects:
        if obj:
            bpy.context.collection.objects.link(obj)
            obj.location.x += x_offset
            obj.location.y += y_offset

def import_and_place_house(x_offset, y_offset):
    house_path = os.path.abspath("blender_files/simple_house.blend")
    with bpy.data.libraries.load(house_path) as (data_from, data_to):
        data_to.objects = [name for name in data_from.objects if name not in ["RenderCamera", "Sun", "FillLight"]]
    for obj in data_to.objects:
        if obj:
            bpy.context.collection.objects.link(obj)
            obj.location.x += x_offset
            obj.location.y += y_offset

def import_and_place_nature():
    nature_path = os.path.abspath("blender_files/nature_pack.blend")
    with bpy.data.libraries.load(nature_path) as (data_from, data_to):
        data_to.objects = [name for name in data_from.objects if name not in ["RenderCamera", "Sun", "FillLight"]]
    for obj in data_to.objects:
        if obj:
            bpy.context.collection.objects.link(obj)
            # Offset nature slightly back to form a rich village backdrop
            obj.location.y += 6.0

def build_showcase():
    clear_scene()

    mat_grass = create_mat("Mat_GroundGrass", (0.28, 0.52, 0.18, 1.0), roughness=0.95)
    mat_path = create_mat("Mat_DirtPath", (0.45, 0.38, 0.28, 1.0), roughness=0.9)

    create_ground(mat_grass, mat_path)

    # Place Rustic Cabin on the left
    import_and_place_cabin(-7.5, 0.0)

    # Place Simple House on the right
    import_and_place_house(7.5, 0.0)

    # Place Nature trees and foliage behind them and around the perimeter
    import_and_place_nature()

    # Extra trees framing the village
    # Camera setup for dramatic 3/4 isometric game view
    bpy.ops.object.camera_add(location=(12.0, -22.0, 11.0), rotation=(math.radians(65), 0, math.radians(28)))
    cam = bpy.context.active_object
    cam.name = "Showcase_Camera"
    bpy.context.scene.camera = cam

    # Sun Lighting (Warm golden hour game lighting)
    bpy.ops.object.light_add(type='SUN', location=(15, -15, 20))
    sun = bpy.context.active_object
    sun.name = "Sun_Main"
    sun.data.energy = 4.5
    sun.data.color = (1.0, 0.95, 0.88)
    sun.rotation_euler = (math.radians(45), math.radians(22), math.radians(-35))

    bpy.ops.object.light_add(type='SUN', location=(-12, -8, 12))
    fill = bpy.context.active_object
    fill.name = "Sun_Fill"
    fill.data.energy = 1.8
    fill.data.color = (0.75, 0.85, 1.0)
    fill.rotation_euler = (math.radians(55), math.radians(-30), math.radians(50))

    bpy.context.scene.render.engine = 'BLENDER_EEVEE_NEXT' if hasattr(bpy.types, 'RenderSettings') and 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
    bpy.context.scene.render.resolution_x = 1280
    bpy.context.scene.render.resolution_y = 720

    # Ensure shaded viewport mode when user opens it in Blender!
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                for space in area.spaces:
                    if space.type == 'VIEW_3D':
                        space.shading.type = 'MATERIAL'

    showcase_blend = os.path.abspath("blender_files/world_assets_showcase.blend")
    bpy.ops.wm.save_as_mainfile(filepath=showcase_blend)

    # Render preview
    bpy.context.scene.render.filepath = os.path.abspath("previews/world_showcase.png")
    bpy.ops.render.render(write_still=True)

    # Export combined scene .glb for Godot
    bpy.ops.object.select_all(action='SELECT')
    for obj in bpy.context.selected_objects:
        if obj.type in ['CAMERA', 'LIGHT']:
            obj.select_set(False)

    bpy.ops.export_scene.gltf(
        filepath=os.path.abspath("models/world_assets_showcase.glb"),
        export_format='GLB',
        use_selection=True,
        export_apply=True
    )
    print("SHOWCASE_SUCCESS:", showcase_blend)

if __name__ == "__main__":
    build_showcase()
