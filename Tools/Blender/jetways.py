"""Passenger boarding bridges in Blender metres. Sight models outside the 2F gates.

References/03_Renovation/Obayashi/07_obayashi08.jpg shows the glazed link
and blue kick panel at 18, yellow rails, cylindrical joint, enclosed green
telescope and two outside stairs. 02_obayashi02.jpg and Populous_2026/
02_pop0_01.webp guide the parked silhouette and view through the curtain wall.
The mechanics and bridge lengths are estimates fitted to this scene's gates.
They neither change the walkable area nor simulate ramp operations.
"""
from math import cos, sin, pi, hypot, ceil

import fleet
import island
import kit
from gate_layout import GATES, PIVOT_X, PIVOT_Y
from airside import F, G
from kit import batch, duplicate, box, beam, tube, quad


STEEL = 'metal:9DA6A7'
ZINC = 'metal:C5CAC8'
RAIL = 'metal:AFB8B8'
IRON = 'metal:525E66'
FRAME = 'metal:454F58'
SEAL = '28323A'
TYRE = '24272B'
WHITE = 'D8DCDA'
PANEL = 'C0C8C9'
GREEN = '315F58'
BLUE = '235588'
YELLOW = 'D69F28'
LAMP = 'light:FFE6B8'
AMBER = 'light:F09A33'
GLASS = 'glass:90B6CB'
PREFIX = 'island.apron.bridge.'
ROOT_X, ROOT_Y, ROOT_Z = PIVOT_X, PIVOT_Y, G+5.41
ENTRY_Y = 113.29
POD = 2.86             # cabin pivot outboard of the nominal sill


class _Span:
    """Right-handed pitch line. Transverse offsets stay horizontal.

    u is to the right of an observer looking down the span, s runs from
    the terminal towards the aeroplane. Vertical end cuts meet the joints.
    """
    def __init__(self, a, b, lead=0.):
        self.lead=lead
        if lead:
            a=(a[0],a[1]+lead,a[2])
        self.a = a
        x,y,z = kit.sub(b,a)
        self.length = hypot(x,y)
        self.dx,self.dy,self.grade = x/self.length,y/self.length,z/self.length

    @property
    def skew(self):
        # On an outward turn, split the change in bearing equally between
        # the two mitres. A square cut through the facade stays 2.73 m wide.
        return self.dx/(1.+self.dy) if self.lead else self.dx/self.dy

    def approach(self,u,s,h):
        x,y,z=self.a
        return x+u,y-self.lead+s,z+h

    def at(self, u, s, h):
        x,y,z = self.a
        return x+self.dy*u+self.dx*s, y-self.dx*u+self.dy*s, z+self.grade*s+h

    def strip(self, a, b, u, h, w, depth, mat, *, miter=False):
        def end(s,cut):
            return [self.at(t,s+t*self.skew if cut else s,k)
                    for t,k in ((u-w/2,h-depth/2),(u+w/2,h-depth/2),
                                (u+w/2,h+depth/2),(u-w/2,h+depth/2))]
        # The skew-cut sill and gutters can project past the gate collar.
        # Keep their end plates. Only the cut inside the drum is hidden.
        caps=((0,1,2,3),) if miter else ((0,1,2,3),(7,6,5,4))
        if miter and self.lead:
            wall=[self.approach(t,a,k)
                  for t,k in ((u-w/2,h-depth/2),(u+w/2,h-depth/2),
                              (u+w/2,h+depth/2),(u-w/2,h+depth/2))]
            turn=end(0.,True)
            kit.cur.add(wall+turn,caps+_SIDES,mat)
            kit.cur.add(turn+end(b,False),_SIDES,mat)
        else:
            kit.cur.add(end(a,miter)+end(b,False),caps+_SIDES,mat)


_SIDES=((0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0))


def _rail(a,b,w,h,mat):
    """Extrusion with both ends buried in the host frame."""
    d=kit.unit(kit.sub(b,a))
    i=kit.unit((d[1],-d[0],0)) if d[0] or d[1] else (1,0,0)
    k=kit.cross(i,d)
    pts=[kit.add(kit.mul(i,u*w/2),kit.mul(k,v*h/2))
         for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    kit.cur.add([kit.add(p,q) for p in (a,b) for q in pts],_SIDES,mat)


def _drum(x,y,z,r,h,color,n=20,*,bottom=True,top=True):
    # Keep the exposed flanges. Omit hidden caps in a stack of cylinders.
    rim=[(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n)) for i in range(n)]
    faces=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    if bottom: faces.append(tuple(range(n-1,-1,-1)))
    if top: faces.append(tuple(range(n,n*2)))
    kit.cur.add([(u,v,t) for t in (z,z+h) for u,v in rim],faces,color,n)


def _stairs(x,y,landing,w,run,detail):
    """Galvanized open-riser service stair. The last tread lands on the apron."""
    h = landing-G
    count = ceil(h/.204)
    pitch = run/count
    rise = h/count
    def point(side,t,high):
        return x+side*w/2, y+t*run, landing+high-t*h
    if not detail:
        for side in (-1,1):
            beam(point(side,0,-.068),point(side,1,.062),.081,.157,STEEL)
            beam(point(side,0,1.003),point(side,1,1.003),.047,.051,ZINC)
            _rail(point(side,0,-.061),point(side,0,1.011),.042,.042,RAIL)
            _rail(point(side,1,.057),point(side,1,1.011),.042,.042,RAIL)
        for j in range(1,count):
            a,b,z = x-w/2,x+w/2,landing-j*rise
            v = y+j*pitch
            quad((a,v-pitch,z),(b,v-pitch,z),(b,v,z),(a,v,z),RAIL)
            quad((a,v,z),(b,v,z),(b,v,z-.043),(a,v,z-.043),IRON)
        return
    posts = ceil(run/1.08)
    for side in (-1,1):
        for i in range(1,posts):
            t=i/posts
            _rail(point(side,t,-.002),point(side,t,1.012),.036,.036,RAIL)
        _rail(point(side,0,.514),point(side,1,.514),.025,.028,STEEL)
        box(point(side,1,.035),(.173,.25,.07),IRON)
    for j in (1,count-1):
        a,b,h=x-w/2+.03,x+w/2-.03,landing-j*rise+.004
        v=y+j*pitch
        quad((a,v-.05,h),(b,v-.05,h),(b,v,h),(a,v,h),YELLOW)


def _service_door(x,y,z,detail):
    # A narrow gasket, latch and a glazed light on the door to the platform.
    if not detail:
        box((x,y,z+1.077),(.21,1.03,2.154),STEEL)
        box((x+.111,y,z+1.051),(.034,.894,2.087),WHITE)
        box((x+.131,y,z+1.398),(.026,.636,.846),FRAME)
        return
    quad(*[(x+.146,y+t,z+h) for t,h in ((-.274,1.018),(.274,1.018),
                                         (.274,1.772),(-.274,1.772))],'384E5C')
    box((x+.159,y-.301,z+.875),(.071,.175,.044),IRON)
    box((x+.089,y,z+2.203),(.263,.582,.083),FRAME)
    box((x+.18,y,z+2.164),(.066,.428,.036),LAMP)


def _link(g):
    # Work in the desk frame, independently of the aircraft heading.
    # A straight insulated throat passes below the train on the back wall.
    start=119.31 if g.heading==pi else ENTRY_Y
    sx,sy=g.aircraft(ROOT_X,ROOT_Y-_reference(g))
    u,v=g.local(sx,sy)
    root=(u,108.27+v,ROOT_Z)
    # At the splayed tips, leave the wall normally before branching.
    # A single skew opening would occupy up to eleven metres of glazing.
    lead=1.92 if abs(u)>root[1]-start else 0.
    return _Span((0.,start,F-.204),root,lead),root


def _adapter(g,detail):
    """Insulated closure through the sloping curtain wall or service gallery."""
    x=0.
    a=110.995 if g.heading==pi else 110.966 if not g.heading else 111.06
    b=119.217 if g.heading==pi else 113.197
    def pt(side,y,h,lip=0.):
        return x+side*(2.036+lip),y,F+h
    if not detail:
        # Return 12 mm into the existing rear door panel. The closure
        # ends at the underside of the head flashing (2.863 - .137/2).
        quad(pt(-1,a,-.312),pt(1,a,-.312),pt(1,a,2.7945),pt(-1,a,2.7945),FRAME)
        quad(pt(1,b,-.312),pt(-1,b,-.312),pt(-1,b,2.835),pt(1,b,2.835),FRAME)
        quad(pt(1,a,-.312),pt(-1,a,-.312),pt(-1,b,-.312),pt(1,b,-.312),IRON)
        for side in (-1,1):
            for low,high,color in ((-.312,.217,FRAME),(.217,.249,STEEL),(.249,2.489,'697782'),
                                   (2.489,2.527,IRON),(2.527,2.839,'62717A')):
                face=(pt(side,a,low),pt(side,b,low),pt(side,b,high),pt(side,a,high))
                quad(*face[::side],color)
        box((x,(a+b+.095)/2,F+2.863),(4.134,b+.095-a,.137),ZINC)
        # Turn outside the curtain wall so every collar has the same width.
        box((x,b+.026,F+1.08),(4.106,.153,3.03),IRON)
        return
    # Rolled seams and mechanical flashings on both reveals. Each fold
    # returns to the bridge skin on both edges.
    for side in (-1,1):
        for y in (b-2.061,b-1.141,b-.104):
            folds=((-0.052,0),(-.025,.016),(.025,.016),(.052,0))
            for (v,r),(w,t),color in zip(folds,folds[1:],(IRON,STEEL,FRAME)):
                sheet=(pt(side,y+v,.203,r),pt(side,y+w,.203,t),
                       pt(side,y+w,2.803,t),pt(side,y+v,2.803,r))
                quad(*sheet[::side],color)
        for h in (.493,2.217):
            for start,end in ((b-2.01,b-1.193),(b-1.089,b-.156)):
                line=(pt(side,start,h,.003),pt(side,end,h,.003),
                      pt(side,end,h+.013,.003),pt(side,start,h+.013,.003))
                quad(*line[::side],FRAME)


def _fixed(g,detail):
    """A level flange at the existing door, then one oblique glazed corridor.

    The wall cut follows the desk. The other end reaches the pivot of
    the surveyed stand, independently of the aircraft's parking angle.
    """
    link,(rx,ry,rz)=_link(g)
    p=link.at
    end=link.length-1.16
    start=max(1.78,1.31*abs(link.skew)+.07)
    edge=1.276
    _adapter(g,detail)
    if not detail:
        for z,w,h,ink in ((-.251,2.681,.502,FRAME),(.247,2.614,.494,IRON),
                          (2.646,2.662,.342,IRON),(2.857,2.733,.109,ZINC)):
            # Return the zinc drip edge beyond the exposed support plate.
            link.strip(-.018 if ink==ZINC else 0,end,0,z,w,h,ink,miter=True)
        for side in (-1,1):
            u=side*edge
            s0=u*link.skew
            # A single optical interface with a separate transom and a real
            # handrail behind it, visible from outside through both sides.
            verts=(p(u,s0,.493),p(u,end,.493),p(u,end,2.475),p(u,s0,2.475))
            quad(*verts[::side],GLASS)
            if link.lead:
                entry=link.approach(u,0.,.493),link.approach(u,0.,2.475)
                quad(*((entry[0],verts[0],verts[-1],entry[1])[::side]),GLASS)
                for s in (0.,(link.lead-s0)*.5):
                    _rail(link.approach(u,s,.483),link.approach(u,s,2.5),.087,.077,IRON)
            link.strip(.007,end,side*1.232,.648,.056,.309,BLUE,miter=True)
            link.strip(0,end,side*1.102,1.101,.048,.063,'D6B038',miter=True)
            link.strip(0,end,side*1.249,2.261,.084,.054,STEEL,miter=True)
            bays=round((end-s0)/1.45)
            for j in range(bays):
                s=s0+(end-s0)*j/bays
                _rail(p(u,s,.483),p(u,s,2.5),.087,.077,IRON)
        # Intermediate piers for the long tip links. Keep the service
        # carriageway clear on both sides of the terminal.
        if link.length>32.:
            s=link.length*.59
            px,py,top=p(0.,s,-.50)
            _,v=g.point(px,py-108.27)
            if v<64. or v>123.:
                _drum(px,py,G,.84,.23,IRON,12,bottom=False)
                _drum(px,py,G+.22,.37,top-G-.46,STEEL,12,bottom=False,top=False)
                beam(p(-1.27,s,-.642),p(1.27,s,-.642),.63,.31,FRAME)
        # The rotunda carries the fixed landing and the slewing tunnel.
        _drum(rx,ry,G,.68,.212,IRON,12,bottom=False)
        _drum(rx,ry,G+.208,.416,rz-G-.731,STEEL,12,bottom=False,top=False)
        _drum(rx,ry,rz-.796,.763,.293,FRAME,12,top=False)
        _drum(rx,ry,rz-.577,1.941,.612,IRON,24)
        _drum(rx,ry,rz+.035,1.893,2.873,WHITE,24,bottom=False,top=False)
        _drum(rx,ry,rz+2.908,1.948,.119,SEAL,24,top=False)
        _drum(rx,ry,rz+3.027,2.014,.104,ZINC,24)
        box((rx+2.412,ry,rz-.102),(1.426,1.478,.204),IRON)
        box((rx+2.548,ry-.726,rz+1.018),(1.049,.048,.05),ZINC)
        box((rx+3.096,ry,rz+1.018),(.047,1.478,.05),ZINC)
        for v in (-.71,.71):
            box((rx+3.093,ry+v,rz+.51),(.049,.049,1.032),STEEL)
    else:
        # Capping, rain gutters and a suspended service conduit under deck.
        for side in (-1,1):
            for u,h,w,d,col in ((1.303,.505,.053,.037,ZINC),(1.311,.106,.037,.031,STEEL),
                                (1.354,2.715,.061,.126,FRAME),(1.365,2.753,.067,.036,RAIL),
                                (1.239,-.531,.125,.127,IRON),(.982,-.533,.107,.122,RAIL)):
                link.strip(.044 if col==RAIL else .022,end,u*side,h,w,d,col,miter=True)
            for j in range(ceil((end-start-.09)/2.77)):
                s=start+.09+2.77*j
                _rail(p(side*1.103,s,.444),p(side*1.103,s,1.105),.029,.037,STEEL)
        for i in range(ceil((end-start)/1.88)):
            s=start+i*1.88
            beam(p(-1.255,s,-.608),p(1.255,s,-.608),.082,.087,FRAME)
            beam(p(-1.303,s,2.916),p(1.303,s,2.916),.038,.024,RAIL)
            quad(p(-.787,s-.061,2.462),p(-.787,s+.061,2.462),
                 p(.787,s+.061,2.462),p(.787,s-.061,2.462),LAMP)
        # The white joint is ribbed. Limit the folded profiles to its exposed
        # outer arc and keep the two tunnel openings free of decorative fins.
        for j in range(48):
            a=2*pi*j/48
            if .47<a<2.75 or 3.06<a<4.69 or a>5.96 or a<.32:
                continue
            def rib(r,b,h): return rx+r*cos(a+b),ry+r*sin(a+b),rz+h
            for sign in (-1,1):
                pts=(rib(1.868,sign*.023,.029),rib(1.917,0,.029),
                     rib(1.917,0,2.916),rib(1.868,sign*.023,2.916))
                quad(*pts[::-sign],ZINC)
        _drum(rx,ry,rz-.109,1.951,.086,RAIL,24,bottom=False,top=False)
        _drum(rx,ry,rz-.826,.842,.118,ZINC,12)
        for s in (-1,1):
            beam((rx+.287,ry+s*.212,rz-1.63),(rx+2.966,ry+s*.621,rz-.166),.086,.12,IRON)
        box((rx+3.096,ry,rz+.529),(.029,1.448,.032),STEEL)
        box((rx+2.561,ry-.729,rz+.529),(1.063,.033,.033),STEEL)
    _service_door(rx+1.907,ry,rz,detail)
    _stairs(rx+2.618,ry+.739,rz,.951,5.854,detail)


def _jacket(arm,a,b,r,top,last):
    """Folded roof and kicked lower edges, open where two tubes nest."""
    profile=((-r+.074,-.412,IRON),(r-.074,-.412,STEEL),
             (r,-.32,STEEL),(r,.02,PANEL),(r,top-.11,ZINC),
             (r-.061,top,WHITE),(0,top+.044,WHITE),
             (-r+.061,top,ZINC),(-r,top-.11,PANEL),
             (-r,.02,STEEL),(-r,-.32,STEEL))
    for i,(u,z,ink) in enumerate(profile):
        v,h,_=profile[(i+1)%len(profile)]
        quad(arm.at(u,a,z),arm.at(u,b,z),arm.at(v,b,h),arm.at(v,a,h),ink)
    if last:
        # The rectangular corners extend beyond the circular cabin pivot.
        # The side-wall paint break is collinear, not a corner of the cap.
        cap=[arm.at(u,b,z) for u,z,_ in reversed(profile) if z!=.02]
        kit.cur.add(cap,[tuple(range(len(cap)))],STEEL)


def _loop(arm,a,b,h):
    """Continuous sling from the cable tray to the next fixing."""
    rings=[]
    for j in range(6):
        t=j/5
        grade=arm.grade-4*h*(1-2*t)/(b-a)
        scale=.025/hypot(1,grade)
        ring=[]
        for u,v in ((-.025,0),(0,-scale),(.025,0),(0,scale)):
            s=a+(b-a)*t-grade*v
            ring.append(arm.at(-.79+u,s,-.47-4*h*t*(1-t)+v*(1+grade*arm.grade)))
        rings.extend(ring)
    faces=[tuple(4*i+k for k in f) for i in range(5) for f in _SIDES]
    kit.cur.add(rings,faces,SEAL,len(faces))


def _telescope(arm,detail):
    p,L=arm.at,arm.length
    end=L-.986
    # Only the exposed portion of the two inner sleeves is modelled.
    # The outboard section extends over the jacks even at the parked gates.
    length=end-7.17-1.156
    sections=(1.156,1.156+length*.516,end-7.17,end)
    for j,(a,b) in enumerate(zip(sections,sections[1:])):
        r,top=1.158+j*.074,2.523+j*.087
        if not detail:
            _jacket(arm,a,b,r,top,j==2)
            for side in (-1,1):
                arm.strip(a,b+.004,side*(r-.033),-.422,.181,.196,IRON)
                arm.strip(a,b+.006,side*(r-.004),top-.074,.104,.131,WHITE)
                if j==2:
                    # The obayashi08 side insert is dark green. No inferred
                    # advertising text, logos or emissive colour on its face.
                    arm.strip(a+.395,b-.453,side*(r+.019),1.328,.044,2.378,GREEN)
            if j:
                for u in (-r,r):
                    beam(p(u,a,.006),p(u,a,top),.146,.184,ZINC)
                beam(p(-r-.071,a,top),p(r+.071,a,top),.185,.171,ZINC)
                beam(p(-r-.069,a,-.348),p(r+.069,a,-.348),.19,.335,STEEL)
        else:
            for k in range(1,ceil((b-a)/1.74)):
                s=a+(b-a)*k/ceil((b-a)/1.74)
                for u in (-r+.072,r-.072):
                    beam(p(u,s,top+.01),p(0,s,top+.054),.032,.023,ZINC)
            for side in (-1,1):
                if j==2:
                    for z in (.159,2.511):
                        arm.strip(a+.373,b-.435,side*(r+.046),z,.036,.045,STEEL)
                else:
                    # Hairline joints in the enamel cladding and a lower
                    # water rail, read mostly from the passenger windows.
                    u=side*(r+.005)
                    for k in range(1,ceil((b-a)/1.5)):
                        s=a+(b-a)*k/ceil((b-a)/1.5)
                        if s<2.178:
                            continue
                        pts=(p(u,s-.007,.058),p(u,s+.007,.058),
                             p(u,s+.007,top-.17),p(u,s-.007,top-.17))
                        quad(*pts[::side],'96A1A4')
                    pts=(p(u,a,.017),p(u,b,.017),p(u,b,.057),p(u,a,.057))
                    quad(*pts[::side],STEEL)
                if j:
                    u=side*r
                    for width,s,ink in ((.038,a-.095,SEAL),(.024,a+.092,STEEL)):
                        _rail(p(u,s,-.331),p(u,s,top),.176,width,ink)
                    _rail(p(u,a-.016,top-.051),p(u,a+.366,top-.444),.097,.085,STEEL)
                    box(p(u,a,.036),(.209,.253,.138),IRON)
            if j:
                beam(p(-r,a-.093,top-.017),p(r,a-.093,top-.017),.053,.138,SEAL)
    if not detail:
        return
    # Low points of the festoon cables belong to the moving sections.
    # Their upper ends return to a continuous tray, never to the apron.
    anchor=sections[1]
    arm.strip(1.21,end,-.79,-.465,.139,.139,FRAME)
    for a,b,h in ((anchor,anchor+1.52,.592),(end-3.72,end-2.51,.393),
                  (end-2.51,end-1.47,.286)):
        _loop(arm,a,b,h)
    for i in range(4):
        s=1.571+.109*i
        for side in (-1,1):
            u=side*1.154
            _rail(p(u,s,-.266),p(u,s,2.511),.079,.059,FRAME)
        beam(p(-1.184,s,2.55),p(1.184,s,2.55),.059,.104,FRAME)


def _wheel(arm,s,side,detail):
    """Steering bogie. Bearings are concentric with the tread, on a level axle."""
    def pt(u,v,h):
        x,y,_=arm.at(side*(1.069+u),s+v,0)
        return x,y,G+h
    n=12
    if detail:
        tube(pt(.207,0,.437),pt(.268,0,.437),.116,IRON,8)
        for j in range(6):
            a=2*pi*j/6
            v,h=.169*cos(a),.437+.169*sin(a)
            kit.cur.add([pt(.218,v+.031*cos(k*pi/3),h+.031*sin(k*pi/3))
                         for k in range(6)],[tuple(range(6))[::side]],ZINC)
        return
    rows=[]
    for u,r in ((-.205,.413),(-.161,.455),(.151,.455),(.205,.414),(.215,.239)):
        rows.append([pt(u,r*cos((j+.5)*2*pi/n),max(0.,.437+r*sin((j+.5)*2*pi/n))) for j in range(n)])
    faces=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i)[::side]
           for k in range(len(rows)-1) for i in range(n)]
    faces.extend((tuple(range(n))[::-side],tuple(range(4*n,5*n))[::side]))
    kit.cur.add(sum(rows,[]),faces,TYRE,n*3)
    kit.cur.m[-1]=STEEL


def _bogie(arm,detail):
    p=arm.at
    s=arm.length-3.071
    floor=p(0,s,0)[2]
    def level(u,v,h):
        x,y,_=p(u,s+v,0)
        return x,y,G+h
    if not detail:
        beam(level(-.926,0,.442),level(.926,0,.442),.425,.266,IRON)
        beam(level(-1.571,0,1.066),level(1.571,0,1.066),.57,.261,FRAME)
        beam(level(-.594,0,.551),level(-.691,0,1.041),.457,.206,STEEL)
        beam(level(.594,0,.551),level(.691,0,1.041),.457,.206,STEEL)
        beam(p(-1.536,s,-.507),p(1.536,s,-.507),.503,.221,FRAME)
    for side in (-1,1):
        _wheel(arm,s,side,detail)
        u=side*1.49
        if not detail:
            # A polished ram disappears into a longer painted outer cylinder.
            tube(level(u,0,1.106),p(u,s,-.376),.118,RAIL,8)
            tube(level(u,0,1.122),level(u,0,1.029+(floor-G)*.355),.192,STEEL,8)
            beam(p(u,s,-.648),p(u,s,1.293),.348,.366,WHITE)
            beam(p(u,s,1.235),p(u,s,1.369),.382,.405,STEEL)
        else:
            beam(level(u,0,1.024),level(u,0,1.22),.412,.566,YELLOW)
            for h in (-.531,.679,1.184):
                beam(p(u,s,h-.052),p(u,s,h+.052),.366,.402,IRON)
            tube(p(u,s,1.369),p(u,s,1.517),.089,AMBER,8)
            beam(p(side*1.39,s-.442,-.411),p(u,s-.299,.491),.097,.135,STEEL)
            beam(p(u,s-.296,.484),p(u,s-.166,.484),.136,.191,IRON)
            beam(p(side*1.16,s-.374,-.513),p(side*1.16,s-.227,-.513),.33,.134,IRON)
            beam(p(side*1.16,s-.382,-.513),p(side*1.16,s-.376,-.513),.284,.083,LAMP)


def _cab(center,detail):
    """Rotating head with a service door, wraparound operator's window and AC."""
    x,y,z=center
    if not detail:
        _drum(x,y,z-.48,1.53,.336,FRAME)
        _drum(x,y,z-.144,1.487,2.634,WHITE,bottom=False,top=False)
        _drum(x,y,z+2.49,1.529,.113,IRON,top=False)
        _drum(x,y,z+2.603,1.558,.125,ZINC)
        # A shallow reveal around the steering station on the aft quarter.
        def pt(i,r,h):
            a=(i+1.8)*pi/10
            return x+r*cos(a),y+r*sin(a),z+h
        for j in range(6):
            for lo,hi,ink in ((.891,1.021,FRAME),(1.021,2.085,'2E4452'),
                              (2.085,2.144,FRAME)):
                quad(pt(j,1.518,lo),pt(j+1,1.518,lo),
                     pt(j+1,1.518,hi),pt(j,1.518,hi),ink)
        for j in (0,2,4,6):
            beam(pt(j,1.515,.901),pt(j,1.515,2.143),.091,.079,STEEL)
        # Rectangular throat of the flexible boot; steel ends well before L1.
        box((x-1.302,y,z+1.092),(.618,2.293,2.537),PANEL)
        box((x-1.603,y,z+1.053),(.139,2.339,2.641),IRON)
        box((x-1.193,y,z-.224),(1.58,2.315,.33),FRAME)
        box((x+1.883,y,z-.081),(1.207,1.382,.162),STEEL)
        box((x+2.445,y,z+.994),(.047,1.381,.048),ZINC)
        box((x+1.948,y-.669,z+.994),(1.037,.046,.047),ZINC)
        for k in (-1,1):
            box((x+2.441,y+k*.666,z+.493),(.044,.044,1.01),STEEL)
        box((x-.226,y-.018,z+2.886),(1.217,.972,.316),WHITE)
    else:
        # Shaded inlet and fan screen on the roof, visible from the lounge.
        box((x-.225,y-.51,z+2.892),(.964,.029,.166),IRON)
        for i in range(7):
            u=x-.619+i*.13
            quad((u,y-.529,z+2.812),(u+.015,y-.529,z+2.812),
                 (u+.015,y-.529,z+2.972),(u,y-.529,z+2.972),RAIL)
        _drum(x-.304,y,z+3.031,.353,.036,FRAME,12,bottom=False)
        _drum(x-.304,y,z+3.066,.088,.032,STEEL,10,bottom=False)
        for j in range(-2,3):
            u=x-.304+j*.092
            d=.326-.024*abs(j)
            quad((u,y-d,z+3.071),(u+.015,y-d,z+3.071),
                 (u+.015,y+d,z+3.071),(u,y+d,z+3.071),STEEL)
        _drum(x+.975,y-.588,z+2.719,.109,.092,FRAME,8,bottom=False)
        _drum(x+.975,y-.588,z+2.808,.084,.135,AMBER,8,bottom=False)
        for v in (-1,1):
            box((x-1.448,y+v*1.127,z+1.13),(.204,.094,2.081),RAIL)
            box((x-1.432,y+v*1.193,z+2.054),(.275,.109,.167),FRAME)
            box((x-1.436,y+v*1.251,z+2.049),(.22,.014,.114),LAMP)
        for h in (.487,.102):
            box((x+2.445,y,z+h),(.034,1.359,.034),STEEL)
            box((x+1.949,y-.669,z+h),(1.035,.033,.033),STEEL)
        beam((x+1.438,y-.584,z-.375),(x+2.345,y-.584,z-.149),.07,.066,IRON)
        beam((x+1.438,y+.584,z-.375),(x+2.345,y+.584,z-.149),.07,.066,IRON)
    _service_door(x+1.427,y,z,detail)


def _seal(door,gate):
    """Flex only the textile bellows and fender against the real L1 profile.

    Each contact point is projected independently onto the corresponding
    aircraft's analytic skin. A 31 mm soft compression accommodates the
    faceting at the crown. The rigid plate stops 165 mm outboard of the sill.
    """
    x,y,z=door
    skin=island.port_skin if gate==20 else fleet.port_skin
    base=_reference(GATES[gate])
    def edge(u,h):
        v=skin(gate,y+u-base,z+h)
        if v is None:
            raise ValueError(f'gate {gate}: boot misses hull at {y+u}, {z+h}')
        return v-.031,y+u,z+h
    top=2.213 if z>G+4 else 2.092
    half=((-1.067,-.068),(-1.068,.287),(-1.037,.73),(-1.018,1.102),
          (-.992,1.457),(-.961,1.683),(-.903,top-.232),
          (-.816,top-.111),(-.673,top-.046),(-.466,top-.013))
    outline=half+((0.,top),)+tuple((-u,h) for u,h in reversed(half))
    # The 737 nose narrows towards the windscreen, and the A350 visor
    # extends aft of the last pane. Fit the lip between the flight deck
    # and the first cabin window, leaving the steel throat wide.
    model=island.stand()['model'] if gate==20 else fleet.stands()[gate]['model']
    fore=.59 if model in ('B738','B38M') else .675 if model.startswith('A35') else .815
    points=[edge(u*(fore if u<0 else .815),h) for u,h in outline]
    # Neoprene contact seam followed by alternating weather folds.
    prev=points
    for t,relief,ink in ((.068,0.,TYRE),(.104,.02,SEAL),(.174,.076,'545B5E'),
                         (.272,0.,'3C4349'),(.379,.078,'5B6267'),
                         (.486,0.,'41484D'),(.593,.082,'60696D'),
                         (.7,0.,'41494F'),(.806,.075,'636A6D'),
                         (.909,0.,'474F52'),(1.,.065,'5A6265')):
        ring=[(a+(x+1.21-a)*t,b+(y+u-b)*t+relief*u,c+relief*max(0,h-1.14))
              for (a,b,c),(u,h) in zip(points,outline)]
        for i in range(len(prev)-1):
            quad(prev[i],ring[i],ring[i+1],prev[i+1],ink)
        prev=ring
    # Rubber bumper and floor seal follow the double curvature at sill level.
    for j in range(8):
        a,b=1.081*(j/4-1),1.081*((j+1)/4-1)
        for h,k,ink in ((-.227,-.081,TYRE),(-.081,0,SEAL)):
            p,q,r,s=edge(a,h),edge(b,h),edge(b,k),edge(a,k)
            quad(p,s,r,q,ink)
        for h,ink in ((0,'424950'),(-.227,TYRE)):
            ring=(edge(a,h),(x+.223,y+a,z+h),(x+.223,y+b,z+h),edge(b,h))
            quad(*ring[::1 if h==0 else -1],ink)
    for u in (-1.081,1.081):
        quad(edge(u,0),edge(u,-.227),(x+.223,y+u,z-.227),(x+.223,y+u,z),TYRE)
    box((x+.8,y,z-.134),(1.27,2.138,.257),FRAME)
    box((x+.697,y,z-.017),(1.051,1.927,.040),STEEL)


def _parked(door,detail):
    """Retracted hood and a latched roller shutter, with a clear stand centre."""
    x,y,z=door
    if not detail:
        box((x+.955,y,z+1.132),(.485,2.18,2.386),SEAL)
        box((x+.712,y,z+1.102),(.093,1.837,2.134),STEEL)
        box((x+.968,y,z-.137),(.743,2.297,.267),TYRE)
        box((x+.572,y,z-.114),(.074,1.992,.129),YELLOW)
        return
    for j in range(3):
        u=x+.791+.148*j
        for k in (-1,1):
            box((u,y+1.098*k,z+1.163),(.083,.069,2.362),FRAME)
        box((u,y,z+2.344),(.083,2.257,.079),FRAME)
    for j in range(11):
        box((x+.662,y,z+.177+.182*j),(.017,1.828,.017),IRON)
    for j in range(8):
        v=y-.816+j*.229
        quad((x+.534,v,z-.17),(x+.534,v+.077,z-.17),
             (x+.534,v+.142,z-.054),(x+.534,v+.065,z-.054),SEAL)


def _mouth(gate,door,detail):
    cx,y,z=door
    center=cx+POD,y,z
    arm=_Span((ROOT_X,ROOT_Y,ROOT_Z),center)
    _telescope(arm,detail)
    _bogie(arm,detail)
    _stairs(center[0]+2.043,y+.691,z,.782,(z-G)*1.029,detail)
    if not gate:
        _parked(door,detail)
    elif not detail:
        _seal(door,gate)


def _reference(g):
    # Retain the varying stops of the original widebody models. Side and
    # turning stands use the standard mechanics in the aircraft frame.
    return g.template_y


def _doors():
    result={}
    for gate,plane in {**fleet.stands(),20:island.stand()}.items():
        g=GATES[gate]
        x,y,z=plane['door']
        u,v=g.local(x,y,aircraft=True)
        result[gate]=u,_reference(g)+v,z
    return result


def _numbers():
    """Small apron-side identifiers below the glazing, as at gate 18.

    Reuse the gate numerals in one draw. This avoids per-number copies of
    the corridor and adds no images to the atlas.
    """
    batch(PREFIX+'numbers.close',54)
    for gate,g in GATES.items():
        start=len(kit.cur.v)
        link,_=_link(g)
        for side in (-1,1):
            normal=(link.dy*side,-link.dx*side)
            center=link.at(side*1.312,3.79,.287)
            kit.sign(center,.318,.255,normal,'air_gate'+str(gate))
            def tag(a,b):
                return kit.add(center,(-normal[1]*a,normal[0]*a,b))
            quad(tag(.159,-.127),tag(.228,-.127),tag(.228,.127),tag(.159,.127),YELLOW)
        g.place(kit.cur,start,origin=(0.,108.27))


def build():
    import wingin
    doors=_doors()
    shared={}
    def place(key,g,on_plane,far,draw,*args):
        if on_plane:
            angle=g.stand_heading
            origin=(0.,_reference(g))
            if draw is _cab:
                x,y,z=args[0]
                anchor=(*g.aircraft(x,y-origin[1]),z)
            else:
                anchor=g.stand_x,g.stand_y,0.
        else:
            angle=g.heading
            origin=(0.,108.27)
            anchor=g.x,g.y,0.
        # Mesh instances can translate but cannot rotate. Only reuse a
        # prototype with the same heading, sill and bridge articulation.
        if angle:
            axis='_r%d'%round(angle*180/pi)
            key=key[:-6]+axis+'.close' if key.endswith('.close') else key+axis
        if key in shared:
            duplicate(PREFIX+key,kit.sub(anchor,shared[key]),far)
        else:
            shared[key]=anchor
            batch(PREFIX+key,far)
            draw(*args)
            g.place(kit.cur,aircraft=on_plane,origin=origin)
    for gate,g in GATES.items():
        door=doors.get(gate,(1.63,133.71,G+4.07))
        if wingin.boarding_bridge(g,door):continue
        cabin=(door[0]+POD,door[1],door[2])
        pose='parked' if gate not in doors else '%.3f_%.3f_%.3f'%(door[0],door[1],door[2]-G)
        pose+='_%d'%round(_reference(g)*1000)
        fixed=f'fixed{gate}'  # each surveyed span has its own start and bearing
        for detail,far,suffix in ((False,279,''),(True,48,'.close')):
            place(fixed+suffix,g,False,far,_fixed,g,detail)
            place('cab'+suffix,g,True,far,_cab,cabin,detail)
            place('arm.'+pose+suffix,g,True,far,_mouth,gate if gate in doors else 0,door,detail)
    _numbers()
