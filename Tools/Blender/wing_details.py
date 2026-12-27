"""Interior fittings of the curved concourse, in metres.

KAN_DW_100 (Piano p.102) shows the diaphragm ties, KAN_E_208 (p.93)
the foot hinge. The section follows airside.shell. Tube diameters, tie
offsets and louvre pitches are visual estimates from obayashi01, pop0_01,
daas03 and rpbw11. The lamps, armchairs and carts follow pop0_00,
pop0_01 and pressp_2. Their heights and locations are photo estimates.
"""
from math import cos, sin, pi
import kit
from gate_layout import GATES
from kit import add, sub, mul, unit, batch, duplicate, beam, box, quad, tube
from airside import B, END, F, wing_height

# Outer glass / sheet break points in (y, fraction of local crown height).
PROFILE = ((111.45, 0), (112.52, .22), (113.22, .41), (113.54, .57),
           (113.41, .70), (112.52, .807), (111.15, .89), (109.06, .95),
           (106.36, .994), (103.45, 1.), (100., .966))
ENAMEL = 'E9EAE3'
FRAME = 'metal:657887'
PIN = 'metal:93A3A7'
ROD = 'metal:879396'
ALLOY = 'metal:DADAD5'
YELLOW = 'FFBA16'


def skin(x):
    return [(x, y, F + t * wing_height(x)) for y, t in PROFILE]


def mix(a, b, t):
    return add(a, mul(sub(b, a), t))


def diaphragm(x):
    # Set the tube inside the square purlins so the glass, truss and
    # primary rib have distinct depths even when looking along the wing.
    face = skin(x)
    points = [(x, 111.28, F + .42)]
    for i in range(1, 10):
        _, dy, dz = unit(sub(face[i+1], face[i-1]))
        points.append(add(face[i], (0, -.36*dz, .36*dy)))
    points.append(add(face[-1], (0, -.015, -.31)))
    return points


def rib(points):
    """Continuous swept section with shared vertex normals around each bend."""
    rings = []
    for i, (a, b) in enumerate(zip(points, points[1:])):
        before = points[i-1] if i else sub(a, sub(b, a))
        after = points[i+2] if i+2 < len(points) else add(b, sub(b, a))
        # Catmull-Rom. Concentrate samples at the springing curve.
        count = (2, 2, 2, 3, 3, 3, 2, 2, 1, 1)[i]
        rings.append(a)
        for j in range(1, count):
            t = j/count
            p = mix(a, b, t*t*(3-2*t))
            p = add(p, mul(sub(b, before), .5*t*(1-t)**2))
            rings.append(add(p, mul(sub(after, a), -.5*t*t*(1-t))))
    rings.append(points[-1])
    n = 10
    vertices, faces = [], []
    for i, (x, y, z) in enumerate(rings):
        _, dy, dz = unit(sub(rings[min(i+1, len(rings)-1)], rings[max(0, i-1)]))
        for j in range(n):
            t = j*2*pi/n
            vertices.append((x+.187*cos(t), y+.187*dz*sin(t), z-.187*dy*sin(t)))
            if i:
                a, b = i*n+j, i*n+(j+1)%n
                faces.append((a-n, b-n, b, a))
    kit.cur.add(vertices, faces, ENAMEL, len(faces))
    # Pin concealed by the springing plate on the mezzanine side.
    x, y, z = points[-1]
    box((x, y, z), (.43, .24, .438), PIN)
    tube((x-.241, y, z), (x+.241, y, z), .114, ENAMEL, 7)
    if abs(x) > B*10 and round(abs(x)/(B/2)) % 2:
        tube((x, y, F+5.16), (x, y, z), .108, ENAMEL, 7)


def ties(points, mezzanine=False):
    # Overlapping tension pairs at alternate nodes of the diaphragm.
    # Separate the two crossing families across the thickness of the rib.
    for i in ((0, 2) if mezzanine else (0, 2, 4, 6)):
        A, Z = points[i], points[i+4]
        axis = unit(sub(Z, A))
        for side in (-1, 1):
            dx = (side*.032 + (.064 if i % 4 else -.064), 0, 0)
            beam(add(A, dx), add(Z, dx), .023, .024, ROD)
        for p, sign in ((A, 1), (Z, -1)):
            q = add(p, (.064 if i % 4 else -.064, 0, 0))
            beam(add(q, mul(axis, .22*sign)), add(q, mul(axis, .62*sign)),
                 .105, .063, PIN)


def shoes(x):
    # Triangular cheek plates with a lock nut on the visible face of the pin.
    z = F+.42
    for s in (-1, 1):
        a = x + s*.304
        b = x + s*.343
        p = ((111.00, F+.01), (111.78, F+.01), (111.43, z+.08), (111.14, z+.08))
        vertices = [(u, y, h) for u in (a, b) for y, h in p]
        kit.cur.add(vertices, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1),
                               (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], ENAMEL)
        tube((x+.327*s, 111.28, z), (x+.394*s, 111.28, z), .077, FRAME, 6)
        tube((x+.386*s, 111.28, z), (x+.409*s, 111.28, z), .038, PIN, 6)


def glazing(a, b):
    # Secondary transoms subdivide the swept glazing at the midpoint of
    # each outer pane. Keep 20 mm clear of the existing purlin surfaces.
    for i in range(4):
        for t in ((.33, .67) if i < 2 else (.5,)):
            beam(mix(a[i], a[i+1], t), mix(b[i], b[i+1], t), .068, .047, FRAME)
    # Continuous three-sided glazing channels, open side against the glass.
    for j in (1, 2, 4, 5):
        edges = []
        for p, q in zip(a[:5], b[:5]):
            x, y, z = mix(p, q, j/6)
            edges.append(((x-.037, y+.006, z), (x-.037, y-.064, z),
                          (x+.037, y-.064, z), (x+.037, y+.006, z)))
        for i in range(4):
            for k in range(3):
                quad(edges[i][k], edges[i][k+1], edges[i+1][k+1], edges[i+1][k],
                     FRAME if k == 1 else PIN)
    # Raked blades at the eaves, just outside the upper glass row.
    for t in (.63, .78, .93):
        shift = (0, .104, -.04)
        p = add(mix(a[3], a[4], t), shift)
        q = add(mix(b[3], b[4], t), shift)
        beam(p, q, .239, .079, 'metal:445467')


def lining(a, b):
    # Folded metal soffit joints run parallel to the gate line. Narrow
    # recessed reveal strips are offset inwards from the faceted roof.
    for i in range(4, 10):
        _, dy, dz = unit(sub(a[i+1], a[i]))
        inward = (0, -.018*dz, .018*dy)
        tangent = (0, .010*dy, .010*dz)
        n = max(3, round((a[i][1] - a[i+1][1])/.47))
        for j in range(1, n):
            p = add(mix(a[i], a[i+1], j/n), inward)
            q = add(mix(b[i], b[i+1], j/n), inward)
            quad(sub(p, tangent), sub(q, tangent), add(q, tangent), add(p, tangent),
                 '71818A')


def cornice(left, right, side=0):
    """Extrude both finishes as one section. Adjacent bays share a cut.

    At the wing tips the metal end plate sits just inside the glazing.
    Its upper and lower portions abut without overlapping at F + 5.4095.
    """
    paint = 'D6D9D7' if side else 'DBDDD8'
    profile = ((100.1215,4.636), (100.2265,4.636), (100.2265,5.4095),
               (100.2645,5.4095), (100.2645,5.4605), (100.1355,5.4605),
               (100.1355,5.4095), (100.1215,5.4095))
    def point(x, yz):
        return x, yz[0], F+yz[1]
    for i,(p,q) in enumerate(zip(profile, profile[1:]+profile[:1])):
        quad(point(left,p),point(left,q),point(right,q),point(right,p),
             ENAMEL if 2<=i<=5 else paint)
    if side:
        x=right if side>0 else left
        for a,b,h,k,mat in ((100.1215,100.2265,4.636,5.4095,paint),
                            (100.1355,100.2645,5.4095,5.4605,ENAMEL)):
            if side<0:a,b=b,a
            quad((x,a,F+h),(x,b,F+h),(x,b,F+k),(x,a,F+k),mat)


def fascia(x):
    # Pop0_00. The slotted return lies below the yellow wall washers.
    cornice(x-B*.5, x+B*.5)
    for u in (x-3.6, x+3.6):
        box((u, 100.224, F+4.87), (2.23, .015, .089), '42484B')
        for h in (4.853, 4.884):
            quad((u-1.115, 100.232, F+h), (u-1.115, 100.24, F+h+.009),
                 (u+1.115, 100.24, F+h+.009), (u+1.115, 100.232, F+h), PIN)
        box((u, 100.272, F+5.205), (.18, .118, .163), FRAME)
        beam((u, 100.308, F+5.21), (u, 100.556, F+5.27), .053, .057, ALLOY)
        beam((u, 100.413, F+5.227), (u, 100.67, F+5.117), .389, .098, YELLOW)
        beam((u, 100.410, F+5.17), (u, 100.621, F+5.080), .325, .023, 'light:FFF1D1')


def supply(x, y, z):
    # Paired drops in pop0_01. Land on the actual rib, including the lower
    # springing line in the tapered bays. No equipment touches the glazing.
    # At the 15.2 m end bay the rib and the 7.2 m equipment grid differ
    # by 400 mm. Splay the feeds from the actual pole to the rib.
    pole_x = round(x/(B/2)) * (B/2)
    points = diaphragm(x)
    for a, b in zip(points[6:], points[7:]):
        if b[1] <= y < a[1]:
            top = mix(a, b, (y-a[1])/(b[1]-a[1]))[2]
            box((x, y, top-.182), (.141, .167, .067), PIN)
            for side in (-1, 1):
                beam((pole_x+side*.023, y, z+3.377), (x+side*.043, y, top-.172),
                     .012, .012, 'metal:9B9E96')
            return
    raise ValueError(f'No overhead rib for reading light at {(x, y)}')


def reading_light(x, y, z, side):
    """Pop0_01 and pressp_2. Opposed heads light the space between banks.
    The post and service chase fit in the 134 mm gap between the seat backs.
    """
    def p(v, h):
        return (x, y+side*v, z+h)

    tube(p(0, .005), p(0, 3.385), .048, ALLOY, 10)
    box(p(0, .007), (.22, .195, .014), PIN)
    box(p(.043, 3.277), (.093, .363, .076), PIN)
    # Yellow folded leaf, shadow reveal and an opal diffuser.
    box(p(.373, 3.275), (.345, .429, .073), YELLOW)
    box(p(.385, 3.237), (.312, .349, .016), '534534')
    box(p(.385, 3.226), (.286, .319, .011), 'light:FFF3DA')
    box(p(-.203, 3.262), (.126, .261, .157), ALLOY)
    beam(p(-.28, 3.282), p(-.441, 3.274), .043, .063, PIN)
    # All three rings share an optical axis. Offset each face along that
    # axis so the baffle does not cut diagonally through the lens.
    back, face = p(-.42, 3.377), p(-.47, 3.155)
    axis = unit(sub(face, back))
    tube(back, face, .088, ENAMEL, 9)
    for start, end, r, colour in ((-.001, .008, .073, '6A5C48'),
                                  (.007, .014, .058, 'light:FFECC8')):
        tube(add(face, mul(axis, start)), add(face, mul(axis, end)), r, colour, 8)
    box(p(-.05, 2.13), (.029, .017, 2.21), 'metal:A4A8A4')
    for h in (1.157, 2.974):
        tube(p(0, h), p(0, h+.021), .055, PIN, 6)
    # The lamp swivels inside a small sheet metal yoke. Fold the lead as
    # one strip so none of its elbow faces lie on top of one another.
    tube(add(p(-.443, 3.267), (-.099, 0, 0)), add(p(-.443, 3.267), (.099, 0, 0)),
         .016, PIN, 6)
    for s in (-1, 1):
        box(add(p(-.441, 3.32), (.092*s, 0, 0)), (.012, .031, .119), ALLOY)
    box(p(-.441, 3.377), (.197, .033, .015), ALLOY)
    w, h = (.006, 0, 0), (0, 0, .006)
    route = ((-.015, 3.37), (-.17, 3.45), (-.322, 3.42), (-.424, 3.38))
    for a, b in zip(route, route[1:]):
        quad(sub(p(*a), w), add(p(*a), w), add(p(*b), w), sub(p(*b), w), '505352')
        quad(sub(p(*a), h), add(p(*a), h), add(p(*b), h), sub(p(*b), h), '505352')


def counter_displays():
    """Use the existing desk slots and their UVs, never a second screen.

    The map and the overhead display use the same historical gate assignment.
    Locate a face by its centre so material order and four-gate batch
    boundaries cannot swap a destination with the next desk's status.
    """
    views = {g:GATES[g] for g,*_ in kit.world.get('gateViews', ())}
    if not views:
        return
    rows = {r['gate']:r for r in kit.world['flights']['departures']
            if r['gate'] and r['status'] in ('gate','final','delayed')}
    slots = {'sign:seat_pass', 'sign:seat_group'}
    used = set()
    for name,mesh in kit._meshes.items():
        if not name.startswith('air_numbers_'):
            continue
        for i in mesh.uv:
            slot = mesh.m[i]
            if slot not in slots:
                continue
            face = mesh.f[i]
            x = sum(mesh.v[j][0] for j in face) / len(face)
            y = sum(mesh.v[j][1] for j in face) / len(face)
            gate = min(views, key=lambda g:(views[g].x-x)**2+(views[g].y-y)**2)
            desk=views[gate]
            if (desk.x-x)**2+(desk.y-y)**2>1 or (gate,slot) in used:
                raise ValueError(f'Unexpected desk face at {x:.3f},{y:.3f}')
            used.add((gate,slot))
            row = rows[gate]
            key = row['flight'] if slot == 'sign:seat_pass' else 'status_'+row['status']
            mesh.m[i] = 'sign:flight_desk_'+key

            # Close the 3.5 mm exposed perimeter against the dark plate in
            # airside.gate_core. No second front, cap or extra draw group.
            front = [mesh.v[j] for j in face]
            dx,dy = desk.point(0.,.0035)
            rear = [(u+dx-desk.x,v+dy-desk.y,h) for u,v,h in front]
            if abs((x-desk.x)*sin(desk.heading)-(y-desk.y)*cos(desk.heading)-.047)>.0001:
                raise ValueError(f'Check LCD backing at gate {gate}')
            rim = [((j+1)%4,j,j+4,(j+1)%4+4) for j in range(4)]
            mesh.add(front+rear, rim, 'metal:252A2E')
    if used != {(g,k) for g in rows for k in slots}:
        raise ValueError('Desk LCDs disagree with the departure log')


# pressp_2 shows matching ochre pairs as well as mixed finishes. Keep the
# product and its dimensions constant. Vary how the chairs sit at a table,
# not the colour of each piece of upholstery. Offsets and yaw are estimates.
# Each entry holds table offset and two (ochre, distance, yaw in radians).
SETTINGS = (
    (-.046, (True, 1.015, .094), (False,1.078,-.052)),
    ( .073, (False,1.051,-.058), (True, 1.112, .080)),
    ( .006, (True, 1.067, .036), (True, 1.024,-.092)),
    (-.089, (False,1.114, .070), (False, .989, .014)),
    ( .038, (True,  .994,-.063), (False,1.123, .041)),
    (-.021, (False,1.016,-.098), (True, 1.048,-.032)),
)


def lounge(x, y, z, setting):
    """One café table and a pair of low sling-frame armchairs."""
    offset, left, right = SETTINGS[setting]
    for low,high,r,colour,n in ((.012,.646,.047,'363334',8),
                                (0,.024,.237,'363334',12),
                                (.629,.649,.296,'6B4935',16),
                                (.648,.670,.311,'E6BF8D',20)):
        tube((x+offset,y,z+low), (x+offset,y,z+high), r, colour, n)
    for hand,(ochre,dist,angle) in ((-1,left),(1,right)):
        cx = x+hand*dist
        cover = 'FFB91B' if ochre else 'EEE1CE'
        seat = 'FFCA3F' if ochre else 'F2E4D5'
        c, s = cos(angle), sin(angle)

        def p(t, v, u):
            return (cx+c*hand*t-s*v, y+s*hand*t+c*v, z+u)

        # Inclined upholstered cheeks and a tapered back. Keep the slim
        # rolled top edge separate from the shadow below the cushion.
        def pad(v, width, profile, colour):
            n = len(profile)
            # A narrow return on the exposed fabric edges catches the
            # raking light, without rounding the whole upholstered panel.
            rings = ((-width/2, .97), (.011-width/2, 1),
                     (width/2-.011, 1), (width/2, .97))
            pts = [p(t*s, v+dv, .50+(u-.50)*s) for dv,s in rings for t,u in profile]
            f = [(k+i, k+i+n, k+(i+1)%n+n, k+(i+1)%n)
                 for k in (0, n, 2*n) for i in range(n)]
            f.extend((tuple(range(n)), tuple(reversed(range(3*n, 4*n)))))
            if hand < 0:
                f = [tuple(reversed(face)) for face in f]
            kit.cur.add(pts, f, colour)

        pad(0, .667, ((.174,.291), (.244,.291), (.386,.804), (.372,.833),
                      (.300,.833), (.282,.804)), cover)
        pad(0, .543, ((-.334,.309), (.236,.309), (.255,.431), (-.313,.446),
                      (-.339,.426)), seat)
        for edge in (-1, 1):
            pad(.302*edge, .059, ((-.338,.294), (.224,.294), (.315,.684),
                                  (.282,.709), (-.314,.653), (-.338,.625)), cover)
            v = .242*edge
            a, b = p(-.333,v,.008), p(.356,v,.008)
            beam(p(-.245,v,.32), a, .016, .016, '393634')
            beam(a, b, .018, .016, '393634')
            beam(b, p(.207,v,.32), .016, .016, '393634')


def rack(x, y, z):
    """A shared lamp, two guides and the first cart on each guide."""
    reading_light(x-1.443, y, z, 1)
    for side in (-1,1):
        cy = y+side*.348
        for j in (-1, 1):
            trim = .225 if j == -side else 0.
            box((x+trim*.5, cy+j*.304, z+.042), (3.08-trim, .039, .084), ALLOY)
        cart(x-.515,cy,z,True)


def cart(u, cy, z, leading):
    """Nested carts as in pop0_01. Only the lead cart exposes its toe rack."""
    tyre = '383C3E'
    box((u+.04, cy, z+1.029), (.052, .53, .042), '45484A')
    box((u-.137, cy, z+.56), (.266, .478, .021), PIN)
    box((u-.254, cy, z+.647), (.026, .453, .17), 'E3DDCB')
    for j in (-1, 1):
        v = cy+j*.237
        # Bent handle, safety cheek and a braced foot. Successive
        # tapered bases slip between the wheels of the previous cart.
        rim = (u-.099, v, z+.135)
        beam(rim, (u-.26,v,z+.421), .032, .033, ALLOY)
        box((u-.25, v, z+.667), (.036, .03, .528), ALLOY)
        beam((u-.26,v,z+.919), (u+.049,v,z+1.032), .032, .028, ALLOY)
        beam(rim, (u-.746,cy+j*.143,z+.117), .036, .035, ALLOY)
        # Map the outward face itself. The opposite side has its own
        # upright UVs and the inside stays plain. No coincident overlays.
        cheek = len(kit.cur.f) + (2 if j<0 else 4)
        box((u-.151, v, z+.698), (.162, .020, .427), 'E6DCC9')
        kit.cur.m[cheek] = 'sign:air_cart_card'
        kit.cur.uv[cheek] = [(0,0),(1,0),(1,1),(0,1)]
        beam((u-.055,v,z+.501), (u-.045,v,z+1.), .026, .024, PIN)
        tube((u-.1,v-.022,z+.071), (u-.1,v+.022,z+.071), .071, tyre, 8)
        tube((u-.1,v+j*.021,z+.071), (u-.1,v+j*.026,z+.071), .034, PIN, 6)
    if leading:
        box((u-.729, cy, z+.112), (.075, .327, .058), PIN)
        tube((u-.75, cy-.023, z+.058), (u-.75, cy+.023, z+.058), .058, tyre, 8)
        for t in (.44, .53, .62):
            box((u-t, cy, z+.138), (.035, .425, .021), ALLOY)


def waiting_areas():
    # Airside.gates places two bench prototypes with independent origins.
    # Replace selected instances instead of layering furniture on the seats
    # or widening their collision rectangles into the walking strip.
    centres = {}
    palette = {'3B4651': '54616B', '394652': '515E68', '3F4B57': '58656F',
               'metal:B5B9B5': ALLOY, 'metal:778389': 'metal:A2A9A8'}
    for name in ('air_seats', 'air_seats_curved'):
        mesh = kit._meshes.get(name)
        if not mesh:
            continue
        xx, yy, _ = zip(*mesh.v)
        centres[name] = ((min(xx)+max(xx))*.5, (min(yy)+max(yy))*.5, F)
        mesh.m[:] = [palette.get(m, m) for m in mesh.m]

    posts = {}
    salons = [[] for _ in SETTINGS]
    racks, nested, keep = [], [], []
    # Table settings on the aisle row. A bay may have a lounge either
    # side of its desk. Place by gate so prototype export order is irrelevant.
    lower = {17:(0,2), 18:(3,0), 19:(5,2), 20:(2,0), 21:(4,3), 22:(1,0), 23:(3,4)}
    higher = {3:(2,5), 4:(5,3), 10:(1,4), 14:(0,5), 17:(1,3), 18:(4,1), 19:(0,4),
            20:(1,2), 21:(5,4), 22:(2,3), 23:(4,5), 26:(0,3), 30:(2,1),
            35:(4,2), 36:(5,1)}
    # Estimated occupancy of the two parallel guide rails, not a static
    # pile of nine carts cloned the full length of the pier.
    loads = {3:(3,2), 10:(5,1), 18:(2,4), 20:(6,3), 22:(4,2), 30:(1,3), 36:(3,5)}
    settings = {-11.39:lower, 7.08:higher}
    for piece in kit._instances:
        name, shift, _ = piece
        if name not in centres:
            keep.append(piece)
            continue
        centre = add(centres[name], shift)
        x, y, _ = centre
        # Only the apron-side rows have the full-height arched glazing.
        # Distances in Y select the correct half of a double-sided pier.
        front_row = 93 < y < 96 or 103 < y < 106
        desk = min((v for v in GATES.values() if (v.y>100)==(y>100)
                    and v.heading in (0.,pi)), key=lambda v:abs(v.x-x))
        gate = desk.number
        dx = round(x-desk.x,2)
        setting = settings.get(dx, {}).get(gate)
        if front_row and setting:
            front,rear = setting
            salons[front].append((x,y-.391,F))
            salons[rear].append((x,y+.391,F))
        elif front_row and dx == 11.39 and gate in loads:
            racks.append(centre)
            for side,count in zip((-1,1),loads[gate]):
                # Stack from the stop at the inboard end of each guide.
                for i in range(1,count):
                    nested.append((x-.515+.36*i, y+side*.348, F))
        else:
            keep.append(piece)
            if (y > 106 and dx in (-15.7, 7.08)) or (103 < y < 106 and dx in (-7.08, 15.7)):
                posts[round(x/(B/2))] = y
    kit._instances[:] = keep

    def repeat(name, positions, draw, far):
        if not positions:
            return
        origin = positions[0]
        batch(name, far)
        draw(*origin)
        for pt in positions[1:]:
            duplicate(name, sub(pt, origin), far)

    # Each repeated mesh covers two opposed posts at 7.2 m centres.
    # In the centre the rib height is constant. Feed cables in the taper
    # go into the corresponding local rib mesh, not a full-wing batch.
    core, pier, drops = [], [], {}
    for k, y in posts.items():
        if y < 106:
            continue
        if k+1 not in posts or abs(posts[k+1] - (y-3.4)) >= .001:
            continue  # last pair omitted where a short bay meets the end gate
        if k in (-17,19,22):
            # Reading posts now fed by the card lounges' soffit. Avoid the
            # former cables that continued through the occupied floor.
            pier.append((k*B/2, y, F))
        elif -28 <= k and k+1 < 28:
            core.append((k*B/2, y, F))
        else:
            pier.append((k*B/2, y, F))
            drops[k], drops[k+1] = y, posts[k+1]

    def pair(x, y, z, central=False):
        for px, py, direction in ((x, y, -1), (x+B/2, y-3.4, 1)):
            reading_light(px, py, z, direction)
            if central:
                supply(px, py, z)

    repeat('wing.readingCore', core, lambda x, y, z: pair(x, y, z, True), 60)
    repeat('wing.readingPier', pier, pair, 60)
    for i,positions in enumerate(salons):
        repeat('wing.lounge.%d' % i, positions,
               lambda x,y,z,index=i: lounge(x,y,z,index), 44)
    repeat('wing.readingCarts', racks, rack, 36)
    repeat('wing.cartNested', nested, lambda x,y,z: cart(x,y,z,False), 36)
    return drops


def end_frames():
    # Slim muntins on the terminal glass can be seen from the last gates.
    for side in (-1, 1):
        batch('wing.endFrames.%d' % side, 130)
        x = side*END
        profile = skin(x)
        left, right = sorted((side*58*B, x-side*.015))
        cornice(left, right, side)
        for i in range(1, 5):
            _, y, z = profile[i]
            box((x-side*.027, (100+y)/2, z), (.074, y-100, .072), FRAME)
        for y in (101.8, 104.2, 106.6, 109., 111.32):
            for a, b in zip(profile[4:], profile[5:]):
                if b[1] < y <= a[1]:
                    z = mix(a, b, (y-a[1])/(b[1]-a[1]))[2]
                    box((x-side*.036, y, (F+z)/2), (.095, .09, z-F), FRAME)
                    break
        for x0 in (x, side*(57*B+END)/2):
            tube((x0-.29, 111.28, F+.42), (x0+.29, 111.28, F+.42), .28, PIN)
            box((x0, 111.28, F+.11), (.53, .75, .22), ENAMEL)


def bay(i, drops=None):
    left = i*B if i > -58 else -END
    right = (i+1)*B if i < 57 else END
    a, b = skin(left), skin(right)
    glazing(a, b)
    lining(a, b)
    for x in (left, (left+right)/2):
        pts = diaphragm(x)
        rib(pts)
        ties(pts, -11<=i<=-7 or 8<=i<=12)
        k = round(x/(B/2))
        if drops and k in drops:
            supply(x, drops[k], F)


def build():
    counter_displays()
    drops = waiting_areas()
    # The central 28 bays share a constant section. Only the 8 outside
    # the shop wall have a mezzanine post under the intermediate rib.
    # Respect the occupied 3F envelope at G19 and G22–23. The outer
    # two cable pairs of the usual open bay would pierce the window desks.
    for name, indices in (('wing.concourse', range(-6, 8)),
                          ('wing.central', (-14,-13,-12,13)),
                          ('wing.concourse.room', (-10,-9,-8,-7,8,9)),
                          ('wing.central.room', (-11,10,11,12))):
        batch(name, 179)
        bay(indices[0])
        for i in indices[1:]:
            duplicate(name, ((i-indices[0])*B, 0, 0), 179)
    # Tapered wings, including a 15.2 m closing bay on each end. Group
    # only adjacent bays so the renderer can cull them in 57.6 m sets.
    for first in (*range(-58, -14, 4), *range(14, 58, 4)):
        batch('wing.profile.%d' % first, 179)
        for j in range(first, first+4):
            bay(j, drops)
    batch('wing.close', 179)
    pts = diaphragm(END)
    rib(pts)
    ties(pts)
    end_frames()
    batch('wing.fascia', 144)
    fascia(B/2)
    for i in range(-58, 58):
        if i:
            duplicate('wing.fascia', (i*B, 0, 0), 144)
    # Local fittings disappear sooner than the structural silhouette.
    batch('wing.shoes', 58)
    shoes(0)
    for j in range(-116, 117):
        if j:
            x = j*B/2
            if abs(j) >= 115:
                x = (1 if j > 0 else -1)*(END if abs(j) == 116 else (57*B+END)/2)
            duplicate('wing.shoes', (x, 0, 0), 58)
