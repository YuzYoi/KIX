"""Tower-only exterior of KIX T1, metres in the terminal coordinate frame.

KAN_DW_079, KAN_DW_087 and KAN_E_441 constrain the gable and built-up roof.
Kan_152, Kan_117 and DAAS 04 show the exposed edge truss and return. The
wing transition follows KAN_E_012 and KAN__173. The lower service buildings
and approach are inferred from DAAS 00, Takenaka 01 and Obayashi 02/06/07.
Offsets, finishes, storey heights and road grades are visual estimates.
No indoor surface, lighting chart, interaction or navigable area is authored.
"""
from math import sin, cos, pi
import kit
from kit import box, beam, tube, quad, batch, duplicate
from terminal import B, F1, F2, F3_PUBLIC, SOUTH_BAGS, SOUTH_DEPART, solid_intervals, roof, profile
from airside import END, wing_height
from station import G

FAR = 2400
WALL = B*10
EAVE = WALL+3.6
SKIN = 'metal:B5C3CB'
TRIM = 'metal:C8D0D3'
ALLOY = 'metal:8D9FA9'
SEAM = 'metal:758A96'
STEEL = 'C5CDD0'
SHADOW = '384750'
PANE = 'metal:475D6C'
PURLIN = '667986'
# Match the existing lining nodes at 3.6 m, including the two partial bays.
RIBS = (-41.4,)+tuple(3.6*i for i in range(-11,29))+(104.,)


def _ribbon(a,b,mat):
    """Shared rings interpolate metal normals along the sweep, never across a fold."""
    points=[p for pair in zip(a,b) for p in pair]
    faces=[(j,j+1,j+3,j+2) for j in range(0,len(points)-2,2)]
    kit.cur.add(points,faces,mat,len(faces))


def _skin(y):
    # Exterior stainless sheet above the existing ceiling liner and its
    # purlins. Keep its material separate from the illuminated inner roof.
    return roof(y)+.46


def _crown():
    # One section per existing bay. The much smaller lap joints of Kan_PH_CS
    # are below a tower pixel; reserve geometry for expansion seams and caps.
    name='island.t1.roof'
    batch(name,FAR)
    def line(x,ys,h=0):
        return [(x,y,_skin(y)+h) for y in ys]
    for j in range(4):
        a=j*3.6
        for lo,hi in ((-41.4,-25.2),(-25.2,0.),(0.,104.)):
            ys=[y for y in RIBS if lo-.001<=y<=hi+.001]
            sky=lo==-25.2
            # A distant insulated panel is represented by its reflective outer face.
            metal=('metal:839DA9','metal:89A0A9') if sky else (SKIN,'metal:AFBEC8')
            _ribbon(line(a,ys),line(a+3.6,ys),metal[j%2])
        # Strong transverse framing belongs only to the glazed Canyon strip.
        ys=[y for y in RIBS if -25.201<=y<=.001]
        _ribbon(line(a,ys,.037),line(a+.121,ys,.037),TRIM)
    # Lap seams at half-bay pitch read as a faint folded highlight, not
    # painted shading. The expansion cover at the bay boundary is darker.
    _ribbon(line(7.115,RIBS,.043),line(7.285,RIBS,.043),'metal:BDCBD1')
    for i in range(-6,1):
        y=i*3.6
        z=_skin(y)+.077
        quad((0,y-.078,z),(B,y-.078,z),(B,y+.078,z),(0,y+.078,z),ALLOY)
        quad((0,y-.078,z-.09),(B,y-.078,z-.09),(B,y-.078,z),(0,y-.078,z),SHADOW)
    _ribbon(line(B-.092,RIBS,.047),line(B,RIBS,.047),SEAM)
    y,h=-41.4,_skin(-41.4)
    box((B/2,y+.069,h-.275),(B,.136,.55),TRIM)
    for j in range(-10,10):
        if j:duplicate(name,(B*j,0,0),FAR)


def _gable(s):
    """Deep edge girder, curtain wall and laminated lower spandrels."""
    batch('island.t1.gable.'+('s' if s>0 else 'n'),FAR)
    wall=s*(WALL+.262)
    edge=s*EAVE
    def arch(x,h):
        return [(x,y,_skin(y)+h) for y in RIBS]
    # Cantilever over the existing end glass, including an actual soffit.
    l,r=sorted((s*WALL,edge))
    _ribbon(arch(l,0),arch(r,0),SKIN)
    _ribbon(arch(r,-.51),arch(l,-.51),ALLOY)
    _ribbon(arch(edge,-.51),arch(edge,0),TRIM)
    _ribbon(arch(edge+s*.016,-.31),arch(edge+s*.016,-.185),PURLIN)
    for y in (RIBS[0],RIBS[-1]):
        box(((l+r)*.5,y+(.03 if y<0 else -.03),_skin(y)-.255),(r-l,.06,.51),ALLOY)
    # Exposed Warren girder under the projecting skin. The primary hall
    # chords are inside this one and remain visible from the departure floor.
    x=s*(WALL+1.77)
    def high(y):return x,y,_skin(y)-.73
    def low(y):return x,y,profile(y,2)+.05
    for a,b in zip(RIBS,RIBS[1:]):
        joint=kit.mul(kit.add(high(a),high(b)),.5)
        tube(low(a),low(b),.207,STEEL,7)
        tube(high(a),high(b),.156,STEEL,7)
        for y in (a,b):tube(low(y),joint,.084,STEEL,5)
        beam((wall,a,_skin(a)-.639),(edge-s*.11,a,_skin(a)-.639),.166,.255,PURLIN)
    for y in (-3.6,82.8):
        for t in (-1,1):
            tube((x,y,-.57),low(y+t*5.4),.35,STEEL,8)
        # The airside column fits between guard (82.368) and track slab
        # (83.175). It must stay clear of the moving cars on both wings.
        r=.332 if y>0 else .463
        # The arrivals hall projects past the departure gable. Its own
        # structure carries this column above the public ground floor.
        foot=F2 if y<4. else G
        tube((x,y,-.52),(x,y,foot+.32),r,'8799A4',8)
        box((x,y,foot+.205),(1.45,1.58,.41),'77898E')
    # The existing interior glazing has no back wall below the 4F slab.
    # At tower scale the outer low-e panes are opaque, reflective grey-blue.
    # Keep the train passage entirely clear below the eastern end of the slab.
    line=[-27.]+[y for y in RIBS if y> -27.]
    # Keep both skins and their hardware out of the domestic thresholds.
    openings=((SOUTH_BAGS,(F1,F1+5.9)),(SOUTH_DEPART,(F2,F2+4.8))) if s>0 else ()
    def spans(a,b,z,t):
        return solid_intervals(a,b,(ys for ys,(lo,hi) in openings if lo<t and hi>z))
    for j,(a,b) in enumerate(zip(line,line[1:])):
        pane=('metal:475B6A','metal:475D6B','metal:455965','metal:455B67')[j%4]
        l,r=(a,b) if s>0 else (b,a)
        quad((wall,l,-.92),(wall,r,-.92),(wall,r,_skin(r)-.48),(wall,l,_skin(l)-.48),pane)
        if a<79.2-.01:
            for level,top,tint in ((G+.01,F2,SHADOW),(F2,F3_PUBLIC,'metal:38505D'),
                                   (F3_PUBLIC,-.92,'metal:3B515D')):
                if level<F2 and a<4.:continue
                heights=[level]+[h for _,limits in openings for h in limits if level<h<top]+[top]
                for z,t in zip(heights,heights[1:]):
                    for u,v in spans(a,b,z,t):
                        if s<0:u,v=v,u
                        quad((wall,u,z),(wall,v,z),(wall,v,t),(wall,u,t),tint)
        base=F2 if a<4. else (G+.015 if a<=79.21 else -.92)
        cuts=(zs for (lo,hi),zs in openings if lo-.057<a<hi+.057)
        for z,t in solid_intervals(base,_skin(a)-.56,cuts):
            box((wall+.053*s,a,(z+t)/2),(.117,.114,t-z),PURLIN)
    for z,h,tint in ((G+.52,1.04,'84949B'),(F2-.37,.746,ALLOY),
                     (F3_PUBLIC-.34,.68,ALLOY),(-.57,1.13,ALLOY)):
        start=4. if z<F2 else -27.
        for u,v in spans(start,79.2,z-h/2,z+h/2):
            box((wall+s*.109,(u+v)/2,z),(.235,v-u,h),tint)
    for i in range(-1,6):
        z=2.64*i+1.29
        spans=[]
        for a,b in zip(line,line[1:]):
            if z+.34<min(_skin(a),_skin(b))-.56 and (z>0 or a<79.19):
                if spans and a==spans[-1][1]:spans[-1][1]=b
                else:spans.append([a,b])
        for a,b in spans:
            box((wall+s*.074,(a+b)/2,z),(.102,b-a,.102),'697D89')


def _wings():
    """Outer rain screen and cold roof above the interior wing rib profile."""
    batch('island.t1.wings',FAR)
    front=((104.,_skin(104)),(106.4,7.71),(108.7,7.86),(110.7,7.64),
           (112.42,6.88),(113.58,5.62),(114.06,4.02))
    rear=tuple((y,_skin(y)) for y in RIBS if 97.19<y<104.)
    # Follow the nose of the original cross section over the central bays.
    # At the two gables the valley opens into the separate long wing roofs.
    _ribbon([(-EAVE,y,z) for y,z in front],[(EAVE,y,z) for y,z in front],SKIN)
    def drop(x):
        return 7.83*(wing_height(EAVE)-wing_height(min(abs(x),END)))/(wing_height(EAVE)-wing_height(END))
    def strip(x,h=0.):
        return [(x,y,z-drop(x)+h) for y,z in rear+front]
    for s in (-1,1):
        xs=[s*EAVE]+[s*B*i for i in range(11,58)]+[s*(END+.224)]
        for j,(a,b) in enumerate(zip(xs,xs[1:])):
            l,r=sorted((a,b))
            _ribbon(strip(l),strip(r),SKIN if j%3 else 'metal:ACBAC3')
            if j and j%3==0:
                _ribbon(strip(a-.087,.036),strip(a+.087,.036),SEAM)
            p,q=strip(a)[0],strip(b)[0]
            # A recessed longitudinal window behind the guideway. Start above
            # the guideway, leaving the station platforms and moving cars open.
            # The upper landing reaches y=97.65, stair rail posts y=98.11.
            # Keep the spandrel and every brace behind them.
            def row(t,y=98.57):
                return [(x,y,-5.46+t*(z+5.15)) for x,_,z in (p,q)]
            for h,k,mat in ((0.,.48,'metal:506974'),(.48,1.,'metal:5D7482')):
                u,v=row(h)
                w,t=row(k)
                quad(u,v,t,w,mat)
            u,v=row(1.)
            quad(u,v,(b,q[1],q[2]-.2),(a,p[1],p[2]-.2),ALLOY)
            for h in (.24,.48,.72):
                u,v=row(h,98.48)
                quad(u,v,kit.add(v,(0,0,.097)),kit.add(u,(0,0,.097)),ALLOY)
            for h in (.25,.5,.75):
                x=a+(b-a)*h
                z=p[2]+(q[2]-p[2])*h
                quad((x-.061,98.441,-5.46),(x+.061,98.441,-5.46),
                     (x+.061,98.441,z-.31),(x-.061,98.441,z-.31),PURLIN)
            beam(p,q,.303,.475,TRIM)
            beam((a,97.35,p[2]-.50),(b,97.35,q[2]-.50),.23,.21,SEAM)
            box((a,98.417,(p[2]-.31-5.46)/2),(.219,.25,p[2]+5.15),STEEL)
            if j%2==0:
                beam((a,98.406,-5.41),(b,98.406,q[2]-.38),.178,.14,ALLOY)
            # The long apron-side lip has a folded return, not a single sheet.
            beam(strip(a)[-1],strip(b)[-1],.241,.415,TRIM)
        last=strip(xs[-1])
        for p,q in zip(last,last[1:]):
            quad((p[0],p[1],F2),(q[0],q[1],F2),q,p,PANE)
        # Close the service plinth between grade and the existing 2F wall.
        from gate_layout import GATES
        openings=sorted(s*g.x for g in GATES.values() if g.x*s>0 and abs(g.heading-pi)<1e-6)
        spans=list(zip([WALL]+[u+6.6 for u in openings],[u-6.6 for u in openings]+[END]))
        length=END-WALL
        x=s*(END+WALL)*.5
        box((x,80.69,(G+F2)*.5),(length,1.47,F2-G),'465964')
        for h,d,mat in ((G+.32,.64,'798586'),(F2-.36,.75,ALLOY),
                        (F2+.61,1.02,'92A2A9'),(F2+3.01,1.97,'metal:556D78'),
                        (F2+5.56,.47,TRIM)):
            for a,b in spans if F2<h<F2+5 else [(WALL,END)]:
                if b>a:box((s*(a+b)*.5,79.913,h),(b-a,.194,d),mat)
        for i in range(10,58):
            a=B*(i+.5)
            box((s*(a-7.2),79.775,(G+F2)*.5),(.758,.60,F2-G),'A0A8AA')
            box((s*a,79.88,G+3.16),(11.34,.161,4.84),'58676D' if i%4 else '6D7B82')
            if all(abs(a-u)>6.72 for u in openings):
                box((s*a,79.646,F2+2.91),(.157,.37,2.86),ALLOY)
            if i%4==1:
                for k in range(4):
                    z=G+2.66+k*.59
                    quad((s*(a-4.32),79.78,z),(s*(a+4.32),79.78,z),
                         (s*(a+4.32),79.78,z+.304),(s*(a-4.32),79.78,z+.304),SHADOW)
                box((s*(a+5.18),79.69,G+1.89),(1.76,.25,3.17),ALLOY)
            if i%3==0:
                box((s*a,79.664,G+5.79),(12.16,.734,.255),TRIM)
                box((s*a,79.53,G+.38),(11.44,.719,.34),'9C9991')


def _annex(s):
    """GSI building outlines 57388-26083 #41/42, 26084 #24/26.
    The fenestration, roof plant and closed links are visual estimates."""
    batch('island.t1.podium.'+('s' if s>0 else 'n'),FAR)
    def mass(a,b,c,d,h,t,mat):
        box((s*(a+b)/2,(c+d)/2,(t+h)/2),(b-a,d-c,t-h),mat)
    # Both annex pairs have distinct depths and setbacks. The far wing
    # is separated from the front by a service lane rather than a podium.
    front,rear=(((165.4,284.1,-13.8,17.3),(188.9,262.,27.,56.4)) if s>0 else
                ((165.8,295.8,-12.1,17.1),(186.5,267.6,27.8,58.9)))
    for k,(a,b,c,d) in enumerate((front,rear)):
        height=(19.85,14.89)[k]
        w=b-a
        depth=d-c
        z=G+height
        mass(a+.26,b-.26,c+.26,d-.26,G,G+4.77,'55636A')
        mass(a+.52,b-.52,c+.52,d-.52,G+4.85,z-.73,PANE)
        for h,t in ((4.85,6.65),(9.51,11.49),(14.35,16.49),(18.1,19.85)):
            if h>=height:continue
            mass(a,b,c,d,G+h,G+min(t,height),'B8C1C5')
            mass(a-.08,b+.08,c-.08,d+.08,G+h-.165,G+h,'637079')
        count=round(w/4.)
        for j in range(count):
            x=a+w/count*(j+.5)
            for y in (c+.27,d-.27):
                mass(x-.074,x+.074,y-.24,y+.24,G+6.65,z-.78,ALLOY)
        for j in range(7):
            y=c+(j+.5)*depth/7
            mass(b-.61,b-.14,y-.091,y+.091,G+6.65,z-.83,ALLOY)
        for j in (.11,.49,.86):
            x=a+j*w
            mass(x-1.62,x+1.62,c-.56,c+.4,G+4.85,z+.14,'ACB8BD')
        # Mechanical roof wells remain within each measured footprint.
        mass(a-.11,b+.11,c-.11,d+.11,z,z+.16,'99A2A6')
        for y in (c+.03,d-.03):
            mass(a-.11,b+.11,y-.14,y+.14,z+.16,z+.82,'C8CDCF')
        for x in (a+.03,b-.03):
            mass(x-.14,x+.14,c+.17,d-.17,z+.16,z+.82,'C5CBCD')
        for u,rise in (((.17,3.38),(.45,3.71),(.88,2.34)) if k==0 else ((.21,2.85),(.79,2.62))):
            x=a+w*u
            hw=min(8.48,w*.077)
            mass(x-hw,x+hw,c+6,c+19,z+.16,z+rise,'A3B0B6')
            mass(x-hw-.23,x+hw+.23,c+5.77,c+19.23,z+rise,z+rise+.22,'CCD3D4')
            for j in range(3):
                h=z+.52+j*.46
                mass(x-hw*.73,x+hw*.73,c+5.91,c+6,h,h+.257,'465765')
            for j in range(5):
                y=c+6.67+j*2.86
                mass(x+hw,x+hw+.09,y,y+.088,z+.2,z+rise,'7D8B91')
            for j in range(-1,2):
                p=x+j*hw*.572
                mass(p-.12,p+.12,c+6.06,c+18.93,z+rise+.22,z+rise+.32,'ABB6BA')
        mass(a+4,b-4,d-5.3,d-4.56,z+.16,z+.51,'899599')
        for j in range(3 if k else 4):
            x=a+w*(.39 if k else .565)+5.37*j
            mass(x,x+4.12,c+10,c+15.7,z+.16,z+1.5,'95A3AB')
            mass(x+.27,x+3.85,c+10.275,c+15.42,z+1.5,z+1.56,'697B82')
            mass(x+1.67,x+2.46,c+15.70,d-5.30,z+.16,z+.59,'93A3A7')
            for y in (c+11.66,c+14.08):
                def fan(h):return s*(x+2.06),y,z+h
                tube(fan(1.56),fan(1.71),1.123,STEEL,10)
                tube(fan(1.71),fan(1.78),.915,SHADOW,10)
                tube(fan(1.78),fan(1.93),.26,ALLOY,6)
        # Close each service link at T1's outer glass, clear of the lift.
        y=34. if k else 3.
        mass(144.06,a+.52,y,y+4,F2,F3_PUBLIC,'metal:4A606D')
        for h in (F2-.38,F3_PUBLIC):
            mass(144.06,a,y-.23,y+4.23,h,h+.38,'BAC5C9')
        for j in range(round((a-144.)/3.9)):
            x=146.+3.9*j
            mass(x-.1,x+.1,y-.11,y+4.11,F2+.38,F3_PUBLIC-.07,STEEL)
    # Spans over two service roads. Piers stay clear of the y=69.3 lane.
    m=228.4 if s<0 else 224.3
    for lo,hi in ((front[3],rear[2]),(rear[3],79.75)):
        if s>0 and lo==rear[3]:continue  # domestic concourse occupies this span
        mass(m-3,m+3,lo,hi,F2+.97,F2+4.57,'metal:4A606D')
        for z in (F2+.43,F2+4.57):
            mass(m-3.31,m+3.31,lo,hi,z,z+.54,'BAC5C9')
        for j in range(round((hi-lo)/3.54)):
            y=lo+1.2+j*3.54
            mass(m-3.12,m+3.12,y-.075,y+.075,F2+.97,F2+4.49,STEEL)
    for y in (rear[3]+2.,77.):
        mass(m-.72,m+.72,y-.67,y+.67,G,F2-.68 if s>0 else F2+.43,'A9B4B9')
    # Covered loading bays retain the side-facing doors at ground level.
    a,b,c,d=rear
    mass(b-.3,b+3.51,c+3,d-3,G+4.18,G+4.65,'C3C8C9')
    pitch=(d-c-7)/4
    for j in range(5):
        y=c+3.5+j*pitch
        mass(b+2.65,b+3.28,y-.26,y+.26,G,G+4.18,'AEB7BB')
        mass(b+3.28,b+3.35,y-.22,y+.22,G+.22,G+1.84,'CAA04A')
        if j<4:mass(b-.26,b-.18,y+.27,y+pitch-.27,G+.26,G+4.17,'303C46')
    def paving(a,b,c,d,h,mat):
        l,r=sorted((s*a,s*b))
        z=G+h
        quad((l,c,z),(r,c,z),(r,d,z),(l,d,z),mat)
    paving(161.,344.,-29.,64.65,.052,'86938E')
    paving(344.,381.,-7.,18.94,.049,'818E87')
    paving(170.,246.,-27.5,-16.5,.103,'626D71')
    paving(170.,324.,18.1,26.3,.086,'717D7F')
    paving(302.,313.,-16.,18.12,.088,'626D71')
    paving(313.,381.,1.9,13.12,.063,'727C79')
    paving(b+.21,311.,26.3,58.92,.091,'828D8F')
    for j in range(4):
        y=c+3.5+j*pitch
        paving(b+3.31,b+18.26,y-.11,y+.11,.108,'BBBEAF')
    for j in range(14):
        x=171.85+j*10.26
        paving(x,x+5.06,21.94,22.1,.107,'C1C4B9')


def _forecourt():
    """4F dual carriageway. The 2F bridges pass underneath this deck.

    Approximate centre lines traced from GSI road features 2703 in tiles
    z16/57387-26083,84 and 57388-26083. The two ramps have different
    curvature and length. Elevations are interpolated between known levels.
    """
    from station_grid import DROP_EDGE, CURB_PIER_Y
    from math import hypot
    batch('island.t1.kerb',FAR)
    north=[(194,-56),(210,-56),(230,-59),(250,-64),(288,-77),(311,-90),
           (326,-103),(364,-140),(383,-166),(400,-182),(415,-194),(445,-225)]
    south=[(212,-54),(228,-55),(251,-56),(273,-60),(317,-75),(343,-88),
           (393,-121),(428,-156),(448,-182),(461,-213),(462,-232),(458,-254),
           (452,-269),(440,-283),(418,-302),(384,-313),(350,-297)]
    edge=10*B
    half=(-34.-DROP_EDGE)*.5
    middle=(DROP_EDGE-34.)*.5
    for s,guide in ((-1,north),(1,south)):
        # Two corner-cut passes then subdivide the longer spans. Tangent
        # normals prevent the road from thinning out at the turns.
        anchors=[(edge,middle)]+guide
        for _ in range(2):
            anchors=[anchors[0]]+[(a+(c-a)*t,b+(d-b)*t)
                       for (a,b),(c,d) in zip(anchors,anchors[1:]) for t in (.25,.75)]+[anchors[-1]]
        stations=[(B*i,middle,0.,1.,-.035,half) for i in range(11)]
        length=0.
        distances=[0.]
        for (x,y),(u,v) in zip(anchors,anchors[1:]):
            length+=hypot(u-x,v-y)
            distances.append(length)
        for j,(x,y) in enumerate(anchors[1:],1):
            a,b=anchors[j-1]
            c,d=anchors[min(j+1,len(anchors)-1)]
            norm=hypot(c-a,d-b)
            f=min(distances[j]/103.,1.)
            w=half+(8.-half)*f*f*(3.-2.*f)
            t=distances[j]/length
            # Near-horizontal at both ends. Keep a finite top thickness
            # where the slab merges with the ground-level lane.
            height=-.035+(G+.342)*t*t*(3.-2.*t)
            stations.append((x,y,(b-d)/norm,(c-a)/norm,height,w))
        def pt(i,u,h=0.):
            x,y,dx,dy,z,w=stations[i]
            return (s*(x+dx*u*w),y+dy*u*w,max(z+h,G+.045))
        pier,light=0.,0.
        for i in range(len(stations)-1):
            def facet(u,v,h,k,mat):
                p,q,r,t=pt(i,u,h),pt(i,v,k),pt(i+1,v,k),pt(i+1,u,h)
                if s>0:p,q,r,t=q,p,t,r
                quad(p,q,r,t,mat)
            facet(-1,1,0.,0.,'555F65')
            facet(1,-1,-1.08,-1.08,'646F74')
            for d in (-1,1):
                wall=0. if d>0 and i<10 else .85
                facet(d,d,-1.08,wall,'B2BABC')
                if wall:
                    u=d*(1.-.36/stations[i][5])
                    facet(u,u,.015,wall,'9CA8AB')
                    facet(d,u,wall,wall,TRIM)
                facet(.924*d,.933*d,.036,.036,'DADACB')
            if i%2==0:
                for u in ((.24,.48,.72) if i<10 else (-.46,0.,.46)):
                    facet(u-.004,u+.004,.038,.038,'D2D6CF')
            x,y,z=pt(i,0.)
            a,b,_=pt(i+1,0.)
            step=hypot(x-a,y-b)
            if i>=10 and light<=0.:
                lx,ly,lz=pt(i,.981,.81)
                tube((lx,ly,lz),(lx,ly,lz+6.87),.104,PURLIN,6)
                box((lx,ly,lz+6.87),(1.25,.63,.20),'B6BFC0')
                light=33.
            if i>=10 and pier<=0. and z>G+2.20:
                # Move the bearing along its cap beam to keep the lanes
                # below continuous. The terminal-side ramp starts above
                # the median, then crosses the bus lane to the shoulder.
                foot=G
                px,py=x,y
                if y>-71.55:
                    row=-55.37 if y>-60. else CURB_PIER_Y if y>-66. else -71.55
                    offset=(row-y)/(stations[i][3]*stations[i][5])
                    assert abs(offset)<.68
                    px,py,_=pt(i,offset)
                    if py>-70.379:foot=G+.30
                elif -345.<x<-335.:
                    # The northern U-turn needs the high side of the span.
                    px,py,_=pt(i,-.625)
                elif 370.<x<407.:
                    # Sit on the shoulders of the two stepped apron pads
                    # in horizon._service, outside the narrower access lane.
                    near=x<390.
                    px,py,_=pt(i,-.45 if near else -.67)
                    foot=G+(.037 if near else .051)
                elif x>450. and y>-212.:
                    px,py,_=pt(i,-.653)  # before the tower access road
                elif x>450.:
                    foot=G+.008  # southern verge, horizon._access
                tube((px,py,foot),(px,py,foot+.18),.897,'AAAFAD',10,caps=(False,True))
                tube((px,py,foot+.18),(px,py,z-1.975),.817,'949FA2',10,caps=(False,False))
                beam(pt(i,-.82,-1.52),pt(i,.82,-1.52),1.82,.91,'91999C')
                pier=26.
            light-=step
            pier-=step
    # curb_departure supplies the lowered landings and kerb returns.


def build():
    _crown()
    _wings()
    for side in (-1,1):
        _gable(side)
        _annex(side)
    _forecourt()
