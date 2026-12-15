# Generates the Campus-Memo NFT artwork (1024x1024 PNG) with PIL.
import math
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
img = Image.new("RGB", (W, H))
px = img.load()

# vertical navy gradient
top, bottom = (15, 27, 60), (45, 85, 160)
for y in range(H):
    t = y / (H - 1)
    c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
    for x in range(W):
        px[x, y] = c

d = ImageDraw.Draw(img)

def font(size, bold=True):
    for name in ("arialbd.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()

# soft glow circle behind the drone
cx, cy = W // 2, 430
for r, alpha in ((300, 20), (240, 26), (180, 34)):
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(120, 180, 255, alpha))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
    d = ImageDraw.Draw(img)

# --- drone silhouette (quadcopter, front view) ---
gold = (255, 205, 90)
silver = (225, 232, 245)
body = (235, 238, 245)

def ellipse_pts(cx, cy, rx, ry):
    pts = []
    for a in range(0, 361, 6):
        pts.append((cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))))
    return pts

# rotor arms (X shape)
for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
    d.line((cx, cy, cx + dx * 150, cy + dy * 150), fill=silver, width=16)

# rotor discs + blades
for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
    rx, ry = cx + dx * 190, cy + dy * 190
    d.ellipse((rx - 60, ry - 60, rx + 60, ry + 60), fill=(70, 90, 140), outline=gold, width=5)
    d.ellipse((rx - 22, ry - 22, rx + 22, ry + 22), fill=gold)

# central body
d.polygon(ellipse_pts(cx, cy, 105, 80), fill=body, outline=gold, width=6)
# camera gimbal
d.polygon(ellipse_pts(cx, cy + 55, 52, 34), fill=(45, 60, 95), outline=gold, width=4)
d.ellipse((cx - 22, cy + 38, cx + 22, cy + 74), fill=(25, 35, 60), outline=gold, width=3)
d.ellipse((cx - 9, cy + 49, cx + 9, cy + 67), fill=(120, 170, 235))

# landing skids
for dx in (-70, 70):
    d.line((cx + dx, cy + 85, cx + dx, cy + 135), fill=silver, width=8)
d.line((cx - 85, cy + 138, cx + 85, cy + 138), fill=silver, width=10)

# --- text ---
d.text((W // 2, 190), "HKU DRONE CLUB", font=font(54), fill=gold, anchor="mm")
d.text((W // 2, 760), "CAMPUS-MEMO", font=font(92), fill=(240, 244, 255), anchor="mm")
d.text((W // 2, 850), "Limited-Edition Commemorative NFT  ·  1 of 10", font=font(38), fill=(170, 190, 220), anchor="mm")
d.text((W // 2, 940), "COMP7610 · Sepolia · 2026", font=font(32), fill=(140, 160, 200), anchor="mm")

img.save("campus-memo.png")
print("saved campus-memo.png")
