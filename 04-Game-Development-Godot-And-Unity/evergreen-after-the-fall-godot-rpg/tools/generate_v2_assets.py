"""
Evergreen: After the Fall — V2 Asset Generator
Smooth 2D Illustrated style - modern indie game look
No pixel art — smooth gradients, anti-aliased shapes, illustrated detail
"""

from PIL import Image, ImageDraw, ImageFilter, ImageFont
import math
import os
import random

SCALE = 4  # 4x supersampling
TS = 32 * SCALE  # Tile size at 4x
random.seed(42)

def new_canvas(w, h, bg=(0, 0, 0, 0)):
    return Image.new("RGBA", (w * SCALE, h * SCALE), bg)

def save(img, path, final_w, final_h):
    out = img.resize((final_w, final_h), Image.Resampling.LANCZOS)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    out.save(path)
    print(f"Saved: {path}")

def lerp_color(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(len(c1)))

def draw_gradient_rect(draw, x0, y0, x1, y1, top_color, bot_color, steps=None):
    if steps is None:
        steps = y1 - y0
    for i in range(steps):
        t = i / max(1, steps - 1)
        c = lerp_color(top_color, bot_color, t)
        yy = y0 + int(i * (y1 - y0) / steps)
        yy2 = y0 + int((i + 1) * (y1 - y0) / steps)
        draw.rectangle([x0, yy, x1, yy2], fill=c)

def rounded_rect(draw, x0, y0, x1, y1, r, fill, outline=None, outline_width=2):
    draw.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=fill, outline=outline, width=outline_width)

# ─── TILESET ───────────────────────────────────────────────────────────────────
def generate_tileset():
    """
    12 tiles at 32x32, arranged as 256x128 (8 tiles wide, 2 rows of 4... but we do 256x128 for compatibility)
    Layout: 8 tiles row 0, 4 tiles row 1
    0=grass, 1=flower-grass, 2=dry-soil, 3=wet-soil, 4=cobblestone, 5=dirt-road, 6=water, 7=wood
    8=sand, 9=concrete, 10=clinic, 11=ballast
    """
    W, H = 256, 128
    img = new_canvas(W, H, (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    s = SCALE

    def tile(tx, ty):
        return (tx * 32 * s, ty * 32 * s, (tx + 1) * 32 * s - 1, (ty + 1) * 32 * s - 1)

    def draw_tile_bg(tx, ty, top_c, bot_c):
        x0, y0, x1, y1 = tile(tx, ty)
        draw_gradient_rect(d, x0, y0, x1, y1, top_c, bot_c)

    # TILE 0 — Lush Grass
    x0, y0, x1, y1 = tile(0, 0)
    draw_gradient_rect(d, x0, y0, x1, y1, (78, 148, 68, 255), (52, 110, 48, 255))
    # Grass blades
    for _ in range(18):
        gx = random.randint(x0 + 2, x1 - 2)
        gy = random.randint(y0 + 4, y1 - 2)
        bh = random.randint(4, 10)
        c = (60 + random.randint(-10, 20), 140 + random.randint(-20, 20), 55 + random.randint(-10, 10), 255)
        d.line([(gx, gy), (gx + random.randint(-2, 2), gy - bh)], fill=c, width=2)

    # TILE 1 — Flower Grass
    x0, y0, x1, y1 = tile(1, 0)
    draw_gradient_rect(d, x0, y0, x1, y1, (82, 155, 70, 255), (55, 115, 50, 255))
    for _ in range(14):
        gx = random.randint(x0 + 2, x1 - 2)
        gy = random.randint(y0 + 4, y1 - 2)
        bh = random.randint(4, 8)
        d.line([(gx, gy), (gx, gy - bh)], fill=(50, 120, 45, 255), width=2)
    flower_colors = [(255, 220, 60, 255), (255, 150, 180, 255), (200, 160, 255, 255), (255, 255, 255, 255)]
    for _ in range(6):
        fx = random.randint(x0 + 4, x1 - 4)
        fy = random.randint(y0 + 4, y1 - 4)
        fc = random.choice(flower_colors)
        d.ellipse([fx - 4, fy - 4, fx + 4, fy + 4], fill=fc)
        d.ellipse([fx - 2, fy - 2, fx + 2, fy + 2], fill=(255, 240, 200, 255))

    # TILE 2 — Dry Soil
    x0, y0, x1, y1 = tile(2, 0)
    draw_gradient_rect(d, x0, y0, x1, y1, (165, 115, 72, 255), (135, 90, 55, 255))
    for _ in range(10):
        cx = random.randint(x0 + 4, x1 - 4)
        cy = random.randint(y0 + 4, y1 - 4)
        d.ellipse([cx - 3, cy - 2, cx + 3, cy + 2], fill=(120, 78, 44, 255))

    # TILE 3 — Wet Soil
    x0, y0, x1, y1 = tile(3, 0)
    draw_gradient_rect(d, x0, y0, x1, y1, (100, 72, 44, 255), (75, 50, 30, 255))
    # Furrow lines
    for row in range(3):
        fy = y0 + (row + 1) * (y1 - y0) // 4
        d.line([(x0 + 4, fy), (x1 - 4, fy)], fill=(55, 35, 18, 255), width=3)
    # Moisture sheen
    for _ in range(6):
        mx = random.randint(x0 + 2, x1 - 2)
        my = random.randint(y0 + 4, y1 - 4)
        d.ellipse([mx - 3, my - 2, mx + 3, my + 2], fill=(80, 110, 140, 100))

    # TILE 4 — Cobblestone
    x0, y0, x1, y1 = tile(4, 0)
    draw_gradient_rect(d, x0, y0, x1, y1, (100, 100, 110, 255), (75, 75, 85, 255))
    # Cobble pattern
    stones = [
        (0, 0, 14, 10), (16, 0, 30, 10), (8, 11, 24, 21), (0, 12, 7, 21), (25, 12, 30, 21),
        (4, 22, 18, 30), (20, 22, 30, 30)
    ]
    for sx, sy, ex, ey in stones:
        cx, cy = x0 + sx * s // 2, y0 + sy * s // 2
        cex, cey = x0 + ex * s // 2, y0 + ey * s // 2
        sc = (90 + random.randint(-8, 8), 90 + random.randint(-8, 8), 100 + random.randint(-8, 8), 255)
        rounded_rect(d, cx + 2, cy + 2, cex - 2, cey - 2, 4 * s // 4, sc, (60, 60, 68, 255), 2)

    # TILE 5 — Dirt Road
    x0, y0, x1, y1 = tile(5, 0)
    draw_gradient_rect(d, x0, y0, x1, y1, (145, 110, 72, 255), (125, 92, 58, 255))
    for _ in range(12):
        px = random.randint(x0 + 2, x1 - 2)
        py = random.randint(y0 + 2, y1 - 2)
        d.ellipse([px - 2, py - 1, px + 2, py + 1], fill=(110, 78, 48, 255))
    # Tire tracks / ruts
    track_y = (y0 + y1) // 2
    d.line([(x0 + 4, track_y - 8), (x1 - 4, track_y - 8)], fill=(105, 72, 42, 255), width=4)
    d.line([(x0 + 4, track_y + 8), (x1 - 4, track_y + 8)], fill=(105, 72, 42, 255), width=4)

    # TILE 6 — Water
    x0, y0, x1, y1 = tile(6, 0)
    draw_gradient_rect(d, x0, y0, x1, y1, (68, 140, 210, 255), (40, 100, 170, 255))
    # Shimmer highlights
    for i in range(4):
        wy = y0 + (i + 1) * (y1 - y0) // 5
        wave_alpha = 180 - i * 20
        d.line([(x0 + 4 + i * 8, wy), (x0 + 24 + i * 4, wy)], fill=(180, 220, 255, wave_alpha), width=3)
    # Sparkle
    for _ in range(4):
        sx2 = random.randint(x0 + 4, x1 - 4)
        sy2 = random.randint(y0 + 4, y1 - 4)
        d.ellipse([sx2 - 3, sy2 - 3, sx2 + 3, sy2 + 3], fill=(220, 240, 255, 150))

    # TILE 7 — Wood Floor
    x0, y0, x1, y1 = tile(7, 0)
    draw_gradient_rect(d, x0, y0, x1, y1, (165, 115, 68, 255), (140, 92, 50, 255))
    # Planks
    plank_w = (x1 - x0) // 3
    for p in range(4):
        px = x0 + p * plank_w
        d.line([(px, y0 + 4), (px, y1 - 4)], fill=(120, 78, 38, 200), width=2)
    # Wood grain
    for _ in range(6):
        gx1 = random.randint(x0 + 4, x1 - 20)
        gy1 = random.randint(y0 + 4, y1 - 4)
        d.line([(gx1, gy1), (gx1 + random.randint(8, 18), gy1)], fill=(120, 72, 32, 120), width=2)

    # TILE 8 — Sand (row 1, tile 0)
    x0, y0, x1, y1 = tile(0, 1)
    draw_gradient_rect(d, x0, y0, x1, y1, (220, 198, 148, 255), (200, 174, 120, 255))
    for _ in range(14):
        sx2, sy2 = random.randint(x0 + 2, x1 - 2), random.randint(y0 + 2, y1 - 2)
        d.ellipse([sx2 - 2, sy2 - 1, sx2 + 2, sy2 + 1], fill=(180, 155, 100, 180))

    # TILE 9 — Concrete/Stone Plaza
    x0, y0, x1, y1 = tile(1, 1)
    draw_gradient_rect(d, x0, y0, x1, y1, (148, 148, 155, 255), (120, 120, 128, 255))
    # Grid lines
    seg = (x1 - x0) // 2
    d.line([(x0 + seg, y0 + 4), (x0 + seg, y1 - 4)], fill=(100, 100, 108, 180), width=2)
    d.line([(x0 + 4, y0 + seg), (x1 - 4, y0 + seg)], fill=(100, 100, 108, 180), width=2)
    # Slight specular
    d.ellipse([x0 + 8, y0 + 8, x0 + 20, y0 + 20], fill=(168, 168, 175, 100))

    # TILE 10 — Clinic Floor
    x0, y0, x1, y1 = tile(2, 1)
    draw_gradient_rect(d, x0, y0, x1, y1, (218, 230, 240, 255), (195, 210, 225, 255))
    # Tile grout lines
    seg = (x1 - x0) // 2
    d.line([(x0 + seg, y0 + 2), (x0 + seg, y1 - 2)], fill=(175, 190, 210, 200), width=2)
    d.line([(x0 + 2, y0 + seg), (x1 - 2, y0 + seg)], fill=(175, 190, 210, 200), width=2)

    # TILE 11 — Dark Railway Ballast
    x0, y0, x1, y1 = tile(3, 1)
    draw_gradient_rect(d, x0, y0, x1, y1, (58, 60, 65, 255), (38, 40, 45, 255))
    for _ in range(16):
        bx = random.randint(x0 + 2, x1 - 2)
        by = random.randint(y0 + 2, y1 - 2)
        bc = random.randint(50, 80)
        d.ellipse([bx - 3, by - 2, bx + 3, by + 2], fill=(bc, bc, bc + 5, 255))

    # Apply slight blur for smooth look
    img = img.filter(ImageFilter.GaussianBlur(radius=0.5))
    save(img, r"assets\tilesets\farm_tiles.png", W, H)

# ─── CHARACTERS ────────────────────────────────────────────────────────────────
def draw_character_frame(draw, cx, cy, fs, skin, hair_c, shirt_c, pants_c, direction, frame, char_type="human"):
    """Draw a smooth illustrated character frame centered at (cx, cy), frame size fs"""
    s = fs // 32  # scale factor
    r = 2 * s  # base radius

    # Direction offsets for walking bob
    bob = int(math.sin(frame * math.pi / 3) * 1.5 * s) if frame % 2 == 1 else 0

    # === SHADOW ===
    shadow_y = cy + 10 * s + bob
    d_ellipse = draw.ellipse
    d_ellipse([cx - 8 * s, shadow_y - 2 * s, cx + 8 * s, shadow_y + 2 * s],
              fill=(0, 0, 0, 60))

    if char_type == "drifter":
        draw_drifter(draw, cx, cy + bob, s, direction)
        return
    if char_type == "sprinter":
        draw_sprinter(draw, cx, cy + bob, s, direction)
        return

    # === LEGS ===
    leg_spread = int(math.sin(frame * math.pi / 3) * 2 * s) if direction in ["south", "north"] else 0
    # Left leg
    draw.rounded_rectangle([cx - 5 * s + leg_spread, cy + 3 * s, cx - 1 * s + leg_spread, cy + 10 * s],
                           radius=r, fill=pants_c)
    # Right leg
    draw.rounded_rectangle([cx + 1 * s - leg_spread, cy + 3 * s, cx + 5 * s - leg_spread, cy + 10 * s],
                           radius=r, fill=lerp_color(pants_c, (0,0,0,255), 0.15))

    # Shoes
    shoe_c = (40, 30, 20, 255)
    draw.rounded_rectangle([cx - 6 * s + leg_spread, cy + 9 * s, cx + 0 * s + leg_spread, cy + 12 * s],
                           radius=r, fill=shoe_c)
    draw.rounded_rectangle([cx + 0 * s - leg_spread, cy + 9 * s, cx + 6 * s - leg_spread, cy + 12 * s],
                           radius=r, fill=lerp_color(shoe_c, (20,15,10,255), 0.3))

    # === BODY ===
    # Shirt with gradient
    bx0, by0, bx1, by1 = cx - 7 * s, cy - 6 * s, cx + 7 * s, cy + 4 * s
    draw.rounded_rectangle([bx0, by0, bx1, by1], radius=r * 2, fill=shirt_c)
    # Shirt highlight
    draw.rounded_rectangle([bx0 + 2 * s, by0 + 2 * s, bx0 + 5 * s, by0 + 6 * s],
                           radius=r, fill=lerp_color(shirt_c, (255, 255, 255, 255), 0.3))

    # === ARMS ===
    arm_swing = int(math.sin(frame * math.pi / 3) * 2 * s)
    # Left arm
    draw.rounded_rectangle([cx - 10 * s, cy - 5 * s + arm_swing, cx - 7 * s, cy + 2 * s + arm_swing],
                           radius=r, fill=lerp_color(shirt_c, (0,0,0,255), 0.1))
    # Right arm
    draw.rounded_rectangle([cx + 7 * s, cy - 5 * s - arm_swing, cx + 10 * s, cy + 2 * s - arm_swing],
                           radius=r, fill=lerp_color(shirt_c, (0,0,0,255), 0.2))

    # === HANDS ===
    draw.ellipse([cx - 11 * s, cy + 1 * s + arm_swing, cx - 8 * s, cy + 4 * s + arm_swing], fill=skin)
    draw.ellipse([cx + 8 * s, cy + 1 * s - arm_swing, cx + 11 * s, cy + 4 * s - arm_swing], fill=skin)

    # === NECK ===
    draw.rounded_rectangle([cx - 2 * s, cy - 8 * s, cx + 2 * s, cy - 5 * s], radius=r, fill=skin)

    # === HEAD ===
    hx0, hy0, hx1, hy1 = cx - 7 * s, cy - 18 * s, cx + 7 * s, cy - 7 * s
    draw.rounded_rectangle([hx0, hy0, hx1, hy1], radius=r * 3, fill=skin)
    # Head highlight
    draw.ellipse([hx0 + 3 * s, hy0 + 2 * s, hx0 + 7 * s, hy0 + 6 * s],
                fill=lerp_color(skin, (255, 255, 255, 255), 0.3))

    # === EYES ===
    if direction != "north":
        eye_y = cy - 14 * s
        # Whites
        draw.ellipse([cx - 5 * s, eye_y - 2 * s, cx - 2 * s, eye_y + 2 * s], fill=(255, 255, 255, 255))
        draw.ellipse([cx + 2 * s, eye_y - 2 * s, cx + 5 * s, eye_y + 2 * s], fill=(255, 255, 255, 255))
        # Pupils
        draw.ellipse([cx - 4 * s, eye_y - 1 * s, cx - 3 * s, eye_y + 1 * s], fill=(30, 30, 30, 255))
        draw.ellipse([cx + 3 * s, eye_y - 1 * s, cx + 4 * s, eye_y + 1 * s], fill=(30, 30, 30, 255))
        # Eyebrows
        draw.line([(cx - 5 * s, eye_y - 4 * s), (cx - 2 * s, eye_y - 3 * s)], fill=hair_c, width=2 * s)
        draw.line([(cx + 2 * s, eye_y - 3 * s), (cx + 5 * s, eye_y - 4 * s)], fill=hair_c, width=2 * s)
        # Mouth
        if direction == "south":
            draw.arc([cx - 3 * s, cy - 11 * s, cx + 3 * s, cy - 8 * s], 0, 180, fill=(180, 100, 90, 255), width=s * 2)

    # === HAIR ===
    draw.rounded_rectangle([hx0, hy0, hx1, hy0 + 5 * s], radius=r * 3, fill=hair_c)
    # Hair strand detail
    draw.line([(cx - 6 * s, hy0 + 2 * s), (cx - 8 * s, hy0 - 2 * s)], fill=hair_c, width=2 * s)
    draw.line([(cx + 6 * s, hy0 + 2 * s), (cx + 8 * s, hy0 - 2 * s)], fill=hair_c, width=2 * s)
    draw.line([(cx, hy0 + s), (cx, hy0 - 2 * s)], fill=lerp_color(hair_c, (255,255,255,255), 0.2), width=2 * s)


def draw_drifter(draw, cx, cy, s, direction):
    """Zombie drifter — tattered green-grey clothes, pale skin, lumbering"""
    skin = (160, 185, 155, 255)
    rot_c = (80, 100, 75, 255)
    # Legs uneven
    draw.rounded_rectangle([cx - 5 * s, cy + 2 * s, cx - 1 * s, cy + 10 * s], radius=s, fill=(55, 70, 50, 255))
    draw.rounded_rectangle([cx + 2 * s, cy + 3 * s, cx + 5 * s, cy + 9 * s], radius=s, fill=(50, 65, 45, 255))
    # Body - ragged
    draw.rounded_rectangle([cx - 6 * s, cy - 7 * s, cx + 6 * s, cy + 3 * s], radius=s * 2, fill=rot_c)
    # Arms out stretched (zombie pose)
    draw.rounded_rectangle([cx - 12 * s, cy - 6 * s, cx - 6 * s, cy - 2 * s], radius=s, fill=rot_c)
    draw.rounded_rectangle([cx + 6 * s, cy - 6 * s, cx + 12 * s, cy - 2 * s], radius=s, fill=rot_c)
    # Head
    draw.rounded_rectangle([cx - 6 * s, cy - 18 * s, cx + 6 * s, cy - 8 * s], radius=s * 2, fill=skin)
    if direction != "north":
        # Zombie eyes — glowing red
        draw.ellipse([cx - 5 * s, cy - 15 * s, cx - 2 * s, cy - 12 * s], fill=(220, 60, 60, 255))
        draw.ellipse([cx + 2 * s, cy - 15 * s, cx + 5 * s, cy - 12 * s], fill=(220, 60, 60, 255))
        # Grimace
        draw.line([(cx - 3 * s, cy - 10 * s), (cx - s, cy - 11 * s), (cx + s, cy - 10 * s), (cx + 3 * s, cy - 11 * s)],
                 fill=(100, 50, 50, 255), width=s * 2)
    # Dark hair
    draw.rounded_rectangle([cx - 6 * s, cy - 18 * s, cx + 6 * s, cy - 15 * s], radius=s * 2, fill=(35, 30, 25, 255))


def draw_sprinter(draw, cx, cy, s, direction):
    """Zombie sprinter — lean, speed-runner zombie pose"""
    skin = (145, 170, 138, 255)
    # Legs in running position
    draw.rounded_rectangle([cx - 6 * s, cy + 1 * s, cx - 2 * s, cy + 9 * s], radius=s, fill=(40, 55, 35, 255))
    draw.rounded_rectangle([cx + 2 * s, cy + 3 * s, cx + 7 * s, cy + 10 * s], radius=s, fill=(40, 55, 35, 255))
    # Lean forward body
    draw.rounded_rectangle([cx - 5 * s, cy - 8 * s, cx + 5 * s, cy + 2 * s], radius=s * 2, fill=(55, 80, 48, 255))
    # Arms trailing back
    draw.rounded_rectangle([cx - 10 * s, cy - 4 * s, cx - 5 * s, cy - 1 * s], radius=s, fill=(55, 80, 48, 255))
    draw.rounded_rectangle([cx + 5 * s, cy - 2 * s, cx + 10 * s, cy + 1 * s], radius=s, fill=(55, 80, 48, 255))
    # Head tilted forward
    draw.rounded_rectangle([cx - 5 * s, cy - 18 * s, cx + 5 * s, cy - 9 * s], radius=s * 2, fill=skin)
    if direction != "north":
        draw.ellipse([cx - 4 * s, cy - 16 * s, cx - 1 * s, cy - 13 * s], fill=(255, 100, 60, 255))
        draw.ellipse([cx + 1 * s, cy - 16 * s, cx + 4 * s, cy - 13 * s], fill=(255, 100, 60, 255))


def generate_character_sprite(char_id, skin_c, hair_c, shirt_c, pants_c, char_type="human"):
    """Generate 6x4 spritesheet (6 frames, 4 directions) at 192x192"""
    FRAMES, DIRS = 6, 4
    W, H = 32 * FRAMES, 32 * DIRS
    img = new_canvas(W, H, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    dirs = ["south", "west", "east", "north"]
    fs = 32 * SCALE

    for di, direction in enumerate(dirs):
        for fi in range(FRAMES):
            cx = fi * fs + fs // 2
            cy = di * fs + fs // 2
            draw_character_frame(d, cx, cy, fs, skin_c, hair_c, shirt_c, pants_c, direction, fi, char_type)

    path = f"assets/characters/{char_id}/{char_id}_spritesheet.png"
    save(img, path, W, H)


# ─── PROPS ─────────────────────────────────────────────────────────────────────
def generate_props():
    """
    farm_props.png: 256x256 canvas
    Cell 0,0 (128x128): Farmhouse / building
    Cell 128,0 (128x128): Well
    Cell 0,128 (128x128): Large chest/crate
    Cell 128,128 (128x128): Pine tree
    """
    W, H = 256, 256
    img = new_canvas(W, H, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = SCALE
    C = 128 * s  # cell size

    # ─ FARMHOUSE (0,0) ─
    # Foundation / base platform
    rounded_rect(d, 10*s, 95*s, 118*s, 115*s, 5*s, (120, 100, 72, 255), (90, 72, 50, 255))
    # Main walls
    rounded_rect(d, 14*s, 52*s, 114*s, 98*s, 4*s, (165, 118, 72, 255), (120, 85, 50, 255))
    # Wall highlight (top-left lit face)
    rounded_rect(d, 14*s, 52*s, 60*s, 98*s, 4*s, (185, 138, 90, 255))
    # Roof
    roof_pts = [8*s, 55*s, 64*s, 15*s, 120*s, 55*s]
    d.polygon(roof_pts, fill=(110, 55, 38, 255))
    # Roof highlight ridge
    d.line([(8*s, 55*s), (64*s, 15*s), (120*s, 55*s)], fill=(140, 75, 50, 255), width=3*s)
    # Roof overhang shadow
    d.polygon([8*s, 58*s, 14*s, 58*s, 64*s, 20*s, 114*s, 58*s, 120*s, 58*s, 64*s, 15*s], fill=(80, 38, 24, 120))
    # Door
    rounded_rect(d, 50*s, 72*s, 78*s, 100*s, 3*s, (80, 55, 32, 255), (55, 36, 18, 255))
    # Door handle
    d.ellipse([72*s, 83*s, 76*s, 87*s], fill=(210, 170, 80, 255))
    # Windows (left)
    rounded_rect(d, 20*s, 65*s, 44*s, 85*s, 2*s, (160, 210, 240, 200), (100, 160, 200, 255))
    d.line([(20*s, 75*s), (44*s, 75*s)], fill=(100, 160, 200, 255), width=2*s)
    d.line([(32*s, 65*s), (32*s, 85*s)], fill=(100, 160, 200, 255), width=2*s)
    # Window (right)
    rounded_rect(d, 84*s, 65*s, 108*s, 85*s, 2*s, (160, 210, 240, 200), (100, 160, 200, 255))
    d.line([(84*s, 75*s), (108*s, 75*s)], fill=(100, 160, 200, 255), width=2*s)
    d.line([(96*s, 65*s), (96*s, 85*s)], fill=(100, 160, 200, 255), width=2*s)
    # Chimney
    rounded_rect(d, 88*s, 15*s, 100*s, 48*s, 2*s, (100, 90, 85, 255), (75, 65, 60, 255))
    # Chimney cap
    rounded_rect(d, 86*s, 13*s, 102*s, 17*s, s, (80, 70, 65, 255))

    # ─ WELL (128,0) ─
    ox = C
    # Base circle
    d.ellipse([ox + 24*s, 90*s, ox + 104*s, 118*s], fill=(110, 95, 72, 255))
    # Well cylinder
    rounded_rect(d, ox + 28*s, 50*s, ox + 100*s, 95*s, 5*s, (135, 115, 88, 255), (100, 82, 60, 255))
    # Rope bar poles
    rounded_rect(d, ox + 24*s, 32*s, ox + 32*s, 56*s, 2*s, (110, 80, 50, 255))
    rounded_rect(d, ox + 96*s, 32*s, ox + 104*s, 56*s, 2*s, (110, 80, 50, 255))
    # Crossbar
    rounded_rect(d, ox + 24*s, 32*s, ox + 104*s, 40*s, 3*s, (140, 100, 60, 255))
    # Rope hanging down
    for rop in range(5):
        d.line([(ox + 60*s + rop * 2*s, 40*s), (ox + 62*s + rop * 2*s, 70*s)], fill=(150, 110, 70, 200), width=s)
    # Bucket
    rounded_rect(d, ox + 50*s, 68*s, ox + 72*s, 84*s, 3*s, (140, 170, 190, 255), (100, 130, 160, 255))
    # Roof/cap
    roof_pts2 = [ox + 20*s, 32*s, ox + 64*s, 10*s, ox + 108*s, 32*s]
    d.polygon(roof_pts2, fill=(120, 65, 42, 255))
    d.line(roof_pts2, fill=(150, 85, 55, 255), width=2*s)

    # ─ CRATE/CHEST (0, 128) ─
    oy = C
    # Main body
    rounded_rect(d, 20*s, oy + 48*s, 108*s, oy + 102*s, 6*s, (165, 120, 68, 255), (110, 78, 40, 255))
    # Lid
    rounded_rect(d, 20*s, oy + 36*s, 108*s, oy + 52*s, 6*s, (185, 140, 82, 255), (130, 90, 48, 255))
    # Metal bands
    rounded_rect(d, 20*s, oy + 60*s, 108*s, oy + 68*s, 2*s, (100, 90, 70, 255))
    rounded_rect(d, 20*s, oy + 85*s, 108*s, oy + 93*s, 2*s, (100, 90, 70, 255))
    # Vertical bands
    rounded_rect(d, 50*s, oy + 36*s, 58*s, oy + 102*s, 2*s, (100, 90, 70, 255))
    rounded_rect(d, 70*s, oy + 36*s, 78*s, oy + 102*s, 2*s, (100, 90, 70, 255))
    # Lock
    rounded_rect(d, 56*s, oy + 46*s, 72*s, oy + 60*s, 3*s, (200, 170, 80, 255), (160, 130, 50, 255))
    d.ellipse([61*s, oy + 50*s, 67*s, oy + 56*s], fill=(160, 130, 50, 255))

    # ─ PINE TREE (128, 128) ─
    ox, oy = C, C
    # Trunk
    rounded_rect(d, ox + 55*s, oy + 90*s, ox + 73*s, oy + 118*s, 2*s, (110, 75, 42, 255), (80, 50, 25, 255))
    # Tree layers (bottom to top, each smaller)
    layers = [
        (ox + 24*s, oy + 72*s, ox + 104*s, oy + 98*s, (52, 115, 55, 255)),
        (ox + 32*s, oy + 50*s, ox + 96*s, oy + 78*s, (60, 130, 62, 255)),
        (ox + 38*s, oy + 30*s, ox + 90*s, oy + 60*s, (68, 148, 70, 255)),
        (ox + 44*s, oy + 12*s, ox + 84*s, oy + 42*s, (78, 160, 78, 255)),
        (ox + 50*s, oy + 4*s,  ox + 78*s, oy + 24*s, (88, 170, 85, 255)),
    ]
    for lx0, ly0, lx1, ly1 in [(l[0], l[1], l[2], l[3]) for l in layers]:
        # Triangle shape
        mid_x = (lx0 + lx1) // 2
        fill_c = layers[0][4]
    for i, (lx0, ly0, lx1, ly1, lc) in enumerate(layers):
        mid_x = (lx0 + lx1) // 2
        # Darker shadow on right
        d.polygon([mid_x, ly0, lx1, ly1, lx0, ly1], fill=lerp_color(lc, (0,0,0,255), 0.08))
        d.polygon([mid_x, ly0, lx0, ly1, lx0, ly1], fill=lc)
        # Highlight on left
        d.line([(mid_x, ly0), (lx0, ly1)], fill=lerp_color(lc, (255,255,255,255), 0.15), width=2*s)
        # Snow/dew tip
        if i == len(layers) - 1:
            d.ellipse([mid_x - 3*s, ly0 - 4*s, mid_x + 3*s, ly0 + 4*s], fill=(240, 248, 255, 200))

    # Soft ambient shadow under tree
    d.ellipse([ox + 44*s, oy + 110*s, ox + 84*s, oy + 120*s], fill=(0, 0, 0, 50))

    # Apply slight blur for smooth look
    img = img.filter(ImageFilter.GaussianBlur(radius=0.3))
    save(img, r"assets\props\farm_props.png", W, H)


# ─── UI PORTRAIT ───────────────────────────────────────────────────────────────
def generate_portrait(char_id, skin_c, hair_c, shirt_c, name_label):
    """64x64 neomorphic portrait card"""
    W, H = 64, 64
    img = new_canvas(W, H, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = SCALE

    # Card background
    rounded_rect(d, 2*s, 2*s, 62*s, 62*s, 8*s, (28, 36, 50, 255), (60, 80, 110, 200), 2*s)
    # Inner glow
    rounded_rect(d, 4*s, 4*s, 60*s, 60*s, 7*s, (38, 48, 65, 255))

    # Face circle
    d.ellipse([12*s, 10*s, 52*s, 50*s], fill=skin_c)
    # Hair
    d.ellipse([12*s, 8*s, 52*s, 32*s], fill=hair_c)
    # Collar/shirt
    d.polygon([20*s, 48*s, 44*s, 48*s, 52*s, 64*s, 12*s, 64*s], fill=shirt_c)
    # Eyes
    d.ellipse([21*s, 26*s, 27*s, 32*s], fill=(255, 255, 255, 255))
    d.ellipse([37*s, 26*s, 43*s, 32*s], fill=(255, 255, 255, 255))
    d.ellipse([23*s, 27*s, 25*s, 31*s], fill=(30, 30, 30, 255))
    d.ellipse([39*s, 27*s, 41*s, 31*s], fill=(30, 30, 30, 255))
    # Nose
    d.arc([29*s, 33*s, 35*s, 39*s], 0, 180, fill=(180, 120, 100, 255), width=s)
    # Smile
    d.arc([26*s, 36*s, 38*s, 46*s], 10, 170, fill=(180, 100, 90, 255), width=2*s)
    # Highlight rim
    d.arc([2*s, 2*s, 62*s, 62*s], 220, 320, fill=(100, 140, 200, 150), width=3*s)

    path = f"assets/ui/portrait_{char_id}.png"
    save(img, path, W, H)


# ─── CROPS ─────────────────────────────────────────────────────────────────────
def generate_crops():
    """crops.png: 128x96 (3 stages x 4 cols, 3 crop types x rows)"""
    # 4 stages, 3 crops = 128x96 (each cell 32x32)
    W, H = 128, 96
    img = new_canvas(W, H, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = SCALE

    crop_defs = [
        # (name, stage colors by growth stage)
        ("turnip", [(100,165,80), (80,145,65), (60,120,48), (220,80,80)]),
        ("carrot", [(110,175,85), (85,150,70), (65,130,55), (235,120,40)]),
        ("potato", [(95,155,75), (75,135,62), (58,112,45), (200,170,90)]),
    ]

    stage_names = ["seed", "sprout", "growing", "ready"]
    for ri, (crop, colors) in enumerate(crop_defs):
        for si, (stage, col) in enumerate(zip(stage_names, colors)):
            cx = si * 32 * s + 16 * s
            cy = ri * 32 * s + 16 * s
            soil_c = (120, 85, 55, 255)

            # Soil mound
            d.ellipse([cx - 12*s, cy + 4*s, cx + 12*s, cy + 14*s], fill=soil_c)

            if stage == "seed":
                # Tiny sprout
                d.line([(cx, cy + 4*s), (cx, cy - 2*s)], fill=(100, 160, 70, 255), width=2*s)
                d.ellipse([cx - 3*s, cy - 6*s, cx + 3*s, cy - 1*s], fill=(120, 180, 80, 255))
            elif stage == "sprout":
                # Small plant
                d.line([(cx, cy + 4*s), (cx, cy - 6*s)], fill=(80, 140, 60, 255), width=2*s)
                d.ellipse([cx - 5*s, cy - 10*s, cx + 5*s, cy - 2*s], fill=(100, 170, 72, 255))
                d.ellipse([cx - 3*s, cy - 8*s, cx + 7*s, cy - 2*s], fill=(110, 180, 78, 255))
            elif stage == "growing":
                # Medium plant
                d.line([(cx, cy + 4*s), (cx, cy - 10*s)], fill=(70, 130, 55, 255), width=3*s)
                d.ellipse([cx - 8*s, cy - 14*s, cx + 8*s, cy - 2*s], fill=(85, 155, 65, 255))
                # Side leaves
                d.ellipse([cx - 12*s, cy - 8*s, cx - 2*s, cy - 1*s], fill=(90, 160, 68, 255))
                d.ellipse([cx + 2*s, cy - 8*s, cx + 12*s, cy - 1*s], fill=(90, 160, 68, 255))
            else:
                # Ready to harvest - show the vegetable
                col_rgba = tuple(col) + (255,)
                col_highlight = lerp_color(col_rgba, (255,255,255,255), 0.3)
                # Stem
                d.line([(cx, cy + 2*s), (cx, cy - 6*s)], fill=(70, 130, 55, 255), width=2*s)
                # Vegetable body
                d.ellipse([cx - 9*s, cy - 4*s, cx + 9*s, cy + 8*s], fill=col_rgba)
                d.ellipse([cx - 5*s, cy - 2*s, cx - 1*s, cy + 2*s], fill=col_highlight)
                # Leaves at top
                d.ellipse([cx - 10*s, cy - 12*s, cx + 10*s, cy - 2*s], fill=(80, 150, 60, 255))

    img = img.filter(ImageFilter.GaussianBlur(radius=0.3))
    save(img, r"assets\props\crops.png", W, H)


# ─── MAIN ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import os
    os.chdir(r"C:\Users\abdul\OneDrive\Documents\rpgm games")

    print("=== Evergreen V2 Asset Generator ===")
    print("Generating smooth 2D illustrated assets...")

    generate_tileset()
    generate_props()
    generate_crops()

    # Archi - auburn hair, green tunic
    generate_character_sprite(
        "archi",
        skin_c=(254, 218, 190, 255),
        hair_c=(136, 65, 37, 255),
        shirt_c=(55, 100, 60, 255),
        pants_c=(72, 55, 38, 255)
    )
    # Danish - dark hair, brown vest
    generate_character_sprite(
        "danish",
        skin_c=(220, 185, 155, 255),
        hair_c=(28, 32, 38, 255),
        shirt_c=(74, 59, 48, 255),
        pants_c=(55, 48, 38, 255)
    )
    # Drifter zombie
    generate_character_sprite(
        "infected/drifter",
        skin_c=(160, 185, 155, 255),
        hair_c=(35, 30, 25, 255),
        shirt_c=(80, 100, 75, 255),
        pants_c=(55, 70, 50, 255),
        char_type="drifter"
    )
    # Sprinter zombie
    generate_character_sprite(
        "infected/sprinter",
        skin_c=(145, 170, 138, 255),
        hair_c=(25, 20, 15, 255),
        shirt_c=(55, 80, 48, 255),
        pants_c=(40, 55, 35, 255),
        char_type="sprinter"
    )

    # Portraits
    generate_portrait("archi", (254, 218, 190, 255), (136, 65, 37, 255), (55, 100, 60, 255), "Archi")
    generate_portrait("danish", (220, 185, 155, 255), (28, 32, 38, 255), (74, 59, 48, 255), "Danish")
    generate_portrait("elena", (240, 210, 180, 255), (80, 50, 30, 255), (180, 220, 240, 255), "Elena")
    generate_portrait("marcus", (200, 165, 135, 255), (22, 18, 14, 255), (80, 70, 60, 255), "Marcus")
    generate_portrait("thomas", (230, 200, 170, 255), (100, 80, 55, 255), (100, 130, 80, 255), "Thomas")

    print("\n✅ All V2 assets generated successfully!")
    print("Next: restart Godot to reimport, then launch the game.")
