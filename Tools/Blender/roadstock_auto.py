"""Small vehicles and airport hires for the T1 forecourt.

Operator photographs. The airport division shows the large-window JPN TAXI
and Esquire together, then the swept Prius alpha, with blue AIRPORT beacons.
https://www.nihon-kotsu-taxi.jp/news/231219/
https://www.nihon-kotsu-taxi.jp/news/250711/
Queue, kerbside view and tail of the Prius wagon, section 3:
https://livejapan.com/ja/in-kansai/in-pref-osaka/in-kansai-airport/article-a2000335/

Tailgate and lamp profiles. Photo references for shape only, independent
of livery. Respectively Prius alpha, Corolla, Sienta, JPN TAXI and Esquire:
https://minkara.carview.co.jp/userid/2769481/car/2362339/4696324/note.aspx
https://car.motor-fan.jp/images/cars/1860/big_20191007204649000000.jpeg
https://pqsjapan.jp/used-car/order/toyota/sienta/101648
https://global.toyota/pages/news/images/2018/07/23/1330/005.jpg
https://minkara.carview.co.jp/userid/3590360/car/3515198/7598277/note.aspx
https://picture1.goo-net.com/070/0704700/J/0704700A30250907W00315.jpg

Exterior envelope, axle spacing and representative wheel sizes, in order:
https://toyota.jp/ucar/catalog/brand-TOYOTA/car-PRIUS_ALPHA/201105/10069162/
https://toyota.jp/ucar/catalog/brand-TOYOTA/car-COROLLA/202210/10145611/
https://toyota.jp/ucar/catalog/brand-TOYOTA/car-SIENTA/201809/10117744/
https://toyota.jp/pages/contents/jpntaxi/001_b_001/pdf/spec/jpntaxi_spec_202506.pdf
https://toyota.jp/ucar/catalog/brand-TOYOTA/car-ESQUIRE/201910/10124571/
https://toyota.jp/ucar/catalog/brand-TOYOTA/car-ALPHARD_HYBRID/202501/10155739/
https://toyota.jp/ucar/catalog/brand-TOYOTA/car-HIACE_WAGON/202502/10156505/
https://toyota.jp/pages/contents/alphard/004_p_001/pdf/alphard_spec_202509.pdf
https://toyota.jp/pages/contents/hiacewagon/005_p_014/4.0/pdf/spec/hiacewagon_equipment_list_202405.pdf

Pre-booked vans. The Osaka operator shows black Alphard HV and Hiace
exteriors, seat layouts and the rear loading sill on the airport page.
https://www.mk-group.co.jp/osaka/airport/model
https://www.mk-group.co.jp/assets/area/img/airport/251127osaka_kix.pdf
https://www.goo-net-exchange.com/usedcars/TOYOTA/ALPHARD/700054185530251107001/
The centreline sections, overhang split, shutlines, wheel/loading profile,
coatings, unnumbered plates and interiors are photo-informed approximations.
These are examples of the fleet, not identified vehicles or registration IDs.
"""
from math import pi, sin, cos, sqrt
from typing import NamedTuple

import kit
from kit import quad, tri, beam, box, sign
from roadstock import (_strip, _roll, _tyres, _skirt, _pane, _squab, close_mesh,
                       SEAL, RIM, LENS, TRIM, GASKET, PANE, RUBBER)


class Shape(NamedTuple):
    length: float
    width: float
    height: float
    span: float
    rear_track: float
    front_track: float
    tyre: float
    radius: float
    front_axle: float
    shoulder: float
    # One station per end of a pane or pillar: sill u, rail u and sill z.
    side: tuple


FLEET=(
    Shape(4.615,1.775,1.575,2.780,1.545,1.540,.205,.3262,1.337,.762,
          ((-2.021,-1.669,1.074),(-1.843,-1.477,1.073),(-1.191,-1.079,1.019),
           (-1.142,-1.012,1.015),(-.175,-.257,.944),(-.077,-.150,.939),
           (.858,.417,.900),(.931,.465,.898),(1.271,.547,.888),(1.342,.614,.887))),
    Shape(4.495,1.745,1.435,2.640,1.520,1.530,.195,.3163,1.313,.738,
          ((-1.703,-1.078,1.014),(-1.461,-.942,1.002),(-1.039,-.812,.971),
           (-.990,-.765,.968),(-.189,-.226,.936),(-.095,-.128,.932),
           (1.087,.444,.886),(1.176,.519,.883))),
    Shape(4.260,1.695,1.675,2.750,1.480,1.480,.185,.3037,1.317,.785,
          ((-1.884,-1.728,1.045),(-1.703,-1.549,1.046),(-1.184,-1.140,.971),
           (-1.095,-1.048,.949),(-.20,-.258,.930),(-.078,-.139,.928),
           (.985,.538,.906),(1.059,.577,.900),(1.285,.689,.892),(1.363,.754,.890))),
    Shape(4.400,1.695,1.750,2.750,1.470,1.485,.185,.31075,1.355,.856,
          ((-2.006,-1.843,1.126),(-1.805,-1.688,1.027),(-1.288,-1.227,.985),
           (-1.180,-1.136,.983),(-.192,-.241,.958),(-.062,-.111,.955),
           (1.017,.719,.958),(1.120,.806,.965))),
    Shape(4.695,1.695,1.825,2.850,1.480,1.480,.195,.31725,1.451,.896,
          ((-2.204,-2.010,1.002),(-1.948,-1.862,1.023),(-1.380,-1.277,1.024),
           (-1.259,-1.177,1.022),(-.198,-.248,1.012),(-.056,-.107,1.009),
           (1.109,.651,.970),(1.183,.710,.966),(1.556,.843,.962),(1.630,.925,.963))),
    Shape(4.995,1.850,1.935,3.000,1.600,1.600,.225,.3636,1.508,.953,
          ((-2.305,-2.092,1.202),(-2.093,-1.918,1.232),(-1.503,-1.427,1.217),
           (-1.394,-1.306,1.208),(-.162,-.217,1.173),(-.044,-.097,1.106),
           (1.103,.746,1.032),(1.182,.816,1.028),(1.628,.934,1.021),(1.735,1.006,1.023))),
    Shape(5.380,1.880,2.285,3.110,1.650,1.655,.195,.3465,1.707,1.012,
          ((-2.502,-2.430,1.190),(-2.361,-2.285,1.192),(-1.374,-1.324,1.190),
           (-1.318,-1.268,1.190),(-.416,-.392,1.190),(-.372,-.348,1.190),
           (.756,.794,1.190),(.930,.959,1.181),(2.273,1.762,1.153),(2.352,1.804,1.155)))
)
# More stations near the ends of the transverse sections for the corner return.
HALF=(.0,.22,.39,.53,.65,.76,.86,.93,.976,.994,1.)
CROSS=tuple(-k for k in reversed(HALF[1:]))+HALF
ROOF=(-1.,-.967,-.885,-.666,-.365,0.,.365,.666,.885,.967,1.)


def _tween(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def _interpolate(nodes,x):
    for (lo,a),(hi,b) in zip(nodes,nodes[1:]):
        if x<=hi:return a+(b-a)*(x-lo)/(hi-lo)
    return nodes[-1][1]


def _mask(surface,stations,color,offset):
    """Conform a lens or intake to the same sections as the painted bumper."""
    n=max(1,round(max(b-a for _,a,b in stations)/.101))
    rows=[[surface(k,a+(b-a)*i/n,offset) for k,a,b in stations] for i in range(n+1)]
    _roll(rows,color)


def _eye(surface,k,z,r,h,t,color,n=10):
    ring=[surface(k+r*cos(i*2*pi/n),z+h*sin(i*2*pi/n),t) for i in range(n)]
    kit.cur.add(ring,[tuple(range(n))],color)


def _plate(surface,w,z,hire):
    """Unlettered green or white insert, with a folded frame behind it."""
    k=.353/(2*w)
    rim=((-k,z-.093),(0,z-.093),(k,z-.093),(k,z),(k,z+.093),(0,z+.093),
         (-k,z+.093),(-k,z))
    _strip([surface(a,b,-.003) for a,b in rim],[surface(a,b,.022) for a,b in rim],SEAL,True)
    for width,kh,col,t in ((.353,.093,TRIM,.022),(.330,.0825,'1d4435' if hire else 'dfdfd0',.025)):
        half=width/(2*w)
        _mask(surface,[(a,z-kh,z+kh) for a in (-half,0,half)],col,t)
    for s in (-1,1):
        _eye(surface,s*.105/w,z+.054,.009/w,.009,.028,RIM,6)


def _lamp(p,roof):
    """Low plinth, bowed blue lens and pearl rim around the airport panel."""
    u,z=.223,roof+.020
    box(p(u,0,z-.030),(.178,.396,.064),GASKET,p.angle)
    section=((-.209,0),(-.199,.109),(-.161,.128),(-.080,.144),
             (.080,.144),(.161,.128),(.199,.109),(.209,0))
    rows=[[p(u+e*.069,v,z+h) for v,h in section] for e in (-1,1)]
    _strip(*rows,'e5e6de',loop=True,smooth=True)
    for row,e in zip(rows,(-1,1)):
        kit.cur.add(row,[tuple(range(len(row)))],'e7e9e4')
        cap=[p(u+e*.070,.941*v,z+.012+.826*h) for v,h in section]
        kit.cur.add(cap,[tuple(range(len(cap)))],'263e79')
        sign(p(u+e*.073,0,z+.063),.350,.073,p.normal(e,0),'cars_panel_airport')


def _mirror(p,u,s,w,z,col,fender):
    v=w+(.060 if fender else .059)
    beam(p(u-.019,s*(w-.060),z-.132),p(u,s*v,z-.013),.048,.038,SEAL)
    # An aerofoil housing with an actual rear-facing mirror.
    def ring(x,y,d):
        return [p(u+x,s*(v+y*j),z+d*k) for j,k in
                ((-1,-.41),(-.84,-.92),(.65,-.98),(1,-.48),(1,.15),
                 (.83,.65),(.48,.954),(-.54,.89),(-.93,.50))]
    a,b,c=ring(-.053,.116,.068),ring(.012,.120,.070),ring(.077,.068,.044)
    _strip(a,b,RUBBER,True,True)
    _strip(b,c,col,True,True)
    kit.cur.add(c,[tuple(range(len(c)))],col)
    lens=ring(-.055,.102,.055)
    _strip(a,lens,SEAL,True,True)
    kit.cur.add(lens,[tuple(range(len(lens)))],'metal:93a9b4')


def _insignia(face,z,d,scale=1.):
    """Small chrome ovals in the recess. No separate print or light."""
    for y,r,h in ((0.,.019,.036),(.013,.061,.017)):
        def ring(inset):
            return [face(scale*(r-inset)*cos(i*pi/8),
                         z+scale*(y+(h-inset)*sin(i*pi/8)),d) for i in range(16)]
        _strip(ring(0),ring(.006),LENS,True,True)
        d+=.0015


def _cockpit(p,model,h,w,front,waist):
    u=front-.288
    v=-.427
    # RHD. The column, rim and spokes angle up towards the windscreen.
    box(p(u,0,waist-.076),(.308,w*1.64,.097),'353e41',p.angle)
    x,z=u-.173,waist+.002
    beam(p(u,v,z-.096),p(x,v,z),.084,.084,'273132')
    def circle(r):
        return [p(x+.5*r*sin(i*pi/7),v+r*cos(i*pi/7),z+.866*r*sin(i*pi/7))
                for i in range(14)]
    rim=circle(.166)
    _strip(rim,circle(.143),'202425',True,True)
    for i in (0,7,11):
        beam(_tween(p(x,v,z),rim[i],.216),rim[i],.021,.028,'4a5355')
    box(p(x-.016,v,z),(.042,.119,.072),RUBBER,p.angle)
    box(p((front-.288)*.4,0,.498),(.62,.221,.224),'394147',p.angle)


def _cabin(p,model,h,hip,belt,hire,detail=False):
    """Upholstered door cards, seats and a separate cargo floor.

    Keep a dark liner behind the glass. In particular, a view down the
    axis of the rear window must not see the back of the exterior paint.
    """
    rear,front=belt[0][0]+.069,belt[-1][0]-.076
    floor=.624 if model==6 else .414
    w=hip-.069
    if not detail:
        for s in (-1,1):
            lower=[p(u,s*w,floor) for u,_,_ in belt]
            pane=[p(u,s*w,z-.033) for u,_,z in belt]
            rail=[p(u,s*(hip-.003),z-.002) for u,_,z in belt]
            _strip(lower,pane,'353d40')
            _strip(pane,rail,SEAL,smooth=True)
        box(p((rear+front)*.5,0,floor-.035),(front-rear,2*w,.070),'282e31',p.angle)
        box(p(rear,0,(belt[0][2]+floor-.032)*.5),(.103,2*w+.009,belt[0][2]-floor-.018),
            '333a3e',p.angle)
        # The rear shelf closes the boot on the saloon and station wagon.
        if model in (0,1):
            box(p((rear-.895)*.5,0,belt[0][2]-.108),(-.895-rear,w*2+.012,.057),SEAL,p.angle)
    rows=((.206,(-.390,.390)),(-.701,(-.390,.390)))
    if model in (2,4):rows+=((-1.476,(-.344,.344)),)
    if model==5:rows=((.370,(-.415,.415)),(-.611,(-.415,.415)),(-1.508,(-.433,0,.433)))
    if model==6:rows=((1.167,(-.428,.428)),(.254,(-.456,.021)),
                       (-.551,(-.456,.021,.498)),(-1.431,(-.456,.021,.498)))
    for j,(u,places) in enumerate(rows):
        for v in places:
            base=floor+.195
            if not detail:
                neck=min(h-.444-(.082 if j>=2 else 0),base+.655)
                _squab(p,u,v,base,neck,neck+.189,'303639',
                       '707773' if hire and model<5 else '475156')
            else:
                box(p(u+.135,v,base-.122),(.338,.318,.196),'272f32',p.angle)
                box(p(u+.228,v,base-.021),(.501,.427,.109),'424a4d',p.angle)
                if model==5 and j==1:
                    for s in (-1,1):
                        box(p(u+.196,v+s*.216,base+.136),(.432,.059,.076),SEAL,p.angle)


def _doors(p,s,model,paint,hire,axles,sections,curve,belt,axle,r,rear):
    """Return the door edges onto the sill without crossing either tyre."""
    base=sections[0][0]
    top=sections[-1][0]
    lo,hi=axles[0]+r+.081,axles[1]-r-.081
    mid=belt[7 if model==6 else 5][0]-.021
    # A cut near a wheel curves above the aperture. Low points stay on
    # sheet metal. The forward edge of a cab-over terminates at its arch.
    cuts=((-.416,mid,2.265) if model==6 else (belt[3][0]-.021,mid,belt[6][0]-.017))
    # JPN TAXI: only the kerbside rear door slides. The offside hinge
    # changes both the runner and the position of its exterior handle.
    # https://toyota.jp/ucar/catalog/brand-TOYOTA/car-JPN_TAXI/
    # https://bestcarweb.jp/feature/column/927869
    slides=model in (2,4,5) or (s>0 and model in (3,6))
    for i,x in enumerate(cuts):
        if model==6 and s<0 and i==0:continue
        def contour(d):
            path=[]
            for z in (base+.110,axle,(top+axle)*.5,top):
                k=max(0.,(z-axle)/(top-axle))
                u=x if model==6 else x+(min(hi,max(lo,x))-x)*(1.-k*k)
                path.append(p(u+d,s*(curve(z)+.004),z))
            return path
        seam=contour(0.)
        _strip(seam,contour(.007),GASKET)
        if i==0 and slides:
            # Return the guide to the actual sliding door seam, above
            # the lip even with the larger Alphard and Grand Cabin tyres.
            z=top-(.087 if model==6 else .041)
            assert z>axle+r+.062
            def guide(t,d):
                edge=_tween(seam[-2],seam[-1],1.-2*(top-t)/(top-axle))
                return [p(rear+d,s*(curve(t)+.006),t),edge]
            _strip(guide(z,.035),guide(z+.019,.053),SEAL)
    xs=(lo-.004,lo+.135,hi-.127,hi+.005)
    _roll([[p(x,s*(curve(base+dz)+off),base+dz) for x in xs]
           for dz,off in ((.006,.002),(.025,.015),(.072,.018),(.103,.003))],paint)
    _strip([p(x,s*(curve(base+.103)+.004),base+.103) for x in xs],
           [p(x,s*(curve(base+.110)+.004),base+.110) for x in xs],TRIM)
    handles=(mid-.175 if slides else cuts[0]+.183,mid+.173)
    for i,x in enumerate(handles):
        z=top-.032
        if model==6 and not i:
            if s>0:box(p(x,s*(curve(z)+.015),z),(.040,.045,.128),RIM,p.angle)
            continue
        box(p(x,s*(curve(z)+.006),z),(.175,.032,.041),SEAL,p.angle)
        box(p(x+.006,s*(curve(z)+.019),z+.004),(.157,.029,.023),
            RIM if hire or model==4 else paint,p.angle)


def build(p,model,paint,hire):
    spec=FLEET[model]
    l,w,h=spec.length/2,spec.width/2,spec.height
    axles=spec.front_axle-spec.span,spec.front_axle
    bottom=(.146,.149,.148,.141,.148,.150,.180)[model]
    shoulder=spec.shoulder
    rear_lip=.951 if model==1 else shoulder
    belt=spec.side
    roof_width=w-(.190,.196,.125,.124,.118,.116,.078)[model]
    hip=w-(.068 if model in (0,1) else .045)
    axle=spec.radius*cos(pi/20)
    sections=((bottom,w-.048),(axle,w-.014),((axle+shoulder)*.5,w),(shoulder,w-.008))
    def curve(z):return _interpolate(sections,z)
    rear,front=-l+(.179 if model<2 else .138),l-(.345 if model<2 else .247)
    tint='glass:4b6871' if model in (0,1) else 'glass:425f6a'
    rise=.094 if model<2 else .072
    header=.213 if model==6 else 0.
    def rail(i):
        u=belt[i][1]
        # A gently arched cant rail descends into the tail and A-post.
        t=(u-belt[0][1])/(belt[-1][1]-belt[0][1])
        fall=(.136 if model in (0,1) else .061)*(1-t)**4+.072*t**4
        return h-rise-fall-header
    def sill(i,s):return p(belt[i][0],s*hip,belt[i][2])
    def edge(i,s):return p(belt[i][1],s*roof_width,rail(i))
    def crown(i,k,lift=1.):
        t=(belt[i][1]-belt[0][1])/(belt[-1][1]-belt[0][1])
        u=belt[i][1]+.054*(2*t-1)*(1-k*k)
        # The Hiace roof continues the windscreen rake, then rolls onto
        # the raised centre panel. Its cargo-side windows end well below it.
        u+=header*(.241*(1-t)**4-.841*t**4)*(.63*lift+.37*lift**3)
        return p(u,(roof_width-header*.246*lift**3)*k,
                 rail(i)+header*lift+rise*sqrt(max(0,1-k*k)))
    _roll([[crown(i,k) for k in ROOF] for i in range(len(belt))],paint)
    # Floor stops inside the sills and outside the visible wheel wells.
    box(p(0,0,bottom+.057),(2*l-.494,2*(w-.323),.111),'242a2d',p.angle)
    for s in (-1,1):
        _skirt(p,axles,rear,front,s,w,shoulder,paint,
               r=spec.radius,base=bottom,curve=curve)
        if header:
            _roll([[crown(i,s,t) for i in range(len(belt))] for t in (0.,.61,.882,1.)],paint)
        def side(u,z,d=0):return p(u,s*(curve(z)+d),z)
        targets=[sill(i,s) for i in range(len(belt))]
        upper=[edge(i,s) for i in range(len(belt))]
        base=[side(u,shoulder) for u,_,_ in belt]
        lip=[p(u,s*(hip+.023),z-.032) for u,_,z in belt]
        # End the sheet metal where the belt trim starts. Overlaying a
        # strip onto the painted ruled surface causes shimmer from 2F.
        trim=[_tween(a,b,.306) for a,b in zip(targets,lip)]
        _roll([base,lip,trim],paint)
        for e,i,end in ((-1,0,rear),(1,-1,front)):
            a=side(end,shoulder)
            tri(a,base[i],lip[i],paint)
            tri(a,lip[i],targets[i],paint)
            if e<0 and model==1:
                # The saloon has a short, nearly horizontal boot lid above
                # the rear wing. Finish the quarter panel up to its lip.
                tri(a,p(end+.035,s*(curve(shoulder)-.045),rear_lip),targets[i],paint)
        for i in range(len(belt)-1):
            a,b=targets[i:i+2]
            d,c=upper[i:i+2]
            if i%2:
                _pane(a,b,c,d,.062 if i==1 else .040,
                      tint if i<=3 else PANE)
            else:
                quad(a,b,c,d,paint if i in (0,len(belt)-2) else GASKET)
        # Metal sweep below the windows.
        _strip(targets,trim,RIM if model in (3,4,5) else SEAL,smooth=True)
        # No white racing stripe. Only the understated gold fleet name.
        if hire and model<5:
            sign(p(.384,s*(w+.003),.565),.564,.051,p.normal(0,s),'cars_film_hire')
        if hire and model==6:
            sign(p(1.661,s*(w+.004),.903),.135,.135,p.normal(0,s),'cars_film_mk')
        _mirror(p,axles[1]+.353 if model==3 else belt[8 if model==6 else 6][0]-.135,s,w,
                belt[-1][2]+(.091 if model==3 else .100),
                LENS if model in (3,6) else paint,model==3)
    _tyres(p,axles,False,(3,1,0,4,5,4,6)[model],radius=spec.radius,
           faces=tuple((q+spec.tyre)*.5 for q in (spec.rear_track,spec.front_track)),
           width=spec.tyre)

    def end(e):
        """Build both ends from the same transverse stations as the wings."""
        i=-1 if e>0 else 0
        end_u=front if e>0 else rear
        depth=l-e*end_u
        high=shoulder if e>0 else rear_lip
        tuck=((bottom,.065),(bottom+.066,.018),(axle,.014),((axle+shoulder)*.5,0.),
              (shoulder,(.112 if model in (0,1) else .061) if e>0 else .044))
        if high>shoulder:tuck+=((high,.063),)
        arcs=tuple((k,1-sqrt(max(0,1-k**4))) for k in HALF)
        plate=(.343 if model==6 else .414) if e>0 else (.549,.645,.638,.722,.749,.883,.857)[model]
        # Follow the pressed number-plate pocket on the two boot lids
        # immediately in front of the pickup stair. The plate itself is
        # flat over the central 0.22 of each half of the body width.
        levels=[z for z,_ in tuck]
        pocket=e<0 and model in (1,4)
        if pocket:
            sill=plate-.096
            head=plate+.096
            recess=((bottom,0.),(sill-.045,0.),(sill,.038),(head,.038),(head+.034,0.))
            levels=sorted(set(levels+[z for z,_ in recess]))
        def bumper(k,z,d=0):
            # A fourth-power contour keeps the nose broad without square corners.
            u=l-depth*_interpolate(arcs,abs(k))-_interpolate(tuck,z)*(1-k*k)
            if pocket:
                u-=_interpolate(recess,z)*_interpolate(((0.,1.),(.22,1.),(.39,0.)),abs(k))
            lift=max(0.,(z-shoulder)/(high-shoulder)) if high>shoulder else 0.
            return p(e*(u+d-.035*lift*k*k),k*(curve(min(z,shoulder))-.045*lift),z)
        _roll([[bumper(k,z) for k in CROSS] for z in levels],paint)
        def foot(k):
            return p(belt[i][0]+e*(.105 if e>0 else .046)*(1-k*k),k*hip,
                     belt[i][2]+.022*(1-k*k))
        def glass(k,t):
            a=_tween(foot(k),crown(i,k,0.),t)
            bend=.039*(1-k*k)*t*(1-t)
            return kit.add(a,kit.sub(p(e*bend,0,bend),p(0,0,0)))
        # Laminate windscreen and inset black ceramic borders at the cowl
        # and headliner. Keep one optical boundary rather than a tinted box.
        for a,b,color in ((0,.058,SEAL),(.058,.936,PANE if e>0 else tint),
                          (.936,1.,GASKET)):
            _roll([[glass(k,t) for k in ROOF] for t in
                   ((a,.52,b) if a>.01 and b<.99 else (a,b))],color)
        if header:
            _roll([[crown(i,k,t) for k in ROOF] for t in (0.,.61,.882,1.)],paint)
        # Deck crown from lower glass corners out to the bumper. Short
        # shoulders on the van tail and a proper trunk on the saloon.
        def deck(k,t):
            a=_tween(bumper(k,high),foot(k),t)
            return kit.add(a,(0,0,(1-k*k)*(.076 if e>0 else .014 if model==1 else .026)*4*t*(1-t)))
        _roll([[deck(k,t) for k in CROSS] for t in (0.,.33,.70,1.)],paint)
        _plate(bumper,w,plate,hire)
        if e>0:
            _front(p,model,bumper,high,w,deck)
        return bumper,glass,deck

    nose,screen,bonnet=end(1)
    tail,hatch,trunk=end(-1)
    def back(k,z,d=0):
        # Height along the outer rear edge. Follow the boot lip, hatch
        # shoulder and raked glass, with a small offset along the car axis.
        if z<=rear_lip:return tail(k,z,d)
        sill_z=belt[0][2]
        q=(trunk(k,(z-rear_lip)/(sill_z-rear_lip)) if z<sill_z else
           hatch(k,(z-sill_z)/(rail(0)-sill_z)))
        return kit.add(q,kit.sub(p(-d,0,0),p(0,0,0)))
    _rear(model,back,rear_lip,belt[0][2],rail(0),paint)
    if hire and model<5:_lamp(p,h)
    # The backs stay installed at distance so the windows always frame a
    # cabin. Local details are independent of the longer body visibility.
    _cabin(p,model,h,hip,belt,hire)
    box(p(belt[-1][0]-.254,0,belt[-1][2]-.143),(.429,1.377,.128),'242c30',p.angle)
    with close_mesh(32):
        _cabin(p,model,h,hip,belt,hire,detail=True)
        _cockpit(p,model,h,w,belt[-1][0],belt[-1][2])
        if model!=4:_insignia(nose,shoulder-.121,.025)
        for s in (-1,1):
            _doors(p,s,model,paint,hire,axles,sections,curve,belt,axle,spec.radius,rear)
            if model==6 and s>0:
                box(p(.236,s*(w+.012),.198),(1.274,.118,.060),SEAL,p.angle)
                box(p(.236,s*(w+.071),.201),(1.257,.005,.016),'d4ad51',p.angle)
                beam(p(2.304,.874,1.128),p(2.463,1.023,1.392),.037,.046,GASKET)
                box(p(2.469,1.021,1.403),(.086,.127,.102),TRIM,p.angle)
            # Wraparound reflector pockets. A real headlamp uses passive
            # lens and metal finishes in daylight, not an illuminant.
            k=s*(.704 if model>=3 else .685)
            z=shoulder-(.223 if model==6 else .080 if model==5 else .097 if model>=3 else .082)
            # A dark lamp barrel behind a small coated projector. Increase
            # the outer reflector, not the bulb, on a square Hiace lens.
            for radius,offset,mat in ((.051,.016,TRIM),(.041,.019,LENS),(.027,.021,'637783')):
                _eye(nose,k,z,radius/w,radius,offset,mat,12)
            _eye(nose,k-.009,z+.011,.012,.010,.023,LENS,8)
            if model in (0,3,4,5):
                _eye(nose,s*.809,z+.008,.044,.035,.017,TRIM)
                _eye(nose,s*.809,z+.008,.032,.024,.019,LENS)
            if model in (3,6):
                _mask(nose,[(s*k,z-.023,z+.037) for k in (.884,.916)],'bd8c4d',.021)
            if model in (0,1,4):
                _eye(nose,s*.548,.266,.062,.051,.012,TRIM)
                _eye(nose,s*.548,.266,.044,.036,.016,LENS)
        for k in (-.398,.372):
            a,b=screen(k-.325,.081),screen(k+.328,.107)
            beam(kit.add(a,(0,0,.009)),kit.add(b,(0,0,.009)),.014,.017,GASKET)
        _rear_detail(model,back,rear_lip,belt[0][2],rail(0))
        if model==1:
            _saloon_trim(p,trunk,crown,paint)


def _saloon_trim(p,trunk,crown,paint):
    """Corolla boot lip and the short aerial on the rear slope of the roof."""
    # The lip ends inboard of the quarter panels, just above the lamps.
    _roll([[kit.add(trunk(k,t),(0,0,d)) for k in (-.76,-.53,-.22,0,.22,.53,.76)]
           for t,d in ((0.,0.),(.006,.011),(.048,.013),(.093,0.))],GASKET)
    # Use roof station endpoints to land the fin at the roof angle.
    outline=[]
    for t,w,h in ((0.,.016,.018),(.127,.029,.070),(.285,.033,.064),
                  (.808,.017,.021),(1.,.007,.009)):
        a=_tween(crown(1,0.),crown(2,0.),t)
        outline.append([kit.add(a,kit.sub(p(0,w*s,dz),p(0,0,0)))
                        for s,dz in ((-1.,-.003),(-.70,.41*h),(0.,h),(.70,.41*h),(1.,-.003))])
    _roll(outline,paint)
    for row in (outline[0],outline[-1]):
        kit.cur.add(row,[tuple(range(5))],paint)


def _front(p,model,face,h,w,deck):
    # Main lower grille, infill and the bright lip at the edge of the bumper.
    if model not in (4,5,6):
        _mask(face,[(k,.202+.032*abs(k),.388-.059*abs(k)) for k in
                    (-.546,-.390,-.220,0,.220,.390,.546)],GASKET,.005)
        for height in (.235,.280,.325):
            _mask(face,[(k,height,height+.010) for k in (-.475,-.220,0,.220,.475)],
                  '424c50',.009)
    ks=(-.541,-.39,-.22,0,.22,.39,.541)
    if model==6:
        # Cab over the front axle. Two chrome bridges above a separate
        # black intake, with square corner lenses well below the cowl.
        for a,b,mat,d in ((.393,.615,GASKET,.007),(.634,.832,SEAL,.008),
                          (.588,.653,RIM,.010),(.744,.812,LENS,.012)):
            _mask(face,[(k,a,b) for k in ks],mat,d)
        for a in (.444,.493,.542):
            _mask(face,[(k,a,a+.011) for k in ks],'42484a',.011)
        for s in (-1,1):
            for lift,col,d in ((.0,TRIM,.009),(.017,LENS,.012)):
                _mask(face,[(s*k,.665+lift,.894-lift+.016*k) for k in
                            (.557,.65,.76,.86,.93,.976)],col,d)
            _mask(face,[(s*k,.686,.885) for k in (.828,.861)],TRIM,.016)
            _mask(face,[(s*k,.341,.509) for k in (.796,.86,.934)],GASKET,.007)
    elif model==5:
        # Black horizontal grille with a segmented metallic leading edge.
        _mask(face,[(k,.212,h-.017) for k in ks],GASKET,.006)
        for i in range(6):
            a=.252+i*.109
            cols=[k*(.791+.044*i) for k in ks]
            _mask(face,[(k,a,a+.071) for k in cols],'metal:4d565b',.011)
            _mask(face,[(k,a+.060,a+.071) for k in cols],RIM,.015)
            for j in range(-3,4):
                k=j*.119*(.791+.044*i)
                _mask(face,[(k-.009,a,a+.071),(k+.009,a,a+.071)],GASKET,.018)
        for s in (-1,1):
            _mask(face,[(s*k,a,b) for k,a,b in ((.596,.609,.621),(.729,.462,.579),
                        (.817,.253,.466),(.886,.232,.274))],LENS,.012)
            _mask(face,[(s*k,.804+.054*(k-.56),.916+.037*(k-.56)) for k in
                        (.532,.65,.76,.86,.93,.976)],LENS,.010)
    elif model==4:
        _mask(face,[(k,.227,h-.040) for k in ks],GASKET,.006)
        _mask(face,[(k,h-.066,h-.018) for k in ks],LENS,.012)
        def aero(k,half,col):
            def blade(t,side):
                return face(k*(.780+.220*t)+side*half,.232+(h-.289)*t,.017)
            _roll([[blade(t,a) for a in (-1,1)] for t in (0.,.15,.354,.595,.811,1.)],col)
        for i in range(-7,8):
            aero(i*.069,.016,RIM)
        for s in (-1,1):aero(s*.541,.024,LENS)
    elif model==3:
        _mask(face,[(k,.449,h-.018) for k in ks],RIM,.006)
        _mask(face,[(k,.464,h-.036) for k in ks],GASKET,.010)
        for j in range(6):
            z=.595+.037*j
            _mask(face,[(k,z,z+.018) for k in ks],RIM,.014)
        # The accessibility mark fits below the left lamp, on the outboard
        # surface. Face it along the local bumper tangent, not along +u.
        centre=face(.745,.510,.014)
        sign(centre,.135,.134,p.normal(1,.272),'cars_film_ud')
    else:
        _mask(face,[(k,h-.197+.113*abs(k),h-.040+.058*abs(k)) for k in ks],
              '17222b',.005)
        _mask(face,[(k,h-.189+.133*abs(k),h-.172+.135*abs(k)) for k in ks],
              LENS,.011)
    for s in (() if model>=5 else (-1,1)):
        # Swept three-section lens returning onto the wing.
        start=.525 if model in (3,4) else .405
        shape=((start,.194,.114),(.551,.187,.061),(.650,.173,0.),(.760,.157,0.),
               (.860,.138,0.),(.930,.119,0.),(.976,.090,.037))
        if model==3:
            shape=((.536,.183,.064),(.57,.187,.053),(.65,.176,.033),(.76,.165,.021),
                   (.86,.148,.013),(.93,.143,.013),(.976,.132,.016))
        for t,col,d in ((0,SEAL,.006),(.012,LENS,.010),(.024,'acc0c6',.012)):
            _mask(face,[(s*k,h-a+t,h-b-(t if b>.003 else 0.)) for k,a,b in shape],col,d)
        depth=(.496,.421,.398,.0,.168)[model]
        # The upper half of each lens follows the return onto the bonnet.
        # Do not bridge that convex corner with a single recessed quad.
        def wing(k,t):
            return kit.add(deck(s*k,t*depth),(0,0,.008))
        lens=[(.650,.016),(.760,.291),(.860,.798),(.930,1.)]
        if depth:
            _strip([face(s*k,h,.011) for k,_ in lens],[wing(k,0.) for k,_ in lens],LENS)
            _roll([[wing(k,t*q) for k,t in lens] for q in (0.,.5,.98)],LENS)
        if model in (0,4):
            _mask(face,[(s*.726,.248,.325),(s*.797,.242,.421),
                        (s*.831,.238,.428)],'bdccd0',.008)
    if model==4:
        # The Esquire uses a tapered shield in the tall ribbed grille.
        for scale,col,d in ((1.,LENS,.020),(.80,'263343',.023)):
            outline=[face(a*scale,h-.141+b*scale,d) for a,b in
                     ((-.100,.070),(.100,.070),(.069,-.052),(.019,-.087),
                      (-.019,-.087),(-.069,-.052))]
            kit.cur.add(outline,[tuple(range(6))],col)
        _mask(face,[(-.024,h-.096,h-.079),(0.,h-.196,h-.079),(.024,h-.096,h-.079)],LENS,.026)
    else:
        _eye(face,0,h-.121,.100,.060,.020,'metal:c8d2d2',16)
        _eye(face,0,h-.121,.084,.047,.022,'23394d',16)


def _rear(model,back,h,sill,roof,paint):
    """The tall lights follow the D posts, including the return at the glass."""
    cherry,red='87252d','b7343c'
    def band(ks,z0,z1,col,d):
        _roll([[back(k,z,d) for k in ks] for z in (z0,z1)],col)
    if model not in (1,6):
        # Cantilevered visor, with a dark underside. Keep the small rear
        # window exposed under the visor even on the tapered Prius roof.
        ks=ROOF[1:-1]
        top=[back(k,roof) for k in ks]
        ledge=[back(k,roof-.011,.114-.066*k*k) for k in ks]
        rim=[back(k,roof-.046,.111-.063*k*k) for k in ks]
        under=[back(k,roof-.042) for k in ks]
        _roll([top,ledge],paint)
        _strip(ledge,rim,paint,smooth=True)
        _strip(rim,under,GASKET)
        for i in (0,-1):quad(top[i],ledge[i],rim[i],under[i],paint)
    trim=(-.392,-.220,0.,.220,.392)
    if model==6:
        band(trim,1.013,1.065,TRIM,.013)
    elif model==5:
        _roll([[back(k,z,.010) for k in (-.959,-.86,-.65,*trim,.65,.86,.959)]
               for z in (.984,1.118,sill)],GASKET)
    elif model==4:
        # Black upper garnish and the two descending bright ears beside
        # the number recess. The near pickup car is seen almost end-on.
        _roll([[back(k,z,.011) for k in (-.476,*trim,.476)]
               for z in (.865,h,sill-.024)],'1c2229')
        band((-.673,-.53,*trim,.53,.673),.152,.209,GASKET,.007)
    elif model==3:
        _mask(back,[(k,.852+.016*abs(k),.897) for k in (-.469,*trim,.469)],LENS,.015)
    elif model==2:
        band(trim,.749,.781,paint,.020)
    elif model==1:
        band((-.565,*trim,.565),.805,.837,SEAL,.011)
        _mask(back,[(k,.165,.437-.033*abs(k)**2-.213*abs(k)**8) for k in
                    (-.811,-.76,-.65,-.53,*trim,.53,.65,.76,.811)],GASKET,.008)
        _mask(back,[(k,.171,.230-.078*k*k) for k in (-.643,-.53,*trim,.53,.643)],TRIM,.015)
    else:
        band((-.56,*trim,.56),h-.080,h-.052,RIM,.009)
    for s in (-1,1):
        def lamp(stations,col,d):
            _mask(back,[(s*k,z0,z1) for k,z0,z1 in stations],col,d)
        def rail(ks,levels,col,d):
            _roll([[back(s*k,z,d) for k in ks] for z in levels],col)
        if model==6:
            rail((.861,.93,.976),(.544,.790,h,1.101),cherry,.009)
            for a in (.633,.760):
                rail((.872,.93,.964),(a,a+.095),LENS,.015)
        elif model==5:
            for i in range(3):
                z=1.015+.051*i
                k0=.332+.065*i
                lamp(((k0,z,z+.013),(k0+.115,z+.007,z+.037),(.65,z+.021,z+.057),
                      (.76,z+.032,z+.068),(.86,z+.040,z+.074),(.946,z+.055,z+.081)),
                     cherry if i==0 else red,.019)
            rail((.889,.924),(.262,.448),cherry,.009)
        elif model==4:
            # Twin unlit guides set in a smoked housing, clear reverse lamp
            # at its base. The housing wraps the outer edge of the D post.
            rows=(sill,sill+.035,(sill+roof)*.5,roof-.036)
            rail((.853,.885,.967,1.),rows,SEAL,.010)
            rail((.869,.967,.989),rows,TRIM,.014)
            for a in (.878,.947):
                rail((a,a+.024),(sill+.018,rows[2],roof-.079),red,.021)
            rail((.878,.947,.971),(roof-.079,roof-.057),red,.021)
            rail((.476,.650,.76,.860,.93,.976),(.877,h,sill),GASKET,.009)
            rail((.475,.65,.76,.86,.93,.976),(h+.009,sill-.017),LENS,.016)
            lamp(((.373,.694,.734),(.414,.716,h),(.491,.856,h),(.53,.871,h)),RIM,.019)
            rail((.414,.491,.53),(h,h+.043),RIM,.020)
            rail((.895,.933),(.289,.461),cherry,.012)
        elif model==3:
            rail((.935,.967,1.),(sill,1.398,roof-.044),GASKET,.011)
            rail((.946,.985),(sill+.038,1.398,roof-.058),red,.017)
            rail((.798,.86,.93,.976),(.818,h,sill-.067,sill),cherry,.010)
            rail((.809,.86,.93,.967),(h,h+.118),LENS,.016)
            rail((.807,.86,.93,.967),(h+.129,sill-.021),red,.015)
            rail((.905,.947),(.372,.570),red,.010)
        elif model==2:
            # High, inward-pointing Sienta clusters and the bumper-side
            # black return, separate from the low, slim retroreflectors.
            shape=((.443,.895,.927),(.494,.864,.959),(.650,.831,.995),
                   (.760,.812,1.009),(.86,.798,1.018),(.93,.790,1.016),(.976,.764,.973))
            for d,border,colour in ((.009,0,GASKET),(.013,.026,cherry),(.017,.045,LENS)):
                lamp([(k,min(a+border,(a+b)*.5-.005),max(b-border,(a+b)*.5+.005))
                      for k,a,b in shape],colour,d)
            lamp(((.899,.772,.844),(.93,.647,.840),(.976,.446,.827),(.994,.485,.780)),SEAL,.008)
            lamp(((.563,.250,.275),(.76,.218,.298),(.91,.234,.312),(.96,.249,.319)),GASKET,.008)
            lamp(((.70,.258,.284),(.815,.246,.288),(.92,.269,.294)),red,.012)
        elif model==0:
            # Clear lower lenses. Three separate, progressively shorter red
            # bands sweep around the shoulder at the top of each cluster.
            rail((.694,.76,.86,.93,.976),(.640,h,.903),LENS,.011)
            rail((.700,.76,.86,.93,.976),(.741,h,.774),TRIM,.016)
            for i in range(3):
                left=.704+.023*i
                right=.969-.042*i
                z=.905+.054*i
                rail((left,(left+right)*.5,right),(z,z+.036),red,.018)
            rail((.616,.760,.811),(.238,.270),cherry,.009)
        else:
            lamp(((.403,.808,.837),(.53,.766,.873),(.65,.745,.885),(.76,.746,.886),
                  (.86,.764,.882),(.93,.787,.867),(.976,.805,.842)),cherry,.012)
            lamp(((.470,.803,.812),(.53,.783,.813),(.65,.759,.815),(.76,.762,.819),
                  (.86,.793,.816),(.93,.808,.817)),LENS,.018)
            lamp(((.836,.394,.437),(.872,.249,.433),(.895,.251,.281)),cherry,.009)


def _rear_detail(model,back,h,sill,roof):
    """Narrow seams and wash-wipe hardware disappear at the close cutoff."""
    mark=(.760,.885,.905,1.012,.943,1.120,1.115)[model]
    for r,z,d,col in ((.089,.046,.024,LENS),(.077,.038,.027,'344960')):
        _eye(back,0,mark,r,z,d,col,14)
    _insignia(back,mark,.030)
    low=(.373,.510,.342,.572,.335,.487,.411)[model]
    side=(.682,.705,.804,.791,.850,.807,.849)[model]
    for s in (-1,1):
        points=((0.,low),(.39,low),(side-.114,low+.006),(side-.065,low+.021),
                (side-.021,low+.077),(side,low+.15),(side,h),(side,sill-.012))
        # Taper the cutline around the two lower corners.
        _strip([back(s*k,z,.006) for k,z in points],
               [back(s*(k+.008 if k>=side-.114 else k),z-(.006 if k<side-.021 else 0),.006)
                for k,z in points],TRIM)
        if model==4:
            _mask(back,[(s*k,h+.023,sill-.030) for k in (.518,.65,.76,.827)],RIM,.018)
            _mask(back,[(s*k,.899,.969) for k in (.855,.864)],SEAL,.022)
            # Twin horizontal prisms in the tall clear cluster.
            for z in (.931,.962):
                _mask(back,[(s*k,z,z+.009) for k in (.867,.930,.969)],TRIM,.022)
            _eye(back,s*.781,.276,.012,.010,.009,TRIM,8)
        elif model==1:
            # Split the lamps at the boot cut, expose reflector facets
            # behind the reverse lens and keep the red blade continuous.
            _mask(back,[(s*k,a,b) for k,a,b in
                       ((.541,.824,.837),(.650,.829,.845),(.760,.835,.850),
                        (.860,.837,.851),(.930,.834,.841))],'cb3e40',.020)
            for i in range(6):
                k=.588+.042*i
                z=.780+.009*abs(i-2.)
                _mask(back,[(s*x,z,z+.022) for x in (k,k+.013)],RIM,.022)
            _mask(back,[(s*k,.741,.889) for k in (.701,.711)],GASKET,.025)
            _eye(back,s*.826,.489,.012,.010,.009,TRIM,8)
        if model in (1,4):
            _eye(back,s*.313,.466 if model==1 else .276,.012,.010,.009,TRIM,8)
    if model!=1:
        # Upper pivots on the van and JPN, low pivots on the shorter cars.
        pivot=roof-.112 if model in (3,4,5) else sill+.011
        beam(back(-.299,pivot+.018,.018),back(.285,pivot,.018),.017,.021,GASKET)
        beam(back(.079,pivot+.018,.019),back(.289,pivot-.036,.016),.022,.025,SEAL)
        d=.012 if model==6 else .070
        beam(back(-.204,roof-.062,d),back(.204,roof-.062,d),.019,.025,'9d3233')
