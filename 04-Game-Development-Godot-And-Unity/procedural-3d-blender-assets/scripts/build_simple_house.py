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

def create_material(name, base_color, roughness=0.8, metallic=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    if bsdf:
        bsdf.inputs['Base Color'].default_value = base_color
        bsdf.inputs['Roughness'].default_value = roughness
        bsdf.inputs['Metallic'].default_value = metallic
    return mat

def build_simple_house():
    clear_scene()

    # Materials
    mat_wall = create_material("Mat_WallStucco", (0.83, 0.74, 0.58, 1.0), roughness=0.9)
    mat_roof = create_material("Mat_RoofShingles", (0.32, 0.28, 0.26, 1.0), roughness=0.7)
    mat_roof_trim = create_material("Mat_RoofTrim", (0.45, 0.38, 0.33, 1.0), roughness=0.6)
    mat_wood = create_material("Mat_DarkWood", (0.30, 0.17, 0.09, 1.0), roughness=0.6)
    mat_panel = create_material("Mat_WoodPanel", (0.24, 0.13, 0.07, 1.0), roughness=0.5)
    mat_window_frame = create_material("Mat_WindowFrame", (0.88, 0.88, 0.87, 1.0), roughness=0.4)
    mat_glass = create_material("Mat_Glass", (0.12, 0.18, 0.25, 1.0), roughness=0.05, metallic=0.2)
    mat_stone = create_material("Mat_StoneSlab", (0.50, 0.48, 0.46, 1.0), roughness=0.9)
    mat_handle = create_material("Mat_BrassHandle", (0.15, 0.15, 0.15, 1.0), roughness=0.3, metallic=0.8)

    # 1. Main House Body (Walls)
    # Width (X): 7.0, Depth (Y): 6.0, Height to eave (Z): 3.0, Ridge Height: 4.6
    mesh = bpy.data.meshes.new("HouseBody")
    obj_body = bpy.data.objects.new("House_Body", mesh)
    bpy.context.collection.objects.link(obj_body)

    # Vertices for gable house: 4 bottom vertices, 4 eave vertices, 2 gable apex vertices
    hw = 3.5  # half width
    hd = 3.0  # half depth
    z0 = 0.0
    z_eave = 3.0
    z_peak = 4.6

    verts = [
        # Bottom 0..3 (Front-Left, Front-Right, Back-Right, Back-Left)
        (-hw, -hd, z0), (hw, -hd, z0), (hw, hd, z0), (-hw, hd, z0),
        # Eave 4..7
        (-hw, -hd, z_eave), (hw, -hd, z_eave), (hw, hd, z_eave), (-hw, hd, z_eave),
        # Gable peaks 8, 9 (Center-Front, Center-Back)
        (0.0, -hd, z_peak), (0.0, hd, z_peak)
    ]

    faces = [
        (0, 1, 2, 3), # Bottom
        (0, 1, 5, 4), # Front lower
        (4, 5, 8),    # Front gable triangle
        (1, 2, 6, 5), # Right wall
        (2, 3, 7, 6), # Back lower
        (7, 6, 9),    # Back gable triangle
        (3, 0, 4, 7), # Left wall
    ]

    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj_body.data.materials.append(mat_wall)

    # 2. Roof Slopes & Overhang
    # Overhang: 0.3m on sides, 0.3m on front/back
    oh_side = 0.35
    oh_front = 0.35
    roof_thickness = 0.12

    # Left Roof Slope
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    roof_left = bpy.context.active_object
    roof_left.name = "Roof_Left"
    
    # Calculate slope angle: peak (0, z_peak), eave (hw+oh, z_eave)
    slope_dx = hw + oh_side
    slope_dz = z_peak - z_eave
    roof_len = math.sqrt(slope_dx**2 + slope_dz**2)
    angle = math.atan2(slope_dz, slope_dx)

    roof_left.scale = (roof_len + 0.1, (hd + oh_front) * 2, roof_thickness)
    roof_left.rotation_euler = (0, angle, 0)
    roof_left.location = (-slope_dx / 2, 0, (z_peak + z_eave) / 2 + 0.05)
    roof_left.data.materials.append(mat_roof)

    # Right Roof Slope
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    roof_right = bpy.context.active_object
    roof_right.name = "Roof_Right"
    roof_right.scale = (roof_len + 0.1, (hd + oh_front) * 2, roof_thickness)
    roof_right.rotation_euler = (0, -angle, 0)
    roof_right.location = (slope_dx / 2, 0, (z_peak + z_eave) / 2 + 0.05)
    roof_right.data.materials.append(mat_roof)

    # Roof Ridge Cap
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    roof_ridge = bpy.context.active_object
    roof_ridge.name = "Roof_Ridge"
    roof_ridge.scale = (0.28, (hd + oh_front + 0.05) * 2, 0.14)
    roof_ridge.location = (0, 0, z_peak + 0.1)
    roof_ridge.data.materials.append(mat_roof_trim)

    # Roof Fascia Trim (Front Gable Trim)
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    trim_left = bpy.context.active_object
    trim_left.name = "Roof_Trim_Front_L"
    trim_left.scale = (roof_len + 0.12, 0.12, roof_thickness + 0.04)
    trim_left.rotation_euler = (0, angle, 0)
    trim_left.location = (-slope_dx / 2, -hd - oh_front + 0.05, (z_peak + z_eave) / 2 + 0.05)
    trim_left.data.materials.append(mat_roof_trim)

    bpy.ops.mesh.primitive_cube_add(size=1.0)
    trim_right = bpy.context.active_object
    trim_right.name = "Roof_Trim_Front_R"
    trim_right.scale = (roof_len + 0.12, 0.12, roof_thickness + 0.04)
    trim_right.rotation_euler = (0, -angle, 0)
    trim_right.location = (slope_dx / 2, -hd - oh_front + 0.05, (z_peak + z_eave) / 2 + 0.05)
    trim_right.data.materials.append(mat_roof_trim)

    # 3. Front Door & Threshold
    # Door Step
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    door_step = bpy.context.active_object
    door_step.name = "Door_Step"
    door_step.scale = (1.3, 0.45, 0.12)
    door_step.location = (0, -hd - 0.1, 0.06)
    door_step.data.materials.append(mat_stone)

    # Door Frame
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    door_frame = bpy.context.active_object
    door_frame.name = "Door_Frame"
    door_frame.scale = (1.2, 0.15, 2.2)
    door_frame.location = (0, -hd - 0.02, 1.15)
    door_frame.data.materials.append(mat_wood)

    # Door Leaf (Main door wood)
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    door_leaf = bpy.context.active_object
    door_leaf.name = "Door_Leaf"
    door_leaf.scale = (1.02, 0.08, 2.05)
    door_leaf.location = (0, -hd - 0.04, 1.12)
    door_leaf.data.materials.append(mat_wood)

    # Door 4 Inset Panels
    panel_positions = [
        (-0.25, 1.6), (0.25, 1.6), # Upper panels
        (-0.25, 0.65), (0.25, 0.65) # Lower panels
    ]
    for i, (px, pz) in enumerate(panel_positions):
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        panel = bpy.context.active_object
        panel.name = f"Door_Panel_{i+1}"
        panel.scale = (0.36, 0.02, 0.72)
        panel.location = (px, -hd - 0.085, pz)
        panel.data.materials.append(mat_panel)

    # Door Handle
    bpy.ops.mesh.primitive_cylinder_add(radius=0.015, depth=0.15)
    handle = bpy.context.active_object
    handle.name = "Door_Handle"
    handle.rotation_euler = (math.radians(90), 0, 0)
    handle.location = (0.40, -hd - 0.12, 1.05)
    handle.data.materials.append(mat_handle)

    # 4. Windows (Left and Right)
    for side, wx in [("Left", -2.1), ("Right", 2.1)]:
        wz = 1.65
        wy = -hd

        # Window sill
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        sill = bpy.context.active_object
        sill.name = f"Window_Sill_{side}"
        sill.scale = (1.1, 0.2, 0.08)
        sill.location = (wx, wy - 0.04, wz - 0.58)
        sill.data.materials.append(mat_stone)

        # Window Outer Frame
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        w_frame = bpy.context.active_object
        w_frame.name = f"Window_Frame_{side}"
        w_frame.scale = (1.0, 0.12, 1.1)
        w_frame.location = (wx, wy - 0.01, wz)
        w_frame.data.materials.append(mat_window_frame)

        # Window Glass
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        glass = bpy.context.active_object
        glass.name = f"Window_Glass_{side}"
        glass.scale = (0.86, 0.04, 0.94)
        glass.location = (wx, wy - 0.02, wz)
        glass.data.materials.append(mat_glass)

        # Window Mullions (Vertical and Horizontal bars)
        # Vertical Bar
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        v_bar = bpy.context.active_object
        v_bar.name = f"Window_Mullion_V_{side}"
        v_bar.scale = (0.05, 0.06, 0.94)
        v_bar.location = (wx, wy - 0.04, wz)
        v_bar.data.materials.append(mat_window_frame)

        # Horizontal Bar
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        h_bar = bpy.context.active_object
        h_bar.name = f"Window_Mullion_H_{side}"
        h_bar.scale = (0.86, 0.06, 0.05)
        h_bar.location = (wx, wy - 0.04, wz)
        h_bar.data.materials.append(mat_window_frame)

    # Setup Camera & Light for thumbnail preview rendering
    bpy.ops.object.camera_add(location=(0, -11.0, 3.2), rotation=(math.radians(82), 0, 0))
    cam = bpy.context.active_object
    cam.name = "RenderCamera"
    bpy.context.scene.camera = cam

    # Sun Light
    bpy.ops.object.light_add(type='SUN', location=(5, -6, 8))
    sun = bpy.context.active_object
    sun.data.energy = 3.5
    sun.rotation_euler = (math.radians(45), math.radians(20), math.radians(-30))

    # Fill Light
    bpy.ops.object.light_add(type='SUN', location=(-5, -5, 5))
    fill = bpy.context.active_object
    fill.data.energy = 1.2
    fill.rotation_euler = (math.radians(50), math.radians(-30), math.radians(40))

    # Render settings
    bpy.context.scene.render.engine = 'BLENDER_EEVEE_NEXT' if hasattr(bpy.types, 'RenderSettings') and 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
    bpy.context.scene.render.resolution_x = 960
    bpy.context.scene.render.resolution_y = 640
    bpy.context.scene.render.film_transparent = True

    os.makedirs("models", exist_ok=True)
    os.makedirs("blender_files", exist_ok=True)
    os.makedirs("previews", exist_ok=True)

    # Save .blend file
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("blender_files/simple_house.blend"))

    # Render preview image
    bpy.context.scene.render.filepath = os.path.abspath("previews/simple_house.png")
    bpy.ops.render.render(write_still=True)

    # Export to .glb for Godot
    bpy.ops.object.select_all(action='SELECT')
    # Deselect lights and cameras for clean game export
    for obj in bpy.context.selected_objects:
        if obj.type in ['CAMERA', 'LIGHT']:
            obj.select_set(False)

    bpy.ops.export_scene.gltf(
        filepath=os.path.abspath("models/simple_house.glb"),
        export_format='GLB',
        use_selection=True,
        export_apply=True
    )
    print("SIMPLE_HOUSE_SUCCESS")

if __name__ == "__main__":
    build_simple_house()
