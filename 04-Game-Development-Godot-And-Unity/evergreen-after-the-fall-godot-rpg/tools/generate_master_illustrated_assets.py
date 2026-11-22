"""
Evergreen: After the Fall - Master Illustrated & Neomorphic Asset Pipeline
Generates professional quality 2D illustrated assets:
- Seamless lush meadow tileset (NO dots, NO banding, rich organic textures)
- Cobblestone flagstone path with warm mortar
- Atmospheric farmhouse, stone well, brass-bound chest, lush layered pine tree
- Distinctive stylized protagonists (Archi & Danish) with proper proportions
- Neomorphic portrait cards with glassmorphism style
- Multi-stage garden crops
"""

import os
import math
import random
from PIL import Image, ImageDraw, ImageFilter

# Super-sampling scale factor (8x downsampled to 1x with Lanczos for anti-aliasing)
SS = 8

def new_ss_img(w_1x, h_1x, bg=(0, 0, 0, 0)):
    return Image.new("RGBA", (w_1x * SS, h_1x * SS), bg)

def save_ss_img(img, path, w_1x, h_1x):
    full_path = os.path.abspath(path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    res = img.resize((w_1x, h_1x), Image.Resampling.LANCZOS)
    res.save(full_path)
    print(f"Generated: {full_path} ({w_1x}x{h_1x})")

def c_lerp(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(len(c1)))

def draw_round_rect(d, xy, radius, fill, outline=None, width=1):
    x0, y0, x1, y1 = xy
    d.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill, outline=outline, width=width)

# ==============================================================================
# 1. TILESET GENERATION (256x128)
# ==============================================================================

def render_tileset():
    print("--- Rendering Master Tileset (256x128) ---")
    img = new_ss_img(256, 128, (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    T = 32 * SS # Tile size in super-sampled space (256x256 px per tile!)

    # -------------------------------------------------------------
    # Helper to get tile bounding box
    def tile_box(tx, ty):
        return (tx * T, ty * T, (tx + 1) * T, (ty + 1) * T)

    # -------------------------------------------------------------
    # TILE 0: Pure Lush Meadow Grass (Base Emerald Green, Organic Texture)
    # -------------------------------------------------------------
    x0, y0, x1, y1 = tile_box(0, 0)
    # Soft natural vertical sunlight gradient (barely noticeable, very smooth)
    for y in range(y0, y1):
        t = (y - y0) / float(T)
        col = c_lerp((74, 150, 72, 255), (62, 132, 60, 255), t)
        d.line([(x0, y), (x1 - 1, y)], fill=col)

    # Micro-dappling (soft organic grass tone patches)
    rng = random.Random(101)
    for _ in range(120):
        cx = rng.randint(x0, x1)
        cy = rng.randint(y0, y1)
        r = rng.randint(SS * 2, SS * 6)
        patch_col = (rng.randint(68, 86), rng.randint(142, 162), rng.randint(66, 80), 60)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=patch_col)

    # Soft clover / blade sprigs (harmonious green, NO white noise)
    for _ in range(35):
        bx = rng.randint(x0 + SS * 2, x1 - SS * 2)
        by = rng.randint(y0 + SS * 2, y1 - SS * 2)
        bh = rng.randint(SS * 2, SS * 4)
        blade_col = (rng.randint(85, 105), rng.randint(165, 185), rng.randint(80, 95), 180)
        d.line([(bx, by), (bx + rng.randint(-SS, SS), by - bh)], fill=blade_col, width=int(SS * 0.8))

    # -------------------------------------------------------------
    # TILE 1: Wildflower Meadow (Same rich grass with tiny delicate blooms)
    # -------------------------------------------------------------
    x0, y0, x1, y1 = tile_box(1, 0)
    for y in range(y0, y1):
        t = (y - y0) / float(T)
        col = c_lerp((74, 150, 72, 255), (62, 132, 60, 255), t)
        d.line([(x0, y), (x1 - 1, y)], fill=col)
    for _ in range(120):
        cx = rng.randint(x0, x1)
        cy = rng.randint(y0, y1)
        r = rng.randint(SS * 2, SS * 6)
        patch_col = (rng.randint(68, 86), rng.randint(142, 162), rng.randint(66, 80), 60)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=patch_col)

    # A few delicate pastel buttercups and lavender blooms (tiny, soft)
    flower_palette = [
        ((245, 215, 95, 230), (180, 140, 40, 200)),  # Soft buttercup yellow
        ((235, 160, 180, 230), (170, 90, 110, 200)), # Wild rose pink
        ((160, 190, 240, 230), (90, 120, 180, 200))  # Forget-me-not sky blue
    ]
    for _ in range(6):
        fx = rng.randint(x0 + SS * 4, x1 - SS * 4)
        fy = rng.randint(y0 + SS * 4, y1 - SS * 4)
        petal_col, center_col = rng.choice(flower_palette)
        # Petal cluster
        pr = int(SS * 1.5)
        d.ellipse([fx - pr, fy - pr, fx + pr, fy + pr], fill=petal_col)
        # Tiny center core
        d.ellipse([fx - SS//2, fy - SS//2, fx + SS//2, fy + SS//2], fill=center_col)

    # -------------------------------------------------------------
    # TILE 2: Dry Tilled Garden Soil
    # -------------------------------------------------------------
    x0, y0, x1, y1 = tile_box(2, 0)
    soil_base = (142, 98, 62, 255)
    d.rectangle([x0, y0, x1, y1], fill=soil_base)
    # Soft furrows
    for row in range(4):
        fy = y0 + int((row + 0.5) * (T / 4.0))
        # Shadow trough
        d.line([(x0, fy + SS), (x1, fy + SS)], fill=(112, 75, 45, 255), width=int(SS * 1.6))
        # Highlight crest
        d.line([(x0, fy - SS), (x1, fy - SS)], fill=(168, 120, 80, 200), width=int(SS * 1.2))
    for _ in range(80):
        gx = rng.randint(x0, x1)
        gy = rng.randint(y0, y1)
        gr = rng.randint(SS, SS * 2)
        d.ellipse([gx - gr, gy - gr//2, gx + gr, gy + gr//2], fill=(120, 82, 50, 140))

    # -------------------------------------------------------------
    # TILE 3: Watered Damp Soil (Rich dark loam with wet sheen)
    # -------------------------------------------------------------
    x0, y0, x1, y1 = tile_box(3, 0)
    wet_base = (82, 56, 36, 255)
    d.rectangle([x0, y0, x1, y1], fill=wet_base)
    for row in range(4):
        fy = y0 + int((row + 0.5) * (T / 4.0))
        d.line([(x0, fy + SS), (x1, fy + SS)], fill=(58, 38, 22, 255), width=int(SS * 1.6))
        d.line([(x0, fy - SS), (x1, fy - SS)], fill=(110, 78, 52, 220), width=int(SS * 1.2))
        # Subtle moisture gloss
        d.line([(x0 + SS*4, fy - SS), (x1 - SS*4, fy - SS)], fill=(135, 125, 140, 80), width=int(SS * 0.8))

    # -------------------------------------------------------------
    # TILE 4: Cobblestone / Flagstone Path (Hand-laid stones with warm earthy mortar)
    # -------------------------------------------------------------
    x0, y0, x1, y1 = tile_box(4, 0)
    mortar_col = (95, 88, 80, 255) # Earthy stone mortar
    d.rectangle([x0, y0, x1, y1], fill=mortar_col)

    # 6 rounded flagstones fitting seamlessly
    flagstones = [
        (4, 4, 15, 14, (145, 142, 138)),
        (17, 3, 29, 13, (132, 130, 126)),
        (2, 16, 12, 28, (138, 135, 130)),
        (14, 15, 24, 27, (150, 148, 142)),
        (26, 15, 30, 29, (128, 125, 122)),
        (13, 1, 16, 15, (125, 122, 118))
    ]
    for fx0, fy0, fx1, fy1, base_rgb in flagstones:
        bx0 = x0 + int(fx0 * (T / 32.0))
        by0 = y0 + int(fy0 * (T / 32.0))
        bx1 = x0 + int(fx1 * (T / 32.0))
        by1 = y0 + int(fy1 * (T / 32.0))
        rad = int(SS * 2.5)
        # Stone base
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=rad, fill=base_rgb + (255,))
        # Bevel highlight top-left
        d.line([(bx0 + rad, by0 + int(SS*0.8)), (bx1 - rad, by0 + int(SS*0.8))], fill=(base_rgb[0]+30, base_rgb[1]+30, base_rgb[2]+30, 200), width=int(SS*0.8))
        d.line([(bx0 + int(SS*0.8), by0 + rad), (bx0 + int(SS*0.8), by1 - rad)], fill=(base_rgb[0]+25, base_rgb[1]+25, base_rgb[2]+25, 180), width=int(SS*0.8))
        # Bevel shadow bottom-right
        d.line([(bx0 + rad, by1 - int(SS*0.8)), (bx1 - rad, by1 - int(SS*0.8))], fill=(base_rgb[0]-35, base_rgb[1]-35, base_rgb[2]-35, 200), width=int(SS*0.8))
        d.line([(bx1 - int(SS*0.8), by0 + rad), (bx1 - int(SS*0.8), by1 - rad)], fill=(base_rgb[0]-35, base_rgb[1]-35, base_rgb[2]-35, 200), width=int(SS*0.8))

    # -------------------------------------------------------------
    # TILE 5: Dirt Trail / Packed Earth
    # -------------------------------------------------------------
    x0, y0, x1, y1 = tile_box(5, 0)
    d.rectangle([x0, y0, x1, y1], fill=(148, 115, 78, 255))
    # Path ruts
    d.line([(x0, y0 + T//3), (x1, y0 + T//3)], fill=(120, 88, 56, 160), width=int(SS * 2.5))
    d.line([(x0, y0 + 2*T//3), (x1, y0 + 2*T//3)], fill=(120, 88, 56, 160), width=int(SS * 2.5))
    for _ in range(60):
        px = rng.randint(x0, x1)
        py = rng.randint(y0, y1)
        pr = rng.randint(SS, SS * 2)
        d.ellipse([px - pr, py - pr//2, px + pr, py + pr//2], fill=(125, 95, 62, 180))

    # -------------------------------------------------------------
    # TILE 6: Shimmering Water
    # -------------------------------------------------------------
    x0, y0, x1, y1 = tile_box(6, 0)
    for y in range(y0, y1):
        t = (y - y0) / float(T)
        col = c_lerp((52, 138, 212, 255), (38, 98, 175, 255), t)
        d.line([(x0, y), (x1 - 1, y)], fill=col)
    # Gentle caustics / water ripples
    for row in range(3):
        wy = y0 + int((row + 0.5) * (T / 3.0))
        for seg in range(2):
            wx0 = x0 + seg * (T // 2) + int(SS * 3)
            wx1 = wx0 + (T // 2) - int(SS * 6)
            d.arc([wx0, wy - SS * 2, wx1, wy + SS * 2], 180, 0, fill=(180, 225, 255, 170), width=int(SS * 1.2))

    # -------------------------------------------------------------
    # TILE 7: Cedar Wood Floorboards
    # -------------------------------------------------------------
    x0, y0, x1, y1 = tile_box(7, 0)
    plank_h = T / 3.0
    plank_tones = [(175, 125, 76), (160, 112, 68), (182, 132, 82)]
    for p in range(3):
        py0 = y0 + int(p * plank_h)
        py1 = y0 + int((p + 1) * plank_h)
        tone = plank_tones[p % 3]
        d.rectangle([x0, py0, x1, py1], fill=tone + (255,))
        # Plank groove / shadow
        d.line([(x0, py1 - int(SS * 0.8)), (x1, py1 - int(SS * 0.8))], fill=(105, 70, 38, 240), width=int(SS * 1.0))
        # Top bevel highlight
        d.line([(x0, py0 + int(SS * 0.6)), (x1, py0 + int(SS * 0.6))], fill=(tone[0]+28, tone[1]+28, tone[2]+24, 180), width=int(SS * 0.6))
        # Wood nail heads
        d.ellipse([x0 + SS * 3 - SS//2, py0 + int(plank_h//2) - SS//2, x0 + SS * 3 + SS//2, py0 + int(plank_h//2) + SS//2], fill=(80, 52, 28, 200))
        d.ellipse([x1 - SS * 3 - SS//2, py0 + int(plank_h//2) - SS//2, x1 - SS * 3 + SS//2, py0 + int(plank_h//2) + SS//2], fill=(80, 52, 28, 200))

    # -------------------------------------------------------------
    # ROW 1 (Sand, Concrete, Clinic, Ballast)
    # -------------------------------------------------------------
    # TILE 8: Shoreline Sand
    x0, y0, x1, y1 = tile_box(0, 1)
    d.rectangle([x0, y0, x1, y1], fill=(225, 205, 155, 255))
    for _ in range(80):
        px = rng.randint(x0, x1); py = rng.randint(y0, y1)
        d.ellipse([px - SS, py - SS//2, px + SS, py + SS//2], fill=(195, 175, 125, 160))

    # TILE 9: Stone Plaza / Concrete
    x0, y0, x1, y1 = tile_box(1, 1)
    d.rectangle([x0, y0, x1, y1], fill=(152, 154, 160, 255))
    # Beveled grid
    d.line([(x0 + T//2, y0), (x0 + T//2, y1)], fill=(110, 112, 118, 220), width=int(SS * 1.0))
    d.line([(x0, y0 + T//2), (x1, y0 + T//2)], fill=(110, 112, 118, 220), width=int(SS * 1.0))

    # TILE 10: Clean Laboratory / Clinic
    x0, y0, x1, y1 = tile_box(2, 1)
    d.rectangle([x0, y0, x1, y1], fill=(215, 230, 242, 255))
    d.line([(x0 + T//2, y0), (x0 + T//2, y1)], fill=(175, 195, 215, 220), width=int(SS * 1.0))
    d.line([(x0, y0 + T//2), (x1, y0 + T//2)], fill=(175, 195, 215, 220), width=int(SS * 1.0))

    # TILE 11: Railway Ballast
    x0, y0, x1, y1 = tile_box(3, 1)
    d.rectangle([x0, y0, x1, y1], fill=(52, 54, 58, 255))
    for _ in range(40):
        bx = rng.randint(x0 + SS*2, x1 - SS*2)
        by = rng.randint(y0 + SS*2, y1 - SS*2)
        br = rng.randint(SS, SS * 3)
        gray = rng.randint(65, 95)
        d.ellipse([bx - br, by - br//2, bx + br, by + br//2], fill=(gray, gray, gray + 4, 255))

    save_ss_img(img, "assets/tilesets/farm_tiles.png", 256, 128)

# ==============================================================================
# 2. PROPS GENERATION (farm_props.png - 256x256)
# ==============================================================================

def render_props():
    print("--- Rendering Master Props (256x256) ---")
    img = new_ss_img(256, 256, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    C = 128 * SS # Each quadrant is 128x128 in 1x space

    # -------------------------------------------------------------
    # (0, 0): COZY SURVIVAL FARMHOUSE (128x128)
    # -------------------------------------------------------------
    ox, oy = 0, 0
    # Soft ground drop shadow
    d.ellipse([ox + int(SS * 8), oy + int(SS * 98), ox + int(SS * 120), oy + int(SS * 122)], fill=(0, 0, 0, 50))

    # Stone Foundation
    d.rounded_rectangle([ox + int(SS * 14), oy + int(SS * 88), ox + int(SS * 114), oy + int(SS * 110)], radius=int(SS * 3), fill=(108, 102, 95, 255), outline=(72, 68, 62, 255), width=int(SS * 1))

    # Timber Frame Walls (Warm cream plaster with timber beams)
    wall_x0, wall_y0 = ox + int(SS * 18), oy + int(SS * 48)
    wall_x1, wall_y1 = ox + int(SS * 110), oy + int(SS * 95)
    d.rectangle([wall_x0, wall_y0, wall_x1, wall_y1], fill=(232, 220, 195, 255))

    # Timber Framing Cross-beams (Tudor / cozy cottage style)
    beam_col = (112, 75, 42, 255)
    beam_w = int(SS * 2)
    d.rectangle([wall_x0, wall_y0, wall_x0 + beam_w, wall_y1], fill=beam_col)
    d.rectangle([wall_x1 - beam_w, wall_y0, wall_x1, wall_y1], fill=beam_col)
    d.rectangle([wall_x0, wall_y1 - beam_w, wall_x1, wall_y1], fill=beam_col)
    d.rectangle([wall_x0, wall_y0, wall_x1, wall_y0 + beam_w], fill=beam_col)
    # Vertical mid-beams
    d.rectangle([ox + int(SS * 44), wall_y0, ox + int(SS * 44) + beam_w, wall_y1], fill=beam_col)
    d.rectangle([ox + int(SS * 84), wall_y0, ox + int(SS * 84) + beam_w, wall_y1], fill=beam_col)

    # Terracotta Tile Roof (Pitched Gable)
    roof_poly = [
        (ox + int(SS * 10), oy + int(SS * 52)),
        (ox + int(SS * 64), oy + int(SS * 10)),
        (ox + int(SS * 118), oy + int(SS * 52))
    ]
    # Roof base
    d.polygon(roof_poly, fill=(155, 68, 42, 255))
    # Roof shading: left side sunlit, right side shadow
    d.polygon([roof_poly[0], roof_poly[1], (ox + int(SS * 64), oy + int(SS * 52))], fill=(178, 85, 55, 255))
    d.polygon([(ox + int(SS * 64), oy + int(SS * 52)), roof_poly[1], roof_poly[2]], fill=(135, 55, 32, 255))
    # Roof overhang fascia & ridge
    d.line([roof_poly[0], roof_poly[1], roof_poly[2]], fill=(205, 110, 75, 255), width=int(SS * 2.5))
    d.line([(ox + int(SS * 10), oy + int(SS * 53)), (ox + int(SS * 118), oy + int(SS * 53))], fill=(85, 35, 18, 255), width=int(SS * 2.5))

    # Stone Chimney on left
    ch_x0, ch_y0 = ox + int(SS * 22), oy + int(SS * 14)
    ch_x1, ch_y1 = ox + int(SS * 34), oy + int(SS * 48)
    d.rounded_rectangle([ch_x0, ch_y0, ch_x1, ch_y1], radius=int(SS * 1.5), fill=(118, 112, 105, 255), outline=(75, 70, 65, 255), width=int(SS * 1))
    d.rectangle([ch_x0 - int(SS * 1.5), ch_y0 - int(SS * 2), ch_x1 + int(SS * 1.5), ch_y0], fill=(85, 80, 75, 255))
    # Smoke puffs
    for i in range(3):
        sm_r = int(SS * (2.5 + i * 1.2))
        d.ellipse([ox + int(SS * (28 + i * 4)) - sm_r, oy + int(SS * (10 - i * 5)) - sm_r, ox + int(SS * (28 + i * 4)) + sm_r, oy + int(SS * (10 - i * 5)) + sm_r], fill=(235, 235, 240, 80 - i * 20))

    # Front Oak Door with Arch
    dr_x0, dr_y0 = ox + int(SS * 52), oy + int(SS * 62)
    dr_x1, dr_y1 = ox + int(SS * 76), oy + int(SS * 95)
    d.rounded_rectangle([dr_x0, dr_y0, dr_x1, dr_y1], radius=int(SS * 4), fill=(95, 58, 30, 255), outline=(62, 36, 16, 255), width=int(SS * 1.5))
    # Brass door handle
    d.ellipse([dr_x1 - int(SS * 4), oy + int(SS * 78), dr_x1 - int(SS * 1.5), oy + int(SS * 82)], fill=(225, 185, 75, 255))

    # Cozy Glowing Windows (with mullion panes and flower boxes)
    for wx0, wx1 in [(ox + int(SS * 24), ox + int(SS * 40)), (ox + int(SS * 88), ox + int(SS * 104))]:
        wy0, wy1 = oy + int(SS * 64), oy + int(SS * 82)
        # Window glow
        d.rounded_rectangle([wx0, wy0, wx1, wy1], radius=int(SS * 2), fill=(255, 225, 140, 230), outline=(112, 75, 42, 255), width=int(SS * 1.2))
        # Window cross pane
        d.line([(wx0, (wy0 + wy1)//2), (wx1, (wy0 + wy1)//2)], fill=(112, 75, 42, 255), width=int(SS * 0.8))
        d.line([((wx0 + wx1)//2, wy0), ((wx0 + wx1)//2, wy1)], fill=(112, 75, 42, 255), width=int(SS * 0.8))
        # Flower box below window
        d.rectangle([wx0 - int(SS), wy1, wx1 + int(SS), wy1 + int(SS * 4)], fill=(105, 65, 32, 255))
        # Flower blooms in box
        for fl_x in range(wx0, wx1, int(SS * 3)):
            d.ellipse([fl_x, wy1 - int(SS), fl_x + int(SS * 2), wy1 + int(SS)], fill=(245, 95, 125, 255))

    # -------------------------------------------------------------
    # (128, 0): FRESH WATER STONE WELL (128x128)
    # -------------------------------------------------------------
    ox, oy = C, 0
    # Ground shadow
    d.ellipse([ox + int(SS * 20), oy + int(SS * 85), ox + int(SS * 108), oy + int(SS * 115)], fill=(0, 0, 0, 45))

    # Stone Well Base (Cylindrical masonry)
    well_bx0, well_by0 = ox + int(SS * 32), oy + int(SS * 58)
    well_bx1, well_by1 = ox + int(SS * 96), oy + int(SS * 98)
    d.rounded_rectangle([well_bx0, well_by0, well_bx1, well_by1], radius=int(SS * 6), fill=(125, 120, 115, 255), outline=(78, 74, 70, 255), width=int(SS * 1.5))
    # Stone texture lines on cylinder
    d.line([(well_bx0 + int(SS * 6), well_by0 + int(SS * 14)), (well_bx1 - int(SS * 6), well_by0 + int(SS * 14))], fill=(85, 80, 75, 180), width=int(SS * 1))
    # Water surface interior
    d.ellipse([well_bx0 + int(SS * 4), well_by0 + int(SS * 2), well_bx1 - int(SS * 4), well_by0 + int(SS * 16)], fill=(32, 85, 145, 255))

    # Wooden Support Posts & Crossbeam
    post_col = (112, 75, 42, 255)
    d.rectangle([ox + int(SS * 36), oy + int(SS * 28), ox + int(SS * 42), well_by0 + int(SS * 8)], fill=post_col)
    d.rectangle([ox + int(SS * 86), oy + int(SS * 28), ox + int(SS * 92), well_by0 + int(SS * 8)], fill=post_col)
    d.rectangle([ox + int(SS * 34), oy + int(SS * 28), ox + int(SS * 94), oy + int(SS * 34)], fill=(132, 90, 52, 255))

    # Hemp Rope Spindle & Hanging Bucket
    d.rectangle([ox + int(SS * 56), oy + int(SS * 34), ox + int(SS * 72), oy + int(SS * 42)], fill=(185, 155, 105, 255)) # Coiled rope
    d.line([(ox + int(SS * 64), oy + int(SS * 42)), (ox + int(SS * 64), oy + int(SS * 66))], fill=(165, 135, 90, 255), width=int(SS * 1.2)) # Rope down
    # Wooden Bucket
    bkt_x0, bkt_y0 = ox + int(SS * 56), oy + int(SS * 66)
    bkt_x1, bkt_y1 = ox + int(SS * 72), oy + int(SS * 80)
    d.rounded_rectangle([bkt_x0, bkt_y0, bkt_x1, bkt_y1], radius=int(SS * 2), fill=(145, 98, 56, 255), outline=(92, 58, 30, 255), width=int(SS * 1))

    # Well Roof Gable
    well_roof = [
        (ox + int(SS * 26), oy + int(SS * 30)),
        (ox + int(SS * 64), oy + int(SS * 8)),
        (ox + int(SS * 102), oy + int(SS * 30))
    ]
    d.polygon(well_roof, fill=(155, 68, 42, 255))
    d.line([well_roof[0], well_roof[1], well_roof[2]], fill=(188, 92, 60, 255), width=int(SS * 2))

    # -------------------------------------------------------------
    # (0, 128): BRASS-BOUND OAK SUPPLY CHEST (128x128)
    # -------------------------------------------------------------
    ox, oy = 0, C
    # Shadow
    d.ellipse([ox + int(SS * 24), oy + int(SS * 86), ox + int(SS * 104), oy + int(SS * 110)], fill=(0, 0, 0, 45))

    # Chest Body
    ch_x0, ch_y0 = ox + int(SS * 28), oy + int(SS * 46)
    ch_x1, ch_y1 = ox + int(SS * 100), oy + int(SS * 92)
    # Wood base
    d.rounded_rectangle([ch_x0, ch_y0, ch_x1, ch_y1], radius=int(SS * 5), fill=(142, 92, 50, 255), outline=(88, 52, 24, 255), width=int(SS * 1.5))

    # Rounded Chest Lid
    lid_y0, lid_y1 = ch_y0, ch_y0 + int(SS * 16)
    d.rounded_rectangle([ch_x0, lid_y0, ch_x1, lid_y1], radius=int(SS * 5), fill=(168, 112, 64, 255), outline=(88, 52, 24, 255), width=int(SS * 1.5))
    # Wood plank horizontal grain
    d.line([(ch_x0 + int(SS * 4), ch_y0 + int(SS * 26)), (ch_x1 - int(SS * 4), ch_y0 + int(SS * 26))], fill=(115, 72, 36, 180), width=int(SS * 1))

    # Brass / Gold Metal Bands
    brass_col = (225, 182, 65, 255)
    brass_dark = (165, 128, 38, 255)
    for bx in [ch_x0 + int(SS * 14), ch_x1 - int(SS * 18)]:
        d.rectangle([bx, ch_y0, bx + int(SS * 4), ch_y1], fill=brass_col, outline=brass_dark, width=int(SS * 0.8))
        # Rivets
        d.ellipse([bx + int(SS * 1), ch_y0 + int(SS * 6), bx + int(SS * 3), ch_y0 + int(SS * 8)], fill=(255, 235, 160, 255))
        d.ellipse([bx + int(SS * 1), ch_y1 - int(SS * 8), bx + int(SS * 3), ch_y1 - int(SS * 6)], fill=(255, 235, 160, 255))

    # Brass Keyhole Lock Plate
    lock_cx, lock_cy = (ch_x0 + ch_x1) // 2, lid_y1 + int(SS * 2)
    d.rounded_rectangle([lock_cx - int(SS * 6), lock_cy - int(SS * 6), lock_cx + int(SS * 6), lock_cy + int(SS * 6)], radius=int(SS * 2), fill=brass_col, outline=brass_dark, width=int(SS * 1))
    d.ellipse([lock_cx - int(SS * 1.5), lock_cy - int(SS * 3), lock_cx + int(SS * 1.5), lock_cy], fill=(62, 38, 18, 255))
    d.polygon([(lock_cx - int(SS * 1.5), lock_cy - int(SS * 1)), (lock_cx + int(SS * 1.5), lock_cy - int(SS * 1)), (lock_cx, lock_cy + int(SS * 3))], fill=(62, 38, 18, 255))

    # -------------------------------------------------------------
    # (128, 128): LUSH EVERGREEN PINE TREE (128x128)
    # -------------------------------------------------------------
    ox, oy = C, C
    # Ambient Ground Shadow
    d.ellipse([ox + int(SS * 36), oy + int(SS * 102), ox + int(SS * 92), oy + int(SS * 122)], fill=(0, 0, 0, 50))

    # Sturdy Pine Trunk
    trunk_x0, trunk_y0 = ox + int(SS * 56), oy + int(SS * 84)
    trunk_x1, trunk_y1 = ox + int(SS * 72), oy + int(SS * 112)
    d.rounded_rectangle([trunk_x0, trunk_y0, trunk_x1, trunk_y1], radius=int(SS * 3), fill=(102, 68, 40, 255), outline=(68, 42, 22, 255), width=int(SS * 1.2))

    # Layered Canopy Foliage (Bottom to Top)
    canopy_layers = [
        (ox + int(SS * 22), oy + int(SS * 70), ox + int(SS * 106), oy + int(SS * 96), (42, 102, 54)),
        (ox + int(SS * 28), oy + int(SS * 50), ox + int(SS * 100), oy + int(SS * 76), (48, 116, 60)),
        (ox + int(SS * 36), oy + int(SS * 32), ox + int(SS * 92), oy + int(SS * 56), (56, 132, 68)),
        (ox + int(SS * 44), oy + int(SS * 16), ox + int(SS * 84), oy + int(SS * 38), (65, 148, 76)),
        (ox + int(SS * 52), oy + int(SS * 4),  ox + int(SS * 76), oy + int(SS * 22), (75, 165, 85))
    ]

    for lx0, ly0, lx1, ly1, base_c in canopy_layers:
        mid_x = (lx0 + lx1) // 2
        # Base triangle
        d.polygon([mid_x, ly0, lx1, ly1, lx0, ly1], fill=base_c + (255,))
        # Sunlit left bevel
        d.polygon([mid_x, ly0, (mid_x + lx0)//2, ly1, lx0, ly1], fill=(base_c[0]+18, base_c[1]+18, base_c[2]+15, 255))
        # Shadowed right bevel
        d.polygon([mid_x, ly0, lx1, ly1, (mid_x + lx1)//2, ly1], fill=(base_c[0]-16, base_c[1]-16, base_c[2]-14, 255))
        # Needle fringe outline
        d.line([(lx0, ly1), (mid_x, ly0), (lx1, ly1)], fill=(base_c[0]+28, base_c[1]+30, base_c[2]+24, 200), width=int(SS * 1.2))

    save_ss_img(img, "assets/props/farm_props.png", 256, 256)

# ==============================================================================
# 3. HIGH-QUALITY PROTAGONIST SPRITESHEETS (192x192)
# ==============================================================================

def draw_adventurer_frame(d, cx, cy, S, skin, hair, outfit_top, outfit_bot, direction, frame, is_female=False):
    """
    Renders a clean, beautifully stylized 2D adventurer.
    Proportions: ~26 px high in a 32 px cell.
    Mature, detailed, expressive, no goofy cartoon eyes.
    """
    # Subtle walk bounce
    bob = int(math.sin(frame * math.pi / 3) * (S * 0.8)) if frame % 2 == 1 else 0
    arm_swing = int(math.sin(frame * math.pi / 3) * (S * 1.8))
    leg_swing = int(math.sin(frame * math.pi / 3) * (S * 2.2))

    # 1. Ground Shadow
    d.ellipse([cx - int(S * 6), cy + int(S * 10) + bob, cx + int(S * 6), cy + int(S * 13) + bob], fill=(0, 0, 0, 50))

    # 2. Boots & Legs
    boot_col = (42, 32, 24, 255)
    if direction in ("south", "north"):
        # Left leg & boot
        d.rounded_rectangle([cx - int(S * 4), cy + int(S * 4) + bob + leg_swing, cx - int(S * 1), cy + int(S * 10) + bob + leg_swing], radius=int(S * 1), fill=outfit_bot)
        d.rounded_rectangle([cx - int(S * 4.5), cy + int(S * 9) + bob + leg_swing, cx - int(S * 0.5), cy + int(S * 12) + bob + leg_swing], radius=int(S * 1), fill=boot_col)
        # Right leg & boot
        d.rounded_rectangle([cx + int(S * 1), cy + int(S * 4) + bob - leg_swing, cx + int(S * 4), cy + int(S * 10) + bob - leg_swing], radius=int(S * 1), fill=c_lerp(outfit_bot, (0,0,0,255), 0.15))
        d.rounded_rectangle([cx + int(S * 0.5), cy + int(S * 9) + bob - leg_swing, cx + int(S * 4.5), cy + int(S * 12) + bob - leg_swing], radius=int(S * 1), fill=boot_col)
    else:
        # Profile view legs
        d.rounded_rectangle([cx - int(S * 3), cy + int(S * 4) + bob, cx + int(S * 1), cy + int(S * 10) + bob], radius=int(S * 1), fill=outfit_bot)
        d.rounded_rectangle([cx - int(S * 3.5), cy + int(S * 9) + bob, cx + int(S * 1.5), cy + int(S * 12) + bob], radius=int(S * 1), fill=boot_col)

    # 3. Torso / Jacket / Tunic
    torso_y0 = cy - int(S * 5) + bob
    torso_y1 = cy + int(S * 5) + bob
    d.rounded_rectangle([cx - int(S * 5), torso_y0, cx + int(S * 5), torso_y1], radius=int(S * 2), fill=outfit_top, outline=c_lerp(outfit_top, (0,0,0,255), 0.3), width=max(1, int(S * 0.6)))

    # Utility Belt with Brass Buckle
    belt_y = torso_y1 - int(S * 2)
    d.rectangle([cx - int(S * 5), belt_y, cx + int(S * 5), belt_y + int(S * 1.8)], fill=(65, 45, 28, 255))
    if direction == "south":
        d.rectangle([cx - int(S * 1.5), belt_y, cx + int(S * 1.5), belt_y + int(S * 1.8)], fill=(225, 185, 75, 255))

    # Cross-body Harness / Satchel strap
    if direction != "north":
        d.line([(cx - int(S * 4), torso_y0 + int(S)), (cx + int(S * 3), belt_y)], fill=(75, 52, 32, 230), width=max(1, int(S * 0.8)))

    # 4. Arms & Hands
    arm_col = c_lerp(outfit_top, (0,0,0,255), 0.1)
    if direction in ("south", "north"):
        # Left arm
        d.rounded_rectangle([cx - int(S * 7.5), torso_y0 + int(S) + arm_swing, cx - int(S * 5), cy + int(S * 2) + arm_swing], radius=int(S * 1), fill=arm_col)
        d.ellipse([cx - int(S * 7.5), cy + int(S * 2) + arm_swing, cx - int(S * 5), cy + int(S * 4) + arm_swing], fill=skin)
        # Right arm
        d.rounded_rectangle([cx + int(S * 5), torso_y0 + int(S) - arm_swing, cx + int(S * 7.5), cy + int(S * 2) - arm_swing], radius=int(S * 1), fill=arm_col)
        d.ellipse([cx + int(S * 5), cy + int(S * 2) - arm_swing, cx + int(S * 7.5), cy + int(S * 4) - arm_swing], fill=skin)
    else:
        # Profile view
        d.rounded_rectangle([cx - int(S * 6), torso_y0 + int(S) + arm_swing, cx - int(S * 3.5), cy + int(S * 2) + arm_swing], radius=int(S * 1), fill=arm_col)
        d.ellipse([cx - int(S * 6), cy + int(S * 2) + arm_swing, cx - int(S * 3.5), cy + int(S * 4) + arm_swing], fill=skin)

    # 5. Neck
    d.rectangle([cx - int(S * 1.8), torso_y0 - int(S * 2), cx + int(S * 1.8), torso_y0], fill=skin)

    # 6. Head
    head_y0 = torso_y0 - int(S * 10)
    head_y1 = torso_y0 - int(S * 1.5)
    head_x0 = cx - int(S * 4.5)
    head_x1 = cx + int(S * 4.5)
    d.rounded_rectangle([head_x0, head_y0, head_x1, head_y1], radius=int(S * 2.5), fill=skin, outline=c_lerp(skin, (0,0,0,255), 0.25), width=max(1, int(S * 0.6)))

    # 7. Hair & Face Features
    hair_highlight = c_lerp(hair, (255, 255, 255, 255), 0.2)
    hair_dark = c_lerp(hair, (0, 0, 0, 255), 0.25)

    if direction == "south":
        # Hair crown & styled bangs
        d.rounded_rectangle([head_x0 - int(S * 0.5), head_y0 - int(S * 0.8), head_x1 + int(S * 0.5), head_y0 + int(S * 4.5)], radius=int(S * 2.5), fill=hair)
        # Hair crown highlight
        d.line([(head_x0 + int(S * 2), head_y0 + int(S * 1.2)), (head_x1 - int(S * 2), head_y0 + int(S * 1.2))], fill=hair_highlight, width=max(1, int(S * 0.8)))

        if is_female: # Archi's side locks framing face
            d.rounded_rectangle([head_x0 - int(S * 0.8), head_y0 + int(S * 2), head_x0 + int(S * 1.5), head_y1 + int(S * 2)], radius=int(S * 1), fill=hair)
            d.rounded_rectangle([head_x1 - int(S * 1.5), head_y0 + int(S * 2), head_x1 + int(S * 0.8), head_y1 + int(S * 2)], radius=int(S * 1), fill=hair)

        # Expressive, calm stylized eyes (NOT giant white googlies)
        eye_y = head_y0 + int(S * 5.2)
        eye_col = (42, 38, 35, 255)
        # Left eye
        d.rectangle([cx - int(S * 3.2), eye_y, cx - int(S * 1.5), eye_y + int(S * 1.8)], fill=eye_col)
        d.point([cx - int(S * 2.8), eye_y + int(S * 0.5)], fill=(255, 255, 255, 220)) # Catchlight
        # Right eye
        d.rectangle([cx + int(S * 1.5), eye_y, cx + int(S * 3.2), eye_y + int(S * 1.8)], fill=eye_col)
        d.point([cx + int(S * 1.9), eye_y + int(S * 0.5)], fill=(255, 255, 220, 220)) # Catchlight

        # Subtle eyebrows
        d.line([(cx - int(S * 3.2), eye_y - int(S * 1)), (cx - int(S * 1.5), eye_y - int(S * 0.8))], fill=hair_dark, width=max(1, int(S * 0.6)))
        d.line([(cx + int(S * 1.5), eye_y - int(S * 0.8)), (cx + int(S * 3.2), eye_y - int(S * 1))], fill=hair_dark, width=max(1, int(S * 0.6)))

        # Soft mouth line
        d.line([(cx - int(S * 1.2), eye_y + int(S * 3.2)), (cx + int(S * 1.2), eye_y + int(S * 3.2))], fill=(175, 115, 95, 255), width=max(1, int(S * 0.6)))

    elif direction in ("west", "east"):
        # Profile view hair
        d.rounded_rectangle([head_x0 - int(S), head_y0 - int(S), head_x1 + int(S), head_y0 + int(S * 6)], radius=int(S * 2.5), fill=hair)
        # Single profile eye
        eye_y = head_y0 + int(S * 5.2)
        eye_x = cx - int(S * 2.5) if direction == "west" else cx + int(S * 1.5)
        d.rectangle([eye_x, eye_y, eye_x + int(S * 1.5), eye_y + int(S * 1.8)], fill=(42, 38, 35, 255))
        d.point([eye_x + int(S * 0.4), eye_y + int(S * 0.4)], fill=(255, 255, 255, 220))

    elif direction == "north":
        # Back of head full hair
        d.rounded_rectangle([head_x0 - int(S * 0.8), head_y0 - int(S * 0.8), head_x1 + int(S * 0.8), head_y1 + (int(S * 3) if is_female else int(S * 1))], radius=int(S * 2.5), fill=hair)
        d.line([(head_x0 + int(S * 2), head_y0 + int(S * 1.5)), (head_x1 - int(S * 2), head_y0 + int(S * 1.5))], fill=hair_highlight, width=max(1, int(S * 0.8)))

def render_characters():
    print("--- Rendering Master Protagonists & Enemies (192x192) ---")
    F_W, F_H = 32, 32
    dirs = ["south", "west", "east", "north"]

    # 1. ARCHI (Auburn hair, Emerald Tunic, Leather Utility)
    archi_img = new_ss_img(192, 192, (0, 0, 0, 0))
    d_archi = ImageDraw.Draw(archi_img)
    for di, dir_name in enumerate(dirs):
        for fi in range(6):
            cx = int((fi * F_W + F_W // 2) * SS)
            cy = int((di * F_H + F_H // 2) * SS)
            draw_adventurer_frame(
                d_archi, cx, cy, SS,
                skin=(252, 222, 196, 255),
                hair=(145, 65, 36, 255),
                outfit_top=(45, 108, 62, 255),   # Forest emerald tunic
                outfit_bot=(68, 55, 42, 255),    # Sturdy travel breeches
                direction=dir_name, frame=fi, is_female=True
            )
    save_ss_img(archi_img, "assets/characters/archi/archi_spritesheet.png", 192, 192)

    # 2. DANISH (Dark hair, Charcoal Scavenger Jacket, Brass Buckle)
    danish_img = new_ss_img(192, 192, (0, 0, 0, 0))
    d_danish = ImageDraw.Draw(danish_img)
    for di, dir_name in enumerate(dirs):
        for fi in range(6):
            cx = int((fi * F_W + F_W // 2) * SS)
            cy = int((di * F_H + F_H // 2) * SS)
            draw_adventurer_frame(
                d_danish, cx, cy, SS,
                skin=(232, 198, 172, 255),
                hair=(28, 30, 36, 255),
                outfit_top=(68, 62, 58, 255),    # Rugged slate-brown leather jacket
                outfit_bot=(48, 44, 42, 255),    # Dark work trousers
                direction=dir_name, frame=fi, is_female=False
            )
    save_ss_img(danish_img, "assets/characters/danish/danish_spritesheet.png", 192, 192)

    # 3. DRIFTER INFECTED
    drifter_img = new_ss_img(192, 192, (0, 0, 0, 0))
    d_drifter = ImageDraw.Draw(drifter_img)
    for di, dir_name in enumerate(dirs):
        for fi in range(6):
            cx = int((fi * F_W + F_W // 2) * SS)
            cy = int((di * F_H + F_H // 2) * SS)
            draw_adventurer_frame(
                d_drifter, cx, cy, SS,
                skin=(152, 178, 148, 255),
                hair=(45, 42, 38, 255),
                outfit_top=(72, 85, 68, 255),
                outfit_bot=(52, 60, 48, 255),
                direction=dir_name, frame=fi, is_female=False
            )
    save_ss_img(drifter_img, "assets/characters/infected/drifter_spritesheet.png", 192, 192)

    # 4. SPRINTER INFECTED
    sprinter_img = new_ss_img(192, 192, (0, 0, 0, 0))
    d_sprinter = ImageDraw.Draw(sprinter_img)
    for di, dir_name in enumerate(dirs):
        for fi in range(6):
            cx = int((fi * F_W + F_W // 2) * SS)
            cy = int((di * F_H + F_H // 2) * SS)
            draw_adventurer_frame(
                d_sprinter, cx, cy, SS,
                skin=(138, 168, 135, 255),
                hair=(32, 28, 24, 255),
                outfit_top=(55, 72, 50, 255),
                outfit_bot=(42, 52, 38, 255),
                direction=dir_name, frame=fi, is_female=False
            )
    save_ss_img(sprinter_img, "assets/characters/infected/sprinter_spritesheet.png", 192, 192)

# ==============================================================================
# 4. NEOMORPHIC UI PORTRAITS (64x64)
# ==============================================================================

def render_portrait(name, skin, hair, tunic_col, is_female=False):
    img = new_ss_img(64, 64, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    S = SS

    # Neomorphic Card Background
    card_xy = [int(S * 2), int(S * 2), int(S * 62), int(S * 62)]
    d.rounded_rectangle(card_xy, radius=int(S * 10), fill=(26, 32, 44, 255), outline=(58, 72, 95, 220), width=int(S * 1.2))

    # Inner recessed avatar circle
    av_cx, av_cy, av_r = int(S * 32), int(S * 33), int(S * 23)
    d.ellipse([av_cx - av_r, av_cy - av_r, av_cx + av_r, av_cy + av_r], fill=(36, 45, 62, 255), outline=(20, 24, 34, 255), width=int(S * 1))

    # Shoulders / Outfit
    d.ellipse([av_cx - int(S * 20), av_cy + int(S * 8), av_cx + int(S * 20), av_cy + int(S * 35)], fill=tunic_col)
    # Neck
    d.rectangle([av_cx - int(S * 5), av_cy - int(S * 2), av_cx + int(S * 5), av_cy + int(S * 10)], fill=skin)

    # Face Oval
    face_r_x, face_r_y = int(S * 11), int(S * 13)
    d.ellipse([av_cx - face_r_x, av_cy - int(S * 14), av_cx + face_r_x, av_cy + int(S * 6)], fill=skin)

    # Hair
    d.chord([av_cx - int(S * 13), av_cy - int(S * 18), av_cx + int(S * 13), av_cy + int(S * 4)], 180, 0, fill=hair)
    if is_female: # Locks framing face
        d.rounded_rectangle([av_cx - int(S * 13), av_cy - int(S * 6), av_cx - int(S * 8), av_cy + int(S * 12)], radius=int(S * 2), fill=hair)
        d.rounded_rectangle([av_cx + int(S * 8), av_cy - int(S * 6), av_cx + int(S * 13), av_cy + int(S * 12)], radius=int(S * 2), fill=hair)

    # Eyes & Eyebrows
    eye_y = av_cy - int(S * 4)
    # Left eye
    d.ellipse([av_cx - int(S * 7), eye_y, av_cx - int(S * 3), eye_y + int(S * 3)], fill=(40, 36, 32, 255))
    d.point([av_cx - int(S * 5.5), eye_y + int(S * 0.8)], fill=(255, 255, 255, 255))
    # Right eye
    d.ellipse([av_cx + int(S * 3), eye_y, av_cx + int(S * 7), eye_y + int(S * 3)], fill=(40, 36, 32, 255))
    d.point([av_cx + int(S * 4.5), eye_y + int(S * 0.8)], fill=(255, 255, 255, 255))

    # Nose & Calm Smile
    d.line([(av_cx, eye_y + int(S * 2)), (av_cx, eye_y + int(S * 4.5))], fill=(210, 155, 125, 255), width=max(1, int(S * 0.6)))
    d.arc([av_cx - int(S * 3.5), eye_y + int(S * 4), av_cx + int(S * 3.5), eye_y + int(S * 7)], 10, 170, fill=(185, 110, 95, 255), width=max(1, int(S * 0.8)))

    # Bevel Rim Highlight (Top-left Neomorphic Glow)
    d.arc(card_xy, 200, 310, fill=(95, 135, 195, 180), width=int(S * 1.2))

    save_ss_img(img, f"assets/ui/portrait_{name}.png", 64, 64)

def render_all_portraits():
    print("--- Rendering Neomorphic Portraits (64x64) ---")
    render_portrait("archi", (252, 222, 196, 255), (145, 65, 36, 255), (45, 108, 62, 255), is_female=True)
    render_portrait("danish", (232, 198, 172, 255), (28, 30, 36, 255), (68, 62, 58, 255), is_female=False)
    render_portrait("elena", (248, 218, 192, 255), (85, 52, 32, 255), (185, 218, 238, 255), is_female=True)
    render_portrait("marcus", (215, 180, 152, 255), (25, 22, 18, 255), (82, 70, 58, 255), is_female=False)
    render_portrait("thomas", (235, 205, 175, 255), (115, 95, 75, 255), (105, 135, 88, 255), is_female=False)

# ==============================================================================
# 5. GARDEN CROPS (128x96)
# ==============================================================================

def render_crops():
    print("--- Rendering Garden Crops (128x96) ---")
    img = new_ss_img(128, 96, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    S = SS
    cell_w, cell_h = 32 * S, 32 * S

    crops = [
        ("Turnip", (215, 72, 72, 255)),
        ("Carrot", (235, 115, 38, 255)),
        ("Potato", (192, 158, 85, 255))
    ]

    for ri, (crop_name, veg_col) in enumerate(crops):
        for stage in range(4): # 0: seed, 1: sprout, 2: growing, 3: mature
            cx = stage * cell_w + cell_w // 2
            cy = ri * cell_h + cell_h // 2
            # Soil mound
            d.ellipse([cx - int(S * 10), cy + int(S * 4), cx + int(S * 10), cy + int(S * 10)], fill=(112, 75, 42, 255))

            if stage == 0:
                # Tiny green sprout tip
                d.line([(cx, cy + int(S * 5)), (cx, cy + int(S * 1))], fill=(85, 152, 65, 255), width=int(S * 1.2))
                d.ellipse([cx - int(S * 1.5), cy, cx + int(S * 1.5), cy + int(S * 3)], fill=(105, 178, 75, 255))
            elif stage == 1:
                # Young shoot with 2 leaves
                d.line([(cx, cy + int(S * 5)), (cx, cy - int(S * 3))], fill=(75, 142, 58, 255), width=int(S * 1.5))
                d.ellipse([cx - int(S * 4), cy - int(S * 4), cx, cy], fill=(95, 172, 68, 255))
                d.ellipse([cx, cy - int(S * 4), cx + int(S * 4), cy], fill=(95, 172, 68, 255))
            elif stage == 2:
                # Bushy plant
                d.line([(cx, cy + int(S * 5)), (cx, cy - int(S * 6))], fill=(65, 128, 48, 255), width=int(S * 2))
                d.ellipse([cx - int(S * 7), cy - int(S * 7), cx + int(S * 7), cy - int(S * 1)], fill=(85, 162, 62, 255))
                d.ellipse([cx - int(S * 5), cy - int(S * 10), cx + int(S * 5), cy - int(S * 4)], fill=(105, 185, 75, 255))
            elif stage == 3:
                # Fully ripe vegetable protruding from soil
                d.ellipse([cx - int(S * 6), cy - int(S * 3), cx + int(S * 6), cy + int(S * 5)], fill=veg_col)
                # Highlight on vegetable
                d.ellipse([cx - int(S * 4), cy - int(S * 2), cx - int(S * 1), cy + int(S * 1)], fill=(255, 255, 255, 120))
                # Lush green leafy top
                d.ellipse([cx - int(S * 8), cy - int(S * 9), cx + int(S * 8), cy - int(S * 2)], fill=(75, 155, 55, 255))

    save_ss_img(img, "assets/props/crops.png", 128, 96)

# ==============================================================================
# MAIN ENTRY
# ==============================================================================
if __name__ == "__main__":
    os.chdir(r"C:\Users\abdul\OneDrive\Documents\rpgm games")
    print("=" * 60)
    print("  EVERGREEN: AFTER THE FALL - MASTER ART PIPELINE")
    print("=" * 60)

    render_tileset()
    render_props()
    render_characters()
    render_all_portraits()
    render_crops()

    print("=" * 60)
    print("  ALL MASTER ASSETS GENERATED SUCCESSFULLY!")
    print("=" * 60)
