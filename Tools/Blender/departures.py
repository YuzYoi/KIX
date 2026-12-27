"""KIX Terminal 1 international check-in, in Blender metres.

A–H and the end walls follow KAN_DW_125, nkh_6 and obayashi12. The bent
stainless noses, stepped customer shelves, unobstructed agent aisles,
two-tone cupboards, belt pairs and number boxes follow the E18/19 photo:
https://ameblo.jp/m-tockychan/entry-12951390698.html
https://osaka-sirokichi.seesaa.net/article/501488499.html
The automatic units and directory pylons are based on these D/F views:
https://kamitora.blog.jp/archives/39386780.html
https://ameblo.jp/takatoro/entry-12882546980.html
https://ameblo.jp/ryocolatesundae/entry-12874496930.html
https://osaka-sirokichi.seesaa.net/article/505193845.html
https://www.tamazo-diary.net/article/2025/08/30/113725

The paired blue and pink kiosks follow the A17 approach and a close view:
https://ameblo.jp/sunsu9r/entry-12872851583.html
https://flight-report.com/en/report/76737/air-france-af291-osaka-kix-paris-cdg/

The 24 m footprint, 1–14 / 15–28 arrangement, equipment dimensions and
portable fittings are working reconstructions. See counters for card sources.
"""
from functools import partial
from math import cos, pi, sin
import kit
from kit import box, beam, tube, sign, lightbox, quad, block, batch, duplicate
from terminal import BANKS, B as BAY, profile
from counters import SERVICES, passenger_lcd, screen_carriers

STEEL='metal:99A4AB'
SILVER='metal:C8D0D3'
CHROME='metal:BAC4C7'
DARK='metal:3E4A51'
GRAPHITE='metal:606A6E'
WHITE='DFE2DF'
LAMP='light:FFF1D5'
COOL='light:DAF1FF'
INK='151E29'
BLACK='20272C'
DUCT='507DA0'
FACES=(-1,1)

PYLON_Y=17.476
PYLON_X=2.237
PYLON_TURN=40*pi/180
PITCH=24./14
ROWS=tuple(18.+PITCH*(i+.5) for i in range(14))
PLATE=(.348,.224,.114,.012)
LCD=(.951,.536,.093,.014)


def layout(t):
    """Belt and desk axes for one station, ordered from curb to security.

    Alternate the equipment, not the text: pairs of infeed belts share a
    rail. On the other side, a 480 mm staff opening remains between desks.
    """
    i=round((t-ROWS[0])/PITCH)
    p=1 if i%2==0 else -1
    return t+p*.544,t-p*.193


def plate_axis(t):
    # E18/19: the top of the number cassette is level with the LCD.
    # At the lens plane its edge is ~15% of a screen width from the bezel.
    b,d=layout(t)
    return b+(.060 if b>d else -.060)


# Side, zero-based station and one movable accessory. No forms on a shut desk.
SETUP={
    'A':((-1,3,'tags'),(1,4,'forms')),
    'B':((-1,0,'forms'),(1,2,'tags')),
    'C':((-1,1,'tags'),),
    'D':((-1,10,'leaflet'),(-1,11,'forms'),(-1,7,'tags')),
    'E':((1,12,'tags'),(1,1,'leaflet'),(1,4,'forms')),
    'F':((-1,2,'forms'),(1,3,'tags')),
    'G':((-1,8,'forms'),),
    'H':((1,3,'tags'),(-1,3,'forms')),
}


def repeat(key,far,offsets,draw):
    if not offsets:return
    first,*others=offsets
    batch('dep.'+key,far)
    draw(*first)
    for x,y in others:
        duplicate('dep.'+key,(x-first[0],y-first[1],0),far)


def front(x,y,z,w,h,color):
    quad((x-w/2,y,z-h/2),(x+w/2,y,z-h/2),
         (x+w/2,y,z+h/2),(x-w/2,y,z+h/2),color)


def side(x,y,z,w,h,color):
    # Negative widths reverse the normal on the opposite face.
    quad((x,y-w/2,z-h/2),(x,y+w/2,z-h/2),
         (x,y+w/2,z+h/2),(x,y-w/2,z+h/2),color)


def top(x,y,z,w,h,color):
    quad((x-w/2,y-h/2,z),(x+w/2,y-h/2,z),
         (x+w/2,y+h/2,z),(x-w/2,y+h/2,z),color)


def screen(a,b,c,d,key):
    """A sloping display, in lower-left, lower-right, upper-right, upper-left order."""
    kit.cur.uv[len(kit.cur.f)]=[(0,0),(1,0),(1,1),(0,1)]
    quad(a,b,c,d,'sign:dep_'+key)


def extrusion(points,vector,material):
    """Extrude a section, including bevels, as a single solid."""
    n=len(points)
    # Do not draw a second floor in the feet and conveyor plinths.
    faces=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)
           if vector[2] or points[i][2] or points[(i+1)%n][2]]
    if any(p[2] for p in points):
        faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range(n,n*2)))
    kit.cur.add(points+[kit.add(p,vector) for p in points],faces,material)


def console(x,y,z,w,d,h,r,material):
    """Horizontal housing with a clipped rim, leaving a narrow specular edge."""
    a,b=w*.5,d*.5
    outline=((-a+r,-b),(a-r,-b),(a,-b+r),(a,b-r),
             (a-r,b),(-a+r,b),(-a,b-r),(-a,-b+r))
    extrusion([(x+u,y+v,z-h*.5) for u,v in outline],(0,0,h),material)


def section(x,y,s,width,outline,material):
    """A solid extruded parallel to Y. Draw the section looking from -Y."""
    extrusion([(x+s*u,y+s*width*.5,h) for u,h in outline],
              (0,-s*width,0),material)


def ledge(x,y,s,h,start,end,width):
    """Rounded solid-surface return with an extruded satin front rail."""
    # Only the two exposed corners turn. The back meets the fascia return.
    w=width*.5
    def plan(z,r):
        a,b=end-r,w-r
        return [(x+s*u,y+s*v,z) for u,v in (
            (start,-b),(a-.043,-b),(a-.018,-b+.006),(a-.005,-b+.022),
            (a,-b+.043),(a,b-.043),(a-.005,b-.022),(a-.018,b-.006),
            (a-.043,b),(start,b))]
    low=plan(h-.034,.004)
    outer=plan(h-.027,0)
    high=plan(h-.005,0)
    finish=plan(h,.004)
    faces=[(j,(j+1)%10,(j+1)%10+10,j+10) for j in range(10)]
    for a,b,mat in ((low,outer,'metal:5C6060'),(outer,high,'metal:ACA99E'),
                    (high,finish,'C4C1B6')):
        kit.cur.add(a+b,faces,mat)
    kit.cur.add(finish,[tuple(range(10))],'C3C2BA')
    kit.cur.add(low,[tuple(reversed(range(10)))],'585852')


def prototype(key):
    if key not in kit._meshes:
        raise RuntimeError('Build terminal.counters before fitting '+key)
    kit.cur=kit._meshes[key]
    if kit.cur.f:
        raise RuntimeError('Duplicate check-in prototype '+key)


def island():
    """Low cross-feed and a clear sightline above the staff lockers."""
    prototype('Check-in island')
    box((0,30,.238),(1.514,23.956,.476),GRAPHITE,caps=(False,True))
    box((0,30,.515),(1.48,23.956,.078),'242629',caps=(False,True))
    # Keep the opposite workplace visible from a standing eye level.
    box((0,30,.832),(.076,23.88,.555),'AAA8A1')
    box((0,30,1.11),(.101,23.92,.032),'metal:777D7E')
    box((0,30,2.816),(4.473,24.186,.171),'4C5152',caps=(True,False))
    box((0,30,3.039),(5.083,24.243,.275),'838888')
    box((0,30,3.184),(5.197,24.298,.056),'ACAFAB')
    box((0,30,3.443),(1.38,21.89,.49),'879294')
    for s in FACES:
        # Suspended fascia: solid backing behind every screen and number,
        # a folded lower edge and a continuous recessed fluorescent strip.
        box((s*2.17,30,2.480),(.131,24.024,.842),'716F6B')
        box((s*2.22,30,2.067),(.136,24.038,.045),'4B4E4E')
        box((s*2.267,30,2.051),(.083,24.013,.017),COOL)
        box((s*2.272,30,2.034),(.096,24.072,.018),STEEL)
        box((s*2.30,30,2.894),(.203,24.091,.041),DARK)
        box((s*2.548,30,3.164),(.086,24.292,.064),'metal:ACADAA')
        tube((s*2.36,18+PITCH,3.448),(s*2.36,42,3.448),.232,DUCT,24)
        box((s*.755,30,.518),(.045,23.96,.139),STEEL)
        box((s*.751,30,.571),(.056,23.954,.023),'232929')
        # Poles stand behind, not between, the two agents at the opening.
        for i,t in enumerate(ROWS):
            b,d=layout(t)
            if i%2:
                # Powder-coated circular sleeve. Bare polished steel made
                # each support look like a warped chrome reflection of T1.
                u=d-.096
                tube((s*1.087,u,0),(s*1.087,u,2.765),.114,'metal:D3D5D3',20,caps=(False,True))
                tube((s*1.087,u,2.633),(s*1.087,u,2.732),.134,GRAPHITE,16)
                side(s*1.2015,u,1.753,s*.006,1.766,'7D8486')
            # A separate raised raceway. Individual horizontal bays sit
            # behind the real belt level and leave an open space above.
            side(.039*s,t,.847,s*.006,.501,'666A67')
            box((s*2.255,d,2.358),(.078,.243,.325),'38393A')
            box((s*2.26,plate_axis(t),2.444),(.101,.143,.186),'26282A')
        # Downward-facing service strips below the open grid.
        box((s*.87,30,2.707),(.091,23.975,.062),STEEL)
        box((s*1.779,30,2.716),(.053,23.96,.038),DARK)
    for i in range(15):
        box((0,18+PITCH*i,2.69),(4.266,.051,.084),'metal:575C5E')


def desk_panel(x,y,z,s,w,h,depth,trim):
    """Tapered back, sub-frame, thin satin border and recessed black mask."""
    def rim(t,r):
        return [(x+s*t,y+s*j*(w/2-r),z+k*(h/2-r))
                for j,k in ((-1,-1),(1,-1),(1,1),(-1,1))]
    d=depth*.5
    ring=rim(-d,.027)
    quad(*reversed(ring),'22262A')
    for t,r,mat in ((-d+.028,0,'313538'),(d-.003,0,'1B1D20'),
                    (d,.003,'metal:70767A'),(d-.005,trim,'10141B')):
        edge=rim(t,r)
        for i in range(4):
            quad(ring[i-1],ring[i],edge[i],edge[i-1],mat)
        ring=edge


def monitors(x,y):
    # Housing and exchangeable number plates are separate from all pixels.
    for s in FACES:
        for t in ROWS:
            b,d=plate_axis(t),layout(t)[1]
            desk_panel(x+s*2.329,d,2.309,s,*LCD)
            desk_panel(x+s*2.302,b,2.465,s,*PLATE)
            side(x+s*2.355,b-s*.0425,2.465,s*.001,.2,INK)
            # Activity indicator on the one metal keeper below the number.
            box((x+s*2.294,b,2.341),(.118,.132,.031),'24282A')
            box((x+s*1.496,d,2.714),(.191,.756,.048),GRAPHITE)
            # Real under-canopy light even while a common-use LCD sleeps.
            top(x+s*1.496,d,2.688,-.17,.718,COOL)
        # Folded cable channel behind the luminous lip. Vertical ties and
        # the satin lower reveal are visible through the space below the TV.
        # Fold the upper corner across a 7 mm return along the whole channel.
        section(x,30,s,23.946,((1.340,1.951),(1.488,1.951),(1.488,2.075),
                               (1.347,2.075),(1.340,2.068)),'8D9090')
        box((x+s*1.487,30,1.964),(.02,23.958,.018),'515658')
        box((x+s*1.491,30,1.951),(.021,23.954,.010),'metal:B2B5B5')
        for j,t in enumerate(ROWS):
            b,d=layout(t)
            side(x+s*1.489,b,2.021,s*.011,.096,DARK)
            if j%2:
                u=d-.096
                box((x+s*1.271,u,2.014),(.16,.095,.059),GRAPHITE)
                box((x+s*1.426,u,2.366),(.061,.041,.589),GRAPHITE)
        # Cable trough, edge seams and four flush service access lids.
        box((x+s*2.531,y,3.002),(.039,24.162,.026),DARK)
        for j in range(1,7):
            side(x+s*2.237,18+2*PITCH*j,2.499,s*.008,.70,'525452')


def outlet(x,y,z,s):
    # Curved jet nozzles with a dark ball, rolled aluminium surround and
    # genuinely recessed throat. The rim emerges from the cylindrical duct.
    sectors=16
    def lip(u,r):
        return [(x+s*u,y+r*cos(i*2*pi/sectors),z+s*r*sin(i*2*pi/sectors))
                for i in range(sectors)]
    faces=[(i,(i+1)%sectors,(i+1)%sectors+sectors,i+sectors) for i in range(sectors)]
    # The dark direction ball is nested in matte alloy. Only the narrow
    # outer edge is bare aluminium, avoiding a mirror-bright cone on the duct.
    a=lip(2.553,.102)
    for u,r,mat in ((2.598,.098,'353E46'),(2.603,.089,'7B8790'),
                    (2.612,.071,'A6A5A0'),(2.614,.041,'7B8083'),(2.598,.034,'23272B')):
        b=lip(u,r)
        kit.cur.add(a+b,faces,mat,sectors)
        a=b
    kit.cur.add(a,[tuple(range(sectors))],'101319')


def ductwork(x,y):
    for s in FACES:
        for d in (-PITCH*.25,PITCH*.25):
            outlet(x,y+d,3.448,s)
        # A pressed band wraps the exposed part of the blue duct.
        def lip(t):
            start=-5 if s>0 else 7
            return [(x+s*2.36+.236*cos(j*pi/12),t,3.448+.236*sin(j*pi/12))
                    for j in range(start,start+15)]
        y0=y-PITCH*.5
        kit.cur.add(lip(y0)+lip(y0+.027),
                    [(j,j+15,j+16,j+1) for j in range(14)],'306589',14)
        beam((x+s*1.81,y0+.014,3.21),(x+s*2.36,y0+.014,3.498),.034,.046,STEEL)


def transport(x,y,s):
    """One inclined rubber web, flanged cheeks and a flush floor sill."""
    # Luggage meets a low threshold. The infeed rises into the island's
    # cross-belt, not the face of a chest-high box. The paired rails are
    # separated by 6 mm and the opening is 566 mm wide.
    section(x,y,s,.585,((.779,0),(2.70,0),(2.70,.024),(.779,.496)),'303437')
    section(x,y,s,.566,((.775,.495),(2.697,.028),(2.714,.041),
                         (2.697,.068),(2.665,.078),(.775,.544)),'202226')
    section(x,y,s,.617,((2.681,0),(2.766,0),(2.754,.027),
                         (2.702,.044),(2.681,.035)),'metal:ABABA5')
    # Rolled nose, flat satin outside, dark liner. Each rail follows the
    # actual belt gradient rather than stopping square at the front.
    rail=((.775,0),(2.709,0),(2.709,.106),(2.701,.137),(2.683,.158),
          (2.651,.173),(.775,.637))
    for j in FACES:
        section(x,y+.297*j,s,.026,rail,'metal:959A9A')
        # A small non-slip rubber strip just inside the nose.
        # Seat the strip in the 1 mm channel, clear of the rubber's
        # side plane even when the station is mirrored across the island.
        u=.2835*j
        band=[(x+s*2.69,y+u,.054),(x+s*2.69,y+u,.105),
              (x+s*1.10,y+u,.496),(x+s*1.10,y+u,.455)]
        quad(*(band if j==s else band[::-1]),'36393B')


def feed_pair(x,b):
    for s in FACES:transport(x,b,s)


def tread(x,y):
    # The fine raised ribs only exist in the immediate walking area.
    # Two sets of ribs are moulded to the sloping web.
    b,_=layout(y)
    grade=(.544-.078)/(2.665-.775)
    for s in FACES:
        for direction in FACES:
            for j in range(-2,16):
                # Intersect diagonals with the actual opening between rails.
                u=2.482-j*.086
                low=max(-.278,(1.54-u)/.71)
                high=min(.278,(2.656-u)/.71)
                if high<=low:continue
                def point(v,k):
                    t=u+.71*v+k
                    return (x+s*t,b+direction*v,.0797+direction*.00018+(2.665-t)*grade)
                rib=[point(low,-.0024),point(high,-.0024),
                     point(high,.0024),point(low,.0024)]
                quad(*(rib if s!=direction else rib[::-1]),'343739')
        for j in FACES:
            # Short yellow tape on the top of the inner cheeks.
            quad(*[(x+s*u,b+.297*j+s*v,.174+(2.651-u)*.464/1.876)
                   for u,v in ((1.95,-.011),(2.213,-.011),(2.213,.011),(1.95,.011))],
                 'D6AC44')


def desks(x,y,s):
    """Fixed double-height carcass. A lowered writing deck faces the agents."""
    b,d=layout(y)
    # Dark kick with a retracting foot. Stainless edge forms a 9 cm toe.
    box((x+s*2.333,d,.044),(.631,.768,.088),'23262A',caps=(False,True))
    box((x+s*2.346,d,.47),(.682,.813,.775),'A8A69F')
    # The painted front returns inward above the lower bullnose.
    section(x,d,s,.812,((2.284,.84),(2.664,.84),(2.638,.882),
                         (2.587,1.034),(2.299,1.034)),'999891')
    # One slim front rail at elbow height and a thin writing shelf.
    section(x,d,s,.832,((2.591,.825),(2.684,.825),(2.703,.828),
                         (2.714,.840),(2.714,.854),(2.704,.865),
                         (2.59,.865)),'metal:ACABA6')
    ledge(x,d,s,1.061,2.226,2.721,.848)
    # Open kneehole below the monitor deck, with a steel modesty rail.
    box((x+s*1.972,d,.771),(.613,.797,.038),'979893')
    box((x+s*1.693,d,.741),(.043,.772,.04),GRAPHITE)
    for j in FACES:
        box((x+s*2.244,d+j*.398,.455),(.704,.024,.742),'metal:878C8D')
    # Raise the protective belt shroud over the moving web.
    box((x+s*.964,b,.798),(.31,.582,.528),'A6A8A5')
    side(x+s*1.121,b,.768,s*.556,.462,'535757')
    box((x+s*.969,b,1.063),(.353,.617,.045),GRAPHITE)


def clerk(x,y,s):
    """Workstation facing the employee, its connectors facing the visitor."""
    b,d=layout(y)
    p=1 if b>d else -1
    # The agent's screen is behind a raised customer ledge. It tilts
    # toward the reader, above an articulated mount on the lower deck.
    c=d-p*.145
    def rim(u,w,h):
        return [(x+s*(u+.132*k*h),c+s*j*w,1.098+k*h)
                for j,k in ((-1,-1),(1,-1),(1,1),(-1,1))]
    a=rim(1.866,.218,.128)
    quad(*reversed(a),'192229')
    for u,w,h,mat in ((1.884,.219,.129,'303337'),(1.892,.216,.126,'171B1F'),
                      (1.914,.153,.092,'33363A')):
        r=rim(u,w,h)
        for j in range(4):
            quad(a[j-1],a[j],r[j],r[j-1],mat)
        a=r
    quad(*a,'25292E')
    # A foot sits on the deck. The joint engages the tapered cover.
    box((x+s*1.921,c,.798),(.202,.209,.016),'383D41',caps=(False,True))
    beam((x+s*1.971,c,.802),(x+s*1.948,c,1.081),.062,.038,DARK)
    tube((x+s*1.932,c-.045,1.075),(x+s*1.932,c+.045,1.075),.029,'272B30',8)
    # Thermal unit with hinged lid and protected feed opening at the
    # employee edge. Its footprint stops before the LCD foot.
    c=d+p*.235
    profile=((1.698,.79),(2.006,.79),(2.012,.923),(1.997,.95),
             (1.776,.95),(1.711,.924),(1.698,.906))
    section(x,c,s,.272,profile,'AAAFAA')
    top(x+s*1.884,c,.952,.196,.254,'42474A')
    top(x+s*1.848,c,.954,.093,.218,'171E21')
    side(x+s*1.696,c,.859,-s*.214,.037,'23282A')
    # Strain relief, connector housing and a grommet, tied to the foot.
    c=d-p*.145
    for j in range(4):
        z=1.155-.009*j
        side(x+s*(1.917+(z-1.098)*.132),c+.083, z,s*.098,.004,'13171B')
    beam((x+s*1.919,c-.105,1.039),(x+s*1.971,c-.105,.973),.011,.012,BLACK)
    beam((x+s*1.971,c-.105,.973),(x+s*2.06,c-.064,.792),.011,.012,BLACK)
    top(x+s*2.06,c-.064,.792,.039,.051,DARK)


def details(x,y,s):
    """Short-range reveals and rail hardware, shared across like desks."""
    b,d=layout(y)
    p=1 if b>d else -1
    # Removable satin front between two upright folded returns. No
    # decorative vent pattern: E18/19 show an almost uninterrupted panel.
    side(x+s*2.689,d,.455,s*.798,.722,'565550')
    side(x+s*2.691,d,.451,s*.789,.709,'AEACA2')
    side(x+s*2.692,d,.665,s*.781,.003,'67665E')
    side(x+s*2.693,d,.116,s*.788,.022,'metal:92918D')
    side(x+s*2.716,d,.845,s*.798,.007,'metal:D5D5CC')
    for j in FACES:
        # A slender dark vertical gasket, the wrapped corner and the
        # termination of the lower bumper, all meeting the base.
        box((x+s*2.685,d+j*.399,.47),(.022,.018,.758),DARK)
        side(x+s*2.698,d+j*.399,.474,s*.008,.743,'metal:96948A')
        box((x+s*1.91,d+j*.398,.055),(.039,.023,.092),'424646')
        box((x+s*1.91,d+j*.398,.008),(.055,.031,.016),GRAPHITE,caps=(False,True))
        # Quarter-turn fastener and stamped foot recess.
        y0=d+j*.34
        tube((x+s*2.691,y0,.711),(x+s*2.694,y0,.711),.006,STEEL,8)
        side(x+s*2.695,y0,.711,s*.009,.0018,'393E3F')
        box((x+s*2.644,d+j*.33,.033),(.035,.063,.064),'323739')
        # Rolled termination of the bumper; a satin return along the flank.
        y0=d+j*.413
        box((x+s*2.555,y0,.837),(.222,.01,.059),'metal:A7A7A1')
        front(x+s*2.62,y0+j*.006,.838,-j*.012,.041,'525653')
    side(x+s*2.651,d,.065,s*.756,.018,'metal:686967')
    side(x+s*2.652,d,.012,s*.759,.013,'151B1D')
    # Roller bulkhead, a flexible bumper, and a single emergency stop
    # on the staff side. Never duplicate it on the paired shared rail.
    side(x+s*1.1225,b,.683,s*.513,.187,'1C2124')
    side(x+s*1.124,b,.852,s*.539,.009,'626566')
    top(x+s*.989,b,1.086,.221,.416,'666C6C')
    c=b-p*.242
    box((x+s*1.145,c,.973),(.064,.078,.084),'D2AB43')
    tube((x+s*1.175,c,.973),(x+s*1.20,c,.973),.026,'962820',8)
    tube((x+s*1.195,c,.973),(x+s*1.21,c,.973),.034,'B43428',8)
    # No suspended tool or protruding switch in the passenger opening.
    side(x+s*1.127,b+p*.146,.934,s*.098,.022,'404549')


def scale(x,t,s,active):
    """Weighing indicator on the belt end of the passenger writing ledge."""
    b,d=layout(t)
    p=1 if b>d else -1
    c=d+p*.281
    # A short wedge. The display bounds follow the slope of the ABS case.
    shape=((2.529,1.065),(2.672,1.065),(2.677,1.069),(2.677,1.075),
           (2.622,1.177),(2.614,1.184),(2.605,1.185),(2.556,1.185),
           (2.547,1.18),(2.526,1.146),(2.525,1.138),(2.525,1.071))
    n=len(shape)
    def rim_section(v,k):
        return [(x+s*(2.6+(u-2.6)*k),c+s*v,1.122+(z-1.122)*k) for u,z in shape]
    a=rim_section(.111,.931)
    kit.cur.add(a,[tuple(reversed(range(n)))],'383B3D')
    for v,k,mat in ((.107,1.,'535659'),(-.107,1.,'313437'),(-.111,.931,'535659')):
        r=rim_section(v,k)
        kit.cur.add(a+r,[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)],mat)
        a=r
    kit.cur.add(a,[tuple(range(n))],'383B3D')
    box((x+s*2.601,c,1.064),(.136,.205,.006),'171B20',caps=(False,True))
    def edge(u,q,offset):
        return (x+s*(2.678-.058*q+offset),c+s*u,1.072+.107*q)
    def rim(w,l,h,o):
        return [edge(-w,l,o),edge(w,l,o),edge(w,h,o),edge(-w,h,o)]
    a=rim(.106,.034,.976,.0015)
    for r,ink in ((rim(.103,.053,.954,.0048),'535758'),(rim(.091,.102,.911,.0033),INK)):
        for j in range(4):
            quad(a[j-1],a[j],r[j],r[j-1],ink)
        a=r
    screen(*r,'kg' if active else 'lcd_off')
    top(x+s*2.577,c,1.186,.035,.123,'262B2D')
    for j in range(3):
        top(x+s*2.577,c-.045+.021*j,1.187,.024,.016,'606463')
    if active:
        top(x+s*2.578,c+.039,1.188,.007,.031,'light:6BB29F')


def reader(x,t,s):
    """Flush passport reader, fitted at the assisted positions only."""
    b,d=layout(t)
    p=1 if b>d else -1
    c=d+p*.023
    # Frosted window separated from the work surface by two shallow lips.
    console(x+s*2.456,c,1.065,.233,.274,.008,.018,'4F5557')
    top(x+s*2.456,c,1.071,.217,.272,'1D2426')
    screen((x+s*2.56,c-s*.13,1.073),(x+s*2.56,c+s*.13,1.073),
           (x+s*2.361,c+s*.13,1.073),(x+s*2.361,c-s*.13,1.073),'scan')
    box((x+s*2.348,c,1.082),(.012,.272,.024),'313C3F')
    top(x+s*2.569,c,1.071,.004,.089,'light:7EC6A1')


def shield(x,b,s,p):
    """A transparent half door with a cut-out suitcase, no opaque backing."""
    outline=[(-.276,.13),(.263,.13),(.263,1.008),(-.199,1.008),
             (-.238,.998),(-.263,.973),(-.276,.936)]
    rim=[(x+s*2.527,b+p*u,h) for u,h in outline]
    face=tuple(range(len(rim)))
    kit.cur.add(rim,[face if s==p else face[::-1]],'glass:4584A3')
    # Each adjacent pair of light strips shares its mitre. The long
    # hinge edge has no strip, so both ends there remain square.
    normals=[]
    for (u,h),(v,z) in zip(outline,outline[1:]+outline[:1]):
        du,dz=v-u,z-h
        length=(du*du+dz*dz)**.5
        normals.append((-dz/length,du/length))
    inset=[]
    for i,(u,h) in enumerate(outline):
        a,c=normals[i-1] if i!=2 else (0,0)
        d,e=normals[i] if i!=1 else (0,0)
        k=.007/(1+a*d+c*e)
        inset.append((u+k*(a+d),h+k*(c+e)))
    for i in range(len(rim)):
        if i==1:continue
        j=(i+1)%len(rim)
        edge=[outline[i],outline[j],inset[j],inset[i]]
        if s!=p:edge.reverse()
        quad(*[(x+s*2.531,b+p*q,r) for q,r in edge],
             'light:61CDF6' if i else STEEL)
    for h in (.265,.902):
        box((x+s*2.526,b+p*.245,h),(.037,.061,.06),'A1ADAE')
    # This is a white decal. The arrow and the gaps before the two side
    # grips are unprinted glass, preserving the moving background.
    u=x+s*2.533
    ink='C5EAF0'
    for j in FACES:
        side(u,b+j*.11225,.632,s*.0205,.226,ink)
        side(u,b+j*.046,.770,s*.012,.050,ink)
    side(u,b,.801,s*.104,.012,ink)
    side(u,b,.499,s*.238,.009,'light:78DBF4')
    # Horizontal spans of the unprinted down arrow at each break in slope.
    for bottom,top,w0,w1 in ((.519,.55,0,0),(.55,.616,0,.058),
                             (.616,.635,.058,.058),(.635,.699,.013,.013),
                             (.699,.745,0,0)):
        if w0==w1==0:
            side(u,b,(bottom+top)/2,s*.204,top-bottom,ink)
        else:
            for j in FACES:
                section_outline=((w0,bottom),(.102,bottom),(.102,top),(w1,top))
                if j!=s:section_outline=section_outline[::-1]
                quad(*[(u,b+j*r,h) for r,h in section_outline],ink)


def automatic(x,t,s):
    """KIX common-use retrofit: one infeed and one tilted touch unit.

    The portal straddles the live belt, with the blue edge and suitcase icon
    on the near shield. The reader is on the conveyor side of the white bay;
    the opposing station mirrors the hardware only, never the screen text.
    """
    b,d=layout(t)
    p=1 if b>d else -1
    # Side enclosure and raised rail on the unused side, independent
    # sliding maintenance doors instead of a box resting on a normal desk.
    box((x+s*1.773,d,.049),(1.442,.801,.098),'2B3034',caps=(False,True))
    section(x,d,s,.835,((1.041,.097),(2.496,.097),(2.496,1.441),
                         (2.42,1.521),(1.041,1.521)),'CDCFCA')
    side(x+s*2.498,d,.758,s*.79,1.299,'A7A9A6')
    side(x+s*2.50,d,.752,s*.784,1.279,'D8D9D2')
    # Ink-black scanning tunnel, folded white crown and soft corner
    # where the top rail meets the reader jamb.
    for j in FACES:
        u=b+j*.294
        box((x+s*1.46,u,.883),(1.23,.030,1.22),'494F52')
        box((x+s*2.038,u,.823),(.112,.031,1.334),'C6C9C9')
    section(x,b,s,.625,((.851,1.352),(2.131,1.352),(2.156,1.383),
                         (2.156,1.491),(2.129,1.521),(.851,1.521)),WHITE)
    # The other end of the incline terminates at the belt curtain.
    side(x+s*.865,b,.938,s*.562,.838,'20262B')
    box((x+s*1.737,b,1.347),(.403,.489,.034),'353D43')
    top(x+s*1.799,b,1.328,-.023,.364,'light:9DD6E5')
    # The gate is fastened at the shared edge between two infeeds. Its
    # other end is clipped round; cyan light travels only along the edge.
    shield(x,b,s,p)
    jamb=b+p*.271
    box((x+s*2.265,jamb,.856),(.506,.066,1.362),'D2D4CF')
    section(x,b,s,.61,((2.128,1.365),(2.496,1.39),(2.536,1.413),
                       (2.536,1.528),(2.128,1.528)),'D9DBD5')
    if p>0:
        # A single lens covers the paired passage divider. Brushed white
        # ABS return, tinted acrylic and a narrower blue core inside it.
        centre=b+PITCH/2-.544
        def lens(u,w,h,r):
            return [(x+s*u,centre+s*v,1.46+z) for v,z in
                    ((-w+r,-h),(w-r,-h),(w,-h+r),(w,h-r),
                     (w-r,h),(-w+r,h),(-w,h-r),(-w,-h+r))]
        edge=lens(2.525,.119,.067,.009)
        for u,w,h,r,color in ((2.541,.118,.065,.013,'D7D9D7'),
                             (2.547,.107,.058,.016,'C3CDDE'),
                             (2.548,.092,.046,.01,'8DA4D2')):
            e=lens(u,w,h,r)
            for i in range(8):
                quad(edge[i-1],edge[i],e[i],e[i-1],color)
            edge=e
        kit.cur.add(edge,[tuple(range(8))],'light:4E7CF8')
    # Rounded inside corner where the black insert meets the portal.
    for j in FACES:
        edge=b+j*.27
        quad((x+s*2.138,edge,1.224),(x+s*2.138,edge-j*.086,1.369),
             (x+s*2.138,edge-j*.086,1.38),(x+s*2.138,edge,1.38),WHITE)
    for j in range(8):
        side(x+s*.87,b,1.025+.037*j,s*.539,.009,'474D52')
    # Follow the web down to the jamb. Neither edge intrudes into a bag.
    for j in FACES:
        rail=b+j*.276
        beam((x+s*.972,rail,.538),(x+s*2.183,rail,.24),.013,.014,'63757A')
    # The narrow servicing door beside the reader has a keyed latch.
    side(x+s*2.503,d-p*.211,.74,s*.353,1.298,'B8BDB8')
    side(x+s*2.505,d-p*.211,.74,s*.342,1.282,'D7D8D2')
    side(x+s*2.507,d-p*.325,1.199,s*.028,.086,'868985')
    # The tablet and optical reader share a continuous sloped bezel.
    c=d+p*.156
    section(x,c,s,.409,((2.47,.631),(2.671,.631),(2.694,.637),
                         (2.708,.654),(2.711,.674),(2.711,1.033),
                         (2.585,1.42),(2.565,1.439),(2.544,1.444),
                         (2.47,1.444)),'D1D4D0')
    side(x+s*2.713,c,.846,s*.375,.379,'191E23')
    def pane(u,h,f):
        return (x+s*(2.711-.126*(h-1.033)/.387+f),c+s*u,h)
    def rim(w,lo,hi,f):
        return (pane(-w,lo,f),pane(w,lo,f),pane(w,hi,f),pane(-w,hi,f))
    edge=rim(.188,1.033,1.41,.002)
    for a,mat in ((rim(.178,1.047,1.399,.008),'2C3338'),
                  (rim(.1615,1.118,1.336,.006),'151B20')):
        for j in range(4):quad(edge[j-1],edge[j],a[j],a[j-1],mat)
        edge=a
    screen(*edge,'bagui')
    # Camera and receipt cassette recessed below the narrow touchscreen.
    quad(*rim(.048,1.366,1.393,.012),'090E14')
    quad(*rim(.008,1.372,1.388,.013),'2A485D')
    quad(*rim(.072,1.066,1.073,.012),'light:80C9C6')
    # Raised thermal printer hood. The feed is set back from the lip.
    section(x,c,s,.326,((2.7,.934),(2.72,.934),(2.745,.946),
                         (2.746,.962),(2.727,.975),(2.70,.975)),'292E32')
    side(x+s*2.715,c,.907,s*.301,.116,'0C1014')
    side(x+s*2.718,c,.864,s*.261,.014,'5B6467')
    side(x+s*2.747,c,.952,s*.221,.005,STEEL)
    side(x+s*2.717,c,.766,s*.081,.052,'1F2E36')
    side(x+s*2.718,c,.766,s*.034,.019,'5D686B')
    section(x,c,s,.281,((2.71,.833),(2.762,.819),(2.762,.833),
                        (2.71,.856)),'25292C')
    side(x+s*2.719,c,.727,s*.094,.007,'light:40C7C3')
    side(x+s*2.509,d-p*.325,1.213,s*.017,.031,DARK)


def tray_stack(x,t,s,yellow):
    """A nested stack on a low roll-out cradle at the end of a drop bank."""
    b,d=layout(t)
    p=1 if b>d else -1
    # Green near D15; the E row photo has yellow returns at intervals.
    shell,rim,edge,well,slot=(('C6A01F','D4AF32','D0AB2D','8B6B0D','674F14')
        if yellow else ('297A46','429358','318252','1D5A32','112F25'))
    v=d-p*.222
    for j in FACES:
        y=v+.119*j
        tube((x+s*2.592,y-.014,.031),(x+s*2.592,y+.014,.031),.031,BLACK,8)
        box((x+s*2.592,y,.064),(.059,.033,.063),DARK)
    box((x+s*2.594,v,.09),(.186,.324,.026),GRAPHITE)
    section(x,v,s,.301,((2.503,.102),(2.635,.102),(2.703,.925),
                         (2.674,.972),(2.526,.972),(2.503,.94)),shell)
    side(x+s*2.704,v,.912,s*.224,.069,well)
    side(x+s*2.706,v,.91,s*.188,.045,slot)
    for j in FACES:
        beam((x+s*2.636,v+.145*j,.12),(x+s*2.707,v+.145*j,.929),
             .021,.026,edge)
    for k in range(3):
        h=.776+k*.039
        u=2.635+.068*(h-.102)/.823
        box((x+s*(u+.005),v,h),(.024,.305,.014),rim)
    top(x+s*2.602,v,.974,.123,.272,well)
    top(x+s*2.602,v,.976,.095,.226,slot)


def projector_shelf(x,y,s):
    """Short rolled canopy connecting the curb pylon to its fascia."""
    u=x+s*2.32
    box((u,y+.21,2.825),(.55,1.091,.127),'737572')
    box((u,y+.209,2.908),(.612,1.108,.047),'metal:ABA99F')
    tube((x+s*2.618,y-.346,2.906),(x+s*2.618,y+.764,2.906),.033,STEEL,10)
    # The D1 photograph shows a central lens and two sand-coloured
    # cylinders on U brackets. Their individual tilt follows the support.
    for j in (-1,0,1):
        t=y+j*.191
        box((x+s*2.449,t,2.94),(.15,.129,.017),GRAPHITE,caps=(False,True))
        for k in FACES:
            beam((x+s*2.451,t+k*.063,2.939),
                 (x+s*2.47,t+k*.063,3.046),.014,.018,'A4A297')
        def axis(d):
            return (x+s*(2.457+d),t+j*d*.362,3.048+d*(.136 if j else -.15))
        body='AA976F' if j else 'B4B3AA'
        tube(axis(-.105),axis(.098),.066,body,12)
        tube(axis(.098),axis(.102),.056,'786E57' if j else '262829',12)
        tube(axis(.102),axis(.106),.035,'948568' if j else 'C8C7BB',10)
        if j:
            tube(axis(.106),axis(.109),.007,'302B24',6)


def caps(x,y):
    for k in FACES:
        t=y+12*k
        signY=t+.158*k
        # Service room behind the money changer / check-in machines.
        box((x,t+.084*k,1.353),(3.128,.136,2.706),'BFC6C6',caps=(False,True))
        box((x,signY,.102),(3.156,.033,.204),DARK,caps=(False,True))
        box((x,signY+k*.016,.126),(3.146,.019,.069),SILVER)
        box((x,t+.153*k,2.578),(3.136,.236,.148),GRAPHITE)
        box((x,t+.192*k,2.651),(3.192,.173,.041),LAMP)
        box((x,t+.13*k,2.898),(3.73 if k<0 else 5.09,.121,.22),DARK)
        front(x,t+.196*k,2.891,3.67 if k<0 else -4.94,.117,STEEL)
        for s in FACES:
            u=x+s*1.536
            box((u,signY+k*.012,1.35),(.078,.073,2.492),SILVER)
            # Narrow pressed aluminium returns. Only equipped end walls get
            # a blue wayfinding insert. Other uprights stay neutral.
            box((x+s*1.329,t+.174*k,1.352),(.178,.044,2.328),GRAPHITE)
            v=signY+k*.041
            front(x+s*1.329,v,1.36,-k*.154,2.274,'96A2A4')
            for j in range(6):
                front(x+s*1.329,v+k*.002,.335+.024*j,-k*.103,.011,DARK)
            # Twin brackets end at the shoe, not inside the acrylic case.
            box((x+s*.526,t+.183*k,3.083),(.073,.153,.156),DARK)
            box((x+s*.526,t+.184*k,3.161),(.138,.204,.024),STEEL)

            edge=t+PITCH if k<0 else t
            tube((x+s*2.36,edge,3.448),(x+s*2.36,edge+k*.146,3.448),.237,STEEL,16)
            tube((x+s*2.36,edge+k*.146,3.448),(x+s*2.36,edge+k*.165,3.448),.217,DUCT,16)
            tube((x+s*2.36,edge+k*.165,3.448),(x+s*2.36,edge+k*.174,3.448),.179,'metal:28729B',16)
            if k<0:
                projector_shelf(x,PYLON_Y,s)
                continue
            # Concealed projectors are set inward from the shiny air supply.
            a=x+s*1.431
            w=t-.239*k
            box((a,w,3.285),(.319,.351,.129),DARK)
            beam((a,w,3.313),(a,w-.14*k,3.556),.112,.097,STEEL)
            beam((a,w-.056*k,3.49),(a,w-.277*k,3.746),.394,.378,'metal:B8A367')
            beam((a,w-.277*k,3.746),(a,w-.297*k,3.772),.348,.34,LAMP)


def access_point(x,y,z,s,k):
    """White rounded access point on D's lintel and between E11 and E12."""
    def p(u,v,h):
        return (x-k*u+s*h,y+s*u+k*h,z+v)
    def ring(h,r):
        def power(a):
            return abs(a)**.66*(1 if a>0 else -1)
        return [p(r*power(cos(i*pi/8)),r*1.066*power(sin(i*pi/8)),h)
                for i in range(16)]
    # The rear socket enters the fascia. A single green status light is
    # below the printed inventory label, as in the close-up of E11/E12.
    a=ring(-.011,.068)
    for h,r,ink in ((.014,.082,'4C5050'),(.029,.082,'BBB9B2'),
                    (.042,.076,'CECDC5'),(.049,.057,'D3D1C9')):
        b=ring(h,r)
        kit.cur.add(a+b,[(j,(j+1)%16,(j+1)%16+16,j+16)
                         for j in range(16)],ink,16)
        a=b
    kit.cur.add(a,[tuple(range(16))],'D8D6CC')
    for u,v,w,h,t,mat in ((0,-.042,.062,.012,.05,'B8BAB8'),
                          (-.018,-.042,.019,.009,.051,'5D605E'),
                          (0,-.071,.011,.003,.047,'light:65C9A5')):
        quad(p(u-w/2,v-h/2,t),p(u+w/2,v-h/2,t),
             p(u+w/2,v+h/2,t),p(u-w/2,v+h/2,t),mat)


def self_checkin_link(x,letter):
    """Four 16:9 cassettes on the bridge between the two first pylons."""
    y=PYLON_Y+.021
    z=2.502
    box((x,y+.165,2.534),(3.912,.311,.649),'737472')
    box((x,y+.156,2.204),(3.875,.342,.041),'metal:9C9F9C')
    box((x,y+.065,2.179),(3.722,.045,.012),COOL)
    box((x,y+.137,2.881),(3.922,.465,.068),'metal:A9A79D')
    tube((x-2.103,y-.093,2.881),(x+2.103,y-.093,2.881),.036,STEEL,12)
    for n,offset in enumerate((-1.429,-.589,.589,1.429),1):
        u=x+offset
        box((u,y+.009,z),(.373,.123,.195),DARK)
        lightbox((u,y-.087,z),.8,.4605,(0,-1),'dep_link_'+letter+str(n),
                 depth=.084,trim=.012)
    if letter=='C':return
    access_point(x,y+.008,z+.016,0,-1)
    s,i=(-1,10) if letter=='E' else (1,6)
    access_point(x+s*2.236,ROWS[i]+PITCH/2,2.43,s,0)


def exchange(x,y):
    # The right-hand end panel in nkh_6 has a short landscape print above
    # the vented recycling unit. No display glass or rate ticker on the paper.
    lightbox((x,y-.015,1.552),2.284,1.113,(0,-1),'dep_currency',
             depth=.053,trim=.019)
    # A hairline separates the printed header from the recessed chart.
    box((x,y-.042,1.561),(2.249,.008,.012),CHROME)
    for j in FACES:
        box((x+j*1.162,y-.026,1.555),(.035,.049,1.145),SILVER)


def service_return(x,y):
    # Divided collection apertures, folded rim and four hatch doors. This
    # low service unit is visible under the end panels in nkh_6.
    console(x,y-.159,.316,1.694,.336,.568,.027,'C4CBC9')
    console(x,y-.161,.615,1.745,.36,.051,.03,STEEL)
    console(x,y-.149,.039,1.639,.306,.078,.021,DARK)
    front(x,y-.331,.341,1.64,.453,'647279')
    for i in range(4):
        u=x+(i-1.5)*.41
        front(u,y-.334,.34,.401,.445,'D3D6D2')
        front(u,y-.336,.352,.308,.314,GRAPHITE)
        front(u,y-.339,.351,.283,.292,'52616A')
        for z in (.241,.267,.293,.319):
            front(u,y-.341,z,.226,.008,DARK)
        top(u,y-.166,.643,.294,.189,'metal:727D80')
        top(u,y-.166,.645,.263,.16,BLACK)
    block(x-.874,y-.345,x+.874,y+.023,0)


def service_panels(x,y,z):
    """Folded equipment doors; no empty poster cards at the curb."""
    box((x,y-.011,z),(2.264,.046,1.113),GRAPHITE)
    for s in FACES:
        u=x+s*.565
        box((u,y-.039,z),(1.115,.025,1.087),'767E80')
        front(u,y-.053,z,1.093,1.069,'858989')
        # The angled blades stand in front of a dark filter and are
        # stopped short of the latch side of each panel.
        v=u+s*.041
        front(v,y-.054,z+.009,.879,.711,'32393E')
        for j in range(22):
            h=z-.339+j*.032
            quad((v-.434,y-.068,h),(v+.434,y-.068,h),
                 (v+.434,y-.055,h+.024),(v-.434,y-.055,h+.024),'5D666B')
        front(v,y-.055,z+.39,.897,.019,'metal:999F9F')
        v=u-s*.49
        box((v,y-.057,z-.022),(.061,.017,.19),GRAPHITE)
        front(v,y-.067,z-.023,.041,.143,'212932')
        box((v,y-.069,z-.019),(.018,.017,.149),SILVER)
        for j in FACES:
            v=u+s*.532
            box((v,y-.056,z+j*.389),(.025,.012,.11),STEEL)
            for h in (-.033,.033):front(v,y-.063,z+j*.389+h,.011,.011,DARK)


def drop_return(x,t,s):
    """A recessed passage panel between adjacent automated pairs only."""
    # D and E are continuous white runs in the August 2025 installation
    # views. The narrow gap between manual desks remains open for agents.
    box((x+s*1.827,t,.05),(1.346,.489,.10),'333638')
    section(x,t,s,.491,((1.05,.097),(2.496,.097),(2.496,1.441),
                         (2.42,1.521),(1.05,1.521)),'C6C9C5')
    side(x+s*2.497,t,.791,s*.452,1.306,'8E9392')
    side(x+s*2.5,t,.792,s*.443,1.292,'CFD1CE')
    box((x+s*2.505,t,.764),(.018,.443,.012),'9C9F9F')
    side(x+s*2.507,t+s*.157,1.147,s*.059,.106,'707776')
    side(x+s*2.509,t+s*.157,1.147,s*.047,.093,'434849')
    box((x+s*2.514,t+s*.157,1.165),(.018,.025,.037),SILVER)
    for j in FACES:
        box((x+s*2.51,t-s*.213,.776+.451*j),(.021,.016,.077),STEEL)


def end_wall(x,letter,has_drop):
    # Install the historical flight list once, on the accessible end wall.
    y=17.833
    if letter in 'CDE':self_checkin_link(x,letter)
    if letter=='E':
        exchange(x,y)
    elif letter in 'BDF':
        service_panels(x,y,1.55 if letter=='D' else 1.86)
    else:
        box((x,y-.01,1.776),(2.251,.036,1.242),GRAPHITE)
        for j in FACES:
            u=x+j*.555
            front(u,y-.031,1.776,1.105,1.214,'8F9EA3')
            front(u,y-.035,1.778,1.099,1.206,'glass:73949D')
            front(u,y-.037,1.307,.859,.012,STEEL)
    if letter in 'DE':
        # nkh_6 shows a single narrow strip on the outer jamb of each bay.
        # The jambs facing the central passage remain unmarked.
        outer=1 if letter=='E' else -1
        lightbox((x+outer*1.329,y-.052,1.655),.163,.915,(0,-1),'dep_arrow',
                 depth=.039,trim=.009)
        service_return(x,y)
    # One LCD in the end housing. Mark the D/E islands with drop facilities.
    k=1 if letter in 'BDEF' else -1
    t=42.189
    if k<0:
        # Service brackets space the monitor clear of the glazed doors.
        t=17.741
        block(x-.817,17.697,x+.817,17.79,0)
    display_z=1.372 if k>0 else 1.59 if has_drop else 1.771
    # Clear the folded self-service sign on the approach to island A.
    if letter=='A':display_z=2.205
    lightbox((x,t,display_z),1.596,.914,(0,k),
             'dep_lcd_'+letter,depth=.077,trim=.018)
    if has_drop:
        lightbox((x,42.182,2.136),2.34,.458,(0,1),'dep_baggage',
                 depth=.058,trim=.018)
    if k<0:
        for j in FACES:
            box((x+j*.605,t+.035,display_z),(.096,.08,.416),DARK)
    if k<0:
        # The C island gained its self-drop header. Shorten the returns
        # under it, preserving the door reveal and the slab-mounted handles.
        h=1.503 if has_drop else 1.813
        z=.3515+h*.5
        for j in FACES:
            u=x+j*.491
            front(u,42.161,z,-.971,h,GRAPHITE)
            front(u,42.163,z,-.958,h-.007,'A0AAAA')
            box((x+j*.047,42.18,1.098),(.023,.035,.158),CHROME)


def kiosk_body(x,y,h0,h1,w,d,r,ink):
    """One folded sheet with a narrow edge roll and radiused corners."""
    def ring(h,f):
        out=[]
        for j,(i,k) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for t in range(4):
                a=j*pi/2+t*pi/6
                out.append((x+i*(w/2-r)+(r-f)*cos(a),y+k*(d/2-r)+(r-f)*sin(a),h))
        return out
    lo,hi=ring(h0,.003),ring(h1,.003)
    a=ring(h0+.004,0)
    b=ring(h1-.004,0)
    faces=[(i,(i+1)%16,(i+1)%16+16,i+16) for i in range(16)]
    kit.cur.add(lo+a,faces,'898F8E')
    kit.cur.add(a+b,faces,ink,16)
    kit.cur.add(b+hi,faces,'D0D0CB')
    kit.cur.add(lo,[tuple(reversed(range(16)))],GRAPHITE)
    kit.cur.add(hi,[tuple(range(16))],ink)


def output_slot(x,y,z,w,h):
    """Shadowed receipt throat with folded sides and a polished return."""
    # Seat the lip 1 mm into the fascia. The rear of the old lip coincided
    # with the drawer backing 3 mm in, including on the paired angled kiosks.
    box((x,y-.005,z),(w,.012,h),'464C4C')
    front(x,y-.012,z,w-.009,h-.01,'161B21')
    # A 9 mm inset is visible beside the sides and under the upper lip.
    for j in FACES:
        box((x+j*(w-.007)/2,y-.014,z),(.005,.019,h-.006),'metal:72787A')
    box((x,y-.015,z+h/2-.006),(w-.012,.017,.005),'metal:979B9D')
    box((x,y-.019,z-h/2+.004),(w-.006,.026,.006),'metal:9EA1A2')
    front(x,y-.014,z-.002,w*.76,.006,'090B10')


def kiosk(x,y):
    """Free-standing common-use kiosk, as at the D island approach."""
    console(x,y,.043,.57,.561,.086,.05,DARK)
    kiosk_body(x,y+.014,.081,.858,.551,.538,.036,'C5C7C2')
    # Lower removable printer drawer and a broad, uninterrupted upper cowl.
    front(x,y-.257,.411,.483,.693,'9FA4A2')
    front(x,y-.26,.411,.476,.685,'CECEC8')
    kiosk_body(x,y-.016,.836,.963,.566,.604,.047,'D7D8D2')
    kiosk_body(x,y-.016,.963,.986,.569,.608,.047,'D2D4CE')
    # A broad bag-tag output and separate paper slot under the overhang.
    # The reader at the upper right has a green slit in its own mask.
    output_slot(x-.089,y-.26,.712,.259,.053)
    output_slot(x+.134,y-.26,.712,.149,.048)
    output_slot(x+.188,y-.317,.903,.104,.073)
    front(x+.188,y-.33,.918,.059,.003,'light:63BD98')
    front(x+.188,y-.332,.885,.037,.003,'6B6E73')
    for j in FACES:
        u=x+j*.215
        tube((u,y-.259,.171),(u,y-.264,.171),.006,'metal:737879',8)
        front(u,y-.265,.171,.008,.0015,'232931')
        for k in FACES:
            front(u,y-.265,.171+k*.002375,.0015,.00325,'232931')
    tube((x+.188,y-.258,.568),(x+.188,y-.267,.568),.013,CHROME,12)
    front(x+.188,y-.268,.568,.003,.013,BLACK)
    for j in range(5):
        front(x-.13,y-.262,.213+j*.013,.139,.005,'616769')
    # Keep the entire passport guide ahead of the inclined screen lip.
    scan=y-.172
    console(x,scan,.99,.23,.191,.008,.014,GRAPHITE)
    top(x,scan,.995,.211,.167,INK)
    screen((x-.099,scan-.076,.996),(x+.099,scan-.076,.996),
           (x+.099,scan+.076,.996),(x-.099,scan+.076,.996),'scan')
    top(x,scan-.088,.996,.116,.005,'light:89C5BB')
    for j in FACES:
        u=x+j*.203
        tube((u,y+.105,.986),(u,y+.105,1.242),.029,BLACK,10,caps=(False,True))
        tube((u,y+.105,.986),(u,y+.105,1.005),.035,DARK,10,caps=(False,True))
        beam((u,y+.105,1.175),(u,y-.01,1.233),.042,.055,BLACK)
        front(u,y+.284,.752,-.035,.086,STEEL)
    # The tablet follows the sightline of a standing visitor. One optical
    # surface, with its edge leaning away by about 28 degrees from vertical.
    def rim(w,h,t):
        return [(x+u*w,y+.016+v*h*.474+t*.880,1.299+v*h*.880-t*.474)
                for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    a=rim(.238,.155,.081)
    quad(*reversed(a),'33373A')
    for w,h,t,mat in ((.282,.206,.044,'24292D'),(.282,.206,.004,'191C21'),
                      (.277,.201,-.002,'metal:51595B'),(.2465,.176,0,'111318')):
        r=rim(w,h,t)
        for j in range(4):quad(a[j-1],a[j],r[j],r[j-1],mat)
        a=r
    screen(*a,'kiosk')
    front(x,y+.286,.479,-.487,.609,'9AA19E')
    for j in range(5):
        front(x,y+.288,.598-j*.029,-.314,.009,'4A5053')


def blue_kiosk(x,y):
    """A17 pair. The pink fascia, blue printer and reader share a dark wrap."""
    blue,navy,pink='23629A','1D2744','C74B76'
    # Levelling feet, a recessed toe plate, and the two round lower corners.
    for s in FACES:
        for v in (-.221,.182):
            tube((x+s*.193,y+v,0),(x+s*.193,y+v,.046),.035,BLACK,10)
    console(x,y-.02,.052,.464,.496,.051,.026,DARK)
    def drawer(w,r,lo,hi,front_y,rear_y,ink):
        edge=[(s*(w-r+r*cos(a)),lo+r+r*sin(a)) for s in FACES
              for a in [(j-6)*pi/12 for j in (range(7) if s>0 else range(6,-1,-1))]]
        section(x,y+(rear_y+front_y)/2,1,rear_y-front_y,edge+[(w,hi),(-w,hi)],ink)
    drawer(.268,.057,.064,.948,-.286,.250,navy)
    drawer(.255,.052,.073,.703,-.302,-.285,blue)
    sign((x-.014,y-.303,.428),.352,.080,(0,-1),'dep_kiosk_crest')
    tube((x+.205,y-.302,.466),(x+.205,y-.313,.466),.011,CHROME,12)
    front(x+.205,y-.3135,.466,.009,.002,BLACK)
    # The black throat sits behind the face of the printer. A notched
    # catch tray has a narrow right-hand shelf for the second paper size.
    front(x,y-.287,.733,.463,.061,'0D131B')
    for s in FACES:box((x+s*.242,y-.294,.733),(.026,.016,.060),blue)
    box((x,y-.294,.788),(.510,.016,.050),blue)
    ivory='D4D2C4'
    notch=[(-.052+.043*cos(i*pi/12),-.383+.043*sin(i*pi/12)) for i in range(12,-1,-1)]
    lip=[(-.225,-.383)]+notch+[(.108,-.383),(.12,-.346),(.218,-.346)]
    for (a,b),(c,d) in zip(lip,lip[1:]):
        left,right=(x+a,y+b,.717),(x+c,y+d,.717)
        extrusion([left,right,(x+c,y-.286,.717),(x+a,y-.286,.717)],(0,0,.008),ivory)
    for a,b,d in ((-.225,-.095,-.383),(-.009,.108,-.383),(.120,.218,-.346)):
        box((x+(a+b)*.5,y+d+.004,.731),(b-a,.008,.012),ivory,caps=(False,True))
    for a,b in ((-.221,-.375),(.104,-.375),(.214,-.338)):
        box((x+a,y+(b-.286)*.5,.733),(.008,-.286-b,.016),ivory,caps=(False,True))
    for a,w in ((-.074,.267),(.161,.096)):
        front(x+a,y-.288,.748,w,.009,'04060A')
    # Rising side cheeks butt against the angled pink frame. The vents are
    # on the rear service panel, clear of the optical opening.
    profile=((-.300,.948),(.250,.948),(.250,1.157),(.241,1.222),
             (.188,1.370),(.122,1.414),(-.100,1.000),(-.300,.957))
    for s in FACES:
        extrusion([(x+s*.260-.008,y+v,z) for v,z in profile],(.016,0,0),navy)
    back=((.012,.948),(.248,.948),(.248,1.156),(.239,1.218),(.218,1.329),(.178,1.347))
    extrusion([(x-.252,y+v,z) for v,z in back],(.504,0,0),GRAPHITE)
    for j in range(9):
        front(x,y+.249,1.102-j*.012,-.210,.006,'202830')
    for j in range(5):front(x,y+.251,.845-j*.025,-.326,.008,BLACK)
    front(x,y+.251,.501,-.423,.466,'354259')
    console(x,y-.0275,.885,.509,.549,.140,.005,blue)
    # Passport instructions and the adjacent mirrored optical window.
    console(x-.086,y-.191,.959,.165,.174,.008,.008,'111720')
    top(x-.086,y-.210,.965,.159,.124,BLACK)
    screen((x-.164,y-.270,.966),(x-.008,y-.270,.966),
           (x-.008,y-.150,.966),(x-.164,y-.150,.966),'scan')
    top(x-.086,y-.126,.964,.129,.038,'677787')
    top(x-.086,y-.126,.965,.129,.038,'glass:8FB4C4')
    top(x-.165,y-.261,.9655,.002,.003,'light:5490FA')
    # The card reader has two protruding finger grips, a guide and a hood.
    box((x+.154,y-.310,.876),(.101,.021,.095),'121923')
    front(x+.154,y-.322,.893,.091,.013,'04070C')
    for u,w in ((.119,.018),(.184,.037)):
        console(x+u,y-.336,.864,w,.043,.045,.005,BLACK)
        front(x+u,y-.358,.864,w-.006,.004,GRAPHITE)
    for u,z in ((-.107,.931),(.153,.931),(-.064,.787),(.179,.787)):
        front(x+u,y-.303,z,.038,.005,DARK)
    # Tablet-local coordinates: horizontal, uphill, outward. Independently
    # printed label above the inset screen, with a thin return on all sides.
    k=1/5**.5
    def point(u,v,t):
        return x+u,y+(v-2*t)*k,1.18+(2*v+t)*k
    def rim(w,lo,hi,t):
        return [point(u,v,t) for u,v in ((-w,lo),(w,lo),(w,hi),(-w,hi))]
    a=rim(.235,-.225,.235,-.119)
    quad(*reversed(a),'444C5B')
    for w,lo,hi,t,mat in ((.254,-.212,.261,-.041,GRAPHITE),(.254,-.212,.265,-.022,pink),
                          (.253,-.211,.262,-.009,pink),(.252,-.209,.256,0,pink),
                          (.250,-.207,.249,.002,pink),(.204,-.164,.164,.002,pink),
                          (.200,-.160,.160,0,INK)):
        b=rim(w,lo,hi,t)
        for i in range(4):quad(a[i-1],a[i],b[i],b[i-1],mat)
        a=b
    screen(*a,'kiosk_blue')
    screen(*rim(.098,.1775,.2225,.003),'kiosk_label')
    # Continuous rounded handle: across the crown, down either side and
    # back into the cheeks. The space between handle and tablet stays open.
    outer=[]
    for s in FACES:
        bend=[(s*(.204+.060*cos(i*pi/16)),.280+.060*sin(i*pi/16)) for i in range(9)]
        run=[(s*.264,-.246)]+bend
        outer.extend(run if s<0 else reversed(run))
    rings=[]
    for u,v in outer:
        du,dv=kit.unit((u-(.204 if u>=0 else -.204),max(v-.280,0)))
        rings.append([point(u+du*r,v+dv*r,t) for r,t in (
            (-.008,-.010),(-.006,-.006),(.006,-.006),(.008,-.010),
            (.008,-.060),(.006,-.064),(-.006,-.064),(-.008,-.060))])
    for p,q in zip(rings,rings[1:]):
        for i in range(8):
            quad(q[i-1],q[i],p[i],p[i-1],navy if i!=0 else '909195')


def blue_details(x,y):
    # Printed guide with no scannable data and a small card silhouette.
    screen((x+.095,y-.232,.9555),(x+.203,y-.232,.9555),
           (x+.203,y-.179,.9555),(x+.095,y-.179,.9555),'kiosk_reader')
    for s in FACES:
        beam((x+.048+s*.031,y-.303,.833),(x+.048+s*.022,y-.303,.905),.0016,.0016,WHITE)
    front(x+.048,y-.303,.905,.045,.0015,WHITE)
    front(x+.048,y-.303,.833,.062,.0015,WHITE)
    front(x+.053,y-.303,.886,.010,.008,WHITE)
    # A six-row perforation pattern follows the changing slope of the roll.
    # Individual holes are only drawn within twelve metres.
    circle=[(.0017*cos(i*pi/3),.0017*sin(i*pi/3)) for i in range(6)]
    def hole(u,v):
        t=.00245-max(0,v-.249)*2/7-max(0,v-.256)*17/14
        return x+u,y+(v-2*t)/5**.5,1.18+(2*v+t)/5**.5
    for v in (.231,.2375,.244,.2505,.255,.259):
        for i in range(40):
            a=(i-19.5)*.0067
            kit.cur.add([hole(a+u,v+h) for u,h in circle],[tuple(range(6))],'431427')


def blue_pair(x,y):
    points=[(x+s*.40,y) for s in FACES]
    repeat('kiosks.blue',70,points,blue_kiosk)
    repeat('kiosks.blue.detail',12,points,blue_details)
    batch('dep.kiosks.spine',70)
    # The folded sign belongs to the pair. Both faces can be read from the
    # curb, with their short edges level and a slim reveal at the seam.
    navy='162338'
    console(x,y-.242,.025,.206,.235,.050,.022,BLACK)
    contour=((0,-.373),(.104,-.295),(.104,-.172),(-.104,-.172),(-.104,-.295))
    extrusion([(x+u,y+v,.048) for u,v in contour],(0,0,1.592),navy)
    for s in FACES:
        sign((x+s*.0526,y-.3348,1.195),.124,.840,(s*.6,-.8),'dep_kiosk_spine')
    block(x-.675,y-.384,x+.675,y+.252,0)


def register_kiosks(x,y,count):
    for j in range(count):
        kiosk(x+(j-(count-1)/2)*.805,y)


def angled_pair(x,y,side):
    # A genuine pair, each machine has its own base, scanner and display.
    # Only the hinge line is shared. Rotation keeps every screen readable.
    for j in FACES:
        start=len(kit.cur.v)
        kiosk(0,0)
        c,r=-j*sin(40*pi/180),side*cos(40*pi/180)
        kit.cur.v[start:]=[(x+u*c-v*r,y+j*.426+u*r+v*c,z)
                           for u,v,z in kit.cur.v[start:]]


def display_case(x,y):
    # Mount feet terminate at the lower edge of the display. A recessed
    # bezel separates the two 1.26 m wide LCDs. Both faces are independently read.
    for d in FACES:
        a=x+d*1.122
        console(a,y,.046,.316,.626,.092,.04,GRAPHITE)
        console(a,y,.107,.195,.266,.053,.042,SILVER)
        box((a,y,.477),(.126,.132,.706),STEEL)
        box((a,y,.693),(.158,.171,.242),DARK)
        for j in FACES:
            front(a,y+.068*j,.396,-j*.044,.485,DARK)
            tube((a+j*.101,y-.212,.093),(a+j*.101,y-.212,.102),.015,STEEL,6)
    # Two double-sided, serviceable LCD cassettes share one split backplane.
    # Keep the 1.268 x 1.612 m apertures and reverse the order on the far face.
    for s in FACES:
        left,right='dep_flights_a','dep_flights_b'
        front_key,back_key=(left,right) if s<0 else (right,left)
        lightbox((x+s*.654,y,1.647),1.3,1.644,(0,-1),front_key,back_key,
                 depth=.159,trim=.016)
        console(x+1.328*s,y,1.646,.048,.183,1.712,.009,DARK)
        # Ventilation grilles in the side rails, away from the luminous area.
        for z in (.983,2.215):
            for i in range(4):
                side(x+s*1.353,y,z+.032*i,s*.107,.011,INK)
        for j in FACES:
            front(x+1.328*s,y+.093*j,1.646,-j*.009,1.672,STEEL)
            front(x+s*.654+j*.533,y+.096*j,.8,-j*.021,.007,'light:83BAA3')
    box((x,y,1.647),(.009,.151,1.642),BLACK)
    console(x,y,.796,2.696,.188,.06,.014,GRAPHITE)
    console(x,y,2.496,2.696,.189,.058,.014,STEEL)
    for j in FACES:
        front(x,y+.096*j,2.479,-j*2.59,.011,DARK)
        front(x,y+.096*j,.778,-j*2.59,.009,STEEL)
    for u in (-.94,-.467,0,.467,.94):
        top(x+u,y,2.526,.372,.064,GRAPHITE)


def identification(x,end,key):
    # The front panel already belongs to terminal.counters. The perpendicular
    # pair shares one deep case with an opaque top and rear (DAAS 03_daas02).
    # The rear of the 137 mm front cassette sits 12.2945 m from the island centre.
    y=30+11.62*end
    lightbox((x,y,3.885),1.348,1.348,(1,0),key,key,depth=1.41,trim=.023)
    # Capped corners, a bottom shoe over the brackets and a rear access
    # panel. No resampling or replacement of terminal's existing front face.
    console(x,y,3.188,1.416,1.35,.046,.012,DARK)
    console(x,y,4.568,1.416,1.35,.024,.012,STEEL)
    for s in FACES:
        box((x+s*.703,y+end*.671,3.888),(.015,.023,1.35),GRAPHITE)
        front(x+s*.572,y-.679*end,3.819,end*.049,.065,STEEL)
        front(x+s*.572,y-.681*end,3.819,end*.021,.009,INK)
    front(x,y-.676*end,4.105,end*1.308,.774,'3C454D')
    for i in range(3):
        front(x,y-.678*end,4.359-.039*i,end*.983,.014,INK)


def towers(x,letter):
    """Two thin, inward-braced pylons at the road end, D1 / D15 layout."""
    y=PYLON_Y
    for s in FACES:
        start=len(kit.cur.v)
        u=x+s*PYLON_X
        # Plinth and fascia align with the queue. The black back never
        # repeats the airline list out into the neighbouring circulation.
        console(u,y,.09,.379,1.15,.18,.045,'metal:97948A')
        # In C/D/E the bridge screens sit behind the angled pylons.
        # Clip the rear corner only, clearing the outer edge of each LCD
        # while keeping the queue-facing displays and plinth in position.
        linked=letter in 'CDE'
        if linked:
            outline=((-.035,-.5425),(.135,-.5425),(.135,.5425),
                     (-.135,.5425),(-.135,-.4425))
            ring=outline if s>0 else outline[::-1]
            points=[(u+s*a,y+b,h) for h in (.18,5.55) for a,b in ring]
            faces=[(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)]
            kit.cur.add(points,faces+[tuple(range(5,10))],'1E2021')
        else:
            box((u,y,2.865),(.27,1.085,5.37),'1E2021',caps=(False,True))
        box((u,y,5.552),(.284,1.096,.019),DARK)
        side(u+s*.136,y,.592,s*1.082,.821,'272724')
        for j in range(8):
            z=.212+j*.099
            box((u+s*.141,y,z),(.019,1.09,.027),'metal:A89C85')
            front(u,y+.544,z,-.27,.025,'A49A88')
            if linked:
                front(u+s*.05,y-.544,z,.17,.025,'A49A88')
                a,b=(u-s*.135,y-.444),(u-s*.035,y-.544)
                if s<0:
                    a,b=b,a
                quad((*a,z-.0125),(*b,z-.0125),(*b,z+.0125),(*a,z+.0125),'A49A88')
            else:
                front(u,y-.544,z,.27,.025,'A49A88')
        # The lower three landscape slots share the same data source at
        # both sides. The upper roster belongs only to that side's desks.
        for z,w,h,key in ((1.802,.88,1.55,'dep_tower_rows_'+letter),
                          (3.952,.88,1.35,'dep_tower_'+letter+('_R' if s>0 else '')),
                          (5.087,.78,.78,'dep_beacon_'+letter)):
            v=u+s*.152
            box((v,y,z),(.037,w+.045,h+.045),'101216')
            sign((u+s*.172,y,z),w,h,(s,0),key)
            if h>1.:
                for j in FACES:
                    side(u+s*.174,y,z+j*h/6,s*w,.009,'17191A')
        # Upright frame, thermal slots and the toe shoe seen from the curb.
        for j in FACES:
            box((u+s*.134,y+j*.529,3.23),(.013,.014,4.583),'303234')
        for i in range(5):
            front(u,y-.544,2.942+i*.021,.199,.008,'101114')
        # The two faces turn towards the curb. Preserve upright digits on
        # both rosters and the 5.54 m clear island envelope at floor level.
        c,r=cos(PYLON_TURN),-s*sin(PYLON_TURN)
        kit.cur.v[start:]=[(u+c*(a-u)-r*(b-y),y+r*(a-u)+c*(b-y),z)
                          for a,b,z in kit.cur.v[start:]]
        dx=.191*c+.576*abs(r)
        dy=.576*c+.191*abs(r)
        block(u-dx,y-dy,u+dx,y+dy,0)


def cart(x,y):
    # Rear swivel forks, lower bumper, hand brake and stamped parcel basket.
    # The caster crown is mounted to a separate pressed crossmember. The
    # first slat starts further back, leaving the fork free to swivel.
    box((x,y-.302,.213),(.504,.06,.034),GRAPHITE)
    for u,v in ((.218,.37),(-.218,.37),(0,-.35)):
        a=x+u
        b=y+v
        tube((a-.028,b,.082),(a+.028,b,.082),.082,'27292A',16)
        tube((a-.034,b,.082),(a+.034,b,.082),.049,STEEL,12)
        tube((a,b+.036,.166),(a,b+.036,.205),.031,GRAPHITE,8)
        box((a,b+.034,.17),(.098,.069,.019),STEEL)
        for j in FACES:
            p=a+.041*j
            beam((p,b,.082),(p,b+.034,.17),.013,.032,CHROME)
            tube((a+.033*j,b,.082),(a+.055*j,b,.082),.016,DARK,8)
            tube((a+.055*j,b,.082),(a+.06*j,b,.082),.009,SILVER,6)
    for s in FACES:
        b=x+.253*s
        tube((b,y-.398,.216),(b,y+.398,.216),.023,SILVER)
        tube((b,y+.209,.216),(b,y+.394,1.036),.023,SILVER)
        tube((b,y-.372,.216),(b,y-.372,.363),.021,STEEL)
        tube((b,y+.347,.759),(b,y+.016,.759),.017,CHROME)
        beam((b,y+.016,.759),(b,y+.224,.644),.021,.021,STEEL)
        tube((b,y+.224,.644),(b,y+.32,.644),.017,CHROME)
        tube((b,y+.319,.835),(b,y+.372,.872),.017,DARK)
    for i in (-.22,-.07,.08,.23):
        box((x,y+i,.214),(.51,.094,.038),STEEL)
    tube((x-.255,y-.372,.36),(x+.255,y-.372,.36),.019,SILVER)
    tube((x-.30,y+.394,1.036),(x+.30,y+.394,1.036),.03,'276C8B',10)
    tube((x-.263,y+.381,.981),(x+.263,y+.381,.981),.016,INK,8)
    box((x,y+.209,.641),(.496,.235,.019),GRAPHITE)
    box((x,y+.055,.743),(.476,.070,.163),STEEL)
    front(x,y+.018,.743,.487,.153,DARK)
    sign((x,y+.016,.743),.472,.141,(0,-1),'dep_cart')
    for j in FACES:
        box((x+j*.245,y+.05,.744),(.017,.088,.171),SILVER)
    for i in range(6):
        tube((x-.186+.074*i,y+.314,.639),(x-.186+.074*i,y+.352,.836),.007,STEEL,5)
    tube((x-.253,y+.352,.836),(x+.253,y+.352,.836),.017,CHROME)


def mast(x,y):
    # Main pole and four upper lamps live on terminal's Zone nodes. The
    # narrower second tier, louvre covers and ballast boxes fit the same mast.
    tube((x,y,.204),(x,y,.29),.187,STEEL,16)
    tube((x,y,.31),(x,y,.425),.153,GRAPHITE,14)
    tube((x,y,5.027),(x,y,5.26),.176,GRAPHITE,14)
    for i in range(4):
        a=i*pi/2
        dx,dy=cos(a),sin(a)
        def p(u,v,h):
            return (x+u*dx-v*dy,y+u*dy+v*dx,h)
        # Share the radial centre of the four lamp housings in terminal.
        radius=.605
        box(p(radius,0,5.859),(.47,.525,.038),GRAPHITE,a)
        box(p(radius,0,6.099),(.549,.635,.046),STEEL,a)
        for j in range(4):
            v=(j-1.5)*.109
            # The cooling fins are viewed from below; leave out the upper faces.
            lo,hi=radius-.192,radius+.192
            quad(p(lo,v-.016,5.815),p(lo,v+.016,5.815),
                 p(hi,v+.016,5.815),p(hi,v-.016,5.815),DARK)
            quad(p(lo,v+.016,5.846),p(lo,v+.016,5.815),
                 p(hi,v+.016,5.815),p(hi,v+.016,5.846),GRAPHITE)
        beam(p(.135,0,5.183),p(.416,0,5.269),.067,.082,CHROME)
        # Extend the steel sleeve 2.54 mm along its axis into the wider
        # dark collar. Their hidden end plates must not share one plane.
        beam(p(.399,0,5.383),p(.51212,0,5.15272),.244,.263,STEEL)
        beam(p(.511,0,5.155),p(.539,0,5.098),.247,.272,DARK)
        beam(p(.539,0,5.098),p(.544,0,5.088),.205,.218,COOL)
        box(p(.431,0,5.33),(.162,.327,.084),DARK,a)
    tube((x,y,6.097),(x,y,6.224),.172,STEEL,12)


def queues():
    """Turned stanchions on 3.5 m centres, with a tensioned woven tape."""
    prototype('Queue belts')
    def post(x,y):
        def turn(n,sections):
            circle=[(cos(j*2*pi/n),sin(j*2*pi/n)) for j in range(n)]
            def ring(r,z):
                return [(x+r*u,y+r*v,z) for u,v in circle]
            faces=[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
            last=None
            for r,z,mat in sections:
                points=ring(r,z)
                if last:kit.cur.add(last+points,faces,mat,n)
                last=points
            return last
        # Flatten the heel right onto the floor. The dark rubber insert
        # tucks under a spun steel cover and is visible only at grazing angles.
        turn(20,((.161,-.001,None),(.167,.011,'27292B'),(.163,.018,'metal:89857E'),
                 (.034,.03,'metal:A9ABA8')))
        cap=turn(12,((.036,.028,None),(.026,.054,GRAPHITE),(.026,.875,SILVER),
                     (.043,.881,STEEL),(.043,.996,CHROME),(.040,1.002,DARK)))
        kit.cur.add(cap,[tuple(range(len(cap)))],'metal:929697')
        # Narrow hardware only on the reel slots, not a black cylinder.
        for j in FACES:
            # Finish on the exact tape-end plane, 44 mm from the spindle.
            box((x,y+j*.039,.943),(.021,.010,.084),'191B1D')
    for s in FACES:
        for row in range(2):
            x=(3.77+row*1.55)*s
            for i in range(7):
                y=19.2+3.5*i+row*1.15
                post(x,y)
                if i==6:continue
                # A single piece with continuous longitudinal edges. Both
                # faces have their own normal and are seated in the reels.
                spine=[]
                for j in range(5):
                    q=j/4
                    z=.971-.044*q*(1-q)
                    v=y+.044+q*3.412
                    spine.append(((x-.0015,v,z),(x+.0015,v,z),
                                  (x+.0015,v,z-.052),(x-.0015,v,z-.052)))
                for a,b in zip(spine,spine[1:]):
                    # Two correctly handed cloth faces on each existing
                    # segment. No second decal plane, air gap or z fighting.
                    kit.cur.add(a+b,[(0,1,5,4),(2,3,7,6)],'16151B')
                    screen(a[2],b[2],b[1],a[1],'web')
                    screen(b[3],a[3],a[0],b[0],'web')


def placard(x,y,key,tall):
    # A clip-on holder has no reverse entrance arrow. Its alloy cover lives
    # behind the insert. The standing and post-top versions share the print.
    w,h=(.319,.401) if tall else (.212,.267)
    z=1.641 if tall else 1.237
    # Clip into the lower metal border, below the printed insert.
    joint=z-h*.5-.015
    tube((x,y,.977),(x,y,joint),.021,GRAPHITE)
    tube((x,y,.994),(x,y,1.038),.042,CHROME)
    box((x,y,joint),(.12,.056,.024),STEEL)
    for j in FACES:
        tube((x+j*.042,y-.029,joint),(x+j*.042,y-.034,joint),.005,GRAPHITE,6)
    lightbox((x,y,z),w+.018,h+.018,(0,-1),key,depth=.04,trim=.009)
    front(x,y+.019,z,-w,h,'657077')
    front(x,y+.021,z-h*.39,-.098,.012,STEEL)
    block(x-w*.5-.011,y-.043,x+w*.5+.011,y+.043,0)


def reminder(x,t,s):
    b,d=layout(t)
    p=1 if b>d else -1
    y=d-p*.163
    # A narrow snap frame on a selected cabinet door, immediately below
    # the recessed document ledge. The panel seams remain uninterrupted.
    box((x+s*2.698,y,.515),(.012,.317,.221),GRAPHITE)
    sign((x+s*2.706,y,.515),.299,.204,(s,0),'dep_notice')
    for j in FACES:
        box((x+s*2.706,y,.515+j*.107),(.012,.313,.008),STEEL)


def counter_faces(x,letter):
    # Keep the three independent physical surfaces: lit number cassette,
    # changeable aid and active video panel. Never mirror any of their UVs.
    for s,states in zip(FACES,SERVICES[letter]):
        assert len(states)==len(ROWS)
        for i,(t,state) in enumerate(zip(ROWS,states)):
            b,d=plate_axis(t),layout(t)[1]
            n=i+1 if s<0 else 15+i
            u=x+s*(2.302+PLATE[2]/2-.005)
            sign((u,b-s*.1025,2.465),.119,.2,(s,0),'dep_num'+letter)
            sign((u,b+s*.060,2.465),.204,.2,(s,0),'dep_num%02d'%n)
            w,h,depth,r=LCD
            pos=x+s*(2.329+depth/2-.005)
            label=passenger_lcd(letter,n,state)
            sign((pos,d,2.309),w-2*r,h-2*r,(s,0),label)
            # The physical sign and its jump target share a single source.
            # A departure is assigned to an island, never to an inferred seat.
            kit.world['counterViews'].append([
                letter+str(n),label,[x+s*4.545,d,0.,-s*pi/2,.16],screen_carriers(label)])
            if state!='-':
                side(x+s*2.355,b,2.340,s*.062,.006,'light:86B7A1')
        if states[0] not in '-D':
            key='dep_fast' if states[0]=='P' else 'dep_lane'
            # Use the lower clip at the two entrances where the tall
            # insert cuts across the first overhead number from the lane.
            tall=(states[0]=='P' or letter in 'DG') and (letter,s) not in {('B',1),('F',-1)}
            placard(x+3.77*s,19.2,key,tall)


def desktop(x,t,s,prop):
    # Stay clear of the weighing head, forms and optical reader.
    u=x+s*2.52
    b,d=layout(t)
    v=d+(-1 if b>d else 1)*(.266 if prop=='leaflet' else .224)
    if prop=='forms':
        console(u,v,1.067,.317,.234,.012,.012,'354452')
        box((u,v,1.08),(.294,.21,.014),'E8E6D9')
        top(u+s*.103,v,1.088,.018,.179,'496579')
        for j in range(6):
            top(u+s*(.061-.018*j),v+.015*(j%2),1.088,.002,.145-.03*(j%2),'9AA8A5')
        box((u-s*.142,v,1.089),(.026,.093,.012),CHROME)
        tube((u-.066,v+.13,1.066),(u+.072,v+.14,1.066),.005,'1F394E',6)
        tube((u+.045,v+.138,1.066),(u+.071,v+.14,1.066),.006,STEEL,6)
    elif prop=='tags':
        # Thermal bag-tag stock on a pivot, with a loose leader against
        # the low lip. No names or simulated bar codes on unissued labels.
        console(u,v,1.074,.212,.119,.026,.012,GRAPHITE)
        for j in FACES:
            box((u-.032,v+j*.051,1.119),(.051,.012,.092),STEEL)
        tube((u-.032,v-.064,1.152),(u-.032,v+.064,1.152),.014,DARK,10)
        tube((u-.032,v-.04,1.152),(u-.032,v+.04,1.152),.061,'EDEBD6',16)
        for j in FACES:
            front(u-.032,v+j*.041,1.152,-j*.023,.023,'927960')
        quad((u+.028,v-.036,1.147),(u+.082,v-.036,1.088),
             (u+.082,v+.036,1.088),(u+.028,v+.036,1.147),'F1EEDC')
    else:
        assert prop=='leaflet'
        console(u,v,1.07,.125,.269,.018,.011,'8D9A9D')
        box((u,v,1.165),(.013,.246,.18),'E3E3D7')
        sign((u+s*.008,v,1.165),.229,.156,(s,0),'dep_notice')
        for j in FACES:
            beam((u,v+.111*j,1.222),(u-s*.051,v+.111*j,1.08),.006,.008,CHROME)


def duffel(x,y,colour):
    # A soft bag settles on a broad flat base. Follow the same loft edges
    # for the nylon webbing so the straps cannot float above the fabric.
    def rounded(t):
        return abs(t)**.54 * (1 if t>0 else -1)
    def ring(z,w,d):
        return [(x+rounded(cos(i*pi/6))*w,y+rounded(sin(i*pi/6))*d,z)
                for i in range(12)]
    rings=[ring(*p) for p in ((.554,.177,.249),(.582,.214,.291),
                              (.712,.217,.29),(.794,.174,.25),(.826,.081,.194))]
    sides=[(i,(i+1)%12,(i+1)%12+12,i+12) for i in range(12)]
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        kit.cur.add(a+b,sides,colour if i else '333A43',12)
    kit.cur.add(rings[-1],[tuple(range(12))],colour)
    for j in (1,5,7,11):
        for a,b in zip(rings,rings[1:]):
            beam(a[j],b[j],.031,.009,'272F39')
    # The folded handles are a single strap through both bends.
    strap=((-.135,.829),(-.129,.821),(-.063,.868),(.063,.868),
           (.129,.821),(.135,.829),(.067,.880),(-.067,.880))
    for s in FACES:
        extrusion([(x+s*.076-.0115,y+v,z) for v,z in strap],(.023,0,0),BLACK)
    box((x,y,.827),(.012,.384,.005),GRAPHITE)
    box((x,y-.139,.833),(.017,.048,.007),STEEL)


def checked_bag(x,y,colour,kind):
    # Use the inner return belt (top 0.554 m), behind the scales. Keep bags
    # away from the centre partitions and out of the passenger aisles.
    if kind=='soft':
        duffel(x,y,colour)
        return
    start=len(kit.cur.v)
    console(x,y,.58,.449,.628,.052,.048,GRAPHITE)
    console(x,y,.656,.458,.65,.124,.061,colour)
    console(x,y,.722,.463,.654,.016,.062,BLACK)
    console(x,y,.778,.459,.649,.098,.064,colour)
    console(x,y,.835,.427,.615,.022,.059,colour)
    for j in (-2,-1,0,1,2):
        console(x+j*.067,y,.85,.023,.486,.011,.009,colour)
    for j in FACES:
        for k in FACES:
            tube((x+j*.153,y+k*.326,.608),(x+j*.19,y+k*.326,.608),.034,DARK,8)
        box((x+.231*j,y,.742),(.018,.138,.019),STEEL)
        box((x+.241*j,y,.742),(.012,.108,.017),BLACK)
    box((x,y-.161,.859),(.451,.05,.004),'E1E1D5')
    for j in FACES:
        side(x+.231*j,y-.161,.783,j*.05,.151,'E1E1D5')
    top(x+.072,y-.161,.862,.053,.049,'568098')
    if kind=='small':
        # Rotate the compact carry-on across the belt. Scale from the
        # contact plane so the smaller piece stays on the conveyor.
        kit.cur.v[start:]=[(x-.8*(v-y),y+.83*(u-x),.554+.77*(z-.554))
                           for u,v,z in kit.cur.v[start:]]


def parked(x,y):
    # Quarter turn about the cart centre, applied to the shared mesh
    # before instancing. The width/depth of the collision envelope also swap.
    start=len(kit.cur.v)
    cart(x,y)
    kit.cur.v[start:]=[(x-(v-y),y+(u-x),z) for u,v,z in kit.cur.v[start:]]


def build():
    island()
    queues()
    letters='ABCDEFGH'
    kit.world['counterViews']=[]
    assert len(BANKS)==len(letters) and set(SERVICES)==set(letters)
    banks=[(i*BAY,30) for i in BANKS]
    pairs=[(x,t) for x,_ in banks for t in ROWS]
    # Each side has its own retrofit schedule. Key the shared meshes by
    # row parity and facing; never mirror the digits or the tablet artwork.
    staffed={(p,s):[] for p in (0,1) for s in FACES}
    drop={key:[] for key in staffed}
    scales={(p,s,on):[] for p,s in staffed for on in (True,False)}
    for (x,_),letter in zip(banks,letters):
        for s,states in zip(FACES,SERVICES[letter]):
            assert len(states)==len(ROWS)
            for i,(t,state) in enumerate(zip(ROWS,states)):
                if state=='D':
                    drop[i%2,s].append((x,t))
                else:
                    staffed[i%2,s].append((x,t))
                    scales[i%2,s,state!='-'].append((x,t))
    assert sum(map(len,staffed.values()))==192 and sum(map(len,drop.values()))==32
    repeat('displays',76,banks,monitors)
    repeat('diffusers',41,[(x,t) for x,t in pairs if t!=ROWS[0]],ductwork)
    feeds=[(x,layout(t)[0]) for x,t in pairs]
    repeat('conveyor',97,feeds,feed_pair)
    for p in (0,1):
        repeat('tread.%d'%p,7,[(x,t) for x,_ in banks for t in ROWS[p::2]],tread)
    for (p,s),rows in staffed.items():
        suffix=f'.{p}.{s}'
        repeat('desks'+suffix,106,rows,partial(desks,s=s))
        repeat('detail'+suffix,13,rows,partial(details,s=s))
        repeat('clerk'+suffix,32,rows,partial(clerk,s=s))
        repeat('automatic'+suffix,77,drop[p,s],partial(automatic,s=s))
    for (p,s,on),places in scales.items():
        repeat('scales.%d.%d.%d'%(p,s,on),24,places,partial(scale,s=s,active=on))
    repeat('terminals',86,banks,caps)
    repeat('fixtures',41,[(x,y) for x,_ in banks for y in (14,46)],mast)
    centres=dict(zip(letters,(i*BAY for i in BANKS)))
    # The C link points left, toward the single straight row here.
    pods={'B':(0,16.22,2),'C':(-3.69,16.04,3),
          'F':(-.17,16.09,2),'H':(2.485,16.32,2)}
    # KAR slide 51 shows angled common-use pairs running up the aisle.
    # D points right and E left. Keep both out of the centre walk.
    for side,centre,ys in ((1,centres['D']+5.70,(14.94,17.25,19.22)),
                           (-1,centres['E']-5.70,(15.14,17.39,19.24))):
        points=[(centre,t) for t in ys]
        repeat('pods.%d'%side,70,points,partial(angled_pair,side=side))
        for u,v in points:
            block(u-.435,v-.86,u+.435,v+.86,0)
    # Checked bags ride the inner return rather than the passenger scale.
    bags={'B':((1,20.9,'7E5045','small'),),'C':((-1,19.63,'455D6A','soft'),),
          'D':((1,22.23,'2B4958','large'),(1,30.41,'8A5648','soft')),
          'E':((-1,20.89,'7D4439','large'),(1,30.41,'324950','small')),
          'F':((-1,21.13,'8E8D80','large'),),'G':((1,33.14,'394957','soft'),)}
    for letter,i in zip(letters,BANKS):
        x=i*BAY
        kit.cur=kit._meshes['Zone '+letter]
        identification(x,1,'k_letter'+letter)
        towers(x,letter)
        # Withdraw queue cards before their 66 m posts disappear.
        batch('dep.services.'+letter,62)
        counter_faces(x,letter)
        block(x-1.58,17.752,x+1.58,17.9,0)
        block(x-1.58,42.1,x+1.58,42.231,0)
        end_wall(x,letter,any('D' in row for row in SERVICES[letter]))
        for s,states in zip(FACES,SERVICES[letter]):
            for j in range(1,len(ROWS)-1,2):
                if states[j:j+2]=='DD':
                    drop_return(x,ROWS[j]+PITCH/2,s)
        batch('dep.tops.'+letter,18)
        for s,j,accessory in SETUP[letter]:
            if SERVICES[letter][s>0][j] in 'PGA':
                desktop(x,ROWS[j],s,accessory)
        for s,states in zip(FACES,SERVICES[letter]):
            for j,state in enumerate(states):
                if state=='A':reader(x,ROWS[j],s)
                if state=='D' and (j==0 or states[j-1]!='D' or
                                   (j+1<len(states) and states[j+1]!='D') or
                                   (letter=='E' and j in (5,10)) or
                                   (letter=='D' and j==8)):
                    tray_stack(x,ROWS[j],s,letter=='E')
                if j==0 and state in 'PGA' and s<0:
                    reminder(x,ROWS[j],s)
        for s,t,colour,kind in bags.get(letter,()):
            checked_bag(x+s*.418,t,colour,kind)
    blue_pair(centres['A'],16.300)
    for count in (2,3):
        rows=[(centres[k]+dx,y) for k,(dx,y,n) in pods.items() if n==count]
        repeat('kiosks.%d'%count,70,rows,lambda x,y:register_kiosks(x,y,count))
        half=.805*count/2
        for x,y in rows:
            block(x-half,y-.349,x+half,y+.301,0)
    boards=[(2.42,13.1),(BAY-2.42,44.93),(-2*BAY-2.42,13.1),
            (3*BAY+2.42,13.1),(5*BAY-2.42,44.93),(-4*BAY-2.42,44.93)]
    repeat('schedules',92,boards,display_case)
    for x,y in boards:
        block(x-1.354,y-.326,x+1.354,y+.326,0)
    batch('dep.beacons',107)
    # The wheels, brakes and operator decals are common equipment. Parked
    # groups follow their island's return area instead of a copied 4-cart fan.
    forward=[(centres[k]+dx,y) for k,dx,y in (
        ('B',1.13,14.39),('B',1.82,14.4),('D',-2.74,14.65),
        ('E',-1.09,14.27),('E',-1.77,14.38),('E',-2.46,14.34),
        ('G',-1.56,15.91),('G',-2.24,15.88))]
    cross=[(centres[k]+dx,y) for k,dx,y in (
        ('A',1.29,15.96),('C',-1.43,15.75),('C',-1.42,16.46),
        ('F',1.28,14.94),('H',-1.12,16.52))]
    repeat('carts',41,forward,cart)
    repeat('carts.cross',41,cross,parked)
    for x,y in forward:
        block(x-.31,y-.449,x+.31,y+.453,0)
    for x,y in cross:
        block(x-.453,y-.31,x+.449,y+.31,0)
