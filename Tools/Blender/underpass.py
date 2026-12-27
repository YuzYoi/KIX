"""Ground below the station apron, viewed from the paired bridges.

Kansai Airports, 18 July 2026. The 68 berths, two accessible spaces, gate
ends and direction of travel follow the station-side route in the plan.
https://www.kansai-airports.co.jp/news/j-260710-pressrelease-pickupdropoff-gate/
https://travel.watch.impress.co.jp/docs/news/2124329.html
ABC and Mainichi July works photos: apron, drains and low planted divider.
https://www.asahi.co.jp/webnews/pages/abc_61506.html
https://home.kingsoft.jp/news/news/mainichi/20260706k0000m020275000c.html
GSI Vector z16/57388/26083 and the 14.4 m grid constrain the station wall.
Exact bay pitch, angle, street furniture and materials are model estimates.
"""
from math import sin, cos, pi, sqrt

from kit import batch, box, duplicate, prototype, quad, tri, tube
from station import CX, G
from station_grid import BAY, BROW, CURB_PIER_Y, FRONT


ROAD = G+.300
EDGE = -70.379
HEAD = EDGE-.18
TAIL = HEAD-5.88
ANGLE = pi/6
SHIFT = (HEAD-TAIL)/sqrt(3)
PITCH = 3.24
RUNS = ((6.45,16), (65.7,12), (111.25,5))
PRIORITY = 2.80
WIDTH = 3.9
WHITE = 'dbdbcf'
PIERS = (7.8,64.2,79.8,122.4)
BASE = 'station.underpass.'
NOBASE = (False,True)


# References in station.garden and island._verge. The 2026 operator plan
# and the KATE pavement photographs show the *continuous* passenger apron
# in these two former planting strips. Preserve the station-side planting
# and the breaks between pickup bays in divider() and trees() below.
# https://www.kate.co.jp/kix_busstop/
SOIL=G+.485
BUS_BEDS=()
BUS_TREES=()


def bays():
    """Vehicle box centres, yaw CCW from Blender -Y and assistance flag."""
    def row(edge_x, blue):
        return edge_x+SHIFT/2, (HEAD+TAIL)/2, ANGLE, blue
    regular = sorted(side*(start+PITCH*(k+.5)) for side in (-1,1)
                     for start,count in RUNS for k in range(count))
    return tuple(row(x,False) for x in regular)+tuple(row(x,True) for x in (-PRIORITY,PRIORITY))


def strip(a,b,c,d,h,mat):
    z = ROAD+h
    quad((a,c,z),(b,c,z),(b,d,z),(a,d,z),mat)


def avenue():
    """The bypass, two drainage shoulders and the lighter pull-off apron."""
    batch(BASE+'grade',740)
    def pave(a,b,c):
        strip(-196,196,a,b,0,c)
    pave(FRONT,-92.69,'797d7a')
    pave(-92.69,-92.35,'898b85')
    pave(-92.35,-85.24,'696b68')
    pave(-85.24,-82.97,'818480')
    pave(-82.97,-82.36,'a4a49a')
    # Fresh darker patches at the two pairs of barrier foundations.
    for a,b,c in ((-196,-146,'707575'),(-146,-137,'4c5254'),(-137,145,'898a85'),
                  (145,154,'4f5454'),(154,196,'707575')):
        strip(a,b,-82.36,TAIL,0,c)
        strip(a,b,TAIL,HEAD,0,'828580' if a==-137 else c)
    # Continuous joint to the new pickup frontage (curb_paving.PARK).
    pave(HEAD,EDGE,'676e6c')
    # Meet the existing bus-island nosing and follow the approach road
    # outward, away from the piers of the elevated terminal loop.
    for s in (-1,1):
        p=(s*196,FRONT,ROAD)
        q=(s*242,EDGE,ROAD)
        r=(s*196,EDGE,ROAD)
        tri(p,q if s>0 else r,r if s>0 else q,'646967')
        low=(p[0],p[1],G)
        end=(q[0],q[1],G)
        edge=(low,end,q,p) if s>0 else (end,low,p,q)
        quad(*edge,'5d6463')
    quad((-196,FRONT,G),(196,FRONT,G),(196,FRONT,ROAD),(-196,FRONT,ROAD),'616866')
    batch(BASE+'paint',208)
    for k in range(-14,15):
        x=13.14*k
        strip(x-3.12,x+3.12,-88.89,-88.73,.015,WHITE)
    for k in range(-47,48):
        x=3.94*k
        strip(x-1,x+1,-92.04,-91.87,.015,WHITE)
    for a,b in ((-190,-161),(-134,134),(163,191)):
        strip(a,b,-85.48,-85.36,.016,WHITE)
    def arrow(x,y):
        strip(x-2.26,x+.74,y-.135,y+.135,.015,WHITE)
        tri((x+.74,y-.52,ROAD+.015),(x+2.41,y,ROAD+.015),
            (x+.74,y+.52,ROAD+.015),WHITE)
    for k in range(-4,5):
        arrow(41.6*k+9,-90.44)
        arrow(41.6*k-9,-87.12)
    for k in range(-3,4):
        arrow(36*k+5.6,-79.46)
    for s in (-1,1):
        for t in (1.2,5.9):
            arrow(s*164.4,t-80.98)


def parking():
    # Positive X traffic. The parallel skew keeps the centre clear even
    # alongside the two wider, blue bays. There are no raised wheel stops.
    batch(BASE+'bays',185)
    def paint(a,b,c,d,h=.015,tint=WHITE):
        def point(x,t):
            return x+t*SHIFT,HEAD+(TAIL-HEAD)*t,ROAD+h
        quad(point(a,d),point(b,d),point(b,c),point(a,c),tint)
    def border(a,pitch,n):
        for k in range(n+1):
            u=a+k*pitch
            paint(u-.063,u+.063,0,1)
        for k in range(n):
            u=a+k*pitch
            paint(u+.063,u+pitch-.063,0,.022)
            for v in (u+.063,u+pitch-.48):
                paint(v,v+.417,.978,1.)
    for s in (-1,1):
        for a,n in RUNS:
            border(a if s>0 else -a-n*PITCH,PITCH,n)
        u=PRIORITY*s
        border(u-WIDTH/2,WIDTH,1)
        paint(u-WIDTH/2+.063,u+WIDTH/2-.063,.022,.978,.009,'296fa9')
    # Hatching on the shared access aisle.
    for i in range(8):
        paint(-.787,.787,.041+i*.125,.072+i*.125)
    batch(BASE+'access',122)
    for x,y,theta,assistance in bays():
        if not assistance:
            continue
        def pt(u,v):
            return (x+u*cos(theta)-v*sin(theta),y+u*sin(theta)+v*cos(theta),ROAD+.023)
        def polar(r,i):
            a=(118+i*15)*pi/180
            return pt(-.244+r*cos(a),-.218+r*sin(a))
        for i in range(14):
            quad(polar(.452,i),polar(.605,i),polar(.605,i+1),polar(.452,i+1),WHITE)
        def head(j):
            return pt(-.265+.191*cos(j*pi/6),.771+.191*sin(j*pi/6))
        for i in range(12):
            tri(pt(-.265,.771),head(i),head(i+1),WHITE)
        # Miter the pictogram at the knee and foot to keep the triangles
        # edge-connected. Layering white strokes here causes far-view shimmer.
        strokes=[((-.351,.557),(-.224,.557)),((-.313,.334),(-.182,.334)),
                 ((-.292,.214),(-.159,.214)),((-.236,-.127),(-.126,.034)),
                 ((.351,-.127),(.449,.034)),((.631,-.681),(.704,-.522)),
                 ((.978,-.568),(.926,-.449))]
        for (a,b),(c,d) in zip(strokes,strokes[1:]):
            quad(pt(*a),pt(*c),pt(*d),pt(*b),WHITE)
        quad(pt(-.182,.334),pt(-.159,.214),pt(.328,.214),pt(.328,.334),WHITE)


def frontage():
    """Piers, shadowed recesses and cladding under the station sill."""
    name=BASE+'front'
    batch(name,221)
    z=ROAD+.16
    x=7.2
    # Cast strip and sill. No internal end faces between the 18 repeats.
    quad((0,-94.21,ROAD),(0,-94.21,z),(14.4,-94.21,z),(14.4,-94.21,ROAD),'999f9e')
    strip(0,14.4,FRONT,-94.21,.16,'888e8c')
    def panel(a,b,l,h,mat,y=-95.92):
        quad((a,y,z+l),(a,y,z+h),(b,y,z+h),(b,y,z+l),mat)
    panel(0,14.4,0,.58,'747a7a')
    panel(0,14.4,.58,3.58,'303d43')
    panel(0,14.4,3.58,5.57,'606b6f')
    for a in (.04,1.48,2.92,4.36,5.8,7.24,8.68,10.12,11.56,13.0):
        panel(a,a+1.36,3.622,5.54,'929c9e',-95.898)
    for a in (2.25,9.56):
        for i in range(6):
            h=.77+i*.427
            panel(a,a+2.59,h,h+.09,'50595b',-95.88)
    for a in (1.72,5.27,9.12,12.67):
        panel(a,a+.11,.58,3.58,'797f7f',-95.87)
    # Bridge spacing, not a second pillar on the actual railroad platforms.
    for a,b,d,mat in ((0,.415,1.169,'929894'),(.415,.47,1.19,'717c7d'),
                      (.47,4.89,.979,'wall:a7acae'),(4.89,5.,1.096,'697476'),
                      (5.,5.57,1.143,'b2b8b9')):
        box((x,-95.086,z+.5*(a+b)),(d,d,b-a),mat,caps=(False,b<5.))
    for i in range(-9,9):
        if i:duplicate(name,(14.4*i,0,0),221)


def collar(x):
    """A ring with exactly the pier's facets at its inside edge."""
    main=abs(x)<8
    y,n,h=(BROW-.22,16,.064) if main else (BROW-.20,12,.188)
    def p(i,r,d):
        a=(i*2*pi)/n
        return (x-r*cos(a),y-r*sin(a),ROAD+d)
    for i in range(n):
        a,b=p(i,.793,h),p(i+1,.793,h)
        quad(p(i,.806,0),p(i+1,.806,0),b,a,'929893')
        quad(a,b,p(i+1,.563,h),p(i,.563,h),'b0b4b0')


def divider():
    from streetside import hedge, growth
    batch(BASE+'median',225)
    for x in PIERS:
        for s in (-1,1):collar(s*x)
    beds=[]
    def planted(a,b,y,r):
        box(((a+b)*.5,y,ROAD+.063),(b-a,2*r,.126),'939994',caps=NOBASE)
        strip(a+.123,b-.123,y-r+.092,y+r-.092,.132,'63594b')
        bed=(a+.177,b-.177,y,ROAD+.132,r-.152,.622)
        hedge(*bed,round(a*151))
        beds.append(bed)
    for a,b in ((-126.65,-84.6),(-84.22,-41.23),(-40.78,-12.1),
                (-11.82,31.4),(32.09,70.54),(70.82,101.62),(102.16,128.99)):
        planted(a,b,-93.43,.698)
    limit=-155.2
    for x in sorted(s*t for s in (-1,1) for t in PIERS)+[159.45]:
        planted(limit,x-.934,-83.92,.992)
        limit=x+.934
    growth(BASE+'frontLeaves',beds[:7],1,65)
    growth(BASE+'medianLeaves',beds[7:],0,63)
    # Repeated grated slot between the median kerb and the access lane.
    batch(BASE+'drain',91)
    for i in range(-17,18):
        x=8.24*i+.94
        strip(x-.575,x+.575,-82.854,-82.443,.012,'4d5654')
        for j in range(-5,6):
            strip(x+j*.097-.021,x+j*.097+.021,-82.83,-82.47,.022,'939995')
        for u in (-3.24,3.24):
            strip(x+u-.047,x+u+.047,-82.68,-82.612,.014,'59605b')


def controls():
    """Two gate islands at each end, based on the July installation photos."""
    name=BASE+'control'
    prototype(name)
    def post(x,y,w,d,h,z,mat,caps=NOBASE):
        box((x,y,ROAD+z+h*.5),(w,d,h),mat,caps=caps)
    post(0,0,6.36,.921,.151,0,'babcb7')
    for x in (-2.82,2.873):
        tube((x,0,ROAD+.151),(x,0,ROAD+.958),.091,'d5aa44',8,caps=NOBASE)
        tube((x,0,ROAD+.958),(x,0,ROAD+1.09),.091,'d2d4c1',8,caps=NOBASE)
    for x,h in ((-1.612,1.26),(1.465,1.08)):
        post(x,0,.666,.584,.138,.151,'687277')
        post(x,0,.565,.5,h,.289,'deddd5')
        post(x,0,.578,.511,.082,h+.289,'505f66')
    post(-1.612,.288,.402,.076,.48,.868,'283841')
    post(-1.604,.341,.278,.03,.172,1.121,'627c80')
    post(-1.59,.349,.184,.046,.057,.959,'db9c42')
    # Barrier up. Give it a real post and a separate bearing.
    tube((1.7475,0,ROAD+1.169),(1.90,0,ROAD+1.169),.115,'626769',8,caps=NOBASE)
    for i in range(8):
        post(1.953,0,.106,.105,.41,1.063+i*.41,
             'e0ded2' if i%2 else 'bc5935',caps=(not i,i==7))
    post(-.222,-.16,.146,.146,2.,.151,'7d8481')
    post(-.222,-.16,.4,.323,.248,2.151,'626867')
    for y in (-81.717,-76.381):
        for x in (-141.5,149.5):
            duplicate(name,(x,y,0),192)


def trees():
    """Small broadleaf trees in the four breaks between the pickup bays."""
    import kit
    from streetside import crown
    gaps=[(u+n*PITCH+v)*.5 for (u,n),(v,_) in zip(RUNS,RUNS[1:])]
    for i,u in enumerate(sorted(side*k for k in gaps for side in (-1,1))):
        y=-72.525
        x=u+(HEAD-y)/sqrt(3)
        tag=BASE+'tree.'+str(i)
        batch(tag,138)
        box((x,y,ROAD+.094),(2.21,2.012,.188),'9c9e95',caps=NOBASE)
        strip(x-.983,x+.983,y-.901,y+.901,.196,'635948')
        h=ROAD+(3.67,3.68,3.54,3.79)[i]
        bend=(.069,-.082,.035,-.085)[i]
        for layer in (0,1):
            if layer:batch(tag+'.shoots',72)
            start=len(kit.cur.v)
            crown((0.,0.,0.),i+7,layer,((ROAD+.196-h)/.651,bend/.574))
            kit.cur.v[start:]=[(x+.574*u,y+.531*v,h+.651*w)
                               for u,v,w in kit.cur.v[start:]]


def pier_islands():
    """Round seats and low protective kerbs beneath the upper vehicle deck.

    https://plaza.rakuten.co.jp/worldspan/diary/202608120003/ shows the
    ring and kerb through the D/E opening. Nose lengths and lane tapers
    are fitted to the road, not measured from that single oblique view.
    """
    y=CURB_PIER_Y
    axes=[i*BAY for i in range(-9,10,2)]
    # Match the 14-sided columns in forecourt.curb. The low plinth rises
    # precisely from the 0.30 m street to the bearings 0.54 m above grade.
    name=BASE+'pierSeat'
    prototype(name)
    def ring(r,h,run=0.):
        loop=[]
        for j in range(14):
            a=j*pi/7
            x=r*cos(a)+(run if cos(a)>0 else -run)
            loop.append((x,r*sin(a),h))
        return loop
    prev=ring(.885,0,1.04)
    for r,h,run,mat in ((.874,.141,1.04,'838b8a'),(.849,.17,1.04,'b6bcb9'),
                        (.819,.17,0,'a5aaa7'),(.819,.218,0,'777e7e'),
                        (.791,.24,0,'969d9b'),(.735,.24,0,'bfc3bf')):
        top=ring(r,h,run)
        for k in range(14):
            quad(prev[k-1],prev[k],top[k],top[k-1],mat)
        prev=top
    for x in axes:
        duplicate(name,(x,y,ROAD),224)

    # Vehicles approach from -X. Give the upstream taper a longer white
    # chevron and leave clear the lane beside the stair landing.
    name=BASE+'pierGuide'
    prototype(name)
    def paint(a,b,c,d):
        quad(*((x,v,.028) for x,v in (a,b,c,d)),'dfdfcd')
    for side in (-1,1):
        start=.905*side
        edge=.987*side
        tail=side*.052
        if side>0:
            paint((-1.29,start),(1.29,start),(1.29,edge),(-1.29,edge))
        else:
            paint((-1.29,edge),(1.29,edge),(1.29,start),(-1.29,start))
        for sign,length in ((-1,5.78),(1,4.68)):
            a,b=(sign*1.29,start),(sign*length,0.)
            c,d=(sign*length,tail),(sign*1.29,edge)
            if sign==side:
                paint(a,b,c,d)
            else:
                paint(d,c,b,a)
        for x,w in ((2.18,.62),(3.16,.458),(4.14,.302)):
            a,b,c,d=(x,side*w),(x+.178,side*w),(x+w+.178,0.),(x+w,0.)
            if side>0:
                paint(d,c,b,a)
            else:
                paint(a,b,c,d)
    for x in axes:
        duplicate(name,(x,y,ROAD),189)

    # Splice the asphalt joint at each nose. The longitudinal dashed line
    # in station.streets is replaced only here; retain its outer cadence.
    batch(BASE+'pierSeam',188)
    joint=-55-2*3.74
    left=CX-195.5
    for x in axes:
        strip(left,x-1.926,joint-.0165,joint+.0165,.012,'60686c')
        left=x+1.926
    strip(left,CX+195.5,joint-.0165,joint+.0165,.012,'60686c')
    def dash(x):
        strip(x-2.96,x+2.96,joint-.0765,joint+.0765,.036,'d7d9d0')
    from curb_paving import CROSS
    for a,b in zip(axes,axes[1:]):
        x=(a+b)*.5
        if all(abs(x-t)>6.4 for t in CROSS):dash(x)
    for k in range(12,22):
        dash(k*12.062)
        dash(-k*12.062)


def bridge_feet():
    """Seat the six outer links behind the bus lane and keep their sleeves clear."""
    name=BASE+'busCollar'
    prototype(name)
    def ring(r,h):
        return [(r*cos(j*pi/6),r*sin(j*pi/6),h) for j in range(12)]
    low=ring(.802,0)
    for r,h,mat in ((.802,.153,'919796'),(.766,.184,'afb6af'),
                    (.653,.184,'b9c0bd'),(.653,.517,'metal:757f80'),
                    (.563,.517,'98a3a3')):
        hi=ring(r,h)
        for j in range(12):
            quad(low[j-1],low[j],hi[j],hi[j-1],mat)
        low=hi
    for s in (-1,1):
        for u in PIERS[1:]:
            duplicate(name,(s*u,-41.66,G+.537),187)


def build():
    avenue()
    parking()
    frontage()
    divider()
    controls()
    trees()
    pier_islands()
    bridge_feet()
