"""Visible passenger-side fittings in the two 3F arrivals halls of KIX T1.

The airport distinguishes passport readers, the joint kiosks and walk-through
lanes here from the customs gates after baggage claim on 1F.
https://www.kansai-airport.or.jp/node/86
https://www.kansai-airport.or.jp/notices/4273
https://jpn.nec.com/press/202503/20250325_02.html

The south preview (0066, 0278, 0280) shows timber counters, pairs of dark
displays, folded dividers, low foot plates and STOP markers. The blue sheets
are temporary floor protection visible before opening and are omitted here.
https://www.aviationwire.jp/archives/318504
The north preview (0647, 0663, 0683, 0779, 0789) and Travel Watch (02–08)
show the high white poles, blue-edged flaps and curved kiosk privacy fins.
https://www.aviationwire.jp/archives/320349
https://travel.watch.impress.co.jp/docs/news/1670582.html
Gate proportions use 50 hand-picked points in the 640 x 427 images 0789
and 0647. A joint perspective fit of repeated noses, feet, mast centres
and bases with a separate pose, focal length and radial term per image
gives a mast-to-nose span of 1.086 pitches and a body height of .773
pitches. A nominal .87 m countertop suggests a pitch near 1.13 m. With
the rounded 1.15 m pitch, .865 m above the mat, 1.248 m setback and
2.792 m mast centre above the mat, the 2D reprojection RMS is about
4.75 px (3.36 px per coordinate), respectively 6.54 and 3.19 px. The
same photos were used for fitting, so these are not independent checks.
The 1.45 m case is consistent with an earlier Panasonic interview. Other
coverage calls that figure the width. Neither is a dimensioned KIX drawing.
https://news.mynavi.jp/article/newsinsight-46/
https://travel.watch.impress.co.jp/docs/news/1097338.html
The narrower walk-through unit, with two green flaps and a pill-shaped head,
is a separate installation in the NEC press photograph.
https://www.watch.impress.co.jp/docs/news/1672567.html

Metric sizes, pitch, numbering outside the photographed examples and grouping
are perspective fits, not as-built data. All openings are shown passable for
the tour. No working inspection systems or back-of-house spaces are depicted.
"""
from math import cos, pi, sin
import kit
from kit import add, block, box, duplicate, mul, prototype, quad, sign, sub, tube


FLOOR = -4.8
PITCH = 1.15
NOSE = .725
POLE = NOSE-1.248
POLE_Z = 2.80
SIDES = (-1, 1)
SHELL = 'EEEEE9'
ALLOY = 'metal:BFC5C8'
BASE = 'metal:606973'
SEAM = 'metal:383F48'
BLACK = '151A1D'
LENS = 'metal:1C2931'
SCREEN = 'metal:1F282C'
TEAL = 'glass:A9CFD1'
BLUE = 'light:568FFF'
GREEN = 'light:41DD78'
PREFIX = 'ingress.desks.'


def _round(x, y, z, w, d, h, r, mat, *, slope=0., steps=2, bottom=False, top=True):
    """Filleted horizontal section. z is the underside at the centre line."""
    assert 0 < 2*r < min(w, d) and h > 0
    ring = []
    for j, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for k in range(steps+1):
            t = (j+k/steps)*pi*.5
            u, v = a*(w*.5-r)+r*cos(t), b*(d*.5-r)+r*sin(t)
            ring.append((x+u, y+v, z-slope*v))
    n = len(ring)
    faces = [(i, (i+1)%n, n+(i+1)%n, n+i) for i in range(n)]
    if bottom:
        faces.append(tuple(reversed(range(n))))
    if top:
        faces.append(tuple(range(n, 2*n)))
    kit.cur.add(ring+[(u, v, t+h) for u, v, t in ring], faces, mat)


def _upright(x, y, z, w, h, d, r, mat, steps=2):
    """Shallow rounded case, facing the arriving traveller at local +Y."""
    first = len(kit.cur.v)
    _round(0, 0, 0, w, h, d, r, mat, steps=steps, bottom=True)
    kit.cur.v[first:] = [(x+u, y+d*.5-t, z+v) for u, v, t in kit.cur.v[first:]]


def _art(center, right, up, key, start=0., end=1.):
    # Oriented UV face for sloping trays, floor stickers and number strips.
    a, b = sub(center, mul(up, .5)), add(center, mul(up, .5))
    h = mul(right, .5)
    kit.cur.uv[len(kit.cur.f)] = [(start, 0), (end, 0), (end, 1), (start, 1)]
    quad(sub(a, h), add(a, h), add(b, h), sub(b, h), 'sign:ingress_'+key)


def _number(x, y, z, text, w, *, unit=False):
    chars, key = ('0123456789H', 'film_unit') if unit else ('12345678', 'film_lane')
    for j, ch in enumerate(text):
        i = chars.index(ch)
        u = x+((len(text)-1)*.5-j)*w
        _art((u, y, z), (-w, 0, 0), (0, 0, w*1.5), key,
             (i+.025)/len(chars), (i+.975)/len(chars))


def _plate(x, y, z, w, d, h, material, *, top=True):
    box((x, y, z+h*.5), (w, d, h), material, caps=(False, top))


def _desk(ceiling):
    """Pair of staff positions with one passenger lane to either side."""
    # Recessed plinth and small metal guards on the corners of the timber.
    _plate(0, 0, 0, 1.55, 1.814, .109, ALLOY, top=False)
    box((0, 0, .6195), (1.608, 1.856, 1.021), 'wall:D5A577', caps=(True, False))
    box((0, 0, 1.147), (1.636, 1.882, .034), '906949', caps=(True, False))
    box((0, 0, 1.178), (1.65, 1.90, .028), '72543E')
    for s in SIDES:
        for t in SIDES:
            box((s*.795, t*.915, .612), (.028, .032, 1.036), ALLOY, caps=(True,False))
        # Service hatches, handle, small dark inset and socket on the return.
        for y in (-.523, .561):
            box((s*.805, y, .616), (.002, .006, .99), '986F51')
        box((s*.811, .412, .773), (.014, .026, .253), ALLOY)
        box((s*.809, -.173, .878), (.010, .332, .121), '98704D')
        box((s*.816, -.173, .878), (.004, .278, .093), 'A6CBDC')
        box((s*.811, -.209, .392), (.014, .125, .107), ALLOY)
        box((s*.622, .933, .567), (.072, .010, .139), BASE)
        box((s*.622, .940, .567), (.049, .004, .111), BLACK)
        # Face and returns in clear acrylic. Thin translucent bands remain
        # legible against the adjacent booth without a second full sheet.
        for z, top, mat in ((1.192, 1.328, TEAL), (1.328, 1.471, 'glass:DCE6E3'),
                            (1.471, 1.794, TEAL)):
            quad((s*.773, -.819, z), (s*.773, .899, z),
                 (s*.773, .899, top), (s*.773, -.819, top), mat)
        for h in (1.338, 1.374, 1.410, 1.446):
            quad((s*.775, -.819, h), (s*.775, .899, h),
                 (s*.775, .899, h+.012), (s*.775, -.819, h+.012), 'E1E7E3')
        _plate(s*.773, .899, 1.192, .016, .016, .602, ALLOY)
        # Low pads stand on the floor. Their perimeters are under 30 mm.
        x = s*.407
        _round(x, 1.282, 0, .662, .559, .019, .032, BASE)
        _round(x, 1.282, .019, .641, .531, .010, .028, '948E88')
        _art((x, 2.80, .004), (-.359, 0, 0), (0, -.359, 0), 'film_stop')
    quad((.773, .899, 1.192), (-.773, .899, 1.192),
         (-.773, .899, 1.794), (.773, .899, 1.794), TEAL)
    # Individual warm grey face frames. The twin monitors in the preview
    # are off, with a slim central bezel and a tilted reflective front.
    _plate(0, .545, 1.192, .101, .092, ceiling-1.192, 'metal:D5D3CE', top=False)
    box((0, .630, 2.484), (1.822, .088, .101), SEAM)
    for s in SIDES:
        first = len(kit.cur.v)
        box((s*.587, 0, 0), (1.170, .086, .664), 'metal:262930')
        box((s*.587, .044, 0), (1.135, .004, .629), SCREEN)
        # The top edge projects towards a viewer approaching from +Y.
        kit.cur.v[first:] = [(x, .705+y*cos(.095)+z*sin(.095),
                             2.484+z*cos(.095)-y*sin(.095)) for x,y,z in kit.cur.v[first:]]
    # Zero-thickness paint shares only its boundary with the next module.
    quad((-1.8, 2.247, .004), (1.8, 2.247, .004),
         (1.8, 2.453, .004), (-1.8, 2.453, .004), 'EDB63A')


def _divider():
    """Folded pairs of brushed gates, parked on the aisle centre line."""
    for y in (-.876, .876):
        _plate(0, y, 0, .108, .121, .028, ALLOY)
        _plate(0, y, .028, .064, .064, 1.023, ALLOY)
    for s in SIDES:
        x = .034*s
        for z in (.105, 1.011):
            box((x, 0, z), (.025, 1.693, .041), ALLOY)
        for k in range(9):
            box((x, (k-4)*.204, .558), (.019, .021, .865), ALLOY, caps=(False, False))
        box((x, .015, .678), (.039, .226, .176), SEAM)


def _kiosk():
    """Joint immigration / customs kiosk, separate from the 1F customs lane."""
    _round(0, -.046, 0, .426, .597, .013, .041, SEAM)
    _round(0, -.024, .013, .324, .536, .041, .121, SHELL, steps=3)
    _round(0, -.085, .054, .314, .263, .384, .025, SHELL, top=False)
    _round(0, -.085, .438, .312, .261, .005, .024, 'B6BABB', top=False)
    _round(0, -.085, .443, .314, .263, .518, .025, SHELL, top=False)
    # Counter, sloping towards the passenger. All markings are coplanar
    # within the artwork, which sits just above the curved white housing.
    slope = .215
    _round(0, 0, .910, .718, .614, .084, .072, SHELL, bottom=True, slope=slope, steps=3)
    _art((0, .089, .997-slope*.089), (-.641, 0, 0),
         (0, -.312, .312*slope), 'panel_vjw_tray')
    _upright(0, -.167, 1.318, .392, .678, .135, .038, SHELL)
    box((0, -.096, 1.315), (.232, .009, .412), SEAM)
    sign((0, -.089, 1.315), .224, .398, (0,1), 'ingress_lcd_vjw')
    for s in SIDES:
        # Curved privacy glass with edge tint. A shared sheet between
        # the two optical paths keeps the edges from turning opaque.
        x = .194*s
        curve = []
        for i in range(11):
            y = -.117+.237*sin(i*pi/10)
            curve.append((x+s*.096*(y+.153), y, 1.305-.278*cos(i*pi/10)))
        for a, b in zip(curve, curve[1:]):
            quad((x, -.153, a[2]), a, b, (x, -.153, b[2]), TEAL)
            quad(a, (a[0]+s*.004,a[1],a[2]),
                 (b[0]+s*.004,b[1],b[2]), b, '78AAA7')
        for h in (1.157, 1.463):
            box((s*.151, -.097, h), (.018, .009, .157), 'light:E6F7FD')
        _upright(s*.167, -.094, 1.310, .051, .142, .015, .008, BLACK)
        _upright(s*.244, -.22, 1.044, .162, .175, .059, .046, SHELL)
        _upright(s*.260, -.189, 1.073, .105, .080, .009, .025, LENS)
    # Black hood, offset optical window and green status strip.
    _upright(0, -.167, 1.744, .397, .355, .148, .047, 'E7E9E7', steps=3)
    _upright(0, -.092, 1.744, .394, .349, .008, .044, BLACK, steps=3)
    _upright(0, -.086, 1.732, .032, .156, .006, .014, '0B1016')
    tube((0, -.083, 1.690), (0, -.079, 1.690), .009, LENS, 8, caps=(False,True))
    _upright(0, -.087, 1.907, .132, .025, .009, .011, GREEN)


def _serial(index):
    # H38 through H43 are visible on the north bank. The sequence beyond
    # the photographs is illustrative and independent of airport data.
    _number(-.121, -.085, 1.859, 'H%02d' % (index % 100), .031, unit=True)


def _arrows():
    # A luminous double chevron wraps around the rounded nose. It points
    # towards the adjacent lane, just as in the north hall photograph.
    def point(t, z):
        return .137*sin(t), NOSE-.132+.137*cos(t), z
    for center in (-.40, .40):
        for s in SIDES:
            # Follow the curvature in small sections, retaining a real lip.
            for k in range(2):
                a, b = center+.31-.28*k, center+.03-.28*k
                za, zb = .658+s*.051*k, .658+s*.051*(k+1)
                p, q, u, v = point(a, za), point(a-.36, za), point(b-.36, zb), point(b, zb)
                # Use the short diagonal on both arms. The long chord
                # would let the curved housing break through the glyph.
                kit.tri(p, q if s>0 else v, v if s>0 else q, GREEN)
                kit.tri(q, u if s>0 else v, v if s>0 else u, GREEN)


def _reader():
    """Passport tray and portrait display, angled towards the open lane."""
    first = len(kit.cur.v)
    _round(0, 0, .853, .212, .169, .235, .036, 'D7D9D7', top=False)
    # The pedestal meets the incline from below. A flat neck this tall
    # would cut through the passenger-facing edge of the reader window.
    for j in range(first, len(kit.cur.v)):
        x, y, z = kit.cur.v[j]
        if z > 1.:
            kit.cur.v[j] = x, y, z-.435*y
    _round(0, .068, 1.036, .298, .246, .058, .025, SHELL, bottom=True, slope=.435)
    # The dark reader window is on the same incline as the shallow tray.
    def inset(x, y, w, d, mat):
        def pt(a, b):
            v = y+b*d*.5
            return x+a*w*.5, v, 1.097-(v-.068)*.435
        quad(pt(-1,-1), pt(1,-1), pt(1,1), pt(-1,1), mat)
    inset(0, .052, .208, .103, LENS)
    for s in SIDES:
        inset(.067*s, .139, .048, .023, 'A65848')
    inset(-.121, .085, .014, .131, 'E6B438')
    # The inclined display meets the tray at its lower rear corner.
    screen = len(kit.cur.v)
    _upright(0, -.027, 1.512, .302, .788, .073, .025, SHELL)
    box((0, .011, 1.511), (.273, .005, .748), SEAM)
    sign((0, .015, 1.514), .264, .660, (0, 1), 'ingress_lcd_passport')
    tilt, yaw = .088, .998
    c, s = cos(yaw), sin(yaw)
    for j in range(first, len(kit.cur.v)):
        x, y, z = kit.cur.v[j]
        if j >= screen:
            y, z = y*cos(tilt)-(z-1.119)*sin(tilt), 1.119+(z-1.119)*cos(tilt)+y*sin(tilt)
        kit.cur.v[j] = (c*x+s*y-.033, -s*x+c*y+.091, z)


def _post(active):
    """White passport-reader pier, door leaves shown folded along the side."""
    depth = 2*NOSE
    _round(0, 0, .008, .248, depth-.036, .042, .118, BASE, steps=3, top=False)
    _round(0, 0, .050, .268, depth, .471, .132, SHELL, steps=4,
           bottom=True, top=False)
    start = len(kit.cur.f)
    _round(0, 0, .521, .268, depth, .269, .132, SHELL, steps=4, top=False)
    for j in range(start, len(kit.cur.f)):
        if min(kit.cur.v[i][1] for i in kit.cur.f[j]) > NOSE-.133:
            kit.cur.m[j] = BLACK
    _round(0, 0, .790, .268, depth, .054, .132, SHELL, steps=4, top=False)
    _round(0, 0, .844, .268, depth, .010, .132, SEAM, steps=4, top=False)
    _round(0, 0, .854, .268, depth, .019, .132, SHELL, steps=4)
    # A ninth, unnumbered mast stands on the end pier in image 0647.
    z = POLE_Z
    tube((0,POLE,.873), (0,POLE,z-.057), .051, SHELL, 12, caps=(False,False))
    tube((0,POLE,z-.065), (0,POLE,z+.053), .079, SHELL, 12)
    # In the frontal photograph the white heads run across the top of
    # the posts, offset slightly towards each open lane. Angle estimated.
    def head(t):
        return t*sin(1.07), POLE+t*cos(1.07), z
    tube(head(-.128), head(.136), .068, SHELL, 12)
    tube(head(.136), head(.146), .034, SEAM, 10, caps=(False,True))
    tube(head(.146), head(.154), .023, LENS, 10, caps=(False,True))
    if not active:
        return
    for s in SIDES:
        box((s*.1375, .215, .651), (.009, .428, .016), 'B0B4B2')
        # One pair of retracted leaves per lane. The second belongs to
        # the facing edge of the next pier, never outside an end pier.
        pier = 0 if s>0 else PITCH
        x = pier+s*.157
        _plate(pier+s*.145, POLE-.031, .082, .026, .051, .778, BLUE)
        quad((x, POLE-.034, .089), (x, POLE+.348, .089),
             (x, POLE+.348, 1.265), (x, POLE-.034, 1.265), 'glass:A6C8EE')
        box((x, POLE+.347, .677), (.008, .008, 1.179), '70A3E2')
        box((x, POLE+.157, 1.262), (.011, .345, .017), 'E4D54D')
    _arrows()
    _reader()
    box((0, POLE+.055, z-.245), (.128, .019, .192), SHELL)
    box((0, POLE+.055, 1.484), (.219, .020, .164), 'DCDFE2')
    sign((0, POLE+.068, 1.484), .209, .151, (0,1), 'ingress_print_gate_notice')


def _walk_gate():
    # The dedicated walk-through lane has no passport tray or chevron piers.
    _plate(0, 0, 0, 1.59, 3.394, .008, '3A3D43')
    for s in SIDES:
        x = .626*s
        _round(x, 0, .008, .273, 2.374, .038, .073, ALLOY)
        # The glass below the handrail remains open to the adjacent view.
        for y in (-.879, .879):
            _round(x, y, .046, .135, .145, .823, .032, SHELL, top=False)
        _round(x, -.366, .046, .168, .548, .823, .044, SHELL, top=False)
        for v, w in ((-.812,-.64),(-.092,.812)):
            quad((x,v,.046), (x,w,.046), (x,w,.869), (x,v,.869), TEAL)
        _round(x, 0, .869, .209, 2.322, .024, .098, BLACK, bottom=True, steps=3, top=False)
        _round(x, 0, .893, .209, 2.322, .032, .098, SHELL, steps=3)
        _plate(x, -.864, .925, .073, .073, 1.271, SHELL)
        _upright(x, -.852, 2.197, .090, .154, .088, .028, SHELL)
        _upright(x, -.806, 2.197, .053, .116, .012, .021, BLACK)
        # Clear green swing doors in the open position, parallel to the run.
        u = .525*s
        box((u, -.592, .635), (.039, .057, .343), ALLOY)
        quad((u, -.590, .512), (u, -.181, .512),
             (u, -.181, .812), (u, -.590, .812), 'glass:80CABB')
        box((u, -.2, .66), (.009, .012, .287), 'light:88DACC')
    x = .626
    _plate(x, .345, .925, .069, .071, .268, ALLOY)
    _upright(x, .345, 1.371, .203, .552, .130, .098, SHELL, steps=5)
    _upright(x, .410, 1.371, .197, .542, .014, .095, BLACK, steps=5)
    sign((x, .420, 1.315), .137, .206, (0,1), 'ingress_lcd_wtg')
    for r, y, mat in ((.067,.421,'466889'), (.057,.425,LENS), (.024,.428,'101D2E')):
        tube((x, y-.004, 1.530), (x, y, 1.530), r, mat, 16, caps=(False,True))


def _turned(draw, hand):
    """Local -Y becomes +X on the north side, -X on the south."""
    draw()
    kit.cur.v[:] = [(-hand*y, hand*x, z) for x,y,z in kit.cur.v]


def _lane_labels():
    for k in range(8):
        x = (k-4)*PITCH
        _number(x, POLE+.068, POLE_Z-.245, str(k+1), .121)
        _number(x, NOSE+.002, .435, str(k+1), .080)


def _rows(key, points, draw, far):
    if points:
        prototype(PREFIX+key)
        draw()
        for x, y in points:
            duplicate(PREFIX+key, (x, y, FLOOR), far)


def build(desks, kiosks, gates, ceiling=3.48, wtg=()):
    """Receive centre points in Blender metres. Walking surfaces belong to the hall."""
    desks, kiosks, gates, wtg = map(tuple, (desks, kiosks, gates, wtg))
    _rows('counter', desks, lambda: _desk(ceiling), 109)
    # Adjacent desks share their central stack of folded leaves.
    bars = sorted({(round(x+s*1.80, 5), y) for x,y in desks for s in SIDES})
    _rows('divider', bars, _divider, 68)
    for x, y in desks:
        block(x-.825, y-.950, x+.825, y+.950, FLOOR)
    for x, y in bars:
        block(x-.054, y-.937, x+.054, y+.937, FLOOR)

    _rows('kiosk', kiosks, _kiosk, 86)
    if kiosks:
        # One strip of digits per hall, independently culled from the bodies.
        for hand in SIDES:
            bank = [(i,x,y) for i,(x,y) in enumerate(kiosks) if (-1 if x<0 else 1)==hand]
            if not bank:
                continue
            kit.batch(PREFIX+'serial.'+str(hand), 31)
            for i, x, y in bank:
                first = len(kit.cur.v)
                _serial(i+25)
                kit.cur.v[first:] = [add((x,y,FLOOR),v) for v in kit.cur.v[first:]]
        for x, y in kiosks:
            block(x-.359, y-.307, x+.359, y+.307, FLOOR)

    for hand, suffix in ((1, '.north'), (-1, '.south')):
        systems = [(x,y) for x,y in gates if x*hand < 0]
        walks = [(x,y) for x,y in wtg if x*hand < 0]
        active = [(x,y+hand*k*PITCH) for x,y in systems for k in range(-4,4)]
        ends = [(x,y+hand*4*PITCH) for x,y in systems]
        _rows('reader'+suffix, active, lambda: _turned(lambda: _post(True), hand), 83)
        _rows('return'+suffix, ends, lambda: _turned(lambda: _post(False), hand), 83)
        _rows('digits'+suffix, systems, lambda: _turned(_lane_labels, hand), 47)
        _rows('walkthrough'+suffix, walks, lambda: _turned(_walk_gate, hand), 76)
        _rows('carpet'+suffix, systems,
              lambda: _plate(0,0,0,3.398,8*PITCH+.518,.008,'3A3C42'), 100)
        for x, y in active+ends:
            block(x-NOSE-.005, y-.163, x+NOSE+.005, y+.163, FLOOR)
        for x, y in active:
            block(x-.347, y-.228, x+.347, y+.228, FLOOR)
        for x, y in walks:
            for s in SIDES:
                u = y+s*.626
                block(x-1.187, u-.137, x+1.187, u+.137, FLOOR)
