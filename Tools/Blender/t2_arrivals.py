"""T2 arrivals, 13 Aug 2026 JST. Coordinates are reconstructed in metres.

The aerial footprint is registered by t2.py. The room bounds, counter counts,
furniture, colours, equipment profiles, 5 m storey and slope lengths are
visual estimates. No operator survey, manifest or passenger records are used.

* https://rs.kansai-airports.co.jp/business/advertising/kaa_ad_map_kix.pdf#page=12
  Separate domestic and international doors, 2F quarantine / immigration
  inset and the return to 1F for bags, customs and public services.
* https://www.nilim.go.jp/lab/bbg/kouenkai/kouenkai2012/pdf/121204_8.pdf#page=28
  The domestic maximum height is 7.8 m. The 7.17 m soffit above the floor
  follows the estimated plinth and roof build-up in t2_shell.py.
* https://www.flypeach.com/lm/ai/airports/airportguide_international/kix
  https://www.kansai-airport.or.jp/en/flight/route/t2_arr
  https://www.kansai-airport.or.jp/notices/4273
  The specific notice places integrated kiosks in T1. Keep the two T2
  checks distinct despite the common wording of the online arrival guide.
* https://www.maff.go.jp/aqs/topix/attach/pdf/mizugiwa-39.pdf#page=3
  2020 T2 photo sheet. 2F dogleg, shoe mat, belt queues and 1F counter.
* https://shushu172.com/kix-2nd-arrival/ photos 002-005, 007
  Metal stair, ramp rails, white-on-blue direction board and exit recess.
* https://johokotu.seesaa.net/article/445943271.html D008 / I008 / I009
  Narrow domestic outlet, clock, FIDS, public corridor and orange seating.
* https://commons.wikimedia.org/wiki/File:関空_LCC専用第二ターミナル内_荷物受取用ターンテーブル.png
  吉田宅浪, 2013. Domestic A/B, green outlines, flat S-returns, rubber
  aprons, carts, light industrial feed wall. Only a photographic reference.
  The 2026 domestic project description concerns passenger processing and
  the boarding lounge: https://www.kansai-airports.co.jp/news/j-260303-pressrelease-t2open/
  Retention of these finishes is inferred. International belt geometry and
  quantity are analogues, without invented belt letters or flight details.
"""
from math import ceil, cos, hypot, pi, sin

import kit
import t2_rental
from kit import beam, block, box, duplicate, quad, ramp, sign, tube, walk

F = -18.6
UPPER = 5.
LAND = UPPER / 2
TOP = 9.5
DOM_CEILING = 7.17
AX = (1, 0)
BX = (-1, 0)
AY = (0, 1)
BY = (0, -1)

WALL = 'wall:E4E4DF'
MILK = 'DEE0DA'
FRAME = 'metal:C4C9C9'
TRIM = 'metal:868F92'
RIM = 'metal:515A60'
BLUE = '194788'
NAVY = '162E58'
BLACK = '232B31'
WHITE = 'F0F1EC'
GREEN = '8EA85B'
GLOW = 'light:F7F9F5'
GLASS = 'glass:97B0BA'
RED = 'BB3C35'


def _batch(part, far=104):
    kit.batch('t2.arr.' + part, far)


def _copies(part, far, points, draw):
    """Each placement has identical UVs. Keep its origin near the mesh."""
    _batch(part, far)
    x, y = points[0]
    draw(x, y)
    for u, v in points[1:]:
        duplicate('t2.arr.' + part, (u-x, v-y, 0), far)


def _p(x, y, h):
    return (x, y, F+h)


def _b(x, y, h, w, d, t, mat, caps=(True, True)):
    # Suppress contacting faces at the finished floors and roof slabs.
    low, high = h-t/2, h+t/2
    bottom = caps[0] and abs(low) > 1e-6 and abs(low-UPPER) > 1e-6
    top = caps[1] and abs(high-(DOM_CEILING if x>700 else TOP)) > 1e-6
    box(_p(x, y, h), (w, d, t), mat, caps=(bottom, top))


def _trim(a, b, w, h, mat):
    beam(_p(*a), _p(*b), w, h, mat)


def _tube(a, b, r, mat=FRAME, n=8):
    tube(_p(*a), _p(*b), r, mat, n)


def _label(x, y, z, w, h, n, key):
    kind, name = key.split('.', 1)
    sign(_p(x, y, z), w, h, n, 't2_' + kind + '_arr_' + name)


def _panel(x, y, z, w, h, n, key, thick=.075, edge=RIM, border=.026):
    """Centre on the exposed face, with the housing behind."""
    a, b = n
    _b(x-a*thick/2, y-b*thick/2, z, thick if a else w, w if a else thick, h, edge)
    _label(x+a*.003, y+b*.003, z, w-2*border, h-2*border, n, key)


def _hang(x, y, z, w, h, n, key, top=4.70):
    a, b = n
    _panel(x, y, z, w, h, n, key, .106, 'metal:71777B', .012)
    for s in (-.34, .34):
        u, v = x-b*s*w-a*.053, y+a*s*w-b*.053
        _tube((u, v, z+h*.5), (u, v, top), .014, RIM, 6)


def _solid(x, y, w, d, h, mat=WALL, base=0., *, casing=None):
    """Exact solid footprint. World.mm separately adds the 25 cm body."""
    if casing is None:
        _b(x, y, base+h/2, w, d, h, mat, (False, True))
    else:
        assert base==0.
        casing(x-w/2,y-d/2,x+w/2,y+d/2,h,mat)
    block(x-w/2, y-d/2, x+w/2, y+d/2, F+base)


def _rect(x1, y1, x2, y2, h, mat=WALL, base=0., *, casing=None):
    _solid((x1+x2)/2, (y1+y2)/2, x2-x1, y2-y1, h, mat, base, casing=casing)


def _deck(x1, y1, x2, y2, top, depth, mat, foot=True):
    _b((x1+x2)/2, (y1+y2)/2, top-depth/2, x2-x1, y2-y1, depth, mat)
    if mat.startswith('floor:'):
        kit.cur.m[-6] = 'roof:E1E2DD'
        kit.cur.m[-4:] = [MILK]*4
    if foot:
        walk(x1, y1, x2, y2, F+top)


def _belt_path(longer):
    """Tangent arcs between a long snout and an offset return to the wall.

    Coordinates are centreline and right normal. In the domestic photo the
    belt is horizontal to the edge, with neither a tilted drum nor an island.
    """
    s = [(-3.9, 0., 1., 0.)]

    def straight(x, y, nx, ny):
        a, b = s[-1][:2]
        n = ceil(hypot(a-x, b-y)/.292)
        s.extend((a+(x-a)*i/n, b+(y-b)*i/n, nx, ny) for i in range(1, n+1))

    def arc(x, y, r, start, sweep):
        n = ceil(abs(sweep)*r/.29)
        side = 1 if sweep > 0 else -1
        for i in range(1, n+1):
            a = start+sweep*i/n
            u, v = cos(a), sin(a)
            s.append((x+u*r, y+v*r, u*side, v*side))

    reach = 12.1 + longer
    straight(-3.90, reach, 1, 0)
    arc(-1.55, reach, 2.35, pi, -pi)
    straight(.8, 5.35, -1, 0)
    arc(2.55, 5.35, 1.75, pi, pi/2)
    straight(4., 3.6, 0, -1)
    arc(4., 1.85, 1.75, pi/2, -pi/2)
    straight(5.75, 0., -1, 0)
    return s


def _belt(x, y, stations):
    """Extrude a folded stainless skin, dark toe recess and rubber slats."""
    prev = None
    for a, b, nx, ny in stations:
        def at(t, z):
            return _p(x+a+nx*t, y+b+ny*t, z)
        row = [at(u, z) for u, z in ((-.478, 0), (-.478, .114), (-.516, .128),
                                      (-.516, .371), (-.5, .39), (-.491, .404),
                                      (.491, .404), (.5, .39), (.516, .371),
                                      (.516, .128), (.478, .114), (.478, 0))]
        if prev:
            for i, mat in enumerate(('282D31', RIM, FRAME, 'metal:E5E8E6', BLACK,
                                     '3F4345', BLACK, 'metal:E5E8E6', FRAME, RIM, '282D31')):
                quad(prev[i], prev[i+1], row[i+1], row[i], mat)
        prev = row


def _belt_near(x, y, stations):
    for a, b, nx, ny in stations[1:-1]:
        def at(t, step):
            return _p(x+a+nx*t-ny*step, y+b+ny*t+nx*step, .406)
        quad(at(-.49, -.005), at(.49, -.012), at(.49, -.001), at(-.49, .006), '212427')


def _belt_blocks(x, y, stations):
    # Scan the outside edge into thin horizontal courses. The return encloses
    # a sealed infield which must not become a separate walkable island.
    edge = [(a-.516*nx, b-.516*ny) for a,b,nx,ny in stations]
    rows = {}
    for p, q in zip(edge, edge[1:]):
        if p[1] > q[1]:
            p, q = q, p
        a, b = p
        c, d = q
        for row in range(int(b*7), int(d*7)+1):
            if d == b:
                span = (a, c)
            else:
                span = tuple(a+(c-a)*(v-b)/(d-b)
                             for v in (max(row/7, b), min((row+1)/7, d)))
            rows.setdefault(row, []).extend(span)
    runs = []
    for j, sides in sorted(rows.items()):
        lo, hi = round(min(sides), 4), round(max(sides), 4)
        if runs and (lo, hi) == runs[-1][:2]:
            runs[-1] = (lo, hi, runs[-1][2], j+1)
        elif hi > lo:
            runs.append((lo, hi, j, j+1))
    for a, b, start, end in runs:
        block(x+a, y+start/7, x+b, y+end/7, F)


def _feed(x, y, case):
    # Split rubber curtain, brush guards, roller hood and emergency stop.
    for u in (x-3.90, x+5.75):
        _b(u, y-case*.5, .893, 1.43, case, 1.786, MILK, (False, True))
        _b(u, y+.086, 1.602, 1.51, .192, .365, MILK)
        _b(u, y+.116, 1.413, 1.39, .116, .024, RIM)
        _b(u, y+.018, .903, 1.09, .029, .995, '181B1E')
        for i in range(10):
            _b(u+(i-4.5)*.108, y+.045+(i%2)*.009, .923, .105, .014, .951,
               ('27292B', '343438')[i%2])
        for i in (-1,1):
            _b(u+i*.613, y+.072, .711, .13, .145, 1.422, FRAME)
            _b(u+i*.61, y+.15, .744, .095, .023, .30, 'EBDEAD')
            _tube((u+i*.61, y+.16, .78), (u+i*.61, y+.2, .78), .037, RED)
    _panel(x+.96, y+.178, 2.31, 1.39, .818, AY, 'lcd.belt', .145, BLACK, .041)
    _b(x+.96, y+.033, 2.847, .063, .139, .282, FRAME)
    _b(x+.96, y-.057, 2.931, .179, .112, .114, FRAME)
    # The thin white waiting line bends around the return as in the A/B
    # photograph. Only its thickness is modelled, not a second curb.
    for a,b in (((-5.35,3.45),(-5.35,10.21)), ((-5.35,10.21),(-6.37,11.23)),
                ((1.96,5.74),(1.96,10.27)), ((1.96,5.74),(2.84,4.86)),
                ((2.84,4.86),(4.45,4.86))):
        _trim((x+a[0],y+a[1],.003),(x+b[0],y+b[1],.003),.052,.006,'E3E3D9')


def _belt_pair(prefix, x1, x2, y, extra=0.):
    points = [(x1, y), (x2, y)]
    s = _belt_path(extra)
    _copies(prefix+'.belts', 95, points, lambda x, v: _belt(x, v, s))
    _copies(prefix+'.slats', 32, points, lambda x, v: _belt_near(x, v, s))
    _copies(prefix+'.feed', 79, points, lambda x,v: _feed(x,v,.11 if extra else .38))
    for x, v in points:
        _belt_blocks(x, v, s)
        for u in (x-3.9, x+5.75):
            block(u-.715, y-(.11 if extra else .38), u+.715, y+.189, F)
    # One directional arrow per turnaround. Preserve actual floor UVs.
    _batch(prefix+'.marks', 44)
    for x, v in points:
        cy, cx = y+15.96+extra, x-1.55
        kit.cur.uv[len(kit.cur.f)] = [(0,0),(1,0),(1,1),(0,1)]
        quad(*(_p(cx+i*.182, cy+j*.321, .004) for i,j in ((1,1),(-1,1),(-1,-1),(1,-1))),
             'sign:t2_film_arr_arrow')


def _trolley(x, y):
    # Three swivelling wheels, brake handle, formed tray and red end caps.
    # Each hand brake clears the handle of its neighbour.
    for dx, dy in ((-.227, .34), (.227, .34), (0, -.335)):
        a, b = x+dx, y+dy
        _tube((a-.031,b,.078), (a+.031,b,.078), .078, '2A3035', 10)
        _tube((a-.038,b,.078), (a+.038,b,.078), .038, FRAME, 8)
        for j in (-.043, .043):
            _trim((a+j,b,.078), (a+j,b+.04,.181), .029, .012, TRIM)
        _b(a, b+.047, .178, .104, .066, .024, RIM)
    for j in (-1, 1):
        a = x+j*.24
        _tube((a, y+.345, .204), (a, y-.354, .204), .021)
        _tube((a, y+.24, .205), (a, y+.375, 1.037), .021)
        _tube((a, y+.365, .864), (a, y+.087, .866), .015)
        _tube((a, y+.087, .866), (a, y+.19, .674), .015)
        _tube((a, y+.19, .674), (a, y+.322, .674), .015)
        _tube((a, y+.351, .95), (a, y+.384, 1.045), .039, RED)
    for j in range(4):
        _b(x, y+.266-j*.18, .211, .454, .115, .025, 'metal:A5B0B2')
    _tube((x-.24,y-.335,.205), (x+.24,y-.335,.205), .024)
    _tube((x-.24,y+.353,.93), (x+.24,y+.353,.93), .014, TRIM)
    _tube((x-.254,y+.391,1.049), (x+.254,y+.391,1.049), .027, BLACK)
    _b(x, y+.25, .671, .486, .137, .024, TRIM)
    _b(x, y+.31, .78, .445, .023, .217, MILK)
    _label(x, y+.325, .78, .421, .179, AY, 'panel.cart')


def _carts():
    positions = []
    for x, y, count in ((815.2,-1037.61,12), (836.8,-1037.61,8),
                         (532.12,-972.67,10), (551.75,-972.67,3)):
        positions.extend((x+i*.644, y) for i in range(count))
        block(x-.26, y-.385, x+(count-1)*.644+.26, y+.421, F)
    _copies('trolley', 47, positions, _trolley)
    # Small freestanding racks beside the domestic cart banks in the A/B
    # picture. The exact instructions cannot be read, so use pictograms.
    def marker(x,y):
        for u in (x-.285,x+.285):
            _b(u,y,.627,.028,.027,1.254,FRAME)
            _b(u,y,.036,.054,.388,.072,TRIM)
        _panel(x,y+.029,.985,.598,.537,AY,'panel.carts',.043,FRAME,.014)
    locations=[(814.38,-1037.61),(835.98,-1037.61)]
    _copies('trolley.marker',51,locations,marker)
    for x,y in locations:
        block(x-.311,y-.194,x+.311,y+.194,F)


def _fids(x, y, face, key, *, domestic):
    _solid(x, y, .34, 1.23, 2.27, MILK)
    _b(x, y, .073, .376, 1.26, .146, TRIM)
    _b(x, y, 2.271, .345, 1.2, .027, FRAME)
    _panel(x+.192*face, y, 1.923, 1.193, .44, (face,0), key, .024, MILK, .004)
    schedule='lcd.domarrivals' if domestic else 'lcd.intarrivals'
    _panel(x+.205*face, y, 1.245, 1.104, .643, (face,0), schedule, .047, BLACK, .024)
    for h in (.29, .312, .334, .356):
        _b(x+.172*face, y, h, .005, .51, .009, TRIM)
    for j in (-1, 1):
        _b(x+.173*face, y+j*.566, 1.26, .008, .014, .756, FRAME)


def _fire(x, y):
    _tube((x,y,0), (x,y,.43), .079, RED, 10)
    _tube((x,y,.42), (x,y,.477), .043, '9B352C', 8)
    _tube((x,y,.477), (x,y,.542), .019, RIM)
    _b(x,y,.545,.035,.189,.022,'282728')
    _b(x,y,.507,.041,.165,.019,'D5B05C')
    _tube((x,y+.064,.501), (x,y+.139,.403), .012, BLACK)
    _tube((x,y+.139,.403), (x,y+.115,.112), .012, BLACK)
    _b(x,y,.827,.013,.211,.132,RED)
    _tube((x,y,0), (x,y,.761), .012, TRIM)
    for s in (-1,1):
        _label(x+s*.009,y,.827,.20,.123,(s,0),'print.fire')
    block(x-.081, y-.08, x+.081, y+.153, F)


def _domestic():
    # Outside edges meet T2's public hall to -X and the gate return to +X.
    # The recessed vestibule is a single opening with the domestic arrivals screen beside it.
    _batch('dom.shell', 158)
    _rect(790,-1039,851,-1038.8,DOM_CEILING)
    _rect(790,-995.2,851,-995,DOM_CEILING)
    _rect(850.8,-1038.8,851,-1029.5,DOM_CEILING)
    _rect(850.8,-1024.5,851,-995.2,DOM_CEILING)
    _b(850.9,-1027,5.285,.2,5,3.77,WALL)
    _rect(790,-1038.8,797,-1008,DOM_CEILING)
    _rect(790,-1008,790.2,-1004.2,DOM_CEILING)
    _rect(790,-999.8,790.2,-995.2,DOM_CEILING)
    _b(790.1,-1002,5.275,.2,4.4,3.79,WALL)
    for a,b in ((-1008,-1003.52), (-1000.48,-995.2)):
        _rect(796.80,a,797,b,DOM_CEILING)
        _b(796.789,(a+b)/2,.089,.021,b-a,.178,TRIM)
    _b(796.9,-1002,4.87,.2,3.04,4.60,WALL)
    _b(796.74,-1002,2.483,.165,3.08,.175,FRAME)
    _b(793.52,-1001.6,3.439,6.64,12.8,.118,'roof:E6E6E0')
    _b(795.58,-1001.6,3.016,.378,12.79,.728,WALL)
    _label(795.386,-1002,3.01,2.47,.584,BX,'panel.domestic')
    _b(797.01,-1002,2.995,.048,3.63,.753,'E9E9E3')
    _label(797.038,-1002,2.995,2.89,.669,AX,'panel.exit')
    # Wrap service spaces around the far return rather than leaving a void.
    _rect(805,-1006.1,850.8,-995.2,DOM_CEILING,'wall:DDDEDB')
    _b(827.9,-1006.117,.154,45.8,.034,.308,TRIM)
    _b(804.983,-1000.65,.154,.034,10.89,.308,TRIM)
    for x in (809.5,822.1,842.4):
        _b(x,-1006.14,1.155,2.161,.056,2.31,TRIM)
        for s in (-.517, .517):
            _b(x+s,-1006.183,1.13,1.012,.034,2.26,'B8BFBE')
            _b(x+s*.14,-1006.228,1.08,.028,.079,.238,RIM)
    # Folded wall rails. The A/B marker covers the middle panel, so the
    # bracing terminates in the two open bays beside each feed.
    for z in (1.07, 3.48, 5.89):
        _b(823.9,-1038.757,z,53.78,.086,.103,'metal:D1D5D2')
    for u in (797.8,799.95,805.1,810.2,815.45,820.7,826.,831.25,836.59,841.9,847.1,850.2):
        _b(u,-1038.677,3.585,.146,.171,7.17,'metal:CDD2D0')
    for u in (815.45,836.59,841.9):
        for s in (-1,1):
            _trim((u+.07,-1038.592,3.5+3.08*s), (u+5.17,-1038.592,3.5-3.08*s),
                  .037,.037,FRAME)
    for x,ch in ((807.4,'b'), (829.,'a')):
        _b(x+.62,-1038.54,1.859,7.43,.109,3.09,'E5E5DF')
        _label(x+2.84,-1038.48,1.89,1.63,2.74,AY,'panel.'+ch)
    _belt_pair('dom',807.4,829.,-1038.42)
    _batch('dom.portals',95)
    _hang(848,-1027,2.933,3.36,.642,AX,'panel.claim',5.34)
    _b(848.049,-1027,5.363,.17,5.99,.064,FRAME)
    for y in (-1029.91,-1024.09):
        _b(849.45,y,5.379,2.98,.102,.141,FRAME)
    _hang(807,-1011,3.02,2.83,.628,AX,'panel.exitright',5.178)
    _b(806.946,-1009.113,5.21,.101,6.149,.083,TRIM)
    _fids(796.39,-1006.19,-1,'panel.domfids',domestic=True)
    _fire(796.53,-1007.46)
    _tube((796.801,-1006.19,2.65),(796.699,-1006.19,2.65),.183,TRIM,18)
    # Map the printed dial to the round metal rim, without square corners.
    ring=[(cos(-i*pi/12),sin(-i*pi/12)) for i in range(24)]
    kit.cur.uv[len(kit.cur.f)]=[(.5-v*.5,.5+h*.5) for v,h in ring]
    kit.cur.add([_p(796.696,-1006.19+.175*v,2.65+.175*h) for v,h in ring],
                [tuple(range(len(ring)))],'sign:t2_panel_arr_clock')
    for j in (-1,1):
        y=-1002+j*1.776
        _b(796.688,y,1.18,.083,.54,2.36,FRAME)
        _b(796.634,y,1.22,.026,.494,2.205,GLASS)
        _tube((796.01,y,0),(796.01,y,.045),.166,RIM,10)
        _tube((796.01,y,.045),(796.01,y,1.21),.021,TRIM)
        _panel(795.962,y,1.19,.378,.514,BX,'print.noentry',.037,FRAME,.013)
        block(795.842,y-.19,796.184,y+.19,F)
    _domestic_details()


def _domestic_details():
    _batch('dom.details',57)
    # A short row of lockers is reported at the domestic arrival door.
    # https://multiecube.com/location/1298   Size mix inferred.
    _solid(793.61,-995.59,4.46,.743,2.011,'6B777C')
    _b(793.61,-995.59,2.05,4.51,.764,.079,'D6DAD9')
    for i in range(9):
        x=791.65+i*.49
        if i==4:
            _b(x,-995.988,1.003,.465,.06,1.952,NAVY)
            _panel(x,-996.034,1.31,.354,.245,BY,'lcd.locker',.026,BLACK,.015)
            _b(x,-996.026,1.037,.194,.019,.025,BLACK)
        else:
            if i in (1,5,6):
                bins=(.84,.64,.40)
            elif i in (3,8):
                bins=(.94,.94)
            else:
                bins=(.58,.49,.405,.405)
            y=.095
            for height in bins:
                _b(x,-995.991,y+height/2,.475,.073,height-.014,'DADEDB')
                _b(x+.161,-996.048,y+height/2,.045,.054,.098,RIM)
                _b(x-.17,-996.032,y+height-.064,.092,.009,.038,'6C8894')
                y+=height
    kit.batch('t2.lights.arr.domestic',80)
    for x in (791.1,793.16,795.04,796.25):
        for y in (-1006.34,-1003.2,-1000.8,-997.96):
            _tube((x,y,3.369),(x,y,3.38),.095,GLOW,8)


def _intl_shell():
    # The common 1F slab, roof and three exterior walls belong to t2.py.
    # The public edge x=580 and the separate airside approach at x=509
    # remain open. No glass plane or hidden slab closes either doorway.
    _batch('intl.shell', 178)
    for a,b in ((511.5,576.),(584.,587.65)):
        _rect(a,-974,b,-973.8,TOP)
    for x,w,h in ((509.,5.,3.53), (580.,8.,4.24)):
        _b(x,-973.9,(h+TOP)/2,w,.2,TOP-h,MILK)
        _b(x,-973.775,h+.079,w+.08,.067,.16,FRAME)
    _rect(502.35,-974,506.5,-930.5,TOP,'wall:CCCFCA')
    _rect(515.15,-973.8,515.45,-930.5,4.70)
    _b(515.30,-950.,4.85,.30,39.,.30,WALL,(False,False))
    _rect(515.15,-969.5,515.45,-930.5,4.5,base=UPPER)
    _rect(502.35,-930.5,515.45,-916.03,4.70)
    _rect(502.35,-916.03,508.5,-910.35,4.70)
    _rect(508.5,-912.14,519.9,-910.35,4.70)
    # Upper screens separate the sterile circulation from the public lobby.
    _rect(571.8,-973.8,572,-910.35,4.5,base=UPPER)
    _b(571.9,-942.075,4.85,.2,63.45,.3,WALL)
    _rect(515.45,-956,558,-930.5,4.5,'wall:E6E4DC',UPPER)
    # The service wall at x=502.35…506.5 already extends to the roof.
    _rect(506.5,-930.67,515.15,-930.5,4.5,base=UPPER)
    # 2F floor has two real openings, one around the ramp, one around the
    # staircase. Flat approaches are long enough for the swept foot disc.
    for x1,y1,x2,y2 in (
            (511.45,-973.8,515.45,-969.5),
            (515.45,-973.8,571.8,-930.5),
            (502.35,-930.5,571.8,-915.86),
            (502.35,-915.86,508.5,-912.14),
            (519.9,-915.86,571.8,-912.14),
            (502.35,-912.14,571.8,-910.35)):
        _deck(x1,y1,x2,y2,UPPER,.3,'floor:D3D0C6')
    # The real return wall is on the lobby side of the ramp shaft.
    _rect(511.24,-973.8,511.45,-969.5,4.5,base=UPPER)
    _b(511.46,-971.65,2.35,.09,4.3,4.70,WALL)
    # Seal hidden plant and space below the return. These rectangles do
    # not intersect the upper foot elevation or either flat approach.
    block(502.,-974.,506.5,-910.35,F)
    block(510.85,-973.8,515.18,-930.5,F)
    block(506.5,-969.5,507.15,-930.5,F)
    block(507.15,-963.5,510.85,-930.5,F)
    block(510.85,-969.5,511.45,-934.5,F+UPPER)
    block(502.35,-973.8,571.8,-973.75,F+UPPER)


def _incline(x, y0, y1, bottom):
    # A flat cement wearing surface with fascia returns and a concealed
    # underside. Every post is supported by the deck at its own elevation.
    w = 3.7
    shade = 'ADB1AF'
    left, right = x-w/2, x+w/2
    a,b = [(u, v, h) for u,v,h in ((x,y0,bottom), (x,y1,bottom+LAND))]
    # Retain the full 3.70 m slab. The measured model clearance excludes
    # both handrails, their posts and an allowance for the swept body.
    ramp(*_p(*a), *_p(*b), 3.515)
    high = bottom+LAND
    pts = [_p(u,y,h-dz) for dz in (.172,0)
           for u,y,h in ((left,y0,bottom), (right,y0,bottom),
                         (right,y1,high), (left,y1,high))]
    faces = [(4,5,6,7),(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    if y1 < y0:
        faces = [f[::-1] for f in faces]
    kit.cur.add(pts, faces, shade)
    for side in (-1,1):
        u=x+side*(w/2-.045)
        for h,r in ((.083,.035),(.748,.022),(1.081,.039)):
            _tube((u,y0,bottom+h), (u,y1,high+h), r, 'metal:ECEDE8')
        for i in range(21):
            t=i/20
            v=y0+(y1-y0)*t
            z=bottom+LAND*t
            _b(u,v,z+.536,.063,.065,1.08,'metal:EBEDE8')


def _ramp_balusters(x,y,base,direction):
    # Run the small pickets only near the camera. Continuous handrails
    # and the 1.75 m structural posts above remain in the long-distance mesh.
    for i in range(1,9):
        t=i/9
        z=base+.125*t
        for u in (x-1.805, x+1.805):
            _b(u, y+direction*1.75*t, z+.551, .018, .021, .921, 'D6D9D4')


def _arrival_ramp():
    _batch('ramp.deck',136)
    _incline(509.,-969.5,-934.5,0.)
    _incline(513.3,-934.5,-969.5,LAND)
    _deck(507.15,-934.5,515.15,-930.67,LAND,.166,'ADB1AF')
    # The flat landings permit lateral movement up to the ends of the
    # rails. Carry the rail envelopes beyond the inclined walk surfaces,
    # including the 1F corrugated lining and the closed back of the turn.
    block(506.50,-973.81,506.605,-969.51,F)
    for x,h in ((509.,F),(513.3,F+UPPER)):
        for side in (-1,1):
            post=x+side*1.805
            block(post-.042,-969.544,post+.042,-969.457,h)
    for x in (507.195,515.105):
        block(x-.042,-934.54,x+.042,-930.67,F+LAND)
    block(507.15,-930.816,515.15,-930.67,F+LAND)
    block(510.763,-934.544,511.537,-934.457,F+LAND)
    # Back and side guards on the shared turn. Stop the central rail flush
    # at the landing so that the two legs can be walked in either direction.
    for k in (0.,.703,1.043):
        z=LAND+k+.036
        _tube((507.19,-930.78,z), (515.11,-930.78,z), .034, 'E8E9E2')
        for x in (507.195,515.105):
            _tube((x,-934.5,z), (x,-930.78,z), .036, 'E8E9E2')
    _tube((510.805,-934.5,3.58), (511.495,-934.5,3.58), .037,'E8E9E2')
    for i in range(10):
        _b(507.2+i*.878,-930.78,LAND+.54,.041,.043,1.083,'EBEEE8')
    _b(510.825,-930.585,2.5,8.65,.17,5.,'wall:E5E6DF')
    # Taller white primary frame and corrugated lining beside the climb.
    for i in range(7):
        v=-969.4+i*6.19
        _b(506.629,v,4.748,.256,.207,9.496,'metal:D6DAD7')
        _b(510.91,v,9.281,8.54,.155,.202,'metal:DCDDD9')
    for z in (1.748,4.598,7.445,8.94):
        _b(506.551,-952.18,z,.105,42.95,.144,'D4D6D1')
    for i in range(54):
        _b(506.52,-973+i*.78,4.73,.047,.057,9.46,'C4CAC7')
    _tube((506.97,-972.5,8.896),(506.97,-930.8,8.896),.197,TRIM,10)
    for i in range(8):
        v=-971+i*5.54
        _tube((506.97,v,8.896),(506.97,v+.082,8.896),.213,'metal:ABB2B0',10)
        _b(506.97,v+.041,9.277,.051,.059,.446,TRIM)
    # Photo 002 shows a perforated high return, a second row of luminaires
    # and boxy supply diffusers beside the white columns on the uphill leg.
    for i in range(6):
        v=-966.305+i*6.19
        _b(506.603,v,8.279,.121,5.892,.796,'8D999F')
        for j in range(6):
            _b(506.681,v,7.973+j*.123,.042,5.891,.051,FRAME)
        _b(507.979,v,8.674,.5,.591,.47,'717C80')
        _b(507.979,v,9.202,.046,.061,.596,TRIM)
        _tube((507.979,v,8.391),(507.979,v,8.447),.182,'D6D9D6',10)
        _tube((507.979,v,8.345),(507.979,v,8.391),.121,'8F999F',10)
        _tube((506.998,v,8.848),(507.786,v,8.848),.137,'AAB3B4',8)
    # Repeated in world space so each 1.75 m section culls independently.
    for i,(x,y,base,d) in enumerate(((509,-969.5,0.,1),(513.3,-934.5,LAND,-1))):
        key='t2.arr.ramp.pickets'+str(i)
        kit.batch(key,33)
        _ramp_balusters(x,y,base,d)
        for k in range(1,20):
            duplicate(key,(0,1.75*k*d,.125*k),33)
    _batch('ramp.signs',68)
    _label(509,-974.005,3.866,2.809,.479,BY,'panel.arrive')
    _hang(509,-962,3.953,2.93,.608,BY,'panel.arrive',7.02)
    _hang(513.3,-963,7.819,2.94,.604,AY,'panel.turnleft',TOP)
    _b(509,-961.95,7.056,3.93,.102,.117,FRAME)
    _b(507.106,-961.95,8.259,.105,.102,2.482,FRAME)
    _b(510.89,-961.95,8.259,.105,.102,2.482,FRAME)


def _stair():
    # https://shushu172.com/kix-2nd-arrival/ photo 004: blue baggage
    # pictogram and down arrow above the opening, steel beam and white walls.
    _batch('stair.well',119)
    _rect(508.5,-916.03,519.9,-915.86,UPPER-.30,'wall:E0E3DE')
    _rect(508.5,-916.03,519.9,-915.86,TOP-UPPER,'wall:E0E3DE',UPPER)
    _rect(508.5,-912.14,520.11,-910.35,4.5,base=UPPER)
    _rect(519.9,-915.86,520.11,-912.14,4.5,base=UPPER)
    block(508.5,-915.86,518.9,-912.14,F)
    _b(519.83,-914,5.12,.14,3.719,.24,'metal:DFDFD9')
    _label(519.896,-914,7.25,3.694,3.87,BX,'panel.down')
    _b(519.849,-914,8.956,.085,.637,.258,'444A4D')
    for i in range(4):
        _b(519.8,-914,8.879+i*.051,.026,.651,.017,TRIM)
    # In the descent photo the cross rails and translucent clerestory
    # are on the traveller's left. The opposite wall is uninterrupted.
    for i in range(4):
        _b(509.051+i*3.36,-912.175,6.12,.145,.073,6.73,'metal:DADDD8')
    for z in (4.88,6.52,8.21,9.26):
        _b(514.16,-912.177,z,11.31,.078,.134,'D7DAD4')
    for j in range(3):
        x=510.731+j*3.36
        _b(x,-912.149,8.736,3.222,.023,.936,'DCE4E6')
        for k in (-1,0,1):
            _b(x+k*.814,-912.168,8.736,.048,.027,.933,FRAME)
    y=-914
    w=3.72
    _deck(513.3,y-w/2,515.1,y+w/2,LAND,.207,'A8ACA9')
    for a,level in ((508.5,UPPER),(515.1,LAND)):
        # The stair wall uprights project farther than the handrails.
        ramp(*_p(a,y,level), *_p(a+4.8,y,level-LAND), 3.37)
        _b(a+.08,y,level-.032,.16,w-.01,.064,'B0B3AE')
        _b(a+.127,y,level+.001,.038,w-.03,.006,'333B40')
        for j in range(15):
            u=a+.16+.32*j
            z=level-(j+1)*LAND/15
            # Vertical risers stepped down from the upper landing. Level
            # feet follow the smooth 0.521 incline while the edge stays sharp.
            _b(u+.014,y,z+LAND/30-.058,.028,w-.011,LAND/15+.116,TRIM)
            if j<14:
                _b(u+.173,y,z-.032,.294,w-.01,.064,'B0B3AE')
                _b(u+.3,y,z+.001,.038,w-.03,.006,'333B40')
            elif level>LAND:
                _b(u+.093,y,z-.032,.134,w-.01,.064,'B0B3AE')
        for v in (y-1.735,y+1.735):
            _tube((a,v,level+.878),(a+4.8,v,level-LAND+.878),.034,FRAME,10)
            for j in range(4):
                u=a+.59+j*1.207
                h=level-(u-a)*LAND/4.8+.878
                _tube((u,v,h),(u,v,h-.123),.016,TRIM)
                _tube((u,v,h-.123),(u,y+(v-y)*1.077,h-.123),.017,TRIM)
    for v in (y-1.735,y+1.735):
        # Include the round ends on both floors and the straight handrail
        # at the half landing, where the inclined strip no longer constrains x.
        for x,h in ((508.5,F+UPPER),(519.9,F)):
            block(x-.043,v-.043,x+.043,v+.043,h)
        block(513.258,v-.044,515.142,v+.044,F+LAND)
        _tube((513.3,v,LAND+.878),(515.1,v,LAND+.878),.034,FRAME,10)
        _tube((514.2,v,LAND+.878),(514.2,v,LAND+.755),.016,TRIM)
        _tube((514.2,v,LAND+.755),(514.2,y+(v-y)*1.077,LAND+.755),.017,TRIM)
    for x in (508.12,520.28):
        for i in range(3):
            _b(x+.128*i,-914,.003 if x>515 else UPPER+.003,.033,3.44,.006,'DBB952')
    _b(519.958,-914,4.565,.173,3.718,.27,FRAME)
    for s in (-1,1):
        _b(519.937,y+s*1.802,2.252,.223,.121,4.504,FRAME)
        _trim((519.966,y+s*1.808,3.475),(519.966,y+s*.558,4.45),.127,.194,FRAME)
        block(519.825,y+s*1.802-.061,520.049,y+s*1.802+.061,F)
        for j in range(4):
            for k in (-1,1):
                u,v=519.857,y+s*.444+k*.063
                z=4.493+j*.051
                _tube((u,v,z),(u+.026,v,z),.012,TRIM,6)
    _panel(519.852,-914,4.57,.77,.219,BX,'print.nophoto',.022,MILK,.005)


def _counter_screen(x,y,z,front=1):
    # Opaque monitor back and a recessed, darkened idle face. No passenger
    # records or simulated operational controls on a fixture seen in transit.
    _b(x,y,z+.018,.222,.282,.036,RIM)
    _b(x,y,z+.147,.039,.056,.222,BLACK)
    _b(x+front*.038,y,z+.313,.059,.431,.291,BLACK)
    _b(x+front*.069,y,z+.321,.007,.411,.248,'2B3843')
    _b(x+front*.069,y+.161,z+.182,.006,.017,.007,'9AB1A5')


def _queue(prefix, runs, z, tint):
    # Remove tiny stanchion feet from distant views. Keep the belts, masts
    # and collision rectangles on the same centres for the whole run.
    posts=[]
    _batch(prefix+'.tape',72)
    for a,b,c,d,n in runs:
        assert (a==c)!=(b==d)
        for j in range(n+1):
            x=a+(c-a)*j/n
            y=b+(d-b)*j/n
            posts.append((x,y))
        _b((a+c)/2,(b+d)/2,z+.891,max(.011,abs(c-a)),max(.011,abs(d-b)),.059,tint)
        block(min(a,c)-.128,min(b,d)-.128,max(a,c)+.128,max(b,d)+.128,F+z)
    def draw(x,y):
        _tube((x,y,z),(x,y,z+.029),.129,TRIM,9)
        _tube((x,y,z+.029),(x,y,z+.858),.027,FRAME,7)
        _tube((x,y,z+.857),(x,y,z+.945),.042,'4B5257',8)
    _copies(prefix+'.post',73,posts,draw)


def _border_booth(x,y):
    z=UPPER
    _b(x,y,z+.496,2.59,1.34,.992,'DADCD8')
    _b(x,y,z+.114,2.61,1.353,.228,TRIM)
    _b(x,y,z+1.017,2.73,1.414,.062,'A9AEAD')
    _b(x,y,z+1.06,2.72,1.426,.024,'E6E8DF')
    for v in (y-.651,y+.651):
        for u in (x-1.17,x+.92):
            _b(u,v,z+1.631,.048,.049,1.12,FRAME)
        _b(x-.125,v,z+2.205,2.144,.061,.056,FRAME)
        _b(x-.126,v,z+1.727,2.042,.009,.899,GLASS)
        # Dull silver privacy stripe on the barrier edge.
        _b(x-.126,v,z+1.418,2.04,.017,.064,'A1AEAD')
    _b(x-.129,y,z+2.249,2.168,1.407,.049,FRAME)
    for v in (y-.635,y+.635):
        _b(x+.956,v,z+1.723,.061,.041,.988,FRAME)
    _b(x+.979,y,z+1.73,.012,1.288,.911,GLASS)
    _b(x+.993,y,z+2.047,.044,1.324,.182,NAVY)
    _b(x+1.045,y-.428,z+1.607,.114,.178,.515,RIM)
    _b(x+1.119,y-.428,z+1.746,.056,.109,.093,BLACK)
    _tube((x+1.139,y-.428,z+1.748),(x+1.162,y-.428,z+1.748),.026,'567486',8)
    _b(x+1.211,y+.153,z+1.138,.225,.308,.152,BLACK)
    _b(x+1.211,y+.153,z+1.215,.171,.202,.009,'646F70')
    _counter_screen(x+.39,y+.305,z+1.072,-1)
    _b(x+.157,y-.087,z+1.091,.361,.213,.041,'CED1CB')
    _b(x+1.305,y,z+.73,.023,1.29,.084,'6E858D')


def _health_booth(x,y):
    z=UPPER
    _b(x,y,z+.075,1.27,1.75,.15,TRIM)
    _b(x,y,z+.552,1.235,1.746,.804,WHITE)
    _b(x,y,z+.981,1.388,1.82,.055,'CED2D0')
    _b(x-.625,y,z+.78,.018,1.728,.128,'547C94')
    for j in (-1,1):
        _b(x-.469,y+.754*j,z+1.456,.044,.041,.907,FRAME)
    _b(x-.465,y,z+1.926,.083,1.576,.036,FRAME)
    _b(x-.465,y,z+1.562,.014,1.461,.693,GLASS)
    _b(x-.481,y+.431,z+1.537,.038,.158,.255,'314757')
    _counter_screen(x+.037,y-.418,z+1.009,1)
    _b(x-.174,y+.448,z+1.057,.51,.36,.096,'D2D8D5')


def _inspection():
    quarantine = [(541.4,y) for y in (-971.6,-967.6,-963.6,-959.6)]
    immigration = [(528.3,y) for y in (-928,-924,-920,-916,-912)]
    _copies('health.booth',79,quarantine,_health_booth)
    _copies('border.booth',86,immigration,_border_booth)
    for x,y in quarantine:
        block(x-.694,y-.91,x+.694,y+.91,F+UPPER)
    for x,y in immigration:
        block(x-1.365,y-.713,x+1.365,y+.713,F+UPPER)
    _queue('border',[(530.11,y,547.51,y,8) for x,y in immigration],UPPER,'365E88')
    _queue('health',[(532.1,y,540.35,y,4) for x,y in quarantine],UPPER,'859DA0')
    _batch('health.guidance',118)
    _hang(540.5,-965.19,7.841,5.38,.923,BX,'lit.health',TOP)
    _hang(529.9,-922,7.874,6.57,.962,AX,'lit.immigration',TOP)
    _hang(552.19,-922,7.943,4.36,.72,AX,'panel.passport',TOP)
    _hang(561.8,-965.6,7.826,3.27,.64,BX,'panel.turnleft',TOP)
    _hang(508.812,-922,7.886,3.392,.637,AX,'panel.bagsright',TOP)
    # The MAFF floor mat runs across the route between health and immigration.
    # Keep one clear lane through it and both side approaches.
    _queue('sole',[(562.54,-950.2,562.54,-935.6,7),
                   (567.46,-950.2,567.46,-935.6,7)],UPPER,'E0E3DF')
    _batch('sole.detail',66)
    _hang(565,-947.65,7.641,3.118,.646,BY,'panel.sole',TOP)
    _b(565,-946.394,UPPER+.006,4.545,2.383,.012,'616261',(False,True))
    _b(565,-946.089,UPPER+.0145,4.403,1.729,.005,'414548',(False,True))
    for y in (-947.452,-947.366):
        _b(565,y,UPPER+.015,4.28,.049,.009,'E5C061')
    _b(565,-946.921,UPPER+.016,4.279,.71,.006,'DCAA42',(False,True))
    kit.cur.uv[len(kit.cur.f)] = [(0,0),(1,0),(1,1),(0,1)]
    quad(*(_p(565+i*2.13,-946.921+j*.347,UPPER+.021)
           for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))),'sign:t2_film_arr_sole')
    # Blue/white and red quarantine information posters hang at the turn.
    for j,y in enumerate((-951.11,-948.76,-946.41)):
        _b(558.06,y,UPPER+1.407,.128,1.88,2.301,'6D7476')
        _panel(558.15,y,UPPER+1.424,1.453,2.046,AX,
               'print.plants' if j!=1 else 'print.animals',.032,WHITE,.057)
        _b(558.067,y,UPPER+.291,.17,1.898,.117,TRIM)
    # Wall service panels and skirting keep the shaft side legible.
    _b(536.728,-956.016,UPPER+.091,42.539,.032,.182,TRIM)
    _b(558.014,-943.25,UPPER+.091,.028,25.49,.182,TRIM)
    _b(536.728,-930.481,UPPER+.091,42.539,.038,.182,TRIM)
    for x in (519.05,524.22,552.55):
        for y,j in ((-956,-1),(-930.5,1)):
            _b(x,y+j*.032,UPPER+1.172,1.213,.067,2.344,'AAB0AF')
            _b(x,y+j*.072,UPPER+1.151,1.141,.025,2.302,'D1D6D3')
            _b(x+.424,y+j*.107,UPPER+1.017,.181,.062,.032,RIM)
            _b(x-.087,y+j*.087,UPPER+1.623,.492,.012,.284,'94A2A2')


def _duty_bay(x,y):
    # Neutral cartons, offset facing cards and five inset shelf rails.
    _b(x,y,6.147,1.441,.51,2.294,'502F36')
    _b(x,y+.273,6.224,1.382,.043,1.841,'E1DDD2')
    for j in range(5):
        z=5.354+j*.348
        _b(x,y+.413,z,1.389,.246,.046,'B5B2A8')
        _b(x,y+.54,z+.022,1.378,.018,.062,'F4F1DF')
        for i in range(7):
            u=x+(i-3)*.191
            c=('E7E7DE','43515A','B29A75','A3423F','385268','CD9D6F')[(i//2+j*3)%6]
            _b(u,y+.424,z+.162,.184,.19,.278,c)
            _b(u,y+.523,z+.22,.181,.009,.087,'EAE7D6')
            _b(u,y+.529,z+.245,.107,.005,.011,'645551')


def _duty():
    # Operator lists the arrival shop on 2F, after immigration.
    # https://www.kansai-airport.or.jp/en/shop/s159
    # Public directory symbol 34 on the MAFF plan. The fascia and carton
    # bays use the departure shop palette as an estimate, see
    # https://www.dfsa.jp/shop19/ . No branded products or offer claims.
    _batch('arrivaltaxfree',83)
    _b(521.83,-928.63,7.644,8.947,3.648,.28,'E6E1D9')
    _b(521.83,-926.756,7.594,8.976,.145,.558,'592832')
    _label(521.83,-926.68,7.595,5.612,.474,AY,'lit.trk')
    for x in (517.46,526.21):
        _rect(x-.078,-930.456,x+.078,-926.763,2.52,'673A40',UPPER)
    _b(521.83,-929.971,7.318,8.768,.933,.175,'E7E4D8')
    _b(521.83,-929.354,7.345,8.759,.17,.08,'light:FFE5BA')
    _solid(523.691,-927.171,4.865,.766,.972,'5D3337',UPPER)
    _b(523.691,-927.171,5.984,4.91,.841,.07,'DAC7AA')
    _b(523.691,-926.776,5.116,4.84,.042,.168,TRIM)
    _b(523.691,-926.759,5.631,4.347,.063,.375,'E7E1D3')
    for x in (522.458,524.66):
        _counter_screen(x,-927.23,6.019,1)
        _b(x+.466,-927.179,6.099,.256,.234,.159,BLACK)
        _b(x+.466,-927.179,6.187,.186,.162,.022,'51626D')
    rack=[(518.16+i*1.469,-930.188) for i in range(6)]
    _copies('arrivaltaxfree.cartons',39,rack,_duty_bay)
    block(517.44,-930.45,526.23,-929.64,F+UPPER)


def _customs_bay(x,y):
    # Low lined baggage inspection bench with a taller clerk's station.
    _b(x,y,.409,3.02,1.197,.818,'D4D7D5')
    _b(x,y,.074,3.044,1.211,.148,TRIM)
    _b(x,y,.854,3.157,1.311,.084,'C0C7C6')
    _b(x+.99,y,.968,1.046,1.24,.153,'E8E9DE')
    _b(x+.99,y,1.055,1.103,1.28,.04,TRIM)
    _b(x-.559,y,.911,1.89,1.24,.033,'606869')
    _b(x-1.531,y,.84,.104,1.349,.107,'CBCEBE')
    _b(x-1.529,y,.628,.074,1.168,.152,'47708C')
    _counter_screen(x+.868,y-.275,1.075,1)
    _b(x+.927,y+.287,1.122,.283,.317,.092,BLACK)
    _b(x+.927,y+.287,1.172,.247,.283,.011,'527383')
    _b(x+.307,y+.563,1.291,.091,.092,.813,TRIM)
    _b(x+.307,y+.563,1.65,.284,.133,.21,'2F3B44')
    _b(x+.158,y+.563,1.655,.022,.089,.081,'5E7888')


def _inspection_counter():
    # The animal inspection counter is separate from human quarantine on 2F.
    # The order, low white fascia, LCD, standee and blue-on-white strip
    # are visible on MAFF's T2 photo sheet cited above.
    _batch('agriculture',75)
    _rect(546.65,-923.8,553.5,-910.35,4.70)
    _b(550.075,-923.814,.094,6.84,.032,.188,TRIM)
    _solid(550.091,-925.91,6.587,.919,.934,MILK)
    _b(550.091,-925.911,.958,6.65,1.006,.063,'ECECE5')
    _b(550.091,-926.381,.067,6.56,.042,.134,TRIM)
    _counter_screen(551.677,-925.831,.991,1)
    _panel(551.477,-926.181,1.514,1.21,.704,BY,'lcd.animals',.092,BLACK,.03)
    _b(551.477,-926.091,1.152,.132,.084,.34,RIM)
    _b(551.477,-926.091,1.009,.433,.273,.037,RIM)
    for j,x in enumerate((547.701,548.825)):
        _panel(x,-926.588,1.075,1.091,1.61,BY,
               'print.plants' if j else 'print.animals',.052,MILK,.028)
        for u in (x-.448,x+.448):
            _b(u,-926.541,.186,.031,.042,.312,TRIM)
            _b(u,-926.541,.037,.055,.429,.074,TRIM)
        block(x-.54,-926.76,x+.54,-926.32,F)
    _hang(550.,-926.296,2.912,4.089,.599,BY,'lit.animaldesk')
    # A second wall label and narrow screened service door.
    _b(547.615,-923.837,1.136,1.053,.078,2.272,'ACB2B1')
    _b(547.615,-923.899,1.113,.973,.047,2.226,'D1D3CE')
    _b(547.318,-923.968,1.111,.23,.093,.024,RIM)
    _b(548.869,-923.831,1.733,.419,.071,.619,TRIM)


def _intl_claim():
    _batch('intl.claim',116)
    # Non-public rooms wrap the back of the customs counters. Their actual
    # service circulation isn't documented, so there is no walk mesh inside.
    _rect(553.5,-973.8,572,-950.05,4.70)
    # The vending recess shares the original non-public back room.
    _rect(563.9,-950.05,572,-927.22,4.70,casing=t2_rental.arrival)
    _rect(553.5,-922.62,572,-910.35,4.70)
    _rect(515.45,-973.8,553.5,-973.6,4.70)
    _b(563.881,-938.672,.11,.041,22.812,.22,TRIM)
    _b(558.649,-922.638,.111,10.284,.033,.222,TRIM)
    for x in (524.5,544.5):
        _b(x+.66,-973.545,1.822,7.53,.103,3.176,'DDE2DF')
        _label(x+2.932,-973.486,1.919,1.620,1.620,AY,'panel.suitcase')
    for x in (516.,519.13,527.29,532.93,538.66,546.9,552.67):
        _b(x,-973.546,2.344,.158,.116,4.688,FRAME)
    _belt_pair('intl',524.5,544.5,-973.49,9.385)
    _batch('intl.reclaim.guides',105)
    _hang(524.3,-917.16,2.997,3.162,.64,BX,'panel.bagsright')
    _hang(533,-942,3.021,3.318,.693,AY,'panel.claim')
    _hang(553.7,-934,2.911,5.258,.874,BX,'lit.customs')
    _hang(561.83,-932.7,2.89,2.826,.609,BY,'panel.exitright')
    _hang(543.2,-934,2.96,3.236,.639,BX,'panel.customs')
    _queue('customs',[(547.23,y,553.62,y,3) for y in (-948,-944,-940,-936,-932,-928)],
           0.,'49667A')
    bays=[(555.64,y) for y in (-948,-944,-940,-936,-932,-928)]
    _copies('customs.inspect',83,bays,_customs_bay)
    for x,y in bays:
        block(x-1.579,y-.674,x+1.579,y+.674,F)
    _inspection_counter()
    # Bag repacking tables against the landside wall. Clear of the path
    # from the stair to reclaim. Handholds align with the thin edge rails.
    _batch('intl.repack',59)
    for x in (527.33,531.82,536.31,540.8):
        _b(x,-911.219,.868,3.295,1.003,.079,'C9CDC8')
        _b(x,-911.219,.815,3.201,.948,.061,TRIM)
        for u in (-1.345,1.345):
            for j in (-1,1):
                _b(x+u,-911.219+.364*j,.392,.059,.063,.784,RIM)
            _b(x+u,-911.219,.157,.05,.726,.059,TRIM)
        block(x-1.648,-911.72,x+1.648,-910.35,F)
    for x in (518.11,531.68,544.15):
        for y in (-944.44,-924.591):
            if x<520 and y>-930:
                continue
            _solid(x,y,.338,.338,4.70,'metal:D0D4D1')
            _b(x,y,.336,.355,.355,.672,'metal:B1B8B7')
            _b(x,y,4.356,.435,.435,.191,FRAME)


def _intl_door():
    # Recess in Shu photo 005. Viewed from E, the blue return and the two
    # vertical posters are on the right, four tactile bars lead to the left.
    _batch('exit.recess',96)
    _rect(564.055,-924.16,564.213,-922.62,3.046,BLUE)
    _rect(564.055,-927.22,564.213,-926.863,3.046,BLUE)
    _b(564.134,-925.5115,2.759,.158,2.703,.574,BLUE)
    _b(564.183,-925.5115,2.416,.152,2.703,.112,FRAME)
    _b(568.0275,-924.92,3.099,7.945,4.6,.106,'roof:E9E9E2',(True,False))
    _b(568.0275,-924.92,3.926,7.945,4.6,1.548,WALL,(False,False))
    _label(564.216,-923.391,2.12,1.413,1.028,AX,'panel.intl')
    _label(564.216,-923.391,1.329,1.302,.304,AX,'print.noreturn')
    _b(564.225,-923.39,.087,.029,1.531,.174,FRAME)
    _b(564.255,-925.509,2.463,.102,2.721,.028,TRIM)
    # Open, frosted sliding leaves. Only the parked edges extend into view.
    for s in (-1,1):
        y=-925.511+s*1.281
        _b(564.039,y,1.174,.024,.339,2.348,GLASS)
        _b(564.037,y-s*.157,1.184,.05,.033,2.368,FRAME)
        _b(564.041,y,1.329,.027,.318,.119,'B1BDBD')
        block(564.004,y-.17,564.07,y+.17,F)
    # Side returns and skirting end at the public hall.
    for y in (-927.202,-922.638):
        _b(568.119,y,.078,7.745,.038,.156,TRIM)
    _b(569.716,-927.193,1.177,1.093,.061,2.354,'BABFBB')
    _b(569.716,-927.152,1.153,1.001,.035,2.306,'E0E1DA')
    _b(569.376,-927.114,1.046,.033,.073,.172,RIM)
    for x,key in ((566.345,'nikko'),(569.452,'sky')):
        _panel(x,-922.679,1.522,1.826,2.598,BY,'print.'+key,.061,FRAME,.021)
    # Tie into the international lobby tactile route exactly on the joint.
    for i in range(3):
        x=580.48+.089*i
        _b(x,-949.8425,.003,.041,48.885,.006,'BE9E58',(False,True))
    for i in range(4):
        _b(572.2345,-925.208+i*.069,.004,16.037,.019,.008,'D3AD4B',(False,True))
    for j in range(3):
        _b(583.33,-925.161+j*.089,.003,4.89,.041,.006,'BE9E58',(False,True))
    _b(580.569,-925.075,.003,.632,.65,.006,'CCAB5F',(False,True))
    for i in range(5):
        for j in range(5):
            _tube((580.345+i*.112,-925.306+j*.113,.006),
                  (580.345+i*.112,-925.306+j*.113,.012),.019,'E3C879',6)
    _b(568.561,-925.06,3.008,.802,.852,.082,'D4D8D7')
    for i in range(9):
        _b(568.313+.063*i,-925.06,2.962,.028,.538,.012,TRIM)
    _b(572.118,-919.593,.093,.246,5.981,.186,TRIM)
    _fids(572.281,-921.619,1,'panel.intfids',domestic=False)
    _fire(572.183,-922.433)
    kit.batch('t2.lights.arr.recess',72)
    for x in (564.915,566.816,568.561,570.655):
        for y in (-926.125,-923.677):
            _tube((x,y,3.028),(x,y,3.046),.078,GLOW,8)


def _tickets():
    # https://www.kobe-access.jp/ticket/buy
    # kanku_t2counter.png places the booth next to door E.
    # kankuu_t2ticketc.png shows the light-blue strip, pale counter,
    # brochure holders, cream wall panels, blue timetable and return wall.
    _batch('lobby.ferry',87)
    x,y=586.37,-929.7
    # The rear skin keeps the glass facade visible outside the kiosk.
    _b(x+1.165,y,1.578,.127,2.606,3.156,'D8DCD9')
    _b(x-.953,y,.506,.39,2.406,1.012,'F2F2EE')
    _b(x-.961,y,.987,.491,2.39,.062,'C4C8C6')
    _b(x-.953,y,.067,.394,2.416,.134,FRAME)
    _b(x-.953,y,2.527,.347,2.444,.475,'C0C6C5')
    _panel(x-1.154,y,2.532,2.267,.402,BX,'lit.bay',.052,FRAME,.012)
    _b(x,y,2.957,2.251,2.593,.398,'DDE1DD')
    _b(x,y,2.563,1.926,2.426,.39,'D9DEDC')
    for s in (-1,1):
        _b(x-.021,y+1.253*s,1.383,2.248,.131,2.766,'F0F2EB')
        _b(x-1.167,y+1.238*s,.086,.117,.162,.172,FRAME)
    block(x-1.221,y-1.327,x+1.229,y+1.327,F)
    _b(x-1.155,y+.426,.522,.013,.011,.786,TRIM)
    _b(x-.141,y,2.367,.593,.817,.068,'light:F0F4EE')
    _counter_screen(x-.629,y+.021,1.018,1)
    _b(x-.881,y-.029,1.061,.334,.278,.088,BLACK)
    _b(x+.936,y+.817,.966,.312,.527,1.933,'BBC3C3')
    _b(x+.743,y+.817,1.416,.111,.478,.284,BLACK)
    _b(x+.68,y+.817,1.421,.016,.224,.111,'C36149')
    _b(x+.896,y-.629,.938,.38,.788,1.875,'E2E2DB')
    _b(x+.7,y-.629,1.134,.022,.783,.006,TRIM)
    for i in range(4):
        v=y+.497+i*.156
        _b(x-.968,v,1.118,.176,.149,.189,'C2D0D5')
        _b(x-.938,v,1.239,.054,.135,.274,('5796B8','ECE6D8','6494B0','39547A')[i])
    _panel(x-1.088,y-.563,1.252,.356,.471,BX,'print.boat',.067,FRAME,.013)
    _b(x-1.051,y-.949,1.217,.091,.352,.397,'EBEEE9')


def _bay_counter(x,y):
    _b(x,y,1.551,.199,3.146,3.102,'D2D9D5')
    for v in (y-1.559,y+1.559):
        _b(x+1.216,v,1.159,2.286,.111,2.318,MILK)
        _b(x+2.371,v,.477,.041,.114,.954,FRAME)
    _b(x+1.213,y,2.684,2.324,3.217,.748,MILK)
    _b(x+1.289,y,2.302,1.059,2.417,.026,'light:F0F7F4')
    _b(x+2.081,y,.538,.56,3.131,1.076,'E6E9E3')
    _b(x+2.089,y,.082,.568,3.121,.164,TRIM)
    _b(x+2.109,y,1.022,.691,3.176,.089,'E4E5DC')
    for v in (y-.706,y+.706):
        _b(x+2.364,v,.561,.021,.009,.786,'A9AEAC')
    _b(x+2.391,y,2.554,.051,3.02,.491,FRAME)


def _services():
    from t2_seating import bench
    # https://travel.watch.impress.co.jp/docs/news/1039976.html photo 80
    # https://www.kansai-airport.or.jp/spot/rentalwifisim/17136
    # https://www.kansai-airport.or.jp/service/information/info-center
    # Returned routers use a staffed-window-sized bay with an unattended box.
    # Omit the former tourist information concession shown in 2017 photo 79.
    bays=[(572.015,-934.58),(572.015,-937.805),(572.015,-944.029)]
    _copies('lobby.bays',76,bays,_bay_counter)
    for x,y in bays:
        block(x,y-1.615,x+2.46,y+1.615,F)
    _batch('lobby.details',67)
    for (x,y),key in zip(bays,('lit.bus','panel.wifi','lit.info')):
        _label(x+2.422,y,2.553,2.962,.448,AX,key)
    # The flush service door with a dark window and slotted lower panel
    # is just to the left of the Wi-Fi bay in Impress photo 80.
    _rect(572.0,-942.414,574.375,-939.42,3.102,MILK)
    _b(574.389,-940.917,.069,.031,2.994,.138,FRAME)
    _b(574.402,-940.74,1.16,.068,1.081,2.32,FRAME)
    _b(574.451,-940.74,1.13,.032,.965,2.26,'E4E5DE')
    _b(574.47,-940.74,1.581,.015,.723,.914,'343E43')
    _b(574.485,-941.145,1.056,.047,.104,.037,TRIM)
    _b(574.471,-940.74,.543,.015,.727,.691,'899493')
    for i in range(13):
        _b(574.484,-940.74,.238+i*.051,.021,.717,.031,'CDD1CD')
    block(574.375,-941.283,574.51,-940.195,F)
    _b(573.269,-939.306,3.095,2.485,12.686,.082,FRAME)
    x,y=bays[0]
    for v in (y-.954,y+.954):
        _b(x+2.073,v,1.675,.23,.693,1.219,'23292B')
        _b(x+2.201,v,1.673,.039,.617,1.147,'30383B')
    _counter_screen(x+1.988,y,1.076,-1)
    x,y=bays[1]
    _label(x+2.379,y,.578,2.907,.713,AX,'film.return')
    _b(x+2.005,y-.801,1.347,.48,1.051,.543,'234B95')
    _b(x+2.251,y-.779,1.43,.021,.733,.076,'0B1832')
    _label(x+2.249,y-.8,1.257,.803,.201,AX,'print.return')
    _b(x+.266,y+.486,1.102,.272,1.383,2.204,'BCC6C9')
    _b(x+.411,y+.491,1.937,.018,.788,.027,RIM)
    x,y=bays[2]
    _counter_screen(x+1.982,y+.761,1.076,-1)
    _b(x+.138,y,1.411,.081,2.312,1.108,'D6DCD5')
    for i in range(4):
        v=y-1.247+i*.196
        _b(x+2.206,v,1.161,.17,.193,.171,'94A7A9')
        _b(x+2.22,v,1.219,.049,.165,.217,('817266','61A4A2','BB6D55','96A1BE')[i])
    _fire(572.305,-932.569)
    _b(572.02,-961.338,.102,.047,24.871,.204,TRIM)
    for y in (-970.36,-964.56,-958.76):
        _b(572.043,y,1.163,.084,1.205,2.326,'A7AFAF')
        _b(572.104,y,1.139,.042,1.099,2.278,'D7DDD7')
        _b(572.14,y+.411,1.068,.085,.219,.04,TRIM)
    for y in (-967.21,-951.02,-916.691,-913.26):
        bench(572.591,y,facing=AX,count=4,tone='orange',z=F)
    for y in (-965.44,-961.71,-945.3,-941.98):
        bench(586.402,y,facing=BX,count=4,tone='orange',z=F)
    # Wayfinding along the shared public path. This double-sided panel can
    # be read coming from the check-in area or walking back from the E door.
    _hang(580.57,-949.02,3.125,4.117,.703,BY,'panel.intboard',TOP)
    _label(580.57,-948.911,3.125,4.091,.677,AY,'panel.departures')
    # The ticket counter must stay *beside* E. The free shuttle and ferry
    # shuttle are different services on the dated layout at the entrance.
    _hang(577.08,-925.09,3.017,4.145,.72,BX,'panel.shuttle',5.562)
    _label(577.192,-925.09,3.017,4.113,.694,AX,'panel.intboard')
    _b(577.132,-927.817,5.592,.132,10.683,.118,TRIM)
    for y in (-932.98,-922.54):
        _b(577.132,y,7.542,.095,.095,3.916,FRAME)
    _tickets()


def _ceiling():
    # Two different structural datums. Keep luminous rectangles on the
    # exact lamp face in the named static-light group expected by lights.py.
    _batch('loft',124)
    for base, top in ((0,4.70),(UPPER,TOP)):
        rows = (-970.47,-966.25,-961.77,-957.46,-953.1,-948.8,-944.25,-939.7,
                -935.27,-931.61,-927.06,-922.81,-918.42,-913.66)
        for i,y in enumerate(rows):
            a = 515.53 if y < -930.5 else (502.48 if base else 515.53)
            b = 571.72
            if base and -956 < y < -930.5:
                a = 558.17
            if base and y > -915.86:
                a = 520.13
            if not base:
                if y > -915.86:
                    a = 520.19
                b=553.43 if y < -950.05 else 563.81 if y < -922.62 else 546.55
                if y > -923.8:
                    b = 546.55
            _b((a+b)/2,y,top-.107,b-a,.168,.214,'metal:D6DAD6')
            _b((a+b)/2,y,top-.225,b-a-.012,.228,.027,'metal:BBBFBB')
            _tube((a,y+.246,top-.132),(b,y+.246,top-.132),.049,'B7BCBC',6)
            for k in range(ceil((b-a)/6.8)):
                x=a+(k+.5)*(b-a)/ceil((b-a)/6.8)
                _b(x,y+.164,top-.133,.046,.184,.031,TRIM)
            if y < -956 or -930.5 < y < -916.1:
                for x in (518.04,526.43,535.55,544.48,552.87,560.74,569.0):
                    if a+.2 < x < b-.2:
                        _b(x,y,top-.303,.161,.158,.143,FRAME)
            if base and (y < -956 or y > -930.5):
                _tube((a,y-.39,top-.28),(b,y-.39,top-.28),.106,'metal:B4BEBC',8)
    for x,a,b,z in ((518.,-973.78,-916.03,4.321),(537.12,-973.78,-910.4,4.321),
                    (552.1,-973.78,-924.2,4.321),(559.25,-973.78,-910.45,9.043),
                    (569.34,-973.78,-910.45,9.043)):
        _tube((x,a,z),(x,b,z),.146,'metal:C9CECC',10)
        for i in range(int((b-a)/5)):
            y=a+2.3+i*5.
            _tube((x,y,z),(x,y+.074,z),.163,TRIM,8)
            top=TOP if z>UPPER else 4.70
            _b(x,y+.037,(top+z+.145)*.5,.049,.05,top-z-.145,TRIM)

    def fixture(x,y,z,vertical=False):
        w,d=(.134,2.276) if vertical else (2.276,.134)
        _b(x,y,z+.081,w+.044,d+.044,.117,FRAME)
        _b(x,y,z,w,d,.045,GLOW,(True,False))
    # Multi-lamp bays are duplicated as a row. The baked emitter extractor
    # reads their room-space transforms; closed plant rooms get no lamps.
    upper=[]
    lower=[]
    for i,y in enumerate((-970.47,-966.25,-961.77,-957.46,-953.1,-948.8,-944.25,
                          -939.7,-935.27,-931.61,-927.06,-922.81,-918.42,-913.66)):
        for j in range(12):
            x=517.715+j*4.746
            if not (-956 < y < -930.5 and x<558.4) and not (y>-916 and x<521.3):
                upper.append((x,y))
            if ((x<552.3 and y<-950.05) or (x<562.64 and -950.05<y<-924.2)
                or (x<545.35 and y>=-924.2 and (y<-916 or x>521.2))):
                lower.append((x,y))
    for suffix,points,z,top in (('2f',upper,8.968,9.269),('1f',lower,4.181,4.469)):
        kit.batch('t2.lights.arr.'+suffix,114)
        for x,y in points:
            fixture(x,y,z)
            _b(x,y,(z+.133+top)/2,.139,.105,top-z-.133,FRAME)
    kit.batch('t2.lights.arr.ramp',112)
    for i in range(7):
        v=-968.371+i*5.368
        for x in (509.,513.3):
            h=5.853+.32*i if x==509. else 8.86-.132*i
            fixture(x,v,h,True)
            _b(x,v,(TOP+h+.138)/2,.071,.081,TOP-h-.138,FRAME)
    for x,y,z in ((504.67,-927.06,8.97),(510.21,-927.06,8.97),
                  (504.67,-922.81,8.97),(510.21,-922.81,8.97),
                  (504.67,-918.42,8.97),(510.21,-918.42,8.97),
                  (506.22,-914.03,8.97),(511.112,-912.96,8.67),
                  (516.703,-912.96,8.43)):
        fixture(x,y,z)
        _b(x,y,(TOP+z+.135)*.5,.092,.068,TOP-z-.135,FRAME)


def build():
    _domestic()
    _intl_shell()
    _arrival_ramp()
    _stair()
    _inspection()
    _duty()
    _intl_claim()
    _intl_door()
    _services()
    _carts()
    _ceiling()
