---
name: blender-master-artist
description: Master rules, architectural procedures, and precision Python bpy workflows for creating photorealistic, high-detail 3D meshes, procedural PBR materials, and AAA-grade asset geometry in Blender.
---

# Blender Master 3D Artist Skill

This skill enforces strict AAA quality standards when generating 3D models via Blender Python (`bpy`):

## 1. Geometry & Mesh Quality
- **Never rely on raw unrefined primitives**: Always bevel sharp edges, add edge loops, apply subtle displacement or bevel modifiers to prevent artificial computer-sharp edges.
- **Micro-details & Warping**: Real structures are never mathematically straight. Add subtle irregularity (0.5% - 2% jitter) to wooden logs, stone blocks, and natural objects.
- **Topology & Quad Flow**: Keep clean polygon distribution without non-manifold geometry, duplicate vertices (`bpy.ops.mesh.remove_doubles()`), or flipped normals (`bpy.ops.mesh.normals_make_consistent()`).
- **Transform Standardization**: Always apply scale and rotation before exporting (`bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)`).
- **Pivot Points**: Pivot point (`(0, 0, 0)`) MUST always be grounded at the true bottom base of the object so it snaps perfectly to terrain in Godot.

## 2. Advanced PBR Shading & Texturing
- Use rich Principled BSDF node setups with:
  - Base Color variation (mix noise textures or vertex colors with base color).
  - Procedural Roughness maps (avoid flat scalar roughness; use Musgrave/Noise textures so reflections have realistic fingerprints/wear/weathering).
  - Bump/Normal mapping (procedural Voronoi/Noise fed into Bump node for wood grain, bark fissures, stone cracks, and stucco grain).
  - Specular & Subsurface tint for organic foliage and cloth.

## 3. High-Detail Architectural Features
- **Log Cabins**: Individual modeled rounded log tiers with Lincoln-joint notched ends, chinking/mortar between logs, authentic overlapping shakes/shingles on roof, detailed window mullions, frames, and stone masonry chimneys.
- **Houses**: Plaster bump, wooden trim, recessed panel doors with metal latch hardware, windowsill drip edges, and glass panes with subtle reflections.
