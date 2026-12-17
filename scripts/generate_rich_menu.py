# -*- coding: utf-8 -*-
"""
Generate a crisp, designer-grade 2500x1686 px (< 1 MB) LINE Official Account
Rich Menu (6-box Large Template) for 2026東京暨湯澤滑雪之旅.
"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = r"C:\Users\tofis\Desktop\AI\Trip_202612_tokyo"
OUT_JPG = os.path.join(ROOT, "line_rich_menu.jpg")

FONT_BOLD = r"C:\Windows\Fonts\msjhbd.ttc"
FONT_REG = r"C:\Windows\Fonts\msjh.ttc"

W, H = 2500, 1686


def load_font(size, bold=False):
    path = FONT_BOLD if bold else FONT_REG
    return ImageFont.truetype(path, size=size)


def draw_icon_calendar(draw, cx, cy, r, accent):
    # Calendar body
    bw, bh = int(r * 1.15), int(r * 1.05)
    x0, y0 = cx - bw // 2, cy - bh // 2 + 6
    x1, y1 = cx + bw // 2, cy + bh // 2 + 6
    draw.rounded_rectangle([x0, y0, x1, y1], radius=20, outline=accent, width=10)
    # Top header bar
    draw.rounded_rectangle([x0, y0, x1, y0 + 38], radius=16, fill=accent)
    draw.rectangle([x0, y0 + 20, x1, y0 + 40], fill=accent)
    # Binding rings
    for ox in (-bw // 4, bw // 4):
        draw.rounded_rectangle([cx + ox - 8, y0 - 18, cx + ox + 8, y0 + 14], radius=6, fill=(248, 250, 252))
    # Big "7D" inside
    f = load_font(48, bold=True)
    bbox = draw.textbbox((0, 0), "7D", font=f)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    inner_top = y0 + 40
    inner_bot = y1 - 6
    draw.text((cx - tw // 2, inner_top + (inner_bot - inner_top - th) // 2 - bbox[1]), "7D", font=f, fill=(248, 250, 252))


def draw_icon_map(draw, cx, cy, r, accent):
    # Folded map panels + location pin
    pw, ph = int(r * 1.24), int(r * 0.92)
    x0, y0 = cx - pw // 2, cy - ph // 2 + 16
    x1, y1 = cx + pw // 2, cy + ph // 2 + 16
    m1 = x0 + pw // 3
    m2 = x0 + 2 * pw // 3
    pts = [
        (x0, y0 + 14), (m1, y0), (m2, y0 + 14), (x1, y0),
        (x1, y1 - 14), (m2, y1), (m1, y1 - 14), (x0, y1),
    ]
    draw.polygon(pts, fill=(15, 42, 46), outline=accent)
    draw.line(pts + [pts[0]], fill=accent, width=9)
    draw.line([(m1, y0 + 4), (m1, y1 - 14)], fill=accent, width=6)
    draw.line([(m2, y0 + 14), (m2, y1 - 4)], fill=accent, width=6)
    # Glowing map pin above center
    px, py = cx, cy - 22
    pr = 34
    draw.polygon([(px - pr + 4, py + 12), (px + pr - 4, py + 12), (px, py + 62)], fill=(251, 191, 36))
    draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(251, 191, 36))
    draw.ellipse([px - 14, py - 14, px + 14, py + 14], fill=(15, 23, 42))


def draw_icon_food(draw, cx, cy, r, accent):
    # Steaming ramen/unagi bowl + chopsticks
    bw = int(r * 1.22)
    by = cy + 16
    # Bowl rim & body (lower semicircle)
    draw.pieslice([cx - bw // 2, by - bw // 2, cx + bw // 2, by + bw // 2], start=0, end=180, fill=accent)
    draw.rounded_rectangle([cx - bw // 2 - 8, by - 12, cx + bw // 2 + 8, by + 10], radius=8, fill=(254, 215, 170))
    # Bowl foot
    draw.rounded_rectangle([cx - 32, by + bw // 2 - 8, cx + 32, by + bw // 2 + 12], radius=6, fill=accent)
    # Chopsticks resting diagonally
    draw.line([(cx - 48, by - 54), (cx + 76, by - 26)], fill=(248, 250, 252), width=9)
    draw.line([(cx - 36, by - 76), (cx + 78, by - 42)], fill=(248, 250, 252), width=9)
    # Steam curves
    for sx in (-34, 0, 34):
        draw.arc([cx + sx - 12, by - 96, cx + sx + 12, by - 56], start=100, end=270, fill=(253, 186, 116), width=6)


def draw_icon_gift(draw, cx, cy, r, accent):
    # Gift box + ribbon bow
    bw, bh = int(r * 1.12), int(r * 0.92)
    x0, y0 = cx - bw // 2, cy - bh // 2 + 20
    x1, y1 = cx + bw // 2, cy + bh // 2 + 20
    # Box base
    draw.rounded_rectangle([x0 + 8, y0 + 28, x1 - 8, y1], radius=14, outline=accent, width=10, fill=(45, 22, 36))
    # Lid
    draw.rounded_rectangle([x0 - 4, y0, x1 + 4, y0 + 36], radius=12, fill=accent)
    # Vertical & horizontal ribbons
    draw.rectangle([cx - 12, y0, cx + 12, y1], fill=(253, 224, 71))
    draw.rectangle([x0 + 12, (y0 + 28 + y1) // 2 - 9, x1 - 12, (y0 + 28 + y1) // 2 + 9], fill=(253, 224, 71))
    # Bow loops
    draw.ellipse([cx - 48, y0 - 38, cx + 4, y0 + 6], outline=(253, 224, 71), width=10)
    draw.ellipse([cx - 4, y0 - 38, cx + 48, y0 + 6], outline=(253, 224, 71), width=10)


def draw_icon_coupon(draw, cx, cy, r, accent):
    # Ticket shape with side notches + "%" symbol
    tw, th = int(r * 1.32), int(r * 0.88)
    x0, y0 = cx - tw // 2, cy - th // 2 + 4
    x1, y1 = cx + tw // 2, cy + th // 2 + 4
    draw.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=(45, 32, 14), outline=accent, width=10)
    # Side cutouts matching circle bg
    bg_circle = (23, 35, 62)
    nr = 22
    draw.ellipse([x0 - nr, cy + 4 - nr, x0 + nr, cy + 4 + nr], fill=bg_circle)
    draw.ellipse([x1 - nr, cy + 4 - nr, x1 + nr, cy + 4 + nr], fill=bg_circle)
    draw.arc([x0 - nr, cy + 4 - nr, x0 + nr, cy + 4 + nr], start=-90, end=90, fill=accent, width=8)
    draw.arc([x1 - nr, cy + 4 - nr, x1 + nr, cy + 4 + nr], start=90, end=270, fill=accent, width=8)
    # Dashed tear line
    tx = x0 + int(tw * 0.32)
    for dy in range(y0 + 18, y1 - 14, 20):
        draw.line([(tx, dy), (tx, min(dy + 10, y1 - 14))], fill=accent, width=5)
    # "%" text on right
    f = load_font(60, bold=True)
    bbox = draw.textbbox((0, 0), "%", font=f)
    pw, ph = bbox[2] - bbox[0], bbox[3] - bbox[1]
    rx = (tx + x1 - 12) // 2
    draw.text((rx - pw // 2, cy + 4 - ph // 2 - bbox[1]), "%", font=f, fill=(254, 240, 138))


def draw_icon_taxcheck(draw, cx, cy, r, accent):
    # Clipboard / receipt with big checkmark
    bw, bh = int(r * 0.98), int(r * 1.18)
    x0, y0 = cx - bw // 2, cy - bh // 2 + 6
    x1, y1 = cx + bw // 2, cy + bh // 2 + 6
    draw.rounded_rectangle([x0, y0, x1, y1], radius=20, fill=(32, 24, 58), outline=accent, width=10)
    # Top clip
    draw.rounded_rectangle([cx - 32, y0 - 16, cx + 32, y0 + 18], radius=10, fill=accent)
    # Two horizontal lines
    draw.line([(x0 + 26, y0 + 44), (x1 - 26, y0 + 44)], fill=(203, 213, 225), width=7)
    draw.line([(x0 + 26, y0 + 68), (x1 - 46, y0 + 68)], fill=(203, 213, 225), width=7)
    # Crisp emerald checkmark
    draw.line([(cx - 34, y1 - 48), (cx - 8, y1 - 22), (cx + 40, y1 - 70)], fill=(52, 211, 153), width=13, joint="curve")


def draw_snowflake(draw, cx, cy, r, color):
    for a in range(0, 180, 60):
        rad = math.radians(a)
        dx, dy = math.cos(rad) * r, math.sin(rad) * r
        draw.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], fill=color, width=max(2, int(r / 7)))


def build_rich_menu():
    # 1. Rich Winter Night Gradient Background
    bg = Image.new("RGB", (W, H), (7, 13, 27))
    px = bg.load()
    for y in range(H):
        t = y / float(H - 1)
        r = int(7 + 12 * t)
        g = int(15 + 18 * t)
        b = int(34 + 26 * t)
        for x in range(W):
            px[x, y] = (r, g, b)

    # 2. Soft Ambient Glows (RGBA composite)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    glows = [
        (416, 421, 380, (56, 189, 248, 36)),
        (1250, 421, 380, (16, 185, 129, 34)),
        (2083, 421, 380, (249, 115, 22, 34)),
        (416, 1264, 380, (251, 113, 133, 34)),
        (1250, 1264, 380, (245, 158, 11, 38)),
        (2083, 1264, 380, (167, 139, 250, 36)),
    ]
    for gx, gy, gr, col in glows:
        od.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=col)
    overlay = overlay.filter(ImageFilter.GaussianBlur(radius=95))

    # Decorative background snowflakes
    sd = ImageDraw.Draw(overlay)
    rng = random.Random(20261217)
    for _ in range(95):
        sx = rng.randint(20, W - 20)
        sy = rng.randint(20, H - 20)
        sr = rng.randint(3, 8)
        alpha = rng.randint(35, 110)
        sd.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(224, 242, 254, alpha))
    for sx, sy, sr in [(110, 95, 22), (833, 55, 18), (1667, 65, 20), (2400, 110, 24),
                       (120, 1590, 20), (833, 843, 24), (1667, 843, 24), (2390, 1590, 22)]:
        draw_snowflake(sd, sx, sy, sr, (186, 230, 253, 85))

    canvas = Image.alpha_composite(bg.convert("RGBA"), overlay)
    draw = ImageDraw.Draw(canvas)

    # Subtle grid divider lines between the 6 exact LINE cells
    col_x = [0, 833, 1667, 2500]
    row_y = [0, 843, 1686]
    draw.line([(833, 20), (833, H - 20)], fill=(148, 163, 184, 55), width=3)
    draw.line([(1667, 20), (1667, H - 20)], fill=(148, 163, 184, 55), width=3)
    draw.line([(20, 843), (W - 20, 843)], fill=(148, 163, 184, 55), width=3)

    cells = [
        {
            "col": 0, "row": 0,
            "title": "7 天詳細行程",
            "sub": "每日動線・A/B分隊・雨備",
            "pill": "DAY 1 ~ DAY 7",
            "accent": (56, 189, 248),
            "icon": draw_icon_calendar,
        },
        {
            "col": 1, "row": 0,
            "title": "互動地圖 ＆ 導航",
            "sub": "標記地圖・KML・Full Map",
            "pill": "東京・湯澤・輕井澤・橫濱",
            "accent": (16, 185, 129),
            "icon": draw_icon_map,
        },
        {
            "col": 2, "row": 0,
            "title": "嚴選必吃美食",
            "sub": "鰻魚飯5店・4.0星+/300+評",
            "pill": "在地名店・防雷避坑",
            "accent": (249, 115, 22),
            "icon": draw_icon_food,
        },
        {
            "col": 0, "row": 1,
            "title": "必買伴手禮",
            "sub": "20款售價入數・海關防雷",
            "pill": "含成田 T1 可買標記",
            "accent": (251, 113, 133),
            "icon": draw_icon_gift,
        },
        {
            "col": 1, "row": 1,
            "title": "外國人優惠券",
            "sub": "18大藥妝・電器・唐吉・機場",
            "pill": "最高再折 7%~8% OFF",
            "accent": (245, 158, 11),
            "icon": draw_icon_coupon,
        },
        {
            "col": 2, "row": 1,
            "title": "退稅新制＆清單",
            "sub": "2026/11/1 先付後退・裝備",
            "pill": "成田 T1 托運前必看",
            "accent": (167, 139, 250),
            "icon": draw_icon_taxcheck,
        },
    ]

    f_title = load_font(84, bold=True)
    f_sub = load_font(44, bold=False)
    f_pill = load_font(36, bold=True)

    pad = 34
    for c in cells:
        x0 = col_x[c["col"]] + pad
        x1 = col_x[c["col"] + 1] - pad
        y0 = row_y[c["row"]] + pad
        y1 = row_y[c["row"] + 1] - pad
        cx = (x0 + x1) // 2
        acc = c["accent"]

        # Card surface
        draw.rounded_rectangle(
            [x0, y0, x1, y1],
            radius=44,
            fill=(15, 25, 48, 220),
            outline=(acc[0], acc[1], acc[2], 150),
            width=5,
        )

        # Top accent stripe inside card
        bar_w = 220
        draw.rounded_rectangle(
            [cx - bar_w // 2, y0 + 20, cx + bar_w // 2, y0 + 32],
            radius=6,
            fill=(acc[0], acc[1], acc[2], 245),
        )

        # Circular icon badge
        icy = y0 + 215
        ir = 128
        draw.ellipse(
            [cx - ir, icy - ir, cx + ir, icy + ir],
            fill=(23, 35, 62, 255),
            outline=(acc[0], acc[1], acc[2], 210),
            width=6,
        )
        c["icon"](draw, cx, icy, 108, acc)

        # Main title
        tb = draw.textbbox((0, 0), c["title"], font=f_title)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        ty = icy + ir + 42
        draw.text((cx - tw // 2, ty), c["title"], font=f_title, fill=(248, 250, 252, 255))

        # Subtitle
        sb = draw.textbbox((0, 0), c["sub"], font=f_sub)
        sw, sh = sb[2] - sb[0], sb[3] - sb[1]
        sy = ty + th + 32
        draw.text((cx - sw // 2, sy), c["sub"], font=f_sub, fill=(203, 213, 225, 255))

        # Bottom highlight pill (true semi-dark tinted fill + crisp accent border)
        pb = draw.textbbox((0, 0), c["pill"], font=f_pill)
        pw, ph = pb[2] - pb[0], pb[3] - pb[1]
        pill_pad_x, pill_pad_y = 40, 18
        pill_h = ph + pill_pad_y * 2
        py_top = y1 - 122
        pill_bg = (
            int(15 * 0.78 + acc[0] * 0.22),
            int(25 * 0.78 + acc[1] * 0.22),
            int(48 * 0.78 + acc[2] * 0.22),
            255,
        )
        draw.rounded_rectangle(
            [cx - pw // 2 - pill_pad_x, py_top, cx + pw // 2 + pill_pad_x, py_top + pill_h],
            radius=pill_h // 2,
            fill=pill_bg,
            outline=(acc[0], acc[1], acc[2], 220),
            width=4,
        )
        draw.text(
            (cx - pw // 2, py_top + (pill_h - ph) // 2 - pb[1]),
            c["pill"],
            font=f_pill,
            fill=(248, 250, 252, 255),
        )

    final_rgb = canvas.convert("RGB")
    # Save optimized JPEG guaranteed < 1 MB for LINE Official Account Rich Menu upload
    for q in (92, 88, 84, 78):
        final_rgb.save(OUT_JPG, format="JPEG", quality=q, optimize=True, progressive=True)
        size_kb = os.path.getsize(OUT_JPG) / 1024.0
        if size_kb < 980:
            print(f"Saved {OUT_JPG}: {final_rgb.size}, {size_kb:.1f} KB (quality={q})")
            break


if __name__ == "__main__":
    build_rich_menu()
