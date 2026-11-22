"""
Evergreen: After the Fall - Illustrated Farm Animal Generator
Generates smooth 2D illustrated chicken and cow spritesheets matching the game's art direction.
"""

import os
from PIL import Image, ImageDraw, ImageFilter

SS = 8

def new_canvas(w, h):
    return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))

def save_scaled(img, path, w, h):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    res = img.resize((w, h), Image.Resampling.LANCZOS)
    res.save(os.path.abspath(path))
    print(f"Generated: {path} ({w}x{h})")

def render_chicken():
    # 64x64 total (2 cols x 2 rows, each 32x32)
    img = new_canvas(64, 64)
    d = ImageDraw.Draw(img)
    S = SS
    fw, fh = 32 * S, 32 * S

    for row in range(2):
        for col in range(2):
            cx = col * fw + fw // 2
            cy = row * fh + fh // 2
            frame_idx = row * 2 + col
            bob = S if (frame_idx % 2 == 1) else 0

            # Ground shadow
            d.ellipse([cx - int(S * 7), cy + int(S * 7) + bob, cx + int(S * 7), cy + int(S * 10) + bob], fill=(0, 0, 0, 45))

            # Legs / Feet
            leg_col = (228, 145, 42, 255)
            d.line([(cx - int(S * 2.5), cy + int(S * 4) + bob), (cx - int(S * 2.5), cy + int(S * 8) + bob)], fill=leg_col, width=int(S * 1))
            d.line([(cx + int(S * 2.5), cy + int(S * 4) + bob), (cx + int(S * 2.5), cy + int(S * 8) + bob)], fill=leg_col, width=int(S * 1))

            # Fluffy Body
            body_col = (248, 245, 240, 255)
            body_shadow = (220, 215, 208, 255)
            d.ellipse([cx - int(S * 7), cy - int(S * 4) + bob, cx + int(S * 7), cy + int(S * 6) + bob], fill=body_col, outline=body_shadow, width=int(S * 0.8))

            # Wing
            d.ellipse([cx - int(S * 3), cy - int(S * 2) + bob, cx + int(S * 4), cy + int(S * 4) + bob], fill=(235, 230, 222, 255), outline=body_shadow, width=int(S * 0.6))

            # Head & Beak (facing right)
            head_cx = cx + int(S * 4.5)
            head_cy = cy - int(S * 4) + bob
            d.ellipse([head_cx - int(S * 4), head_cy - int(S * 4), head_cx + int(S * 4), head_cy + int(S * 4)], fill=body_col)

            # Red Comb on head
            comb_col = (225, 55, 55, 255)
            d.ellipse([head_cx - int(S * 1.5), head_cy - int(S * 6.5), head_cx + int(S * 1.5), head_cy - int(S * 3.5)], fill=comb_col)
            d.ellipse([head_cx + int(S * 0.5), head_cy - int(S * 7), head_cx + int(S * 3), head_cy - int(S * 4)], fill=comb_col)

            # Red Wattle
            d.ellipse([head_cx + int(S * 3), head_cy + int(S * 2), head_cx + int(S * 5), head_cy + int(S * 4.5)], fill=comb_col)

            # Golden Beak
            d.polygon([(head_cx + int(S * 3.5), head_cy - int(S)), (head_cx + int(S * 6.5), head_cy + int(S * 0.5)), (head_cx + int(S * 3.5), head_cy + int(S * 2))], fill=(245, 175, 45, 255))

            # Eye
            d.ellipse([head_cx + int(S * 1.5), head_cy - int(S * 1.5), head_cx + int(S * 3), head_cy], fill=(32, 28, 24, 255))
            d.point([head_cx + int(S * 2), head_cy - int(S)], fill=(255, 255, 255, 255))

    save_scaled(img, "assets/characters/animals/chicken.png", 64, 64)

def render_cow():
    # 96x64 total (2 cols x 2 rows, each 48x32)
    img = new_canvas(96, 64)
    d = ImageDraw.Draw(img)
    S = SS
    fw, fh = 48 * S, 32 * S

    for row in range(2):
        for col in range(2):
            cx = col * fw + fw // 2
            cy = row * fh + fh // 2
            frame_idx = row * 2 + col
            bob = S if (frame_idx % 2 == 1) else 0

            # Ground shadow
            d.ellipse([cx - int(S * 16), cy + int(S * 8) + bob, cx + int(S * 14), cy + int(S * 13) + bob], fill=(0, 0, 0, 45))

            # 4 Sturdy Legs & Hooves
            leg_col = (235, 235, 238, 255)
            hoof_col = (55, 52, 48, 255)
            for lx in [cx - int(S * 11), cx - int(S * 6), cx + int(S * 4), cx + int(S * 9)]:
                d.rounded_rectangle([lx - int(S * 1.5), cy + int(S * 3) + bob, lx + int(S * 1.5), cy + int(S * 10) + bob], radius=int(S * 0.8), fill=leg_col)
                d.rectangle([lx - int(S * 1.5), cy + int(S * 8.5) + bob, lx + int(S * 1.5), cy + int(S * 10) + bob], fill=hoof_col)

            # Barrel Body (White with black dairy patches)
            d.rounded_rectangle([cx - int(S * 14), cy - int(S * 5) + bob, cx + int(S * 11), cy + int(S * 6) + bob], radius=int(S * 4), fill=(245, 245, 248, 255), outline=(215, 215, 220, 255), width=int(S * 0.8))

            # Black Holstein Spots
            spot_col = (38, 36, 42, 255)
            d.ellipse([cx - int(S * 10), cy - int(S * 4) + bob, cx - int(S * 2), cy + int(S * 3) + bob], fill=spot_col)
            d.ellipse([cx + int(S * 2), cy - int(S * 5) + bob, cx + int(S * 8), cy + int(S * 2) + bob], fill=spot_col)

            # Cow Head (facing left)
            head_cx = cx - int(S * 13)
            head_cy = cy - int(S * 2) + bob
            d.rounded_rectangle([head_cx - int(S * 6), head_cy - int(S * 5), head_cx + int(S * 4), head_cy + int(S * 4)], radius=int(S * 3), fill=(245, 245, 248, 255))
            d.ellipse([head_cx - int(S * 5), head_cy - int(S * 4), head_cx, head_cy], fill=spot_col)

            # Pink Muzzle & Nostrils
            d.rounded_rectangle([head_cx - int(S * 7), head_cy, head_cx - int(S * 2), head_cy + int(S * 4)], radius=int(S * 1.5), fill=(248, 195, 195, 255))
            d.ellipse([head_cx - int(S * 6), head_cy + int(S * 1.5), head_cx - int(S * 5), head_cy + int(S * 2.5)], fill=(125, 75, 75, 255))
            d.ellipse([head_cx - int(S * 4), head_cy + int(S * 1.5), head_cx - int(S * 3), head_cy + int(S * 2.5)], fill=(125, 75, 75, 255))

            # Gentle Eye
            d.ellipse([head_cx - int(S * 2), head_cy - int(S * 2), head_cx, head_cy], fill=(32, 28, 25, 255))
            d.point([head_cx - int(S * 1.2), head_cy - int(S * 1.5)], fill=(255, 255, 255, 255))

            # Horns & Ears
            d.line([(head_cx - int(S * 2), head_cy - int(S * 5)), (head_cx - int(S * 3.5), head_cy - int(S * 7.5))], fill=(215, 195, 155, 255), width=int(S * 1.2))
            d.ellipse([head_cx + int(S * 2), head_cy - int(S * 4), head_cx + int(S * 5.5), head_cy - int(S * 1.5)], fill=(245, 245, 248, 255))

    save_scaled(img, "assets/characters/animals/cow.png", 96, 64)

if __name__ == "__main__":
    os.chdir(r"C:\Users\abdul\OneDrive\Documents\rpgm games")
    render_chicken()
    render_cow()
