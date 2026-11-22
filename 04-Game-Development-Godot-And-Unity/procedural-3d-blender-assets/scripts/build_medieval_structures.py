import bpy
import math
import os

def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for block in bpy.data.meshes:
        bpy.data.meshes.remove(block)
    for block in bpy.data.materials:
        bpy.data.materials.remove(block)

def create_pbr_mat(name, color, roughness=0.75, metallic=0.0, emission_color=None, emission_strength=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    if bsdf:
        bsdf.inputs['Base Color'].default_value = color
        bsdf.inputs['Roughness'].default_value = roughness
        bsdf.inputs['Metallic'].default_value = metallic
        if emission_color:
            if 'Emission Color' in bsdf.inputs:
                bsdf.inputs['Emission Color'].default_value = emission_color
                if 'Emission Strength' in bsdf.inputs:
                    bsdf.inputs['Emission Strength'].default_value = emission_strength
            elif 'Emission' in bsdf.inputs:
                bsdf.inputs['Emission'].default_value = emission_color
    return mat

def export_asset(objects, glb_name):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    out_path = os.path.abspath(f"models/{glb_name}.glb")
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format='GLB',
        use_selection=True,
        export_apply=True
    )
    print(f"Exported: {out_path}")

def build_structures():
    clear_scene()

    # Materials
    mat_stone_wall = create_pbr_mat("Mat_TowerStone", (0.50, 0.49, 0.47, 1.0), roughness=0.88)
    mat_stone_dark = create_pbr_mat("Mat_StoneTrim", (0.35, 0.34, 0.33, 1.0), roughness=0.85)
    mat_blue_roof = create_pbr_mat("Mat_BlueShingles", (0.18, 0.26, 0.38, 1.0), roughness=0.7)
    mat_wood_timber = create_pbr_mat("Mat_TimberFrame", (0.36, 0.22, 0.12, 1.0), roughness=0.65)
    mat_banner_blue = create_pbr_mat("Mat_RoyalBanner", (0.12, 0.28, 0.48, 1.0), roughness=0.8)
    mat_gold_crest = create_pbr_mat("Mat_GoldEmblem", (0.85, 0.70, 0.18, 1.0), roughness=0.3, metallic=0.85)
    mat_iron = create_pbr_mat("Mat_HardwareIron", (0.15, 0.15, 0.16, 1.0), roughness=0.35, metallic=0.85)
    mat_window_glow = create_pbr_mat("Mat_WarmWindowGlow", (1.0, 0.85, 0.55, 1.0), roughness=0.1, emission_color=(1.0, 0.85, 0.55, 1.0), emission_strength=3.0)
    mat_moss = create_pbr_mat("Mat_MossGreens", (0.25, 0.38, 0.15, 1.0), roughness=0.95)

    struct_assets = {}

    # =========================================================================
    # 1. MEDIEVAL STONE WATCHTOWER (assets.jpg - Top Left)
    # =========================================================================
    tower_objs = []
    tx, ty, tz = -6.5, 0.0, 0.0

    # Stone Base Foundation
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    t_base = bpy.context.active_object
    t_base.name = "Watchtower_Base-col"
    t_base.scale = (3.4, 3.4, 0.5)
    t_base.location = (tx, ty, tz + 0.25)
    t_base.data.materials.append(mat_stone_dark)
    tower_objs.append(t_base)

    # Main Stone Tower Shaft (Tapered upward)
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    t_shaft = bpy.context.active_object
    t_shaft.name = "Watchtower_Shaft-col"
    t_shaft.scale = (2.6, 2.6, 4.8)
    t_shaft.location = (tx, ty, tz + 2.65)
    t_shaft.data.materials.append(mat_stone_wall)
    tower_objs.append(t_shaft)

    # Upper Overhang Balcony / Corbels
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    t_balcony = bpy.context.active_object
    t_balcony.name = "Watchtower_Balcony-col"
    t_balcony.scale = (3.1, 3.1, 0.6)
    t_balcony.location = (tx, ty, tz + 5.3)
    t_balcony.data.materials.append(mat_stone_dark)
    tower_objs.append(t_balcony)

    # Upper Battlements / Parapet Crenellations
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    t_parapet = bpy.context.active_object
    t_parapet.name = "Watchtower_Parapet"
    t_parapet.scale = (2.9, 2.9, 1.4)
    t_parapet.location = (tx, ty, tz + 6.3)
    t_parapet.data.materials.append(mat_stone_wall)
    tower_objs.append(t_parapet)

    # Pyramidal Steep Blue Tiled Roof
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.3, depth=3.2)
    t_roof = bpy.context.active_object
    t_roof.name = "Watchtower_Roof"
    t_roof.rotation_euler = (0, 0, math.radians(45))
    t_roof.location = (tx, ty, tz + 8.6)
    t_roof.data.materials.append(mat_blue_roof)
    tower_objs.append(t_roof)

    # Roof Spire Finial
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.15, depth=0.8)
    t_finial = bpy.context.active_object
    t_finial.name = "Watchtower_Finial"
    t_finial.location = (tx, ty, tz + 10.5)
    t_finial.data.materials.append(mat_gold_crest)
    tower_objs.append(t_finial)

    # Arched Wooden Doorway
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    t_door = bpy.context.active_object
    t_door.name = "Watchtower_Door"
    t_door.scale = (0.9, 0.15, 1.8)
    t_door.location = (tx, ty - 1.35, tz + 1.2)
    t_door.data.materials.append(mat_wood_timber)
    tower_objs.append(t_door)

    # Royal Blue Banner on Tower
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    t_banner = bpy.context.active_object
    t_banner.name = "Watchtower_Banner"
    t_banner.scale = (0.7, 0.04, 1.8)
    t_banner.location = (tx, ty - 1.48, tz + 5.2)
    t_banner.data.materials.append(mat_banner_blue)
    tower_objs.append(t_banner)

    struct_assets["medieval_watchtower"] = tower_objs

    # =========================================================================
    # 2. MEDIEVAL COTTAGE / HOUSE (assets.jpg - Top Center)
    # =========================================================================
    cottage_objs = []
    hx, hy, hz = 0.0, 0.0, 0.0

    # Stone Foundation
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    c_base = bpy.context.active_object
    c_base.name = "Cottage_Foundation-col"
    c_base.scale = (4.4, 4.0, 0.45)
    c_base.location = (hx, hy, hz + 0.22)
    c_base.data.materials.append(mat_stone_dark)
    cottage_objs.append(c_base)

    # Main Cottage Body (Plaster with timber posts)
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    c_body = bpy.context.active_object
    c_body.name = "Cottage_Walls-col"
    c_body.scale = (3.8, 3.4, 2.5)
    c_body.location = (hx, hy, hz + 1.7)
    c_body.data.materials.append(mat_stone_wall)
    cottage_objs.append(c_body)

    # Timber Corner Beams
    for cx_c in [-1.8, 1.8]:
        for cy_c in [-1.6, 1.6]:
            bpy.ops.mesh.primitive_cube_add(size=1.0)
            post = bpy.context.active_object
            post.scale = (0.28, 0.28, 2.6)
            post.location = (hx + cx_c, hy + cy_c, hz + 1.75)
            post.data.materials.append(mat_wood_timber)
            cottage_objs.append(post)

    # Blue Shingle Steep Gable Roof
    # Left slope
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    r_l = bpy.context.active_object
    r_l.name = "Cottage_Roof_Left"
    r_l.scale = (2.8, 4.4, 0.18)
    r_l.rotation_euler = (0, math.radians(45), 0)
    r_l.location = (hx - 1.25, hy, hz + 3.8)
    r_l.data.materials.append(mat_blue_roof)
    cottage_objs.append(r_l)

    # Right slope
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    r_r = bpy.context.active_object
    r_r.name = "Cottage_Roof_Right"
    r_r.scale = (2.8, 4.4, 0.18)
    r_r.rotation_euler = (0, math.radians(-45), 0)
    r_r.location = (hx + 1.25, hy, hz + 3.8)
    r_r.data.materials.append(mat_blue_roof)
    cottage_objs.append(r_r)

    # Roof Ridge Timber
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    r_ridge = bpy.context.active_object
    r_ridge.scale = (0.28, 4.6, 0.22)
    r_ridge.location = (hx, hy, hz + 4.85)
    r_ridge.data.materials.append(mat_wood_timber)
    cottage_objs.append(r_ridge)

    # Stone Chimney
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    chimney = bpy.context.active_object
    chimney.name = "Cottage_Chimney-col"
    chimney.scale = (0.75, 0.75, 2.4)
    chimney.location = (hx + 1.3, hy + 0.8, hz + 4.5)
    chimney.data.materials.append(mat_stone_dark)
    cottage_objs.append(chimney)

    # Front Arched Doorway
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    c_door = bpy.context.active_object
    c_door.name = "Cottage_Door"
    c_door.scale = (0.95, 0.15, 1.7)
    c_door.location = (hx - 0.45, hy - 1.72, hz + 1.2)
    c_door.data.materials.append(mat_wood_timber)
    cottage_objs.append(c_door)

    # Front Glowing Window
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    c_win = bpy.context.active_object
    c_win.name = "Cottage_Window"
    c_win.scale = (0.65, 0.12, 0.65)
    c_win.location = (hx + 1.05, hy - 1.72, hz + 1.5)
    c_win.data.materials.append(mat_window_glow)
    cottage_objs.append(c_win)

    # Hanging Royal Banner
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    c_banner = bpy.context.active_object
    c_banner.scale = (0.45, 0.04, 1.1)
    c_banner.location = (hx + 1.05, hy - 1.76, hz + 2.5)
    c_banner.data.materials.append(mat_banner_blue)
    cottage_objs.append(c_banner)

    struct_assets["medieval_cottage"] = cottage_objs

    # =========================================================================
    # 3. STONE ARCH GATEWAY (assets.jpg - Top 2nd)
    # =========================================================================
    arch_objs = []
    ax_pos, ay_pos, az_pos = 6.0, 0.0, 0.0

    # Stone Base Blocks
    for side, sx in [("L", -1.4), ("R", 1.4)]:
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        p_base = bpy.context.active_object
        p_base.name = f"StoneArch_Base_{side}-col"
        p_base.scale = (1.1, 1.2, 0.5)
        p_base.location = (ax_pos + sx, ay_pos, az_pos + 0.25)
        p_base.data.materials.append(mat_stone_dark)
        arch_objs.append(p_base)

        # Main Vertical Piers
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        pier = bpy.context.active_object
        pier.name = f"StoneArch_Pier_{side}-col"
        pier.scale = (0.85, 0.95, 2.6)
        pier.location = (ax_pos + sx, ay_pos, az_pos + 1.8)
        pier.data.materials.append(mat_stone_wall)
        arch_objs.append(pier)

    # Segmented Arch Blocks
    num_arch_blocks = 9
    arch_rad = 1.4
    center_z = az_pos + 3.1
    for i in range(num_arch_blocks):
        t = i / (num_arch_blocks - 1)
        ang = math.pi - t * math.pi
        bx = ax_pos + math.cos(ang) * arch_rad
        bz = center_z + math.sin(ang) * arch_rad * 0.9

        bpy.ops.mesh.primitive_cube_add(size=1.0)
        ab = bpy.context.active_object
        ab.name = f"Arch_Block_{i}"
        ab.scale = (0.55, 0.95, 0.42)
        ab.rotation_euler = (0, -(ang - math.pi/2), 0)
        ab.location = (bx, ay_pos, bz)
        ab.data.materials.append(mat_stone_wall)
        arch_objs.append(ab)

    # Keystone at top
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    aks = bpy.context.active_object
    aks.scale = (0.65, 1.05, 0.55)
    aks.location = (ax_pos, ay_pos, center_z + arch_rad * 0.9 + 0.15)
    aks.data.materials.append(mat_stone_dark)
    arch_objs.append(aks)

    struct_assets["stone_arch_gateway"] = arch_objs

    # Export each structure
    for name, objs in struct_assets.items():
        export_asset(objs, name)

    # Preview Camera & Lighting
    bpy.ops.object.camera_add(location=(0.0, -16.0, 5.5), rotation=(math.radians(76), 0, 0))
    cam = bpy.context.active_object
    cam.name = "RenderCamera"
    bpy.context.scene.camera = cam

    bpy.ops.object.light_add(type='SUN', location=(10, -15, 20))
    sun = bpy.context.active_object
    sun.data.energy = 4.2
    sun.data.color = (1.0, 0.96, 0.9)
    sun.rotation_euler = (math.radians(45), math.radians(22), math.radians(-30))

    bpy.ops.object.light_add(type='SUN', location=(-12, -10, 12))
    fill = bpy.context.active_object
    fill.data.energy = 1.6
    fill.data.color = (0.75, 0.85, 1.0)
    fill.rotation_euler = (math.radians(52), math.radians(-30), math.radians(45))

    bpy.context.scene.render.engine = 'BLENDER_EEVEE_NEXT' if hasattr(bpy.types, 'RenderSettings') and 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
    bpy.context.scene.render.resolution_x = 1280
    bpy.context.scene.render.resolution_y = 640
    bpy.context.scene.render.film_transparent = True

    # Save .blend
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("blender_files/medieval_structures.blend"))

    # Render Preview
    bpy.context.scene.render.filepath = os.path.abspath("previews/medieval_structures.png")
    bpy.ops.render.render(write_still=True)

    print("MEDIEVAL_STRUCTURES_SUCCESS")

if __name__ == "__main__":
    build_structures()
