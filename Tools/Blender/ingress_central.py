"""T1 international bridge-side arrivals to the north/south gallery (3F).

Kansai Airports marks four apron-side escalators on both post-renovation
drawings. Their symbols locate groups, not numbered doors or surveyed axes.
https://www.mlit.go.jp/koku/content/001982331.pdf#page=7
https://kar.or.jp/review/wp-content/uploads/2026/11/スライド30-scaled.png
https://www.jal.co.jp/jp/ja/inter/airport/kix/info/

References/02_Engineering/07_Fujitec_T1.pdf p.2 upper left shows the glazed
screen, green rail and red belt under this curved roof. P.3 lists 1.20 m
treads, 30 degrees and a 6.96 m rise for one PLS-SL group. Use the existing
model's 6.90 m floor separation. Single flights, detailed locations, skins,
closed bridge-side doors and colours are fitted estimates. The northern
pair is set between the apron-side credit card lounge and the G20 seats.
The inner south flight is also set back to clear existing gate furniture.
There is no link into the departure seating or the Wing Shuttle platform.
"""
from math import sqrt

import kit
from kit import block, box, beam, lightbox, quad, ramp, sign, tube, walk
from terminal import F2, _balustrade


CENTRES = (-81.6, -61.2, 55.2, 112.8)
F3 = -4.8
Y = 106.2
JOIN = 99.70
SIDE = 1.50
RISE = F3 - F2
RUN = RISE * sqrt(3.)
COUNT = round(RISE / .225)
PITCH = RUN / COUNT
RAIL = .744
SCREEN = .990
LOBBY = 2.53
DOOR = 110.17
SHOE = 6.12
BRIGHT = 'metal:D4D9D9'
SATIN = 'metal:9BA9AF'
DARK = 'metal:45545C'
GLASS = 'glass:9BCFD1'
BELT = 'A22E31'
GREEN = 'metal:237554'
FASCIA = 'wall:CBD1D3'


def _steps(c):
    """Open underside concealed in the carrier. Each nose folds over a riser."""
    start = c - SIDE - RUN
    rise = RISE / COUNT
    profile = ((PITCH, 0), (.036, 0), (.035, .003), (-.006, .003),
               (-.012, -.002), (-.012, -.010), (0, -.012), (0, -rise-.002))
    for j in range(COUNT):
        x = start + j*PITCH
        z = F2 + (j+.5)*rise + .004
        for i, ((a, h), (b, k)) in enumerate(zip(profile, profile[1:])):
            material = 'up:69747A' if i == 0 else 'up:48525B' if i == 6 else 'up:F9C535'
            quad((x+a, Y-.600, z+h), (x+a, Y+.600, z+h),
                 (x+b, Y+.600, z+k), (x+b, Y-.600, z+k), material)


def _skirt(start, end, side):
    # Reuse the rounded handrail sweep from the canyon. Its local +Y becomes
    # +X. Keep one prototype for the four identical animated runs.
    y = Y + side*RAIL
    first = len(kit.cur.v)
    _balustrade(0, 0, F2, RUN, F3, BELT)
    kit.cur.v[first:] = [(start+v, y-u, z) for u, v, z in kit.cur.v[first:]]
    beam((start, y, F2), (end, y, F3), .292, .395, SATIN)
    beam((start, y, F2+.205), (end, y, F3+.205), .282, .026, DARK)
    for x, z, s in ((start, F2, -1), (end, F3, 1)):
        box((x+s*.54, y, z+.084), (1.130, .286, .205), SATIN)
        u = x+s*1.092
        box((u, y, z+.261), (.21, .207, .64), DARK)
        tube((u+s*.103, y, z+.477), (u+s*.117, y, z+.477), .043,
             'light:43D388' if s < 0 else 'light:E5544C', 10, caps=(False, True))
        tube((u, y, z+.579), (u, y, z+.595), .042, 'D8AF30', 8, caps=(False, True))
        tube((u, y, z+.594), (u, y, z+.612), .030, 'A83F36', 8, caps=(False, True))
        box((x+s*.512, y, z+.277), (1.024, .119, .199), BRIGHT)
    # A narrow joint line on the tapered underside returns into both shoes.
    beam((start+SHOE, Y+side*.931, F2+SHOE/sqrt(3.)-1.07),
         (end, Y+side*.931, F3-1.07), .045, .076, SATIN)


def _carrier(c):
    end = c-SIDE
    start = end-RUN
    # The solid machinery enclosure fills the low triangle under the flight.
    # The remaining clear span is open to the original waiting room below.
    # Splitting at SHOE avoids a concave return face at the underside.
    profile = ((start, F2-.196, F2-.31),
               (start+SHOE, F2+SHOE/sqrt(3.)-.196, F2-.31),
               (start+SHOE, F2+SHOE/sqrt(3.)-.196, F2+SHOE/sqrt(3.)-1.12),
               (end, F3-.196, F3-1.12))
    l, r = Y-.928, Y+.928
    for i, ((a, h, u), (b, k, v)) in enumerate(zip(profile, profile[1:])):
        if i != 1:
            quad((a, l, h), (b, l, k), (b, r, k), (a, r, h), DARK)
            for y, p, q, m, n, t, w in ((r, a, b, h, k, u, v), (l, b, a, k, h, v, u)):
                quad((p, y, m), (q, y, n), (q, y, w), (p, y, t), FASCIA)
        quad((a, l, u), (a, r, u), (b, r, v), (b, l, v), FASCIA)
    # Vertical cut at the upper landing. The deck conceals the top 320 mm.
    quad((end, l, F3-1.12), (end, r, F3-1.12),
         (end, r, F3-.32), (end, l, F3-.32), FASCIA)
    for side in (-1, 1):
        _skirt(start, end, side)
        y = Y + side*.929
        box((start+SHOE/2, y, F2+.076), (SHOE-.005, .022, .152), SATIN,
            caps=(False, True))
        for j in range(1, 6):
            x = start + SHOE*j/6
            h = (x-start)/sqrt(3.)-.34
            box((x, y, F2+h/2+.151), (.014, .009, h), '727F85')
    for j in range(1, 6):
        x = start + SHOE + (RUN-SHOE)*j/6
        z = F2+(x-start)/sqrt(3.)-1.125
        beam((x, Y-.915, z), (x, Y+.915, z), .012, .021, DARK)
    # The landing overlaps hide one half-step of shader travel at both ends.
    for x, z, s in ((start, F2, -1), (end, F3, 1)):
        box((x+s*.665, Y, z+.006), (1.337, 1.617, .012), SATIN, caps=(False, True))
        high = s > 0
        a, b = (.003, .52*PITCH) if high else (.002, .5*PITCH+.001)
        box((x-s*(a+b)/2, Y, z-(.008 if high else .01625)),
            (b-a, 1.214, .035), 'metal:90999E' if high else '69747A')
        box((x+s*(-PITCH*.47 if high else .026), Y, z+.014), (.053, 1.205, .013), 'E5B739')
        if high:
            box((x-PITCH*.494, Y, z-.122), (.026, 1.199, .244), DARK)
        for u in (.43, .88, 1.255):
            box((x+s*u, Y, z+.0125), (.009, 1.19, .001), DARK, caps=(False, True))


def _screen(a, b, n, *, rail=False, first=True, last=False):
    """One transparent optical surface with a shoe, mullions and a top channel."""
    height = 2.68
    length = abs(b[0]-a[0])+abs(b[1]-a[1])
    trim = .036/length

    def pt(t, h):
        return (a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1]), a[2]+t*(b[2]-a[2])+h)

    quad(pt(0, .10), pt(1, .10), pt(1, height-.046), pt(0, height-.046), GLASS)
    start, end = trim, 1-trim
    if a[2] != b[2]:
        # The diagonal ends bury into the landing posts without exposing a
        # cut face through either glass return.
        end = 1-.004/length
    beam(pt(start, .064), pt(end, .064), .069, .132, SATIN)
    beam(pt(start, height-.035), pt(end, height-.035), .069, .07, BRIGHT)
    for j in range(int(not first), n+int(last)):
        w = .074 if j in (0, n) else .052
        box(pt(j/n, height/2), (w, w, height-.003), BRIGHT, caps=(False, True))
    if rail:
        # A green round handhold set inboard on silver saddles (Fujitec p.2).
        dx, dy = (b[1]-a[1])/length, (a[0]-b[0])/length

        def seat(t, inset):
            x, y, z = pt(t, 1.038)
            return x+dx*inset, y+dy*inset, z

        tube(seat(.081/length, .082), seat(1-.081/length, .082), .031, GREEN, 8)
        for j in range(1, n):
            tube(seat(j/n, .021), seat(j/n, .071), .014, BRIGHT, 6, caps=(False, False))


def _vestibule(c):
    start, end = c-SIDE-RUN, c-SIDE
    left = start-LOBBY
    low, high = Y-SCREEN, Y+SCREEN
    # The bridge-side pocket is a closed room for disembarking travellers.
    # Its only walkable onward route is the escalator. In particular the
    # continuous existing 2F walk rectangle never grants lateral access.
    _screen((left, DOOR, F2), (left, low, F2), 4)
    _screen((left, low, F2), (start, low, F2), 2)
    _screen((start, high, F2), (start, DOOR, F2), 2, first=False, last=True)
    for y in (low, high):
        _screen((start, y, F2), (end, y, F3), 8)
        # Clamped outer stringers return the bottom channel to the truss.
        beam((start, y, F2-.064), (end, y, F3-.064), .136, .232, SATIN)
    # Cover the non-public end with two glazed door leaves. The apron's
    # original shell and exterior bridge models remain intact.
    mid = (left+start)/2
    for s in (-1, 1):
        x = mid+s*LOBBY*.25
        quad((x-LOBBY*.25, DOOR, F2+.13), (x+LOBBY*.25, DOOR, F2+.13),
             (x+LOBBY*.25, DOOR, F2+2.405), (x-LOBBY*.25, DOOR, F2+2.405), GLASS)
        box((x, DOOR, F2+.089), (LOBBY/2-.004, .071, .178), SATIN, caps=(False, True))
        box((mid+s*.022, DOOR, F2+1.277), (.042, .073, 2.213), DARK)
        box((x, DOOR, F2+1.025), (LOBBY/2-.016, .032, .054), BRIGHT)
        for h in (.83, 1.22):
            box((mid+s*.124, DOOR-.053, F2+h), (.022, .098, .024), BRIGHT)
        tube((mid+s*.124, DOOR-.100, F2+.79), (mid+s*.124, DOOR-.100, F2+1.26), .016, DARK, 6)
        box((x, DOOR, F2+1.567), (.232, .016, .232), DARK)
        sign((x, DOOR-.009, F2+1.567), .223, .223, (0, -1), 'ingress_panel_stop')
        sign((x, DOOR+.009, F2+1.567), .223, .223, (0, 1), 'ingress_panel_stop')
    box((mid, DOOR, F2+2.519), (LOBBY-.014, .115, .258), SATIN)
    box((mid, DOOR-.059, F2+2.413), (LOBBY-.006, .007, .023), DARK)
    # Low lid at the bridge entrance only. Keep the long flight under the
    # actual vaulted roof so that a passenger sees the truss while rising.
    depth = DOOR-low+.13
    box((mid, (DOOR+low)/2, F2+2.692), (LOBBY+.095, depth, .092), FASCIA)
    lightbox((start-.41, Y, F2+2.414), 1.672, .426, (-1, 0), 'ingress_way_arrive', depth=.086)
    for s in (-1, 1):
        box((start-.41, Y+s*.58, F2+2.638), (.024, .025, .042), SATIN)


def _deck(c, back):
    """Continuous stone floor interrupted only by the metal threshold."""
    a, b = c-SIDE, c+SIDE
    low = F3-.32
    quad((a, 100, low), (a, back, low), (b, back, low), (b, 100, low), FASCIA)
    for x, y, u, v in ((b, 100, b, back), (b, back, a, back), (a, back, a, 100)):
        quad((x, y, low), (u, v, low), (u, v, F3), (x, y, F3), FASCIA)
    # Match the gallery's 1.2 m module. All four offsets are whole tiles.
    stone = ('AAA7A1', 'ABA9A2', 'B0AEA6', 'A8A69D', 'B0ACA5', 'AFACA6', 'A6A59D')
    for i in range(int(a//1.2), int(b//1.2)+1):
        x, u = max(a, i*1.2), min(b, (i+1)*1.2)
        if u-x < .0001:
            continue
        for j in range(int(100//1.2), int(back//1.2)+1):
            y, v = max(100., j*1.2), min(back, (j+1)*1.2)
            if v-y < .0001:
                continue
            tone = stone[((i*3547+j*5573) ^ (i*8123-j*3787) ^ (j*i*751)) % len(stone)]
            quad((x, y, F3), (u, y, F3), (u, v, F3), (x, v, F3), 'floor:'+tone)


def _landing(c):
    a, b = c-SIDE, c+SIDE
    low, high = Y-SCREEN, Y+SCREEN
    # The existing airside.shell wall cap is the walking surface up to
    # y=100.00. Cover the 300 mm joint once, then start the actual deck.
    box((c, (JOIN+100)/2, F3+.002), (2*SIDE-.15, 100-JOIN, .004), SATIN, caps=(False, True))
    back = high+.037
    _deck(c, back)
    # A supported landing over the waiting room. The column stands outside
    # the continuous y=101.85 promenade and the gate lighting cable runs.
    tube((c, Y, F2+.042), (c, Y, F3-.40), .193, BRIGHT, 12, caps=(False, False))
    box((c, Y, F2+.045), (.56, .56, .090), SATIN, caps=(False, True))
    box((c, Y, F3-.37), (.56, .56, .11), SATIN, caps=(True, False))
    beam((a+.02, Y, F3-.428), (b-.02, Y, F3-.428), .42, .24, BRIGHT)
    for s in (-1, 1):
        x = c+s*1.335
        beam((x, 100.003, F3-.382), (x, Y-.20, F3-.382), .165, .14, SATIN)
        for j in range(5):
            y = 100+(j+.5)*(back-100)/5
            box((c+s*1.497, y, F3-.151), (.016, (back-100)/5-.011, .268), BRIGHT)
    _screen((a+.037, JOIN+.037, F3), (a+.037, low, F3), 4, rail=True, last=True)
    _screen((a+.037, high, F3), (b-.037, high, F3), 2, rail=True)
    _screen((b-.037, high, F3), (b-.037, JOIN+.037, F3), 5, rail=True, last=True)
    # Straight-ahead wayfinding is legible after the turn on to the gallery.
    y = 101.34
    beam((a+.051, y, F3+2.628), (b-.051, y, F3+2.628), .088, .076, BRIGHT)
    for s in (-1, 1):
        box((c+s*.69, y, F3+2.566), (.025, .026, .08), SATIN)
    lightbox((c, y, F3+2.335), 1.75, .445, (0, 1), 'ingress_way_arrive', depth=.088)
    # Reverse face only, visible approaching from the main gallery.
    sign((c, y-.043, F3+2.335), .350, .350, (0, -1), 'ingress_panel_stop')


def _lights(c):
    mid = c-SIDE-RUN-LOBBY*.5
    for x, y, z, width in ((c, 103.46, F3-.32, 1.92), (mid, 108.571, F2+2.648, 1.43)):
        box((x, y, z-.027), (width+.09, .156, .057), DARK, caps=(True, False))
        box((x, y, z-.059), (width, .106, .016), 'light:FFF7EB', caps=(True, False))


def _navigation(c):
    end = c-SIDE
    start = end-RUN
    left, low, high = start-LOBBY, Y-SCREEN, Y+SCREEN
    walk(end, JOIN, c+SIDE, high+.037, F3)
    ramp(start, Y, F2, end, Y, F3, 1.18, .49)
    # Seal only the edges of the low pocket. The existing wing floor already
    # supplies its walk rectangle, including beneath the high end of the run.
    block(left-.039, low-.039, left+.039, DOOR+.052, F2)
    block(left, DOOR-.117, start+.035, DOOR+.06, F2)
    block(start-.039, high-.039, start+.039, DOOR+.041, F2)
    block(left-.037, low-.039, start, low+.039, F2)
    # The two 136 mm hanger channels overhang the closed pocket. Their
    # outer halves are accessible from the original gate waiting room.
    block(start-.062, low-.070, start+.684, low+.039, F2)
    block(start-.062, high-.039, start+.684, high+.070, F2)
    # Beginning the block after the first 0.24 m of rise avoids obstructing
    # the ramp. Its full-height side screens protect the first 680 mm.
    # Above the original continuous 2F floor, close the two 0.4 m
    # shoulders from the base of each moving skirt to its glazed screen.
    for d in (-1, 1):
        y0, y1 = sorted((Y+d*.60, Y+d*SCREEN))
        block(start, y0, start+.684, y1, F2)
    block(start+.684, low-.070, start+SHOE, high+.070, F2)
    block(c-.281, Y-.281, c+.281, Y+.281, F2)
    for x, z, s in ((start, F2, -1), (end, F3, 1)):
        p, q = sorted((x, x+s*1.45))
        for d in (-1, 1):
            y = Y + d*RAIL
            block(p, y-.144, q, y+.144, z)
    # The handhold sits inboard of the screen by 82 + 31 mm. Stop
    # shoulder discs at its inner face, including the curved approach.
    block(end, JOIN, end+.151, low+.038, F3)
    block(c+SIDE-.151, JOIN, c+SIDE, high+.038, F3)
    block(end, high-.115, c+SIDE, high+.038, F3)


def build():
    """One authored set of meshes with four independently culled placements."""
    c = CENTRES[0]
    key = 'ingress.central.steps'
    kit.world.setdefault('steps', {})[key] = [2, c-SIDE-RUN, PITCH]
    for name, draw, far in ((key, _steps, 88),
                            ('ingress.central.carrier', _carrier, 145),
                            ('ingress.central.bridge', _vestibule, 142),
                            ('ingress.central.landing', _landing, 156),
                            ('ingress.ceiling.central.lighting', _lights, 71)):
        kit.batch(name, far)
        draw(c)
        for other in CENTRES[1:]:
            kit.duplicate(name, (other-c, 0, 0), far)
    for x in CENTRES:
        _navigation(x)
