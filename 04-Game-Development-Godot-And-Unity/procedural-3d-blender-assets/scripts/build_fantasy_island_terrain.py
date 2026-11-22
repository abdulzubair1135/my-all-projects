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

def create_pbr_mat(name, color, roughness=0.8, metallic=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    if bsdf:
        bsdf.inputs['Base Color'].default_value = color
        bsdf.inputs['Roughness'].default_value = roughness
        bsdf.inputs['Metallic'].default_value = metallic
    return mat

def build_island():
    clear_scene()

    # Materials
    mat_terrain = create_pbr_mat("Mat_IslandBiomeTerrain", (0.32, 0.52, 0.22, 1.0), roughness=0.85)
    mat_ocean = create_pbr_mat("Mat_OceanWater", (0.08, 0.35, 0.58, 1.0), roughness=0.1, metallic=0.2)

    # 1. High-Detail Subdivided Terrain Mesh
    # Island size: 60m x 60m in Blender units
    size = 60.0
    res = 120 # 120 x 120 grid = 14,400 vertices
    step = size / (res - 1)
    half_size = size / 2.0

    verts = []
    faces = []

    # Generate vertices and heightfield
    for j in range(res):
        y = -half_size + j * step
        # Normalized coordinates (-1.0 to 1.0)
        ny = y / half_size
        for i in range(res):
            x = -half_size + i * step
            nx = x / half_size

            # Distance from island center
            dist = math.sqrt(nx**2 + ny**2)

            # Island organic coastline mask
            coast_noise = (
                math.sin(nx * 5.0 + ny * 3.0) * 0.12 +
                math.cos(nx * 8.0 - ny * 6.0) * 0.08 +
                math.sin(nx * 14.0 + ny * 10.0) * 0.04
            )
            # Island shape threshold (~0.75 radius with bays/peninsulas)
            island_radius = 0.72 + coast_noise

            if dist > island_radius:
                # Underwater seabed
                z = -1.2 + (dist - island_radius) * -0.5
            else:
                # Above sea level base slope (rises toward interior)
                land_factor = 1.0 - (dist / island_radius)
                base_elevation = land_factor * 1.5

                # Northern High Alpine Mountain Range (ny > 0.15)
                north_mountains = 0.0
                if ny > 0.1 and abs(nx) < 0.55:
                    m_ridge = math.exp(-((nx * 2.2)**2 + ((ny - 0.5) * 2.8)**2))
                    m_detail = (math.sin(nx * 25.0) * math.cos(ny * 25.0)) * 0.35
                    north_mountains = (m_ridge * 5.8) + (m_detail * m_ridge)

                # Central and Southern Highland Ridges
                central_ridges = 0.0
                cr_dist = math.sqrt((nx + 0.15)**2 + (ny + 0.1)**2)
                if cr_dist < 0.5:
                    c_ridge = math.exp(-(cr_dist * 3.2)**2)
                    c_detail = math.sin(nx * 18.0) * math.cos(ny * 18.0) * 0.25
                    central_ridges = (c_ridge * 3.6) + (c_detail * c_ridge)

                # Carve Inland Lake (near west-central: nx ~ -0.22, ny ~ -0.05)
                lake_dist = math.sqrt((nx + 0.22)**2 + (ny + 0.05)**2)
                lake_depression = 0.0
                if lake_dist < 0.18:
                    lake_factor = 1.0 - (lake_dist / 0.18)
                    lake_depression = lake_factor * 2.2

                # River Basins (carving valleys down to sea)
                river1 = abs(nx - (ny * 0.4)) # river canyon 1
                r_carve = 0.0
                if river1 < 0.06 and land_factor > 0.1:
                    r_carve = (1.0 - (river1 / 0.06)) * 0.8

                z = base_elevation + north_mountains + central_ridges - lake_depression - r_carve
                if z < 0.05:
                    z = 0.05 # Beach level

            verts.append((x, y, z))

    # Build Quad Faces
    for j in range(res - 1):
        for i in range(res - 1):
            v0 = j * res + i
            v1 = v0 + 1
            v2 = (j + 1) * res + (i + 1)
            v3 = (j + 1) * res + i
            faces.append((v0, v1, v2, v3))

    mesh = bpy.data.meshes.new("Island_Terrain_Mesh")
    obj_terrain = bpy.data.objects.new("Island_Terrain-col", mesh)
    bpy.context.collection.objects.link(obj_terrain)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj_terrain.data.materials.append(mat_terrain)

    # Smooth shading
    for poly in mesh.polygons:
        poly.use_smooth = True

    # 2. Ocean Water Plane (Z = 0.1)
    bpy.ops.mesh.primitive_plane_add(size=size * 1.3, location=(0, 0, 0.1))
    ocean = bpy.context.active_object
    ocean.name = "Ocean_Water"
    ocean.data.materials.append(mat_ocean)

    # 3. Setup Overhead Isometric Camera for Map View
    bpy.ops.object.camera_add(location=(0.0, -42.0, 48.0), rotation=(math.radians(50), 0, 0))
    cam = bpy.context.active_object
    cam.name = "Map_Overview_Camera"
    bpy.context.scene.camera = cam

    # Sun Light (Cinematic fantasy golden sun)
    bpy.ops.object.light_add(type='SUN', location=(30, -35, 50))
    sun = bpy.context.active_object
    sun.data.energy = 4.8
    sun.data.color = (1.0, 0.96, 0.88)
    sun.rotation_euler = (math.radians(48), math.radians(25), math.radians(-35))

    bpy.ops.object.light_add(type='SUN', location=(-25, -20, 30))
    fill = bpy.context.active_object
    fill.data.energy = 2.0
    fill.data.color = (0.75, 0.85, 1.0)
    fill.rotation_euler = (math.radians(55), math.radians(-30), math.radians(45))

    bpy.context.scene.render.engine = 'BLENDER_EEVEE_NEXT' if hasattr(bpy.types, 'RenderSettings') and 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
    bpy.context.scene.render.resolution_x = 1280
    bpy.context.scene.render.resolution_y = 800

    # Save .blend
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("blender_files/fantasy_island_terrain.blend"))

    # Render Preview
    bpy.context.scene.render.filepath = os.path.abspath("previews/fantasy_island_terrain.png")
    bpy.ops.render.render(write_still=True)

    # Export to .glb for Godot
    bpy.ops.object.select_all(action='SELECT')
    for obj in bpy.context.selected_objects:
        if obj.type in ['CAMERA', 'LIGHT']:
            obj.select_set(False)

    bpy.ops.export_scene.gltf(
        filepath=os.path.abspath("models/fantasy_island_terrain.glb"),
        export_format='GLB',
        use_selection=True,
        export_apply=True
    )
    print("FANTASY_ISLAND_TERRAIN_SUCCESS")

if __name__ == "__main__":
    build_island()
