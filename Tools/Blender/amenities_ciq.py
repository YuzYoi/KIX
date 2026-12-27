"""T1 4F, public CIQ PR Room behind H. Coordinates in Blender metres.

Kansai Airports, south end of departures, free access and printed handouts
https://www.kansai-airport.or.jp/service/other/ciq
Osaka Customs, 2026-04. The plan puts the room beside the south amenities.
The three photographs show the two open sides, eight framed sheets, carpet,
two four-part stools, leaflet rack, recessed return and short-throw projector.
https://www.customs.go.jp/osaka/news/news_pdf/kanku-PRroom.pdf
Passenger approach past H, May 2025
https://ameblo.jp/blog-memorandum/entry-12906739028.html

The plan is schematic. Fit the entry and poster pitches to the 1.44 m
facade joints and photographed wall proportions. Dimensions, finishes, side
glazing and the termination of the short hall return are estimates. There
is no inferred connection to security or to rooms behind the display.
"""
from math import cos, pi, sin
import kit
from kit import batch, beam, block, box, duplicate, lightbox, quad, sign, tube, walk

LEFT, RIGHT = 129.60, 141.12
FRONT, INNER, BACK = 48.484, 48.716, 56.72
WALL, EDGE, AISLE = 129.82, 136.80, 140.92
H, HEAD, PILE = 2.74, 3.61, .012
PANEL = 'wall:E7E5DF'
LINER = 'wall:D9D9D5'
TRIM = 'metal:B9BEBD'
GRAPHITE = 'metal:353638'
BLUE = 'metal:548AB4'
FACE = (0, -1)
SEATS = ((131.96, 53.78), (134.82, 51.40))


def _wall(x1, y1, x2, y2, mat=PANEL, top=H):
    box(((x1+x2)/2, (y1+y2)/2, top/2), (x2-x1, y2-y1, top), mat,
        caps=(False, top > H))
    block(x1, y1, x2, y2, 0)


def _shell():
    # immigration.floor4 already supplies the entire tiled substrate.
    # immigration.partitions retains its high cap across the two openings.
    batch('service.ciq.shell', 285)
    walk(LEFT, 48.45, RIGHT, 57.48, 0)
    _wall(LEFT, INNER, WALL, 57.28)
    _wall(LEFT, FRONT, 130.42, INNER)
    _wall(135.98, FRONT, EDGE, INNER)
    _wall(WALL, BACK, 134.92, 57.28)
    _wall(135.97, BACK, EDGE, 57.28)
    _wall(136.62, 55.17, EDGE, BACK, LINER)
    _wall(LEFT, 57.28, EDGE, 57.48, LINER)
    _wall(EDGE, 57.28, RIGHT, 57.48, LINER, HEAD)
    box(((LEFT+EDGE)/2, (FRONT+57.48)/2, (H+HEAD)/2),
        (EDGE-LEFT, 57.48-FRONT, HEAD-H), PANEL)
    box(((EDGE+AISLE)/2, 48.60, 3.485), (AISLE-EDGE, .232, .25), LINER)
    for x in (130.42, 135.98):
        box((x, 48.60, 1.36), (.025, .255, 2.72), TRIM, caps=(False, True))
        block(x-.0125, 48.4725, x+.0125, 48.7275, 0)
    box((133.20, 48.60, H-.01), (5.594, .255, .02), TRIM, caps=(True, False))
    box((133.20, FRONT-.002, (H+HEAD)/2), (.009, .004, HEAD-H), 'B8B9B4')
    lightbox((133.20, 48.469, 3.19), 2.85, .702, FACE, 'service_way_ciq',
             depth=.038, trim=.011)
    # Two exposed edges. Return the thin carpet to the tiled slab at both.
    batch('service.floor.carpet.ciq', 112)
    quad((WALL, INNER, PILE), (136.62, INNER, PILE),
         (136.62, BACK, PILE), (WALL, BACK, PILE), 'floor:706A68')
    quad((130.42, INNER-.021, 0), (135.98, INNER-.021, 0),
         (135.98, INNER, PILE), (130.42, INNER, PILE), TRIM)
    quad((136.62, INNER, PILE), (136.641, INNER, 0),
         (136.641, 55.17, 0), (136.62, 55.17, PILE), TRIM)
    quad((134.92, BACK, PILE), (135.97, BACK, PILE),
         (135.97, BACK+.021, 0), (134.92, BACK+.021, 0), TRIM)


def _return():
    # The right-hand strip is continuous with the public hall. The blue
    # uprights frame a view towards the existing tall outer glazing.
    batch('service.ciq.return', 138)
    _wall(AISLE, FRONT, RIGHT, INNER, BLUE, HEAD)
    box(((AISLE+RIGHT)/2, 53.475, HEAD/2), (RIGHT-AISLE, 2.21, HEAD),
        'metal:606D78', caps=(False, True))
    block(AISLE, INNER, RIGHT, 57.28, 0)
    for a, b in ((INNER, 52.37), (54.58, 57.28)):
        x = (AISLE+RIGHT)*.5
        quad((x, b, 0), (x, a, 0), (x, a, HEAD), (x, b, HEAD), 'glass:ADCBD2')
        for y in (a+.08, (a+b)*.5, b-.08):
            box((x, y, HEAD/2), (.196, .16, HEAD), BLUE, caps=(False, True))
        for z in (.113, 2.89, 3.53):
            box((x, (a+b)/2, z), (.126, b-a-.32, .126), TRIM)
    for y in (52.49, 54.46):
        box((140.846, y, 1.55), (.148, .24, 3.10), BLUE, caps=(False, True))
        box((140.758, y, .167), (.028, .205, .334), GRAPHITE, caps=(False, True))
        block(140.744, y-.12, AISLE, y+.12, 0)
    box((140.903, 53.475, 1.12), (.034, 1.657, 2.24), 'metal:979FA3',
        caps=(False, True))
    box((140.882, 53.475, 1.12), (.008, .011, 2.24), GRAPHITE)
    block(140.886, 52.6465, AISLE, 54.3035, 0)
    block(140.878, 53.4695, 140.886, 53.4805, 0)
    for i in range(6):
        box((140.907, 53.475, 2.53+i*.049), (.026, 1.32, .018), GRAPHITE)
    # Blue returns and high diagonal members seen through the open right
    # flank. Keep a closed backing behind this last bay of the photo.
    box((138.86, 57.253, 1.676), (4.12, .054, 3.352), 'metal:9DAFB9',
        caps=(False, True))
    for u in (137.03, 138.09, 140.49):
        box((u, 57.135, 1.476), (.24, .182, 2.952), BLUE, caps=(False, True))
        block(u-.12, 57.02, u+.12, 57.226, 0)
        box((u, 57.032, .117), (.219, .024, .234), GRAPHITE, caps=(False, True))
        for j in range(6):
            box((u, 57.039, .306+j*.034), (.178, .010, .018), 'metal:355364')
    box((139.29, 57.193, 1.374), (2.16, .066, 2.748), 'metal:616F79',
        caps=(False, True))
    for i in range(5):
        box((139.29, 57.152, 2.29+i*.063), (1.89, .016, .026), GRAPHITE)
    for u, dx in ((137.03, .51), (140.49, -.51)):
        beam((u, 57.136, 2.902), (u+dx, 57.136, 3.59), .047, .047, GRAPHITE)
    block(EDGE, 57.226, AISLE, 57.28, 0)
    block(138.21, 57.16, 140.37, 57.226, 0)
    # Narrow grey leaf and cupboard return beside the projected picture.
    box((136.603, 55.961, 1.077), (.034, 1.05, 2.154), 'metal:9B9D9B')
    box((136.578, 55.961, 1.058), (.016, .969, 2.066), 'C3C4C0')
    block(136.57, 55.436, 136.62, 56.486, 0)
    box((136.555, 55.676, 2.03), (.03, .25, .055), TRIM)
    tube((136.572, 56.35, 1.005), (136.513, 56.35, 1.005), .024, TRIM)
    tube((136.513, 56.35, 1.005), (136.513, 56.24, 1.005), .015, GRAPHITE)
    block(136.50, 56.22, 136.62, 56.38, 0)


def _ceiling():
    batch('service.ceiling.ciq', 104)
    for x in (130.98, 133.20, 135.42):
        for y in (50.02, 52.60, 55.18):
            box((x, y, H-.009), (.219, 1.278, .018), TRIM, caps=(True, False))
            box((x, y, H-.021), (.18, 1.236, .006), 'light:FFF7EC', caps=(True, False))
    batch('service.ciq.ceiling.details', 44)
    for x, y in ((131.97, 51.40), (134.58, 53.40), (131.97, 55.46)):
        box((x, y, H-.008), (.438, .438, .016), TRIM, caps=(True, False))
        for i in range(6):
            w = .396-.058*i
            box((x, y, H-.018-.004*i), (w, w, .004),
                'metal:767A7B' if i%2==0 else LINER, caps=(True, False))
    for x in (130.30, 136.06):
        box((x, 49.50, H-.002), (.51, .51, .004), 'ACAFA9', caps=(True, False))
        box((x, 49.50, H-.006), (.492, .492, .004), PANEL, caps=(True, False))
    for y in (50.22, 54.45):
        tube((134.48, y, H-.015), (134.48, y, H), .108, TRIM, 12, caps=(True, False))
        tube((134.48, y, H-.041), (134.48, y, H-.015), .078, 'C3C3BE', 12,
             caps=(True, False))


def _stools():
    """Four soft wedges on one dark recessed foot. Curved piping at the seam."""
    name = 'service.ciq.ottoman'
    kit.prototype(name)
    tube((0, 0, 0), (0, 0, .079), .935, '312C2C', 36, caps=(False, True))
    # The curved corners of each rolled edge narrow towards the crown.
    for k in range(4):
        a = k*pi/2
        def ring(z, inset):
            inner = .007+inset
            r = .962-2*inset
            arc = [(inner+r*cos(i*pi/20), inner+r*sin(i*pi/20)) for i in range(11)]
            return [(x*cos(a)-y*sin(a), x*sin(a)+y*cos(a), z)
                    for x, y in [(inner, inner)]+arc]
        p = ring(.079, .024)
        kit.cur.add(p, [tuple(reversed(range(len(p))))], '503A30')
        for z, inset, colour in ((.104, .003, '634B40'), (.238, 0, '6E5143'),
                                 (.348, .004, '6E5143'), (.366, .007, '604236'),
                                 (.374, .003, '4F372E'), (.384, .005, '553C32'),
                                 (.407, .023, '866854'), (.418, .047, '90745D')):
            q = ring(z, inset)
            m = len(p)
            faces = [(i, i+1, i+1+m, i+m) for i in range(1, m-1)]
            faces.extend(((0, 1, m+1, m), (m-1, 0, m, 2*m-1)))
            kit.cur.add(p+q, faces, colour, m-2)
            p = q
        kit.cur.add(p, [tuple(range(len(p)))], ('866D56', '836953')[k%2])
    for x, y in SEATS:
        duplicate(name, (x, y, PILE), 68)
        # World sweeps a .25 m disc against rectangles. Sample a quarter
        # circle with overlapping chords, leaving no square invisible corners.
        for i in range(13):
            a = (i+.5)*pi/26
            w, d = .979*cos(a), .979*sin(a)
            block(x-w, y-d, x+w, y+d, 0)


def _exhibit():
    batch('service.ciq.exhibits', 76)
    for i in range(8):
        y = 49.56+i*.905
        # Two flush clips span the stand-off at the folded frame edge.
        for d in (-.21,.21):
            box((WALL+.00175, y+d, 1.526), (.0035, .063, .79), TRIM)
        lightbox((WALL+.021, y, 1.526), .712, 1.00, (1, 0),
                 'service_print_ciq_'+str(i), depth=.041, trim=.013)
    block(WALL, 49.204, WALL+.0415, 56.251, 0)
    # A projected image lies directly on plaster. The small hardware above
    # it is the white short-throw unit, with a recessed lens and vent slots.
    x = 132.66
    sign((x, BACK-.004, 1.36), 2.496, 1.404, FACE, 'service_media_ciq')
    block(x-1.248, BACK-.004, x+1.248, BACK, 0)
    box((x, BACK-.032, 2.407), (.609, .064, .272), 'metal:9E9E9A')
    box((x, BACK-.185, 2.411), (.145, .242, .118), TRIM)
    box((x, BACK-.403, 2.414), (.584, .292, .14), 'E8E8E2')
    box((x, BACK-.465, 2.29), (.158, .123, .108), 'metal:636361')
    for dx in (-.235, .235):
        for i in range(6):
            box((x+dx, BACK-.551, 2.369+.016*i), (.068, .004, .008), '999C9B')
    for dx in (-1.14, -.38, .38, 1.14):
        box((x+dx, BACK-.009, 2.125), (.064, .018, .112), 'D6D6D0')
    batch('service.ciq.skirting', 45)
    box((WALL+.007, (INNER+BACK-.014)/2, PILE+.033), (.014, BACK-INNER-.014, .066), 'DAD8D1')
    box((132.37, BACK-.007, PILE+.033), (5.10, .014, .066), 'DAD8D1')
    for i in range(4):
        y = 49.31+1.69*i
        box((WALL+.008, y, .353), (.016, .077, .126), GRAPHITE)
        for z in (.326, .38):
            box((WALL+.018, y, z), (.004, .041, .039), 'DDDCD7')
    for u in (131.54, 132.66, 133.78, 135.08):
        v = BACK if u<134.92 else 57.28
        box((u, v-.008, .35), (.077, .016, .126), GRAPHITE)
        block(u-.0385, v-.02, u+.0385, v, 0)
        for z in (.323, .377):
            box((u, v-.018, z), (.041, .004, .039), 'DDDCD7')


def _rack():
    batch('service.ciq.rack', 46)
    x, y = 130.58, BACK-.33
    block(x-.468, y-.153, x+.468, y+.303, 0)
    for dx in (-.451, .451):
        box((x+dx, y+.075, PILE+.024), (.034, .455, .048), GRAPHITE, caps=(False, True))
        box((x+dx, y+.047, PILE+.876), (.034, .036, 1.656), GRAPHITE)
        box((x+dx, y+.215, PILE+.876), (.026, .036, 1.656), GRAPHITE)
    box((x, y+.123, PILE+1.726), (.938, .229, .044), GRAPHITE)
    for i in range(4):
        z = PILE+.175+i*.382
        box((x, y+.116, z), (.868, .26, .026), GRAPHITE)
        # The four trays use different crops of one small sheet texture.
        sign((x, y, z+.181), .859, .332, FACE, 'service_print_ciq_leaflets')
        kit.cur.uv[len(kit.cur.f)-1] = [(u, (i+v)/4) for u,v in ((0,0),(1,0),(1,1),(0,1))]
        box((x, y+.053, z+.1805), (.859, .101, .335), 'E4E0D5')
        tube((x-.45, y-.023, z+.076), (x+.45, y-.023, z+.076), .008, GRAPHITE, 6)
        for u in (x-.45, x+.45):
            tube((u, y-.023, z+.076), (u, y+.031, z+.076), .0095, GRAPHITE, 6,
                 caps=(True, False))
    # A fire bottle is just visible at the end of the poster run.
    u, v = 129.971, 56.38
    block(u-.112, v-.12, u+.112, v+.12, 0)
    tube((u,v,PILE), (u,v,PILE+.039), .105, '992522', 12, caps=(False,True))
    tube((u,v,PILE+.039), (u,v,.464), .085, 'B02A22', 12, caps=(False,True))
    tube((u,v,.464), (u,v,.506), .036, TRIM)
    box((u, v, .518), (.045, .149, .024), GRAPHITE)
    box((u, v-.087, .256), (.095, .019, .181), 'E9DFCC')


def build():
    _shell()
    _return()
    _ceiling()
    _stools()
    _exhibit()
    _rack()
    kit.spot('serviceCIQ', '4F · CIQ 宣传室', 133.2, 45.1, 0, 0, -2)
