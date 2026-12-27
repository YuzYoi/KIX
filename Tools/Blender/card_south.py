"""T1 SOUTH LOUNGE, upper airside level, 13 August 2026.

The operator identifies this as a membership lounge. Airside Lounge was
renamed on 1 April. The side of the vestibule facing arrivals is closed.
https://www.kansai-airport.or.jp/service/lounge/gbc-membership
https://www.kansai-airport.or.jp/spot/17241
https://rs.kansai-airports.co.jp/business/2019/02/post-26.html

25 April photos (131600, 132051, 140052, 140430, 140111, 141143):
https://b0y0.com/blog/articles/76
Autumn 2025 approach, shower recess, carpet, art and service equipment:
https://rtwtabizuki.com/airportlounge/39645/  (IMG_8772-31 to -53)
Two-way sight lines, table colours, high backs, private bay, the earlier
China Airlines handout showing the step in the apron-side plan:
https://neopoint-travel.com/airportlounge/kix-airside-lounge
https://ci159.com/kix-airside-lounge-202308/
https://italian.hamburg001.com/kix-airside-lounge-facility
Only furniture types also consistent with the 2025/26 photos are retained.
The former 3F public route, old name and pandemic screens are omitted.
JALPAK's 2025/26 brochure gives 130 seats before the rename (PDF page 2):
https://creotravel.com/uploads/2026/02/a087fbd49287b935219c50bb2cde0b00.pdf#page=2

Local metres from the plane of the entrance looking south (+X). The apron
is on the left (+Y). Door and window positions are registered to card.py.
Furniture pitches, hidden room depths, rear partitions and quantities are
fitted to photographs and structural bays, not a current measured survey.
Food illustrates photographed categories, not the menu at a precise time.
"""
from math import ceil, cos, floor, pi, sin
from contextlib import contextmanager

import kit
from kit import box, quad, tube, beam, sign
from retail import slab, turned, art
from airside import globe

CHALK = 'wall:F0EEE7'
PLASTER = 'wall:DEDAD2'
PUTTY = 'wall:CDC2AD'
MILK = 'EFE7DA'
BONE = 'E4D9C6'
FOAM = 'D6BFA8'
LEATHER = '2C2B30'
LEAD = 'metal:333338'
INK = '1A1A20'
OAK = 'C8915E'
MAPLE = 'D7AB78'
NUT = '644437'
BRONZE = 'metal:96806C'
NICKEL = 'metal:ADABA5'
INOX = 'metal:C2C5C3'
GLASS = 'glass:B6D2D7'
COVE = 'light:FFE099'
SPOT = 'light:FFF5E5'
H = 2.45
PIERS = tuple(5 + 7.2*i for i in range(6))
COUNTER = .913


def _part(x,y,z,w,d,h,mat,angle=0.,*,bottom=None,top=True):
    """Base height relative to the finished floor."""
    box((x,y,z+h*.5),(w,d,h),mat,angle,caps=((z>0 if bottom is None else bottom),top))


def _fill(a,b,c,d,lo,hi,mat,*,bottom=None,top=True):
    _part((a+c)/2,(b+d)/2,lo,c-a,d-b,hi-lo,mat,bottom=bottom,top=top)


def _stem(x,y,z,r,h,mat,n=10,*,cap=True):
    tube((x,y,z),(x,y,z+h),r,mat,n,caps=(False,cap))


def _light(x,y,z=H,r=.058):
    _stem(x,y,z-.024,r+.016,.024,LEAD,12,cap=False)
    _stem(x,y,z-.027,r+.003,.009,'metal:8F8371',12,cap=False)
    ring=[(x+r*cos(i*pi/5),y-r*sin(i*pi/5),z-.029) for i in range(10)]
    kit.cur.add(ring,[tuple(range(10))],SPOT)


def _plate(x,y,z,w,h,n,key,*,rim=LEAD,t=.026,edge=.009):
    """Front surface of a monitor, photograph or enamel panel."""
    a,b=n
    _part(x-a*t/2,y-b*t/2,z-h/2,t if a else w,w if a else t,h,rim)
    sign((x+a*.0025,y+b*.0025,z),w-2*edge,h-2*edge,n,'card_'+key)


def _tile(x,y,z,w,h,n,index,*,menu=False):
    art(x,y,z,w,h,'card_print_south_menu' if menu else 'card_panel_south_plates',
        index,4,4 if menu else 3,n,inset=(.013,.02))


@contextmanager
def _pose(x,y,z=0.,angle=0.):
    """Local coordinates of a rigid fitting, restoring the parent space."""
    m=kit.cur
    start=len(m.v)
    yield
    c,s=round(cos(angle),12),round(sin(angle),12)
    m.v[start:]=[(x+c*a-s*b,y+s*a+c*b,z+h) for a,b,h in m.v[start:]]


class _Room:
    """Translate instances and collision together. Prototypes retain local XYZ."""
    def __init__(self,origin):
        self.origin=origin
        self.seats=0

    def point(self,x,y,z=0):
        return kit.add(self.origin,(x,y,z))

    def batch(self,name,far=74.,prefix='card.south.'):
        key=prefix+name
        kit.prototype(key)
        kit.duplicate(key,self.origin,far)

    def repeat(self,name,x,y,draw,far=52.,z=0):
        key='card.south.'+name
        if key not in kit._meshes:
            old=kit.cur
            kit.prototype(key)
            draw()
            kit.cur=old
        kit.duplicate(key,self.point(x,y,z),far)

    def block(self,a,b,c,d):
        x,y,z=self.origin
        kit.block(x+a,y+b,x+c,y+d,z)

    def occupied(self,x,y,w,d):
        self.block(x-w/2,y-d/2,x+w/2,y+d/2)

    def wall(self,a,b,c,d,m=PLASTER):
        _fill(a,b,c,d,0,H,m,top=False)
        self.block(a,b,c,d)


def _deck(a,b,c,d,mat):
    quad((a,b,0),(c,b,0),(c,d,0),(a,d,0),mat)


def _floor(r):
    # The deck in card.py has no upward cap in this room. These surfaces
    # meet at the same height without an overlay or a hidden step.
    r.batch('entry.tile',110.)
    # Flush porcelain joints continue towards the first pier.
    for i in range(9):
        for j in range(16):
            x,y=i*.6,j*.6
            u=min(x+.6,5.16)
            _deck(x,y,u-.003,y+.597,'floor:'+('464546','454345','484746')[(i+j*j)%3])
            _deck(u-.003,y,u,y+.597,'floor:74706A')
            _deck(x,y+.597,u,y+.6,'floor:74706A')
    _deck(5.16,0,13.78,3.64,'floor:595654')
    r.batch('south.buffet',96.,'card.floor.carpet.')
    _deck(13.78,0,28.8,3.64,'floor:8D725A')
    _deck(42.4,3.64,46.08,6.44,'floor:958879')
    _deck(28.8,3.6,46.08,3.64,'floor:958879')
    # A flush woven inlay, not an overlapping texture. Alternate indigo
    # and near-black sheaves meet the pale 48 cm cross-stripes. Each
    # oblique thread splits the entire sheaf into three non-overlapping
    # facets. The corners and the cutback keep the same world phase.
    r.batch('south.weave',110.,'card.floor.carpet.')
    _weave(5.16,3.64,5.76,9.6)
    _weave(42.24,3.64,42.4,9.6)
    _weave(42.4,6.44,46.08,9.6)
    key='card.floor.carpet.south.pile'
    kit.prototype(key)
    _weave(0,3.64,1.92,9.6)
    for i in range(19):kit.duplicate(key,r.point(5.76+1.92*i,0),110.)


def _weave(a,b,c,d):
    # One oblique thread per 1.92 m bay changes direction every bay.
    for j in range(floor(b/.48),ceil(d/.48)):
        y=j*.48
        lo,hi=max(b,y),min(y+.48,d)
        if hi-lo<1e-6:continue
        v=max(lo,y+.015)
        if v>lo:_deck(a,lo,c,v,'floor:AC9784')
        for k in range(floor(a/.24),ceil(c/.24)):
            u=k*.24
            for x,z,m in ((u,u+.081,'1E1E29'),(u+.081,u+.24,
                    ('30384F','23283F','2D324D','202337','363A50','242C42','262943','292D44')[k%8])):
                l,r=max(x,a),min(z,c)
                if r-l<1e-6:continue
                if (k//4+j)%2 or v-y>.016:
                    _deck(l,v,r,hi,'floor:'+m)
                    continue
                def thread(p):
                    q=(p-(k//4)*.96)/.96
                    return v+.024+(hi-v-.048)*(q if j%2 else 1-q)
                L,R=thread(l),thread(r)
                for f,g,h,w,color in ((v,v,R,L,m),(L,R,R+.006,L+.006,'756A6C'),
                                      (L+.006,R+.006,hi,hi,m)):
                    quad((l,f,0),(r,g,0),(r,h,0),(l,w,0),'floor:'+color)


def _flutes(a,b,c,d,lo,hi,side):
    """Tapered rhythm on the washed maple screens, seen from the public side."""
    along_x=side[1]!=0
    n=round(((c-a) if along_x else (d-b))/.087)
    for j in range(n):
        k=(j+.5)/n
        w=(.058,.038,.071,.041,.064,.073,.046)[j%7]
        m=('E0C59D','BD9565','CEAA7C','DEC6A4','DEBC90')[j%5]
        q=.012*(j%3)
        x=a+(c-a)*k if along_x else (a if side[0]<0 else c)
        y=b+(d-b)*k if not along_x else (b if side[1]<0 else d)
        t=.039+q
        _part(x+side[0]*t/2,y+side[1]*t/2,lo,w if along_x else t,
              t if along_x else w,hi-lo,m,bottom=lo>0,top=hi<H)


def _door(x,y,n,w,index,door='403B38',h=2.08):
    """Face, shadow reveal and latch, fixed on the service core."""
    with _pose(x,y,angle={(0,1):0,(-1,0):pi/2,(1,0):-pi/2,(0,-1):pi}[n]):
        _part(0,.009,0,w+.075,.018,h+.04,LEAD)
        _part(0,.022,.012,w,.016,h-.012,door)
        _part(0,.034,.012,w-.02,.012,.072,NICKEL)
        _part(w*.39,.044,.92,.042,.025,.225,NICKEL)
        tube((w*.39,.056,.978),(w*.39,.106,.978),.013,INOX,7)
        tube((w*.39,.106,.978),(w*.39-.128,.106,.978),.016,INOX,8)
        _tile(0,.033,1.58,.244,.122,(0,1),index)


def _pleat():
    # Four slopes of white plaster on the photographed shower return.
    a,b=.18,.175
    p=((-a,0,-b),(-a,0,b),(a,0,b),(a,0,-b))
    for j in range(4):
        kit.tri(p[j],p[(j+1)%4],(.108,-.065,.021),'wall:EAE5DA')


def _facilities(r):
    r.batch('facility.core')
    # The short internal corridor is reached beyond the wall photographs.
    # The central cubicles and BOH volumes are opaque, never walkable.
    r.wall(.10,.10,13.78,1.04,CHALK)
    r.wall(.10,1.04,1.42,2.44,CHALK)
    r.wall(.10,2.44,12.32,3.64,CHALK)
    r.wall(13.78,.10,14.06,1.07,PUTTY)
    r.wall(13.78,2.80,14.06,3.64,PUTTY)
    _fill(13.78,1.07,14.06,2.80,2.127,H,PUTTY,top=False)
    r.block(.10,.10,1.56,3.64)
    r.block(1.42,.10,13.78,1.17)
    r.block(1.42,2.31,12.32,3.64)
    _part(6.87,1.052,0,10.84,.024,.072,BRONZE)
    _part(6.87,2.423,0,10.84,.034,.092,NICKEL)
    _door(1.42,1.75,(1,0),.894,1)
    for x,n in ((3.63,2),(5.35,1),(10.40,3)):
        _door(x,1.04,(0,1),.88,n)
    _door(11.48,2.44,(0,-1),.91,4,'9E9180')
    for x,n in ((5.87,0),(10.94,3)):
        _part(x,1.225,1.91,.026,.370,.16,NICKEL)
        for s in (-1,1):
            _tile(x+s*.016,1.268,1.99,.242,.128,(s,0),n)
    r.batch('facility.relief',26.)
    for i in range(29):
        x=1.618+i*.367
        if 11.01-.18<x<11.97+.18:continue
        for j in range(6):
            r.repeat('facet',x,2.437,_pleat,23.,.274+.355*j)
    _part(6.31,2.366,2.272,9.40,.073,.178,MILK)


def _orchids():
    # The dark vase can be seen under the wall display in 140430.
    turned(0,0,0,((.059,0),(.079,.191),(.07,.224)),LEAD,9)
    for j in range(3):
        a=2.1*j
        p=(.048*cos(a),.048*sin(a),.217)
        q=(.149*cos(a),.133*sin(a),.45+.048*j)
        beam(p,q,.006,.006,'546536')
        for k in range(3):
            u=kit.add(q,(-.028*k*cos(a),-.028*k*sin(a),.041*k))
            if k:beam(q,u,.004,.004,'555830')
            for l in range(3):
                t=l*2*pi/3+.3
                globe(u[0]+.019*cos(t),u[1],u[2]+.019*sin(t),
                      .019,'FAF2E6',.62,1,5)
            globe(u[0],u[1]+.012,u[2],.012,'B56266',1.,1.,5)


def _checkin():
    # The terminal backs face the entrant. The screens face the staff side.
    _part(0,0,0,.18,.142,.016,LEAD)
    _part(.034,0,.016,.029,.048,.182,NICKEL)
    _part(.036,0,.097,.051,.305,.20,INK)
    _part(.005,0,.112,.018,.183,.11,LEAD)
    _part(-.005,0,.158,.006,.074,.019,'717477')
    _part(-.124,.02,0,.092,.151,.031,INK)
    _part(-.124,.02,.031,.073,.123,.003,'423E39')
    _part(-.161,.079,.034,.006,.012,.002,'light:6DDDBC')


def _reception(r):
    r.batch('reception')
    # A short opening along the glazing links the foyer to the reading bay.
    # Dark stone meets the woven floor just beyond the staff door.
    r.wall(3.85,3.64,4.037,6.70,'wall:B69575')
    r.wall(4.037,6.48,5.16,6.70,CHALK)
    _flutes(3.85,3.64,5.16,6.70,0,H,(-1,0))
    _part(3.751,5.24,1.355,.068,1.84,.761,LEAD)
    _part(3.715,5.24,1.373,.011,1.797,.725,'312F2F')
    _door(4.505,6.70,(0,1),.91,5,'E7E6DF')
    r.block(3.76,3.64,4.04,6.70)
    r.block(3.85,6.48,5.16,6.823)
    # Desk, inset toe kick, side return and swing panel to the staff side.
    _fill(2.275,3.67,2.982,6.925,0,.159,BRONZE,top=False)
    _fill(2.216,3.655,3.025,6.971,.158,.97,'E6DFD4')
    _fill(2.185,3.645,3.052,6.99,.969,1.013,'F2EBDB')
    _part(3.407,6.617,0,.811,.047,1.013,NUT)
    _part(3.419,6.617,1.013,.78,.059,.015,BRONZE)
    r.block(2.185,3.64,3.85,6.997)
    # A low, wood-cased bag shelf on the right of the counter.
    for x in (1.735,2.064):
        for y in (3.724,4.43):
            _stem(x,y,0,.014,.207,LEAD,7)
    _part(1.888,4.077,.206,.473,.838,.244,NUT)
    _part(1.888,4.077,.449,.489,.846,.026,MAPLE)
    r.occupied(1.888,4.077,.489,.846)
    for y in (4.61,6.06):
        r.repeat('reception.pos',2.584,y,_checkin,28.,1.013)
    r.batch('reception.fittings',30.)
    # A black at-counter lamp, veil of brass uprights and a luggage mat.
    _stem(2.608,6.71,1.013,.087,.012,LEAD,14)
    _stem(2.608,6.71,1.025,.009,.30,BRONZE)
    turned(2.608,6.71,1.274,((.095,0),(.068,.105)),'5E5350',14)
    _part(2.392,5.30,1.013,.229,.482,.006,'82694D')
    # Entry barrier column, abutting the first wrapped pier.
    _part(4.997,8.417,0,.13,.323,.994,LEAD)
    _part(4.997,8.417,.994,.134,.329,.025,INK)
    _part(4.93,8.417,.856,.013,.054,.061,'DE6551')
    r.occupied(4.997,8.417,.15,.33)
    # Small flowers on the side shelf, set back from the walking line.
    r.occupied(4.295,4.102,.40,.526)
    for x in (4.124,4.466):
        for y in (3.897,4.307):_part(x,y,0,.030,.030,.548,NUT)
    _part(4.295,4.102,.548,.365,.455,.095,NUT)
    _part(4.295,4.102,.643,.40,.526,.036,MAPLE)
    r.repeat('flower',4.295,4.102,_orchids,16.,.679)


def _pad(x,y,z,w,d,h,m):
    """A plump cushion with a rolled front and a narrow upholstered seam."""
    rings=((.028,0),(.005,.014),(0,h-.034),(.013,h-.014),(.048,h))
    p=[]
    for e,t in rings:
        r=min(.050,.23*min(w,d))
        e=min(e,.23*min(w,d))
        for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for k in range(3):
                a=j*pi/2+k*pi/4
                p.append((x+sx*(w*.5-r-e)+r*cos(a),y+sy*(d*.5-r-e)+r*sin(a),z+t))
    n=12
    f=[(k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i)
       for k in range(0,len(p)-n,n) for i in range(n)]
    kit.cur.add(p,f+[tuple(range(len(p)-n,len(p))),tuple(reversed(range(n)))],m,len(f))


def _bucket(w):
    # One continuous U with a cream shell wrapped around a dark insert.
    # The two-seat version has a single surround and paired cushions.
    slab(0,0,0,w-.084,.625,.054,.068,'3D342F',base=False)
    slab(0,0,.052,w,.726,.232,.093,'E6DAC6')
    n=2 if w>1 else 1
    for j in range(n):
        pitch=(w-.204)/n
        _pad((j-(n-1)*.5)*pitch,.057,.276,pitch-.005,.614,.131,LEATHER)

    def loop(e,z):
        r=.170-e*.49
        a=w/2-e
        b=-.363+e
        out=[(-a,.359-e*.12,z)]
        for j,s in enumerate((-1,1)):
            for k in range(5):
                t=pi+(j+k*.25)*pi/2
                out.append((s*(a-r)+r*cos(t),b+r+r*sin(t),z))
        return out+[(a,.359-e*.12,z)]

    pairs=((0,.283),(.003,.733),(.012,.755),(.025,.768),
           (.080,.768),(.102,.754),(.112,.727),(.119,.441),(.100,.280))
    loops=[loop(e,z) for e,z in pairs]
    for start,end,mat in ((0,5,MILK),(5,8,LEATHER)):
        v=[p for ring in loops[start:end+1] for p in ring]
        n=len(loops[0])
        f=[(k+i,k+i+1,k+n+i+1,k+n+i) for k in range(0,len(v)-n,n) for i in range(n-1)]
        kit.cur.add(v,f,mat,len(f))
    # Sewn-in end caps. Keep the inside edge visibly dark at grazing angles.
    for s in (0,-1):
        p=[v[s] for v in loops]
        if s==0:p.reverse()
        kit.cur.add(p,[tuple(range(len(p)))],MILK)


def _side_table():
    turned(0,0,0,((.146,0),(.146,.011),(.057,.028),(.017,.069),
                  (.014,.537)),LEAD,10,False)
    tube((0,0,.537),(0,0,.549),.184,'A46C45',14,caps=(True,False))
    turned(0,0,.549,((.184,0),(.178,.008)),MAPLE,14)


def _row(r,x,y,seats):
    # Pair seats share one continuous shell. The little tables at the
    # cushion joints leave the back aisle open as in the south-end photos.
    start=x
    for n in seats:
        w=.784 if n==1 else 1.413
        r.repeat('bucket.'+str(n),x+w/2,y,lambda:_bucket(w))
        r.block(x,y-.364,x+w,y+.364)
        r.seats+=n
        if n==2:
            _round_table(r,x+w/2,y+.542)
        else:
            _round_table(r,x+.025,y+.542)
        x+=w+.014
    return x-start-.014


def _round_table(r,x,y):
    r.repeat('oak.table',x,y,_side_table,39.)
    # Two strips bound the circular top closely at shoulder height.
    r.occupied(x,y,.369,.269)
    r.occupied(x,y,.269,.369)


def _upright():
    feet=len(kit.cur.v)
    for a in (-1,1):
        for b in (-1,1):
            beam((a*.212,b*.204,.001),(a*.177,b*.169,.414),.037,.046,'422F28')
    _feet(feet)
    _part(0,0,.38,.406,.39,.051,'674B3C')
    _pad(0,0,.417,.478,.445,.083,'B89C7B')
    # A broad bowed back, two small ears where the upholstery turns over.
    beam((0,-.192,.456),(0,-.239,.903),.47,.056,'B49879')
    for a in (-1,1):
        beam((a*.223,-.181,.449),(a*.223,-.225,.891),.043,.056,'A2886A')
    _part(0,-.267,.864,.113,.012,.023,NICKEL)


def _feet(start):
    # Mitre the ends of the raked legs flush with the finished floor.
    kit.cur.v[start:]=[(x,y,0 if z<.035 else z) for x,y,z in kit.cur.v[start:]]


def _outlet():
    slab(0,0,0,.188,.067,.007,.009,'DED2BC',1,base=False)
    _part(-.052,0,.007,.050,.044,.004,'C2B59C')
    for s in (-1,1):_part(-.052+.011*s,0,.011,.004,.024,.001,LEAD)
    # The adjacent USB socket was blanked on the photographed installation.
    _part(.035,0,.007,.086,.046,.006,'DBCDB4')
    _part(.035,.014,.013,.037,.003,.002,BRONZE)


def _desk(r,a,b,n):
    r.seats+=n
    r.block(a,8.773,b,9.47)
    _fill(a,8.773,b,9.461,.696,.744,'A57555')
    _fill(a+.04,9.302,b-.04,9.423,0,.696,NUT)
    _fill(a+.01,9.27,b-.01,9.29,.533,.675,LEAD)
    pitch=(b-a)/n
    for i in range(n):
        x=a+pitch*(i+.5)
        y=8.428+(.017,-.025,0.,.025,-.033,.016)[i%6]
        r.repeat('desk.olive',x,y,_upright)
        r.occupied(x,y-.018,.49,.512)
        r.repeat('desk.outlet',x+pitch*.29,9.193,_outlet,14.,.744)
        if i:
            _part(x-pitch*.5,9.124,.744,.015,.541,.008,BRONZE)
            # A frosted acrylic half-screen between successive work places.
            _part(x-pitch*.5,9.124,.752,.008,.534,.286,'glass:D2DCDC')
            _part(x-pitch*.5,9.124,1.037,.008,.534,.004,'C1CDCE')
    for x in (a+.044,(a+b)*.5,b-.044):
        _part(x,9.109,0,.061,.565,.695,'866148')


def _wood(p):
    # Applied in mill-cut strips. Every edge is shared with its neighbour.
    def lerp(a,b,t):
        return tuple(x+(y-x)*t for x,y in zip(a,b))
    a,b,c,d=p
    for i,m in enumerate(('966D47','A57E54','996F4E','AB8054','957149','AB8056','99744A','A67F55')):
        quad(lerp(a,b,i/8),lerp(a,b,(i+1)/8),lerp(d,c,(i+1)/8),lerp(d,c,i/8),m)


def _wing_chair():
    """Striped lamination, angular exterior backs and a fixed pedestal."""
    _part(0,0,0,.455,.449,.021,LEAD)
    _stem(0,0,.021,.051,.241,LEAD,9,cap=False)
    _part(0,.008,.234,.347,.432,.048,LEAD)
    _pad(0,.073,.274,.56,.614,.15,'947766')
    # Upholstered interior slants back from the seat. Five facets under
    # the backrest meet a wider shoulder and point into the side wings.
    for s in (-1,1):
        p=((0,-.316,.246),(s*.284,-.227,.341),
           (s*.318,-.36,1.047),(0,-.456,1.149))
        if s<0:p=p[::-1]
        _wood(p)
        q=((s*.284,-.227,.341),(s*.287,.368,.339),
           (s*.307,.389,.51),(s*.318,-.36,1.047))
        if s<0:q=q[::-1]
        _wood(q)
        a=(s*.262,-.19,.373)
        b=(s*.265,.375,.365)
        c=(s*.266,.38,.503)
        d=(s*.28,-.319,1.046)
        e=(s*.318,-.36,1.047)
        f=(s*.307,.389,.51)
        for face in ((a,d,c,b),(d,e,f,c),(b,c,f,(s*.287,.368,.339))):
            quad(*(face if s>0 else face[::-1]),'986F4E')
        quad((0,-.456,1.149),e,d,(0,-.348,1.14),'AE845D')
        quad((0,-.316,.246),p[1 if s>0 else 2],a,(0,-.19,.33),'624633')
        quad((0,-.316,.246),(0,.369,.274),(s*.287,.368,.339),
             (s*.284,-.227,.341),'694E37')
        # A continuous, padded insert follows the sloping shoulder line.
        # The top roll and both edges use the exact seams of the outer shell.
        def pt(u,v):
            x=u*s*(.262+.018*v)
            y=-.19-v*(.158-.029*u)+.093*(1-u**3)*sin(v*pi)**.3
            h=.330+.810*v+u*(.043-.137*v)
            return x,y,h
        for u,v in ((0,.67),(.67,.90),(.90,1.)):
            for lo,hi in ((0,.14),(.14,.88),(.88,.969),(.969,1.)):
                face=(pt(u,lo),pt(u,hi),pt(v,hi),pt(v,lo))
                quad(*(face if s>0 else face[::-1]),'907666' if lo<.88 else '917A68')


def _powerbox():
    _part(0,0,.0,.17,.275,.215,NICKEL)
    _part(0,-.14,.10,.078,.012,.09,LEAD)
    for i in (-1,1):
        for j in (-1,1):
            _part(.011*i,-.147,.139+.018*j,.004,.003,.017,'86888A')
    _tile(0,-.139,.053,.114,.057,(0,-1),8)


def _window(r):
    r.batch('window')
    # PIERS align with the 7.2 m mullions in the common envelope. The
    # dropped edge soffit over the last 1.05 m starts at y = 8.55 m.
    for i,x in enumerate(PIERS):
        _part(x,9.025,0,.427,.862,.10,LEAD)
        _part(x,9.025,.10,.395,.827,2.08,LEAD,top=False)
        for j in range(5):
            _part(x,9.025,.104+j*.416,.416,.851,.409,'DFDDD6')
        # Continue the head panel to the actual sloped soffit. The core
        # sits behind a fine reveal rather than stopping at the glass head.
        p=[(x+a,9.025+b) for a,b in ((-.208,-.4255),(.208,-.4255),
                                      (.208,.4255),(-.208,.4255))]
        for j,(a,b) in enumerate(p):
            u,v=p[(j+1)%4]
            quad((a,b,2.178),(u,v,2.178),(u,v,H-(v-8.55)*.27/1.05),
                 (a,b,H-(b-8.55)*.27/1.05),'DFDDD6')
        r.occupied(x,9.025,.432,.87)
        if i in (0,1,3,5):
            _plate(x,8.586,1.681,.284,.138,(0,-1),'panel_south_wifi',t=.014,edge=.003)
        if i in (1,3,5):
            _part(x,8.539,2.202,.076,.205,.09,LEAD)
            _part(x,8.426,1.929,.056,.080,.327,LEAD)
            _part(x,8.384,1.936,.086,.095,.062,LEAD)
            # The set is pitched towards the seats, above a clothes rail.
            with _pose(x,8.302,1.954,pi/2):
                first=len(kit.cur.v)
                _plate(0,0,0,.853,.480,(-1,0),'media_south_info',t=.06,edge=.014)
                a=.194
                kit.cur.v[first:]=[(u*cos(a)-h*sin(a),v,u*sin(a)+h*cos(a))
                                   for u,v,h in kit.cur.v[first:]]
            _part(x,8.518,1.554,.030,.186,.034,BRONZE)
            tube((x-.228,8.425,1.554),(x+.228,8.425,1.554),.012,BRONZE,8)
            for j in (-1,0,1):
                u=x+.095*j
                beam((u,8.425,1.554),(u,8.425,1.503),.011,.009,BRONZE)
                for s in (-1,1):
                    beam((u,8.425,1.51),(u,8.425+s*.145,1.41),.013,.021,'874E2A')
                tube((u,8.28,1.41),(u,8.57,1.41),.005,'764732',6)
            r.occupied(x,8.412,.874,.32)
        if i in (0,3,5):
            end=PIERS[i+1]-.228 if i<5 else 45.865
            _desk(r,x+.228,end,8 if i<5 else 5)
        else:
            _fill(x+.227,9.275,x+6.973,9.425,0,.182,'C1B7AC')
            r.block(x+.227,9.275,x+6.973,9.425)
            for j in range(7):
                u=x+.72+.96*j
                r.repeat('walnut.highback',u,8.382,_wing_chair)
                r.occupied(u,8.348,.64,.853)
                _round_table(r,u,9.029)
                if j<6:
                    r.repeat('power',u+.48,9.24,_powerbox,25.)
                    r.occupied(u+.48,9.23,.17,.294)
                r.seats+=1


def _artwall(r):
    r.batch('gallery')
    _part(8.573,3.669,.017,7.323,.058,.105,NUT)
    for j,x in enumerate((7.433,9.176,10.955)):
        _plate(x,3.701,1.51,.659,.451,(0,1),'print_south_sky'+str(j),rim=LEAD,t=.061,edge=.005)
    # Small square wood clock between the flight board and the washroom
    # opening. Time agrees with the clock in Flights.json.
    _plate(9.176,3.704,2.026,.342,.342,(0,1),'panel_south_time',t=.064,rim=NUT)
    _plate(5.929,3.721,1.629,.937,.536,(0,1),'lcd_south_board',t=.081,edge=.016)
    _fill(12.32,3.182,13.78,3.65,2.105,H,PUTTY,top=False)
    _part(13.047,3.688,2.119,.693,.077,.183,LEAD)
    _tile(13.047,3.729,2.21,.352,.175,(0,1),0)
    # Slotted door return below the staff entrance and a loose waiting chair.
    _part(4.958,4.04,0,.558,.508,.083,NUT)
    _part(4.958,4.04,.081,.632,.564,.234,OAK)
    _pad(4.958,4.084,.306,.531,.496,.123,'C9B895')
    _part(4.958,3.766,.308,.59,.097,.402,FOAM)
    for s in (-1,1):_part(4.958+s*.292,4.062,.313,.05,.499,.276,MAPLE)
    r.occupied(4.958,4.04,.638,.596)
    r.seats+=1
    _row(r,5.358,4.115,[1]*8)
    _row(r,9.148,6.058,[1,2,2])
    _row(r,14.271,6.058,[2,2])
    _row(r,14.271,4.115,[2,2])
    _part(17.625,3.937,0,.83,.479,.072,INK)
    _part(17.625,3.937,.072,.858,.507,.898,'504F51')
    _part(17.625,3.937,.969,.872,.519,.038,NICKEL)
    r.occupied(17.625,3.955,.872,.554)
    for s in (-1,1):
        _part(17.625+.214*s,4.202,.105,.412,.022,.819,'5C5D60')
        _part(17.625+.063*s,4.222,.786,.031,.018,.108,NICKEL)


def _dining_chair(green):
    # Four-spoke fixed swivel. One unbroken fabric pattern wraps the
    # curved back around the seat pad, stopping at its front edge.
    _stem(0,0,.030,.031,.365,LEAD,9,cap=False)
    feet=len(kit.cur.v)
    for i in range(4):
        a=pi*(i/2+.23)
        beam((0,0,.070),(.263*cos(a),.263*sin(a),.012),.041,.032,LEAD)
    _feet(feet)
    _pad(0,-.036,.381,.445,.405,.098,'625749')
    _part(0,0,.338,.209,.168,.052,LEAD)
    n=10
    def pt(j,r,z):
        a=pi*j/n
        return r*cos(a),r*sin(a)+.007,z
    for j in range(n):
        k=j+1
        a,b,c,d=pt(j,.263,.409),pt(k,.263,.409),pt(k,.273,.77),pt(j,.273,.77)
        i,l,m,h=pt(j,.229,.432),pt(k,.229,.432),pt(k,.233,.768),pt(j,.233,.768)
        if green:
            quad(a,b,c,d,'A3AE77')
        else:
            for t in range(4):
                v=pt(j,.263+t*.0025,.409+t*.09025)
                w=pt(k,.263+t*.0025,.409+t*.09025)
                u=pt(k,.2655+t*.0025,.49925+t*.09025)
                q=pt(j,.2655+t*.0025,.49925+t*.09025)
                kit.tri(v,w,q,'A5AD72' if (j+t)%2 else 'AEB578')
                kit.tri(w,u,q,'EEE6D1')
        quad(i,h,m,l,'63584F')
        quad(d,c,m,h,'928765')
        quad(a,i,l,b,'63584F')
        if j==0:quad(a,d,h,i,'62574D')
        if k==n:quad(b,l,m,c,'62574D')


def _banquette():
    _part(0,0,0,.697,.515,.086,LEAD)
    _part(0,0,.086,.696,.588,.237,'A58C79')
    _pad(0,.055,.315,.696,.509,.121,'B8A18B')
    for j in range(3):
        _pad(0,-.197-.019*j,.421+.211*j,.696,.184,.213,'B8A799')
    _part(0,.301,.151,.18,.018,.074,LEAD)
    for i in (-1,1):
        for j in (-1,1):
            _part(.041*i+.009*j,.312,.176,.004,.005,.020,NICKEL)


def _dining_table():
    for s in (-1,1):
        turned(.359*s,0,0,((.167,0),(.165,.017),(.061,.037),(.024,.088),
                        (.022,.675)),LEAD,12,False)
        _part(.359*s,0,.658,.225,.225,.029,LEAD)
    slab(0,0,.685,1.164,.648,.024,.024,'7F5837')
    slab(0,0,.708,1.162,.646,.017,.024,MAPLE,base=False)


def _dining(r):
    # Canteen tables and high back cushions against the glass over the
    # second food counter. The removable clear centre screens are omitted.
    for j in range(6):
        x=18.832+1.4*j
        r.repeat('dine.pedestal',x,4.814,_dining_table)
        r.occupied(x,4.814,1.165,.65)
        for s in (-1,1):
            u=x+.35*s
            r.repeat('dine.bench',u,4.012,_banquette)
            y=5.445+(.042,-.024,.0,.023)[(j+(s>0))%4]
            green=(j,s) in ((0,-1),(5,1))
            r.repeat('dine.linen' if green else 'dine.triangle',u,y,
                     lambda:_dining_chair(green))
            r.occupied(u,y+.012,.552,.54)
            r.seats+=2
    r.block(18.13,3.697,26.534,4.33)


def _club():
    slab(0,0,0,.713,.719,.115,.057,'222326',base=False)
    _pad(0,0,.108,.741,.751,.193,'332F2C')
    _pad(0,.041,.283,.546,.617,.162,'242427')
    _pad(0,-.297,.301,.655,.192,.489,'262628')
    for s in (-1,1):_pad(s*.32,.009,.258,.112,.698,.365,'27272B')


def _rear(r):
    r.batch('aft.slats')
    # Keep a transverse opening before the reduced-depth tail. Another
    # cut in the centre bank allows access to the inner row from either end.
    _fill(28.90,3.707,42.40,3.759,0,H,PUTTY,top=False)
    r.block(28.87,3.687,42.4,3.827)
    for x in (28.9,35.656):
        _flutes(x,3.703,x+6.744,3.754,.042,1.014,(0,1))
        _flutes(x,3.703,x+6.744,3.754,1.894,H,(0,1))
    for i in range(27):
        for j in range(2):
            _part(29.15+i*.5,3.769,1.019+.437*j,.497,.024,.434,
                  ('wall:D7CFBF','wall:BFB5A4','wall:D1C8B7','wall:C9C2B4')[(i+3*j)%4])
    _row(r,28.901,4.202,[1,1,1,2,2,2,2,2,2,1,1,1])
    _row(r,26.886,6.059,[2,2,2,2,1])
    _row(r,34.561,6.059,[1,2,2,2,2])
    # Private bay behind the translucent striped screen. The published
    # view establishes a three-chair bank and round table. The opposite
    # bank and exact size of the return are inferred from the bay width.
    r.wall(42.4,3.72,42.505,6.436,PLASTER)
    for a,b in ((42.505,43.451),(45.03,45.98)):
        _fill(a,6.38,b,6.436,0,.364,NUT)
        _fill(a,6.38,b,6.436,2.135,H,NUT,top=False)
        _fill(a,6.394,b,6.406,.364,2.135,GLASS)
        for j in range(8):
            _part(a+(b-a)*(j+.5)/8,6.416,.365,.029,.016,1.77,BONE)
        r.block(a,6.376,b,6.437)
    for s in (-1,1):
        x=44.246+s*1.313
        for j in range(3):
            y=4.20+.758*j
            def chair():
                with _pose(0,0,0,s*pi/2):_club()
            r.repeat('club.'+str(s),x,y,chair)
            r.occupied(x,y,.755,.745)
            r.seats+=1
        _part(x,6.199,0,.749,.301,.60,OAK)
        _part(x,6.199,.6,.757,.311,.016,MAPLE)
        r.occupied(x,6.199,.758,.312)
    turned(44.246,4.915,0,((.234,0),(.232,.014),(.045,.035),(.032,.06),
                           (.032,.595)),LEAD,16)
    tube((44.246,4.915,.593),(44.246,4.915,.616),.387,OAK,22)
    r.occupied(44.246,4.915,.78,.55)
    r.occupied(44.246,4.915,.55,.78)


def _rails(r):
    r.batch('recesses',62.)
    for k in range(2):
        # In the reference each dark slot jogs once over the sight line
        # from the lobby to the seats, then resumes parallel to the apron.
        v=6.455+.741*k
        u=10.314+.18*k
        p=((5.24,v),(u,v),(u+1.35,v-.81),(42.231,v-.81))
        for (x,y),(a,b) in zip(p,p[1:]):
            quad((x,y+.064,H-.009),(a,b+.064,H-.009),
                 (a,b-.064,H-.009),(x,y-.064,H-.009),LEAD)
    for j in range(6):
        x=PIERS[j]
        length=6.49 if j<5 else 4.494
        for y in (8.061,8.111):
            _part(x+.28+length*.5,y,H-.008,length,.019,.008,LEAD,top=False)
        for y in (5.018,5.063):
            _part(x+.31+length*.5,y,H-.008,length-.21,.021,.008,'6F6D66',top=False)
    r.batch('south.rails',86.,'card.lights.')
    for k in range(2):
        for j in range(12):
            x=6.16+j*3.212+.198*k
            y=6.455+.741*k-(.81 if j>=2 else 0)
            _light(x,y,r=.048)
    for j in range(10):
        _light(5.69+4.214*j,7.826,r=.053)
    for x in (6.00,7.433,9.176,10.955,15.327,20.637,25.714,29.83,34.28,38.736):
        _light(x,4.19)
    r.batch('south.entry',80.,'card.lights.')
    for x in (1.151,2.80,4.343):
        for y in (5.365,7.568):
            if not (x>4 and y<7):_light(x,y)
    for x in (2.65,5.32,7.99,10.66,13.07):_light(x,1.764)
    _light(13.055,2.96)
    _light(44.25,4.97)
    _part(3.632,5.20,H-.035,.056,2.992,.034,COVE,top=False)
    _part(2.260,5.30,.111,.036,3.248,.045,COVE)
    _part(2.632,6.928,.116,.70,.036,.04,COVE)
    _part(6.31,2.365,2.264,9.36,.054,.008,COVE)
    r.batch('south.buffet',77.,'card.lights.')
    for j in range(6):
        _light(14.83+2.41*j,2.027,r=.060)


def _counter_run(a,b,c,d,inward,open_bay=False):
    # Black laminate service counters with a stainless nose, recessed
    # kick, built-in coolers and one open shelf for dishes.
    f=d if inward>0 else b
    _fill(a,b+.061,c,d-.061,0,.095,INK,top=False)
    _fill(a,b+.028,c,d-.028,.095,.254,'403A38')
    _fill(a,b,c,d,.759,COUNTER-.03,LEAD)
    _fill(a-.007,b-.008,c+.007,d+.008,COUNTER-.03,COUNTER,'514D4B')
    _part((a+c)*.5,f+inward*.011,COUNTER-.021,c-a,.008,.012,BRONZE)
    if open_bay:
        _fill(a,b+.021,c,d-.413,.254,.759,'464038')
        _fill(a,b,c,d,.258,.28,LEAD)
        _fill(a,d-.024,c,d,.264,.287,NICKEL)
    else:
        _fill(a,b+.021,c,d-.021,.254,.759,'312F30')
        n=ceil((c-a)/.617)
        w=(c-a)/n
        for i in range(n):
            x=a+(i+.5)*w
            _part(x,f-.012*inward,.275,w-.012,.016,.467,'423F3F')
            if i%6 in (1,2):
                for j in range(7):
                    _part(x,f,.348+.042*j,w*.78,.009,.022,INK)
            else:
                _part(x,f,.695,w*.32,.013,.012,NICKEL)


def _tent(x,y,z,index,side=1):
    """Low menu card on a brass foot, facing across the service aisle."""
    _part(x,y,z,.124,.047,.005,BRONZE)
    _part(x,y,z+.005,.128,.007,.076,'29292C')
    _tile(x,y+side*.005,.043+z,.125,.073,(0,side),index,menu=True)


def _notice(x,y,z,side=1):
    _part(x,y,z,.200,.062,.005,NICKEL)
    _plate(x,y+side*.004,z+.143,.198,.276,(0,side),'print_south_notice',
           t=.008,rim='DDDDDB',edge=.003)


def _crockery():
    # Nested square bowls. Only the uppermost needs a well.
    for j in range(11):
        slab(0,0,j*.015,.175,.174,.013,.022,'F8F4EA',1,base=False)
        if j<10:_part(0,0,.013+j*.015,.154,.153,.002,'BFB7A6')
    slab(0,0,.163,.148,.147,.003,.023,'DBD7CE',1,base=False)


def _mugs():
    for j in range(3):
        z=.077*j
        turned(0,0,z,((.034,0),(.044,.012),(.046,.077)),MILK,8,j<2)
        for k in (z+.013,z+.059):_part(-.055,0,k,.026,.011,.009,MILK)
        _part(-.067,0,z+.015,.009,.011,.048,MILK)
    turned(0,0,.231,((.046,0),(.043,.002),(.038,-.024)),MILK,8)


def _tongs():
    slab(0,0,0,.12,.299,.016,.032,INOX)
    slab(0,0,.016,.103,.278,.003,.027,'70645B',base=False)
    for s in (-1,1):
        beam((s*.035,-.116,.024),(s*.003,.125,.046),.006,.011,INOX)
        slab(s*.034,-.10,.020,.024,.066,.006,.010,BRONZE,1)


def _chafer():
    """Stainless chafing dish on its induction plate. See 140052, 140111."""
    slab(0,0,0,.440,.472,.048,.027,INK)
    slab(0,-.019,.048,.424,.357,.103,.047,'metal:969492')
    slab(0,-.019,.151,.471,.399,.018,.046,INOX)
    slab(0,-.019,.169,.444,.383,.008,.045,'metal:6E6962')
    # Roll the lid onto the central inspection pane. The top and hinge
    # catch the downlight even at a low viewing angle along the counter.
    rings=((.219,.186,.177),(.209,.176,.201),(.177,.145,.232),(.152,.114,.247))
    v=[]
    for w,d,h in rings:
        for i,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(4):
                q=(i+j/3)*pi/2
                v.append((a*(w-.066)+.066*cos(q),b*(d-.066)+.066*sin(q)-.019,h))
    f=[(k+i,k+(i+1)%16,k+16+(i+1)%16,k+16+i)
       for k in range(0,48,16) for i in range(16)]
    kit.cur.add(v,f,INOX,len(f))
    kit.cur.add(v[-16:], [tuple(range(16))],'metal:AC9981')
    _stem(0,-.019,.247,.013,.008,BRONZE,8)
    _stem(0,-.019,.255,.021,.007,INOX,10)
    for s in (-1,1):
        _part(s*.094,.162,.19,.012,.052,.026,NICKEL)
        _part(s*.074,.23,.014,.024,.014,.009,'BAB6AE')
    tube((-.10,.182,.21),(.10,.182,.21),.010,INOX)
    tube((-.149,-.219,.175),(.149,-.219,.175),.014,NICKEL)
    _part(0,.234,.013,.046,.01,.015,'6C3333')


def _soup():
    turned(0,0,0,((.144,0),(.173,.037),(.185,.147),(.170,.178)),INK,16)
    turned(0,0,.178,((.17,0),(.18,.011),(.15,.026),(.07,.034)),INOX,16)
    _part(0,0,.211,.086,.024,.021,LEAD)
    for s in (-1,1):
        _part(s*.2,0,.120,.069,.083,.030,LEAD)
        _part(s*.064,.175,.063,.042,.02,.046,'BA4D43' if s==1 else '3E9D9A')
    _part(0,.181,.065,.057,.019,.036,'E2E1DA')
    _part(0,.192,.083,.032,.006,.01,'BE363A')


def _hot(r):
    r.batch('service.hot',33.)
    r.repeat('stockpot',14.366,.676,_soup,28.,COUNTER)
    for i,x in enumerate((14.985,15.70)):
        r.repeat('chafer',x,.665,_chafer,34.,COUNTER)
        r.repeat('serve.tongs',x-.342,.748,_tongs,16.,COUNTER)
        _tent(x,.982,COUNTER,1+i)
    _tent(14.366,.947,COUNTER,0)
    slab(14.366,.348,COUNTER,.404,.217,.122,.032,NUT)
    for j in range(4):
        _part(14.366,.451,.919+.027*j,.399,.013,.006,OAK)
    _fill(14.662,.241,16.005,.39,COUNTER,1.064,INOX)
    for x in (14.718,15.303):
        _part(x,.310,1.064,.021,.116,.35,NICKEL)
    _part(15.01,.31,1.414,.617,.139,.014,INOX)
    _notice(15.007,.317,1.064)
    # A pair of laminated sheets above the tray. The higher diagrams
    # show allergen symbols in the reference; no ingredient claims made.
    for x in (14.867,15.155):
        _part(x,.311,1.428,.251,.012,.193,BONE)
        sign((x,.319,1.524),.246,.186,(0,1),'card_print_south_key')
    _notice(15.667,.32,1.064)
    # Front edge of a long open shelf, below the two dishes.
    slab(15.271,.798,.280,1.34,.326,.017,.029,INK,base=False)
    slab(14.33,.798,.280,.49,.326,.017,.029,INK,base=False)
    for i in range(7):
        r.repeat('crockery',14.724+.181*i,.841,_crockery,13.,.297)
    for i in range(3):
        for y in (.732,.87):
            r.repeat('mugs',14.196+i*.144,y,_mugs,15.,.297)


def _salads(r):
    # The service well is recessed *within* a raised stainless surround.
    # Spring tongs hang between the ham and the small desserts in IMG_8772.
    r.batch('service.chilled',29.)
    slab(17.281,.619,COUNTER,2.358,.746,.081,.028,INOX)
    slab(17.281,.619,.994,2.157,.552,.005,.014,LEAD,base=False)
    for i,x in enumerate((16.376,16.702,17.065,17.45,17.818,18.15)):
        _tent(x,.289,.994,3+i)
    for x in (16.373,16.699):
        slab(x,.622,.999,.297,.425,.053,.032,MILK)
        slab(x,.622,1.052,.258,.387,.005,.026,'828746' if x<16.5 else 'D7AC62')
        for i in range(15):
            a=x+(i%3-1)*.074+.012*sin(i*5)
            b=.62+(i//3-2)*.067+.011*cos(i)
            if x<16.5:
                _part(a,b,1.057,.052,.089,.018,('9FAC5A','989D4E','62702C')[i%3],i*2.)
            else:
                _stem(a,b,1.057,.031,.017+.011*sin(i*4),('EAC165','C47836','E4CD97')[i%3],6)
        for s in (-1,1):
            beam((x+s*.026,.65,1.075),(x+.032+s*.005,.928,1.014),.007,.013,NICKEL)
    turned(17.064,.615,.999,((.075,0),(.151,.094),(.161,.137)),GLASS,12,False)
    turned(17.064,.615,.999,((.064,0),(.144,.099),(.076,.127)),'738349',12)
    for j in range(18):
        a,b=2.4*j,.09*(j/17)**.5
        x,y=17.064+b*cos(a),.615+b*sin(a)
        _part(x,y,1.108,.064,.071,.022+.018*cos(a),('9AB35C','485C2C','BDD176','923F47')[j%4],a)
    for j,x in enumerate((17.443,17.802,18.138)):
        slab(x,.615,.999,.306,.315,.013,.029,MILK)
        for i in range(7):
            a=x+.066*(1-2*(i%2))
            b=.515+.039*i
            if j<2:
                _stem(a,b,1.012+.003*i,.063,.006,('BC6755','DC9485')[j],9)
                _stem(a-.015,b+.037,1.018+.003*i,.005,.001,'F1D2B1',6)
            else:
                _part(a,b,1.012,.09,.065,.043,'EACA9D')
                _part(a,b,1.055,.09,.065,.012,'A54E4A')
    _stem(17.636,.409,.999,.012,.397,NICKEL,8)
    tube((17.412,.409,1.39),(17.86,.409,1.39),.006,INOX,6)
    for x in (17.479,17.776):
        for s in (-1,1):
            beam((x+s*.004,.41,1.393),(x+s*.042,.549,1.109),.009,.008,NICKEL)
            _stem(x+s*.042,.549,1.079,.016,.046,INOX,7)


def _chiller():
    """The full-height glass cabinet at the beer station (IMG_8772)."""
    _part(0,-.058,0,.603,.500,1.218,LEAD)
    _part(0,.210,.080,.543,.040,.885,'7B7C75')
    for s in (-1,1):
        _part(.277*s,.261,.014,.048,.158,1.046,NICKEL)
    for z in (.046,.351,.613,.881):
        _part(0,.273,z,.511,.143,.022,INOX)
        for j in range(5):
            x=(j-2)*.091
            if z<.20:
                turned(x,.281,z+.022,((.035,0),(.042,.112),(.042,.126)),
                       'AB8047' if j%2 else 'BA8C47',8)
                _stem(x,.281,z+.148,.042,.012,BONE,8)
            else:
                turned(x,.284,z+.022,((.033,0),(.038,.118)),GLASS,8,False)
                _stem(x,.284,z+.14,.038,.003,NICKEL,8,cap=False)
    _part(0,.340,.072,.519,.006,.978,'glass:C5D9E0')
    _part(0,.293,1.039,.605,.112,.181,NICKEL)
    for j in range(5):_part(0,.353,1.06+.03*j,.502,.013,.012,LEAD)
    _part(.255,.362,.224,.028,.044,.516,INK)
    _part(0,.354,.496,.204,.016,.122,MILK)
    _tile(0,.365,.557,.194,.099,(0,1),7)


def _carousel():
    turned(0,0,0,((.215,0),(.219,.025),(.216,.048)),NICKEL,16)
    _stem(0,0,.048,.081,.597,'metal:5D5D60',12)
    _stem(0,0,.640,.177,.019,INOX,14)
    for i in range(6):
        with _pose(0,0,0,pi*i/3):
            for j in range(6):
                _stem(0,.139,.048+.016*j,.062,.014,MILK,10)
                _stem(0,.139,.062+.016*j,.053,.002,BONE,10)
                # Cups lie on their sides, handles visible in the slots.
                h=.203+j*.074
                tube((0,.081,h),(0,.151,h),.033,MILK,9,caps=(False,True))
                _part(-.038,.130,h-.014,.025,.03,.028,BONE)
            _part(-.058,.130,.145,.019,.104,.496,LEAD)
            _part(.024,.168,.145,.054,.013,.498,INOX)
    _tile(.025,.177,.537,.049,.029,(0,1),6)


def _drink_glasses():
    for i in range(6):
        x=(i-2.5)*.084
        turned(x,0,0,((.033,0),(.039,.133)),GLASS,8,False)
        _stem(x,0,0,.033,.007,NICKEL,8,cap=False)
        _stem(x,0,.133,.039,.002,INOX,8,cap=False)


def _glass_rack(r,x,y):
    # Stainless two-level frame with both tiers supported at the corners.
    for i in range(3):
        z=COUNTER+.249*i
        _part(x,y,z,.607,.423,.017,INOX)
        _part(x,y,z+.017,.565,.389,.011,'947963')
        if i<2:
            for j in range(3):
                r.repeat('tumbler',x,y+(j-1)*.103,_drink_glasses,14.,z+.028)
    for s in (-1,1):
        for t in (-1,1):
            _part(x+s*.289,y+t*.189,COUNTER,.02,.023,.51,NICKEL)


def _bottle(x,y,z,tint,band):
    turned(x,y,z,((.037,0),(.044,.014),(.044,.19),(.038,.226),
                  (.015,.258),(.014,.337)),tint,10)
    _stem(x,y,z+.066,.045,.094,'EBDCB9',10,cap=False)
    _stem(x,y,z+.103,.046,.013,band,10,cap=False)
    _stem(x,y,z+.296,.017,.049,band,10)
    _stem(x,y,z+.344,.020,.009,INK,10)


def _water_wine(r):
    r.batch('service.bar',27.)
    # Recessed ice and water station, a glass rack and bottles in a
    # transparent cooler on the right of the posted labels (140430).
    slab(25.572,.63,COUNTER,1.011,.639,.025,.031,INOX)
    _part(25.333,.616,.938,.352,.481,.009,LEAD)
    _part(25.333,.534,.947,.314,.275,.018,'BDD2D1')
    for j in range(12):
        x,y=25.232+j%3*.092, .44+j//3*.067
        _part(x,y,.958,.055,.06,.027,'DFEBE9' if j%2 else GLASS,.65*j)
    _part(25.798,.71,.938,.273,.225,.01,LEAD)
    for j in range(8):
        _part(25.798,.617+j*.026,.948,.26,.013,.006,NICKEL)
    _stem(25.798,.486,.938,.023,.257,INOX,9)
    tube((25.798,.472,1.185),(25.798,.705,1.185),.021,INOX)
    _stem(25.798,.691,1.134,.022,.051,NICKEL,9)
    _stem(25.546,.361,.938,.012,.433,NICKEL)
    _part(25.546,.366,1.365,.399,.016,.117,LEAD)
    for j in range(2):_tile(25.446+j*.20,.376,1.424,.186,.104,(0,1),9+j)
    _glass_rack(r,26.534,.535)
    _part(27.550,.469,COUNTER,1.148,.417,.025,OAK)
    for j,col in enumerate(('6E4432','64492D','6A4936','382C29','845E32')):
        _bottle(27.76+j*.169,.404,.938,col,('823331','363740','A6834E')[j%3])
    for j in range(5):
        x=27.07+.122*j
        for y in (.413,.561):
            _stem(x,y,.938,.035,.006,INOX,8)
            _stem(x,y,.944,.005,.061,NICKEL,6,cap=False)
            turned(x,y,1.005,((.007,0),(.038,.02),(.042,.069),(.033,.097)),GLASS,8,False)
            _stem(x,y,1.102,.033,.003,NICKEL,8,cap=False)
    slab(27.562,.841,COUNTER,1.216,.281,.010,.037,'80573A')
    _bottle(27.155,.826,.923,'354021','847034')
    _bottle(27.594,.826,.923,'7F7D43','4B583C')
    _bottle(27.737,.826,.923,'132968','313554')
    slab(27.661,.84,.923,.352,.244,.148,.061,'glass:96BCC9')
    _stem(27.381,.854,.923,.052,.183,NICKEL,10)
    _stem(27.381,.854,1.106,.044,.002,LEAD,10)
    tube((27.381,.854,1.104),(27.422,.83,1.252),.005,BRONZE,6)
    _tent(27.155,.968,.923,15)
    _tent(27.98,.954,.923,14)
    _part(28.342,.424,COUNTER,.357,.338,.189,INK)
    _part(28.342,.424,1.102,.367,.346,.009,LEAD)


def _beverage(r):
    # Two adjacent espresso stations flank the tall cup carousel. Further
    # along, the beer tower has two distinct taps and a deep slotted tray.
    r.batch('service.coffee',34.)
    r.repeat('cups',21.375,.642,_carousel,21.,COUNTER)
    r.repeat('beerglass',24.506,.598,_chiller,35.,COUNTER)
    # Cold drinks tower and adjacent refrigerated cabinet.
    _part(18.911,.460,COUNTER,.664,.448,.650,NICKEL)
    _part(18.911,.642,COUNTER,.665,.694,.053,LEAD)
    _part(18.911,.748,1.33,.658,.310,.234,INK)
    for i,m in enumerate(('A5352E','BF712E','C8B162','84955B','517996')):
        x=18.657+i*.127
        _part(x,.908,1.386,.098,.018,.122,m)
        _part(x,.921,1.442,.066,.012,.027,MILK)
        _stem(x,.833,1.256,.017,.074,LEAD,9)
        _part(x,.802,1.082,.055,.018,.232,NICKEL)
    for i in range(7):
        _part(18.911,.747+i*.033,.966,.55,.018,.008,NICKEL)
    _part(19.708,.578,COUNTER,.736,.651,1.222,INOX)
    _part(19.708,.91,1.05,.655,.032,.863,'metal:77797C')
    _part(19.973,.948,1.301,.031,.052,.488,LEAD)
    for j in range(5):
        _part(19.708,.913,1.957+j*.031,.578,.021,.013,'464648')
    _part(19.525,.933,1.791,.141,.017,.054,LEAD)
    _part(19.525,.943,1.811,.054,.009,.016,'C24441')
    for i,x in enumerate((20.64,22.11)):
        _part(x,.532,COUNTER,.553,.561,.591,'metal:8E9395')
        _part(x,.63,COUNTER,.549,.72,.056,INK)
        _part(x,.835,1.243,.533,.197,.259,LEAD if i else NICKEL)
        _part(x,.533,1.502,.555,.563,.018,INK)
        _plate(x,.962,1.371,.177,.224,(0,1),'lcd_south_coffee',t=.032,edge=.014)
        _part(x,.9,1.169,.109,.068,.074,INK)
        _tile(x,.936,1.208,.075,.039,(0,1),6)
        for s in (-1,1):_stem(x+s*.032,.889,1.129,.008,.041,NICKEL)
        for j in range(12):_part(x,.827+.013*j,.969,.293,.006,.008,NICKEL)
    r.batch('service.taps',33.)
    _part(22.674,.514,COUNTER,.450,.525,.568,INK)
    _part(22.674,.759,1.241,.451,.182,.219,LEAD)
    _part(22.674,.83,COUNTER,.443,.276,.041,LEAD)
    _part(22.674,.845,1.339,.042,.015,.015,'BCD4D9')
    _stem(22.674,.793,1.182,.018,.059,INOX,8)
    _part(23.140,.593,COUNTER,.278,.432,.171,LEAD)
    _part(23.140,.646,1.084,.329,.466,.027,NICKEL)
    _stem(23.140,.643,1.111,.071,.012,INK,14)
    _tile(23.140,.811,1.00,.141,.071,(0,1),11)
    _part(23.68,.472,COUNTER,.559,.441,.794,'metal:535557')
    _part(23.68,.631,COUNTER,.536,.708,.045,LEAD)
    for s in (-1,1):
        x=23.68+s*.131
        _part(x,.786,1.498,.253,.233,.209,INK)
        _plate(x,.906,1.61,.245,.161,(0,1),'panel_south_tap',t=.01,edge=.004)
        _part(x,.789,1.437,.098,.103,.061,LEAD)
        _stem(x,.795,1.352,.018,.088,INOX,8)
        _part(x,.789,1.052,.236,.198,.021,NICKEL)
        _part(x,.706,1.062,.143,.042,.308,LEAD)
    for i in range(15):
        _part(23.449+.033*i,.84,.958,.014,.282,.009,INK)


def _bread(r):
    # Hinged clear cover, toast and small croissants (IMG_8772). The dome
    # has a single optical wall so the food remains visible without a
    # second pass over the transparent surface.
    r.batch('service.bread',24.)
    slab(18.863,3.142,COUNTER,.869,.469,.047,.048,OAK)
    slab(18.863,3.142,.960,.826,.431,.012,.049,'D4B281')
    for i,x in enumerate((18.588,18.85)):
        for j in range(4):
            z=.972+.016*j
            slab(x,3.05+j*.065,z,.185,.123,.022,.03,'AF652E')
            slab(x,3.05+j*.065,z+.022,.167,.110,.002,.026,'DDA35B' if i==0 else 'ECC779')
    for y in (3.059,3.235):
        for i in range(5):
            h=.041-.004*abs(i-2)
            globe(19.025+i*.034,y-.012*(i-2)**2,.973+h,.024,
                  'C37838' if i%2 else 'D38843',h/.019,h/.024,6)
    for i in range(8):
        a,b=i*pi/8,(i+1)*pi/8
        def p(s,q):
            return (18.863+s*.432,3.142+.231*cos(q),.963+.181*sin(q))
        quad(p(-1,a),p(1,a),p(1,b),p(-1,b),GLASS)
        for s in (-1,1):
            kit.tri((18.863+s*.432,3.142,.963),p(s,b),p(s,a),GLASS)
    _part(18.863,2.91,.968,.217,.029,.019,BRONZE)
    for i in (0,1):_tent(18.661+i*.467,3.479,COUNTER,9+i,-1)
    r.repeat('serve.tongs',19.427,3.139,_tongs,16.,COUNTER)
    _part(19.619,3.149,COUNTER,.169,.33,.079,INK)
    for j in range(8):
        _part(19.559+.017*j,3.149,.992,.014,.291,.006,BONE if j<4 else NICKEL)
    slab(20.034,3.142,COUNTER,.437,.334,.011,.02,'B24B31')
    _stem(20.584,3.206,COUNTER,.207,.036,LEAD,12)
    turned(20.584,3.206,.949,((.125,0),(.151,.122),(.146,.134),(.067,.149)),NUT,12)
    _stem(20.584,3.206,1.098,.026,.024,BRONZE,8)


def _cereal():
    slab(0,0,0,.306,.323,.023,.029,LEAD)
    _part(0,.126,.023,.213,.061,.385,INK)
    _stem(0,-.043,.023,.091,.018,NICKEL,10)
    turned(0,0,.196,((.035,0),(.084,.023),(.094,.105)),INK,12)
    tube((0,-.061,.249),(0,-.157,.249),.014,NICKEL)
    tube((-.071,-.155,.249),(.071,-.155,.249),.011,NICKEL)
    turned(0,0,.301,((.089,0),(.128,.114),(.123,.353)),GLASS,13,False)
    turned(0,0,.301,((.073,0),(.114,.115),(.082,.144)),'AF8545',11)
    for j in range(29):
        a,r=2.4*j,.098*(j/29)**.5
        _stem(r*cos(a),r*sin(a),.428,.012,.02+.013*cos(a),
              ('C6A666','935731','CE9A4F','E4BC86')[j%4],5)
    _stem(0,0,.654,.13,.023,INK,13)
    _part(0,0,.677,.137,.018,.024,LEAD)


def _dry_bar(r):
    r.batch('service.island',32.)
    # Opposite the hot food, a dish return followed by individually
    # portioned foods and the cereal hopper on the photographed dark sill.
    _part(15.446,3.511,1.084,2.486,.070,.047,LEAD)
    for i in range(3):
        x=14.694+.766*i
        slab(x,3.162,COUNTER,.623,.459,.028,.024,LEAD)
        slab(x,3.162,.941,.589,.424,.012,.021,'73736D')
        if i==2:
            for j in range(3):r.repeat('crockery',x-.183+.183*j,3.18,_crockery,15.,.953)
    for i in range(2):
        x=17.26+.382*i
        _part(x,3.205,COUNTER,.364,.346,.073,LEAD)
        for j in range(10):
            _part(x,3.205,.986+.018*j,.378,.361,.013,NUT if j%2 else '86654C')
            _part(x,3.205,.999+.018*j,.353,.327,.005,'BB9360')
    _notice(18.165,3.414,COUNTER,-1)
    # Packet trays and the adjacent cup riser. The soup and noodles remain
    # on the same side of the glass as in the service counter photos.
    for n in range(2):
        x=21.097+n*.394
        _tent(x,3.456,COUNTER,11+n,-1)
        slab(x,3.117,COUNTER,.342,.288,.054,.018,INK)
        for i in range(3):
            for j in range(4):
                u=x-.103+i*.103
                v=3.01+j*.061
                z=.967+.005*j
                _part(u,v,z,.092,.077,.026,'6F402B' if not n else 'E7A258')
                _part(u+.03,v,z+.026,.011,.074,.002,'ACB444' if not n else 'A7341F')
    _part(22.192,3.165,COUNTER,.622,.355,.13,LEAD)
    slab(22.192,3.165,1.043,.644,.377,.012,.03,OAK)
    for i in range(4):
        for j in range(2):r.repeat('mugs',21.974+i*.15,3.1+j*.14,_mugs,15.,1.055)
    _stem(22.873,3.222,COUNTER,.137,.157,NICKEL,12)
    _stem(22.873,3.222,1.070,.124,.003,'3E372F',12)
    r.repeat('cereal',23.378,3.177,_cereal,23.,COUNTER)
    _tent(23.378,2.913,COUNTER,13,-1)
    for i in range(3):
        x=23.943+.253*i
        turned(x,3.115,COUNTER,((.034,0),(.099,.075),(.103,.093)),MILK,12)
        _stem(x,3.115,1.006,.084,.004,('B97F3D','8F5227','CDA34A')[i],10)
    _glass_rack(r,25.159,3.242)
    for x in (25.958,26.337):
        _part(x,3.183,COUNTER,.327,.391,.142,LEAD)
        for j in range(12):
            _part(x,3.162,1.055+j*.005,.271,.317,.005,BONE if j%2 else MILK)
    _bread(r)


def _buffet(r):
    r.batch('buffet.casework')
    r.block(14.06,.10,28.70,1.063)
    r.block(14.174,2.798,26.65,3.70)
    _fill(14.06,.10,28.70,.18,0,H,'553E35',top=False)
    for j in range(13):
        _part(21.38,.199,COUNTER+.112*j,14.64,.036+.006*(j%2),.105,
              ('584438','624B3F','533F34')[j%3])
    _fill(14.06,.221,28.70,1.213,2.248,H,'4B3931',top=False)
    _counter_run(14.06,.18,16.06,1.033,1,True)
    _counter_run(16.064,.18,28.68,1.033,1)
    _counter_run(14.2,2.817,26.636,3.574,-1)
    _fill(14.194,3.575,26.648,3.629,0,1.084,NUT)
    _fill(14.194,3.575,26.648,3.629,1.996,H,NUT,top=False)
    _flutes(14.194,3.575,26.648,3.629,0,1.083,(0,1))
    _flutes(14.194,3.575,26.648,3.629,1.997,H,(0,1))
    _fill(18.069,3.591,26.64,3.605,1.084,1.996,GLASS)
    for i in range(8):_part(18.075+i*1.22,3.599,1.08,.041,.052,.922,LEAD)
    _part(17.43,3.602,1.08,1.232,.066,.921,LEAD)
    _plate(17.43,3.666,1.577,1.126,.64,(0,1),'lcd_south_board',edge=.017)
    for x in (14.211,26.62):
        _part(x,3.592,1.082,.041,.074,.92,LEAD)
    r.batch('south.wash',70.,'card.lights.')
    for j in range(8):
        _light(14.83+j*1.74,.642,2.248,.05)
    _hot(r)
    _salads(r)
    _beverage(r)
    _water_wine(r)
    _dry_bar(r)


def build(x0,y0,z0):
    r=_Room((x0,y0,z0))
    _floor(r)
    _facilities(r)
    _reception(r)
    _window(r)
    _artwall(r)
    _dining(r)
    _rear(r)
    _rails(r)
    _buffet(r)
    assert r.seats==130
    kit.spot('cardSouth','3F · SOUTH LOUNGE',*r.point(6.46,6.43),90,-8)
