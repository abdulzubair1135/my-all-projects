"""
Evergreen: After the Fall - Master Smooth 2D & Neomorphic Asset Pipeline
Generates high-resolution, anti-aliased, modern illustrated 2D graphics.
Uses 4x supersampling + Gaussian soft shadows + Lanczos downsampling.
Completely replaces retro pixel art with sleek, modern 2D game visuals.
"""

import os
from PIL import Image, ImageDraw, ImageFilter

def hex_to_rgba(hex_code, a=255):
    h = hex_code.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4)) + (a,)

# ------------------------------------------------------------------------------
# Modern Neo-Nature Palette
# ------------------------------------------------------------------------------
C_CLEAR        = (0, 0, 0, 0)
C_SHADOW_SOFT  = hex_to_rgba("#0a0f18", 110)

# Lush Smooth Greens
C_GRASS_BASE   = hex_to_rgba("#3f7a47")
C_GRASS_DEEP   = hex_to_rgba("#2b5932")
C_GRASS_HIGH   = hex_to_rgba("#56995f")
C_GRASS_TENDER = hex_to_rgba("#72ba7c")
C_FLOWER_YEL   = hex_to_rgba("#fed766")
C_FLOWER_WHT   = hex_to_rgba("#ffffff")
C_FLOWER_CORE  = hex_to_rgba("#ea580c")

# Earth, Soil & Pathway
C_SOIL_DRY_B   = hex_to_rgba("#593f2c")
C_SOIL_DRY_D   = hex_to_rgba("#3d281a")
C_SOIL_DRY_L   = hex_to_rgba("#7a5a40")

C_SOIL_WET_B   = hex_to_rgba("#2d1a0d")
C_SOIL_WET_D   = hex_to_rgba("#1a0e05")
C_SOIL_WET_L   = hex_to_rgba("#472c18")
C_SOIL_SHEEN   = hex_to_rgba("#93c5fd", 200)

C_ROAD_BASE    = hex_to_rgba("#85684e")
C_ROAD_DARK    = hex_to_rgba("#614833")
C_ROAD_LIGHT   = hex_to_rgba("#a68668")

# Cobblestone Pavers
C_COBBLE_BASE  = hex_to_rgba("#69727e")
C_COBBLE_DARK  = hex_to_rgba("#49505a")
C_COBBLE_LIGHT = hex_to_rgba("#8d97a5")
C_MORTAR       = hex_to_rgba("#383d44")

# Wood & Cedar Planks
C_WOOD_BASE    = hex_to_rgba("#735235")
C_WOOD_DARK    = hex_to_rgba("#4f3620")
C_WOOD_LIGHT   = hex_to_rgba("#966e4a")
C_WOOD_SHADOW  = hex_to_rgba("#352313")

# Lake & Water
C_WATER_DEEP   = hex_to_rgba("#1f476d")
C_WATER_BASE   = hex_to_rgba("#336999")
C_WATER_LIGHT  = hex_to_rgba("#4d88bc")
C_WATER_FOAM   = hex_to_rgba("#b9e1ff")

# Sand & Shoreline
C_SAND_BASE    = hex_to_rgba("#b59b79")
C_SAND_DARK    = hex_to_rgba("#947c5d")
C_SAND_LIGHT   = hex_to_rgba("#d1bc9e")

# Urban & Structural
C_CONCRETE_B   = hex_to_rgba("#575d66")
C_CONCRETE_D   = hex_to_rgba("#3e434a")
C_CONCRETE_L   = hex_to_rgba("#767e8a")

C_CLINIC_TILE  = hex_to_rgba("#d8e1ea")
C_CLINIC_GROUT = hex_to_rgba("#9eabb8")
C_CLINIC_SHINE = hex_to_rgba("#ffffff")

C_BALLAST_B    = hex_to_rgba("#363a40")
C_BALLAST_D    = hex_to_rgba("#202327")
C_BALLAST_L    = hex_to_rgba("#50565e")

# Characters: Archi
C_SKIN         = hex_to_rgba("#fedac0")
C_SKIN_SHADOW  = hex_to_rgba("#e2b192")
C_ARCHI_HAIR_D = hex_to_rgba("#522415")
C_ARCHI_HAIR_M = hex_to_rgba("#884125")
C_ARCHI_HAIR_L = hex_to_rgba("#b25833")
C_ARCHI_TUNIC  = hex_to_rgba("#274f33")
C_ARCHI_TUNIC_L= hex_to_rgba("#3d754d")
C_ARCHI_SHIRT  = hex_to_rgba("#f3f6f9")
C_LEATHER_BOOT = hex_to_rgba("#3b2416")

# Characters: Danish
C_DANISH_HAIR  = hex_to_rgba("#1c2026")
C_DANISH_HAIR_L= hex_to_rgba("#363e4a")
C_DANISH_VEST  = hex_to_rgba("#4a3b30")
C_DANISH_VEST_L= hex_to_rgba("#695444")
C_DANISH_PANTS = hex_to_rgba("#383e4d")
C_BRASS_GOLD   = hex_to_rgba("#f59e0b")
C_STEEL_GREY   = hex_to_rgba("#94a3b8")
C_BLADE_EDGE   = hex_to_rgba("#ffffff")
C_NEON_RED     = hex_to_rgba("#ef4444")

# Infected
C_ZOMBIE_FLESH = hex_to_rgba("#53664a")
C_ZOMBIE_DARK  = hex_to_rgba("#374431")
C_ZOMBIE_PALE  = hex_to_rgba("#768c6a")
C_ZOMBIE_EYE_Y = hex_to_rgba("#facc15")
C_ZOMBIE_EYE_R = hex_to_rgba("#f43f5e")

# ==============================================================================
# 1. SMOOTH MODERN 2D TILESET (farm_tiles.png: 256 x 128)
# Supersampled at 4x (1024 x 512) and downsampled with Lanczos
# ==============================================================================
def generate_smooth_tileset(path):
    scale = 4
    W, H = 256 * scale, 128 * scale
    tile_sz = 32 * scale
    img = Image.new("RGBA", (W, H), C_CLEAR)
    draw = ImageDraw.Draw(img)

    for r in range(4):
        for c in range(8):
            tx = c * tile_sz
            ty = r * tile_sz
            idx = r * 8 + c

            if idx == 0:
                # Tile 0: Smooth Emerald Meadow (gradient base with soft ambient light)
                for i in range(tile_sz):
                    t = float(i) / float(tile_sz)
                    col = tuple(int(C_GRASS_BASE[k] * (1.0 - t * 0.15) + C_GRASS_HIGH[k] * (t * 0.15)) for k in range(3)) + (255,)
                    draw.line([tx, ty + i, tx + tile_sz - 1, ty + i], fill=col)
                # Soft organic grass blades
                for ox in range(0, tile_sz, scale * 6):
                    for oy in range(0, tile_sz, scale * 6):
                        draw.line([tx + ox, ty + oy, tx + ox + scale * 2, ty + oy - scale * 3], fill=C_GRASS_TENDER, width=scale)

            elif idx == 1:
                # Tile 1: Smooth Meadow with Wildflower Sprigs
                for i in range(tile_sz):
                    t = float(i) / float(tile_sz)
                    col = tuple(int(C_GRASS_BASE[k] * (1.0 - t * 0.15) + C_GRASS_HIGH[k] * (t * 0.15)) for k in range(3)) + (255,)
                    draw.line([tx, ty + i, tx + tile_sz - 1, ty + i], fill=col)
                # Buttercups with soft petals
                f_pts = [(8, 10), (22, 20), (14, 25)]
                for fx, fy in f_pts:
                    px = tx + fx * scale
                    py = ty + fy * scale
                    draw.ellipse([px - 4 * scale, py - 4 * scale, px + 4 * scale, py + 4 * scale], fill=C_FLOWER_YEL)
                    draw.ellipse([px - 2 * scale, py - 2 * scale, px + 2 * scale, py + 2 * scale], fill=C_FLOWER_CORE)

            elif idx == 2:
                # Tile 2: Smooth Organic Tilled Soil (mounded earthen bed)
                draw.rounded_rectangle([tx + 2 * scale, ty + 2 * scale, tx + tile_sz - 3 * scale, ty + tile_sz - 3 * scale], radius=6 * scale, fill=C_SOIL_DRY_B, outline=C_SOIL_DRY_D, width=2 * scale)
                for y_mound in range(8 * scale, tile_sz - 8 * scale, 8 * scale):
                    draw.line([tx + 5 * scale, ty + y_mound, tx + tile_sz - 6 * scale, ty + y_mound], fill=C_SOIL_DRY_L, width=2 * scale)
                    draw.line([tx + 5 * scale, ty + y_mound + 2 * scale, tx + tile_sz - 6 * scale, ty + y_mound + 2 * scale], fill=C_SOIL_DRY_D, width=scale)

            elif idx == 3:
                # Tile 3: Smooth Watered Loam Soil (dark glistening earth)
                draw.rounded_rectangle([tx + 2 * scale, ty + 2 * scale, tx + tile_sz - 3 * scale, ty + tile_sz - 3 * scale], radius=6 * scale, fill=C_SOIL_WET_B, outline=C_SOIL_WET_D, width=2 * scale)
                draw.ellipse([tx + 8 * scale, ty + 8 * scale, tx + 14 * scale, ty + 12 * scale], fill=C_SOIL_SHEEN)
                draw.ellipse([tx + 20 * scale, ty + 18 * scale, tx + 26 * scale, ty + 22 * scale], fill=C_SOIL_SHEEN)

            elif idx == 4:
                # Tile 4: Smooth River Cobblestone Pavers
                draw.rectangle([tx, ty, tx + tile_sz - 1, ty + tile_sz - 1], fill=C_MORTAR)
                stones = [
                    (2, 2, 14, 14), (16, 2, 30, 12),
                    (2, 17, 15, 30), (17, 15, 30, 28),
                    (12, 12, 19, 20), (28, 8, 31, 18), (0, 12, 4, 21)
                ]
                for x1, y1, x2, y2 in stones:
                    draw.rounded_rectangle(
                        [tx + x1 * scale, ty + y1 * scale, tx + x2 * scale, ty + y2 * scale],
                        radius=4 * scale,
                        fill=C_COBBLE_BASE,
                        outline=C_COBBLE_DARK,
                        width=scale
                    )
                    draw.line([tx + (x1 + 1) * scale, ty + (y1 + 1) * scale, tx + (x2 - 1) * scale, ty + (y1 + 1) * scale], fill=C_COBBLE_LIGHT, width=scale)

            elif idx == 5:
                # Tile 5: Smooth Sandy Dirt Road
                for i in range(tile_sz):
                    t = float(i) / float(tile_sz)
                    col = tuple(int(C_ROAD_BASE[k] * (1.0 - t * 0.1) + C_ROAD_LIGHT[k] * (t * 0.1)) for k in range(3)) + (255,)
                    draw.line([tx, ty + i, tx + tile_sz - 1, ty + i], fill=col)
                # Subtle pebble accents
                draw.ellipse([tx + 8 * scale, ty + 12 * scale, tx + 11 * scale, ty + 14 * scale], fill=C_ROAD_LIGHT)
                draw.ellipse([tx + 22 * scale, ty + 24 * scale, tx + 25 * scale, ty + 26 * scale], fill=C_ROAD_DARK)

            elif idx == 6:
                # Tile 6: Smooth Turquoise Lake Water
                for i in range(tile_sz):
                    t = float(i) / float(tile_sz)
                    col = tuple(int(C_WATER_BASE[k] * (1.0 - t * 0.2) + C_WATER_LIGHT[k] * (t * 0.2)) for k in range(3)) + (255,)
                    draw.line([tx, ty + i, tx + tile_sz - 1, ty + i], fill=col)
                # Smooth soft wave crests
                draw.arc([tx + 4 * scale, ty + 6 * scale, tx + 18 * scale, ty + 12 * scale], 0, 180, fill=C_WATER_FOAM, width=2 * scale)
                draw.arc([tx + 16 * scale, ty + 18 * scale, tx + 28 * scale, ty + 24 * scale], 0, 180, fill=C_WATER_FOAM, width=2 * scale)

            elif idx == 7:
                # Tile 7: Polished Cedar Wood Floorboards
                draw.rectangle([tx, ty, tx + tile_sz - 1, ty + tile_sz - 1], fill=C_WOOD_BASE)
                for py in range(0, tile_sz, 8 * scale):
                    draw.line([tx, ty + py, tx + tile_sz - 1, ty + py], fill=C_WOOD_DARK, width=scale)
                    draw.line([tx, ty + py + scale, tx + tile_sz - 1, ty + py + scale], fill=C_WOOD_LIGHT, width=scale)
                    draw.ellipse([tx + 4 * scale, ty + py + 3 * scale, tx + 6 * scale, ty + py + 5 * scale], fill=C_WOOD_SHADOW)
                    draw.ellipse([tx + tile_sz - 6 * scale, ty + py + 3 * scale, tx + tile_sz - 4 * scale, ty + py + 5 * scale], fill=C_WOOD_SHADOW)

            elif idx == 8:
                # Tile 8: Smooth Sandy Shoreline
                draw.rectangle([tx, ty, tx + tile_sz - 1, ty + tile_sz - 1], fill=C_SAND_BASE)
                draw.ellipse([tx + 10 * scale, ty + 12 * scale, tx + 14 * scale, ty + 15 * scale], fill=C_SAND_LIGHT)
                draw.ellipse([tx + 22 * scale, ty + 20 * scale, tx + 25 * scale, ty + 22 * scale], fill=C_SAND_DARK)

            elif idx == 9:
                # Tile 9: Smooth Concrete / Stone Plaza Slab
                draw.rounded_rectangle([tx + scale, ty + scale, tx + tile_sz - 2 * scale, ty + tile_sz - 2 * scale], radius=4 * scale, fill=C_CONCRETE_B, outline=C_CONCRETE_D, width=scale)
                draw.line([tx + 2 * scale, ty + 2 * scale, tx + tile_sz - 3 * scale, ty + 2 * scale], fill=C_CONCRETE_L, width=scale)

            elif idx == 10:
                # Tile 10: Clinical Lab Tiles
                draw.rectangle([tx, ty, tx + tile_sz - 1, ty + tile_sz - 1], fill=C_CLINIC_TILE)
                draw.line([tx, ty + 16 * scale, tx + tile_sz - 1, ty + 16 * scale], fill=C_CLINIC_GROUT, width=2 * scale)
                draw.line([tx + 16 * scale, ty, tx + 16 * scale, ty + tile_sz - 1], fill=C_CLINIC_GROUT, width=2 * scale)
                draw.line([tx + 2 * scale, ty + 2 * scale, tx + 14 * scale, ty + 2 * scale], fill=C_CLINIC_SHINE, width=scale)

            elif idx == 11:
                # Tile 11: Railway Stone Ballast
                draw.rectangle([tx, ty, tx + tile_sz - 1, ty + tile_sz - 1], fill=C_BALLAST_B)
                draw.ellipse([tx + 8 * scale, ty + 10 * scale, tx + 14 * scale, ty + 15 * scale], fill=C_BALLAST_L)
                draw.ellipse([tx + 20 * scale, ty + 22 * scale, tx + 26 * scale, ty + 27 * scale], fill=C_BALLAST_D)

            else:
                draw.rectangle([tx, ty, tx + tile_sz - 1, ty + tile_sz - 1], fill=C_GRASS_BASE)

    # Downsample cleanly to target 256x128 with Lanczos
    res = img.resize((256, 128), Image.Resampling.LANCZOS)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    res.save(path)
    print(f"Generated smooth 2D tileset: {path}")

# ==============================================================================
# 2. SMOOTH MODERN 2D PROPS (farm_props.png: 256 x 256)
# ==============================================================================
def generate_smooth_props(path):
    scale = 4
    W, H = 256 * scale, 256 * scale
    img = Image.new("RGBA", (W, H), C_CLEAR)
    draw = ImageDraw.Draw(img)

    # 1. Modern Illustrated Farmhouse (0, 0 to 128, 128)
    # Stone Foundation with chamfer
    draw.rounded_rectangle([8 * scale, 96 * scale, 120 * scale, 124 * scale], radius=4 * scale, fill=C_COBBLE_BASE, outline=C_COBBLE_DARK, width=2 * scale)
    # Timber Walls with smooth horizontal planks
    draw.rounded_rectangle([12 * scale, 48 * scale, 116 * scale, 98 * scale], radius=4 * scale, fill=C_WOOD_BASE, outline=C_WOOD_DARK, width=2 * scale)
    for py in range(56 * scale, 96 * scale, 8 * scale):
        draw.line([12 * scale, py, 116 * scale, py], fill=C_WOOD_DARK, width=2 * scale)
        draw.line([12 * scale, py + scale, 116 * scale, py + scale], fill=C_WOOD_LIGHT, width=scale)
    # Windows with warm diffused luminous glow
    for wx in [20, 92]:
        draw.rounded_rectangle([wx * scale, 60 * scale, (wx + 16) * scale, 78 * scale], radius=3 * scale, fill=hex_to_rgba("#fef08a"), outline=C_WOOD_DARK, width=2 * scale)
        draw.line([(wx + 8) * scale, 60 * scale, (wx + 8) * scale, 78 * scale], fill=C_WOOD_DARK, width=scale)
        draw.line([wx * scale, 69 * scale, (wx + 16) * scale, 69 * scale], fill=C_WOOD_DARK, width=scale)
    # Front Porch Door with brass handle
    draw.rounded_rectangle([54 * scale, 68 * scale, 74 * scale, 110 * scale], radius=3 * scale, fill=C_WOOD_DARK)
    draw.rounded_rectangle([56 * scale, 70 * scale, 72 * scale, 108 * scale], radius=2 * scale, fill=C_WOOD_BASE)
    draw.ellipse([68 * scale, 88 * scale, 71 * scale, 91 * scale], fill=C_BRASS_GOLD)
    # Stone Chimney
    draw.rounded_rectangle([94 * scale, 8 * scale, 108 * scale, 32 * scale], radius=3 * scale, fill=C_COBBLE_BASE, outline=C_COBBLE_DARK, width=scale)
    # Pitched Shingle Roof with eaves
    draw.polygon([(4 * scale, 52 * scale), (64 * scale, 10 * scale), (124 * scale, 52 * scale)], fill=hex_to_rgba("#833829"))
    draw.line([(4 * scale, 52 * scale), (64 * scale, 10 * scale), (124 * scale, 52 * scale)], fill=hex_to_rgba("#592419"), width=3 * scale)

    # 2. Modern Illustrated Water Well (32 x 48 at 136, 0)
    wx, wy = 136 * scale, 0
    draw.ellipse([wx + 2 * scale, wy + 24 * scale, wx + 30 * scale, wy + 46 * scale], fill=C_COBBLE_BASE, outline=C_COBBLE_DARK, width=2 * scale)
    draw.ellipse([wx + 6 * scale, wy + 28 * scale, wx + 26 * scale, wy + 42 * scale], fill=C_WATER_DEEP)
    draw.rounded_rectangle([wx + 3 * scale, wy + 10 * scale, wx + 6 * scale, wy + 32 * scale], radius=2 * scale, fill=C_WOOD_DARK)
    draw.rounded_rectangle([wx + 26 * scale, wy + 10 * scale, wx + 29 * scale, wy + 32 * scale], radius=2 * scale, fill=C_WOOD_DARK)
    draw.polygon([(wx, wy + 14 * scale), (wx + 16 * scale, wy + 2 * scale), (wx + 32 * scale, wy + 14 * scale)], fill=hex_to_rgba("#833829"))

    # 3. Modern Illustrated Storage Chest (32 x 24 at 176, 12)
    cx, cy = 176 * scale, 12 * scale
    draw.rounded_rectangle([cx + 2 * scale, cy + 2 * scale, cx + 30 * scale, cy + 22 * scale], radius=3 * scale, fill=C_WOOD_BASE, outline=C_WOOD_DARK, width=2 * scale)
    draw.rounded_rectangle([cx + 2 * scale, cy + 2 * scale, cx + 5 * scale, cy + 22 * scale], radius=scale, fill=C_STEEL_GREY)
    draw.rounded_rectangle([cx + 27 * scale, cy + 2 * scale, cx + 30 * scale, cy + 22 * scale], radius=scale, fill=C_STEEL_GREY)
    draw.ellipse([cx + 14 * scale, cy + 10 * scale, cx + 18 * scale, cy + 14 * scale], fill=C_BRASS_GOLD)

    # 4. Volumetric Lush Pine / Oak Tree (64 x 96 at 136, 56)
    tx, ty = 136 * scale, 56 * scale
    # Tree Trunk
    draw.rounded_rectangle([tx + 27 * scale, ty + 60 * scale, tx + 37 * scale, ty + 94 * scale], radius=3 * scale, fill=C_WOOD_DARK)
    # Layered foliage canopies with smooth gradients
    c1 = hex_to_rgba("#2d703e")
    c2 = hex_to_rgba("#225730")
    c3 = hex_to_rgba("#184023")
    draw.polygon([(tx + 32 * scale, ty), (tx + 10 * scale, ty + 36 * scale), (tx + 54 * scale, ty + 36 * scale)], fill=c1)
    draw.polygon([(tx + 32 * scale, ty + 20 * scale), (tx + 4 * scale, ty + 60 * scale), (tx + 60 * scale, ty + 60 * scale)], fill=c2)
    draw.polygon([(tx + 32 * scale, ty + 42 * scale), (tx, ty + 84 * scale), (tx + 64 * scale, ty + 84 * scale)], fill=c3)

    res = img.resize((256, 256), Image.Resampling.LANCZOS)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    res.save(path)
    print(f"Generated smooth 2D props: {path}")

# ==============================================================================
# 3. SMOOTH MODERN 2D ARCHI SPRITESHEET (192 x 192: 4 dirs x 6 frames)
# ==============================================================================
def generate_smooth_archi(path):
    scale = 4
    W, H = 192 * scale, 192 * scale
    cell_w, cell_h = 32 * scale, 48 * scale
    img = Image.new("RGBA", (W, H), C_CLEAR)
    draw = ImageDraw.Draw(img)

    for row in range(4): # 0: Down, 1: Up, 2: Left, 3: Right
        y_base = row * cell_h
        for col in range(6):
            x_base = col * cell_w

            # Soft blurred ambient ground shadow
            draw.ellipse([x_base + 6 * scale, y_base + 41 * scale, x_base + 26 * scale, y_base + 46 * scale], fill=C_SHADOW_SOFT)

            bob = scale if col in [1, 3] else 0
            stride = -2 * scale if col == 1 else (2 * scale if col == 3 else 0)

            # Trousers & Boots
            leg_y = y_base + 34 * scale - bob
            draw.rounded_rectangle([x_base + (9 * scale - stride), leg_y, x_base + (14 * scale - stride), leg_y + 6 * scale], radius=2 * scale, fill=C_ARCHI_HAIR_D)
            draw.rounded_rectangle([x_base + (17 * scale + stride), leg_y, x_base + (22 * scale + stride), leg_y + 6 * scale], radius=2 * scale, fill=C_ARCHI_HAIR_D)
            draw.rounded_rectangle([x_base + (8 * scale - stride), leg_y + 6 * scale, x_base + (14 * scale - stride), leg_y + 10 * scale], radius=2 * scale, fill=C_LEATHER_BOOT)
            draw.rounded_rectangle([x_base + (17 * scale + stride), leg_y + 6 * scale, x_base + (23 * scale + stride), leg_y + 10 * scale], radius=2 * scale, fill=C_LEATHER_BOOT)

            # Torso & Herbalist Apron
            torso_y = y_base + 19 * scale - bob
            draw.rounded_rectangle([x_base + 8 * scale, torso_y, x_base + 23 * scale, torso_y + 15 * scale], radius=3 * scale, fill=C_ARCHI_SHIRT)
            draw.rounded_rectangle([x_base + 10 * scale, torso_y + 2 * scale, x_base + 21 * scale, torso_y + 14 * scale], radius=3 * scale, fill=C_ARCHI_TUNIC)
            draw.rounded_rectangle([x_base + 11 * scale, torso_y + 2 * scale, x_base + 20 * scale, torso_y + 7 * scale], radius=2 * scale, fill=C_ARCHI_TUNIC_L)
            draw.line([x_base + 9 * scale, torso_y + 8 * scale, x_base + 22 * scale, torso_y + 8 * scale], fill=C_LEATHER_BOOT, width=2 * scale)
            draw.ellipse([x_base + 19 * scale, torso_y + 7 * scale, x_base + 21 * scale, torso_y + 9 * scale], fill=C_BRASS_GOLD)

            # Head & Auburn Hair
            head_y = y_base + 6 * scale - bob
            draw.rounded_rectangle([x_base + 9 * scale, head_y + 3 * scale, x_base + 22 * scale, head_y + 13 * scale], radius=4 * scale, fill=C_SKIN)
            draw.rounded_rectangle([x_base + 8 * scale, head_y, x_base + 23 * scale, head_y + 6 * scale], radius=3 * scale, fill=C_ARCHI_HAIR_M)
            draw.rounded_rectangle([x_base + 7 * scale, head_y + 2 * scale, x_base + 9 * scale, head_y + 12 * scale], radius=2 * scale, fill=C_ARCHI_HAIR_D)
            draw.rounded_rectangle([x_base + 22 * scale, head_y + 2 * scale, x_base + 24 * scale, head_y + 12 * scale], radius=2 * scale, fill=C_ARCHI_HAIR_D)

            if row == 0: # Down
                draw.rounded_rectangle([x_base + 11 * scale, head_y + 7 * scale, x_base + 13 * scale, head_y + 9 * scale], radius=scale, fill=C_ARCHI_HAIR_D)
                draw.rounded_rectangle([x_base + 18 * scale, head_y + 7 * scale, x_base + 20 * scale, head_y + 9 * scale], radius=scale, fill=C_ARCHI_HAIR_D)
                draw.line([x_base + 14 * scale, head_y + 11 * scale, x_base + 17 * scale, head_y + 11 * scale], fill=C_SKIN_SHADOW, width=scale)
            elif row == 1: # Up
                draw.rounded_rectangle([x_base + 8 * scale, head_y + 2 * scale, x_base + 23 * scale, head_y + 12 * scale], radius=3 * scale, fill=C_ARCHI_HAIR_M)
            elif row == 2: # Left
                draw.rounded_rectangle([x_base + 10 * scale, head_y + 7 * scale, x_base + 12 * scale, head_y + 9 * scale], radius=scale, fill=C_ARCHI_HAIR_D)
            elif row == 3: # Right
                draw.rounded_rectangle([x_base + 19 * scale, head_y + 7 * scale, x_base + 21 * scale, head_y + 9 * scale], radius=scale, fill=C_ARCHI_HAIR_D)

            # Attack swing in frame 4
            if col == 4:
                wx = x_base + (23 * scale if row != 2 else 1 * scale)
                wy = y_base + 14 * scale
                draw.line([wx, wy, wx + 6 * scale, wy - 8 * scale], fill=C_BLADE_EDGE, width=2 * scale)
            elif col == 5:
                draw.rounded_rectangle([x_base + 8 * scale, torso_y + 2 * scale, x_base + 23 * scale, torso_y + 8 * scale], radius=2 * scale, fill=C_NEON_RED)

    res = img.resize((192, 192), Image.Resampling.LANCZOS)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    res.save(path)
    print(f"Generated smooth 2D Archi: {path}")

# ==============================================================================
# 4. SMOOTH MODERN 2D DANISH SPRITESHEET (192 x 192)
# ==============================================================================
def generate_smooth_danish(path):
    scale = 4
    W, H = 192 * scale, 192 * scale
    cell_w, cell_h = 32 * scale, 48 * scale
    img = Image.new("RGBA", (W, H), C_CLEAR)
    draw = ImageDraw.Draw(img)

    for row in range(4):
        y_base = row * cell_h
        for col in range(6):
            x_base = col * cell_w

            draw.ellipse([x_base + 6 * scale, y_base + 41 * scale, x_base + 26 * scale, y_base + 46 * scale], fill=C_SHADOW_SOFT)

            bob = scale if col in [1, 3] else 0
            stride = -2 * scale if col == 1 else (2 * scale if col == 3 else 0)

            leg_y = y_base + 34 * scale - bob
            draw.rounded_rectangle([x_base + (8 * scale - stride), leg_y, x_base + (14 * scale - stride), leg_y + 6 * scale], radius=2 * scale, fill=C_DANISH_PANTS)
            draw.rounded_rectangle([x_base + (17 * scale + stride), leg_y, x_base + (23 * scale + stride), leg_y + 6 * scale], radius=2 * scale, fill=C_DANISH_PANTS)
            draw.rounded_rectangle([x_base + (7 * scale - stride), leg_y + 6 * scale, x_base + (14 * scale - stride), leg_y + 10 * scale], radius=2 * scale, fill=hex_to_rgba("#18191b"))
            draw.rounded_rectangle([x_base + (17 * scale + stride), leg_y + 6 * scale, x_base + (24 * scale + stride), leg_y + 10 * scale], radius=2 * scale, fill=hex_to_rgba("#18191b"))

            # Scavenger Vest
            torso_y = y_base + 19 * scale - bob
            draw.rounded_rectangle([x_base + 7 * scale, torso_y, x_base + 24 * scale, torso_y + 15 * scale], radius=3 * scale, fill=C_DANISH_VEST)
            draw.line([x_base + 15 * scale, torso_y, x_base + 15 * scale, torso_y + 15 * scale], fill=C_DANISH_HAIR, width=2 * scale)
            draw.line([x_base + 7 * scale, torso_y + 9 * scale, x_base + 24 * scale, torso_y + 9 * scale], fill=hex_to_rgba("#18191b"), width=2 * scale)
            draw.ellipse([x_base + 14 * scale, torso_y + 8 * scale, x_base + 16 * scale, torso_y + 10 * scale], fill=C_BRASS_GOLD)

            # Head & Dark Hair
            head_y = y_base + 6 * scale - bob
            draw.rounded_rectangle([x_base + 9 * scale, head_y + 3 * scale, x_base + 22 * scale, head_y + 13 * scale], radius=4 * scale, fill=C_SKIN)
            draw.rounded_rectangle([x_base + 8 * scale, head_y, x_base + 23 * scale, head_y + 5 * scale], radius=3 * scale, fill=C_DANISH_HAIR)
            draw.rounded_rectangle([x_base + 7 * scale, head_y + 1 * scale, x_base + 9 * scale, head_y + 8 * scale], radius=2 * scale, fill=C_DANISH_HAIR)
            draw.rounded_rectangle([x_base + 22 * scale, head_y + 1 * scale, x_base + 24 * scale, head_y + 8 * scale], radius=2 * scale, fill=C_DANISH_HAIR)

            if row == 0:
                draw.rounded_rectangle([x_base + 11 * scale, head_y + 6 * scale, x_base + 13 * scale, head_y + 8 * scale], radius=scale, fill=C_DANISH_HAIR)
                draw.rounded_rectangle([x_base + 18 * scale, head_y + 6 * scale, x_base + 20 * scale, head_y + 8 * scale], radius=scale, fill=C_DANISH_HAIR)
                draw.line([x_base + 11 * scale, head_y + 11 * scale, x_base + 20 * scale, head_y + 11 * scale], fill=C_SKIN_SHADOW, width=scale)
            elif row == 1:
                draw.rounded_rectangle([x_base + 8 * scale, head_y + 2 * scale, x_base + 23 * scale, head_y + 11 * scale], radius=3 * scale, fill=C_DANISH_HAIR)
            elif row == 2:
                draw.rounded_rectangle([x_base + 10 * scale, head_y + 6 * scale, x_base + 12 * scale, head_y + 8 * scale], radius=scale, fill=C_DANISH_HAIR)
            elif row == 3:
                draw.rounded_rectangle([x_base + 19 * scale, head_y + 6 * scale, x_base + 21 * scale, head_y + 8 * scale], radius=scale, fill=C_DANISH_HAIR)

            if col == 4:
                wx = x_base + (24 * scale if row != 2 else 1 * scale)
                wy = y_base + 13 * scale
                draw.rounded_rectangle([wx, wy - 4 * scale, wx + 7 * scale, wy + 4 * scale], radius=scale, fill=C_STEEL_GREY)
                draw.line([wx - 3 * scale, wy, wx, wy], fill=C_WOOD_BASE, width=2 * scale)
            elif col == 5:
                draw.rounded_rectangle([x_base + 7 * scale, torso_y + 2 * scale, x_base + 24 * scale, torso_y + 7 * scale], radius=2 * scale, fill=C_NEON_RED)

    res = img.resize((192, 192), Image.Resampling.LANCZOS)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    res.save(path)
    print(f"Generated smooth 2D Danish: {path}")

# ==============================================================================
# 5. SMOOTH MODERN 2D INFECTED SPRITESHEETS
# ==============================================================================
def generate_smooth_infected(drifter_path, sprinter_path):
    scale = 4
    W, H = 192 * scale, 192 * scale
    cell_w, cell_h = 32 * scale, 48 * scale

    # Drifter
    d_img = Image.new("RGBA", (W, H), C_CLEAR)
    d_draw = ImageDraw.Draw(d_img)
    for row in range(4):
        y_base = row * cell_h
        for col in range(6):
            x_base = col * cell_w
            d_draw.ellipse([x_base + 6 * scale, y_base + 41 * scale, x_base + 26 * scale, y_base + 46 * scale], fill=C_SHADOW_SOFT)
            tilt = scale if col % 2 == 1 else -scale

            # Rotted body
            d_draw.rounded_rectangle([x_base + 8 * scale, y_base + 19 * scale, x_base + 23 * scale, y_base + 36 * scale], radius=3 * scale, fill=C_ZOMBIE_FLESH)
            d_draw.rounded_rectangle([x_base + 8 * scale, y_base + 20 * scale, x_base + 16 * scale, y_base + 34 * scale], radius=2 * scale, fill=C_CONCRETE_D)
            # Head with glowing neon eyes
            d_draw.rounded_rectangle([x_base + (9 * scale + tilt), y_base + 7 * scale, x_base + (22 * scale + tilt), y_base + 19 * scale], radius=3 * scale, fill=C_ZOMBIE_FLESH)
            if row != 1:
                d_draw.ellipse([x_base + (11 * scale + tilt), y_base + 11 * scale, x_base + (13 * scale + tilt), y_base + 13 * scale], fill=C_ZOMBIE_EYE_Y)
                d_draw.ellipse([x_base + (18 * scale + tilt), y_base + 11 * scale, x_base + (20 * scale + tilt), y_base + 13 * scale], fill=C_ZOMBIE_EYE_Y)
            if col == 4:
                d_draw.line([x_base + 22 * scale, y_base + 21 * scale, x_base + 29 * scale, y_base + 25 * scale], fill=C_ZOMBIE_FLESH, width=2 * scale)
                d_draw.ellipse([x_base + 28 * scale, y_base + 24 * scale, x_base + 30 * scale, y_base + 26 * scale], fill=C_NEON_RED)

    res_d = d_img.resize((192, 192), Image.Resampling.LANCZOS)
    os.makedirs(os.path.dirname(drifter_path), exist_ok=True)
    res_d.save(drifter_path)

    # Sprinter
    s_img = Image.new("RGBA", (W, H), C_CLEAR)
    s_draw = ImageDraw.Draw(s_img)
    for row in range(4):
        y_base = row * cell_h
        for col in range(6):
            x_base = col * cell_w
            s_draw.ellipse([x_base + 6 * scale, y_base + 41 * scale, x_base + 26 * scale, y_base + 46 * scale], fill=C_SHADOW_SOFT)
            s_draw.rounded_rectangle([x_base + 7 * scale, y_base + 22 * scale, x_base + 24 * scale, y_base + 37 * scale], radius=3 * scale, fill=C_ZOMBIE_DARK)
            s_draw.rounded_rectangle([x_base + 8 * scale, y_base + 12 * scale, x_base + 22 * scale, y_base + 23 * scale], radius=3 * scale, fill=C_ZOMBIE_FLESH)
            if row != 1:
                s_draw.ellipse([x_base + 11 * scale, y_base + 16 * scale, x_base + 13 * scale, y_base + 18 * scale], fill=C_ZOMBIE_EYE_R)
                s_draw.ellipse([x_base + 18 * scale, y_base + 16 * scale, x_base + 20 * scale, y_base + 18 * scale], fill=C_ZOMBIE_EYE_R)
            if col in [1, 2, 4]:
                s_draw.line([x_base + 23 * scale, y_base + 26 * scale, x_base + 29 * scale, y_base + 33 * scale], fill=C_STEEL_GREY, width=2 * scale)

    res_s = s_img.resize((192, 192), Image.Resampling.LANCZOS)
    os.makedirs(os.path.dirname(sprinter_path), exist_ok=True)
    res_s.save(sprinter_path)
    print(f"Generated smooth 2D infected: {drifter_path}, {sprinter_path}")

# ==============================================================================
# 6. NEOMORPHIC HIGH-DEFINITION PORTRAITS (64 x 64)
# ==============================================================================
def generate_neomorphic_portraits(archi_path, danish_path):
    scale = 4
    sz = 64 * scale
    
    # Archi Neomorphic Card
    a_img = Image.new("RGBA", (sz, sz), C_CLEAR)
    a_draw = ImageDraw.Draw(a_img)
    # Soft neumorphic circle with highlight rim
    a_draw.ellipse([2 * scale, 2 * scale, sz - 3 * scale, sz - 3 * scale], fill=hex_to_rgba("#1c222b"), outline=hex_to_rgba("#353f4f"), width=2 * scale)
    a_draw.arc([4 * scale, 4 * scale, sz - 5 * scale, sz - 5 * scale], 180, 360, fill=hex_to_rgba("#50617a"), width=2 * scale)
    # Archi Face & Hair
    a_draw.rounded_rectangle([20 * scale, 18 * scale, 44 * scale, 46 * scale], radius=8 * scale, fill=C_SKIN)
    a_draw.rounded_rectangle([16 * scale, 10 * scale, 48 * scale, 28 * scale], radius=8 * scale, fill=C_ARCHI_HAIR_M)
    a_draw.rounded_rectangle([14 * scale, 18 * scale, 20 * scale, 44 * scale], radius=4 * scale, fill=C_ARCHI_HAIR_D)
    a_draw.rounded_rectangle([44 * scale, 18 * scale, 50 * scale, 44 * scale], radius=4 * scale, fill=C_ARCHI_HAIR_D)
    # Eyes & smile
    a_draw.ellipse([25 * scale, 28 * scale, 29 * scale, 32 * scale], fill=C_ARCHI_HAIR_D)
    a_draw.ellipse([35 * scale, 28 * scale, 39 * scale, 32 * scale], fill=C_ARCHI_HAIR_D)
    a_draw.arc([28 * scale, 34 * scale, 36 * scale, 40 * scale], 0, 180, fill=C_SKIN_SHADOW, width=2 * scale)
    # Green herbalist collar
    a_draw.polygon([(14 * scale, sz - 4 * scale), (28 * scale, 46 * scale), (36 * scale, 46 * scale), (50 * scale, sz - 4 * scale)], fill=C_ARCHI_TUNIC)

    res_a = a_img.resize((64, 64), Image.Resampling.LANCZOS)
    os.makedirs(os.path.dirname(archi_path), exist_ok=True)
    res_a.save(archi_path)

    # Danish Neomorphic Card
    d_img = Image.new("RGBA", (sz, sz), C_CLEAR)
    d_draw = ImageDraw.Draw(d_img)
    d_draw.ellipse([2 * scale, 2 * scale, sz - 3 * scale, sz - 3 * scale], fill=hex_to_rgba("#1c222b"), outline=hex_to_rgba("#353f4f"), width=2 * scale)
    d_draw.arc([4 * scale, 4 * scale, sz - 5 * scale, sz - 5 * scale], 180, 360, fill=hex_to_rgba("#50617a"), width=2 * scale)
    # Danish Face & Hair
    d_draw.rounded_rectangle([20 * scale, 18 * scale, 44 * scale, 46 * scale], radius=8 * scale, fill=C_SKIN)
    d_draw.rounded_rectangle([16 * scale, 10 * scale, 48 * scale, 24 * scale], radius=6 * scale, fill=C_DANISH_HAIR)
    d_draw.rounded_rectangle([14 * scale, 16 * scale, 20 * scale, 38 * scale], radius=3 * scale, fill=C_DANISH_HAIR)
    d_draw.rounded_rectangle([44 * scale, 16 * scale, 50 * scale, 38 * scale], radius=3 * scale, fill=C_DANISH_HAIR)
    # Eyes & jaw shadow
    d_draw.ellipse([25 * scale, 28 * scale, 29 * scale, 31 * scale], fill=C_DANISH_HAIR)
    d_draw.ellipse([35 * scale, 28 * scale, 39 * scale, 31 * scale], fill=C_DANISH_HAIR)
    d_draw.line([26 * scale, 40 * scale, 38 * scale, 40 * scale], fill=C_SKIN_SHADOW, width=2 * scale)
    d_draw.polygon([(14 * scale, sz - 4 * scale), (28 * scale, 46 * scale), (36 * scale, 46 * scale), (50 * scale, sz - 4 * scale)], fill=C_DANISH_VEST)

    res_d = d_img.resize((64, 64), Image.Resampling.LANCZOS)
    os.makedirs(os.path.dirname(danish_path), exist_ok=True)
    res_d.save(danish_path)
    print(f"Generated smooth neomorphic portraits: {archi_path}, {danish_path}")

if __name__ == "__main__":
    generate_smooth_tileset("assets/tilesets/farm_tiles.png")
    generate_smooth_props("assets/props/farm_props.png")
    generate_smooth_archi("assets/characters/archi/archi_spritesheet.png")
    generate_smooth_danish("assets/characters/danish/danish_spritesheet.png")
    generate_smooth_infected(
        "assets/characters/infected/drifter_spritesheet.png",
        "assets/characters/infected/sprinter_spritesheet.png"
    )
    generate_neomorphic_portraits(
        "assets/ui/portrait_archi.png",
        "assets/ui/portrait_danish.png"
    )
    print("Master Smooth 2D & Neomorphic asset generation complete!")
