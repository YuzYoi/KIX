"""KIX T1 domestic passenger circuit. +X south, +Y apron, feet in metres.

The operating layout is the one introduced on 26 October 2022. Sources:
https://www.kansai-airport.or.jp/flight/route/t1_dep
https://www.kansai-airport.or.jp/faq/766
https://assets.kansai-airports.co.jp/fc684fa7-newdomesticarea.pdf#page=5
https://kar.or.jp/review/seminar/関西国際空港t1-リノベーション完成報告/
https://kar.or.jp/review/wp-content/uploads/2026/11/スライド17-scaled.png
References/03_Renovation/02_T1_Phase1.pdf, figures 5 and 10.
References/04_Station/ANA_Domestic/01_ana_8.jpg and 04_ana_11.png.
https://www.ana.co.jp/ja/jp/guide/prepare/airport-guide/domestic/kix/
https://www.jal.co.jp/jp/ja/dom/airport/kix/

The diagram on slide 17 registers to the apron pivots at approximately
0.461 m/px in plan (2560 wide). It constrains the order of the turns,
the two flows, and the commercial island, not the precise wall lines.
Keep the occupied T1 international arcade at y>=54 and the international
pier at y>=80. The south neck, domestic deck and lift bank are fitted to
their remaining space, shifting the secondary circulation toward -Y.
The bus landing, doors, headroom, furnishings and finishes are estimated.
No survey or current flight assignment is implied by any idle screen.

The operator's 2025 tariff footnote supersedes the four swing positions
in the 2022 concept plan. Domestic and international faces share stands
24–27 and 38. The international side retains its original gate list,
including JX823 at 24 and GK55 at 25 in the saved 13 August 2026 board.
https://storage.googleapis.com/prd-kansai-airports-bucket/00b03048-j_251029_pressrelease_newpricingsystem.pdf#page=4
https://www.kansai-airport.or.jp/faq/656
"""
from math import sqrt
import kit
from kit import batch, block, box, quad, sign, spot, tube, walk
from terminal import F1, F2, escalators
from domestic_fit import (STREET_PORTALS, SILVER, TRIM, STEEL, FRAME, SEAL, WALL, OAK, GLASS,
                          COOL, WARM, ceiling, edge, floor, line_light, pin,
                          paving, plane, repeat, suspended, wall, window)

# F2 slab cuts, in ascending x/y. Kept independent of the 1F public hall.
ARRIVAL_WELL = (153.1,39.30,157.3,51.25)
BUS_TOP = 68.9  # the service road crosses below the top landing at y=69.3
BUS_FOOT = BUS_TOP - (F2-F1)*sqrt(3)
BUS_X = 280.8
BUS_WELL = (BUS_X-2.1,BUS_FOOT,BUS_X+2.1,BUS_TOP)

# Through the public frontage, mid bank of six, outbound pair, shop
# island and the 41–40 moving walkway. The final turn is on the window
# side of the toilet core. Control points lie on the finished floor.
# Compare the reported 545 m from screening to the farthest position:
# https://travel.watch.impress.co.jp/docs/news/1451530.html
DEPARTURE=(
    (30.,4.8),(128.4,4.8),(128.4,38.),(128.4,41.2),(133.9,46.2),
    (144.95,48.7),(149.9,56.4),(162.9,58.6),(170.3,66.1),(174.1,66.93),
    (178.2,66.93),(216.2,66.93),(221.4,66.93),(259.4,66.93),
    (262.3,66.93),(268.9,58.2),(270.8,51.4),(280.,50.),
    (316.8,50.),(326.8,50.),(333.9,53.1),(335.2,58.6),(342.,61.7),
    (350.6,63.3),(356.5,63.4),(367.,66.),(374.4,67.5),(390.,70.2),
    (406.1,73.57),(409.,73.57),(481.9,73.57),(484.8,73.57),
    (493.8,72.4),(500.5,63.6),(554.4,63.6),(558.9,67.4),(562.4,71.1),(577.,72.94),
    (599.,74.),(626.8,72.85),(630.5,65.4))


def _well(bounds,hole,colour):
    a,b,c,d = bounds
    l,v,r,t = hole
    assert a <= l < r <= c and b <= v < t <= d
    for x,y,u,w in ((a,b,l,d),(r,b,c,d),(l,b,r,v),(l,t,r,d)):
        if x < u and y < w:
            plane(x,y,u,w,F2,'floor:'+colour)
            plane(x,y,u,w,F2-.68,'roof:8E9497',True)
    # The thin rim at the low end and the space on the far side of the
    # flight are enclosed service chases. Only the upper landing is public.
    walk(a,b,l,d,F2)
    walk(l,t,r+.61,d,F2)
    # The inset upper fascia is behind the moving final tread.
    for i,j,k,m in ((l,v,r,v),(r,v,r,t),(r,t+.02,l,t+.02),(l,t,l,v)):
        edge(i,j,k,m)


def _turn_inlay():
    """Grey arrival turn and the two inlaid arrows in photos 18 and 56.

    https://saitoshika-west.com/blog-entry-8334.html
    Fitted fillet radii. The arrows share vertices with the grey floor
    rather than floating on top of a rectangular walking slab.
    """
    pale='floor:C8C5BF'
    dark='floor:85898A'
    ink='floor:E0DBD2'
    def row(a,b,c,u,v,w,mat):
        quad((a,b,F2),(c,b,F2),(w,v,F2),(u,v,F2),mat)
    def edge_x(y):
        return 152.32+4.15-sqrt(max(0.,4.15**2-max(0.,y-55.)**2))
    marks=((53.6,None),(54.52,(155.191,155.209)),(55.02,(154.07,156.33)),
           (55.52,(154.07,156.33)),(56.02,(154.07,156.33)),
           (56.33,None),(56.56,(156.227,156.246)),(56.84,(155.85,157.71)),
           (57.18,(155.42,157.44)),(57.44,(155.09,158.64)),
           (57.73,(155.49,158.33)),(58.03,(156.39,158.01)),
           (58.31,(156.61,157.72)),(58.48,(156.85,157.54)),
           (58.69,(157.16,157.316)),(58.87,None),(59.,None),
           (59.08,None),(59.13,None),(59.15,None),(60.,None))
    for (b,m),(t,n) in zip(marks,marks[1:]):
        if b>=59.15:
            plane(144.36,b,159.5,t,F2,pale)
            continue
        u=edge_x(b)
        v=edge_x(t)
        row(144.36,b,u,144.36,t,v,pale)
        if m and n:
            row(u,b,m[0],v,t,n[0],dark)
            row(m[0],b,m[1],n[0],t,n[1],ink)
            row(m[1],b,159.5,n[1],t,159.5,dark)
        else:
            row(u,b,159.5,v,t,159.5,dark)
    for a,b,c,d in ((144.36,53.6,159.5,60.),(159.5,54.4,162.,60.),
                    (162.,54.4,172.8,68.4)):
        walk(a,b,c,d,F2)
        plane(a,b,c,d,F2-.68,'roof:8E9497',True)
    plane(159.5,54.4,162.,59.15,F2,dark)
    plane(159.5,59.15,162.,60.,F2,pale)
    def edge_y(x):
        return 59.15+3.85*sqrt(max(0.,1.-((x-165.84)/3.84)**2))
    for i in range(16):
        a,b=162.+.24*i,162.+.24*(i+1)
        h,k=edge_y(a),edge_y(b)
        quad((a,54.4,F2),(b,54.4,F2),(b,k,F2),(a,h,F2),dark)
        quad((a,h,F2),(b,k,F2),(b,68.4,F2),(a,68.4,F2),pale)
    plane(165.84,54.4,172.8,63.,F2,dark)
    plane(165.84,63.,172.8,68.4,F2,pale)


def _main_deck():
    # Existing Canyon deck ends at y=4, the shared walk overlaps the join by 20 mm.
    batch('dom.floor.stone.lobby',202)
    # Two strips of staggered planks and charcoal stone are fitted by
    # domestic_checkin, with no coincident tiles beneath either strip.
    a=28.8
    for l,r in STREET_PORTALS:
        plane(a,4,l,18,F2,'floor:C7C3BD')
        plane(l,4,r,12.1,F2,'floor:C7C3BD')
        a=r
    plane(a,4,143.8,18,F2,'floor:C7C3BD')
    plane(28.8,4,143.8,18,F2-.68,'roof:8E9497',True)
    walk(28.8,4,143.8,18,F2)
    ceiling(28.8,4,143.8,18)
    # In the screening room the light bands alternate with dark wood-look
    # runners parallel to the six 15 m lanes visible on slide 17.
    batch('dom.floor.veneer.screen',116)
    l=115.2
    for i in range(6):
        x=120.4+4*i
        for r,col in ((x-.84,'BFB7AA'),(x+.84,'786D65')):
            floor(l,18,r,38,col)
            l=r
    floor(l,18,143.8,38,'BBB1A4')
    ceiling(115.2,18,143.8,38)
    batch('dom.floor.stone.neck',158)
    floor(115.2,38,143.8,53.6,'CCC9BF')
    ceiling(115.2,38,143.8,53.6)
    _well((143.8,39,159.5,53.6),ARRIVAL_WELL,'B8B4AE')
    ceiling(143.8,39,159.5,53.6)
    _turn_inlay()
    ceiling(144.36,53.6,159.5,60)
    ceiling(159.5,54.4,162,60)
    ceiling(162,54.4,172.8,68.4)
    for a,b,c,d in ((144.36,53.6,144.36,60),(144.36,60,162,60),
                    (162,60,162,68.4),(162,68.4,172.8,68.4),
                    (159.5,39,159.5,54.4),(159.5,54.4,172.8,54.4),
                    (172.8,54.4,172.8,57.6),(143.8,39,159.5,39)):
        edge(a,b,c,d)
    batch('dom.lobby.walls',180)
    # Recess the end panel behind the Canyon light strip at y=4.
    wall(28.72,18.,28.72,4,end_gap=.003)
    # Tasty Street has two entrances. The open bay between ANA and JAL
    # appears in the Aug 2026 photograph. food.py owns the reveals and
    # the dining area beyond y=18. Actual opening widths are fitted.
    # https://www.favy.jp/topics/34734
    # https://kaigai-note.com/kansai-airport-terminal1-map/
    a=28.64
    for l,r in STREET_PORTALS:
        wall(a,18.08,l,18.08)
        a=r
    wall(a,18.08,115.2,18.08)
    wall(115.12,18.16,115.12,53.6)
    wall(115.04,53.68,144.20,53.68)
    wall(143.88,4,143.88,39)
    wall(143.96,38.92,159.58,38.92)
    wall(159.58,39,159.58,54.24)
    wall(159.5,54.32,172.96,54.32)
    wall(172.88,54.4,172.88,57.69)
    wall(144.28,53.6,144.28,60.08)
    wall(144.36,60.08,162,60.08)
    wall(161.92,60.16,161.92,68.4)
    wall(161.84,68.48,172.8,68.48,mat=OAK)
    # Fill the remaining service chase beside the no-return portal.
    wall(158.10,54.24,159.5,54.24)
    block(158.10,39,159.50,54.16,F2)
    box((158.80,54.344,F2+1.127),(1.121,.048,2.254),FRAME,caps=(False,True))
    box((158.80,54.372,F2+1.102),(1.052,.021,2.204),'B8B7B1',caps=(False,True))
    box((158.43,54.415,F2+.951),(.157,.068,.027),SILVER)
    block(158.238,54.32,159.362,54.384,F2)
    block(158.35,54.383,158.51,54.45,F2)
    # The existing gallery has its own lighting and higher ceiling. Close
    # only the reveal above the opening. No opaque wall remains at eye level.
    kit.continuous_x((86.3,4.32,F2+4.519),(115.,.20,.562),'wall:BEBAB4')
    kit.continuous_x((86.3,4.448,F2+4.21),(115.,.068,.066),TRIM)
    for x in (28.83,57.63,86.43,115.23,143.76):
        box((x,4.477,F2+4.5),(.048,.105,.594),SILVER)
    for y in (11.2,25.6,40.0):
        top=min(y+14.4,53.6)
        for j in range(4):
            v=y+(top-y)*j/4
            if 19.<v<53.4:
                box((115.204,v,F2+2.45),(.008,.019,4.59),TRIM)
    # South lobby end has a warm timber-lined return visible from the banks.
    for i in range(33):
        box((143.77,4.42+i*.373,F2+2.45),(.072,.29,4.55),OAK)
    block(143.731,4.275,143.8,16.51,F2)


def _main_lights():
    # Keep the ceiling strips and the downlight rings separate so baking
    # recognises one source per actual fixture (all emitting faces down).
    def row(x,y,z):
        for u in (-5.4,-1.8,1.8,5.4):
            for v in (5.98,9.58):
                pin(x+u,v,4.8)
            box((x+u-1.8,11.239,F2+4.766),(.043,13.51,.068),FRAME,caps=(True,False))
        for v in (7.82,):
            box((x,v,F2+4.742),(14.391,.185,.116),'metal:AAAAA7',caps=(True,False))
            line_light(x,v,13.8,.085,4.684)
    repeat('lights.counters',[(36.+i*14.4,0,F2) for i in range(8)],row,112)
    def lane(x,y,z):
        box((x,y,z+4.745),(.217,19.91,.11),SEAL)
        for i in range(6):
            pin(x,y+(i-2.5)*3.25,4.69,z,.076)
        for j in (-1,1):
            box((x+j*1.31,y,z+4.784),(.022,19.91,.032),TRIM)
            box((x+j*.143,y,z+4.777),(.032,19.91,.046),STEEL)
    repeat('lights.screen',[(116.4+4*i,28,F2) for i in range(7)],lane,93)
    batch('dom.lights.turn',97)
    for x in (117.6,121.2,124.8,128.4,132.,135.6,139.2,142.8,146.4,150.,153.6,157.2):
        for y in (40.,43.6,47.2,50.8):
            if x<152.3 and not (x==150 and y==40):
                pin(x,y,4.8)
    for i in range(8):
        for y in (55.8,59.):
            pin(145.8+i*3.6,y,4.8)
    for x in (163.8,167.4,171.):
        for y in (62.6,66.2):
            pin(x,y,4.8)
    batch('dom.lobby.keys',107)
    suspended(63.4,5.77,(-1,0),'depart','rail',w=3.65,level=3.01)
    suspended(105.8,5.77,(-1,0),'depart','rail',w=3.65,level=3.01)
    suspended(128.4,41.2,(0,-1),'next',w=4.34,h=.58)
    suspended(144.95,48.7,(-1,0),'gates_left',w=3.1,h=.56)
    suspended(159.9,57.56,(1,0),'bags_left','gates_left',w=3.86,h=.568)
    spot('domArrival','2F · 国内线到达',157.36,58.72,F2,-154,3)


def _locker_skin(x,y,z):
    """The 2026 colour strip is cut at every operable leaf.

    Five columns to the right of the payment unit. Use opaque enamel
    tints at the overlaps instead of seven translucent, coincident films.
    Photos of the actual units, not a generic station locker rendering:
    https://multiecube.com/location/1295  (MH-5, image 4312)
    https://multiecube.com/location/1293  (MH-6, images 4287 and 4288)
    """
    hues=('D5B633','D78932','C74F25','AD344A','8E4086','5B66B3','7CB0D7')
    shades=('CE932A','D76D22','C44225','A0355A','6B458E','587CB0')
    pitch=.3885
    for u in range(5):
        c=y+pitch*(u+1)
        for b,t in ((.108,.952),(.965,1.452),(1.465,1.807)):
            # Keep the inset enamel, keypad and handle visible.
            left,right=c-.173,c+.145
            boxes=[]
            for i in range(7):
                a=y+.205+i*.226
                h=.119+i*.178
                edges=(max(left,a),min(right,a+.599),max(b,h),min(t,h+.595))
                if edges[0]<edges[1] and edges[2]<edges[3]:
                    boxes.append((*edges,i))
            horizontal=sorted({v for boxdata in boxes for v in boxdata[:2]})
            vertical=sorted({v for boxdata in boxes for v in boxdata[2:4]})
            for a,r in zip(horizontal,horizontal[1:]):
                for l,h in zip(vertical,vertical[1:]):
                    colours=[i for p,q,m,n,i in boxes if p<=a and r<=q and m<=l and h<=n]
                    if colours and min(r-a,h-l)>.0004:
                        tint=hues[colours[0]] if len(colours)==1 else shades[colours[0]]
                        quad((x+.016,a,z+l),(x+.016,r,z+l),
                             (x+.016,r,z+h),(x+.016,a,z+h),tint)
    # The notices sit on individual doors, clear of the lock mechanisms.
    for u,h,w in ((-1,1.637,.173),(5,1.203,.169),(5,.714,.184)):
        sign((x+.021,y+u*pitch-.044,z+h),w,w*80/54,(1,0),'dom_print_locker')
    # Small stacked-colour emblem above the first set of triples.
    for i,c in enumerate(('517CB3','AE4165','E1AB28')):
        v=y+pitch-.066+i*.022
        box((x+.019+i*.0031,v,z+1.665-.012*i),(.003,.126,.129),c)


def _locker_mark(x,y,z):
    for i in range(5):
        a=y-.119+i*.052
        quad((x,a,z+.003),(x+.216,a-.059,z+.003),
             (x+.216,a-.007,z+.003),(x,a+.052,z+.003),
             'floor:'+('F3D550' if i%2 else '252529'))


def _south_locker():
    """MH-6 between Jetstar and Priority Lane. The JR operator drawing
    gives its side of the hall, the photos supply the five double-height
    stacks, payment column, five triples and the end bench. Cabinet depth,
    alcove soffit and placement on the building grid are estimates.
    https://www.jre-sl.co.jp/news/20260304_ho01/
    https://www.kansai-airport.or.jp/spot/locker/13326
    https://multiecube.com/location/1293
    """
    x,y=115.479,15.034
    batch('dom.lobby.south.locker',68)
    # Solid side to the check-in bank. Its return supports the low beam.
    box((115.106,15.058,F2+1.611),(.62,5.784,3.222),'wall:A2A5A6',caps=(False,False))
    box((116.527,15.062,F2+4.01),(3.452,5.776,1.58),'wall:CDCECB',caps=(True,False))
    for v in (12.546,13.702,14.858,16.014,17.17):
        box((115.421,v,F2+2.549),(.012,.009,1.333),TRIM)
    box((x-.276,y,F2+.045),(.535,4.257,.09),SEAL,caps=(False,True))
    box((x-.288,y,F2+.962),(.596,4.289,1.745),'metal:ABAEAF')
    # Same exposed enamel and catches as MH-5 in the shop vestibule.
    for i in range(1,6):
        kit.duplicate('dom.checkin.street.locker',(x,y+i*.3885,0),39)
        for h in (.108,.965):
            v=y-i*.3885
            box((x,v,F2+h+.422),(.027,.346,.844),'D8DADA')
            box((x+.022,v+.175,F2+h+.457),(.017,.049,.181),TRIM)
            box((x+.043,v+.175,F2+h+.473),(.031,.052,.079),SEAL)
            box((x+.035,v+.175,F2+h+.543),(.017,.041,.023),'light:78ECC4')
    box((x+.007,y,F2+.953),(.049,.373,1.727),'E0DFD7')
    box((x+.044,y,F2+1.44),(.043,.282,.513),SEAL)
    box((x+.069,y,F2+1.44),(.009,.245,.478),'142128')
    box((x+.059,y,F2+1.12),(.063,.084,.047),FRAME)
    for h in (.767,1.041,1.733):
        box((x+.034,y,F2+h),(.014,.351,.014),TRIM)
    box((x+.072,y+.064,F2+.919),(.086,.083,.12),FRAME)
    box((x+.117,y+.064,F2+.919),(.01,.068,.095),'light:A0ECEE')
    box((x+.048,y,F2+.693),(.031,.245,.059),SEAL)
    box((x+.083,y,F2+.738),(.106,.247,.028),SILVER)
    box((x+.06,y+.122,F2+.48),(.044,.039,.148),SEAL)
    block(114.79,12.166,115.431,17.998,F2)
    block(x-.03,y-2.146,x+.139,y+2.146,F2)
    # Four-seat return at the end of the queue, just before the recess.
    kit.duplicate('dom.checkin.bench',(116.948,11.93,0),45)
    block(115.755,11.601,118.141,12.259,F2)
    repeat('lobby.lockers.film',[(34.596,15.1135,F2),(x,y,F2)],_locker_skin,37)
    repeat('lobby.lockers.toe',[(34.605,v,F2) for v in (12.776,17.096)]+
           [(x+.011,v,F2) for v in (13.067,17.015)],_locker_mark,31)
    batch('dom.lights.south.locker',57)
    for v in (13.646,16.36):
        pin(116.504,v,3.22)


def _retail_deck():
    # The outlet operator's scaled footprint is fitted to the available
    # southern bay. The mall itself, including the split around the oval
    # café and all store lighting, is built by domestic_retail.
    batch('dom.floor.stone.market',170)
    floor(316.8,45,374.4,73.8,'BEBAB1')
    ceiling(316.8,45,374.4,73.8)
    # The last 28.8 m change to the random-cut stone at the travelator
    # approach in https://tabicoffret.com/article/80853/ (photo 62).
    walk(374.4,61.2,403.2,78.6,F2)
    plane(374.4,61.2,403.2,78.6,F2-.68,'roof:8E9497',True)
    ceiling(374.4,61.2,403.2,78.6)
    for a,b,c,d in ((316.8,45,374.4,45),(374.4,45,374.4,61.2),
                    (374.4,61.2,403.2,61.2),(316.8,55,316.8,69.8)):
        edge(a,b,c,d)
    repeat('floor.stone.tile',[(374.4+i*7.2,61.2,F2) for i in range(4)],
           lambda x,y,z:paving(x,y,z,12,29),138)
    batch('dom.market.shell',127)
    wall(316.72,55.16,316.72,73.8)
    # The return of Lounge KANSAI covers 10 mm of the end at x=341.
    # Recess the market cladding so the two end faces have distinct depths.
    wall(316.8,44.92,341.,44.92,end_gap=.003)
    wall(352.2,44.92,374.56,44.92)
    wall(374.48,45,374.48,61.04)
    wall(374.4,61.12,403.2,61.12,mat=OAK)
    wall(316.8,73.88,333.2,73.88)
    wall(337.2,73.88,374.4,73.88)
    wall(374.32,73.96,374.32,78.6)
    wall(374.4,78.68,403.2,78.68)
    edge(374.4,78.6,403.2,78.6)
    # lounge.build() meets this slab at x=341…352.2, y=45.
    batch('dom.lights.market',104)
    for i in range(16):
        for j in range(8):
            x,y=318.6+3.6*i,46.8+3.6*j
            if 335<=x<=355 and 51.1<=y<=62.8:
                continue
            pin(x,y,4.80,r=.079,light=WARM)
    for i in range(8):
        for j in range(5):
            pin(376.2+3.6*i,62.6765+3.59*j,4.8,r=.079,light=WARM)
    batch('dom.market.slats',87)
    for j in range(48):
        y=61.42+j*.359
        box((388.8,y,F2+4.59),(28.791,.064,.42),OAK,caps=(True,False))
    suspended(378.2,69.57,(-1,0),'split','market',4.36,.696,3.01,4.38)
    suspended(393.8,70.77,(-1,0),'pier','market',3.54,.609,3.01,4.38)


def build():
    import domestic_checkin, domestic_claim, domestic_retail
    import domestic_belts, domestic_pier, domestic_bus, domestic_assist
    _main_deck()
    _main_lights()
    domestic_checkin.build()
    _south_locker()
    domestic_claim.build()
    domestic_assist.build()
    domestic_belts.build()
    _retail_deck()
    domestic_retail.build()
    domestic_bus.build()
    domestic_pier.build()
    kit.world['domesticGates'] = [
        dict(gate=n,center=[x,y,z])
        for n,x,y,z in (*domestic_pier.DESKS,*domestic_bus.GATES)
    ]
    kit.world['domesticRoute'] = [[x,y,F2] for x,y in DEPARTURE]
