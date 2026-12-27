"""Tasty Street envelope and woodwork. See food.py for the dated plan.

The charcoal walk makes two real turns, with staggered veneer cut ends,
as in IMG_7662, 7665 and 7667. No tile or decal covers another floor.
The short side aisles lead to the recessed counter line. The core near
the north entrance must stop short of the 3F→1F international well.
The ceiling has three levels: lower along the skirting, square ash panels
on the promenade and a charcoal track canopy over the dining islands.
"""
from math import ceil
from kit import walk
from food_fit import (F2, INK, IRON, BRONZE, EDGE, WARM, WHITE, BACK, LEFT,
                      batch, repeat, bar, rect, stop, post, surface,
                      housing, dot)

# Net portal faces in domestic._main_deck, looking toward the apron.
A,B,C,D = 33.985,39.429,76.800,83.080
WELL, NOTCH, REAR, END, CORNER = 46.98,29.68,36.18,90.40,78.18
LEVEL, LOWER, HIGH = 3.55,3.01,3.81
PANEL = 'wall:CBA273'
POST = 'wall:C19565'
BASE = 'metal:554843'
TOP = 'roof:C49A6B'
LIGHT = 'roof:F3E0C5'
NIGHT = 'roof:282626'
PINK = 'wall:DFCAAC'
MAPLE_COLOUR = 'wall:BD9668'
# Centreline of the entrance and clear axis of each opening to the counters.
DOORS = ((A,B),(C,D))
CROSS = ((47.34,48.78),(56.94,58.70),(65.92,67.44),(73.46,75.25))


def _deck():
    batch('deck',128)
    for l,r in DOORS:
        walk(l,18,r,18.175,F2)
        surface(l,18,r,18.17,-.68,'roof:888E92',True)
    for l,b,r,t in ((A,18.17,WELL,NOTCH),(WELL,18.17,D,REAR),
                    (D,18.17,END,25.53)):
        walk(l,b,r,t,F2)
        surface(l,b,r,t,-.68,'roof:888E92',True)

    # Split the two main portals, transverse spine and four cross aisles
    # into mutually exclusive pieces; thin planks taper into the dark field.
    stone,ash = [],[]
    def piece(a,b,c,d,wood=False):
        if c-a>1e-7 and d-b>1e-7:
            (ash if wood else stone).append((a,b,c,d))
    def zebra(a,b,c,d,lo,hi):
        n = ceil((d-b)/.244)
        for i in range(n):
            u,v=b+(d-b)*i/n,b+(d-b)*(i+1)/n
            x=lo+(.274,.108,.041,.21,.39,.17,.33)[i%7]
            y=hi-(.276,.123,.36,.184,.304)[i%5]
            piece(a,u,x,v,True)
            piece(x,u,y,v)
            piece(y,u,c,v,True)
    zebra(A,18,B,23.33,A+.12,B-.17)
    piece(B,18.17,C,23.33,True)
    zebra(C,18,D,23.33,C+.04,D-.31)
    piece(D,18.17,END,25.53,True)
    # The planks meet at a staggered edge on both sides of the stone strip.
    n = ceil((D-A)/.47)
    for i in range(n):
        l=A+(D-A)*i/n
        r=A+(D-A)*(i+1)/n
        lo=23.33+(0 if A+.53<l<B-.55 or C+.49<l<D-.68 else
                  (.24,.40,.08,.34,.08,.24,.5,.37)[i%8])
        hi=26.93-(0 if any(a<=l+.24<b for a,b in CROSS) else
                  (.4,.24,.09,.27,.47,.25,.15)[i%7])
        piece(l,23.33,r,lo,True)
        piece(l,lo,r,hi)
        piece(l,hi,r,26.93,True)
    piece(A,26.93,WELL,NOTCH,True)
    last=WELL
    for a,b in CROSS:
        piece(last,26.93,a,33.64,True)
        piece(a,26.93,b,33.64)
        last=b
    piece(last,26.93,D,33.64,True)
    piece(WELL,33.64,D,REAR)
    batch('floor.stone.street',124)
    for p in stone:
        surface(*p,0,'floor:514D49')
    batch('floor.veneer.court',128)
    for i,p in enumerate(ash):
        surface(*p,0,'floor:'+('E2CBB0','E6D0B3','DFC7A7','E4CBAA')[i%4])


def _wall(l,b,r,t,colour,top=HIGH,base=True):
    rect(l,b,r,t,0,top,colour,caps=(False,False))
    if base:
        # End the metal channel just inside the butt joints.
        if r-l>t-b:
            b,t=b-.013,t+.013
            rect(l+.014,b,r-.014,t,0,.108,BASE)
        else:
            l,r=l-.013,r+.013
            rect(l,b+.014,r,t-.014,0,.108,BASE)
    stop(l,b,r,t)


def _perimeter():
    batch('shell',128)
    # Dom's wall occupies y=18.00…18.16 and skirting through y=18.169.
    for l,r in DOORS:
        rect(l,17.895,r,18.17,LOWER,1.79,'wall:292622')
        for x,dx in ((l,-1),(r,1)):
            bar(x+dx*.046,17.9475,0,.092,.105,LOWER,INK,caps=(False,False))
            stop(x-.046+dx*.046,17.895,x+.046+dx*.046,18.)
            # Close the return between the domestic jamb and the inner
            # lining. The last reveal runs 8 mm deeper at the annex.
            end=18.178 if x==D else 18.17
            bar(x+dx*.024,(18.16+end)/2,0,.048,end-18.16,LOWER,INK,caps=(False,False))
    _wall(A-.14,18.17,A,NOTCH,PINK)
    _wall(A-.14,NOTCH,WELL,NOTCH+.14,PINK)
    _wall(WELL-.14,NOTCH+.14,WELL,REAR,POST)
    _wall(WELL-.14,REAR,D+.14,REAR+.14,POST)
    _wall(D,25.53,D+.14,REAR,PANEL)
    _wall(D,25.53-.14,END+.14,25.53,POST)
    _wall(END,18.17,END+.14,25.53-.14,INK)
    # The toilets/nursery return remains entirely landside. Doors do not
    # lead through the ANA counter or the luggage equipment behind it.
    for l,r in ((44.85,56.38),(60.34,C)):
        _wall(l,18.17,r,20.84,'wall:DFCBAC',base=False)
        for z,h,colour in ((0,.12,BASE),(.12,.604,'D7B88E'),(.724,.214,'BBAE8B'),
                           (.938,.041,EDGE),(.979,.009,BRONZE)):
            rect(l+.005,20.84,r-.005,20.877,z,h,colour)
        stop(l,20.84,r,20.877)
        n=max(1,round((r-l)/1.32))
        for i in range(1,n):
            bar(l+i*(r-l)/n,20.851,.988,.012,.022,LOWER-.988,'BB926D')
    _wall(56.38,18.173,60.34,18.314,INK,base=False)
    # Narrow walnut reveals, warm door leaves and back-lit blade at the turn.
    for x in (57.335,59.395):
        bar(x,18.333,0,1.82,.038,2.524,'3E3835')
        bar(x,18.379,0,1.733,.054,2.446,'wall:A4805F',caps=(False,False))
        bar(x,18.409,0,1.732,.008,.115,BASE)
        for s in (-1,1):
            bar(x+s*.017,18.41,.116,.016,.01,2.33,IRON)
    stop(56.38,18.31,60.34,18.417)
    for x in (56.409,60.311):
        bar(x,19.595,0,.058,2.49,LOWER,INK,caps=(False,False))
        stop(x-.03,18.34,x+.03,20.84)
    bar(58.36,20.76,2.446,3.846,.161,.564,INK)
    housing(58.36,20.874,2.712,1.75,.366,BACK,'way_facilities')
    # End wall lining at the return. The seated counter conceals its base.
    for x in (35.75,37.51,39.27,41.03,42.79,44.55,46.31):
        bar(x,29.673,1.055,.015,.014,2.49,'B49269')
    rect(A+.005,29.645,WELL-.01,29.68,.11,.93,MAPLE_COLOUR)
    stop(A,29.644,WELL,29.68)
    for y in (20.54,22.91,25.28,27.65):
        bar(A+.008,y,.108,.016,.012,3.41,'C7B494')
    stop(A,18.17,A+.018,NOTCH)
    # Recess border ending the aisle beside the southern pair of counters.
    rect(D,18.178,END,18.232,0,LOWER,'wall:4F4641',caps=(False,False))
    stop(D,18.178,END,18.232)


def _coffers():
    # Black backing to narrow shadow lines. A separate strip under each
    # door continues the original lowered ceiling flush with its jamb.
    batch('shell.ceiling',119)
    for l,r in DOORS:
        surface(l,18.17,r,20.84,LOWER,NIGHT,True)
    surface(B,18.17,44.85,20.84,LOWER,LIGHT,True)
    surface(56.38,18.17,60.34,20.84,LOWER,NIGHT,True)
    surface(B,20.84,C,23.35,LOWER,LIGHT,True)
    surface(A,20.84,B,23.35,LOWER,LIGHT,True)
    surface(C,20.84,D,23.35,LOWER,NIGHT,True)
    surface(D,18.17,END,25.53,LOWER,NIGHT,True)
    surface(A,23.35,D,27.35,LEVEL,'roof:5A4233',True)
    surface(A,27.35,WELL,NOTCH,LEVEL,TOP,True)
    surface(WELL,27.35,D,33.60,HIGH,NIGHT,True)
    surface(WELL,33.60,D,REAR,LEVEL,LIGHT,True)
    rect(A,23.272,D,23.35,LOWER,LEVEL-LOWER,'wall:B89064',caps=(False,False))
    rect(WELL,27.35,D,27.411,LEVEL,HIGH-LEVEL,NIGHT,caps=(False,False))
    rect(WELL,33.54,CORNER,33.6,LEVEL,HIGH-LEVEL,NIGHT,caps=(False,False))
    rect(WELL,27.411,WELL+.065,NOTCH,LEVEL,HIGH-LEVEL,NIGHT,caps=(False,False))
    rect(D,23.35,D+.09,25.39,LOWER,LEVEL-LOWER,POST,caps=(False,False))
    # Border through the sightline to the south dining pocket.
    for y in (18.55,23.436):
        bar(86.72,y,2.854,7.26,.605,.156,LIGHT,caps=(True,False))
    for x in (83.336,88.17):
        bar(x,20.994,2.854,.5,4.279,.156,LIGHT,caps=(True,False))

    batch('coffers',59)
    dx=(D-A)/42
    # One physical veneer panel, repeated at the 42x4 photographed-type grid.
    # Single downward quad, inset on four sides, with just a slim oak reed.
    for i in range(42):
        x=A+(i+.5)*dx
        for j in range(4):
            y=23.85+j
            surface(x-dx/2+.009,y-.484,x+dx/2-.009,y+.484,LEVEL-.021,
                    ('roof:C39D73','roof:C8A27A','roof:C8A075')[(i+j)%3],True)
        if i:
            bar(x-dx/2,25.35,LEVEL-.033,.018,4,.033,EDGE,caps=(True,False))
    for y in (24.35,25.35,26.35):
        bar((D+A)/2,y,LEVEL-.045,D-A,.019,.012,'91643F',caps=(True,False))
    vents=[]
    for i in range(3,42,6):
        vents.extend([(A+(i+.5)*dx,y) for y in (24.85,26.85)])
    def vent():
        bar(0,0,LEVEL-.042,.415,.409,.021,'503F32',caps=(True,False))
        bar(0,0,LEVEL-.054,.365,.359,.012,INK,caps=(True,False))
        for v in range(-3,4):
            bar(.048*v,0,LEVEL-.064,.014,.307,.01,'51473C',caps=(True,False))
    repeat('coffers.air',vents,vent,29)
    # The narrow light picks up the side wall and its slim continuous chair rail.
    batch('lights.street',78)
    for i in range(1,42,2):
        x=A+(i+.5)*dx
        dot(x,23.85,LEVEL-.021,.052)
        dot(x,25.85,LEVEL-.021,.052)
    for x in (34.55,36.93,38.89,77.77,80.01,82.18):
        for y in (19.33,22.32):
            dot(x,y,LOWER,.052)
    for x in (57.33,59.42):
        dot(x,19.51,LOWER,.052)
    for i in range(16):
        x=45.73+1.94*i
        if not 56.3<x<60.4:
            dot(x,21.51,LOWER,.052)
    for x in (35.01,37.51,40.01,42.51,45.01):
        dot(x,28.677,LEVEL,.059)
    for i in range(16):
        dot(47.87+i*2.208,33.92,LEVEL,.055,WHITE)
    for x in (83.37,85.01,86.73,88.12):
        for y in (18.585,23.505):
            dot(x,y,2.854,.056)

    # Thin, black suspended tracks over the shared seats. Only the down-facing
    # emitter is in the lights batch, avoiding duplicate light samples.
    batch('lights.track',65)
    for i in range(22):
        x=47.53+1.618*i
        bar(x,30.47,3.758,.033,6.052,.052,INK)
        for j in range(4):
            y=28.201+j*1.409+(i%2)*.32
            if 28.22<y<30.60 and (abs(x-51.98)<1.15 or abs(x-72.12)<1.15):
                continue
            post(x,y,3.715,.043,.018,INK)
            post(x,y,3.582,.133,.057,INK,8)
            if (i+j)%2:
                post(x,y,3.576,.006,.046,WHITE,8,caps=(True,False))
            else:
                post(x,y,3.576,.006,.037,WARM,8,caps=(True,False))
    for y in (19.51,21.06,22.6):
        bar(85.746,y,2.98,4.30,.022,.03,INK)
        for x in (84.18,85.74,87.3):
            post(x,y,2.835,.145,.055,INK)
            post(x,y,2.829,.006,.047,WARM,caps=(True,False))


def _lantern():
    # Square amber paper lantern in through-cut strips, not a point light.
    bar(0,0,2.35,.394,.394,.424,'light:FFCF7A')
    bar(0,0,2.774,.419,.419,.026,EDGE)
    for s in (-1,1):
        bar(s*.218,.015,3.281,.033,.643,.039,EDGE)
        for t in (-1,1):
            bar(s*.218,t*.218,2.258,.031,.031,1.023,EDGE)
        for z in (2.318,2.775):
            bar(0,s*.216,z,.565,.033,.038,'BA8750')
            bar(s*.219,0,z+.008,.034,.564,.023,'CC9B60')


def _frame():
    batch('ash.rack',68)
    # Lightweight ladder frames, the brand panels hang within their depths.
    l=39.56
    for y in (26.632,27.238):
        for z in (2.599,3.282,3.47):
            bar((l+D)/2,y,z,D-l,.037,.039,'B7834E')
    for i in range(31):
        x=l+(D-l)*i/30
        for y in (26.632,27.238):
            bar(x,y,2.527,.037,.035,1.023,'AA7647',caps=(True,False))
        for z in (2.598,3.286):
            bar(x,26.935,z,.043,.792,.043,'C7965D')
    repeat('ash.lantern',[(x,26.916) for x in (40.29,44.47,46.41,53.12,
                                                61.99,69.58,76.826,82.47)],
           _lantern,56)
    # The original hanging fixtures are thin two-faced blade signs. The
    # longitudinal arrows point in opposite directions at either end.
    batch('wayfinding',69)
    for x in (39.79,75.64):
        f,b='way_right','way_left'
        housing(x,25.06,2.837,1.793,.396,LEFT,f,b)
        for s in (-1,1):
            post(x,25.06+s*.622,3.035,.494,.015,IRON,caps=(True,False))
    for x in (51.98,72.12):
        housing(x,25.06,2.878,.362,.836,LEFT,'way_water_l','way_water_r')
        post(x,25.06,3.296,.234,.018,IRON)


def build():
    _deck()
    _perimeter()
    _coffers()
    _frame()
