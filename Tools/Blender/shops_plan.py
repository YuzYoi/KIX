"""Commercial lettering shared by the 2F generator and offline graphics.

The brands and retail categories follow KIX's opening announcements.
The layout within each merchandise family is a visual reconstruction.
https://assets.kansai-airports.co.jp/dbc5cef4-e-wt-dfs.pdf#page=2
https://assets.kansai-airports.co.jp/555feb94-e-kixt1renovation-newstoreopen.pdf
https://assets.kansai-airports.co.jp/65592d9b-j_260407_pressrelease_phase4open.pdf
https://prtimes.jp/main/html/rd/p/000000391.000045236.html
"""
# Caption, art direction, type, and product profile. No campaign photography.
CASES=(
    ('ALBION','886844','serif',0),('SK-II','A5132B','serif',1),
    ('SHISEIDO','F5EDE7','fine',1),('THE GINZA','28262B','sans',0),
    ('CHANEL','18181D','bold',2),('Dior','1C1B24','serif',2),
    ('LANCÔME','211E22','serif',1),('GUERLAIN','2D2526','fine',0),
    ('YVES SAINT LAURENT','1E2023','sans',3),('TOM FORD','1D1717','bold',2),
    ('SENSAI','ECEAE5','fine',0),('Clé de Peau Beauté','273450','serif',3),
    ('RMK','DED5C7','sans',0),('THREE','DDD8CC','fine',0),
    ('POLA','2B2830','fine',2),('NARS','19191B','fine',3),
    ('BOBBI BROWN','1A161A','sans',2),('SUQQU','272322','serif',1),
    ('JO MALONE','F3F0DE','serif',0),('BVLGARI','6D5F58','serif',3),
    ('ROYCE’','1B3C76','bold',4),('ISHIYA','F2E8D5','serif',4),
    ('LeTAO','5D3B31','serif',4),('TOKYO BANANA','FFC450','sans',4),
    ('JAPANESE WHISKY','584237','fine',5),('SAKE','2A3034','serif',5),
    ('WINE & CHAMPAGNE','6B4C3F','serif',5),('WHISKY','563F32','serif',5),
    ('Tobacco','443D36','sans',6),('IQOS','E9E0D4','sans',6),
    ('JAPAN SELECTION','835036','fine',4),('Perfume & Cosmetics','8E665D','fine',0),
)
# Landside-facing wall of each departure arcade, from north to south.
# The 2026 schedule is used for the expansion, not the 2023 opening count.
# World x extents in order from the north end. The JNTO copy of the official
# 2023 map supplies the central order, while the June 2026 list supersedes
# the stock count and the proposed opening labels.
# https://partners-pamph.jnto.go.jp/simg/pamph/2406.pdf#page=2
# https://www.kansai-airport.or.jp/t1renovation/Intl_area.html
WALL=(
    ('MONCLER','E8E2D6','sans','bags'),
    ('ISSEY MIYAKE','28272B','sans','bags'),
    ('TIFFANY & CO.','96DACC','serif','gems'),
    ('OMEGA','F5EEE7','fine','watch'),
    ('swatch','25262B','bold','watch'),
    ('PRADA','E5E6D7','serif','bags'),
    ('CHAUMET','1D2336','serif','gems'),
    ('CHANEL','18191C','bold','bags'),
    ('HERMÈS','CEAF87','serif','bags'),
    ('TASAKI','F4F1E8','fine','gems'),
    ('BVLGARI','B19B79','serif','gems'),
    ('GUCCI','653734','serif','bags'),
    ('GENTLE MONSTER','222226','bold','gems'),
    ('LOEWE','F1E8D6','serif','bags'),
    ('BURBERRY','3A3833','sans','bags'),
)
WALL_EDGES=(-144.,-129.4,-116.6,-101.5,-87.,-72.,-54.2,-41.6,-14.4,
            14.4,29.9,42.1,57.4,78.8,98.5,119.8,144.)
# At x=0 the facade is interrupted by the KIX DUTY FREE exit.
ISLANDS=(
    ('UNIVERSAL STUDIOS STORE','438EAC','bold','fun'),
    ('KOBIST','9F435D','bold','fun'),
    ('SAKURA VOYAGE','C37887','fine','fun'),
    ('KAWAII BUZZ','8B85C3','bold','fun'),
    ('PRONTO','C2966B','bold','fun'),
    ('Anime hunt','436090','bold','fun'),
    ('MENSHO','9C1E29','bold','ramen'),
    ('KIX BEER','332928','bold','bar'),
    ('LOUIS VUITTON','826D59','sans','fashion'),
    ('Dior','EFE8D7','serif','fashion'),
    ('SEGAFREDO CAFFÈ','39322B','sans','bar'),
    ('築地孫右衛門','4F3B2C','ja','ramen'),
    ('CANADIAN MORNING & TOKO','35434D','sans','cases'),
    ('日本の食堂','6F4E38','ja','ramen'),
    ('マツモトキヨシ','DDD198','ja','health'),
    ('福寿園','577040','mincho','tea'),
    ('釜めしとお抹茶  紬','B69569','mincho','tea'),
    ('べっぴんさん。','556C48','ja','tea'),
)
INNER_EDGES=((-144.,-128.2,-114.6,-99.2,-86.4),
             (-72.,-62.2,-52.3,-43.4,-33.2,-14.4),
             (14.4,32.95,42.4,52.8,62.6,72.),
             (86.4,102.8,116.,130.3,144.))
# Return face to the apron promenade. Mixed restaurants and retail.
# Store IDs are shared by the fabrication and sign passes. These are the
# apron-facing apertures, not the differently ordered inner island shops.
# ☆Soup (formerly Soup 五行): https://www.kixbeer.com/post/soup五行-メニューのご紹介！ (updated 2024-08-21).
PROMENADE=(
    ('FRESH','124A3B','bold','fresh'),
    ('BURGER KING','50291B','bold','king'),
    ('和食  washoku','E6E3DE','mincho','washoku'),
    ('UNIQLO','EFEFEA','bold','uniqlo'),
    ('MIKI HOUSE','E0E2E4','bold','miki'),
    ('OnigiriBurger','EEE7DB','bold','onigiri'),
    ('TASTE OF KANSAI  関西旅日記','70593F','ja','kansai'),
    ('Café & Bar  和  SAKURA','3D2F2E','mincho','sakura'),
    ('Café Dior','F1ECE3','serif','dior'),
    ('Japan Tech','242123','serif','tech'),
    ('☆Soup','E1C9A5','sans','soup'),
    ('いっぴんさん。','523428','ja','ippin'),
    ('TASTE OF JAPAN  関西旅日記','9A7959','ja','japan'),
    ('WOLFGANG PUCK','262126','sans','wolf'),
    ('CRYSTAL JADE','192235','serif','jade'),
    ("TULLY’S COFFEE",'393427','serif','tully'),
)
SHOPS=WALL+ISLANDS+PROMENADE
assert len(SHOPS)==len({b[0] for b in SHOPS})==49
