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

def create_material(name, base_color, roughness=0.8, metallic=0.0, emission_color=None, emission_strength=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    if bsdf:
        bsdf.inputs['Base Color'].default_value = base_color
        bsdf.inputs['Roughness'].default_value = roughness
        bsdf.inputs['Metallic'].default_value = metallic
        if emission_color and 'Emission Color' in bsdf.inputs:
            bsdf.inputs['Emission Color'].default_value = emission_color
            if 'Emission Strength' in bsdf.inputs:
                bsdf.inputs['Emission Strength'].default_value = emission_strength
    return mat

def build_rustic_cabin():
    clear_scene()

    # Materials
    mat_stone = create_material("Mat_StoneFoundation", (0.32, 0.30, 0.28, 1.0), roughness=0.9)
    mat_log_dark = create_material("Mat_LogDark", (0.38, 0.24, 0.13, 1.0), roughness=0.75)
    mat_log_med = create_material("Mat_LogMed", (0.46, 0.30, 0.17, 1.0), roughness=0.7)
    mat_wood_deck = create_material("Mat_WoodDeck", (0.35, 0.22, 0.12, 1.0), roughness=0.8)
    mat_wood_trim = create_material("Mat_WoodTrim", (0.28, 0.16, 0.08, 1.0), roughness=0.6)
    mat_shingles = create_material("Mat_DarkShingles", (0.20, 0.19, 0.19, 1.0), roughness=0.85)
    mat_window_glow = create_material("Mat_WindowWarm", (0.95, 0.82, 0.55, 1.0), roughness=0.1, emission_color=(1.0, 0.85, 0.55, 1.0), emission_strength=2.0)
    mat_glass_dark = create_material("Mat_WindowGlass", (0.15, 0.18, 0.22, 1.0), roughness=0.05, metallic=0.2)
    mat_chimney = create_material("Mat_ChimneyStone", (0.25, 0.24, 0.23, 1.0), roughness=0.95)
    mat_lantern_metal = create_material("Mat_LanternMetal", (0.1, 0.1, 0.1, 1.0), roughness=0.3, metallic=0.9)
    mat_lantern_glow = create_material("Mat_LanternGlow", (1.0, 0.7, 0.2, 1.0), roughness=0.1, emission_color=(1.0, 0.7, 0.2, 1.0), emission_strength=5.0)

    # Dimensions
    w = 6.2 # cabin width
    d = 5.4 # cabin depth
    h_eave = 3.2
    h_peak = 5.2
    hw = w / 2
    hd = d / 2

    # 1. Stone Foundation
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    found = bpy.context.active_object
    found.name = "Foundation"
    found.scale = (w + 0.4, d + 0.4, 0.4)
    found.location = (0, 0, 0.2)
    found.data.materials.append(mat_stone)

    # 2. Main Cabin Walls (Log Style with stacked horizontal log beams)
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    cabin_core = bpy.context.active_object
    cabin_core.name = "Cabin_Walls_Core"
    cabin_core.scale = (w, d, h_eave - 0.4)
    cabin_core.location = (0, 0, 0.4 + (h_eave - 0.4)/2)
    cabin_core.data.materials.append(mat_log_dark)

    # Stacked log strips along the front and sides for 3D depth
    num_logs = 14
    log_height = (h_eave - 0.4) / num_logs
    for i in range(num_logs):
        lz = 0.4 + (i + 0.5) * log_height
        mat = mat_log_med if i % 2 == 0 else mat_log_dark

        # Protruding corner log joints (Lincoln log ends)
        # Left-Front corner log end
        bpy.ops.mesh.primitive_cylinder_add(radius=log_height * 0.55, depth=0.45)
        c_lf = bpy.context.active_object
        c_lf.name = f"Log_Joint_LF_{i}"
        c_lf.rotation_euler = (0, math.radians(90), 0) if i % 2 == 0 else (math.radians(90), 0, 0)
        c_lf.location = (-hw - 0.1, -hd - 0.1, lz)
        c_lf.data.materials.append(mat)

        # Right-Front corner log end
        bpy.ops.mesh.primitive_cylinder_add(radius=log_height * 0.55, depth=0.45)
        c_rf = bpy.context.active_object
        c_rf.name = f"Log_Joint_RF_{i}"
        c_rf.rotation_euler = (0, math.radians(90), 0) if i % 2 == 0 else (math.radians(90), 0, 0)
        c_rf.location = (hw + 0.1, -hd - 0.1, lz)
        c_rf.data.materials.append(mat)

    # Gable Apex Triangular Walls
    # Front and Back gable wall meshes
    for name, gy in [("Front", -hd), ("Back", hd)]:
        g_mesh = bpy.data.meshes.new(f"GableWall_{name}")
        g_obj = bpy.data.objects.new(f"GableWall_{name}", g_mesh)
        bpy.context.collection.objects.link(g_obj)
        g_verts = [(-hw, gy, h_eave), (hw, gy, h_eave), (0.0, gy, h_peak)]
        g_faces = [(0, 1, 2)]
        g_mesh.from_pydata(g_verts, [], g_faces)
        g_mesh.update()
        g_obj.data.materials.append(mat_log_dark)

    # 3. Main Gable Roof
    oh_x = 0.6
    oh_y = 0.6
    roof_thick = 0.16
    slope_dx = hw + oh_x
    slope_dz = h_peak - h_eave
    roof_len = math.sqrt(slope_dx**2 + slope_dz**2)
    angle = math.atan2(slope_dz, slope_dx)

    # Left main slope
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    r_left = bpy.context.active_object
    r_left.name = "Roof_Main_Left"
    r_left.scale = (roof_len + 0.1, (d + oh_y*2), roof_thick)
    r_left.rotation_euler = (0, angle, 0)
    r_left.location = (-slope_dx / 2, 0, (h_peak + h_eave) / 2 + 0.08)
    r_left.data.materials.append(mat_shingles)

    # Right main slope
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    r_right = bpy.context.active_object
    r_right.name = "Roof_Main_Right"
    r_right.scale = (roof_len + 0.1, (d + oh_y*2), roof_thick)
    r_right.rotation_euler = (0, -angle, 0)
    r_right.location = (slope_dx / 2, 0, (h_peak + h_eave) / 2 + 0.08)
    r_right.data.materials.append(mat_shingles)

    # Roof Ridge Cap
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    r_ridge = bpy.context.active_object
    r_ridge.name = "Roof_Ridge"
    r_ridge.scale = (0.35, (d + oh_y*2 + 0.1), 0.18)
    r_ridge.location = (0, 0, h_peak + 0.12)
    r_ridge.data.materials.append(mat_wood_trim)

    # Front Gable Decorative Truss (A-frame timber)
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    t_left = bpy.context.active_object
    t_left.scale = (roof_len, 0.12, 0.14)
    t_left.rotation_euler = (0, angle, 0)
    t_left.location = (-slope_dx / 2, -hd - oh_y + 0.1, (h_peak + h_eave) / 2 + 0.08)
    t_left.data.materials.append(mat_wood_trim)

    bpy.ops.mesh.primitive_cube_add(size=1.0)
    t_right = bpy.context.active_object
    t_right.scale = (roof_len, 0.12, 0.14)
    t_right.rotation_euler = (0, -angle, 0)
    t_right.location = (slope_dx / 2, -hd - oh_y + 0.1, (h_peak + h_eave) / 2 + 0.08)
    t_right.data.materials.append(mat_wood_trim)

    # Truss center vertical strut & tie beam
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    t_strut = bpy.context.active_object
    t_strut.scale = (0.14, 0.12, 1.4)
    t_strut.location = (0, -hd - oh_y + 0.1, h_eave + 0.8)
    t_strut.data.materials.append(mat_wood_trim)

    bpy.ops.mesh.primitive_cube_add(size=1.0)
    t_tie = bpy.context.active_object
    t_tie.scale = (2.4, 0.12, 0.14)
    t_tie.location = (0, -hd - oh_y + 0.1, h_eave + 0.5)
    t_tie.data.materials.append(mat_wood_trim)

    # 4. Front Porch (Veranda)
    porch_w = 4.2
    porch_d = 1.8
    porch_h = 2.4
    porch_y = -hd - porch_d / 2

    # Porch Deck Floor
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    deck = bpy.context.active_object
    deck.name = "Porch_Deck"
    deck.scale = (porch_w, porch_d, 0.2)
    deck.location = (0, porch_y, 0.5)
    deck.data.materials.append(mat_wood_deck)

    # Porch Foundation base
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    deck_found = bpy.context.active_object
    deck_found.name = "Porch_Foundation"
    deck_found.scale = (porch_w - 0.1, porch_d - 0.1, 0.4)
    deck_found.location = (0, porch_y, 0.2)
    deck_found.data.materials.append(mat_stone)

    # Porch Roof (Lean-to / pitched roof over porch)
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    p_roof = bpy.context.active_object
    p_roof.name = "Porch_Roof"
    p_roof.scale = (porch_w + 0.4, porch_d + 0.4, 0.12)
    p_roof.rotation_euler = (math.radians(-14), 0, 0)
    p_roof.location = (0, porch_y - 0.05, porch_h + 0.45)
    p_roof.data.materials.append(mat_shingles)

    # Porch Columns / Pillars (4 front columns)
    col_x_list = [-porch_w/2 + 0.15, -0.7, 0.7, porch_w/2 - 0.15]
    for i, cx in enumerate(col_x_list):
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        col = bpy.context.active_object
        col.name = f"Porch_Column_{i+1}"
        col.scale = (0.18, 0.18, porch_h - 0.5)
        col.location = (cx, -hd - porch_d + 0.15, 0.5 + (porch_h - 0.5)/2)
        col.data.materials.append(mat_wood_trim)

    # Porch Railings (Left and Right sides of center stairs)
    # Left Railing
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    rail_top_l = bpy.context.active_object
    rail_top_l.scale = ((porch_w/2 - 0.75), 0.08, 0.08)
    rail_top_l.location = (-(porch_w/4 + 0.35), -hd - porch_d + 0.15, 1.25)
    rail_top_l.data.materials.append(mat_wood_trim)

    # Left Balusters
    for bx in [-1.8, -1.5, -1.2, -0.9]:
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        bal = bpy.context.active_object
        bal.scale = (0.05, 0.05, 0.65)
        bal.location = (bx, -hd - porch_d + 0.15, 0.9)
        bal.data.materials.append(mat_wood_trim)

    # Right Railing
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    rail_top_r = bpy.context.active_object
    rail_top_r.scale = ((porch_w/2 - 0.75), 0.08, 0.08)
    rail_top_r.location = ((porch_w/4 + 0.35), -hd - porch_d + 0.15, 1.25)
    rail_top_r.data.materials.append(mat_wood_trim)

    # Right Balusters
    for bx in [0.9, 1.2, 1.5, 1.8]:
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        bal = bpy.context.active_object
        bal.scale = (0.05, 0.05, 0.65)
        bal.location = (bx, -hd - porch_d + 0.15, 0.9)
        bal.data.materials.append(mat_wood_trim)

    # Porch Steps (4 wooden steps)
    step_depth = 0.28
    step_height = 0.12
    step_width = 1.3
    for s in range(4):
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        step = bpy.context.active_object
        step.name = f"Porch_Step_{s+1}"
        step.scale = (step_width, step_depth, step_height)
        step.location = (0, -hd - porch_d - 0.1 - s * step_depth, 0.45 - s * step_height)
        step.data.materials.append(mat_wood_deck)

    # 5. Windows
    # Front Lower Left & Right Windows
    for side, wx in [("Left", -1.9), ("Right", 1.9)]:
        wz = 1.6
        wy = -hd

        # Outer Frame
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        f = bpy.context.active_object
        f.name = f"Frame_{side}"
        f.scale = (1.1, 0.12, 1.2)
        f.location = (wx, wy - 0.05, wz)
        f.data.materials.append(mat_wood_trim)

        # Glass with warm glow
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        g = bpy.context.active_object
        g.name = f"Glass_{side}"
        g.scale = (0.95, 0.04, 1.05)
        g.location = (wx, wy - 0.06, wz)
        g.data.materials.append(mat_window_glow)

        # Cross Mullions
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        mv = bpy.context.active_object
        mv.scale = (0.06, 0.06, 1.05)
        mv.location = (wx, wy - 0.07, wz)
        mv.data.materials.append(mat_wood_trim)

        bpy.ops.mesh.primitive_cube_add(size=1.0)
        mh = bpy.context.active_object
        mh.scale = (0.95, 0.06, 0.06)
        mh.location = (wx, wy - 0.07, wz)
        mh.data.materials.append(mat_wood_trim)

    # Attic Gable Window (Top Center)
    wz_attic = 3.9
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    af = bpy.context.active_object
    af.name = "Attic_Window_Frame"
    af.scale = (1.0, 0.12, 1.1)
    af.location = (0, -hd - 0.05, wz_attic)
    af.data.materials.append(mat_wood_trim)

    bpy.ops.mesh.primitive_cube_add(size=1.0)
    ag = bpy.context.active_object
    ag.name = "Attic_Window_Glass"
    ag.scale = (0.86, 0.04, 0.96)
    ag.location = (0, -hd - 0.06, wz_attic)
    ag.data.materials.append(mat_window_glow)

    # 6. Front Door
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    dr_f = bpy.context.active_object
    dr_f.name = "Door_Frame"
    dr_f.scale = (1.1, 0.12, 2.1)
    dr_f.location = (0, -hd - 0.05, 1.55)
    dr_f.data.materials.append(mat_wood_trim)

    bpy.ops.mesh.primitive_cube_add(size=1.0)
    dr = bpy.context.active_object
    dr.name = "Door"
    dr.scale = (0.95, 0.08, 1.95)
    dr.location = (0, -hd - 0.07, 1.52)
    dr.data.materials.append(mat_log_dark)

    # Upper glass pane on door
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    dg = bpy.context.active_object
    dg.name = "Door_Glass"
    dg.scale = (0.7, 0.02, 0.6)
    dg.location = (0, -hd - 0.11, 2.05)
    dg.data.materials.append(mat_window_glow)

    # 7. Stone Chimney
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    chim = bpy.context.active_object
    chim.name = "Chimney"
    chim.scale = (0.85, 0.85, 2.2)
    chim.location = (1.9, 0.8, h_peak + 0.3)
    chim.data.materials.append(mat_chimney)

    # Chimney Cap
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    ccap = bpy.context.active_object
    ccap.name = "Chimney_Cap"
    ccap.scale = (1.05, 1.05, 0.15)
    ccap.location = (1.9, 0.8, h_peak + 1.45)
    ccap.data.materials.append(mat_stone)

    # 8. Porch Lanterns (Mounted beside windows)
    for lx in [-1.15, 1.15]:
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        l_arm = bpy.context.active_object
        l_arm.scale = (0.04, 0.18, 0.04)
        l_arm.location = (lx, -hd - 0.14, 1.8)
        l_arm.data.materials.append(mat_lantern_metal)

        bpy.ops.mesh.primitive_cube_add(size=1.0)
        l_body = bpy.context.active_object
        l_body.scale = (0.14, 0.14, 0.22)
        l_body.location = (lx, -hd - 0.25, 1.75)
        l_body.data.materials.append(mat_lantern_glow)

    # Setup Camera & Light for preview
    bpy.ops.object.camera_add(location=(5.5, -11.5, 4.5), rotation=(math.radians(75), 0, math.radians(26)))
    cam = bpy.context.active_object
    cam.name = "RenderCamera"
    bpy.context.scene.camera = cam

    # Sun Light (Warm golden afternoon light)
    bpy.ops.object.light_add(type='SUN', location=(6, -7, 9))
    sun = bpy.context.active_object
    sun.data.energy = 4.0
    sun.data.color = (1.0, 0.96, 0.9)
    sun.rotation_euler = (math.radians(48), math.radians(22), math.radians(-32))

    # Fill Light
    bpy.ops.object.light_add(type='SUN', location=(-6, -5, 6))
    fill = bpy.context.active_object
    fill.data.energy = 1.5
    fill.data.color = (0.8, 0.88, 1.0)
    fill.rotation_euler = (math.radians(52), math.radians(-30), math.radians(40))

    bpy.context.scene.render.engine = 'BLENDER_EEVEE_NEXT' if hasattr(bpy.types, 'RenderSettings') and 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
    bpy.context.scene.render.resolution_x = 960
    bpy.context.scene.render.resolution_y = 640
    bpy.context.scene.render.film_transparent = True

    # Save .blend
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("blender_files/rustic_cabin.blend"))

    # Render Preview
    bpy.context.scene.render.filepath = os.path.abspath("previews/rustic_cabin.png")
    bpy.ops.render.render(write_still=True)

    # Export to .glb for Godot
    bpy.ops.object.select_all(action='SELECT')
    for obj in bpy.context.selected_objects:
        if obj.type in ['CAMERA', 'LIGHT']:
            obj.select_set(False)

    bpy.ops.export_scene.gltf(
        filepath=os.path.abspath("models/rustic_cabin.glb"),
        export_format='GLB',
        use_selection=True,
        export_apply=True
    )
    print("RUSTIC_CABIN_SUCCESS")

if __name__ == "__main__":
    build_rustic_cabin()
