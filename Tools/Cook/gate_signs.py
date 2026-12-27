"""Cabin-bag cart transfers and the small displays on the boarding desks.

pop0_01 shows a narrow off-white label with a red round mark. Its wording
is indistinct, so use a descriptive caption without operating instructions.
pop4_02 shows the blue *overhead* monitors at gate 22. Applying that visual
language to the smaller displays is an estimate, not a transcription.
"""
from PIL import Image, ImageDraw
from flightboards import DATA, GATES, STATUS, JAPAN, BOOK, BOLD, REGULAR, put

PANEL = '#1B4096'
BAND = '#8D9FCF'
INK = '#10275B'
WHITE = '#F1F4F7'


def cart_transfer():
    # The whole outward cheek is mapped. The narrow printed decal is inset
    # from both rails. Keep the vertical prolonged sound mark upright.
    image = Image.new('RGB', (324, 854), '#E6DCC9')
    d = ImageDraw.Draw(image)
    d.rounded_rectangle((44,35,280,819), radius=12, fill='#F7F3E9', outline='#D1C6B1', width=3)
    red = '#B53F30'
    d.ellipse((106,66,218,178), outline=red, width=8)
    d.rounded_rectangle((127,107,197,147), radius=6, fill=red)
    d.rounded_rectangle((149,93,175,114), radius=4, outline=red, width=6)
    for x in (141, 183):
        d.line((x,108,x,146), '#F7F3E9', 4)
    d.line((88,204,236,204), '#9D8C7B', 3)
    for i, ch in enumerate('手荷物カート'):
        y = 270 + 94*i
        if ch == 'ー':
            d.line((162,y-31,162,y+30), '#383438', 8)
        else:
            put(d,104,y,116,ch,76,'#383438',JAPAN,'center')
    return image.resize((108,285),Image.Resampling.LANCZOS)


def counter(row=None, status=None):
    # 516 x 298 mm. Render type at twice the atlas resolution. The hardware
    # supplies the bezel and reflection, so no glow, shadows or drawn frame.
    image = Image.new('RGB', (516,298), PANEL)
    d = ImageDraw.Draw(image)
    d.rectangle((0,210,515,267), BAND)
    d.rectangle((0,268,515,297), '#18357C')
    if row:
        ja,en,_ = DATA['airports'][row['airport']]
        put(d,23,34,468,'行先    Destination',26,WHITE,BOOK)
        put(d,21,107,473,ja,76,WHITE,JAPAN)
        put(d,24,175,468,en.upper(),44,WHITE,BOLD)
        put(d,23,239,179,row['flight'],40,INK,BOLD)
        label = '変更  Est.' if 'estimated' in row else '定刻  Sched.'
        put(d,205,239,154,label,24,INK,BOOK,'right')
        put(d,367,239,125,row.get('estimated',row['scheduled']),40,INK,BOLD,'right')
    else:
        ja,en,_ = STATUS[status]
        put(d,23,34,468,'ご案内    Status',26,WHITE,BOOK)
        put(d,21,107,473,ja,71,WHITE,JAPAN)
        put(d,24,175,468,en,44,WHITE,BOLD)
        put(d,23,239,223,'更新   Updated',26,INK,BOOK)
        put(d,250,239,243,DATA['asOf']+'  JST',34,INK,REGULAR,'right')
    return image.resize((258,149), Image.Resampling.LANCZOS)


def signs():
    visible = [r for r in GATES.values() if r['status'] in ('gate','final','delayed')]
    result = {'air_cart_card': cart_transfer()}
    for row in visible:
        result['flight_desk_'+row['flight']] = counter(row=row)
    for status in sorted({r['status'] for r in visible}):
        result['flight_desk_status_'+status] = counter(status=status)
    return result
