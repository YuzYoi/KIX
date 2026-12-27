"""T1 departures forecourt, outward from the Canyon's 4F door heads.

https://www.kansai-airport.or.jp/en/access/to-airport/bus
https://www.kansai-airport.or.jp/faq/191
https://www.kate.co.jp/kix_busstop/
The limousine buses discharge here. The passenger pick-up route for the
airport shuttle is elsewhere, beyond the station, not at these kerbs.

https://osaka-info.jp/en/handsfreetravel-osaka/sightseeing-from-kansai-international-airport/
https://smooth-porter.jp/public/uploads/JP_KIX-MAP.pdf (KABS 4F diagram)
The newer diagram locates the taxi, limousine and tour-bus stretches. The
older plan is used only for A–H, five zebra crossings and the private-car
island. The three covered walks on station_grid.AXIS and the outboard two
uncovered walks fit GSI seamlessphoto at z18 (cf. Tests/Approach.py).

https://osaka-sirokichi.seesaa.net/article/500021010.html DSC_0085, DSC_0091
https://note.com/groco/n/nad5dc8a8e3bd (4F E)
https://johokotu.seesaa.net/article/149720940.html (historic 02n, 02s)
These constrain the mint wind lobbies, pivoted white struts, paving, tactile
landings, airline plaques and chain fence. Fits to the 14.4 m bay, including
the widths, dropped kerb slopes, levels and traffic signals, are estimates.
"""
from math import ceil, cos, pi, sin
import kit
from kit import (batch, beam, block, box, duplicate, prototype, quad, ramp,
                 sign, spot, tri, tube, walk)
from station_grid import AXIS
from terminal import B, BAYS, DOORS, LIMIT, WALL, solid_intervals


ROAD=-.035                    # exterior._forecourt through deck
ISLAND=.1605                  # forecourt.curb roof support feet
TABLE=.008                    # covers the existing +38 mm lane studs
PAVING=.120
JOIN=-30.70
RISE=-33.20
NEAR=-34.48
KERB=-36.96
LIP=-57.063
FAR=-59.525
EDGE=-64.183
TIP=135.0
CROSS=(-128.,-AXIS,0.,AXIS,128.)
HALF=2.52
CURB_CUTS=tuple((x-HALF,x+HALF) for x in CROSS)
ANTHRACITE='metal:3F474D'
SATIN='metal:ADB6B9'
FRAME='metal:797E87'
GASKET='metal:46525B'
IVORY='metal:E4E6E3'
WHITE='metal:D4D7D5'
MINT='wall:ADCAC2'
PANE='glass:9EBBBE'
PAVER='floor:B0A9A0'
RIM='A6A69E'
TREAD='DEA939'
SUN='F3CA58'
GRIP='CF9A2C'
PAINT='EBECE1'
NO_BASE=(False,True)
OPEN=(False,False)
INNER=-26.908
OUTER=-29.158
LANE=1.668
OPENING=.766
PORTAL=3.53
HINGE=-29.856


def _sheet(a,b,l,r,z,mat):
    """Upper skin, starting at y=l. z may be a pair of end heights."""
    u,v=z if isinstance(z,tuple) else (z,z)
    if r<l:l,r,u,v=r,l,v,u
    quad((a,l,u),(b,l,u),(b,r,v),(a,r,v),mat)


def _along(a,b,y,top,mat,base=ROAD):
    quad((a,y,base),(b,y,base),(b,y,top),(a,y,top),mat)


def _across(x,l,r,h,k,mat,base=ROAD):
    if h==base:
        tri((x,l,base),(x,r,base),(x,r,k),mat)
    elif k==base:
        tri((x,l,base),(x,r,base),(x,l,h),mat)
    else:
        quad((x,l,base),(x,r,base),(x,r,k),(x,l,h),mat)


def _run(a,b,y,depth,z,mat):
    _sheet(a,b,y-depth*.5,y+depth*.5,z,mat)


def _glass(a,b,y,l,r,mat=PANE):
    quad((a,y,l),(b,y,l),(b,y,r),(a,y,r),mat)


def _curtain():
    # Reuse the 3.6 and 10.8 m upper jamb continuations and the head rail
    # in terminal.canyon_repeat. The bright exit badges above are provided by
    # canyon_details. No second pane through either bank of moving leaves.
    for bay in (False,True):
        key='curb.4f.curtain.'+('open' if bay else 'fixed')
        prototype(key)
        for left,right in ((-7.2,-3.6),(3.6,7.2)) if bay else (
                (-7.2,-3.6),(-3.6,0.),(0.,3.6),(3.6,7.2)):
            mid=(left+right)/2
            for a,b in ((left,mid),(mid,right)):
                _glass(a,b,-26.954,.197,2.476,'glass:91AAAE')
            for z,h,d,color in ((.104,.208,.151,GASKET),(.821,.037,.104,SATIN),
                                (2.46,.046,.142,FRAME)):
                box((mid,-26.947,z),(3.595,d,h),color,caps=NO_BASE if z==.104 else (True,True))
            box((mid,-26.944,1.338),(.059,.123,2.284),FRAME,caps=OPEN)
        for x in (-7.2,) if bay else (-7.2,0.):
            box((x,-26.944,1.333),(.075,.144,2.29),GASKET,caps=OPEN)
        box((0.,-26.989,3.312),(B-.009,.191,.233),'metal:4B555B',caps=OPEN)
        for i in BAYS:
            x=round((i+.5)*B,3)
            if (x in DOORS)==bay:
                duplicate(key,(x,0,0),225)
    for a,b in solid_intervals(-WALL,WALL,((x-PORTAL,x+PORTAL) for x in DOORS)):
        block(a,-27.057,b,-26.782,0.)
    for i in range(-5,6):
        x=i*2*B
        block(x-.321,-27.321,x+.321,-26.679,0.)


def _pocket(cx,y):
    # Two fixed panels and the fully retracted leaves just outboard of
    # them. Each opening has 1.53 m clear between stainless nosings.
    for s in (-1,1):
        u=cx+s*1.209
        for v,w,c in ((y,.812,FRAME),(y-.079,.786,GASKET)):
            _glass(u-w/2,u+w/2,v,.147,2.294)
            for dx in (-1,1):
                box((u+dx*w/2,v,1.214),(.039,.059,2.185),c,caps=OPEN)
            box((u,v,.104),(w+.031,.061,.191),'metal:9DA1AC',caps=NO_BASE)
            box((u,v,2.283),(w+.036,.061,.078),c,caps=OPEN)
        for j in (-1,1):
            x=u+.214*j
            for k,m in ((1,'496A8C'),(-1,'D0617C')):
                box((x+.009*k,y-.115,1.122+.014*k),(.026,.003,.026),m,pi/16)
    box((cx,y,2.347),(3.287,.169,.083),FRAME)
    box((cx,y-.135,2.34),(.237,.106,.076),'303536')
    box((cx,y-.19,2.334),(.082,.008,.011),'light:B5E7CC')
    # The recessed tracks terminate level with the walking surface.
    for v,mat in ((y-.091,SATIN),(y-.045,GASKET),(y,FRAME)):
        _run(cx-1.64,cx+1.64,v,.033,.008,mat)


def _vestibule():
    prototype('curb.4f.lobby')
    for y in (INNER,OUTER):
        for side in (-1,1):
            _pocket(side*LANE,y)
        box((0.,y,1.181),(.084,.165,2.362),FRAME,caps=OPEN)
        for s in (-1,1):
            box((s*3.313,y,1.173),(.076,.166,2.346),GASKET,caps=OPEN)
    mid=(INNER+OUTER)/2
    for s in (-1,1):
        box((s*3.433,mid,1.191),(.191,2.607,2.377),MINT,caps=OPEN)
        box((s*3.432,mid,.076),(.199,2.616,.151),FRAME,caps=NO_BASE)
        box((s*3.529,mid,2.038),(.008,2.6,.007),'6E8987')
    box((0.,mid-.034,2.405),(7.052,2.489,.067),'wall:C6C4BD')
    box((0.,INNER-.059,2.44),(7.058,.299,.094),SATIN,caps=OPEN)
    # The dark steel cap separates the inner wind lobby from the mint
    # cassette. Terminal 1 is cast in relief on its north half.
    box((0.,OUTER+.047,2.821),(7.061,.412,.871),MINT)
    box((0.,OUTER+.049,3.284),(7.075,.423,.05),SATIN,caps=NO_BASE)
    box((0.,OUTER-.165,3.249),(7.061,.013,.009),'455754')
    for j in range(-2,3):
        box((j*1.176,OUTER-.162,2.825),(.007,.007,.825),'8DA9A3')
    box((3.011,OUTER-.212,2.806),(.557,.102,.576),WHITE)
    sign((3.011,OUTER-.265,2.806),.51,.535,(0,-1),'curb_lit_4f_t1')
    for dx in (-2.348,-.826,.826,2.348):
        tube((dx,mid,2.359),(dx,mid,2.373),.083,GASKET,12,caps=OPEN)
        tube((dx,mid,2.358),(dx,mid,2.366),.071,'light:FFECCD',12,caps=(True,False))
    # Contrasting drainage slot and ribbed threshold mat on the exterior.
    _sheet(-3.411,3.411,-30.399,-29.556,.006,'958E81')
    for i in range(32):
        _run(-3.406,3.406,-30.38+.026*i,.009,.008,'726E67')
    for y,mat in ((-30.446,ANTHRACITE),(-30.427,SATIN),(-30.408,FRAME)):
        _run(-3.428,3.428,y,.015,.008,mat)
    # A small accessibility decal on the fixed pane, outside the opening.
    sign((-2.86,OUTER-.117,1.956),.161,.161,(0,-1),'curb_film_4f_access')
    for x in DOORS:
        duplicate('curb.4f.lobby',(x,0,0),166)
        for y in (INNER,OUTER):
            cuts=((x-LANE-OPENING,x-LANE+OPENING),(x+LANE-OPENING,x+LANE+OPENING))
            for a,b in solid_intervals(x-PORTAL,x+PORTAL,cuts):
                block(a,y-.142,b,y+.11,0.)
        for s in (-1,1):
            u=x+3.428*s
            block(u-.119,OUTER-.195,u+.119,INNER+.191,0.)


def _lettering():
    # Curve tessellation is confined to the actual Blender build, as in
    # forecourt.lettering(). A single sign-master serves all eight doors.
    try:
        import bpy
    except ImportError:
        return
    face=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/Arial Bold.ttf')
    def cast(label,cx,y,z,w,h,depth,face_tint,outline=0.):
        curve=bpy.data.curves.new('Door lettering','FONT')
        curve.body=label
        curve.font=face
        curve.resolution_u=3
        curve.extrude=.026
        ob=bpy.data.objects.new('4F letterform',curve)
        bpy.context.collection.objects.link(ob)
        for i in range(1+bool(outline)):
            if i:curve.offset=outline
            bpy.context.view_layer.update()
            m=ob.to_mesh()
            if i==0:
                l,b,a=(min(v.co[k] for v in m.vertices) for k in range(3))
                r,t,c=(max(v.co[k] for v in m.vertices) for k in range(3))
            verts=[(cx+w*((p.co.x-l)/(r-l)-.5),y-depth*(p.co.z-a)/(c-a)+i*.003,
                    z+h*((p.co.y-b)/(t-b)-.5)) for p in m.vertices]
            for front in ((True,) if outline else (False,True)):
                ids=[tuple(f.vertices) for f in m.polygons
                     if f.normal.z>-.1 and (f.normal.z>.95)==front]
                color=('FCF4A7' if i else face_tint) if front else 'metal:797F80'
                if ids:
                    # The side faces and each vinyl layer use different
                    # subsets of the extruded mesh. Drop unused back nodes.
                    used=sorted({j for f in ids for j in f})
                    index={j:k for k,j in enumerate(used)}
                    kit.cur.add([verts[j] for j in used],
                                [tuple(index[j] for j in f) for f in ids],color)
            ob.to_mesh_clear()
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.curves.remove(curve)
    prototype('curb.4f.relief')
    cast('Terminal 1',-1.668,OUTER-.162,2.814,2.731,.401,.084,'F4F5F0')
    for x in DOORS:duplicate('curb.4f.relief',(x,0,0),137)
    for label in ('4F',*'ABCDEFGH'):
        key='curb.4f.vinyl.'+label
        prototype(key)
        large=label=='4F'
        cast(label,0.,OUTER-.118,1.962 if large else 1.431,
             .588 if large else .321,.379,.005,'262B32',.014)
        for ch,x in zip('ABCDEFGH',DOORS):
            if large or label==ch:
                for s in (-1,1):
                    duplicate(key,(x+s*.459,0.,0.),71)


def _landings():
    # Extend the original Canyon landing (top z=0 to y=-34). A shallow
    # topping rises towards the kerb. Adjacent planes meet with matching
    # gradients and nav heights at every cut, not with a .17 m step.
    batch('curb.4f.paving',255)
    _sheet(-WALL,WALL,JOIN,-27.,.004,'floor:A7A19B')
    _sheet(-WALL,WALL,RISE,JOIN,(PAVING,.004),PAVER)
    _sheet(-WALL,WALL,NEAR,RISE,PAVING,PAVER)
    for x in (-WALL,WALL):
        _across(x,NEAR,RISE,PAVING,PAVING,RIM)
        _across(x,RISE,JOIN,PAVING,.004,RIM,0.)
    walk(-LIMIT,JOIN,LIMIT,-26.67,0.)
    ramp(0.,JOIN,0.,0.,RISE,PAVING,2*LIMIT)
    walk(-LIMIT,NEAR,LIMIT,RISE,PAVING)

    # The island extends beyond the white roof at both ends. Its pointed
    # end markings and the through lanes have no pedestrian navigation.
    _sheet(-TIP,TIP,EDGE,FAR,ISLAND,'floor:B9B9AF')
    _along(-TIP,TIP,EDGE,ISLAND,RIM)
    _run(-TIP,TIP,EDGE+.086,.158,ISLAND+.002,'C9C8C0')
    walk(-TIP+.54,EDGE+.065,TIP-.54,FAR,ISLAND)
    for x in (-TIP,TIP):
        _across(x,EDGE,FAR,ISLAND,ISLAND,RIM)
    for span,y0,y1,z,h,zlim in ((WALL,KERB,NEAR,PAVING,1,LIMIT),
                                (TIP,LIP,FAR,ISLAND,-1,TIP-.54)):
        front,back=sorted((y0,y1))
        for a,b in solid_intervals(-span,span,CURB_CUTS):
            _sheet(a,b,front,back,z,PAVER if h>0 else 'floor:B9B9AF')
            _along(a,b,y0,z,RIM)
            _run(a,b,y0+.091*h,.17,z+.002,'C6C5BD')
            walk(max(a,-zlim),front,min(b,zlim),back,z)
        for x in (-span,span):
            _across(x,front,back,z,z,RIM)
    for x in CROSS:
        ramp(x,NEAR,PAVING,x,KERB,TABLE,2*HALF)
        walk(x-HALF,LIP,x+HALF,KERB,TABLE)
        ramp(x,LIP,TABLE,x,FAR,ISLAND,2*HALF)
        duplicate('curb.4f.crossing',(x,0,0),200)
        for s in (-1,1):
            u=x+s*HALF
            for y,z,d in ((KERB,PAVING,1),(LIP,ISLAND,-1)):
                block(min(u,u+s*.112),min(y,y+d*2.26),
                      max(u,u+s*.112),max(y,y+d*2.26),z)
    # End guard plates at the transition from the level deck to the two
    # access ramps. Their collision footprints follow the finished rails.
    for x in (-143.45,143.45):
        for y,z in ((-27.52,0.),(JOIN,0.),(RISE,PAVING),(-36.69,PAVING)):
            tube((x,y,z),(x,y,z+1.09),.053,WHITE,10,caps=NO_BASE)
        for height in (.26,.67,1.09):
            for l,r,h,k in ((-27.52,JOIN,0.,0.),(JOIN,RISE,0.,PAVING),
                            (RISE,-36.69,PAVING,PAVING)):
                tube((x,l,h+height),(x,r,k+height),.041,WHITE,10,caps=OPEN)
        block(x-.061,-36.76,x+.061,-27.45,0.)


def _crossing():
    prototype('curb.4f.crossing')
    _sheet(-HALF,HALF,KERB,NEAR,(TABLE,PAVING),'floor:ADA9A1')
    _sheet(-HALF,HALF,FAR,LIP,(ISLAND,TABLE),'floor:B9B9AF')
    # The raised crossing caps the longitudinal lane dashes. A short
    # bevel meets the traffic surface before the first wheel track.
    _sheet(-HALF,HALF,LIP,KERB,TABLE,'596267')
    for s in (-1,1):
        x=s*HALF
        _across(x,KERB,NEAR,TABLE,PAVING,'D7AE49',TABLE)
        _across(x,FAR,LIP,ISLAND,TABLE,'D7AE49',TABLE)
        end=x+.54*s
        quad((x,KERB,TABLE),(x,LIP,TABLE),(end,LIP,ROAD),(end,KERB,ROAD),'596267')
        tri((x,KERB,TABLE),(end,KERB,ROAD),(x,KERB,ROAD),RIM)
        tri((x,LIP,TABLE),(x,LIP,ROAD),(end,LIP,ROAD),RIM)
        for y,z,d in ((KERB,PAVING,1),(LIP,ISLAND,-1)):
            box((x+s*.058,y+1.13*d,z+.031),(.104,2.245,.062),
                'EABB43',caps=NO_BASE)
    _along(-HALF,HALF,KERB,TABLE,RIM)
    _along(-HALF,HALF,LIP,TABLE,RIM)
    for i in range(22):
        y=LIP+.704+i*((KERB-LIP-1.408)/21)
        _run(-2.21,2.21,y,.435,TABLE+.003,PAINT)
    # The signal faces vehicles coming from the north (-X).
    _sheet(-4.79,-4.40,LIP+.01,KERB-.015,ROAD+.004,PAINT)
    for y0,y1,z0,z1 in ((KERB,NEAR,TABLE,PAVING),(LIP,FAR,TABLE,ISLAND)):
        dy=1 if y1>y0 else -1
        def at(d):return z0+(z1-z0)*d/abs(y1-y0)
        for a,b in ((.14,.70),(.71,abs(y1-y0))):
            l,r=y0+dy*a,y0+dy*b
            for i in range(-4,5) if a<.2 else (0,):
                w=.297 if a<.2 else .299
                u,v=.3*i-.5*w,.3*i+.5*w
                _sheet(u,v,l,r,(at(a)+.004,at(b)+.004),TREAD)
                if a>.2:
                    for j in (-3,-1,1,3):
                        x=.036*j
                        _sheet(x-.011,x+.011,l,r,(at(a)+.012,at(b)+.012),SUN)
        for i in range(-22,23):
            for j in range(9):
                d=.18+j*.06
                x=i*.06
                y=y0+dy*d
                _sheet(x-.014,x+.014,y-.014,y+.014,at(d)+.011,SUN)


def _structures():
    # Existing forecourt.curb roof columns grow directly out of the new
    # island. Use an actual collar at the foot of each tube.
    prototype('curb.4f.collars')
    tube((0,-61.747,ISLAND),(0,-61.747,ISLAND+.105),.174,SATIN,12,caps=NO_BASE)
    tube((0,-61.747,ISLAND+.105),(0,-61.747,ISLAND+.118),.15,GASKET,12,caps=NO_BASE)
    for i in range(-17,17):
        x=i*7.2+3.6
        if abs(x)>119.1:continue
        duplicate('curb.4f.collars',(x,0,0),71)
        block(x-.177,-61.924,x+.177,-61.57,ISLAND)


def _porch():
    # The short outer trusses fall between the 14.4 m main roof ribs. The
    # sculpted white pivots are not bollards and do not cross either lane.
    def low(y):return 3.856-.108*(y+27.)
    def high(y):return 4.812-.076*(y+27.)
    top=low(HINGE)
    key='curb.4f.portico'
    prototype(key)
    box((0.,HINGE,.044),(.595,.529,.076),WHITE,caps=NO_BASE)
    tube((0.,HINGE,.076),(0.,HINGE,top),.181,IVORY,18,caps=OPEN)
    for z,r in ((.286,.216),(top,.23)):
        tube((-.242,HINGE,z),(.242,HINGE,z),r,IVORY,16)
        for s in (-1,1):
            tube((s*.242,HINGE,z),(s*.253,HINGE,z),r*.72,WHITE,16,caps=NO_BASE)
    for h in (1.39,3.22):
        tube((0.,HINGE,h),(0.,HINGE,h+.015),.184,'metal:C0C3C1',16,caps=OPEN)
    y0,y1=-27.177,-40.67
    tube((0.,-27.072,low(y0)),(0.,-27.189,low(y0)),.343,WHITE,14,caps=NO_BASE)
    tube((0.,y0,low(y0)),(0.,y1,low(y1)),.153,'metal:C1C6C5',14)
    tube((0.,y0,high(y0)-.083),(0.,y1,high(y1)-.083),.076,WHITE,10)
    for i in range(6):
        a=y0+(y1-y0)*i/6
        b=y0+(y1-y0)*(i+1)/6
        mid=(a+b)*.5
        for y in (a,b):
            tube((0.,y,low(y)),(0.,mid,high(mid)-.067),.054,WHITE,8,caps=OPEN)
    # Folded soffit under the deep structural roof. Narrow channels show
    # the independent cantilever and the old outer roof remains visible.
    for i in range(8):
        x=-7.2+i*1.8
        slab=('metal:C4C5C3','metal:BFC1C1','metal:C5C5C3','metal:C6C8C7')[i%4]
        quad((x+.009,-27.043,high(-27.043)),(x+1.791,-27.043,high(-27.043)),
             (x+1.791,y1,high(y1)),(x+.009,y1,high(y1)),slab)
        beam((x,y0,high(y0)),(x,y1,high(y1)),.021,.024,GASKET)
    for j in range(1,8):
        y=-27.043-1.8*j
        box((0.,y,high(y)-.005),(B-.013,.014,.012),'metal:848989',caps=(True,False))
    box((0.,y1,high(y1)+.049),(B-.012,.189,.197),WHITE)
    for i in BAYS:
        x=(i+.5)*B
        duplicate(key,(x,0,0),206)
        block(x-.302,HINGE-.27,x+.302,HINGE+.27,0.)

    # A second, thin roof on its own row of paired posts in DSC_0085.
    # Its street edge ends at the upstream side of the existing cross roofs.
    key='curb.4f.shelter'
    prototype(key)
    a,b=-42.715,-33.73
    for y in (a,b):
        box((0.,y+(.042 if y==a else -.042),4.192),(7.192,.084,.139),SATIN)
    for j in range(10):
        lo=a+.084+(b-a-.168)*j/10
        hi=a+.084+(b-a-.168)*(j+1)/10
        box((0.,(hi+lo)/2,4.184),(7.194,hi-lo-.009,.107),
            ('metal:D0D0CC','metal:CACCCB')[j%2])
    box((0.,-35.41,4.017),(.226,.741,.23),SATIN)
    for y in (-35.15,-35.64):
        r=.091 if y==-35.15 else .052
        tube((0.,y,PAVING),(0.,y,3.925),r,WHITE,12,caps=OPEN)
        tube((0.,y,PAVING),(0.,y,PAVING+.071),r+.039,SATIN,12,caps=NO_BASE)
    for y in (-35.646,-38.864):
        box((0.,y,4.069),(7.192,.247,.115),SATIN)
        for dx in (-1.83,1.83):
            box((dx,y,4.004),(1.221,.12,.019),'light:F2F0E7',caps=(True,False))
    for i in range(-17,17):
        x=i*7.2+3.6
        duplicate(key,(x,0,0),242)
        for y,r in ((-35.15,.132),(-35.64,.094)):
            block(x-r,y-r,x+r,y+r,PAVING)


def _guides():
    # The lectern has a printed insert behind acrylic. The tilted face is
    # mapped in its own plane so it reads upright from the bus kerb.
    prototype('curb.4f.guide')
    x,y=-.61,-29.64
    box((x,y,.061),(.481,.288,.103),GASKET,caps=NO_BASE)
    # Mitre the supporting cabinet at the slope of the insert. Its old
    # horizontal top pierced the label near the lower edge of the tray.
    ratio=.31/.392
    def post(dx,dy):
        return (x+dx,y+dy,1.108+ratio*(dy-.62*.044)-.784*.044)
    high=[post(i*.2325,j) for i,j in ((-1,-.106),(1,-.106),(1,.1195),(-1,.1195))]
    low=[(a,b,.1125) for a,b,_ in high]
    for j in range(4):quad(low[j-1],low[j],high[j],high[j-1],'D8DAD1')
    def sheet(w,h,d):
        return [(x+i*w/2,y+j*h*.392-.62*d,1.108+j*h*.31+.784*d)
                for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    a,b=sheet(.531,.353,-.044),sheet(.531,.353,.011)
    for i in range(4):
        quad(a[i-1],a[i],b[i],b[i-1],IVORY)
    quad(*a[::-1],FRAME)
    quad(*b,IVORY)
    kit.cur.uv[len(kit.cur.f)]=[(0,0),(1,0),(1,1),(0,1)]
    quad(*sheet(.504,.298,.013),'sign:curb_print_4f_guide')
    for ch,u in zip('ABCDEFGH',DOORS):
        if ch in 'CDEFG':
            duplicate('curb.4f.guide',(u,0,0),54)
            block(u-.88,y-.171,u-.337,y+.174,0.)
        # Six separate carrier panels fit the nearest bank, hung at right
        # angles to the wind lobbies as in the view looking north from D.
        batch('curb.4f.carrier.'+ch,96)
        v=-30.723
        box((u,v,3.274),(.119,1.247,.838),'metal:929B9F')
        for s in (-1,1):
            sign((u+s*.063,v,3.274),1.188,.794,(s,0),'curb_panel_4f_carrier_'+ch)
        for uy in (v-.47,v+.46):
            tube((u,uy,3.692),(u,uy,3.9-.108*(uy+27)),.022,FRAME,8,caps=OPEN)
    batch('curb.4f.zones',131)
    for u,kind in ((-133.2,'group'),(-97.2,'taxi'),(-46.8,'limo'),(-18.,'limo'),
                   (25.2,'limo'),(54.,'limo'),(90.,'taxi'),(133.2,'group')):
        y=-35.64
        if kind=='group':
            tube((u,y,PAVING),(u,y,4.06),.066,WHITE,10,caps=NO_BASE)
            block(u-.071,y-.071,u+.071,y+.071,PAVING)
        for s in (-1,1):
            paired=kind!='group' and s==1
            pole=-35.15 if paired else y
            offset=.145 if paired else .106
            box((u,pole+s*offset,3.213),(1.541,.07,.461),FRAME)
            sign((u,pole+s*(offset+.038),3.213),1.479,.404,(0,s),'curb_panel_4f_'+kind)
            for z in (3.036,3.386):
                box((u,pole+s*(offset-.016)*.5,z),(.066,offset-.054,.041),WHITE)
    for u in (-111.6,-54.,-18.,18.,54.,111.6):
        # The existing column line is 3.60+7.20i. Private-car signs
        # are carried on its inside and outside faces above head height.
        y=-61.747
        for s in (-1,1):
            box((u,y+s*.178,3.069),(1.452,.085,.428),FRAME)
            sign((u,y+s*.224,3.069),1.397,.381,(0,s),'curb_panel_4f_private')
        box((u,y-.158,2.129),(.333,.033,.367),SATIN)
        sign((u,y-.177,2.129),.316,.349,(0,-1),'curb_panel_4f_parking')


def _carts():
    # DSC_0085: carts park lengthways, in pairs beside a low concrete
    # upstand and screened railing. Counts and bays are indicative. Share
    # the indoor cart drawing and its existing dep_cart plate.
    from departures import parked
    prototype('curb.4f.trolley')
    parked(0.,0.)
    key='curb.4f.backstop'
    prototype(key)
    box((0.,-28.545,.093),(5.674,.424,.178),'B4B6B3',caps=NO_BASE)
    for h,w in ((.254,.042),(.952,.039),(1.118,.064)):
        box((0.,-28.542,h),(5.598,.073,w),SATIN)
    for i in range(-2,3):
        x=i*1.387
        box((x,-28.542,.634),(.051,.071,.912),WHITE,caps=OPEN)
        box((x,-28.542,.197),(.124,.127,.03),FRAME,caps=NO_BASE)
        if i<2:
            box((x+.6935,-28.542,.605),(1.341,.026,.667),'metal:848B91',caps=OPEN)
    for s in (-1,1):
        x=2.774*s
        box((x,-27.799,.561),(.036,1.423,1.059),'metal:8F9496')
        for y in (-27.108,-27.795):
            box((x,y,.558),(.056,.053,1.105),SATIN,caps=NO_BASE)
        for h in (.056,1.088):
            box((x,-27.813,h),(.059,1.441,.052),WHITE)
        for i in range(16):
            _across(x+.019*s,-27.752,-27.14,.131+i*.06,.131+i*.06,
                    FRAME,.111+i*.06)
    for x,rows in ((-72.,(2,1)),(-14.4,(3,2)),(14.4,(2,2)),(72.,(1,0))):
        duplicate(key,(x,0.,0.),108)
        block(x-2.839,-28.764,x+2.839,-27.049,0.)
        for j,n in enumerate(rows):
            for i in range(n):
                u=x-1.7+i*.971+j*.115 if x>0 else x+1.7-i*.971-j*.126
                v=-29.141-j*.681+.013*(i%2)
                duplicate('curb.4f.trolley',(u,v,.004),42)
                block(u-.456,v-.307,u+.456,v+.307,0.)


def _tactile():
    # Keep the bar tips out of the warning field. Every strip is split at
    # the two changes of grade before being laid on top of its paving.
    prototype('curb.4f.studs')
    _sheet(-.149,.149,-.149,.149,.005,TREAD)
    for i in range(-2,3):
        for j in range(-2,3):
            x,y=i*.057,j*.057
            _sheet(x-.014,x+.014,y-.014,y+.014,.011,SUN)
            _sheet(x-.013,x+.013,y-.014,y-.007,.0117,GRIP)
    def studs(x,y,z):
        duplicate('curb.4f.studs',(x,y,z),62)
    def branch(x,a,b,h,k):
        _sheet(x-.149,x+.149,a,b,(h+.005,k+.005),TREAD)
        for j in (-3,-1,1,3):
            t=x+j*.036
            _sheet(t-.011,t+.011,a,b,(h+.011,k+.011),SUN)
    def row(a,b,y,z,nodes):
        for x in nodes:studs(x,y,z)
        for l,r in solid_intervals(a,b,((x-.15,x+.15) for x in nodes)):
            _run(l,r,y,.298,z+.005,TREAD)
            for j in (-3,-1,1,3):
                _run(l,r,y+j*.036,.022,z+.011,SUN)
    batch('curb.4f.guidebars',114)
    exits=[x+LANE for x in DOORS]
    row(-128.15,128.15,-33.79,PAVING,sorted(exits+list(CROSS)))
    row(-128.15,128.15,-60.31,ISLAND,CROSS)
    for u in exits:
        branch(u,-33.64,RISE,PAVING,PAVING)
        branch(u,RISE,JOIN,PAVING,.004)
        branch(u,JOIN,-29.896,.004,.004)
        for j in (-1,0,1):
            studs(u+.3*j,-29.746,.005)
            studs(u+.3*j,-29.446,.005)
    for x in CROSS:
        branch(x,NEAR,-33.94,PAVING,PAVING)
        branch(x,-60.16,FAR,ISLAND,ISLAND)
    # The engineered joint follows the tile grid across the full frontage.
    for a,b in solid_intervals(-WALL,WALL,((x-.15,x+.15) for x in exits)):
        for offset,w,tint in ((-.036,.012,SATIN),(0,.045,GASKET),(.036,.012,SATIN)):
            _run(a,b,JOIN+.088+offset,w,.007,tint)


def _island_fence():
    # The white chain at the traffic island is interrupted only at the
    # five dropped kerbs. One short length can be instanced 100+ times.
    y=LIP-.242
    widths={}
    for a,b in solid_intervals(-TIP+.21,TIP-.21,((x-2.82,x+2.82) for x in CROSS)):
        n=ceil((b-a)/1.86)
        pitch=round((b-a)/n,6)
        block(a-.071,y-.072,b+.071,y+.072,ISLAND)
        if pitch not in widths:
            key='curb.4f.chain.'+str(len(widths))
            widths[pitch]=key
            prototype(key)
            for k,z in enumerate((.491,.814)):
                path=[(pitch*i/6,y,ISLAND+z-(.087+.013*k)*sin(pi*i/6)) for i in range(7)]
                for p,q in zip(path,path[1:]):
                    # Crossed strips preserve the glint of the cable in
                    # both elevation and plan without hundreds of tubes.
                    x,t,h=p
                    u,v,r=q
                    quad((x,t,h-.009),(u,v,r-.009),(u,v,r+.009),(x,t,h+.009),'8A8F8C')
                    quad((x,t-.009,h),(u,v-.009,r),(u,v+.009,r),(x,t+.009,h),SATIN)
        for j in range(n):
            duplicate(widths[pitch],(a+j*pitch,0,0),68)
    key='curb.4f.chain.stanchion'
    prototype(key)
    tube((0.,y,ISLAND),(0.,y,ISLAND+.92),.048,IVORY,8,caps=NO_BASE)
    tube((0.,y,ISLAND),(0.,y,ISLAND+.046),.069,WHITE,8,caps=NO_BASE)
    tube((0.,y,ISLAND+.889),(0.,y,ISLAND+.923),.052,SATIN,8)
    for a,b in solid_intervals(-TIP+.21,TIP-.21,((x-2.82,x+2.82) for x in CROSS)):
        n=ceil((b-a)/1.86)
        for j in range(n+1):duplicate(key,(a+j*(b-a)/n,0,0),140)


def _signals():
    # Pedestrian faces are oriented towards the opposite kerb. A fixed
    # walk phase keeps the through carriageway signals red in both views.
    key='curb.4f.signal'
    prototype(key)
    for y,z,s in ((KERB+.357,PAVING,-1),(LIP-.625,ISLAND,1)):
        x=2.974*s
        tube((x,y,z),(x,y,2.999),.068,WHITE,10,caps=NO_BASE)
        tube((x,y,z),(x,y,z+.092),.112,FRAME,10,caps=NO_BASE)
        box((x,y+.14*s,2.452),(.348,.171,.679),GASKET)
        for j in (0,1):
            h=2.302+.311*j
            face=y+.231*s
            box((x,face,h),(.276,.021,.272),'15252A')
            box((x,face+.046*s,h+.139),(.316,.127,.016),ANTHRACITE)
            color='374344' if j else 'light:73FFD1'
            tube((x,face+.013*s,h+.079),(x,face+.018*s,h+.079),.022,color,8)
            for a,b,l,r in ((0.,.050,-.012,-.015),(-.012,-.015,-.069,-.095),
                            (-.012,-.015,.059,-.090),(-.039,.005,.042,.021),
                            (.042,.021,.074,-.005)):
                if j:a,b,l,r=a*.62,b,l*.62,r
                beam((x+s*a,face+.014*s,h+b),(x+s*l,face+.014*s,h+r),.009,.022,color)
        box((x,y+.118*s,1.175),(.117,.091,.214),FRAME)
        tube((x,y+.164*s,1.204),(x,y+.18*s,1.204),.032,'E9C94B',8,caps=NO_BASE)
    # Traffic head on a curved outreach, a little beyond the transverse
    # roof fingers. At the three covered crossings the upper tube attaches
    # to the fascia rather than drilling straight through the canopy.
    x=3.957
    tube((x,-56.793,4.5),(x,-56.793,5.18),.089,WHITE,10,caps=OPEN)
    points=[(x,-54.874-1.919*cos(i*pi/12),5.18+1.07*sin(i*pi/12)) for i in range(7)]
    points.append((x,-50.154,6.25))
    for a,b in zip(points,points[1:]):
        tube(a,b,.069,WHITE,10,caps=OPEN)
    y=-51.273
    for t in (y-.486,y+.486):
        tube((x,t,5.937),(x,t,6.24),.029,FRAME,8,caps=OPEN)
    box((x,y,5.781),(.206,1.292,.475),GASKET)
    for i,c in ((-1,'25413F'),(0,'554332'),(1,'light:FF4235')):
        t=y-.402*i
        tube((x-.096,t,5.78),(x-.151,t,5.78),.181,ANTHRACITE,12,caps=NO_BASE)
        tube((x-.151,t,5.78),(x-.165,t,5.78),.145,c,12,caps=NO_BASE)
        box((x-.209,t,5.971),(.217,.362,.019),ANTHRACITE)
    for u in CROSS:
        duplicate(key,(u,0,0),215)
        for y,z,s in ((KERB+.357,PAVING,-1),(LIP-.625,ISLAND,1)):
            v=u+s*2.974
            block(v-.176,y-.24,v+.176,y+.24,z)
        v=u+x
        if abs(u)<100:
            batch('curb.4f.signal.cap.'+str(int(u)),158)
            tube((v,-57.726,4.138),(v,-56.793,4.138),.099,WHITE,10)
            tube((v,-56.793,4.138),(v,-56.793,4.5),.089,WHITE,10,caps=OPEN)
            beam((v,-57.711,4.138),(v,-56.793,4.74),.072,.089,SATIN)
        else:
            batch('curb.4f.signal.post.'+str(int(u)),158)
            tube((v,-57.784,ISLAND),(v,-57.784,4.378),.102,WHITE,10,caps=NO_BASE)
            tube((v,-57.784,4.378),(v,-56.793,4.5),.089,WHITE,10,caps=OPEN)
            block(v-.11,-57.894,v+.11,-57.674,ISLAND)


def build():
    _crossing()
    _landings()
    _structures()
    _curtain()
    _vestibule()
    _porch()
    _guides()
    _carts()
    _tactile()
    _island_fence()
    _signals()
    _lettering()
    spot('curbDropoff','4F · 空港巴士下客区',-11.35,-35.10,PAVING,-97.5,1.7)
    spot('curbCars4','4F · 送客车道安全岛',-1.76,-60.45,ISLAND,4,-2)
