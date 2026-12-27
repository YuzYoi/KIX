"""T1 front apron. Heights are foot elevations in Blender metres.

https://www.kansai-airport.or.jp/faq/216
https://wwwtb.mlit.go.jp/kinki/content/000333050.pdf#page=2
https://www.kansai-airports.co.jp/news/j-260710-pressrelease-pickupdropoff-gate/
https://asset.watch.impress.co.jp/img/trw/docs/2124/329/01_l.jpg
The July 2026 diagram and the MLIT assembly plan show five pairs of zebra
crossings. Registering their A–H doors on terminal.DOORS puts the crossings
at about -107, -59, 0, 52, 93 m. These are diagram fits, not chainages.
Keep the public route on the terminal side of the 68 diagonal pickup bays.
Both bus and taxi lanes have independent cuts and actual sloped paving.
The two crossfalls follow the existing sill, coach stands and bridge feet.
Exact kerb profiles, joints and road markings are modelling estimates.

https://www.kate.co.jp/kix_busstop/img/img_kix01.jpg
https://livejapan.com/zh-tw/in-kansai/in-pref-osaka/in-kansai-airport/article-a2001026/
Red-brown bands, grey squares, yellow bars, segmental drain and white paint.
"""
from math import ceil, cos, pi, sin
from kit import batch, block, box, duplicate, prototype, quad, ramp, tri, tube, walk
from station import G
from terminal import B, DOORS, F1, solid_intervals
from underpass import ROAD, EDGE
from pickup import PAVING

CROSS=(-108.,-58.,0.,52.,93.)
HALF=1.70
# Start or end of each change of grade, going away from the terminal.
SILL=-27.079
BREAK=-34.247
REST=-35.547
APRON=-36.96
LOW=G+.447
BUS=G+.537
COACH=-43.53
BACK=-51.05
FRONT=-55.36
TAXI=ROAD+.15
CARS=-66.532
PARK=EDGE
LAST=139.2
AISLE=-53.32
BAY=(-27.95,-23.60)
CHAIR=-25.66
STONE='floor:ACA69A'
RED='floor:BE9682'
BAND='floor:B68B78'
GRANITE='floor:9C968B'
TRIM='A8AAA3'
INK='deded2'
TREAD='D9B259'
BAR='E8C363'

def level(y):
    if y>SILL:return F1
    if y>BREAK:return F1+(LOW-F1)*(y-SILL)/(BREAK-SILL)
    if y>REST:return LOW
    if y>APRON:return LOW+(BUS-LOW)*(y-REST)/(APRON-REST)
    return BUS


def flat(a,b,c,d,z,colour):
    """Unbroken upward face, with no underlying duplicate decal carrier."""
    quad((a,c,z),(b,c,z),(b,d,z),(a,d,z),colour)


def field(a,b,c,d,colour,offset=0.):
    """Respect every change in crossfall, including the tactile ribbons."""
    assert a<b and c<d
    limits=[c]+[k for k in (APRON,REST,BREAK,SILL) if c<k<d]+[d]
    for p,q in zip(limits,limits[1:]):
        z,w=level(p)+offset,level(q)+offset
        quad((a,p,z),(b,p,z),(b,q,w),(a,q,w),colour)


def barline(a,b,y,z=None):
    if b-a<.008:return
    def panel(c,d,h,mat):
        if z is None:field(a,b,c,d,mat,h)
        else:flat(a,b,c,d,z+h,mat)
    panel(y-.15,y+.15,.006,TREAD)
    for i in (-1.5,-.5,.5,1.5):
        t=y+i*.069
        panel(t-.014,t+.014,.011,BAR)


def lead(x,a,b,z=None):
    if b<a:a,b=b,a
    if b-a<.008:return
    def panel(c,d,h,mat):
        if z is None:field(c,d,a,b,mat,h)
        else:flat(c,d,a,b,z+h,mat)
    panel(x-.15,x+.15,.006,TREAD)
    for i in (-1.5,-.5,.5,1.5):
        t=x+i*.069
        panel(t-.014,t+.014,.011,BAR)


def _warning():
    prototype('curb.paving.warning')
    flat(-.15,.15,-.15,.15,.007,TREAD)
    # The low flat studs are drawn as separate tops only in nearby views.
    for j in (-2,-1,0,1,2):
        for i in (-2,-1,0,1,2):
            a,b=.055*i,.055*j
            flat(a-.013,a+.013,b-.013,b+.013,.012,BAR)


def warning(x,y,z=None):
    duplicate('curb.paving.warning',(x,y,level(y) if z is None else z),46)


def guide(a,b,y,feet,stops):
    for x in sorted(stops):
        barline(a,x-.15,y,feet)
        warning(x,y,feet)
        a=x+.15
    barline(a,b,y,feet)


def _porch():
    # The broad crossfall's reference line goes through D, one of the
    # physical gaps in the curtain wall. It includes a flat rest at the
    # line of the capped channel under the 2F apron. No step at the sill.
    x=-6.
    width=296.
    ramp(x,SILL,F1,x,BREAK,LOW,width)
    walk(-142.,REST,142.,BREAK,LOW)
    ramp(x,REST,LOW,x,APRON,BUS,width)
    # Full width beneath the end returns, also visible from the upper deck.
    for i in range(-11,11):
        a,b=i*B,(i+1)*B
        batch('curb.paving.porch.%d'%i,300)
        flat(a,b,SILL,-27.,F1,'858984')
        field(a,b,-29.4,SILL,GRANITE)
        field(a,b,-34.2,-29.4,RED)
        field(a,b,-34.343,-34.2,TRIM)
        field(a,b,-34.254,-34.209,'505854',.005)
        # Both tones are real fields of tile, cut at the same 600 mm pitch
        # as the runtime joint shader. Narrower russet bands closer to buses.
        for j in range(4):
            u=a+3.6*j
            field(u,u+.6,APRON,-34.343,BAND)
            field(u+.6,u+3.6,APRON,-34.343,STONE)
        for u in (a+.45,a+7.65):
            field(u,u+.021,-34.176,-29.406,'816D60',.004)
        if -10<=i<10:
            # Pier seat and shaft under forecourt.bridges at -12.82 m.
            # The two ends are unroofed and have no floating stubs.
            u=i*B
            if abs(u)>129.6:continue
            y=-33.242
            foot=level(y)
            tube((u,y,foot-.018),(u,y,foot+.174),.574,'9B9D96',18,caps=(False,True))
            tube((u,y,foot+.174),(u,y,-13.074),.477,'wall:C7CBC8',18,caps=(False,False))
            box((u,y,-12.947),(1.156,1.403,.254),'929694',caps=(True,False))
            block(u-.578,y-.578,u+.578,y+.578,foot)
    # The exterior nosings are integral with the original passenger slab.
    # Continue up to the wing roots without running through the gable.
    batch('curb.paving.ends',188)
    for s in (-1,1):
        x=s*142.
        block(-154. if s<0 else x-.081,COACH,x+.081,SILL,F1+.136)
        rails=(COACH+.153,-41.45,-39.21,APRON,REST,BREAK,-31.97,-29.68,SILL-.31)
        for y in rails:
            z=level(y)
            tube((x,y,z-.005),(x,y,z+1.067),.046,'metal:8F9798',8,caps=(False,True))
            tube((x,y,z-.005),(x,y,z+.095),.079,'metal:777C7D',8,caps=(False,True))
        for u,v in zip(rails,rails[1:]):
            for h,r in ((.545,.019),(1.04,.036)):
                tube((x,u+.021,level(u)+h),(x,v-.021,level(v)+h),r,'metal:A2ABA9',8,caps=(False,False))
    # Cable slots and tactile line. Distinct branches end at the four
    # front-facing ticket machines, not at the back of a booth.
    batch('curb.paving.guidance',91)
    lane=-31.255
    visible=(-92.88,-33.88,33.88,92.88)
    doors=[x+(1.049 if i==4 else 1.215) for i,x in enumerate(DOORS)]
    # Bypass the two piers on the direct alignment at D/E and at B/C.
    approaches=(-108.,-59.05,-1.34,52.,93.)
    guide(-137.,137.,lane,None,doors+list(visible)+list(approaches))
    for x in doors:
        lead(x,lane+.15,SILL)
    for x in visible:
        lead(x,lane+.15,-29.187)
        for s in (-1,0,1):warning(x+s*.3,-29.036)
    # The first warning band is just inside the cut, away from the curb.
    # Put the central run on the unobstructed side of the D/E canopy.
    for x,u in zip(CROSS,approaches):
        v=-37.13
        lead(x,-40.51,v-.15)
        warning(x,-40.66)
        lead(x,COACH+2.70,-40.81)
        if u!=x:
            for t in (u,x):warning(t,v)
            barline(min(x,u)+.15,max(x,u)-.15,v)
            lead(u,v+.15,lane-.15)
        else:lead(x,v-.15,lane-.15)
    # Tiles beneath and behind the existing edge decks.
    for s in (-1,1):
        x=s*158.4
        a,b=sorted((x,s*200.))
        field(a,b,APRON,SILL,'9da09b')
        quad((a,APRON,ROAD),(b,APRON,ROAD),(b,APRON,BUS),(a,APRON,BUS),'8A8F89')


def _kerb(name,y,inside,width,z,limit,mat,*,russet=False):
    """Build one half-island from its kerb to the flat approach.

    'inside' is +1 towards T1 and -1 towards the railway. There is no
    walk plane underneath a ramp. A wheel or foot can only leave a pavement
    for a road at one of the five continuous openings in that kerb.
    """
    batch('curb.paving.'+name,345)
    top=y+inside*width
    holes=[(x-HALF,x+HALF) for x in CROSS]
    recess=name=='taxiOuter'
    if recess:holes.append(BAY)
    for a,b in solid_intervals(-limit,limit,sorted(holes)):
        lo,hi=sorted((top,y))
        walk(max(a,-142.),lo,min(b,142.),hi,z)
        l,r=sorted((y,y+inside*.18))
        flat(a,b,l,r,z,TRIM)
        c,d=sorted((y+inside*.18,top))
        if russet:
            start=a
            for i in range(-46,46):
                u=i*3.6
                t,v=max(a,u),min(b,u+.6)
                if t>=v:continue
                if t>start:flat(start,t,c,d,z,mat)
                flat(t,v,c,d,z,BAND)
                start=v
            if b>start:flat(start,b,c,d,z,mat)
        else:flat(a,b,c,d,z,mat)
        q=((a,y,ROAD),(b,y,ROAD),(b,y,z),(a,y,z))
        quad(*(q if inside==1 else q[::-1]),'999C95')
        for i in range(ceil(a/1.2),ceil(b/1.2)):
            u=i*1.2
            if a+.006<u<b-.006:flat(u-.005,u+.005,l,r,z+.002,'747771')
    for x in CROSS:
        a,b=x-HALF,x+HALF
        ramp(x,top,z,x,y,ROAD,2*HALF)
        def p(u,t,h=0.):
            return u,y+inside*t*width,ROAD+t*(z-ROAD)+h
        def sheet(u,v,s,t,h,colour):
            q=(p(u,s,h),p(v,s,h),p(v,t,h),p(u,t,h))
            quad(*(q if inside>0 else q[::-1]),colour)
        sheet(a,b,0.,1.,0.,'floor:BAB7AD')
        for sign,u in ((-1,a),(1,b)):
            q=(p(u,0.),(u,y,z),p(u,1.))
            tri(*(q if inside*sign>0 else q[::-1]),'898C86')
        # Yellow truncated-dome fields and metal channels at the toe.
        sheet(a+.145,b-.145,.154,.154+.30/width,.006,TREAD)
        for j in range(5):
            t=.154+(.03+.058*j)/width
            for k in range(40):
                u=x+(k-19.5)*.074
                sheet(u-.014,u+.014,t-.014/width,t+.014/width,.011,BAR)
        sheet(x-.15,x+.15,.154+.30/width,1.,.006,TREAD)
        for i in (-1.5,-.5,.5,1.5):
            u=x+i*.069
            sheet(u-.013,u+.013,.154+.30/width,1.,.011,BAR)
        sheet(a,b,.019,.05,.006,'7B807C')


def _access():
    # A recessed loading space and sideways warning branch just before 5.
    # The December camera confirms the build-out also visible at the head of
    # the older queue. The setback and the wheelchair stencil are estimates.
    # https://taxiboard.jp/core/kanku.html
    # https://img.youtube.com/vi/z-74c5RKNaw/maxresdefault.jpg
    # It is a bay on a live lane, not an extra zebra crossing.
    batch('curb.paving.access',96)
    a,b=BAY
    t=FRONT+.56
    x=CHAIR
    flat(a,b,t,t+.184,TAXI,TRIM)
    flat(a,b,t+.184,FRONT+1.45,TAXI,GRANITE)
    walk(a,t,b,FRONT+1.45,TAXI)
    quad((a,t,ROAD),(b,t,ROAD),(b,t,TAXI),(a,t,TAXI),'9A9F96')
    for s,u in ((1,a),(-1,b)):
        q=((u,FRONT,ROAD),(u,t,ROAD),(u,t,TAXI),(u,FRONT,TAXI))
        quad(*(q if s>0 else q[::-1]),'9A9F96')
    for j in range(5):
        u=a+.73*(j+1)
        flat(u-.006,u+.006,t,t+.18,TAXI+.002,'747771')
    lead(x,t+.84,AISLE-.15,TAXI)
    for j in (-1,0,1):
        for i in (0,1):warning(x+j*.30,t+.39+i*.30,TAXI)
    flat(a,b,FRONT+.01,t,ROAD+.003,'5A6060')
    for j in range(12):
        u=a+(b-a)*j/12
        flat(u+.003,u+(b-a)/12-.003,FRONT-.227,FRONT+.009,ROAD+.007,'848A86')
        flat(u+.164,u+.196,FRONT-.21,FRONT-.18,ROAD+.011,'363F41')
    # Ground-painted wheelchair seen from the head of the queue.
    def q(u,v):
        return x+v,-56.76-u,ROAD+.017
    def polar(r,j):
        a=(109+15*j)*pi/180
        return q(-.128+r*cos(a),-.184+r*sin(a))
    for j in range(14):
        quad(polar(.388,j),polar(.511,j),polar(.511,j+1),polar(.388,j+1),INK)
    def head(j):
        return q(-.212+.169*cos(j*pi/6),.661+.169*sin(j*pi/6))
    for i in range(12):tri(q(-.212,.661),head(i),head(i+1),INK)
    pts=(((-.274,.458),(-.156,.436)),((-.241,.258),(-.119,.258)),
         ((-.225,.154),(-.106,.154)),((-.183,0.),(-.093,.086)),
         ((.313,0.),(.394,.086)),((.54,-.431),(.479,-.289)),
         ((.829,-.309),(.762,-.18)))
    for (a,b),(c,d) in zip(pts,pts[1:]):quad(q(*a),q(*c),q(*d),q(*b),INK)
    quad(q(-.119,.258),q(-.106,.154),q(.252,.154),q(.252,.258),INK)


def _islands():
    _kerb('bus',COACH,1,2.70,BUS,158.4,STONE,russet=True)
    _kerb('taxiInner',BACK,-1,1.45,TAXI,LAST,GRANITE)
    _kerb('taxiOuter',FRONT,1,1.45,TAXI,LAST,GRANITE)
    _kerb('pickup',CARS,-1,2.30,PAVING,LAST,GRANITE)
    batch('curb.paving.landings',355)
    a=COACH+2.70
    walk(-142.,a,142.,APRON,BUS)
    for i in range(-44,44):
        u=i*3.6
        flat(u,u+.6,a,APRON,BUS,BAND)
        flat(u+.6,u+3.6,a,APRON,BUS,STONE)
    flat(-LAST,LAST,FRONT+1.45,BACK-1.45,TAXI,GRANITE)
    walk(-LAST,FRONT+1.45,LAST,BACK-1.45,TAXI)
    y=AISLE
    guide(-122.2,122.2,y,TAXI,(*CROSS,CHAIR))
    for u in CROSS:
        lead(u,FRONT+1.45,y-.15,TAXI)
        lead(u,y+.15,BACK-1.45,TAXI)
    # The island ends at the real loading bays. Pickup._stair supplies
    # the headroom blocks below both descending station flights.
    flat(-LAST,LAST,PARK,CARS-2.30,PAVING,GRANITE)
    walk(-LAST,PARK,LAST,CARS-2.30,PAVING)
    for u in CROSS:
        lead(u,PARK+.49,CARS-2.30,PAVING)
        for j in (-1,0,1):warning(u+j*.30,PARK+.34,PAVING)
    for s in (-1,1):
        # End returns do not extend the pedestrian surface into the ramps.
        for x,c,d,z in ((s*LAST,FRONT,BACK,TAXI),(s*LAST,PARK,CARS,PAVING),
                        (s*158.4,COACH,APRON,BUS)):
            q=((x,c,ROAD),(x,d,ROAD),(x,d,z),(x,c,z))
            quad(*(q if s>0 else q[::-1]),'878B87')
    quad((-LAST,PARK,ROAD),(LAST,PARK,ROAD),(LAST,PARK,PAVING),
         (-LAST,PARK,PAVING),'90958D')
    # Waterproof joint stops before each dropped section.
    for u,v,y,h in ((-LAST,LAST,PARK+.105,PAVING),(-LAST,LAST,FRONT+.22,TAXI)):
        gaps=[(x-HALF,x+HALF) for x in CROSS]
        if h==TAXI:gaps.append(BAY)
        for a,b in solid_intervals(u,v,sorted(gaps)):
            flat(a,b,y-.021,y+.021,h+.005,'797E78')


def _crossings():
    batch('curb.crossings',328)
    for x in CROSS:
        for c,d,n in ((BACK,COACH,9),(CARS,FRONT,13)):
            pitch=(d-c-.18)/n
            walk(x-HALF,c,x+HALF,d,ROAD)
            for j in range(n):
                v=c+.09+pitch*(j+.5)
                flat(x-1.60,x+1.60,v-pitch*.246,v+pitch*.246,ROAD+.006,'DFDDD2')
            # Holding line ahead of each crossing. The drive axes point +X.
            flat(x-3.17,x-2.89,c+.31,d-.34,ROAD+.006,INK)
    # Follow the road joins beyond the stations. Do not print two layers
    # through the zebra or through the white stripes on the pier islands.
    cuts=[(x-3.4,x+2.52) for x in CROSS]
    for y in (-47.27,-58.198):
        for j in range(-46,47):
            m=6.78*j
            for a,b in solid_intervals(m-1.86,m+1.86,cuts):
                flat(a,b,y-.071,y+.071,ROAD+.009,INK)
    for y in (-43.72,-50.69,-55.575,-66.264):
        gaps=sorted(cuts+([BAY] if y==-55.575 else []))
        for a,b in solid_intervals(-136,136,gaps):
            flat(a,b,y-.053,y+.053,ROAD+.008,'C9CBC1')
    # Continue the street line markings outside the walkable centre.
    for y in (-40.04,-43.78,-47.52,-51.26,-58.74,-62.48,-66.22,-69.96):
        for s in (-1,1):
            if y in (-40.04,-69.96):
                a,b=sorted((s*159,s*315))
                flat(a,b,y-.08,y+.08,ROAD+.031,INK)
            elif y!=-62.48:
                for i in range(14,27):
                    u=i*11.90*s
                    flat(u-2.94,u+2.94,y-.072,y+.072,ROAD+.028,INK)
    # Long blue-grey concrete channel, interrupted by black drainage grates.
    prototype('curb.paving.channel')
    flat(-1.198,1.198,-.252,0,.003,'838882')
    flat(-.526,.526,-.23,-.024,.008,'40494B')
    for j in range(-10,11):
        u=j*.049
        flat(u-.010,u+.010,-.222,-.031,.014,'8B918E')
    for i in range(-65,65):
        t=2.4*i+1.2
        if all(abs(t-x)>HALF+1.2 for x in CROSS):
            duplicate('curb.paving.channel',(t,COACH,ROAD),90)


def _coach_markings():
    # https://www.kate.co.jp/kix_busstop/img/img_kix01.jpg
    # The characters run down the lane, one behind the next. Read from a
    # vehicle travelling +X, with the kerb on the left. The operator's
    # image shows this before a crossing. Spacing elsewhere is estimated.
    try:
        import bpy
    except ImportError:
        return
    import kit
    from pathlib import Path
    font=next(Path('/System/Library/Fonts').glob('*角* W6.ttc'))
    outline=bpy.data.curves.new('Airport bus lane','FONT')
    outline.font=bpy.data.fonts.load(str(font),check_existing=True)
    outline.resolution_u=2
    ob=bpy.data.objects.new('Airport bus lane',outline)
    bpy.context.collection.objects.link(ob)
    name='curb.paving.buslane'
    prototype(name)
    for j,label in enumerate('リムジンバス'):
        outline.body=label
        bpy.context.view_layer.update()
        mesh=ob.to_mesh()
        y0=min(v.co.y for v in mesh.vertices)
        y1=max(v.co.y for v in mesh.vertices)
        x0=min(v.co.x for v in mesh.vertices)
        x1=max(v.co.x for v in mesh.vertices)
        # Keep the narrow first character in proportion to the other kana.
        pts=[(-4.355-1.127*j+1.061*(v.co.y-(y0+y1)*.5)/(y1-y0),
              -44.91-1.047*(v.co.x-(x0+x1)*.5)/(y1-y0),ROAD+.012)
             for v in mesh.vertices]
        faces=[tuple(f.vertices) for f in mesh.polygons if f.normal.z>.9]
        kit.cur.add(pts,faces,INK)
        ob.to_mesh_clear()
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.curves.remove(outline)
    for x in CROSS:duplicate(name,(x,0,0),125)


def build():
    _warning()
    _porch()
    _islands()
    _access()
    _crossings()
    _coach_markings()
