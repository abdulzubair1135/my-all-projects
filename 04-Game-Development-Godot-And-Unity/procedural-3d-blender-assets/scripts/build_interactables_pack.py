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

def create_pbr_mat(name, color, roughness=0.7, metallic=0.0, emission_color=None, emission_strength=1.0):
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

def build_interactables():
    clear_scene()

    # Materials Palette
    mat_wood_dark = create_pbr_mat("Mat_ChestWood", (0.32, 0.19, 0.10, 1.0), roughness=0.65)
    mat_wood_light = create_pbr_mat("Mat_CrateWood", (0.48, 0.32, 0.18, 1.0), roughness=0.7)
    mat_wood_barrel = create_pbr_mat("Mat_BarrelWood", (0.40, 0.25, 0.14, 1.0), roughness=0.68)
    mat_iron = create_pbr_mat("Mat_WroughtIron", (0.16, 0.16, 0.17, 1.0), roughness=0.35, metallic=0.85)
    mat_gold = create_pbr_mat("Mat_GoldKeyhole", (0.85, 0.65, 0.15, 1.0), roughness=0.3, metallic=0.9)
    mat_stone_grey = create_pbr_mat("Mat_AncientStone", (0.42, 0.41, 0.40, 1.0), roughness=0.88)
    mat_stone_dark = create_pbr_mat("Mat_DarkRock", (0.28, 0.26, 0.25, 1.0), roughness=0.92)
    mat_crystal_blue = create_pbr_mat("Mat_ManaCrystal", (0.15, 0.65, 0.95, 1.0), roughness=0.1, metallic=0.1, emission_color=(0.2, 0.75, 1.0, 1.0), emission_strength=4.5)
    mat_portal_vortex = create_pbr_mat("Mat_PortalVortex", (0.3, 0.8, 1.0, 1.0), roughness=0.05, emission_color=(0.35, 0.85, 1.0, 1.0), emission_strength=6.0)
    mat_fire = create_pbr_mat("Mat_FireFlame", (1.0, 0.5, 0.05, 1.0), roughness=0.2, emission_color=(1.0, 0.55, 0.08, 1.0), emission_strength=8.0)
    mat_charred_log = create_pbr_mat("Mat_CharredWood", (0.15, 0.12, 0.10, 1.0), roughness=0.9)

    assets_dict = {}

    # =========================================================================
    # 1. TREASURE CHEST (assets1.jpg)
    # =========================================================================
    chest_objs = []
    cx, cy, cz = -8.0, 0.0, 0.0

    # Chest Base Body
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    chest_base = bpy.context.active_object
    chest_base.name = "TreasureChest_Base-col"
    chest_base.scale = (1.4, 0.9, 0.7)
    chest_base.location = (cx, cy, cz + 0.35)
    chest_base.data.materials.append(mat_wood_dark)
    chest_objs.append(chest_base)

    # Curved Lid (Half cylinder)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.45, depth=1.4)
    chest_lid = bpy.context.active_object
    chest_lid.name = "TreasureChest_Lid"
    chest_lid.rotation_euler = (0, math.radians(90), 0)
    chest_lid.scale = (1.0, 1.0, 0.75)
    chest_lid.location = (cx, cy, cz + 0.7)
    chest_lid.data.materials.append(mat_wood_dark)
    chest_objs.append(chest_lid)

    # Iron Reinforcement Bands (3 vertical bands around chest)
    for bx in [-0.55, 0.0, 0.55]:
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        band = bpy.context.active_object
        band.name = f"Chest_IronBand_{bx}"
        band.scale = (0.09, 0.94, 0.72)
        band.location = (cx + bx, cy, cz + 0.35)
        band.data.materials.append(mat_iron)
        chest_objs.append(band)

        # Upper curved iron band on lid
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.47, depth=0.1)
        lid_band = bpy.context.active_object
        lid_band.rotation_euler = (0, math.radians(90), 0)
        lid_band.scale = (1.0, 1.0, 0.78)
        lid_band.location = (cx + bx, cy, cz + 0.7)
        lid_band.data.materials.append(mat_iron)
        chest_objs.append(lid_band)

    # Iron Lock Plate & Gold Keyhole Clasp
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    lock_plate = bpy.context.active_object
    lock_plate.name = "Chest_LockPlate"
    lock_plate.scale = (0.22, 0.05, 0.28)
    lock_plate.location = (cx, cy - 0.48, cz + 0.65)
    lock_plate.data.materials.append(mat_iron)
    chest_objs.append(lock_plate)

    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.035, depth=0.07)
    keyhole = bpy.context.active_object
    keyhole.name = "Chest_Keyhole"
    keyhole.rotation_euler = (math.radians(90), 0, 0)
    keyhole.location = (cx, cy - 0.51, cz + 0.63)
    keyhole.data.materials.append(mat_gold)
    chest_objs.append(keyhole)

    assets_dict["treasure_chest"] = chest_objs

    # =========================================================================
    # 2. CAMPFIRE WITH STONE RING (assets1.jpg)
    # =========================================================================
    fire_objs = []
    fx, fy, fz = -4.5, 0.0, 0.0

    # Stone Ring (12 round river stones around fire)
    num_stones = 12
    ring_radius = 1.0
    for s in range(num_stones):
        ang = (s / num_stones) * 2 * math.pi
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.22)
        stone = bpy.context.active_object
        stone.name = f"Campfire_Stone_{s}"
        stone.scale = (random.uniform(0.9, 1.2), random.uniform(0.9, 1.2), random.uniform(0.7, 1.0))
        stone.location = (fx + math.cos(ang) * ring_radius, fy + math.sin(ang) * ring_radius, fz + 0.15)
        stone.data.materials.append(mat_stone_dark)
        fire_objs.append(stone)

    # Charcoal Bed
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.85, depth=0.08)
    ash = bpy.context.active_object
    ash.name = "Campfire_AshBed"
    ash.location = (fx, fy, fz + 0.04)
    ash.data.materials.append(mat_charred_log)
    fire_objs.append(ash)

    # Charred Firewood Logs (6 intersecting logs angled upward)
    for l in range(6):
        lang = (l / 6) * math.pi * 2 + 0.2
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.09, depth=1.1)
        log = bpy.context.active_object
        log.name = f"Campfire_Log_{l}"
        log.rotation_euler = (math.cos(lang) * 0.4, math.sin(lang) * 0.4, lang)
        log.location = (fx + math.cos(lang) * 0.35, fy + math.sin(lang) * 0.35, fz + 0.28)
        log.data.materials.append(mat_charred_log)
        fire_objs.append(log)

    # Glowing Flame Center (Stylized multi-faceted flame tongues)
    for fl in range(4):
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.25 - fl*0.04, depth=0.9 - fl*0.12)
        flame = bpy.context.active_object
        flame.name = f"Campfire_FlameCore_{fl}"
        flame.rotation_euler = (random.uniform(-0.15, 0.15), random.uniform(-0.15, 0.15), random.uniform(0, 3))
        flame.location = (fx + random.uniform(-0.06, 0.06), fy + random.uniform(-0.06, 0.06), fz + 0.45 + fl*0.08)
        flame.data.materials.append(mat_fire)
        fire_objs.append(flame)

    assets_dict["campfire"] = fire_objs

    # =========================================================================
    # 3. MEDIEVAL WOODEN BARREL & STACK (assets1.jpg)
    # =========================================================================
    barrel_objs = []
    bx_pos, by_pos, bz_pos = -1.2, 0.0, 0.0

    def make_barrel(x, y, z, rot_x=0.0, name_prefix="Barrel"):
        b_list = []
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.48, depth=1.15)
        body = bpy.context.active_object
        body.name = f"{name_prefix}_Body-convcol"
        body.scale = (1.1, 1.1, 1.0) # slightly bulged middle
        body.rotation_euler = (rot_x, 0, 0)
        body.location = (x, y, z)
        body.data.materials.append(mat_wood_barrel)
        b_list.append(body)

        # 4 Iron Hoops
        hoop_z_offsets = [-0.45, -0.22, 0.22, 0.45]
        for hz in hoop_z_offsets:
            bpy.ops.mesh.primitive_torus_add(major_radius=0.50, minor_radius=0.025, major_segments=16, minor_segments=6)
            hoop = bpy.context.active_object
            hoop.name = f"{name_prefix}_Hoop_{hz}"
            hoop.rotation_euler = (rot_x, 0, 0)
            if rot_x != 0:
                hoop.location = (x, y - hz, z)
            else:
                hoop.location = (x, y, z + hz)
            hoop.data.materials.append(mat_iron)
            b_list.append(hoop)
        return b_list

    # Stack of 3 barrels (2 on ground, 1 on top)
    barrel_objs.extend(make_barrel(bx_pos - 0.55, by_pos, 0.58, name_prefix="Barrel_L"))
    barrel_objs.extend(make_barrel(bx_pos + 0.55, by_pos, 0.58, name_prefix="Barrel_R"))
    barrel_objs.extend(make_barrel(bx_pos, by_pos, 1.72, name_prefix="Barrel_Top"))

    assets_dict["wooden_barrels_stack"] = barrel_objs

    # =========================================================================
    # 4. REINFORCED WOODEN CRATES (assets1.jpg)
    # =========================================================================
    crate_objs = []
    cx_c, cy_c = 2.0, 0.0

    def make_crate(x, y, z, size=1.0, rot_z=0.0, name="Crate"):
        c_list = []
        # Main Plank Core
        bpy.ops.mesh.primitive_cube_add(size=size)
        core = bpy.context.active_object
        core.name = f"{name}_Core-convcol"
        core.rotation_euler = (0, 0, rot_z)
        core.location = (x, y, z)
        core.data.materials.append(mat_wood_light)
        c_list.append(core)

        # Edge Framing (Iron/Wood Beveled Braces)
        bpy.ops.mesh.primitive_cube_add(size=size * 1.02)
        frame = bpy.context.active_object
        frame.name = f"{name}_Braces"
        frame.rotation_euler = (0, 0, rot_z)
        frame.location = (x, y, z)
        frame.data.materials.append(mat_wood_dark)
        c_list.append(frame)

        # Metal Corner Caps
        for mx in [-1, 1]:
            for my in [-1, 1]:
                for mz in [-1, 1]:
                    bpy.ops.mesh.primitive_cube_add(size=size * 0.18)
                    cap = bpy.context.active_object
                    cap.name = f"{name}_Corner_{mx}_{my}_{mz}"
                    cap.rotation_euler = (0, 0, rot_z)
                    cap.location = (x + mx * size*0.46, y + my * size*0.46, z + mz * size*0.46)
                    cap.data.materials.append(mat_iron)
                    c_list.append(cap)
        return c_list

    crate_objs.extend(make_crate(cx_c - 0.55, cy_c, 0.5, size=1.0, rot_z=0.0, name="Crate_1"))
    crate_objs.extend(make_crate(cx_c + 0.55, cy_c, 0.5, size=1.0, rot_z=math.radians(10), name="Crate_2"))
    crate_objs.extend(make_crate(cx_c, cy_c, 1.45, size=0.9, rot_z=math.radians(-8), name="Crate_3"))

    assets_dict["wooden_crates_stack"] = crate_objs

    # =========================================================================
    # 5. MANA CRYSTAL CLUSTER (assets1.jpg & assets2.jpg)
    # =========================================================================
    crystal_objs = []
    mx_pos, my_pos, mz_pos = 5.2, 0.0, 0.0

    # Rock Base Base Mound
    for r in range(7):
        ang = (r / 7) * 2 * math.pi
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.35)
        rk = bpy.context.active_object
        rk.name = f"Crystal_Rock_{r}"
        rk.scale = (random.uniform(0.9, 1.3), random.uniform(0.9, 1.3), random.uniform(0.6, 0.9))
        rk.location = (mx_pos + math.cos(ang) * 0.65, my_pos + math.sin(ang) * 0.65, mz_pos + 0.18)
        rk.data.materials.append(mat_stone_grey)
        crystal_objs.append(rk)

    # Faceted Hexagonal Mana Crystals (Tall central crystal + 5 smaller orbiting crystals)
    c_specs = [
        (0.0, 0.0, 0.8, 0.22, 1.5, 0.0, 0.0), # Main spire
        (-0.35, -0.25, 0.45, 0.16, 1.0, math.radians(-18), math.radians(-12)),
        (0.38, -0.20, 0.50, 0.15, 1.1, math.radians(20), math.radians(-10)),
        (0.20, 0.35, 0.40, 0.14, 0.9, math.radians(-12), math.radians(18)),
        (-0.30, 0.30, 0.42, 0.13, 0.85, math.radians(15), math.radians(15)),
        (0.0, -0.45, 0.35, 0.12, 0.75, math.radians(-25), 0.0)
    ]
    for c_i, (cx_off, cy_off, cz_off, r_c, len_c, rx, ry) in enumerate(c_specs):
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=r_c, depth=len_c)
        c_body = bpy.context.active_object
        c_body.name = f"Mana_Crystal_Body_{c_i}"
        c_body.rotation_euler = (rx, ry, c_i * 0.8)
        c_body.location = (mx_pos + cx_off, my_pos + cy_off, mz_pos + cz_off)
        c_body.data.materials.append(mat_crystal_blue)
        crystal_objs.append(c_body)

        # Pointed Pyramidal Tip on crystal
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=r_c, depth=r_c * 1.8)
        c_tip = bpy.context.active_object
        c_tip.name = f"Mana_Crystal_Tip_{c_i}"
        c_tip.rotation_euler = (rx, ry, c_i * 0.8)
        # Position at the top edge of the cylinder
        tip_offset = len_c / 2 + (r_c * 1.8) / 2
        c_tip.location = (
            mx_pos + cx_off - math.sin(ry) * tip_offset,
            my_pos + cy_off + math.sin(rx) * tip_offset,
            mz_pos + cz_off + math.cos(rx) * math.cos(ry) * tip_offset
        )
        c_tip.data.materials.append(mat_crystal_blue)
        crystal_objs.append(c_tip)

    assets_dict["mana_crystals"] = crystal_objs

    # =========================================================================
    # 6. ANCIENT MAGIC PORTAL GATE (assets2.jpg)
    # =========================================================================
    portal_objs = []
    px_p, py_p, pz_p = 9.5, 0.0, 0.0

    # Portal Pedestal Base
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    p_base = bpy.context.active_object
    p_base.name = "Portal_Base_Platform-col"
    p_base.scale = (3.4, 1.2, 0.35)
    p_base.location = (px_p, py_p, pz_p + 0.18)
    p_base.data.materials.append(mat_stone_grey)
    portal_objs.append(p_base)

    # Left & Right Stone Pillars
    for side, px_side in [("Left", -1.15), ("Right", 1.15)]:
        # Pillar Core
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        pillar = bpy.context.active_object
        pillar.name = f"Portal_Pillar_{side}-col"
        pillar.scale = (0.6, 0.65, 2.8)
        pillar.location = (px_p + px_side, py_p, pz_p + 1.7)
        pillar.data.materials.append(mat_stone_grey)
        portal_objs.append(pillar)

        # Runic Inset Gem
        bpy.ops.mesh.primitive_cylinder_add(vertices=4, radius=0.15, depth=0.1)
        gem = bpy.context.active_object
        gem.name = f"Portal_Gem_{side}"
        gem.rotation_euler = (math.radians(90), 0, math.radians(45))
        gem.location = (px_p + px_side, py_p - 0.31, pz_p + 1.8)
        gem.data.materials.append(mat_crystal_blue)
        portal_objs.append(gem)

    # Portal Top Archway (Segmented curved arch)
    arch_segs = 9
    arch_radius = 1.15
    arch_center_z = pz_p + 2.8
    for a in range(arch_segs):
        t = a / (arch_segs - 1)
        ang = math.pi - t * math.pi # From pi to 0 (top semicircle)
        ax = px_p + math.cos(ang) * arch_radius
        az = arch_center_z + math.sin(ang) * arch_radius * 0.75

        bpy.ops.mesh.primitive_cube_add(size=1.0)
        arch_stone = bpy.context.active_object
        arch_stone.name = f"Portal_ArchStone_{a}"
        arch_stone.scale = (0.42, 0.65, 0.32)
        arch_stone.rotation_euler = (0, -(ang - math.pi/2), 0)
        arch_stone.location = (ax, py_p, az)
        arch_stone.data.materials.append(mat_stone_grey)
        portal_objs.append(arch_stone)

    # Keystone Emblem at top of arch
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.32, depth=0.72)
    keystone = bpy.context.active_object
    keystone.name = "Portal_Keystone"
    keystone.rotation_euler = (math.radians(90), 0, 0)
    keystone.location = (px_p, py_p, arch_center_z + arch_radius * 0.75 + 0.15)
    keystone.data.materials.append(mat_stone_dark)
    portal_objs.append(keystone)

    # Keystone Star Crystal
    bpy.ops.mesh.primitive_cylinder_add(vertices=4, radius=0.18, depth=0.15)
    k_gem = bpy.context.active_object
    k_gem.name = "Portal_KeystoneGem"
    k_gem.rotation_euler = (math.radians(90), 0, math.radians(45))
    k_gem.location = (px_p, py_p - 0.35, arch_center_z + arch_radius * 0.75 + 0.15)
    k_gem.data.materials.append(mat_crystal_blue)
    portal_objs.append(k_gem)

    # Ethereal Blue Portal Vortex Interior Field
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    vortex = bpy.context.active_object
    vortex.name = "Portal_VortexField"
    vortex.scale = (1.9, 2.7, 1.0)
    vortex.rotation_euler = (math.radians(90), 0, 0)
    vortex.location = (px_p, py_p, pz_p + 2.1)
    vortex.data.materials.append(mat_portal_vortex)
    portal_objs.append(vortex)

    assets_dict["magic_portal"] = portal_objs

    # Export each individual asset to models/<name>.glb
    for asset_name, objs in assets_dict.items():
        export_asset(objs, asset_name)

    # Setup Preview Camera & Lighting
    bpy.ops.object.camera_add(location=(0.0, -14.0, 4.8), rotation=(math.radians(76), 0, 0))
    cam = bpy.context.active_object
    cam.name = "RenderCamera"
    bpy.context.scene.camera = cam

    # Sun Lighting with dramatic warm & cool contrast
    bpy.ops.object.light_add(type='SUN', location=(10, -12, 15))
    sun = bpy.context.active_object
    sun.data.energy = 4.0
    sun.data.color = (1.0, 0.96, 0.9)
    sun.rotation_euler = (math.radians(48), math.radians(20), math.radians(-32))

    bpy.ops.object.light_add(type='SUN', location=(-10, -10, 10))
    fill = bpy.context.active_object
    fill.data.energy = 1.8
    fill.data.color = (0.7, 0.85, 1.0)
    fill.rotation_euler = (math.radians(52), math.radians(-28), math.radians(42))

    bpy.context.scene.render.engine = 'BLENDER_EEVEE_NEXT' if hasattr(bpy.types, 'RenderSettings') and 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
    bpy.context.scene.render.resolution_x = 1280
    bpy.context.scene.render.resolution_y = 640
    bpy.context.scene.render.film_transparent = True

    # Save .blend
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("blender_files/interactables_pack.blend"))

    # Render Preview
    bpy.context.scene.render.filepath = os.path.abspath("previews/interactables_pack.png")
    bpy.ops.render.render(write_still=True)

    print("INTERACTABLES_PACK_SUCCESS")

if __name__ == "__main__":
    build_interactables()
