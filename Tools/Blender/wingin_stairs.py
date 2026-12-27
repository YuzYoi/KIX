"""Occupied rear stand portals from the 2F bridge to the 3F gallery.

The cross-section p101_KAN__173 and the North Wing photographs in
https://pattayalife.net/archives/73027 support the level change, paired
stair and escalator, pale panel walls, glass and red return belt. The
handing of each rise, stair dimensions, finishes and number of steps
are fitted to the project's gate grid, station beams and floor heights.
"""

from math import cos, sin, pi
import kit
from kit import (batch, beam, block, box, duplicate, lightbox, quad, ramp,
                 tube, walk)
from airside import F, U, STOPS
from gate_layout import GATES
from wingin import ALLOY, BACK, GLASS, LAMP, MIST, SEAL, STEEL, WHITE, _deck

# Axis along the rise, in world coordinates. Keep the three end-of-pier
# turnarounds on land and away from the approach to the tip shuttle.
OUT = {1:-1, 3:-1, 4:-1, 5:1, 35:1, 36:-1}
BASE, RUN = 3.6, 12.
TOP, END = BASE+RUN, BASE+RUN+3.78
STEPS, BELT = 83.27, 85.38
ESC_WIDTH, COUNT = 1.04, 35
PITCH = RUN/COUNT
LOW, HIGH = BACK+.07, 86.34
WIDTH = 2.137
FLOOR = 'floor:96958F'


def landing(g):
    return g.x+OUT[g.number]*TOP,BELT,U


def openings(side):
    for gate,d in OUT.items():
        x=GATES[gate].x
        if x*side>0:yield tuple(sorted(((x+d*TOP)*side,(x+d*END)*side)))


def cut(x,side):
    """A portal through the service pier on one side of this stand only."""
    return any(abs(GATES[i].x-x)<.001 and s==side for i,s in OUT.items())


def service_strip(side,end):
    """Partition the old 2F no-access strip without opening to departures.

    The blocked area below a flight starts just past its first risers.
    An exact floor-level block across the comb would stop a walking disc
    while it is still within 24 cm of the level 2 floor.
    """
    start=144.
    def stop(a,b,y,z):
        l,r=sorted((a*side,b*side))
        block(l,y,r,z,F)
    for gate in sorted(OUT,key=lambda i:abs(GATES[i].x)):
        x=GATES[gate].x*side
        if x<0:continue
        v=OUT[gate]*side
        l,r=sorted((x-v*WIDTH,x+v*(BASE+.8)))
        stop(start,l,80,88.6)
        stop(l,r,HIGH-.008,88.6)
        stop(x+v*WIDTH,x+v*(BASE+.8),80,LOW+.008)
        for s in (-1,1):
            stop(x+s*1.20,x+s*WIDTH,80,80.14)
        start=r
    stop(start,end,80,88.6)


def paths(g,y=BELT):
    """Bridge end, lower lobby, flight and turn into the walking gallery."""
    x,d=g.x,OUT[g.number]
    t=x+d*(TOP+1.94)
    return [(x,y,F),(x+d*BASE,y,F),(x+d*TOP,y,U),(t,y,U),(t,80.84,U)]


def build():
    """Endpoints are tangent to level ground at each end of both rises."""
    for s in (-1,1):
        kit.prototype('wingin.flights.'+str(s))
        _room_detail(s)
        _treads(s)
        kit.prototype('wingin.lights.flights.'+str(s))
        _room_lights(s)
    for gate,d in OUT.items():
        x=GATES[gate].x
        batch(f'wingin.landing.{gate}',178)
        _wall(x,d)
        duplicate('wingin.flights.'+str(d),(x,0,0),87)
        duplicate('wingin.treads.'+str(d),(x,0,0),87)
        duplicate('wingin.lights.flights.'+str(d),(x,0,0),79)
        _deck(x+d*TOP,x+d*END,BACK,86.40,FLOOR)
        box((x,79.86,F-.251),(2.60,.28,.502),FLOOR,caps=(True,True))
        walk(x-1.08,79.72,x+1.08,80,F)
        # A round shoulder can graze the last 50 mm of the angled fixed
        # handrail even with a full foot disc on the straight threshold.
        for s in (-1,1):
            u=x+s*1.105
            block(u-.028,79.681,u+.028,79.762,F)
        for y,w,v in ((STEPS,1.97,0),(BELT,ESC_WIDTH,.49)):
            a,b=x+d*BASE,x+d*TOP
            # The folded stringer and the lower return drum project inwards
            # from the tread edge. Measure the shoulders at the trim.
            clear=w-(.06 if v else .02)
            ramp(a,y,F,b,y,U,clear,v)
            for s in (-1,1):
                e=y+s*(w/2+.055)
                r=.084 if v else .060
                extension=.812 if v else .717
                i,j=sorted((a-d*extension,a+d*.64))
                block(i,e-r,j,e+r,F)
                i,j=sorted((b-d*.64,b+d*extension))
                block(i,e-r,j,e+r,U)
        a,b=sorted((x+d*TOP,x+d*END))
        block(a,HIGH-.008,b,86.50,U)
        block(x+d*END-.057,BACK,x+d*END+.057,86.48,U)


def _treads(d):
    """One moving prototype per travel direction, in local gate coordinates.

    Match Terminal.metal's .49 m/s drive. The fitted 12 m run rises at
    .575, within a millimetre per wrap of the shader's 30 degree grade.
    Keep only the moving surfaces in the swept bounds for this batch.
    """
    name='wingin.treads.'+str(d)
    kit.prototype(name)
    kit.world.setdefault('steps',{})[name]=[2 if d>0 else 3,d*BASE,PITCH]
    rise=(U-F)/COUNT
    lo,hi=BELT-ESC_WIDTH/2,BELT+ESC_WIDTH/2
    profile=((0,-rise-.002,'48525B'),(0,-.014,'F2BD38'),
             (-.009,-.009,'F2BD38'),(-.009,0,'F2BD38'),
             (-.004,.004,'F2BD38'),(.031,.004,'F2BD38'),
             (.033,0,'586063'),(PITCH,0,None))
    for i in range(COUNT):
        t=BASE+i*PITCH
        z=F+(i+.5)*rise+.004
        for (u,h,ink),(v,k,_) in zip(profile,profile[1:]):
            a,b=d*(t+u),d*(t+v)
            quad(*((a,lo,z+h),(b,lo,z+k),(b,hi,z+k),(a,hi,z+h))[::d],
                 'up:'+ink)
        for y in (lo+.004,hi-.021):
            a,b=d*(t+.033),d*(t+PITCH)
            quad(*((a,y,z+.002),(b,y,z+.002),(b,y+.017,z+.002),
                   (a,y+.017,z+.002))[::d],'up:D9AA3A')


def _fixed(d,y,width):
    """One half-rise tolerance around the continuous walking grade."""
    n=40
    rise=(U-F)/n
    run=RUN/n
    half=width/2
    def surface(t,z,v,h,w,m):
        a,b=(t+BASE)*d,(v+BASE)*d
        quad(*((a,y-w,z),(b,y-w,h),(b,y+w,h),(a,y+w,z))[::d],m)
    for i in range(1,n+1):
        t=(i-.5)*run
        v=min(RUN,(i+.5)*run)
        h=F+i*rise
        surface(t,h-rise,t,h-.021,half,'AAAFB0')
        surface(t,h-.021,t,h,half,'666E70')
        surface(t,h,t+.035,h,half,'666E70')
        surface(t+.035,h,v,h,half,'floor:D4D1CB')


def _steps(d,y,width,auto):
    half=width/2
    if not auto:_fixed(d,y,width)
    beam((BASE*d,y,F-.466),(TOP*d,y,U-.466),width+.19,.547,'metal:808B90')
    for s in (-1,1):
        # Full-depth folded steel stringer, with a continuous lower apron.
        side=y+s*(half+.055)
        def pt(t,h,offset=0):
            return (BASE+t)*d,side+s*offset,F+h+max(0,min(t,RUN))*(U-F)/RUN
        beam(pt(0,-.247),pt(RUN,-.247),.11,.78,ALLOY)
        beam(pt(0,.206),pt(RUN,.206),.117,.091,STEEL)
        if auto:
            _red_belt(pt)
        else:
            tube(pt(0,1.007),pt(RUN,1.007),.036,STEEL,8,caps=(False,False))
            for k in range(7):
                t=RUN*k/6
                tube(pt(t,.201),pt(t,.995),.024,ALLOY,6,caps=(False,False))
            if s==1:
                quad(pt(0,.241),pt(RUN,.241),pt(RUN,.972),pt(0,.972),GLASS)
            for t,r in ((0,-1),(RUN,1)):
                v=t+r*.66
                tube(pt(t,1.007),pt(v,1.007),.036,STEEL,8,caps=(False,False))
                tube(pt(v,1.007),pt(v,.046),.036,STEEL,8,caps=(False,False))
                box(pt(v,.03),(.108,.108,.06),ALLOY)
    if auto:
        for t,s in ((0,-1),(RUN,1)):
            x=d*(BASE+t+s*.504)
            z=U if t else F
            box((x,y,z+.006),(1.008,width+.06,.012),'metal:sill:858D8E',caps=(False,True))
            # A fixed comb covers the full half-pitch of travel at each end.
            comb=d*(BASE+t-s*.265*PITCH)
            box((comb,y,z-(.009 if t else .018)),(.532*PITCH,width+.018,.035),STEEL)
            if t:
                box((d*(TOP-.49*PITCH),y,U-.117),(.024,width,.233),SEAL)
            lip=d*(BASE+t-.452*PITCH) if t else x+d*.46
            box((lip,y,z+(.012 if t else .016)),(.061,width,.009),'EBC655')
            for k in (-1,1):
                box((x,y+k*(half-.022),z+.014),(1.,.026,.008),'E6B949')


def _red_belt(pt):
    """Glass side, rounded red rubber belt and return drum at both ends."""
    belt='B44340'
    under='443D40'
    quad(pt(0,.227),pt(RUN,.227),pt(RUN,.956),pt(0,.956),GLASS)
    beam(pt(0,.960),pt(RUN,.960),.066,.046,under)
    beam(pt(0,1.002),pt(RUN,1.002),.084,.049,belt)
    for t,s in ((0,-1),(RUN,1)):
        end=t+.448*s
        box(pt(t+.382*s,.124),(.765,.144,.248),ALLOY)
        box(pt(t+.715*s,.146),(.123,.162,.206),SEAL)
        box(pt(t+.715*s,.182),(.130,.168,.026),'light:84D795')
        quad(pt(t,.243),pt(end,.243),pt(end,.972),pt(t,.972),GLASS)
        beam(pt(t,.961),pt(end,.961),.066,.044,under)
        beam(pt(t,1.002),pt(end,1.002),.084,.049,belt)
        center=pt(end,.674)
        # A single sheet on the curved end, without a double glass interface.
        for i in range(10):
            def point(j,r,offset=0):
                a=j*pi/10
                return pt(end+s*r*sin(a),.674+r*cos(a),offset)
            kit.tri(center,point(i,.296),point(i+1,.296),GLASS)
            for a,b,c,e,m in ((.353,-.042,.353,.042,belt),
                               (.353,.042,.304,.042,belt),
                               (.304,.042,.304,-.042,under),
                               (.304,-.042,.353,-.042,belt)):
                quad(point(i,a,b),point(i+1,a,b),point(i+1,c,e),point(i,c,e),m)
        beam(pt(end,.346),pt(end-s*.181,.224),.084,.049,belt)


def _wall(x,d):
    """Enclose the old hollow service bay and cap every side of the portal."""
    z=U+3.07
    # Restore the short part of the liner on the carved side of the bay.
    box((x+d*2.18,81.375,F+1.885),(.086,1.51,3.77),ALLOY)
    for s in (-1,1):
        box((x+s*1.701,79.86,F+1.565),(.898,.280,3.13),'metal:8F9B9F')
        box((x+s*1.254,79.938,F+1.240),(.089,.135,2.48),STEEL)
        box((x+s*2.108,81.09,F+.098),(.061,2.18,.196),ALLOY)
        # The existing service strip's side facing the apron was open.
        # Close these bays as real windows instead of showing an empty reveal.
        u=x+s*4.415
        quad((u-2.185,80.296,F+.22),(u+2.185,80.296,F+.22),
             (u+2.185,80.296,F+3.77),(u-2.185,80.296,F+3.77),GLASS)
        box((u,80.285,F+1.995),(.064,.15,3.55),STEEL)
        box((u,80.285,F+.893),(4.36,.132,.084),STEEL)
    box((x,79.86,F+2.8065),(2.504,.28,.647),ALLOY)
    # The wing header covers the preceding 620 mm to the same soffit.
    box((x,81.36,F+3.205),(4.30,1.48,.15),WHITE)
    box((x,79.916,F+.016),(2.454,.168,.032),'metal:sill:929493')
    box((x,82.029,(F+3.28+U-.42)/2),(4.29,.102,U-F-3.28-.42),WHITE)
    # Stop 3 returns very close to the upper end wall of stand 36.
    # Step in above the existing liner rather than overlap its glass.
    rear=1.795 if x==GATES[36].x else WIDTH
    if rear<WIDTH:
        box((x-d*(rear+WIDTH)/2,84.24,F+3.8275),
            (WIDTH-rear,4.36,.115),WHITE)
    box((x-d*(rear+.043),84.24,(F+3.77+z)/2),(.086,4.36,z-F-3.77),WHITE)
    forward=(WIDTH+END)/2
    box((x+d*forward,82.07,(F+U-.42)/2),(END-WIDTH,.12,U-F-.42),WHITE)
    back=(END-rear)/2
    box((x+d*back,HIGH+.06,(F+z)/2),(END+rear,.12,z-F),WHITE)
    if rear<WIDTH:
        box((x-d*(rear+WIDTH)/2,HIGH+.06,F+1.885),
            (WIDTH-rear,.12,3.77),WHITE)
    box((x+d*END,84.255,(F+z)/2),(.114,4.29,z-F),WHITE)
    box((x+d*END-d*.061,84.255,U+.066),(.019,4.22,.132),ALLOY)
    # Fit the station canopy on 5/36. Never install a second ceiling there.
    a,b=sorted((x-d*rear,x+d*END))
    l,r=(STOPS[2]-28.8,STOPS[2]+18.5)
    if x<0:l,r=-r,-l
    def roof(u,v,hi):
        if v>u:
            kit.continuous_x(((u+v)/2,(hi+BACK)/2,z+.122),(v-u,hi-BACK,.244),'roof:BFC7C6')
    roof(a,min(l,b),86.46)
    roof(max(a,l),min(b,r),82.785)
    roof(max(a,r),b,86.46)
    # Upper sign faces the direction of ascent, lower one the bridge.
    turn='wingin_way_arrive_'+('right' if d>0 else 'left')
    lightbox((x,81.928,F+2.675),2.842,.543,(0,-1),turn,depth=.102)
    lightbox((x+d*(END-.118),84.255,U+2.457),2.851,.544,(-d,0),turn,depth=.094)
    # The two fixed headers have brackets backed by the partition.
    box((x,81.997,F+2.675),(2.68,.04,.397),ALLOY)
    box((x+d*(END-.061),84.255,U+2.457),(.042,2.63,.399),ALLOY)


def _room_detail(d):
    _steps(d,STEPS,1.97,False)
    _steps(d,BELT,ESC_WIDTH,True)
    # A continuous metal apron between the paired flights covers the
    # machinery trench, terminating flush with the comb plates.
    y=(84.365+84.724)/2
    beam((BASE*d,y,F-.087),(TOP*d,y,U-.087),.415,.425,ALLOY)
    beam((BASE*d,y,F+.166),(TOP*d,y,U+.166),.418,.034,STEEL)
    # Converging panel joints are flush with the 2F and 3F skirting.
    for j in range(1,12):
        u=-WIDTH+j*(END+WIDTH)/12
        box((d*u,HIGH-.003,(F+U+3.07)/2),(.012,.006,U-F+3.07),MIST)
        if u>WIDTH:
            box((d*u,LOW+.003,(F+U)/2),(.012,.006,U-F),MIST)
    for h in (2.47,4.94,6.9,8.52):
        rear=1.795 if h>=3.77 else WIDTH
        box((d*(END-rear)/2,HIGH-.003,F+h),(END+rear,.006,.012),MIST)
        if h<6.89:
            box((d*(END+WIDTH)/2,LOW+.003,F+h),(END-WIDTH,.006,.012),MIST)
    for t,z in ((-.80,F),(TOP+.99,U)):
        # Stainless corner guards and a short return under the handrail.
        box((d*(t+1.045),HIGH-.008,z+.068),(3.46,.016,.136),ALLOY)
    for side in (-1,1):
        for z in (F+.68,F+1.98):
            box((side*1.34,80.025,z),(.063,.081,.104),SEAL)


def _room_lights(d):
    box((0,80.79,F+3.096),(2.24,.263,.068),LAMP)
    # Two wall strips follow the grade instead of a row at a fixed floor.
    for t in (1.2,4.2,7.2,10.2,13.2,16.2,18.3):
        x=t*d
        z=min(U+2.88,F+3.24+max(0,t-BASE)*(U-F)/RUN)
        box((x,HIGH-.143,z+.047),(1.21,.287,.095),ALLOY)
        box((x,HIGH-.165,z-.014),(1.181,.21,.031),LAMP)
    for u in (-.1,5.7,11.55,17.5):
        box((u*d,84.17,U+3.036),(.264,2.386,.068),LAMP)
