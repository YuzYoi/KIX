"""T2. Selected scheduled Peach arrivals on 13 August 2026, KIX local time.

Source tables are the inbound columns of Peach's S26 timetables. These
selections have their own provenance, separate from the T1 operating log.
No actual times, service status, stand or baggage assignments are inferred.
"""
from PIL import Image, ImageDraw
from canyon_signs import FONT, JA, JA_BOOK, legend
from flightboards import DATA


DATE = '2026-08-13'
SOURCE = {
    'domestic': 'https://www2.fly-peach.cn/application/files/2317/7210/4423/20260227_S26_20260329-20261024_dom_EN.pdf',
    'international': 'https://www.flypeach.com/application/files/8117/7517/7777/20260403_S26_20260329-20261024_int_EN.pdf',
    'KUH': 'https://dsk.ne.jp/m/KUH-KIX/20260813/',
    'OKA': 'https://dsk.ne.jp/m/OKA-KIX/20260813/',
    'ASJ': 'https://flyteam.jp/airline_route/asj_kix/flight_schedule/2026/08',
    'ICN': 'https://dsk.ne.jp/ICN-KIX/20260813/',
    'GMP': 'https://dsk.ne.jp/m/GMP-KIX/20260813/',
    'TPE': 'https://dsk.ne.jp/m/TPE-KIX/20260813/',
}

# Arrival, flight and origin. Peach domestic pp. 1–2, cross-checked against
# the 13 August booking calendars or the full-month daily listing for ASJ.
DOMESTIC = (
    ('14:30', 'MM126', 'KUH', '釧路', 'Kushiro'),            # Aug 13–14
    ('14:40', 'MM210', 'OKA', '沖縄（那覇）', 'Okinawa Naha'),  # Aug 1–31
    ('15:55', 'MM212', 'OKA', '沖縄（那覇）', 'Okinawa Naha'),  # Aug 1–25
    ('16:40', 'MM214', 'OKA', '沖縄（那覇）', 'Okinawa Naha'),  # Aug 1–20
    ('17:00', 'MM204', 'ASJ', '奄美大島', 'Amami Oshima'),    # Aug 1–31
)

# Peach international p. 1 and the individual 13 August booking calendars.
# MM024 is listed as MM24 there. Use the Jul–Sep continuation row (13:25).
INTERNATIONAL = (
    ('12:10', 'MM714', 'ICN', 'ソウル（仁川）', 'Seoul Incheon'),
    ('13:10', 'MM736', 'GMP', 'ソウル（金浦）', 'Seoul Gimpo'),
    ('13:25', 'MM024', 'TPE', '台北（桃園）', 'Taipei Taoyuan'),
    ('14:55', 'MM738', 'GMP', 'ソウル（金浦）', 'Seoul Gimpo'),
    ('18:50', 'MM740', 'GMP', 'ソウル（金浦）', 'Seoul Gimpo'),
)


def arrivals(domestic):
    """Render one fixed-date, bilingual 16:9 LCD. No network access at cook time."""
    if DATA['date'] != DATE or DATA['zone'] != 'Asia/Tokyo':
        raise ValueError('Check Peach timetables again for the new KIX scene date')
    if not isinstance(domestic, bool):
        raise TypeError('Select the domestic or international T2 arrivals hall')
    if domestic:
        rows, title, english, accent = DOMESTIC, '国内線 到着', 'Domestic Arrivals', '#306545'
    else:
        rows, title, english, accent = INTERNATIONAL, '国際線 到着', 'International Arrivals', '#154A92'

    im = Image.new('RGB', (448, 252), '#0B1929')
    d = ImageDraw.Draw(im)
    white, pale = '#F9FCFF', '#C7E0F3'
    d.rectangle((0, 0, 447, 37), accent)
    legend(d, (10, 6, 131, 32), title, 22, white, JA)
    legend(d, (140, 10, 320, 30), english, 16, white)
    legend(d, (337, 8, 440, 30), DATE.replace('-', '.'), 17, white, FONT, 'center')
    for x, name in ((10, '定刻 JST'), (90, '便名 Flight'), (181, '出発地 From')):
        legend(d, (x, 42, x+125, 57), name, 13, pale, JA_BOOK)
    d.line((0, 60, 447, 60), '#487294')
    for i, (scheduled, flight, code, origin, city) in enumerate(rows):
        y = 61 + i*32
        if i % 2 == 0:
            d.rectangle((0, y, 447, y+31), '#172E45')
        legend(d, (10, y+4, 78, y+27), scheduled, 22, '#FFDB74')
        legend(d, (90, y+4, 173, y+27), flight, 20, white)
        legend(d, (181, y+3, 303, y+28), origin, 17, white, JA)
        legend(d, (310, y+5, 438, y+26), city, 16, pale)
    d.line((0, 221, 447, 221), '#487294')
    legend(d, (10, 227, 69, 246), 'Peach', 17, '#F8B0E5')
    legend(d, (80, 227, 207, 246), '到着予定・一部便', 15, white, JA)
    legend(d, (219, 228, 441, 246), 'Schedule / Selected flights', 15, white)
    return im
