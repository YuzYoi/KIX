"""Post-check visual landmarks, T1 domestic. All artwork drawn locally.

See https://www.junchans123.com/entry/2023/06/10/080211
(20230522075517, 075621 and 075656). Room and service names follow
the photographed signs. The placards stand in for the fine print, with
no assumed operating hours, eligibility, prices or boarding instructions.
"""
from math import pi
from canyon_signs import JA, ZH, KO, symbol
from flightboards import BOLD, REGULAR, put


def signs():
    from domestic_signs import _canvas, _arrow, WHITE, INK, LIME, DARK
    art={}
    im,d=_canvas(264,34)
    put(d,33,10,55,'Gates',12,LIME,BOLD,'right')
    put(d,31,24,30,'登机口',9,LIME,ZH,'right')
    put(d,65,24,24,'탑승구',9,LIME,KO,'right')
    put(d,94,17,64,'搭乗口',20,LIME,JA)
    symbol(im,161,6,22,'departure',LIME,DARK)
    _arrow(d,204,17,pi/2,13)
    art['dom_way_next']=im
    im,d=_canvas(110,147)
    _arrow(d,30,32,-pi/2,19)
    symbol(im,11,58,32,'departure',LIME,DARK)
    put(d,49,64,58,'搭乗口',16,LIME,JA)
    put(d,49,81,58,'Gates',13,LIME,BOLD)
    put(d,49,95,27,'登机口',9,LIME,ZH)
    put(d,79,95,27,'탑승구',9,LIME,KO)
    art['dom_way_after']=im

    im,d=_canvas(196,46,'#382327')
    d.rectangle((7,7,36,36),fill='#92C3B8')
    d.line(((10,31),(10,11),(31,11)),INK,2)
    d.ellipse((15,14,20,19),fill=INK)
    d.line(((19,21),(22,26),(26,24),(30,29)),INK,3)
    d.line(((15,30),(15,25),(20,25)),INK,2)
    put(d,42,10,149,'カームダウン・クールダウンスペース',9,WHITE,JA)
    put(d,42,23,149,'Calm down, Cool down Space',10,WHITE,REGULAR)
    put(d,42,35,68,'情绪舒缓区',8,WHITE,ZH)
    put(d,111,35,78,'심리 안정 공간',8,WHITE,KO)
    art['dom_panel_calm']=im
    im,d=_canvas(44,64,'#E6E9EC')
    put(d,2,7,40,'ご案内',8,INK,JA,'center')
    for i,c in enumerate(('#8FB5CF','#E4BFC7','#E7B6BC')):
        d.rectangle((3,14+14*i,40,26+14*i),fill=c)
        for k in (0,1,2):
            d.line((6,17+14*i+3*k,35+(i*k)%4,17+14*i+3*k),'#757C84')
    art['dom_print_calm']=im

    # White-and-blue service sign and its separate prohibition pictogram.
    paper='#F5F5EF'
    blue='#155583'
    im,d=_canvas(89,138,paper)
    d.rectangle((0,0,88,10),fill=blue)
    d.rectangle((0,125,88,137),fill=blue)
    d.line((44,12,44,124),'#98A7B5')
    put(d,1,17,42,'自動運転',8,INK,JA,'center')
    put(d,1,27,42,'サービス',8,blue,JA,'center')
    put(d,46,19,40,'乗車制限',8,INK,JA,'center')
    put(d,46,65,40,'行き先',8,INK,JA,'center')
    put(d,45,76,43,'ショップ',8,blue,JA,'center')
    put(d,45,85,43,'レストラン',8,blue,JA,'center')
    for i,c in enumerate(('#317C75','#2F7891')):
        y=53+i*45
        d.ellipse((10,y-12,37,y+15),outline=blue,width=2)
        d.ellipse((7,y-12,18,y-1),fill=c)
        put(d,1,y+5,11,str(i+1),10,blue,BOLD,'center')
        d.rounded_rectangle((19,y-3,27,y+6),1,outline=blue,width=1)
        d.line((24,y+3,24,y+11,31,y+11),blue,width=2)
        for x in (53,68,79):
            d.ellipse((x-4,y-19,x+4,y-11),outline=c,width=1)
        for k in range(4):
            d.line((47,y-6+k*3,82-(i+k)%6,y-6+k*3),'#9CA3AC')
    put(d,0,131,44,'WHILL',7,WHITE,BOLD,'center')
    put(d,44,131,44,'WHILL',7,WHITE,BOLD,'center')
    art['dom_print_whill']=im
    im,d=_canvas(44,62,paper)
    d.rectangle((1,1,42,10),fill=blue)
    d.rectangle((1,51,42,60),fill=blue)
    put(d,1,6,42,'注意事項',8,WHITE,JA,'center')
    put(d,1,55,42,'No Pushing',8,WHITE,BOLD,'center')
    d.ellipse((12,18,16,22),fill=INK)
    d.line(((14,24),(15,31),(12,41)),INK,2)
    d.line(((14,25),(21,28),(21,36),(32,36)),INK,2)
    d.ellipse((21,20,26,25),fill=blue)
    d.line(((24,27),(24,31),(30,31),(31,38)),blue,3)
    d.ellipse((18,31,27,40),outline=blue,width=2)
    d.ellipse((2,11,41,50),outline='#BD3423',width=4)
    d.line((9,19,34,43),'#BD3423',width=4)
    art['dom_print_push']=im
    return art
