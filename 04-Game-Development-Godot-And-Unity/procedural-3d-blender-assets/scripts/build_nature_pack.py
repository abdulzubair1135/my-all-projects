import bpy
import math
import random
import os

def clear_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for block in bpy.data.meshes:
        bpy.data.meshes.remove(block)
    for block in bpy.data.materials:
        bpy.data.materials.remove(block)

def create_mat(name, color, roughness=0.85):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    if bsdf:
        bsdf.inputs['Base Color'].default_value = color
        bsdf.inputs['Roughness'].default_value = roughness
    return mat

def export_asset(obj_list, glb_name):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in obj_list:
        obj.select_set(True)
    out_path = os.path.abspath(f"models/{glb_name}.glb")
    bpy.ops.export_scene.gltf(
        filepath=out_path,
        export_format='GLB',
        use_selection=True,
        export_apply=True
    )
    print(f"Exported: {out_path}")

def build_nature():
    clear_scene()

    # Materials
    mat_bark_dark = create_mat("Mat_BarkDark", (0.28, 0.18, 0.11, 1.0), roughness=0.9)
    mat_bark_palm = create_mat("Mat_BarkPalm", (0.42, 0.35, 0.28, 1.0), roughness=0.85)
    mat_bark_oak = create_mat("Mat_BarkOak", (0.35, 0.25, 0.16, 1.0), roughness=0.9)
    mat_pine_needle = create_mat("Mat_PineNeedles", (0.08, 0.25, 0.12, 1.0), roughness=0.8)
    mat_palm_leaf = create_mat("Mat_PalmLeaves", (0.16, 0.42, 0.10, 1.0), roughness=0.7)
    mat_oak_leaf = create_mat("Mat_OakLeaves", (0.22, 0.48, 0.14, 1.0), roughness=0.75)
    mat_willow_leaf = create_mat("Mat_WillowLeaves", (0.30, 0.52, 0.20, 1.0), roughness=0.7)
    mat_grass_green = create_mat("Mat_GrassGreen", (0.25, 0.55, 0.15, 1.0), roughness=0.6)
    mat_soil = create_mat("Mat_DirtSoil", (0.20, 0.14, 0.09, 1.0), roughness=0.95)

    all_assets = {}

    # -------------------------------------------------------------
    # 1. PINE / SPRUCE TREE (Image 2 - Tree #2)
    # -------------------------------------------------------------
    pine_objs = []
    # Trunk
    bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=6.5)
    pine_trunk = bpy.context.active_object
    pine_trunk.name = "Pine_Trunk"
    pine_trunk.location = (-6.0, 0, 3.25)
    pine_trunk.data.materials.append(mat_bark_dark)
    pine_objs.append(pine_trunk)

    # Conical needle tiers (6 tiers tapering upward)
    tiers = [
        (2.0, 2.2, 1.3),
        (2.8, 1.9, 1.2),
        (3.6, 1.6, 1.1),
        (4.4, 1.3, 1.0),
        (5.1, 1.0, 0.9),
        (5.8, 0.6, 0.9),
        (6.4, 0.3, 0.7)
    ]
    for idx, (tz, rad, h) in enumerate(tiers):
        bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=rad, depth=h)
        cone = bpy.context.active_object
        cone.name = f"Pine_Tier_{idx+1}"
        cone.location = (-6.0, 0, tz)
        cone.data.materials.append(mat_pine_needle)
        pine_objs.append(cone)

    all_assets["tree_pine"] = pine_objs

    # -------------------------------------------------------------
    # 2. PALM TREE (Image 2 - Tree #3)
    # -------------------------------------------------------------
    palm_objs = []
    # Segmented curved trunk
    segments = 12
    pz = 0.0
    px = -1.5
    trunk_curve_dx = 0.05
    for s in range(segments):
        h_seg = 0.6
        r_seg = 0.24 - (s * 0.008)
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=r_seg, depth=h_seg)
        seg = bpy.context.active_object
        seg.name = f"Palm_Trunk_Seg_{s}"
        curve_offset = math.sin(s * 0.25) * 0.3
        seg.location = (px + curve_offset, 0, pz + h_seg/2)
        seg.rotation_euler = (0, math.radians(-3), 0)
        seg.data.materials.append(mat_bark_palm)
        palm_objs.append(seg)
        pz += h_seg - 0.05

    # Palm Fronds at the top
    top_pos = (px + math.sin(segments * 0.25) * 0.3, 0, pz)
    num_fronds = 16
    for f in range(num_fronds):
        angle = (f / num_fronds) * 2 * math.pi
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        frond = bpy.context.active_object
        frond.name = f"Palm_Frond_{f}"
        frond_len = 2.4 + random.uniform(-0.2, 0.3)
        frond.scale = (frond_len, 0.35, 0.04)
        
        # Position at trunk top and radiate outward
        fx = top_pos[0] + math.cos(angle) * (frond_len / 2) * 0.8
        fy = top_pos[1] + math.sin(angle) * (frond_len / 2) * 0.8
        fz = top_pos[2] - 0.15
        frond.location = (fx, fy, fz)
        frond.rotation_euler = (math.radians(random.uniform(20, 35)), math.radians(random.uniform(-15, 15)), angle)
        frond.data.materials.append(mat_palm_leaf)
        palm_objs.append(frond)

    all_assets["tree_palm"] = palm_objs

    # -------------------------------------------------------------
    # 3. OAK / DECIDUOUS TREE (Image 2 - Tree #1)
    # -------------------------------------------------------------
    oak_objs = []
    # Sturdy trunk
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.45, depth=3.8)
    oak_trunk = bpy.context.active_object
    oak_trunk.name = "Oak_Trunk"
    oak_trunk.location = (-11.0, 0, 1.9)
    oak_trunk.data.materials.append(mat_bark_oak)
    oak_objs.append(oak_trunk)

    # 3 Large branch limbs
    branch_specs = [
        (-0.7, -0.4, 3.2, 0.4, 0.3, 1.6, math.radians(35), math.radians(-25)),
        (0.8, 0.3, 3.3, 0.35, 0.3, 1.7, math.radians(-30), math.radians(40)),
        (0.2, -0.8, 3.5, 0.35, 0.3, 1.5, math.radians(40), math.radians(10))
    ]
    for b_idx, (bx, by, bz, rx, ry, blen, rx_rot, ry_rot) in enumerate(branch_specs):
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.25, depth=blen)
        b_limb = bpy.context.active_object
        b_limb.location = (-11.0 + bx, by, bz)
        b_limb.rotation_euler = (rx_rot, ry_rot, 0)
        b_limb.data.materials.append(mat_bark_oak)
        oak_objs.append(b_limb)

    # Volumetric stylized leaf clusters
    canopy_clusters = [
        (0, 0, 5.0, 2.6, 2.4, 2.0),
        (-1.2, -0.6, 4.4, 1.8, 1.7, 1.6),
        (1.3, 0.5, 4.5, 1.7, 1.8, 1.5),
        (0.3, -1.2, 4.3, 1.6, 1.6, 1.4),
        (0.2, 1.1, 4.6, 1.5, 1.6, 1.5),
        (0, 0, 5.8, 1.8, 1.7, 1.4)
    ]
    for c_idx, (cx, cy, cz, sx, sy, sz) in enumerate(canopy_clusters):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0)
        cluster = bpy.context.active_object
        cluster.name = f"Oak_Canopy_{c_idx}"
        cluster.scale = (sx, sy, sz)
        cluster.location = (-11.0 + cx, cy, cz)
        cluster.data.materials.append(mat_oak_leaf)
        oak_objs.append(cluster)

    all_assets["tree_oak"] = oak_objs

    # -------------------------------------------------------------
    # 4. WEEPING WILLOW TREE (Image 2 - Tree #4)
    # -------------------------------------------------------------
    willow_objs = []
    # Trunk
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.42, depth=3.2)
    w_trunk = bpy.context.active_object
    w_trunk.name = "Willow_Trunk"
    w_trunk.location = (3.5, 0, 1.6)
    w_trunk.data.materials.append(mat_bark_oak)
    willow_objs.append(w_trunk)

    # Dome canopy core
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.8)
    w_core = bpy.context.active_object
    w_core.name = "Willow_Top"
    w_core.scale = (1.5, 1.5, 1.0)
    w_core.location = (3.5, 0, 4.2)
    w_core.data.materials.append(mat_willow_leaf)
    willow_objs.append(w_core)

    # Cascading weeping hanging branches around periphery
    num_cascades = 18
    for i in range(num_cascades):
        ang = (i / num_cascades) * 2 * math.pi
        rad = 1.9 + random.uniform(-0.2, 0.3)
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.22, depth=2.8)
        cascade = bpy.context.active_object
        cascade.name = f"Willow_Cascade_{i}"
        cascade.scale = (1.0, 1.0, 1.0)
        cascade.location = (3.5 + math.cos(ang) * rad, math.sin(ang) * rad, 3.0)
        cascade.rotation_euler = (math.sin(ang)*0.15, -math.cos(ang)*0.15, 0)
        cascade.data.materials.append(mat_willow_leaf)
        willow_objs.append(cascade)

    all_assets["tree_willow"] = willow_objs

    # -------------------------------------------------------------
    # 5. ROUND CANOPY TREE (Image 2 - Tree #5)
    # -------------------------------------------------------------
    round_objs = []
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.35, depth=3.0)
    r_trunk = bpy.context.active_object
    r_trunk.name = "Round_Trunk"
    r_trunk.location = (8.0, 0, 1.5)
    r_trunk.data.materials.append(mat_bark_oak)
    round_objs.append(r_trunk)

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=2.3)
    r_canopy = bpy.context.active_object
    r_canopy.name = "Round_Canopy"
    r_canopy.scale = (1.0, 1.0, 1.25)
    r_canopy.location = (8.0, 0, 4.4)
    r_canopy.data.materials.append(mat_oak_leaf)
    round_objs.append(r_canopy)

    all_assets["tree_round"] = round_objs

    # -------------------------------------------------------------
    # 6. GRASS CLUMP 1: TUFTED GRASS WITH SOIL CLUMP (Image 3)
    # -------------------------------------------------------------
    tuft1_objs = []
    # Soil mound / root base
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.32, depth=0.18)
    soil = bpy.context.active_object
    soil.name = "Grass_Tuft1_Soil"
    soil.location = (-2.0, -4.5, 0.09)
    soil.data.materials.append(mat_soil)
    tuft1_objs.append(soil)

    # Blades (dense cluster radiating upward with curved tips)
    num_blades = 28
    for b in range(num_blades):
        b_angle = (b / num_blades) * 2 * math.pi + random.uniform(-0.1, 0.1)
        b_dist = random.uniform(0.04, 0.24)
        b_len = random.uniform(0.7, 1.1)
        
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.035, depth=b_len)
        blade = bpy.context.active_object
        blade.name = f"Tuft1_Blade_{b}"
        blade.scale = (0.35, 1.0, 1.0)
        
        bx = -2.0 + math.cos(b_angle) * b_dist
        by = -4.5 + math.sin(b_angle) * b_dist
        bz = 0.15 + b_len / 2
        blade.location = (bx, by, bz)
        lean_angle = (b_dist / 0.24) * 0.35
        blade.rotation_euler = (math.sin(b_angle) * lean_angle, -math.cos(b_angle) * lean_angle, b_angle)
        blade.data.materials.append(mat_grass_green)
        tuft1_objs.append(blade)

    all_assets["grass_tufted_clump"] = tuft1_objs

    # -------------------------------------------------------------
    # 7. GRASS CLUMP 2: WILD TALL GRASS (Image 4)
    # -------------------------------------------------------------
    tuft2_objs = []
    num_wild_blades = 36
    for b in range(num_wild_blades):
        w_angle = (b / num_wild_blades) * 2 * math.pi + random.uniform(-0.2, 0.2)
        w_dist = random.uniform(0.02, 0.35)
        w_len = random.uniform(0.8, 1.4)

        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.03, depth=w_len)
        w_blade = bpy.context.active_object
        w_blade.name = f"Tuft2_Blade_{b}"
        w_blade.scale = (0.25, 1.0, 1.0)

        wx = 2.0 + math.cos(w_angle) * w_dist
        wy = -4.5 + math.sin(w_angle) * w_dist
        wz = w_len / 2
        w_blade.location = (wx, wy, wz)
        spread_lean = 0.2 + (w_dist / 0.35) * 0.45
        w_blade.rotation_euler = (math.sin(w_angle) * spread_lean, -math.cos(w_angle) * spread_lean, w_angle)
        w_blade.data.materials.append(mat_grass_green)
        tuft2_objs.append(w_blade)

    all_assets["grass_wild_patch"] = tuft2_objs

    # Export each individual asset to models/<name>.glb
    for asset_name, objs in all_assets.items():
        export_asset(objs, asset_name)

    # Setup Camera & Light for Nature overview preview
    bpy.ops.object.camera_add(location=(0, -18.0, 4.5), rotation=(math.radians(82), 0, 0))
    cam = bpy.context.active_object
    cam.name = "RenderCamera"
    bpy.context.scene.camera = cam

    bpy.ops.object.light_add(type='SUN', location=(10, -15, 18))
    sun = bpy.context.active_object
    sun.data.energy = 4.0
    sun.rotation_euler = (math.radians(45), math.radians(25), math.radians(-35))

    bpy.ops.object.light_add(type='SUN', location=(-10, -10, 10))
    fill = bpy.context.active_object
    fill.data.energy = 1.8
    fill.rotation_euler = (math.radians(50), math.radians(-30), math.radians(45))

    bpy.context.scene.render.engine = 'BLENDER_EEVEE_NEXT' if hasattr(bpy.types, 'RenderSettings') and 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
    bpy.context.scene.render.resolution_x = 1200
    bpy.context.scene.render.resolution_y = 600
    bpy.context.scene.render.film_transparent = True

    # Save nature_pack.blend
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("blender_files/nature_pack.blend"))

    # Render nature_pack preview
    bpy.context.scene.render.filepath = os.path.abspath("previews/nature_pack.png")
    bpy.ops.render.render(write_still=True)

    print("NATURE_PACK_SUCCESS")

if __name__ == "__main__":
    build_nature()
