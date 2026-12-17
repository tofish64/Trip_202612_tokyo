import io
import json
import math
import os
import time
import requests
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = r"C:\Users\tofis\Desktop\AI\Trip_202612_tokyo"
COORDS_PATH = os.path.join(OUT_DIR, "scripts", "verified_coords.json")
FONT_BOLD = r"C:\Windows\Fonts\msjhbd.ttc"
FONT_REG = r"C:\Windows\Fonts\msjh.ttc"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

with open(COORDS_PATH, "r", encoding="utf-8") as f:
    COORDS = json.load(f)


def font(size, bold=False):
    path = FONT_BOLD if bold else FONT_REG
    return ImageFont.truetype(path, size=size)


def latlng_to_pixel_global(lat, lng, zoom, tile_size):
    siny = math.sin(lat * math.pi / 180.0)
    siny = min(max(siny, -0.9999), 0.9999)
    x = tile_size * (0.5 + lng / 360.0) * (2 ** zoom)
    y = tile_size * (0.5 - math.log((1 + siny) / (1 - siny)) / (4 * math.pi)) * (2 ** zoom)
    return x, y


def fetch_tile(z, x, y, draw_size):
    max_t = 2 ** z
    x_wrapped = x % max_t
    if y < 0 or y >= max_t:
        return Image.new("RGB", (draw_size, draw_size), (226, 232, 240))
    urls = [
        f"https://cyberjapandata.gsi.go.jp/xyz/pale/{z}/{x_wrapped}/{y}.png",
        f"https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x_wrapped}",
    ]
    for u in urls:
        try:
            r = requests.get(u, headers=HEADERS, timeout=12)
            if r.status_code == 200 and len(r.content) > 1500:
                im = Image.open(io.BytesIO(r.content)).convert("RGB")
                if im.size != (draw_size, draw_size):
                    im = im.resize((draw_size, draw_size), Image.Resampling.LANCZOS)
                return im
        except Exception:
            continue
    return Image.new("RGB", (draw_size, draw_size), (226, 232, 240))


def build_basemap(center_lat, center_lng, zoom, width, height, draw_tile_size=256):
    cx, cy = latlng_to_pixel_global(center_lat, center_lng, zoom, draw_tile_size)
    top_left_x = cx - width / 2
    top_left_y = cy - height / 2

    tx_min = int(math.floor(top_left_x / draw_tile_size))
    tx_max = int(math.floor((top_left_x + width) / draw_tile_size))
    ty_min = int(math.floor(top_left_y / draw_tile_size))
    ty_max = int(math.floor((top_left_y + height) / draw_tile_size))

    canvas = Image.new("RGB", (width, height), (226, 232, 240))
    for tx in range(tx_min, tx_max + 1):
        for ty in range(ty_min, ty_max + 1):
            tile = fetch_tile(zoom, tx, ty, draw_tile_size)
            px = int(round(tx * draw_tile_size - top_left_x))
            py = int(round(ty * draw_tile_size - top_left_y))
            canvas.paste(tile, (px, py))
            time.sleep(0.02)

    def project(lat, lng):
        gx, gy = latlng_to_pixel_global(lat, lng, zoom, draw_tile_size)
        return int(round(gx - top_left_x)), int(round(gy - top_left_y))

    return canvas, project


def draw_dashed_line(draw, p1, p2, color, width=6, dash=18, gap=10):
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    dist = math.hypot(dx, dy)
    if dist < 1:
        return
    ux, uy = dx / dist, dy / dist
    cur = 0
    while cur < dist:
        nxt = min(cur + dash, dist)
        s = (p1[0] + ux * cur, p1[1] + uy * cur)
        e = (p1[0] + ux * nxt, p1[1] + uy * nxt)
        draw.line([s, e], fill=color, width=width)
        cur += dash + gap


def draw_arrow_segment(draw, p1, p2, color, width=6, dashed=False):
    if dashed:
        draw_dashed_line(draw, p1, p2, color, width=width)
    else:
        draw.line([p1, p2], fill=color, width=width)
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    dist = math.hypot(dx, dy)
    if dist < 40:
        return
    ux, uy = dx / dist, dy / dist
    mx, my = p1[0] + dx * 0.58, p1[1] + dy * 0.58
    sz = 14
    left = (mx - ux * sz - uy * sz * 0.65, my - uy * sz + ux * sz * 0.65)
    right = (mx - ux * sz + uy * sz * 0.65, my - uy * sz - ux * sz * 0.65)
    draw.polygon([(mx + ux * 5, my + uy * 5), left, right], fill=color)


def draw_cat_marker(draw, x, y, category, r=19):
    colors = {
        "hotel": (234, 179, 8),
        "shopping": (56, 189, 248),
        "restaurant": (249, 115, 22),
        "attraction": (37, 99, 235),
        "transport": (22, 163, 74),
    }
    fill = colors.get(category, (37, 99, 235))
    draw.ellipse([x - r + 2, y - r + 3, x + r + 2, y + r + 3], fill=(15, 23, 42))
    draw.ellipse([x - r, y - r, x + r, y + r], fill=fill, outline=(255, 255, 255), width=3)

    w = (255, 255, 255)
    if category == "hotel":
        draw.rectangle([x - 9, y - 1, x + 9, y + 5], fill=w)
        draw.rectangle([x - 9, y - 6, x - 6, y + 7], fill=w)
        draw.rectangle([x + 6, y + 1, x + 9, y + 7], fill=w)
        draw.rectangle([x - 5, y - 5, x, y - 2], fill=w)
    elif category == "shopping":
        draw.rectangle([x - 7, y - 3, x + 7, y + 8], fill=w)
        draw.arc([x - 4, y - 9, x + 4, y + 1], start=180, end=360, fill=w, width=2)
    elif category == "restaurant":
        draw.line([(x - 4, y - 8), (x - 4, y + 8)], fill=w, width=2)
        draw.line([(x - 7, y - 8), (x - 7, y - 2)], fill=w, width=2)
        draw.line([(x - 1, y - 8), (x - 1, y - 2)], fill=w, width=2)
        draw.line([(x + 4, y - 8), (x + 4, y + 8)], fill=w, width=2)
        draw.polygon([(x + 4, y - 8), (x + 8, y - 2), (x + 4, y)], fill=w)
    elif category == "attraction":
        draw.ellipse([x - 8, y - 8, x + 8, y + 8], outline=w, width=2)
        draw.line([(x - 8, y), (x + 8, y)], fill=w, width=1)
        draw.line([(x, y - 8), (x, y + 8)], fill=w, width=1)
        draw.line([(x - 5, y + 7), (x, y)], fill=w, width=2)
        draw.line([(x + 5, y + 7), (x, y)], fill=w, width=2)
    else:
        draw.rounded_rectangle([x - 6, y - 8, x + 6, y + 5], radius=2, fill=w)
        draw.rectangle([x - 4, y - 5, x + 4, y - 1], fill=fill)
        draw.line([(x - 5, y + 5), (x - 8, y + 9)], fill=w, width=2)
        draw.line([(x + 5, y + 5), (x + 8, y + 9)], fill=w, width=2)


def draw_label(draw, x, y, text, dx=26, dy=-14, bg=(15, 23, 42), border=(248, 250, 252)):
    f = font(21, bold=True)
    bbox = draw.textbbox((0, 0), text, font=f)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    lx = x + dx
    ly = y + dy - th // 2
    pad_x, pad_y = 11, 6
    anchor_x = lx if dx >= 0 else lx + tw + pad_x * 2
    draw.line([(x, y), (anchor_x, ly + th // 2 + pad_y)], fill=bg, width=3)
    draw.rounded_rectangle(
        [lx, ly, lx + tw + pad_x * 2, ly + th + pad_y * 2],
        radius=8,
        fill=bg,
        outline=border,
        width=2,
    )
    draw.text((lx + pad_x, ly + pad_y - 2), text, font=f, fill=(255, 255, 255))


def draw_header_and_legend(img, title, subtitle, route_legend):
    draw = ImageDraw.Draw(img)
    w, h = img.size
    draw.rectangle([0, 0, w, 108], fill=(11, 19, 43))
    draw.line([(0, 108), (w, 108)], fill=(245, 158, 11), width=4)
    draw.text((34, 16), title, font=font(38, bold=True), fill=(255, 255, 255))
    draw.text((36, 66), subtitle, font=font(21, bold=False), fill=(186, 230, 253))

    box_w, box_h = 620, 368
    bx0, by0 = w - box_w - 28, h - box_h - 28
    draw.rounded_rectangle([bx0, by0, w - 28, h - 28], radius=16, fill=(11, 19, 43), outline=(56, 189, 248), width=3)
    draw.text((bx0 + 22, by0 + 16), "圖例說明 (我的地圖 5大分類 & 動線)", font=font(22, bold=True), fill=(253, 230, 138))

    cats = [
        ("hotel", "住宿點 (黃色床鋪) — 墨田區橫川民宿 6晚"),
        ("shopping", "商場購物 (淺藍購物袋) — 雪物嚴選/PARCO/Outlet"),
        ("restaurant", "餐廳美食 (橘色刀叉) — Google 4.0★+ / 300+則"),
        ("attraction", "景點樂園 (藍色摩天輪) — 雪場/煙火/聖誕市集"),
        ("transport", "交通樞紐 (綠色火車/機場) — 新幹線/車站/成田T1"),
    ]
    cy = by0 + 56
    for cat, label in cats:
        draw_cat_marker(draw, bx0 + 38, cy + 12, cat, r=12)
        draw.text((bx0 + 64, cy), label, font=font(18, bold=False), fill=(241, 245, 249))
        cy += 34

    cy += 10
    for color, rlabel in route_legend:
        draw.line([(bx0 + 26, cy + 12), (bx0 + 66, cy + 12)], fill=color, width=6)
        draw.text((bx0 + 78, cy), rlabel, font=font(18, bold=True), fill=(226, 232, 240))
        cy += 28


def make_regional_map():
    print("Rendering full_map_regional.png ...")
    # Zoom 10 with 256px tiles frames 35.3..37.05 cleanly inside 2400x1600
    img, proj = build_basemap(36.24, 139.58, zoom=10, width=2400, height=1600, draw_tile_size=256)
    draw = ImageDraw.Draw(img)

    routes = [
        ("narita_t1", "minshuku_yokokawa", (245, 158, 11), False),
        ("tokyo_station", "echigo_yuzawa_station", (37, 99, 235), False),
        ("echigo_yuzawa_station", "gala_yuzawa_station", (37, 99, 235), False),
        ("echigo_yuzawa_station", "kagura_mitsumata", (147, 51, 234), True),
        ("tokyo_station", "karuizawa_station", (14, 165, 233), False),
        ("shibuya_station", "yokohama_red_brick", (22, 163, 74), False),
        ("yokohama_station", "kinshicho_station", (22, 163, 74), True),
    ]
    for a, b, col, dashed in routes:
        p1 = proj(COORDS[a]["lat"], COORDS[a]["lng"])
        p2 = proj(COORDS[b]["lat"], COORDS[b]["lng"])
        draw_arrow_segment(draw, p1, p2, col, width=7, dashed=dashed)

    markers = [
        ("gala_yuzawa_station", "attraction", "D5-6 首選: GALA湯澤連滑2天 (12/21-22)", (28, -32)),
        ("echigo_yuzawa_station", "shopping", "JR越後湯澤 / 雪物嚴選(改期連租2天)", (28, 6)),
        ("kagura_mitsumata", "attraction", "備案/D6進階: 神樂滑雪場 (巴士20分)", (28, 42)),
        ("karuizawa_station", "transport", "D4 方案B: 輕井澤駅 / Outlet & 王子雪場", (-445, -24)),
        ("hoshino_sonmin", "attraction", "D4 方案B: 星野榆樹街點燈(週日教會抽籤)", (-445, 26)),
        ("minshuku_yokokawa", "hotel", "6晚住宿: 墨田橫川民宿 / 晴空塔", (30, -56)),
        ("tokyo_station", "transport", "東京駅 (上越/北陸新幹線轉乘)", (-365, -34)),
        ("shibuya_parco", "shopping", "D4 方案A: 澀谷PARCO 5F 鋼彈基地", (-365, 16)),
        ("divercity_gundam", "attraction", "D3 台場鋼彈 & 19:00音樂煙火", (28, 12)),
        ("yokohama_red_brick", "attraction", "D4 方案A: 橫濱泡麵館(週日開)+紅磚市集", (-455, 28)),
        ("narita_t1", "transport", "D1/D7 成田機場T1 (酷航南翼/樂桃北翼)", (-320, -48)),
    ]
    for key, cat, lbl, (dx, dy) in markers:
        px, py = proj(COORDS[key]["lat"], COORDS[key]["lng"])
        draw_cat_marker(draw, px, py, cat, r=19)
        draw_label(draw, px, py, lbl, dx=dx, dy=dy)

    draw_header_and_legend(
        img,
        "2026東京暨湯澤滑雪之旅 — 關東＋越後湯澤廣域 Full Map 動線總圖",
        "2026/12/17–12/23 (7天6夜) ｜ JR東京廣域周遊券 3日 (D4 A/B/C自選 ＋ D5-6 越後湯澤連滑2天)",
        [
            ((37, 99, 235), "Day 5-6 上越新幹線：東京 <-> 越後湯澤連滑2天 (約74分)"),
            ((14, 165, 233), "Day 4 方案B 北陸新幹線：東京 <-> 輕井澤 (約65分)"),
            ((22, 163, 74), "Day 4 方案A JR線：澀谷 -> 橫濱 -> 錦糸町一車直達"),
            ((245, 158, 11), "Day 1/7 京成Access特急：押上 <-> 成田T1 (55分)"),
        ],
    )
    out = os.path.join(OUT_DIR, "full_map_regional.png")
    img.save(out, "PNG", optimize=True)
    print(f"Saved {out}")


def make_city_map():
    print("Rendering full_map_tokyo_city.png ...")
    # Zoom 12 with 320px draw_tile_size frames Asakusa/Oshiage (35.72) down to Yokohama Chinatown (35.44) cleanly
    img, proj = build_basemap(35.588, 139.735, zoom=12, width=2400, height=1600, draw_tile_size=320)
    draw = ImageDraw.Draw(img)

    city_routes = [
        ("minshuku_yokokawa", "sensoji", (236, 72, 153), False),
        ("sensoji", "azabudai_teamlab", (236, 72, 153), False),
        ("azabudai_teamlab", "roppongi_keyakizaka", (236, 72, 153), False),
        ("komagata_maekawa", "asakusa_pier", (249, 115, 22), False),
        ("asakusa_pier", "odaiba_seaside_park", (249, 115, 22), False),
        ("odaiba_seaside_park", "toyosu_senkyakubanrai", (249, 115, 22), True),
        ("shibuya_parco", "yokohama_station", (22, 163, 74), False),
        ("yokohama_station", "yokohama_red_brick", (22, 163, 74), False),
        ("yokohama_red_brick", "yokohama_chinatown_manchinro", (22, 163, 74), False),
    ]
    for a, b, col, dashed in city_routes:
        p1 = proj(COORDS[a]["lat"], COORDS[a]["lng"])
        p2 = proj(COORDS[b]["lat"], COORDS[b]["lng"])
        draw_arrow_segment(draw, p1, p2, col, width=6, dashed=dashed)

    city_markers = [
        ("minshuku_yokokawa", "hotel", "住宿: 墨田橫川民宿 & 晴空塔聖誕(D1)", (30, -24)),
        ("yakiniku_kokokara", "restaurant", "錦糸町美食圈: 燒肉ここから / 双麺", (30, 20)),
        ("sensoji", "attraction", "D2 淺草寺羽子板市 & 今半壽喜燒", (-365, -34)),
        ("komagata_maekawa", "restaurant", "D3 駒形前川鰻魚飯 & 水上巴士碼頭", (-395, 14)),
        ("marunouchi_nakadori", "shopping", "東京駅 / 丸之內點燈(雨天備案)", (-335, -18)),
        ("azabudai_teamlab", "attraction", "D2 麻布台 teamLab & 聖誕市集", (30, -14)),
        ("roppongi_keyakizaka", "attraction", "D2 六本木櫸坂通點燈 & 入鹿拉麵", (-365, 28)),
        ("shibuya_parco", "shopping", "D4 方案A: 澀谷PARCO 5F鋼彈 / 極味や", (-425, -22)),
        ("toyosu_senkyakubanrai", "attraction", "D3 B隊: 豐洲千客萬來 & 新豐洲市集", (30, -10)),
        ("divercity_gundam", "shopping", "D3 A隊: 台場DiverCity & 19:00音樂煙火", (30, 30)),
        ("yokohama_red_brick", "attraction", "D4 方案A: 橫濱泡麵館(週日開)+紅磚市集", (30, -24)),
        ("yokohama_chinatown_manchinro", "restaurant", "D4 方案A: 橫濱中華街(萬珍樓/謝甜記) & 勝烈庵", (30, 22)),
    ]
    for key, cat, lbl, (dx, dy) in city_markers:
        px, py = proj(COORDS[key]["lat"], COORDS[key]["lng"])
        draw_cat_marker(draw, px, py, cat, r=19)
        draw_label(draw, px, py, lbl, dx=dx, dy=dy)

    draw_header_and_legend(
        img,
        "2026東京暨湯澤滑雪之旅 — 東京市區・台場・橫濱詳細 Full Map",
        "以墨田區橫川民宿(押上/錦糸町雙核心)為樞紐，優化單向無折返動線",
        [
            ((236, 72, 153), "Day 2 淺草羽子板市 -> 麻布台之丘 -> 六本木點燈"),
            ((249, 115, 22), "Day 3 淺草鰻魚飯 -> 水上巴士 -> 台場/豐洲 -> 煙火"),
            ((22, 163, 74), "Day 4 方案A 澀谷PARCO -> 橫濱泡麵館＆紅磚聖誕市集"),
        ],
    )
    out = os.path.join(OUT_DIR, "full_map_tokyo_city.png")
    img.save(out, "PNG", optimize=True)
    print(f"Saved {out}")


def wrap_text(draw, text, f, max_w):
    lines = []
    cur = ""
    for ch in text:
        test = cur + ch
        if draw.textlength(test, font=f) <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = ch
    if cur:
        lines.append(cur)
    return lines


def make_schedule_poster():
    print("Rendering trip_schedule_poster.png ...")
    W, H = 2200, 3280
    img = Image.new("RGB", (W, H), (7, 13, 27))
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, W, 290], fill=(15, 23, 42))
    draw.line([(0, 290), (W, 290)], fill=(245, 158, 11), width=6)
    draw.text((70, 42), "2026東京暨湯澤滑雪之旅 · 一頁式完整規劃總表", font=font(56, bold=True), fill=(255, 255, 255))
    draw.text(
        (72, 124),
        "2026/12/17 (四) ~ 12/23 (三)  ｜  7天6夜  ｜  5大1小 (家庭1: 2大1小 · 家庭2: 2大 · 家庭3: 1大)",
        font=font(28, bold=True),
        fill=(125, 211, 252),
    )
    draw.text(
        (72, 178),
        "去程: 酷航 TR874 (14:25 TPE -> 18:30 成田T1南翼)   ｜   返程: 樂桃 MM621 (12:50 成田T1北翼4F -> 16:15 TPE)",
        font=font(24, bold=False),
        fill=(253, 230, 138),
    )
    draw.text(
        (72, 224),
        "住宿(6晚): 〒130-0003 東京都墨田区横川4-9-14 (押上駅5-7分 / 錦糸町10-12分)   ｜   已購 JR東京廣域周遊券3日 (12/20–22)",
        font=font(24, bold=False),
        fill=(203, 213, 225),
    )

    y = 330
    draw.text((70, y), "一、7 天核心行程動線總覽（含雨天 / 無雪備案）", font=font(34, bold=True), fill=(56, 189, 248))
    y += 58

    cols = [
        ("日期 / 星期", 210),
        ("上午 / 下午重點行程", 640),
        ("晚上 / 冬季限定活動", 490),
        ("嚴選必吃名店 (4★+/300+評)", 410),
        ("[備案] 雨天 / 無雪備案", 310),
    ]
    x0 = 70
    cx = x0
    draw.rectangle([x0, y, W - 70, y + 60], fill=(30, 41, 59), outline=(56, 189, 248), width=2)
    for cname, cw in cols:
        draw.text((cx + 14, y + 14), cname, font=font(22, bold=True), fill=(253, 230, 138))
        cx += cw
    y += 60

    rows = [
        (
            "Day 1\n12/17 (四)",
            "18:30 抵成田T1南翼 -> 搭京成Access特急(約55分)直達押上 -> 民宿Check-in -> LIFE超市採買",
            "晴空塔城「夢想聖誕 2026」點燈(至23:00)＆4F聖誕市集散步",
            "焼肉ここから錦糸町(4.3★) 或 双麺錦糸町拉麵(4.1★)",
            "全為押上/錦糸町室內＆地下連通道，雨天無影響",
        ),
        (
            "Day 2\n12/18 (五)",
            "淺草寺「歲之市・羽子板市」(12/18最盛日) -> 下午麻布台之丘「teamLab Borderless」(需先訂票)",
            "麻布台聖誕市集(19店) -> 六本木櫸坂通97萬燈＆東京鐵塔同框 / 芝公園聖誕市集",
            "淺草今半壽喜燒(4.4★) / じゅうろく豬排(4.6★) / 入鹿TOKYO(4.4★)",
            "teamLab全室內＋麻布台/六本木Hills地下美食連通免淋雨",
        ),
        (
            "Day 3\n12/19 (六)",
            "11:30 淺草/墨田頂級鰻魚飯 -> 隅田川水上巴士直達台場 -> A隊:DiverCity鋼彈 / B隊:豐洲千客萬來+足湯",
            "18:15 台場海濱公園會合 -> 19:00「台場彩虹音樂煙火」(1,300發免費)",
            "駒形前川(4.1★) / 志の家(4.6★) / 備長(4.3★) / 相馬水產 / KUA`AINA",
            "水上巴士有棚；DiverCity＆Aqua City＆千客萬來皆室內商場",
        ),
        (
            "Day 4\n12/20 (日)\n[JR D1]",
            "[A]澀谷PARCO 5F新鋼彈+6F任天堂 -> 橫濱泡麵館(週日有開!)+AIR CABIN  [B]北陸新幹線->輕井澤Outlet+雲場池+舊輕井澤  [C]三家庭自由分隊!",
            "[A]橫濱紅磚聖誕市集(8歲免票)+YORUNOYO光雕  [B]星野榆樹街點燈(週日教會須抽籤)",
            "[A]極味や(4.1★)/勝烈庵(4.2★)/萬珍樓  [B]川上庵(4.1★)/村民食堂(4.1★)/明治亭",
            "[A]PARCO/泡麵館/中華街全室內 [B]Outlet 240+店有雨棚+溫泉 [C]雙城各取所需免爭執",
        ),
        (
            "Day 5\n12/21 (一)\n[JR D2]",
            "搶教練搭06:08首班とき301(自練07:04)->越後湯澤西口「雪物嚴選」連租2天取具 -> GALA/神樂滑雪 Day 1",
            "16:00 雪具寄放雪物嚴選烘乾 -> CoCoLo爆彈飯糰＆駅內酒風呂泡湯消疲勞 -> 19:15返東京貼貼布",
            "爆彈飯糰雪ん洞(4.3★) / そば処 中野屋へぎそば(4.2★・EPARK抽號)",
            "現場中英教練90%滿!務必先問滑雪巨人/Canyons/JSKI;沒教練先在免費魔毯練推坡煞車",
        ),
        (
            "Day 6\n12/22 (二)\n[JR D3]",
            "睡飽晚1hr搭07:04/07:48新幹線 -> 雪物嚴選秒領烘乾暖靴 -> GALA續滑進階 OR 轉搭巴士挑戰神樂深粉雪 Day 2!",
            "16:00 歸還裝備(19:00前) -> ぽんしゅ館¥500清酒試飲＆掃新鮮笹團子(隔天帶回台超鮮!) -> 返東京打包",
            "越後とんかつ 人参亭麻糬豬排(4.3★・冬季無休) / 越後維新沾麵(4.1★)",
            "不想連滑2天可改越後湯澤泡湯+CoCoLo美食逛街;JR券單靠D5+D6兩趟滑雪就淨賺¥6.8萬+!",
        ),
        (
            "Day 7\n12/23 (三)",
            "08:00 退房 -> 08:25押上Access特急(55分) -> 09:30抵成田T1 4F(先KIOSK/VJW辦免稅確認->再北翼4F樂桃報到)",
            "出境免稅店採買 Tokyo Banana / NY Perfect Cheese / ROYCE -> 12:50起飛返台",
            "成田T1出境前後和食/拉麵/星巴克輕鬆吃",
            "全室內鐵道＋機場直結，風雨無阻準時返台",
        ),
    ]

    f_cell = font(19, bold=False)
    f_cell_b = font(20, bold=True)
    for idx, row in enumerate(rows):
        row_h = 152
        bg = (15, 23, 42) if idx % 2 == 0 else (20, 31, 56)
        draw.rectangle([x0, y, W - 70, y + row_h], fill=bg, outline=(51, 65, 85), width=1)
        cx = x0
        for c_i, ((_, cw), val) in enumerate(zip(cols, row)):
            f_use = f_cell_b if c_i == 0 else f_cell
            color_use = (125, 211, 252) if c_i == 0 else ((253, 230, 138) if c_i == 3 else (241, 245, 249))
            lines = []
            for para in val.split("\n"):
                lines.extend(wrap_text(draw, para, f_use, cw - 24))
            ty = y + 12
            for ln in lines[:6]:
                draw.text((cx + 12, ty), ln, font=f_use, fill=color_use)
                ty += 24
            cx += cw
        y += row_h

    y += 45
    draw.text((70, y), "二、12/21-22 連滑兩天決策樹（[緊急]速改雪物嚴選日期至12/21-22＋急找教練）", font=font(34, bold=True), fill=(56, 189, 248))
    y += 56

    plans = [
        ("Plan A 首選", "越後湯澤 連滑2天", "12/21-22 西口雪物嚴選連租2天(12/21晚寄放烘乾)，D1滑GALA基礎、D2續滑GALA或轉神樂！速問滑雪巨人/Canyons教練。", (16, 185, 129)),
        ("Plan B 備案1", "神樂滑雪場 かぐら", "11/28已開山海拔高深雪穩。若GALA未開/強風，東口1號站搭南越後巴士(約20分，備日圓現金)往三俁站滑行。", (56, 189, 248)),
        ("Plan C 備案2", "輕井澤王子滑雪場", "若湯澤雙雪場皆停滑，提早通知雪物嚴選退改，搭北陸新幹線赴輕井澤(10/31人工雪開山)，南口步行10分開滑。", (245, 158, 11)),
        ("Plan D 備案3", "無雪美食溫泉純逛", "若三座雪場皆無法滑：D5逛越後湯澤清酒500円試飲/溫泉/爆彈飯糰；D6逛輕井澤Outlet 240+店＋星野聖誕夜！", (251, 113, 133)),
    ]
    pw = 495
    px = 70
    for badge, title, desc, col in plans:
        draw.rounded_rectangle([px, y, px + pw, y + 235], radius=14, fill=(15, 23, 42), outline=col, width=3)
        draw.text((px + 20, y + 16), badge, font=font(20, bold=True), fill=col)
        draw.text((px + 20, y + 48), title, font=font(26, bold=True), fill=(255, 255, 255))
        ty = y + 92
        for ln in wrap_text(draw, desc, font(19, bold=False), pw - 40):
            draw.text((px + 20, ty), ln, font=font(19, bold=False), fill=(203, 213, 225))
            ty += 26
        px += pw + 26

    y += 280
    draw.text((70, y), "三、高／中／低三等級預算預估（含預估機酒 + JR廣域3日 + 滑雪 + 餐飲購物，匯率0.215）", font=font(34, bold=True), fill=(56, 189, 248))
    y += 56

    tiers = [
        ("[高級] 高級貴婦團", "總額約 NT$ 316,000（6人）", "家庭1(2大1小): ~15.2萬 ｜ 家庭2(2大): ~10.9萬 ｜ 家庭3(1大): ~5.5萬\n亮點：淺草今半午膳、駒形前川/尾花鰻魚、萬珍樓粵菜、ろぐ亭和牛、teamLab彈性票", (245, 158, 11)),
        ("[推薦] 平民團 (標準配置)", "總額約 NT$ 257,000（6人）", "家庭1(2大1小): ~12.4萬 ｜ 家庭2(2大): ~8.9萬 ｜ 家庭3(1大): ~4.4萬\n亮點：備長/駒形前川鰻魚飯、知名百名店豬排與拉麵、Outlet適度採購、完整聖誕活動", (56, 189, 248)),
        ("[省錢] 經濟團", "總額約 NT$ 217,500（6人）", "家庭1(2大1小): ~10.5萬 ｜ 家庭2(2大): ~7.5萬 ｜ 家庭3(1大): ~3.7萬\n亮點：善用超市早餐、拉麵/飯糰/平民食堂美食、免費點燈與煙火、精準必買伴手禮", (16, 185, 129)),
    ]
    tw = 665
    tx = 70
    for name, total, desc, col in tiers:
        draw.rounded_rectangle([tx, y, tx + tw, y + 250], radius=14, fill=(15, 23, 42), outline=col, width=3)
        draw.text((tx + 22, y + 18), name, font=font(26, bold=True), fill=(255, 255, 255))
        draw.text((tx + 22, y + 58), total, font=font(26, bold=True), fill=col)
        ty = y + 105
        for para in desc.split("\n"):
            for ln in wrap_text(draw, para, font(19, bold=False), tw - 44):
                draw.text((tx + 22, ty), ln, font=font(19, bold=False), fill=(203, 213, 225))
                ty += 25
        tx += tw + 32

    y += 295
    draw.rounded_rectangle([70, y, W - 70, H - 55], radius=16, fill=(17, 27, 49), outline=(148, 163, 184), width=2)
    draw.text((96, y + 22), "四、行前關鍵 Check List ＆ 2026/11/1 免稅新制防雷總提醒", font=font(30, bold=True), fill=(253, 230, 138))
    notes = [
        "1. 必備行前 6 項：旅遊保險(確認含滑雪理賠)、雨具(摺疊傘/雨衣)、個人藥品＆基本醫藥包(含英文藥單/暈車藥)、預先下載 App(乘換案内/VJW/EPARK/GO)、Suica NFC(大人Apple Wallet/8歲買兒童實體半價卡)、玉山Wallet綁定PayPay(開通日幣直接付)。",
        "2. 緊急改期 3 件事：(1)立刻改「雪物嚴選」為 12/21-22 連租2天(單板/雪鞋/雪衣褲)並問12/21晚寄放烘乾；(2)新幹線改劃 12/21-22 東京-越後湯澤；(3)速問滑雪巨人/Canyons/JSKI 12/21-22教練(現場90%滿，無教練請在魔毯安全自練)。",
        "3. 2026/11/1 免稅新制(先付後退)：市區先付含稅價並掃收據QR綁定退款；已取消消耗品密封袋與50萬上限(維持未稅¥5,000)。12/23 抵成田 T1 4F【托運行李前】必須先用 KIOSK 或連稅關Wi-Fi用VJW確認，綠燈再赴北翼4F樂桃托運！",
        "4. 重要亮點＆防雷：樂桃回程在【成田 T1 北翼 4F】非 T3(12:00關櫃)；12/20(日)選方案A【橫濱泡麵博物館週日有營業！】選方案B輕井澤【高原教會週日採抽選制】；12/22 湯澤買笹團子隔天帶回台超新鮮！",
    ]
    ny = y + 76
    for n in notes:
        for ln in wrap_text(draw, n, font(21, bold=False), W - 200):
            draw.text((96, ny), ln, font=font(21, bold=False), fill=(226, 232, 240))
            ny += 30
        ny += 10

    out = os.path.join(OUT_DIR, "trip_schedule_poster.png")
    img.save(out, "PNG", optimize=True)
    print(f"Saved {out}")


def main():
    make_regional_map()
    make_city_map()
    make_schedule_poster()


if __name__ == "__main__":
    main()
