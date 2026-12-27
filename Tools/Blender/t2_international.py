"""KIX Terminal 2 international departures. Metres at 1F, 2026-08-13 JST.

The following sources constrain the layout and the date, not survey coordinates.
* https://www.kansai-airport.or.jp/access/t2 and
  https://www.kansai-airport.or.jp/notices/3054 (Peach, Jeju Air and Spring).
  The August timetable also places Spring in T2 on the 13th:
  https://flyteam.jp/airline_route/kix_pvg/flight_schedule/2026/08 .
  The two-airline FAQ 10546 alone misses this move.
* https://www.flypeach.com/lm/ai/airports/airportguide_international/kix
  and https://www.kansai-airport.or.jp/node/71 give the passenger sequence.
  https://visit.jorudan.co.jp/kix/Access?lng=1 and the Ministry's T2 diagram
  https://www.maff.go.jp/aqs/topix/attach/pdf/mizugiwa-39.pdf#page=3
  locate the right-angle turn, curved retail path and bus gates 301 and 302.
  https://assets.kansai-airports.co.jp/065b2786-kixt2intlopen.pdf#page=2
  and https://shushu172.com/kix-2nd-departure/ (dep003 and dep018, public
  wall maps) fix the relationship of the cafe, drugstore and lounge.
* Photos and numbered references below use the latter passenger account,
  https://travel.watch.impress.co.jp/docs/news/1039976.html (opening),
  and https://www.dfsa.jp/shop19/ (TRK, 2024). Keep the shop names current:
  https://www.kansai-airport.or.jp/shop/s141
  https://www.kansai-airport.or.jp/shop-and-dine/notices/shoplist_kixitmcard
  https://www.kansai-airport.or.jp/spot/currencyexchange/7936 .
  https://johokotu.seesaa.net/article/445943271.html also records tenant
  changes including Fuchsia, Applause, the forex desk and the Wi-Fi counter.

Registration in the island model and outer doors belong to t2.py. From door
D, +X is left and -Y is ahead. The spacing of check-in bays, partition lines,
equipment counts, colours, lease depths and furnishings are photo estimates.
Only passenger-facing scenic elements are represented. No operating equipment,
flight statuses, simulation data, prices or exact opening hours are inferred.
"""
from math import cos, sin, pi, hypot

import kit
from t2_seating import bench
import t2_lobby_services
import t2_rental

F = -18.60
H = 4.28
XP, XN, YP, YN = (1, 0), (-1, 0), (0, 1), (0, -1)
WHITE = 'E7E6E0'
LINEN = 'D7D6D0'
STEEL = 'metal:A9B0B1'
ALLOY = 'metal:D1D4D2'
GRAPHITE = 'metal:555B60'
DARK = '262A2E'
BLUE = '1A4182'
ICE = 'glass:C3D4D9'
WARM = 'light:FFF7E6'
SOFT = 'light:F6F8F5'
PLUM = 'A32D7B'


def _batch(name, far=128):
    kit.batch('t2.int.' + name, far)


def _b(x, y, z, w, d, h, mat, caps=None):
    if caps is None:
        caps = (z-h*.5 > .00001, True)
    kit.box((x, y, F+z), (w, d, h), mat, caps=caps)


def _block(x, y, w, d):
    kit.block(x-w*.5, y-d*.5, x+w*.5, y+d*.5, F)


def _wall(x, y, w, d, mat=WHITE, h=H):
    _b(x, y, h*.5, w, d, h, mat, (False, False))
    _block(x, y, w, d)


def _rod(x, y, a, b, r, mat, n=8, caps=(False, True)):
    kit.tube((x, y, F+a), (x, y, F+b), r, mat, n, caps=caps)


def _patch(x, y, z, w, d, mat):
    a, b, c, e = x-.5*w, x+.5*w, y-.5*d, y+.5*d
    kit.quad((a,c,F+z),(b,c,F+z),(b,e,F+z),(a,e,F+z), mat)


def _instance(name, x, y, draw, far=100, direction=YP, z=0):
    """Translational instances. Cache only the cardinal rotations in use."""
    a, b = direction
    key = 't2.int.' + name + f'.{a}.{b}'
    if key not in kit._meshes:
        previous = kit.cur
        kit.prototype(key)
        draw()
        if direction != YP:
            kit.cur.v[:] = [(b*u+a*v, -a*u+b*v, k) for u, v, k in kit.cur.v]
        kit.cur = previous
    kit.duplicate(key, (x, y, z), far)


def _art(key):
    finish, label = key.split('_', 1)
    return f't2_{finish}_int_{label}'


def _sign(x, y, z, w, h, normal, key):
    kit.sign((x, y, F+z), w, h, normal, _art(key))


def _panel(x, y, z, w, h, normal, key, depth=.064, trim=.013):
    kit.lightbox((x, y, F+z), w, h, normal, _art(key), depth=depth, trim=trim)


def _hanging(x, y, z, w, h, normal, key, top=H):
    a, b = normal
    _panel(x, y, z, w, h, normal, key, .104)
    for s in (-1, 1):
        _rod(x+s*b*w*.34, y-s*a*w*.34, z+h*.5, top, .018, STEEL, 6,
             (False, False))


def _belt_post():
    _rod(0, 0, 0, .026, .159, GRAPHITE, 12)
    _rod(0, 0, .026, .047, .138, STEEL, 12)
    _rod(0, 0, .047, .851, .031, STEEL)
    _rod(0, 0, .851, .959, .045, DARK, 10)
    _rod(0, 0, .959, .967, .042, ALLOY, 10)


def _barrier(a, b, tint='204984', pitch=2.15):
    x, y = a
    u, v = b
    n = max(1, round(hypot(x-u, y-v)/pitch))
    for i in range(n+1):
        _instance('queue.post', x+(u-x)*i/n, y+(v-y)*i/n, _belt_post, 64)
    w, d = abs(u-x), abs(v-y)
    _b((x+u)*.5, (y+v)*.5, .905, w or .012, d or .012, .067, tint)
    _block((x+u)*.5, (y+v)*.5, w+.23, d+.23)


def _pc(x, y, z, front=1):
    """Desk terminal on a fixed riser. LCD and vented housing are separate."""
    _b(x, y, z+.013, .265, .191, .026, GRAPHITE, (False,True))
    _b(x, y, z+.128, .049, .039, .216, DARK)
    _b(x, y, z+.30, .453, .046, .286, DARK)
    _b(x, y+front*.024, z+.30, .419, .005, .25, '2A3E4C')
    _b(x, y-front*.027, z+.296, .199, .028, .136, GRAPHITE)


# Check-in  -----------------------------------------------------------------
# Full-width desk pairs with conveyors between, chamfered side returns, dual
# overhead LCDs on one carrier rail and the rear bag run (21, 22). dep004 shows
# a green bank beginning at zero, dep005 the Jeju pair 8/9 through 14/15.
# Higher numbers, total pair count and active monitor pattern are inferred.
_AIRLINES = (('9c', '158879'), ('7c', 'DF692E'), ('mm', PLUM))


def _desk_pair(airline, accent):
    _b(0, -.07, .085, 3.028, .842, .17, GRAPHITE)
    _b(0, 0, .529, 3.102, .868, .888, WHITE)
    _b(0, .446, .373, 3.06, .028, .481, accent)
    _b(0, .073, .998, 3.127, 1.064, .056, 'EFECE4')
    _b(0, .210, 1.093, 3.063, .16, .148, LINEN)
    _b(0, .222, 1.203, 3.085, .245, .073, WHITE)
    _b(0, .310, .805, 3.057, .664, .047, WHITE)
    _b(0, .446, .331, .009, .035, .384, GRAPHITE)
    for s in (-1, 1):
        # Faceted upright cheeks and recessed scale readouts.
        profile = ((-.384,.944), (.497,.944), (.497,1.073),
                   (.322,1.241), (-.37,1.241), (-.384,1.227))
        v = [(s*1.535+dx, t, F+h) for dx in (-.063,.063) for t,h in profile]
        kit.cur.add(v, [(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)]
                    + [tuple(reversed(range(6))),tuple(range(6,12))], WHITE)
        _b(s*1.388, .36, 1.116, .182, .042, .073, GRAPHITE)
        _sign(s*1.388, .385, 1.116, .156, .056, YP, 'lcd_scale')
        _pc(s*.79, -.21, 1.026, -1)
        _b(s*.775, -.532, 1.019, .414, .138, .035, DARK)
        _b(s*1.20, -.259, 1.101, .216, .271, .154, '343839')
        _b(s*1.20, -.193, 1.181, .167, .083, .011, 'D8DAD1')
        # Single belt on an isolated weighing deck, brushed edge and nose.
        u = s*2.128
        _b(u, -.668, .128, 1.033, 3.355, .256, GRAPHITE)
        _b(u, -.67, .26, .907, 3.345, .026, '34393B')
        for e in (-1, 1):
            _b(u+e*.494, -.668, .221, .059, 3.36, .228, STEEL)
        _b(u, -.948, .274, .9, .037, .004, '151A1D')
        _b(u, 1.017, .167, .94, .054, .19, ALLOY)
        _b(s*.753, -.514, 3.923, .043, .086, 1.043, STEEL)
        _b(s*.753, -.468, 3.881, .119, .138, .081, ALLOY)
        _b(s*.753, -.486, 4.433, .247, .167, .052, GRAPHITE)
        _b(s*.713, -.468, 3.387, .69, .228, .43, LINEN)
        _b(s*.713, -.286, 3.40, 1.235, .182, .741, DARK)
        key = 'carry' if s == -1 and airline == 'mm' else airline
        _sign(s*.713, -.191, 3.40, 1.191, .676, YP, 'lcd_'+key)
        _b(s*.713, -.416, 3.906, .289, .039, .24, WHITE)


def _desk_trim():
    for s in (-1, 1):
        for j in range(5):
            _b(s*.79+(j-2)*.032, -.251, 1.329, .019, .006, .042, '34383B')
        _b(s*.713, -.19, 3.748, 1.174, .012, .016, GRAPHITE)
        _b(s*.713+.502, -.19, 3.042, .021, .007, .008, '86B473')
        _b(s*.791, .463, .507, 1.472, .011, .015, 'D9CDD1')
        _b(s*.602, .645, .817, 1.126, .009, .015, STEEL)
        # Pendant cable and loop beside each LCD.
        a = s*1.296
        kit.beam((a,-.44,F+3.72), (a+s*.117,-.44,F+3.29), .012,.012,DARK)
        kit.beam((a+s*.117,-.44,F+3.29), (a,-.40,F+3.224), .012,.012,DARK)


def _kiosk():
    # July 2026 common-use blue KIX cabinet, magenta mask and the two
    # visible choices. It replaces the older white Peach terminal in dep007.
    # https://kaigai-note.com/kansai-airport-terminal2/
    navy,blue='142348','517EB2'
    _b(0,-.006,.016,.77,.801,.032,GRAPHITE)
    _b(0,-.107,.474,.591,.491,.908,'394451')
    _b(0,.245,.466,.56,.156,.843,blue)
    _b(0,.233,.885,.572,.207,.026,'689AD0')
    _sign(0,.326,.311,.389,.127,YP,'film_kix')
    # Barcode glass, pass/document feed and collection shelf.
    _b(-.104,.232,.904,.206,.179,.012,'202831')
    _b(-.104,.238,.912,.098,.105,.006,'09131F')
    _b(.16,.328,.81,.103,.058,.071,'29303A')
    _b(.16,.36,.816,.057,.014,.014,'141719')
    _b(0,.325,.671,.469,.012,.038,'19242F')
    _b(0,.359,.646,.482,.083,.019,ALLOY)
    for s in (-1,1):
        _b(.21*s,.386,.665,.042,.047,.039,ALLOY)
    # Sloped front: one shared plane, a separate frame, and the clear gap
    # under the curved handle. Keep the display UV upright after rotation.
    def pt(x,y,z):return x,y,z+F
    for side in (-1,1):
        x=.298*side
        _b(x,-.005,.479,.058,.677,.896,navy)
        kit.beam(pt(x,.311,.91),pt(x,-.217,1.745),.058,.065,navy)
        kit.beam(pt(x,-.268,.928),pt(x,-.268,1.642),.052,.142,GRAPHITE)
        kit.quad(pt(x,.27,.926),pt(x,-.275,.926),pt(x,-.275,1.682),
                 pt(x,-.19,1.642),GRAPHITE)
        kit.beam(pt(x,-.218,1.742),pt(.257*side,-.231,1.781),.049,.045,navy)
    _b(0,-.231,1.781,.539,.045,.044,navy)
    kit.beam(pt(0,.136,1.065),pt(0,-.216,1.62),.584,.104,'3C4047')
    kit.beam(pt(0,.179,1.098),pt(0,-.175,1.651),.564,.023,'B84D73')
    kit.cur.uv[len(kit.cur.f)]=[(0,0),(1,0),(1,1),(0,1)]
    kit.quad(pt(.238,.154,1.167),pt(-.238,.154,1.167),
             pt(-.238,-.082,1.54),pt(.238,-.082,1.54),'sign:'+_art('lcd_kiosk'))
    _sign(0,-.102,1.611,.295,.061,YP,'film_checkin')
    _b(0,-.203,1.052,.583,.193,.328,GRAPHITE)


def _luggage_scale():
    # dep008, an open weighing pad near the window with a pole head.
    _b(0, 0, .046, .552, .681, .092, GRAPHITE)
    _b(0, 0, .099, .568, .697, .027, ALLOY)
    _rod(0, -.317, .112, .921, .027, DARK, 8)
    _b(0, -.29, .97, .332, .087, .203, LINEN)
    _sign(0, -.242, .995, .227, .086, YP, 'lcd_scale')
    for s, c in ((1, '37856B'),(-1, 'B54954')):
        _b(s*.105, -.242, .905, .04, .013, .021, c)


def _entrance():
    # dep006: two printed inserts in a narrow wheeled frame at the end of
    # the Peach queue. The same baggage notice on the LCD uses a different
    # material. Neither carries a flight number or a live queue assignment.
    for s in (-1,1):
        for j in (-1,1):
            _b(s*.247,j*.162,.038,.035,.082,.076,GRAPHITE)
        _b(s*.247,0,.095,.044,.446,.046,STEEL)
        _b(s*.288,0,1.053,.026,.036,1.965,ALLOY)
    for z in (.098,.655,1.004,2.02):
        _b(0,0,z,.599,.026,.028,STEEL)
    _panel(0,0,1.517,.563,.977,YP,'print_entrance',.035,.008)
    _panel(0,0,.822,.564,.32,YP,'print_carry',.035,.008)


def _lobby():
    _batch('checkin.back', 218)
    # Shallow service volume against the back of the desk bank. Close the
    # unused staff strip so walkability and actual public surfaces coincide.
    _wall(663.5, -1056, 143, .24, LINEN, 8.30)
    kit.block(592,-1063,735,-1055.59,F)
    _b(663.5,-1055.86, .131, 142.92,.057,.262,STEEL)
    for j in range(24):
        _b(595.05+j*5.95,-1055.78,4.135,.212,.209,8.27, ALLOY)
    for z in (1.44, 3.13, 5.62):
        _b(663.5,-1055.645,z,142.90,.11,.146,'BCBFBC')
    for j in range(16):
        x = 723.5-7.15*j
        if j in (0, 4, 8, 12):
            _batch('checkin.run'+str(j), 169)
            m = x-10.725
            # Terminate each outer end within the corresponding side wall.
            end = -1 if not j else 1 if j==12 else 0
            c,w = m+.45*end, 28.574-.90*abs(end)
            _b(c, -1052.22, .354, w, 1.42, .708, STEEL)
            _b(c, -1052.22, .731, w-.01, 1.258, .046, '30393E', (False,True))
            _b(c, -1052.925, .813, w+.002, .064, .421, ALLOY)
            _b(m, -1049.48, 4.522, 28.586, .144, .167, ALLOY)
            for u in (m-11.942,m, m+11.942):
                _rod(u, -1049.48, 4.59, 8.29, .028, STEEL, 6, (False, False))
        tag, tint = _AIRLINES[min(2,j//4)]
        _instance('checkin.pair.'+tag, x, -1049, lambda: _desk_pair(tag,tint), 157)
        _instance('checkin.pair.near', x, -1049, _desk_trim, 22)
        for i in (0, 1):
            _sign(x+(.713 if not i else -.713), -1049.392, 3.906, .26, .21, YP,
                  'panel_counter'+str(j*2+i))
        _block(x, -1048.918, 5.309, 1.914)
        if j:
            # Short low hinged partition between adjacent check-in weighbelts.
            _b(x+3.575, -1049.826, .541, 1.85, .078, 1.082, 'D6D6D2')
            _b(x+3.575, -1049.826, 1.10, 1.858, .086, .046, STEEL)
    kit.block(613.58, -1056.01,726.19,-1049.785,F)
    for side, x in enumerate((613.537,726.20)):
        _wall(x, -1052.88, .103, 6.18, LINEN, 1.51)
        _b(x,-1052.88,1.523,.118,6.19,.028,STEEL)
    # Leave two ends and a central cut in each set for through access.
    for j, (x,w) in enumerate(((713.,21.),(684.4,21.),(655.8,21.),(627.2,21.))):
        _batch('checkin.lines'+str(j), 108)
        for k,y in enumerate((-1045.65,-1043.52,-1041.42,-1039.35)):
            shift = (1 if k%2 else -1)*.83
            _barrier((x-w/2+shift,y),(x+w/2+shift,y),
                     '21468C' if j<2 or k%2 else 'A32D7B')
        if j>=2:
            _instance('checkin.blade',x+11.33,-1038.82,_entrance,69)
            _block(x+11.33,-1038.82,.612,.456)
    _batch('checkin.public',165)
    # The steel clock hangs clear of both portal and back-to-back screen rows.
    for u in (615.2, 664.5, 711.2):
        _hanging(u,-1036,4.28,1.02,.394,XP,'lcd_clock',8.30)
    _hanging(729.3,-1031.34,3.353,3.85,1.00,XP,'way_checkin',8.30)
    _hanging(681.25,-1027.36,3.32,3.87,1.006,YP,'way_checkin',8.30)
    _hanging(647,-1034,3.34,4.19,1.046,XP,'way_checkin',8.30)
    # Painted panel over the low corridor, with room for the roof above it.
    _b(592.42,-1034,4.736,.163,9.061,3.332,BLUE)
    _sign(592.508,-1034,4.328,8.25,2.224,XP,'panel_portal')
    _b(592.42,-1034,3.087,.179,9.096,.067,ALLOY)
    # Windows in t2_shell._international() line up with both banks.
    for u in (624.4,646.6):
        for i in range(8):
            x = u+(i-3.5)*1.496
            _instance('checkin.kiosk', x, -1022.53, _kiosk, 85, YN)
            _block(x,-1022.53,.773,.805)
        _barrier((u-5.0,-1027.41), (u+5.0,-1027.41), '333438')
    for u in (602.8,635.3,673.17,700.33,727.6):
        _instance('checkin.scale',u,-1022.88,_luggage_scale,48,YN)
        _block(u,-1022.88,.57,.70)
    for u in (607.8,659.6,664.5,678.4,695.2,705.2,715.3,720.4):
        bench(u,-1023.42,YN,5)
    # Low steel guidance bars on the porcelain floor, following the right
    # of the counter hall from C and D to the turn toward international.
    for t in (-.115,-.038,.038,.115):
        _patch(656.778,-1030.86+t,.006,151.844,.034,'BE9E58')
        _patch(688+t,-1027.50,.006,.034,6.08,'BE9E58')
    for i in range(6):
        for j in range(6):
            _patch(687.76+i*.096,-1031.08+j*.096,.011,.054,.054,'CCAC63')


# Ceiling and lighting -------------------------------------------------------
def _vent():
    _b(0,0,H-.013,.602,.565,.026,'C4C1B9',(True,False))
    _b(0,0,H-.032,.546,.508,.012,'6D7373',(True,False))
    for i in range(7):
        _b(0,(i-3)*.069,H-.042,.54,.033,.016,'B4B5B0')


def _light_face(x, y, z, r, mat):
    # The offline light extractor joins triangles on one downward-facing disk.
    # A fitted metal rebate stays above the disk, no closed duplicate emitter.
    for h, radius, tint in ((z+.010,r+.023,STEEL),(z,r,mat)):
        kit.cur.add([(x+radius*cos(i*pi/4),y-radius*sin(i*pi/4),F+h)
                     for i in range(8)], [tuple(range(8))], tint)


def _ceiling():
    # Flat soffit beyond the entrance, plus discrete low-glare downlights.
    # The upper hall and main check-in roof are drawn by the shell builder.
    _batch('soffit',188)
    for a,b,c,e in ((462,588,-1063,-997),(516,588,-997,-974)):
        kit.quad((a,c,F+H),(a,e,F+H),(b,e,F+H),(b,c,F+H),'E1DFD9')
    for i in range(6):
        for j in range(4):
            a,b = 462+21*i,-1063+22*j
            if a+21<=516 and j==3:
                continue
            kit.batch(f't2.ceiling.int.bay{i}.{j}',111)
            for k in range(5):
                for l in range(5):
                    x,y = a+2.10+4.2*k, b+2.2+4.4*l
                    if j==3 and (x<516 or x<574 and y>-990.9):
                        continue
                    # The winding tracks over the sales floor are separately
                    # lit. Leave a hole in the grid rather than double lights.
                    if 481<x<527 and -1038<y<-997 and _near_path(x,y,.46):
                        continue
                    _light_face(x,y,H-.018,.104,
                                SOFT if x>527 and -1022<y<-992 else WARM)
            for u in (a+4.4,a+16.52):
                for v in (b+4.15,b+17.55):
                    if j==3 and (u<516 or u<574 and v>-990.9):
                        continue
                    if not _near_path(u,v,1.09):
                        _instance('airgrille',u,v,_vent,38)
    _batch('soffit.channels',95)
    for y in (-1038.87,-1054.61):
        _b(525,y,H-.009,125.55,.018,.016,'AAA9A3')
    for x in (474.48,524.41,553.26,584.41):
        _b(x,-1050,H-.011,.018,25.55,.021,'AAA9A3')


# Public services and the two controlled thresholds -------------------------
def _scan_lane():
    # Public presentation of the smart lane. Racks, trays and portal outline
    # use the operator-supplied photos 31–35, no machine internals.
    _b(0,0,.164,16.5,.887,.328,'48535D')
    _b(0,0,.517,16.42,.782,.419,STEEL)
    _b(0,0,.752,16.455,.837,.063,'373D40')
    for side in (-1,1):
        _b(0,side*.474,.642,16.60,.087,.392,ALLOY)
        _b(0,side*.431,.827,16.53,.046,.025,GRAPHITE)
    _b(-.83,0,1.689,3.728,1.365,1.802,'D7DAD9')
    _b(-.83,0,2.588,3.851,1.454,.163,STEEL)
    for s in (-1,1):
        u = -.83+s*1.887
        _b(u,0,1.499,.093,1.101,1.365,'30393C')
        _b(u+.049*s,0,1.475,.012,.911,1.286,'252931')
        _b(u,0,2.251,.125,1.272,.116,'275A83')
        _b(u,-.696,1.552,.266,.083,.136,'E2BA42')
    for i in range(4):
        x = 2.29+i*1.316
        _b(x, -.719,.527,1.105,.671,.578,'30363A')
        _b(x, -.735,.822,1.135,.669,.052,ALLOY)
        _b(x, -.735,.868,.864,.563,.044,'A3A9A8')
        for s in (-1,1):
            _b(x+s*.428,-.735,.941,.036,.599,.162,'BBC0BC')
            _b(x,-.735+s*.291,.938,.827,.031,.151,'B6BBB9')
        _b(x,-1.061,.555,.879,.024,.303,'555A5D')
        for j in range(3):
            _b(x,-1.084,.443+.072*j,.846,.047,.027,STEEL)
    for u in (-6.68,-4.91):
        _b(u,0,.828,1.046,.735,.091,'747B80')
        _b(u,0,.879,.989,.66,.027,'A4A8AB')
        for s in (-1,1):
            _b(u,.347*s,.944,1.036,.038,.15,'BBBFC1')
            _b(u+s*.51,0,.944,.039,.658,.148,'BBBFC1')


def _arch():
    for s in (-1,1):
        y = s*.851
        _b(0,y,1.05,.555,.221,2.10,WHITE)
        _b(0,y,.107,.586,.247,.214,GRAPHITE)
        _b(0,y-s*.116,1.259,.389,.021,1.561,'727A7D')
        kit.beam((0,y,F+2.045),(0,s*.617,F+2.327),.552,.216,WHITE)
    _b(0,0,2.313,.559,1.362,.212,WHITE)
    _b(.289,0,2.303,.036,.927,.094,'384B59')
    _b(.309,0,2.304,.012,.276,.042,'6F9C79')
    _patch(0,0,.006,1.18,1.533,'393F44')
    for y in (-.118,.118):
        _patch(0,y,.010,.243,.077,'D8B552')


def _passport_desk():
    _b(0,0,.123,2.041,1.242,.246,GRAPHITE)
    _b(0,0,.654,2.164,1.292,.945,'B8C1C3')
    _b(0,0,1.143,2.274,1.406,.072,WHITE)
    _b(.470,0,1.357,.327,.945,.376,DARK)
    _b(.638,0,1.362,.021,.848,.282,'324659')
    for s in (-1,1):
        _b(-.064,s*.617,1.793,1.997,.019,1.22,ICE)
        _b(-1.018,s*.617,1.793,.057,.065,1.232,STEEL)
        _b(.92,s*.617,1.793,.057,.065,1.232,STEEL)
    _b(-.067,0,2.444,2.101,1.34,.104,'9FABA8')
    _b(-.064,0,2.512,2.185,1.42,.063,BLUE)
    _b(-.597,0,1.261,.42,.626,.18,GRAPHITE)
    _b(.915,-.296,1.276,.268,.286,.194,'393F47',(False,True))
    _b(.926,-.296,1.381,.202,.183,.018,'5DB7A3')


def _reader():
    _b(0,0,.071,1.261,.253,.142,GRAPHITE)
    _b(0,0,.579,1.38,.282,.924,ALLOY)
    _b(0,0,1.044,1.352,.276,.052,GRAPHITE)
    _b(.469,0,1.13,.328,.258,.141,DARK)
    _b(.462,0,1.206,.256,.208,.013,'72A89B')
    _b(.705,0,.85,.044,.257,.202,'305F68')
    _b(.732,0,.85,.015,.127,.074,'7FD1B1')


def _screening():
    _batch('screening.shell',152)
    # Public spine on the +X wall. Seal the remainder of each service room
    # as one operator-only volume, including its unused floor area.
    # Continue the far jamb of the 9 m check-in link to the partition.
    _wall(581,-1038.5,14,.19)
    _wall(574,-1027.25,.19,22.5)
    # The rental and insurance recess is behind the public wall plane.
    _block(574,-985.5,.19,23.0)
    t2_rental.departure(573.905,-997,574.095,-974,H,WHITE)
    _wall(550.5,-1022,47,.19)
    _wall(550.5,-992.5,47,.19)
    _wall(527,-1018.25,.19,7.5)
    _wall(527,-990.25,.19,32.5)
    # Overlap the shell return behind the visible corner, not at its face.
    _b(521.45,-996.906,H*.5,10.90,.18,H,WHITE,(False,False))
    _block(521.45,-996.91,10.90,.18)
    kit.block(516,-997,527.05,-974,F)
    kit.block(527,-992.50,574,-974,F)
    _hanging(575.2,-1033,3.215,3.957,1.013,XP,'way_turn')
    _hanging(581.3,-994.2,3.05,3.634,.94,YN,'way_arrivals')
    _hanging(581.3,-980.3,3.044,3.647,.941,YP,'way_checkin')
    for y in (-1024.7,-1016.8,-1011.4,-989.4,-981.2):
        bench(586.87,y,XN,5)
    for j in range(3):
        _patch(580.48+.089*j,-1002.4275,.006,.041,56.285,'BE9E58')
    for i in range(6):
        for j in range(6):
            _patch(580.329+i*.096,-1031.10+j*.096,.011,.054,.054,'CCAC63')
    # Four open lanes. Exact number and spacing are illustrative. The visible
    # corridor is continuous under the arches, including the busy-hour turn.
    _b(574,-1006.5,3.69,.308,19.026,1.18,BLUE,(True,False))
    _panel(574.22,-1005.3,3.652,4.12,1.044,XP,'way_security',.081)
    for y in (-1015.40,-997.60):
        _wall(574,y,.49,.66,'BBC0BF',3.10)
        _panel(574.288,y,1.568,.552,.676,XP,'print_screening',.027,.008)
    for y in (-1019.39,-994.64):
        _barrier((529.15,y),(540.67,y))
    for j in range(4):
        y = -1013 + j*4
        _instance('screening.scan',560,y+1.64,_scan_lane,101)
        _block(560,y+1.64,16.60,1.042)
        _block(564.27,y+.825,5.078,.562)
        _instance('screening.body',559.16,y,_arch,98)
        for s in (-1,1):
            _block(559.16,y+s*.851,.586,.247)
        _instance('screening.reader',571.52,y+1.2,_reader,64)
        _block(571.52,y+1.2,1.408,.286)
        for x in (551,569):
            _barrier((x-.267,y+1.64),(x+.239,y+1.64))
    for y in (-1019.44,-996.28):
        _barrier((551.5,y),(570.85,y))
        bench(545.07,y,YN if y>-1000 else YP,4)
    _hanging(544,-1010,3.26,3.984,1.004,XP,'way_passport')
    for y in (-1016,-1012,-1008,-1004,-1000):
        _instance('screening.desk',540.42,y,_passport_desk,88)
        _block(540.42,y,2.278,1.408)
        _instance('screening.reader',537.61,y,_reader,64)
        _block(537.61,y,1.41,.288)
        _barrier((542.5,y),(545.21,y))
    _b(527,-1010.50,3.604,.195,8.026,1.352,LINEN,(True,False))
    _hanging(535.27,-1010,3.307,3.88,.989,XP,'way_gates')


# Walk-through shop ---------------------------------------------------------
# Two continuous black tracks follow the carpet margins. March 2024 TRK photo
# IMG_1355 and 2017 frames 41/44 show the same arrangement. The radius,
# width and exact aisle centreline below are fitted to the shared floor map.
_AISLE = ((527,-1010),(522,-1010),(516,-1016),(508,-1018),
          (504,-1012),(506,-1006),(501,-1002.6),(494,-1006),
          (492,-1015.5),(496,-1028),(503,-1037))
_MARGIN = 2.12


def _path():
    control = ((532,-1010),) + _AISLE + ((503,-1041),(503,-1045))
    rows = []
    for i in range(1,len(control)-2):
        a,b,c,d = control[i-1:i+3]
        for j in range(13 if i==len(control)-3 else 12):
            t = j/12
            def spline(u,v,w,q):
                m = .5*(w-u)
                n = .5*(q-v)
                # Uniform cubic B-spline. Keep curvature gentler than the
                # outer offset radius so the inside ribbon never folds.
                v,w = (u+4*v+w)/6, (v+4*w+q)/6
                e = 3*(w-v)-2*m-n
                g = 2*(v-w)+m+n
                return v+t*(m+t*(e+t*g)), m+t*(2*e+3*t*g)
            x,dx = spline(a[0],b[0],c[0],d[0])
            y,dy = spline(a[1],b[1],c[1],d[1])
            length = hypot(dx,dy)
            rows.append((x,y,-dy/length,dx/length))
    return rows


_PATH = _path()


def _near_path(x, y, margin):
    distance = min(hypot(x-u, y-v) for u,v,_,_ in _PATH)
    return abs(distance-_MARGIN) < margin


def _ribbon(lo, hi, z, mat, ceiling=False):
    def point(row, width):
        x,y,a,b = row
        return x+width*a,y+width*b,F+z
    for p,q in zip(_PATH,_PATH[1:]):
        ring = (point(p,lo), point(q,lo), point(q,hi), point(p,hi))
        kit.quad(*(ring[::-1] if ceiling else ring), mat)


def _shop_lighting():
    kit.batch('t2.floor.carpet.int.trk',127)
    _ribbon(-_MARGIN,_MARGIN,.008,'floor:787778')
    _batch('trk.edge',135)
    for side in (-1,1):
        s = side*(_MARGIN+.096)
        _ribbon(s-.096,s+.096,.008,'242326')
        _ribbon(s-.125,s+.125,H-.037,'211F1E',True)
    kit.batch('t2.ceiling.int.trk',111)
    length = 0
    for p,q in zip(_PATH,_PATH[1:]):
        length += hypot(q[0]-p[0],q[1]-p[1])
        if length>2.35:
            x,y,a,b = q
            for s in (-_MARGIN-.096,_MARGIN+.096):
                _light_face(x+s*a,y+s*b,H-.052,.064,WARM)
            length = 0
    _batch('trk.cornice',109)
    # Curved metal reveal separating the low rectangular sales ceiling from
    # the lounge. Open lower edge, reflective horizontal aluminium ribs.
    for i in range(5):
        y = -1036.701+.007*(i%2)
        _b(504.56,y,4.017+.054*i,44.84,.078,.048,
           STEEL if i%2 else ALLOY)
    _b(504.56,-1036.56,3.986,44.84,.161,.053,'8A8883')


_FINISHES = (('282628','D8CAA4'),('673B32','F7EEDE'),('624A36','C69A5E'),
             ('2A292C','DEDCCF'),('882128','EEE5D6'),('C69C4F','E7BB54'))
_CARTONS = (('E7B57A','945448','E2CEC1','D3A697','EFDFCB'),
            ('B04F4A','E5CF8B','9A473A','E9CC9F','CB744B'),
            ('719766','9B802F','B1C17F','BDA059','A3AE90'),
            ('5589A2','F1D3B8','EDE7DD','A9C4CC','F5C9CE'))


def _cabinet(style):
    body, accent = _FINISHES[style]
    _b(0,0,.064,2.18,1.032,.128,GRAPHITE)
    _b(0,0,.233,2.359,1.117,.212,body)
    _b(0,0,.351,2.373,1.126,.026,accent)
    _b(0,0,.862,2.173,.226,1.023,LINEN)
    for s in (-1,1):
        _b(s*1.126,0,.855,.08,1.076,1.035,body)
        # The illuminated end face is conspicuous around every bend in
        # IMG_1355. Keep its metal mask and the lower reveal in silhouette.
        _b(s*1.17,0,.807,.022,.986,.92,GRAPHITE)
        _sign(s*1.184,0,.809,.615,.886,(s,0),'lit_poster'+str(style))
        _sign(s*1.18,0,.232,.832,.147,(s,0),'lit_beauty'+str(style))
    for j in range(3):
        h = .407+j*.324
        _b(0,0,h,2.19,1.084,.053,WHITE)
        _b(0,0,h-.031,2.161,1.052,.018,'E9D6A6')
        for s in (-1,1):
            for x in (-.532,.532):
                # Printed stock on the back rail, 5 mm off the core. Near
                # cartons stand 128–180 mm in front. See _products below.
                _sign(x,s*.118,h+.153,1.058,.242,(0,s),'print_pack'+str(style%4))
    # Last print reaches 1.329 and the tallest bottle reaches 1.327.
    # Lower edge of the task light is 1.338, underside of the cap 1.364.
    _b(0,0,1.392,2.379,1.105,.056,body)
    _b(0,0,1.558,2.358,.634,.281,body)
    for s in (-1,1):
        _sign(0,s*.323,1.564,1.18,.253,(0,s),'lit_beauty'+str(style))
        _b(0,s*.429,1.354,2.135,.085,.032,'light:FFE8C7')
    _b(0,0,1.721,2.37,.657,.059,accent)


def _products(group):
    # Rounded testers and folded cartons on both faces. Only the repeated
    # recesses and shelves survive outside the near field.
    paint = _CARTONS[group]
    for s in (-1,1):
        for level in range(3):
            top = .434 + level*.324
            for j in range(7):
                k = (j*3+level+s)%5
                x, y = (j-3)*.298, s*(.344+.026*(k%3))
                h = .125+.021*k
                if group<2 and (j+level)%3 == 0:
                    _rod(x,y,top,top+h,.069,paint[k],6)
                    _rod(x,y,top+h,top+h+.036,.043,
                         'metal:D9B776' if group==0 else 'DFDBD2',6)
                else:
                    _b(x,y,top+h*.5,.244,.196,h,paint[k],(False,True))
                    _b(x,y+s*.101,top+h*.56,.185,.009,.027,WHITE)
            _b(0,.545*s,top-.023,2.025,.011,.031,'DDD9C8')


def _display(x, y, style, facing=YP, height=0):
    _instance(f'trk.island{style}',x,y,lambda:_cabinet(style),75,facing,height)
    group = style%4
    _instance(f'trk.product{group}',x,y,lambda:_products(group),16,facing,height)
    w,d = (1.13,2.38) if facing[0] else (2.38,1.13)
    _block(x,y,w,d)


def _pillar(style):
    # Glossy sales-floor column with a separate laminated product panel and
    # fluted upper light shield. Matches the upright in dep022 and IMG_1355.
    _b(0,0,.083,1.425,1.423,.166,STEEL)
    _b(0,0,2.182,1.397,1.397,4.054,'DBD9D3')
    for a,b in (XP,XN,YP,YN):
        if a:
            _panel(a*.738,0,1.719,.936,1.382,(a,b),'lit_poster'+str(style))
        else:
            _panel(0,b*.742,1.68,.887,1.356,(a,b),'lit_poster'+str((style+2)%6))
        _sign(a*.714,b*.714,3.045,1.257,.308,(a,b),'lit_beauty'+str(style))
    _b(0,0,3.045,1.418,1.418,.439,'242226')
    _b(0,0,3.726,1.463,1.463,.916,'EEE9DD')
    for j in range(13):
        for s in (-1,1):
            _b((j-6)*.11,.734*s,3.724,.019,.012,.84,'C9C3B7')
    _b(0,0,4.233,1.495,1.495,.092,STEEL)


def _cashier():
    _b(0,0,.055,3.178,.782,.110,GRAPHITE)
    _b(0,0,.567,3.311,.947,.925,'D7D1C1')
    _b(0,0,1.067,3.46,1.042,.076,WHITE)
    _b(0,.475,.193,3.252,.061,.046,'light:FFECC9')
    for s in (-1,1):
        _pc(s*.847,.069,1.105,-1)
        _b(s*1.287,.362,1.163,.193,.22,.129,DARK)
        _b(s*1.287,.382,1.233,.131,.132,.019,'6C93A0')
        _rod(s*.764,0,3.347,H,.018,STEEL,6,(False,False))
    _panel(0,0,3.137,1.607,.430,YP,'lit_till',.112)


def _backbar(style):
    # The photo shows tall brand bays against the back wall, between the
    # free-standing towers. The specific allocation of each bay is inferred.
    body,band = _FINISHES[style]
    _b(0,.135,1.721,3.798,.283,3.442,body)
    _b(0,.125,.081,3.788,.831,.162,GRAPHITE)
    _b(0,.13,.37,3.765,.857,.421,body)
    _b(0,.13,.589,3.806,.886,.044,band)
    _b(0,.151,3.004,3.771,.754,.463,DARK)
    _sign(0,.533,3.006,1.863,.354,YP,'lit_beauty'+str(style))
    _b(0,.155,3.293,3.787,.761,.135,LINEN)
    _b(0,.342,1.684,1.019,.427,2.105,GRAPHITE)
    _sign(0,.562,1.684,.957,1.423,YP,'lit_poster'+str(style))
    for s in (-1,1):
        _b(s*1.838,.146,1.687,.078,.71,2.178,body)
        _b(s*1.163,.286,1.689,1.306,.139,2.124,WHITE)
        for j in range(5):
            h = .645+j*.415
            _b(s*1.162,.287,h,1.307,.533,.056,band)
            _b(s*1.164,.464,h-.028,1.277,.106,.021,'light:FFECC7')
            _sign(s*1.166,.361,h+.196,1.212,.305,(0,1),
                  'print_pack'+str((style+j//2)%4))


def _sales():
    _shop_lighting()
    _batch('trk.signage',118)
    _panel(527.29,-1010.5,3.487,5.086,1.037,XP,'lit_trk')
    for i,(x,y) in enumerate(((520,-1026.43),(484.25,-1018.14),
                               (510.23,-1029.21),(517.32,-1001.13),
                               (489.86,-1018.45),(501.56,-1007.49),
                               (509.51,-1013.29),(519.95,-1016.59))):
        i %= 4
        _instance('trk.pillar'+str(i),x,y,lambda:_pillar(i),98)
        _block(x,y,1.53,1.53)
    for j,(x,y,n) in enumerate(((486.45,-1029.37,YP),(510.34,-1033.62,XN))):
        _instance('trk.cash',x,y,_cashier,90,n)
        _block(x,y,3.46 if n==YP else 1.05,1.05 if n==YP else 3.46)
    for i,style in enumerate((0,0,4,4,1,1,2,2,3,3)):
        x = 488.26+3.828*i
        _instance(f'trk.wall{style}',x,-997.533,lambda:_backbar(style),81,YN)
        _block(x,-997.665,3.81,.931)
    # Discrete islands leave a continuous side aisle to each adjacent face,
    # as well as the main serpentine through route. Inferred lease limits.
    for style, facing, locations in (
            (0, XP, ((523,-1018.4),(523,-1022.1),(523,-1026.0),(523,-1030.5),
                     (508.38,-1009.75),(490.08,-1009.31),(496.42,-1012.85))),
            (1, YP, ((519.82,-1020.6),(519.82,-1023.3),(514.72,-1022.8),
                     (510.38,-1022.8),(514.63,-1026.1),(510.32,-1026.1),
                     (513.55,-1019.92),(508.46,-1020.17))),
            (2, YP, ((519.66,-1031.4),(515.75,-1031.4),(519.66,-1034.5),
                     (515.75,-1034.5),(486.62,-1034.1),(490.59,-1034.1),
                     (520.84,-1007.65),(494.49,-1002.47))),
            (3, XP, ((486.05,-1021.6),(486.05,-1025.3),(486.05,-1013.4),
                     (486.05,-1009.6),(486.05,-1005.8),(486.05,-1001.83),
                     (496.64,-1017.29),(492.95,-1027.99))),
            (4, YP, ((522.08,-1004.0),(522.08,-1000.59),(517.36,-1004.3),
                     (512.71,-1004.3),(512.71,-1000.59),(514.28,-1008.45),
                     (514.41,-1012.08),(501.48,-1000.33))),
            (5, XP, ((500.19,-1012.26),(500.19,-1016.23),(500.19,-1020.17),
                     (504.44,-1023.85),(504.44,-1028.44),(489.16,-1023.85),
                     (503.98,-1017.53),(500.43,-1027.44)))):
        for x,y in locations:
            _display(x,y,style,facing)


# The smaller leases wrap the lounge. dep018 fixes the order of concessions
# relative to the walk-through. dep025–027 and photos 47, 74, 75 supply the
# open counters, glass menu casings, stainless valance and pharmacy stock.
def _rack(k,backed=False):
    _b(0,0,.106,1.794,.650,.212,'8D7968' if k!=1 else ALLOY)
    _b(0,0,.847,1.685,.131,1.336,WHITE)
    for j in range(4):
        h = .224 + j*.316
        _b(0,0,h,1.804,.654,.038,WHITE)
        for s in (1,) if backed else (-1,1):
            _b(0,s*.205,h+.143,1.692,.237,.244,'E0D1B1' if k!=1 else 'D7DFDB')
            _sign(0,s*.329,h+.145,1.677,.244,(0,s),'print_pack'+str(k))
        _b(.867,0,h+.149,.048,.561,.248,'C3B7A9')
        _b(-.867,0,h+.149,.048,.561,.248,'C3B7A9')
    _b(0,0,1.495,1.828,.674,.066,ALLOY)


def _stall_frame(w, h, name, tone, category=None):
    # Recessed 5.24 m shop behind the public face.
    _b(0,.103,H*.5,w-.036,.184,H,tone,(False,False))
    _b(0,2.666,3.929,w-.022,5.181,.282,'ECE7DF')
    _b(0,5.263,3.535,w,.256,.575,LINEN)
    _b(0,5.269,3.996,w-.009,.191,.353,'D7D3CD')
    for s in (-1,1):
        _b(s*(w*.5-.174),2.825,1.95,.337,5.151,3.90,tone)
        _b(s*(w*.5-.191),5.418,1.637,.333,.04,3.274,STEEL)
        _b(s*(w*.5-.365),5.362,1.635,.037,.14,3.270,GRAPHITE)
        for u in (1.02,3.245):
            _b(s*w*.25,u,3.753,w*.326,.102,.064,'light:FFF2DB')
    if category:
        _panel(0,5.449,3.531,2.037,.55,YP,'lit_'+category)
        x = 0 if category=='drug' else 2.634
        _panel(x,4.982,2.966,h,.512,YP,'lit_'+name)
        for s in (-1,1):
            _rod(x+s*h*.4,4.982,3.221,3.792,.015,GRAPHITE,6,(False,False))
    else:
        _panel(0,5.465,3.559,h,.533,YP,'lit_'+name)


def _point_of_sale():
    _b(0,0,.059,1.782,.94,.118,GRAPHITE)
    _b(0,0,.533,1.854,.996,.852,'AD7655')
    _b(0,0,.988,1.928,1.101,.086,WHITE)
    _pc(.23,.041,1.031,-1)
    _b(-.388,.272,1.102,.184,.231,.144,DARK)
    _b(-.388,.29,1.177,.152,.127,.018,'496571')


def _store(x,y,normal,width,key,letter_width,tone,kind,cat=None):
    _instance('lease.'+key,x,y,lambda:_stall_frame(width,letter_width,key,tone,cat),
              96,normal)
    a,b = normal
    def point(u,v):
        return x+b*u+a*v, y-a*u+b*v
    def cover(u,v,w,d):
        _block(*point(u,v),*( (d,w) if a else (w,d) ))
    cover(0,.102,width,.192)
    for s in (-1,1):
        cover(s*(width*.5-.176),2.828,.376,5.235)
    if kind is None:
        _instance('lease.service.'+key,x,y,lambda:_kitchen(cat=='cafe'),83,normal)
        # Back bar, public counter and display case. They form a continuous
        # concession face, so no isolated walkable patch behind the till.
        cover(0,2.218,width-.53,4.326)
        return
    n = 3 if width<10 else 4 if width<13 else 5
    for j in range(n):
        u = (j-(n-1)*.5)*((width-2.688)/(n-1))
        _instance(f'lease.wallrack{kind}', *point(u,.643), lambda:_rack(kind,True),51,normal)
    cover(0,.584,width-.621,.866)
    for j in range(n-1):
        u = (j-(n-2)*.5)*2.50
        if j==0:
            _instance('lease.till',*point(u,3.821),_point_of_sale,57,normal)
            cover(u,3.821,1.931,1.104)
        else:
            _instance(f'lease.rack{kind}', *point(u,3.591),lambda:_rack(kind),51,normal)
            cover(u,3.591,1.842,.682)


def _kitchen(cafe):
    color = '654734' if cafe else '6E5133'
    _b(0,.483,1.596,9.546,.518,3.191,color)
    _b(0,1.117,.488,9.607,1.059,.976,'63463B')
    _b(0,1.124,1.031,9.669,1.132,.127,STEEL)
    _b(0,3.761,.106,9.484,1.156,.212,GRAPHITE)
    _b(0,3.774,.626,9.625,1.126,.86,color,(True,False))
    _b(0,3.786,1.098,9.666,1.227,.084,STEEL if not cafe else 'BDA58D')
    _b(0,4.358,.821,9.656,.062,.454,ALLOY if not cafe else 'B27950')
    _b(0,4.361,.179,9.508,.092,.058,'light:FFE0A1')
    _b(0,1.02,2.416,9.498,.578,.082,STEEL)
    _b(0,1.04,1.769,9.454,.603,.089,STEEL)
    for j in range(12):
        x = (j-5.5)*.693
        for h in (1.104,1.818):
            _rod(x,.987,h,h+.218,.16,'D5D0C3' if j%3 else '4B382A',8)
            _rod(x,.987,h+.218,h+.236,.165,ALLOY,8)
        if j%3==1:
            _b(x,1.273,1.449,.468,.242,.575,GRAPHITE)
            _b(x,1.399,1.407,.359,.023,.279,DARK)
    _pc(-3.083,3.778,1.14,-1)
    _pc(3.099,3.778,1.14,-1)
    _panel(-1.204,4.129,2.606,3.593,.827,YP,'lcd_tea' if cafe else 'lcd_food')
    for v in (-2.473,.065):
        _rod(v,4.129,3.013,3.793,.021,DARK,6,(False,False))
    for j in range(7):
        x=(j-3)*.362
        if cafe:
            _rod(x,3.769,1.141,1.334,.068,'EFE6D1' if j%2 else 'B6AD77',8)
            _rod(x,3.769,1.334,1.349,.079,'D8DBCA',8)
        else:
            _rod(x,3.769,1.141,1.351,.15,STEEL,10)
            _rod(x,3.769,1.351,1.382,.161,ALLOY,10)
            _rod(x,3.769,1.382,1.418,.035,DARK,8)


def _easel(key):
    # Menu A-boards in front of the two open kitchens, dep026 and dep027.
    _panel(0,.146,.697,.681,1.008,YP,'print_'+key,.044,.011)
    for s in (-1,1):
        _b(.348*s,.143,.611,.023,.031,1.222,'534331')
        kit.beam((.347*s,-.249,F+.008),(.347*s,.122,F+1.176),
                 .027,.028,'735434')
        _b(.349*s,-.014,.29,.028,.33,.026,STEEL)


def _stores():
    _batch('lease.fixed',143)
    _store(482.58,-1062.72,YP,8.42,'cocokara',3.18,'945744',1,'drug')
    _store(492.68,-1062.72,YP,10.39,'gochi',2.54,'88613F',None,'food')
    _store(503.95,-1062.72,YP,10.51,'matcha',2.84,'574134',None,'cafe')
    _store(462.23,-1048.08,XP,14.74,'taste',4.12,'C49E78',0)
    _store(462.23,-1011.25,XP,13.02,'ippin',3.52,'B68F62',2)
    _store(538.4,-1022.106,YN,10.53,'daily',2.34,'607C8C',3)
    for x,key in ((489.27,'food'),(507.16,'cafe')):
        _instance('lease.menu.'+key,x,-1056.483,lambda:_easel(key),43)
        _block(x,-1056.53,.727,.444)
    # Opaque infills at the end and between lease frames. No walkable
    # interstices behind the partition line.
    for a,b in ((477.53,478.39),(486.77,487.50),(497.86,498.71)):
        _wall((a+b)*.5,-1060.204,b-a,5.519,LINEN)
    # Restroom entry with a turn behind a privacy screen. Detailed toilet
    # interiors are outside the visitor model.
    _wall(470.037,-1061.258,14.974,2.924,WHITE)
    _wall(477.333,-1058.179,.397,3.252,LINEN)
    _wall(469.118,-1056.811,8.64,.195,'6D5F55')
    _b(469.117,-1056.697,.121,8.606,.04,.242,STEEL)
    _panel(469.15,-1056.664,2.532,1.879,.943,YP,'way_wc')
    _b(471.534,-1059.776,1.139,1.148,.066,2.278,'71665E')
    _b(466.036,-1059.776,1.139,1.148,.066,2.278,'71665E')
    for x in (466.348,471.846):
        _b(x,-1059.728,1.08,.032,.066,.341,STEEL)


def _ottoman(tint):
    # The square, backless grouped seats in dep025. Slightly recessed dark
    # plinth, softened upper seams, four cushions with a recessed central joint.
    _b(0,0,.086,2.196,1.745,.172,'443F40')
    for i in (-1,1):
        for j in (-1,1):
            u,v = i*.618,j*.493
            _b(u,v,.264,1.228,.981,.282,tint)
            _b(u,v,.407,1.214,.962,.058,tint)
            _b(u,v,.439,1.172,.922,.015,tint)


def _power():
    _b(0,0,1.027,3.864,.671,.087,'A7896B')
    _b(0,.017,1.158,3.770,.087,.174,GRAPHITE)
    for i in (-1,1):
        _b(1.719*i,0,.507,.067,.524,1.012,STEEL)
        _b(1.719*i,0,.017,.216,.611,.034,GRAPHITE)
        for q in (-1,1):
            for s in (-1,1):
                x = i*.882+q*.455
                _b(x,.017+s*.049,1.16,.151,.019,.091,WHITE)
                for c in (-1,1):
                    _b(x+.021*c,.017+s*.061,1.16,.007,.008,.033,DARK)


def _gate_post(key):
    _b(0,0,.051,1.647,.789,.102,GRAPHITE)
    _b(0,0,.593,1.783,.866,1.013,WHITE)
    _b(0,.436,.536,1.748,.024,.815,PLUM if key=='mm' else BLUE)
    _b(0,0,1.13,1.82,.914,.079,WHITE)
    _b(0,.148,1.218,1.81,.401,.113,LINEN)
    _pc(.23,-.163,1.172,-1)
    _b(-.601,.317,1.332,.327,.316,.138,DARK)
    _b(-.601,.352,1.405,.233,.132,.018,'A4C2BB')
    _rod(-.711,-.284,1.154,2.472,.026,STEEL,6)
    _panel(-.711,-.229,2.182,1.039,.591,YP,'lcd_'+key,.081)


def _gate(x,y,n,key):
    a,b = n
    _hanging(x+a*2.87,y+b*2.87,3.371,4.06,1.043,n,'way_'+key)
    _hanging(x+a*.71,y+b*.71,3.026,.977,.374,n,'lcd_clock')
    # Leave the axis of each aperture open all the way through the podiums.
    for side in (-1,1):
        u,v = x+a*5.864+side*b*2.64, y+b*5.864-side*a*2.64
        lcd = 'bus' if key=='east' and side==-1 else 'mm' if side>0 else '7c'
        _instance('lounge.podium.'+lcd,u,v,lambda:_gate_post(lcd),89,n)
        _block(u,v,1.84 if b else .963,1.84 if a else .963)
        off = 1.45*side
        p = (x+a*4.32+off*b,y+b*4.32-off*a)
        q = (x+a*8.12+off*b,y+b*8.12-off*a)
        _barrier(p,q)
    if key=='east':
        _panel(x-4.156, y+.261, 2.273, 1.67, .631, n, 'lit_bus')
        _panel(x+3.582, y+.261, 2.267, 1.746, .579, n, 'lit_peach')


def _gates():
    _batch('lounge.portals',139)
    for p in ((462,-1027,XP,'west'),(519,-1063,YP,'north'),(583,-1063,YP,'east')):
        _gate(*p)
    _hanging(503,-1043.226,3.181,6.31,1.018,YP,'way_fork')
    _hanging(581,-1010.18,3.211,4.198,1.054,YN,'way_inspect')
    # Leave the long cross aisle y=-1047, the return x=471 to 80–83 and both
    # right-angle approaches to the apron unobstructed.
    for i,(x,y) in enumerate(((477,-1052),(483,-1052),(489,-1052),
                              (477,-1042.41),(483,-1042.4),(489,-1042.41),
                              (495,-1042.42),(477,-1035.2),(477,-1020.59),
                              (477,-1014.75),(477,-1008.83))):
        color = ('AD695C','8B5654','AB7563')[i%3]
        _instance('lounge.cushion'+str(i%3),x,y,lambda:_ottoman(color),81)
        _block(x,y,2.474,1.975)
    for x in (528.12,535.03,541.94,548.85,555.76,562.67,569.58,576.49):
        for y in (-1058.45,-1054.13,-1040.71,-1036.54):
            if x>573 and y>-1041:
                continue
            for s in (-1,1):
                bench(x,y+s*.385,(0,s),6,'gray')
    for x,y in ((529,-1050.74),(546,-1050.74),(565,-1050.74),
                (500,-1051.31),(506,-1051.31),(566,-1024.21),(477,-1002.25)):
        _instance('lounge.charging',x,y,_power,84)
        _block(x,y,3.868,.681)
    for x in (552.,558.5,565.,571.32):
        bench(x,-1029.28,YN,5)
        bench(x,-1028.55,YP,5)
    for y in (-1010,-1017,-1033):
        bench(481.06,y,XN,6)


def build():
    """Populate the international areas inside t2.py's walkable shell."""
    _ceiling()
    _lobby()
    t2_lobby_services.build()
    _screening()
    _sales()
    _stores()
    _gates()
