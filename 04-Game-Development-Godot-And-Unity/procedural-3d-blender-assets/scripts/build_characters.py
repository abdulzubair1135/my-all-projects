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

def create_pbr_mat(name, color, roughness=0.7, metallic=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    if bsdf:
        bsdf.inputs['Base Color'].default_value = color
        bsdf.inputs['Roughness'].default_value = roughness
        bsdf.inputs['Metallic'].default_value = metallic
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

def build_characters():
    clear_scene()

    # Materials for NPC Girl
    mat_skin = create_pbr_mat("Mat_SkinTone", (0.88, 0.73, 0.62, 1.0), roughness=0.6)
    mat_hair_brown = create_pbr_mat("Mat_BrownHair", (0.28, 0.17, 0.10, 1.0), roughness=0.5)
    mat_dress_green = create_pbr_mat("Mat_SageGreenDress", (0.35, 0.44, 0.30, 1.0), roughness=0.8)
    mat_blouse_cream = create_pbr_mat("Mat_CreamBlouse", (0.90, 0.88, 0.82, 1.0), roughness=0.85)
    mat_apron = create_pbr_mat("Mat_LinenApron", (0.86, 0.83, 0.74, 1.0), roughness=0.9)
    mat_boots_leather = create_pbr_mat("Mat_BrownBoots", (0.24, 0.15, 0.09, 1.0), roughness=0.55)
    mat_corset_lace = create_pbr_mat("Mat_DarkLacing", (0.16, 0.11, 0.08, 1.0), roughness=0.7)

    # Materials for NPC Male
    mat_male_skin = create_pbr_mat("Mat_MaleSkin", (0.85, 0.70, 0.58, 1.0), roughness=0.6)
    mat_male_hair = create_pbr_mat("Mat_DarkHair", (0.12, 0.12, 0.12, 1.0), roughness=0.45)
    mat_hoodie_charcoal = create_pbr_mat("Mat_CharcoalHoodie", (0.18, 0.19, 0.20, 1.0), roughness=0.85)
    mat_tshirt_olive = create_pbr_mat("Mat_OliveTShirt", (0.32, 0.35, 0.28, 1.0), roughness=0.8)
    mat_jeans_black = create_pbr_mat("Mat_BlackJeans", (0.14, 0.15, 0.16, 1.0), roughness=0.9)
    mat_sneakers_white = create_pbr_mat("Mat_WhiteSneakers", (0.88, 0.88, 0.86, 1.0), roughness=0.4)

    char_dict = {}

    # =========================================================================
    # 1. MEDIEVAL NPC GIRL (npc_girl.jpg)
    # Height ~ 1.65m, A-pose ready for Godot / animation
    # =========================================================================
    girl_objs = []
    gx, gy, gz = -1.2, 0.0, 0.0

    # Boots (Left & Right)
    for side, bx in [("L", -0.15), ("R", 0.15)]:
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        boot = bpy.context.active_object
        boot.name = f"Girl_Boot_{side}"
        boot.scale = (0.12, 0.26, 0.22)
        boot.location = (gx + bx, gy + 0.02, gz + 0.11)
        boot.data.materials.append(mat_boots_leather)
        girl_objs.append(boot)

    # Legs (under skirt)
    for side, lx in [("L", -0.15), ("R", 0.15)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.065, depth=0.45)
        leg = bpy.context.active_object
        leg.location = (gx + lx, gy, gz + 0.42)
        leg.data.materials.append(mat_skin)
        girl_objs.append(leg)

    # Long Sage Green Skirt (Flared A-line cone)
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.42, radius2=0.22, depth=0.68)
    skirt = bpy.context.active_object
    skirt.name = "Girl_Skirt"
    skirt.location = (gx, gy, gz + 0.65)
    skirt.data.materials.append(mat_dress_green)
    girl_objs.append(skirt)

    # Cream Linen Apron (Front overlay panel)
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    apron = bpy.context.active_object
    apron.name = "Girl_Apron"
    apron.scale = (0.34, 0.04, 0.52)
    apron.location = (gx, gy - 0.24, gz + 0.66)
    apron.data.materials.append(mat_apron)
    girl_objs.append(apron)

    # Apron Waistband & Bow Ribbon at back
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.24, depth=0.06)
    apron_band = bpy.context.active_object
    apron_band.scale = (0.9, 0.75, 1.0)
    apron_band.location = (gx, gy, gz + 0.94)
    apron_band.data.materials.append(mat_apron)
    girl_objs.append(apron_band)

    # Leather Pouch on right hip
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    pouch = bpy.context.active_object
    pouch.scale = (0.08, 0.10, 0.12)
    pouch.location = (gx + 0.24, gy - 0.05, gz + 0.90)
    pouch.data.materials.append(mat_boots_leather)
    girl_objs.append(pouch)

    # Torso: Fitted Corset / Bodice
    bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=0.20, depth=0.32)
    bodice = bpy.context.active_object
    bodice.name = "Girl_Bodice"
    bodice.scale = (1.0, 0.8, 1.0)
    bodice.location = (gx, gy, gz + 1.10)
    bodice.data.materials.append(mat_dress_green)
    girl_objs.append(bodice)

    # Front Corset Lacing (Cross details)
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    laces = bpy.context.active_object
    laces.scale = (0.08, 0.02, 0.22)
    laces.location = (gx, gy - 0.17, gz + 1.12)
    laces.data.materials.append(mat_corset_lace)
    girl_objs.append(laces)

    # Upper Blouse Chest & Neckline (Cream linen)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.18, depth=0.15)
    blouse_top = bpy.context.active_object
    blouse_top.scale = (0.95, 0.75, 1.0)
    blouse_top.location = (gx, gy, gz + 1.28)
    blouse_top.data.materials.append(mat_blouse_cream)
    girl_objs.append(blouse_top)

    # Puff Sleeves (Left & Right)
    for side, sx in [("L", -0.26), ("R", 0.26)]:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.10)
        puff = bpy.context.active_object
        puff.location = (gx + sx, gy, gz + 1.25)
        puff.data.materials.append(mat_blouse_cream)
        girl_objs.append(puff)

        # Forearm & Hand in A-pose
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.04, depth=0.42)
        arm = bpy.context.active_object
        arm.rotation_euler = (0, math.radians(-14 if side=="L" else 14), 0)
        arm.location = (gx + sx * 1.3, gy, gz + 1.05)
        arm.data.materials.append(mat_skin)
        girl_objs.append(arm)

    # Neck
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.06, depth=0.12)
    neck = bpy.context.active_object
    neck.location = (gx, gy, gz + 1.38)
    neck.data.materials.append(mat_skin)
    girl_objs.append(neck)

    # Head (Stylized oval face)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.13)
    head = bpy.context.active_object
    head.scale = (0.92, 1.05, 1.15)
    head.location = (gx, gy, gz + 1.52)
    head.data.materials.append(mat_skin)
    girl_objs.append(head)

    # Hair (Styled bun updo + bangs)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.15)
    hair_base = bpy.context.active_object
    hair_base.scale = (1.0, 1.05, 1.08)
    hair_base.location = (gx, gy + 0.02, gz + 1.56)
    hair_base.data.materials.append(mat_hair_brown)
    girl_objs.append(hair_base)

    # Hair Bun on top
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.09)
    bun = bpy.context.active_object
    bun.location = (gx, gy + 0.04, gz + 1.70)
    bun.data.materials.append(mat_hair_brown)
    girl_objs.append(bun)

    char_dict["npc_medieval_girl"] = girl_objs

    # =========================================================================
    # 2. MODERN MALE CHARACTER (npc_male.jpg)
    # Height ~ 1.82m, Hoodie, Jeans, Sneakers
    # =========================================================================
    male_objs = []
    mx, my, mz = 1.2, 0.0, 0.0

    # White Sneakers (Left & Right)
    for side, sx in [("L", -0.16), ("R", 0.16)]:
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        shoe = bpy.context.active_object
        shoe.name = f"Male_Shoe_{side}"
        shoe.scale = (0.13, 0.30, 0.10)
        shoe.location = (mx + sx, my + 0.02, mz + 0.05)
        shoe.data.materials.append(mat_sneakers_white)
        male_objs.append(shoe)

    # Slim Dark Charcoal Jeans (Left & Right legs)
    for side, sx in [("L", -0.16), ("R", 0.16)]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.09, depth=0.82)
        pant_leg = bpy.context.active_object
        pant_leg.name = f"Male_PantLeg_{side}"
        pant_leg.location = (mx + sx, my, mz + 0.48)
        pant_leg.data.materials.append(mat_jeans_black)
        male_objs.append(pant_leg)

    # Pelvis / Hips
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    hips = bpy.context.active_object
    hips.scale = (0.42, 0.25, 0.18)
    hips.location = (mx, my, mz + 0.94)
    hips.data.materials.append(mat_jeans_black)
    male_objs.append(hips)

    # Torso: Dark Charcoal Zip-Up Hoodie Body
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    hoodie_body = bpy.context.active_object
    hoodie_body.name = "Male_Hoodie_Torso"
    hoodie_body.scale = (0.48, 0.30, 0.58)
    hoodie_body.location = (mx, my, mz + 1.26)
    hoodie_body.data.materials.append(mat_hoodie_charcoal)
    male_objs.append(hoodie_body)

    # Olive Green T-Shirt visible in collar V
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    tshirt = bpy.context.active_object
    tshirt.scale = (0.12, 0.04, 0.15)
    tshirt.location = (mx, my - 0.16, mz + 1.45)
    tshirt.data.materials.append(mat_tshirt_olive)
    male_objs.append(tshirt)

    # Hoodie Collar / Folded Hood resting on back/shoulders
    bpy.ops.mesh.primitive_torus_add(major_radius=0.20, minor_radius=0.07, major_segments=16, minor_segments=8)
    hood = bpy.context.active_object
    hood.rotation_euler = (math.radians(-25), 0, 0)
    hood.location = (mx, my + 0.06, mz + 1.54)
    hood.data.materials.append(mat_hoodie_charcoal)
    male_objs.append(hood)

    # Hoodie Sleeves & Arms (A-pose)
    for side, sx in [("L", -0.32), ("R", 0.32)]:
        # Upper Arm
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.08, depth=0.32)
        upper_arm = bpy.context.active_object
        upper_arm.rotation_euler = (0, math.radians(-12 if side=="L" else 12), 0)
        upper_arm.location = (mx + sx, my, mz + 1.34)
        upper_arm.data.materials.append(mat_hoodie_charcoal)
        male_objs.append(upper_arm)

        # Forearm Sleeve
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.07, depth=0.30)
        forearm = bpy.context.active_object
        forearm.rotation_euler = (0, math.radians(-10 if side=="L" else 10), 0)
        forearm.location = (mx + sx * 1.15, my, mz + 1.08)
        forearm.data.materials.append(mat_hoodie_charcoal)
        male_objs.append(forearm)

        # Hand
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        hand = bpy.context.active_object
        hand.scale = (0.06, 0.10, 0.12)
        hand.location = (mx + sx * 1.22, my, mz + 0.88)
        hand.data.materials.append(mat_male_skin)
        male_objs.append(hand)

    # Neck
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.07, depth=0.14)
    m_neck = bpy.context.active_object
    m_neck.location = (mx, my, mz + 1.58)
    m_neck.data.materials.append(mat_male_skin)
    male_objs.append(m_neck)

    # Male Head
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.14)
    m_head = bpy.context.active_object
    m_head.scale = (0.95, 1.08, 1.2)
    m_head.location = (mx, my, mz + 1.72)
    m_head.data.materials.append(mat_male_skin)
    male_objs.append(m_head)

    # Dark Wavy Hair
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.16)
    m_hair = bpy.context.active_object
    m_hair.scale = (1.02, 1.10, 1.15)
    m_hair.location = (mx, my - 0.02, mz + 1.78)
    m_hair.data.materials.append(mat_male_hair)
    male_objs.append(m_hair)

    char_dict["character_male_hoodie"] = male_objs

    # Export both characters
    for name, objs in char_dict.items():
        export_asset(objs, name)

    # Preview Camera & Lighting
    bpy.ops.object.camera_add(location=(0.0, -5.5, 1.1), rotation=(math.radians(88), 0, 0))
    cam = bpy.context.active_object
    cam.name = "RenderCamera"
    bpy.context.scene.camera = cam

    # Three-point studio lighting for character showcase
    bpy.ops.object.light_add(type='SUN', location=(4, -4, 5))
    key = bpy.context.active_object
    key.data.energy = 4.0
    key.data.color = (1.0, 0.98, 0.95)
    key.rotation_euler = (math.radians(45), math.radians(20), math.radians(-25))

    bpy.ops.object.light_add(type='SUN', location=(-4, -3, 3))
    fill = bpy.context.active_object
    fill.data.energy = 2.0
    fill.data.color = (0.85, 0.92, 1.0)
    fill.rotation_euler = (math.radians(50), math.radians(-30), math.radians(35))

    bpy.ops.object.light_add(type='SUN', location=(0, 4, 4))
    rim = bpy.context.active_object
    rim.data.energy = 2.5
    rim.rotation_euler = (math.radians(-50), 0, math.radians(180))

    bpy.context.scene.render.engine = 'BLENDER_EEVEE_NEXT' if hasattr(bpy.types, 'RenderSettings') and 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
    bpy.context.scene.render.resolution_x = 1080
    bpy.context.scene.render.resolution_y = 720
    bpy.context.scene.render.film_transparent = True

    # Save .blend
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("blender_files/characters.blend"))

    # Render Preview
    bpy.context.scene.render.filepath = os.path.abspath("previews/characters.png")
    bpy.ops.render.render(write_still=True)

    print("CHARACTERS_SUCCESS")

if __name__ == "__main__":
    build_characters()
