"""T1 KIX arrivals. Two wells to reclaim and a transit descent to retail.

The north photograph shows a stair between two down escalators. The high
timber slats, flush ceiling, two anti-cart posts, stainless handrails, green
round arrows and tactile warnings follow the operator's south view.
https://pattayalife.net/archives/73027
https://en.newsroom.vinci-concessions.com/news/vinci-airports-inaugurates-major-modernization-and-extension-works-at-kansai-international-airport-ahead-of-the-osaka-2025-expo-opening-eaba5-55ff8.html
https://voyage.pen-and.co.jp/br132-report/ shows the lower return and the
stone steps with black strips. References/02_Engineering/07_Fujitec_T1.pdf
p.3 gives the original 30 degree angle and 1.20 m tread specification.
Those parameters, rise, step counts, pier spacing, turns and launch heights
are a fit to this building's floors. They are not post-renovation measurements.
The fitted south shaft is farther inboard to keep the 8th carousel, domestic
passage and the departure well separate. See Osaka Customs, pp. 5 and 6.
https://www.customs.go.jp/osaka/kanku_t1_tetsuzuki.pdf

JAL's arrival plan explicitly lists lifts from 3F to 1F after inspection.
https://www.jal.co.jp/jp/en/inter/airport/kix/info/ (Arrival, Layout)
One closed landing per well and the positions, trim and small headers
are inferred from that plan and the wheelchair/pushchair floor marker
in the arrival photos. The two-stop links use the public lobby faces only.
No machinery, cabin interior, 2F opening or surveyed shaft is implied.
"""
from math import cos, sin, pi, sqrt
import kit
from kit import batch, prototype, duplicate, block, ramp, beam, box, tube, quad, tri, sign
from terminal import _balustrade
from ingress_fit import (F1, F2, F3, SIDES, OAK, ASH, SILVER, METAL, TRIM,
                         PLASTER, PEARL, CLOUD, board, dots, deck, fins, panel,
                         patch, oak, segment, ceiling, decal, bollard)

NORTH, SOUTH = -79.2, 43.2
TOP = 53.8
BOTTOM = TOP-(F3-F1)*sqrt(3)
TRANSFER = -72.9
T_TOP = 53.1
T_BOTTOM = T_TOP-(F3-F2)*sqrt(3)
SHOP_Y = 59.8
LIFT_Y = 58.50
HIGH = F3+3.58
SKIRT = 'metal:91989B'
BELT = '222931'


def _machine(name,y0,z0,y1,count):
    """One 30° down flight. The step shader requires local axle coordinates."""
    prototype(name)
    dy,dz=(y1-y0)/count,(F3-z0)/count
    assert .37<dy<.41 and abs(dy-sqrt(3)*dz)<.00001
    kit.world.setdefault('steps',{})[name]=[0,y0,dy]
    # One continuous profile per step. The raised yellow fold returns over
    # the downhill edge, the recessed lower part disappears below the next.
    profile = ((dy,0,'69747A'),(.034,0,'F9C535'),(.034,.003,'F9C535'),
               (-.004,.003,'E9B33A'),(-.009,-.003,'5B656D'),(-.009,-dz-.009,None))
    for i in range(count):
        y=y0+i*dy
        z=z0+(i+.5)*dz+.004
        for (a,b,c),(u,v,_) in zip(profile,profile[1:]):
            quad((.60,y+a,z+b),(-.60,y+a,z+b),(-.60,y+u,z+v),(.60,y+u,z+v),'down:'+c)
    beam((0,y0,z0-.612),(0,y1,F3-.612),1.718,.81,'wall:939DA1')
    # Extruded side skirts, with a thinner recessed waist immediately above
    # the nosing. The steel return is hidden under the black rubber belt.
    for s in SIDES:
        x=s*.702
        beam((x,y0,z0),(x,y1,F3),.201,.38,SILVER)
        # A wider return folds over the inclined skirt at each end.
        for a,b in [((x,y0-1.10,z0),(x,y0+.022,z0)),((x,y1-.022,F3),(x,y1+1.1,F3))]:
            beam(a,b,.207,.38,SILVER)
        beam((x,y0,z0+.20),(x,y1,F3+.20),.197,.023,TRIM)
        _balustrade(x,y0,z0,y1,F3,BELT)
        for y,z,d in ((y0,z0,-1),(y1,F3,1)):
            v=y+d*1.10
            box((x,v,z+.245),(.206,.21,.669),TRIM)
            box((x,y+d*.59,z+.281),(.196,1.01,.194),SKIRT)
            mat='light:43EA8C' if d>0 else 'light:E84643'
            tube((x,v+d*.105,z+.46),(x,v+d*.116,z+.46),.04,mat,10)
            # A small, flush opt-out button on top of the terminal block.
            tube((x,v,z+.58),(x,v,z+.59),.045,'D8AF30',10)
            tube((x,v,z+.59),(x,v,z+.612),.032,'A83F36',10)
    for y,z,d in ((y0,z0,-1),(y1,F3,1)):
        box((0,y+d*.66,z+.007),(1.512,1.336,.014),SKIRT,caps=(False,True))
        # Stationary combs mask the half-pitch travel at the apron edges.
        hi=d==1
        a,b=(.008,.52*dy) if hi else (.006,.5*dy+.001)
        box((0,y-d*(a+b)*.5,z-(.008 if hi else .01625)),
            (1.21,b-a,.035),SKIRT if hi else '69747A')
        box((0,y+d*(-dy*.47 if hi else .026),z+.016),(1.226,.053,.013),'E5B739')
        if hi:
            box((0,y-dy*.494,z-.121),(1.20,.026,.244),'46525C')
        for k in range(1,5):
            v=y+d*k*.265
            patch(-.596,v-.006,.596,v+.006,z+.016,'6C7578')


def _machine_at(name,x,y0,z0,y1):
    duplicate(name,(x,0,0),151)
    ramp(x,y0,z0,x,y1,F3,1.18,-.49)
    for y,z,d in ((y0,z0,-1),(y1,F3,1)):
        a,b=sorted((y,y+d*1.452))
        for s in SIDES:
            u=x+s*.702
            block(u-.106,a,u+.106,b,z)
    # Low approach shoulders are solid beside, never across, the first tread.
    for s in SIDES:
        u=x+s*.702
        block(u-.106,y0,u+.106,y0+.76,z0)


def _pedestrian():
    """Static grey-granite steps between the moving flights, with two rails."""
    prototype('ingress.well.stair')
    dy,dz=(TOP-BOTTOM)/80,(F3-F1)/80
    h=1.211
    half_width,rail=1.178,1.253
    for i in range(80):
        y,z=BOTTOM+dy*i,F1+dz*i
        segment(-h,y,h,y,z,z+dz,'C4C1BE')
        patch(-h,y,h,y+.025,z+dz,'D4D3CE')
        patch(-h,y+.025,h,y+.062,z+dz,'2D2C30')
        patch(-h,y+.062,h,y+dy,z+dz,'CBCAC6')
    beam((0,BOTTOM,F1-.252),(0,TOP,F3-.252),2*h,.396,'wall:A4A6A5')
    for s in SIDES:
        x=s*rail
        beam((x,BOTTOM,F1),(x,TOP,F3),.105,.436,CLOUD)
        beam((x,BOTTOM,F1+.266),(x,TOP,F3+.266),.112,.054,SILVER)
        for i in range(17):
            y,z=BOTTOM+i*dy*5,F1+i*dz*5
            box((x,y,z+.593),(.055,.057,.883),SILVER)
        # Continuous twin handrails with hooked returns over both landings.
        for h1 in (.78,1.044):
            tube((x,BOTTOM,F1+h1),(x,TOP,F3+h1),.034,SILVER,9,caps=(False,False))
            for y,z,d in ((BOTTOM,F1,-1),(TOP,F3,1)):
                tube((x,y,z+h1),(x,y+d*.64,z+h1),.035,SILVER,9,caps=(False,True))
                tube((x,y-.027,z+h1),(x,y+.027,z+h1),.042,SKIRT,9)
        for y,z,d in ((BOTTOM,F1,-1),(TOP,F3,1)):
            u=y+d*.64
            # The foot sleeve stops 1 mm outside the walking envelope.
            width=2*(rail-half_width-.001)
            box((x,y+.337*d,z+.085),(width,.828,.17),CLOUD,caps=(False,True))
            box((x,u,z+.557),(.061,.064,.97),SILVER,caps=(False,False))
            tube((x,u,z+.797),(x,u,z+1.04),.036,SILVER,9)
    for x in (NORTH,SOUTH):
        duplicate('ingress.well.stair',(x,0,0),144)
        ramp(x,BOTTOM,F1,x,TOP,F3,2*half_width)
        for s in SIDES:
            lo,hi=sorted((x+s*half_width,x+s*(2*rail-half_width)))
            for y,z,d in ((BOTTOM,F1,-1),(TOP,F3,1)):
                a,b=sorted((y,y+d*.752))
                block(lo,a,hi,b,z)


def _circle(x,y):
    """Green enamel floor disk, oriented towards descending passengers."""
    z=F3+.005
    for i in range(24):
        a,b=i*pi/12,(i+1)*pi/12
        def p(r,t):return (x+cos(t)*r,y+sin(t)*r,z)
        tri((x,y,z),p(.401,a),p(.401,b),'167859')
        quad(p(.401,a),p(.439,a),p(.439,b),p(.401,b),'F2F3EF')
    # Cut the stem to the inner slope of the two chevrons.
    h=z+.002
    neck=y-.207+.04*.234/.21
    patch(x-.04,neck,x+.04,y+.314,h,'F3F3ED')
    tri((x-.04,neck,h),(x,y-.207,h),(x+.04,neck,h),'F3F3ED')
    for d in SIDES:
        p=((x,y-.321,h),(x+.27*d,y-.025,h),(x+.21*d,y+.027,h),(x,y-.207,h))
        quad(*p[::d],'F3F3ED')


def _forecourt(x):
    # Brushed plates, two rows of yellow warning studs and a second green
    # cue before the pair of anti-cart posts, as visible in the VINCI view.
    for s in SIDES:
        u=x+s*2.25
        patch(u-.783,TOP+1.331,u+.783,TOP+3.18,F3+.002,'605B54')
        for d in SIDES:
            bollard(u+d*.47,TOP+2.228)
        for y in (TOP+1.571,TOP+2.775):
            decal(u,y,F3+.006,1.276,.276,(0,-1),'film_tactile')
        _circle(u,TOP+3.799)
    decal(x,TOP+.826,F3+.006,2.04,.34,(0,-1),'film_tactile')
    board(x,TOP+2.975,HIGH-.412,5.916,.687,(0,1),'way_claim',HIGH)
    # The ceiling stops well ahead of the face, rather than cutting through
    # either the downlight trim or the unlit rear casing.
    for s in SIDES:
        u=x+s*3.338
        panel(u-.229,TOP-.20,u+.229,TOP+.005,F3,F3+1.133,ASH,(False,True))
        block(u-.229,TOP-.20,u+.229,TOP+.005,F3)
        for d in SIDES:
            a=x+s*2.25+d*.46
            sign((a,TOP+2.304,F3+.66),.108,.18,(0,1),'ingress_panel_cart')


def _underbody(x,half,y0,z0,y1):
    """Enclose the otherwise reachable triangle under the rising belt."""
    # The service return starts beyond the visible nose. For the first
    # 0.74 m the guard rails enforce the shoulder cutout in _machine_at.
    a=y0+.74
    block(x-half-.004,a,x+half+.004,y1,z0)
    for s in SIDES:
        u=x+s*half
        tri((u,y0,z0),(u,y1,z0),(u,y1,F3),SKIRT)
        for k in range(1, int((y1-y0)/2.1)):
            y=y0+2.1*k
            segment(u+s*.003,y-.006,u+s*.003,y+.006,z0,
                    z0+(y-y0)/sqrt(3)-.083,'656B6B')
    # The folded edge of the upper slab provides the final 478 mm.
    if half<3:
        segment(x+half,y1,x-half,y1,z0,F3-.478,'wall:AAADA8')
        return
    segment(x+half,y1,x-half,y1,z0,F1+4.8,'wall:AAADA8')
    segment(x+3.472,y1,x-3.472,y1,F1+4.8,F3-.478,'wall:AAADA8')
    for lo,hi in ((x-half,x-3.08),(x+3.08,x+half)):
        quad((lo,y0,z0),(hi,y0,z0),(hi,y1,F3),(lo,y1,F3),SILVER)


def _shaft(x,side):
    key='north' if side<0 else 'south'
    batch('ingress.well.'+key,138)
    _underbody(x,3.59,BOTTOM,F1,TOP)
    for s in SIDES:
        u=x+s*2.25
        _machine_at('ingress.well.car',u,BOTTOM,F1,TOP)
        lo,hi=sorted((x+s*1.180,x+s*1.648))
        block(lo,BOTTOM,hi,BOTTOM+.751,F1)
        lo,hi=sorted((x+s*2.852,x+s*3.59))
        block(lo,BOTTOM-.14,hi,BOTTOM+.75,F1)
        # Bridge the two slim gaps between apron pans and stair stringers.
        lo,hi=sorted((x+s*1.30,x+s*1.434))
        quad((lo,BOTTOM,F1),(hi,BOTTOM,F1),(hi,TOP,F3),(lo,TOP,F3),SILVER)
    _forecourt(x)
    # The 1F owner trims the ceiling exactly around the 7.2 m opening.
    # Leave the lower 4.8 m open beside the descent over the reclaim hall.
    z=F1+4.8
    # The 3F departure hall reaches y=34.60 above the south end.
    # Return the lower soffit 94 mm BELOW its -.886 m structural edge.
    # This cut is in the lining only. The landing and slope stay aligned
    # with the openings over reclaim, below the existing departure deck.
    inset=34.80 if side>0 else BOTTOM+.092
    end=F3-.98 if side>0 else HIGH
    panel(x-3.6,BOTTOM,x+3.6,BOTTOM+.092,z,end,PLASTER)
    mid=z+(4.44 if side>0 else 8.52)
    for d in SIDES:
        box((x,BOTTOM+.096,mid+d*2.301),(5.97,.03,.065),TRIM)
    board(x,BOTTOM+.167,mid,6.25,5.848,(0,1),'lit_bank')
    if side>0:
        ceiling(x-3.6,BOTTOM,x+3.6,inset,end)
        panel(x-3.6,inset-.092,x+3.6,inset,end,HIGH,PLASTER)
        oak(x+3.469,inset+.004,x-3.469,inset+.004,end,HIGH,pitch=2.315,wide=True)
    for s in SIDES:
        a=x+s*3.536
        if side>0:
            panel(a-.064,BOTTOM+.092,a+.064,inset,z,end,'wall:E6E3DC')
        panel(a-.064,inset,a+.064,TOP,z,HIGH,'wall:E6E3DC')
        # Real timber lining continues into the light ceiling at the head.
        u=x+s*3.469
        oak(u,inset if s<0 else TOP,u,TOP if s<0 else inset,F3,HIGH,
            pitch=4.1,wide=(side!=s))
        if side==s:
            fins(x+s*3.395,inset+.159,x+s*3.395,TOP,F3+.03,HIGH,.235,.081,.053)
        strip=x+s*3.446
        segment(strip,inset+.001,strip,TOP,F3-.066,F3,'metal:B39D80')
        for i in range(1,6):
            yy=BOTTOM+.092+(TOP-BOTTOM-.092)*i/6
            segment(u,yy-.009,u,yy+.009,z,end if yy<inset else F3-.07,'B3B0AB')
        box((x+s*3.224,BOTTOM+.145,(end+z)/2),(.134,.105,end-z),OAK,
            caps=(True,False))
    ceiling(x-3.6,inset if side>0 else BOTTOM,x+3.6,TOP,HIGH)
    # The sign hangs from the opening's leading edge. Keep head room above
    # the first steps and stay wholly on the well side of the interface.
    board(x,BOTTOM+.046,z-.523,3.964,.878,(0,1),'way_baggage',z,depth=.092)
    # F3 shop: the shop module lays its own cut floor in this 46 mm pocket.
    a,b=sorted((x+3.6*side,x+15.6*side))
    deck(a,TOP,b,65.8,recess=True)
    deck(x-3.6,TOP,x+3.6,65.8)
    ceiling(x-3.6,TOP,x+3.6,65.8,HIGH)
    ceiling(a,TOP,b,65.8,HIGH)
    # The public face stays closed. The matching lobby behind baggage
    # reclaim on 1F is furnished by reclaim, with no stops on 2F.
    w=x-side*3.548
    panel(w-.052,TOP,w+.052,65.8,F3,HIGH,PLASTER)
    block(w-.052,TOP,w+.052,65.8,F3)
    _lift(x,side)
    # Both arrivals face -Y. Mirror the pictogram-only strip across the
    # aisle to point at the opposite lift without inverting the figures.
    decal(x,LIFT_Y,F3+.004,2.873,.662,(0,-1),'film_lift',mirror=side<0)


def _lift(x,s):
    y=LIFT_Y
    u=x-s*3.486
    def part(offset,dy,z,w,d,h,mat):
        box((u+s*offset,y+dy,F3+z),(w,d,h),mat,caps=(z>h*.5+.001,True))
    part(.019,0,1.239,.052,2.018,2.478,TRIM)
    for t in SIDES:
        part(.059,t*.447,1.12,.028,.887,2.22,'metal:A0A7AA')
        part(.087,t*.955,1.165,.112,.105,2.33,SILVER)
        part(.087,t*.826,1.122,.016,.006,2.222,'686F6D')
    part(.089,0,2.397,.104,2.042,.146,SILVER)
    part(.135,0,2.39,.028,.364,.126,TRIM)
    sign((u+s*.152,y,F3+2.39),.186,.096,(s,0),'ingress_lcd_level')
    part(.107,0,.005,.129,1.787,.010,SILVER)
    for dx in (.102,.124):
        part(dx,0,.0105,.007,1.772,.003,TRIM)
    # Back the call plate right into the wall, with a separate reveal.
    part(.055,1.183,1.094,.132,.168,.552,METAL)
    part(.123,1.183,1.094,.008,.156,.537,PEARL)
    for a,b,r,c in ((.126,.131,.046,TRIM),(.131,.137,.036,'light:83D6CE')):
        tube((u+s*a,y+1.183,F3+1.098),(u+s*b,y+1.183,F3+1.098),r,c,12)
    sign((u+s*.13,y+1.183,F3+1.251),.111,.111,(s,0),'ingress_film_wheel')
    for i in (-1,0,1):
        part(.128,1.183+.011*i,1.024,.006,.005,.005,TRIM)
    decal(u+s*.56,y+1.183,F3+.005,.617,.135,(-s,0),'film_tactile')
    board(u+s*.043,y,F3+2.776,2.032,.406,(s,0),'way_lift',depth=.110)
    a=x-s*3.29
    block(a-.081,y-1.02,a+.081,y+1.29,F3)
    # Match reclaim_lifts._doors() exactly. Both exits face the lobby.
    # These are separate from the four-stop landside lift and its call UI.
    key,title=('ingressLiftN','国际到达北区') if s<0 else ('ingressLiftS','国际到达南区')
    ends=[[round(u+s,3),y,z,90*s,-3] for z in (F1,F3)]
    kit.world.setdefault('elevators',[]).append([key,title,*ends])


def transfer_pair():
    _machine('ingress.transit.car',T_BOTTOM,F2,T_TOP,31)
    x=TRANSFER
    batch('ingress.transit.well',104)
    _underbody(x,2.57,T_BOTTOM,F2,T_TOP)
    for s in SIDES:
        _machine_at('ingress.transit.car',x+s*.95,T_BOTTOM,F2,T_TOP)
        for y,z,d in ((T_BOTTOM,F2,-1),(T_TOP,F3,1)):
            a,b=sorted((y,y+d*1.456))
            l,r=sorted((x+s*1.756,x+s*2.619))
            block(l,a,r,b,z)
            box(((l+r)*.5,y+d*.436,z+.53),(r-l,.871,1.06),PLASTER,caps=(False,True))
            box(((l+r)*.5,y+d*.436,z+1.077),(r-l-.016,.853,.034),SILVER)
        a,b=sorted((x+s*1.763,x+s*2.58))
        quad((a,T_BOTTOM,F2),(b,T_BOTTOM,F2),(b,T_TOP,F3),(a,T_TOP,F3),SILVER)
    quad((x-.146,T_BOTTOM,F2),(x+.146,T_BOTTOM,F2),
         (x+.146,T_TOP,F3),(x-.146,T_TOP,F3),SILVER)
    for y,z,d in ((T_BOTTOM,F2,-1),(T_TOP,F3,1)):
        a,b=sorted((y,y+d*1.45))
        block(x-.186,a,x+.186,b,z)


def build():
    _machine('ingress.well.car',BOTTOM,F1,TOP,62)
    _pedestrian()
    for x,s in ((NORTH,-1),(SOUTH,1)):
        _shaft(x,s)
    dots('well',[(x+dx,y,F3-.98 if x==SOUTH and y<34.80 else HIGH) for x in (NORTH,SOUTH)
                 for dx in (-2.32,0,2.32)
                 for y in (31.1,34.3,37.5,40.7,43.9,47.1,50.3,53.5,57.6,61,64.4)])
    transfer_pair()
