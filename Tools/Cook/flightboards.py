"""Passenger information displays for the offline historical scene.

The flight facts, on-screen timestamps and references live in Flights.json.
The layout, artwork and status translations are original. Avoid inferring an
unpublished gate, a gate change or a check-in time from a schedule.
"""
from functools import lru_cache
import datetime
import json
from pathlib import Path
import re
from PIL import Image, ImageDraw, ImageFont

SOURCE=Path(__file__).resolve().parents[2]/'Assets'/'Source'/'Flights.json'
SYS=Path('/System/Library/Fonts')
JAPAN=next(SYS.glob('*角* W6.ttc'))
BOOK=next(SYS.glob('*角* W4.ttc'))
DIGITS=SYS/'Supplemental/DIN Alternate Bold.ttf'
BOLD=SYS/'Supplemental/Arial Bold.ttf'
REGULAR=SYS/'Supplemental/Arial.ttf'
MILK='#f6f6f3'
AQUA='#91dbec'
GOLD='#ffdc75'
BG='#101820'
ROW='#1b2933'
RULE='#3b5260'
STATUS={'gate':('搭乗口へ','Go to gate','#86d2f4'),
        'closed':('搭乗終了','Closed','#bac2c9'),
        'final':('最終案内','Final call','#ffc669'),
        'delayed':('遅延','Delayed','#ff956f'),
        '':('','','#b2c4cf')}


def load(source=SOURCE):
    obj=json.loads(source.read_text())
    datetime.date.fromisoformat(obj['date'])
    if obj['terminal']!='T1' or obj['zone']!='Asia/Tokyo':
        raise ValueError('Mismatched terminal or time zone')
    seen=set()
    for group in ('departures','international','domestic'):
        rows=obj[group]
        times=[]
        for r in rows:
            f=r['flight']
            if (not re.fullmatch('[A-Z0-9]{2}[0-9]{1,4}',f) or f in seen or
                    f[:2] not in obj['carriers'] or r['airport'] not in obj['airports']):
                raise ValueError(f'Invalid or duplicate flight: {f}')
            seen.add(f)
            for key in ('scheduled','estimated','actual'):
                if key in r:
                    datetime.time.fromisoformat(r[key])
            times.append(r['actual' if group=='domestic' else 'scheduled'])
        if sorted(times)!=times:
            raise ValueError('Unsorted '+group)
    assigned=set()
    for r in obj['departures']:
        if r['counter'] not in list('ABCDEFGH') or r['status'] not in STATUS:
            raise ValueError('Unsupported flight field')
        if (gate:=r['gate']) is not None:
            if type(gate)!=int or not 1<=gate<=38 or gate in assigned:
                raise ValueError('Invalid or conflicting stand')
            assigned.add(gate)
    return obj


DATA=load()
DATE=datetime.date.fromisoformat(DATA['date'])
DAY=DATE.strftime('%Y.%m.%d')
DEPS=DATA['departures']
GATES={r['gate']:r for r in DEPS if r['gate'] is not None}


@lru_cache(maxsize=128)
def font(face,size):
    return ImageFont.truetype(str(face),size)


def put(d,x,y,w,s,n,color=MILK,face=BOLD,align='left'):
    if not s:return
    f=font(face,n)
    while f.getlength(s)>w and n>7:
        n-=1
        f=font(face,n)
    l,t,r,b=f.getbbox(s)
    offset=0 if align=='left' else (w-r+l)*(.5 if align=='center' else 1.)
    d.text((round(x+offset-l),round(y-(b+t)/2)),s,font=f,fill=color)


def header(width,height,ja,en,stamp,departing):
    im=Image.new('RGB',(width,height),BG)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,width,105),'#10283c' if departing else '#143135')
    accent=GOLD if departing else '#8ee3ca'
    d.rectangle((0,0,7,105),accent)
    put(d,24,34,width-195,ja,39,MILK,JAPAN)
    put(d,25,79,width-178,en,25,accent)
    put(d,width-180,31,160,stamp,32,MILK,DIGITS,'right')
    put(d,width-180,77,160,DAY,21,MILK,REGULAR,'right')
    d.rectangle((0,106,width,147),'#365064' if departing else '#305761')
    d.line((0,height-41,width,height-41),RULE,2)
    put(d,18,height-20,width-36,'KIX   T1       /       運航記録     ARCHIVE        JST',17,'#a6bbc7',BOOK)
    return im,d


def stripe(d,w,i,y,h):
    if i%2==0:d.rectangle((0,y,w,y+h-1),ROW)
    d.line((0,y+h-1,w,y+h-1),'#2b3c48',1)


def departure(later):
    w,h=800,1016
    im,d=header(w,h,'国際線出発','International Departures',DATA['asOf']+'  JST',True)
    offset=(len(DEPS)+1)//2
    rows=DEPS[offset:] if later else DEPS[:offset]
    for x,n,s in ((18,93,'時刻'),(118,118,'便名'),(254,216,'行先  Destination'),
                  (478,70,'カウンタ'),(563,68,'搭乗口'),(652,126,'案内  Status')):
        put(d,x,126,n,s,19,MILK,JAPAN)
    for i,r in enumerate(rows):
        y=148+i*75
        ja,en,_=DATA['airports'][r['airport']]
        code=r['flight']
        stripe(d,w,i,y,75)
        put(d,17,y+32,92,r['scheduled'],36,MILK,DIGITS)
        if 'estimated' in r:
            put(d,18,y+60,90,r['estimated'],20,GOLD)
        put(d,116,y+26,125,code,31)
        put(d,117,y+55,125,DATA['carriers'][code[:2]],17,'#adc6d6',REGULAR)
        put(d,253,y+23,202,ja,24,MILK,JAPAN)
        put(d,254,y+53,204,en,21,'#bcd1df',REGULAR)
        put(d,476,y+37,66,r['counter'],29,MILK,BOLD,'center')
        if r['gate'] is not None:
            put(d,557,y+36,69,str(r['gate']),39,GOLD,DIGITS,'center')
        a,b,c=STATUS[r['status']]
        put(d,651,y+25,132,a,22,c,JAPAN)
        put(d,652,y+53,132,b,18,c,REGULAR)
    put(d,w-123,h-20,103,f'{1+int(later)}   /   2',20,MILK,BOLD,'right')
    return im


def concourse():
    w,h=544,1184
    im,d=header(w,h,'国際線出発','Departures',DATA['asOf']+'  JST',True)
    for x,n,s in ((14,70,'時刻'),(105,103,'便名'),(231,190,'行先  Destination'),(451,77,'搭乗口')):
        put(d,x,126,n,s,18,MILK,JAPAN)
    for i,r in enumerate(DEPS):
        y=149+i*47
        stripe(d,w,i,y,47)
        put(d,14,y+23,87,r['scheduled'],27,MILK,DIGITS)
        put(d,105,y+23,119,r['flight'],24)
        put(d,230,y+23,207,DATA['airports'][r['airport']][1],23,'#c8ddea')
        if r['gate'] is not None:
            put(d,450,y+23,68,str(r['gate']),30,GOLD,DIGITS,'center')
    return im


def arrivals(domestic):
    # International rows are a log from the day, not a prediction of what
    # the visitor at 14:22 would have known. Domestic rows omit schedule.
    w,h=640,878
    rows=DATA['domestic'] if domestic else DATA['international']
    im,d=header(w,h,('国内線' if domestic else '国際線')+'到着',
                ('Domestic' if domestic else 'Intl.')+' Arrivals','LOG  /  JST',False)
    for x,n,s in ((18,100,'到着' if domestic else '定刻'),(143,120,'便名'),
                  (276,192,'出発地  From'),(501,120,'空港' if domestic else '到着時刻')):
        put(d,x,126,n,s,18,MILK,JAPAN)
    pitch=round(680/len(rows))
    for i,r in enumerate(rows):
        y=148+pitch*i
        ja,en,_=DATA['airports'][r['airport']]
        stripe(d,w,i,y,pitch)
        c=y+pitch*.5
        if domestic:
            put(d,17,c,111,r['actual'],38,'#92e3c9',DIGITS)
            put(d,142,c-15,124,r['flight'],27)
            put(d,142,c+16,124,DATA['carriers'][r['flight'][:2]],17,'#a8c1ca',REGULAR)
            put(d,277,c-17,215,ja,26,MILK,JAPAN)
            put(d,277,c+18,211,en,23,'#bcd1df',REGULAR)
            put(d,528,c,94,r['airport'],27,AQUA)
        else:
            put(d,17,c,110,r['scheduled'],25,MILK,DIGITS)
            put(d,142,c,119,r['flight'],22)
            put(d,277,c,211,en,21,'#c4d8e6')
            put(d,524,c,91,r.get('actual',''),24,'#92e3c9',DIGITS)
    return im


def gate_card(row):
    """The central display above a desk. The separate lamp carries the number."""
    w,h=448,216
    im=Image.new('RGB',(w,h),'#121f30')
    d=ImageDraw.Draw(im)
    if not row:
        d.rectangle((0,0,w,h),'#17232c')
        put(d,23,61,400,'関西国際空港',32,'#ced7db',JAPAN,'center')
        put(d,23,105,400,'Kansai International Airport',22,'#b4c7cd',REGULAR,'center')
        d.line((48,147,399,147),RULE)
        put(d,23,174,400,'便名未表示    /    No flight listed',18,'#a5b8c3',BOOK,'center')
        return im
    code=row['flight']
    ja,en,_=DATA['airports'][row['airport']]
    d.rectangle((0,0,w,49),'#dbe4e7')
    put(d,13,25,128,code,33,'#132334')
    put(d,155,26,279,DATA['carriers'][code[:2]],23,'#1a3a52',BOLD,'right')
    put(d,16,88,241,ja,40,MILK,JAPAN)
    put(d,17,141,239,en,30)
    d.line((278,66,278,157),RULE,2)
    put(d,290,77,145,'出発   Departure',16,AQUA,BOOK,'center')
    put(d,288,123 if 'estimated' not in row else 111,146,row['scheduled'],51,GOLD,DIGITS,'center')
    if 'estimated' in row:put(d,289,154,144,row['estimated'],22,GOLD,BOLD,'center')
    d.rectangle((0,175,w,215),'#24435b')
    a,b,c=STATUS[row['status']]
    put(d,15,195,115,a,19,c,JAPAN)
    put(d,126,195,112,b,19,c)
    put(d,246,195,188,DAY+'   '+DATA['asOf'],16,'#dde9ef',REGULAR,'right')
    return im


def signs():
    return {'flight_idle':gate_card(None),
            **{'flight_'+r['flight']:gate_card(r) for r in GATES.values()}}
