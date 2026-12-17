import json
import time
import urllib.parse
import requests

USER_AGENT = "Trip2026TokyoPlanner/1.0 (https://localhost; travel-planning-verification)"

# Key locations with fallback / curated coordinates to verify via Nominatim
PLACES = {
    # Accommodation
    "minshuku_yokokawa": {
        "name": "墨田橫川民宿 (橫川4-9-14)",
        "query": "東京都墨田区横川4-9-14",
        "fallback": [35.70535, 139.81525],
    },
    # Transport hubs
    "narita_t1": {
        "name": "成田國際機場 第1航廈",
        "query": "Narita International Airport Terminal 1, Chiba, Japan",
        "fallback": [35.76472, 140.38639],
    },
    "oshiage_station": {
        "name": "押上駅 (晴空塔前)",
        "query": "押上駅, 東京都墨田区",
        "fallback": [35.71066, 139.81327],
    },
    "kinshicho_station": {
        "name": "JR 錦糸町駅",
        "query": "錦糸町駅, 東京都墨田区",
        "fallback": [35.69672, 139.81417],
    },
    "tokyo_station": {
        "name": "JR 東京駅",
        "query": "東京駅, 東京都千代田区",
        "fallback": [35.68124, 139.76712],
    },
    "asakusa_pier": {
        "name": "淺草水上巴士乘船處 (吾妻橋)",
        "query": "東京都台東区花川戸1-1-1",
        "fallback": [35.71042, 139.79812],
    },
    "echigo_yuzawa_station": {
        "name": "JR 越後湯澤駅",
        "query": "越後湯沢駅, 新潟県",
        "fallback": [36.93616, 138.80964],
    },
    "gala_yuzawa_station": {
        "name": "GALA 湯澤駅 / GALA湯澤滑雪場",
        "query": "ガーラ湯沢駅, 新潟県",
        "fallback": [36.95085, 138.79971],
    },
    "karuizawa_station": {
        "name": "JR 輕井澤駅",
        "query": "軽井沢駅, 長野県",
        "fallback": [36.34263, 138.63497],
    },
    "tokyo_teleport_station": {
        "name": "臨海線 東京電訊駅",
        "query": "東京テレポート駅, 東京都港区",
        "fallback": [35.62778, 139.77917],
    },
    "shibuya_station": {
        "name": "JR 澀谷駅",
        "query": "渋谷駅, 東京都渋谷区",
        "fallback": [35.65803, 139.70164],
    },
    "sakuragicho_station": {
        "name": "JR 櫻木町駅",
        "query": "桜木町駅, 神奈川県横浜市",
        "fallback": [35.45088, 139.63117],
    },
    "yokohama_station": {
        "name": "JR 橫濱駅",
        "query": "横浜駅, 神奈川県横浜市",
        "fallback": [35.46583, 139.62230],
    },
    # Day 1
    "life_oshiage": {
        "name": "LIFE セントラルスクエア押上駅前店",
        "query": "東京都墨田区押上1-10-3",
        "fallback": [35.71005, 139.81475],
    },
    "skytree_town": {
        "name": "東京晴空塔城 Solamachi",
        "query": "東京スカイツリー, 東京都墨田区",
        "fallback": [35.71006, 139.81070],
    },
    "yakiniku_kokokara": {
        "name": "焼肉ここから 錦糸町本店",
        "query": "東京都墨田区江東橋2-6-14",
        "fallback": [35.69462, 139.81302],
    },
    "somen_kinshicho": {
        "name": "双麺 錦糸町本店",
        "query": "東京都墨田区錦糸1-4-10",
        "fallback": [35.69792, 139.81242],
    },
    "mengyo_kinshicho": {
        "name": "真鯛らーめん 麺魚 錦糸町本店",
        "query": "東京都墨田区江東橋2-8-8",
        "fallback": [35.69445, 139.81398],
    },
    # Day 2
    "sensoji": {
        "name": "淺草寺 (羽子板市)",
        "query": "浅草寺, 東京都台東区浅草2-3-1",
        "fallback": [35.71476, 139.79665],
    },
    "asakusa_imahan": {
        "name": "浅草今半 国際通り本店",
        "query": "東京都台東区西浅草3-1-12",
        "fallback": [35.71352, 139.79162],
    },
    "tonkatsu_juroku": {
        "name": "とんかつ じゅうろく",
        "query": "東京都台東区浅草4-37-8",
        "fallback": [35.71845, 139.79592],
    },
    "azabudai_teamlab": {
        "name": "麻布台之丘 teamLab Borderless & 聖誕市集",
        "query": "麻布台ヒルズ, 東京都港区",
        "fallback": [35.66065, 139.74052],
    },
    "roppongi_keyakizaka": {
        "name": "六本木之丘 櫸坂通點燈",
        "query": "六本木ヒルズ, 東京都港区",
        "fallback": [35.65985, 139.72945],
    },
    "iruca_tokyo": {
        "name": "入鹿 TOKYO 六本木",
        "query": "東京都港区六本木4-12-12",
        "fallback": [35.66418, 139.73082],
    },
    "shiba_park_xmas": {
        "name": "東京聖誕市集 2026 芝公園會場",
        "query": "芝公園, 東京都港区",
        "fallback": [35.65482, 139.74842],
    },
    "marunouchi_nakadori": {
        "name": "丸之內仲通香檳金點燈",
        "query": "丸の内仲通り, 東京都千代田区",
        "fallback": [35.67985, 139.76345],
    },
    # Day 3
    "komagata_maekawa": {
        "name": "駒形前川 淺草本店",
        "query": "東京都台東区駒形2-1-29",
        "fallback": [35.70825, 139.79595],
    },
    "hitsumabushi_bincho": {
        "name": "ひつまぶし名古屋備長 晴空塔 6F",
        "query": "東京都墨田区押上1-1-2",
        "fallback": [35.71022, 139.81145],
    },
    "unagi_irokawa": {
        "name": "雷門 うなぎ 色川",
        "query": "東京都台東区雷門2-6-11",
        "fallback": [35.70978, 139.79662],
    },
    "obana_minamisenju": {
        "name": "尾花 (南千住)",
        "query": "東京都荒川区南千住5-33-1",
        "fallback": [35.73135, 139.79955],
    },
    "divercity_gundam": {
        "name": "DiverCity Tokyo Plaza / GUNDAM BASE TOKYO",
        "query": "ダイバーシティ東京プラザ, 東京都江東区",
        "fallback": [35.62515, 139.77555],
    },
    "toyosu_senkyakubanrai": {
        "name": "豐洲 千客萬來 & 相馬水產",
        "query": "東京都江東区豊洲6-5-1",
        "fallback": [35.64485, 139.78675],
    },
    "toyosu_xmas": {
        "name": "東京聖誕市集 2026 新豐洲會場",
        "query": "新豊洲駅, 東京都江東区",
        "fallback": [35.64915, 139.79055],
    },
    "aqua_city_kuaaina": {
        "name": "Aqua City 台場 / KUA`AINA",
        "query": "アクアシティお台場, 東京都港区",
        "fallback": [35.62815, 139.77385],
    },
    "odaiba_seaside_park": {
        "name": "台場海濱公園 (19:00 音樂煙火)",
        "query": "お台場海浜公園, 東京都港区",
        "fallback": [35.62955, 139.77525],
    },
    # Day 4 (Yuzawa)
    "ski_select_yuzawa": {
        "name": "雪物嚴選 越後湯澤店",
        "query": "新潟県南魚沼郡湯沢町湯沢2448",
        "fallback": [36.93585, 138.80875],
    },
    "gala_yuzawa_ski": {
        "name": "GALA 湯澤滑雪場",
        "query": "ガーラ湯沢スキー場, 新潟県",
        "fallback": [36.95085, 138.79971],
    },
    "kagura_mitsumata": {
        "name": "神樂滑雪場 三俁纜車站",
        "query": "かぐらスキー場 みつまたステーション, 新潟県",
        "fallback": [36.88565, 138.77315],
    },
    "ponshukan_yukinto": {
        "name": "CoCoLo湯澤 ぽんしゅ館 & 爆彈飯糰 雪ん洞",
        "query": "ぽんしゅ館 越後湯沢, 新潟県",
        "fallback": [36.93625, 138.80992],
    },
    "nakanoya_yuzawa": {
        "name": "そば処 中野屋 湯澤本店",
        "query": "新潟県南魚沼郡湯沢町湯沢2-1-5",
        "fallback": [36.93692, 138.81055],
    },
    "ninjintei_yuzawa": {
        "name": "越後とんかつ 人参亭",
        "query": "新潟県南魚沼郡湯沢町湯沢497-4",
        "fallback": [36.93092, 138.80885],
    },
    "ishin_yuzawa": {
        "name": "越後維新 湯澤本店",
        "query": "新潟県南魚沼郡湯沢町湯沢1704-4",
        "fallback": [36.94285, 138.81325],
    },
    # Day 5 (Karuizawa)
    "karuizawa_ski": {
        "name": "輕井澤王子大飯店滑雪場",
        "query": "軽井沢プリンスホテルスキー場, 長野県",
        "fallback": [36.33720, 138.63820],
    },
    "karuizawa_outlet": {
        "name": "輕井澤王子購物廣場 Outlet & 明治亭",
        "query": "軽井沢・プリンスショッピングプラザ, 長野県",
        "fallback": [36.34010, 138.63650],
    },
    "kyu_karuizawa_kawakamian": {
        "name": "舊輕井澤銀座通 & 川上庵 本店",
        "query": "軽井沢川上庵, 長野県軽井沢町",
        "fallback": [36.35780, 138.63520],
    },
    "kumoba_pond": {
        "name": "雲場池",
        "query": "雲場池, 長野県軽井沢町",
        "fallback": [36.35220, 138.62580],
    },
    "hoshino_sonmin": {
        "name": "星野榆樹街小鎮 & 村民食堂",
        "query": "ハルニレテラス, 長野県軽井沢町",
        "fallback": [36.36470, 138.58980],
    },
    "karuizawa_church": {
        "name": "輕井澤高原教會 (星降森林聖誕)",
        "query": "軽井沢高原教会, 長野県軽井沢町",
        "fallback": [36.36210, 138.59060],
    },
    "logtei_karuizawa": {
        "name": "ろぐ亭 本店 (和牛燒肉)",
        "query": "長野県北佐久郡軽井沢町長倉3148-1",
        "fallback": [36.34745, 138.59385],
    },
    "maruyama_coffee": {
        "name": "丸山珈琲 輕井澤本店",
        "query": "長野県北佐久郡軽井沢町軽井沢1154-10",
        "fallback": [36.34925, 138.63105],
    },
    # Day 6 (Shibuya & Yokohama)
    "shibuya_parco": {
        "name": "澀谷 PARCO (5F Gundam Base / B1 極味や)",
        "query": "渋谷PARCO, 東京都渋谷区",
        "fallback": [35.66202, 139.69878],
    },
    "hikiniku_shibuya": {
        "name": "挽肉と米 澀谷店",
        "query": "東京都渋谷区道玄坂2-28-1",
        "fallback": [35.65965, 139.69745],
    },
    "katsukichi_shibuya": {
        "name": "かつ吉 澀谷店",
        "query": "東京都渋谷区渋谷3-9-10",
        "fallback": [35.65655, 139.70495],
    },
    "ao_no_dokutsu": {
        "name": "青之洞窟 SHIBUYA",
        "query": "渋谷公園通り, 東京都渋谷区",
        "fallback": [35.66425, 139.69735],
    },
    "yokohama_air_cabin": {
        "name": "YOKOHAMA AIR CABIN",
        "query": "YOKOHAMA AIR CABIN, 神奈川県横浜市",
        "fallback": [35.45195, 139.63315],
    },
    "yokohama_red_brick": {
        "name": "橫濱紅磚倉庫 聖誕市集 & bills",
        "query": "横浜赤レンガ倉庫, 神奈川県横浜市",
        "fallback": [35.45262, 139.64285],
    },
    "katsuretsuan": {
        "name": "勝烈庵 馬車道總本店",
        "query": "神奈川県横浜市中区常盤町5-58-2",
        "fallback": [35.44655, 139.63525],
    },
    "yokohama_chinatown_manchinro": {
        "name": "橫濱中華街 (萬珍樓 本店)",
        "query": "萬珍樓本店, 神奈川県横浜市",
        "fallback": [35.44265, 139.64585],
    },
    "shatenki_2": {
        "name": "謝甜記 貮號店",
        "query": "神奈川県横浜市中区山下町189-9",
        "fallback": [35.44215, 139.64715],
    },
    "osanbashi_yorunoyo": {
        "name": "大棧橋 / 山下公園 (YORUNOYO 光雕)",
        "query": "横浜港大さん橋国際客船ターミナル",
        "fallback": [35.45185, 139.64795],
    },
}


def query_nominatim(q):
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
        {"q": q, "format": "json", "limit": 1, "countrycodes": "jp"}
    )
    resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    if data:
        return float(data[0]["lat"]), float(data[0]["lon"]), data[0].get("display_name", "")
    return None


def main():
    results = {}
    ok_nom = 0
    for idx, (key, info) in enumerate(PLACES.items()):
        lat, lng = info["fallback"]
        source = "fallback"
        display = ""
        try:
            res = query_nominatim(info["query"])
            if res:
                n_lat, n_lng, display = res
                # Sanity check: within ~15km of expected fallback so ambiguous street names don't hijack
                if abs(n_lat - lat) < 0.12 and abs(n_lng - lng) < 0.12:
                    lat, lng = round(n_lat, 5), round(n_lng, 5)
                    source = "nominatim"
                    ok_nom += 1
                else:
                    source = f"fallback_distant({n_lat:.4f},{n_lng:.4f})"
        except Exception as e:
            source = f"fallback_err({type(e).__name__})"

        results[key] = {
            "name": info["name"],
            "lat": lat,
            "lng": lng,
            "source": source,
            "display": display[:80],
        }
        print(f"[{idx+1}/{len(PLACES)}] {key}: ({lat}, {lng}) [{source}]")
        time.sleep(1.05)

    out_path = r"C:\Users\tofis\Desktop\AI\Trip_202612_tokyo\scripts\verified_coords.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"Done. Nominatim matched: {ok_nom}/{len(PLACES)}. Saved to {out_path}")


if __name__ == "__main__":
    main()
