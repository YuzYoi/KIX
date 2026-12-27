"""T1 domestic support spaces and corridor immediately after security.

Two public maps and a close interior view of the upholstered screens:
https://kansai-airports-jp.custhelp.com/app/answers/detail/a_id/1017/
https://kabin.life/column/10242/ (first and second T1 diagrams)
https://www.kansai-airport.or.jp/spot/calmdowncooldown/8201
The right turn, fire stand, blue panel, ash and grey walls, corner sign
and passenger chair are visible in the 22 May 2023 walk, 07:55:17 through
07:56:56, https://www.junchans123.com/entry/2023/06/10/080211 .
https://whill.inc/jp/news/121452 locates the two stations after security
and in the shops. https://www.kansai-airport.or.jp/service/bf/personal-mobility-services
lists the domestic equipment count. One vehicle parked at each is a
staging choice. There is no driver, movement or real-time service state.
Room dimensions, dolly details, precise positions and bay sizes are
estimated. The two room entrances face +Y and can be approached on foot.
"""
from math import cos, pi, sin
import kit
from kit import batch, beam, block, box, quad, sign, tube
from terminal import F2
from domestic_fit import SILVER, TRIM, STEEL, FRAME, SEAL, WALL, OAK, repeat, wall

INK='12161E'
CLOTH='1A2740'
SHELL='242833'
LEATHER='26282E'
RIM='metal:6C777F'


def _booth(x,y,z):
    # Three padded blue faces with a slot pattern. The side legs
    # are carried on aluminium angle profiles with adjustable feet.
    for s in (-1,1):
        a=x+s*.766
        box((a,y,z+1.023),(.058,1.924,1.932),CLOTH)
        for v in (-.96,.96):
            box((a,y+v,z+1.026),(.063,.026,1.955),SILVER)
            tube((a,y+v,z),(a,y+v,z+.048),.024,TRIM,8,caps=(False,True))
        for i in range(13):
            v=y+(i-6)*.142
            for h in (.433,1.051,1.655):
                for f in (-1,1):
                    box((a+f*.03,v,z+h),(.003,.044,.46),'152039')
    box((x,y-.986,z+1.023),(1.492,.053,1.932),CLOTH)
    for i in range(10):
        for h in (.433,1.051,1.655):
            box((x+(i-4.5)*.145,y-.959,z+h),(.043,.003,.457),'131E33')
    box((x-.081,y-1.025,z+1.827),(1.292,.023,.307),'4C3936')
    sign((x-.081,y-1.04,z+1.827),1.234,.29,(0,-1),'dom_panel_calm')
    # Folding notice stand and mat. A continuous clear strip leads
    # to the wood-sided bench, visible from the open side.
    u,v=x+.589,y-1.196
    tube((u,v,z),(u,v,z+.014),.171,TRIM,12,caps=(False,True))
    tube((u,v,z+.014),(u,v,z+1.042),.018,STEEL,8,caps=(False,False))
    box((u,v,z+1.107),(.226,.029,.321),FRAME)
    sign((u,v-.018,z+1.107),.204,.298,(0,-1),'dom_print_calm')
    box((x,y,z+.003),(1.462,1.918,.006),'floor:A29E92',caps=(False,True))
    u=x+.43
    for s in (-1,1):
        for t in (-1,1):
            tube((u+s*.214,y+t*.558,z+.006),(u+s*.214,y+t*.558,z+.145),
                 .016,INK,8,caps=(False,False))
        box((u,y+s*.641,z+.36),(.572,.034,.43),'94603C')
        box((u,y+s*.644,z+.583),(.577,.048,.028),INK)
    box((u,y,z+.238),(.561,1.249,.185),SHELL)
    box((u-.012,y,z+.389),(.535,1.246,.123),LEATHER)
    box((u+.246,y,z+.49),(.075,1.241,.29),INK)
    for a in (-.236,.211):
        tube((u+a,y-.62,z+.443),(u+a,y+.62,z+.443),.009,'43444C',6)


def _calm():
    # North inside corner after screening, and the second map pin on
    # the public side of the queue by the southern end of the Canyon.
    booths=((116.067,47.943,F2),(132.438,6.737,F2))
    repeat('assist.screen',booths,_booth,55)
    for x,y,z in booths:
        block(x-.798,y-1.041,x+.798,y-.958,z)
        block(x-.798,y-.958,x-.735,y+.975,z)
        block(x+.735,y-.958,x+.798,y+.975,z)
        block(x+.139,y-.668,x+.727,y+.668,z)
        block(x+.416,y-1.368,x+.761,y-1.013,z)
    batch('dom.assist.fire',46)
    x,y=115.438,43.71
    tube((x,y,F2),(x,y,F2+.069),.173,'AD312B',14,caps=(False,True))
    tube((x,y,F2+.069),(x,y,F2+.517),.095,'B72E29',14)
    tube((x,y,F2+.517),(x,y,F2+.576),.031,STEEL,8)
    box((x,y,F2+.591),(.042,.21,.03),SEAL)
    tube((x-.126,y,F2+.027),(x-.126,y,F2+.847),.013,SILVER,6)
    box((x-.12,y,F2+.877),(.024,.274,.354),RIM)
    sign((x-.104,y,F2+.877),.25,.342,(1,0),'dom_print_fire')
    block(x-.174,y-.174,x+.174,y+.174,F2)


def _soft(x,y,z,w,d,h,mat):
    # Rounded, rolled cushion. Separate upper face keeps the seam crisp.
    r=min(w,d)*.17
    rings=[]
    for dz,inset in ((0.,.014),(.019,0.),(h-.021,0.),(h,.014)):
        pts=[]
        for i in range(4):
            for j in range(4):
                t=i*pi/2+j*pi/6
                pts.append((x+(1 if i in (0,3) else -1)*(w*.5-r)+(r-inset)*cos(t),
                            y+(1 if i<2 else -1)*(d*.5-r)+(r-inset)*sin(t),z+dz))
        rings.extend(pts)
    sides=[(i+j,i+(j+1)%16,i+(j+1)%16+16,i+j+16)
           for i in (0,16,32) for j in range(16)]
    kit.cur.add(rings,sides+[tuple(range(15,-1,-1)),tuple(range(48,64))],mat,len(sides))


def _mobility(x,y,z,south):
    # The white arm mouldings, two front omni-wheels, black rear basket
    # and touch display follow the manufacturer image. Local +v is front.
    def p(u,v,h):
        return (x+v,y-u,z+h) if south else (x+u,y+v,z+h)
    def b(u,v,h,w,d,t,m):
        box(p(u,v,h),(d,w,t) if south else (w,d,t),m)
    def soft(u,v,h,w,d,t,m):
        _soft(*p(u,v,h),d if south else w,w if south else d,t,m)
    def axle(u,v,h,t,r,m,n=14):
        tube(p(u-t*.5,v,h),p(u+t*.5,v,h),r,m,n)
    soft(0,-.017,.117,.373,.488,.283,INK)
    soft(0,-.032,.393,.456,.43,.097,LEATHER)
    soft(0,-.232,.463,.451,.101,.356,SHELL)
    soft(0,-.309,.29,.428,.157,.251,INK)
    b(0,-.348,.532,.417,.204,.042,INK)
    b(0,-.432,.617,.401,.032,.166,SHELL)
    b(0,.324,.114,.42,.265,.039,SHELL)
    b(0,.338,.137,.40,.201,.009,'37383A')
    for s in (-1,1):
        for v in (-.182,.319):
            u=s*.253
            if v<0:
                axle(u,v,.14,.076,.14,INK,20)
                axle(u+s*.041,v,.14,.011,.109,FRAME,18)
                axle(u+s*.049,v,.14,.008,.095,'24272B',18)
                axle(u+s*.055,v,.14,.009,.021,SILVER,10)
            else:
                axle(u,v,.139,.086,.116,INK,16)
                axle(u+s*.046,v,.139,.014,.089,'24262B',16)
                # Small rollers sit tangential to the hub, as in photo 075656.
                for i in range(12):
                    t=i*pi/6
                    q=v+.113*cos(t)
                    h=.139+.113*sin(t)
                    tube(p(u,q+.027*sin(t),h-.027*cos(t)),
                         p(u,q-.027*sin(t),h+.027*cos(t)),.026,'393B3D',6)
            beam(p(s*.173,.018,.203),p(u,v,.14),.049,.059,INK)
        b(s*.241,.023,.46,.038,.326,.058,INK)
        b(s*.236,.192,.643,.093,.158,.062,SHELL)
        beam(p(s*.227,-.152,.639),p(s*.227,.162,.645),.049,.044,INK)
        beam(p(s*.226,-.22,.53),p(s*.226,-.145,.641),.037,.046,INK)
        beam(p(s*.242,-.084,.375),p(s*.242,.191,.607),.042,.103,'E0E2DF')
        for v,h in ((-.084,.375),(.191,.607)):
            axle(s*.242,v,h,.046,.0515,'E0E2DF',12)
        b(s*.236,.274,.649,.066,.009,.012,'light:B0D5DF')
        b(s*.198,-.335,.651,.046,.233,.251,INK)
        beam(p(s*.198,-.435,.742),p(s*.198,-.26,.824),.034,.039,INK)
        for i in range(6):
            b(s*.223,-.35,.627+i*.019,.005,.155,.006,FRAME)
        # Small rear anti-tip rollers on short trailing arms. Their
        # forks have clearance to the floor, unlike the drive tyres.
        beam(p(s*.157,-.178,.181),p(s*.189,-.425,.12),.037,.042,INK)
        beam(p(s*.189,-.425,.128),p(s*.189,-.462,.065),.024,.027,INK)
        axle(s*.189,-.462,.065,.032,.036,SEAL,10)
        b(s*.191,-.453,.565,.019,.013,.032,'B33B35')
    # Armrest tablet in standby. No working controls or invented trip.
    beam(p(.236,.183,.666),p(.154,.249,.683),.023,.029,SEAL)
    soft(.076,.249,.669,.202,.142,.047,INK)
    b(.076,.249,.718,.174,.12,.005,'122E43')
    b(.076,.249,.722,.074,.01,.003,'light:ADD4E4')


def _stations():
    batch('dom.assist.chair',43)
    _mobility(151.43,51.426,F2,False)
    block(151.114,50.921,151.746,51.887,F2)
    _mobility(385.25,62.04,F2,True)
    block(384.745,61.724,385.711,62.356,F2)
    # Light grey wall ahead of the second turn, large floor-level
    # directional and independent portrait screen (photograph 075621).
    batch('dom.assist.way',78)
    for i in range(8):
        y=43.157+1.39*i
        box((152.285,y,F2+2.394),(.032,.011,4.754),TRIM,caps=(False,False))
    box((152.272,48.681,F2+.669),(.057,10.984,.015),TRIM)
    box((152.235,47.42,F2+1.296),(.138,1.882,2.59),SEAL,caps=(False,True))
    sign((152.161,47.42,F2+1.286),1.842,2.461,(-1,0),'dom_way_after')
    box((152.109,45.336,F2+1.497),(.381,1.277,2.994),INK,caps=(False,True))
    sign((151.913,45.336,F2+1.665),1.085,1.924,(-1,0),'dom_lcd_welcome')
    box((151.914,45.336,F2+.512),(.018,.173,.018),'light:7FC0C8')
    sign((152.247,49.832,F2+1.426),.848,1.315,(-1,0),'dom_print_whill')
    sign((152.247,50.522,F2+1.795),.393,.555,(-1,0),'dom_print_push')
    block(151.9,44.697,152.30,45.975,F2)
    block(152.157,46.477,152.30,48.363,F2)
    block(152.242,43.09,152.30,54.28,F2)
    # The shop-side location is fitted to an open wall before the fork.
    # The destination text on the first station is specific to that leg.
    sign((384.771,61.208,F2+1.586),.393,.555,(0,1),'dom_print_push')


def _passage():
    # Left timber and right grey returns at the short cross-corridor.
    # Leave the full rear travel strip of all six screening lanes open.
    batch('dom.assist.return',92)
    for j in range(13):
        x=130.117+j*1.124
        box((x,53.571,F2+2.448),(1.119,.063,4.69),
            ('wall:C49C6F','wall:C79F71','wall:C49A6A')[j%3],caps=(True,False))
    box((136.866,53.533,F2+.099),(14.602,.055,.198),TRIM,caps=(False,True))
    block(129.55,53.505,144.20,53.601,F2)
    wall(134.22,43.156,147.60,43.156,mat='wall:ACAFB0')
    wall(143.88,39.,143.88,43.076)
    block(143.799,39.,147.6,43.085,F2)
    for i in range(10):
        box((134.47+1.405*i,43.239,F2+2.43),(.012,.009,4.63),TRIM)
    # A shallow door with a rebated finger catch at each side.
    for x,y,s,paint in ((133.057,53.54,-1,'wall:B49067'),(136.787,43.236,1,'wall:BFC1BF')):
        box((x,y+s*.018,F2+1.21),(1.072,.038,2.42),FRAME,caps=(False,True))
        box((x,y+s*.043,F2+1.19),(1.041,.018,2.38),paint,caps=(False,True))
        tube((x-.432,y+s*.054,F2+.99),(x-.432,y+s*.067,F2+.99),
             .022,TRIM,8,caps=(False,True))
        block(x-.538,min(y,y+s*.068),x+.538,max(y,y+s*.068),F2)
    for y,s in ((43.236,1),(53.535,-1)):
        v=y+s*.157
        tube((137.851,v,F2+.119),(143.962,v,F2+.119),.027,STEEL,8)
        for i in range(6):
            u=137.851+1.2222*i
            tube((u,v,F2),(u,v,F2+.117),.022,TRIM,8,caps=(False,False))
            box((u,v,F2+.009),(.084,.067,.018),STEEL,caps=(False,True))
        block(137.806,min(y,v)-.034,144.005,max(y,v)+.034,F2)
    # Ceiling expansion joints, service panels and the threshold plate.
    for u in (134.90,139.92):
        box((u,48.38,F2+4.768),(.172,10.19,.064),SILVER,caps=(True,False))
        for v in (43.304,53.46):
            box((u,v,F2+2.368),(.172,.158,4.736),STEEL,caps=(False,False))
            block(u-.086,v-.079,u+.086,v+.079,F2)
    box((139.92,48.395,F2+.004),(.19,9.901,.008),STEEL,caps=(False,True))
    for x in (121.63,129.07,133.1,137.54,141.76):
        for y in (44.377,48.337,52.05):
            for s in (-1,1):
                box((x+s*.385,y,F2+4.792),(.013,.641,.016),TRIM,caps=(True,False))
                box((x,y+s*.313,F2+4.792),(.756,.013,.016),TRIM,caps=(True,False))
    for x in (123.66,130.36):
        box((x,45.441,F2+4.781),(.124,10.467,.038),FRAME,caps=(True,False))


def build():
    _calm()
    _passage()
    _stations()
