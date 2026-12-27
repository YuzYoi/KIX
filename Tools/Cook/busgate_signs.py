"""International bus lounge signs at 15/18 and 1F. No invented flight data.

2023-12-30 photo of the 104,105 ↓ box and portable blue 1F arrow:
https://winningtravel.co.jp/wts/wp-content/uploads/2024/01/IMG_7526.jpg
Older KIX number-vs-screen composition and priority seating marker:
https://kix-base.hatenablog.com/entry/2019/04/28/210041
https://trip.anakama.com/ana-flying-honu-charterflight2/
The artwork below redraws the iconography at atlas scale. The other faces,
idle LCD airport identification and bilingual wording are approximations.
No advertising, service or historical departure has been transcribed.
"""
from PIL import Image, ImageDraw
from canyon_signs import ROOT, JA, FONT, AQUA, WHITE, font, legend, symbol

BLACK='#1B1A1C'
LIME='#E4F65A'
NAVY='#20294C'
SUP=ROOT/'Supplemental'
NARROW=SUP/'Arial Narrow.ttf'
FINE=SUP/'Arial.ttf'
ITALIC=SUP/'Arial Italic.ttf'
SMOOTH=Image.Resampling.LANCZOS


def _label(im,rect,t,col=WHITE,face=FONT):
    """Fit tall condensed numerals and the vehicle lettering independently."""
    l,u,r,b=rect
    f=font(face,260)
    a,h,c,e=f.getbbox(t)
    pad=Image.new('L',(c-a,e-h),0)
    ImageDraw.Draw(pad).text((-a,-h),t,font=f,fill=255)
    ink=pad.crop(pad.getbbox()).resize((r-l,b-u),SMOOTH)
    im.paste(col,(l,u,r,b),ink)


def _arrow(im,x,y,h,angle,colour=LIME,bg=BLACK):
    tile=Image.new('RGB',(256,256),bg)
    symbol(tile,0,0,256,'up',colour,bg)
    im.paste(tile.rotate(angle,Image.Resampling.BICUBIC,fillcolor=bg)
             .resize((h,h),SMOOTH),(x,y))


def _entrance(tag):
    im=Image.new('RGB',(944,120),BLACK)
    d=ImageDraw.Draw(im)
    _arrow(im,14,7,106,45 if tag==104 else -45)
    symbol(im,119,19,82,'lift',AQUA,BLACK)
    d.line((311,10,311,110),LIME,3)
    _label(im,(389,22,801,98),'104, 105' if tag==104 else '101–103',LIME)
    _arrow(im,817,3,114,180)
    return im


def _direction(tag=0):
    im=Image.new('RGB',(768,116),BLACK)
    if tag:
        symbol(im,18,17,82,'bus',LIME,BLACK)
        _label(im,(132,26,473,90),'101–103' if tag==101 else '104, 105',LIME)
        d=ImageDraw.Draw(im)
        d.line((562,12,562,104),LIME,3)
        _label(im,(621,25,716,91),'1F',LIME)
    else:
        _arrow(im,10,7,102,0)
        _label(im,(132,28,218,88),'2F',LIME)
        d=ImageDraw.Draw(im)
        d.line((247,14,247,102),LIME,3)
        legend(d,(274,15,744,61),'国際線搭乗口',48,LIME,JA,'center')
        legend(d,(274,69,744,100),'International Gates',40,LIME,FONT,'center')
    return im


def _access():
    im=Image.new('RGB',(240,240),'#175997')
    d=ImageDraw.Draw(im)
    d.ellipse((78,20,116,58),WHITE)
    d.arc((34,80,161,210),25,266,WHITE,16)
    d.line([(98,66),(109,131),(154,131),(188,187),(211,178)],WHITE,18,joint='curve')
    d.line((102,94,152,94),WHITE,13)
    return im.resize((96,96),SMOOTH)


def _priority():
    im=Image.new('RGB',(244,282),NAVY)
    d=ImageDraw.Draw(im)
    for i in range(4):
        x=12+56*i
        d.rectangle((x,18,x+52,119),WHITE)
        d.ellipse((x+16,36,x+30,50),NAVY)
        d.line([(x+18,54),(x+20,78),(x+34,78),(x+39,96)],NAVY,9,joint='curve')
        d.line([(x+7,60),(x+11,87),(x+28,87)],NAVY,4)
        if i==0:
            d.line((x+42,72,x+47,97),NAVY,3)
            d.line((x+22,60,x+42,72),NAVY,5)
        elif i==1:d.ellipse((x+16,56,x+34,75),NAVY)
        elif i==2:
            d.ellipse((x+30,55,x+40,65),NAVY)
            d.line((x+23,65,x+39,70),NAVY,5)
        else:d.line([(x+7,43),(x+9,55),(x+37,64)],NAVY,4)
    legend(d,(13,133,231,170),'優先座席',38,WHITE,JA,'center')
    legend(d,(13,181,231,214),'Priority Seat',34,WHITE,FONT,'center')
    legend(d,(13,230,231,261),'优先座位   교통약자석',21,WHITE,
           SUP/'Arial Unicode.ttf','center')
    return im


def _lounge():
    result={}
    for i in range(101,106):
        im=Image.new('RGB',(250,256),BLACK)
        _label(im,(43,37,207,219),str(i),WHITE,NARROW)
        result['lit_'+str(i)]=im
    for tag in (101,104):
        result['way_top'+str(tag)]=_entrance(tag)
        result['way_arrive'+str(tag)]=_direction(tag)
    result['way_return']=_direction()
    for tag in (101,104):
        im=Image.new('RGB',(204,248),NAVY)
        _arrow(im,50,6,104,135 if tag==101 else -135,WHITE,NAVY)
        _label(im,(31,121,171,218),'1F')
        result['print_one'+str(tag)]=im
    result['panel_access']=_access()
    result['panel_priority']=_priority()
    # The dark retracting belt and the small door warning are visible in
    # https://ameblo.jp/h916-kibiexp31/entry-12936119435.html and the
    # SFC Traveler wing photographs linked in busgate_access.py.
    im=Image.new('RGB',(440,42),'#24252A')
    legend(ImageDraw.Draw(im),(7,3,433,39),'KANSAI AIRPORTS',49,WHITE,FONT,'center')
    result['film_belt']=im.resize((220,21),SMOOTH)
    # Wheeled equipment at G18, directly above the northern main lounge.
    # The header is a fixed label. The separate time window stays unlit.
    im=Image.new('RGB',(600,200),BLACK)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((14,16,167,177),6,outline=WHITE,width=5)
    d.line([(34,153),(86,153),(86,138),(105,138),(105,123),(124,123),
            (124,108),(145,108)],WHITE,6)
    d.polygon([(35,94),(28,75),(36,73),(49,86),(78,75),(75,47),(84,43),
               (100,66),(135,54),(143,55),(149,62),(142,68),(99,83),
               (84,123),(72,126),(79,91),(46,101)],WHITE)
    legend(d,(196,15,584,72),'搭 乗 予 定 時 刻',58,WHITE,JA,'center')
    legend(d,(196,78,584,130),'Boarding Time',57,WHITE,FONT,'center')
    legend(d,(196,140,584,180),'登机时间    탑승시간',36,WHITE,
           SUP/'Arial Unicode.ttf','center')
    result['panel_board']=im.resize((312,104),SMOOTH)
    im=Image.new('RGB',(216,139),'#E5B743')
    d=ImageDraw.Draw(im)
    d.polygon([(37,11),(4,78),(69,78)],BLACK)
    d.line((37,34,37,57),WHITE,6)
    d.ellipse((34,64,40,70),WHITE)
    legend(d,(70,8,209,42),'ドアに',32,BLACK,JA,'center')
    legend(d,(70,43,209,81),'ご注意',32,BLACK,JA,'center')
    d.rectangle((0,91,215,138),'#F3F1EB')
    legend(d,(5,97,211,132),'Watch the doors',26,BLACK,FONT,'center')
    result['print_door']=im.resize((108,70),SMOOTH)
    for level in (1,2):
        im=Image.new('RGB',(90,84),'#172126')
        _label(im,(32,15,62,68),str(level),'#F6AE60')
        result['lcd_floor'+str(level)]=im
    im=Image.new('RGB',(448,250),'#1F3261')
    d=ImageDraw.Draw(im)
    for y in range(im.height):
        d.line((0,y,im.width,y),(23,44+y//12,85+y//6))
    legend(d,(12,74,436,130),'関西国際空港',47,WHITE,JA,'center')
    legend(d,(12,142,436,177),'Kansai International Airport',26,WHITE,FINE,'center')
    result['lcd_idle']=im
    result['sleep_idle']=Image.new('RGB',(48,27),'#16191F')
    return result


def _fleet():
    # Vehicle 30-12, not a landside limousine. Use the unassigned 南海
    # destination matrix shown on the actual airside battery-electric bus.
    # https://www.nankaibus.jp/info/73558/  (6 November 2025)
    # Further photo links, proportions and physical limits in busgate_coach.py.
    result={}
    im=Image.new('RGB',(480,100),'#1E2526')
    d=ImageDraw.Draw(im)
    legend(d,(60,5,420,68),'南　　海',69,'#E6E8E8',JA,'center')
    legend(d,(120,76,360,95),'NANKAI',24,'#DBE3E6',FINE,'center')
    for i in range(0,480,5):d.line((i,0,i,99),'#434646')
    for j in range(0,100,5):d.line((0,j,479,j),'#434646')
    result['lcd_nankai']=im.resize((240,50),SMOOTH)
    for key,bg,size in (('film_ev','#47B7E4',(184,41)),('film_evfront','#2456A7',(170,36))):
        im=Image.new('RGB',(736,164),bg)
        d=ImageDraw.Draw(im)
        d.polygon(((6,90),(88,8),(56,153)),fill='#E7372B')
        d.polygon(((88,8),(168,90),(121,153)),fill='#F58B30')
        d.polygon(((56,153),(88,8),(85,96)),fill='#B92D37')
        d.polygon(((121,153),(88,8),(92,96)),fill='#EB5D2D')
        _label(im,(211,25,726,139),'NANKAI',WHITE,ITALIC)
        result[key]=im.resize(size,SMOOTH)
    im=Image.new('RGB',(576,80),'#171C23')
    _label(im,(35,9,541,70),'ELECTRIC BUS',WHITE,SUP/'Bradley Hand Bold.ttf')
    result['film_electric']=im.resize((288,40),SMOOTH)
    im=Image.new('RGB',(288,144),'#1D4638')
    d=ImageDraw.Draw(im)
    legend(d,(43,7,245,41),'和泉 200',31,WHITE,JA,'center')
    legend(d,(5,51,41,133),'か',34,WHITE,JA,'center')
    _label(im,(49,47,275,131),'30-12')
    result['film_plate']=im.resize((96,48),SMOOTH)
    return result


def signs():
    return {'busgate_'+key:image for family in (_lounge(),_fleet())
            for key,image in family.items()}
