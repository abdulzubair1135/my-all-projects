---
name: godot-game-pipeline
description: Standards and automated export rules for Godot 4.x game-ready assets, collision shapes, glTF/GLB optimization, LOD naming, and node hierarchy.
---

# Godot Game Asset Pipeline Skill

This skill guarantees that all 3D assets exported from Blender import flawlessly into Godot 4:

## 1. Automated Godot Collision Mesh Naming
Godot 4 automatically parses object names in `.glb` files and creates physics colliders on import:
- Append `-col` to an object name: Godot creates a static physics body with a static trimesh collision shape (e.g. `House_Walls-col`).
- Append `-convcol` to an object name: Godot creates a convex hull collision shape (much faster, ideal for props, rocks, tree trunks).
- Append `-colonly`: Godot creates an invisible collision shape without rendering the visual mesh (ideal for custom simplified hitboxes).

## 2. Scale & Coordinate System Conformance
- Godot uses the Y-Up, -Z forward coordinate system (right-handed).
- Blender uses Z-Up, -Y forward.
- The standard Blender glTF 2.0 exporter automatically handles this conversion when `export_apply=True` and `export_yup=True`.
- Units must always be metric (1 Blender unit = 1 Godot meter).

## 3. Performance & Material Consolidation
- Combine materials where appropriate to reduce draw calls in Godot.
- Clean up unused vertex color channels, materials, and orphaned data blocks before export.
- Use Draco or MeshOptimizer compression for large scene files.
- Group multi-part objects under a single root node for effortless drag-and-drop instantiation in Godot 3D scenes.
