import json
import os
import re
import subprocess
import sys
import threading
import time
import xml.etree.ElementTree as ET
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from PIL import Image

ROOT = r"C:\Users\tofis\Desktop\AI\Trip_202612_tokyo"
SCRATCH = r"C:\Users\tofis\.gemini\antigravity\brain\1e0e827e-ef1e-41b2-8bb4-2a32d5c6759e\scratch"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

os.makedirs(SCRATCH, exist_ok=True)


def check_data_js():
    print("=== 1. Checking data.js & index.html facts ===")
    with open(os.path.join(ROOT, "data.js"), "r", encoding="utf-8") as f:
        text = f.read()
    with open(os.path.join(ROOT, "index.html"), "r", encoding="utf-8") as f:
        html_text = f.read()
    with open(os.path.join(ROOT, "app.js"), "r", encoding="utf-8") as f:
        app_text = f.read()
    combined = text + "\n" + html_text + "\n" + app_text

    # Check key verified facts across website files
    must_contain = [
        "130-0003",
        "横川",
        "TR874",
        "MM621",
        "北翼",
        "16,000",
        "8,000",
        "12/19",
        "雪物嚴選",
        "雪鞋",
        "滑雪巨人",
        "PARCO 5F",
        "晴空塔 6F",
        "芝公園",
        "新豐洲",
        "泡麵博物館",
        "週二",
        "志の家",
        "太平3-19-3",
        "2026/11/1",
        "先付後退",
        "密封",
        "雨具",
        "旅遊保險",
        "醫藥包",
        "Suica",
        "玉山 Wallet",
        "PayPay",
        "唐吉訶德",
        "BicCamera",
        "松本清",
        "Fa-So-La",
        "Alpen",
        "外國人優惠券",
        "必買伴手禮",
        "浪花屋",
        "丸山珈琲",
        "澤屋果醬",
        "橫濱 HARBOUR",
        "1.5 公升",
        "1 公斤",
        "成田 T1 買得到",
        "成田 T1 買不到",
        "全站分類",
        "全目錄",
        "2013202637-aH2Ued7B",
        "liff.line.me",
        "方案 A",
        "方案 B",
        "方案 C",
        "12/21",
        "12/22",
        "連租",
        "Canyons",
    ]
    missing = [m for m in must_contain if m not in combined]
    assert not missing, f"Missing expected verified facts in website: {missing}"

    # Extract all restaurant rating & review pairs across both days and mapPins
    blocks = re.split(r"(?=\{)", text)
    rest_count = 0
    low_ratings = []
    for b in blocks:
        if 'category: "restaurant"' in b:
            rest_count += 1
            rm = re.search(r"rating:\s*([0-9.]+)", b)
            vm = re.search(r"reviews:\s*([0-9]+)", b)
            nm = re.search(r'name:\s*"([^"]+)"', b)
            name = nm.group(1) if nm else "unknown"
            rating = float(rm.group(1)) if rm else 0.0
            reviews = int(vm.group(1)) if vm else 0
            is_user_pick = "userPick: true" in b
            if rating < 4.0 or (not is_user_pick and reviews < 300):
                low_ratings.append((name, rating, reviews))
    print(f"  Verified {rest_count} restaurant entries in data.js.")
    assert rest_count >= 20, f"Expected >= 20 restaurant entries, got {rest_count}"
    assert not low_ratings, f"Restaurants failing 4.0+/300+ rule: {low_ratings}"

    # Check all image paths referenced in data.js and index.html
    img_refs = set(re.findall(r'images/[a-zA-Z0-9_\-]+\.(?:jpg|jpeg|png|webp)', combined))
    for rel in sorted(img_refs):
        full = os.path.join(ROOT, rel.replace("/", os.sep))
        assert os.path.exists(full), f"Missing image file: {full}"
        with Image.open(full) as im:
            im.verify()
        with Image.open(full) as im2:
            assert im2.size[0] >= 400, f"Image too narrow: {rel} {im2.size}"
    print(f"  All {len(img_refs)} referenced image files exist and pass PIL verification.")

    # Check static PNG outputs
    for png in ["full_map_regional.png", "full_map_tokyo_city.png", "trip_schedule_poster.png"]:
        p = os.path.join(ROOT, png)
        assert os.path.exists(p), f"Missing generated PNG: {p}"
        with Image.open(p) as im:
            print(f"  {png}: {im.size}, {os.path.getsize(p)//1024} KB")


def check_kml():
    print("=== 2. Checking 2026_tokyo_yuzawa_trip.kml ===")
    kml_path = os.path.join(ROOT, "2026_tokyo_yuzawa_trip.kml")
    tree = ET.parse(kml_path)
    root = tree.getroot()
    ns = {"k": "http://www.opengis.net/kml/2.2"}
    folders = root.findall(".//k:Folder", ns)
    placemarks = root.findall(".//k:Placemark", ns)
    styles = {s.attrib.get("id") for s in root.findall(".//k:Style", ns)}
    print(f"  Folders: {len(folders)}, Placemarks: {len(placemarks)}, Styles: {sorted(styles)}")
    assert len(folders) == 8, f"Expected 8 KML folders, got {len(folders)}"
    assert len(placemarks) >= 50, f"Expected >= 50 placemarks, got {len(placemarks)}"
    for req_style in ["hotel", "shopping", "restaurant", "attraction", "transport"]:
        assert req_style in styles, f"Missing KML style: {req_style}"

    for pm in placemarks:
        name = pm.find("k:name", ns).text
        coord_txt = pm.find(".//k:coordinates", ns).text.strip()
        lon_s, lat_s, _ = coord_txt.split(",")
        lon, lat = float(lon_s), float(lat_s)
        assert 34.5 <= lat <= 38.0 and 138.0 <= lon <= 141.0, f"Out-of-bounds coord for {name}: {lat},{lon}"
    print("  All KML coordinates fall inside valid Kanto/Niigata/Nagano bounds.")


def check_browser_render():
    print("=== 3. Checking headless Chrome desktop & mobile rendering ===")
    handler = partial(SimpleHTTPRequestHandler, directory=ROOT)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_port
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()

    try:
        url = f"http://127.0.0.1:{port}/index.html"
        desk_png = os.path.join(SCRATCH, "preview_desktop.png")
        mob_png = os.path.join(SCRATCH, "preview_mobile.png")

        # Desktop screenshot (1440x2200 at 1:1 scale)
        cmd_d = [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--force-device-scale-factor=1",
            "--window-size=1440,2200",
            f"--screenshot={desk_png}",
            "--virtual-time-budget=3500",
            url,
        ]
        res_d = subprocess.run(cmd_d, capture_output=True, text=True, timeout=60)
        assert res_d.returncode == 0 and os.path.exists(desk_png), f"Desktop screenshot failed: {res_d.stderr}"

        # Mobile screenshot (500x1800 at 1:1 scale, < 640px mobile breakpoint without Win32 min-width crop)
        cmd_m = [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--force-device-scale-factor=1",
            "--window-size=500,1800",
            f"--screenshot={mob_png}",
            "--virtual-time-budget=3500",
            url,
        ]
        res_m = subprocess.run(cmd_m, capture_output=True, text=True, timeout=60)
        assert res_m.returncode == 0 and os.path.exists(mob_png), f"Mobile screenshot failed: {res_m.stderr}"

        # Check DOM dump for JS errors / empty containers (retry once if external CDN delayed script load)
        dom = ""
        for _ in range(2):
            cmd_dom = [
                CHROME,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--dump-dom",
                "--virtual-time-budget=8000",
                url,
            ]
            res_dom = subprocess.run(cmd_dom, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
            dom = res_dom.stdout
            if "venue-card" in dom:
                break
        assert "venue-card" in dom, "Itinerary venue-cards did not render in DOM!"
        assert "festival-card" in dom, "Festival cards did not render in DOM!"
        assert "check-item" in dom, "Checklist items did not render in DOM!"
        assert "family-box" in dom, "Budget family split boxes did not render in DOM!"
        assert "coupon-card" in dom, "Coupon cards did not render in DOM!"
        assert "souvenir-card" in dom, "Souvenir cards did not render in DOM!"
        assert "airport-badge" in dom, "Airport availability badges did not render in DOM!"
        assert "quick-hub-card" in dom, "Quick hub category cards did not render in DOM!"
        assert "nav-drawer-card" in dom, "Nav drawer category cards did not render in DOM!"
        print(f"  Headless Chrome rendered all dynamic sections cleanly.")
        print(f"  Desktop screenshot: {desk_png}")
        print(f"  Mobile screenshot:  {mob_png}")
    finally:
        server.shutdown()


if __name__ == "__main__":
    check_data_js()
    check_kml()
    check_browser_render()
    print("\nALL VERIFICATION CHECKS PASSED!")
