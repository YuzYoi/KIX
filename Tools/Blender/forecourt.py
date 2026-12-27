"""T1 landside. X=0 is the split between arrivals D and E.

The 15 m concourse is documented in Airport Review 90 (1994), p.69.
Nankai Chronicle 2018–20, TwoBunny nankai-railway-12, 4travel 11851085,
Lin Xiangru's 2026-07-19 Commons photo and the operator's Culture Gate
D/E galleries constrain sightlines and detailing. Dimensions not on drawings
are fitted to the column grid, tile pitch and rail heights. All units metres.
"""
from math import cos,sin,pi,ceil,hypot
import kit
from station_grid import (MID, FRONT, REAR, BROW, SPLIT, JOIN, EAVE, SOFFIT,
                          BROW_HALF, AXIS, HALL_HALF, DROP_EDGE, CURB_PIER_Y)
from kit import batch,box,tube,beam,quad,tri,sign,walk,block,duplicate
from station import F,G,AL,FRAME,TIN,DARK,PANE,TILE,BULB,UP,DOWN,tactile
B=14.4
RIM='metal:b8bcb9'
FOLD='metal:9c9f9e'
LINER='wall:d2d5d2'
STILE='metal:686d70'
SAGE='wall:93b8a6'
SASH='metal:33524b'
GRIP='metal:208849'
WIDTH=7.2
HALF=7.8
THROAT=6.30
KNEE=HALF-THROAT/2
OUTER=HALF+WIDTH/2
STAIRS=-68.46
LANDING=1.04

def lightwell():
    """Long polygonal splayed light well and pitched glazed crown."""
    batch('station.skylight',360)
    # The pitched crown sits in an octagonal well. The profile uses the
    # visible roof length on the aerial and the splay in Nankai's photo.
    def octagon(w,l,cut,z):
        return [(x,MID+y,F+z) for x,y in [
            (-w+cut,-l),(w-cut,-l),(w,-l+cut),(w,l-cut),
            (w-cut,l),(-w+cut,l),(-w,l-cut),(-w,-l+cut)]]
    def band(a,b,mat):
        for i in range(8):
            quad(a[i-1],a[i],b[i],b[i-1],mat)
    foot=octagon(4.25,26.36,2.1,5.275)
    lip=octagon(4.58,26.69,2.1,5.275)
    head=octagon(2.48,24.68,1.66,EAVE)
    band(lip,foot,'metal:e5e4de')
    band(foot,head,'wall:eceeea')
    for side in (-1,1):
        edge=27 if side>0 else -39
        for z,col in [(5.275,'wall:979796'),(EAVE,'roof:c8cdcf')]:
            w,l,c=(4.58,26.69,2.1) if z<6 else (2.48,24.68,1.66)
            orient=1 if z<6 else -1
            def patch(left,right,y0,y1):
                a,b=side*left,side*right
                if side*orient>0:a,b=b,a
                quad((a,y0,F+z),(b,y0,F+z),(b,y1,F+z),(a,y1,F+z),col)
            patch(w,abs(edge),REAR,FRONT)
            patch(0,w,REAR,MID-l)
            patch(0,w,MID+l,FRONT)
            for d in (-1,1):
                a=(side*w,MID+d*l,F+z)
                b=(side*(w-c),MID+d*l,F+z)
                p=(side*w,MID+d*(l-c),F+z)
                tri(a,b,p,col) if side*d*orient<0 else tri(a,p,b,col)
        for j in range(-29,30):
            y=MID+j*.78
            beam((side*4.242,y,F+5.276),(side*2.472,y,F+EAVE-.004),.011,.012,'b6b8b7')
    box((-6,REAR,F+8.508),(66,.091,6.456),LINER)
    # The hall opens between piers into the much higher concourse apron.
    # Deep reveal either side, glazing up to the white underside.
    for lo,hi in ((-39.,-7.75),(7.75,27.)):
        box(((lo+hi)*.5,FRONT-.068,F+9.38),(hi-lo,.128,4.72),LINER)
    for side in (-1,1):
        x=side*7.615
        box((x,FRONT+.152,F+3.746),(.41,.48,7.49),FOLD)
        box((x,FRONT+.393,F+3.641),(.12,.058,7.282),TIN)
        block(x-.223,FRONT-.08,x+.223,FRONT+.45,F)
        for j in range(5):
            a=side*j*1.51
            b=a+side*1.51
            quad((a,FRONT+.015,F+5.307),(b,FRONT+.015,F+5.307),
                 (b,FRONT+.015,F+SOFFIT),(a,FRONT+.015,F+SOFFIT),'glass:c7d1ce')
            box((b,FRONT+.031,F+6.833),(.052,.088,3.144),AL)
    box((0,FRONT+.023,F+5.273),(15.31,.187,.101),AL)
    for offset in (0.,-AXIS,AXIS):
        batch('station.rooflight.'+str(int(offset)),510)
        def section(u):
            return min(2.48,24.68-abs(u)+.82)
        for side in (-1,1):
            for i in range(-60,61):
                y=i*.40
                w=section(y)
                beam((offset,MID+y,F+EAVE+1.946),(offset+w*side,MID+y,F+EAVE+1.946-.785*w),.073,.118,TIN)
            for i in (-1,1):
                y=MID+i*22.96
                beam((offset,y,F+EAVE+1.90),(offset+2.48*side,y,F+EAVE-.064),.096,.224,FRAME)
                tri((offset,MID+i*24.68,F+EAVE+1.997),(offset+.82*side,MID+i*24.68,F+EAVE),
                    (offset,MID+i*24.68,F+EAVE),'glass:bed6de')
            for a,b in ((-24.68,-23.02),(-23.02,23.02),(23.02,24.68)):
                def g(t,r):
                    return (offset+side*r,MID+t,F+EAVE+2.-.785*r)
                quad(g(a,0),g(a,section(a)),g(b,section(b)),g(b,0),'glass:bed6de')
            for u in (.81,1.61):
                box((offset+side*u,MID,F+EAVE+1.946-u*.785),(.052,47.523,.076),AL)
        box((offset,MID,F+EAVE+1.946),(.198,49.35,.173),FRAME)


def lettering():
    """Build real cast letters with projected depth, using the system fonts.
    Only the Blender export needs font tessellation. The navigation-only
    Python build does not import or run the font engine.
    """
    import bpy
    from glob import glob
    jp=bpy.data.fonts.load(glob('/System/Library/Fonts/*角* W6.ttc')[0])
    en=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/Arial.ttf')
    bold=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/Arial Bold.ttf')
    batch('station.letters',134)
    def typeface(text,face,x,y,z,w,h,d=.073,facing=1,tracking=1.,lit=False):
        curve=bpy.data.curves.new('Lettering','FONT' if isinstance(text,str) else 'CURVE')
        if isinstance(text,str):
            curve.font=face
            curve.body=text
            curve.space_character=tracking
            curve.resolution_u=3
        else:
            curve.dimensions='2D'
            curve.fill_mode='BOTH'
            for path in text:
                s=curve.splines.new('POLY')
                s.points.add(len(path)-1)
                for point,(u,v) in zip(s.points,path):
                    point.co=(u/24,-v/24,0,1)
                s.use_cyclic_u=True
        curve.extrude=.04
        ob=bpy.data.objects.new('Foundry',curve)
        bpy.context.collection.objects.link(ob)
        bpy.context.view_layer.update()
        m=ob.to_mesh()
        l,b,a=[min(p.co[i] for p in m.vertices) for i in range(3)]
        r,t,c=[max(p.co[i] for p in m.vertices) for i in range(3)]
        verts=[(x-facing*w*((p.co.x-l)/(r-l)-.5),
                y+facing*d*((p.co.z-a)/(c-a)),F+z+h*((p.co.y-b)/(t-b)-.5)) for p in m.vertices]
        for isfront in (False,True):
            faces=[list(p.vertices) for p in m.polygons if (p.normal.z>-.1 or lit) and (p.normal.z>.96)==isfront]
            if not faces:
                raise ValueError(f'Missing {"face" if isfront else "edge"} on cast sign at {x,y,z}')
            col=('light:fffdf3' if lit else 'f3f6f9') if isfront else ('metal:b2bfca' if lit else 'metal:555d65')
            used=sorted(set(i for p in faces for i in p))
            indices={i:j for j,i in enumerate(used)}
            kit.cur.add([verts[i] for i in used],[[indices[i] for i in p] for p in faces],col)
        ob.to_mesh_clear()
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.curves.remove(curve)
    # JR West header contour in References/04_Station/01_JR_2025.pdf p1.
    from railway import jr
    typeface([jr()],None,5.46,BROW,10.20,1.096,.551,.094)
    typeface('JR西日本',jp,5.46,BROW,9.771,.982,.186,.067)
    typeface('関西空港駅',jp,0,BROW,10.12,5.23,.724,.088,tracking=1.354)
    typeface('Kansai-airport Station',en,0,BROW,9.296,5.806,.494,.077)
    typeface([[(1,13),(14,0),(12,22),(1,18)],[(15,0),(28,13),(26,21),(14,14)]],
             None,-5.40,BROW,10.18,.801,.571,.084)
    typeface('NANKAI',bold,-5.40,BROW,9.743,.838,.175,.061)
    typeface('Terminal 1',bold,0,BROW-1.02,4.016,3.716,.483,.103,-1,lit=True)
    from terminal import DOORS
    for x in DOORS:
        typeface('Terminal 1',bold,x-3.10,-27.429,3.269,2.956,.442,.067,-1,lit=True)


def porch():
    batch('station.brow',400)
    # Three panel courses. The overhang is structurally separate from
    # both bridge roofs, exposing sky above the entire name when looking back.
    depth=FRONT-BROW
    box((0,BROW+depth*.5-.028,F+(SOFFIT+EAVE)*.5),
        (BROW_HALF*2,-depth-.03,EAVE-SOFFIT),'wall:969d9d')
    pitch=(EAVE-SOFFIT-.212)/3.
    # Uniform 3.6 m module. Keep the station names centred between the pair
    # of outside joints at +/-3.6 m. The lettering is separate actual relief.
    for j in range(-24,24):
        for k in range(3):
            x=(j+.5)*3.6
            box((x,BROW-.022,F+SOFFIT+.106+pitch*(k+.5)),(3.578,.046,pitch-.019),'wall:e6ebef')
    for h in (SOFFIT+.047,EAVE-.047):
        box((0,BROW-.016,F+h),(BROW_HALF*2+.02,.092,.112),TIN)
    for x in (-86.,-57.6,-43.2,-28.8,-14.4,14.4,28.8,43.2,57.6,86.):
        tube((x,BROW-1.46,F),(x,BROW-1.46,F+SOFFIT),.403,LINER,20,caps=(False,False))
        for z,r in ((.243,.417),(SOFFIT-.121,.434)):
            tube((x,BROW-1.46,F+z-.113),(x,BROW-1.46,F+z+.113),r,AL,18)
        block(x-.42,BROW-1.88,x+.42,BROW-1.04,F)
    for row in range(5):
        for j in range(-39,40):
            x,y=j*2.16,BROW-1.13-row*2.488
            tube((x,y,F+SOFFIT-.027),(x,y,F+SOFFIT+.001),.144,AL,8,caps=(True,False))
            tube((x,y,F+SOFFIT-.035),(x,y,F+SOFFIT-.025),.094,BULB,8,caps=(True,False))
    for j in range(10):
        box((0,BROW-.612-j*1.226,F+SOFFIT-.002),(BROW_HALF*2-.04,.018,.005),'a5a8a7')
    # Open walkway to both wing connections; no outdoor wall across it.
    wings()
    # Separate wayfinding kiosk, not a glazed door or beam. The two faces
    # are different: a map on the station side and rail/parking on the back.
    batch('station.junction',134)
    box((0,BROW-0.520,F+1.74),(7.016,1.012,3.48),LINER)
    box((0,BROW-0.520,F+.122),(7.074,1.052,.244),FOLD)
    for x in (-1.59,1.59):
        box((x,BROW-.004,F+1.088),(.852,.046,1.868),FOLD)
        box((x,BROW+.019,F+1.063),(.812,.012,1.812),LINER)
        for h,w,d in ((.582,.421,.291),(1.731,.474,.114)):
            box((x,BROW+.034,F+h),(w,.031,d),STILE)
            box((x,BROW+.051,F+h),(w-.091,.008,d-.047),DARK)
    for h in (.844,.972):
        tube((2.89,BROW+.016,F+h),(2.89,BROW+.046,F+h),.047,'a43a35',12)
    for x in (-2.19,2.19):
        box((x,BROW-0.517,F+1.29),(.021,1.024,2.04),RIM)
        for i in range(2):
            box((x,BROW-0.006,F+.285+1.91*i),(.106,.021,.024),STILE)
    for i in (-1,1):
        box((i*.75,BROW-0.005,F+1.18),(.023,.024,1.966),RIM)
        box((i*2.96,BROW-0.520,F+3.622),(.042,.29,.317),FRAME)
    # The back of the cut letters is visible from the walkway. An angle
    # and tie plates carry the letters just over the edge of the display.
    box((0,BROW-.606,F+3.661),(5.997,.202,.079),AL)
    box((0,BROW-.961,F+3.786),(3.941,.117,.057),FOLD)
    for u in (-1.753,-.902,0.,.897,1.716):
        box((u,BROW-.755,F+3.729),(.055,.409,.069),STILE)
    tube((0,BROW-1.614,F+8.164),(0,BROW-1.614,F+SOFFIT),.047,STILE)
    tube((0,BROW-1.614,F+8.078),(0,BROW-1.614,F+8.18),.097,FRAME,14)
    tube((0,BROW-1.614,F+8.038),(0,BROW-1.614,F+8.08),.073,'metal:282b2f',14)
    kit.lightbox((0,BROW+0.077,F+2.784),6.518,1.253,UP,'st_parking',depth=.172,trim=.021)
    # Tiled LCD, with a single picture spanning a 3 x 2 narrow-bezel bank.
    box((0,BROW-1.121,F+1.885),(6.413,.186,2.675),'metal:242732')
    sign((0,BROW-1.220,F+1.744),6.154,2.186,DOWN,'st_board')
    sign((0,BROW-1.220,F+3.021),3.032,.274,DOWN,'st_board_name')
    for x in (-1.0257,1.0257):
        box((x,BROW-1.224,F+1.744),(.012,.006,2.187),DARK)
    box((0,BROW-1.225,F+1.744),(6.155,.006,.012),DARK)
    block(-3.562,BROW-1.260,3.562,BROW+0.185,F)
    street_windows()


def street_windows():
    """Service bays at the foot of the station. Reference with +X on the left
    (looking towards the station); four long prints, one square and one reveal.
    """
    batch('station.street',133)
    for lo,hi in ((-16.142,-7.835),(7.835,19.602)):
        w=hi-lo
        x=(lo+hi)/2
        box((x,FRONT+.082,F+1.361),(w,.163,2.722),'metal:565956')
        box((x,FRONT+.163,F+.103),(w-.016,.076,.206),STILE,caps=(False,True))
        box((x,FRONT+.172,F+2.558),(w-.012,.138,.281),RIM)
        box((x,FRONT+.231,F+2.423),(w-.024,.068,.045),AL)
        # Aluminium cassette faces along the header and a dark shadow reveal.
        for i in range(1,round(w/.959)):
            box((lo+i*w/round(w/.959),FRONT+.243,F+2.561),(.012,.006,.242),STILE)
        block(lo,FRONT-.012,hi,FRONT+.268,F)
    box((10.872,FRONT+.182,F+1.316),(1.904,.039,2.18),'metal:40484a')
    for x in (10.383,11.351):
        box((x,FRONT+.209,F+1.533),(.908,.016,1.624),'metal:324048')
        box((x,FRONT+.225,F+.362),(.907,.019,.299),FOLD)
    for x in (8.001,9.862,10.868,11.822,-7.872):
        box((x,FRONT+.208,F+1.308),(.045,.072,2.196),RIM)
    for x,name,w,h,z in ((17.62,'rapit',3.75,1.875,1.44),(13.79,'transfer',3.75,1.875,1.44),
                         (8.97,'entry',1.64,1.64,1.50),(-10.34,'delivery',3.75,1.875,1.44),
                         (-14.17,'storage',3.75,1.875,1.44),(-8.119,'return',.376,1.88,1.44)):
        box((x,FRONT+.191,F+z),(w+.055,.065,h+.055),AL)
        # Wrapped laminate on rigid face stock, separate from the metal sill.
        box((x,FRONT+.226,F+z),(w+.011,.014,h+.011),'wall:959893')
        sign((x,FRONT+.236,F+z),w,h,UP,'st_street_'+name)
        if w>3:
            box((x,FRONT+.18,F+.347),(w+.03,.062,.272),FOLD)


def postbox():
    """One No.10 at the D entrance. See img4p18 and postmap.org/map/12993
    (549008, checked June 2026). The slot faces the walkway, toward +X.
    """
    batch('station.postbox',105)
    x,y=-11.524,SPLIT-.681
    red='ba2431'
    cast='metal:363839'
    for z,h,r in ((0,.038,.167),(.038,.095,.117),(.095,.487,.083),(.487,.552,.126)):
        tube((x,y,F+z),(x,y,F+h),r,cast,16,caps=(True,True))
    box((x,y,F+.012),(.409,.394,.019),cast)
    # Pressed red steel body, rounded silhouette and narrow gasket under the lid.
    def contour(h,r):
        return [(x+sx*.242+r*cos((a+i/4)*pi/2),y+sy*.187+r*sin((a+i/4)*pi/2),F+h)
                for a,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for i in range(5)]
    parts=((.55,.019),(.557,.032),(.57,.038),(1.316,.038),(1.325,.033),
           (1.33,.033),(1.337,.041),(1.363,.041),(1.374,.035),(1.38,.021))
    rings=[contour(*p) for p in parts]
    for j,(lo,hi) in enumerate(zip(rings,rings[1:])):
        for i in range(20):
            quad(lo[i-1],lo[i],hi[i],hi[i-1],cast if j==4 else red)
    for ring,rev in ((rings[0],True),(rings[-1],False)):
        for i in range(20):
            a,b=ring[i-1],ring[i]
            tri((x,y,a[2]),b if rev else a,a if rev else b,red)
    face=x+.282
    box((face,y,F+.947),(.008,.389,.689),'a11e28')
    box((face+.005,y,F+.947),(.011,.38,.68),red)
    box((face+.024,y,F+1.19),(.054,.349,.095),'951723')
    box((face+.052,y,F+1.18),(.006,.323,.049),'302f35')
    box((face+.06,y,F+1.21),(.052,.342,.012),'metal:aba49f')
    box((face+.04,y,F+1.237),(.107,.364,.016),red)
    sign((face+.015,y,F+.982),.329,.278,(1,0),'st_post')
    for d in (-1,1):
        for z in (1.218,1.188):
            box((x+.024,y+d*.225,F+z),(.105,.004,.014),'efe9d9')
        box((x+.024,y+d*.225,F+1.16),(.016,.004,.052),'efe9d9')
        box((x-.18,y+d*.226,F+.918),(.058,.011,.194),cast)
        box((x-.18,y+d*.236,F+.918),(.021,.009,.142),'metal:15161c')
    block(x-.29,y-.25,x+.386,y+.25,F)


def guard(a,b,inside,lit=False,*,foot=False):
    """Galvanized perforated infill and a green rail on the passenger side.
    inside gives the sign of the perpendicular component (x or y).
    """
    x,y=a
    w,h=b[0]-x,b[1]-y
    length=hypot(w,h)
    alongX=abs(w)>abs(h)
    # The first five full bays end at the pickup-stair opening. On the
    # other side of each bridge the rail continues along the same line.
    posters=lit and abs(x)<11.1 and abs(y-SPLIT)<.001
    cuts=[0.]
    if posters:
        cuts.extend(.55+i*2.05 for i in range(6))
    start=cuts[-1]
    n=ceil((length-start-.001)/(2.05 if lit else 1.485))
    cuts.extend(start+(length-start)*i/n for i in range(1,n+1))
    cuts=[t/length for t in cuts]
    def at(t,d,z):
        return (x+t*w+(0 if alongX else inside*d),
                y+t*h+(inside*d if alongX else 0),F+z)
    # At the two outer landings join the folded plate to the deck. Keep
    # its top datum and bury the lower edge 2 mm to prevent a coplanar face.
    base=(.082,0,.168,FOLD) if foot else (.092,0,.148,FOLD)
    for z,d,r,m in (base,(.174,0,.014,TIN),
                    (1.111,0,.074,AL),(1.164,0,.027,TIN)):
        beam(at(0,d,z),at(1,d,z),.113,r,m)
    if lit:
        beam(at(.002,.063,.891),at(.998,.063,.891),.038,.072,FRAME)
    for i,(t,u) in enumerate(zip(cuts,cuts[1:])):
        # Perforations have their own subpixel filter in the pane shader.
        quad(at(t,0,.18),at(u,0,.18),at(u,0,1.09),at(t,0,1.09),'glass:mesh:B2B7B8')
        if not lit:continue
        m=(t+u)*.5
        if (u-t)*length>1.1:
            half=.294*(u-t)
            beam(at(m-half,.086,.885),at(m+half,.086,.885),.011,.038,'light:b0b6b7')
            beam(at(m-half,.09,.912),at(m+half,.09,.912),.029,.012,TIN)
        lip=.049/length
        tube(at(t+lip,.111,1.024),at(u-lip,.111,1.024),.032,GRIP,10,caps=(False,False))
        for v,e in ((t,1),(u,-1)):
            tube(at(v,.111,1.024),at(v+lip*e,.111,1.024),.034,AL)
        if posters and i in (1,4):
            # Commercial inserts are opaque from behind. Both arrows
            # point towards the station, irrespective of the reader's side.
            box(at(m,.039,.487),(.045,1.758,.627),STILE)
            box(at(m,.061,.487),(.013,1.752,.619),RIM)
            sign(at(m,.071,.487),1.71,.60,(inside,0),'st_fence_'+str(i)+('l' if inside>0 else 'r'))
            for k in (-1,1):
                v=m+k*.875/length
                beam(at(v,.048,.191),at(v,.081,.797),.012,.025,FOLD)
    for i,t in enumerate(cuts):
        if not i:t=.043/length
        if i==len(cuts)-1:t=1-.043/length
        box(at(t,0,.577),(.076,.076,1.154),RIM,caps=(False,True))
        if lit:tube(at(t,.031,1.024),at(t,.117,1.024),.023,AL)
    margin=.152 if lit else .061
    block(min(x,b[0])-margin,min(y,b[1])-margin,max(x,b[0])+margin,max(y,b[1])+margin,F)


def bridges():
    batch('station.deck',416)
    # One forecourt at each end, two independent walks over the road. Keep
    # the central opening real in the navigation mesh and in the shadow pass.
    def deck(x0,y0,x1,y1,mat):
        x,y=(x0+x1)*.5,(y0+y1)*.5
        w,l=x1-x0,y1-y0
        box((x,y,F-.591),(w,l,1.058),'wall:c1c6c6',caps=(True,False))
        box((x,y,F-.031),(w,l,.062),mat,caps=(False,True))
    edge=129.6
    deck(-edge,FRONT,edge,SPLIT,'floor:BCBAB0')
    deck(-edge,JOIN,edge,-27.,'floor:BAB9B0')
    walk(-edge,FRONT,edge,SPLIT,F)
    walk(-edge,JOIN,edge,-27,F)
    for side in (-1,1):
        x=edge*side
        guard((x,FRONT),(x,SPLIT),-side)
        guard((x,JOIN),(x,-27.12),-side)
        block(min(99.*side,x),FRONT-.25,max(99.*side,x),FRONT+.4,F)

    for center in (-AXIS,0.,AXIS):
        batch('station.parapet.'+str(int(center)),230)
        for y,inside in ((SPLIT,-1),(JOIN,1)):
            slot=KNEE if center==0 else HALF-WIDTH/2
            guard((center-slot,y),(center+slot,y),inside)
            for j in range(1,4):
                box((center+slot*(j*.5-1),y-inside*.007,F-.568),(.016,.019,1.045),FOLD)
    for s in (-1,1):
        batch('station.crossings.'+str(s),423)
        for a,b in ((HALF+THROAT*.5,AXIS-OUTER),(AXIS+OUTER,118.8),(126.,edge)):
            for y,inside in ((SPLIT,-1),(JOIN,1)):
                guard((a*s,y),(b*s,y),inside)
        for i,axis in enumerate((AXIS-HALF,AXIS+HALF,122.4)):
            x=s*axis
            batch('station.link.'+str(s)+'.'+str(i),410)
            deck(x-WIDTH*.5,SPLIT,x+WIDTH*.5,JOIN,'floor:BAB8AA')
            walk(x-WIDTH*.5,SPLIT,x+WIDTH*.5,JOIN,F)
            for d in (-1,1):
                u=x+d*WIDTH*.5
                guard((u,SPLIT),(u,JOIN),-d,True)
            t=BROW+1.28
            end=t+30.12
            box((x,(t+end)*.5,F+3.69),(6.002,end-t,.175),'roof:bfc6c8')
            for d in (-1,1):
                box((x+d*2.931,(t+end)*.5,F+3.637),(.144,end-t+.044,.203),AL)
            for j in range(7):
                u=x+(-1 if i==0 else 1)*s*1.163
                v=t+1.42+j*4.68
                box((u,v,F+1.76),(.417,.417,3.52),STILE)
                box((x,v,F+3.557),(5.88,.183,.137),RIM)
                block(u-.222,v-.222,u+.222,v+.222,F)
            tactile(x,SPLIT+.5*(JOIN-SPLIT),JOIN-SPLIT)
            for y in (BROW-.2,-41.66):
                tube((x,y,G+.30),(x,y,F-1.12),.563,LINER,12,caps=(False,False))
    batch('station.centerDeck',405)
    for side in (-1,1):
        x=side*HALF
        deck(x-THROAT*.5,SPLIT,x+THROAT*.5,JOIN,'floor:B6B7B5')
        walk(x-THROAT*.5,SPLIT,x+THROAT*.5,JOIN,F)
        for edge in (-1,1):
            u=x+edge*THROAT*.5
            if edge==side:
                guard((u,SPLIT),(u,STAIRS-LANDING),-edge,True)
                guard((u,STAIRS+LANDING),(u,-40.70),-edge,True,foot=True)
            else:
                guard((u,SPLIT),(u,JOIN),-edge,True)
            box((u-.233*edge,(SPLIT+JOIN)*.5,F+.004),(.085,JOIN-SPLIT-.008,.008),FOLD)
            box((u-.233*edge,(SPLIT+JOIN)*.5,F+.009),(.013,JOIN-SPLIT-.018,.003),DARK)
            box((u-.18*edge,(SPLIT+JOIN)*.5,F-.893),(.361,JOIN-SPLIT-.008,.14),RIM)
            for j in range(1,14):
                box((u+.004*edge,SPLIT+(JOIN-SPLIT)*j/14,F-.536),(.011,.014,1.047),FOLD)
        # Stepped collars start at local grade. The bus-side plinth is
        # higher and narrower than the main station deck.
        for y in (BROW-.22,-41.66):
            bus=y>-50
            if not bus:
                tube((x,y,G+.30),(x,y,G+.37),.563,'wall:b5b9ba',16,caps=(False,False))
            tube((x,y,G+(.537 if bus else .37)),(x,y,G+1.09),.617,
                 'metal:747e83',16,caps=(not bus,True))
            tube((x,y,G+1.09),(x,y,F-1.66),.563,'wall:b5b9ba',16,caps=(False,False))
            box((x,y,F-1.39),(3.0 if bus else 5.19,1.28,.54),RIM,caps=(True,False))
    # The curved shelter in img5p1 sits over the island transfer.
    # End the barrel before the lane. Its eaves bear on two transverse
    # frames and the roof panels share the upper edges of the curved ribs.
    from station import BUS_LINK
    start,stop=-43.47,-36.71
    def sheet(x,y,z=0.):
        return (BUS_LINK+x,y,G+4.08-.116*x*x+z)
    for j in range(16):
        a,b=(j-8)*.306,(j-7)*.306
        quad(sheet(a,start),sheet(b,start),sheet(b,stop),sheet(a,stop),'roof:bec4c2')
        for y in (start+.04,-41.45,stop-.04):
            p,q=sheet(a,y-.026),sheet(b,y-.026)
            r,t=sheet(a,y+.026),sheet(b,y+.026)
            u,v=sheet(a,y-.026,-.087),sheet(b,y-.026,-.087)
            w,m=sheet(a,y+.026,-.087),sheet(b,y+.026,-.087)
            quad(u,v,q,p,FOLD)
            quad(w,r,t,m,FOLD)
            quad(v,u,w,m,FOLD)
            if not j:quad(u,p,r,w,FOLD)
            if j==15:quad(v,m,t,q,FOLD)
    eave=4.08-.116*2.448**2-.087
    for s in (-1,1):
        # A folded channel and two stanchions. The front pair is behind
        # the tactile warning band. The back pair sits on concrete kerbs.
        x=BUS_LINK+s*2.398
        box((x,(start+stop)*.5,G+eave-.068),(.1,stop-start,.136),FOLD)
        for y,z in ((-42.438,.537),(-39.42,.5575)):
            tube((x,y,G+z),(x,y,G+z+.242),.108,RIM,10,caps=(False,True))
            tube((x,y,G+z+.242),(x,y,G+eave-.136),.049,FOLD,8,caps=(False,False))

    # Directional tactile tiles sit alongside the handrail. At turns, the
    # warning tile replaces the overlapping rib ends.
    def path(a,b):
        x,y=a
        u,v=b
        tactile((x+u)/2,(y+v)/2,hypot(u-x,v-y)-.327,y==v)
    def stop(x,y):
        box((x,y,F+.008),(.329,.329,.009),'d7ad48')
        for i in range(-2,3):
            for j in range(-2,3):
                tube((x+.058*i,y+.058*j,F+.012),(x+.058*i,y+.058*j,F+.018),.013,'f2c154',6)
    batch('station.approach',110)
    tactile(-2.16,FRONT+1.668,3.336)
    stop(-2.16,FRONT+3.5)
    for side in (-1,1):
        x=side*(KNEE+.89)
        path((-2.16,FRONT+3.5),(x,FRONT+3.5))
        stop(x,FRONT+3.5)
        path((x,FRONT+3.5),(x,STAIRS))
        path((x,STAIRS),(x,-31.24))
        stop(x,STAIRS)
        # A transverse strip leads to the stair; a warning pad runs along
        # the first tread. Leave the outside channel free for drainage.
        ix=side*(HALF+THROAT*.5-.6)
        path((x,STAIRS),(ix,STAIRS))
        for j in range(-2,3):stop(ix,STAIRS+j*.333)
        stop(x,-31.24)
        path((x,-31.24),(side*7.2,-31.24))
        stop(side*7.2,-31.24)
        tactile(side*7.2,-29.08,3.98)
        for y in (SPLIT+.043,JOIN-.043):
            for a,b in ((side*KNEE,x-side*.165),(x+side*.165,side*(HALF+THROAT*.5))):
                box(((a+b)*.5,y,F+.005),(abs(a-b),.073,.009),RIM)


# The 2026 D/E installation sits below a permanent steel roof. Lighting
# belongs to the August snapshot. No calendar rule is known for other months.
# Pattern, socket spacing and post proportions: Kansai Airports, 22 April
# https://prtimes.jp/main/html/rd/p/000000382.000045236.html
# https://4travel.jp/travelogue/12070962 ; the 12 August noon arrival
# https://ameblo.jp/withmysoul/entry-12976559025.html
SHADE_START=BROW+1.28
SHADE_LENGTH=25.48
TRUSS='metal:484746'
BOLTS='metal:8b8986'
# Solve the two rows together with the post corners from three views.
# A single bank of lamp caps has a height / pitch ambiguity.
PITCH=4.16
POSTS=tuple(SPLIT+.61+j*PITCH for j in range(6))
CARRIERS=(-2.23,-1.80,-1.37,1.37,1.80,2.23)


def canopy(side):
    """Fixed structure, separate from the removable graphics and lanterns."""
    from station import wayfinding_blade
    x=side*HALF
    a=SHADE_START
    b=a+SHADE_LENGTH
    mid=(a+b)/2
    batch('station.awning.'+str(side),245)
    box((x,mid,F+3.607),(6.465,b-a,.072),'roof:b9c2c3')
    # Nested pans between the edge trims, visible standing below the eave.
    for s in (-1,1):
        box((x+3.192*s,mid,F+3.552),(.102,b-a,.096),AL)
        box((x+2.41*s,mid,F+3.484),(.097,b-a,.169),TRUSS)
        box((x+2.41*s,mid,F+3.391),(.163,b-a-.012,.021),STILE)
        cuts=20
        for j in range(cuts):
            y=a+(j+.5)*(b-a)/cuts
            box((x+s*1.25,y,F+3.553),(2.214,(b-a)/cuts-.013,.035),'metal:b2b4b4')
            box((x+s*2.838,y,F+3.374),(.72,(b-a)/cuts-.014,.051),'metal:969896')
    for y in (a,b):
        box((x,y,F+3.588),(6.51,.037,.13),TIN)
        box((x,y,F+3.514),(6.474,.132,.018),AL)
    for y in (*POSTS,a+.25,b-.159):
        box((x,y,F+3.456),(4.72,.128,.146),TRUSS)
        box((x,y,F+3.377),(4.702,.179,.018),TRUSS)
        for d in (-1,1):
            box((x+d*2.27,y,F+3.454),(.135,.151,.149),TRUSS)
    box((x,mid,F+3.27),(.264,b-a-.23,.175),TRUSS)
    box((x,mid,F+3.170),(.306,b-a-.224,.029),STILE)
    for y in POSTS:
        box((x,y,F+1.58),(.215,.215,3.16),'metal:646567')
        box((x,y,F+3.125),(.24,.243,.061),TRUSS)
    # The direction blade and small green exit insert are two fittings.
    wayfinding_blade(a+.25,2.793,3.346,.438,1.127,3.367,'bridge_back',x=x)
    kit.lightbox((x,a+.116,F+3.272),.331,.34,DOWN,'st_exit',depth=.127,trim=.022)
    if side<0:
        # At the inner vehicle-connection ramp on the D side. The support
        # stems are between rows of lanterns, not threaded through them.
        ly=POSTS[2]+PITCH/5
        kit.lightbox((x-1.641,ly,F+2.725),1.674,.401,DOWN,'st_cars',depth=.123,trim=.012)
        for off in (-.603,.603):
            tube((x-1.641+off,ly,F+2.928),(x-1.641+off,ly,F+3.365),.014,STILE)
    # A single electrical junction per span, underside brackets and fasteners.
    for j,y in enumerate(POSTS):
        s=side
        box((x-.168*s,y,F+2.981),(.119,.273,.311),'metal:585452')
        box((x-.235*s,y,F+2.981),(.017,.269,.292),'metal:68645f')
        for h in (2.892,3.092):
            box((x,y,F+h),(.223,.228,.015),TRUSS)
        for s in (-1,1):
            for u in (.248,2.256):
                for h in (3.427,3.498):
                    tube((x+s*u,y-.085,F+h),(x+s*u,y+.085,F+h),.021,BOLTS,6)
    # Small louvred instrument visible off the third centre post on D.
    if side<0:
        y=POSTS[2]
        box((x-.143,y-.173,F+2.79),(.099,.017,.185),STILE)
        beam((x-.14,y-.18,F+2.78),(x-.297,y-.253,F+2.844),.029,.027,AL)
        tube((x-.297,y-.253,F+2.833),(x-.297,y-.253,F+2.990),.035,STILE)
        for j in range(9):
            z=F+2.859+.016*j
            tube((x-.297,y-.253,z),(x-.297,y-.253,z+.009),.068,AL,12)
    for s in (-1,1):
        xx=x+s*1.205
        box((xx,mid,F+3.518),(.031,b-a-.04,.037),TRUSS)
    for u in CARRIERS:
        box((x+u,mid,F+3.330),(.038,b-a-.269,.077),'metal:423e3c')
        box((x+u,mid,F+3.286),(.062,b-a-.266,.012),TRUSS)


def post_art(x,y,index):
    """Removable walnut sleeve and four pairs of independently lit panels.
    The visible header, aperture and toe measure 10, 65.5 and 24.5 percent
    of the height in three successive columns in the operator's E photograph.
    """
    walnut='wall:775036'
    frame='wall:694530'
    box((x,y,F+.006),(.611,.611,.012),'metal:48413b',caps=(False,False))
    box((x,y,F+.34),(.646,.646,.656),walnut,caps=(False,True))
    box((x,y,F+1.558),(.610,.610,1.78),'4f3424',caps=(False,False))
    box((x,y,F+2.584),(.646,.646,.272),walnut,caps=(True,True))
    for i,d in enumerate(((0,-1),(1,0),(0,1),(-1,0))):
        nx,ny=d
        # Stiles overlap the dark rebate. The artwork itself has no
        # covered triangles. Both halves share one texture and bleed.
        box((x+.297*(nx+ny),y+.297*(ny-nx),F+1.558),(.052,.052,1.78),walnut,caps=(False,False))
        box((x+.315*nx,y+.315*ny,F+1.558),(.017,.037,1.779) if nx else
            (.037,.017,1.779),frame,caps=(False,False))
        # First post: purple faces the station; blue ume faces the slot.
        panel=(0,3,1,2)[(index-i)%4]
        key='st_garden'+str(panel)
        for offset,left in ((-.145,0.),(.145,.524)):
            sign((x+.316*nx-offset*ny,y+.316*ny+offset*nx,F+1.558),.251,1.778,d,key)
            r=left+.476
            kit.cur.uv[len(kit.cur.f)-1]=[(left,0),(r,0),(r,1),(left,1)]
        sign((x+.3255*nx,y+.3255*ny,F+2.584),.642,.270,d,'st_crest')
    block(x-.33,y-.33,x+.33,y+.33,F)


def chochin(x,y,index,red):
    """Bent split-bamboo hoops, tied wire and shallow lacquer ferrules.
    The 32x12 shade is smooth across all hoops. Rib shadows are filtered
    from a local normal and height in the paper shader.
    """
    z=F+3.006
    paper='paper:ff251b' if red else 'paper:ffca86'
    n=32
    rings=((-0.160,.051),(-.151,.080),(-.133,.106),(-.107,.132),
           (-.076,.151),(-.040,.161),(.000,.164),(.042,.159),
           (.078,.149),(.110,.130),(.135,.106),(.150,.079),(.158,.051))
    piece=[(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n),z+h) for h,r in rings for i in range(n)]
    faces=[(i+a,i+b,i+b+n,i+a+n) for i in range(0,len(piece)-n,n)
           for a in range(n) for b in [(a+1)%n]]
    # Export grid coordinates, not vertex IDs (the exporter reorders them).
    # Cook can select coarser diagonals without duplicating any vertices.
    for f in faces:
        kit.cur.uv[len(kit.cur.f)+f[0]]=[(p%n, 1-index*len(rings)-p//n) for p in f]
    kit.cur.add(piece,faces,paper,len(faces))
    lacquer='metal:302627'
    tube((x,y,z-.186),(x,y,z-.16),.0525,lacquer,24,caps=(True,False))
    tube((x,y,z+.158),(x,y,z+.180),.0525,lacquer,16,caps=(False,True))
    tube((x,y,z+.18),(x,y,z+.202),.021,TRUSS,8,caps=(False,True))
    tube((x,y,z+.202),(x,y,F+3.281),.0055,'33282b',5,caps=(False,False))
    # Small raised catches break the silhouette on the underside of the cap.
    for k in range(3):
        phi=(k+index*.29)*2*pi/3
        px=x+.041*cos(phi)
        py=y+.041*sin(phi)
        box((px,py,z-.187),(.008,.006,.004),BOLTS,phi,caps=(True,False))


def festival():
    # The April, July and August views show 3+3 strings and six clearly
    # visible posts. ~30 lamps along one string, estimated by perspective.
    # Keep the grouping irregular in the way seen from the two approaches.
    for side in (-1,1):
        batch('station.yukata.'+str(side),145)
        for j,y in enumerate(POSTS):
            post_art(side*HALF,y,j)
    # Five lamps per untextured span, two colour sequences. Instancing
    # also leaves each bridge independently cullable at the D/E split.
    patterns=('01011','10010','01101','10100','00101','11010')
    for j in range(2):
        name='station.chochin.'+str(j)
        kit.prototype(name)
        for k,u in enumerate(CARRIERS):
            for i,color in enumerate(patterns[(k+j*2)%6]):
                chochin(HALF+u,POSTS[0]+(i-2.5)*PITCH/5,k*5+i,color=='1')
        for side in (1,-1):
            for segment in range(6):
                if (segment+(side<0))%2==j:
                    duplicate(name,((side-1)*HALF,segment*PITCH,0),91)


def soffit():
    batch('station.viaduct',208)
    # T1 roadway and the shared bus apron span -72..-34. The final seven metres are carried by
    # the 4F landing. Keep the daylight slot at the station open.
    curb()
    for j in range(-9,10):
        x=j*B
        for y,z,w in (((DROP_EDGE-34.)*.5,-1.84,-DROP_EDGE-34.02),(-30.5,-1.565,6.994)):
            box((x,y,z),(.397,w,1.459),'wall:aaa8a2')
            box((x,y,z-.718),(.607,w-.038,.09),'metal:b4b7b3')
        if j==9:continue
        for i in range(12):
            y=DROP_EDGE+1.16+3.875*i
            box((x+7.2,y,-1.443),(13.99,.308,.677),'wall:bebab3')
            box((x+7.2,y,-1.767),(13.976,.44,.07),RIM)
            for s in (1,2,3):
                u=x+s*3.6
                ly=y+(.52 if i==0 else -.43)
                box((u,ly,-1.393),(.36,.518,.55),STILE)
                box((u,ly,-1.678),(.351,.511,.035),BULB)
        for i in range(1,8):
            u=x+i*1.8
            box((u,(DROP_EDGE-34.)*.5,-1.185),(.081,-DROP_EDGE-34.055,.157),AL)
            box((u,-30.587,-1.003),(.081,6.783,.346),AL)
        for i in range(3):
            u=x+1.08+.22*i
            tube((u,DROP_EDGE+.08,-1.94),(u,-27.32,-1.94),.084 if i!=2 else .061,AL)
            for y in (DROP_EDGE+.71,-65.36,-60.1,-54.7,-49,-43.94,-39.1,-34.,-29.9):
                box((u,y,-1.885),(.072,.045,.371),FOLD)
        box((x+7.2,DROP_EDGE+.39,-1.673),(14.397,.636,1.12),LINER)
        for y in (DROP_EDGE+.146,-34.118):
            box((x+7.2,y,-2.228),(14.398,.335,.142),'metal:7f8587')

def build():
    porch()
    bridges()
    import pickup
    pickup.build()
    kit.world['stationPlan']['pickup']=(pickup.EDGE,STAIRS)
    postbox()
    for side in (-1,1):canopy(side)
    festival()
    soffit()
    import threshold
    threshold.viaduct()
    landside()


def landside():
    """All eight entrances reach the public gallery through the Canyon."""
    from terminal import DOORS
    wall_start=-129.6
    for label,x in zip('ABCDEFGH',DOORS):
        batch('station.entries.'+label,230)
        # Cut an honest opening on each side of the threshold.
        if x-2.44>wall_start:block(wall_start,-27.41,x-2.44,-26.705,F)
        wall_start=x+2.44
        # The two documented summer prints sit in front of the glazing.
        # Leave the return exposed where there is no dated face reference.
        for j in range(4):
            a=x+(j-2)*2.848
            b=a+2.848
            quad((a,-27.144,F+3.608),(b,-27.144,F+3.608),
                 (b,-27.144,-.897),(a,-27.144,-.897),'glass:bfc8c6')
        for j in range(5):
            u=x+(j-2)*2.848
            box((u,-27.182,F+7.172),(.114,.221,7.247),DARK)
        for z in (3.622,4.875,6.38,7.88,9.383,10.628):
            box((x,-27.235,F+z),(11.53,.131,.083),'metal:3a4142')
        if label in 'DE':
            box((x,-27.39,F+6.12),(9.099,.16,4.596),'metal:333936')
            sign((x,-27.476,F+6.12),9.0,4.5,DOWN,'st_frame_'+label)
            for s in (-1,1):
                box((x+s*4.521,-27.465,F+6.12),(.038,.071,4.57),SASH)
                box((x,-27.465,F+6.12+s*2.274),(9.0,.071,.045),SASH)
                for i in (-1,1):
                    box((x+s*2.848,-27.291,F+6.12+i*1.5),(.142,.04,.155),STILE)
        else:
            box((x,-26.938,F+7.127),(7.596,.24,4.532),'metal:313337')
            for j in range(3):
                box((x,-27.069,F+5.621+1.504*j),(7.534,.021,1.482),'262831')
        for edge in (-1,1):
            box((x+edge*6.462,-27.03,F+5.393),(1.476,.504,10.786),'wall:898c8b')
            box((x+edge*5.79,-27.311,F+6.981),(.26,.212,7.564),STILE)
        # Glazed fixed leaves and open sliding pockets. 100% clear route
        # on both door axes; the tactile approach turns only on the landing.
        for edge in (-1,1):
            a=x+edge*2.479
            b=x+edge*5.371
            for j in range(2):
                u=a+edge*j*1.446
                v=u+edge*1.446
                lo,hi=sorted((u,v))
                quad((lo,-27.099,F+.085),(hi,-27.099,F+.085),
                     (hi,-27.099,F+2.916),(lo,-27.099,F+2.916),PANE)
                box((u,-27.077,F+1.472),(.062,.093,2.91),RIM)
                for z,h in ((.084,.136),(1.079,.046),(2.865,.114)):
                    box(((u+v)*.5,-27.12,F+z),(1.403,.061,h),RIM)
                for i in range(14):
                    u1=lo+.098+i*.096
                    box((u1,-27.106,F+1.209),(.041,.004,.049),'edf2df')
            box((b,-27.127,F+1.468),(.091,.176,2.904),STILE)
            box((x+edge*5.642,-27.083,F+1.456),(.483,.413,2.912),SAGE,caps=(False,True))
            if edge==-1:
                sign((x+edge*5.642,-27.295,F+1.808),.407,1.241,DOWN,'st_door'+label)
        box((x,-27.211,F+3.269),(11.885,.436,.698),SAGE)
        box((x,-27.25,F+3.634),(11.95,.452,.041),RIM)
        box((x,-27.247,F+2.911),(11.932,.425,.027),SASH)
        box((x+5.31,-27.443,F+3.27),(.647,.05,.576),TIN)
        sign((x+5.31,-27.473,F+3.27),.602,.535,DOWN,'st_terminal')
        for j in (-1,1):
            box((x+j*2.071,-27.29,F+2.885),(.529,.172,.036),STILE)
            tube((x+j*2.071,-27.29,F+2.861),(x+j*2.071,-27.29,F+2.874),.059,DARK)
        for y in (-27.733,-26.406):
            box((x,y,F+.003),(4.877,.244,.006),'d4b767')
        box((x,-27.093,F+.004),(4.88,.196,.008),AL)
        if label in 'DE':
            kit.lightbox((x,-26.866,F+3.252),3.842,.675,UP,'st_back',depth=.18,trim=.021)
    block(wall_start,-27.41,129.6,-26.705,F)
    batch('station.entries.metal',230)
    # Keep the horizontal seams, reveals and rounded tower/portal joints
    # out in the forecourt. The coloured Canyon structure is inside.
    for s in (-1,1):
        for j in range(8):
            x=s*(14.4+1.8*j+.90)
            for k in range(9):
                z=F+.598+k*1.197
                box((x,-27.249,z),(1.785,.069,1.185),LINER)
        box((s*21.6,-27.151,F+5.411),(14.396,.168,10.824),STILE)
        box((s*14.4,-27.334,F+5.38),(.493,.42,10.76),AL)
        box((s*1.095,-27.334,F+5.38),(.439,.334,10.76),FOLD)
        block(min(s*14.159,s*17.45),-27.56,max(s*14.159,s*17.45),-26.76,F)
    box((0,-27.33,F+5.403),(1.772,.213,10.806),LINER)
    box((0,-27.246,F+.192),(1.813,.492,.384),FOLD)
    block(-1.329,-27.522,1.329,-26.57,F)


def wings():
    """Outer station halls. The concourse ceiling under the middle light
    is built by lightwell(). Leave the two additional skylights open too."""
    batch('station.road.wings',435)
    for s,left,right in ((-1,-HALL_HALF,-39.),(1,27.,HALL_HALF)):
        half=(right-left)*.5
        x=left+half
        w=half*2
        box((x,MID,(G+F)*.5),(w,FRONT-REAR,F-G),'wall:b9bfc0')
        # Roof around each tapered ridge; outer walls in the recess.
        for a,b,y0,y1 in ((left,s*AXIS-2.43,REAR,FRONT),(s*AXIS+2.43,right,REAR,FRONT),
                           (s*AXIS-2.43,s*AXIS+2.43,REAR,MID-24.66),
                           (s*AXIS-2.43,s*AXIS+2.43,MID+24.66,FRONT)):
            box(((a+b)/2,(y0+y1)/2,F+EAVE-.162),(b-a,y1-y0,.324),'roof:e2e4e4')
        box((s*(HALL_HALF-.114),MID,F+EAVE*.5),(.228,FRONT-REAR,EAVE-.648),LINER)
        box((x,REAR+.108,F+EAVE*.5),(w,.216,EAVE-.648),LINER)
        box((x,FRONT-.24,F+EAVE*.5),(w,.42,EAVE-.648),LINER)
        # A shop/service strip spans between the 3 separate entrances.
        for j in range(round(w/6.)):
            a=left+6*j+3.
            if abs(a-s*AXIS)<8.1:
                box((a,FRONT+.035,F+2.535),(5.984,.24,5.07),'wall:47525b')
                for k in range(4):
                    u=a-2.237+1.494*k
                    box((u,FRONT+.158,F+1.762),(1.416,.018,3.316),'metal:54656a')
                    box((u+.703,FRONT+.189,F+1.769),(.067,.119,3.436),AL)
            else:
                box((a,FRONT-.002,F+2.897),(5.978,.061,5.794),'wall:c6cccd')
                for k in range(3):
                    box((a+1.+k*-1.,FRONT+.052,F+2.4),(.027,.062,4.73),FOLD)
            box((a,FRONT+.061,F+5.423),(5.984,.191,.27),AL)
            box((a,FRONT+.049,F+.164),(5.995,.17,.328),FOLD)
        block(left,FRONT-.37,right,FRONT+.258,F)


def curb():
    # Combined frontage appears in the overhead view. Keep its load-bearing
    # slab separate from the existing through carriageway and upper paving.
    mid=CURB_PIER_Y
    for s in (-1,1):
        for i in (1,3,5,7,9):
            x=s*i*B
            # The seat is a separate, instanced mesh. Bury the end of the
            # shaft 3 mm in its rim. No coplanar cap at the shared joint.
            tube((x,mid,G+.537),(x,mid,-2.42),.735,'wall:a5a7a5',14,caps=(False,False))
            box((x,mid,-2.041),(1.934,15.075,1.13),RIM)
        for y in (-67.05,-56.29,-52.68):
            for i in range(10):
                box(((i+.5)*B*s,y,-.026),(8.16,.098,.018),'dadad4',caps=(False,True))
    # Roof over the island and its three links back to the upper hall.
    # Island pavement and ramp cuts are built together in curb_departure.
    for x in (-AXIS,0,AXIS):
        for j in range(-4,5):
            box((x+j*.737,-53.53,4.082),(.731,21.63,.131),'roof:dbdfdf')
        for j in (-1,0,1):
            u=x+4.23*j
            box((u,-60.63,3.864),(.12,7.35,.43),AL)
    for i in range(-17,17):
        u=i*7.2+3.6
        if abs(u)>119.1:continue
        box((u,-60.612,4.004),(7.178,7.182,.125),'roof:e6e5df')
        tube((u,-61.747,.1605),(u,-61.747,3.92),.135,TIN,16,caps=(False,False))
        box((u,-60.68,3.9),(.168,7.29,.134),RIM)
