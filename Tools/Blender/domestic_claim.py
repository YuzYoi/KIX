"""KIX T1 domestic arrival route, in Blender metres, +X south, +Y apron.

* https://www.kansai-airport.or.jp/flight/route/t1_arr
  Domestic route, baggage claim and exit, no immigration or customs.
* https://www.ana.co.jp/ja/jp/guide/prepare/airport-guide/domestic/kix/
  References/04_Station/ANA_Domestic/04_ana_11.png. The south return
  and its extension beyond the main facade are schematic, not to scale.
* https://wwwtb.mlit.go.jp/kinki/content/000300989.pdf#page=13
  Kansai Airports post-renovation plan and accessibility visit, 2022.
* https://www.mlit.go.jp/koku/content/001578606.pdf#page=6
  References/03_Renovation/02_T1_Phase1.pdf fig.10. Ceiling channels,
  column numbers, trolley parks, U-shaped feeds and the grey floor band.
* https://www.fly-kix.jp/efforts/report/article/2022/10/24593/
  Photos 14–16 and the final gallery show the return barrier, belts 1–3,
  yellow tactile margins, stainless apron and down travel by the oak wall.
* https://rtwtabizuki.com/airport/15939/ (last four photos). Turn left
  on the return, nested trolleys, exit graphics, frosted glass and bins.

The shell, apertures and machinery are fits to the model's grid and level
heights. The moving pair, lift cases, gate lane widths, belt pitch, fittings
and baggage are visual estimates, not surveyed or live operating data.
The two closed lift landings support the passenger two-stop action.
https://www.jal.co.jp/jp/ja/dom/airport/kix/ confirms the 2F to 1F
choice of lift and escalator. The walkthrough also permits retracing.
"""

from math import cos, sin, pi, sqrt
import kit
from kit import batch, duplicate, box, beam, tube, quad, sign, lightbox, walk, block, spot
from terminal import B, F1, F2, escalators

# The opening is cut by domestic.py. The 30-degree run finishes within
# 1.2 mm of the rounded lower opening datum, at floor level.
AXIS, TOP = 155.20, 51.25
BASE = TOP-(F2-F1)*sqrt(3)
LEFT, RIGHT = 153.10, 157.30
ENTRY = 9.5*B
BELTS = (8*B, 9*B, 10*B)
NORTH, SOUTH = 106.2, 161.8
FRONT, BACK = 12.4, 39.3
VEST_L, VEST_R = 130.3, 143.3
CEIL = 3.94
PIER_Y = 24.65
FEED = 23.50
RADIUS, FLAT = 2.13, 1.14
METAL = 'metal:B3BCC1'
SHINE = 'metal:D0D5D3'
RIM = 'metal:5E6467'
DARK = '262528'
IVORY = 'wall:E6E4DF'
PORCELAIN = 'wall:D7D7D2'
WHITE = 'roof:E7E6E1'
GREY = 'floor:A6A3A2'
LIGHT = 'floor:D7D4D1'
YELLOW = 'F8D847'
OAK = 'wall:C3966A'
GLOW = 'light:FFF7EA'
PANE = 'glass:96B7B5'


def solid(x1, y1, x2, y2, low, high, material, floor=F1, *, caps=(True, True)):
    box(((x1+x2)/2, (y1+y2)/2, floor+(low+high)/2),
        (x2-x1, y2-y1, high-low), material, caps=caps)


def wall(x1, y1, x2, y2, material=IVORY, h=CEIL, floor=F1):
    solid(x1, y1, x2, y2, 0, h, material, floor, caps=(False, False))
    block(x1, y1, x2, y2, floor)


def face(a, b, low, high, color, floor=F1):
    quad((*a, floor+low), (*b, floor+low), (*b, floor+high), (*a, floor+high), color)


def tile(x1, y1, x2, y2, material):
    quad((x1, y1, F1), (x2, y1, F1), (x2, y2, F1), (x1, y2, F1), material)


def floor_and_shell():
    batch('dom.claim.shell', 150)
    # This is a narrower vestibule where it meets the two existing
    # arrivals.py sliding leaves. Their three frames end at y=4.845.
    tile(VEST_L, 4., VEST_R, FRONT, GREY)
    walk(ENTRY-3.67, 4., ENTRY+3.67, 5.02, F1)
    walk(VEST_L, 5.01, VEST_R, FRONT, F1)
    walk(NORTH, FRONT, SOUTH, BACK, F1)
    # Curve the stone/carpet boundary as a cut. Both finishes meet at
    # z=F1 with no continuous tile mesh underneath the carpet.
    a, b, r = 148.8, 20.15, 2.65
    tile(NORTH, FRONT, SOUTH, b-r, GREY)
    tile(NORTH, b, a+r, BACK, LIGHT)
    tile(a+r, b, SOUTH, BACK, GREY)
    for i in range(14):
        x, y = a+r*sin(i*pi/28), b-r*cos(i*pi/28)
        u, v = a+r*sin((i+1)*pi/28), b-r*cos((i+1)*pi/28)
        quad((NORTH, y, F1), (x, y, F1), (u, v, F1), (NORTH, v, F1), LIGHT)
        quad((x, y, F1), (SOUTH, y, F1), (SOUTH, v, F1), (u, v, F1), GREY)
    # A solid lower sill hides the underside of the stair trusses at
    # grade. This concealed maintenance strip has no public walk plane.
    tile(LEFT-.02, BACK, RIGHT+.02, TOP+.3, GREY)
    for l, r, d, u in ((VEST_L, VEST_R, 4., FRONT),
                       (NORTH, SOUTH, FRONT, BACK),
                       (LEFT-.02, RIGHT+.02, BACK, TOP+.3)):
        solid(l, d, r, u, -.58, -.001, 'wall:979B9B', caps=(True, False))
    wall(NORTH-.18, FRONT, NORTH, BACK)
    wall(SOUTH, FRONT, SOUTH+.18, BACK, OAK)
    wall(NORTH-.18, FRONT-.18, VEST_L, FRONT, PORCELAIN)
    wall(VEST_R, FRONT-.18, SOUTH+.18, FRONT, OAK)
    wall(VEST_L-.18, 4.85, VEST_L, FRONT-.18, OAK)
    wall(VEST_R, 4.85, VEST_R+.18, FRONT-.18)
    for l, r in ((VEST_L, ENTRY-3.78), (ENTRY+3.78, VEST_R)):
        wall(l, 4.85, r, 5.01, PORCELAIN)
    solid(ENTRY-3.78, 4.85, ENTRY+3.78, 5.01, 2.73, CEIL, PORCELAIN)
    # The top of the hall below the stair mouth is open only for the
    # actual incline. All returns stop at the underside of the 2F slab.
    solid(NORTH-.18, FRONT-.18, SOUTH+.18, BACK, CEIL, CEIL+.17, WHITE)
    solid(VEST_L-.18, 4.85, VEST_R+.18, FRONT-.18, CEIL, CEIL+.17, WHITE)
    solid(VEST_L, FRONT-.18, VEST_R, FRONT, CEIL-.06, CEIL, IVORY)
    # The long illuminated lining ends at the chamfered reveals.
    for x, side, y1, y2 in ((NORTH, 1, FRONT, BACK), (SOUTH, -1, FRONT, BACK),
                             (VEST_L, 1, 5.01, FRONT), (VEST_R, -1, 5.01, FRONT)):
        toe = y1+.022 if y1 == FRONT else y1
        box((x+side*.012, (toe+y2)/2, F1+.075), (.024, y2-toe, .15), METAL, caps=(False, True))
        # The timber joints and skirting stand proud of the structural
        # wall. Carry their finished face into the walkable footprint.
        block(x+min(0, side*.024), toe, x+max(0, side*.024), y2, F1)
        a, b = (y1, y2) if side > 0 else (y2, y1)
        face((x+side*.014, a), (x+side*.014, b), 2.2545, 2.2655, '958877')
        n = round((y2-y1)/1.25)
        for i in range(n):
            t = y1+(y2-y1)*(i+.5)/n
            if (x == SOUTH and i%5 == 2) or (x == VEST_L and i in (1, 4)):
                box((x+side*.003, t, F1+2.04), (.006, .48, 3.76), 'wall:A9754F')
            if i:
                p = y1+(y2-y1)*i/n
                box((x+side*.004, p, F1+2.04), (.008, .009, 3.76), '8C847A')
    for l, r in ((NORTH, VEST_L), (VEST_R, SOUTH)):
        box(((l+r)/2, FRONT+.011, F1+.075), (r-l, .022, .15), METAL, caps=(False, True))
        block(l, FRONT, r, FRONT+.022, F1)
        n = round((r-l)/1.24)
        for i in range(1, n):
            box((l+i*(r-l)/n, FRONT+.004, F1+2.04), (.009, .008, 3.76), '9B928A')
    # Non-passenger feed wall. Form six real slots with shadowed flexible
    # curtains instead of drawing the belt on top of a solid grey wall.
    start = NORTH-.18
    for x in BELTS:
        for side in (-1, 1):
            u = x+side*(RADIUS+FLAT-.59)
            l, r = u-.743, u+.743
            wall(start, BACK, l, BACK+.166, PORCELAIN)
            solid(l, BACK, r, BACK+.166, 1.37, CEIL, PORCELAIN)
            solid(l-.002, BACK+.167, r+.002, BACK+.176, .0, 1.373, DARK)
            start = r
    wall(start, BACK, 147.61, BACK+.166, PORCELAIN)
    wall(147.61, BACK, 152.30, BACK+.166, OAK)
    wall(158.10, BACK, SOUTH+.18, BACK+.166, OAK)


def cladding():
    # The hall projects beyond the main x=144 gable. Keep a separate
    # inexpensive exterior skin when the hall and stairs are culled.
    batch('dom.claim.cladding', 1500)
    l, r, a, b = 144.0, SOUTH+.19, FRONT-.19, BACK+.19
    u, v, t = AXIS-2.91, AXIS+2.91, TOP+.17
    top, soffit = CEIL+.22, F2-F1-.68
    for p, q in (((l, a), (r, a)), ((r, a), (r, b)), ((r, b), (v, b)), ((u, b), (l, b))):
        face(p, q, -.30, top, METAL)
    z, end = F1+top, BACK-.025
    for i, j, k in ((l, u, b), (u, v, end), (v, r, b)):
        quad((i, a, z), (j, a, z), (j, k, z), (i, k, z), METAL)
    for p, q in (((v, b), (v, t)), ((v, t), (u, t)), ((u, t), (u, b))):
        face(p, q, -.30, soffit, METAL)
    for p, q in (((u, b), (u, end)), ((u, end), (v, end)), ((v, end), (v, b))):
        face(p, q, top, soffit, METAL)


def ceiling_lights():
    # Recessed pairs and matte black slots from Phase 1, fig. 10.
    # Black channels cross the belts, clear of the column head bands.
    # Each quarter of the room has its own compact culling bounds.
    name = 'dom.claim.ceiling.row'
    batch(name, 72)
    length = (SOUTH-NORTH)/4
    for i, y in enumerate((13.8, 16.9, 20.2, 23.2, 26.8, 30.1, 33.55, 37.4)):
        box((NORTH+length/2, y, F1+CEIL-.021), (length-.008, .156, .042),
            DARK, caps=(True, False))
        for j in range(4):
            x = NORTH+length*(j+.5)/4
            tube((x, y, F1+CEIL-.042), (x, y, F1+CEIL-.054), .082, METAL, 10, caps=(False, True))
            tube((x, y, F1+CEIL-.054), (x, y, F1+CEIL-.063), .070, GLOW, 10, caps=(False, True))
        if i%2 == 0:
            for x in (NORTH+2.8, NORTH+9.9):
                box((x, y+.86, F1+CEIL-.014), (1.36, .29, .028), 'BFC0BD', caps=(True, False))
                for k in range(5):
                    box((x, y+.766+k*.047, F1+CEIL-.031), (1.23, .014, .006),
                        RIM, caps=(True, False))
    for i in (1, 2, 3):
        duplicate(name, (i*length, 0, 0), 72)
    batch('dom.claim.ceiling.exit', 65)
    for i in range(4):
        y = 5.85+i*1.85
        box((ENTRY, y, F1+CEIL-.018), (VEST_R-VEST_L-.09, .15, .036), DARK, caps=(True, False))
        for j in (-1, 0, 1):
            x = ENTRY+3.22*j
            tube((x, y, F1+CEIL-.036), (x, y, F1+CEIL-.047), .068, GLOW, 10, caps=(False, True))


def stair():
    key = 'dom.claim.stairs'
    i = len(kit.world['ramp'])
    escalators(key, AXIS, BASE, F1, TOP, F2, handrail='793D36', tread=1.20)
    # The generic terminal pair works in two directions. This one is
    # downstream of the no-return gate. Reverse the local uphill tread,
    # velocity and entry LEDs together, without changing any other flight.
    for run in kit.world['ramp'][i:]:
        run[7] = -abs(run[7])
    mesh = kit._meshes[key]
    lights = {'light:FF6653': 'light:46F598', 'light:46F598': 'light:FF6653'}
    for j, mat in enumerate(mesh.m):
        if mat.startswith('up:'):
            mesh.m[j] = 'down:'+mat[3:]
        elif mat in lights and mesh.v[mesh.f[j][0]][0] < AXIS:
            mesh.m[j] = lights[mat]

    batch('dom.claim.stairwell', 87)
    # Close the 77 mm gap between the narrow treads and the standard
    # balustrades. The inner brush skirts hide the sliding side seams.
    for centre in (AXIS-.95, AXIS+.95):
        for side in (-1, 1):
            x = centre+side*.6385
            beam((x, BASE, F1), (x, TOP, F2), .078, .453, RIM)
            # Each sloped end projects .453/2*sin(30°) past the comb.
            # Retain the full 1.18 m clear ramp between the brush skirts.
            for y, z in ((BASE, F1), (TOP, F2)):
                block(x-.039, y-.114, x+.039, y+.114, z)
    # Full-height walls on the long edges prevent falls. Above the low
    # comb there is 3.94 m clear under the ceiling. The recessed strips
    # and liner panels never bridge either end of the moving steps.
    # The 22 mm lining projects in front of the cut slab edges. Directly
    # coincident skins make the entire slab band black on close approach.
    solid(LEFT+.022, BACK-.012, RIGHT-.022, BACK+.17, CEIL, F2-F1+4.79, IVORY,
          caps=(False, False))
    block(LEFT, BACK, RIGHT, BACK+.17, F2)
    solid(LEFT, TOP+.002, RIGHT, TOP+.157, 0, F2-F1-.68, PORCELAIN, caps=(False, False))
    lightbox((AXIS, BACK+.234, F2+1.598), 3.63, 1.827, (0, 1), 'dom_lit_cl_bay',
             depth=.126, trim=.019)
    for side in (-1, 1):
        x = AXIS+side*2.078
        l, r = sorted((x, AXIS+side*2.9))
        solid(l, BACK-.006, r, TOP+.03, 0, F2-F1+4.79, IVORY, caps=(False, False))
        block(l, BACK-.006, r, BACK+.17, F1)
        block(l, BACK-.006, r, TOP+.03, F2)
        # Small folded guard returns alongside the two newels stop the
        # narrow strips between the low carrier and the flight walls.
        p, q = sorted((x, AXIS+side*1.83))
        for t, direction, z in ((BASE, -1, F1), (TOP, 1, F2)):
            a, b = sorted((t, t+.94*direction))
            solid(p, a, q, b, .002, .27, METAL, z)
            solid(p+.012, a+.01, q-.012, b-.01, .27, .297, RIM, z)
            block(p, a, q, b, z)
        # A flush perforated wall liner tracks the actual slope. The
        # stainless strip forms the return at the two comb plates.
        u = x-side*.015
        beam((u, BACK, F1+.42), (u, TOP, F2+.42), .029, .052, SHINE)
        for j in range(1, 10):
            y = BACK+(TOP-BACK)*j/10
            z = F1+(F2-F1)*j/10
            box((x-side*.004, y, (z+F2+4.79)/2), (.008, .012, F2+4.79-z), 'B9B7B4')
    # Side walls continue above the two landing strips. The reverse
    # gate narrows to the two newels without closing the through lanes.
    for l, r in ((152.30, 152.49), (157.91, 158.10)):
        wall(l, TOP+.03, r, 54.33, IVORY, 4.79, F2)
        u = r+.009 if l < AXIS else l-.009
        box((u, 52.805, F2+.135), (.018, 3.049, .27), METAL, caps=(False, True))
        block(u-.009, 51.28, u+.009, 54.33, F2)
    solid(152.49, 53.62, 157.91, 54.33, 2.53, 4.79, PORCELAIN, F2)
    lightbox((AXIS, 54.351, F2+3.165), 5.373, .876, (0, 1),
             'dom_way_cl_arrival', depth=.073)
    sign((AXIS, 54.333, F2+2.619), 2.03, .173, (0, 1), 'dom_panel_cl_warning')
    # Four posts form three open channels over a segmented steel sill.
    # The flaps sit folded back into the cabinets.
    posts = (152.65, 153.54, 155.20, 157.48)
    for left, right in zip(posts, posts[1:]):
        for i in range(4):
            a = 53.269+i*.263
            quad((left, a, F2+.003), (right, a, F2+.003),
                 (right, a+.259, F2+.003), (left, a+.259, F2+.003), METAL)
    for index, u in enumerate(posts):
        width = .171 if index in (0, 3) else .215
        box((u, 53.826, F2+.061), (width+.028, .911, .122), RIM, caps=(False, True))
        box((u, 53.826, F2+.568), (width, .872, .893), SHINE, caps=(False, False))
        box((u, 53.826, F2+1.039), (width+.02, .904, .049), DARK, caps=(False, True))
        for s in (-1, 1):
            box((u, 53.826+s*.444, F2+.854), (width-.019, .016, .268), DARK)
            box((u, 53.826+s*.454, F2+.871), (.094, .006, .022),
                'light:55D489' if s > 0 else 'light:DA4541')
            a = u+s*(width/2+.005)
            box((a, 53.826, F2+.586), (.01, .467, .733), RIM)
            box((a+s*.009, 53.826, F2+.615), (.008, .405, .652), PANE)
        block(u-width/2-.02, 53.369, u+width/2+.02, 54.283, F2)
    # The underside of the ceiling above the shaft belongs to domestic.py.
    batch('dom.claim.ceiling.stairs', 68)
    for y in (42.7, 45.7, 48.7, 51.7):
        for x in (AXIS-.95, AXIS+.95):
            tube((x, y, F2+4.79), (x, y, F2+4.746), .101, RIM, 10, caps=(False, True))
            tube((x, y, F2+4.746), (x, y, F2+4.733), .082, GLOW, 10, caps=(False, True))


def lift_front(x,y,z,side,level):
    """The same steel surround and floor plate at the two airside lift banks."""
    box((x, y+side*.038, z+1.219), (1.808, .076, 2.438), RIM, caps=(False, True))
    for s in (-1, 1):
        box((x+s*.829, y+side*.081, z+1.178), (.103, .039, 2.356), METAL, caps=(False, True))
        box((x+s*.384, y+side*.079, z+1.148), (.755, .02, 2.26), SHINE)
        box((x+s*.014, y+side*.091, z+1.152), (.006, .004, 2.24), RIM)
    box((x, y+side*.081, z+2.344), (1.562, .041, .099), METAL)
    box((x, y+side*.117, z+.012), (1.607, .091, .024), RIM, caps=(False, True))
    lightbox((x, y+side*.043, z+2.777), .899, .34, (0, side),
             'dom_way_cl_lift'+str(level), depth=.086)


def call_plate(x,y,z,side):
    box((x, y+side*.019, z+1.113), (.197, .038, .548), SHINE)
    box((x, y+side*.043, z+1.155), (.132, .013, .332), DARK)
    for h in (1.078, 1.226):
        tube((x, y+side*.048, z+h), (x, y+side*.065, z+h), .033, METAL, 12, caps=(False, True))


def lifts():
    batch('dom.claim.lifts', 66)
    # Ground and upper landing face opposite ways. The exit poses face
    # away from the doors, beyond the physical threshold and call plate.
    # Keep 2.44 m between centres to separate the interaction radii.
    cars=(('domClaimNorth',148.73),('domClaimSouth',151.17))
    for key,x in cars:
        kit.world.setdefault('elevators',[]).append(
            [key,'国内线到达',[x,BACK-1.10,F1,180,-3],[x,44.19,F2,0,-3]])
    wall(147.60, 39.36, 152.30, 43.09, PORCELAIN, 4.79, F2)
    for z, y, side, level in ((F1, BACK, -1, 1), (F2, 43.09, 1, 2)):
        block(147.65, min(y, y+side*.102), 152.25, max(y, y+side*.102), z)
        for _,x in cars:
            lift_front(x,y,z,side,level)
        call_plate(149.95,y,z,side)


def contour(x, inset, h, n=1, k=16, m=1, back=BACK+.13):
    """One return path. Each blade fans out through two quarter turns."""
    z = F1+h
    r = RADIUS-inset
    pts = []
    for i in range(n):
        pts.append((x-FLAT-r, back-(back-FEED)*i/n, z))
    for i in range(k):
        a = i*pi/(2*k)
        pts.append((x-FLAT-r*cos(a), FEED-r*sin(a), z))
    for i in range(m):
        pts.append((x-FLAT+2*FLAT*i/m, FEED-r, z))
    for i in range(k):
        a = i*pi/(2*k)
        pts.append((x+FLAT+r*sin(a), FEED-r*cos(a), z))
    for i in range(n+1):
        pts.append((x+FLAT+r, FEED+(back-FEED)*i/n, z))
    return pts


def ribbon(a, b, color, smooth=False):
    count = len(a)
    faces = [(i, i+1, i+count+1, i+count) for i in range(count-1)]
    kit.cur.add(a+b, faces, color, len(faces) if smooth else 0)


def carousel(x):
    # Single continuous stainless edging with projecting shoulders, a
    # setback black plinth and two rubber strips either side of the bed.
    profile = (
        (.074, 0., None), (.074, .063, DARK), (.018, .078, RIM),
        (.0, .093, METAL), (.0, .325, 'metal:BBBDB9'), (.008, .347, METAL),
        (.028, .356, SHINE), (.057, .356, DARK), (.073, .345, RIM),
        (.092, .345, DARK), (1.089, .345, '27292C'), (1.102, .346, RIM),
        (1.117, .358, DARK), (1.161, .358, SHINE), (1.18, .344, METAL),
        (1.18, .075, METAL), (1.105, .062, RIM), (1.105, 0., DARK))
    prev = None
    for inset, h, mat in profile:
        ring = contour(x, inset, h)
        if prev:
            ribbon(prev, ring, mat, smooth=True)
        prev = ring
    # In plan the belts pass through the wall, ending behind black vinyl
    # strips. Folded returns and two amber safety beacons flank each slot.
    # The opening-day view of No. 2 also shows a red stop on the front.
    y = FEED-RADIUS
    box((x+.43, y-.009, F1+.214), (.245, .018, .169), 'DFE0DA')
    box((x+.43, y-.021, F1+.274), (.219, .006, .031), 'B32F29')
    tube((x+.43, y-.018, F1+.194), (x+.43, y-.032, F1+.194), .046, 'E5BC29',
         12, caps=(False, True))
    tube((x+.43, y-.032, F1+.194), (x+.43, y-.064, F1+.194), .031, 'B92E2B',
         10, caps=(False, True))
    for side in (-1, 1):
        u = x+side*(RADIUS+FLAT-.59)
        box((u, BACK-.0405, F1+1.413), (1.59, .081, .086), RIM)
        for s in (-1, 1):
            box((u+s*.766, BACK-.035, F1+.685), (.046, .07, 1.37), RIM, caps=(False, False))
        for i in range(12):
            v = u-.675+i*.1228
            box((v, BACK+.031+(i%2)*.009, F1+.904), (.119, .023, .928),
                '242425' if i%2 else '303136')
        box((u+.577*side, BACK-.081, F1+1.416), (.122, .044, .052), 'D48936')
        box((u+.59*side, FEED+6., F1+.227), (.018, .23, .137), 'DFE0DA')
        box((u+.601*side, FEED+6., F1+.267), (.006, .211, .026), 'BB372E')
        tube((u+.605*side, FEED+6., F1+.207), (u+.641*side, FEED+6., F1+.207),
             .043, 'CB463C', 10, caps=(False, True))
    # Narrow joints do not cross the rubber shoulders on the bends.
    a = contour(x, .094, .353, 83, 16, 12)
    b = contour(x, 1.088, .353, 83, 16, 12)
    for i, (l, r, p, q) in enumerate(zip(a, a[1:], b, b[1:])):
        m = kit.add(l, kit.mul(kit.sub(r, l), .974))
        n = kit.add(p, kit.mul(kit.sub(q, p), .974))
        quad(l, m, n, p, ('535453', '4E5152', '505253', '535654', '515354')[i%5])
        quad(m, r, q, n, '303333')
    # The tactile warning band is a shallow raised moulding, following
    # both returns. The round-topped bumps are local to the close LOD.
    prev = None
    for inset, h in ((-1.018, .0002), (-1.008, .005), (-.697, .005), (-.687, .0002)):
        ring = contour(x, inset, h, back=BACK-.035)
        if prev:
            ribbon(prev, ring, YELLOW)
        prev = ring


def tactile(x):
    for row in range(3):
        path = contour(x, -.749-.103*row, .005, 105, 32, 15, BACK-.107)
        for u, v, h in path:
            points = [(u+a, v+b, h) for a, b in ((-.016, 0), (0, -.016), (.016, 0), (0, .016))]
            kit.cur.add(points+[(u, v, h+.0058)],
                        ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)), 'E7B83A', 4)


def pillar(x):
    # The first row of numbers wraps all four sides at soffit level.
    # The vertically oriented screens face passengers crossing the hall.
    for h, top, dim, mat in (
            (0., .184, 1.505, METAL),
            (.184, .2, 1.511, RIM),
            (.2, 3.285, 1.475, 'wall:D7D8D3'),
            (3.285, 3.313, 1.497, RIM),
            (3.313, CEIL, 1.494, DARK)):
        box((x, PIER_Y, F1+(h+top)/2), (dim, dim, top-h), mat,
            caps=(False, top in (.184, .2, 3.313)))
    for side in (-1, 1):
        box((x+side*.766, PIER_Y, F1+2.437), (.057, 1.033, 1.546), 'metal:343A41')
        sign((x+side*.798, PIER_Y, F1+2.437), .979, 1.486, (side, 0), 'dom_lcd_cl_claim')
        box((x+side*.796, PIER_Y-.387, F1+1.677), (.005, .026, .008), 'light:59B1B4')
        for i in (-1, 1):
            box((x+side*.73, PIER_Y+i*.73, F1+1.74), (.021, .021, 3.08), METAL)


def belts():
    for name, draw, far in (('dom.claim.belt', carousel, 74),
                            ('dom.claim.tactile.near', tactile, 13),
                            ('dom.claim.pier', pillar, 74)):
        batch(name, far)
        draw(BELTS[0])
        for x in BELTS[1:]:
            duplicate(name, (x-BELTS[0], 0, 0), far)
    batch('dom.claim.numerals', 80)
    for index, x in enumerate(BELTS, 1):
        for u, v in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sign((x+.749*u, PIER_Y+.749*v, F1+3.626), 1.433, .606,
                 (u, v), 'dom_lit_cl_n'+str(index))
        # Follow the curves with small collision strips. World adds the
        # visitor's 25 cm radius. The tactile strip remains walkable.
        w = FLAT+RADIUS
        block(x-w, FEED, x+w, BACK+.15, F1)
        # The stainless head surrounds project out from the delivery
        # wall and are wider than both the belt and its side stops.
        for side in (-1, 1):
            u = x+side*(w-.59)
            block(u-.795, BACK-.081, u+.795, BACK, F1)
            a, b = sorted((x+side*w, x+side*(w+.051)))
            block(a, FEED+5.885, b, FEED+6.115, F1)
        block(x+.30, FEED-RADIUS-.067, x+.56, FEED-RADIUS+.01, F1)
        for j in range(12):
            a, b = j*pi/24, (j+1)*pi/24
            half = FLAT+RADIUS*cos(a)
            block(x-half, FEED-RADIUS*sin(b), x+half, FEED-RADIUS*sin(a), F1)


def trolley(x, y, blue):
    # Tapered lower frame and narrow centre caster allow a second cart
    # to nest over it. Each of the three tyres is tangent to the floor.
    for dx, dy, r in ((0, .6, .072), (-.238, -.031, .082), (.238, -.031, .082)):
        u, v = x+dx, y+dy
        tube((u-.026, v, F1+r), (u+.026, v, F1+r), r, DARK, 12)
        tube((u-.029, v, F1+r), (u+.029, v, F1+r), r*.574, METAL, 8)
        for s in (-1, 1):
            beam((u+.035*s, v, F1+r), (u+.035*s, v+.01, F1+.192), .023, .018, RIM)
    for s in (-1, 1):
        u = x+.238*s
        beam((u, y-.091, F1+.206), (x+.113*s, y+.622, F1+.185), .042, .034, SHINE)
        tube((u, y-.075, F1+.202), (u, y-.185, F1+1.008), .021, METAL, 7)
        tube((u, y+.045, F1+.208), (u, y+.066, F1+.838), .014, RIM, 6)
        box((u, y-.043, F1+.527), (.018, .182, .497), SHINE)
        sign((u+.011*s, y-.043, F1+.527), .166, .463, (s, 0),
             'dom_print_cl_cart_blue' if blue else 'dom_print_cl_cart')
    for dy, h, radius, width, mat in ((.602, .184, .022, .237, METAL),
                                      (-.186, 1.008, .027, .528, DARK),
                                      (-.17, .94, .011, .477, RIM),
                                      (.066, .839, .015, .487, METAL),
                                      (-.149, .839, .015, .487, METAL)):
        tube((x-width/2, y+dy, F1+h), (x+width/2, y+dy, F1+h), radius, mat, 7)
    for i in range(7):
        dx = (i-3)*.076
        beam((x+dx, y+.071, F1+.845), (x+dx, y+.033, F1+.705), .009, .009, METAL)
        beam((x+dx, y-.142, F1+.706), (x+dx, y+.033, F1+.705), .009, .009, METAL)
    box((x, y-.15, F1+.774), (.442, .027, .129), '276FAD' if blue else '257D61')
    for s in (-1, 1):
        tube((x+s*.229, y-.149, F1+.839), (x+s*.229, y+.066, F1+.839), .013, METAL, 6)


def carts():
    names = ('dom.claim.cart', 'dom.claim.cart.blue')
    for index, name in enumerate(names):
        kit.prototype(name)
        trolley(0, 0, bool(index))
    for group, (x, y, n) in enumerate(((122.40, 26.5, 19), (136.80, 27.54, 17))):
        for k in range(n):
            blue = (k+3*group)%11 in (3, 7, 8)
            duplicate(names[blue], (x, y+k*.414, 0), 41)
        block(x-.286, y-.219, x+.286, y+(n-1)*.414+.677, F1)


def suitcase(x, y, tone, accent):
    # Moulded shell lying on its broad face, modelled at rest. Contact
    # elevation is the bed at +.353, with no implied flight assignment.
    z = F1+.353
    def bezel(inset, h):
        points = []
        for sx, sy, angle in ((1, 1, 0), (-1, 1, pi/2), (-1, -1, pi), (1, -1, 1.5*pi)):
            for j in range(4):
                t = angle+j*pi/6
                points.append((x+sx*.187+(.055-inset)*cos(t),
                               y+sy*.281+(.055-inset)*sin(t), z+h))
        return points
    prev = None
    for d, h, material in ((.032, 0., None), (.009, .011, tone), (.002, .038, tone),
                           (.001, .122, tone), (0., .125, METAL), (0., .143, DARK),
                           (.001, .146, METAL), (.002, .236, tone),
                           (.01, .253, tone), (.033, .266, tone)):
        pts = bezel(d, h)
        if prev:
            ribbon(prev+[prev[0]], pts+[pts[0]], material, smooth=True)
        prev = pts
    kit.cur.add(prev, [tuple(range(len(prev)))], tone)
    for i in range(-2, 3):
        box((x+.071*i, y, z+.269), (.024, .498, .006), accent, caps=(False, True))
    for side in (-1, 1):
        for h in (.06, .206):
            u = x+side*.185
            box((u, y-.35, z+h), (.066, .054, .048), DARK)
            tube((u-.034, y-.386, z+h), (u+.034, y-.386, z+h), .034, DARK, 8)
        box((x+side*.079, y+.35, z+.136), (.021, .047, .027), METAL)
    box((x, y+.378, z+.137), (.183, .029, .028), DARK)
    box((x+.051, y+.368, z+.103), (.042, .004, .114), 'F0EBE0')
    for i in (0, 1, 2, 4, 5, 7):
        box((x+.051, y+.365, z+.058+i*.006), (.031, .002, .002), DARK)


def luggage():
    # No people or queue furniture amongst the columns in the source view.
    for i, (x, y, color, rib) in enumerate((
            (BELTS[0]-2.68, 25.61, '344559', '41556C'),
            (BELTS[1]+2.68, 26.4, 'BC9034', 'C9A045'),
            (BELTS[1]+2.68, 27.62, '6C7374', '7E8686'),
            (BELTS[2]-2.68, 32.37, '6D4444', '895958'))):
        batch('dom.claim.case.'+str(i), 34)
        suitcase(x, y, color, rib)


def bins():
    # Twin sorting cases against the wood wall at the exit. Folded lip
    # around the aperture, an inset front window and two paper legends.
    x = VEST_L+.425
    for i in (0, 1):
        y = 8.94+i*.496
        for s in (-1, 1):
            for t in (-1, 1):
                u = x+s*.237
                tube((u, y+t*.178-.018, F1+.049), (u, y+t*.178+.018, F1+.049), .049, DARK, 8)
        box((x, y, F1+.421), (.628, .481, .686), PORCELAIN)
        box((x+.319, y, F1+.437), (.01, .312, .429), RIM)
        box((x+.328, y, F1+.436), (.008, .291, .406), '895960' if i == 0 else '626877')
        box((x+.335, y, F1+.436), (.005, .295, .417), PANE)
        box((x-.222, y, F1+.902), (.187, .483, .276), 'ECECE9')
        sign((x-.126, y, F1+.921), .428, .203, (1, 0), 'dom_print_cl_sort'+str(i))
        box((x+.077, y, F1+.771), (.213, .34, .014), METAL, caps=(False, True))
        box((x+.077, y, F1+.782), (.189, .317, .008), DARK, caps=(False, True))
    block(x-.32, 8.69, x+.34, 9.68, F1)
    # The fire extinguisher opposite the bins is visible at the edge of
    # the last exit photo on rtwtabizuki. No unverified instructions.
    x, y = VEST_R-.211, FRONT-.337
    tube((x, y, F1), (x, y, F1+.05), .153, 'A52024', 14, caps=(False, True))
    tube((x, y, F1+.05), (x, y, F1+.475), .093, 'C12723', 14, caps=(False, True))
    tube((x, y, F1+.475), (x, y, F1+.526), .072, 'B31D21', 12, caps=(False, True))
    tube((x, y, F1+.526), (x, y, F1+.574), .028, SHINE, 9, caps=(False, True))
    beam((x-.025, y, F1+.566), (x+.127, y, F1+.584), .036, .03, DARK)
    for a, b in (((-.012, .554), (-.117, .52)), ((-.117, .52), (-.12, .149))):
        tube((x+a[0], y, F1+a[1]), (x+b[0], y, F1+b[1]), .013, DARK, 7)
    box((x, y+.093, F1+.307), (.085, .006, .164), 'EBE7DE')
    block(x-.154, y-.154, x+.154, y+.154, F1)


def exit_hall():
    batch('dom.claim.exit', 71)
    for x, y, width, h, normal, key in (
            (AXIS, 17.33, 3.66, .838, (0, 1), 'bags'),
            (146.4, 15.92, 2.27, 1.006, (1, 0), 'ahead'),
            (ENTRY, 11.77, 2.27, 1.006, (0, 1), 'ahead')):
        center = F1+3.091
        lightbox((x, y, center), width, h, normal, 'dom_way_cl_'+key, depth=.133, trim=.016)
        for side in (-1, 1):
            u, v = x+normal[1]*side*width*.343, y-normal[0]*side*width*.343
            tube((u, v, center+h/2), (u, v, F1+CEIL), .016, METAL, 7, caps=(False, False))
            box((u, v, F1+CEIL-.022), (.123, .097, .044), RIM, caps=(True, False))
    lightbox((ENTRY, 5.049, F1+3.177), 4.06, .741, (0, 1), 'dom_way_cl_exit',
             depth=.078, trim=.016)
    # The frosted inner pocket finishes align to the fixed leaves in
    # arrivals.threshold. Keep both apertures clear at their exact width.
    for u, w in ((ENTRY-3.27, .901), (ENTRY, 1.951), (ENTRY+3.27, .901)):
        box((u, 4.917, F1+1.323), (w, .056, 2.646), 'wall:C4D6D3', caps=(False, True))
        for side in (-1, 1):
            box((u+side*(w/2-.012), 4.931, F1+1.328), (.028, .081, 2.656), METAL,
                caps=(False, True))
        box((u, 4.959, F1+.094), (w-.04, .028, .188), METAL, caps=(False, True))
        sign((u, 4.95, F1+1.437), .806, .2015, (0, 1), 'dom_film_cl_warning')
        block(u-w/2-.005, 4.88, u+w/2+.005, 4.98, F1)
    box((ENTRY, 4.942, F1+2.691), (7.52, .167, .092), METAL)
    for side in (-1, 1):
        u = ENTRY+1.892*side
        box((u, 5.027, F1+2.69), (.301, .046, .058), DARK)
        box((u, 5.053, F1+2.69), (.052, .007, .014), 'light:7CA69A')
        # Raised warning mat below the lock. No door leaf traverses the
        # walking surface in this frozen public walkthrough.
        box((u, 5.327, F1+.003), (1.724, .352, .006), YELLOW, caps=(False, True))
        for i in range(19):
            for j in (-1, 0, 1):
                tube((u+(i-9)*.088, 5.327+j*.099, F1+.006),
                     (u+(i-9)*.088, 5.327+j*.099, F1+.011), .015, 'E9B842', 6, caps=(False, True))
    bins()


def build():
    floor_and_shell()
    cladding()
    ceiling_lights()
    stair()
    lifts()
    belts()
    carts()
    luggage()
    exit_hall()
    spot('domBags', '1F · 国内线行李提取', 110.0, 17.6, F1, 54, -3)
