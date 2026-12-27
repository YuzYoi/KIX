"""Local signage. The type and pictograms are drawn into a mipmapped atlas."""
from pathlib import Path
from PIL import ImageFont, Image, ImageDraw
import immigration_signs
import liveries, cz390, flightboards, station_signs, airside_signs, departures_signs, canyon_signs, arcade_signs, arrivals_signs, retail_signs, gate_signs

fonts=Path('/System/Library/Fonts')
jp=next(fonts.glob('*角* W6.ttc'))
bold=fonts/'Supplemental/Arial Bold.ttf'
ivory='#FFFEEE'
lime='#E2F57A'
navy='#231F20'


def text(d,pt,s,sz,color=ivory,face=bold):
    d.text(pt,s,font=ImageFont.truetype(str(face),sz),fill=color,anchor='mm')


def way(ja,en,num='',w=1024):
    im=Image.new('RGB',(w,194),navy)
    d=ImageDraw.Draw(im)
    d.polygon([(83,35),(145,101),(125,119),(96,86),(96,158),(70,158),
               (70,86),(41,119),(21,101)],fill=lime)
    x=155
    if num:
        d.rounded_rectangle((158,33,296,161),12,fill=lime)
        text(d,(227,100),num,74,navy)
        x=315
    mid=(x+w)/2
    text(d,(mid,66),ja,min(68,int((w-x-28)/len(ja))),lime,jp)
    text(d,(mid,144),en,min(47,int((w-x-30)/(len(en)*.565))))
    return im


def portal(ja,en,zh,ko):
    # A single luminous header with a large Japanese legend, as seen in the
    # renovated concourse. Original artwork, not a crop of the reference.
    im=Image.new('RGB',(1200,184),navy)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((29,26,161,158),12,fill=lime)
    d.polygon([(95,46),(143,94),(129,108),(105,84),(105,138),(85,138),
               (85,84),(61,108),(47,94)],fill=navy)
    text(d,(464,93),ja,96,lime,jp)
    d.line([(757,30),(757,154)],'#60849A',3)
    text(d,(976,63),en,48,lime)
    text(d,(874,128),zh,34,ivory,fonts/'Hiragino Sans GB.ttc')
    text(d,(1073,128),ko,36,ivory,fonts/'AppleSDGothicNeo.ttc')
    return im


def signs():
    data={
        't1':way('第1ターミナル','Terminal 1','T1',1176),
        'depart':way('国際線出発','International Departures','4F',892),
        'station':way('鉄道  ・  関西空港駅','Railways    Kansai-airport Station','2F',1230),
        'border':portal('出国審査','Immigration','出境审查','출국심사'),
        'back':way('国際線出発ロビー','International Departures','4F',1180),
        'arrive':way('国内線出発・到着','Domestic Departures / Arrivals','2F',1120)
    }
    for key,ja,en,color in [('shop','旅の道具','T R A V E L    G O O D S','#294943'),
                            ('cafe','珈琲と軽食','K A N S A I    C O F F E E','#56372F')]:
        im=Image.new('RGB',(896,160),color)
        d=ImageDraw.Draw(im)
        text(d,(205,77),ja,54,ivory,jp)
        d.line((392,38,392,122),'#D6B687',2)
        text(d,(630,80),en,29)
        data[key]=im
    # A–H overhead location beacons. The black pad surrounds a luminous letter.
    letterface=ImageFont.truetype(str(bold),205)
    for ch in 'ABCDEFGH':
        im=Image.new('RGB',(224,224),'#101417')
        glyph=Image.new('L',im.size)
        ImageDraw.Draw(glyph).text((112,112),ch,font=letterface,fill=255,anchor='mm')
        glyph=glyph.crop(glyph.getbbox())
        x,y=(im.width-glyph.width)//2,(im.height-glyph.height)//2
        im.paste('#EFF715',(x,y,x+glyph.width,y+glyph.height),glyph)
        data['letter'+ch]=im
    im=Image.new('RGB',(480,240),'#15365D')
    d=ImageDraw.Draw(im)
    departures_signs.symbol(im,37,33,17,'plane','#D3DEE8')
    text(d,(163,33),'国際線  International',20,'#D3DEE8',jp)
    text(d,(434,33),'KIX',25)
    d.line((19,62,460,62),'#96A9BB',2)
    text(d,(240,116),'チェックイン',47,ivory,jp)
    text(d,(240,185),'Check-in',53)
    data['lcd']=im
    import domestic_signs, wingin_signs, ingress_signs, reclaim_signs
    import amenities_signs, lounge_signs, roadstock_signs, aeroplaza_signs, t2_signs, card_signs
    import curb_signs, wing_stop_signs, food_signs, busgate_signs
    art={'k_'+k:v for k,v in data.items()}
    for module in (immigration_signs,station_signs,airside_signs,departures_signs,canyon_signs,
                   arcade_signs,arrivals_signs,retail_signs,gate_signs,flightboards,liveries,cz390,
                   domestic_signs,wingin_signs,ingress_signs,reclaim_signs,amenities_signs,
                   lounge_signs,roadstock_signs,aeroplaza_signs,t2_signs,card_signs,
                   curb_signs,wing_stop_signs,food_signs,busgate_signs):
        extra=module.signs()
        overlap=art.keys()&extra.keys()
        if overlap:raise ValueError(f'Duplicate art keys in {module.__name__}: {sorted(overlap)}')
        art.update(extra)
    return art
