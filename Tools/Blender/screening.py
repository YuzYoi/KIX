"""Passenger-side finishes and static furniture in KIX T1's international hall.

Sources for the August 2026 visit (metres, +Y towards the apron):
* Kansai Airports, completion report, slides 26–29. The table in 27 gives
  6,300 m², ten 20 m and eight 15 m lanes. The rendering behind the table
  is illustrative. Slide 29 is the finished curved, five-place frontage.
  https://kar.or.jp/review/wp-content/uploads/2026/11/スライド27-scaled.png
  https://kar.or.jp/review/wp-content/uploads/2026/11/スライド29-scaled.png
  https://assets.kansai-airports.co.jp/0af2aa66-e-4fsecurutycheck.pdf#page=18
* Opening-day photo, paired white shells, mirrored ends, carpet and oak.
  https://prtimes.jp/main/html/rd/p/000000315.000045236.html
  https://www.traicy.com/wp-content/uploads/2024/08/KIX-1.jpg
  https://www.smithsdetection.com/media/ji1lwszq/kansai-sd.jpg
  https://news.pts.org.tw/article/745169 (screen colours and scale)
* Public floor plan and ANA departure diagram, also archived locally as
  References/04_Station/ANA_International/01_jalt_47.png. Keep the existing
  centre entrance, both descents and the cross-aisle behind the banks.
  https://www.kansai-airport.or.jp/t1renovation/assets/img/phase3.pdf#page=1
  https://www.ana.co.jp/ja/jp/guide/prepare/airport-guide/international/kix/

Counts and nominal lengths are published. The length convention (developed
centreline), individual positions, radii, surface colours and heights are
visual estimates. No interior equipment, procedural data or moving parts.
"""
from math import atan2, cos, sin, pi, ceil
import kit
from kit import batch, block, box, duplicate, prototype, quad, tube
from terminal import B, CORAL

IVORY = 'EDEEE8'
CLOUD = 'metal:D1D5D3'
STEEL = 'metal:B9BBB8'
EDGE = 'metal:AAA599'
NICKEL = 'metal:858A87'
INK = '24282B'
DARK = '15181B'
SLATE = '444B4E'
BLUE = '1D4782'
CLEAR = 'glass:B8D4DA'
SPLIT = (56.36,73.36)
# The inner ten form a bank of mirrored fronts around the centre opening.
# The first-party front view puts ~2 frame widths between the inner jambs.
# Adjacent pairs repeat on the 14.4 m structure. Public plans show zones
# rather than individual bays. Positive hands turn towards +X.
PAIR = 3.46
LONG = ((PAIR,1),(B-PAIR,-1),(B+PAIR,1),(2*B-PAIR,-1),(2*B+PAIR,1))
SHORT = ((43.20,-1),(52.80,1),(78.,-1),(91.5,1))


def _top(a,b,c,d,mat):
    quad((a,b,0),(c,b,0),(c,d,0),(a,d,0),mat)


def _nap(patches):
    # Alternating narrow yarn bands running towards the windows in the
    # operator's photo. Tone changes at staggered ends. The shared carpet
    # shader supplies the finer nap and suppresses tile reflections.
    # The opening-day view has a dark, cool grey weave next to the maple.
    # Account for the warm roof bounce. Mix broad tufts with thin strands
    # so the long diagonal views don't read as another plank floor.
    colors=('545B5B','676F6C','434A4A','767D7B','495051','596162','6B7374')
    widths=(.043,.011,.061,.029,.107,.037,.013,.071,.042,.092,.023)
    y0=min(p[1] for p in patches)
    y1=max(p[3] for p in patches)
    i=0
    x=0
    while x<B-.00001:
        u=min(B,x+widths[i%len(widths)])
        if B-u<.02:u=B
        y=y0
        j=0
        while y<y1-.00001:
            v=min(y1,y+1.31+.128*((i*11+j*7+i//13)%15))
            if y1-v<.16:v=y1
            tone=(i*3+j*5+i//4+(i*j*11)%19)%len(colors)
            # The strips continue through the transverse slab cuts.
            for a,b,c,d in patches:
                l,m,r,t=max(x,a),max(y,b),min(u,c),min(v,d)
                if r-l>1e-6 and t-m>1e-6:_top(l,m,r,t,'floor:'+colors[tone])
            y=v
            j+=1
        x=u
        i+=1


def floor_finish(patches):
    """Replace only the finish on the 4F patches cut by immigration.floor4.

    Erect the original 840 + 46 mm build-up without a top cap. Each part
    of z=0 then has exactly one face, including the metal transition strips.
    Neither the original ramp cut-outs nor the walk rectangles are changed.
    """
    batch('screening.slab',330)
    for l,b,r,t in patches:
        mid=((l+r)*.5,(b+t)*.5)
        box((*mid,-.466),(r-l,t-b,.84),CORAL,caps=(True,False))
        box((*mid,-.023),(r-l,t-b,.046),'A39E93',caps=(False,False))
    batch('screening.floor.veneer',330)
    for l,b,r,t in patches:
        for a,c in ((b,min(t,SPLIT[0]-.012)),(max(b,SPLIT[1]+.012),t)):
            if c>a:_top(l,a,r,c,'floor:D7BE9D')
        for y in SPLIT:
            if b<y<t:_top(l,y-.012,r,y+.012,STEEL)
    # Two instances of the cut bay and twelve of the uninterrupted one.
    # Use the caller's actual slab edges, including the escalator wells.
    panels={}
    a=min(p[0] for p in patches)
    c=max(p[2] for p in patches)
    for j in range(round((c-a)/B)):
        x=a+B*j
        pieces=[]
        for l,b,r,t in patches:
            lo,hi=max(b,SPLIT[0]+.012),min(t,SPLIT[1]-.012)
            u,v=round(max(0,l-x),6),round(min(B,r-x),6)
            if v>u and hi>lo:pieces.append((u,lo,v,hi))
        panels.setdefault(tuple(pieces),[]).append((x,0,0))
    for i,(pieces,places) in enumerate(panels.items()):
        key='screening.floor.carpet.'+str(i)
        prototype(key)
        _nap(pieces)
        for pos in places:duplicate(key,pos,330)


# A U front followed by two tangent arcs, seen best in the oblique KAR29
# photograph. Its 120 degree counter subtends a ~3.77 m chord. The straight
# tail is the remainder of the 20 m run, rather than another 20 m extrusion.
R = 1.225
CY = 59.04
LEAD = 2.12
BEND = 1.08
SWING = .716
CX = R-2*BEND*(1-cos(SWING))
TANGENT = CY+2*BEND*sin(SWING)
END20 = TANGENT + 20.0 - (LEAD + pi*R + 2*BEND*SWING)
START15 = 57.30
END15 = START15+15.
TABLE = .786


def _arc(a):
    # A sample consists of the centre and its outward unit normal.
    return CX+R*cos(a),CY-R*sin(a),cos(a),-sin(a)


def _spine(long):
    if not long:
        return [(0.,y,-1.,0.) for y in (START15,START15+3.18,END15)]
    pts=[(CX+R,CY+LEAD,1.,0.)]
    pts.extend(_arc(pi*i/36) for i in range(37))
    for i in range(1,10):
        a=SWING*i/9
        pts.append((CX-R+BEND*(1-cos(a)),CY+BEND*sin(a),-cos(a),sin(a)))
    for i in range(8,-1,-1):
        a=SWING*i/9
        pts.append((-BEND*(1-cos(a)),TANGENT-BEND*sin(a),-cos(a),sin(a)))
    pts.append((0.,END20,-1.,0.))
    return pts


def _pos(p,u,z):
    x,y,nx,ny=p
    return x+nx*u,y+ny*u,z


def _sweep(path,section,ends=None):
    # Open profiles allow two different finishes to share a single edge.
    # The material on a node coats the strip leading to the next node.
    w=len(section)
    verts=[_pos(p,u,z) for p in path for u,z,_ in section]
    faces=[(i,i+w,i+w+1,i+1) for i in range((len(path)-1)*w)
           if section[i%w][2] is not None]
    mats=[section[f[0]%w][2] for f in faces]
    if ends:
        for k,m in ((0,ends[0]),(len(verts)-w,ends[1])):
            if m:
                face=tuple(range(k,k+w-1))
                faces.append(face[::-1] if k else face)
                mats.append(m)
    kit.cur.add(verts,faces,mats[0])
    kit.cur.m[-len(mats):]=mats


def _rail(path,u,v,z,h,mat,ends=True):
    _sweep(path,[(u,z+h,mat),(v,z+h,mat),(v,z,mat),(u,z,mat),(u,z+h,None)],
           (mat,mat) if ends else None)


def _stations(long):
    if long:
        return [_arc(pi/2+i*2*pi/15) for i in range(-2,3)]
    return [(0,START15+.57+i*1.02,-1,0) for i in range(3)]


def _counter(long):
    if long:
        return [_arc(pi/6+i*pi/36) for i in range(25)]
    return [(0,START15,-1,0),(0,START15+3.18,-1,0)]


def _returns():
    # Taper the two ends of the brushed shelf back into the straight
    # cabinet. The outer lip is continuous round the two terminal corners.
    for side in (1,-1):
        pts=[]
        for i in range(7):
            a=i*pi/36
            p=_arc(a if side==1 else pi-a)
            d=.409+.558*sin(i*pi/12)**2
            pts.append((p,d))
        yield pts if side==1 else pts[::-1]


def _cheek(points):
    # Fold from the top into the warm white side and a recessed black toe.
    strips=[]
    for p,u in points:
        strips.append([_pos(p,d,z) for d,z in (
            (.397,TABLE),(u-.008,TABLE),(u,.778),(u,.688),
            (u-.006,.68),(u-.006,.042),(u-.01,.042),(u-.01,0))])
    for a,b in zip(strips,strips[1:]):
        for j,m in enumerate((STEEL,CLOUD,EDGE,NICKEL,IVORY,SLATE,INK)):
            quad(a[j],b[j],b[j+1],a[j+1],m)


def _runs(long):
    p=_spine(long)
    return (p[:-1]+[(0.,61.749,-1.,0.)],[(0.,65.431,-1.,0.),p[-1]])


def _casework(path):
    # Shadow toe, pale panel, dark liner and two different edge rails.
    _sweep(path,[(-.351,.74,'656B6B'),(.351,.74,IVORY),(.391,.687,IVORY),
                 (.391,.052,SLATE),(.341,.052,INK),(.341,0,None),(-.341,0,INK),
                 (-.341,.052,SLATE),(-.391,.052,IVORY),(-.391,.687,IVORY),
                 (-.351,.74,None)], (INK,INK))
    _rail(path,-.398,-.342,.739,.131,INK)
    _rail(path,.342,.398,.739,.045,NICKEL)


def _shelf(long):
    # Recessed charcoal shelf under a folded brushed steel edge. In profile
    # the visible white section is about half the passenger's counter height.
    p=_counter(long)
    if long:
        for points in _returns():_cheek(points)
    _sweep(p,[(.38,.393,SLATE),(.958,.393,EDGE),(.958,.366,IVORY),
              (.953,.359,IVORY),(.953,.041,SLATE),(.926,.041,DARK),
              (.926,0,None),(.38,0,IVORY),(.38,.393,None)],(IVORY,IVORY))
    _rail(p,.39,.402,.394,.287,INK)
    _rail(p,.403,.414,.623,.037,'light:117233')
    _sweep(p,[(.399,TABLE,STEEL),(.954,TABLE,CLOUD),(.967,.778,EDGE),
              (.967,.689,NICKEL),(.954,.68,INK),(.399,.68,STEEL),
              (.399,TABLE,None)],(EDGE,EDGE))
    for j in (0,-1):
        box(_pos(p[j],.674,.5365),(.55,.014,.287),SLATE,atan2(p[j][3],p[j][2]),
            caps=(False,False))


def _tray(p,z,lit=False):
    """Thin-walled moulded grey tray, with a rolled lip and open top."""
    x,y,nx,ny=p
    x+=nx*.684
    y+=ny*.684
    def rim(h,w,d):
        k=.031
        return [(x-ny*u+nx*v,y+nx*u+ny*v,z+h) for u,v in (
            (w-k,d),(w,d-k),(w,k-d),(w-k,-d),(k-w,-d),(-w,k-d),
            (-w,d-k),(k-w,d))]
    # Sidewall draft and the projecting rim are visible at eye height.
    a=rim(0,.283,.188)
    for h,w,d,m in ((.107,.317,.223,SLATE),(.109,.329,.234,'595E5F'),
                    (.128,.329,.234,'606565'),(.128,.309,.216,'797E7E'),
                    (.014,.274,.181,'light:095323' if lit else '535B5C')):
        b=rim(h,w,d)
        for i in range(8):
            quad(a[i],b[i],b[i-1],a[i-1],m)
        a=b
    kit.cur.add(a,[tuple(range(8))],'light:10712C' if lit else '485052')
    # Small unprinted white label caught by the light on the leading edge.
    def label(u,v,h):
        return (x-u*ny+nx*v,y+u*nx+ny*v,z+h)
    quad(label(-.04,.204,.044),label(.04,.204,.044),
         label(.04,.215,.078),label(-.04,.215,.078),'C3C6C2')


def _dividers(long):
    # Four clipped clear dividers on the five-place arc. The three places
    # on the shorter straight desks follow the generic airport illustration,
    # https://www.kansai-airport.or.jp/flight/route/smart (fit, not a survey).
    if long:
        divs=[_arc(pi/2+i*pi/15) for i in (-3,-1,1,3)]
    else:
        divs=[(0,START15+1.08+i*1.02,-1.,0.) for i in range(2)]
    for p in divs:
        cut=[_pos(p,d,TABLE+h) for d,h in (
            (.413,0),(.413,.2),(.813,.2),(.94,.115),(.94,0))]
        kit.cur.add(cut,[(0,1,2,3,4)],CLEAR)
        for a,b in zip(cut,cut[1:]):
            tube(a,b,.003,'B7BEB9',4,caps=(False,False))
        box(_pos(p,.683,.737),(.574,.004,.100),SLATE,atan2(p[3],p[2]))
    seams=[_arc(pi/6+i*pi/18) for i in range(1,12)] if long else divs
    for p in seams:
        a=atan2(p[3],p[2])
        box(_pos(p,.953,.2),(.003,.004,.313),'8E928F',a)


def _rollers(path):
    # The tapered castings fan out around the bend. Keep the smooth skins
    # only: both axial caps are hidden inside the graphite edge mouldings.
    for a,b in zip(path,path[1:]):
        x,y,nx,ny=a
        u,v,ux,uy=b
        step=((u-x)**2+(v-y)**2)**.5
        if step<1e-5:continue
        turn=((ux-nx)*(u-x)+(uy-ny)*(v-y))/step**2
        n=max(1,round(step/.09))
        for j in range(n):
            t=(j+.5)/n
            jx,jy=nx+(ux-nx)*t,ny+(uy-ny)*t
            f=1/(jx*jx+jy*jy)**.5
            jx*=f
            jy*=f
            a1=x+(u-x)*t
            b1=y+(v-y)*t
            ring=[]
            for d in (-.344,.344):
                r=min(.035,.38*step/n*(1+turn*d))
                for k in range(6):
                    theta=pi*k/3
                    s=r*sin(theta)
                    ring.append((a1+d*jx-jy*s,b1+d*jy+jx*s,.753+r*cos(theta)))
            # Bake casts outward from the face normal even on two-sided meshes.
            faces=[(i,6+i,6+(i+1)%6,(i+1)%6) for i in range(6)]
            kit.cur.add(ring,faces,STEEL,6)


def _round_shell(y0,y1,w,z0,z1,r,material,face):
    # A single bent enamel cover. Curved shoulders share the same vertex
    # normals across the radius and end at sharply edged inset fascias.
    ring=[]
    for i,(x,z) in enumerate(((w/2-r,z1-r),(-w/2+r,z1-r),
                              (-w/2+r,z0+r),(w/2-r,z0+r))):
        for j in range(5):
            a=i*pi/2+j*pi/8
            ring.append((x+r*cos(a),z+r*sin(a)))
    n=len(ring)
    verts=[(x,y,z) for y in (y0,y1) for x,z in ring]
    sides=[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    kit.cur.add(verts,sides,material,n)
    for y,order in ((y0,range(n)),(y1,reversed(range(n)))):
        kit.cur.add([(x,y,z) for x,z in ring],[tuple(order)],face)


def _shell():
    # Only public silhouettes. The dark end caps are opaque and flat.
    box((0,63.59,.147),(1.484,2.39,.294),SLATE,caps=(False,False))
    _round_shell(62.3,64.88,1.636,.294,1.978,.124,CLOUD,IVORY)
    _round_shell(62.286,62.302,1.551,.334,1.937,.098,EDGE,SLATE)
    _round_shell(64.878,64.894,1.551,.334,1.937,.098,EDGE,SLATE)
    for s in (-1,1):
        y=63.59+1.307*s
        box((0,y+s*.215,.181),(1.164,.518,.362),SLATE,caps=(False,True))
        _round_shell(*sorted((y-.005*s,y+.488*s)),1.195,.359,1.617,.062,BLUE,'1B3659')
        _round_shell(*sorted((y+.486*s,y+.550*s)),1.074,.56,1.54,.035,INK,'171B1F')
        box((0,y+s*.554,1.534),(.902,.012,.024),NICKEL)
        # Real vertical panel reveals and inset grips on the two cheeks.
        for t in (-1,1):
            box((.8175*s,63.59+t*.865,1.132),(.004,.006,1.633),'929B9B')
        box((.82*s,63.03,1.079),(.012,.066,.198),SLATE)
        box((.828*s,63.03,1.079),(.009,.023,.173),NICKEL)
        box((.821*s,63.59,.332),(.009,2.5,.013),EDGE)
    # Powder-coated grey walk-through frame and its square plinths.
    for x in (-2.213,-1.211):
        box((x,62.84,.057),(.144,.688,.114),NICKEL,caps=(False,True))
        box((x,62.84,1.101),(.104,.604,1.974),CLOUD,caps=(False,False))
        for s in (-1,1):
            box((x,62.84+s*.305,1.103),(.076,.008,1.926),'C3CAC9')
            box((x,62.84+s*.311,1.471),(.035,.007,.054),'light:A5EACD')
    box((-1.712,62.84,2.168),(1.106,.604,.16),CLOUD)
    box((-1.712,62.529,2.168),(1.043,.021,.12),'CDD3D4')


def _display(x,y,a):
    # Two vertical screens on a black stem. The small yellow field and
    # blue footer frame a static case pictogram as in the public photograph.
    # No invented text or user interface, no new texture or area-light map.
    ca,sa=cos(a),sin(a)
    def pt(u,z,d):
        return x+ca*u+sa*d,y+sa*u-ca*d,z
    def rect(l,b,r,t,d,m):
        quad(pt(l,b,d),pt(r,b,d),pt(r,t,d),pt(l,t,d),m)
    box(pt(0,.942,-.052),(.049,.042,.323),INK,a,caps=(False,True))
    box(pt(0,1.214,-.045),(.172,.057,.156),INK,a)
    box((x,y,1.242),(.282,.055,.491),DARK,a)
    rect(-.129,1.006,.129,1.478,.029,'light:176CC5')
    rect(-.129,1.193,.129,1.478,.030,'light:BCBDB1')
    rect(-.118,1.204,.118,1.467,.031,'light:D4C34B')
    # Static three-quarter luggage pictogram, no text on this tiny face.
    pad=[pt(u,v,.032) for u,v in
         ((-.115,1.286),(.028,1.216),(.115,1.284),(-.028,1.36))]
    quad(*pad,'light:9CAEC7')
    a,b,c,d=[pt(u,v,.033) for u,v in
             ((-.098,1.34),(-.03,1.394),(.099,1.334),(.031,1.28))]
    e,f,g=[(u,v,h-.049) for u,v,h in (a,c,d)]
    quad(a,d,c,b,'light:B57155')
    quad(a,e,g,d,'light:944846')
    quad(d,g,f,c,'light:743F3A')
    for u,z in ((-.087,1.310),(.005,1.268)):
        rect(u,z,u+.014,z+.012,.034,'light:D4C8A0')
    rect(-.053,1.281,-.018,1.294,.034,INK)


def _infill():
    # Follow the inside arris including the first part of the S bend.
    top=[_pos(p,-.395,.781) for p in _spine(True)[1:-1] if p[1]<60]
    top.append((top[0][0],top[-1][1],.781))
    return top


def _screens(long):
    if long:
        top=_infill()
        for i,b in enumerate(top):
            a=top[i-1]
            kit.tri((CX,CY,.781),b,a,INK)
            quad(a,b,(*b[:2],0),(*a[:2],0),SLATE)
        for s in (-1,1):
            _display(CX+s*.397,58.83,s*.25)
    else:
        box((.49,58.89,.39),(.18,2.65,.78),INK,caps=(False,True))
        for y in (58.28,59.53):
            _display(.494,y,-pi/2)


def _tables(long):
    # Low open shelving and a pale, square-section repacking table.
    if long:
        for y in (59.165,59.923):
            for x in (2.35,2.724):
                box((x,y,.466),(.021,.021,.932),INK,caps=(False,False))
        for j in range(5):
            box((2.537,59.544,.103+j*.21),(.387,.774,.023),'C9A370')
        for s in (-1,1):
            kit.beam((2.354,59.168,.501+s*.401),
                     (2.354,59.92,.501-s*.401),.009,.009,INK)
    for x in (.765,1.356):
        for y in (67.13,69.29):
            box((x,y,.388),(.037,.037,.776),CLOUD,caps=(False,False))
        box((x,68.21,.73),(.021,2.16,.071),CLOUD)
    for y in (67.13,69.29):
        box((1.06,y,.225),(.59,.024,.038),CLOUD)
    box((1.06,68.21,.798),(.715,2.38,.044),IVORY)
    for j in range(4):
        box((1.092,68.964,.833+j*.038),(.38,.325,.026),'449EA7',caps=(False,False))
        box((1.092,68.964,.852+j*.038),(.398,.343,.012),'78C1C4')


def _finishes(long):
    end=END20 if long else END15
    # Frosted lower panels with a narrow clear screen and a polished edge.
    for x,l,r in ((-.542,60.53,62.247),(.457,65.488,end-.76)):
        w=.302 if x<0 else .092
        box((x,(l+r)/2,.569),(w,r-l,1.138),IVORY,caps=(False,True))
        stop=min(r,l+2.19)
        quad((x,l,1.138),(x,stop,1.138),(x,stop,1.943),(x,l,1.943),CLEAR)
        for y in (l,stop):
            box((x,y,1.544),(.021,.022,.812),STEEL)
        box((x,(l+stop)/2,1.95),(.016,stop-l,.014),CLOUD)
    # A squared return with a dark inset above the narrow shadow plinth.
    box((0,end-.27,.4505),(.936,.538,.777),IVORY,caps=(True,False))
    box((0,end-.27,.031),(.904,.518,.062),SLATE,caps=(False,False))
    box((0,end-.27,.857),(.939,.554,.036),INK)
    box((0,end+.003,.605),(.684,.019,.161),SLATE)
    # Panel joints on the long visible run, and a pale end fascia.
    for i in range(1,7):
        v=65.55+i*(end-66.2)/7
        box((-.392,v,.369),(.004,.006,.628),'A2A69F')
    box((0,end+.001,.299),(.882,.012,.421),'DCE0DD')
    # Small matte black back faces seen along the low white worktops.
    x=.49
    y=end-1.34
    tube((x,y,1.138),(x,y,1.64),.022,STEEL,8,caps=(False,True))
    box((x-.19,y,1.565),(.389,.041,.043),NICKEL)
    box((x-.387,y,1.565),(.493,.062,.286),INK)
    box((x-.387,y+.039,1.565),(.17,.024,.101),DARK)


def _bank(long,detail):
    front,back=_runs(long)
    if detail:
        _rollers(front)
        _rollers(back)
        _dividers(long)
    else:
        _casework(front)
        _casework(back)
        _shelf(long)
        _screens(long)
        _shell()
        _tables(long)
        _finishes(long)
        for p in _stations(long):
            _tray(p,.393,True)


def _envelopes(long):
    # The front is solid up to its turn centre. A sequence of short
    # symmetric slices follows its silhouette without blocking the space
    # beside the curved desk. Continue down each tangent independently.
    p=_spine(long)
    if long:
        arc=[_pos(q,.967,0) for q in _counter(True) if q[0]>=CX-1e-6]
        rim=[_pos(q,d,0) for q,d in next(_returns())[:-1]]+arc
        for a,b in zip(rim,rim[1:]):
            w=max(a[0],b[0])-CX+.009
            yield CX-w,b[1]-.009,CX+w,a[1]+.009
        yield CX+R-.401,CY,CX+R+.401,CY+LEAD+.003
        tail=_infill()[-1]
        yield .17,CY,tail[0],tail[1]
        yield 2.339,59.154,2.735,59.934
        p=[q for q in p[1:] if q[1]>=CY-1e-6]
    else:
        yield -.971,START15-.008,.399,START15+3.188
        yield .397,57.565,.581,60.215
        p=p[1:]
    for a,b in zip(p,p[1:]):
        xs,ys,_=zip(*(_pos(q,r,0) for q in (a,b) for r in (-.398,.398)))
        yield min(xs)-.003,min(ys)-.003,max(xs)+.003,max(ys)+.003
    for x in (-2.213,-1.211):
        yield x-.072,62.496,x+.072,63.184
    yield -.833,62.30,.833,64.88
    yield -.598,61.742,.598,65.438
    yield -.693,60.53,-.39,62.247
    yield .70,67.02,1.42,69.40
    end=END20 if long else END15
    yield .41,65.48,.513,end-.76
    yield -.47,end-.558,.47,end+.014


def _install(long,layout):
    kind='long' if long else 'short'
    placements=[(side*x,hand*side) for side in (-1,1) for x,hand in layout]
    for detail in (False,True):
        key='screening.'+kind+('.near' if detail else '')
        prototype(key)
        _bank(long,detail)
        # Instancing supports offsets. Mirror one prototype, including its
        # face winding, then reuse both hands throughout the two banks.
        src=kit.cur
        prototype(key+'.mirror')
        kit.cur.v=[(-x,y,z) for x,y,z in src.v]
        kit.cur.f=[f[::-1] for f in src.f]
        kit.cur.m=src.m.copy()
        kit.cur.smooth=src.smooth.copy()
        for x,hand in placements:
            duplicate(key if hand>0 else key+'.mirror',(x,0,0),34 if detail else 135)
    for x,hand in placements:
        for a,b,c,d in _envelopes(long):
            l,r=sorted((x+hand*a,x+hand*c))
            block(l,b,r,d,0.)


def _loose_trays():
    # The opening photograph shows clear tops. Other published views
    # show mixed rows of grey trays. Share one mesh per rotation.
    keys={}
    for long,layout in ((True,LONG),(False,SHORT)):
        for side in (-1,1):
            for j,(x,h) in enumerate(layout):
                hand=h*side
                for i,(u,y,nx,ny) in enumerate(_stations(long)):
                    if (i+2*j+side)%5 not in (0,2):continue
                    angle=(round(hand*nx,5),round(ny,5))
                    if angle not in keys:
                        key='screening.tray.'+str(len(keys))
                        prototype(key)
                        _tray((0.,0.,hand*nx,ny),0.)
                        keys[angle]=key
                    duplicate(keys[angle],(side*x+hand*u,y,TABLE),53)


def _belts():
    # Photo-backed steel stanchions and retractable black queue tape on
    # the timber apron, with breaks facing the individual curved fronts.
    prototype('screening.stanchion')
    tube((0,0,0),(0,0,.027),.146,NICKEL,12,caps=(False,True))
    tube((0,0,.027),(0,0,.073),.052,STEEL,10,caps=(False,True))
    tube((0,0,.073),(0,0,.911),.031,STEEL,8,caps=(False,False))
    tube((0,0,.911),(0,0,1.044),.043,NICKEL,8)
    tube((0,0,1.044),(0,0,1.055),.041,INK,8,caps=(False,True))
    batch('screening.tape',108)
    for side in (-1,1):
        for l,r in ((2.62,8.22),(10.4,18.51),(20.86,27.06),
                    (29.36,35.72),(38.02,43.54),(45.94,55.2),
                    (72.12,79.02),(81.42,91.86),(94.26,98.93)):
            a,b=sorted((side*l,side*r))
            y=55.52
            n=ceil((b-a)/2.33)
            for j in range(n+1):
                duplicate('screening.stanchion',(a+j*(b-a)/n,y,0),109)
            box(((a+b)/2,y,.976),(b-a,.009,.054),INK)
            block(a-.044,y-.044,b+.044,y+.044,0.)


def build():
    _install(True,LONG)
    _install(False,SHORT)
    _loose_trays()
    _belts()
