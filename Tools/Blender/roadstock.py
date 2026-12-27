"""KIX road vehicles. Local +u forward, +v left; all dimensions in metres.

The airline plan References/04_Station/ANA_Domestic/04_ana_11.png shows the
bus then taxi lanes looking out of T1. Check against the current airport and
operator maps, not the historical floor-guide PDF:
https://www.kansai-airport.or.jp/en/map
https://www.ana.co.jp/ja/jp/guide/prepare/airport-guide/domestic/kix/
https://www.kansai-airport.or.jp/access/from-airport/taxi
https://www.kate.co.jp/kix_busstop/
https://www.kansai-airport.or.jp/access/to-airport/pickup-dropoff
https://www.kansai-airports.co.jp/news/j-260710-pressrelease-pickupdropoff-gate/

The 18 July 2026 pickup layout predates the 13 August visit. Coordinates,
vehicle mix, stop occupancy and service examples are reconstructed. They do
not specify a dispatch on the visit date. The gate plan shows the five
crossings. The two terminal-facing ranks and through lanes point towards
the south (+X); the drawing does not establish the exact lane centrelines.
See roadstock_auto, roadstock_coach and roadstock_nankai for photo sources.
"""
from contextlib import contextmanager
from math import cos, sin, pi, dist

import kit
from kit import quad, tri

RUBBER='222629'
SEAL='202931'
TRIM='metal:5a686f'
RIM='metal:adb5b5'
LENS='metal:d7e5e7'
# The windows are single sheets. Only prisms with two boundary hits take
# glass:solid: (half the optical depth on each face in Terminal.metal).
PANE='glass:637e86'
GASKET='151e23'


def build():
    """Add viewpoints after the original camera shortcuts. No new walk surfaces."""
    from station import F
    from pickup import PAVING
    kit.spot('carsBusView','2F · 机场巴士眺望',10.48,-50.39,F,74,-20)
    kit.spot('carsTaxiView','2F · 出租车眺望',-61.08,-63.42,F,72,-21)
    kit.spot('carsPickup','1F · 迎客区楼梯口',-34.65,-69.15,PAVING,114,-7)


def _frame(x,y,angle,road):
    c,s=cos(angle),sin(angle)
    def p(u,v,z):return x+u*c-v*s,y+u*s+v*c,road+z
    p.angle=angle
    p.normal=lambda u,v:(u*c-v*s,u*s+v*c)
    return p


def _strip(a,b,mat,loop=False,smooth=False):
    """Share vertices on each curved ribbon but preserve creases at its rims."""
    n=len(a)
    assert n==len(b)
    faces=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n if loop else n-1)]
    kit.cur.add(a+b,faces,mat,len(faces) if smooth else 0)


def _roll(rows,mat):
    n=len(rows[0])
    faces=[(i,i+1,n+i+1,n+i) for i in range(n*(len(rows)-1)) if (i+1)%n]
    kit.cur.add([v for row in rows for v in row],faces,mat,len(faces))


def _belt(p,side,points,color):
    for (a,h,v,r),(b,z,t,w) in zip(points,points[1:]):
        quad(p(a,side*v,h),p(b,side*t,z),p(b,side*t,z+w),p(a,side*v,h+r),color)


def _pane(a,b,c,d,corner=.048,glass=PANE):
    """Eight-edge window, with a ceramic frit replacing glass in the margin."""
    def at(u,v):
        return tuple((1-v)*(x+(y-x)*u)+v*(w+(z-w)*u) for x,y,z,w in zip(a,b,c,d))
    width=.5*(dist(a,b)+dist(c,d))
    height=.5*(c[2]+d[2]-a[2]-b[2])
    x,y=min(.08,.014/width),min(.08,.016/height)
    r,t=min(.20,corner/width),min(.24,corner/height)
    pts=[at(u,v) for u,v in ((x+r,y),(1-x-r,y),(1-x,y+t),(1-x,1-y-t),
                             (1-x-r,1-y),(x+r,1-y),(x,1-y-t),(x,y+t))]
    faces=[]
    for i in range(4):
        faces.extend(((i,(i+1)%4,5+i*2,4+i*2),(i,4+i*2,4+(i*2-1)%8)))
    kit.cur.add([a,b,c,d]+pts,faces,GASKET)
    kit.cur.add(pts+[at(.5,.5)],[(i,(i+1)%8,8) for i in range(8)],glass,8)


def _squab(p,u,v,bottom,shoulder,top,tint='353b3f',head='444e52'):
    """Raked seat back and rounded restraint, linked by the inset neck."""
    def ring(x,z,a,b,rise=0):
        return [p(x+i*a,v+j*b,z+(rise if abs(j)<1 else 0)) for i,j in
                ((-1,-.73),(-.60,-1),(.50,-1),(1,-.73),(1,.73),(.50,1),(-.60,1),(-1,.73))]
    for a,b,col in ((ring(u+.064,bottom,.083,.235),
                     ring(u-.028,shoulder,.061,.202,.035),tint),
                    (ring(u-.040,shoulder+.012,.051,.132),
                     ring(u-.064,top-.021,.057,.119,.021),head)):
        _strip(a,b,col,True,True)
        kit.cur.add(b,[(0,1,2,3),(0,3,4,7),(4,5,6,7)],col)


@contextmanager
def close_mesh(distance):
    """Attach close opaque fittings to every placement of this parent body."""
    parent=kit.cur
    name='cars.detail.'+parent.name.removeprefix('station.road.').removeprefix('cars.')
    assert not hasattr(parent,'fittings')
    parent.fittings=(name,distance)
    kit.prototype(name)
    try:
        yield
    finally:
        kit.cur=parent


def _skirt(p,axles,rear,front,side,w,z,color,coach=False,*,r=None,base=None,curve=None):
    """Form real open arches. The back of the well is inboard of the tread."""
    if r is None:r=.502 if coach else .324
    bottom=base if base is not None else (.222 if coach else .158)
    R,lip,n=(r+.056,.036,12) if coach else (r+.038,.024,10)
    axle=r*cos(pi/(24 if coach else 20))
    assert axle+R+lip<z
    def at(u,h,d=0):return p(u,side*((curve(h) if curve else w)+d),h)
    def panel(a,b):
        if curve:
            rows=[[at(v,h) for v in (a,b)] for h in (bottom,axle,(z+axle)*.5,z)]
            _roll(rows,color)
        else:
            quad(at(a,bottom),at(b,bottom),at(b,z),at(a,z),color)
    prev=rear
    for x in axles:
        assert x-R-lip>prev and x+R+lip<front
        panel(prev,x-R-lip)
        def arch(q):
            return [(x-q,bottom)]+[(x-q*cos(i*pi/n),axle+q*sin(i*pi/n))
                                    for i in range(n+1)]+[(x+q,bottom)]
        mouth,edge=arch(R),arch(R+lip)
        outer=[at(u,h,.009 if coach else .006) for u,h in mouth]
        skin=[at(u,h) for u,h in edge]
        _strip(outer,skin,color,smooth=True)
        inner=[p(u,side*(w-(.43 if coach else .319)),h) for u,h in mouth]
        _strip(inner,outer,'303336')
        kit.cur.add(inner,[tuple(range(len(inner)))],'1d2123')
        cap=[at(u,z) for u,h in edge[1:-1]]
        if curve:
            _roll((skin[1:-1],[at(u,(h+z)*.5) for u,h in edge[1:-1]],cap),color)
        else:
            _strip(skin[1:-1],cap,color)
        prev=x+R+lip
    panel(prev,front)


def _tyres(p,axles,coach,style,*,radius=None,faces=None,width=None,dual=(0,)):
    """Loaded tyre outline. Two bottom vertices form a finite contact patch.

    The section width and track are independent of the body width. Front
    and rear hub offsets are keyed separately where a coach has twin rears.
    """
    r=radius or (.502 if coach else .323)
    n=24 if coach else 20
    z=r*cos(pi/n)
    sw=width or (.278 if coach else .205)
    if faces is None:faces=(1.217 if coach else .867,)*len(axles)
    if not hasattr(kit.cur,'axles'):kit.cur.axles=[]
    assert len(axles)==len(faces)
    for index,(u,face) in enumerate(zip(axles,faces)):
        for side in (-1,1):
            def ring(v,q,count=n):
                return [p(u+q*r*cos(a),side*(face+v*sw),z+q*r*sin(a))
                        for a in ((2*i+1)*pi/count for i in range(count))]
            # A dark inner cap is visible through the lower arch opening.
            inner=ring(-.88,1.)
            edge=ring(-.13,1.)
            shoulder=ring(-.021,.928)
            _strip(inner,edge,RUBBER,True,True)
            kit.cur.add(inner,[tuple(reversed(range(n)))],'191c1e')
            _strip(edge,shoulder,'34383a',True,True)
            hub=ring(.0,.577,n//2)
            wall=[]
            for j in range(n//2):
                k=(j+1)%(n//2)
                wall.extend(((2*j,2*j+1,n+j),(2*j+1,2*k,n+k,n+j)))
            kit.cur.add(shoulder+hub,wall,'272c2f',len(wall))
            if coach:
                inside=ring(-.26,.542,n//2)
                _strip(hub,inside,TRIM,True,True)
                kit.cur.add(inside,[tuple(range(len(inside)))],'171c1f')
            else:
                kit.cur.add(hub,[tuple(range(len(hub)))],'metal:647176')
            if coach and index in dual:
                # The inner tyre is largely hidden. Keep its footprint and
                # the separation from the outer tread, not a solid axle bar.
                second=ring(-1.09,1.)
                _strip(second,ring(-1.85,1.),'1b1e20',True,True)
                kit.cur.add(second,[tuple(range(n))],'212426')
        profile=(style,r,face,coach and index in dual)
        kit.cur.axles.append((profile,p(u,0,z),round(p.angle%pi,7)))


def _alloys(profile):
    """Two outward-facing hub dishes, instanced per axle at short range."""
    style,r,face,rear=profile
    coach=style==2
    spokes={0:5,1:7,2:10,3:10,4:12,5:8,6:6}[style]
    for s in (-1,1):
        def v(a,q,t):return r*q*cos(a),s*(face+t*r),r*q*sin(a)
        def ring(n,q,t):return [v(2*pi*i/n,q,t) for i in range(n)]
        edge=ring(20,.621,.008)
        rim=ring(20,.558,.030)
        throat=ring(20,.512,-.063 if coach and rear else .010)
        _strip(edge,rim,RIM,True,True)
        _strip(rim,throat,'metal:707d82',True,True)
        if coach:
            # Citaro G and high-deck coaches have dished commercial
            # steel wheels with ten cooling holes, not passenger alloys.
            # The inboard rear dish reveals a dark half-shaft cover.
            t=-.063 if rear else .010
            h=-.052 if rear else .053
            for i in range(10):
                a=(2*i+1)*pi/10
                b=pi/10
                outline=[v(a+y*b,q,t+(h-t)*k) for q,y,k in
                         ((.512,0,0),(.512,1,0),(.400,1,.5),(.285,1,1),
                          (.285,0,1),(.285,-1,1),(.400,-1,.5),(.512,-1,0))]
                hole=[(r*(.407*cos(a)+.071*cos(a+j*pi/4)),
                       s*(face+r*(.5*(t+h)-.011*cos(j*pi/4))),
                       r*(.407*sin(a)+.071*sin(a+j*pi/4))) for j in range(8)]
                _strip(outline,hole,'metal:c2cacb',True,True)
            _strip(ring(20,.285,h),ring(20,.183,h+.018),RIM,True,True)
            _strip(ring(20,.183,h+.018),ring(20,.167,h+.028),TRIM,True,True)
            kit.cur.add(ring(20,.167,h+.028),[tuple(range(20))],RUBBER if rear else RIM)
            for i in range(10):
                a=i*pi/5
                quad(v(a-.115,.209,h+.020),v(a+.115,.209,h+.020),
                     v(a+.090,.256,h+.022),v(a-.090,.256,h+.022),TRIM)
            continue
        center=.187
        h=.064
        for i in range(spokes):
            a=2*pi*i/spokes
            b=a+(.08 if style==0 else 0)
            t=(.364 if style in (4,6) else .211)*pi/spokes
            for k,mat in ((-1,'metal:828d93'),(1,'metal:d1d8d9')):
                quad(v(a,center,h),v(b,.548,.030),v(b+k*t,.548,.023),
                     v(a+2*k*t,center,h*.75),mat)
        _strip(ring(12,center,.017),ring(12,center*.86,h),RIM,True,True)
        kit.cur.add(ring(12,center*.86,h),[tuple(range(12))],RIM)
        for i in range(5):
            a=2*pi*i/5
            quad(v(a-.14,center*.43,h+.005),v(a+.14,center*.43,h+.005),
                 v(a+.09,center*.71,h+.005),v(a-.09,center*.71,h+.005),'3b4347')


def details(first=0):
    """Expand close parts only. Wheels and contact outlines stay in the base."""
    hubs={}
    for name,offset,_ in kit._instances[first:]:
        m=kit._meshes[name]
        if hasattr(m,'fittings'):
            key,far=m.fittings
            kit.duplicate(key,offset,far)
        for style,loc,angle in getattr(m,'axles',()):
            hubs.setdefault((style,angle),[]).append(kit.add(loc,offset))
    for (profile,angle),places in hubs.items():
        style,r,v,rear=profile
        key=f'cars.wheel.{style}.{round(10000*r)}.{round(10000*v)}.{int(rear)}.{round(angle*1e6)}'
        if key not in kit._meshes:
            kit.prototype(key)
            _alloys(profile)
            if angle:
                c,s=cos(angle),sin(angle)
                kit.cur.v=[(x*c-y*s,x*s+y*c,z) for x,y,z in kit.cur.v]
        for position in places:kit.duplicate(key,position,42 if style==2 else 29)


def place_car(x,y,angle,road,model,paint,*,hire=False,far=108):
    """Never rotate a GLB placement. Generate each vehicle/heading just once."""
    import roadstock_auto
    kind='hire' if hire else 'civil'
    tone=paint.split(':')[-1]
    name=f'cars.car.{kind}.{model}.{tone}.{round(angle*1e6)}'
    if name not in kit._meshes:
        kit.prototype(name)
        roadstock_auto.build(_frame(0,0,angle,0),model,paint,hire)
    kit.duplicate(name,(x,y,road),far)


def taxi(x,y,model):
    from underpass import ROAD
    paint='171c23' if model>=5 else '171e30' if model==3 else '17212b'
    place_car(x,y,0.,ROAD,model,paint,hire=True,far=138)


def _rank(road):
    """Ordinary taxi stand 5, beyond the passenger stair and accessible bay.

    https://taxiboard.jp/core/kanku.html
    https://img.youtube.com/vi/z-74c5RKNaw/maxresdefault.jpg
    A December 2026 frame looking north shows the queue to the left of
    the flag and red displays on the passenger side. It establishes the
    arrangement only. Vehicle order, the particular vacancy messages and
    the registered centreline positions in August are inferred.
    """
    from roadstock_auto import FLEET
    meter='cars.detail.taxi.vacant'
    kit.prototype(meter)
    kit.box((0.,0.,.057),(.067,.226,.114),'222729',caps=(False,True))
    kit.sign((.036,0.,.057),.203,.095,(1,0),'cars_lcd_vacant')
    for x,model in ((-49.07,4),(-43.37,0),(-37.83,3),(-32.42,0)):
        taxi(x,-56.66,model)
        u,_,z=FLEET[model].side[-1]
        # The lower face rests on the near dashboard in _cockpit().
        kit.duplicate(meter,(x+u-.318,-56.66+.439,road+z-.0275),32)


def parking(bays):
    """Twelve ordinary spaces; both adjacent blue spaces remain usable.

    The slope of the spaces and +X approach come from underpass.bays().
    July site photos: https://travel.watch.impress.co.jp/docs/news/2124329.html
    Backing in, the mix of pearl, silver and dark cars and the particular
    spaces occupied are visual estimates. The angle is in the street plane.
    """
    from underpass import ROAD
    ordinary=sorted((x,y,a) for x,y,a,accessible in bays if not accessible)
    assert len(ordinary)==66, 'Recheck pickup positions if the lane arrangement changes'
    first=len(kit._instances)
    for i,model,color in ((2,2,'758b95'),(11,1,'b4bbb8'),(18,4,'e1e1dc'),
                          (23,0,'4e5d68'),(25,1,'344c60'),(26,4,'e1e1dc'),
                          (29,2,'e7e1d4'),(36,1,'e7e9e4'),(38,0,'4e5d68'),
                          (45,4,'e1e1dc'),(56,2,'758b95'),(62,1,'b4bbb8')):
        x,y,yaw=ordinary[i]
        place_car(x,y,yaw-pi/2,ROAD,model,color)
    details(first)


def vehicles():
    """T1 bus bays, island taxi queue and passing taxis.

    The five pedestrian crossings lead to the pickup island. Keep the
    through taxi lanes on either side of the elevated deck supports clear
    at the stop lines. General pickups use the signed 68-space aisle.
    https://www.kansai-airport.or.jp/faq/216
    https://www.narakotsu.co.jp/language/en/limousine/kix-nara.php
    https://www.kate.co.jp/timetable/detail/WK
    """
    from underpass import ROAD
    import roadstock_coach as coach
    first=len(kit._instances)
    # Pre-arranged vehicles at the north and south ends, as in the airport
    # taxi map. Actual vehicle numbers and loads are not known.
    _rank(ROAD)
    for y,row in ((-56.66,((-87.,6),(29.37,4),(35.,3),(77.2,5))),
                  (-59.86,((-70.,0),(-17.7,5),(43.,4),(110.,3))),
                  (-64.92,((-45.,3),(26.,6),(82.,4)))):
        for x,model in row:taxi(x,y,model)
    # Align front stepwells with bays 9, 8, 5 and 3. The two centre
    # vehicles carry station-atlas panels, the others carry direct film.
    for x,route in ((-82,'nara'),(-28,'kyoto'),(28,'osaka'),(72,'wakayama')):
        centre=abs(x)==28
        coach.build(x if centre else x+coach.T1_ADVANCE,-45.17,0.,ROAD,
                    'e8e9e4' if route=='nara' else coach.BLUE,t1=centre,route=route)
    _dropoff()
    details(first)


def _dropoff():
    """Terminal 1 departures. Use the through deck, not the island paving.

    https://www.kansai-airport.or.jp/access/to-airport/bus
    References/04_Station/ANA_International/01_jalt_47.png shows the
    main 4F frontage. The nearest lane carries taxis and coach arrivals,
    the outer shoulder follows the existing forecourt.curb() island.
    Service mix, exact curb positions and spacings are inferred.
    """
    import roadstock_coach
    surface=-.035  # exterior._forecourt, only the flat centre portion
    roadstock_coach.build(-21.6,-38.603,0.,surface,'3b5690',route='kix')
    for x,model in ((-88,0),(98,3),(80,4)):
        place_car(x,-38.47,0.,surface,model,'171e30' if model==3 else '17212b',hire=True,far=128)
    for x,y,model,tone in (
            (-44,-41.939,1,'b6c1c3'),(25,-46.713,4,'435865'),(107,-51.283,2,'758b95'),
            (-83,-65.659,2,'758b95'),(-11,-65.659,0,'e7e9e4'),(56,-65.659,1,'b6c1c3')):
        place_car(x,y,0.,surface,model,tone,far=154)


def bus_court():
    """T2 domestic and international kerbs. No extra collision or walk plane.

    The shuttle and limousine lanes are distinct on the operator's diagram:
    https://www.kate.co.jp/kix_busstop/img/new_img_kix04.gif
    https://www.kansai-airport.or.jp/faq/10556
    https://www.nankaibus.jp/airport/kanku_02/
    The domestic drop-off (B) and the international arrivals pickup (E)
    are separate. The other return stop at C/D remains clear. The centres
    fit the modelled kerbs and do not specify scheduled bus positions.
    """
    from station import G
    import roadstock_nankai, roadstock_coach
    current=kit.cur
    first=len(kit._instances)
    road=G+.10
    # Both opened shuttles sit 1.6 m from their platform edge, as at
    # Aeroplaza. Door thresholds are 0.336 m from the kerb in this model.
    roadstock_nankai.build(741.4,-969,-pi/2,road,boarding=True)
    roadstock_nankai.build(601.6,-935.972,pi/2,road,boarding=True,returning=True)
    for y,route in ((-897,'osaka'),(-875,'kyoto')):
        roadstock_coach.build(741,y,-pi/2,road,'3b5690',route=route)
    roadstock_coach.build(667,-1013,pi,road,'3b5690',route='kix')
    details(first)
    kit.cur=current


def shuttle(x,y,angle,road):
    """Aeroplaza vehicle, left doors, no changes to its platform geometry."""
    import roadstock_nankai
    current=kit.cur
    first=len(kit._instances)
    roadstock_nankai.build(x,y,angle,road,boarding=True)
    details(first)
    kit.cur=current
