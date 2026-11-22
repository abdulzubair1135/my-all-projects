"""
Evergreen: After the Fall — PROPER Asset Generator
Creates high-quality smooth 2D illustrated assets
NO stripe artifacts, NO pixel art look, smooth & beautiful
"""

from PIL import Image, ImageDraw, ImageFilter
import math, os, random

random.seed(99)

# ═══════════════════════════════════════════════════════════════
# UTILITY HELPERS
# ═══════════════════════════════════════════════════════════════

def new(w, h, bg=(0,0,0,0)):
    return Image.new("RGBA", (w, h), bg)

def save_scaled(img, path, out_w, out_h):
    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
    img.resize((out_w, out_h), Image.Resampling.LANCZOS).save(path)
    print(f"  ✓ {path}")

def lerp(a, b, t):
    t = max(0.0, min(1.0, t))
    if isinstance(a, (tuple, list)):
        return tuple(int(a[i] + (b[i]-a[i]) * t) for i in range(len(a)))
    return a + (b-a)*t

def rr(draw, x0,y0,x1,y1, r, fill, outline=None, ow=2):
    draw.rounded_rectangle([x0,y0,x1,y1], radius=r, fill=fill,
                           outline=outline, width=ow)

def circle(draw, cx,cy, r, fill, outline=None, ow=1):
    draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill=fill, outline=outline, width=ow)

def noise_fill(draw, x0,y0,x1,y1, base, variation=18, density=0.4):
    """Fill area with per-pixel color noise for organic look"""
    for y in range(y0, y1):
        for x in range(x0, x1):
            if random.random() < density:
                v = random.randint(-variation, variation)
                c = tuple(max(0,min(255, base[i]+v)) for i in range(3)) + (255,)
                draw.point([x, y], fill=c)

# ═══════════════════════════════════════════════════════════════
# TILESET  —  256×64  (8 tiles × 1 row, each 32×32)
# tiles: 0=grass 1=flower 2=dry-soil 3=wet-soil
#        4=cobble 5=dirt 6=water 7=wood
# Row-1 (256×128 total): 8=sand 9=concrete 10=clinic 11=ballast
# ═══════════════════════════════════════════════════════════════

SCALE = 6   # render at 6× then downsample → super-smooth AA

def make_tile(w=32, h=32):
    return new(w*SCALE, h*SCALE, (0,0,0,255))

def finish_tile(img):
    """Light smooth blur to remove sharp edges, keep detail"""
    return img.filter(ImageFilter.GaussianBlur(0.6))

def tile_grass(flower=False):
    S = SCALE
    img = make_tile()
    d = ImageDraw.Draw(img)
    W, H = 32*S, 32*S

    base1 = (68, 148, 60)
    base2 = (52, 118, 46)
    # --- solid base colour, NO gradient to avoid stripes ---
    d.rectangle([0,0,W,H], fill=base1+(255,))
    # --- organic variation with scattered darker patches ---
    rng = random.Random(42 if not flower else 55)
    for _ in range(80):
        px = rng.randint(0, W-1)
        py = rng.randint(0, H-1)
        v = rng.randint(-14, 10)
        c = tuple(max(0,min(255,base1[i]+v)) for i in range(3)) + (255,)
        d.ellipse([px-S, py-S, px+S, py+S], fill=c)

    # --- grass blades ---
    for _ in range(22):
        gx = rng.randint(S*2, W-S*2)
        gy = rng.randint(S*2, H-S*2)
        bh = rng.randint(S*3, S*7)
        lean = rng.randint(-S*2, S*2)
        blade_c = (rng.randint(50,90), rng.randint(140,175), rng.randint(42,68), 255)
        d.line([(gx,gy),(gx+lean,gy-bh)], fill=blade_c, width=max(1,S//3))

    if flower:
        fcols = [(255,220,60,255),(255,150,185,255),(200,165,255,255),(255,255,255,255),(255,170,80,255)]
        for _ in range(7):
            fx = rng.randint(S*3, W-S*3)
            fy = rng.randint(S*3, H-S*3)
            fc = rng.choice(fcols)
            circle(d, fx,fy, S*2, fc)
            circle(d, fx,fy, S, (255,245,200,255))

    return finish_tile(img)

def tile_soil(wet=False):
    S = SCALE
    img = make_tile()
    d = ImageDraw.Draw(img)
    W, H = 32*S, 32*S
    rng = random.Random(77 if not wet else 88)

    base = (100,68,42) if wet else (160,112,68)
    d.rectangle([0,0,W,H], fill=base+(255,))
    for _ in range(60):
        px = rng.randint(0, W-1)
        py = rng.randint(0, H-1)
        v = rng.randint(-15, 12)
        c = tuple(max(0,min(255,base[i]+v)) for i in range(3)) + (255,)
        d.ellipse([px-S, py-S, px+S, py+S], fill=c)

    # Furrow lines
    n_rows = 4
    for i in range(n_rows):
        fy = int((i+0.5) * H / n_rows)
        fc = (60,38,20,220) if wet else (130,88,48,200)
        d.line([(S*2, fy),(W-S*2, fy)], fill=fc, width=max(2,S//2))

    if wet:
        # moisture sparkle
        for _ in range(8):
            mx = rng.randint(S, W-S)
            my = rng.randint(S, H-S)
            d.ellipse([mx-S,my-S//2,mx+S,my+S//2], fill=(100,140,185,120))

    return finish_tile(img)

def tile_cobble():
    S = SCALE
    img = make_tile()
    d = ImageDraw.Draw(img)
    W, H = 32*S, 32*S
    rng = random.Random(33)

    d.rectangle([0,0,W,H], fill=(88,88,96,255))

    # Cobble stone pattern — irregular shapes
    stones = [
        (1,1,13,10), (14,2,30,9), (1,11,9,21), (10,11,22,19),
        (23,10,30,21), (1,22,14,30), (15,20,30,30), (5,22,13,30),
    ]
    for sx,sy,ex,ey in stones:
        x0,y0 = sx*S//2, sy*S//2
        x1,y1 = ex*S//2, ey*S//2
        gray = rng.randint(82,115)
        fc = (gray, gray, gray+8, 255)
        rr(d, x0+2,y0+2,x1-2,y1-2, S, fc, (60,60,68,255), max(1,S//3))
        # highlight top-left
        d.line([(x0+4,y0+4),(x1-4,y0+4)], fill=(fc[0]+20,fc[1]+20,fc[2]+20,180), width=max(1,S//4))

    return finish_tile(img)

def tile_dirt():
    S = SCALE
    img = make_tile()
    d = ImageDraw.Draw(img)
    W, H = 32*S, 32*S
    rng = random.Random(44)

    base = (138,104,66)
    d.rectangle([0,0,W,H], fill=base+(255,))
    for _ in range(55):
        px = rng.randint(0,W-1)
        py = rng.randint(0,H-1)
        v = rng.randint(-18, 12)
        c = tuple(max(0,min(255,base[i]+v)) for i in range(3)) + (255,)
        d.ellipse([px-S,py-S//2,px+S,py+S//2], fill=c)

    # Faint ruts
    for ry in [H//3, 2*H//3]:
        d.line([(S,ry),(W-S,ry)], fill=(105,76,44,160), width=max(2,S//2))

    return finish_tile(img)

def tile_water():
    S = SCALE
    img = make_tile()
    d = ImageDraw.Draw(img)
    W, H = 32*S, 32*S
    rng = random.Random(55)

    base = (52,130,210)
    d.rectangle([0,0,W,H], fill=base+(255,))
    for _ in range(40):
        px = rng.randint(0,W-1)
        py = rng.randint(0,H-1)
        v = rng.randint(-18,15)
        c = tuple(max(0,min(255,base[i]+v)) for i in range(3)) + (255,)
        d.ellipse([px-S*2,py-S,px+S*2,py+S], fill=c)

    # Wave highlights — horizontal, NOT diagonal to avoid stripes
    for i in range(3):
        wy = rng.randint(S*3, H-S*3)
        wlen = rng.randint(S*4, S*10)
        wx = rng.randint(0, W-wlen)
        d.arc([wx, wy-S, wx+wlen, wy+S], 180, 0, fill=(185,230,255,200), width=max(2,S//2))

    # Sparkle dots
    for _ in range(5):
        sx = rng.randint(S,W-S); sy = rng.randint(S,H-S)
        circle(d, sx,sy, S, (220,245,255,160))

    return finish_tile(img)

def tile_wood():
    S = SCALE
    img = make_tile()
    d = ImageDraw.Draw(img)
    W, H = 32*S, 32*S
    rng = random.Random(66)

    plank_cols = [(158,108,62,255),(148,98,55,255),(165,118,70,255)]
    pw = W // 3
    for p in range(3):
        pc = plank_cols[p % len(plank_cols)]
        d.rectangle([p*pw, 0, (p+1)*pw-1, H], fill=pc)
        # plank seam
        d.line([(p*pw, 0),(p*pw, H)], fill=(100,68,36,180), width=max(1,S//3))
        # grain lines
        for _ in range(3):
            gy = rng.randint(S*2, H-S*2)
            gx1 = p*pw + rng.randint(S,S*4)
            gx2 = gx1 + rng.randint(S*4, S*10)
            d.line([(gx1,gy),(min(gx2,(p+1)*pw-2),gy)], fill=(rng.randint(90,120),60,30,120), width=max(1,S//4))
        # plank highlight
        d.line([(p*pw+S, S*2),(p*pw+S, H-S*2)], fill=(190,145,90,80), width=max(1,S//3))

    return finish_tile(img)

def tile_sand():
    S = SCALE
    img = make_tile()
    d = ImageDraw.Draw(img)
    W, H = 32*S, 32*S
    rng = random.Random(11)

    base = (215,192,138)
    d.rectangle([0,0,W,H], fill=base+(255,))
    for _ in range(80):
        px = rng.randint(0,W-1); py = rng.randint(0,H-1)
        v = rng.randint(-15,12)
        c = tuple(max(0,min(255,base[i]+v)) for i in range(3)) + (255,)
        d.ellipse([px-S//2,py-S//3,px+S//2,py+S//3], fill=c)

    return finish_tile(img)

def tile_concrete():
    S = SCALE
    img = make_tile()
    d = ImageDraw.Draw(img)
    W, H = 32*S, 32*S
    rng = random.Random(22)

    base = (145,145,152)
    d.rectangle([0,0,W,H], fill=base+(255,))
    for _ in range(40):
        px = rng.randint(0,W-1); py = rng.randint(0,H-1)
        v = rng.randint(-10,8)
        c = tuple(max(0,min(255,base[i]+v)) for i in range(3)) + (255,)
        d.ellipse([px-S,py-S,px+S,py+S], fill=c)

    seg = W//2
    d.line([(seg,S*2),(seg,H-S*2)], fill=(110,110,118,160), width=max(1,S//3))
    d.line([(S*2,seg),(W-S*2,seg)], fill=(110,110,118,160), width=max(1,S//3))
    d.ellipse([S*4,S*4,S*8,S*8], fill=(168,168,175,80))

    return finish_tile(img)

def tile_clinic():
    S = SCALE
    img = make_tile()
    d = ImageDraw.Draw(img)
    W, H = 32*S, 32*S

    d.rectangle([0,0,W,H], fill=(210,225,238,255))
    seg = W//2
    d.line([(seg,S),(seg,H-S)], fill=(175,195,215,200), width=max(1,S//3))
    d.line([(S,seg),(W-S,seg)], fill=(175,195,215,200), width=max(1,S//3))

    return finish_tile(img)

def tile_ballast():
    S = SCALE
    img = make_tile()
    d = ImageDraw.Draw(img)
    W, H = 32*S, 32*S
    rng = random.Random(99)

    d.rectangle([0,0,W,H], fill=(48,50,55,255))
    for _ in range(22):
        bx = rng.randint(S,W-S); by = rng.randint(S,H-S)
        br = rng.randint(S,S*3)
        bc = rng.randint(55,90)
        d.ellipse([bx-br,by-br//2,bx+br,by+br//2], fill=(bc,bc,bc+5,255))

    return finish_tile(img)

def generate_tileset():
    print("Generating tileset...")
    S = SCALE
    FW, FH = 32*S, 32*S  # frame size

    # 8 tiles wide × 2 rows = 256×64 final (256×128 internal at 1:2)
    out_w, out_h = 256, 128
    canvas = new(out_w*S, out_h*S, (0,0,0,255))

    tiles_row0 = [
        tile_grass(False),  # 0 grass
        tile_grass(True),   # 1 flower
        tile_soil(False),   # 2 dry soil
        tile_soil(True),    # 3 wet soil
        tile_cobble(),      # 4 cobble
        tile_dirt(),        # 5 dirt road
        tile_water(),       # 6 water
        tile_wood(),        # 7 wood
    ]
    tiles_row1 = [
        tile_sand(),        # 8 sand
        tile_concrete(),    # 9 concrete
        tile_clinic(),      # 10 clinic
        tile_ballast(),     # 11 ballast
    ]

    for i, t in enumerate(tiles_row0):
        canvas.paste(t, (i*FW, 0))
    for i, t in enumerate(tiles_row1):
        canvas.paste(t, (i*FW, FH))

    save_scaled(canvas, r"assets\tilesets\farm_tiles.png", out_w, out_h)


# ═══════════════════════════════════════════════════════════════
# CHARACTERS  —  192×192  (6 frames × 4 dirs, each 32×32 final)
# ═══════════════════════════════════════════════════════════════

def draw_human(img, fx, fy, skin, hair, shirt, pants, direction, frame):
    """
    Draw one character frame at pixel position (fx,fy) in a 32S×32S cell.
    Uses shapes with no gradient artifacts.
    """
    S = SCALE
    C = 32*S  # cell size
    cx = fx + C//2  # center x of this cell
    cy = fy + C//2  # center y

    d = ImageDraw.Draw(img)

    # Walking bob
    bob = int(math.sin(frame * math.pi / 3) * 1.2 * S) if frame % 2 else 0
    arm_swing = int(math.sin(frame * math.pi / 3) * 2 * S)
    leg_swing = int(math.sin(frame * math.pi / 3) * 2.5 * S)

    # --- SHADOW ---
    circle(d, cx, cy + 10*S + bob, 7*S, (0,0,0,55))

    # --- LEGS ---
    if direction in ("south", "north"):
        rr(d, cx-5*S, cy+3*S+bob, cx-1*S, cy+10*S+bob, S, lerp(pants,(0,0,0,255),0.0+leg_swing*0.03))
        rr(d, cx+1*S, cy+3*S+bob, cx+5*S, cy+10*S+bob, S, lerp(pants,(0,0,0,255),0.15-leg_swing*0.03))
    else:
        rr(d, cx-4*S, cy+3*S+bob, cx+0, cy+10*S+bob, S, pants)
        rr(d, cx+1*S, cy+4*S+bob, cx+5*S, cy+10*S+bob, S, lerp(pants,(0,0,0,255),0.15))

    # --- SHOES ---
    shoe = (38,28,18,255)
    rr(d, cx-6*S, cy+9*S+bob, cx+0, cy+12*S+bob, S, shoe)
    rr(d, cx+0, cy+9*S+bob, cx+6*S, cy+12*S+bob, S, lerp(shoe,(0,0,0,255),0.25))

    # --- BODY ---
    rr(d, cx-7*S, cy-6*S+bob, cx+7*S, cy+4*S+bob, S*2, shirt)
    # shirt highlight strip
    rr(d, cx-5*S, cy-5*S+bob, cx-2*S, cy-1*S+bob, S, lerp(shirt,(255,255,255,255),0.25))

    # --- ARMS ---
    if direction in ("south","north"):
        rr(d, cx-11*S, cy-5*S+arm_swing+bob, cx-7*S, cy+2*S+arm_swing+bob, S, lerp(shirt,(0,0,0,255),0.1))
        rr(d, cx+7*S, cy-5*S-arm_swing+bob, cx+11*S, cy+2*S-arm_swing+bob, S, lerp(shirt,(0,0,0,255),0.2))
    else:  # side view — one arm front one back
        rr(d, cx-10*S, cy-4*S+bob, cx-6*S, cy+2*S+bob, S, lerp(shirt,(0,0,0,255),0.1))
        rr(d, cx+6*S, cy-4*S+bob, cx+10*S, cy+2*S+bob, S, lerp(shirt,(0,0,0,255),0.2))

    # --- HANDS ---
    circle(d, cx-9*S, cy+3*S+arm_swing+bob, S+1, skin)
    circle(d, cx+9*S, cy+3*S-arm_swing+bob, S+1, skin)

    # --- NECK ---
    rr(d, cx-2*S, cy-8*S+bob, cx+2*S, cy-5*S+bob, S, skin)

    # --- HEAD ---
    hx0,hy0,hx1,hy1 = cx-7*S, cy-19*S+bob, cx+7*S, cy-8*S+bob
    rr(d, hx0,hy0,hx1,hy1, S*3, skin)
    # head highlight
    circle(d, hx0+4*S, hy0+3*S, 2*S, lerp(skin,(255,255,255,255),0.3))

    # --- HAIR ---
    rr(d, hx0,hy0, hx1, hy0+5*S, S*3, hair)
    if direction == "south":
        rr(d, hx0-S,hy0, hx0+2*S, hy0+8*S, S, hair)
        rr(d, hx1-2*S,hy0, hx1+S, hy0+8*S, S, hair)

    # --- FACE ---
    if direction != "north":
        ey = cy - 14*S + bob
        # Whites
        rr(d, cx-5*S,ey-S, cx-2*S,ey+S, S//2, (255,255,255,255))
        rr(d, cx+2*S,ey-S, cx+5*S,ey+S, S//2, (255,255,255,255))
        # Pupils
        circle(d, cx-3*S,ey, S//2+1, (25,25,25,255))
        circle(d, cx+3*S,ey, S//2+1, (25,25,25,255))
        # Eye shine
        circle(d, cx-3*S-S//3,ey-S//3, max(1,S//3), (255,255,255,200))
        # Eyebrows
        d.line([(cx-5*S,ey-S*2),(cx-2*S,ey-S)], fill=hair[:3]+(255,), width=max(1,S//2))
        d.line([(cx+2*S,ey-S),(cx+5*S,ey-S*2)], fill=hair[:3]+(255,), width=max(1,S//2))
        if direction == "south":
            d.arc([cx-3*S,cy-12*S+bob,cx+3*S,cy-9*S+bob], 10,170, fill=(175,95,85,255), width=max(1,S//2))

def draw_zombie_drifter(img, fx, fy, direction, frame):
    S = SCALE
    C = 32*S
    cx = fx + C//2
    cy = fy + C//2
    d = ImageDraw.Draw(img)

    skin = (152,178,145,255)
    rot  = (72,95,65,255)
    arm_reach = int(math.sin(frame*0.8)*S*1.5)
    bob = 0

    circle(d, cx, cy+10*S, 6*S, (0,0,0,45))

    # Legs shambling
    rr(d, cx-5*S, cy+3*S, cx-1*S, cy+10*S, S, (48,62,42,255))
    rr(d, cx+2*S, cy+5*S, cx+5*S, cy+10*S, S, (42,56,36,255))
    # Body
    rr(d, cx-6*S, cy-7*S, cx+6*S, cy+4*S, S*2, rot)
    # Arms outstretched (zombie pose)
    rr(d, cx-14*S, cy-5*S+arm_reach, cx-6*S, cy-2*S+arm_reach, S, lerp(rot,(0,0,0,255),0.1))
    rr(d, cx+6*S,  cy-5*S-arm_reach, cx+14*S, cy-2*S-arm_reach, S, lerp(rot,(0,0,0,255),0.2))
    # Hands
    circle(d, cx-13*S, cy-1*S+arm_reach, S+1, skin)
    circle(d, cx+13*S, cy-1*S-arm_reach, S+1, skin)
    # Neck
    rr(d, cx-2*S, cy-9*S, cx+2*S, cy-7*S, S, skin)
    # Head
    rr(d, cx-6*S, cy-19*S, cx+6*S, cy-8*S, S*2, skin)
    rr(d, cx-6*S, cy-19*S, cx+6*S, cy-15*S, S*2, (38,28,20,255))

    if direction != "north":
        ey = cy - 14*S
        # Glowing red eyes
        circle(d, cx-3*S,ey, S+1, (230,55,55,255))
        circle(d, cx+3*S,ey, S+1, (230,55,55,255))
        circle(d, cx-3*S,ey, S//2, (255,120,120,200))
        # Grimace
        d.line([(cx-3*S,cy-10*S),(cx-S,cy-11*S),(cx+S,cy-10*S),(cx+3*S,cy-11*S)],
               fill=(90,45,45,255), width=max(1,S//2))

def generate_spritesheet(name, skin, hair, shirt, pants, zombie=False, sprinter=False):
    S = SCALE
    FW = FH = 32*S
    sheet = new(192*S, 192*S, (0,0,0,0))
    dirs = ["south","west","east","north"]

    for di, direction in enumerate(dirs):
        for fi in range(6):
            fx = fi * FW
            fy = di * FH
            if zombie:
                draw_zombie_drifter(sheet, fx, fy, direction, fi)
            else:
                draw_human(sheet, fx, fy, skin, hair, shirt, pants, direction, fi)

    path = f"assets/characters/{name}_spritesheet.png"
    save_scaled(sheet, path, 192, 192)


# ═══════════════════════════════════════════════════════════════
# PROPS  —  256×256  (four 128×128 cells)
# cell(0,0)=farmhouse  cell(1,0)=well
# cell(0,1)=chest      cell(1,1)=pinetree
# ═══════════════════════════════════════════════════════════════

def generate_props():
    print("Generating props...")
    S = SCALE
    C = 128*S  # cell size in render space
    img = new(256*S, 256*S, (0,0,0,0))
    d = ImageDraw.Draw(img)

    # ── FARMHOUSE (cell 0,0) ──
    ox,oy = 0,0
    # ground shadow
    d.ellipse([ox+10*S,oy+106*S, ox+118*S,oy+120*S], fill=(0,0,0,45))
    # foundation
    rr(d, ox+8*S,oy+96*S, ox+120*S,oy+112*S, 4*S, (108,88,62,255),(80,62,40,255))
    # walls — lighter left face, darker right
    rr(d, ox+12*S,oy+50*S, ox+72*S,oy+99*S, 2*S, (178,132,84,255))   # left lit
    rr(d, ox+72*S,oy+50*S, ox+116*S,oy+99*S, 2*S, (148,108,66,255))  # right shadow
    # roof
    roof = [ox+6*S,oy+54*S, ox+64*S,oy+12*S, ox+122*S,oy+54*S]
    d.polygon(roof, fill=(102,52,34,255))
    d.polygon([ox+6*S,oy+54*S,ox+64*S,oy+12*S,ox+64*S,oy+54*S], fill=(128,68,44,255))
    d.line([(ox+6*S,oy+54*S),(ox+64*S,oy+12*S),(ox+122*S,oy+54*S)], fill=(148,82,52,255),width=3*S)
    # chimney
    rr(d, ox+88*S,oy+16*S, ox+100*S,oy+50*S, S, (95,82,74,255),(68,55,48,255))
    rr(d, ox+86*S,oy+13*S, ox+102*S,oy+18*S, S, (78,65,58,255))
    # smoke puffs
    for i in range(3):
        sx = ox + 93*S + i*3*S
        sy = oy + (10-i*4)*S
        circle(d, sx, sy, (3-i)*S, (200,195,190,80+i*20))
    # door
    rr(d, ox+48*S,oy+70*S, ox+78*S,oy+100*S, 3*S, (72,50,28,255),(50,32,16,255))
    rr(d, ox+48*S,oy+70*S, ox+78*S,oy+82*S, 3*S, (88,62,36,255))  # door top panel
    circle(d, ox+72*S,oy+86*S, 2*S, (210,172,78,255))  # handle
    # windows
    for wx in [ox+18*S, ox+88*S]:
        rr(d, wx,oy+62*S, wx+26*S,oy+84*S, 2*S, (148,208,245,200),(88,158,210,255),2*S)
        d.line([(wx+13*S,oy+62*S),(wx+13*S,oy+84*S)], fill=(88,158,210,255),width=2*S)
        d.line([(wx,oy+73*S),(wx+26*S,oy+73*S)], fill=(88,158,210,255),width=2*S)
        # window light glow
        rr(d, wx+2*S,oy+64*S, wx+11*S,oy+72*S, S, (255,245,180,60))

    # ── WELL (cell 1,0) ──
    ox,oy = C,0
    circle(d, ox+64*S,oy+104*S, 36*S, (0,0,0,38))  # shadow
    d.ellipse([ox+28*S,oy+92*S,ox+100*S,oy+112*S], fill=(105,88,66,255))
    rr(d, ox+32*S,oy+54*S, ox+96*S,oy+95*S, 4*S, (130,108,80,255),(100,82,58,255))
    # poles
    rr(d, ox+28*S,oy+34*S, ox+36*S,oy+58*S, 2*S, (105,74,45,255))
    rr(d, ox+92*S,oy+34*S, ox+100*S,oy+58*S, 2*S, (105,74,45,255))
    rr(d, ox+28*S,oy+34*S, ox+100*S,oy+42*S, 3*S, (135,98,58,255))  # crossbar
    # rope
    for i in range(5):
        d.line([(ox+58*S+i*2*S,oy+42*S),(ox+60*S+i*2*S,oy+70*S)], fill=(148,108,65,180),width=max(1,S//2))
    rr(d, ox+52*S,oy+68*S, ox+74*S,oy+84*S, 3*S, (120,158,185,255),(88,128,165,255))  # bucket
    # roof
    roof2 = [ox+22*S,oy+36*S, ox+64*S,oy+10*S, ox+106*S,oy+36*S]
    d.polygon(roof2, fill=(110,58,36,255))
    d.line([(ox+22*S,oy+36*S),(ox+64*S,oy+10*S)], fill=(138,78,50,255),width=2*S)
    d.line([(ox+64*S,oy+10*S),(ox+106*S,oy+36*S)], fill=(95,48,28,255),width=2*S)

    # ── CHEST (cell 0,1) ──
    ox,oy = 0,C
    circle(d, ox+64*S,oy+104*S, 42*S, (0,0,0,38))
    rr(d, ox+18*S,oy+50*S, ox+110*S,oy+100*S, 5*S, (155,112,62,255),(110,78,40,255))
    rr(d, ox+18*S,oy+36*S, ox+110*S,oy+54*S, 5*S, (178,135,78,255),(132,92,46,255))
    # metal bands
    rr(d, ox+18*S,oy+60*S, ox+110*S,oy+66*S, 2*S, (95,82,62,255))
    rr(d, ox+18*S,oy+86*S, ox+110*S,oy+92*S, 2*S, (95,82,62,255))
    rr(d, ox+48*S,oy+36*S, ox+56*S,oy+100*S, 2*S, (95,82,62,255))
    rr(d, ox+70*S,oy+36*S, ox+78*S,oy+100*S, 2*S, (95,82,62,255))
    # lock
    rr(d, ox+54*S,oy+44*S, ox+72*S,oy+58*S, 3*S, (200,165,72,255),(155,122,45,255))
    circle(d, ox+63*S,oy+52*S, 3*S, (135,100,35,255))
    # highlight
    rr(d, ox+20*S,oy+38*S, ox+42*S,oy+50*S, 3*S, (200,160,100,100))

    # ── PINE TREE (cell 1,1) ──
    ox,oy = C,C
    circle(d, ox+64*S,oy+112*S, 24*S, (0,0,0,45))
    rr(d, ox+56*S,oy+88*S, ox+72*S,oy+114*S, 2*S, (105,70,38,255),(78,48,22,255))
    layers = [
        (ox+20*S,oy+74*S, ox+108*S,oy+100*S, (48,110,50)),
        (ox+28*S,oy+54*S, ox+100*S,oy+80*S,  (55,125,56)),
        (ox+36*S,oy+36*S, ox+92*S,oy+62*S,   (62,140,64)),
        (ox+42*S,oy+20*S, ox+86*S,oy+46*S,   (70,152,70)),
        (ox+48*S,oy+6*S,  ox+80*S,oy+30*S,   (78,162,76)),
    ]
    for lx0,ly0,lx1,ly1,lc in layers:
        mid = (lx0+lx1)//2
        # shadow right side
        d.polygon([mid,ly0, lx1,ly1, lx0,ly1], fill=lerp(lc+(255,),(0,0,0,255),0.12))
        # lit left side
        d.polygon([mid,ly0, lx0,ly1, lx0,ly1], fill=lc+(255,))
        d.line([(mid,ly0),(lx0,ly1)], fill=lerp(lc+(255,),(255,255,255,255),0.18),width=2*S)
    # snow tip
    circle(d, ox+64*S, oy+6*S, 4*S, (240,248,255,210))

    final = img.filter(ImageFilter.GaussianBlur(0.4))
    save_scaled(final, r"assets\props\farm_props.png", 256, 256)


# ═══════════════════════════════════════════════════════════════
# CROPS  —  128×96  (4 stages × 3 crops)
# ═══════════════════════════════════════════════════════════════

def generate_crops():
    print("Generating crops...")
    S = SCALE
    img = new(128*S, 96*S, (0,0,0,0))
    d = ImageDraw.Draw(img)

    crops = [
        ("turnip",  (220,75,75)),
        ("carrot",  (235,118,38)),
        ("potato",  (195,162,82)),
    ]
    stages = ["seed","sprout","grow","ready"]

    for ri,(cn,vc) in enumerate(crops):
        for si,stage in enumerate(stages):
            cx = si*32*S + 16*S
            cy = ri*32*S + 16*S
            soil = (115,80,48,255)
            # soil mound
            d.ellipse([cx-11*S,cy+5*S, cx+11*S,cy+13*S], fill=soil)
            shadow_c = (90,58,32,255)
            d.ellipse([cx-8*S,cy+8*S, cx+8*S,cy+12*S], fill=shadow_c)

            if stage == "seed":
                d.line([(cx,cy+5*S),(cx,cy)], fill=(88,145,60,255), width=2*S)
                circle(d, cx, cy-S, S*2, (110,170,70,255))
            elif stage == "sprout":
                d.line([(cx,cy+5*S),(cx,cy-5*S)], fill=(75,130,55,255), width=2*S)
                circle(d, cx,cy-5*S, 3*S, (95,160,65,255))
                d.ellipse([cx-5*S,cy-4*S, cx+5*S,cy], fill=(100,165,68,255))
            elif stage == "grow":
                d.line([(cx,cy+5*S),(cx,cy-9*S)], fill=(65,120,48,255), width=3*S)
                circle(d, cx,cy-9*S, 4*S, (80,148,60,255))
                d.ellipse([cx-9*S,cy-7*S, cx-S,cy-S], fill=(82,150,62,255))
                d.ellipse([cx+S,cy-7*S, cx+9*S,cy-S], fill=(82,150,62,255))
            else:
                vrgba = vc+(255,)
                vhigh = lerp(vrgba,(255,255,255,255),0.3)
                d.line([(cx,cy+5*S),(cx,cy-5*S)], fill=(65,120,48,255), width=2*S)
                d.ellipse([cx-9*S,cy-5*S, cx+9*S,cy+6*S], fill=vrgba)
                circle(d, cx-3*S,cy-2*S, 3*S, vhigh)
                # leaves
                d.ellipse([cx-9*S,cy-13*S, cx+9*S,cy-3*S], fill=(75,142,55,255))

    final = img.filter(ImageFilter.GaussianBlur(0.3))
    save_scaled(final, r"assets\props\crops.png", 128, 96)


# ═══════════════════════════════════════════════════════════════
# PORTRAIT  —  64×64 neomorphic card
# ═══════════════════════════════════════════════════════════════

def generate_portrait(name, skin, hair, shirt):
    S = SCALE
    img = new(64*S, 64*S, (0,0,0,0))
    d = ImageDraw.Draw(img)

    # Card
    rr(d, S*2,S*2, S*62,S*62, S*8, (22,30,44,255),(55,78,112,200),2*S)
    rr(d, S*4,S*4, S*60,S*60, S*7, (32,42,58,255))
    # rim highlight
    d.arc([S*2,S*2,S*62,S*62], 220,320, fill=(90,130,195,140),width=3*S)

    # Face
    circle(d, S*32,S*32, S*22, skin[:3]+(255,))
    # Hair
    d.chord([S*10,S*8, S*54,S*42], 180, 0, fill=hair[:3]+(255,))
    # Shirt collar
    d.polygon([S*20,S*49, S*44,S*49, S*52,S*64, S*12,S*64], fill=shirt[:3]+(255,))
    # Eyes
    circle(d, S*24,S*32, S*4, (255,255,255,255))
    circle(d, S*40,S*32, S*4, (255,255,255,255))
    circle(d, S*24,S*32, S*2, (25,25,25,255))
    circle(d, S*40,S*32, S*2, (25,25,25,255))
    circle(d, S*23,S*31, S, (255,255,255,200))
    # Nose
    d.arc([S*28,S*35, S*36,S*42], 0,180, fill=(170,110,95,255),width=S)
    # Smile
    d.arc([S*24,S*38, S*40,S*48], 10,170, fill=(168,88,78,255),width=2*S)

    save_scaled(img, f"assets/ui/portrait_{name}.png", 64, 64)


# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    os.chdir(r"C:\Users\abdul\OneDrive\Documents\rpgm games")
    print("═" * 50)
    print("  EVERGREEN V3 — PROPER ASSET GENERATOR")
    print("═" * 50)

    generate_tileset()
    generate_props()
    generate_crops()

    print("Generating characters...")
    # Archi
    generate_spritesheet("archi/archi",
        skin=(254,218,190,255), hair=(132,60,34,255),
        shirt=(52,98,58,255), pants=(68,52,36,255))
    # Danish
    generate_spritesheet("danish/danish",
        skin=(218,182,152,255), hair=(25,28,35,255),
        shirt=(72,56,44,255), pants=(52,46,36,255))
    # Drifter zombie
    generate_spritesheet("infected/drifter",
        skin=(148,172,142,255), hair=(32,26,20,255),
        shirt=(68,90,62,255), pants=(48,62,42,255),
        zombie=True)
    # Sprinter (re-use drifter look for now)
    generate_spritesheet("infected/sprinter",
        skin=(138,165,132,255), hair=(24,18,12,255),
        shirt=(55,78,48,255), pants=(40,54,36,255),
        zombie=True)

    print("Generating portraits...")
    generate_portrait("archi",   (254,218,190,255),(132,60,34,255),(52,98,58,255))
    generate_portrait("danish",  (218,182,152,255),(25,28,35,255),(72,56,44,255))
    generate_portrait("elena",   (242,212,182,255),(78,48,28,255),(175,215,238,255))
    generate_portrait("marcus",  (198,162,132,255),(20,15,10,255),(78,68,56,255))
    generate_portrait("thomas",  (228,198,168,255),(98,78,52,255),(98,128,78,255))

    print("\n" + "═" * 50)
    print("  ALL ASSETS GENERATED SUCCESSFULLY!")
    print("═" * 50)
