"""Kansai-airport Station rear concourse to Aeroplaza, on the 2F datum.

The airport confirms the right turn after the JR/Nankai gates and entry on 2F:
https://www.kansai-airport.or.jp/flyfromkix/info/kix_skyview_202406/index.html
Nankai's References/04_Station/Approach/03_nkh_9.jpg shows the outer glazing,
opaque fascia and parapet. The frontal photos fix the canopy silhouette,
troughs, paired moving walks (left to Aeroplaza), tactile route and sign order:
https://kaigai-note.com/wp-content/uploads/2026/08/kansai-airport-aeroplaza-terminal2-route-1-edited.jpg
https://scroll-map-japan.com/wp-content/uploads/2022/10/11-3-1024x576.jpg
https://gyoshonara.com/kix-t2/  (both ends, including the turn on the terrace)

Metres on the station_grid alignment. Rail dimensions, rib spacing, plants
and colours are photo fits. The 0.50 m/s belt speed is an operating estimate.
Looking out from the station (-Y), the left-hand belt is on the +X side.
"""
from math import cos, pi, sin
from random import Random

import kit
from aeroplaza_fit import BRIDGE as END
from kit import batch, block, box, duplicate, prototype, quad, ramp, sign, tri, tube, walk
from station import F, G, tactile
from station_grid import REAR

MID = (REAR+END)*.5
LENGTH = REAR-END
AXIS = 4.04
GUIDE = 1.19
COMB = 2.40
RUN = LENGTH-2*COMB
BAYS = 10
PITCH = (LENGTH-2.16)/BAYS

SILVER = 'metal:C1C6C5'
STEEL = 'metal:848D90'
FRAME = 'metal:505658'
POST = 'metal:3F4146'
GASKET = '292C30'
GLASS = 'glass:ACCCD0'
PORCELAIN = 'C9CBC4'


def _navigation():
    # The only overlap with station.ticketing_hall is the horizontal walk
    # rectangle. The two physical floor skins meet exactly on REAR.
    walk(-4.93,END,4.93,REAR+.32,F)
    for s in (-1,1):
        def obstacle(a,b,w,d):
            left,right=sorted((s*a,s*w))
            block(left,b,right,d,F)
        obstacle(4.93,END,5.30,REAR+.104)
        obstacle(2.19,REAR-.36,3.10,REAR-.12)
        # Inner skirt contiguous with the planter, outer skirt up to
        # the parapet. Neither leaves a narrow inaccessible gap behind it.
        obstacle(2.49,END+.82,3.42,REAR-.82)
        obstacle(4.66,END+.88,4.93,REAR-.88)
        ramp(s*AXIS,END+COMB,F,s*AXIS,REAR-COMB,F,1.24,-s*.50)


def _deck():
    batch('aero.bridge.paving',420)
    box((0,MID,F-.274),(10.58,LENGTH,.548),'floor:B8B5AA')
    batch('island.aero.bridge.slab',660)
    for s in (-1,1):
        box((s*5.178,MID,F-.221),(.271,LENGTH-.008,1.196),'C2C7C7')
        box((s*5.158,MID,F+.407),(.319,LENGTH-.015,.064),SILVER)
        box((s*3.386,MID,F-.66),(.782,LENGTH-.024,.251),'889397')
        for k in range(1,16):
            y=END+k*LENGTH/16
            box((s*5.314,y,F-.221),(.009,.016,1.165),'919A9D')
    # Keep piers out of station.streets' carriageway at y=-205 .. -185.
    for y in (-169.3,-182.4):
        box((0,y,F-.904),(9.975,1.061,.463),'9DA7A9')
        for s in (-1,1):
            tube((s*3.386,y,G),(s*3.386,y,F-1.13),.395,'B5BFBE',12,
                 caps=(False,False))


def _pad(x,y,w,d,h,mat,*,down=False):
    # One printed surface, no hidden bottom.
    a,b=x-w*.5,x+w*.5
    u,v=y-d*.5,y+d*.5
    if down:
        u,v=v,u
    quad((a,u,F+h),(b,u,F+h),(b,v,F+h),(a,v,F+h),mat)


def _dot(x,y,h):
    pts=[(x+.017*cos(j*pi/3),y+.017*sin(j*pi/3),F+h) for j in range(6)]
    pts.append((x,y,F+h+.006))
    kit.cur.add(pts,[(j-1 if j else 5,j,6) for j in range(6)],'FCD97E',6)


def _tactile():
    batch('aero.bridge.guide',115)
    # Mate the existing x=-2.16 run to the visible offset from the left
    # planter on the bridge. Two square fields, not overlapping ribbed ends.
    y=REAR+1.36-.26
    for x in (-2.16,GUIDE):
        _pad(x,y,.52,.52,.007,'DFB446')
        for j in range(-3,4):
            for k in range(-3,4):
                _dot(x+j*.071,y+k*.071,.007)
    tactile((GUIDE-2.16)*.5,y,GUIDE+2.16-.52,True)
    tactile(GUIDE,(y-.26+END)*.5,y-.26-END)
    for t in (-1,1):
        # Flush deck expansion joint at the two abutments. The yellow tiles
        # span this joint but the stainless drain angles stop on either side.
        v=MID+t*(LENGTH*.5-.076)
        for l,r in ((-4.94,GUIDE-.158),(GUIDE+.158,4.94)):
            for o,d,m in ((0,.037,FRAME),(-.027,.013,STEEL),(.027,.013,SILVER)):
                _pad((l+r)*.5,v+o,r-l,d,.005,m)
        for s in (-1,1):
            x=s*AXIS
            v=MID+t*(LENGTH*.5-.388)
            _pad(x,v,1.212,.305,.005,'DCA839')
            for k in range(-1,2):
                _pad(x+k*.303,v,.009,.304,.007,'B58335')
            for j in range(16):
                for k in range(4):
                    _dot(x+(j-7.5)*.074,v+(k-1.5)*.074,.005)


def _marquee():
    """Flared side wings and an arched centre cap framing three light boxes."""
    batch('aero.bridge.marquee',204)
    y=REAR-.094
    black='11141B'
    trim='metal:68645F'
    # Upper segment is a real solid extrusion, leaving the lit central face
    # completely rectangular. Reading order for normals pointing +Y is -X.
    box((0,y-.119,F+3.884),(4.602,.234,.799),black,caps=(True,False))
    sign((0,y+.005,F+3.884),4.541,.741,(0,1),'aero_way_crown')
    for j in range(-9,9):
        a,b=2.301*j/9,2.301*(j+1)/9
        root=4.2835
        def arch(x):
            return 4.321+.236*(1-(x/2.301)**2)
        for v,face in ((y-.002,1),(y-.236,-1)):
            q=((a,v,F+root),(a,v,F+arch(a)),(b,v,F+arch(b)),(b,v,F+root))
            quad(*(q if face>0 else q[::-1]),black)
        quad((a,y-.236,F+arch(a)),(b,y-.236,F+arch(b)),
             (b,y-.002,F+arch(b)),(a,y-.002,F+arch(a)),POST)
    for s,key in ((1,'deck'),(-1,'hotel')):
        u=s*2.301
        q=((u,y-.236,F+root),(u,y-.002,F+root),
           (u,y-.002,F+arch(u)),(u,y-.236,F+arch(u)))
        quad(*(q if s>0 else q[::-1]),black)
        x=s*3.852
        box((x,y-.142,F+3.854),(3.099,.215,.621),trim)
        sign((x,y-.029,F+3.854),3.048,.57,(0,1),'aero_way_'+key)
        # The outer ends return on a shallow curve into the pale soffit.
        for j in range(7):
            def p(k,z,v=0):
                return s*(2.302+k*3.099/7),y-.034-v,F+z
            h=lambda k:3.449+.088*(k/7)**2
            q=(p(j,h(j)),p(j,3.546),p(j+1,3.546),p(j+1,h(j+1)))
            quad(*(q if s>0 else q[::-1]),trim)
            q=(p(j,h(j)),p(j+1,h(j+1)),p(j+1,h(j+1),.215),p(j,h(j),.215))
            quad(*(q if s>0 else q[::-1]),STEEL)
    for s,key in ((1,'directory'),(-1,'nikko')):
        # Free standing satin-aluminium directories at the two entrances.
        x,y=s*2.645,REAR-.24
        box((x,y,F+1.049),(.868,.142,2.098),'metal:B5B3A8',caps=(False,True))
        box((x,y,F+.079),(.898,.194,.158),STEEL,caps=(False,True))
        box((x,y+.068,F+1.402),(.819,.023,1.309),FRAME)
        sign((x,y+.083,F+1.402),.795,1.262,(0,1),'aero_panel_'+key)
        for t in (-1,1):
            # Seat the fasteners on the side stiles, clear of the print.
            stile=x+t*.429
            box((stile,y,F+1.129),(.031,.179,1.951),SILVER)
            for h in (.807,1.947):
                tube((stile,y+.089,F+h),(stile,y+.097,F+h),.012,STEEL,
                     6,caps=(False,True))
        box((x,y+.003,F+2.098),(.889,.176,.024),SILVER)


def _roof():
    """Flat soffit with a continuous, narrowly vaulted light well."""
    batch('aero.bridge.roof',360)
    y0,y1=END,REAR-.332
    m,l=(y0+y1)*.5,y1-y0
    for s in (-1,1):
        box((s*2.96,m,F+3.6245),(4.66,l,.249),'roof:DBDCD4')
        box((s*5.306,m,F+3.688),(.044,l,.416),STEEL)
        box((s*.640,m,F+3.733),(.063,l,.453),'metal:B8B8AD')
        box((s*.747,m,F+3.488),(.216,l,.061),SILVER)
        for x in (.68,.76,.84):
            box((s*x,m,F+3.442),(.021,l-.012,.034),FRAME)
        for x in (1.54,3.26,4.69):
            _pad(s*x,m,.012,l-.01,3.497,'AEAFA7',down=True)
    # Glazing meets the collars, with one interface on each glazed facet.
    def top(i,y):
        return .155*i,y,F+3.965+.095*(1-(i/4)**2)
    for i in range(-4,4):
        quad(top(i,y0),top(i+1,y0),top(i+1,y1),top(i,y1),'glass:D2DAD7')
    # End flashing closes the curved roof against the two planar panes
    # of aeroplaza_hall._entrance. No tall vertical seal across the view.
    for v in (END,REAR-.334):
        box((0,v,F+3.924),(1.294,.085,.318),SILVER)
    box((0,m,F+4.061),(.047,l,.038),STEEL)
    prototype('aero.bridge.tie')
    for s in (-1,1):
        _pad(s*3.062,0,4.406,.011,3.496,'A3A59E',down=True)
    box((0,0,F+3.815),(1.24,.046,.26),'metal:C5C6BD')
    for i in range(-2,2):
        # A continuous roll-formed strip avoids buried mitre faces.
        def section(k,p):
            x,y,h=top(2*k,0)
            return x,(-.032,.032,.032,-.032)[p],h+(-.029,-.029,.029,.029)[p]
        for j in range(4):
            quad(section(i,j-1),section(i,j),section(i+1,j),section(i+1,j-1),SILVER)
    for j in range(BAYS*3+1):
        duplicate(kit.cur.name,(0,END+1.08+j*PITCH/3,0),156)


def _posts():
    prototype('aero.bridge.posts')
    for s in (-1,1):
        x=s*2.896
        # Grounded plinth, rain hood and a rectangular brass light in the
        # gap separating the side canopy from the main roof.
        box((x,0,F+.142),(.751,.516,.284),'888C87',caps=(False,True))
        tube((x,0,F+.279),(x,0,F+3.506),.136,POST,12,caps=(False,False))
        for h in (.308,2.42,3.46):
            tube((x,0,F+h-.026),(x,0,F+h+.026),.153,FRAME,8,caps=(False,False))
        box((s*3.086,0,F+2.783),(.326,.127,.689),STEEL)
        box((s*3.166,0,F+2.776),(.228,.154,.576),'B5A272')
        box((s*3.166,0,F+2.519),(.251,.181,.074),FRAME)
    for j in range(BAYS+1):
        duplicate(kit.cur.name,(0,END+1.08+j*PITCH,0),215)
    # Flush lamp faces under the soffit. Only the down-facing diffuser
    # contributes to the lighting grid. Both backs are hidden by the roof.
    batch('aero.lights.bridge.spots',128)
    for s in (-1,1):
        x=s*2.16
        for i in range(BAYS*2+1):
            y=END+1.08+i*PITCH/2+.28
            for r,z,mat in ((.096,3.495,FRAME),(.069,3.490,'light:FFF4D9')):
                pts=[(x+r*cos(j*pi/6),y-r*sin(j*pi/6),F+z) for j in range(12)]
                kit.cur.add(pts,[tuple(range(12))],mat)


def _screens():
    """Quarter-circle glazed wind hoods, open in the gap above the rails."""
    batch('aero.bridge.hoods',314)
    y0,y1=END+1.08,REAR-1.08
    def section(s,y,d=0):
        r=1.024+d
        return [(s*(4.05+r),y,F+.403)]+[
            (s*(4.05+r*cos(i*pi/16)),y,F+1.788+r*sin(i*pi/16)) for i in range(9)
        ]+[(3.003*s,y,F+1.788+r)]

    def skin(a,b,side,m):
        for j in range(len(a)-1):
            q=(a[j],b[j],b[j+1],a[j+1])
            quad(*(q if side>0 else q[::-1]),m)

    for s in (-1,1):
        # No second glass face under the rib, even on the rounded corners.
        skin(section(s,y0),section(s,y1),s,GLASS)
        for x,z,w,h,m in ((5.03,1.036,.104,.091,SILVER),(5.07,1.785,.056,.049,STEEL),
                          (3.101,2.846,.182,.168,STEEL),(3.163,3.025,.045,.042,FRAME)):
            box((x*s,MID,F+z),(w,y1-y0+.10,h),m)
        # Face the outside arm of the parapet through the station joint.
        for t in (-1,1):
            y=MID+t*(LENGTH*.5-.533)
            box((s*5.038,y,F+.733),(.071,1.069,.669),GLASS)
            box((s*4.998,y,F+1.073),(.115,1.071,.069),SILVER)
            box((s*5.028,y+t*.483,F+.772),(.076,.073,.744),STEEL)
        # Narrow returns close the last 650 mm of the station aperture.
        box((s*5.263,REAR+.034,F+.622),(.664,.079,1.171),GLASS)
        box((s*5.263,REAR+.034,F+1.215),(.664,.098,.071),FRAME)
        box((s*5.263,REAR+.034,F+.121),(.664,.096,.179),STEEL)
        box((s*4.987,REAR+.034,F+.615),(.096,.135,1.222),SILVER)

    prototype('aero.bridge.rib')
    for s in (-1,1):
        outer=[section(s,y,.034) for y in (-.045,.045)]
        inner=[section(s,y,-.041) for y in (-.045,.045)]
        skin(*outer,s,STEEL)
        skin(*inner,-s,FRAME)
        for i in range(2):
            skin(outer[i],inner[i],s*(2*i-1),'metal:8C918E')
    for j in range(BAYS*3+1):
        duplicate(kit.cur.name,(0,y0+j*PITCH/3,0),265)


def _banners():
    # The documented photo shows narrow restaurant pennants between the
    # centre passage and the return walk. They hang above clear head height.
    batch('aero.bridge.pennants',109)
    for j,key in enumerate((1,2,3,2,1,3,1,2)):
        y=REAR-1.08-(j+1)*PITCH
        x=-2.345
        tube((-2.801,y,F+3.065),(-2.065,y,F+3.065),.023,STEEL,7)
        box((x,y,F+2.546),(.445,.012,1.018),FRAME)
        for s in (-1,1):
            sign((x,y+s*.009,F+2.546),.44,1.,(0,s),'aero_print_flag%d'%key)
        box((x,y,F+2.037),(.461,.024,.024),POST)


def _planter(s):
    """Tiled planter lining the fixed path between two column plinths."""
    length=PITCH-.512
    x=s*2.892
    box((x,0,F+.141),(.729,length,.282),PORCELAIN,caps=(False,True))
    box((x,0,F+.282),(.758,length-.012,.033),'metal:AAAFA8')
    _pad(x,0,.644,length-.063,.302,'3D4431')
    # Small illuminated reveals under the clipped foliage and a dark kick.
    # The source is recessed behind the lip, broken up by the branches.
    # Keep the visible slit small in the overcast part of the bridge.
    for i in (-1,0,1):
        _pad(s*2.596,i*length/3,.028,length*.302,.306,'light:E6C585')
    box((s*2.525,0,F+.022),(.024,length-.023,.044),STEEL,caps=(False,True))
    def joint(y,z,w,h):
        u=2.524*s
        q=((u,y-w*.5,F+z),(u,y+w*.5,F+z),(u,y+w*.5,F+z+h),(u,y-w*.5,F+z+h))
        quad(*(q if s<0 else q[::-1]),'A4A79D')
    for j in range(1,5):
        joint(0,.053*j,length-.018,.004)
    for j in range(1,40):
        joint((j/40-.5)*length,.044,.004,.223)


def _foliage(seed):
    """Clipped green screen with separate curled, sunlit outer leaves."""
    rng=Random(seed)
    half=(PITCH-.335)/2
    # Rolled shoulders let light reach the foot of the hedge. Each section
    # shares vertices with its neighbours to keep the silhouette continuous.
    profile=((-.176,.292),(-.264,.494),(-.275,.955),(-.226,1.176),(-.016,1.253),
             (.207,1.178),(.272,.95),(.261,.48),(.176,.299))
    pts,faces=[],[]
    rows=15
    for j in range(rows+1):
        y=half*(2*j/rows-1)
        h=rng.uniform(-.136,-.075) if j in (0,rows) else rng.uniform(-.059,.073)
        for k,(x,z) in enumerate(profile):
            dy=rng.uniform(-.058,.058) if j not in (0,rows) else 0
            pts.append((x+rng.uniform(-.047,.043),y+dy,F+z+h*(z-.28)))
            if k and j:
                i=len(pts)-1
                faces.append((i-10,i-9,i,i-1))
    n=len(faces)
    for j in range(1,8):
        t=rows*9
        faces.extend(((0,j+1,j),(t,t+j,t+j+1)))
    kit.cur.add(pts,faces,'leaf:2A4228',n)
    for i in range(n):
        tier=min(i%8,7-i%8)
        pigments=('leaf:293D20','leaf:324B22','leaf:3A5028','leaf:465F31','leaf:567134')
        kit.cur.m[i]=pigments[tier+rng.randrange(2)]
    for j in range(218):
        s=(-1,1)[j%2]
        y=rng.uniform(-half+.012,half-.012)
        if j%6==0:
            x=rng.uniform(-.205,.205)
            h=1.164+rng.uniform(-.052,.075)
            dx,dy,dz=s*.149,rng.uniform(-.192,.192),rng.uniform(.072,.183)
            width=(.049,.059,.023)
        else:
            x=s*rng.uniform(.228,.269)
            h=rng.uniform(.56,1.255)
            a=rng.uniform(-1.62,1.79)
            size=rng.uniform(.129,.247)
            dx,dy,dz=s*rng.uniform(.075,.112),size*sin(a),-size*cos(a)
            width=(s*.014,.365*size*cos(a),.365*size*sin(a))
        # Keep the hanging tips clear of the walking lane. A crease across
        # the leaf makes the edge read against the darker underlying mass.
        c=rng.choice(('leaf:48632A','leaf:607321','leaf:44571C','leaf:75894A',
                      'leaf:688639','leaf:596C2F','leaf:385B27','leaf:63812D'))
        p=(x,y,F+h)
        q=(x+.73*dx,y+dy,F+h+dz)
        ridge=(x+.98*dx,y+.46*dy,F+h+.51*dz)
        u,v=kit.sub(ridge,width),kit.add(ridge,width)
        kit.cur.add((p,u,q,v),((0,1,3),(1,2,3)),c,2)


def _planting():
    for s in (-1,1):
        prototype('aero.bridge.trough.'+str(s))
        _planter(s)
        for j in range(BAYS):
            duplicate(kit.cur.name,(0,END+1.08+(j+.5)*PITCH,0),115)
    for i in range(4):
        prototype('aero.bridge.leaves.'+str(i))
        _foliage(2053+i*773)
        for s in (-1,1):
            for j in range(BAYS):
                if (j+s+1)%4==i:
                    duplicate(kit.cur.name,(s*2.892,END+1.08+(j+.5)*PITCH,0),102)


def _loop(x):
    """Extrude the rubber handrail over the two half-round newels."""
    center=.584
    radius=.379
    half=RUN*.5-.096
    sections=[]
    # A continuous cap, with a ridge on either side of its wearing surface.
    shape=((-.048,-.027),(-.048,.004),(-.033,.022),(.033,.022),
           (.048,.004),(.048,-.027))
    for s in (-1,1):
        y=s*half
        previous=None
        for j in range(11):
            a=(10-j if s<0 else j)*pi/10
            def p(dx,r):
                return x+dx,y+s*r*sin(a),F+center+r*cos(a)
            ring=[p(dx,radius+dr) for dx,dr in shape]
            if sections:
                q=sections[-1]
                for k in range(len(shape)):
                    quad(q[k-1],q[k],ring[k],ring[k-1],GASKET if k in (0,1,5) else '424341')
            sections.append(ring)
            edge=p(0,radius-.025)
            if previous:
                tri((x,y,F+center),edge,previous,GLASS)
            previous=edge
        box((x,y,F+.197),(.143,.241,.169),FRAME,caps=(False,True))
        box((x,y,F+.302),(.112,.158,.071),GASKET,caps=(False,True))
    quad((x,-half,F+.230),(x,half,F+.230),(x,half,F+.938),(x,-half,F+.938),GLASS)
    for j in range(-8,9):
        box((x,half*j/8,F+.576),(.033,.018,.705),STEEL,caps=(False,False))


def _belt():
    # Infill plates, continuous skirt flanges and independently glazed sides.
    # Use narrow top faces for grooves; no buried floor-sized duplicate.
    _pad(0,0,1.542,RUN,.013,FRAME)
    _pad(0,0,1.284,RUN-.122,.022,'metal:52585B')
    for j in range(-16,17):
        _pad(j*.036,0,.008,RUN-.136,.024,'41464A')
    for j in range(101):
        _pad(0,(j-50)*(RUN-.7)/100,1.19,.012,.026,GASKET)
    for s in (-1,1):
        x=s*.715
        _pad(s*.609,0,.025,RUN-.144,.027,'C4A546')
        box((x,0,F+.099),(.164,RUN+.01,.185),STEEL,caps=(False,True))
        box((x,0,F+.211),(.149,RUN-.421,.059),SILVER)
        box((x,0,F+.911),(.052,RUN-.173,.028),SILVER)
        box((s*.632,0,F+.134),(.012,RUN-.597,.034),'E6DBAE')
        _loop(x)
        y=s*(RUN*.5+.77)
        _pad(0,y,1.612,1.537,.018,STEEL)
        for j in range(-15,16):
            _pad(j*.051,y,.009,1.461,.021,'636B6B')
        for j in (-1,0,1):
            _pad(0,y+s*.615*j,1.592,.011,.024,FRAME)
        y=s*(RUN*.5-.014)
        box((0,y,F+.022),(1.26,.155,.016),SILVER,caps=(False,True))
        _pad(0,y-s*.084,1.248,.032,.032,'D9B648')
        for j in range(-17,18):
            _pad(j*.035,y-s*.036,.009,.081,.034,FRAME)


def _signals():
    """The oblong stainless bollards carry the white arrow and stop bar."""
    batch('aero.bridge.indicators',83)
    for side in (-1,1):
        for end in (-1,1):
            y=MID+end*(RUN/2+1.21)
            for k in (-1,1):
                x=side*AXIS+k*.715
                tube((x,y,F+.013),(x,y,F+1.039),.087,SILVER,10,caps=(False,True))
                tube((x,y,F+1.037),(x,y,F+1.067),.081,STEEL,10,caps=(False,True))
                box((x,y+end*.077,F+.825),(.105,.032,.237),GASKET)
                def p(a,b):
                    return x+end*a,y+end*.096,F+.829+b
                if end==side:
                    tri(p(-.038,.012),p(0,.068),p(.038,.012),'light:FFFADE')
                    quad(p(.010,-.066),p(-.010,-.066),p(-.010,.012),p(.010,.012),'light:FFFADE')
                else:
                    quad(p(.042,-.017),p(-.042,-.017),p(-.042,.017),p(.042,.017),'light:E94532')


def _moving_walks():
    prototype('aero.bridge.belt')
    _belt()
    for s in (-1,1):
        duplicate(kit.cur.name,(s*AXIS,MID,0),156)
    _signals()


def build():
    _navigation()
    _deck()
    _tactile()
    _marquee()
    _roof()
    _posts()
    _screens()
    _banners()
    _planting()
    _moving_walks()
