"""T1 3F landside, three group rooms booked through Kansai Airports.

https://www.kansai-airport.or.jp/en/service/business/waiting-room
https://www.kansai-airport.or.jp/tw/service/business/waiting-room
list 93/93/149 m² and 30/20/40 places for rooms 1/2/3. The previous
https://www.kansai-airport.or.jp/cn/service/business/04.html classified
1 and 2 as reception rooms and 3 as a meeting room.
https://www.ops.kansai-airports.co.jp/services/management/ (CS Support).
https://fooddiversity.today/en/article_1412.html shows their order on the
June 2025 public plan. https://invest.kenchiqoo.net/?p=2601 IMG_8016/17
shows paired white leaves, cyan blades, a recessed hatch and a narrow
landing. Rectifying the door frames and tile lines in 8017 gives about
three door widths between the last two axes. The doors are open here to
visit a reserved setup. The photographs show them closed.

The public map is diagrammatic. The stepped partitions fit published areas
to this gallery's available depth and leave the passport route untouched.
Door axes, finishes, furniture and lighting are estimates. No measured
interior plan or verified photographs of the furniture were available.
"""
from math import ceil, cos, pi, sin
import kit
from kit import batch, block, box, quad, tube
from amenities_shell import (
    BASE, H, INNER, OVERLAY, STEEL, Z, diffuser, downlight,
    fascia, fitting, fixture, floor_skin, hatch, label, part, rounded, shell,
    swung_leaf, wall,
)


NORTH, SOUTH = 28.8, 86.4
DOORS = (46.8, 54.0, 59.55)
WIDTH = 1.86
T = .12
LEFT, RIGHT = NORTH+T, SOUTH-T
F1, F2 = 48.78, 56.88                   # front partitions, north edges
TURN = 5.80
BACK = 9.8395                           # fitted rear wall, within Y=10.05
R1 = LEFT+(93-(F1-LEFT)*(TURN-INNER))/(BACK-TURN)
R2 = R1+T+(93-(F2-F1-T)*(TURN+T-INNER))/(BACK-TURN-T)
FLOOR = Z+OVERLAY
TOP = Z+H
SOFFIT = Z+2.47
SIDES = (-1, 1)
RUBBER = '28282A'
GRAPHITE = 'metal:495153'
WOOD = 'BA906A'
EDGE = '87664C'


def _entrances():
    batch('service.waiting.front', 150)
    fascia(NORTH, SOUTH, [(x, WIDTH) for x in DOORS])
    for number, x in enumerate(DOORS, 1):
        label(x+WIDTH*.5, 'wait', number=number)
        # Face the paper into the opening when the left leaf swings inward.
        for side in SIDES:
            axis = x+side*(WIDTH*.5-.073)
            swung_leaf(axis, INNER-.062, WIDTH*.5-.048, -side,
                       handle=side < 0,
                       notice='service_print_reservation' if side < 0 else None)
    hatch(DOORS[2]-WIDTH*.5-.79)


def _partitions():
    batch('service.waiting.returns', 92)
    # Butt joints at the two changes of direction. No wall runs through
    # the inside of a door or across the passage at the end of a return.
    for a, b in ((F1, R1), (F2, R2)):
        wall(a, INNER, a+T, TURN)
        wall(min(a,b), TURN, max(a,b)+T, TURN+T)
        wall(b, TURN+T, b+T, BACK)
        # Run the outer skirting past the elbow, stop the inner piece
        # against the return. The second elbow is handed oppositely.
        for side in SIDES:
            dx = (-.016, 0) if side < 0 else (T, T+.016)
            outer = (a-b)*side > 0
            end = TURN+T+.016 if outer else TURN-.016
            part(a+dx[0], INNER+.016, a+dx[1], end, Z, .102, BASE)
            part(b+dx[0], end, b+dx[1], BACK-.019, Z, .102, BASE)
        u, v = (a+T,b+T) if a < b else (b,a)
        part(u, TURN-.016, v, TURN, Z, .102, BASE)
        u, v = (a,b) if a < b else (b+T,a+T)
        part(u, TURN+T, v, TURN+T+.016, Z, .102, BASE)

    # One continuous carpet per seating area. Keep the two narrow entry
    # returns separate so neither the lighting nor the soft-footstep bounds
    # cut diagonally through a table group at the change of room width.
    for room, l, r, u, v, y, tone in (
        (1, LEFT, F1, LEFT, R1, TURN, '88817B'),
        (2, F1+T, F2, R1+T, R2, TURN+T, '798188'),
        (3, F2+T, RIGHT, R2+T, RIGHT, TURN, '81888B'),
    ):
        area = (r-l)*(y-INNER)+(v-u)*(BACK-y)
        assert abs(area-(149 if room == 3 else 93)) < .001
        name = 'carpet.waiting'+str(room)
        if room == 2:
            floor_skin(name+'.entry',l,INNER,r,y,tone)
            batch('service.floor.'+name,94)
            quad((u,y,FLOOR), (v,y,FLOOR), (v,BACK,FLOOR), (u,BACK,FLOOR),
                 'floor:'+tone)
        else:
            floor_skin(name,u,INNER,v,BACK,tone)
            a,b = (v,r) if room == 1 else (l,u)
            floor_skin(name+'.entry',a,INNER,b,y,tone)


def _lining():
    batch('service.waiting.lining', 52)
    # Low impact panels behind the seats, with a brushed cap rail.
    # Leave the through wall's skirting exposed.
    def lining(a,b,y,side,finish):
        a, b = a+.018, b-.018
        n = ceil((b-a)/1.42)
        step = (b-a)/n
        def strip(left,right,depth,bottom,h,mat,caps=(False,False)):
            lo,hi = sorted((y,y+side*depth))
            part(left,lo,right,hi,Z+bottom,h,mat,caps=caps)
        for i in range(n):
            x = a+i*step
            strip(x+.003,x+step-.003,.016,.102,.785,finish)
            if i:
                strip(x-.003,x+.003,.003,.914,H-.914,'B8B5B0')
        strip(a,b,.023,.887,.027,STEEL,(True,True))
        lo,hi = sorted((y,y+side*.023))
        block(a,lo,b,hi,Z)
    for a, b, finish in ((LEFT, R1, 'wall:BC9E81'),
                         (R1+T, R2, 'wall:BCA389'),
                         (R2+T, RIGHT, 'wall:CBC3B8')):
        lining(a,b,BACK,-1,finish)
        if a == LEFT or b == RIGHT:
            lining(a,b,INNER,1,finish)
    # Finish the end walls with the same waist rail and rebated panels.
    for x,s,finish in ((LEFT,1,'wall:BC9E81'),(RIGHT,-1,'wall:CBC3B8')):
        w = (BACK-INNER-.04)/5
        for i in range(5):
            box((x+s*.008,INNER+.02+(i+.5)*w,Z+.4945),
                (.016,w-.006,.785),finish,caps=(False,False))
        box((x+s*.0115,(INNER+BACK)*.5,Z+.9005),(.023,BACK-INNER-.049,.027),STEEL)
        for j in range(1,5):
            box((x+s*.002,INNER+.02+j*w,Z+(H+.914)*.5),
                (.004,.007,H-.914),'B8B5B0',caps=(False,False))
        l,r = sorted((x,x+s*.023))
        block(l,INNER+.02,r,BACK-.02,Z)


def _grid(a, b, front, xs, ys):
    """Recess lines between the removable acoustic trays."""
    ends = (front, *ys, BACK)
    for y in ys:
        part(a,y-.006,b,y+.006,TOP-.005,.005,'C7C6BF',caps=(True,False))
    for x in xs:
        for lo,hi in zip(ends,ends[1:]):
            part(x-.005,lo+.006,x+.005,hi-.006,TOP-.005,.005,'C7C6BF',
                 caps=(True,False))


def _ceiling():
    # The gallery keeps its continuous 2.89 m lining. Only the door
    # returns have a deeper acoustic bulkhead with a lower row of cans.
    batch('service.ceiling.waiting', 72)
    for a, b, end, xs in ((R1,F1,TURN,(44.13,46.80)),
                         (F1+T,F2,TURN+T,(50.22,54.0)),
                         (F2+T,R2+T,TURN,(59.55,61.80))):
        part(a, INNER, b, end, SOFFIT, TOP-SOFFIT,
             'roof:E4E2DC', caps=(True,False))
        for x in xs:
            downlight(x, 4.96, SOFFIT)
        center = sum(xs)*.5
        box((center,4.96,SOFFIT-.004),(.512,.512,.008),'94948D',caps=(True,False))
        box((center,4.96,SOFFIT-.010),(.494,.494,.004),'roof:E2E1DA',caps=(True,False))
    _grid(LEFT,R1,INNER,[31.755+i*2.75 for i in range(4)],(6.10,7.74))
    _grid(R1+T,R2,TURN+T,[46.86+i*3.84 for i in range(4)],(7.32,8.49))
    _grid(R2+T,RIGHT,INNER,[65.835+i*2.91 for i in range(7)],(6.44,7.39))
    # Two rows of warm downlights in the reception rooms and broad
    # diffuse work lights above both sides of the conference tables.
    for i in range(5):
        for y in (5.35,8.35):
            downlight(30.38+i*2.75, y, TOP)
        for y in (6.75,9.07):
            downlight(44.94+i*3.84, y, TOP)
    for i in range(8):
        for y in (5.66,8.16):
            fitting(64.38+i*2.91, y, TOP, 1.16, .395)
    for x in (33.15,38.66,48.78,56.46,67.29,73.11,78.93):
        diffuser(x, 6.91 if x < R1 or x > R2 else 7.88, TOP)


def _inclined(x, y, z, w, d, h, r, mat, bevel):
    """A lightly reclined back, in the fixture's local +Y-facing frame."""
    start = len(kit.cur.v)
    rounded(x,y,z,w,d,h,r,mat,bevel)
    kit.cur.v[start:] = [(u, v-(k-z)*.105, k) for u,v,k in kit.cur.v[start:]]


def _cord(x, y, z, w, d, r, mat, slope=0.):
    # Narrow fabric welt meeting the straight flank of the rounded cushion.
    # Each return uses the same arc stations as amenities_shell.rounded().
    points, faces = [], []
    for h, roll in ((0,0),(.002,.0018),(.004,0)):
        for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for k in range(4):
                a = (i+k/3)*pi/2
                points.append((x+sx*(w*.5-r)+(r+roll)*cos(a),
                               y+sy*(d*.5-r)+(r+roll)*sin(a)-slope*h, z+h))
    for j in (0,16):
        for i in range(16):
            a, b = j+i, j+(i+1)%16
            faces.append((a,b,b+16,a+16))
    kit.cur.add(points,faces,mat,len(faces))


def _reception_seat(places):
    """Three-place settee or a single deep chair. All dimensions in m."""
    sofa = places == 3
    w = 2.06 if sofa else .776
    case, cloth, back = (('526C73','81989B','8DA0A3') if sofa else
                         ('70675F','A39482','B0A18D'))
    legs = (-(w*.5-.124), w*.5-.124) + ((0.,) if sofa else ())
    for u in legs:
        for side in SIDES:
            v = side*.246
            tube((u,v,0), (u,v,.016), .031, RUBBER, 8, caps=(False,True))
            tube((u,v,.016), (u,v,.146), .028, GRAPHITE, 8, caps=(False,False))
    rounded(0,0,.146,w-.115,.611,.031,.042,GRAPHITE, n=2)
    rounded(0,0,.177,w,.701,.132,.062,case,.016)
    _inclined(0,-.317,.309,w-.191,.060,.475,.028,case,.014)
    for side in SIDES:
        u = side*(w*.5-.052)
        rounded(u,0,.309,.104,.685,.277,.039,case,.018)
        rounded(u,.024,.586,.103,.625,.034,.031,
                back if sofa else WOOD, n=2)
    pitch = (w-.218)/places
    for j in range(places):
        u = (j-(places-1)*.5)*pitch
        rounded(u,.103,.309,pitch-.009,.524,.129,.065,cloth,.026)
        _inclined(u,-.221,.309,pitch-.008,.155,.524,.059,back,.024)
        _cord(u,.103,.402,pitch-.009,.524,.065,case)
        _cord(u,-.221-.105*(.778-.309),.778,pitch-.008,.155,.059,case,.105)


def _coffee_table(length):
    for side in SIDES:
        for end in SIDES:
            u,v = side*(length*.5-.089), end*.186
            box((u,v,.008),(.043,.043,.016),RUBBER,caps=(False,True))
            box((u,v,.190),(.041,.041,.348),GRAPHITE,caps=(False,False))
        box((0,side*.186,.342),(length-.219,.028,.044),GRAPHITE)
        box((side*(length*.5-.089),0,.342),(.028,.331,.044),GRAPHITE)
    rounded(0,0,.364,length-.009,.531,.014,.031,EDGE,.003,n=2)
    rounded(0,0,.378,length,.54,.026,.035,WOOD,.006)


def _chair(u, v):
    # An upholstered stacking chair. The rear uprights run into the
    # wrap-around back. The four rubber ferrules sit on the carpet.
    for s in SIDES:
        for t in SIDES:
            x,y = u+s*.206, v+t*.211
            tube((x,y,0),(x,y,.019),.017,RUBBER,8,caps=(False,True))
            tube((x,y,.015),(u+s*.182,v+t*.166,.392),.013,STEEL,8,
                 caps=(False,False))
        tube((u+s*.182,v-.171,.378),(u+s*.182,v+.178,.378),.014,STEEL,8)
        tube((u+s*.182,v-.166,.378),(u+s*.182,v-.183,.646),.0125,
             STEEL,8,caps=(False,False))
        tube((u+s*.182,v-.174,.509),(u+s*.182,v-.178,.557),.016,
             GRAPHITE,8,caps=(True,False))
    rounded(u,v,.389,.467,.436,.035,.059,GRAPHITE,.008,n=2)
    rounded(u,v+.005,.424,.459,.428,.046,.065,'536874',.013)
    # A curved padded back with a rounded top edge and a recessed lower lip.
    verts, faces = [], []
    ts = (-1.,-.962,-.88,-.67,-.36,0.,.36,.67,.88,.962,1.)
    for t in ts:
        edge = max(0.,(abs(t)-.88)/.12)**2
        low, high = .542+.017*edge, .871-.024*t*t-.029*edge
        for depth,z in ((-.018,low),(.010,low),(.026,low+.016),
                        (.026,high-.018),(.012,high),(-.012,high),
                        (-.027,high-.016),(-.027,low+.009)):
            y = v-.196+.045*t*t-.136*(z-.542)
            verts.append((u+.234*t,y+depth*(1-.29*edge),z))
    for j in range(len(ts)-1):
        for k in range(8):
            a,b = j*8+k,j*8+(k+1)%8
            faces.append((a,b,b+8,a+8))
    faces.extend((tuple(reversed(range(8))),tuple(range(len(verts)-8,len(verts)))))
    kit.cur.add(verts,faces,'445A65',len(faces)-2)


def _meeting_pair():
    """Two stackers and a shared 1.74 m table, facing local +Y."""
    for side in SIDES:
        x = side*.729
        for t in SIDES:
            y = t*.236
            box((x,y,.010),(.045,.051,.020),RUBBER,caps=(False,False))
        box((x,0,.039),(.046,.526,.038),GRAPHITE)
        box((x,.026,.359),(.039,.053,.602),STEEL,caps=(False,False))
        box((x,0,.673),(.052,.49,.026),GRAPHITE)
        _chair(side*.431, -.625+side*.012)
    box((0,.046,.642),(1.416,.046,.042),GRAPHITE)
    box((0,.202,.558),(1.432,.018,.256),'B7B1A6',caps=(True,False))
    rounded(0,0,.686,1.74,.6,.034,.026,'D1B695',.005,n=2)


def _foot(x, y, w, d):
    block(x-w*.5,y-d*.5,x+w*.5,y+d*.5,Z)


def _reception():
    # Five groups of 2 x 3 places. The gap nearest Door 1 is the turn
    # from the low lobby into the central cross-aisle between the settees.
    for x, y in ((31.22,5.38), (35.86,5.38), (31.22,8.39),
                 (35.86,8.39), (40.50,8.39)):
        for s in SIDES:
            # Leave a real 60 cm path between either settee and the
            # central table. Both ends of a group open to the cross aisle.
            u = x+s*1.24
            fixture('waiting.settee',u,y,FLOOR,_reception_seat,3,quarter=s)
            _foot(u+s*.02,y,.78,2.06)
        fixture('waiting.longtable',x,y,FLOOR,_coffee_table,1.34,quarter=1)
        _foot(x,y,.54,1.34)
    # Five groups of four individual chairs. Keep the front passage
    # uninterrupted at Y=6.45, including at both partition returns.
    for i in range(5):
        x,y = 44.94+i*3.84, 8.36
        for s in SIDES:
            for t in SIDES:
                u,v = x+t*.429, y+s*1.005
                fixture('waiting.armchair',u,v,FLOOR,_reception_seat,1,
                        quarter=2 if s>0 else 0)
                _foot(u,v+s*.02,.776,.78)
        fixture('waiting.shorttable',x,y,FLOOR,_coffee_table,1.14)
        _foot(x,y,1.14,.54)


def _conference():
    # Two banks with a cross-aisle in the middle. Five two-seat desks on
    # each side of each bank. Leave the ends and both outside aisles open.
    mid = (R2+T+RIGHT)*.5
    for section in SIDES:
        for i in range(5):
            x = mid+section*(1.72+1.771*i)
            for s in SIDES:
                y = 6.90+s*.968
                fixture('waiting.pair',x,y,FLOOR,_meeting_pair,
                        quarter=2 if s>0 else 0, far=45)
                _foot(x,y,1.74,.6)
                for t in SIDES:
                    _foot(x+t*.431,y+s*.644+t*.012,.468,.495)


def build():
    shell('waiting', NORTH, SOUTH, BACK)
    _entrances()
    _partitions()
    _lining()
    _ceiling()
    _reception()
    _conference()
    kit.spot('serviceWaiting','3F · 特别候机室',37.766,6.97,Z,-55,-9)
    kit.spot('serviceMeeting','3F · 团体会议室',63.58,5.016,Z,74,-7)
