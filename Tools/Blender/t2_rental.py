"""Rental bays in the T2 public corridor, using the two installation photos.

https://wifibox-jp.telecomsquare.net/location_details.php?locationID=27
Departure side, one unit next to the overseas travel insurance machine.
https://wifibox-jp.telecomsquare.net/location_details.php?locationID=28
Arrival side, a pair of units next to a beverage machine.
The position diagrams identify the two ends of the same public corridor.
Bay depths and offsets from the adjacent doors are fitted, not surveyed.
Photographs are undated. No product price or live stock information is shown.
"""
from math import pi,cos,sin
import kit
from kit import sign,quad,tube,box
from t2_geometry import F,E,FRAME,EDGE,SILVER,STEEL,GLASS,b,line,instance,top

DARK='1A1C20'
FACE='0E1011'
PALE='ECEAE2'
JADE='006868'


def _recess(x0,y0,x,y1,h,finish,a,c):
    # Keep the original walk and block rectangles. This cabinet is inset,
    # entirely behind the plane of the public wall, looking towards +X.
    rear=x-1.018
    left=min(rear-.089,x0)
    for lo,hi in ((y0,a),(c,y1)):
        line('x',(x+x0)/2,lo,hi,0,h,x-x0,finish)
    if x0>rear:
        for y in (a-.044,c+.044):
            line('y',y,left,x0,0,2.15,.088,finish)
    line('x',(left+rear)/2,a,c,0,2.15,rear-left,finish)
    line('x',rear+.009,a,c,.002,.126,.018,STEEL)
    line('x',(left+x)/2,a,c,2.15,h,x-left,finish)
    for i in (0,1):
        for j in range(4):
            u=rear+.509*i
            v=a+(c-a)*j/4
            top(u+.002,v+.002,u+.507,v+(c-a)/4-.002,.003,'floor:E8E5DC')
    line('x',x-.33,a+.16,c-.16,2.119,2.15,.096,FRAME)
    line('x',x-.33,a+.17,c-.17,2.111,2.119,.072,'light:FFF9EE')
    for y in (a+.397,c-.267):
        b(rear+.012,y,.297,.026,.123,.092,STEEL)
        for s in (-.022,.022):
            b(rear+.027,y+s,.297,.005,.013,.03,EDGE)


def _box():
    # Shallow plinth and black sheet casing. Two ten-port banks, each with
    # five stacked pairs. Reuse one drawing at the head and centre.
    box((0,0,.007),(.547,.508,.014),DARK,caps=(False,True))
    box((0,0,.799),(.426,.307,1.571),DARK)
    box((.218,0,.359),(.016,.261,.452),FACE)
    box((.231,0,.358),(.011,.247,.431),'222328')
    tube((.236,-.098,.537),(.246,-.098,.537),.009,SILVER,6)
    for z in (.827,1.357):
        box((.217,0,z),(.014,.273,.415),FACE)
        for i in range(5):
            v=z+(i-2)*.070
            for s in (-1,1):
                y=s*.062
                box((.228,y,v),(.011,.101,.049),'242628')
                box((.236,y,v),(.009,.086,.031),'080A0D')
                box((.241,y,v+.011),(.006,.069,.004),'485559')
        box((.233,0,z+.184),(.021,.113,.012),'999D9D')
    for z in (1.093,1.663):
        box((.216,0,z),(.052,.264,.146),'080809')
        sign((.246,0,z),.224,.113,E,'t2_lcd_int_rental')
    box((.154,0,1.621),(.074,.138,.095),'161819')
    for s in (-1,1):
        # White side film, with the wordmark rotated down the case.
        sign((0,s*.157,.849),.166,.861,(0,s),'t2_film_int_box')
        kit.cur.uv[len(kit.cur.f)-1]=[(1,0),(1,1),(0,1),(0,0)]


def _soda():
    # Vending case next to the double unit. The rows share the illuminated
    # beverage art already in the domestic lounge.
    for y in (-.422,.422):
        for x in (-.281,.281):
            box((x,y,.071),(.096,.101,.142),EDGE,caps=(False,True))
            box((x,y,.009),(.132,.152,.018),STEEL,caps=(False,True))
    box((0,0,.978),(.758,1.124,1.713),'C0C0BE')
    box((.399,0,.991),(.046,1.103,1.683),'D0D0CE')
    box((.425,0,1.372),(.014,1.016,.813),FRAME)
    sign((.436,0,1.372),.981,.789,E,'t2_lit_dom_cold')
    for i in range(3):
        for j in range(8):
            y=-.428+.122*j
            z=1.002+.263*i
            tube((.441,y,z),(.459,y,z),.017,'343837',8)
            box((.46,y,z),(.006,.023,.012),'8E342E')
    box((.429,-.248,.767),(.019,.398,.285),'AEAFAD')
    box((.444,.176,.817),(.045,.282,.173),EDGE)
    box((.47,.148,.786),(.014,.143,.041),FACE)
    tube((.467,.231,.856),(.495,.231,.856),.049,FACE,10)
    box((.501,.229,.856),(.019,.072,.012),'DEBD51')
    box((.43,-.069,.428),(.028,.779,.213),DARK)
    box((.446,-.069,.455),(.016,.748,.138),'666764')
    box((.434,0,.168),(.027,.965,.048),EDGE)


def _insurance():
    # Sloping turquoise fascia and two acrylic privacy cheeks. Local +X
    # points towards the passenger, +Y is right when facing this cabinet.
    box((-.087,0,.801),(.567,.889,1.602),PALE,caps=(False,True))
    box((-.019,0,.414),(.694,.893,.828),'DDDACE',caps=(False,True))
    box((.114,0,.871),(.487,1.019,.088),PALE)
    box((.17,0,.062),(.372,.493,.124),'CCC9C0',caps=(False,True))
    box((.254,0,.617),(.231,.491,.957),PALE)
    box((.298,0,.878),(.18,.459,.471),JADE)
    for y in (-.098,.098):
        box((.402,y,1.012),(.068,.123,.086),DARK)
        box((.439,y,1.01),(.011,.102,.017),FACE)
    box((.394,-.074,.872),(.019,.196,.121),PALE)
    box((.407,-.077,.872),(.012,.114,.008),DARK)
    # Map normalized coordinates onto the inclined control surface.
    def inset(u,v,k):
        return .388-.174*v+k,u,1.107+.257*v+k*.677
    for y in (-.2295,.2295):
        quad((.149,y,1.102),(.389,y,1.102),(.215,y,1.364),(.149,y,1.364),JADE)
    for half,lo,hi,z,material in ((.23,0,1,0,JADE),(.186,.165,.879,.004,DARK),
                                (.165,.225,.814,.009,'sign:t2_lcd_int_insurance')):
        if material.startswith('sign:'):
            kit.cur.uv[len(kit.cur.f)]=[(0,0),(1,0),(1,1),(0,1)]
        quad(inset(-half,lo,z),inset(half,lo,z),
             inset(half,hi,z),inset(-half,hi,z),material)
    box((.208,0,1.476),(.047,.532,.201),'234C3E')
    box((.218,0,1.692),(.134,.705,.194),FRAME)
    sign((.289,0,1.692),.662,.161,E,'t2_lit_int_insurer')
    for side in (-1,1):
        y=side*.32
        box((.212,y,.93),(.305,.076,.032),STEEL)
        path=[(.172+.195*cos(k*pi/16),y,1.235+.317*sin(k*pi/16)) for k in range(9)]
        for a,c in zip(path,path[1:]):
            quad((a[0],y,.931),a,c,(c[0],y,.931),GLASS)
            tube(a,c,.007,SILVER,5,caps=(False,False))
        quad((.173,y,.931),(.173,y,1.551),(.12,y,1.551),(.12,y,.931),GLASS)
        tube((.367,y,.931),(.367,y,1.235),.007,SILVER,5,caps=(False,False))
        box((.308,y,.956),(.082,.123,.021),'F6F5EF')


def arrival(x0,y0,x,y1,h,finish):
    a,c=-931.384,-928.755
    _recess(x0,y0,x,y1,h,finish,a,c)
    for y in (-931.073,-930.534):
        instance('int.rental.box',(x-.327,y,F),49,_box)
    instance('int.rental.drinks',(x-.524,-929.56,F),65,_soda)


def departure(x0,y0,x,y1,h,finish):
    a,c=-988.936,-986.836
    _recess(x0,y0,x,y1,h,finish,a,c)
    # This service room is beyond the edge of the walkable spine slab.
    top(x-1.018,a,574.,c,0,'floor:9B9B91')
    sign((x+.005,(a+c)/2,F+2.368),2.047,.38,E,'t2_panel_int_insurance')
    instance('int.rental.insurance',(x-.472,-988.224,F),63,_insurance)
    instance('int.rental.box',(x-.336,-987.358,F),49,_box)
    b(x-.211,-987.142,1.486,.203,.129,.243,FRAME)
    b(x-.102,-987.142,1.485,.026,.116,.21,'C5B077')
    b(x-.087,-987.142,1.544,.007,.115,.053,'29488F')
    for k in range(3):
        b(x-.086,-987.142,1.398+k*.021,.01,.085,.007,PALE)
    # Flush ancillary door on the left margin of the photographed bay.
    y=a-.637
    b(x+.01,y,1.046,.02,1.074,2.092,'C4C3B9')
    b(x+.022,y,1.025,.018,1,2.05,PALE)
    b(x+.036,y,1.586,.011,.742,.234,'F4F3EE')
    sign((x+.045,y,F+1.586),.715,.133,E,'t2_panel_int_insurance')
    tube((x+.034,y-.396,1.019+F),(x+.075,y-.396,1.019+F),.032,STEEL,8)
    # Thin base, shadow joints and flush returns in the otherwise unbroken
    # approach next to the check-in link. Spacing is fitted to the old shell.
    for lo,hi in ((y0,a-1.18),(c,y1),(-1038.38,-1016.07)):
        line('x',x+.009,lo,hi,.002,.149,.018,STEEL)
        line('x',x+.004,lo,hi,2.35,2.364,.009,'B4B7AE')
        count=round((hi-lo)/1.21)
        for j in range(1,count):
            b(x+.004,lo+(hi-lo)*j/count,1.25,.008,.009,2.2,'C9CBC3')
