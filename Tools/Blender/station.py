"""Kansai-airport Station → T1, landside approach and island silhouette.

Metric space shared with the terminal. +X points southwest along the south wing,
+Y heads southeast to runway A. The orientation, split gate line and facility
adjacencies follow the JR 2025 and Nankai maps. The capsule-shaped ticket gate
fascia, downlights, raised paving and the Aeroplaza massing use nankai00, nkh_3
and nkh_9. The cross-island order follows osaka p.5, grounds, daas00, bridge_3.
Spacings away from the terminal grid and surveyed 4F are reconstruction estimates.
"""
from math import asin, sin, cos, pi
from random import Random
import kit
from station_grid import (MID, FRONT, REAR, GATE_SHIFT, FRONT_SHIFT,
                          PARKING_AXIS, BROW, JOIN)
from kit import (batch, duplicate, box, tube, quad, tri, beam, sign, walk,
                 block, spot)

F = -11.7              # 2F level and connection to the Canyon
G = -18.85             # site; apron overlay is 0.10 m higher
CX = 7.2
BUS_LINK = 4.40   # transfer centre, offset to clear the D/E bridge pier
JR, NANKAI = '005daa', 'b52d32'
AL = 'metal:c3c8ca'
FRAME = 'metal:475260'
TIN = 'metal:e0e2e0'
DARK = '1d2732'
TILE = 'floor:d9d5c9'
PANE = 'glass:aad3d7'
BULB = 'light:fff5e1'
UP = (0, 1)
DOWN = (0, -1)
RIGHT = (1, 0)
LEFT = (-1, 0)


# Route-specific variants share one atlas material per physical surface.
# Dimensions are in pixels including the matching 6 px bleed on every side
# in station_signs.sheets(). Variants read from the top or the left.
_SHEETS={
    'st_journey':(560,224,3), 'st_slot':(304,62,12),
    'st_fare_nk':(512,264,2),
    'st_machine':(372,278,3), 'st_counter':(226,130,3),
    'st_card0':(144,216,2), 'st_card1':(144,216,2), 'st_card2':(144,216,3),
    'st_hotel':(872,180,2),
}


def select_row(key,row):
    """Crop a single subprint without reversing the back of a double-sided sign."""
    w,h,count=_SHEETS[key]
    assert 0<=row<count
    # The outer half-pixel offset is already accounted for by the atlas packer.
    face_id=next(reversed(kit.cur.uv))
    assert kit.cur.m[face_id]=="sign:"+key
    uv=kit.cur.uv[face_id]
    if key in ('st_machine','st_fare_nk'):
        left,bottom,tw,th=row*w,0,w*count,h
    else:
        left,bottom,tw,th=0,(count-1-row)*h,w,h*count
    kit.cur.uv[face_id]=[((left+6+u*(w-13))/(tw-1),(bottom+6+v*(h-13))/(th-1))
                         for u,v in uv]


def panel(center,width,height,normal,key,row=0):
    sign(center,width,height,normal,key)
    if key in _SHEETS:
        select_row(key,row)
    else:
        assert not row


def board(x,y,h,w,d,key,normal,row=0):
    """Keep the face datum close to 54 mm in front of each cabinet centre."""
    printed=key.startswith(('card','journey','plan','network','notice','desk','jrdesk','window','ticket'))
    if not printed and not (key.startswith('fare_') and kit.cur.name!='station.service'):
        edge=.017
        kit.lightbox((x,y,F+h),w,d,normal,'st_'+key,depth=.128,trim=edge)
        if 'st_'+key in _SHEETS:
            select_row('st_'+key,row)
        return
    # Rolled silver poster frame with a narrow black gasket. A single
    # printed face fills the opening, including on the paid-side divider.
    a,b=normal
    def corners(r,t):
        return [(x+a*t-b*u*(w/2-r),y+b*t+a*u*(w/2-r),F+h+v*(d/2-r))
                for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    prev=corners(0,-.062)
    quad(*prev[::-1],FRAME)
    rim=.012 if key.startswith('window') else .017 if key.startswith('card') else .022
    for inset,offset,finish in ((0,.048,FRAME),(.005,.055,TIN),
                               (rim-.005,.055,AL),(rim,.049,DARK)):
        ring=corners(inset,offset)
        for i in range(4):
            quad(prev[i-1],prev[i],ring[i],ring[i-1],finish)
        prev=ring
    panel((x+.049*a,y+.049*b,F+h),w-2*rim,d-2*rim,normal,'st_'+key,row)


def wayfinding_blade(y,h,width,height,spacing,top,back,*,x):
    """Double-sided sign, with clamped stems ending at the supporting soffit."""
    z=F+h
    upper=z+height*.5
    kit.lightbox((x,y,z),width,height,DOWN,'st_bridge' if back=='bridge_back' else 'st_t1','st_'+back,depth=.166,trim=.019)
    if back=='hotel':
        select_row('st_hotel',0)
    mid=x
    # Rolled end caps, service seam and a shallow recessed bottom channel.
    for s in (-1,1):
        side=mid+s*width*.5
        box((side,y,z),(.009,.128,height-.012),'metal:707477')
        box((side+s*.005,y,z),(.007,.018,height-.021),FRAME)
        x=mid+s*spacing
        box((x,y,upper+.016),(.254,.131,.038),'metal:696e71')
        tube((x,y,upper+.032),(x,y,upper+.098),.045,FRAME)
        tube((x,y,upper+.087),(x,y,F+top-.046),.026,AL)
        tube((x,y,F+top-.084),(x,y,F+top-.019),.044,'metal:7d8284')
        tube((x,y,F+top-.024),(x,y,F+top+.003),.082,FRAME,12)
    box((mid,y,z-height*.5-.002),(width-.039,.064,.014),'metal:606666')
    box((mid,y,z-height*.5-.009),(width-.094,.031,.009),DARK)


def face(x, y, height, w, h, mat):
    """Station-facing sheet in the YZ plane; height relative to the station floor."""
    a,b=y-w/2,y+w/2
    z=F+height
    quad((x,a,z-h/2),(x,b,z-h/2),(x,b,z+h/2),(x,a,z+h/2),mat)


def pressed(center,size,material,r=.022,front=-1,edge=TIN,closed=False):
    """Folded case seen along X. A narrow return catches light along each chamfer."""
    x,y,z=center
    dx,dy,dz=size
    r=min(r,dy*.36,dz*.36)
    lip=min(.009,r*.42,dx*.29)
    def ring(depth,inset):
        w,h=dy*.5-inset,dz*.5-inset
        b=r-inset*.59
        yz=[(-w+b,-h),(w-b,-h),(w,-h+b),(w,h-b),(w-b,h),
            (-w+b,h),(-w,h-b),(-w,-h+b)]
        if front<0:
            yz.reverse()
        return [(x+front*depth,y+u,z+v) for u,v in yz]
    back=ring(-dx*.5,0)
    shoulder=ring(dx*.5-lip,0)
    faceplate=ring(dx*.5,lip)
    for j in range(8):
        i=j-1
        quad(back[i],back[j],shoulder[j],shoulder[i],material)
        quad(shoulder[i],shoulder[j],faceplate[j],faceplate[i],edge)
    # Only freestanding desk equipment needs the rear cover.
    for i in range(1,7):
        tri(faceplate[0],faceplate[i],faceplate[i+1],material)
        if closed:
            tri(back[0],back[i+1],back[i],material)


def reader(x,y,h,side,width):
    """Horizontal IC label with the bottom of the graphic facing the passenger."""
    z=F+h
    box((x,y,z-.012),(width*.9,width,.021),'metal:30465a')
    # kit.sign maps to upright boards. This print lies flush with a horizontal pad.
    def point(u,v):
        return (x-v*side*width*.406,y+u*side*width*.46,z+.002)
    kit.cur.uv[len(kit.cur.f)]=[(0,0),(1,0),(1,1),(0,1)]
    quad(point(-1,-1),point(1,-1),point(1,1),point(-1,1),'sign:st_ic')


def pillar(x,y,h=5.28,r=.37):
    """Bent aluminium cladding with recessed seams and a dark stainless plinth."""
    near=abs(x)<9
    n=28 if near else 12
    r=.44 if near else r
    # The station slab closes the base, including the columns inside booths.
    tube((x,y,F),(x,y,F+h),r,'metal:d5d3cc',n,caps=(False,True))
    def band(z0,z1,r1,color):
        for i in range(n):
            a,b=i*2*pi/n,(i+1)*2*pi/n
            u=(x+r1*cos(a),y+r1*sin(a))
            v=(x+r1*cos(b),y+r1*sin(b))
            quad((*u,F+z0),(*v,F+z0),(*v,F+z1),(*u,F+z1),color)
    band(.0,.135,r+.014,'metal:514d4c')
    band(3.1,3.112,r+.004,'metal:798085')
    if near:
        band(.132,.155,r+.016,'metal:f0efea')
        band(1.175,1.185,r+.004,'metal:808286')
        tube((x,y,F+h-.047),(x,y,F+h-.016),r+.067,TIN,28)
        band(h-.086,h-.046,r+.019,'metal:5b6065')
        for k in (0,7,14,21):
            a=k*2*pi/n
            u=x+(r+.004)*cos(a)
            v=y+(r+.004)*sin(a)
            dx,dy=-sin(a)*.0055,cos(a)*.0055
            quad((u-dx,v-dy,F+.16),(u+dx,v+dy,F+.16),
                 (u+dx,v+dy,F+h-.09),(u-dx,v-dy,F+h-.09),'metal:737982')


def ceiling_lamp(x,y):
    """Single-sided trim and diffuser. The opaque soffit closes the top."""
    z=F+5.253
    for i in range(10):
        a,b=i*pi/5,(i+1)*pi/5
        u=(x+.121*cos(a),y+.121*sin(a),z)
        v=(x+.121*cos(b),y+.121*sin(b),z)
        quad(u,v,(x+.16*cos(b),y+.16*sin(b),z+.007),
             (x+.16*cos(a),y+.16*sin(a),z+.007),FRAME)
        tri(v,u,(x,y,z),BULB)


def tactile(x,y,length,crosswise=False):
    """Continuous grip ribs on 300 mm guidance tiles, with a shallow joint."""
    def strip(o,width,h,height,material):
        pos=(x,y+o,F+h) if crosswise else (x+o,y,F+h)
        run=length-.008 if o else length
        box(pos,(run,width,height) if crosswise else (width,run,height),material)
    # Clear the bordering darker floor inlays and separate the end faces.
    strip(0,.31,.007,.009,'dfb446')
    for i in (-3,-1,1,3):
        strip(i*.037,.023,.014,.006,'f6cd5b')
    n=round(length/.30)
    for i in range(1,n):
        k=length*(i/n-.5)
        def point(u,v):
            return (x+k+u,y+v,F+.0128) if crosswise else (x+v,y+k+u,F+.0128)
        quad(point(-.0035,-.152),point(.0035,-.152),
             point(.0035,.152),point(-.0035,.152),'b38a35')


def gate_wing(x,y,side,color,edge):
    """Rounded rubber paddles on the pivots of the automatic ticket gates."""
    profile=[(.023,-.109),(.19,-.109),(.221,-.102),(.249,-.078),(.256,-.05),
             (.256,.05),(.249,.078),(.221,.102),(.19,.109),(.023,.109)]
    def point(f,i):
        d,h=profile[i]
        return x+f,y+side*d,F+.704+h
    for i in range(len(profile)):
        j=(i+1)%len(profile)
        quad(point(-.021,i),point(-.021,j),point(.021,j),point(.021,i),edge)
        if i>0 and j:
            tri(point(.021,0),point(.021,i),point(.021,j),color)
            tri(point(-.021,0),point(-.021,j),point(-.021,i),color)


def gate_lane(jr,index):
    """Lane i is between posts i and i+1. Nankai post 3 is an ATM."""
    return 0<=index<8 and (jr or index not in (2,3))


def gate(y,jr,index):
    """Profiled stainless cabinets and two-part pink or blue ticket flaps."""
    trim='237ca5' if jr else 'bd4c76'
    flap='4599b9' if jr else 'ce6388'
    silver='metal:c6c2bc'
    # The rolled casing projects forward under the dark ticket reader.
    box((-.09,y,F+.482),(1.82,.285,.842),silver)
    box((-.09,y,F+.063),(1.75,.255,.116),'metal:504e4c')
    box((-.09,y,F+.900),(1.843,.302,.052),'metal:e2dbd0')
    # In nkh_3 the pink trim runs over the shoulders of the casing, leaving
    # a dark insert in the middle. Extrude one bent sheet with smooth returns.
    shoulder=[(.149,.921),(.151,.942),(.146,.959),(.134,.971),
              (.116,.9755),(.094,.9755)]
    profile=[(-d,z) for d,z in shoulder]+shoulder[::-1]
    span=len(profile)
    verts=[(x,y+d,F+z) for x in (-.997,.817) for d,z in profile]
    sides=[(i,i+span,i+span+1,i+1) for i in range(span-1)]
    kit.cur.add(verts,sides,'73b0c4' if jr else 'd0849b',len(sides))
    ends=[(i,i+1,span-2-i,span-1-i) for i in range(len(shoulder)-2)]
    kit.cur.add(verts,ends+[tuple(j+span for j in reversed(q)) for q in ends],DARK)
    box((-.09,y,F+.975),(1.803,.191,.009),DARK)
    for xx,s in ((.82,1),(-1.,-1)):
        pressed((xx+.045*s,y,F+.50),(.095,.27,.856),'metal:bebfbd',.038,s)
        pressed((xx+.048*s,y,F+.819),(.117,.299,.22),'metal:454649',.043,s,AL)
        pressed((xx+.045*s,y,F+.935),(.118,.246,.044),'metal:1c2630',.015,s,FRAME)
        box((xx+.041*s,y,F+.961),(.068,.198,.014),'metal:394448')
        box((xx+.041*s,y,F+.970),(.033,.164,.006),'light:80c7b3')
        reader(xx-.218*s,y,1.,s,.222)
        for flank in (-1,1):
            box((xx-.216*s,y+flank*.128,F+.975),(.244,.012,.012),TIN)
        if s<0:
            continue
        # Service side. Face panels are paper-thin, behind the passenger limit.
        face(.917,y,.275,.222,.361,'metal:676b6e')
        face(.922,y,.299,.199,.315,'metal:dedfd8')
        face(.926,y,.218,.09,.112,'metal:302e29')
        face(.926,y,.393,.09,.011,'metal:878f92')
        pressed((.889,y,F+.605),(.08,.186,.204),DARK,.025,1,'metal:6a7070')
        # Walking towards the platforms, the reader is on the right.
        entering=gate_lane(jr,index-1) and index-1>=2
        if jr and entering:
            # The left-pointing amber arrow on the JR reader is distinct from
            # the round green pass lamp on the Nankai machines.
            face(.934,y,.61,.147,.149,'192124')
            # One illuminated arrow cutout. Join the two arms and stem on
            # shared edges so they cannot flicker at the point of the arrow.
            outline=((-61,0),(-11,-53),(2,-41),(-26,-10.5),(64,-10.5),
                     (64,10.5),(-26,10.5),(2,41),(-11,53))
            kit.cur.add([(.937,y+dy*.001,F+.61+dz*.001) for dy,dz in outline],
                        [(0,1,2,3),(3,4,5,6),(6,7,8,0),(0,3,6)],'light:e7bf66')
        else:
            panel((.934,y,F+.61),.147,.149,RIGHT,'st_valid' if entering else 'st_stop')
        face(.932,y,.811,.239,.126,'141e21')
        for off in (-.099,.099):
            face(.928,y+off,.666,.011,.053,'metal:e0dccc')
            face(.928,y+off,.371,.012,.014,'metal:4d5556')
        face(.936,y,.811,.204,.025,'e9c351')
        face(.939,y,.811,.186,.012,'171e27')
    # Pivot plates, edge seals and the two sets of rubberised gates.
    for s in (-1,1):
        if not gate_lane(jr,index if s>0 else index-1):
            continue
        yy=y+s*.151
        for x in (-.85,.49):
            box((x,yy,F+.646),(.286,.035,.404),'metal:6a6763')
            box((x,yy+s*.023,F+.716),(.255,.051,.262),trim)
            gate_wing(x+.071,yy,s,flap,trim)
            box((x-.077,yy+s*.03,F+.579),(.038,.034,.063),'metal:dad9ce')
        # Nested panels replace separate box edges on the lower access door.
        def plate(x,h,w,d,offset,finish):
            def pt(i,j):
                return (x-s*i*w/2,y+s*offset,F+h+j*d/2)
            quad(pt(-1,-1),pt(1,-1),pt(1,1),pt(-1,1),finish)
        plate(-.2,.315,.893,.322,.144,'metal:777879')
        plate(-.2,.315,.878,.309,.146,silver)
        for j in range(4):
            plate(-.414,.205+j*.033,.237,.009,.148,'metal:676c6f')
        box((-.149,yy,F+.363),(.043,.013,.045),'metal:8e8d88')
        box((-.149,yy+s*.009,F+.363),(.022,.008,.011),'222b2a')
        box((.074,yy,F+.318),(.083,.025,.137),DARK)
    # Ground-level lane signals are inside the gate line, not over tactile paving.
    if gate_lane(jr,index) and index!=(4 if jr else 5):
        k=y+.54
        box((.813,k,F+.008),(.35,.436,.012),'2c3236')
        color='faf6e9' if index>1 else 'e07379'
        direction=1 if index>1 else -1
        tip=.813-.105*direction
        base=.813+.018*direction
        tri((tip,k,F+.017),(base,k-.14,F+.017),(base,k+.14,F+.017),color)
        box((.813+.07*direction,k,F+.018),(.099,.092,.006),color)


def cash_machine(y):
    """ATM between the two Nankai gate runs in nankai01 and nkh_3.

    Dimensions are estimated from the adjacent gates. The outer cabinet,
    privacy screens and shelf fit in the non-walkable footprint of one post.
    """
    steel='metal:c4c7c6'
    x,y0=.818,y-.132
    # Lower the header, not the controls. Its crown at 2.14 m leaves
    # 46 mm for the light channel at the low point of the hood.
    box((-.327,y,F+1.072),(1.138,1.269,2.136),'metal:85888a')
    box((-.048,y,F+.075),(1.704,1.29,.15),FRAME)
    for d in (-1,1):
        yy=y+d*.611
        box((.542,yy,F+1.036),(.708,.039,1.912),steel)
        box((.878,yy,F+1.157),(.063,.045,1.502),AL)
        box((.134,y+d*.629,F+1.628),(.451,.036,.667),FRAME)
        panel((.134,y+d*.654,F+1.628),.424,.637,(0,d),'st_exchange')
    box((.578,y,F+2.0265),(.682,1.289,.221),steel)
    # Centre the 340:76 transom over the machine. Its 12.6 mm returns
    # leave an 827 x 185 mm opening within the wider steel canopy.
    board(.897,y0,2.027,.852,.21,'atm',RIGHT)
    box((.645,y,F+1.906),(.422,1.105,.02),BULB)
    # A wall-mounted machine in the deep cabinet, with a recessed screen,
    # earphone, card slot, hooded keypad and a cash return shutter.
    pressed((.489,y0,F+1.009),(.648,.872,1.751),'metal:dadbd4',.04,1)
    face(x,y0,.487,.778,.592,'metal:747978')
    face(x+.005,y0,.487,.755,.57,steel)
    for j in range(4):
        face(x+.01,y0-.175,.289+j*.036,.251,.011,'metal:717773')
    pressed((.841,y0,F+1.52),(.092,.755,.562),FRAME,.038,1,AL)
    panel((.891,y0,F+1.535),.624,.382,RIGHT,'st_atm_lcd')
    face(.893,y0,1.298,.538,.017,'metal:949699')
    pressed((.888,y0,F+1.054),(.22,.812,.196),'metal:3c494c',.032,1)
    face(1.002,y0-.104,1.052,.403,.082,'metal:90988f')
    face(1.006,y0-.104,1.069,.353,.02,'161d1d')
    face(1.002,y0+.261,1.067,.144,.028,'light:b1d7a1')
    box((.889,y0,F+1.16),(.198,.24,.024),'metal:232e35')
    for i in range(3):
        for j in range(3):
            box((.842+.051*i,y0+.059*(j-1),F+1.177),(.038,.047,.015),'bdbfb9')
    for d in (-1,1):
        box((.882,y0+d*.128,F+1.194),(.216,.018,.088),steel)
    tube((.856,y0-.41,F+1.335),(.856,y0-.41,F+1.609),.026,DARK)
    for h in (1.327,1.617):
        tube((.795,y0-.41,F+h),(.868,y0-.41,F+h),.043,FRAME)
    # Narrow information panel, as seen next to the machine in the photograph.
    box((.502,y+.449,F+1.002),(.678,.281,1.778),AL)
    face(.847,y+.449,1.156,.23,.35,'metal:c5c7c2')
    panel((.847,y+.449,F+1.599),.23,.35,RIGHT,'st_exchange')


def capsule(y,jr):
    """Continuous formed aluminium over the gates, split at the flat enamel ribbon."""
    # Both operators share a real support line. The two column controls in
    # nkh_3 constrain the sightline, not an as-built height survey. Hold the
    # 14.4 m bay and align the suspension with the centre pier at x=.05.
    x,z=.05,F+2.9
    rx,rz=.84,.673
    half_band=.27
    a0=asin(half_band/rz)
    front=x+rx*cos(a0)+.008
    finish='metal:d2d2cd'
    end=-7.2 if jr else 7.2
    angles=[a0+(pi*.5-a0)*k/12 for k in range(13)]
    def point(a,dy,offset=0):
        return (x+(rx+offset)*cos(a),y+dy,z+(rz+offset)*sin(a))
    def inset(a,b,lo,hi,offset,material):
        quad(point(a,lo,offset),point(a,hi,offset),point(b,hi,offset),
             point(b,lo,offset),material)
    for side in (-1,1):
        # One connected skin per side for interpolated normals. The long-span
        # sections stop at folded joints, keeping baked occlusion local.
        vs=[point(side*a,1.8*k) for k in range(-4,5) for a in angles]
        faces=[]
        for j in range(8):
            for i in range(12):
                u=j*13+i
                q=(u,u+13,u+14,u+1)
                faces.append(q if side>0 else q[::-1])
        kit.cur.add(vs,faces,finish,len(faces))
        for a,b in zip(angles,angles[1:]):
            tri((x,y+end,z),point(side*a,end),point(side*b,end),finish)
            for k in range(-3,4):
                inset(a*side,b*side,k*1.8-.006,k*1.8+.006,.0035,'metal:636563')
        # Extruded retaining lips directly above and below the enamel.
        inset(side*a0,side*(a0+.023),-7.197,7.197,.0045,TIN)
        inset(side*(a0+.023),side*(a0+.037),-7.197,7.197,.004,'metal:646868')
    # Close the back and the sole exposed end of each operator's section.
    back=((0,rz),(-.642,.421),(-.60,-.429),(0,-rz))
    for (u,v),(p,q) in zip(back,back[1:]):
        quad((x+u,y-7.2,z+v),(x+u,y+7.2,z+v),
             (x+p,y+7.2,z+q),(x+p,y-7.2,z+q),AL)
        tri((x,y+end,z),(x+u,y+end,z+v),(x+p,y+end,z+q),AL)
    tri((x,y+end,z),point(a0,end),point(-a0,end),finish)
    # The fascia is a continuous enamel strip, not a box on top of the
    # cylindrical hood. Return its four edges into the aluminium casting.
    for s in (-1,1):
        quad(point(s*a0,-7.2),(front,y-7.192,z+s*half_band),
             (front,y+7.192,z+s*half_band),point(s*a0,7.2),TIN)
        quad(point(a0,s*7.2),point(-a0,s*7.2),
             (front,y+s*7.192,z-half_band),(front,y+s*7.192,z+half_band),FRAME)
    panel((front,y,z),14.384,2*half_band,RIGHT,'st_jr' if jr else 'st_nankai')
    # The underside of the full station canopy is 5.53 - .51/2.
    # A small ferrule picks up the folded crest at each suspension point.
    soffit=F+5.275
    for dy in (-5.4,0,5.4):
        tube((x,y+dy,z+rz-.008),(x,y+dy,z+rz+.039),.066,FRAME)
        tube((x,y+dy,z+rz+.039),(x,y+dy,soffit-.041),.029,AL)
        tube((x,y+dy,soffit-.041),(x,y+dy,soffit),.077,FRAME)
    # Recessed grille frames follow the tangent of the sloping soffit.
    for i in range(26):
        if i in (6,13,20) or (jr and abs((i-12.5)*.54)>2.21):
            continue
        yy=(i-12.5)*.54
        for a,b in ((-.857,-1.039),(-1.039,-1.221)):
            inset(a,b,yy-.150,yy+.150,.008,'metal:737577')
            inset(a-.013,b+.013,yy-.132,yy+.132,.014,'232a30')
        for a in (-.945,-1.042,-1.139):
            inset(a,a-.014,yy-.131,yy+.131,.020,'44494a')
    # The KIX A and B labels wrap onto the lower return of the JR canopy.
    # The coloured strip follows the tangent of the shell in five segments.
    if jr:
        for dy,row,half in ((-4.423,4,1.322),(5.264,3,1.322),
                            (-6.456,10,.677),(3.164,10,.749)):
            for i in range(5):
                a=-1.155+i*.136
                v=i/5
                kit.cur.uv[len(kit.cur.f)]=[(0,v),(1,v),(1,v+.2),(0,v+.2)]
                inset(a,a+.136,dy-half,dy+half,.013,'sign:st_slot')
                select_row('st_slot',row)
    # The joint at the centre column is a break in the recessed luminaire.
    offset=y+(-.255 if jr else .255)
    box((x+.132,offset,z-rz-.003),(.114,13.842,.055),'metal:5f6366')
    box((x+.131,offset,z-rz-.035),(.054,13.781,.012),'light:e7dfca')
    tube(point(.804,-7.194,.009),point(.804,7.194,.009),.017,TIN,6)


def literature(x,y,z,normal,stock):
    """Printed takeaway guides in a low metal rack. Empty pockets are deliberate."""
    kinds={'Osaka':(0,0),'Kyoto':(1,0),'KIX':(2,0),'JR':(0,1),
           'Bags':(1,1),'Nankai':(2,1),'WiFi':(2,2)}
    rows=len(stock)
    p=normal[0]
    box((x,y,F+z+rows*.126),(.077,.626,rows*.252),'metal:b4b0a7')
    for j,row in enumerate(stock):
        h=z+.153+j*.252
        for i,topic in enumerate(row):
            if topic is None:
                continue
            key,variant=kinds[topic]
            yy=y+(i-1)*.198
            box((x+.062*p,yy,F+h),(.058,.18,.244),'ece9dd')
            panel((x+.095*p,yy,F+h+.007),.176,.225,normal,'st_card'+str(key),variant)
        box((x+.071*p,y,F+h-.126),(.134,.65,.008),FRAME)
        box((x+.121*p,y,F+h-.115),(.019,.635,.009),TIN)
    for s in (-1,1):
        box((x+.064*p,y+s*.319,F+z+rows*.126),(.138,.018,rows*.252+.011),AL)


def timetable(x,y,jr):
    """Clock and route case behind the barriers, visible between the lanes in nkh_3."""
    accent='125982' if jr else 'c9472d'
    key='jr' if jr else 'nk'
    box((x-.273,y,F+1.431),(.535,2.236,2.722),'metal:363838')
    box((x-.26,y,F+.073),(.63,2.305,.146),FRAME)
    box((x+.015,y,F+1.27),(.099,1.432,1.93),'metal:615853')
    panel((x+.069,y,F+1.27),1.372,1.864,RIGHT,'st_network')
    board(x+.022,y,2.515,1.465,.493,'dept_'+key,RIGHT)
    for s in (-1,1):
        yy=y+s*.913
        box((x+.019,yy,F+1.265),(.074,.367,1.909),accent)
        box((x+.061,yy,F+.96),(.024,.308,1.139),'dfdbce')
        panel((x+.077,yy,F+1.119),.277,.418,RIGHT,
              'st_card0' if jr else 'st_card2',1 if s>0 else 0)
        for j in range(4):
            face(x+.061,yy,1.97-j*.048,.268-j*.016,.018,'f4eee5')
        for k in range(3):
            box((x-.287,y+s*1.124,F+.424+k*.762),(.49,.02,.713),accent)
    yy=y-.912
    tube((x,yy,F+2.524),(x+.066,yy,F+2.524),.179,accent,20)
    tube((x+.066,yy,F+2.524),(x+.08,yy,F+2.524),.144,'light:f5eed6',20,caps=(False,True))
    for i in range(12):
        a=i*pi/6
        face(x+.085,yy+.119*sin(a),2.524+.119*cos(a),.012,.015,DARK)
    # Stack the hands on the spindle with clearance over the hour marks.
    hour,minute=kit.clock_hands()
    for offset,r,a in ((.094,.086,hour),(.11,.110,minute)):
        dy,dz=r*sin(a),r*cos(a)
        beam((x+offset,yy,F+2.524),(x+offset,yy+dy,F+2.524+dz),.012,.012,DARK)
    tube((x+.079,yy,F+2.524),(x+.119,yy,F+2.524),.011,DARK)


def gateline_booth(yy,jr,plan):
    """Staffed end of each bank and a passenger-facing print / display unit."""
    color=JR if jr else NANKAI
    box((-.6,yy,F+.527),(2.43,1.82,.906),'metal:b8b8b2')
    box((-.6,yy,F+.071),(2.485,1.86,.142),FRAME)
    box((-.6,yy,F+1.00),(2.6,1.91,.074),'metal:555658')
    # Terminate the glazing inside the round posts. The two panes no
    # longer cross one another or share an end cap with a post.
    box((-.876,yy,F+1.4825),(.02,1.652,.895),PANE)
    for edge in (-.838,.838):
        tube((-.876,yy+edge,F+1.03),(-.876,yy+edge,F+1.95),.022,AL)
        box((-.158,yy+edge,F+1.432),(1.412,.02,.794),PANE)
        box((-.16,yy+edge,F+1.84),(1.49,.04,.028),TIN)
        tube((.56,yy+edge,F+1.03),(.56,yy+edge,F+1.86),.022,AL)
    if plan:
        # The route case is offset from the low point of the hood, below
        # its curved return. Keep the printed map's aspect ratio and the
        # sill of the base cabinet when reducing the height of the case.
        box((.7325,yy,F+1.2015),(.286,1.224,2.097),'metal:596060')
        board(.883,yy,1.428,1.188,1.574,'plan',RIGHT)
        box((.889,yy,F+.419),(.023,1.187,.405),'metal:adafa8')
        face(.905,yy,.582,1.186,.043,color)
        d=-1 if jr else 1
        panel((.705,yy+.617*d,F+1.582),.287,.438,(0,d),'st_card0' if jr else 'st_card2',1)
    else:
        for k in (-1,0,1):
            face(.621,yy+k*.59,.537,.566,.744,'metal:d0cfc9')
            face(.625,yy+k*.59,.861,.553,.039,color)
        box((.30,yy-.29,F+1.31),(.141,.081,.52),DARK)
        box((.38,yy-.29,F+1.461),(.095,.902,.566),FRAME)
        panel((.433,yy-.29,F+1.461),.844,.486,RIGHT,'st_counter',2 if jr else 1)
        literature(.468,yy+.478,1.04,RIGHT,
                   (('Kyoto','JR','Osaka'),) if jr else (('Nankai','Osaka','KIX'),))
        box((.798,yy-.186,F+.101),(.409,.692,.18),FRAME)
        literature(.805,yy-.186,.194,RIGHT,
                   (('Osaka',None,'KIX'),('JR','Kyoto','JR')) if jr else
                   (('KIX','Osaka',None),('Nankai','Nankai','Osaka'),(None,'KIX','Nankai')))
        box((.636,yy+.526,F+.569),(.045,.423,.52),'ece9e3')
        panel((.664,yy+.526,F+.569),.331,.492,RIGHT,'st_card0' if jr else 'st_card2',1)


def paid_side_panels():
    """One route frame per operator. Keep the takeaway cards off the divider."""
    for s,key in ((-1,'jr'),(1,'nk')):
        y=-95.96+s*.185
        for h in (.134,2.786):
            box((-13,y,F+h),(23.54,.054,.097),FRAME)
        for i in range(7):
            box((-2.37-i*3.14,y,F+1.42),(.048,.041,2.646),AL)
        board(-3.915,y,1.672,2.419,1.242,'fare_'+key,(0,s))


def selling_window(yy,n,color,jr):
    """A teller's position with an open document slot below the laminated pane."""
    # Rear storage, receipt printer and passenger-facing display in the recess.
    if jr:
        box((16.051,yy,F+1.549),(.55,1.715,1.229),'metal:c3c9c7')
        for j in range(3):
            y=yy+(j-1)*.552
            face(15.771,y,1.594,.535,1.074,'dce1dc')
            face(15.766,y-.186,1.447,.025,.153,FRAME)
    box((14.722,yy,F+1.004),(1.6,1.766,.049),'ced4cc')
    box((14.445,yy-.431,F+1.16),(.464,.388,.269),'metal:878e8e')
    face(14.205,yy-.431,1.184,.347,.166,'e2e1d9')
    face(14.2,yy-.431,1.205,.202,.035,DARK)
    box((14.19,yy-.431,F+1.179),(.078,.177,.01),'edeadf')
    box((14.396,yy+.351,F+1.054),(.274,.378,.041),DARK)
    box((14.411,yy+.351,F+1.288),(.071,.081,.44),FRAME)
    pressed((14.323,yy+.351,F+1.449),(.095,.675,.409),'metal:282d30',.021,
            edge='metal:5e6365',closed=True)
    if jr or n!=1:
        panel((14.271,yy+.351,F+1.449),.612,.352,LEFT,'st_counter',n if jr else 0)
    else:
        face(14.271,yy+.351,1.449,.612,.352,'metal:303436')
    face(14.268,yy+.097,1.26,.036,.009,'light:6fe3ad')
    # Narrow mullions stop at the sill. Recesses stay open at eye height.
    if jr:
        box((14.016,yy,F+1.853),(.019,1.715,1.279),PANE)
        box((14.008,yy,F+1.215),(.046,1.746,.035),TIN)
        box((13.99,yy,F+2.473),(.081,1.761,.057),FRAME)
        box((13.972,yy+.643,F+2.435),(.068,.231,.046),AL)
        board(13.94,yy+.643,2.275,.363,.302,'window'+str(n),LEFT)
    box((14.537,yy,F+2.416),(.301,1.512,.047),'metal:737976')
    box((14.535,yy,F+2.383),(.239,1.466,.027),'light:fff4d5')
    if jr:
        tube((13.972,yy-.269,F+1.52),(14.031,yy-.269,F+1.52),.093,FRAME,16)
        tube((13.952,yy-.269,F+1.52),(13.97,yy-.269,F+1.52),.079,TIN,16)
        for i in range(-2,3):
            face(13.947,yy-.269,1.52+i*.016,.113-.012*abs(i),.006,DARK)
    # Satin tray, small card terminal and a bank of tourist brochures.
    box((13.721,yy,F+1.018),(.523,.484,.015),TIN)
    box((13.73,yy,F+1.029),(.462,.417,.012),'metal:858989')
    for a in (-.225,.225):
        box((13.721,yy+a,F+1.034),(.513,.018,.021),AL)
    pressed((13.612,yy-.48,F+1.067),(.276,.205,.11),FRAME,.018,edge='metal:737979',closed=True)
    box((13.655,yy-.48,F+1.125),(.125,.162,.012),'light:99c1ca')
    for i in range(3):
        for j in range(3):
            box((13.503+.034*i,yy-.48+.048*(j-1),F+1.126),
                (.024,.038,.009),'d2d3c9' if j!=2 else '68b099')
    if n==(0 if jr else 2):
        literature(13.838,yy+.584,1.011,LEFT,
                   (('JR','Kyoto','Osaka'),) if jr else (('Osaka','Nankai','KIX'),))
    elif n==1:
        box((13.781,yy+.503,F+1.031),(.341,.337,.042),'metal:565f64')
        box((13.786,yy+.493,F+1.056),(.297,.296,.018),'dfdfd4')
    face(13.577,yy,.547,1.747,.726,'metal:ccccbf' if jr else 'ae896b')
    face(13.572,yy,.801,1.747,.05,color)
    face(13.572,yy,.753,1.747,.011,color)


def office(y,key):
    """The left-hand open Nankai counter, JR glazing and a separate map recess.
    Fascia order follows photographs; unmeasured joinery is approximate.
    """
    jr=key=='jrdesk'
    info=key=='info'
    color='166b54' if jr else 'a53332'
    w=5.564 if jr or info else 7.178
    box((18.549,y,F+2.37),(4.322,w,4.74),'wall:cdd3d2')
    box((15.21,y,F+3.633),(2.546,w-.012,2.274),'wall:d4d5ce')
    if info:
        # No second set of identical, numbered sales windows. Mount the maps
        # on a recessed display wall with an aluminium reading shelf.
        box((15.019,y,F+1.25),(2.228,w-.019,2.50),'metal:7a8184')
        box((13.824,y,F+1.539),(.181,5.44,1.912),'metal:d7dbd8')
        for d in (-1,1):
            box((13.792,y+d*2.659,F+1.255),(.252,.117,2.479),FRAME)
            board(13.676,y+d*1.689,1.626,1.131,1.493,
                  'plan' if d>0 else 'network',LEFT)
        board(13.674,y,1.649,2.082,.867,'journey',LEFT)
        board(13.884,y,3.014,3.621,.921,key,LEFT)
        pressed((13.704,y,F+.794),(.714,5.286,.063),AL,.019)
        box((13.813,y,F+.353),(.24,5.334,.666),'metal:b4b7b5')
        for d in (-1,1):
            box((13.811,y+d*2.569,F+.716),(.177,.062,.123),FRAME)
        return
    box((14.941,y,F+.468),(2.715,w-.094,.935),FRAME)
    box((14.831,y,F+.077),(2.54,w-.05,.154),'metal:494f52')
    pressed((14.422,y,F+.968),(2.154,w-.079,.083),'metal:353b40',.023)
    face(13.339,y,.946,w-.082,.016,TIN)
    for d in (-1,1):
        yy=y+d*(w/2-.063)
        box((15.254,yy,F+1.243),(2.389,.106,2.475),'metal:b2b9b9')
        box((13.968,yy,F+1.749),(.33,.124,3.474),'metal:8e9799')
    if jr:
        for dy in (-2.67,-.89,.89,2.67):
            box((14.009,y+dy,F+1.739),(.115,.059,1.494),TIN)
    else:
        # Vertical timber panels behind the open desk and dark stainless sill.
        box((16.177,y,F+1.734),(.448,w-.25,1.516),'9e775a')
        for j in range(-5,6):
            face(15.949,y+j*.581,1.746,.012,1.436,'78574b')
        for d in (-1,1):
            face(13.577,y+d*3.072,.547,.777,.726,'ab886b')
    for i,dy in enumerate((1.78,0,-1.78)):
        selling_window(y+dy,i,color,jr)
    box((13.991,y,F+3.612),(.403,w-.028,2.277),'metal:bfc4c1')
    box((13.891,y,F+2.446),(.157,w-.19,.035),BULB)
    if jr:
        board(13.739,y,3.98,w-.086,1.035,key,LEFT)
        face(13.784,y,2.659,w-.062,.334,'215684')
        box((13.756,y,F+2.658),(.094,1.696,.331),'metal:202627')
        panel((13.701,y,F+2.659),1.541,.263,LEFT,'st_slot',8)
    else:
        # The red fascia carries through to the neighbouring ticket machines.
        # The cream inset is hung on the timber wall behind the workstations.
        for h in (3.134,3.527):
            box((13.741,y,F+h),(.211,w-.123,.051),FRAME)
        # The folded edges meet at the joint. Carry both faces to that seam
        # instead of painting a separate infill with a different reflectance.
        board(13.613,y-.082,3.328,w+.082,.564,key,LEFT)
        board(13.739,y,4.196,w-.082,1.159,'journey',LEFT,2)
        box((15.909,y,F+1.948),(.096,2.617,.501),AL)
        panel((15.854,y,F+1.948),2.58,.467,LEFT,'st_slot',9)
        box((13.758,y,F+2.751),(.117,3.035,.541),FRAME)
        panel((13.693,y,F+2.751),3.004,.514,LEFT,'st_slot',11)


def vending_machine(yy,jr,number):
    """Ticket/IC terminal. The reader shelf and coin tray project from the steel body."""
    reserved=jr and number>=4
    accent=('397558' if reserved else '245583') if jr else '9d3736'
    steel='metal:c4c7c4'
    body='metal:92b599' if reserved else 'metal:d7d7d1' if jr else 'metal:bfc2c1'
    # Recessed plinth and a rolled front-edge reveal on each side.
    pressed((13.937,yy,F+1.139),(.73,.921,1.975),body,.04,edge=AL)
    box((13.981,yy,F+.097),(.621,.901,.194),FRAME)
    for s in (-1,1):
        box((13.562,yy+s*.439,F+1.126),(.061,.038,1.928),steel)
        box((13.718,yy+s*.466,F+1.147),(.348,.019,1.954),'metal:777d7b')
    face(13.566,yy,.435,.809,.523,'metal:939795')
    face(13.561,yy,.435,.795,.503,steel)
    for i in range(5):
        face(13.556,yy+.18,.262+i*.031,.269,.011,'metal:686c6a')
    face(13.556,yy-.331,.539,.02,.073,FRAME)
    # Backlit bilingual header, individually numbered for easier orientation.
    pressed((13.518,yy,F+1.988),(.128,.831,.237),FRAME,.023,edge=AL)
    panel((13.448,yy+.079,F+1.992),.618,.142,LEFT,'st_slot',int(reserved) if jr else 2)
    face(13.448,yy-.305,1.99,.138,.151,accent)
    # Seven-segment identifiers share one material and add no atlas tiles.
    segments=('bc','abged','abgcd','fgbc','afgcd','afegcd','abc')[number-1]
    for i,(dy,dz) in enumerate(((0,.05),(-.028,.026),(-.028,-.026),(0,-.05),
                               (.028,-.026),(.028,.026),(0,0))):
        if 'abcdefg'[i] in segments:
            w,h=(.044,.01) if not dy else (.01,.039)
            face(13.442,yy-.305+dy,1.99+dz,w,h,'light:dad8c9')
    face(13.561,yy,1.852,.835,.032,accent)
    # Inset display, steel hood, anti-glare trim and status light.
    pressed((13.553,yy,F+1.521),(.114,.794,.594),'metal:646d71',.036)
    pressed((13.496,yy,F+1.519),(.047,.73,.542),'182127',.024,edge='metal:363e40')
    panel((13.465,yy,F+1.525),.597,.446,LEFT,'st_machine',int(reserved) if jr else 2)
    # The green seat-reservation terminals have a passport reader and a
    # colour-coded surround. The neighbouring local machines do not.
    if reserved:
        for s in (-1,1):
            box((13.478,yy+s*.392,F+1.519),(.067,.057,.549),accent)
        box((13.373,yy+.295,F+.603),(.138,.237,.096),'metal:555961')
        face(13.301,yy+.295,.604,.186,.031,'152121')
    pressed((13.457,yy,F+1.812),(.228,.822,.032),steel,.011)
    box((13.397,yy,F+1.793),(.063,.663,.012),'light:f0edd9')
    face(13.464,yy-.256,1.266,.041,.009,'light:8bea91')
    # Bill slot, change cup and IC reader on a deep metal shelf.
    pressed((13.467,yy,F+1.077),(.309,.853,.175),'metal:54595a',.039,edge=AL)
    box((13.451,yy,F+1.172),(.326,.858,.025),steel)
    reader(13.39,yy+.245,1.204,-1,.183)
    panel((13.304,yy-.180,F+1.082),.336,.079,LEFT,'st_tender')
    for offset in (-.096,.091):
        box((13.381,yy+offset,F+1.197),(.115,.012,.019),FRAME)
    box((13.38,yy,F+1.191),(.129,.168,.015),'metal:656c6d')
    box((13.384,yy,F+1.20),(.079,.124,.012),'metal:323839')
    box((13.374,yy-.237,F+1.193),(.12,.229,.022),'596665')
    box((13.363,yy-.237,F+1.207),(.024,.183,.013),'242c2d')
    face(13.308,yy+.188,1.083,.308,.101,DARK)
    face(13.304,yy+.188,1.098,.232,.024,'light:d9d880')
    face(13.304,yy+.188,1.067,.224,.017,'c6cec8')
    panel((13.342,yy+.141,F+.753),.146,.025,LEFT,'st_out')
    for u in (-.302,-.270,-.238):
        face(13.556,yy+u,.956,.019,.017,'metal:50565a')
    # Two ticket return mouths and a projecting catch lip.
    for d,w in ((.141,.419),(-.253,.217)):
        pressed((13.528,yy+d,F+.829),(.14,w,.181),'metal:495151',.023,edge='metal:929c99')
        face(13.453,yy+d,.829,w-.045,.136,'182529')
        face(13.448,yy+d,.871,w-.09,.021,'a3c790')
        pressed((13.415,yy+d,F+.757),(.139,w-.013,.036),steel,.013)
        box((13.352,yy+d,F+.78),(.02,w-.017,.02),TIN)
        for s in (-1,1):
            box((13.412,yy+d+s*(w*.5-.0155),F+.783),(.121,.012,.046),steel)
        box((13.405,yy+d,F+.78),(.073,w-.052,.008),'metal:707473')


def machine_bank(y,jr):
    """A narrow, fixed header above maps, with separate local/reserved terminals."""
    accent='23547d' if jr else 'a23536'
    w=7.204 if jr else 5.532
    box((17.848,y,F+1.93),(7.51,w,3.841),'wall:bec3c2')
    box((13.985,y,F+2.989),(.62,w-.034,1.673),'metal:bcc2c0')
    box((13.91,y,F+2.137),(.929,w-.041,.09),'metal:737979')
    # Recess the diffuser into the soffit. Keep the full printed strip
    # visible even on the four Nankai machines set back by 105 mm.
    box((13.575,y,F+2.081),(.112,w-.148,.022),'light:fff5e2',caps=(True,False))
    box((13.818,y,F+3.833),(.42,w-.011,.061),TIN)
    # All signs share the horizontal rail, not the retroillumination of the map.
    for h in (2.455,3.52):
        box((13.665,y,F+h),(.065,w-.229,.044),FRAME)
    if jr:
        board(13.613,y,3.328,w-.077,.564,'ticket',LEFT)
    else:
        board(13.613,y+.082,3.328,w+.087,.564,'ticket_nk',LEFT)
    if jr:
        board(13.621,y+1.47,2.609,2.268,.839,'fare_jr',LEFT)
        board(13.613,y-1.41,2.609,2.418,.839,'journey',LEFT,1)
    else:
        board(13.621,y+1.318,2.609,2.526,.839,'fare_nk',LEFT,1)
        board(13.621,y-1.318,2.609,2.526,.839,'fare_nk',LEFT)
    for d in (-1,1):
        yy=y+d*(w/2-.086)
        box((13.91,yy,F+1.05),(.751,.138,2.1),'metal:909695')
        box((13.551,yy,F+1.01),(.07,.077,1.93),accent)
    # The four Nankai machines are set back slightly inside the existing sill.
    count=7 if jr else 4
    first=len(kit.cur.v)
    for i in range(count):
        vending_machine(y+((count-1)/2-i)*(.972 if jr else 1.132),jr,i+1)
    if not jr:
        kit.cur.v[first:]=[(vx+.105,vy,vz) for vx,vy,vz in kit.cur.v[first:]]


def service_booth(y,key):
    """Rental devices and left-luggage shelving, modelled only within the old footprint."""
    wifi=key=='wifi'
    accent='255575' if wifi else '37465a'
    # Recess the counter and fit the glazed display into a framed opening.
    box((-1.283,y,F+1.645),(2.068,4.2,3.29),'wall:d4d3cc')
    box((.378,y,F+.498),(1.331,4.16,.993),'metal:b8bab5')
    box((.375,y,F+2.747),(1.344,4.182,1.092),'wall:d4d3cc')
    box((.433,y,F+.067),(1.269,4.198,.133),FRAME)
    board(1.09,y,2.76,3.925,.977,key,RIGHT)
    box((1.162,y,F+2.224),(.168,4.14,.067),AL)
    box((1.158,y,F+2.183),(.118,4.061,.018),BULB)
    for s in (-1,1):
        yy=y+s*2.034
        box((.394,yy,F+1.612),(1.284,.13,1.245),TIN)
        box((1.048,yy,F+1.66),(.137,.116,3.241),FRAME)
        # The other end faces the solid arcade return, 9–15 cm away.
        if s==(-1 if wifi else 1):
            board((-.597 if wifi else -.72),y+2.119*s,2.637,2.417,.595,key,(0,s))
            board(-.58,y+2.12*s,1.711,.506,.758,
                  'card2' if wifi else 'card1',(0,s),2 if wifi else 1)
    for i in range(4):
        yy=y-1.5+i
        box((1.021,yy,F+1.612),(.017,.956,1.107),PANE)
        box((1.021,yy,F+1.054),(.027,.968,.012),FRAME)
        box((1.071,yy,F+.57),(.045,.973,.731),'metal:cfcfc9')
        face(1.099,yy,.79,.965,.069,accent)
        if i==(0 if wifi else 3):
            box((.691,yy,F+1.081),(.431,.352,.039),DARK)
            box((.694,yy,F+1.233),(.083,.121,.283),FRAME)
            box((.767,yy,F+1.465),(.151,.791,.486),FRAME)
            panel((.85,yy,F+1.465),.735,.426,RIGHT,'st_counter',int(not wifi))
        elif i==(1 if wifi else 0):
            literature(1.539,yy,1.045,RIGHT,
                       (('WiFi',None,'KIX'),) if wifi else (('Bags','KIX',None),))
        elif i==2:
            box((.753,yy+.187,F+1.067),(.353,.574,.039),FRAME)
            box((.769,yy+.187,F+1.504),(.129,.568,.842),AL)
            panel((.839,yy+.187,F+1.504),.544,.804,RIGHT,'st_card2' if wifi else 'st_card1',2 if wifi else 1)
        if i!=3:
            box((1.014,yy+.5,F+1.61),(.084,.057,1.193),AL)
    box((.348,y,F+1.01),(1.336,4.015,.076),'b4bdbf')
    box((1.34,y,F+1),(1.11,4.12,.083),'metal:545957')
    # Sleeves of pocket routers / the handles and ribs of stored carry-ons.
    for h in (1.075,1.617):
        box((.02,y,F+h),(.519,3.978,.043),FRAME)
        for i in range(12):
            yy=y-1.764+i*.321
            color=('586b7c','927561','434955','858476','35445a')[(i+int(h*6))%5]
            if (i+int(h*10))%7==0:
                continue
            if wifi:
                box((.003,yy,F+h+.185),(.178,.271,.325),'e8ebe5')
                face(.098,yy,h+.248,.267,.112,accent)
                face(.098,yy,h+.118,.162,.087,FRAME)
            else:
                box((.028,yy,F+h+.201),(.299,.287,.364),color)
                for d in (-.081,0,.081):
                    face(.183,yy+d,h+.201,.009,.299,'metal:888580')
                box((.033,yy,F+h+.401),(.074,.143,.046),DARK)


def station_clock():
    x,y,z=3.58,-77.36,F+3.49
    tube((x,y,z+.402),(x,y,F+5.301),.037,AL)
    tube((x,y,F+5.189),(x,y,F+5.287),.09,FRAME,12)
    tube((x,y-.111,z),(x,y+.111,z),.455,'metal:46484a',40)
    for side in (-1,1):
        def center(h):
            return (x,y+side*h,z)
        tube(center(.098),center(.127),.459,'metal:939995',40)
        tube(center(.122),center(.137),.443,'1c2127',40)
        tube(center(.134),center(.14),.412,'light:d6d1bf',40)
        # Clock on the station side follows the 14:22 JST departure snapshot.
        for i in range(60):
            a=i*pi/30
            def mark(r,w):
                return (x-side*(r*sin(a)+w*cos(a)),y+.145*side,z+r*cos(a)-w*sin(a))
            r,w=(.307,.012) if i%5==0 else (.355,.004)
            quad(mark(r,-w),mark(r,w),mark(.383,w),mark(.383,-w),DARK)
        hour,minute=kit.clock_hands()
        for d,w,r,a in ((.1545,.015,.217,hour),(.1705,.011,.309,minute)):
            dx,dz=r*sin(a),r*cos(a)
            beam(center(d),(x-dx*side,y+d*side,z+dz),w,.029,DARK)
        beam((x+.086*side,y+.183*side,z+.047),(x-.31*side,y+.183*side,z-.151),
             .007,.008,'ac3636')
        tube(center(.139),center(.19),.032,DARK,10)


def ticketing_hall():
    # Airport Review 90 (1994), rail facilities p.69: 15 m public axis.
    # Preserve the dimensions of the fitted ticket banks and move each row
    # bodily, with its own counters, to opposite sides of the wider aisle.
    def place(dx,dy=GATE_SHIFT):
        # Office and gate modules have their own measured pitch. Translate
        # an entire run as a unit with its housing, decals and fittings.
        kit.cur.v=[(x+dx,y+dy,z) for x,y,z in kit.cur.v]

    batch('station.shell',650)
    length=FRONT-REAR
    box((-6,MID,F-.43),(66,length,.86),TILE)
    box((-6,MID,F-4.04),(65.8,length-.4,7.12),'wall:b8c3c7')
    box((-38.85,MID,F+2.64),(.3,length-.2,5.28),'wall:cdcfcf')
    box((26.88,MID,F+2.64),(.216,length-.1,5.265),'wall:eeece6')
    for y,opening in ((FRONT,15.5),(REAR,11.2)):
        for lo,hi in ((-39,-opening/2),(opening/2,27)):
            width=hi-lo
            if y==FRONT:
                # Opaque service returns behind the two sides of the porch.
                box(((lo+hi)*.5,y-.039,F+3.505),(width,.078,7.01),'wall:CFCECA')
                n=round(width/2.24)
                for k in range(1,n):
                    box((lo+width*k/n,y+.003,F+3.54),(.017,.008,6.93),'7A7E7E')
                for h in (1.03,2.22,3.41,4.60,5.79):
                    box(((lo+hi)*.5,y+.005,F+h),(width-.016,.009,.016),'7A7E7E')
            else:
                quad((lo,y,F+.036),(hi,y,F+.036),(hi,y,F+5.24),(lo,y,F+5.24),PANE)
                for k in range(round(width/1.5)+1):
                    xx=lo+width*k/round(width/1.5)
                    box((xx,y,F+2.64),(.091,.18,5.28),FRAME)
                for h in (.13,1.05,3.28,5.1):
                    box(((lo+hi)/2,y,F+h),(width-.034,.13,.072),FRAME)
    # The bridge has its own three-part canopy fascia just outside the
    # concourse. Leave the view over it to the two hotel wings open.
    # The bright clerestory and dark suspended ceiling are visible all the
    # way to the white station brow. Widths inferred from Nankai Chronicle.
    import forecourt
    forecourt.lightwell()
    batch('station.interior',140)
    for y in (MID+24.6,MID+16.7,MID+.3,MID-16.4,MID-24.75):
        for x in (-33.55,-25.15,-16.75,-8.49,8.58,16.98):
            pillar(x,y)
    walk(-7.5,REAR+.28,7.5,FRONT,F)
    for side in (-1,1):
        for distance in (5.01,6.71,10.63,18.56,24.3):
            for i in range(26):
                ceiling_lamp(side*distance,REAR+1.2+i*2.4)
        x=side*6.38
        box((x,MID,F+.002),(.48,length-.04,.004),'floor:a9aaa4')
        for i in range(24):
            tube((side*4.63,REAR+1.3+i*2.6,F+5.239),
                 (side*4.63,REAR+1.3+i*2.6,F+5.277),.067,'metal:686d6d')
    batch('station.paid',122)
    box((-19.62,-95.96,F+1.65),(37,.25,3.3),'wall:d3d4cc')
    paid_side_panels()
    for y in (-89.35,-103.73):
        board(-6.6,y,3.51,3.12,.8,'notice',RIGHT)
        for dy in (-1.14,1.14):
            tube((-6.6,y+dy,F+3.89),(-6.6,y+dy,F+5.34),.024,AL)
        # Descending platform entrances behind the ticket barrier, with the
        # telltale rounded ends of the handrails. No public walk surface here.
        box((-17.65,y,F+.019),(12.66,3.78,.039),'27323d')
        for d in (-1,1):
            yy=y+1.97*d
            box((-17.64,yy,F+.605),(12.78,.068,1.195),PANE)
            for j in range(9):
                box((-24+j*1.6,yy,F+.585),(.067,.077,1.17),AL)
            tube((-24,yy,F+1.2),(-11.27,yy,F+1.2),.05,FRAME)
        for dy in (-1.34,0,1.34):
            box((-11.73,y+dy,F+.44),(1.16,.163,.86),AL)
            tube((-12.17,y+dy,F+.88),(-11.2,y+dy,F+.88),.066,DARK)
            tube((-11.2,y+dy,F+.66),(-11.2,y+dy,F+.89),.066,DARK)
        box((-30.222,y,F+1.932),(.681,8.149,3.864),'wall:cbc9c0')
        box((-29.848,y,F+.097),(.137,8.198,.218),FRAME)
        board(-29.84,y,1.98,7.97,3.2,'journey',RIGHT,0 if y>-96 else 1)
        # Platform-side seating, blue and magenta to echo the track colors.
        for k in range(5):
            yy=y-4.93
            x=-10.6-1.07*k
            box((x,yy,F+.43),(.95,.61,.12),'657a8d')
            box((x,yy-.25,F+.75),(.926,.099,.563),'526e85')
            box((x,yy,F+.201),(.17,.42,.4),FRAME)
    for y in (REAR-GATE_SHIFT+.18,FRONT-GATE_SHIFT-.15):
        for x in (-27,-13.8,-3.9):
            box((x,y,F+.571),(5.96,.19,1.098),AL)
    place(-8.54)
    batch('station.guidance',135)
    # Leave the branches open at the crossing of the two tactile paths.
    # The tactile guide turns at the rear, ahead of the two moving walks.
    tactile(-2.16,MID+.68,length-1.36)
    for y in (MID+8.97,MID-6.51):
        tactile(-4.9075,y,5.185,True)
        tactile(2.7475,y,9.505,True)
        box((-2.16,y,F+.014),(.55,.55,.009),'f8c23e')
        for i in range(-3,4):
            for j in range(-3,4):
                tube((-2.16+i*.074,y+j*.074,F+.018),
                     (-2.16+i*.074,y+j*.074,F+.024),.016,'ffdc66',6)
    for jr,y in ((False,-88.5),(True,-102.9)):
        batch('station.gates.'+('jr' if jr else 'nankai'),165)
        capsule(y,jr)
        for index in range(9):
            yy=y-4.47+index*1.08
            if not jr and index==3:cash_machine(yy)
            else:gate(yy,jr,index)
        timetable(-3.422,y+(-.48 if jr else 1.25),jr)
        for d in (-1,1):
            gateline_booth(y+5.81*d,jr,d>0)
        place(-8.54)
        y+=GATE_SHIFT
        block(-7.50,y-5.30,-7.42,y+5.30,F)
    kit.world['stationPlan']={
        'gateX':-7.42,'gateY':[-102.9+GATE_SHIFT,-88.5+GATE_SHIFT],
        'ticketX':7.33,'ticketY':[-99.23+GATE_SHIFT,-91.4+GATE_SHIFT],
        'eave':BROW,'entrance':JOIN,'public':(REAR,FRONT),
    }
    batch('station.service',145)
    office(-84.79,'desk')
    machine_bank(-91.4,False)
    office(-105.8,'jrdesk')
    office(-111.7,'info')
    machine_bank(-99.23,True)
    place(-6.)
    for y in (-91.4,-105.8,-111.7):
        y+=GATE_SHIFT
        block(7.33,y-2.8,7.50,y+2.8,F)
    for y in (-84.79,-99.23):
        y+=GATE_SHIFT
        block(7.245,y-3.62,7.5,y+3.62,F)
    batch('station.service.left',115)
    for y,key in ((-112.8,'locker'),(-78.43,'wifi')):
        service_booth(y,key)
        y+=GATE_SHIFT
        block(-7.50,y-2.1,-6.62,y+2.1,F)
    place(-8.54)
    batch('station.arcade',138)
    # Service returns beyond the paid zone. Keep the full 15 m clear
    # through the fore and aft margins, terminating the long island faces.
    for side in (-1,1):
        for lo,hi in ((REAR+.15,MID-19.06),(MID+19.89,FRONT-.15)):
            x=side*8.12
            y=(lo+hi)/2
            l=hi-lo
            box((x,y,F+2.62),(1.134,l,5.24),'wall:cacdc9')
            box((x-side*.567,y,F+.13),(.057,l-.042,.26),AL)
            for i in range(5):
                t=lo+l*(i+.5)/5
                if i==2 and hi<MID:
                    box((x-side*.579,t,F+1.288),(.092,1.731,2.56),FRAME)
                    for k in (-1,1):
                        box((x-side*.64,t+k*.421,F+1.266),(.053,.823,2.503),AL)
                        box((x-side*.672,t+k*.421,F+1.824),(.021,.597,.752),'36454a')
                        tube((x-side*.714,t+k*.119,F+.919),(x-side*.714,t+k*.119,F+1.35),.022,TIN)
                else:
                    box((x-side*.572,t,F+1.634),(.038,l/5-.014,2.753),'wall:d3d5d2')
                    box((x-side*.576,t,F+3.485),(.046,l/5-.019,.9),'metal:b9beba')
                    for k in range(5):
                        box((x-side*.61,t,F+3.139+k*.157),(.04,l/5-.04,.031),'metal:858986')
            for h in (3.008,3.94):
                box((x-side*.572,y,F+h),(.119,l-.031,.066),TIN)
    batch('station.service.entry',140)
    wayfinding_blade(-77.36,3.67,5.20,.99,1.87,5.275,'hotel',x=0.)
    station_clock()
    place(0,FRONT_SHIFT)
    # Fixed sidelights only. aeroplaza_bridge continues the floor at REAR.
    for x in (-6.67,6.67):
        block(x-1.09,REAR+.28,x+1.09,REAR+.49,F)


def garden():
    """Distinct planting beds on either side of the bus platform.

    The D/E canopies, seats, stairs, bridge columns and bus mirrors need
    the full y = -40...-44 m strip. Keep the low hedge between the lamp
    line and the T1 kerb, leaving the transfer to the island open.
    """
    from underpass import BUS_BEDS, BUS_TREES, SOIL
    from streetside import crown
    batch('station.garden',190)
    groups={}
    def tree(x,y,h,variant,compact=False,base=G+.475):
        sz=.667 if compact else 1.
        tube((x,y,base),(x,y,G+h-2.38*sz),.116 if compact else .134,
             '564e41',7,caps=(False,True))
        groups.setdefault((variant,compact),[]).append((x,y,G+h))

    for a,b,y,r in BUS_BEDS:
        box(((a+b)*.5,y,G+.384),(b-a,2*r,.168),'a8ada4',caps=(False,True))
        box(((a+b)*.5,y,(G+.468+SOIL)*.5),(b-a-.214,2*r-.211,SOIL-G-.468),
            '625a48',caps=(False,True))
    # Compact crowns by the canopies stay inside the daylight opening.
    for x,y,h,variant in BUS_TREES:
        tree(x,y,h,variant,y>-40.,SOIL)

    # The far side is visible behind the railway, below the hotel forecourt.
    y=-171.2
    for lo,hi in ((-95,-71),(-60,-5),(5,60),(71,95)):
        box(((lo+hi)/2,y,G+.2375),(hi-lo,3.63,.475),'a6aca1',caps=(False,True))
    for x,h,variant in ((-92.130,5.418,3),(-48.058,5.952,0),(-37.082,6.006,1),
                         (-26.826,5.808,2),(17.802,6.419,2),(41.323,5.266,3),
                         (52.186,5.537,0)):
        tree(x,y,h,variant)

    for (variant,compact),roots in groups.items():
        for layer,far in enumerate((190,74)):
            places=roots
            key='station.garden.%d.%d'%(variant,layer)+('.kerb' if compact else '')
            batch(key,far)
            first=places[0]
            crown(first,variant,layer)
            if compact:
                a,b,c=first
                kit.cur.v=[(a+.686*(x-a),b+.279*(y-b),c+.667*(z-c))
                           for x,y,z in kit.cur.v]
            for p in places[1:]:
                duplicate(key,tuple(a-b for a,b in zip(p,first)),far)


def approach_road():
    """Cast asphalt with distinct passes of the paver and paired wheel tracks.

    Replace the single long upper face with adjoining strips. Lines, drain
    inserts and road joints remain above the unbroken original 0.30 m datum.
    """
    y0,y1=-70.379,-37.5
    edge=[y0,-69.96,-66.22,-62.48,-58.74,-55.74,-51.26,-47.52,-43.78,-40.04,y1]
    asphalt=('515758','595f60','565c5e','575d5e','545a5c',
             '555c5e','595f60','55595c','54595a','515759')
    for i,(a,b) in enumerate(zip(edge,edge[1:])):
        c=(a+b)*.5
        z=.3
        if 0<i<9:
            delta={4:-.145,5:.145}.get(i,0.)
            points=(a,c-.986+delta,c-.58+delta,c+.622+delta,c+1.006+delta,b)
            for j,(u,v) in enumerate(zip(points,points[1:])):
                road_paint(0,(u+v)*.5,635,v-u,z,asphalt[i] if j%2==0 else '545a5b')
        else:
            road_paint(0,c,635,b-a,z,asphalt[i])
    for y in (y0,y1):
        road_panel(0,y,.15,635,.3,'5b6263')


def vehicles():
    """Road traffic and taxi queue. The parking row follows underpass.bays()."""
    import roadstock
    roadstock.vehicles()


def road_paint(x,y,w,h,z,mat):
    """A single surface for flush stripes, joints and drain inserts."""
    u,v=w*.5,h*.5
    quad((x-u,y-v,G+z),(x+u,y-v,G+z),(x+u,y+v,G+z),(x-u,y+v,G+z),mat)


def roadside():
    """Public-facing kerbs, maintenance covers and turning-side sidewalk."""
    # The guardrail itself belongs to island._median and is offset from
    # the road axis. Keep a bordered no-drive strip either side of that kerb.
    for s in (-1,1):
        road_paint(0,-55.74+s*.512,284.92,.118,.329,'d4d1be')
        # The two edges stop at their respective planted strips.
        edge=-55+s*14.96
        ends=((CX-217.5,BUS_LINK-1.387),(BUS_LINK+1.387,CX+217.5)) if s==1 else ((CX-217.5,CX+217.5),)
        for a,b in ends:
            x=(a+b)*.5
            box((x,edge+s*.274,G+.3795),(b-a,.258,.159),'afb3af',caps=(False,True))
            road_paint(x,edge+s*.102,b-a,.07,.332,'475254')
        for j in range(-8,9):
            if s>0 and -3<=j<=2:continue  # below the continuous bus platform
            x=CX+j*12.04
            road_paint(x,edge-s*.257,.849,.378,.339,'495251')
            for i in range(-3,4):
                road_paint(x+i*.107,edge-s*.257,.039,.321,.356,'89918c')
            if (j+s)%3==0:
                road_paint(x+(2.58 if s>0 and j==-4 else 3.02),edge-s*1.12,.767,.663,.322,'636766')
                road_paint(x+(2.58 if s>0 and j==-4 else 3.02),edge-s*1.12,.692,.589,.341,'79807b')
    # At D/E the outer kerb steps out one lane. The landing is above the
    # carriageway, the painted lines stop underneath the kerb projection.
    box((0,-68.474,G+.393),(61.785,3.884,.274),'wall:adb0ad')
    for s in (-1,1):
        box((0,-68.474+1.864*s,G+.527),(61.796,.145,.012),'wall:c8c7bf')
        for i in range(10):
            road_paint((3.02+i*3.036)*s,-68.474,.018,3.576,.534,'88908f')
    # Expansion seals on the asphalt surface, with a subtle seam at lane joins.
    for j in (-3,-1,1,2,3):  # underpass owns the seam interrupted by piers
        road_paint(CX,-55+j*3.74,391,.033,.312,'60686c')
    for k in (-4,-3,-2,-1,1,2,3,4):
        x=CX+24.1*k
        end=-42.53 if k==3 else -43.76 if k in (-1,1) else -40.1
        road_paint(x,(end-69.9)*.5,.045,end+69.9,.315,'535c61')
    # Paving reaches the concourse edge; the planted verge has its own model.
    # Close the verge between the road and the slope. The old end
    # faces left one metre of open ground next to the transfer.
    box((CX,-35.8735,G+.2245),(398,3.253,.449),'adb0ab',caps=(False,True))
    box((CX,-35.326,G+.457),(395,.119,.016),'767e7c',caps=(False,True))
    for k in range(-33,34):
        if abs(CX+k*4.68-BUS_LINK)>.25:
            road_paint(CX+k*4.68,-36.408,.046,1.951,.456,'828a88')
    # Two shielded delineators with a clear pedestrian gap.
    for a,b in ((CX-6.475,BUS_LINK-1.387),(BUS_LINK+1.387,CX+6.475)):
        box(((a+b)*.5,-39.42,G+.42875),(b-a,1.045,.2575),'939a99',caps=(False,True))
    for d in (-1,1):
        u=CX+d*6.04
        box((u,-39.42,G+.84825),(.22,.249,.5815),'c97837',caps=(False,True))
        box((u,-39.42,G+.974),(.24,.265,.092),'e7dfca')


def road_panel(x,y,h,w,d,finish):
    """Recess or folded sheet facing the terminal. Heights are above site datum."""
    l,r=x-w*.5,x+w*.5
    b,t=G+h-d*.5,G+h+d*.5
    quad((l,y,b),(l,y,t),(r,y,t),(r,y,b),finish)


def parked_profile(point,u,level,variant,*,parking_xs=()):
    """Recessed car behind a sill. Each bay shares the structural pitch."""
    from roadstock_park import garage_car
    garage_car(point,u,level,variant,parking_xs)


# P1 is south (+X), P2 north. Airport parking guide: the garage third
# floor meets T1's 2F walks. Storey pitch is inferred from this constraint.
# https://www.kansai-airport.or.jp/access/parking/disabled
PARK_STEP=(F-G-.30)/2
PARK_TOP=.30+5*PARK_STEP


def garage_bay(x,variant,*,parking_xs=()):
    """Nearest T1-facing reveals. Long-range slab edges belong to garages()."""
    def point(u,d,h):return (x+u,FRONT-d,G+h)
    tube(point(-4.,2.41,.30),point(-4.,2.41,PARK_STEP),.251,'929a9b',8)
    for i in range(5):
        z=.30+i*PARK_STEP
        for u in (-3.66,0.,3.66):
            box(point(u,.14,z+1.58),(.066,.117,1.36),'748089')
        box(point(0,.235,z+1.044),(7.97,.077,.086),'metal:7f8b92')
        box(point(0,.342,z+2.671),(7.97,.138,.148),'65727b')
        for j in (-1,0,1):
            if (i*3+j+variant*2)%5 not in (0,variant+1):
                parked_profile(point,2.528*j,z,i+j*3+variant,parking_xs=parking_xs)


def _garage_skin(a,b,depth):
    """Fast elevation with actual shadow gaps and a darker second plane."""
    vx,vy=b[0]-a[0],b[1]-a[1]
    length=(vx*vx+vy*vy)**.5
    def p(k,d,h):return a[0]+vx*k-vy*d/length,a[1]+vy*k+vx*d/length,G+h
    def strip(d,f,t,c):
        quad(p(0,d,f),p(1,d,f),p(1,d,t),p(0,d,t),c)
    strip(depth,.14,PARK_TOP-.16,'39474f')
    strip(0,.015,.395,'808d92')
    for i in range(1,6):
        h=.30+i*PARK_STEP
        strip(.012,h-.712,h-.392,'52636D')
        strip(0,h-.392,h+.558,'c3c9c9')
        strip(.017,h+.558,h+.713,'8c989d')
        strip(.006,h+.713,h+.891,'c8cecd')
        quad(p(0,0,h+.891),p(1,0,h+.891),p(1,depth,h+.891),p(0,depth,h+.891),'78848a')
        quad(p(0,0,h-.712),p(0,depth,h-.712),p(1,depth,h-.712),p(1,0,h-.712),'647277')


def _garage_mouth(side,inner):
    """Glazed 3F vestibule behind the existing stopped walk at A or H."""
    face=FRONT-.077
    def rect(u,d,h,w,t,r,c):
        box((side*u,face-d,F+h),(w,t,r),c)
    # Behind the glass is a deep vestibule and an L-shaped
    # recessed service wall. No navigable surface beyond the terminal deck.
    w=129.6-inner
    rect((inner+129.6)*.5,1.78,1.446,w-.111,.15,2.912,'354854')
    rect((inner+129.6)*.5,.943,-.044,w-.084,1.591,.088,TILE)
    rect((inner+129.6)*.5,.804,2.768,w-.067,1.56,.244,'c5cccf')
    for u in (inner+.27,104.01,108.84,113.67,118.5,126.26,129.32):
        rect(u,.193,1.356,.373,.34,2.71,'b5bec1')
    for i in range(4):
        u=101.595+i*4.83
        rect(u,.436,1.389,4.522,.365,2.662,'778a91' if i in (0,2) else '99a6aa')
        rect(u,.213,.152,4.51,.13,.289,'606e74')
        for k in range(-3,4):
            rect(u+k*.581,.231,1.49,.031,.057,2.185,'52636a')
    for c in (127.756,119.489,125.311):
        width=2.546 if c>126 else 1.665
        rect(c,.202,1.351,width,.147,2.47,'495F6A')
        rect(c,.109,1.422,width-.124,.025,1.669,'678391')
        rect(c,.069,1.352,width-.072,.037,.093,'E5E4D7')
    for d in (-1,1):
        u=122.4+d*1.032
        rect(u,.21,1.225,2.039,.117,2.414,'3b5564')
        rect(u,.133,1.232,1.913,.028,2.239,'glass:6D93A4')
        for h,wid in ((.138,.17),(1.29,.089),(2.348,.097)):
            rect(u,.073,h,2.021,.087,wid,AL)
        for e in (-1,1):
            rect(u+e*.987,.101,1.234,.067,.165,2.421,TIN)
        rect(u,.034,1.29,.611,.03,.087,'39596C')
    rect(122.4,.101,2.52,4.228,.16,.156,FRAME)
    rect(122.4,.023,2.51,1.351,.058,.042,'light:ebeee9')


def garages():
    """P1/P2 roof outline after 地理院地図 Vector and the paired spiral
    cores in 国土地理院 全国最新写真, Jan–Mar 2022. Edges are approximate.
    https://maps.gsi.go.jp/development/vt.html
    https://maps.gsi.go.jp/xyz/seamlessphoto_spec/11/1793/815.geojson
    """
    inner,outer=PARKING_AXIS-96.5,PARKING_AXIS+96.5
    assert 99.<inner<99.6
    for s in (-1,1):
        name='station.road.garage.'+('P1' if s>0 else 'P2')
        batch(name,1620)
        high=G+PARK_TOP
        def top(x0,x1,y0,y1):
            a,b=sorted((x0*s,x1*s))
            quad((a,y0,high),(b,y0,high),(b,y1,high),(a,y1,high),'c2c8c9')
        def outer_wall(x0,y0,x1,y1,depth=1.1):
            a,b=(x0*s,y0),(x1*s,y1)
            _garage_skin(a,b,depth) if s==1 else _garage_skin(b,a,depth)
        # Top is partitioned to leave two genuine circular wells. The
        # corner facing the loop is an exposed half-cylinder on the outside.
        top(inner,258.,-149.,FRONT)
        top(inner+35.,outer,-184.,-149.)
        top(258.,outer,-149.,-131.)
        top(258.,273.5,-131.,-130.)
        top(258.,273.5,-99.,FRONT)
        outer_wall(outer,-184.,outer,-131.)
        outer_wall(outer,-131.,273.5,-131.)
        outer_wall(273.5,-131.,273.5,-129.)
        outer_wall(273.5,-100.,273.5,FRONT)
        outer_wall(273.5,FRONT-.06,129.6,FRONT-.06,4.81)
        outer_wall(inner,FRONT-.06,inner,-184.)
        outer_wall(inner,-184.,outer,-184.)
        # Match the front of the public link without closing its visible entry.
        for u in (inner+.029,129.571):
            box((s*(u+(.056 if u<100. else -.056)),FRONT-1.,G+8.735),
                (.112,1.92,17.17),'849197')
        for z0,z1,d,c in ((.061,7.025,.294,'717F84'),(7.025,7.149,.075,'a5aeb0'),
                          (9.802,10.6,.121,'B2BBB9'),(10.6,PARK_TOP+.89,.093,'BFC9CC')):
            box((s*(inner+129.6)*.5,FRONT-d-.02,G+(z0+z1)*.5),
                (129.6-inner-.042,2*d,z1-z0),c,caps=(z0 not in (7.025,10.6),True))
        for n in range(2):
            y=FRONT-.013
            for i in range(6):
                u=inner+2.56+i*5.05
                dx=2.334*s
                quad((s*(u-dx),y,G+11.03+n*PARK_STEP),
                     (s*(u-dx),y,G+13.24+n*PARK_STEP),
                     (s*(u+dx),y,G+13.24+n*PARK_STEP),
                     (s*(u+dx),y,G+11.03+n*PARK_STEP),'465760')
        _garage_mouth(s,inner)
        # Eight metre bays in front. These remain independent of the
        # distant mass so parked car noses are never drawn at island scale.
        rng=Random(117+s)
        slots=[rng.randrange(4)for _ in range(18)]
        for v in sorted(set(slots)):
            bay=name+'.bay'+str(v)
            xs=[s*(133.6+8*j) for j,i in enumerate(slots) if i==v]
            batch(bay,292)
            garage_bay(xs[0],v,parking_xs=xs)
            for x in xs[1:]:
                duplicate(bay,(x-xs[0],0.,0.),292)


def bus_shelter(x):
    """One island canopy between two rows of half-bay T frames.

    The light rails and rooflight use Kan_152 as a construction reference.
    The glass is a single exposed face. No translucent boxes or extra skin.
    """
    y=-41.873
    for side in (-1,1):
        u=x+side*3.6
        tube((u,y+.611,G+1.042),(u,y+.611,G+3.444),.113,AL,10,caps=(False,False))
        tube((u,y+.611,G+.537),(u,y+.611,G+.963),.183,'metal:697779',10,caps=(False,True))
        tube((u,y+.611,G+.963),(u,y+.611,G+1.042),.149,TIN,10,caps=(False,True))
        for d in (-1,1):
            beam((u,y+.61,G+2.984),(u,y+.605+d*.778,G+3.57),.081,.089,TIN)
        box((u,y,G+3.572),(.169,3.142,.193),'metal:808f93')
        box((u,y,G+3.475),(.255,3.156,.062),TIN)
        box((u,y-.831,G+3.481),(4.221,.148,.101),FRAME)
        box((u,y-.831,G+3.424),(4.129,.117,.03),'cacdc3')
        # Aluminium edging, gutters and the pitched opaque roof flanks.
        def pt(i,d,h):
            return x+i*7.2,y+side*d,G+h
        quad(pt(-side,.41,3.843),pt(side,.41,3.843),
             pt(side,1.524,3.731),pt(-side,1.524,3.731),'roof:9ba8ab')
        box((x,y+side*1.511,G+3.653),(14.438,.112,.219),'metal:bcc4c1')
        box((x,y+side*1.55,G+3.562),(14.445,.079,.063),FRAME)
        box((x,y+side*.408,G+3.78),(14.392,.115,.228),AL)
        box((x+side*7.188,y,G+3.649),(.112,3.112,.164),AL)
    quad((x-7.162,y-.405,G+3.837),(x+7.162,y-.405,G+3.837),
         (x+7.162,y+.405,G+3.837),(x-7.162,y+.405,G+3.837),PANE)
    for j in range(-6,7):
        u=x+1.188*j
        box((u,y,G+3.829),(.068,.872,.067),TIN)
        for d in (-1,1):
            beam((u,y+d*.422,G+3.846),(u,y+d*1.493,G+3.747),.052,.073,AL)
    # A screen-printed flag beneath the eave. Leave both ends free of
    # guessed stop numbers. Passengers and the roadway see upright lettering.
    for dx in (-.851,.851):
        box((x+dx,y-1.197,G+3.571),(.058,.068,.394),AL)
    box((x,y-1.197,G+3.142),(2.696,.092,.494),FRAME)
    box((x,y-1.197,G+3.142),(2.668,.106,.472),AL)
    for d in (-1,1):
        panel((x,y-1.197+d*.059,G+3.142),2.623,.433,(0,d),'st_slot',7)
    # Waiting seats face the front (door) side of the stopped coach.
    for side in (-1,1):
        u=x+1.492*side
        box((u,y+.796,G+.946),(2.609,.365,.092),'38545a')
        for j in range(4):
            xx=u+(j-1.5)*.633
            box((xx,y+.716,G+1.026),(.602,.464,.084),'60777c')
            box((xx,y+.957,G+1.238),(.604,.084,.368),'4b676f')
            if j in (0,3):
                box((xx,y+.771,G+.7185),(.112,.359,.363),FRAME,caps=(False,False))
        for j in (-2,0,2):
            xx=u+.633*j
            tube((xx,y+.629,G+.961),(xx,y+.629,G+1.19),.026,AL,6)
            tube((xx,y+.621,G+1.19),(xx,y+.955,G+1.19),.026,AL,6)


def boarding_kerb():
    """T1 1F has a bus strip ahead of taxis in ANA's arrivals plan.

    Use the present outer shoulder as the accessible island. Its connection
    passes between the two deck piers, clear of the fixed planting beds.
    Vehicles, seating and the kerb are scenery below the 2F walk surface.
    """
    y=-41.894
    # One chamfered edge and a non-reflecting paving field, with shallow
    # contrast at the drainage line. All offsets in metres above ground.
    ring=[(-37.778,-42.971),(-36.85,-43.53),(36.85,-43.53),(37.778,-42.971),
          (37.778,-40.868),(36.851,-40.271),(-36.851,-40.271),(-37.778,-40.868)]
    for i,(a,b) in enumerate(ring):
        u,v=ring[i-1]
        quad((u,v,G+.30),(a,b,G+.30),(a,b,G+.537),(u,v,G+.537),'868e8c')
        tri((u,v,G+.537),(a,b,G+.537),(0,y,G+.537),'939996')
    road_paint(0,-43.434,73.61,.171,.546,'c1c3b9')
    road_paint(0,-40.366,73.638,.162,.546,'b1b6b2')
    road_paint(0,-42.892,72.416,.257,.547,'c4963c')
    for i in range(-25,26):
        u=i*1.443
        if abs(u-BUS_LINK)>.19 and abs(abs(u)-7.8)>.68 and abs(abs(u)-28.)>7.24:
            road_paint(u,-41.628,.033,2.193,.547,'6b7474')
    for d in (-1,1):
        x=d*28
        road_paint(x+5.222,-42.574,1.106,.326,.551,'cb9f46')
        road_paint(x,-43.605,15.116,.064,.327,'353d41')
        for i in (-1,1):
            u=x+i*6.899
            road_paint(u,-45.744,.142,3.075,.353,'cccab8')
            road_paint(u-.287*i,-47.236,.59,.111,.359,'d9d6c7')
        # Short angled hatching on the taper, outside the mirror envelope.
        for i in range(9):
            u=d*(37.951+i*.892)
            span=2.867-.292*i
            a=-40.276
            quad((u,a,G+.364),(u+d*.134,a,G+.364),
                 (u+d*(.134+.53*span),a-span,G+.364),(u+d*.53*span,a-span,G+.364),
                 'b4b8b3')
        # Guard rails stop at the two entry gaps. No obstacles at coach doors.
        for u in (d*35.15,d*19.19,d*15.86,d*12.53):
            if d>0 and u<14.:continue
            for h in (.983,1.468):
                box((u,-40.506,G+h),(3.128,.067,.084),AL)
            for offset in (-1.521,1.521):
                box((u+offset,-40.506,G+1.02125),(.079,.088,.9685),FRAME,caps=(False,True))
    # The path clears the round column and matches the raised terminal
    # walkway exactly. A flat strip over the old crossing overlapped the
    # column and left both kerbs poking across the direction of travel.
    a,b=BUS_LINK-1.387,BUS_LINK+1.387
    u,v=-40.271,-37.5
    def level(x,y,dz=0.):
        return (x,y,G+.537+(.449-.537)*(y-u)/(v-u)+dz)
    quad(level(a,u),level(b,u),level(b,v),level(a,v),'a6a9a1')
    for x in (a,b):
        feet=(x,u,G+.30),(x,v,G+.30),level(x,v),level(x,u)
        quad(*(feet if x==b else feet[::-1]),'888f90')
    l,r=BUS_LINK-.155,BUS_LINK+.155
    quad(level(l,u,.013),level(r,u,.013),level(r,v,.013),level(l,v,.013),'c49942')
    road_paint(BUS_LINK,-41.49,.31,2.438,.55,'c49942')
    road_paint(BUS_LINK,-36.449,.31,2.102,.462,'c49942')

    # A run of snap-on steel bumpers along the island. Wet channel below.
    for i in range(-7,8):
        u=i*4.83
        box((u,-43.537,G+.391),(1.271,.073,.124),'444849')
        for d in (-1,1):
            road_paint(u+d*.527,-43.563,.12,.062,.462,'c5ae68')


def kerbside():
    # Retain the two glazed roofs and station atlas faces. curb_paving
    # carries the shared 1F frontage, graded kerbs and crossing paint.
    batch('station.road.shelter',152)
    bus_shelter(28)
    duplicate('station.road.shelter',(-56,0,0),152)


def streets():
    batch('station.roads',1060)
    for y,width in ((-55,35),(-195,20)):
        if y==-55:
            approach_road()
            continue
        box((0,y,G+.15),(635,width,.3),'666b6d')
        for k in range(-int(width/8),int(width/8)+1):
            if k==0:continue
            yy=y+3.74*k
            if abs(k)==int(width/8):
                road_paint(0,yy,630,.157,.337,'d8dac8')
            else:
                for n in range(-21,22):
                    road_paint(n*12.062,yy,5.92,.153,.336,'d7d9d0')
    for x in range(-205,206,24):
        if abs(x)<150.:
            continue
        for y in (-39.766,-70.236):
            tube((x,y,G),(x,y,G+8.165),.087,AL)
            if abs(x-CX)<115:
                tube((x,y,G+.322),(x,y,G+1.037),.149,FRAME,6)
                tube((x,y,G+.913),(x,y,G+1.081),.154,'metal:889499',6)
            beam((x,y,G+8.13),(x+.56,y-.69,G+8.812),.109,.109,AL)
            box((x+.669,y-.808,G+8.809),(.416,.781,.165),AL)
            box((x+.669,y-.808,G+8.724),(.351,.709,.073),'e7e9df')
    garages()
    kerbside()
    garden()
    vehicles()
    import underpass, roadstock
    underpass.build()
    roadstock.parking(underpass.bays())


def _flank_gallery(x):
    """Two narrower, roofed links flanking the central JR / Nankai exit."""
    a,b=REAR-.016,-205.59
    mid,length=(a+b)*.5,a-b
    box((x,mid,F-.321),(5.36,length,.636),'A1ABAC')
    box((x,mid,F+3.31),(5.28,length,.249),'roof:ccd0ce')
    for d in (-1,1):
        u=x+2.486*d
        box((u,mid,F+.609),(.168,length,1.209),'A2ADAE')
        box((u,mid,F+1.272),(.122,length,.078),FRAME)
        box((u,mid,F+3.073),(.244,length-.147,.307),AL)
        for i in range(12):
            y=a-.19-i*(length-.38)/11.
            box((u,y,F+2.026),(.118,.149,1.966),'79888E')
            if i%3==0:
                box((u-d*.718,y,F+3.052),(.667,.331,.114),'d2d3c9')
    box((x,mid,F+3.45),(.323,length-.161,.039),'798689')


def _dome(x,y,rx,ry,base,h,n=36):
    """Separate glazing and gently curved skylight. Thin outer trim shares
    neither a plane with the glazing nor the soffit behind the fascia."""
    def p(i,k=0,r=1.):
        a=2*pi*i/n
        return (x+rx*cos(a)*r,y+ry*sin(a)*r,G+base+k)
    def grid(i,k):
        r=1.-k/5
        return p(i,h*(1.-r*r),r)
    for i in range(n):
        quad(p(i,-base+.16),p(i+1,-base+.16),p(i+1),p(i),'37596c')
        for k in range(4):
            quad(grid(i,k),grid(i+1,k),grid(i+1,k+1),grid(i,k+1),'486d7f')
            if i%2==0:beam(grid(i,k),grid(i,k+1),.133,.131,AL)
        tri(grid(i,4),grid(i+1,4),grid(i,5),'66808E')
        for k in (0,1,2,3,4):
            beam(grid(i,k),grid(i+1,k),.117,.136,TIN)
        if i<n//2:
            beam(p(i,7.12-base,1.005),p(i,0.,1.005),.108,.121,AL)
            for v in (7.18,9.24,11.75,14.15,base-.29):
                q=v-base
                quad(p(i,q,1.006),p(i+1,q,1.006),p(i+1,q+.123,1.006),p(i,q+.123,1.006),AL)
    if rx>10:
        tube(p(0,h-.091,0),p(0,h+.71,0),2.822,TIN,24)


def _hotel_wing(a,b,count,core):
    stone='daddd8'
    pitch=(b-a)/count
    x=(a+b)/2.
    # The seven rows of rooms sit above the public podium. The two cores
    # are brought forward from the panel wall, leaving the centre axis open.
    box((x,-253.61,G+29.91),(b-a,25.22,26.8),'97a5ab')
    for s in (-1,1):
        face=-253.61+12.705*s
        box((x,face,G+28.51),(b-a-.14,.214,23.83),'355970')
        for j in range(8):
            h=17.56+3.23*j
            box((x,face+.376*s,G+h),(b-a+.082,.836,1.112),stone)
        for i in range(count+1):
            u=a+pitch*i
            box((u,face+.455*s,G+28.83),(.722,.823,23.45),stone)
            if i<count:
                box((u+pitch*.5,face+.211*s,G+28.75),(.081,.175,22.68),'899ba3')
        box((x,face+.22*s,G+41.847),(b-a+.141,1.17,2.923),stone)
    box((core,-241.73,G+30.184),(9.711,8.718,27.708),'678FA5')
    for i in range(8):
        box((core,-237.281,G+18.694+3.351*i),(9.835,.224,.186),AL)
    for i in range(-2,3):
        box((core+i*1.789,-237.241,G+29.918),(.109,.235,26.613),'7092A8')
    # Recessed air-conditioning plant on top, below the outer screen.
    for j in range(count//4):
        u=a+8.62+j*15.7
        box((u,-253.38,G+43.844),(12.22,16.69,1.038),'8d9a9f')
        for d in (-1,1):
            tube((u,-253.4+d*4.41,G+44.287),(u,-253.4+d*4.41,G+44.581),
                 2.68,'66767d',10,caps=(False,True))
    for j in range(3):
        u=core+3.23*j-3.13
        tube((u,-243.,G+43.5),(u,-243.,G+45.3+j*1.69),.085,TIN,6)


def aeroplaza():
    """Three concourses and hotel elevation after the operator plan and MHS.
    https://www.nikkokix.com/facility/index.html
    https://www.mhs.co.jp/work/hotel-nikko-kansai/
    North wing is longer. Preserve the sky opening between the two blocks.
    Openings, floor levels and the exact roadside details are estimates.
    """
    batch('station.aeroplaza',1860)
    stone='d9deda'
    # Keep the original rear and north podium. The occupied south bays,
    # forecourt, elliptical main roof and south end are in aeroplaza.py.
    # Split the solid volume itself at the public hall on both floors.
    for a,b,front in ((-123.,-22.33,-215.30),(-22.33,69.5,-235.0)):
        box(((a+b)/2,(front-266.38)/2,G+8.485),(b-a,front+266.38,16.81),'a6b2b5')
        box(((a+b)/2,(front-266.4)/2,G+16.99),(b-a,front+266.40,.19),'metal:bfc8ca')
    box((-72.665,-210.45,F-.29),(100.67,9.70,.58),'9ca7a9')
    for lo,hi in ((-122.96,-78.32),(-66.417,-22.33)):
        w=hi-lo
        count=round(w/7.28)
        pitch=w/count
        x=(lo+hi)*.5
        box((x,-215.282,G+11.91),(w,.299,9.36),'44697A')
        for j in range(count):
            u=lo+(j+.5)*pitch
            box((u-pitch*.5,-214.62,G+8.56),(.733,1.8,16.87),stone)
            box((u,-214.529,G+12.75),(pitch-.76,1.38,.73),'90abb9')
            box((u,-214.345,G+15.75),(pitch-.86,1.765,1.859),stone)
            box((u,-210.8,G+12.22),(.26,8.79,.273),'adb9b9')
            if abs(u-65.4)>5.2 and abs(u+65.4)>5.2:
                box((u,-207.23,G+7.623),(pitch-1.02,1.258,.964),'b3bcbc')
                box((u,-207.23,G+8.243),(pitch-1.33,.912,.323),'556A44')
        box((x,-210.877,G+12.465),(w+.09,8.943,.236),'c5cece')
    for i in range(-16,-3):
        x=i*7.31
        if abs(x)<20 or abs(x+72)<8:continue
        box((x,-206.31,G+6.104),(.529,.54,12.21),stone)
    _hotel_wing(-122.84,-10.31,28,-31.27)
    _hotel_wing(10.31,69.41,15,31.27)
    # Round sky lounge connecting the wings over the open central axis.
    box((0,-253.99,G+40.682),(21.96,16.57,4.461),'668299')
    box((0,-253.99,G+43.13),(21.97,16.63,.437),stone)
    tube((0,-246.28,G+37.627),(0,-246.28,G+38.236),10.937,stone,36)
    tube((0,-246.28,G+38.23),(0,-246.28,G+42.722),10.782,'597f90',36)
    for h in (38.864,41.774,42.743):
        tube((0,-246.28,G+h),(0,-246.28,G+h+.32),10.919,TIN,36)
    tube((0,-246.28,G+43.07),(0,-246.28,G+43.492),11.174,stone,36)
    for i in range(18):
        a=i*pi/18
        box((10.819*cos(a),-246.28+10.819*sin(a),G+40.583),(.126,.126,4.251),AL)
    # North secondary dome and the drum facing the channel.
    _dome(-72.31,-221.51,6.177,11.971,17.21,2.612,24)
    tube((0.,-262.68,G+.3),(0.,-262.68,G+16.991),12.133,'567688',36)
    tube((0.,-262.68,G+16.962),(0.,-262.68,G+17.284),12.416,TIN,36)
    box((-51.01,-240.051,G+41.86),(18.925,.214,3.028),'metal:e0ded6')
    panel((-51.01,-239.931,G+41.86),18.7,2.95,UP,'st_nikko')
    batch('station.rear.bridge',795)
    for u in (-65.4,65.4):_flank_gallery(u)


def sky_gate_bridge():
    from control import BRIDGE_SPANS, bridge_point as p
    batch('station.skygate',6500)
    for i in range(BRIDGE_SPANS):
        # Use matching cross-sections across the concave part of the ramp.
        for half,base,top,tint in ((15.7,-1.9,1.9,'859eac'),(14.5,2.066,2.794,'c9cecf')):
            corners=((-half,base),(half,base),(half,top),(-half,top))
            row=[p(a,*b) for a in (i,i+1) for b in corners]
            faces=[(j,j+4,(j+1)%4+4,(j+1)%4) for j in range(4)]
            if i==0:faces.append((0,1,2,3))
            if i+1==BRIDGE_SPANS:faces.append((4,7,6,5))
            kit.cur.add(row,faces,tint)
        for dx in (-9,9):
            x,y,z=p(i,dx,-.44)
            tube((x,y,G-10),(x,y,z),2.51,'c5c8c4',8)


def island():
    from control import ISLANDS, STRIPS, land, runway, tower
    batch('station.site',6100)
    box((0,0,G-9.3),(15400,15400,1.84),'5a98ae')
    for columns,tint in zip(ISLANDS,('9ea588','a2a88b')):
        land(columns,lambda x,y,t:(x,y,G-9.06*(1-t)),tint,'738482')
    for i,strip in enumerate(STRIPS):
        runway(*strip,second=bool(i))
    tower()
    sky_gate_bridge()


def build():
    spot('station','关西机场站',0,MID-10.2,F,-17,5)
    ticketing_hall()
    import forecourt
    forecourt.build()
    streets()
    aeroplaza()
    island()
