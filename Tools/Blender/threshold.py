"""Exposed services above the D/E footbridges, entirely under the 4F roadway.

Station-facing photos ext0 and ext7 show the lapped edge plates, conduit
bends and recessed lights. The maintenance walk and three suspended air
units follow the right-hand span in img5p1 and tg015. Sizes are inferred
against the existing beam grid. +Y runs from the station towards T1.
"""
from math import cos, sin, pi
import kit
from kit import batch, duplicate, box, tube, quad
from station_grid import DROP_EDGE, BAY, CURB_PIER_Y

_FIRST = DROP_EDGE + 1.16
_STEP = 3.875
_ZINC = 'metal:b4b8b6'
_PAINT = 'metal:cccfc9'
_EDGE = 'metal:939c9e'
_BOLT = 'metal:686f71'
_RAIL = 'metal:384042'
_COIL = '344144'
_SHELL = 'wall:d3d4ca'


def _edge():
    """Inside the edge channel, leaving the daylight slot unscreened."""
    batch('station.threshold.splice',39)
    y = DROP_EDGE + .151
    for i in range(20):
        x = (i - 9.5) * 1.44
        box((x,y,-2.312),(.101,.139,.026),_BOLT,caps=(True,False))
        tube((x,y,-2.325),(x,y,-2.345),.034,_PAINT,6,caps=(False,True))
    for x in (-11.52,-4.32,4.32,11.52):
        box((x,y,-2.313),(.456,.286,.028),_ZINC,caps=(True,False))
        for dx in (-.178,-.081,.081,.178):
            for j in range(4):
                pin=x+dx,y+(j-1.5)*.068
                tube((*pin,-2.327),(*pin,-2.349),.021,_BOLT,6,caps=(False,True))


def _pipe(x,y,z,vertical,profile):
    # Roll the sockets into the wall profile. No concealed pipe running
    # through the ends of the clips, no overlapping end caps.
    def ring(t,r):
        return [(x+r*cos(i*pi/5), y+r*sin(i*pi/5) if vertical else t,
                 t if vertical else z-r*sin(i*pi/5)) for i in range(10)]
    faces=[((i-1)%10,i,i+10,(i-1)%10+10) for i in range(10)]
    for (a,r,_),(b,s,mat) in zip(profile,profile[1:]):
        kit.cur.add(ring(a,r)+ring(b,s),faces,mat,10 if b>a else 0)


def _socket(x,y,z,r,finish,h,w):
    _pipe(x,y,z,True,[(z+.168,r,None),(h,r,finish),(h,w,_BOLT),(-1.115,w,_BOLT)])


def _hanger(x,y,z,r,top,w,d,mat):
    base=z+r*cos(pi/10)
    box((x,y,(top+base)*.5),(w,d,top-base),mat,caps=(False,False))


def _bend(x,y,z,r,side,metal):
    """Sweep a quarter bend from a horizontal pipe to a vertical socket."""
    bend = .168
    rings = []
    for k in range(6):
        a = k*pi/10
        for j in range(10):
            b = j*pi/5
            rho = bend + r*sin(b)
            rings.append((x+r*cos(b),y+side*rho*sin(a),z+bend-rho*cos(a)))
    faces=[]
    for k in range(0,50,10):
        for j in range(10):
            u,v=k+j,k+(j+1)%10
            face=(u,v,v+10,u+10)
            faces.append(face if side>0 else face[::-1])
    kit.cur.add(rings,faces,metal,len(faces))


def _drainage():
    batch('station.threshold.leaders',68)
    # Each short shoe emerges from the first web and turns into a
    # road-deck drain. Both ends meet the slab or steel, with no end caps.
    for s in (-1,1):
        for u in (2.58,6.18,9.78,12.34):
            x,z=s*u,-1.497
            y = _FIRST+1.39
            q = _FIRST+.154
            _pipe(x,0,z,False,[(q,.106,None),(q+.054,.106,_EDGE),(q+.054,.074,_EDGE),
                               (y-.345,.074,_PAINT),(y-.345,.089,_BOLT),(y-.295,.089,_BOLT),
                               (y-.295,.074,_BOLT),(y,.074,_PAINT)])
            _bend(x,y,z,.074,1,_PAINT)
            _socket(x,y+.168,z,.074,_PAINT,-1.21,.109)
            _hanger(x,y-.32,z,.089,-1.115,.042,.033,_EDGE)
    # Exposed leaders return upwards before the second edge girder.
    for x in (-2.306,2.306):
        a,b,z=_FIRST+1.255,-34.958,-2.042
        sections=[(a,.085,None)]
        for y,s in ((a,-1),(b,1)):
            _bend(x,y,z,.085,s,_ZINC)
            _socket(x,y+s*.168,z,.085,_ZINC,-1.253,.119)
        for i in range(1,10):
            y = _FIRST+i*_STEP
            sections.extend(((y-.041,.085,_ZINC),(y-.041,.108,_EDGE),
                             (y+.041,.108,_EDGE),(y+.041,.085,_EDGE)))
            box((x,y,-1.819),(.271,.127,.034),_ZINC,caps=(True,False))
            _hanger(x,y,z,.108,-1.836,.049,.052,_BOLT)
        sections.append((b,.085,_ZINC))
        _pipe(x,0,z,False,sections)


def _housing(x,y):
    # Flush mitred trim around the existing 351 x 511 mm diffuser.
    # Avoid a second light source or any layer across the luminous face.
    def ring(w,d,z):
        return [(x+a*w,y+b*d,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    prev = ring(.1805,.2595,-1.604)
    for w,d,z,mat in ((.19,.269,-1.613,_BOLT),
                      (.19,.269,-1.68,_EDGE),
                      (.181,.260,-1.699,_PAINT),
                      (.176,.256,-1.699,_BOLT),
                      (.176,.256,-1.668,_BOLT)):
        p=ring(w,d,z)
        for i in range(4):
            quad(prev[i-1],p[i-1],p[i],prev[i],mat)
        prev=p
    for s in (-1,1):
        box((x+s*.200,y,-1.64),(.02,.118,.057),_PAINT)


def _bays():
    # Three transverse beams to a module. The first row has its own
    # placement to clear the back of the leading edge.
    for start,stop,tag in ((0,1,'lip'),(1,4,'lights')):
        name='station.threshold.'+tag
        batch(name,39)
        for i in range(start,stop):
            y = _FIRST+i*_STEP
            for s in (-1,1):
                for u in (3.6,7.2,10.8):
                    _housing(s*u,y+(.52 if i==0 else -.43))
        if start:
            for k in (3,6):
                duplicate(name,(0,k*_STEP,0),39)
    # Shallow folded ribs between the existing long joists. Their tapered
    # underside has two distinct highlights, even at a grazing angle.
    name='station.threshold.ribs'
    batch(name,44)
    for s in (-1,1):
        for i in range(8):
            x=s*(1.8*i+(.199 if i==0 else .041))
            u=s*(1.8*i+(1.601 if i==7 else 1.759))
            if s<0:x,u=u,x
            for j in range(6):
                y = _FIRST+.850+.450*j
                p=((y-.063,-1.115),(y-.028,-1.176),(y+.028,-1.176),(y+.063,-1.115))
                for (a,h),(b,k) in zip(p,p[1:]):
                    quad((x,a,h),(x,b,k),(u,b,k),(u,a,h),_ZINC)
    for i in range(1,10):
        duplicate(name,(0,i*_STEP,0),44)


def _joints():
    # Paired L angles pick up the transverse girder on the centre web.
    # Splice blocks and their bolts are a single three-bay repeated detail.
    name='station.threshold.cleats'
    batch(name,46)
    for k in range(3):
        y=_FIRST+k*_STEP
        for s in (-1,1):
            box((s*.399,y,-1.825),(.374,.338,.046),_ZINC,caps=(True,False))
            kit._prism((s*.1985,y,-2.032),(s*.259,y,-2.032),
                       (0,s*.149,0),(0,0,.184),_EDGE,(False,True))
            for t in (-1,1):
                u=y+t*.099
                # Taper the lower edge rather than running steel into the web.
                pts=[(s*x,u+d,z) for d in (-.016,.016)
                     for x,z in ((.259,-1.848),(.559,-1.848),
                                 (.559,-1.902),(.259,-2.185))]
                faces=[(3,2,1,0),(4,5,6,7),(1,2,6,5),(2,3,7,6)]
                kit.cur.add(pts,[f if s>0 else f[::-1] for f in faces],_PAINT)
            # Double rows of hex heads on the exposed lower flange.
            x=s*7.846
            box((x,y,-1.82),(.58,.424,.036),_ZINC,caps=(True,False))
            for u in (-.207,-.102,.102,.207):
                for v in (-.121,.121):
                    tube((x+u,y+v,-1.838),(x+u,y+v,-1.866),.027,
                         _BOLT,6,caps=(False,True))
    for k in (3,6):
        duplicate(name,(0,k*_STEP,0),46)


def _gallery(center):
    """One access walk on the inner face of the +X pier head."""
    batch('station.threshold.access',94)
    # Stop on the concrete face at x=BAY-.967. Angle posts carry two
    # horizontal rails, the higher one clear of the transverse flanges.
    edge = BAY-.967
    kit._prism((edge-.624,center,-2.481),(edge,center,-2.481),
               (0,7.478,0),(0,0,.038),_EDGE,(True,False))
    box((13.196,center,-2.827),(.408,14.904,.616),_SHELL,caps=(True,False))
    for j in range(-6,7):
        y = center+j*1.229
        box((12.875,y,-2.101),(.062,.055,.476),_RAIL,caps=(False,False))
        box((12.875,y,-2.391),(.11,.142,.104),_BOLT,caps=(False,True))
        if j%2==0:
            box((13.196,y,-3.154),(.455,.105,.038),_EDGE,caps=(True,False))
    box((12.875,center,-1.842),(.065,14.888,.042),_RAIL)
    box((12.917,center,-2.126),(.022,14.82,.027),_RAIL)
    for s in (-1,1):
        u=center+s*7.374
        kit._prism((12.9075,u,-1.849),(edge,u,-1.849),
                   (0,.0245,0),(0,0,.0225),_BOLT,(False,False))
    # Cable runs sit behind the handrail. Clamps land on the deck.
    for x,z,r in ((13.07,-2.345,.035),(13.18,-2.271,.047)):
        tube((x,center-7.333,z),(x,center+7.333,z),r,_BOLT,8)
        for j in range(-3,4):
            y = center+2.364*j
            box((x,y,(z-r-2.443)/2),(.033,.039,z-r+2.443),_ZINC,caps=(False,True))


def _cabinet(y):
    """Paired service boxes, underside louvres and return ducts."""
    name='station.threshold.air'
    batch(name,86)
    z = -3.182
    box((12.521,y,z),(.64,1.558,1.18),_SHELL)
    box((12.176,y-.513,z),(.05,.486,1.121),_PAINT)
    box((12.143,y-.398,z+.247),(.016,.131,.043),_EDGE)
    # Shallow pressed boss on the station-facing end panel.
    for s in (-1,1):
        tube((12.52,y+s*.779,z),(12.52,y+s*.794,z),.224,_ZINC,16,caps=(False,True))
        tube((12.52,y+s*.794,z),(12.52,y+s*.811,z),.198,_SHELL,16,caps=(False,True))
        for dx in (-.238,.238):
            tube((12.52+dx,y+s*.779,z-.44),(12.52+dx,y+s*.801,z-.44),
                 .019,_BOLT,6,caps=(False,True))
    box((12.518,y,z-.608),(.522,.958,.036),_COIL,caps=(True,False))
    for j in range(-5,6):
        box((12.518,y+.082*j,z-.637),(.493,.041,.022),_EDGE,caps=(True,False))
    for s in (-1,1):
        # Straps behind the casing reach the side panel below the rail.
        v=y+s*.654
        kit._prism((12.841,v,-2.868),(12.992,v,-2.868),
                   (0,.047,0),(0,0,.178),_BOLT,(False,False))
        box((12.508,v,z-.617),(.811,.091,.054),_ZINC,caps=(True,False))
        box((12.917,v,-3.409),(.044,.077,.726),_EDGE,caps=(False,False))
    box((12.508,y,-2.101),(.525,.808,.982),_EDGE,caps=(False,True))
    for j in range(-3,4):
        box((12.235,y+.098*j,-2.368),(.021,.044,.362),_ZINC)
    # The upper plenum passes over the handrail and returns into the pier.
    kit._prism((12.7705,y,-1.686),(13.433,y,-1.686),
               (0,.273,0),(0,0,.073),_EDGE,(False,False))
    for k in (1,2):
        duplicate(name,(0,k*5.94,0),86)


def _fan(y):
    """Recessed rotors. The front grille is open between the rings."""
    name='station.threshold.fans'
    batch(name,43)
    y+=.248
    z=-3.18
    def polar(x,r,a):
        return (x,y+r*cos(a),z+r*sin(a))
    tube((12.201,y,z),(12.19,y,z),.428,_COIL,24,caps=(False,True))
    for j in range(6):
        a=j*pi/3
        quad(polar(12.177,.092,a),polar(12.177,.276,a+.34),
             polar(12.177,.384,a-.012),polar(12.177,.128,a-.68),_BOLT)
    tube((12.19,y,z),(12.133,y,z),.092,_ZINC,12,caps=(False,True))
    for j in range(24):
        a,b=j*pi/12,(j+1)*pi/12
        for r,w in ((.173,.011),(.272,.011),(.359,.012),(.431,.034)):
            quad(polar(12.131,r,a),polar(12.131,r,b),
                 polar(12.131,r+w,b),polar(12.131,r+w,a),_PAINT)
        quad(polar(12.201,.465,b),polar(12.201,.465,a),
             polar(12.131,.465,a),polar(12.131,.465,b),_ZINC)
        quad(polar(12.131,.431,b),polar(12.131,.431,a),
             polar(12.201,.431,a),polar(12.201,.431,b),_EDGE)
    for j in range(8):
        a=j*pi/4
        kit._prism(polar(12.121,.069,a),polar(12.121,.448,a),
                   (0,.011*sin(a),-.011*cos(a)),(-.01,0,0),_EDGE)
    tube((12.133,y,z),(12.092,y,z),.069,_PAINT,10,caps=(False,True))
    for k in (1,2):
        duplicate(name,(0,k*5.94,0),43)


def viaduct():
    _edge()
    _joints()
    _bays()
    _drainage()
    center=CURB_PIER_Y
    _gallery(center)
    _cabinet(center-5.94)
    _fan(center-5.94)
