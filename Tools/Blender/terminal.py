"""T1 center. AIJ 1996 pp.2–3 fig.6 gives spacing, span and tube diameters.
Other elevations/offsets below are fitted or estimated, not surveyed dimensions.
Coordinates +X south, +Y airside and +Z up. Camera and walk coordinates are feet.
"""
from kit import *
from math import ceil
from grove import tree
import bearings, airfoils

B=14.4
SPAN=82.8
F3_PUBLIC=-5.0  # public gallery; the airside passport landing is at -4.8
F2=-11.7
F1=-18.6
# 318 m main building including the two wing roots; 20 full 14.4 m
# structural bays across the front. All reference planes are metric.
BAYS=range(-10,10)
WALL=10*B
LIMIT=WALL-.39
# A to H, station-facing entrances. Opposite sides of a common forecourt.
DOORS=(-122.4,-79.2,-64.8,-7.2,7.2,64.8,79.2,122.4)
LINK_IDS=(-4,-2,0,1,3,5)
LINK_X=-B
LINK_GLASS=2.20
LINK_HALF=2.30
LINK_AXES=tuple(round(LINK_X+2*B*i,2) for i in LINK_IDS)
CORE_X=-18.6
CORE_Y=-4.8
OCHRE_Y=-15.66
LIFT_X,LIFT_Y=18.20,CORE_Y
CORE_AXES=(-133.8,-85.0,-18.6,18.6,85.0,133.8)
RED_AXES=tuple(LIFT_X if x==18.6 else x for x in CORE_AXES)
LIFT_HALF=1.45
LIFT_FACE=CORE_Y+1.48
ARCADE_EDGE=-.8
DEPTH=27
RUN=11.7*sqrt(3)
TOP=-23.6+RUN
# The lower and express escalators run along the glazed kerb wall. The
# upper hall has a continuous curb-side gallery with four well openings.
FLIGHT_Y=-23.45
LOW_JOIN=-20.01
HIGH_JOIN=-17.1
ARRIVAL_TOP=12.20
ARRIVAL_BASE=ARRIVAL_TOP+(F2-F1)*sqrt(3)
EXPRESS=((60.,-1),(84.,1))
CORAL='wall:EFA18D'
PINK='wall:EBAF9D'
TEAL='metal:237765'
WHITE='metal:DAE1E3'
CHROME='metal:A1ADB1'
DARK='metal:364651'
FLOOR='floor:C8C3BB'
GLASS='glass:92D3D8'
GLOW='light:FFF5D9'
AMBER='wall:EDB346'

# Through openings are shared by the interior wall, its second skin, and
# the walking surface. Metres fitted to the 14.4 m frame and the plans in
# Osaka Customs' KIX T1 guide (pp 6-7) and KAR completion report (pp 16–34).
# https://www.customs.go.jp/osaka/kanku_t1_tetsuzuki.pdf
# https://kar.or.jp/review/seminar/関西国際空港t1-リノベーション完成報告/
CLAIM_DOORS=tuple((x-3.78,x+3.78) for x in (-79.2,7.2,136.8))
PUBLIC_LANDING=(-43.2,-21.6)
DOMESTIC_FRONT=(28.8,WALL)
SOUTH_BAGS=(8.,53.6)
SOUTH_DEPART=(39.,53.6)
ARRIVAL_WINDOW=9*B


def solid_intervals(lo,hi,cuts):
    """Pieces of [lo, hi] outside a sorted sequence of openings."""
    for a,b in cuts:
        if hi<=a or b<=lo:continue
        if a-lo>1e-5:yield lo,a
        lo=max(lo,b)
    if hi-lo>1e-5:yield lo,hi


def rail(a,b,z,step=1.55,color=TEAL,*,ends=True):
    d=(*sub(b,a),0)
    n=math.ceil(math.dist(a,b)/step)
    v=mul(d,1/n)
    p=(*a,z)
    q=(*b,z)
    tube(add(p,(0,0,1.12)),add(q,(0,0,1.12)),.04,color)
    beam(add(p,(0,0,.082)),add(q,(0,0,.082)),.074,.16,CHROME)
    quad(add(p,(0,0,.13)),add(q,(0,0,.13)),add(q,(0,0,1.08)),add(p,(0,0,1.08)),GLASS)
    for i in (range(n+1) if ends else range(1,n)):
        k=add(p,mul(v,i))
        box(add(k,(0,0,.56)),(.045,.045,1.12),CHROME)


def guard_runs(y,z,lo,hi,openings,step=1.62):
    """Continuous rails between the actual bridge, escalator and lift edges."""
    start=lo
    for a,b in sorted(openings):
        if a>start:
            rail((start,y),(a,y),z,step,ends=False)
        start=max(start,b)
    if start<hi:
        rail((start,y),(hi,y),z,step,ends=False)


def slab(x1,y1,x2,y2,z,h=.84,side=CORAL,tile=FLOOR):
    x,y=(x1+x2)/2,(y1+y2)/2
    # One shared cut between the structural slab and the 46 mm tile bed.
    # The interior interface has no visible faces, including at open ends.
    box((x,y,z-h/2-.046),(x2-x1,y2-y1,h),side,caps=(True,False))
    box((x,y,z-.023),(x2-x1,y2-y1,.046),tile,caps=(False,True))


def lift_slab(x1,y1,x2,y2,z):
    """Trim both the tile and the structure around the working hoistway."""
    l,r=LIFT_X-LIFT_HALF,LIFT_X+LIFT_HALF
    assert x1<l<r<x2 and y1<LIFT_Y-LIFT_HALF and y2>LIFT_FACE
    for a,b,c,d in ((x1,y1,l,y2),(r,y1,x2,y2),
                    (l,y1,r,LIFT_Y-LIFT_HALF),(l,LIFT_Y+1.44,r,y2)):
        slab(a,b,c,d,z)


def board(x,y,z,w,h,key,face=(0,-1),hang=0):
    dx,dy=face
    lightbox((x,y,z),w+.046,h+.046,face,'k_'+key,depth=.137,trim=.023)
    if hang:
        for s in (-1,1):
            a=(x+dy*w*s*.38,y+dx*w*s*.38,z+h/2)
            tube(a,add(a,(0,0,hang)),.022,DARK,6)


# KAN_E_139 (folio 98). Read the outer skin and lower chord separately,
# using the two supports as the 82.8 m reference. The drawing is schematic.
# y, skin, lower chord. The edges continue to the p073 KAN_DW_079 profile.
PROFILE=[(-43,8.9,6.89),(-27,7.7,5.12),(-7.2,8.32,4.93),
         (0,9.2,5.5),(7.2,10.4,6.3),(14.4,11.8,7.7),(21.6,13.5,9.34),
         (28.8,14.9,10.9),(36,16.2,12.25),(43.2,17.5,13.4),(50.4,18.6,14.3),
         (57.6,19.0,14.65),(64.8,18.2,14.1),(72,16.6,12.7),(75.6,15.5,11.45),
         (79.2,14.1,10.05),(82.8,12.3,8.5),(90,8.67,5.63),(98,6.5,4.02),(104,6.9,4.7)]


def profile(y,axis):
    def slope(i):
        a,b=PROFILE[max(i-1,0)],PROFILE[min(i+1,len(PROFILE)-1)]
        return (b[axis]-a[axis])/(b[0]-a[0])
    for i,p in enumerate(PROFILE[:-1]):
        q=PROFILE[i+1]
        if y<=q[0]:
            w=q[0]-p[0]
            t=(y-p[0])/w
            return p[axis]+(q[axis]-p[axis])*t*t*(3-2*t)+w*t*(1-t)*(slope(i)*(1-t)-slope(i+1)*t)
    return PROFILE[-1][axis]


def roof(y):
    return profile(y,1)


def diffuser_width(y):
    # Conditional photo fit (nkh_6). The 14.4 m separation of adjacent
    # edges constrains depth. Project the centre strip at that depth.
    # The near end without a second edge is an extrapolation.
    near,far=1.97+.0516*y,3.24+.062*(79.2-y)
    return min(near,far)-.33*max(0,1-abs(near-far)/1.32)**2


def diffuser_edge_drop(y):
    def ease(t):
        t=max(0,min(1,t))
        return t*t*(3-2*t)
    return 2.46-.58*ease((y-27)/31)+.20*ease((y-66)/13.2)


def diffuser_height(y,u=0):
    return roof(y)-diffuser_edge_drop(y)+.64*(1-u*u)


def truss():
    # Two upper chords, one lower chord and alternating diagonals.
    ys=[-41.4]+[3.6*i for i in range(-11,29)]+[104.0]
    def depth(y):
        return roof(y)-.56-profile(y,2)
    def upper(s,y):
        return (s*depth(y)*.478,y,roof(y)-.56)
    def lower(y):
        return (0,y,roof(y)-.56-depth(y))
    batch('Main truss')
    for i,(a,b) in enumerate(zip(ys,ys[1:])):
        c=(a+b)/2
        tube(lower(a),lower(b),.2032,WHITE,10)
        for s in (-1,1):
            tube(upper(s,a),upper(s,b),.1337,WHITE)
            if a<0:
                # daas01: Canyon V feet coincide with the 3.6 m grid and
                # the -3.6 m bearing. Each bay owns exactly two diagonals
                # to the midpoint of the actual straight upper chord.
                head=mul(add(upper(s,a),upper(s,b)),.5)
                for t in (a,b):
                    tube(lower(t),head,.0699,WHITE,6)
            else:
                for t in (a,b):
                    tube(lower(c),upper(s,t),.0699,WHITE,6)
        tube(upper(-1,a),upper(1,a),.064,WHITE,6)
        if i%2==0:
            tube(upper(1,a),upper(-1,b),.045,CHROME,5)
        # Cross-purlins and aluminum roof lining, clear skylight over the Canyon.
        # Continuous folded H-section, including 4 mm exposed arrises.
        # Profile at the bay line: across the beam and down from the roof.
        top,web,base_flange='metal:B8BFBE','metal:858889','metal:C2C7C5'
        section=((-85,135,top),(85,135,top),(89,139,top),(89,161,top),
                 (13,161,web),(13,413,base_flange),(90.5,413,base_flange),(90.5,439,base_flange),
                 (86.5,443,base_flange),(-86.5,443,base_flange),(-90.5,439,base_flange),(-90.5,413,base_flange),
                 (-13,413,web),(-13,161,top),(-89,161,top),(-89,139,top))
        h=roof(a)
        for (u,r,m),(v,s,_) in zip(section,section[1:]+section[:1]):
            y,z=a+u*.001,h-r*.001
            yy,zz=a+v*.001,h-s*.001
            quad((0,y,z),(B,y,z),(B,yy,zz),(0,yy,zz),m)
        mat='glass:C8E6EF' if -27<a<-.5 else 'roof:B4ADA5'
        # Lap only opaque panels over float32 seams between instanced bays.
        edge=B if mat.startswith('glass') else B+.00025
        quad((0,b,roof(b)),(edge,b,roof(b)),(edge,a,roof(a)),(0,a,roof(a)),mat)
        if mat.startswith('glass'):
            for j in range(8):
                u=j*1.8
                beam((u,a,roof(a)-.12),(u,b,roof(b)-.12),.073,.21,WHITE)
            beam((0,c,roof(c)-.16),(B,c,roof(c)-.16),.065,.13,WHITE)
    for i in BAYS:
        if i:
            duplicate('Main truss',(i*B,0,0),300)
    bearings.build(lower,B,SPAN)
    batch('Silk diffusers',300)
    # Curved PTFE air diffusers and discrete seams between panels.
    def silk(t,j):
        return (B/2+j*diffuser_width(t),t,diffuser_height(t,j))
    grid=[1.8*i for i in range(2,45)]
    for a,b in zip(grid,grid[1:]):
        for j in range(-8,8):
            u=j*.125
            quad(silk(a,u),silk(b,u),silk(b,u+.125),silk(a,u+.125),'silk:FFF9ED')
        for s in (-1,1):
            tube(silk(a,s),silk(b,s),.035,'metal:E3DCCC',8)
            if abs(a/3.6-round(a/3.6))<.0001 or b==grid[-1]:
                t=a if b!=grid[-1] else b
                pin=silk(t,s)
                suspender=diffuser_edge_drop(t)-.429
                tube(pin,add(pin,(0,0,suspender)),.013,WHITE,5)
                tube(pin,add(pin,(0,0,.135)),.038,CHROME,6)
                tube(add(pin,(0,0,suspender-.16)),add(pin,(0,0,suspender+.02)),.041,CHROME,6)
                tube(add(pin,(0,-.085,0)),add(pin,(0,.085,0)),.052,WHITE,8)
    for i in BAYS:
        if i:
            duplicate('Silk diffusers',(i*B,0,0),300)
    airfoils.build(diffuser_height,B)


def canyon_repeat():
    # The public decks repeat except in the bay with the operating elevator.
    batch('Canyon decks',265)
    slab(0,-27,B,4,F1)
    slab(0,ARCADE_EDGE,B,5,F3_PUBLIC,.78,PINK)
    for i in BAYS:
        if i not in (0,1):
            duplicate('Canyon decks',(i*B,0,0),265)
    batch('Canyon well opening',265)
    lift_slab(B,-27,2*B,4,F1)
    slab(B,ARCADE_EDGE,2*B,5,F3_PUBLIC,.78,PINK)
    batch('Canyon grid',265)
    slab(0,-34,B,-27,0,side='wall:C4C6C4')
    # curb owns the cut 1F and low 4F bands at the eight entrances.
    # Keep only the upper curtain above the 4F vestibules here.
    for i in range(6):
        x=2.4*i
        tube((x,-27,3.38),(x,-27,7.45),.075,CHROME)
        pane=-26.984
        quad((x,pane,3.45),(x+2.4,pane,3.45),(x+2.4,pane,7.42),(x,pane,7.42),GLASS)
    for z in (-16,-14,3.45,5.5,7.43):
        continuous_x((7.2,-27,z),(14.4,.16,.085),DARK)
    box((7.2,-26.96,2.84),(14.4,.36,.72),'wall:BEC1BD')
    for i in (3.6,10.8):
        box((i,-26.92,1.31),(.13,.25,2.68),DARK)
    # Narrow piers carry the 2F landings from below. Above them the deep
    # gallery edge spans the alternate bays, leaving each bridge mouth open.
    box((0,.36,(F1+F2-.5)/2),(1.3,1.3,F2-F1-.5),CORAL)
    for i in BAYS:
        if i:
            duplicate('Canyon grid',(i*B,0,0),265)
    # The 3F service gallery owns its own partitions. No generic wall,
    # glazing or mullion is allowed to pass through a passenger entrance.
    for z,cuts in ((F1,CLAIM_DOORS),(F2,((-WALL,-5*B),PUBLIC_LANDING,DOMESTIC_FRONT))):
        batch('Canyon grid return '+('1F' if z==F1 else '2F'),205)
        for a,b in solid_intervals(-WALL,WALL,cuts):
            # The 160 mm domestic lobby end wall owns the exposed face.
            # End the return inside it so a side view has a single surface.
            if z==F2 and b==DOMESTIC_FRONT[0]:
                b-=.08
            box(((a+b)/2,4.52,z+2.09),(b-a,.65,4.18),'wall:60838C')
            box(((a+b)/2,4.12,z+3.96),(b-a,.3,.72),'wall:ECD8BF')
            for i in range(ceil((a+.03)/2.4),ceil((b-.03)/2.4)):
                box((i*2.4,4.12,z+1.9),(.054,.25,3.8),CHROME,caps=(False,True))
            box(((a+b)/2,4.10,z+3.56),(b-a,.2,.067),GLOW)
    batch('Canyon public landing',185)
    a,b=PUBLIC_LANDING
    slab(a,4,b,10.2,F2,.885,'wall:E69B88','floor:BCB8AF')
    walk(a,3.65,b,10.2,F2)
    walk(DOMESTIC_FRONT[0],3.65,LIMIT,4.02,F2)
    walk(-LIMIT,3.65,-5*B,4.02,F2)  # food_north meets the arcade at y=4.
    batch('Canyon kerb wall',270)
    for i in BAYS:
        if -2<=i<=1 or i in (-9,-6,-5,4,5,8):continue
        x=(i+.5)*B
        box((x,-27.081,F2+5.394),(B-.006,.184,10.832),'wall:C0C4C5')
        for j in range(1,6):
            box((x,-27.182,F2+1.803*j),(B-.01,.031,.014),DARK)
        for j in range(8):
            box((x-7.2+j*1.8,-27.184,F2+5.404),(.018,.023,10.808),DARK)
    batch('Canyon landing piers',265)
    box((0,.36,(F2-.5)/2),(1.3,1.3,-F2-.5),CORAL)
    tube((0,-27,F1),(0,-27,7.48),.32,'metal:74919B',12)
    for i in range(-5,6):
        if i:
            duplicate('Canyon landing piers',(i*B*2,0,0),265)

    crossings()
    # Historic ochre elevator cores and tinted glass shafts, based on daas01.
    x=CORE_X
    for name,y,col in (('Canyon ochre cores',OCHRE_Y,AMBER),('Canyon red cores',CORE_Y,CORAL)):
        batch(name,220)
        box((x,y-3,-6.38),(2.84,2.86,24.42),col)
        for s in (-1,1):
            for j in (-1,1):
                tube((x+s*1.4,y+j*1.4,F1),(x+s*1.4,y+j*1.4,5.78),.076,DARK)
            quad((x-1.4,y+s*1.4,F1),(x+1.4,y+s*1.4,F1),
                 (x+1.4,y+s*1.4,5.8),(x-1.4,y+s*1.4,5.8),'glass:659FA8')
            quad((x+s*1.4,y-1.4,F1),(x+s*1.4,y+1.4,F1),
                 (x+s*1.4,y+1.4,5.8),(x+s*1.4,y-1.4,5.8),'glass:659FA8')
        for z in (F1,-15,F2,-8.6,-5.0,-2,0,3.3,5.8):
            for t in (-1,1):
                box((x,y+t*1.4,z),(2.81,.08,.09),DARK)
                box((x+t*1.4,y,z),(.08,2.81,.09),DARK)
        k=F2 if y<-10 else 0
        box((x,y,k+.06),(2.6,2.6,.16),CHROME)
        box((x,y,k+2.57),(2.6,2.6,.14),GLOW)
        tube((x,y,k+2.64),(x,y,5.72),.045,DARK)
        for u in (RED_AXES if y==CORE_Y else CORE_AXES):
            if u!=x and u!=LIFT_X:
                duplicate(name,(u-x,0,0),220)
    for u in RED_AXES:
        block(u-1.5,CORE_Y-4.48,u+1.5,LIFT_FACE,0)
    for u in CORE_AXES:
        block(u-1.5,OCHRE_Y-4.48,u+1.5,OCHRE_Y+1.48,0)
    tree()


def _balustrade(x,y1,z1,y2,z2,belt):
    """A continuous rubber extrusion, including the rounded newel returns."""
    import kit
    pitch=(z2-z1)/(y2-y1)
    # Ease through the two transitions instead of mitring three lengths of
    # belt. The light channel and the glass edge follow the same centreline.
    guide=[(y1-1.1,z1+.99)]
    for y,z,m,n in ((y1,z1,0,pitch),(y2,z2,pitch,0)):
        for j in range(7):
            t=j/6
            guide.append((y+.55*(2*t-1),z+.99+.55*(t*t*n-(1-t)**2*m)))
    guide.append((y2+1.1,z2+.99))
    # Sweep a folded channel and its recessed diffuser along a common
    # profile. Separate capped beams used to cut the lens on every bend.
    outline=((-36,29),(36,29),(36,77),(30,77),
             (30,94),(-30,94),(-30,77),(-36,77))
    last=None
    for y,z in guide:
        ring=[(x+u*.001,y,z-v*.001) for u,v in outline]
        if last:
            for i in range(len(ring)):
                quad(last[i-1],last[i],ring[i],ring[i-1],GLOW if i==5 else CHROME)
        last=ring
    for (a,b),(c,d) in zip(guide,guide[1:]):
        quad((x,a,b-.989),(x,c,d-.989),(x,c,d-.09),(x,a,b-.09),GLASS)

    def bend(y,z,s):
        path=[(y,z+.37)]
        for i in range(16):
            a=pi*i/16
            path.append((y+s*(1.1+.31*sin(a)),z+.68-.31*cos(a)))
        return path
    line=bend(y1,z1,-1)+guide+bend(y2,z2,1)[::-1]
    points,faces=[],[]
    n=10
    for i,(y,z) in enumerate(line):
        a,b=line[max(i-1,0)]
        c,d=line[min(i+1,len(line)-1)]
        dy,dz=unit((c-a,d-b))
        for j in range(n):
            t=2*pi*j/n
            points.append((x+.052*cos(t),y-.033*sin(t)*dz,z+.033*sin(t)*dy))
            if i:
                u,v=i*n+j,i*n+(j+1)%n
                faces.append((u-n,u,v,v-n))
    kit.cur.add(points,faces,belt,len(faces))


def escalators(key,cx,y1,z1,y2,z2,handrail='1D2830',tread=1.4):
    batch(key,180)
    count=round(abs(z2-z1)/.225)
    dz=(z2-z1)/count
    dy=(y2-y1)/count
    assert dy>0 and abs(abs(dz)*sqrt(3)-dy)<.0002
    world.setdefault('steps',{})[key]=[int(dz<0),y1 if dz>0 else y2,dy]
    for side in (-1,1):
        x=cx+side*.95
        direction='up' if side*(z2-z1)<0 else 'down'
        # Clearance is measured between the skirts, not the rail axes.
        # The 1.2 m arrivals run has additional narrow guides on each side.
        ramp(x,y1,z1,x,y2,z2,min(1.35,tread-.02),-side*.49)
        # The shader translates this run by one tread, then wraps it. Landing
        # plates overlap the moving extremities to conceal the step turnaround.
        rise=1 if dz>0 else -1
        for i in range(count):
            y=y1+dy*i
            z=z1+dz*i
            top=z+dz*.5+.004
            nose=y+(0 if rise>0 else dy)
            box((x,y+dy/2,top-.045),(tread,dy,.09),direction+':69747A')
            # Each riser hangs from the downhill edge of its tread and
            # finishes under it. No part of the last riser sticks up at 2F.
            box((x,nose,top-abs(dz)*.5-.006),(tread,.021,abs(dz)+.01),direction+':48525B')
            # A folded anti-slip strip. The nose has a 5 mm bevel and
            # returns 2.5 mm in front of the riser. Each end is inset.
            strip=((.0355,-.001),(.0355,.003),(-.0075,.003),
                   (-.013,-.0025),(-.013,-.009),(-.009,-.009))
            a,b=x+rise*(tread/2-.012),x-rise*(tread/2-.012)
            for (u,h),(v,k) in zip(strip,strip[1:]):
                m,n=nose+rise*u,nose+rise*v
                quad((a,m,top+h),(b,m,top+h),(b,n,top+k),(a,n,top+k),direction+':F9C535')
        for y,z,s in [(y1,z1,-1),(y2,z2,1)]:
            box((x,y+s*.65,z+.006),(1.52,1.32,.012),'metal:919A9F')
            # The landing stops clear of the moving nosing. The lower comb
            # is recessed under the tread as it leaves the floor.
            high=rise==s
            a,b=(.008,.52*dy) if high else (.006,.5*dy+.001)
            box((x,y-s*(a+b)*.5,z-(.008 if high else .01625)),
                (tread+.022,b-a,.035),'metal:90999E' if high else '69747A')
            box((x,y+s*(-dy*.47 if high else .026),z+.014),(tread+.024,.053,.013),'E5B739')
            if rise==s:
                box((x,y-s*dy*.494,z-.121),(tread,.026,.244),'46525C')
        for s in (-1,1):
            u=x+s*.762
            # The steel return passes inside the fascia. A cap exactly on
            # the slab edge flashes when viewed from the floor below.
            for a,b in [((u,y1-1.1,z1),(u,y1+.027,z1)),((u,y1,z1),(u,y2,z2)),
                        ((u,y2-.027,z2),(u,y2+1.1,z2))]:
                beam(a,b,.17,.41,CHROME)
            _balustrade(u,y1,z1,y2,z2,handrail)
            for y,z,k in [(y1-1.1,z1,-1),(y2+1.1,z2,1)]:
                box((u,y,z+.25),(.21,.21,.68),DARK)
                lamp='light:46F598' if k==side else 'light:FF6653'
                box((u,y+k*.11,z+.47),(.145,.02,.08),lamp)
                box((u,y-k*.511,z+.278),(.117,1.018,.202),'metal:ACB7BD')
        beam((x,y1,z1-.68351),(x,y2,z2-.68351),1.86,.94,'wall:B4BFC3')
        for s in (-1,1):
            u=x+s*.93
            beam((u,y1,z1-1.15),(u,y2,z2-1.15),.041,.097,CHROME)
        for j in range(3,count,4):
            y,z=y1+dy*j,z1+dz*j
            beam((x-.931,y,z-1.226),(x+.931,y,z-1.226),.02,.016,'707C83')
    for y,z,k in ((y1,z1,-1),(y2,z2,1)):
        # The centre divider contains two separate newels at ±188 mm.
        # Cover their 210 mm feet and the full rounded return of the belt.
        lo,hi=sorted((y,y+k*1.45))
        block(cx-.294,lo,cx+.294,hi,z)
        for side in (-1,1):
            x=cx+side*1.712
            block(x-.106,lo,x+.106,hi,z)
            if z==min(z1,z2):
                # Protect only the outside of the low carrier. A solid
                # rectangle across the run here would block the first step.
                a,b=sorted((cx+side*1.606,cx+side*1.881))
                v,w=sorted((y,y-k*.76))
                block(a,v,b,w,z)


def crossings():
    # Eight 2F crossings leading from A–H and six upper public links. The
    # two floors share the steel section, not the same axis or end position.
    for z,axes,start,end in ((F2,DOORS,LOW_JOIN,ARCADE_EDGE),(0,LINK_AXES,HIGH_JOIN,TOP)):
        name='Canyon links '+('2F' if z else '4F')
        batch(name,235)
        cx=axes[0]
        length=end-start
        centre=(end+start)*.5
        slab(cx-LINK_HALF,start,cx+LINK_HALF,end,z,1.08)
        for s in (-1,1):
            x=cx+s*LINK_GLASS
            # The high wind screen is on the exposed 4F walk. The lower
            # public route has a short glass guard above its salmon fascia.
            cap=1.108 if z else 2.257
            # The screen ends inside the wider jamb, past the low rail's end cap.
            quad((x,start+.047,z+.164),(x,end-.047,z+.164),
                 (x,end-.047,z+cap),(x,start+.047,z+cap),'glass:A5C5C8')
            box((x,centre,z+.082),(.089,length,.164),CHROME)
            box((x,centre,z+cap+.0115),(.052,length,.023),'metal:C1D6D5')
            xh=x-s*.092
            grip=z+1.01
            tube((xh,start,grip),(xh,end-.065,grip),.034,'2A6E59',10)
            for y in (start,end):
                tube((xh,y,grip),(x,y,grip),.034,'2A6E59',10)
            box((x-s*.036,centre,z+.842),(.042,length,.039),'metal:C7CECC')
            n=ceil(length/1.55)
            for j in range(n+1):
                y=start+length*j/n
                box((x,y,z+(cap+.145)*.5),(.067,.110 if j in (0,n) else .034,cap-.145),CHROME)
                box((x-s*.057,y,grip-.019),(.09,.033,.038),CHROME)
            box((x,centre,z+.021),(.194,length-.014,.042),'metal:62747D')
        for j in range(1,ceil(length/3)):
            box((cx,start+j*3,z-1.14),(3.84,.19,.06),GLOW)
        for x in axes[1:]:
            duplicate(name,(x-cx,0,0),235)
        for x in axes:
            walk(x-LINK_GLASS,start,x+LINK_GLASS,end,z)
            for s in (-1,1):
                u=x+LINK_GLASS*s
                a,b=sorted((u-s*.132,u+s*.035))
                block(a,start-.058,b,end+.058,z)
    # Shoulder ledges between each outside door and the interior crossing.
    # Adjacent doors use a common landing. The central doors have two
    # separate descending flights at their outer edges.
    batch('Canyon 2F landings',247)
    for a,b in ((-128.,-117.),(-84.,-60.),(-12.2,12.2),(60.,84.),(117.,128.)):
        slab(a,-27,b,LOW_JOIN,F2)
        walk(a,-27,b,LOW_JOIN,F2)
        gaps=[(x-LINK_GLASS,x+LINK_GLASS) for x in DOORS if a<x<b]
        barrier(a,b,LOW_JOIN,F2,gaps)
        for u in (a,b):
            if abs(u) in (117.,128.):guard(u,-26.85,u,LOW_JOIN,F2)
            else:
                for l,r in ((-27,FLIGHT_Y-1.819),(FLIGHT_Y+1.819,LOW_JOIN)):
                    guard(u,l,u,r,F2)
    # Four voids through the curb-side 4F gallery. A single set of cuts
    # defines the walk mesh, edge guards and ceiling visible from below.
    batch('Canyon 4F promenade',245)
    left,right=FLIGHT_Y-1.929,FLIGHT_Y+1.929
    openings=sorted(tuple(sorted((s*b,s*(b+d*RUN)))) for s in (-1,1) for b,d in EXPRESS)
    for u,v in ((-27,left),(right,HIGH_JOIN)):
        slab(-WALL,u,WALL,v,0)
        walk(-LIMIT,max(u,-26.70),LIMIT,v,0)
    def segment(a,b):
        slab(a,left,b,right,0)
        walk(max(a,-LIMIT),left,min(b,LIMIT),right,0)
    prev=-WALL
    for a,b in openings:
        segment(prev,a)
        prev=b
        low=a if abs(abs(a)-60.)<.01 or abs(abs(a)-84.)<.01 else b
        guard(low,left,low,right,0)
        for y in (left,right):
            guard(a,y,b,y,0)
            box(((a+b)*.5,y,-.412),(b-a,.072,.74),PINK)
    segment(prev,WALL)
    barrier(-LIMIT,LIMIT,HIGH_JOIN,0,[(x-LINK_GLASS,x+LINK_GLASS) for x in LINK_AXES])
    for s in (-1,1):guard(s*LIMIT,-26.8,s*LIMIT,HIGH_JOIN,0)
    # curb_departure now carries the glass, posts and matching collision
    # intervals at the outer edge of this walk, including the door pockets.


def barrier(a,b,y,z,openings):
    # Rails and collision have the same intervals.
    start=a
    for left,right in sorted(openings)+[(b,b)]:
        if left>start+.001:guard(start,y,left,y,z)
        start=max(start,right)


def guard(x,y,u,v,z):
    rail((x,y),(u,v),z)
    block(min(x,u)-.041,min(y,v)-.041,max(x,u)+.041,max(y,v)+.041,z)


def cross_flight(key,x,sign,start,end,detail=None):
    """Build once along local Y and rotate every physical component into
    the terminal. Escalator directions, probes and blockers rotate together.
    """
    import kit
    n=len(kit._instances)
    b=len(world['block'])
    r=len(world['ramp'])
    d=(end-start)*sqrt(3)
    escalators(key,0.,0.,start,d,end,handrail='9B3932' if start==F1 else '293333',tread=1.2 if start==F1 else 1.4)
    world['steps'][key][:2]=[2 if sign>0 else 3,x]
    if detail:detail(key,0.,d)
    batch(key+'.landing',62)
    for t,h,k,floor in ((0,start,-1,2 if start==F1 else 4),(d,end,1,1 if start==F1 else 2)):
        a=t+k*1.066
        box((0,a,h+.038),(.142,.156,.076),CHROME)
        tube((0,a,h+.045),(0,a,h+1.079),.028,CHROME,8)
        box((0,a,h+1.078),(.156,.037,.035),DARK)
        lightbox((0,a,h+1.181),.441,.178,(0,k),f'can_step{floor}',depth=.042,trim=.011)
    def point(u,v): return x+sign*v,FLIGHT_Y-sign*u
    names=set()
    for i in range(n,len(kit._instances)):
        name,(u,v,w),far=kit._instances[i]
        names.add(name)
        kit._instances[i]=(name,(sign*v,-sign*u,w),far)
    for name in names:
        mesh=kit._meshes[name]
        mesh.v=[(*point(u,v),w) for u,v,w in mesh.v]
    for a in world['block'][b:]:
        u,v=point(*a[:2])
        p,q=point(*a[2:4])
        a[:4]=min(u,p),min(v,q),max(u,p),max(v,q)
    for a in world['ramp'][r:]:
        a[:2]=point(*a[:2])
        a[3:5]=point(*a[3:5])


def entrance():
    batch('Entry and bridge')
    slab(-B,ARCADE_EDGE,2*B,4,F2)
    # 2F D and E are central crossings. To go upstairs passengers follow
    # the four pairs of escalators beside B, C, F or G instead.
    # Retain the narrower original 2F cases opposite the station. Their
    # glass, shelf lighting and contents are shared with the side galleries.
    for i in range(-2,4):
        x=3.6+i*5.7
        if i in (-2,0):
            board(x,3.71,F2+3.30,5.07,.855,'shop' if i==0 else 'cafe')
        block(x-2.85,3.63,x+2.85,4,F2)
    spot('bridge','2F · 连廊入口',7.2,-36.5,F2,-6,5)
    spot('canyon','2F · Canyon 中庭',8.63,-12.24,F2,84,7)
    spot('hall','4F · 国际出发大厅',7.11,4.018,0,0,18)
    # Between mullions, 0.40 m behind the north-facing glass.
    # Look east between the uprights from the span itself. The old kerb
    # landing now faces the wall of an ochre service core.
    spot('overlook','4F · 中庭俯瞰',LINK_X+LINK_GLASS-.58,-10.12,0,90,-10)
    for s in (-1,1):
        for j,(base,direction) in enumerate(EXPRESS):
            cross_flight('Canyon express %d.%d'%(s,j),s*base,s*direction,F2,0)


# One double-sided island per letter, as in JATA 2021 pp.44–45.
# Positions snap to the 14.4 m grid. D/E bound the calibrated central aisle.
BANKS=(-9,-7,-4,-1.5,1.5,4,7,9)


def counters():
    # departures.build() fits the two registered meshes, including LCDs,
    # before export. Keep just the shared placements and collision here.
    import kit
    for name in ('Check-in island','Queue belts'):
        # Reserve the geometry without instantiating a ninth, centre island.
        kit.prototype(name)
    for index,i in enumerate(BANKS):
        x=B*i
        duplicate('Check-in island',(x,0,0),175)
        duplicate('Queue belts',(x,0,0),66)
        block(x-2.77,17.88,x+2.77,42.12,0)
        for s in (-1,1):
            for row in range(2):
                u=x+(3.77+row*1.55)*s
                block(u-.085,19.145+row*1.15,u+.085,40.255+row*1.15,0)
        batch('Zone '+chr(65+index),140)
        # The curb end is identified by the high, multi-panel tower.
        board(x,42.36,3.87,1.37,1.37,'letter'+chr(65+index),(0,1))
        # Uplighting masts between the banks
        for y in (14,46):
            tube((x,y,0),(x,y,6.1),.149,'metal:8399A0',12)
            tube((x,y,.02),(x,y,.24),.31,CHROME)
            block(x-.31,y-.31,x+.31,y+.31,0)
            for j in range(4):
                a=pi*j/2
                u,v=x+cos(a)*.605,y+sin(a)*.605
                beam((x,y,5.66),(u,v,5.93),.093,.13,CHROME)
                box((u,v,6.0),(.52,.6,.26),'metal:C6B183',a)
                box((u,v,6.15),(.49,.57,.05),GLOW,a)


def hall():
    batch('Hall interior')
    openings=[]
    for x in LINK_AXES:
        openings.append((x-LINK_GLASS,x+LINK_GLASS))
    openings.extend((x-LIFT_HALF,x+LIFT_HALF) for x in RED_AXES)
    guard_runs(TOP,0,-LIMIT,LIMIT,openings,2)
    batch('Hall ends',500)
    # Glazed back of the hall, aluminum spandrel and gate vestibule below.
    for a,b in solid_intervals(-WALL+.03,WALL-.03,[(-ARRIVAL_WINDOW,ARRIVAL_WINDOW)]):
        box(((a+b)/2,100.94,3.36),(b-a,.14,6.72),'wall:8097A6')
    for x in range(-144,145,3):
        box((x,100.8,3.36),(.11,.19,6.72),DARK)
    for z in (.22,2.35,4.55,6.6):
        box((0,100.72,z),(2*WALL-.06,.14,.11),DARK)
    for x in (-LIMIT,LIMIT):
        rail((x,TOP),(x,48.60),0,2.4)
    # Glazing is hung on the outside of the slab edge, in the mullion.
    for x in (-WALL-.04,WALL+.04):
        cuts=[SOUTH_DEPART] if x>0 else []
        top=F2+4.8
        for a,b in solid_intervals(-27,80,cuts):
            quad((x,a,F2),(x,b,F2),(x,b,top),(x,a,top),GLASS)
        quad((x,-27,top),(x,80,top),(x,80,-1),(x,-27,-1),GLASS)
        grid=list(range(-27,104,3))+[104]
        for y in grid:
            foot=F2 if y<80 else -1
            if x>0 and SOUTH_DEPART[0]-.13<y<SOUTH_DEPART[1]+.13:foot=top
            tube((x,y,foot),(x,y,roof(y)),.126,CHROME,caps=(False,True))
        for a,b in zip(grid,grid[1:]):
            quad((x,a,-1),(x,b,-1),(x,b,roof(b)),(x,a,roof(a)),GLASS)
            for z in range(1,20,3):
                if min(roof(a),roof(b))>z:
                    tube((x,a,z),(x,b,z),.084,CHROME)
        for z in range(-11,0,3):
            for a,b in solid_intervals(-27,80,cuts if z<top else []):
                tube((x,a,z),(x,b,z),.084,CHROME)
    counters()


def build():
    anchor('origin',0,0,0)
    anchor('south',B,0,0)
    anchor('airside',0,SPAN,0)
    anchor('up',0,0,1)
    anchor('crest',7.2,57.6,roof(57.6))
    truss()
    canyon_repeat()
    entrance()
    hall()
