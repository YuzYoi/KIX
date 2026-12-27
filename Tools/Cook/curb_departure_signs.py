"""4F, T1 curb. Original small signs built for the dimensions in curb_departure.

White six-cell airline cassettes and the square T1 corner light:
https://osaka-sirokichi.seesaa.net/article/500021010.html (DSC_0085/0091).
Tilted lectern, blue accessibility decal and entry fascia:
https://note.com/groco/n/nad5dc8a8e3bd (4F E).
https://www.kansai-airport.or.jp/en/access/to-airport/bus
https://www.kansai-airport.or.jp/faq/191
https://osaka-info.jp/en/handsfreetravel-osaka/sightseeing-from-kansai-international-airport/

Lettering and translations are reconstructed, not facsimiles. The airline
selection follows the 13 August 2026 check-in ledger used inside. It does
not establish the precise placement of each airline's plate on that date.
"""
from PIL import Image, ImageDraw
from canyon_signs import JA, ZH, KO, FONT, legend, symbol
from counter_screens import brand, counters


PAPER='#F4F5F2'
INK='#243146'
BLUE='#254275'


def _airlines(letter):
    # Individual pressed rails, old-stock blank inserts and airline colours
    # like the two-by-three box hanging out over the pavement at D and E.
    im=Image.new('RGB',(576,384),'#757678')
    d=ImageDraw.Draw(im)
    codes=list(dict.fromkeys(code for side in counters.TOWER[letter] for code in side))
    for j in range(6):
        u=288*(j%2)+5
        v=128*(j//2)+5
        if j<len(codes):
            im.paste(brand(codes[j],278,118),(u,v))
        else:
            d.rectangle((u,v,u+277,v+117),fill=('#E9E9E6','#EEECE9')[(j+ord(letter))%2])
        d.line((u,v+117,u+277,v+117),'#B5B2A9',3)
        for x in (u+5,u+272):
            d.ellipse((x-2,v+58,x+2,v+62),'#747471')
    return im.resize((192,128),Image.Resampling.LANCZOS)


def _vehicle(d,x,y,taxi):
    d.polygon([(x-20,y+1),(x-15,y-14),(x+15,y-14),(x+20,y+1)],INK)
    d.polygon([(x-15,y),(x-11,y-10),(x+11,y-10),(x+15,y)],PAPER)
    d.rounded_rectangle((x-23,y-2,x+23,y+13),radius=4,fill=INK)
    for i in (-1,1):
        u=x+16*i
        d.rounded_rectangle((u-4,y+11,u+4,y+19),radius=2,fill=INK)
        d.ellipse((u-3,y+2,u+3,y+8),PAPER)
    if taxi:d.rectangle((x-6,y-19,x+6,y-15),INK)


def _curb(kind,ja,en,zh,ko):
    im=Image.new('RGB',(352,96),PAPER)
    d=ImageDraw.Draw(im)
    if kind in ('group','limo'):
        symbol(im,10,19,54,'bus',PAPER,INK)
    else:
        _vehicle(d,37,44,kind=='taxi')
    d.line((70,13,70,83),'#B2B6B7',2)
    legend(d,(82,6,347,38),ja,28,INK,JA)
    legend(d,(82,43,347,65),en,21,INK,FONT)
    legend(d,(82,70,189,89),zh,16,BLUE,ZH)
    legend(d,(195,70,348,89),ko,16,BLUE,KO)
    d.rectangle((0,92,351,95),BLUE)
    return im


def _access():
    im=Image.new('RGB',(120,120),'#2255A3')
    d=ImageDraw.Draw(im)
    d.arc((17,43,84,107),-23,243,PAPER,9)
    d.ellipse((36,10,56,30),PAPER)
    d.line([(44,30),(51,63),(78,63),(94,92),(107,85)],PAPER,9,joint='curve')
    d.line((48,44,74,44),PAPER,8)
    d.rectangle((2,2,117,117),outline=PAPER,width=4)
    return im.resize((60,60),Image.Resampling.LANCZOS)


def _lectern():
    im=Image.new('RGB',(272,160),PAPER)
    d=ImageDraw.Draw(im)
    legend(d,(8,3,58,35),'4F',35,INK)
    symbol(im,62,4,28,'departure',INK,PAPER)
    legend(d,(97,1,261,21),'国際線出発',20,INK,JA)
    legend(d,(97,23,269,36),'International Departures',13,INK)
    d.rectangle((5,42,266,85),INK)
    legend(d,(11,44,258,64),'チェックインカウンター',18,PAPER,JA)
    legend(d,(12,66,253,82),'Check-in counters',15,PAPER)
    for i,letter in enumerate('ABCDEFGH'):
        x=12+i*29+(16 if i>=4 else 0)
        d.rounded_rectangle((x,91,x+25,118),radius=2,fill=BLUE)
        legend(d,(x,92,x+25,117),letter,22,PAPER,FONT,'center')
    legend(d,(11,127,135,150),'国际航班出发',16,INK,ZH)
    legend(d,(149,127,266,150),'국제선 출발',16,INK,KO)
    return im


def _no_parking():
    # Stopping to set a passenger down is permitted, parking is not.
    im=Image.new('RGB',(130,144),PAPER)
    d=ImageDraw.Draw(im)
    d.ellipse((32,7,98,73),fill=BLUE,outline='#BC3940',width=7)
    d.line((43,17,87,63),'#BC3940',8)
    legend(d,(5,78,125,106),'駐車禁止',27,'#B5323E',JA,'center')
    legend(d,(5,113,125,135),'No Parking',21,INK,FONT,'center')
    return im


def signs():
    tag=Image.new('RGB',(112,112),PAPER)
    legend(ImageDraw.Draw(tag),(6,11,106,101),'T1',92,INK,FONT,'center')
    art={'curb_lit_4f_t1':tag,'curb_film_4f_access':_access(),
         'curb_print_4f_guide':_lectern(),'curb_panel_4f_parking':_no_parking()}
    for letter in 'ABCDEFGH':
        art['curb_panel_4f_carrier_'+letter]=_airlines(letter)
    for args in (('limo','リムジンバスおりば','Limousine Bus Drop-off','机场巴士下客处','리무진 버스 하차장'),
                 ('taxi','タクシーおりば','Taxi Drop-off','出租车下客处','택시 하차장'),
                 ('group','団体バスおりば','Group Tour Bus Drop-off','团体巴士下客处','단체 버스 하차장'),
                 ('private','一般車おりば','Private Car Drop-off','私家车下客处','일반 차량 하차장')):
        art['curb_panel_4f_'+args[0]]=_curb(*args)
    return art
