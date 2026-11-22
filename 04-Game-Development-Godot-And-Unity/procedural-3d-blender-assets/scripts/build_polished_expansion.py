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

def create_advanced_pbr_material(name, base_color, roughness=0.6, metallic=0.0, bump_strength=0.15, bump_scale=15.0, emission_color=None, emission_strength=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()

    # Output node
    node_out = nodes.new(type='ShaderNodeOutputMaterial')
    node_out.location = (400, 0)

    # Principled BSDF
    bsdf = nodes.new(type='ShaderNodeBsdfPrincipled')
    bsdf.location = (0, 0)
    bsdf.inputs['Base Color'].default_value = base_color
    bsdf.inputs['Roughness'].default_value = roughness
    bsdf.inputs['Metallic'].default_value = metallic
    if emission_color:
        if 'Emission Color' in bsdf.inputs:
            bsdf.inputs['Emission Color'].default_value = emission_color
            if 'Emission Strength' in bsdf.inputs:
                bsdf.inputs['Emission Strength'].default_value = emission_strength
        elif 'Emission' in bsdf.inputs:
            bsdf.inputs['Emission'].default_value = emission_color

    links.new(bsdf.outputs['BSDF'], node_out.inputs['Surface'])

    # Add Procedural Noise / Bump for authentic micro-texture
    if bump_strength > 0:
        noise = nodes.new(type='ShaderNodeTexNoise')
        noise.location = (-400, -150)
        noise.inputs['Scale'].default_value = bump_scale
        noise.inputs['Detail'].default_value = 4.0
        noise.inputs['Roughness'].default_value = 0.7

        bump = nodes.new(type='ShaderNodeBump')
        bump.location = (-180, -150)
        bump.inputs['Strength'].default_value = bump_strength
        bump.inputs['Distance'].default_value = 0.1

        links.new(noise.outputs['Fac'], bump.inputs['Height'])
        links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])

    return mat

def apply_bevel(obj, width=0.03, segments=2):
    mod = obj.modifiers.new(name="Bevel", type='BEVEL')
    mod.width = width
    mod.segments = segments
    mod.limit_method = 'ANGLE'
    mod.angle_limit = math.radians(35)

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

def build_polished():
    clear_scene()

    # Advanced PBR Materials Palette with Procedural Bump & Wear
    mat_stone_hewn = create_advanced_pbr_material("Mat_HewnStone", (0.52, 0.50, 0.48, 1.0), roughness=0.88, bump_strength=0.25, bump_scale=20.0)
    mat_stone_dark = create_advanced_pbr_material("Mat_DarkMasonry", (0.34, 0.33, 0.32, 1.0), roughness=0.85, bump_strength=0.28, bump_scale=22.0)
    mat_wood_aged = create_advanced_pbr_material("Mat_AgedWood", (0.38, 0.24, 0.14, 1.0), roughness=0.72, bump_strength=0.35, bump_scale=30.0)
    mat_wood_beam = create_advanced_pbr_material("Mat_TimberBeam", (0.30, 0.18, 0.10, 1.0), roughness=0.75, bump_strength=0.30, bump_scale=25.0)
    mat_iron_forged = create_advanced_pbr_material("Mat_ForgedIron", (0.14, 0.14, 0.15, 1.0), roughness=0.35, metallic=0.9, bump_strength=0.15, bump_scale=40.0)
    mat_gold_coins = create_advanced_pbr_material("Mat_AncientGold", (0.92, 0.72, 0.18, 1.0), roughness=0.25, metallic=0.95, bump_strength=0.12, bump_scale=50.0)
    mat_crystal_blue = create_advanced_pbr_material("Mat_RunicCrystal", (0.15, 0.70, 0.98, 1.0), roughness=0.08, metallic=0.15, bump_strength=0.05, emission_color=(0.25, 0.82, 1.0, 1.0), emission_strength=5.5)
    mat_torch_fire = create_advanced_pbr_material("Mat_TorchFlame", (1.0, 0.58, 0.08, 1.0), roughness=0.1, bump_strength=0.0, emission_color=(1.0, 0.60, 0.10, 1.0), emission_strength=7.5)
    mat_banner_royal = create_advanced_pbr_material("Mat_RoyalFabric", (0.10, 0.26, 0.46, 1.0), roughness=0.9, bump_strength=0.1, bump_scale=60.0)
    mat_moss_accent = create_advanced_pbr_material("Mat_MossGreens", (0.24, 0.38, 0.14, 1.0), roughness=0.95, bump_strength=0.4, bump_scale=25.0)

    polished_assets = {}

    # =========================================================================
    # 1. ROUND CASTLE FORTRESS TURRET WITH STAIRS & TORCH (assets.jpg - Top Right)
    # =========================================================================
    turret_objs = []
    tx, ty, tz = -8.0, 0.0, 0.0

    # Base flared ring
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=2.2, depth=0.6)
    t_base = bpy.context.active_object
    t_base.name = "Turret_Plinth-col"
    t_base.location = (tx, ty, tz + 0.3)
    t_base.data.materials.append(mat_stone_dark)
    apply_bevel(t_base, 0.06)
    turret_objs.append(t_base)

    # Main Cylindrical Stone Shaft
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=1.85, depth=4.6)
    t_shaft = bpy.context.active_object
    t_shaft.name = "Turret_Shaft-col"
    t_shaft.location = (tx, ty, tz + 2.8)
    t_shaft.data.materials.append(mat_stone_hewn)
    apply_bevel(t_shaft, 0.04)
    turret_objs.append(t_shaft)

    # Upper Corbel Ring
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=2.25, depth=0.45)
    t_corbel = bpy.context.active_object
    t_corbel.name = "Turret_Corbel"
    t_corbel.location = (tx, ty, tz + 5.25)
    t_corbel.data.materials.append(mat_stone_dark)
    apply_bevel(t_corbel, 0.05)
    turret_objs.append(t_corbel)

    # Crenellated Battlements (Parapet with alternating embrasures)
    num_merlons = 8
    for m in range(num_merlons):
        m_ang = (m / num_merlons) * 2 * math.pi
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        merlon = bpy.context.active_object
        merlon.name = f"Turret_Merlon_{m}"
        merlon.scale = (0.55, 0.35, 0.75)
        merlon.rotation_euler = (0, 0, m_ang)
        merlon.location = (tx + math.cos(m_ang) * 2.05, ty + math.sin(m_ang) * 2.05, tz + 5.85)
        merlon.data.materials.append(mat_stone_hewn)
        apply_bevel(merlon, 0.03)
        turret_objs.append(merlon)

    # Stone Spiral / Curved Steps leading to elevated entrance
    num_steps = 7
    for s in range(num_steps):
        s_rad = 2.4 + s * 0.12
        s_ang = math.radians(20 - s * 14)
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        step = bpy.context.active_object
        step.name = f"Turret_Step_{s}"
        step.scale = (0.85, 0.45, 0.18)
        step.rotation_euler = (0, 0, s_ang)
        step.location = (tx + math.cos(s_ang) * s_rad, ty + math.sin(s_ang) * s_rad, tz + 0.15 + s * 0.18)
        step.data.materials.append(mat_stone_dark)
        apply_bevel(step, 0.02)
        turret_objs.append(step)

    # Elevated Arched Wooden Door
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    t_door = bpy.context.active_object
    t_door.scale = (0.85, 0.15, 1.6)
    door_ang = math.radians(20)
    t_door.rotation_euler = (0, 0, door_ang)
    t_door.location = (tx + math.cos(door_ang) * 1.82, ty + math.sin(door_ang) * 1.82, tz + 2.0)
    t_door.data.materials.append(mat_wood_aged)
    turret_objs.append(t_door)

    # Wall Mounted Torch on Sconce
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.04, depth=0.45)
    sconce = bpy.context.active_object
    sconce.rotation_euler = (math.radians(-35), 0, math.radians(45))
    sconce.location = (tx + 1.6, ty - 1.2, tz + 2.8)
    sconce.data.materials.append(mat_iron_forged)
    turret_objs.append(sconce)

    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.12, depth=0.35)
    flame = bpy.context.active_object
    flame.location = (tx + 1.8, ty - 1.4, tz + 3.1)
    flame.data.materials.append(mat_torch_fire)
    turret_objs.append(flame)

    # Royal Blue Banner hanging from battlements
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    t_banner = bpy.context.active_object
    t_banner.scale = (0.8, 0.04, 2.2)
    t_banner.location = (tx + 0.2, ty - 2.28, tz + 4.2)
    t_banner.data.materials.append(mat_banner_royal)
    turret_objs.append(t_banner)

    polished_assets["castle_fortress_turret"] = turret_objs

    # =========================================================================
    # 2. MEDIEVAL STONE BRIDGE WITH ARCHED SPANS (assets.jpg - Top Far Right)
    # =========================================================================
    bridge_objs = []
    bx, by, bz = -1.5, 0.0, 0.0

    # Bridge Roadway / Deck (Smoothly arched)
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    b_deck = bpy.context.active_object
    b_deck.name = "Bridge_Deck-col"
    b_deck.scale = (5.8, 2.4, 0.4)
    b_deck.location = (bx, by, bz + 2.2)
    b_deck.data.materials.append(mat_stone_hewn)
    apply_bevel(b_deck, 0.04)
    bridge_objs.append(b_deck)

    # Parapet Handrails (Left & Right)
    for side, py in [("North", 1.2), ("South", -1.2)]:
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        rail = bpy.context.active_object
        rail.name = f"Bridge_Parapet_{side}-col"
        rail.scale = (5.8, 0.28, 0.7)
        rail.location = (bx, by + py, bz + 2.7)
        rail.data.materials.append(mat_stone_dark)
        apply_bevel(rail, 0.03)
        bridge_objs.append(rail)

    # Under-bridge Curved Arch Voussoirs (Segmented stone arch)
    arch_segs = 11
    arch_r = 2.2
    for a in range(arch_segs):
        t = a / (arch_segs - 1)
        ang = math.pi - t * math.pi
        ax = bx + math.cos(ang) * arch_r
        az = bz + math.sin(ang) * 1.5 + 0.5
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        ab = bpy.context.active_object
        ab.scale = (0.52, 2.38, 0.38)
        ab.rotation_euler = (0, -(ang - math.pi/2), 0)
        ab.location = (ax, by, az)
        ab.data.materials.append(mat_stone_hewn)
        apply_bevel(ab, 0.02)
        bridge_objs.append(ab)

    # Stone Abutments on both ends
    for sx in [-2.7, 2.7]:
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        abut = bpy.context.active_object
        abut.name = f"Bridge_Abutment_{sx}-col"
        abut.scale = (1.2, 2.6, 2.2)
        abut.location = (bx + sx, by, bz + 1.1)
        abut.data.materials.append(mat_stone_dark)
        apply_bevel(abut, 0.05)
        bridge_objs.append(abut)

    polished_assets["medieval_stone_bridge"] = bridge_objs

    # =========================================================================
    # 3. MEDIEVAL CARGO WAGON / CART WITH WHEELS (assets.jpg - Bottom Row)
    # =========================================================================
    wagon_objs = []
    wx, wy, wz = 4.5, 0.0, 0.0

    # Wagon Chassis & Timber Bed
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    w_bed = bpy.context.active_object
    w_bed.name = "Wagon_Bed-convcol"
    w_bed.scale = (2.4, 1.3, 0.15)
    w_bed.location = (wx, wy, wz + 0.72)
    w_bed.data.materials.append(mat_wood_beam)
    apply_bevel(w_bed, 0.02)
    wagon_objs.append(w_bed)

    # Wooden Side Stakes / Railings
    for sy in [-0.62, 0.62]:
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        side_rail = bpy.context.active_object
        side_rail.scale = (2.4, 0.08, 0.55)
        side_rail.location = (wx, wy + sy, wz + 1.05)
        side_rail.data.materials.append(mat_wood_aged)
        wagon_objs.append(side_rail)

    # Front Tongue / Tow Pole
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.06, depth=1.8)
    pole = bpy.context.active_object
    pole.rotation_euler = (0, math.radians(85), 0)
    pole.location = (wx - 1.8, wy, wz + 0.5)
    pole.data.materials.append(mat_wood_beam)
    wagon_objs.append(pole)

    # 4 Spoked Wooden Wheels with Iron Rims
    wheel_coords = [(-0.85, -0.78), (-0.85, 0.78), (0.85, -0.78), (0.85, 0.78)]
    for idx, (hx, hy) in enumerate(wheel_coords):
        # Iron outer tire
        bpy.ops.mesh.primitive_torus_add(major_radius=0.55, minor_radius=0.04, major_segments=18, minor_segments=6)
        rim = bpy.context.active_object
        rim.name = f"Wagon_Wheel_Rim_{idx}"
        rim.rotation_euler = (math.radians(90), 0, 0)
        rim.location = (wx + hx, wy + hy, wz + 0.55)
        rim.data.materials.append(mat_iron_forged)
        wagon_objs.append(rim)

        # Wooden hub
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.12, depth=0.22)
        hub = bpy.context.active_object
        hub.rotation_euler = (math.radians(90), 0, 0)
        hub.location = (wx + hx, wy + hy, wz + 0.55)
        hub.data.materials.append(mat_wood_beam)
        wagon_objs.append(hub)

        # 8 Spokes per wheel
        for sp in range(6):
            sp_ang = (sp / 6) * math.pi
            bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.025, depth=0.95)
            spoke = bpy.context.active_object
            spoke.rotation_euler = (math.radians(90), sp_ang, 0)
            spoke.location = (wx + hx, wy + hy, wz + 0.55)
            spoke.data.materials.append(mat_wood_aged)
            wagon_objs.append(spoke)

    # Cargo Loaded in Wagon: 1 Barrel + 2 Crates
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.38, depth=0.85)
    w_barrel = bpy.context.active_object
    w_barrel.scale = (1.1, 1.1, 1.0)
    w_barrel.location = (wx - 0.45, wy, wz + 1.25)
    w_barrel.data.materials.append(mat_wood_aged)
    wagon_objs.append(w_barrel)

    bpy.ops.mesh.primitive_cube_add(size=0.7)
    w_crate1 = bpy.context.active_object
    w_crate1.location = (wx + 0.45, wy - 0.15, wz + 1.15)
    w_crate1.data.materials.append(mat_wood_beam)
    wagon_objs.append(w_crate1)

    bpy.ops.mesh.primitive_cube_add(size=0.6)
    w_crate2 = bpy.context.active_object
    w_crate2.rotation_euler = (0, 0, math.radians(12))
    w_crate2.location = (wx + 0.42, wy + 0.15, wz + 1.75)
    w_crate2.data.materials.append(mat_wood_beam)
    wagon_objs.append(w_crate2)

    polished_assets["medieval_cargo_wagon"] = wagon_objs

    # =========================================================================
    # 4. CIRCULAR RITUAL TELEPORT GROUND RUNE DISC (assets2.jpg - Bottom Center)
    # =========================================================================
    rune_objs = []
    rx, ry, rz = 9.5, 0.0, 0.0

    # Outer Raised Stone Ring with beveled lip
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=1.85, depth=0.22)
    r_outer = bpy.context.active_object
    r_outer.name = "Rune_OuterRing-col"
    r_outer.location = (rx, ry, rz + 0.11)
    r_outer.data.materials.append(mat_stone_dark)
    apply_bevel(r_outer, 0.04)
    rune_objs.append(r_outer)

    # Inner Concentric Stepped Stone Disc
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=1.55, depth=0.26)
    r_inner = bpy.context.active_object
    r_inner.name = "Rune_InnerDisc"
    r_inner.location = (rx, ry, rz + 0.14)
    r_inner.data.materials.append(mat_stone_hewn)
    apply_bevel(r_inner, 0.03)
    rune_objs.append(r_inner)

    # Carved 4-Pointed Star Compass Emblem
    for st in range(2):
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        star_bar = bpy.context.active_object
        star_bar.scale = (2.2, 0.28, 0.08)
        star_bar.rotation_euler = (0, 0, math.radians(st * 90))
        star_bar.location = (rx, ry, rz + 0.28)
        star_bar.data.materials.append(mat_stone_dark)
        apply_bevel(star_bar, 0.02)
        rune_objs.append(star_bar)

    # Glowing Diamond Star Core (Ethereal mana center)
    bpy.ops.mesh.primitive_cylinder_add(vertices=4, radius=0.45, depth=0.12)
    core_gem = bpy.context.active_object
    core_gem.name = "Rune_GlowCore"
    core_gem.rotation_euler = (0, 0, math.radians(45))
    core_gem.location = (rx, ry, rz + 0.32)
    core_gem.data.materials.append(mat_crystal_blue)
    rune_objs.append(core_gem)

    polished_assets["ritual_teleport_rune_disc"] = rune_objs

    # =========================================================================
    # 5. ANCIENT BROKEN RUNIC COLUMN WITH EMBEDDED CRYSTAL (assets2.jpg)
    # =========================================================================
    col_objs = []
    kx, ky, kz = -4.8, 0.0, 0.0

    # Stepped Plinth Base
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    col_base = bpy.context.active_object
    col_base.name = "Runic_Column_Base-convcol"
    col_base.scale = (1.2, 1.2, 0.4)
    col_base.location = (kx, ky, kz + 0.2)
    col_base.data.materials.append(mat_stone_dark)
    apply_bevel(col_base, 0.04)
    col_objs.append(col_base)

    # Fluted / Carved Column Shaft with Fractured Broken Top
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    col_shaft = bpy.context.active_object
    col_shaft.name = "Runic_Column_Shaft-convcol"
    col_shaft.scale = (0.85, 0.85, 2.6)
    col_shaft.location = (kx, ky, kz + 1.6)
    col_shaft.data.materials.append(mat_stone_hewn)
    apply_bevel(col_shaft, 0.04)
    col_objs.append(col_shaft)

    # Inset Glowing Rhombus Blue Mana Gem
    bpy.ops.mesh.primitive_cylinder_add(vertices=4, radius=0.16, depth=0.12)
    col_gem = bpy.context.active_object
    col_gem.name = "Runic_Column_Gem"
    col_gem.rotation_euler = (math.radians(90), 0, math.radians(45))
    col_gem.location = (kx, ky - 0.44, kz + 1.8)
    col_gem.data.materials.append(mat_crystal_blue)
    col_objs.append(col_gem)

    # Broken Stone Chunk on top angled with fracture
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    cap_chunk = bpy.context.active_object
    cap_chunk.scale = (0.75, 0.75, 0.45)
    cap_chunk.rotation_euler = (math.radians(18), math.radians(-12), 0)
    cap_chunk.location = (kx + 0.05, ky + 0.05, kz + 3.0)
    cap_chunk.data.materials.append(mat_stone_hewn)
    apply_bevel(cap_chunk, 0.05)
    col_objs.append(cap_chunk)

    polished_assets["ancient_runic_column"] = col_objs

    # =========================================================================
    # 6. TREASURE GOLD COIN PILE (assets1.jpg - Bottom Center)
    # =========================================================================
    gold_objs = []
    gpx, gpy, gpz = 1.8, 0.0, 0.0

    # Mound Base
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.9, depth=0.25)
    mound = bpy.context.active_object
    mound.name = "Gold_Mound_Base-convcol"
    mound.location = (gpx, gpy, gpz + 0.12)
    mound.data.materials.append(mat_gold_coins)
    gold_objs.append(mound)

    # Individual Gold Coins scattered on the mound surface
    num_coins = 48
    for c in range(num_coins):
        c_r = random.uniform(0.1, 0.75)
        c_ang = random.uniform(0, math.pi * 2)
        c_z = 0.22 + (1.0 - c_r / 0.8) * 0.28 + random.uniform(0, 0.06)

        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.10, depth=0.035)
        coin = bpy.context.active_object
        coin.name = f"Gold_Coin_{c}"
        coin.rotation_euler = (random.uniform(-0.35, 0.35), random.uniform(-0.35, 0.35), random.uniform(0, math.pi))
        coin.location = (gpx + math.cos(c_ang) * c_r, gpy + math.sin(c_ang) * c_r, gpz + c_z)
        coin.data.materials.append(mat_gold_coins)
        gold_objs.append(coin)

    polished_assets["treasure_gold_pile"] = gold_objs

    # Export each polished asset to models/<name>.glb
    for asset_name, objs in polished_assets.items():
        export_asset(objs, asset_name)

    # Setup Preview Camera & Lighting
    bpy.ops.object.camera_add(location=(0.0, -18.0, 6.2), rotation=(math.radians(74), 0, 0))
    cam = bpy.context.active_object
    cam.name = "RenderCamera"
    bpy.context.scene.camera = cam

    bpy.ops.object.light_add(type='SUN', location=(15, -15, 20))
    sun = bpy.context.active_object
    sun.data.energy = 4.5
    sun.data.color = (1.0, 0.96, 0.90)
    sun.rotation_euler = (math.radians(45), math.radians(22), math.radians(-30))

    bpy.ops.object.light_add(type='SUN', location=(-12, -10, 14))
    fill = bpy.context.active_object
    fill.data.energy = 1.8
    fill.data.color = (0.75, 0.88, 1.0)
    fill.rotation_euler = (math.radians(52), math.radians(-28), math.radians(45))

    bpy.context.scene.render.engine = 'BLENDER_EEVEE_NEXT' if hasattr(bpy.types, 'RenderSettings') and 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
    bpy.context.scene.render.resolution_x = 1280
    bpy.context.scene.render.resolution_y = 640
    bpy.context.scene.render.film_transparent = True

    # Save .blend
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("blender_files/polished_expansion.blend"))

    # Render Preview
    bpy.context.scene.render.filepath = os.path.abspath("previews/polished_expansion.png")
    bpy.ops.render.render(write_still=True)

    print("POLISHED_EXPANSION_SUCCESS")

if __name__ == "__main__":
    build_polished()
