---
name: terrain-worldbuilder
description: Principles for turning 2D fantasy and topological maps into 3D heightfield terrains, carving mountain ranges, river valleys, lakes, coastlines, and multi-biome shader splats.
---

# Game Terrain & Worldbuilder Skill

This skill guides the construction of 3D game terrains from topological fantasy maps:

## 1. Heightmap & Elevation Modeling
- **Continental Coastline**: Submerged continental shelf leading to beach shores (elevation 0.0m).
- **River Drainage Basins**: Water always flows downhill from mountain peaks to lakes and oceans, creating natural valleys, gorges, and canyon troughs.
- **Mountain Ridge Sculpting**: Multi-frequency displacement combining sharp continental crests with rough secondary erosion ridges.
- **Snowlines**: Peaks above the snowline altitude transition from rocky granite to snowy glaciers.

## 2. Multi-Biome Splat Texturing & Vertex Colors
- Store biome masks in vertex colors or multi-UV splat maps:
  - **Red Channel**: Sandy Beach & Dirt Paths
  - **Green Channel**: Lowland Lush Grass & Forest Undergrowth
  - **Blue Channel**: Highland Mountain Rock / Cliff Stone
  - **Alpha Channel**: Snow & Ice Cap
- Enables Godot shaders to blend textures seamlessly based on altitude and surface slope!
