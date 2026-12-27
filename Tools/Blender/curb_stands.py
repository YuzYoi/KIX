"""T1 coach heads, protective chains and taxi flags, in curb_paving metres.

https://www.kate.co.jp/kix_busstop/img/img_kix03.gif
https://www.kate.co.jp/kix_busstop/img/img_kix01.jpg
https://quinniesodyssey.com/kix-to-kyoto-limousine-bus/ (stand 8)
https://livejapan.com/ja/in-kansai/in-pref-osaka/in-kansai-airport/article-a2000336/
https://www.kansai-airport.or.jp/access/from-airport/taxi
https://www.uber.com/jp/ja/newsroom/kix-signage-2025/
https://taxiboard.jp/core/kanku.html
The later camera confirms the black blade, paired chains and the opening
next to 5. It does not establish the exact vehicles or sequence in August.
The station order follows the diagrams. Four exact door targets follow
roadstock.vehicles, others are estimates. Sign sizes, auxiliary bents and
chain pitch fit the kerb and the 14.4 m grid, not a measured inventory.
Airport taxis 3/4/6 have no current service designation on the public map.
"""
from kit import (batch, block, box, duplicate, lightbox, prototype, quad,
                 sign, tube)
from math import ceil
from terminal import solid_intervals
from curb_paving import BACK, FRONT, BUS, TAXI, CROSS, PAVING, warning

METAL='metal:A8B0B1'
INOX='metal:CBCECA'
DARK='metal:535D60'
NAVY='1D233A'
BOARD=(124.94,107.8,77.152,61.35,33.152,10.9,-10.78,-22.848,-76.848,-96.,-117.,-132.)
FLAGS=((7,-82.4),(5,-29.10),(2,37.91),(1,80.21))


def _bus():
    # Bent-ended tubular frames surrounding an illuminated route index.
    # Set back the lower post from the kerb, between adjacent boarding gaps.
    prototype('curb.coach.frame')
    for i in (-1,1):
        y=.47*i
        tube((0,y,0),(0,y,.041),.094,METAL,10,caps=(False,True))
        tube((0,y,.041),(0,y,1.947),.047,'metal:838784',10,caps=(False,False))
        tube((0,y,1.925),(0,y*.532,2.355),.046,'metal:838784',10,caps=(True,False))
        for z in (.444,1.775):
            box((0,y,z),(.107,.096,.028),INOX)
    box((0,0,1.121),(.121,.866,1.378),DARK)
    for i in (-1,1):box((0,i*.418,1.127),(.136,.033,1.369),INOX)
    box((0,0,2.232),(.216,.659,.224),METAL,caps=(True,False))
    tube((0,0,2.36),(0,0,2.858),.053,DARK,10,caps=(False,True))
    box((0,1.198,2.329),(.178,2.171,.041),METAL)
    for y in (.293,2.102):box((0,y,2.317),(.183,.035,.047),INOX)
    for i in (-1,1):
        x=i*.069
        for y in (-.368,.368):
            for z in (.457,1.793):
                tube((x*.84,y,z),(x,y,z),.012,INOX,6,caps=(False,True))
    # Compact companion frame for the operator's paper notices.
    box((0,-.685,1.188),(.083,.329,1.205),METAL)
    for y in (-.825,-.543):
        tube((0,y,0),(0,y,.588),.022,DARK,7,caps=(False,False))
        tube((0,y,0),(0,y,.02),.049,METAL,7,caps=(False,True))
    for s in (-1,1):
        box((.042*s,-.685,1.647),(.007,.293,.215),NAVY)
        for j in range(2):
            z=.819+.451*j
            box((.042*s,-.685,z),(.005,.291,.398),'E4E3D9')
            for k in range(8):
                box((.046*s,-.684,z+.159-.043*k),(.003,.196+.019*(k%3),.013),
                    '6F8386' if k else 'A05F57')
    for n,door in enumerate(BOARD,1):
        x=door+1.2
        y=-42.535
        duplicate('curb.coach.frame',(x,y,BUS),108)
        block(x-.112,y-.885,x+.112,y+.571,BUS)
        batch('curb.coach.stop%d'%n,119)
        key='curb_way_bus%d'%n
        lightbox((x,y+1.194,BUS+2.623),2.162,.558,(1,0),key,key,.175,.023)
        key='curb_lcd_bus%d'%n
        lightbox((x,y+.989,BUS+2.172),1.319,.269,(1,0),key,key,.151,.014)
        for side in (-1,1):
            sign((x+.066*side,y,BUS+1.124),.801,1.275,(side,0),'curb_lit_routes%d'%((n-1)//3))
        # Raised boarding channel to the left of each frame. No simulated
        # boarding of the parked coaches, whose doors are closed.
        if n in (3,5,8,9):
            # A tactile boarding marker can be seen ahead of the ITM
            # queue. Position markers at the four modelled coach doors.
            for y0 in (-43.02,-42.72):
                for j in (-1,0,1):warning(door+.30*j,y0,BUS)
            for i in (-1,1):
                u=door+i*.579
                quad((u-.017,-43.31,BUS+.005),(u+.017,-43.31,BUS+.005),
                     (u+.017,-41.784,BUS+.005),(u-.017,-41.784,BUS+.005),'E8E7D6')


def _queue():
    # Stop 6 and the small removable line markers:
    # https://livejapan.com/ja/in-kansai/in-pref-osaka/in-kansai-airport/article-a2000336/
    # The yellow headers are approximated; their daily placement varies.
    # Do not leave extra barriers along a crossing or behind the post.
    for i,label in enumerate(('A','B','AB')):
        key='curb.coach.queue'+label
        prototype(key)
        box((0,0,.027),(.228,.367,.054),METAL,caps=(False,True))
        box((0,0,.137),(.027,.32,.158),'EEEEE5')
        for s in (-1,1):
            y=s*.17
            tube((0,y,.053),(0,y,1.061),.0115,INOX,7,caps=(False,True))
            tube((0,y,.058),(0,y,.108),.018,DARK,7,caps=(False,True))
        tube((0,-.17,1.053),(0,.17,1.053),.013,METAL,7,caps=(False,False))
        box((0,0,.963),(.021,.326,.165),'E7E3DE')
        for s in (-1,1):
            sign((.012*s,0,.963),.312,.156,(s,0),'curb_film_queue'+label)
    for x,y,label in ((9.54,-41.66,'A'),(10.12,-38.29,'B'),(11.69,-40.97,'AB')):
        duplicate('curb.coach.queue'+label,(x,y,BUS),69)
        block(x-.117,y-.186,x+.117,y+.186,BUS)


def _taxi():
    # Taxi flags are set parallel to the view along the line. Both sides
    # use the number and direction of the same stand.
    for n,x in FLAGS:
        y=FRONT+.472
        batch('curb.taxi.flag%d'%n,108)
        tube((x,y,TAXI),(x,y,TAXI+.076),.107,METAL,10,caps=(False,True))
        tube((x,y,TAXI+.076),(x,y,TAXI+2.691),.047,METAL,10,caps=(False,True))
        for h in (.618,.711,1.436,2.295):
            tube((x,y,TAXI+h),(x,y,TAXI+h+.041),.051,DARK,8,caps=(False,False))
        if n==5:
            # Control sleeve and square handset mount above the curb.
            box((x,y,TAXI+1.501),(.139,.127,.471),NAVY)
            for s in (-1,1):
                box((x+s*.073,y,TAXI+1.592),(.011,.099,.141),DARK)
                box((x+s*.081,y,TAXI+1.643),(.008,.034,.009),'90B4AF')
        key='curb_way_taxi%d'%n
        lightbox((x,y+1.026,TAXI+2.47),1.941,.465,(1,0),key,key,.127,.019)
        if n==2:
            box((x,y,TAXI+1.312),(.156,.536,.656),NAVY)
            for s in (-1,1):
                sign((x+s*.083,y,TAXI+1.312),.531,.649,(s,0),'curb_film_ride')
        d=.27 if n==2 else .111
        block(x-.113,y-d,x+.113,y+d,TAXI)
    # The cars sign faces the stairs. It is not a bus or shuttle stop.
    batch('curb.pickup.flags',115)
    for s in (-1,1):
        x=s*29.92
        y=-69.96
        tube((x,y,PAVING),(x,y,PAVING+2.624),.052,METAL,9,caps=(False,True))
        tube((x,y,PAVING),(x,y,PAVING+.14),.102,DARK,10,caps=(False,True))
        lightbox((x,y+.994,PAVING+2.39),1.89,.449,(1,0),'curb_way_taxi0','curb_way_taxi0',.146,.017)
        block(x-.108,y-.108,x+.108,y+.108,PAVING)


def _chains():
    # Two low catenaries and slim stainless bollards. The operator view
    # of stop 6 shows these along the taxi island behind the live bus lane.
    y=BACK-.085
    stride=1.91
    prototype('curb.taxi.post')
    tube((0,0,0),(0,0,.057),.067,METAL,8,caps=(False,True))
    tube((0,0,.057),(0,0,.813),.039,'E1DFD9',8,caps=(False,True))
    for z in (.498,.761):
        tube((0,0,z-.026),(0,0,z+.026),.047,DARK,8,caps=(False,True))
    prototype('curb.taxi.chain')
    for h in (.498,.761):
        for i in range(5):
            def point(j):
                t=j/5
                return .034+t*(stride-.068),0,h-.172*4*t*(1-t)
            tube(point(i),point(i+1),.009,'metal:737877',4,caps=(False,False))
    for a,b in solid_intervals(-134.,134.,((x-1.89,x+1.89) for x in CROSS)):
        count=int((b-a)/stride)
        start=(a+b-count*stride)*.5
        for j in range(count+1):
            x=start+j*stride
            duplicate('curb.taxi.post',(x,y,TAXI),69)
            if j<count:duplicate('curb.taxi.chain',(x,y,TAXI),54)
        block(start-.068,y-.068,start+count*stride+.068,y+.068,TAXI)


def _piers():
    # Ring footing, satin column, square bearing and exposed cross girder
    # beneath the 4F steel deck. The end pier row follows the existing
    # forecourt.curb axes. Set the columns on the outside of the taxi strip.
    prototype('curb.taxi.pylon')
    z=-2.6065-TAXI
    tube((0,0,0),(0,0,.191),.791,'999B94',18,caps=(False,True))
    tube((0,0,.191),(0,0,.232),.756,'C3C4BC',18,caps=(False,True))
    tube((0,0,.232),(0,0,z-.3),.677,'wall:C1C6C6',18,caps=(False,False))
    tube((0,0,.239),(0,0,.271),.68,SATIN,18,caps=(False,False))
    box((0,0,z-.15),(1.568,1.68,.30),DARK,caps=(True,False))
    box((0,3.866,z+.565),(1.934,8.87,1.13),METAL)
    for i in (-9,-7,-5,-3,3,5,7,9):
        u=i*14.4
        v=FRONT+.896
        duplicate('curb.taxi.pylon',(u,v,TAXI),245)
        block(u-.795,v-.795,u+.795,v+.795,TAXI)


SATIN='metal:838885'


def build():
    _bus()
    _queue()
    _taxi()
    _chains()
    _piers()
