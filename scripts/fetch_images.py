import io
import os
import time
import requests
from PIL import Image

OUT_DIR = r"C:\Users\tofis\Desktop\AI\Trip_202612_tokyo\images"
os.makedirs(OUT_DIR, exist_ok=True)

HEADERS = {
    "User-Agent": "Trip2026TokyoPlanner/1.0 (https://localhost; tofis@example.com)"
}

# Mapping: local filename -> list of Wikimedia Commons search queries (primary + fallbacks)
IMAGE_TARGETS = {
    "hero_skytree_winter.jpg": ["Tokyo Skytree night illumination", "Tokyo Skytree evening"],
    "skytree_xmas.jpg": ["Tokyo Skytree Solamachi", "Tokyo Skytree night"],
    "yakiniku_beef.jpg": ["Yakiniku Japanese grilled beef", "Wagyu yakiniku"],
    "ramen_bowl.jpg": ["Shoyu ramen Japan", "Japanese ramen bowl"],
    "sensoji_hagoita.jpg": ["Hagoita Sensoji Asakusa", "Sensoji temple Tokyo lantern"],
    "sukiyaki_wagyu.jpg": ["Sukiyaki Japanese beef", "Wagyu sukiyaki pot"],
    "tonkatsu_meal.jpg": ["Tonkatsu Japanese pork cutlet", "Tonkatsu set meal"],
    "azabudai_hills.jpg": ["Azabudai Hills Tokyo", "Tokyo Tower night view"],
    "roppongi_keyakizaka.jpg": ["Keyakizaka illumination Roppongi", "Roppongi Hills Tokyo Tower night"],
    "marunouchi_lights.jpg": ["Marunouchi illumination Tokyo", "Tokyo Station night Marunouchi"],
    "unaju_eel.jpg": ["Unaju Japanese grilled eel", "Unadon Hitsumabushi"],
    "himiko_waterbus.jpg": ["Himiko Tokyo Cruise water bus", "Sumida River water bus Asakusa"],
    "odaiba_unicorn_gundam.jpg": ["Unicorn Gundam DiverCity Odaiba", "Gundam statue Odaiba"],
    "odaiba_fireworks.jpg": ["Odaiba Rainbow Bridge night fireworks", "Rainbow Bridge Tokyo night"],
    "toyosu_senkyakubanrai.jpg": ["Toyosu Market Tokyo", "Kaisen-don Japanese seafood bowl"],
    "gala_yuzawa_ski.jpg": ["GALA Yuzawa ski resort", "Snowboard ski resort Japan"],
    "kagura_ski.jpg": ["Kagura ski resort Niigata", "Naeba Yuzawa snow mountain"],
    "echigo_yuzawa_sake.jpg": ["Echigo Yuzawa Station", "Japanese sake barrels Niigata"],
    "hegisoba.jpg": ["Hegi soba Niigata", "Japanese soba noodles tempura"],
    "onigiri_niigata.jpg": ["Onigiri Japanese rice ball", "Japanese rice balls salmon"],
    "karuizawa_ski.jpg": ["Karuizawa Prince Hotel ski resort", "Karuizawa winter snow"],
    "karuizawa_outlet.jpg": ["Karuizawa Prince Shopping Plaza", "Karuizawa station Nagano"],
    "karuizawa_church.jpg": ["Karuizawa Kogen Church", "Karuizawa Christmas illumination"],
    "kyu_karuizawa.jpg": ["Kyu-Karuizawa Ginza", "Kumoba Pond Karuizawa"],
    "shibuya_parco.jpg": ["Shibuya Parco Tokyo", "Shibuya Crossing night Tokyo"],
    "hamburg_steak.jpg": ["Japanese hamburger steak rice", "Wagyu hamburg steak"],
    "yokohama_red_brick_xmas.jpg": ["Yokohama Red Brick Warehouse night", "Yokohama Red Brick Warehouse"],
    "yokohama_minatomirai_night.jpg": ["Yokohama Minato Mirai night", "Yokohama Cosmo World night"],
    "yokohama_chinatown.jpg": ["Yokohama Chinatown gate", "Xiaolongbao dim sum"],
    "narita_airport.jpg": ["Narita International Airport Terminal 1", "Keisei Skyliner Narita"],
}


def search_wikimedia(query):
    url = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "generator": "search",
        "gsrsearch": f"{query} filetype:bitmap",
        "gsrnamespace": 6,
        "gsrlimit": 6,
        "prop": "imageinfo",
        "iiprop": "url|size|mime",
        "iiurlwidth": 900,
        "format": "json",
    }
    r = requests.get(url, params=params, headers=HEADERS, timeout=15)
    r.raise_for_status()
    data = r.json()
    pages = data.get("query", {}).get("pages", {})
    candidates = []
    for p in pages.values():
        infos = p.get("imageinfo", [])
        if not infos:
            continue
        info = infos[0]
        mime = info.get("mime", "")
        if mime not in ("image/jpeg", "image/png", "image/webp"):
            continue
        w = info.get("width", 0)
        h = info.get("height", 0)
        if w < 500 or h < 300:
            continue
        thumb = info.get("thumburl") or info.get("url")
        if thumb:
            candidates.append((w * h, thumb, p.get("title", "")))
    candidates.sort(reverse=True)
    return [c[1] for c in candidates]


def download_and_verify(url, dest_path):
    r = requests.get(url, headers=HEADERS, timeout=20)
    r.raise_for_status()
    if len(r.content) < 10000:
        raise ValueError("File too small")
    img = Image.open(io.BytesIO(r.content))
    img.verify()
    img = Image.open(io.BytesIO(r.content)).convert("RGB")
    w, h = img.size
    if w < 400:
        raise ValueError(f"Width too small: {w}")
    # Resize down nicely if huge, keep <= 1000px wide for fast loading
    if w > 1000:
        nh = int(h * 1000 / w)
        img = img.resize((1000, nh), Image.Resampling.LANCZOS)
    img.save(dest_path, "JPEG", quality=86, optimize=True)
    return img.size


def main():
    success = 0
    failed = []
    for idx, (fname, queries) in enumerate(IMAGE_TARGETS.items()):
        dest = os.path.join(OUT_DIR, fname)
        if os.path.exists(dest) and os.path.getsize(dest) > 12000:
            try:
                with Image.open(dest) as im:
                    if im.size[0] >= 400:
                        print(f"[{idx+1}/{len(IMAGE_TARGETS)}] SKIP existing {fname} {im.size}")
                        success += 1
                        continue
            except Exception:
                pass

        saved = False
        for q in queries:
            try:
                urls = search_wikimedia(q)
                for u in urls[:4]:
                    try:
                        sz = download_and_verify(u, dest)
                        print(f"[{idx+1}/{len(IMAGE_TARGETS)}] OK {fname} <- '{q}' {sz}")
                        saved = True
                        success += 1
                        break
                    except Exception:
                        continue
                if saved:
                    break
            except Exception as e:
                print(f"  query '{q}' err: {e}")
            time.sleep(0.35)

        if not saved:
            failed.append(fname)
            print(f"[{idx+1}/{len(IMAGE_TARGETS)}] FAILED {fname}")
        time.sleep(0.35)

    print(f"\nImage fetch summary: {success}/{len(IMAGE_TARGETS)} succeeded. Failed: {failed}")


if __name__ == "__main__":
    main()
