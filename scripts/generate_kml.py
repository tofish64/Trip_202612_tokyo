import json
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

COORDS_PATH = r"C:\Users\tofis\Desktop\AI\Trip_202612_tokyo\scripts\verified_coords.json"
KML_OUT = r"C:\Users\tofis\Desktop\AI\Trip_202612_tokyo\2026_tokyo_yuzawa_trip.kml"

with open(COORDS_PATH, "r", encoding="utf-8") as f:
    COORDS = json.load(f)

COORDS.setdefault("cupnoodles_yokohama", {"lat": 35.45556, "lng": 139.63883})

FOLDERS = [
    (
        "第1天(12/17,Thu) 抵達成田・墨田橫川民宿與晴空塔聖誕夜",
        [
            ("narita_t1", "✈️ 成田國際機場 第1航廈南翼 (酷航TR874 18:30抵達)", "#transport-air",
             "地址：千葉県成田市古込1-1 | 交通：京成Access特急直達押上(約55分, ¥1,340) | 防雷：T1南翼入境，購Suica或用Apple Wallet西瓜卡最省時。"),
            ("oshiage_station", "🚇 押上駅〈晴空塔前〉", "#transport",
             "交通樞紐：京成押上線/半藏門線/都營淺草線/東武晴空塔線 | 距離：步行5–7分至橫川民宿。"),
            ("minshuku_yokokawa", "🛏️ 墨田橫川民宿 (6晚固定住宿)", "#hotel",
             "地址：〒130-0003 東京都墨田区横川4-9-14 | 亮點：Booking.com 6晚同地點免換宿，雙核心鄰近押上/錦糸町。"),
            ("life_oshiage", "🛍️ LIFE セントラルスクエア押上駅前店 (大型超市)", "#shopping",
             "地址：東京都墨田区押上1-10-3 | 營業：09:30–24:00 (藥妝至21:00) | Google 4.1★(1,400+則) | 亮點：採買草莓、牛奶、隔日早餐與暖暖包。"),
            ("skytree_town", "🎡 東京晴空塔城「夢想聖誕 2026」點燈 & 市集", "#attraction",
             "地址：東京都墨田区押上1-1-2 | 營業：點燈16:00–23:00、4F聖誕市集11:00–22:00 | Google 4.5★(65,000+則) | 價格：免費參觀。"),
            ("yakiniku_kokokara", "🍴 焼肉ここから 錦糸町本店 (消夜燒肉首選)", "#restaurant",
             "地址：東京都墨田区江東橋2-6-14 | 營業：週一~六 17:00–翌05:00 | Google 4.3★(1,100+則) | 必吃：傳說厚切牛舌・橫膈膜 | 價格：¥4,000–¥5,500/人。"),
            ("somen_kinshicho", "🍴 双麺 錦糸町本店 (煮干魚介拉麵)", "#restaurant",
             "地址：東京都墨田区錦糸1-4-10 | 營業：11:00–23:30 | Google 4.1★(850+則) | 必吃：双麺醬油拉麵・炙燒叉燒 | 價格：¥1,000–¥1,400。"),
        ],
    ),
    (
        "第2天(12/18,Fri) 淺草羽子板市・麻布台之丘・六本木聖誕點燈",
        [
            ("sensoji", "🎡 淺草寺「歲之市・羽子板市 2026」(12/18最盛日)", "#attraction",
             "地址：東京都台東区浅草2-3-1 | 營業：12/18(五) 09:00–19:30 | Google 4.5★(80,000+則) | 亮點：12/17-19限定傳統年末市集，12/18納之觀音最熱鬧，免費入場。"),
            ("asakusa_imahan", "🍴 浅草今半 国際通り本店 (百年黑毛和牛壽喜燒)", "#restaurant",
             "地址：東京都台東区西浅草3-1-12 | 營業：11:30–21:30(午間11:30–14:00) | Google 4.4★(3,500+則) | 必吃：和牛壽喜燒午膳 | 價格：午¥6,600~ / 晚¥15,000~ | 防雷：午膳不開放預約需11:00前排隊。"),
            ("tonkatsu_juroku", "🍴 とんかつ じゅうろく (淺草百名店炸豬排)", "#restaurant",
             "地址：東京都台東区浅草4-37-8 | 營業：11:30–14:30 / 18:00–22:00 (週一休) | Google 4.6★(650+則) | 必吃：品牌豚里肌炸豬排 | 價格：¥2,500–¥4,000 | 可預約。"),
            ("azabudai_teamlab", "🎡 麻布台之丘 teamLab Borderless & 聖誕市集 2026", "#attraction",
             "地址：東京都港区麻布台1-2-4 | 營業：teamLab 10:00–21:00 (週五正常營業)；聖誕市集 11:00–21:00 | Google 4.6★(8,500+則) | 亮點：19攤聖誕美食+10m卡地亞樹 | 防雷：teamLab務必提前網購指定時段票。"),
            ("roppongi_keyakizaka", "🎡 六本木之丘 櫸坂通點燈 & 第20屆聖誕市集", "#attraction",
             "地址：東京都港区六本木6-10-1 | 營業：17:00–23:00 (11/5–12/25) | Google 4.5★(12,000+則) | 亮點：97萬球SNOW&BLUE白銀藍光與東京鐵塔同框，免費。"),
            ("iruca_tokyo", "🍴 入鹿 TOKYO 六本木 (米其林必比登拉麵)", "#restaurant",
             "地址：東京都港区六本木4-12-12 | 營業：11:00–21:00 (週一休) | Google 4.4★(3,100+則) | 必吃：牛肝菌醬油拉麵・四重高湯 | 價格：¥1,500–¥2,200 | 防雷：尖峰排隊40–60分，勿近20:30才去以免完售。"),
        ],
    ),
    (
        "第3天(12/19,Sat) 頂級鰻魚飯・水上巴士・雙隊台場與音樂煙火",
        [
            ("komagata_maekawa", "🍴 駒形前川 淺草本店 (首選鰻魚飯・6人可預約)", "#restaurant",
             "地址：東京都台東区駒形2-1-29 | 營業：11:30–21:00 (無休) | Google 4.1★(1,200+則) | 必吃：坂東太郎鰻魚飯 | 價格：¥5,500–¥7,500 | 亮點：隅田川景觀，步行5分達水上巴士碼頭。"),
            ("unagi_shinoya", "🍴 [Day3指定候選鰻魚飯] Unagi House 志の家 (志的家・民宿步行4分)", "#restaurant",
             "地址：〒130-0012 東京都墨田区太平3-19-3 昭栄ビル1F | 營業：11:30–15:00 / 17:00–21:30 (週一休) | Google 4.6★(153則) | 必吃：特上うな重(¥4,800)・UTKG鰻魚生蛋拌飯(¥2,200) | 亮點：距民宿步行4分、紀州備長炭直火烤、可預約。"),
            ("asakusa_pier", "🚆 淺草水上巴士乘船處 (HIMIKO / HOTALUNA)", "#transport",
             "地址：東京都台東区花川戸1-1-1 | 交通：隅田川未來型觀光船直達台場海濱公園(約55分) | 價格：大人¥2,000 / 小學生¥1,000 | 防雷：請於官網提前預訂座位。"),
            ("divercity_gundam", "🛍️ DiverCity 台場 & THE GUNDAM BASE TOKYO (A隊)", "#shopping",
             "地址：東京都江東区青海1-1-10 | 營業：10:00–21:00 (鋼彈基地7F) | Google 4.4★(22,000+則) | 亮點：1:1獨角獸鋼彈變身秀 | 防雷：週六常採事前抽選或09:00當日WEB整理券，未中者看外牆鋼彈後可轉往B隊。"),
            ("toyosu_senkyakubanrai", "🎡 豐洲 千客萬來 & 8F免費展望足湯 (B隊)", "#attraction",
             "地址：東京都江東区豊洲6-5-1 | 營業：餐飲10:00–22:00 / 足湯09:00–22:00 | Google 4.0★(4,500+則) | 亮點：江戶街景吃鮪魚串、玉子燒與免費足湯眺望東京灣。"),
            ("aqua_city_kuaaina", "🍴 Aqua City 台場 KUA`AINA 海景漢堡", "#restaurant",
             "地址：東京都港区台場1-7-1 4F | 營業：11:00–21:00 | Google 4.2★(1,100+則) | 必吃：酪梨莫札瑞拉漢堡 | 價格：¥1,800–¥2,500 | 亮點：直面彩虹大橋、親子超友善。"),
            ("odaiba_seaside_park", "🎡 台場海濱公園 (19:00 台場彩虹音樂煙火)", "#attraction",
             "地址：東京都港区台場1-4 | 時間：12/19(六) 19:00 施放約5分鐘・1,300發特別音樂場 | 價格：免費 | 防雷：18:15前於自由女神像步道集合卡位，海風冷務必戴毛帽手套。"),
        ],
    ),
    (
        "第4天(12/20,Sun) JR周遊券D1・A澀谷橫濱(泡麵館開) / B輕井澤 / C分隊",
        [
            ("shibuya_station", "🚆 [方案A] JR 澀谷駅 (湘南新宿線28分直達橫濱)", "#transport",
             "交通：JR周遊券Day 1免費搭臨海線/山手線/湘南新宿線。"),
            ("shibuya_parco", "🛍️ [方案A] 澀谷 PARCO 5F「THE GUNDAM BASE SHIBUYA」(2026/11新開幕)", "#shopping",
             "地址：東京都渋谷区宇田川町15-1 5F | 營業：11:00–21:00 | Google 4.4★(16,000+則) | 亮點：2026/11/20新開！同棟6F有Nintendo TOKYO＆寶可夢中心，B1有極味や鐵板漢堡排(4.1★)。"),
            ("hikiniku_shibuya", "🍴 [方案A] 挽肉と米 澀谷店 (炭火和牛漢堡排)", "#restaurant",
             "地址：東京都渋谷区道玄坂2-28-1 3F | 營業：11:00–15:00 / 17:00–21:00 (週三休) | Google 4.4★(2,800+則) | 必吃：現烤和牛漢堡排3顆+羽釜白飯 | 價格：¥1,800–¥2,200 | 防雷：須網路預約。"),
            ("sakuragicho_station", "🚆 [方案A] JR 櫻木町駅 & YOKOHAMA AIR CABIN 都市纜車", "#transport",
             "地址：神奈川県横浜市中区桜木町1 | 交通：JR湘南新宿線抵橫濱轉根岸線1站即達 | 纜車票價：單程大人¥1,000 / 兒童¥500。"),
            ("cupnoodles_yokohama", "🎡 [方案A] 合味道紀念館（橫濱泡麵博物館・✨12/20週日有營業！）", "#attraction",
             "地址：神奈川県横浜市中区新港2-3-4 | 營業：10:00–18:00(週二公休，12/20週日有開!) | Google 4.3★(14,000+則) | 門票：大人¥500/高中以下免費/DIY¥500 | 防雷：自製杯麵選配料請避開肉塊即可帶回台灣！"),
            ("yokohama_red_brick", "🎡 [方案A] 橫濱紅磚倉庫「Christmas Market 2026」& bills", "#attraction",
             "地址：神奈川県横浜市中区新港1-1 | 時間：11:00–22:00 (16:00點燈) | Google 4.3★(28,000+則) | 門票：アソビュー事前購票(8歲小學生以下免費！) | 提醒：12/20週日請務必提前預購票。"),
            ("osanbashi_yorunoyo", "🎡 [方案A] 橫濱全港光雕秀「YORUNOYO 2026」大棧橋觀景點", "#attraction",
             "地址：神奈川県横浜市中区海岸通1-1-4 | 時間：17:00–21:05 每30分演出5分鐘 | Google 4.4★(6,800+則) | 價格：免費。"),
            ("katsuretsuan", "🍴 [方案A] 勝烈庵 馬車道總本店 (1927創業橫濱炸豬排)", "#restaurant",
             "地址：神奈川県横浜市中区常盤町5-58-2 | 營業：11:00–21:30 (無休) | Google 4.2★(2,700+則) | 必吃：招牌四角形勝烈定食(腰內肉)+免費續白飯高麗菜 | 價格：¥2,200–¥3,200。"),
            ("yokohama_chinatown_manchinro", "🍴 [方案A] 橫濱中華街 萬珍樓本店 / 謝甜記 貮號店", "#restaurant",
             "地址：神奈川県横浜市中区山下町153 / 189-9 | 營業：11:00–21:30 | Google 4.3★(2,900+則) / 4.2★(2,100+則) | 提醒：肉包燒賣請現場吃完勿帶回台灣！"),
            ("yokohama_station", "🚆 [方案A] JR 橫濱駅 (橫須賀・總武線快速37分直達錦糸町)", "#transport",
             "交通：約37分免轉車直達JR錦糸町駅，周遊券Day 1免費涵蓋，早回民宿備戰12/21滑雪。"),
            ("karuizawa_station", "🚆 [方案B] JR 輕井澤駅 (北陸新幹線約65分直達)", "#transport",
             "地址：長野県北佐久郡軽井沢町軽井沢 | 交通：東京駅搭北陸新幹線65分直達 | JR周遊券Day 1免費(來回原價¥12,040)。"),
            ("karuizawa_outlet", "🛍️ [方案B] 輕井澤王子購物廣場 Outlet & 明治亭醬汁豬排", "#shopping",
             "地址：長野県北佐久郡軽井沢町軽井沢 | 營業：10:00–19:00 | Google 4.2★(14,000+則) | 亮點：240+品牌湖畔冬景血拼，一旁即10/31開山的輕井澤王子滑雪場。"),
            ("kyu_karuizawa_kawakamian", "🍴 [方案B] 舊輕井澤銀座通 & 川上庵 本店 (石臼蕎麥麵)", "#restaurant",
             "地址：長野県北佐久郡軽井沢町軽井沢6-10 | 營業：11:00–22:00 | Google 4.1★(3,100+則) | 必吃：大蝦天婦羅蕎麥麵、澤屋果醬、丸山珈琲。"),
            ("kumoba_pond", "🎡 [方案B] 雲場池 (冬雪鏡池散步)", "#attraction",
             "地址：長野県北佐久郡軽井沢町六本辻 | 營業：24小時免費 | Google 4.3★(4,500+則)。"),
            ("hoshino_sonmin", "🍴 [方案B] 星野榆樹街小鎮聖誕點燈 & 村民食堂", "#restaurant",
             "地址：長野県北佐久郡軽井沢町星野 | 營業：11:30–21:30 | Google 4.1★(2,100+則) | 提醒：12/20(日)高原教會採抽選制，未中籤逛榆樹街聖誕點燈＆溫泉早點回東京！"),
        ],
    ),
    (
        "第5天(12/21,Mon) JR周遊券D2・越後湯澤滑雪 D1 (雪物嚴選改期連租)",
        [
            ("kinshicho_station", "🚆 JR 錦糸町駅 (出發往東京駅轉上越新幹線)", "#transport",
             "交通：若要08:25搶現場候補教練搭05:36→06:08首班とき301(07:22到)；純自練可搭07:04→08:23 | JR周遊券Day 2免費。"),
            ("tokyo_station", "🚆 JR 東京駅 (上越新幹線往越後湯澤・務必改劃12/21-22座位!)", "#transport",
             "交通：上越新幹線約74分直達越後湯澤駅 | 防雷：請務必將原12/20劃位改為12/21(一)與12/22(二)6人連坐。"),
            ("echigo_yuzawa_station", "🚆 JR 越後湯澤駅 (先在此下車至西口取雪具!)", "#transport",
             "地址：新潟県南魚沼郡湯沢町湯沢 | 防雷：下車出西口左轉1分至雪物嚴選取具，勿直搭GALA駅！"),
            ("ski_select_yuzawa", "🛍️ 🚨雪物嚴選 越後湯澤店 (改期為12/21-22連租2天・D1取具＆晚間寄放烘乾)", "#shopping",
             "地址：〒949-6101 新潟県南魚沼郡湯沢町湯沢2448 | 營業：07:30–19:00 | Google 4.8★(450+則) | 重點：立即聯繫改期12/21-22連租單板/雪鞋/雪衣褲，並確認12/21晚寄放烘乾！"),
            ("gala_yuzawa_station", "🎡 GALA 湯澤滑雪場 (12/21 D1 首選・搶候補教練/魔毯安全自練)", "#attraction",
             "地址：新潟県南魚沼郡湯沢町湯沢茅平1039-2 | 營業：08:00–16:30 | Google 4.3★(3,400+則) | 提醒：現場中/英教練約90%滿，務必提前問滑雪巨人/Canyons/JSKI；無教練請先在魔毯緩坡安全練推坡煞車！"),
            ("ponshukan_yukinto", "🍴 爆彈飯糰家 雪ん洞 & 車站內酒風呂溫泉 (D1滑完消疲勞)", "#restaurant",
             "地址：JR越後湯澤駅 CoCoLo湯澤內 | 營業：09:00–18:00/19:00 | Google 4.3★(3,200+則) | 必吃：一合南魚沼越光米巨無霸飯糰(18:00前點)＋泡酒風呂舒緩肌肉！"),
            ("nakanoya_yuzawa", "🍴 そば処 中野屋 湯澤本店 (12/21 晚餐・へぎそば＆舞茸天婦羅)", "#restaurant",
             "地址：新潟県南魚沼郡湯沢町湯沢2-1-5 | 營業：11:00–20:00 (週四休) | Google 4.2★(2,600+則) | 必吃：布海苔蕎麥麵+炸舞茸 | 防雷：可用EPARK抽線上號碼牌。"),
        ],
    ),
    (
        "第6天(12/22,Tue) JR周遊券D3・越後湯澤滑雪 D2 (續滑/神樂粉雪・清酒掃貨)",
        [
            ("ski_select_yuzawa", "🛍️ 雪物嚴選 越後湯澤店 (D2秒領烘乾暖靴・16:00總歸還)", "#shopping",
             "地址：〒949-6101 新潟県南魚沼郡湯沢町湯沢2448 | 營業：07:30–19:00 | 亮點：比前天晚1小時睡飽搭07:04/07:48新幹線，直接取暖靴上山；19:00前務必還齊裝備並檢查口袋！"),
            ("gala_yuzawa_station", "🎡 GALA 湯澤滑雪場 (D2 進階續滑落葉飄＆換刃)", "#attraction",
             "地址：新潟県南魚沼郡湯沢町湯沢茅平1039-2 | 營業：08:00–16:30 | 亮點：經D1適應後，D2續滑GALA最有成就感！"),
            ("kagura_mitsumata", "🎡 神樂滑雪場 三俁纜車站 (D2升級挑戰深粉雪 / GALA備案)", "#attraction",
             "地址：新潟県南魚沼郡湯沢町三俣742 | 營業：11/28已開山 08:00–16:30 | Google 4.3★(1,500+則) | 交通：東口1號站搭南越後巴士約20分(備日圓現金)，雪蓬鬆寬廣適合練功！"),
            ("ponshukan_yukinto", "🛍️ CoCoLo 湯澤ぽんしゅ館 ¥500清酒試飲 ＆ 掃貨新鮮笹團子/越光米", "#shopping",
             "地址：JR越後湯澤駅 CoCoLo湯澤內 | 營業：09:00–19:00 | 亮點：12/22買4天賞味期的田中屋笹團子隔天12/23帶回台灣超新鮮！注意成人酒≤1.5L、白米≤1kg！"),
            ("ninjintei_yuzawa", "🍴 越後とんかつ 人参亭 (12/22 慶功晚餐・越後麻糬豬排)", "#restaurant",
             "地址：新潟県南魚沼郡湯沢町湯沢497-4 | 營業：11:30–20:30 (冬季無休・週二有開!) | Google 4.3★(1,200+則) | 必吃：特上里肌豬排定食+南魚沼越光米 | 防雷：不預約建議17:15早去。"),
            ("ishin_yuzawa", "🍴 [湯澤備選] 越後維新 湯澤本店 (魚沼米粉濃厚沾麵)", "#restaurant",
             "地址：新潟県南魚沼郡湯沢町湯沢1704-4 | 營業：11:00–21:00 | Google 4.1★(1,100+則) | 必吃：濃厚豚骨魚介沾麵，離東口步行5分。"),
        ],
    ),
    (
        "第7天(12/23,Wed) 押上直達成田T1・先退稅確認後托運返台",
        [
            ("minshuku_yokokawa", "🛏️ 08:00 退房・墨田橫川民宿", "#hotel",
             "提早於08:00退房以預留成田退稅確認時間；確認護照、免稅品與收據、行動電源隨身攜帶後退房。"),
            ("oshiage_station", "🚆 押上駅 (約08:25搭京成Access特急直達成田T1)", "#transport",
             "交通：約55分免轉車直達成田機場第1航廈 (大人¥1,340 / 兒童¥670)。"),
            ("narita_t1", "✈️ 成田機場 第1航廈 4F (先免稅確認→北翼4F樂桃MM621 12:50起飛)", "#transport-air",
             "地址：千葉県成田市古込1-1 T1 4F | 退稅新制(2026/11/1起)：托運行李前先於4F KIOSK刷護照或連稅關Wi-Fi用VJW完成海關確認，再赴北翼4F樂桃報到(12:00關櫃)！"),
        ],
    ),
    (
        "備案圖層(神樂/輕井澤雪場/高原教會/雨天備案/備選美食)",
        [
            ("karuizawa_ski", "🎡 [雪況備案2] 輕井澤王子大飯店滑雪場 (10/31人工雪開山)", "#attraction",
             "地址：長野県北佐久郡軽井沢町軽井沢 | 營業：08:00–17:00 | Google 4.2★(1,800+則) | 亮點：若湯澤無雪終極人工雪防線，車站步行10分。"),
            ("karuizawa_church", "🎡 [12/20方案B備註] 輕井澤高原教會「星降森林聖誕」", "#attraction",
             "地址：長野県北佐久郡軽井沢町星野 | 時間：19:30–21:30 | Google 4.4★(3,200+則) | 提醒：12/20週日採事前抽選制，未中籤改逛榆樹街聖誕點燈！"),
            ("marunouchi_nakadori", "🛍️ [雨天/夜景備案] 丸之內仲通點燈 & 東京車站一番街", "#shopping",
             "地址：東京都千代田区丸の内 | 時間：16:00–24:00 (11/12–2/14) | 亮點：遇雨可直接走地下連通道逛東京車站一番街動漫街與拉麵街。"),
            ("shiba_park_xmas", "🎡 [節慶備案] 東京聖誕市集 2026 芝公園會場", "#attraction",
             "地址：東京都港区芝公園3-2 | 時間：12/4–12/25 11:00–22:00 | 提醒：2026已從神宮外苑改至芝公園與新豐洲舉辦，須預購門票。"),
            ("toyosu_xmas", "🎡 [台場B隊備案] 東京聖誕市集 2026 新豐洲會場", "#attraction",
             "地址：東京都江東区豊洲6丁目(新豐洲駅旁) | 時間：11/20–12/25 | 亮點：與千客萬來僅隔一站百合海鷗號。"),
            ("hitsumabushi_bincho", "🍴 [Day3備選鰻魚飯] ひつまぶし名古屋備長 (晴空塔6F)", "#restaurant",
             "地址：東京都墨田区押上1-1-2 6F | 營業：11:00–23:00 | Google 4.3★(1,600+則) | 必吃：炭火直烤鰻魚三吃 | 價格：¥4,200–¥6,000。"),
            ("unagi_irokawa", "🍴 [Day3備選鰻魚飯] 雷門 うなぎ 色川", "#restaurant",
             "地址：東京都台東区雷門2-6-11 | 營業：週六11:30–14:00(售完即止) | Google 4.2★(750+則) | 防雷：不可預約需10:45前排隊。"),
            ("obana_minamisenju", "🍴 [Day3頂級挑戰] 尾花 (南千住)", "#restaurant",
             "地址：東京都荒川区南千住5-33-1 | 營業：11:30–13:30 (週一二休) | Google 4.3★(1,900+則) | 防雷：不可預約且排隊1.5小時以上。"),
            ("mengyo_kinshicho", "🍴 [錦糸町備選] 真鯛らーめん 麺魚 本店", "#restaurant",
             "地址：東京都墨田区江東橋2-8-8 | 營業：11:00–21:00 | Google 4.1★(2,400+則) | 必吃：濃厚真鯛拉麵+雜炊飯。"),
            ("ishin_yuzawa", "🍴 [湯澤備選] 越後維新 湯澤本店", "#restaurant",
             "地址：新潟県南魚沼郡湯沢町湯沢1704-4 | 營業：11:00–21:00 | Google 4.1★(1,100+則) | 必吃：魚沼米粉濃厚豚骨魚介沾麵。"),
            ("logtei_karuizawa", "🍴 [輕井澤貴婦備選] ろぐ亭 本店 (和牛燒肉)", "#restaurant",
             "地址：長野県北佐久郡軽井沢町長倉3148-1 | 營業：11:30–14:30 / 17:00–21:00 | Google 4.2★(780+則) | 必吃：近江牛/信州和牛燒肉與涮涮鍋。"),
            ("maruyama_coffee", "🍴 [輕井澤咖啡] 丸山珈琲 輕井澤本店", "#restaurant",
             "地址：長野県北佐久郡軽井沢町軽井沢1154-10 | 營業：10:00–18:00 | Google 4.3★(1,200+則) | 必買：精品手沖咖啡與濾掛包。"),
            ("katsukichi_shibuya", "🍴 [澀谷備選] かつ吉 澀谷店 (1958老舖炸豬排)", "#restaurant",
             "地址：東京都渋谷区渋谷3-9-10 B1F | 營業：11:00–22:00 | Google 4.3★(1,100+則) | 必吃：低溫油炸銘柄豚+青紫蘇飯吃到飽。"),
            ("ao_no_dokutsu", "🎡 [澀谷傍晚順遊] 青之洞窟 SHIBUYA 2026", "#attraction",
             "地址：渋谷公園通り~代々木公園並木道 | 時間：12/11–12/27 17:00–22:00 | 價格：免費 | 亮點：50萬球藍光+2026新登場THE BLUE TREE。"),
            ("yokohama_air_cabin", "🎡 [橫濱空中景觀] YOKOHAMA AIR CABIN", "#attraction",
             "地址：桜木町駅前~運河パーク | 時間：10:00–21:00 (無休) | 票價：單程大人¥1,000 / 兒童¥500。"),
        ],
    ),
]


def add_style(doc, sid, color, href):
    st = ET.SubElement(doc, "Style", id=sid)
    ist = ET.SubElement(st, "IconStyle")
    c = ET.SubElement(ist, "color")
    c.text = color
    sc = ET.SubElement(ist, "scale")
    sc.text = "1.15"
    ic = ET.SubElement(ist, "Icon")
    h = ET.SubElement(ic, "href")
    h.text = href


def main():
    kml = ET.Element("kml", xmlns="http://www.opengis.net/kml/2.2")
    doc = ET.SubElement(kml, "Document")
    ET.SubElement(doc, "name").text = "2026東京暨湯澤滑雪之旅 (12/17-12/23)"
    ET.SubElement(doc, "description").text = (
        "5大1小客製化行程 | 黃色床鋪:住宿 | 淺藍購物袋:商場購物 | 橘色刀叉:餐廳 | 藍色摩天輪:景點樂園 | 綠色:交通樞紐"
    )

    # KML colors in aabbggrr
    add_style(doc, "hotel", "ff00d7ff", "http://maps.google.com/mapfiles/kml/shapes/lodging.png")
    add_style(doc, "shopping", "fff8bd38", "http://maps.google.com/mapfiles/kml/shapes/shopping.png")
    add_style(doc, "restaurant", "ff1673f9", "http://maps.google.com/mapfiles/kml/shapes/dining.png")
    add_style(doc, "attraction", "ffeb6325", "http://maps.google.com/mapfiles/kml/shapes/parks.png")
    add_style(doc, "transport", "ff4aa316", "http://maps.google.com/mapfiles/kml/shapes/rail.png")
    add_style(doc, "transport-air", "ff4aa316", "http://maps.google.com/mapfiles/kml/shapes/airports.png")

    total_pm = 0
    for folder_name, items in FOLDERS:
        folder = ET.SubElement(doc, "Folder")
        ET.SubElement(folder, "name").text = folder_name
        for key, title, style_url, desc in items:
            coord = COORDS[key]
            pm = ET.SubElement(folder, "Placemark")
            ET.SubElement(pm, "name").text = title
            ET.SubElement(pm, "description").text = desc
            ET.SubElement(pm, "styleUrl").text = style_url
            pt = ET.SubElement(pm, "Point")
            ET.SubElement(pt, "coordinates").text = f"{coord['lng']},{coord['lat']},0"
            total_pm += 1

    ET.indent(kml, space="  ")
    xml_bytes = ET.tostring(kml, encoding="utf-8", xml_declaration=True)
    with open(KML_OUT, "wb") as f:
        f.write(xml_bytes)
    print(f"Generated {KML_OUT} with {len(FOLDERS)} folders and {total_pm} placemarks.")


if __name__ == "__main__":
    main()
