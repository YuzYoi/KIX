"""KIX tower, interpretive viewing gallery and two runway backgrounds.

All site coordinates are visual approximations for a walkthrough. +X is SW.
The animation uses the existing centre lines and a common pavement datum.
Sources for proportions, not imported artwork:
* Osaka FY2024, figs 1-1/2; MLIT airfield design (2021), pp.61–66;
  GSI seamless aerial photos of KIX for surfacing, grass and exits.
* Osaka Civil Aviation Bureau, Airport Review 79 fig.2 / fig.4 and 90
  pp.109–110; Yasui O1992060 for the exposed frame and paired bridges.
* JTSB AI2014-3-1 §2.5 for the +79 m floor; KIX Tips gives 86.4 m.
The public panorama is imagined. It is not a replica of an operating room.
"""
from math import cos, sin, pi, hypot
from random import Random

import kit
from kit import batch, box, quad, tube, beam, duplicate, tri, walk, block, spot

G = -18.85
PAVEMENT = G+.10
# Relative to station_grid. GSI vector 57387-26084, footprint 61 and
# adjoining sky bridges. Runway thresholds read from seamlessphoto z18,
# registered to the terminal gables; projected lengths held at 3500/4000.
TX, TY = 498., -160.
STRIPS = ((557.,652.,3500.), (1164.,-1652.,4000.))
DECK = G+79.
IVORY = 'DCDCD1'
GOLD = 'D1A447'
SILVER = 'metal:BAC4CA'
INK = '35434C'

# Shared by the full-size airport and the small orientation model.
# Entries are centre X/Y, width, depth, height and optional paint/PV.
T2_HALLS = (
    (515,-1048,146,52,11.82),(668,-1048,152,51,10.35),
    (805,-941,111,236,11.41),(545,-960,86,100,13.74),
    (469,-1006,55,18,9.04),
)
T2_LOTS = ((675,-851,109,213,11),(519,-731,133,96,5),(514,-616,150,48,3))
TOWER_LOTS = ((689,-262,111,62,4),(839,-258,81,69,4),(469,-318,106,28,2))
CARGO_HALLS = (
    (1445,-56,101,204,17,'879699',True),
    (1599,15,100,72,14,'9CA8A5',False),
    (1593,-59,78,43,13,'849B9E',False),
    (1721,22,107,64,15,'9EA8A7',False),
    (1720,-60,105,51,17,'9AA7A7',True),
    (1720,-144,106,59,13,'859398',False),
    (1866,-22,118,129,16,'8A9799',False),
    (1866,-129,128,62,19,'9DA8AC',False),
    (1990,-109,84,145,18,'9DA7A7',False),
    (2215,122,96,106,19,'8899A4',False),
    (2334,88,79,111,22,'839399',True),
    (1457,150,72,100,15,'7C919D',False),
    (1589,150,157,95,14,'9DA3A8',True),
    (1750,165,122,75,13,'96AAB1',False),
)
LANDSIDE_SHEDS = (
    (-1278,89.3,31.3,44.7,8.7),(-1277,166.2,23.1,108.9,9.13),
    (-1352.8,168.6,23.9,23.2,10.3),(-1361.5,204.3,32.5,36.3,13.48),
    (-1363.4,261.8,28.2,34.,17.4),(-1307.6,296.3,79.5,13.5,8.32),
    (-1232.4,308.,24.7,33.1,9.11),(-1385.1,302.7,65.,22.3,13.74),
    (-1318.,324.9,58.1,12.3,8.91),
    (445,-84,71,63,16),(525,-265,103,45,13),
    (695,-148,137,57,16),(785,-62,72,43,9),
)
B_FREIGHT = (1544,-1006,100,307,14.91)
TANKS = tuple((i,j,x,-117.-60*j) for i,x in enumerate((2346.,2406.,2466.,2536.))
              for j in range(3) if (i,j) not in ((2,1),(3,2)))


# GSI seamless aerial photographs at z16, interpreted in the T1 frame.
# Columns are (x, lower y, upper y). Duplicated x denotes a square step.
# One set of closed shorelines drives terrain, sea walls and tower model.
ISLANDS = (
    ((-1674,146,995),(-1556,28,995),(-1556,28,896),(-1174,-355,896),
     (-793,-355,817),(-260,-355,817),(-208,-355,891),(-181,-355,891),
     (-133,-355,817),(1910,-355,817),(2270,-355,896),(2701,-355,896)),
    ((-1850,-814,-804),(-1450,-1149,-804),(-1450,-1149,-556),
     (-1210,-1350,-556),(-1210,-1903,-556),(-795,-1903,-556),
     (-469,-1822,-556),(1720,-1822,-556),(1720,-1822,-1184),
     (2800,-1822,-1184),(3130,-1903,-1184),(3556,-1903,-1184)),
)
LINKS = (1108.,1274.)
CHANNEL = (1036.,1352.,-556.,-355.)
BRIDGE_SPANS = 37
RAMP = ((-1602,991,8.138),(-1602,700,7.61),(-1599,550,6.23),
        (-1596,420,4.11),(-1571,280,2.53),(-1510,149,1.83),
        (-1419,26,1.52),(-1349,-35,.46),(-1190,-134,.34),
        (-1062,-193,.30),(-925,-244,.27),(-813,-256,.25),
        (-523,-251,.23),(-465,-226,.21))


def bridge_point(span,lateral=0.,rise=0.):
    # The north embankment runs straight, easing into a canted crossing
    # near y=1100. Use one normal for the steel deck and both railings.
    y=RAMP[0][1]+99.*span
    d=max(0.,y-1100.)
    slope=-.1472*min(d/350.,1.)
    x=-1602.-.1472*(d*d/700. if d<350. else d-175.)
    dx=lateral/hypot(1.,slope)
    return x+dx,y-slope*dx,G+5.3+21.9*sin(span*pi/BRIDGE_SPANS)**2+rise


def borders(columns):
    boundary=[(x,a) for x,a,_ in columns]+[(x,b) for x,_,b in reversed(columns)]
    for p,q in zip(boundary,boundary[1:]+boundary[:1]):
        if p!=q:
            yield p,q


def land(columns,point,tint,side):
    """Draw a non-overlapping lid with one skirt, also for the small model."""
    for (x,a,b),(y,c,d) in zip(columns,columns[1:]):
        if y>x:
            quad(point(x,a,1),point(y,c,1),point(y,d,1),point(x,b,1),tint)
    for p,q in borders(columns):
        quad(point(*p,0),point(*q,0),point(*q,1),point(*p,1),side)


def _pad(x, y, z, w, d, tint):
    a,b = x-w*.5, x+w*.5
    c,e = y-d*.5, y+d*.5
    quad((a,c,z),(b,c,z),(b,e,z),(a,e,z),tint)


def _ribbon(points, z, width, tint, *, start_normal=None):
    """Join a narrow line or apron fillet without overlapping the corners."""
    def cross_section(i):
        a,b = points[max(i-1,0)],points[min(i+1,len(points)-1)]
        u,v = a[1]-b[1],b[0]-a[0]
        if i==0 and start_normal is not None: u,v=start_normal
        f = width*.5/hypot(u,v)
        x,y = points[i]
        return (x-u*f,y-v*f,z),(x+u*f,y+v*f,z)
    l,r = cross_section(0)
    for i in range(1,len(points)):
        a,b = cross_section(i)
        quad(l,a,b,r,tint)
        l,r = a,b


# Published six-by-eighteen metre runway figures in a 3 × 9 grid. Each
# contour is split into convex strokes so paint cannot fill a counter.
_STENCILS = {
    '0': (
        ((0,0),(.9,0),(.9,9),(0,9)), ((2.1,0),(3,0),(3,9),(2.1,9)),
        ((.9,0),(2.1,0),(2.1,1.8),(.9,1.8)), ((.9,7.2),(2.1,7.2),(2.1,9),(.9,9))),
    '2': (
        ((0,6.3),(.9,6.3),(.9,7.2),(0,7.2)), ((0,7.2),(3,7.2),(3,9),(0,9)),
        ((2.1,6.3),(3,6.3),(3,7.2),(2.1,7.2)), ((0,2.7),(.9,2.7),(3,6.3),(2.1,6.3)),
        ((0,1.8),(.9,1.8),(.9,2.7),(0,2.7)), ((0,0),(3,0),(3,1.8),(0,1.8))),
    '4': (
        ((0,1.8),(.84,1.8),(2.13,9),(1.26,9)), ((.84,1.8),(3.15,1.8),(3.15,3.6),(1.1625,3.6)),
        ((1.65,3.6),(2.55,3.6),(2.55,6.3),(1.65,6.3)), ((1.65,0),(2.55,0),(2.55,1.8),(1.65,1.8))),
    '6': (
        ((0,0),(.9,0),(.9,6.3),(0,6.3)), ((.9,0),(3,0),(3,1.8),(.9,1.8)),
        ((2.1,1.8),(3,1.8),(3,3.6),(2.1,3.6)), ((.9,3.6),(3,3.6),(3,5.4),(.9,5.4)),
        ((0,6.3),(.9,6.3),(3,8.1),(3,9))),
    'L': (
        ((0,0),(.9,0),(.9,9),(0,9)), ((.9,0),(3,0),(3,1.8),(.9,1.8))),
    'R': (
        ((0,0),(.9,0),(.9,9),(0,9)), ((.9,7.2),(3,7.2),(3,9),(.9,9)),
        ((2.1,5.4),(3,5.4),(3,7.2),(2.1,7.2)), ((.9,3.6),(3,3.6),(3,5.4),(.9,5.4)),
        ((2.05,0),(3,0),(1.94,3.6),(.99,3.6)))
}


def _threshold(end, y, d, text):
    z = PAVEMENT+.011
    # d points inwards. Looking along +X, the reader's right is -Y.
    for glyph,forward,lateral in zip(text,(72.,72.,48.),(-4.1,4.1,0.)):
        for contour in _STENCILS[glyph]:
            quad(*[(end+d*(forward+v*2), y-d*(lateral+u*2-3), z)
                   for u,v in contour], IVORY)
    for s in (-1,1):
        for j in range(8):
            _pad(end+d*21, y+s*(2.55+3.4*j), z, 30, 1.70, IVORY)
        _pad(end+d*430, y+s*14, z, 60, 10, 'F0EEDD')
        for x,n in ((150,3),(300,3),(600,2),(750,1),(900,1)):
            for i in range(n):
                _pad(end+d*(x+11.25), y+s*(9.9+i*3.3), z, 22.5, 1.8, IVORY)


def _wordmark(x,y):
    """Large white coastal ground letters, seen upright from T1."""
    paths = {
        'K': (((-10,-13),(-10,13)),((-10,-2),(10,13)),((-3,3),(11,-13))),
        'A': (((-10,-13),(0,13)),((0,13),(10,-13)),((-6,-4),(6,-4))),
        'N': (((-9,-13),(-9,13)),((-9,12.1),(9,-12.1)),((9,-13),(9,13))),
        'S': (((10,9),(6,13),(-5,13),(-10,9),(-10,5),(-6,2),
               (6,-2),(10,-5),(10,-9),(5,-13),(-6,-13),(-10,-9)),),
        'I': (((0,-13),(0,13)),),
    }
    for i,ch in enumerate('KANSAI'):
        for j,stroke in enumerate(paths[ch]):
            _ribbon([(x+(i-2.5)*33+u,y+v) for u,v in stroke],
                    G+.072+j*.001,5.2,'FFFDEF')


# Base material, on the site slab (not the wheel datum). These landing
# strips and the parcels around T2 share a grass finish in Terminal.metal.
_TURF = ('748550','7D8C54','849359','8A985D','8E9D61',
         '939D63','979F67','9FA46B','A5A96F','A8AB74')


def _turf(x0,x1,y0,y1,seed,dry=0):
    """Long mowing passes over slow variations in drainage and salt spray."""
    rng=Random(seed)
    z=G+.008
    base=y0
    while base<y1:
        edge=min(y1,base+rng.uniform(10.37,17.2))
        # Each boundary is level and meets the next exactly. Cut lines
        # inside the row run at a slight angle, far from a square grid.
        v=(edge+base)*.5
        cut=dry+rng.uniform(-.7,.7)+.57*sin(v*.161)+.33*sin(v*.335)
        x=x0
        prev=(x,base,z),(x,edge,z)
        while x<x1:
            a=x
            x=min(x1,x+rng.uniform(88.,190.))
            shift=min(26.,x1-x)*rng.uniform(-1.,1.)
            p,q=(x,base,z),(x+shift,edge,z)
            u=(a+x)*.5
            roll=.98*sin(.0124*u+.027*v)+.74*cos(.007*u-.064*v)
            tone=4.4+cut+roll+rng.uniform(-.56,.56)
            quad(prev[0],p,q,prev[1],_TURF[max(0,min(9,round(tone)))])
            prev=p,q
        # Lean, tapered seams are most visible at an oblique angle.
        x=x0+rng.uniform(0.,151.)
        while x<x1-66. and edge-base>1.32:
            u=min(x1,x+rng.uniform(42.,237.))
            w=rng.uniform(.31,1.29)
            z1=G+.012
            tri((x,base,z1),(u,base+.27,z1),(x+(u-x)*.54,base+w,z1),
                _TURF[rng.randrange(3,8)])
            x=u+rng.uniform(117.,401.)
        base=edge


def _grass_strip(tag,x,y,length,second):
    """Vegetation below every apron, slab, turnout, paint mark and lamp."""
    lo,hi,low,high=(-1205.,3550.,-1817.,-1325.) if second else (-1667.,2694.,320.,811.)
    u=lo
    for j in range(4):
        v=lo+(hi-lo)*(j+1)/4
        batch('island.field.%s.verge.%d'%(tag,j),5350)
        _turf(u,v,low,high,(731 if second else 598)+j,0 if second else .5)
        u=v
    # Along the seawall: a lightly bleached upper bank, sawn concrete
    # drains and irregular culvert covers. Retain the large ground letters.
    batch('island.field.'+tag+'.margin',5100)
    s=-1 if second else 1
    rng=Random(1641 if second else 612)
    for offset,width,tint in ((42.7,5.36,'929D62'),(50.6,1.37,'677753'),
                              (53.5,3.20,'73864D'),(103.,1.61,'889957'),
                              (114.,2.23,'A7AB70'),(129.,3.55,'8F9962')):
        _pad(x,y+s*offset,G+.014,length+96,width,tint)
    for offset in ((52.,151.) if second else (52.,)):
        v=y+s*offset
        _pad(x,v,G+.021,length+116,.78,'686D60')
        _pad(x,v+s*.54,G+.023,length+116,.33,'9A9D8F')
        u=x-length*.5+12.
        while u<x+length*.5:
            _pad(u,v,G+.025,2.14,1.67,'7D8075')
            _pad(u,v,G+.026,1.34,.83,'545C56')
            u+=rng.uniform(139.,206.)
    if second:
        # The coastal lane follows the straight central revetment.
        _pad(1164.,-1809.,G+.019,4628.,7.4,'686E70')
        _pad(1164.,-1805.8,G+.023,4628.,.31,'BDBEA9')
        for u in (-1003.,-522.,-34.,440.,908.,1480.,1875.,2431.,2906.):
            _pad(u,-1762.,G+.018,4.21,86.,'777E72')
            _pad(u-2.45,-1762.,G+.017,.57,85.,'666E65')
    # Darker patch repairs and occasional bays along the outboard road.
    u=x-length*.5
    while u<x+length*.5-54:
        _pad(u,y+s*119.7,G+.0206,rng.uniform(8.,49.),5.51,
             rng.choice(('717876','6A7470','737973','7A7F7B')))
        if rng.random()<.56:
            _pad(u-2.6,y+s*125.4,G+.0215,19.,3.6,'7F8181')
        u+=rng.uniform(128.,327.)


def _runway_surface(x,y,length,second):
    low,high = x-length/2,x+length/2
    z=PAVEMENT
    side = 1 if second else -1
    # Broad grass shelf and aggregate shoulder. The first island leaves the
    # existing apron joints and taxiway details up to y=320 m untouched.
    _pad(x,y,G+.047,length+106,80,'818384')
    _pad(x,y,G+.056,length+82,71,'676E71')
    rng=Random(83 if second else 43)
    # Continuous asphalt. Resurfaced stretches and two lighter end sections
    # break up the long perspective from a terminal or telephoto view.
    sections = (0,.022,.137,.224,.36,.478,.50,.592,.706,.78,.845,.925,.978,1)
    tints = ('929899','636C72','525C61','59626A','6F777B','687074','545E65',
             '4A525B','697278','535D62','636C73','515D68','8A9093')
    for i,tint in enumerate(tints):
        a,b = (low+length*t for t in sections[i:i+2])
        _pad((a+b)*.5,y,z,b-a,60,tint)
    for d,code in ((1,'24R' if second else '24L'),(-1,'06L' if second else '06R')):
        end=low if d>0 else high
        _threshold(end,y,d,code)
        for s in (-1,1):
            # Tapered black tyre smears converge in the touchdown zones.
            for j in range(11):
                a=rng.uniform(160,660)
                b=a+rng.uniform(75,525)
                m=y+s*(1.33+.63*j)
                u=rng.uniform(.13,.30)
                quad((end+d*a,m,z+.003),(end+d*(a+43),m-d*u,z+.003),
                     (end+d*b,m,z+.003),(end+d*(b-49),m+d*u,z+.003),
                     rng.choice(('42494F','3A4146','464F53')))
    # Centreline and side stripes. Balance the gap at the midpoint exactly.
    cycles=round((length-234)/60)
    for i in range(cycles+1):
        _pad(low+117+(length-234)*i/cycles,y,z+.012,30,.92,IVORY)
    for s in (-1,1):
        if s==-side: _pad(x,y+s*29.15,z+.008,length,.90,'C9CBC8')
        for j in range(8):
            _pad(x+s*(100+178*j),y-side*82,G+.017,1.3,92,'717970')
    if not second:
        _wordmark(x-195,y+84)
    # Seawall service lane, outboard of the ground lettering.
    _pad(x,y-side*120,G+.019,length+102,7.3,'818687')
    _pad(x,y-side*123,G+.022,length+101,.39,'BBBBB3')


def _fillet(x,y,u,v,r,z,colour):
    """Pave one inside corner between two straight strips."""
    def point(i):
        a=i*pi/12
        return x+u*r*(1-cos(a)),y+v*r*(1-sin(a)),z
    for i in range(6):
        a,b=point(i),point(i+1)
        if u*v>0:
            a,b=b,a
        tri((x,y,z),a,b,colour)


def _line_between(lo,hi,y,width,level,colour,openings):
    """Break painted edges at intersections, including overlapping exits."""
    last=lo
    for a,b in sorted(openings):
        if a>last:
            e=min(a,hi)
            if e>last: _pad((last+e)/2,y,level,e-last,width,colour)
        last=max(last,b)
        if last>=hi: return
    if last<hi: _pad((last+hi)/2,y,level,hi-last,width,colour)


def _junction(x,y,main,inbound):
    # Both rollouts and the animation use the same centres of curvature.
    # On A the flight comes from the main taxiway, on B it returns there.
    s=1 if inbound else -1
    z=PAVEMENT
    for start,turn in ((main,s),(y,-s)):
        points=[(x+s*50*(1-cos(i*pi/36)),start+turn*50*(1-sin(i*pi/36)))
                for i in range(19)]
        _ribbon(points,z+.006,.58,GOLD,start_normal=(turn,0))
    _pad(x,(main+y)/2,z+.006,.58,abs(y-main)-100,GOLD)


def _taxi_plan(lo,hi,second):
    # Calibrated GSI z16. Exit pairs approximate the oblique centrelines.
    # Two 50 m corners in each active perpendicular link match Traffic.hpp.
    if second:
        main,feed,active=-1452.,-1352.,2665.
        right_angles=(lo+31,-338.,active,hi-31)
        exits=((439,174),(935,678),(967,1231),(1362,1098),(1414,1678),(1875,2147))
        leadouts=(1274.,1108.,831.,268.,-338.)
    else:
        main,feed,active=452.,352.,-1077.
        right_angles=(lo+32,active,-747.,-248.,1347.,1812.,2193.,hi-32)
        exits=((-463,-735),(37,-246),(530,245),(592,815),(1050,1326),(1510,1790))
        leadouts=(active,-965.,-747.,-248.,254.,749.,996.,1244.,1347.,1812.,2193.)
    return main,feed,active,right_angles,exits,leadouts


def _taxiways(x,y,length,second):
    z=PAVEMENT
    s=-1 if second else 1
    lo,hi=x-length*.5,x+length*.5
    main,feed,active,right_angles,exits,leadouts=_taxi_plan(lo,hi,second)
    low,high=lo+8,hi-8
    asphalt='666C6E' if not second else '737678'
    _pad(x,main,z-.023,high-low+17,55,'747879')
    _pad(x,main,z,high-low,45,asphalt)
    _pad(x,main,z+.009,high-low-43,.64,GOLD)
    if not second:
        # The T1 apron stops at y=320, its existing line at y=310. Bring
        # the next parallel lane to y=352 and finish both shoulder returns.
        _pad(x,feed,z,high-low,43,'777D7D')
        _pad(x,feed,z+.008,high-low,.56,GOLD)
        _pad(0,325.25,z,1760.,10.5,asphalt)
        for a,b in ((low,-880.), (880.,high)):
            _pad((a+b)*.5,309.5,z,b-a,42.,'707879')
            _pad((a+b)*.5,310.,z+.008,b-a,.56,GOLD)
    for u in leadouts:
        edge=(main-s*22.5)
        other=feed+s*(16 if second else 21.5)
        width=45 if abs(u)>890 else 41
        _pad(u,(edge+other)*.5,z,width,abs(edge-other),asphalt)
        _pad(u,(main+feed)*.5,z+.004,.51,abs(main-feed),GOLD)
        for v,d in ((edge,-s),(other,s)):
            for j in (-1,1):
                _fillet(u+j*width*.5,v,j,d,min(27.,abs(edge-other)*.49),z,asphalt)
    # High-speed exits taper gently into both parallel strips. Separate
    # pavement and paint heights keep crossing lines stable at a distance.
    gaps=[]
    for i,(u,v) in enumerate(exits):
        t0=y-s*26
        t1=main+s*18
        dx=1 if v>u else -1
        # Hide each cap fully under the adjoining strip. The ochre line
        # eases onto its centre instead of ending abruptly on the shoulder.
        points=[(u-105*dx,y),(u-75*dx,y-s*3),(u-37*dx,y-s*14),
                (u+11*dx,t0-s*4),(u+33*dx,t0-s*14),
                (v-31*dx,t1+s*15),(v-8*dx,t1+s*5),
                (v+18*dx,t1-s*6),(v+54*dx,main+s*3),(v+80*dx,main),(v+91*dx,main)]
        _ribbon(points,z-.016+i*.001,55,'747879')
        _ribbon(points,z-.009+i*.001,45,asphalt)
        _ribbon(points,z+.0065+i*.00025,.55,GOLD)  # clear the touchdown smears at +3 mm
        # Projected flares extend up to 69 m each way on the runway
        # edge and 80 m at the taxiway edge lights. Keep raised lenses and
        # painted edges clear of the whole opening on both islands.
        gaps.append((u-71,u+71))
        mx,my=(u+v)*.5,(y+main)*.5
        # Paired pale bands perpendicular to the angled centre.
        ax,ay=v-u,t1-t0
        norm=hypot(ax,ay)
        for k in (-1,1):
            _ribbon([(mx+(ax*k-ay*b)/norm,my+(ay*k+ax*b)/norm) for b in (-18,18)],
                    z+.005,1.16,'D8C5A8')
    for u in right_angles:
        e=main+s*22.5
        f=y-s*30
        _pad(u,(e+f)/2,z,46,abs(f-e),asphalt)
        for d in (-1,1):
            # Two exits at the north end have only 38 m between their edges.
            gap=min(((v-u)*d-46 for v in right_angles if (v-u)*d>0),default=76.)
            _fillet(u+d*23,e,d,s,min(27,gap*.5),z,asphalt)
            _fillet(u+d*23,f,d,-s,min(38,gap*.5),z,asphalt)
        gaps.append((u-56,u+56))
        if u==active:
            _junction(u,y,main,not second)
        else:
            _pad(u,(f+main)*.5,z+.006,.58,abs(f-main),GOLD)
        # Low painted pavement markings, not 3D blocks crossing the wheels.
        for k in (-1,1):
            _pad(u,main+s*(59+k*.91),z+.008,34,.66,'D2BD85')
            _pad(u+k*12,main+s*66,z+.007,9.35,3.4,'A44836')
            for j in range(4):
                _pad(u+k*(9.12+1.86*j),main+s*66,z+.009,1.07,1.66,IVORY)
    _line_between(lo,hi,y-s*29.15,.9,z+.008,'C9CBC8',gaps)
    junctions={s: [(u-55,u+55) for u in right_angles]+[(v-82,v+82) for _,v in exits],
               -s: [(u-51,u+51) for u in leadouts]}
    for sign,branches in junctions.items():
        _line_between(low,high,main+21*sign,.50,z+.01,'C79B4C',branches)
    # A thin track at the grass drainage line. No block crossing an exit.
    _line_between(low,high,(main+y)*.5,1.1,G+.027,'818163',
                  [(u-55,u+55) for u in right_angles]+
                  [((u+v)*.5-48,(u+v)*.5+48) for u,v in exits])
    return main, {-s:gaps,s:[]}, junctions


def _lights(tag,x,y,length,second,main,gaps,junctions):
    z=PAVEMENT
    # Tiny lenses need just an upward and a vertical face from the tower.
    def lens(u,v,w,h,tint):
        _pad(u,v,z+h,w,.74*w,tint)
        if h>.05:
            quad((u-w*.5,v,z),(u+w*.5,v,z),(u+w*.5,v,z+h),(u-w*.5,v,z+h),tint)
    batch('island.field.'+tag+'.lights',3900)
    for i in range(1,round(length/60)):
        u=x-length/2+i*60
        for d in (-1,1):
            if not any(a<=u<=b for a,b in gaps[d]):
                _pad(u,y+d*30.8,z-.036,1.49,1.22,'878977')
                lens(u,y+d*30.8,.45,.37,'light:FFE8BB')
            if not any(a<=u<=b for a,b in junctions[d]):
                _pad(u,main+d*22.65,z-.014,1.27,1.12,'626765')
                lens(u,main+d*22.65,.39,.34,'light:3B83DE')
        lens(u,main,.44,.021,'light:44B78A')
        lens(u+16,y,.46,.019,'light:FFF7CD')
    # Low raised supports continue beyond the island breakwater. This is
    # a visual cue for the island edge, not an operational lighting plan.
    batch('island.field.'+tag+'.approach',4100)
    island,edge=(1168,2377) if second else (514,2180)
    for d in (-1,1):
        end=x+d*length/2
        for i in range(-7,8):
            lens(end,y+i*3.74,.63,.30,'light:67C893')
        start=830 if second else 900
        for j in range(30,start+1,30):
            w=25 if j in (150,300) else 4.0
            u=end+d*j
            if not second and abs(u+1602.)<21.:
                continue  # Leave the Sky Gate approach clear.
            overwater=abs(u-island)>edge
            if not overwater:
                _pad(u,y,z+.025,1.74,w+.28,'696F70')
            if overwater:
                box((u,y,G-4.01),(1.23,1.23,8.20),'747F82')
                box((u,y,G+.172),(2.94,w+.5,.31),'A3A7A3')
            for b in ((-11.,-6.,0.,6.,11.) if w>10 else (0.,)):
                lens(u,y+b,2.8,.55,'light:FFDF9F')


def runway(x,y,length,second=False):
    """Paint a 60 m wide strip without adding colliders or any aircraft."""
    previous=kit.cur
    side='B' if second else 'A'
    _grass_strip(side,x,y,length,second)
    batch('island.field.'+side+'.strip',6100)
    _runway_surface(x,y,length,second)
    layout=_taxiways(x,y,length,second)
    _lights(side,x,y,length,second,*layout)
    kit.cur=previous


def _ring(r,cut,z):
    """Square collar with clipped corners. The long sides align to T1."""
    t=r-cut
    return [(TX+x,TY+y,z) for x,y in
            ((-t,-r),(t,-r),(r,-t),(r,t),(t,r),(-t,r),(-r,t),(-r,-t))]


def _cap(ring,mat):
    kit.cur.add(ring,[tuple(range(len(ring)))],mat)


def _band(low,high,mat):
    for i,j in enumerate(range(-1,len(low)-1)):
        quad(low[j],low[i],high[i],high[j],mat)


def _collar(r,cut,base,height,mat,top=None):
    lo=_ring(r,cut,G+base)
    hi=_ring(r,cut,G+base+height)
    _band(lo,hi,mat)
    if top: _cap(hi,top)


def _frame(x,y,width,depth,z,height,thickness,mat):
    """Hollow rectangular girder with mitered corners."""
    for d in (-1,1):
        box((x+d*(width-thickness)*.5,y,z),(thickness,depth,height),mat)
        box((x,y+d*(depth-thickness)*.5,z),(width-2*thickness,thickness,height),mat)


def _outer_columns():
    batch('island.atc.frame',3200)
    _collar(11.13,1.58,.09,.74,'8A969F','B4C1C7')
    _band(_ring(11.12,1.58,G+.83),_ring(9.27,1.09,G+5.03),'C4C9C7')
    _cap(_ring(9.27,1.09,G+5.03),'9DA8AF')
    _collar(3.14,.38,5.025,8.47,'metal:4B6D83','66757E')
    # Four exposed tubular columns, not a curtain wall. The lowest pair
    # of diagonals splits each column into two legs on the concrete plinth.
    for i in (-1,1):
        for j in (-1,1):
            x,y=TX+i*6.45,TY+j*6.45
            tube((x,y,G+13.40),(x,y,G+74.15),.45,SILVER,10)
            for b in (13.50,37.50,55.50,70.50):
                tube((x,y,G+b-.17),(x,y,G+b+.17),.535,'metal:87939F',10)
            tube((x,y,G+13.50),(TX+i*9.12,TY+j*9.12,G+4.48),.48,'C6CCD0',9)
            tube((x,y,G+13.50),(TX+i*2.7,TY+j*2.7,G+4.95),.36,'8396A3',8)
            tube((x,y,G+73.78),(TX+i*4.95,TY+j*4.95,G+77.9),.375,SILVER,9)
    # A single repeating trussed bay. The centre remains visible through
    # the air between each narrow outer beam and the inner glass core.
    y0=G+13.50
    tag='island.atc.bay'
    batch(tag,3050)
    box((TX,TY,y0+2.25),(5.4,5.4,4.50),'metal:41627A')
    _frame(TX,TY,13.36,13.36,y0,.77,.52,'ACB9C4')
    _frame(TX,TY,13.18,13.18,y0-.431,.10,.38,'566574')
    _frame(TX,TY,5.52,5.52,y0+3.61,.53,.14,'667E8F')
    for s in (-1,1):
        for q in (-1,1):
            a,b=TX+s*2.7,TY+q*2.7
            beam((a,b,y0),(TX+s*6.45,TY+q*6.45,y0),.35,.65,'758494')
            beam((a,b,y0+1.36),(TX+s*5.87,TY+q*5.87,y0+.287),.347,.28,'71838F')
            beam((a,b,y0),(TX+s*6.28,TY-q*1.81,y0),.19,.36,'7F9099')
    for i in range(1,11):
        duplicate(tag,(0.,0.,i*4.5),3050)
    batch('island.atc.core.trim',865)
    for s in (-1,1):
        for k in (-2,-1,0,1,2):
            u=1.297*k
            box((TX+u,TY+s*2.722,G+37.51),(.087,.079,62.26),'213E52')
            box((TX+s*2.722,TY+u,G+37.51),(.079,.087,62.26),'213E52')
    for i in range(12):
        b=G+9.+4.5*i
        _frame(TX,TY,5.50,5.50,b+2.067,.095,.087,'253C4B')
    # Two compact upper plant decks interrupt the otherwise open frame.
    batch('island.atc.shoulder',3100)
    _collar(3.415,.42,58.49,1.39,'metal:375667')
    _collar(4.25,.58,59.86,3.62,'86919F','919BAC')
    _collar(4.19,.58,63.48,4.02,'metal:475E76','92A1AF')
    _collar(6.20,.27,67.52,3.48,'98A7B6','9BA6AE')
    _collar(4.67,.67,71.,3.68,'metal:456079','798994')
    _collar(5.65,.94,74.68,1.93,'B3C0C8','A6B6BF')
    _collar(4.99,.85,76.61,1.25,'metal:4E7185','546575')
    _collar(5.19,.85,77.86,1.06,'9CAEBE','485561')
    for a,h in ((62.51,.88),(67.07,.71),(71.06,.98),(73.56,2.42)):
        _frame(TX,TY,13.26,13.26,G+a,h,.68,'A6B4BD')
    for i in (-1,1):
        for j in (-1,1):
            beam((TX+i*6.41,TY+j*6.41,G+63.3),
                 (TX+i*4.83,TY+j*4.83,G+66.85),.48,.53,'92A4AF')
    # Cladding returns around the deep projecting head of the tower.
    for j in (-1,1):
        for k in range(-2,3):
            u=k*2.19
            box((TX+u,TY+j*6.643,G+73.58),(.051,.037,2.36),'748891')
            box((TX+j*6.643,TY+u,G+73.58),(.037,.051,2.36),'748891')
    for h in (72.91,73.78):
        _frame(TX,TY,13.273,13.273,G+h,.04,.14,'778791')


def _head():
    # Cabin sills, outward-leaning windows and deep external fascia.
    _collar(5.50,1.58,78.77,.55,'8495A0')
    _collar(5.36,1.47,79.32,.36,'586A76')
    _collar(5.43,1.52,79.68,.093,'metal:A1B1B8')
    _collar(5.39,1.51,79.773,.111,'2C3C46')
    _collar(6.11,1.72,82.08,.19,'283846')
    _band(_ring(6.17,1.74,G+82.27),_ring(6.51,1.895,G+84.04),'A3B2BE')
    _collar(6.54,1.91,84.04,.13,'metal:C6CBCA','A2AAB0')
    # Aluminium cassette joints follow the flare above the angled panes.
    for s in (-1,1):
        for a in range(-3,4):
            u=1.249*a
            beam((TX+u,TY+s*6.181,G+82.29),(TX+u,TY+s*6.521,G+84.04),.019,.023,'718392')
            beam((TX+s*6.181,TY+u,G+82.29),(TX+s*6.521,TY+u,G+84.04),.019,.023,'718392')
    _band(_ring(6.419,1.855,G+83.49),_ring(6.428,1.858,G+83.53),'84939B')
    _band(_ring(5.389,1.508,G+79.775),_ring(5.433,1.522,G+79.776),'748898')
    # KIX quotes 86.4 m. The pale radome rises above the top service drum.
    tube((TX,TY,G+84.16),(TX,TY,G+85.91),2.82,'7D8C96',24)
    tube((TX,TY,G+85.90),(TX,TY,G+86.40),2.71,'A5B5C0',24)
    # A staggered triangulated dome with shallow changes in panel tone.
    # The last distinct ring is joined to the crown without skinny quads.
    prev=None
    n=24
    for j in range(9):
        a=-.56+j*(.56+pi/2)/9
        row=[(TX+2.60*cos(a)*cos((i+.5*(j%2))*2*pi/n),
              TY+2.60*cos(a)*sin((i+.5*(j%2))*2*pi/n),
              G+87.78+2.60*sin(a)) for i in range(n)]
        if prev:
            for i in range(n):
                k=i-j%2
                tri(prev[i-1],prev[i],row[k],('D8DAD9','D5D8D7','DCDCD7')[(i+j)%3])
                tri(row[k],row[k-1],prev[i-1],
                    ('DADEDB','D7D8D4')[(i+2*j)%2])
        prev=row
    for i in range(n):
        tri(row[i-1],row[i],(TX,TY,G+90.38),'E1E3DE')
    tube((TX,TY,G+90.34),(TX,TY,G+91.064),.051,SILVER,6)

    for i in (-1,1):
        for j in (-1,1):
            u,v=TX+4.35*i,TY+5.76*j
            tube((u,v,G+84.14),(u,v,G+85.06),.062,'939C9B',6)
            tube((u,v,G+85.05),(u,v,G+85.24),.099,'light:FF473D',6)
    # A single glazed surface per facet. The outer folds and the sight
    # line through the middle of both long windows are kept free of posts.
    batch('island.atc.windows',3100)
    lower=_ring(5.345,1.48,DECK+.84)
    upper=_ring(5.999,1.699,DECK+3.10)
    _band(lower,upper,'glass:9BC3D0')
    for j in range(8):
        tube(lower[j],upper[j],.074,'metal:263A45',8)
        beam(lower[j-1],lower[j],.158,.106,'17252D')
        beam(upper[j-1],upper[j],.186,.153,'25333C')
        if j%2:
            for f in (.252,.748):
                def divide(row):
                    return tuple(a+(b-a)*f for a,b in zip(row[j-1],row[j]))
                a,b=divide(lower),divide(upper)
                beam(a,b,.061,.085,'metal:243239')


def _office():
    """Eight office storeys, rounded service cores and the twin sky bridges."""
    x,y=TX+55.8,TY-5.22
    hook=TX+23.4
    batch('island.atc.office',2450)
    box((x,y,G+18.92),(64.34,28.98,36.14),'3B4A56')
    box((x,y,G+1.16),(65.6,31.4,1.96),'819098')
    box((x,y,G+36.68),(65.25,30.91,1.00),'AEBABD')
    for u in (-32.12,-25.61,25.61,32.12):
        for v in (-15.07,15.07):
            box((x+u,y+v,G+18.70),(.65,.77,36.57),'AEC0C7')
    for s in (-1,1):
        for v in (-9.,0.,8.98):
            box((x+s*32.11,y+v,G+18.78),(.79,.71,36.62),'92A0A9')
        # Round profile on the landside stair enclosures.
        u=x+s*27.82
        box((u,y-14.77,G+20.79),(6.37,5.15,41.58),'96A5AD')
        tube((u,y-16.35,G+.42),(u,y-16.35,G+41.62),2.89,SILVER,14)
        box((u+3.35*s,y-12.21,G+19.65),(2.91,8.19,39.30),'8F9FAB')
        for j in range(7):
            t=G+5.52+j*4.5
            tube((u,y-16.35,t),(u,y-16.35,t+.83),2.912,'metal:425F74',14)
    # A reflective blue-grey curtain wall with a strong projecting horizontal
    # edge. All eight floors share the same vertex and index range.
    key='island.atc.storey'
    batch(key,2470)
    base=G+.53
    _frame(x,y,65.25,30.75,base+.11,.57,1.39,'8CA0B0')
    for s in (-1,1):
        box((x,y+s*14.92,base+2.52),(50.52,1.4,3.68),'metal:65849C')
        for level in (1.87,3.12,4.38):
            box((x,y+s*15.683,base+level),(50.80,.192,.115),'AEBFCC')
        for j in range(-10,11):
            box((x+j*2.393,y+s*15.635,base+2.469),(.075,.124,3.683),'587083')
        box((x+s*32.58,y,base+3.48),(.128,29.4,.82),'637882')
    for j in range(1,8):
        duplicate(key,(0.,0.,4.5*j),2470)
    batch('island.atc.roof',1700)
    # Equipment penthouse and circular maintenance platform in the GSI view.
    _pad(x,y,G+37.21,64.48,29.85,'727D83')
    _frame(x,y,64.97,30.65,G+37.615,.87,.274,'C5C6BF')
    for k in range(-9,10):
        _pad(x+k*3.20,y,G+37.232,.115,29.74,'8A989D')
    for a,b in ((-22,-10),(-9,11),(17,9)):
        box((x+a,y+b,G+38.61),(6.32,5.04,2.77),'ABB2B5')
        box((x+a,y+b,G+40.04),(6.66,5.34,.19),'C6C9C7')
        for i in (-1,1):
            tube((x+a+1.35*i,y+b,G+40.13),(x+a+1.35*i,y+b,G+40.53),
                 1.01,'66747D',10)
    # Faceted circular plant deck and access bridge. No landing equipment.
    u=x+11.38
    for t in (-1,1):
        box((u+t*4.12,y,G+38.58),(.835,8.65,2.78),'758594')
    tube((u,y,G+39.743),(u,y,G+41.42),8.71,'ADB9BE',28)
    tube((u,y,G+41.42),(u,y,G+41.56),8.63,'758893',28)
    for a in range(28):
        def rim(i,r):
            return u+r*cos(i*pi/14),y+r*sin(i*pi/14),G+41.585
        quad(rim(a,7.94),rim(a,8.22),rim(a+1,8.22),rim(a+1,7.94),'CBCFC5')
    box((x-1.757,y,G+40.66),(9.06,2.9,1.25),'99A1A1')
    for a,b in ((18,13),(24,-1),(-28,6),(-26,-10),(-21,-3)):
        tube((x+a,y+b,G+37.24),(x+a,y+b,G+41.81),.084,'99ABAC',5)
    # Two 4.5 m storeys between links, just as in the elevations.
    batch('island.atc.walkway',2180)
    run=hook-TX-2.69
    mid=hook-run*.5
    for h in (18.67,27.67):
        z=G+h
        box((mid,TY,z+1.446),(run+.35,2.95,2.95),'metal:557389')
        box((mid,TY,z+.115),(run+.31,3.12,.373),'829099')
        box((mid,TY,z+2.979),(run+.42,3.24,.278),'A7B4BD')
        for s in (-1,1):
            for i in range(1,12):
                box((mid+run*(i/12-.5),TY+s*1.50,z+1.58),(.076,.083,2.59),'A3B1B6')
            box((mid,TY+s*1.502,z+1.41),(run,.083,.09),'86979E')


def _forecourt():
    """Fill the slot between the service road and the retained horizon sheds."""
    batch('island.atc.yard',995)
    x,y=TX,TY
    _pad(x+37,y+1,G+.053,137,61,'6C777B')
    _pad(x+43,y-14,G+.062,93,28,'7E8584')
    _pad(x+38,y+25,G+.071,132,10.4,'566265')
    _pad(x+111,y+25,G+.073,17,9.34,'636F73')
    for t in (-1,1):
        _pad(x+38,y+25+t*4.57,G+.079,132,.22,'B1B7AA')
    for i in range(10):
        _pad(x-22+i*13,y+25,G+.08,6.49,.224,'C9C8B4')
    _pad(x,y,G+.079,25.54,25.77,'8C969B')
    _pad(x,y,G+.081,23.39,23.75,'475967')
    _pad(x+56,y-6,G+.075,71,39.58,'535F68')
    for i in range(16):
        _pad(x+21+i*4.43,y+17.21,G+.089,.16,5.05,'B1BAAE')
    for i,length,roof,tint,d in ((2,3.82,1.492,'A4AFAD',1),(3,4.24,1.538,'505966',-1),
                                (8,4.51,1.816,'D4D8D1',1),(10,3.69,1.685,'8A7970',1),
                                (13,4.04,1.44,'5D6C7A',-1)):
        u,v=x+22.96+i*4.43,y+17
        box((u,v,G+.31),(1.67,length-.31,.47),'313B40')
        box((u,v,G+.721),(1.847,length,.807),tint)
        top=(length-1.96)*.5
        for side in (-1,1):
            a=u+.89*side
            b=u+.768*side
            quad((a,v-d*(top+.77),G+1.12),(a,v+d*(top+.50),G+1.12),
                 (b,v+d*(top-.22),G+roof),(b,v-d*(top+.22),G+roof),'3B4B56')
        for a,b in ((-top-.77,-top-.22),(top+.50,top-.22)):
            quad((u-.89,v+d*a,G+1.12),(u+.89,v+d*a,G+1.12),
                 (u+.768,v+d*b,G+roof),(u-.768,v+d*b,G+roof),'465C6B')
        box((u,v-.22*d,G+roof),(1.557,2*top+.04,.079),tint)
        for s in (-1,1):
            box((u+s*.57,v+length*.50*d,G+.753),(.42,.026,.145),'CBD0C8')
            box((u+s*.57,v-length*.50*d,G+.842),(.42,.026,.164),'884439')
    from streetside import bed, small_tree
    for i in (-1,1):
        _pad(x-22,y+i*9,G+.071,8.35,14.53,'728868')
        bed(x-22,y+i*9,G+.071,6.15,12.98,.61,324+i)
        for j in (-5,4):
            u,v=x-19.5,y+i*9+j
            small_tree((u,v,G+.071),round(100*u+v))
    # Short shrubs at pavement level and the narrow equipment court.
    for s in (-1,1):
        bed(x+16.42,y-13+s*6.62,G+.062,1.05,12.71,1.07,104+s)
        bed(x+95.,y-19+s*5.82,G+.053,1.92,11.21,1.24,204+s)
    for i in range(7):
        _pad(x-24+i*1.17,y+25,G+.081,.58,7.87,'BABFB7')


def _gallery_trim():
    """Stepped sill with a narrow reading shelf, grilles and diffuser."""
    z=DECK
    section=((5.46,1.56,-.045,'323D43'),
             (4.85,1.38,.014,'273136'),(4.85,1.38,.087,'303638'),
             (4.817,1.367,.111,'778183'),(4.817,1.367,.604,'454E52'),
             (4.811,1.365,.620,'242D30'),(4.811,1.365,.674,'192226'),
             (4.770,1.344,.714,'8A7360'),(4.706,1.311,.714,'584330'),
             (4.681,1.296,.737,'8E704F'),(4.681,1.296,.789,'967A56'),
             (4.704,1.309,.803,'B49A73'),(4.909,1.402,.803,'70593D'),
             (4.934,1.412,.796,'3B4548'),(5.093,1.457,.796,'2C383A'),
             (5.102,1.464,.810,'6D797D'),(5.351,1.480,.810,'49565F'),
             (5.351,1.480,.861,'263740'))
    row=None
    for a,c,h,ink in section:
        ring=_ring(a,c,z+h)
        if row: _band(ring,row,ink)
        row=ring
    for rad,cut in ((4.969,1.420),(5.012,1.433),(5.058,1.443)):
        _band(_ring(rad,cut,z+.797),_ring(rad+.015,cut+.002,z+.797),'182028')
    # Expansion joints of the acoustic panels and brackets under the ledge.
    for s in (-1,1):
        for step in range(-3,4):
            x=step*1.044
            box((TX+x,TY+s*4.815,z+.357),(.010,.011,.486),'232A2F')
            box((TX+s*4.815,TY+x,z+.357),(.011,.010,.486),'232A2F')
            if step%2:
                box((TX+x,TY+s*4.749,z+.686),(.069,.133,.078),INK)
                box((TX+s*4.749,TY+x,z+.686),(.133,.069,.078),INK)
    # Ceiling coffer and baffle. The inward faces start just inside the shell.
    _cap(_ring(5.19,1.414,z),'floor:434D56')
    _cap(_ring(5.98,1.689,z+3.085)[::-1],'666966')
    soffi=((5.997,1.695,3.075,'2F383D'),(5.503,1.546,3.068,'262F36'),
           (5.467,1.524,2.974,'2F373D'),(5.456,1.520,2.930,'505759'),
           (5.414,1.504,2.913,'31393A'),(4.793,1.322,2.913,'293035'),
           (4.779,1.316,2.944,'1C2228'),(4.729,1.293,2.945,'141D20'),
           (4.704,1.282,2.912,'373F43'),(4.151,1.124,2.912,'485257'),
           (4.151,1.124,2.953,'697273'),(4.109,1.110,2.957,'273234'),
           (4.084,1.098,2.999,'807661'),(3.96,1.041,3.006,'light:BEA073'),
           (3.933,1.030,2.911,'394243'),(3.889,1.009,2.876,'545A58'))
    p=None
    for r,cut,h,tint in soffi:
        t=_ring(r,cut,z+h)
        if p: _band(p,t,tint)
        p=t
    _cap(p[::-1],'wall:646869')
    for i in (-1,1):
        for j in (-1,1):
            # Concealed circular light with a black trim and a recessed lens.
            for u,v in ((i*1.48,j*3.23),(i*3.23,j*1.48)):
                a,b=TX+u,TY+v
                tube((a,b,z+2.825),(a,b,z+2.879),.126,'242A30',12)
                tube((a,b,z+2.821),(a,b,z+2.826),.086,'light:FFE6C6',12)
    # Slim slot returns and a suspended service line above the model table.
    for i in (-1,1):
        box((TX,TY+i*2.467,z+2.868),(5.624,.128,.025),'293234')
        box((TX,TY+i*2.467,z+2.858),(5.455,.018,.017),'6F7674')
        for j in (-1,1):
            tube((TX+1.263*j,TY+.49*i,z+2.54),(TX+1.263*j,TY+.49*i,z+2.88),
                 .008,'394345',5)
        box((TX,TY+.49*i,z+2.543),(2.967,.074,.094),'273B43')
        box((TX,TY+.49*i,z+2.493),(2.894,.046,.01),'light:FFD6A3')


def _model_table():
    """Interpretive relief model. Piecewise extrusions, no monitor faces."""
    x,y,z=TX,TY,DECK
    box((x,y,z+.069),(2.904,1.421,.138),'252E30')
    box((x,y,z+.427),(3.127,1.518,.598),'wall:685041')
    for j in (-1,1):
        box((x,y+j*.766,z+.44),(2.92,.014,.046),'metal:B79D6C')
        for i in range(-3,4):
            box((x+.454*i,y+j*.763,z+.42),(.009,.013,.581),'403128')
    box((x,y,z+.759),(3.288,1.731,.074),'39454E')
    box((x,y,z+.816),(3.393,1.837,.056),'835C40')
    _frame(x,y,3.401,1.845,z+.859,.033,.022,'metal:A38764')
    box((x,y,z+.861),(3.35,1.79,.036),'294354')
    top=z+.879
    # Cast alloy relief at 1:1,960. The southern cargo quay and the notch
    # between the quay and link stand proud of the blue enamel bay.
    f=.00051
    def point(u,v,h):
        return x+(u-855)*f,y+(v+447)*f,top+h
    def slab(u,v,w,d,h,tint,step=0.):
        box(point(u,v,step+h*.5),(w*f,d*f,h),tint)
    def ink(points,width,tint,level=.022):
        _ribbon([point(u,v,level)[:2] for u,v in points],top+level,f*width,tint)
    for columns in ISLANDS:
        land(columns,lambda a,b,t:point(a,b,.018*t),'929777','897A5D')
    a,b,c,d=CHANNEL
    slab((a+b)*.5,(c+d)*.5,b-a,d-c,.018,'999874')
    for i,(u,v,width) in enumerate(STRIPS):
        side=1 if i else -1
        slab(u,v,width,72,.003,'384851',.018)
        for i in range(-9,10):
            slab(u+i*(width-380)*.052,v,85,5,.001,'DFDCC5',.021)
        for d in (-1,1):
            slab(u+(width*.5-58)*d,v,43,52,.003,'D9E1D4',.021)
        t,_,_,links,exits,_=_taxi_plan(u-width*.5,u+width*.5,side>0)
        slab(u,t,width-40,39,.003,'657170',.018)
        for a in links:
            ink(((a,v+34*side),(a,t)),36,'637172',.02037)
        for a,b in exits:
            ink(((a,v+34*side),(b,t)),31,'6A7376',.02054)
    for a in LINKS:
        slab(a,-643.,52,1524,.003,'70766E',.018)
    slab(1685,-455.5,22,201,.0105,'C6B788',.009)
    # T1 and the station. Raise the main roof in seven shallow steps, with
    # matching setbacks at each end of the two tapered boarding wings.
    slab(75,205,2035,221,.003,'B4B198',.018)
    slab(0,89,1661,56,.016,'C1BBA1',.018)
    for i in (-1,1):
        slab(i*386,89,386,49,.005,'DFDCC6',.034)
        for j in range(6):
            slab(i*(230+99*j),130,12,33,.009,'DACFAD',.021)
    for j in range(7):
        a=(j-3)*14
        slab(0,a+29,288,14,.031-.0000041*a*a,'E4D1A2',.018)
    slab(0,-127.5,198,63,.018,'9E9C8F',.018)
    slab(-35,-202.5,208,87,.023,'DDD1B7',.018)
    slab(-26.8,-243,192,64,.030,'D5BD8D',.018)
    for i in (-1,1):
        slab(i*196,-132,139,86,.016,'A8A493',.018)
    slab(492,-1150,495,102,.0025,'B4B299',.018)
    slab(947,-940,129,480,.0025,'B4B299',.018)
    for u,v,w,d,h in T2_HALLS:
        height=h*.0015
        slab(u,v,w,d,height,'D5CDAA',.018)
        slab(u,v,w*.76,d*.69,.0017,'687A82',.018+height)
    for u,v,w,d,h,_,solar in CARGO_HALLS:
        height=h*.00124
        slab(u,v,w,d,height,'BEC0AF',.018)
        if solar: slab(u,v,w*.76,d*.76,.0018,'53697A',.018+height)
    for u,v,w,d,h in LANDSIDE_SHEDS:
        slab(u,v,w,d,h*.00108,'CECCB9',.018)
    for i,j,u,v in TANKS:
        a,b,_=point(u,v,0)
        radius=.012 if i<3 and j<2 else .010
        tube((a,b,top+.018),(a,b,top+.018+1.71*radius),radius,'D6D3B9',7)
    a,b,w,d,h=B_FREIGHT
    slab(a,b,w,d,.025,'D5C8AC',.018)
    for v in (b,b-92,b+91):
        slab(a,v,75,62,.003,'687B85',.043)
    for u,w in ((-829,206),(-600,207),(-272,186),(-60,199)):
        slab(u,-1212,w,171,.002,'5B7184',.018)
    for k in range(9):
        slab(1910+145*k,-1259,140,80,.0018,'5D747C',.018)
    for u,v,w,d,_ in T2_LOTS+TOWER_LOTS:
        slab(u,v,w,d,.0019,'887E6D',.018)
    ink([(a,b) for a,b,h in RAMP],26,'B6A174',.0215)
    ink([bridge_point(i)[:2] for i in range(4)],33,'CFBC94')
    for i in range(4):
        slab(*bridge_point(i)[:2],17,14,.018,'877C67')


    # The viewer's location is the only polished brass pin.
    u,v,_=point(TX,TY,0)
    slab(TX+56,TY,73,37,.033,'ACAC9E',.018)
    tube((u,v,top+.018),(u,v,top+.083),.0051,'metal:D5A250',8)
    tube((u,v,top+.080),(u,v,top+.093),.012,'metal:E4BB72',8)
    tube((u,v,top+.093),(u,v,top+.098),.006,'F1D798',8)
    # Inlaid scale ticks denote 250 m. No text or glowing screen.
    for i in range(9):
        _pad(x+.526+i*250*f,y+.774,top+.0015,.0028,.025 if not i%2 else .017,'CCB679')
    _pad(x+1.036,y+.759,top+.0015,1.023,.0032,'DCC791')
    for j in (-1,1):
        _pad(x+j*1.45,y-.166,top+.0015,.003,.571,'526065')
        for i in range(7):
            _pad(x+j*1.45,y-.45+i*.094,top+.0018,.014,.002,'887C61')


    # A thin cover, with a recessed luminous strip and four brass spacers.
    _frame(x,y,3.357,1.803,z+.88,.018,.012,'light:A58B59')
    for a in (-1,1):
        for b in (-1,1):
            tube((x+1.635*a,y+.846*b,z+.88),(x+1.635*a,y+.846*b,z+1.022),
                 .014,'metal:B7A270',8)
    box((x,y,z+1.032),(3.357,1.798,.022),'glass:A6CDCC')
    block(x-1.704,y-.928,x+1.704,y+.928,z)


def _gallery():
    batch('island.atc.gallery',118)
    _gallery_trim()
    _model_table()
    # The octagonal shelf is 4.681 m from each long axis. Use rectangular
    # strips inside the four mitres. The collision solver adds a 25 cm disc.
    h=4.66
    walk(TX-h,TY-h,TX+h,TY+h,DECK)
    for s in (-1,1):
        for t in (-1,1):
            for j in range(6):
                a=3.34+j*.22
                b=4.46-j*.22
                lo,hi=sorted((TX+s*a,TX+s*h))
                low,high=sorted((TY+t*b,TY+t*h))
                block(lo,low,hi,high,DECK)
    spot('tower','塔台观景',TX,TY+3.07,DECK,0,-6.)


def tower():
    """A separate gallery destination. No change to the terminal's route."""
    kit.world['towerOrigin']=[TX,TY,DECK]
    airfield,links=[],[]
    for i,(x,y,length) in enumerate(STRIPS):
        main,feed,active,right_angles,exits,leadouts=_taxi_plan(x-length*.5,x+length*.5,bool(i))
        airfield.append([[x,y,length,main],[list(right_angles),[list(v) for v in exits]]])
        links.append([active,feed,list(leadouts)])
    kit.world['airfield']=airfield
    kit.world['taxiLinks']=links
    # The visitor map uses the same coastlines and building footprints as
    # both the playable islands and the smaller model inside the tower.
    kit.world['siteMap']={
        'shore':[[p for p,_ in borders(edge)] for edge in ISLANDS],
        'channel':CHANNEL,'links':LINKS,
        'causeway':[p[:2] for p in reversed(RAMP)]+[bridge_point(j)[:2] for j in range(1,7)],
        't2':[p[:4] for p in T2_HALLS],
        'sheds':[p[:4] for p in CARGO_HALLS+LANDSIDE_SHEDS],
    }
    previous=kit.cur
    _outer_columns()
    _head()
    _office()
    _forecourt()
    _gallery()
    kit.cur=previous
