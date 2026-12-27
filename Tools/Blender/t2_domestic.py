"""KIX T2 domestic departures, 13 August 2026, metres.

Registration: control.T2_HALLS and the annex footprint in References/05_Site/
01_Osaka_KIX_FY2024.pdf (site context only). +X looks from the kerb to the
garden. Facing that way, the 96–99 branch is on the left (+Y). This building
is separate from T1, with no trains, jetways or T1 flight records.

* https://www.flypeach.com/lm/ai/airports/airportguide_domestic/kix
  check-in, tag, drop, security order. The domestic public doors and routes are
  also visible on https://visit.jorudan.co.jp/kix/Access?lng=1 (before works).
* https://www.kansai-airports.co.jp/fly-high/j-260728-07-kixrenovation/
  and https://www.kansai-airports.co.jp/news/j-260303-pressrelease-t2open/
  confirm ten bag drops, three 20 m-class lanes and the enlarged common lounge.
* https://airline.ikaros.jp/news/53840/ images 01–04 and
  https://www.aviationwire.jp/archives/341164 images ko0010–0022, 1 April.
  Six staffed positions, hanging round numbers, rose kiosks, separate monochrome
  tag printers on scales, grey trays and paired belt openings. 7–16 inferred
  from the 6 above the last LCD, 8–15 visible on the drop bank and total of 10.
* https://travel.watch.impress.co.jp/docs/news/2097942.html photographs
  01, 04–11 (roller fan, scanner, gates), 20–29 (first two eateries and shop),
  30–36 (garden windows, sofa, outboard sockets, benches and massage chairs).
  https://prtimes.jp/main/html/rd/p/000000418.000045236.html dates the other
  two counters to 15 October. The timber closure stays in place for August.

The guides are schematic. Lease lines, fixture spacing, garden depth, queue
turns, colour matching and unpictured returns are fitted to the shared shell.
Only public-facing passenger fittings are represented. Security equipment is
scenic. There is no operating simulation or invented gate/flight assignment.
"""
from math import cos, sin, pi, hypot

import kit

F = -18.60
SOFFIT = 7.17  # Shared T2 shell underside, below the original 7.8 m high point.
W, E, N, S = (-1, 0), (1, 0), (0, -1), (0, 1)
WHITE = 'E9E6DE'
SHELL = 'DCDDD8'
ALU = 'metal:B1B5B5'
BRUSH = 'metal:828685'
DARK = '2B2A2E'
WOOD = '694E42'
PINK = 'DF6087'
WARM = 'light:FFF0D5'
NEUTRAL = 'light:F7F9F5'
BLUE = '163D6A'


def _batch(key, far=128):
    kit.batch('t2.dom.' + key, far)


def _b(x, y, z, w, d, h, material, angle=0):
    # All heights in this file are from the level walking surface.
    kit.box((x, y, F+z), (w, d, h), material, angle,
            caps=(z > h*.5+1.e-5, True))


def _block(x, y, w, d):
    kit.block(x-w*.5, y-d*.5, x+w*.5, y+d*.5, F)


def _wall(x, y, w, d, h=4.08, material=WHITE):
    _b(x, y, h/2, w, d, h, material)
    _block(x, y, w, d)


def _tube(a, b, r, material, sides=8, caps=(True, True)):
    kit.tube((*a[:2], F+a[2]), (*b[:2], F+b[2]), r, material, sides, caps=caps)


def _suspend(x, y, low, w, d, material):
    _b(x,y,(SOFFIT+low)/2,w,d,SOFFIT-low,material)


def _beam(a, b, w, h, material):
    kit.beam((*a[:2], F+a[2]), (*b[:2], F+b[2]), w, h, material)


def _face(points, mat, uv=False):
    if uv:
        kit.cur.uv[len(kit.cur.f)] = [(0,0),(1,0),(1,1),(0,1)]
    kit.quad(*[(x,y,z+F) for x,y,z in points], mat)


def _name(key):
    finish, item = key.split('_', 1)
    return 't2_' + finish + '_dom_' + item


def _label(x, y, z, w, h, key, n=W):
    kit.sign((x, y, F+z), w, h, n, _name(key))


def _board(x, y, z, w, h, key, n=W, depth=.072, edge=.017, back=None):
    kit.lightbox((x,y,F+z),w,h,n,_name(key),_name(back) if back else None,depth,edge)


def _copies(name, locations, draw, far=75, size=None):
    # Native positions and local detail origins stay independent of collision.
    # A coarse shell must always outlive its optional near-field hardware.
    key = 't2.dom.' + name
    previous = kit.cur
    if key not in kit._meshes:
        kit.prototype(key)
        draw()
        kit.cur = previous
    for x, y in locations:
        kit.duplicate(key, (x, y, 0), far)
        if size:
            _block(x, y, *size)


def _bench(x, y, front, count, tone):
    from t2_seating import bench
    old = kit.cur
    bench(x, y, facing=front, count=count, tone=tone, z=F)
    kit.cur = old


def _rim(w, d, r, segments=2):
    for i, (sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(segments+1):
            a = (i+j/segments)*pi*.5
            yield sx*(w*.5-r)+r*cos(a), sy*(d*.5-r)+r*sin(a)


def _extrude(points, vector, mat, end=True):
    count = len(points)
    points = [(x,y,z+F) for x,y,z in points]
    faces = [(i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)]
    if end:
        faces.extend([tuple(reversed(range(count))), tuple(range(count,count*2))])
    kit.cur.add(points+[kit.add(p,vector) for p in points], faces, mat)


def _rounded(x, y, z, w, d, h, r, mat, segments=2):
    _extrude([(x+u,y+v,z-h*.5) for u,v in _rim(w,d,r,segments)], (0,0,h), mat)


def _terminal(x, y, z, w, h, tilt, material, key, margin=.047, depth=.095):
    """Rose or bronze bevel, reveal, inclined glass and independent front image."""
    a,b = cos(tilt),sin(tilt)
    def p(u,v,t):
        return x+b*v-a*t, y-u, z+a*v+b*t
    ring = [p(u,v,-depth) for u,v in _rim(w,h,.034,3)]
    _extrude(ring,(-a*depth,0,b*depth),material)
    for m, t, mat in ((margin-.014,.003,'282029'),(margin,.006,'sign:'+_name(key))):
        _face([p(i*(w/2-m),j*(h/2-m),t) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
              mat, t>.005)


def _stanchion():
    _tube((0,0,0),(0,0,.026),.15,'3B3939',10,(False,True))
    _tube((0,0,.026),(0,0,.933),.025,BRUSH,7,(False,False))
    _tube((0,0,.831),(0,0,.972),.041,DARK,8)


def _queue(x1,y1,x2,y2,ink=PINK):
    """Keep collisions on the physical ribbon edge. Leave the entry turns open."""
    length = hypot(x2-x1,y2-y1)
    count = max(1,round(length/1.85))
    for j in range(count+1):
        x,y = x1+(x2-x1)*j/count, y1+(y2-y1)*j/count
        _copies('stanchion',[(x,y)],_stanchion,70,(.275,.275))
    _beam((x1,y1,.887),(x2,y2,.887),.012,.057,ink)
    _block((x1+x2)/2,(y1+y2)/2,abs(x2-x1)+.016,abs(y2-y1)+.016)
    if ink==PINK:
        # Screen-printed belt webbing in ko0022. Centre each short repeat
        # between its two posts rather than running letters through the caps.
        for i in range(4*count):
            t=(i+.5)/(4*count)
            x,y=x1+(x2-x1)*t,y1+(y2-y1)*t
            for sign in ((W,E) if x1==x2 else (S,N)):
                _label(x+sign[0]*.008,y+sign[1]*.008,.887,.173,.051,'film_tape',sign)


def _kiosk(variant):
    _b(0,0,.047,.531,.43,.094,'4D403A')
    _b(0,0,.555,.574,.46,.928,WOOD)
    _b(0,0,1.028,.577,.463,.018,'876458')
    _label(-.292,0,.555,.451,.921,'film_wrap'+str(variant))
    _b(.16,0,1.118,.18,.274,.163,WOOD)
    _terminal(.065,0,1.285,.458,.338,.56,'EC6B95','lcd_check',.056,.108)
    # Boarding pass slot, recessed scan plate and metal service latch.
    _b(-.163,.101,1.039,.047,.131,.004,'211F24')
    _b(-.161,-.096,1.041,.103,.133,.008,'DFE3DA')
    _b(-.161,-.096,1.047,.074,.109,.004,'BACAC6')
    _tube((-.293,-.186,.973),(-.298,-.186,.973),.009,BRUSH)


def _tag_machine():
    _b(0,.368,.011,.49,1.088,.022,BRUSH)
    _b(0,0,.556,.314,.306,1.068,'202426')
    # Printer head stops just below the inclined screen's lower bevel.
    _b(-.04,0,1.035,.391,.311,.088,'12131A')
    _b(-.238,0,1.045,.014,.191,.014,'BA404E')
    _terminal(-.14,0,1.31,.343,.47,.30,'D9DDDB','lcd_tag',.045,.145)
    _b(.049,0,1.268,.222,.308,.386,DARK)
    _b(-.212,0,.944,.032,.268,.076,'11161A')
    _b(-.229,0,.964,.019,.137,.011,'8C3942')
    for s in (-1,1):
        _b(-.179,s*.149,.991,.093,.018,.186,ALU)
        _beam((-.206,s*.155,1.072),(-.084,s*.155,1.528),.025,.047,WHITE)
    _b(-.004,.531,.074,.463,.733,.104,ALU)
    _b(-.004,.531,.128,.437,.63,.004,'4F504E')
    for y in (.198,.864):
        _b(-.004,y,.161,.459,.061,.074,'metal:A2A5A4')


def _pylon(k):
    _rounded(0,0,.042,.374,.642,.054,.132,'37363A')
    _rounded(0,0,1.408,.164,.498,2.68,.062,'282429')
    _label(-.087,0,1.41,.458,2.655,'panel_step'+str(k))
    for dx in (-.115,.115):
        for dy in (-.186,.186):
            _tube((dx,dy-.015,.024),(dx,dy+.015,.024),.024,DARK,6)


def _belt(y):
    _b(.23,y,.103,2.365,.878,.206,ALU)
    _b(.23,y,.211,2.326,.81,.01,'878B8C')
    for side in (-1,1):
        _b(.21,y+side*.422,.227,2.33,.027,.061,BRUSH)
    _b(-.946,y,.116,.028,.821,.146,'metal:BAC1C1')


def _clerk():
    # Two seated positions flank a shared scale return.
    _belt(0)
    for side in (-1,1):
        y = side*.934
        _b(-.554,y,.061,.872,.922,.122,ALU)
        _b(-.546,y,.616,.842,.877,.988,WOOD)
        _b(-.541,y,1.125,.887,.908,.032,'C1B6AE')
        _b(-1.051,y,.787,.179,.882,.036,'907360')
        for dy in (-.443,.443):
            _b(-.973,y+dy,.609,.029,.017,.965,BRUSH)
        _b(-.414,y,1.237,.044,.051,.201,DARK)
        _b(-.442,y,1.361,.05,.371,.228,'24282B')
        _b(-.47,y,1.36,.009,.133,.035,'46494A')
        _b(-.785,y-.327*side,1.171,.13,.092,.061,'403D45')
        _b(-.785,y-.327*side,1.204,.077,.061,.005,'52676C')
        _b(-.131,y,1.195,.023,.035,.129,BRUSH)
        _b(-.099,y,1.266,.237,.337,.024,'B6ADA1')
        _b(-.673,y+.28*side,1.148,.093,.161,.018,'D8CDBE')
        _b(-.665,y+.28*side,1.242,.018,.128,.171,'EADAD4')
        _label(-.679,y+.28*side,1.242,.12,.16,'print_desk')


def _bag_pair():
    # Each passenger sees two belts side by side and a reader on each side.
    for side in (-1,1):
        _belt(.444*side)
        y = side*1.176
        _b(.247,y,.0855,2.056,.55,.171,BRUSH)
        _b(.238,y,.585,2.056,.514,.828,WOOD)
        _b(.231,y,1.009,2.093,.539,.024,'9B8274')
        _b(-.998,y,.039,.397,.372,.078,'503D36')
        _b(-.996,y,.583,.365,.354,1.088,'634A43')
        _b(-1.178,y,.364,.016,.313,.402,'756057')
        _b(-1.185,y,.963,.022,.228,.014,DARK)
        _b(-.993,y,1.126,.365,.361,.02,'AEA39A')
        _terminal(-1.206,y,1.316,.469,.441,.323,'715650','lcd_drop',.052,.117)
        _b(-1.133,y,1.527,.085,.198,.034,'313234')
        _b(-1.142,y,1.552,.078,.16,.022,'light:7CDBA2')
        _b(-1.185,y,.483,.016,.294,.009,'493535')
        _tube((-1.191,y,.451),(-1.198,y,.451),.013,ALU)
        _b(-.744,y-.223*side,.959,.116,.053,.128,'DEAB32')
        _b(-.742,y-.261*side,.959,.048,.031,.054,'AB2D27')
        _b(.84,y-.269*side,.587,.068,.032,.642,ALU)
        _b(.84,y-.307*side,.827,.113,.067,.074,'242935')
        _b(.832,y-.344*side,.83,.036,.007,.026,'548DC7')
        _b(-.31,y-.263*side,.648,1.051,.015,.702,'544641')
        for k in range(3):
            _b(-.414,y+.258*side,.866-.047*k,.279,.009,.013,'453431')
        _b(-1.104,y-.181*side,.892,.085,.034,.093,'D8A83F')
        _tube((-1.104,y-.179*side,.893),(-1.104,y-.227*side,.893),.032,'C13224')


def _baggage_return(desks,drops):
    # ko0017/20 show a low rail at the rear, a dark return in the peach wall
    # and an uninterrupted bright cove. Hidden routing is a scenic estimate.
    _b(788.469,-942.5,.092,1.438,34.137,.184,BRUSH)
    _b(788.467,-942.5,.198,1.441,34.097,.033,'5C6060')
    _b(789.193,-942.5,.343,.045,34.126,.282,'9B9D9A')
    _b(789.2,-942.5,.495,.057,34.113,.026,ALU)
    _b(789.979,-948.086,.586,.068,2.066,1.172,'48413F')
    _b(789.933,-948.086,.618,.034,1.906,.997,'242528')
    for j in range(11):
        _b(789.911,-948.922+.167*j,.613,.017,.036,.984,'313337')
    _b(789.563,-948.086,.125,.774,1.912,.193,'575858')
    for k,(_,y) in enumerate(desks+drops):
        if k<3:
            _b(787.644,y,.104,.385,.871,.208,ALU)
            _b(787.658,y,.212,.343,.82,.009,'797E7F')
        # Small service panels between the paired units. Leave the wall and
        # belt visible above them. The apron-facing side is not accessible.
        if k==len(desks+drops)-1:
            continue
        nxt=(desks+drops)[k+1][1]
        v=(nxt+y)/2
        width=y-nxt-(2.731 if k<3 else 2.824)
        _b(786.46,v,.082,.627,width,.164,BRUSH)
        _b(786.46,v,.497,.576,width-.038,.676,'655145')
        _b(786.46,v,.848,.631,width-.021,.028,'998D85')
        if k in (1,4):
            _b(785.914,v,1.718,.346,.297,3.436,SHELL)
            _b(785.918,v,.096,.367,.319,.192,ALU)
    for j in range(13):
        y=-926.273-2.491*j
        _tube((784.269,y,3.68),(789.411,y-2.44,3.68),.018,ALU,6)
        _tube((784.269,y-2.44,3.651),(789.411,y,3.651),.018,ALU,6)


def _tub(x, y, z, w, d, h, mat):
    """Stackable bin with flared sides, a rolled lip and a recessed inside."""
    def rim(inset, level):
        return [(x+u,y+v,F+z+level) for u,v in _rim(w-2*inset,d-2*inset,.028,1)]
    rings = [rim(.032,0),rim(0,h-.016),rim(0,h),rim(.014,h),rim(.044,.009)]
    for a,b,m in zip(rings,rings[1:],(mat,'96948F','AAA9A2','656460')):
        kit.cur.add(a+b,[(i,(i+1)%8,8+(i+1)%8,i+8) for i in range(8)],m)
    kit.cur.add(rings[-1],[tuple(range(8))],'777571')


def _trolley():
    for a in (-.308,.308):
        for b in (-.371,.371):
            _tube((a,b-.022,.045),(a,b+.022,.045),.045,DARK,7)
            _b(a,b,.17,.025,.026,.229,BRUSH)
        _b(a,0,.149,.031,.748,.022,ALU)
    _b(0,0,.287,.731,.854,.036,BRUSH)
    _b(0,0,.309,.71,.839,.011,'D6D4CA')
    _rounded(0,0,.572,.576,.752,.522,.031,'4E5557',1)
    # On each nested tray the front edge turns down at the handle.
    for i in range(10):
        z=.464+i*.048
        _rounded(.098,0,z,.422,.794,.023,.038,'7D898D',1)
        for s in (-1,1):
            _beam((-.112,.375*s,z),(-.204,.375*s,z-.102),.043,.025,'7D898D')
        _rounded(-.245,0,z-.102,.134,.793,.024,.043,'7D898D',1)
    _b(.086,0,.912,.371,.701,.039,'777F7F')
    _b(.262,0,.969,.026,.747,.143,'727D7D')
    for side in (-1,1):
        _b(.094,.364*side,.959,.368,.029,.108,'7F8A89')
    for sx in (-1,1):
        for sy in (-1,1):
            _b(sx*.395,sy*.386,.002,.034,.138,.004,'4B4A49')
            _b(sx*.342,sy*.445,.002,.137,.024,.004,'4B4A49')


def _checkin():
    _batch('fascia')
    # Front of counters x=785, header x=784. A continuous soffit and rear
    # wall make the check-in recess, with dark insert just over the six desks.
    _wall(790.08,-942.5,.16,35.,material='E5CEC0')
    _b(787.,-942.5,3.964,5.91,34.99,.226,SHELL)
    _b(784.087,-942.5,3.103,.222,35.,.924,'2C2930')
    _b(784.081,-942.5,2.616,.233,35.,.049,PINK)
    _b(784.096,-942.5,3.831,.245,35.,.532,'ECE4DF')
    _b(789.755,-942.5,3.603,.438,34.91,.406,'DED4CC')
    _b(789.795,-942.5,.095,.352,34.928,.19,ALU)
    for y in (-925.121,-959.879):
        _wall(787.,y,6.,.238)
    # The blocked footprint follows the secured belt line, not the counters'
    # overhanging identification strip.
    kit.block(785.011,-959.78,789.99,-925.22,F)
    for y in (-931.72,-948.2):
        _label(783.967,y,3.825,1.515,.465,'panel_logo')
    for y in (-942.77,-953.38):
        _label(783.968,y,3.099,4.912,.804,'panel_baggage')
    for j in range(14):
        y = -926.27 - 2.491*j
        _b(787.016,y,3.707,5.614,.075,.267,WHITE)
    desks = [(786.162,-927.733-3.753*j) for j in range(3)]
    drops = [(786.34,-938.869-4.508*j) for j in range(5)]
    _copies('clerk',desks,_clerk,90)
    _copies('drops',drops,_bag_pair,90)
    _copies('trays',[(782.286,y) for _,y in drops],_trolley,62,(.731,.854))
    _baggage_return(desks,drops)
    for i,(x,y) in enumerate(desks+drops):
        for j,side in enumerate((1,-1)):
            pos = y+side*(.934 if i<3 else 1.176)
            k = i*2+j+1
            if i<3:
                _board(783.922,pos,3.109,1.352,.781,'lcd_peach',depth=.085)
            _tube((784.066,pos,2.598),(784.066,pos,2.408),.008,SHELL,6)
            _tube((784.048,pos,2.326),(784.084,pos,2.326),.112,'C99C90',16)
            _tube((784.042,pos,2.326),(784.049,pos,2.326),.105,'F7F6F0',16)
            _label(784.038,pos,2.326,.146,.146,'panel_disc'+str(k))
    _batch('steps',100)
    desks = [(765.50,-930.84-j*1.177) for j in range(8)]
    printers = [(771.42,-944.95-j*1.648) for j in range(8)]
    for v in (0,1):
        _copies('check'+str(v),desks[v::2],lambda: _kiosk(v),85,(.574,.46))
    _copies('tag',printers,_tag_machine,85)
    for x,y in printers:
        _block(x,y+.368,.49,1.088)
    for i,xy in enumerate(((765.50,-929.70),(771.42,-943.10),(777.05,-958.88)),1):
        _copies('step'+str(i),[xy],lambda: _pylon(i),118,(.374,.642))
    _b(770.83,-941.982,.047,.377,.519,.094,BRUSH)
    _b(770.844,-941.982,.617,.059,.057,1.104,DARK)
    _board(770.825,-941.982,1.474,.426,.904,'lcd_allow')
    _block(770.83,-941.982,.377,.519)
    _batch('ropes',88)
    for y,x1,x2 in ((-925.76,771.4,781.59),(-927.48,771.4,779.4),
                    (-929.2,773.4,781.59),(-931.,771.4,779.4),
                    (-932.8,773.4,781.59),(-934.6,771.4,779.4),(-936.4,771.4,781.59)):
        _queue(x1,y,x2,y,DARK)
    for x,y1,y2 in ((767.,-930.15,-939.4),(774.08,-944.36,-958.734)):
        _queue(x,y1,x,y2)
    for y in (-937.76,-941.61,-959.2):
        _queue(777.54,y,781.106,y)


def _fan_ring(low, high, inner, outer, material, sides=12):
    """Half-turn at the infeed of a 20 m lane. Leave the return aperture open."""
    old = None
    for i in range(sides+1):
        theta = pi*(.5+i/sides)
        ring = [(1.15+r*cos(theta), 2.11+r*sin(theta), F+h)
                for r,h in ((outer,low),(outer,high),(inner,high),(inner,low))]
        if old:
            kit.cur.add(old+ring, [(j,j+4,4+(j+1)%4,(j+1)%4) for j in range(4)], material)
        old = ring


def _lane():
    # Conveyors start at x=0.15 and end at 20.15 in local coordinates.
    _fan_ring(0.,.337,.198,1.,'DDDCD6')
    _fan_ring(.337,.591,.195,.733,'434446')
    _fan_ring(.546,.591,.707,.973,'light:43C556')
    _fan_ring(.591,.744,.178,1.0,BRUSH)
    _fan_ring(.744,.771,.179,.973,ALU)
    _fan_ring(.771,.844,.178,.232,DARK)
    _b(3.06,2.11,.169,3.82,1.996,.338,'DFDDD3')
    _b(3.06,2.334,.463,3.814,1.482,.256,'454648')
    _b(3.06,1.133,.567,3.82,.038,.049,'light:3FD35A')
    _b(3.06,1.106,.607,3.82,.028,.031,'26292D')
    _b(3.06,2.11,.666,3.826,1.991,.151,BRUSH)
    _b(3.06,1.553,.756,3.82,.88,.032,ALU)
    _b(3.06,2.55,.757,3.81,1.103,.022,'36373A')
    for x in (1.57,2.537,3.504,4.471):
        _tub(x,1.51,.771,.719,.589,.161,'7F7F79')
        _tub(x,1.401,.338,.719,.535,.127,'707470')
        _b(x-.416,1.533,.898,.016,.759,.25,'glass:C5DFDD')
        _b(x-.416,1.155,.904,.023,.022,.258,'6F7576')
        _b(x-.416,1.53,1.019,.024,.771,.019,'969F9F')
        _b(x-.416,1.192,.751,.065,.112,.049,ALU)
    _tub(.665,2.124,.771,.58,.739,.16,'848480')
    _b(3.058,3.068,.844,3.813,.066,.151,'191E23')
    # In-line CT housing with blue surround, curtain, side hatches and
    # one service console. Functional internals are not depicted.
    _b(5.57,2.526,.378,1.2,1.098,.756,'474B4B')
    _b(5.575,2.526,.771,1.194,.989,.039,'202328')
    _b(7.604,2.407,.804,2.875,1.424,1.608,'BFC3C1')
    _b(7.604,2.407,1.636,2.83,1.406,.061,'D5D6D0')
    for side in (-1,1):
        x = 7.604+side*1.516
        _b(x,2.553,.936,.251,1.14,1.013,'244D77')
        _b(x+side*.137,2.553,1.019,.055,.854,.609,'24292F')
        _b(x+side*.174,2.553,.719,.105,.929,.075,'20282D')
        for j in range(8):
            _b(x+side*.177,2.195+j*.102,1.042,.027,.095,.517,'343438' if j%2 else '2C3031')
        for j in (-1,1):
            _b(x+side*.143,2.553+j*.498,1.37,.107,.066,.045,'BC3840')
    for i in range(2):
        _b(6.957+i*1.291,1.68,.82,.997,.032,1.271,'D5D4CE')
        _b(7.323+i*1.291,1.65,.86,.042,.039,.165,'3D4042')
        for j in range(5):
            _b(6.891+i*1.291,1.661,.311+.032*j,.411,.01,.011,'777B79')
    for x in (6.182,9.04):
        _b(x,2.547,1.473,.248,1.071,.06,'304861')
        _b(x,2.022,1.468,.13,.106,.042,'D15A46')
        _b(x,3.057,1.468,.13,.106,.042,'D15A46')
    _b(14.689,2.43,.384,10.903,1.288,.693,'DFDFD9')
    _b(14.689,2.43,.748,10.911,1.308,.045,'303132')
    _b(14.691,2.475,.781,10.899,1.087,.023,'484C51')
    for y in (1.81,3.046):
        _b(14.68,y,.837,10.91,.056,.161,BRUSH)
    for x in (11.41,14.23,18.78):
        _tub(x,2.46,.839,.693,.586,.159,'85847E')
        _b(x,2.45,.815,.732,1.088,.045,'585D64')
    for x in (10.419,13.55,16.72,19.84):
        _b(x,2.423,.022,.51,1.18,.044,DARK)

    # Walkable detector arch. 1.40 m clear between jambs and 2.25 m under rail.
    for side in (-1,1):
        y = side*.776
        _b(7.68,y,.038,.807,.191,.076,BRUSH)
        _b(7.68,y,1.164,.712,.147,2.176,'B5BCBC')
        _b(7.307,y,1.165,.036,.109,2.165,'8D969C')
        _b(7.283,y,1.871,.015,.072,.062,'light:4CDA84')
        _b(7.684,y,2.316,.709,.144,.13,'AFB6B6')
    _b(7.681,0,2.333,.704,1.421,.157,'BFC6C4')
    _b(7.321,0,2.332,.021,.324,.076,'D6D8CF')
    _b(6.483,-1.261,.045,.493,.824,.09,'28282B')
    _b(6.489,-1.261,.764,.139,.32,1.363,DARK)
    _board(6.437,-1.261,1.26,.666,1.156,'lcd_scanner',depth=.104,edge=.021)
    for x in (9.953,13.15):
        _b(x,1.194,.428,.926,.928,.856,WHITE)
        _b(x,1.194,.878,.964,.954,.044,ALU)
        _b(x,1.261,1.03,.074,.105,.264,DARK)
        _b(x,1.295,1.244,.101,.514,.31,DARK)
        _b(x-.066,1.294,1.251,.04,.22,.058,'4A4D52')
        _b(x+.245,1.286,.913,.208,.384,.024,'4B5054')


def _rollers():
    for i in range(29):
        x = 1.245+i*.129
        _tube((x,2.009,.795),(x,3.012,.795),.052,ALU,7,(False,False))
    for j in range(10):
        a = .5*pi+(j+.47)*pi*.1
        def at(r):
            return (1.15+cos(a)*r,2.11+sin(a)*r,.789)
        if j<3 or j>6:
            _tube(at(.257),at(.914),.043,ALU,7,(False,False))
    for x in (10.5,13.437,16.02,19.379):
        for i in range(9):
            _tube((x+i*.078,1.932,.806),(x+i*.078,3.011,.806),.031,BRUSH,6,(False,False))
    for x in (7.47,7.807):
        for side in (-1,1):
            _b(x,.773*side,.097,.024,.165,.039,'6A7376')


def _security():
    _batch('screening')
    # Low soffit over the access gate. Two full-size jambs and a glass side
    # panel flank the bank of five reader channels.
    _b(789.982,-910.5,3.863,3.746,20.984,.433,SHELL)
    _b(788.103,-910.5,3.538,.209,20.96,.719,'E9E8DE')
    _board(787.926,-910.5,3.563,5.331,.61,'way_security',depth=.16)
    for side in (-1,1):
        _wall(790.114,-910.5+side*8.798,.232,3.404)
        _wall(790.103,-910.5+side*3.318,.217,.282)
        y = -910.5+side*5.274
        _b(790.091,y,1.631,.042,3.619,3.262,'glass:C7E3E0')
        _b(790.096,y,.07,.074,3.62,.14,BRUSH)
        _block(790.09,y,.081,3.62)
    for j in range(6):
        y = -910.5+(j-2.5)*1.233
        _b(788.589,y,.054,1.655,.189,.108,BRUSH)
        _b(788.59,y,1.033,1.65,.176,.076,'34373B')
        _b(788.59,y,.543,1.219,.042,.887,'glass:C5DFDC')
        for x in (787.863,789.318):
            _b(x,y,.542,.211,.17,.892,ALU)
            _b(x,y,.987,.219,.177,.061,'343839')
        _b(788.07,y,1.092,.159,.117,.044,'DCDCDC')
        _b(788.068,y,1.115,.105,.081,.006,'40536D')
        _b(787.749,y,.886,.018,.11,.094,'light:1D70D9')
        _label(787.734,y,.886,.109,.092,'lit_arrow')
        _block(788.58,y,1.684,.188)
    for y in (-914.595,-906.405):
        _queue(781.186,y,788.49,y,DARK)
        _queue(790.631,y,793.047,y,'505154')
    # Each lane is one prototype. The stainless rollers are a separate near
    # instance. Use the physical fan and cabinet outline for walk collision.
    origins = [(794.,y) for y in (-917.05,-910.50,-903.95)]
    _copies('lane',origins,_lane,96)
    _copies('lane.near',origins,_rollers,23)
    for x,y in origins:
        for a,b,c,d in ((.15,1.66,.71,2.56),(.365,1.391,1.15,2.829),
                        (.669,1.11,4.966,3.115),(4.96,1.976,5.966,3.08),
                        (5.94,1.648,9.26,3.125),(9.22,1.78,20.15,3.081),
                        (7.278,-.877,8.082,-.682),(7.278,.682,8.082,.877),
                        (6.234,-1.682,6.788,-.812),(9.456,.718,10.438,1.68),
                        (12.649,.718,13.652,1.68)):
            kit.block(x+a,y+b,x+c,y+d,F)
    for side in (-1,1):
        y = -910.5+side*10.398
        _wall(803.,y,25.987,.203)
        _b(803.,y-side*.119,.104,25.83,.037,.208,BRUSH)


def _chair(x,y,front,paint,frame,high=False):
    # Folded, curved seat back and four splayed legs. front points at table.
    ex,ey=front
    h=.716 if high else .447
    def p(u,v,z):
        return x+u*ey+v*ex, y-u*ex+v*ey, z
    for side in (-1,1):
        for fore in (-1,1):
            _tube(p(.196*side,.197*fore,.003),p(.149*side,.115*fore,h-.009),
                  .012,frame,6)
        _tube(p(.149*side,-.117,h-.02),p(.152*side,-.197,h+.242),.012,frame,6)
    _rounded(x,y,h,.423,.418,.041,.093,paint)
    # Overlap the top and bottom skins at the inside radius, with closed ends.
    old = None
    for j in range(7):
        a=(j-3)*.252
        rim = []
        for r,z in ((.355,h+.112),(.355,h+.376),(.329,h+.376),(.329,h+.112)):
            rim.append(p(r*sin(a),.114-r*cos(a),z-.014*abs(j)**2/9))
        if old:
            for k in range(4):
                _face([old[k],rim[k],rim[(k+1)%4],old[(k+1)%4]],paint)
        else:
            _face(rim[::-1],paint)
        old = rim
    _face(old,paint)
    if high:
        _tube(p(-.177,.164,.238),p(.177,.164,.238),.012,frame,6)


def _table(wood=False):
    finish,paint,frame = ('AD764A','A67751','895F39') if wood else ('605C58','4B4B4B','metal:535658')
    _rounded(0,0,.735,.848,.85,.042,.028,finish)
    _b(0,0,.374,.078,.078,.709,frame)
    for n in (W,E,N,S):
        x,y=n
        _beam((0,0,.046),(.394*x,.394*y,.036),.048,.043,frame)
        _b(.371*x,.371*y,.013,.034,.034,.026,'383A3B')
        _chair(-.607*x,-.607*y,n,paint,frame)


def _outlet(x, y, z):
    # Five outlets, Type-A/Type-C and indicator on the table-edge power unit.
    _b(x,y,z+.036,.111,.218,.072,'DCDAD2')
    for j in (-1,0,1):
        for s in (-1,1):
            _b(x+.01,y+j*.058+s*.008,z+.074,.018,.005,.004,DARK)
            if j:
                _b(x-.057,y+j*.044+s*.008,z+.034,.004,.004,.014,DARK)
    for j in (0,1):
        _b(x-.058,y-.077,z+.026+.023*j,.006,.019,.006,'292928')
    _b(x-.058,y-.088,z+.058,.006,.005,.005,'light:8EBA59')


def _power():
    _b(0,0,.513,.174,.164,1.026,'E2DED4')
    _b(0,0,1.041,.179,.168,.031,'light:DBF5F9')
    _b(0,0,1.073,.171,.16,.033,'E7E4DC')
    _label(-.092,0,.778,.11,.367,'panel_power')
    _label(.092,0,.778,.11,.367,'panel_power',E)
    _b(0,0,.028,.254,.238,.056,BRUSH)


def _rail_table():
    _rounded(0,0,.756,.693,5.416,.059,.062,'C7A581')
    for y in (-2.438,0,2.438):
        for x in (-.213,.213):
            _tube((x,y,0),(x,y,.73),.029,BRUSH,7,(False,False))
        _b(0,y,.052,.484,.063,.045,BRUSH)
    for i in range(6):
        y=(i-2.5)*.885
        _chair(-.526,y,E,'D8CDC0',ALU)
        _outlet(.21,y+.152,.786)


def _island_table():
    _rounded(0,0,1.032,1.045,4.926,.064,.138,'BE9161')
    for y in (-2.272,2.272):
        for x in (-.393,.393):
            _b(x,y,.51,.042,.047,1.02,ALU)
        _b(0,y,.035,.825,.046,.061,ALU)
    for side in (-1,1):
        for y in (-1.72,-.55,.55,1.72):
            _chair(.726*side,y,(-side,0),'BCB1A7',BRUSH,True)
    for y in (-1.168,1.168):
        _outlet(0,y,1.065)
    _b(0,0,1.124,.217,.713,.118,'DDD8CC')
    for j in range(24):
        x,y=.034*sin(2.31*j),.265*cos(.971*j)
        a=j*2.399
        _face([(x,y,1.167),(x+.045*cos(a),y+.045*sin(a),1.181),
               (x+.154*cos(a+.52),y+.154*sin(a+.52),1.303+.04*sin(j)),
               (x+.086*cos(a+.88),y+.086*sin(a+.88),1.266)],
              ('leaf:61794C','leaf:425F43','leaf:637C43')[j%3])


def _sofa():
    # Low modular seat, differing back cushions arranged around a common strip.
    for j,depth in enumerate((.92,1.13,.892,1.121)):
        y=(j-1.5)*1.02
        x=(depth-1.)*.5
        mat=('725C4E','806855','675347','705B4B')[j]
        for side in (-1,1):
            for end in (-1,1):
                u=x+side*(depth*.5-.082)
                _tube((u,y+end*.414,0),(u,y+end*.414,.238),.016,ALU,6,(False,False))
        _rounded(x,y,.324,depth,1.003,.235,.12,mat,3)
        if j!=2:
            _rounded(x+.193*(-1 if j==1 else 1),y,.642,.268,.946,.404,.12,mat,3)


def _massage():
    # Three ivory recliners with a low base and a raised head well. Section
    # varies along the shell to keep silhouette and side recesses legible.
    _rounded(0,0,.065,1.095,.877,.114,.059,'C3B8A3')
    for s in (-1,1):
        _b(0,.352*s,.018,.92,.066,.036,'584F4A')
        _beam((-.414,s*.277,.085),(.099,s*.277,.366),.104,.071,'9A9288')
        _beam((.359,s*.277,.085),(-.024,s*.277,.341),.104,.071,'A69A83')
    profile = [(-.921,.834,.895,.069),(-.879,.686,1.037,.289),(-.764,.474,1.157,.406),
               (-.55,.273,1.165,.476),(-.319,.216,1.027,.498),(.019,.252,.902,.486),
               (.32,.369,.818,.45),(.588,.54,.776,.378),(.751,.366,.673,.291),
               (.838,.298,.493,.256)]
    # Cubic Hermite interpolation along the moulding, shared rings so the
    # ivory moulding stays smooth. Keep a hard break at the textile insert.
    slices=[]
    for i in range(len(profile)-1):
        a,b,c,k=(profile[max(0,min(len(profile)-1,i+j))] for j in (-1,0,1,2))
        for t in (0.,1/3,2/3):
            slices.append(tuple(v+(w-v)*t*t*(3-2*t)+.5*t*(1-t)*((1-t)*(w-u)-t*(z-v))
                                for u,v,w,z in zip(a,b,c,k)))
    slices.append(profile[-1])
    ring=((-0.42,0.),(.42,0.),(.72,.041),(.903,.139),(.962,.25),(.995,.455),
          (1.,.713),(.976,.87),(.901,.973),(.804,1.),(.696,.984),(.602,.912),
          (.575,.742),(.48,.652),(0.,.628),(-.48,.652),(-.575,.742),(-.602,.912),
          (-.696,.984),(-.804,1.),(-.901,.973),(-.976,.87),(-1.,.713),
          (-.995,.455),(-.962,.25),(-.903,.139),(-.72,.041))
    n=len(ring)
    points=[(x,s*w,F+lo+(hi-lo)*h) for x,lo,hi,w in slices for s,h in ring]
    first=len(kit.cur.f)
    faces=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)
           for i in range(len(slices)-1) for j in range(n)]
    kit.cur.add(points,faces+[tuple(reversed(range(n))),tuple(range(len(points)-n,len(points)))],
                'D6CBB8',len(faces))
    for i in range(7,len(slices)-1):
        for j in range(11,17):
            kit.cur.m[first+i*n+j]='81746B' if j in (12,13,14,15) else 'A29589'
    # Grey inlay follows the rolled side, falling towards the controls at
    # the foot. Make each strip follow the actual cross sections in view 34.
    for side in (-1,1):
        rim=None
        for i,(x,bot,top,w) in enumerate(slices[6:-4]):
            f=.517+.122*sin(.325*i-1.23)
            span=.072 if i not in (0,len(slices)-11) else .006
            here=[(x,side*(w+.004),bot+(top-bot)*t) for t in (f-span,f+span)]
            if rim:
                band=rim+here[::-1]
                _face(band if side==1 else band[::-1],'A89F91')
            rim=here
        _tube((.219,side*.462,.542),(.219,side*.478,.542),.027,'C4B8A4')
        _tube((.218,side*.478,.542),(.218,side*.482,.542),.016,'D9CDBA')
    _rounded(-.563,0,.924,.291,.526,.114,.11,'948477',3)
    _b(.32,-.527,.018,.215,.108,.036,'202123')
    _b(.32,-.525,.47,.065,.057,.94,'343433')
    _b(.32,-.525,.87,.143,.167,.244,DARK)
    _label(.244,-.525,.876,.126,.162,'print_massage')
    _b(.356,-.526,.995,.054,.103,.014,'60615E')
    _b(.352,-.527,1.004,.023,.075,.008,'21201F')
    _b(.923,0,.035,.242,.622,.07,'4A4543')
    for side in (-1,1):
        _b(.923,side*.3,.087,.248,.023,.039,'323131')
        _b(.924+.11*side,0,.087,.023,.61,.039,'323131')


def _lounge():
    _batch('window')
    # There is only one walkable opening at y=-946. Visitors facing +X
    # see +Y to their left. Split the destinations only at the actual link.
    for y,key in ((-982.246,'gates_left'),(-946.,'gates'),(-910.884,'gates_right')):
        _board(839.401,y,3.296,4.473,.686,'panel_'+key,depth=.085,edge=.015)
        for side in (-1,1):
            _b(839.407,y+side*1.812,3.963,.032,.032,.661,ALU)
    _b(838.067,-932.494,4.38,3.841,124.814,.243,WHITE)
    _b(836.202,-932.49,4.581,.103,124.796,.231,'C4C5BD')
    for y in (-991.5,-976.,-960.,-944.,-928.,-912.,-896.,-880.,-873.):
        _suspend(837.965,y,4.494,.045,.046,ALU)
    window = [(839.265,y) for y in (-989,-980.8,-971.3,-962.9,-954.1,-937.4,-929,
                                     -909.5,-901.5,-893.5,-885.5,-877.5)]
    _copies('window.work',window,_rail_table,68)
    for x,y in window:
        _block(x,y,.693,5.416)
        for j in range(6):
            _block(x-.531,y+(j-2.5)*.885,.457,.43)
    _copies('window.recline',[(838.314,y) for y in (-922.73,-921.183,-919.636)],
            _massage,54,(1.996,1.094))
    _copies('window.sofas',[(829.987,-932.803),(827.006,-923.314),
                             (824.188,-930.893)],_sofa,74,(1.235,4.071))
    _copies('window.islands',[(833.472,-925.241),(833.472,-935.109),
                              (832.829,-915.57)],_island_table,66)
    for x,y in ((833.472,-925.241),(833.472,-935.109),(832.829,-915.57)):
        _block(x,y,1.045,4.926)
        for s in (-1,1):
            for v in (-1.72,-.55,.55,1.72):
                _block(x+s*.725,y+v,.47,.43)
    # Back-to-back benches. The short teal section shares the grey run's rail
    # line. Leave a separate walking strip on either side of the charging post.
    posts=[]
    for y in (-988.2,-983.7,-979.2,-974.7,-970.2,-965.7,-961.2,-956.7,-952.2,
              -904.5,-900.,-895.5,-891.,-886.5,-882.,-877.5,-873.):
        for x in (831.755,822.427):
            if x<830 and -971<y<-951:
                continue
            for s in (-1,1):
                _bench(x-.96,y+s*.394,(0,s),4,'gray')
                _bench(x+1.17,y+s*.394,(0,s),3,'teal')
            posts.append((x+2.321,y))
    _copies('window.power',posts,_power,41,(.254,.238))
    # The unoccupied space opposite the southern divestment area is dark
    # square café tables on the lighter floor, as in opening image 33.
    cafe=[(x,y) for y in (-899.75,-895.49,-891.23,-886.97,-882.71,-878.45)
          for x in (817.942,826.481)]
    _copies('window.square',cafe,_table,59)
    for x,y in cafe:
        _table_block(x,y)


def _table_block(x,y):
    # A seat can be approached from the corners. Avoid filling the whole bay
    # with one invisible rectangular collision.
    _block(x,y,.849,.85)
    for a,b in (E,W,N,S):
        _block(x+.61*a,y+.61*b,.475 if a else .43,.475 if b else .43)


def _lighting():
    # Contract with Tools/Cook/lights.py. Only real downlights and strip
    # fixtures join these batches. Screens and indicators remain separate.
    kit.batch('t2.lights.dom.checkin',109)
    _b(789.579,-942.5,3.381,.105,34.905,.071,WARM)
    for j in range(14):
        _b(787.12,-926.27-2.491*j,3.564,5.39,.045,.023,NEUTRAL)
    for j in range(6):
        _tube((789.528,-919.29+j*3.532,3.584),(789.528,-919.29+j*3.532,3.673),.119,NEUTRAL,10)
    kit.batch('t2.lights.dom.windows',103)
    for j in range(31):
        y=-993.336+4.035*j
        _tube((837.327,y,4.21),(837.327,y,4.269),.092,NEUTRAL,10)
    # The exposed ceiling beside the food court has warm diagonal fittings
    # against crossed pipes. Keep their direction staggered, as in view 30.
    _batch('cloud',95)
    for x in (817.373,820.723,824.073,827.423,830.773,834.123):
        _tube((x,-941.57,5.541),(x,-918.056,5.541),.155,'metal:73716B',9)
        for y in (-940.412,-933.422,-926.432,-919.442):
            _suspend(x,y,5.472,.054,.054,BRUSH)
            _b(x,y,5.323,.426,.349,.267,'817E77')
            _b(x,y,5.166,.471,.369,.053,'403E39')
    for y in (-940.306,-936.318,-932.33,-928.342,-924.354,-920.366):
        _b(825.632,y,5.89,19.331,.091,.123,BRUSH)
        _tube((816.111,y+.37,5.244),(835.206,y+.37,5.244),.039,ALU,7)
    kit.batch('t2.lights.dom.cloud',91)
    for i in range(5):
        for j in range(5):
            x,y=817.745+i*3.774,-939.747+j*4.507
            a=.54+.287*((i+3*j)%5)
            _b(x,y,4.693,2.953,.066,.074,'696259',a)
            _b(x,y,4.643,2.917,.054,.026,WARM,a)
            for s in (-1,1):
                _suspend(x+s*1.176*cos(a),y+s*1.176*sin(a),4.726,.011,.011,BRUSH)


def _ceiling(x, y, w, d, z=4.15):
    _b(x,y,z,w,d-.018,.176,SHELL)
    _b(x+w*.5-.055,y,z+.209,.115,d-.021,.374,'CBC9C1')


def _strip():
    """Close the equipment core at floor level and over the counter recess."""
    _batch('core',205)
    # The arriving passengers' own four walls are built by t2_arrivals.
    _wall(795.,-870.13,89.995,.26,SOFFIT,'D3D4CF')
    kit.block(750.,-870.26,840.,-828.,F)
    for y,d in ((-977.5,35.),(-923.,4.),(-885.131,29.738)):
        _wall(790.08,y,.16,d)
    for y,d in ((-958.,73.99),(-885.131,29.721)):
        _ceiling(803.,y,25.988,d)
    # Back-of-house and sealed shop bays. Block the whole volume rather than
    # stranding valid patches of floor behind the walls.
    kit.block(790.,-995.,805.37,-921.,F)
    kit.block(790.,-900.,816.,-870.26,F)
    _wall(815.892,-885.132,.216,29.708)
    for y,d in ((-982.5,24.98),(-944.5,12.982)):
        _wall(815.895,y,.21,d,material='DFCDB1' if y>-950 else SHELL)
        _block(810.66,y,10.678,d)
    for y in (-970.,-951.,-938.):
        _wall(810.629,y,10.735,.163)
    _wall(805.32,-960.5,.131,18.836)
    _wall(809.297,-929.5,.19,16.83,material='AA7954')
    kit.block(805.37,-938.,809.39,-921.,F)
    _wall(812.69,-921.11,6.59,.215)
    _b(816.033,-944.499,.108,.061,12.912,.216,'885D45')
    for j in range(13):
        _b(816.007,-950.55+j*1.012,2.124,.014,.012,3.807,'B59570')
    # The handwritten expressions are on the return *beside* Kagonoya
    # (opening picture 24). The unused October frontage remains screened.
    # Return terminates at the exposed edge of the perpendicular timber wall.
    _b(812.692,-937.888,2.022,6.588,.082,4.044,'C4A073')
    _b(812.692,-937.823,.106,6.587,.049,.212,'926644')
    _label(812.692,-937.837,2.117,6.531,1.793,'panel_osaka',S)
    for j in range(7):
        _b(812.692,-937.844,.357+j*.524,6.572,.009,.009,'B79162')
    for y,d in ((-960.5,27.),(-890.,26.)):
        _ceiling(754.249,y,7.498,d)
        _wall(750.788,y,.246,d-.023)
        _wall(754.033,y-d/2+.12,7.932,.24)
        _wall(754.033,y+d/2-.12,7.932,.24)
        _wall(754.445,y,7.108,.215)
        _b(757.927,y,3.706,.166,d-.02,.707,'E9E6DF')
        kit.block(750.,y-d*.5,750.912,y+d*.5,F)
    # Ribbed band and demountable servicing doors on the unoccupied returns.
    for y in (-989.49,-977.84,-895.31,-884.217,-875.09):
        _b(789.966,y,1.173,.078,1.727,2.346,'B5B6B2')
        for side in (-1,1):
            _b(789.909,y+side*.409,1.161,.043,.795,2.287,'D4D3CA')
            _b(789.875,y+side*.083,.941,.037,.039,.213,BRUSH)
        _label(789.873,y-.405,1.52,.256,.088,'panel_staff')
    for y,d in ((-982.479,24.946),(-885.132,29.708)):
        _b(816.031,y,.067,.07,d-.02,.134,ALU)
        for j in range(1,round(d/2.091)):
            _b(816.007,y-d*.5+2.09*j,2.092,.014,.014,3.884,'C1C1B9')
    for y in (-987.53,-883.57):
        _board(816.139,y,2.703,1.066,.508,'panel_wc',E)
        _b(816.058,y,2.702,.121,.924,.381,'42484B')
        _wall(816.083,y,.166,2.433,2.406,'575955')
        _b(816.173,y+.531,1.142,.025,1.247,2.282,'7D7D74')
        _b(816.166,y-.641,1.142,.031,1.071,2.282,'747674')
        for s in (-1,1):
            _b(816.216,y+s*.194,1.123,.047,.032,.351,BRUSH)
    for y in (-976.66,-891.721):
        _board(816.144,y,2.421,3.977,1.493,'lcd_guide',E,depth=.206,edge=.043)
        _b(816.022,y,2.419,.051,3.712,1.208,'494947')
        kit.block(816.,y-1.989,816.253,y+1.989,F)


def _shelf(palette=0):
    colors = (('EDC64F','B68A51','E4CF9A','CFBA86','DFC052','F5D768'),
              ('7B3230','AF6553','B54847','DFCBA3','E18987','6F4741'),
              ('5B927F','B9C1A3','87AAB1','BFBA90','EEE8D3','B0B68F'))[palette]
    _rounded(0,0,.282,.872,2.61,.564,.17,'906F55')
    for y in (-.947,-.367,.367,.947):
        _b(.437,y,.288,.011,.009,.514,'664636')
    _rounded(0,0,.576,.889,2.629,.049,.174,WHITE)
    _b(-.117,0,.963,.381,2.281,.724,SHELL)
    for j in range(3):
        z=.601+j*.282
        if j:
            _b(.002,0,z-.016,.69,2.347,.032,WHITE)
        for i in range(8):
            y=(i-3.5)*.276
            mat=colors[(i//2+2*j)%6]
            h=.142+((i+j)%3)*.024
            x=.27 if j==0 else .206
            _b(x,y,z+h/2,.211,.263,h,mat)
            _b(x+.106,y,z+h*.54,.009,.137,h*.652,'F2E8C9')
            _b(x+.112,y,z+h*.61,.004,.089,.017,colors[(i+j)%6])
        _b(.345 if j else .445,0,z-.012,.008,2.335,.029,'D2CEC5')
    # Thin price rails, lit counter and merchandising card. The lettering on
    # the real boxes varies by season and is not reconstructed.
    _b(-.123,0,1.329,.412,2.308,.04,WHITE)
    _b(.025,0,1.479,.086,.412,.261,'DFDACD')
    _label(.073,0,1.479,.39,.234,'print_pick',E)
    for y in (-.924,.924):
        _b(.412,y,.701,.018,.021,.21,BRUSH)
        _b(.414,y,.83,.021,.182,.095,WHITE)
        _b(.426,y,.842,.008,.148,.015,'BC6545')


def _market():
    """Open convenience-store gondola. Paper labels and narrow blue rails."""
    _b(0,0,.079,.811,2.559,.158,'9C9B97')
    _b(-.127,0,.812,.101,2.548,1.367,'E4E5E1')
    for end in (-1,1):
        _b(-.074,1.261*end,.876,.048,.053,1.482,'9E9F9B')
    for j in range(5):
        z=.158+j*.287
        _b(.015,0,z,.824,2.543,.048,'EBEBE7')
        _b(.427,0,z+.01,.018,2.576,.058,'2863A9')
        for i in range(11):
            y=(i-5)*.224
            c=('E1B449','F3DCAD','9BBE78','9DB8C7','F6EDDD','BB4A3C')[(i//2+3*j+j//2)%6]
            h=.148+(i+j)%3*.027
            x=.244-.026*((i+j)%3)
            _b(x,y,z+.024+h/2,.245,.208,h,c)
            _b(x+.121,y,z+.03+h/2,.016,.09,.069,'F9ECD5')
            _b(x+.132,y,z+.039+h/2,.009,.059,.019,'A9775C')
            _b(.44,y,z+.013,.006,.145,.043,'F8ECC6')


def _store(x,y,lawson=False):
    """East-facing aisle. Same retail family in the lobby and by the gates."""
    count = 3 if lawson else 4
    pitch = 2.86 if lawson else 3.06
    span = pitch*count
    header=x if x>800 else x+.213
    _b(header,y,3.351,.174,span+.138,.573,WHITE)
    _label(header+.094,y,3.352,4.973 if lawson else 2.084,.529,
           'lit_lawson' if lawson else 'lit_tabi',E)
    for i in (-1,1):
        _b(header,y+i*(span*.388),3.823,.044,.032,.487,ALU)
        _b(header,y+i*.88,3.823,.022,.026,.487,ALU)
    for j in range(count):
        v=y+(j-(count-1)*.5)*pitch
        _b(x-5.898,v,1.477,.423,pitch-.048,2.95,'D0C8B9')
        _b(x-5.659,v,1.371,.107,pitch-.117,2.434,'AFA498')
        _label(x-5.591,v,1.367,pitch-.177,2.116,
               'print_drinks' if j==2 else 'print_snacks' if j==1 else 'print_boxes',E)
        _b(x-5.74,v,2.838,.47,pitch-.058,.554,'F1EBDA')
        _label(x-5.499,v,2.929,1.204,.282,
               ('panel_goods','panel_food','panel_drinks','panel_food')[j],E)
        _block(x-5.793,v,.699,pitch-.044)
    # Narrow strip behind the wall rail is occupied by case depth, not an aisle.
    kit.block(x-(10.674 if x>800 else 7.117),y-span/2-.061,x-5.9,y+span/2+.061,F)
    for j in range(3 if not lawson else 2):
        v=y+(j-(1 if not lawson else .5))*(4.469 if not lawson else 4.027)
        if lawson:
            _copies('market',[(x-1.258,v)],_market,47,(.888,2.59))
        else:
            _copies('display.'+str(j),[(x-1.258,v)],lambda:_shelf(j),51,(.889,2.63))
    _wall(x-3.898,y-2.459,.874,2.94,1.029,'AB917B')
    _b(x-3.894,y-2.459,1.053,.926,3.073,.048,WHITE)
    _b(x-3.921,y-2.459,1.247,.063,.08,.384,DARK)
    _b(x-3.906,y-2.459,1.426,.092,.486,.31,DARK)
    _b(x-3.59,y-1.844,1.119,.178,.128,.074,BRUSH)
    # Align the brackets with the solid 136 mm rail above the merchandise.
    # The checkout hood ends below the category strip, leaving it legible.
    _b(x-5.356,y-2.584,2.371,.163,2.641,.472,'29588B' if lawson else 'A32727')
    _label(x-5.261,y-2.584,2.37,1.871,.376,'panel_till' if lawson else 'panel_cash',E)
    for s in (-1,1):
        _b(x-5.49,y-2.584+s*.883,2.497,.266,.036,.112,BRUSH)
    if x>800:
        _wall(x-6.245,y,.265,18.786,3.98,WHITE)
        kit.block(805.37,-969.92,x-6.111,-951.08,F)
        for side in (-1,1):
            _copies('display.2',[(x-3.81,y+side*7.621)],lambda:_shelf(2),49,(.889,2.63))


def _kitchen(x,y,coffee):
    toe,light = ('7A4938','D48761') if coffee else ('A27B56','64AC72')
    w=4.249 if coffee else 8.097
    _b(x,y,1.478,.181,w-.364,2.954,'5B4C44')
    _b(x+.106,y,1.578,.082,w-.391,2.707,'817970')
    for s in (-1,1):
        _wall(x+1.232,y+s*(w*.5-.096),2.474,.192,3.362,'966947')
    _wall(x+1.945,y,.711,w-.366,1.008,toe)
    _b(x+1.953,y,1.035,.912,w-.237,.067,'B48354')
    _b(x+2.335,y,.506,.058,w-.63,.761,light)
    # Embossed timber grille over coloured translucent infill.
    for j in range(int((w-1.29)/.233)):
        u=y-w*.5+.689+j*.233
        for s in (-1,1):
            _beam((x+2.376,u,.116),(x+2.376,u+.56*s,.893),.035,.034,'996541')
    _b(x+2.292,y,3.387,.584,w+.018,.611,'E3CCAB')
    _b(x+2.334,y,3.043,.531,w+.008,.104,'A67049')
    _b(x+2.572,y,3.122,.052,w-.051,.035,WARM)
    _b(x+2.376,y,3.873,.328,w-.057,.382,'E3CCAB')
    _label(x+2.594,y,3.385,2.13,.48,'lit_coffee' if coffee else 'lit_kago',E)
    count=3 if coffee else 6
    for i in range(count):
        v=y+(i-(count-1)/2)*1.149
        _board(x+2.336,v,2.674,1.147,.646,
               ('lcd_cup','lcd_blend','lcd_tea')[i] if coffee else
               ('lcd_rice','lcd_set','lcd_set','lcd_udon','lcd_set','lcd_udon')[i],E,depth=.122)
    for s,key in ((1,'panel_order'),(-1,'panel_collect')):
        v=y+s*w*.191
        _b(x+2.301,v,2.247,.043,.901,.193,'352923')
        _label(x+2.331,v,2.247,.891,.182,key,E)
        for off in (-.297,.297):
            _b(x+2.31,v+off,2.35,.015,.013,.052,BRUSH)
    _b(x+2.128,y+.638,1.244,.056,.056,.352,DARK)
    _b(x+2.173,y+.638,1.433,.094,.373,.267,DARK)
    _b(x+2.342,y+.601,.919,.431,.534,.284,'DEDED9')
    _b(x+2.571,y+.601,.961,.028,.418,.046,'545858')
    _b(x+2.427,y+.601,.776,.397,.596,.039,WOOD)
    _b(x+2.574,y+.726,.872,.045,.13,.048,'526581')
    _b(x+2.569,y+.458,1.033,.039,.166,.04,'3B4D68')
    _b(x+2.238,y+.195,1.078,.167,.146,.021,DARK)
    _b(x+.458,y,.535,.615,w-.39,1.07,'8E8B80')
    _b(x+.464,y,1.085,.657,w-.361,.037,ALU)
    for j in range(3):
        v=y-.697+j*.69
        _b(x+.454,v,1.483,.461,.522,.76,'39373A' if coffee else '929187')
        _b(x+.698,v,1.617,.046,.451,.403,'292B30')
        _b(x+.727,v,1.605,.017,.182,.221,'5E7274')
        _b(x+.696,v,1.175,.147,.486,.048,BRUSH)
        _b(x+.765,v,1.448,.106,.073,.04,'22292D')
        _b(x+.804,v,1.404,.046,.033,.063,BRUSH)
    if coffee:
        # End-on cup stacks, walnut slats and white birch pattern in view 21.
        _b(x+.156,y,1.914,.038,w-.401,2.513,'D9D4BF')
        for i in range(12):
            v=y-1.749+.316*i
            _beam((x+.183,v,.799),(x+.183,v+.205*sin(i*1.6),3.089),
                  .051+.017*(i%3),.031,'8A5D40')
        for u in (x+.418,x+.622):
            for v in (y+1.104,y+1.279):
                _tube((u,v,1.104),(u,v,1.422),.046,WHITE,8)
                for j in range(6):
                    _tube((u,v,1.19+j*.046),(u,v,1.203+j*.046),.049,'D9D5C8',8,(False,False))
        for i in range(4):
            u=x+2.131
            v=y-1.474+i*.147
            _tube((u,v,1.066),(u,v,1.167),.061,'EBE5D6',8)
            for j in range(5):
                _beam((u,v,1.165),(u+.013*cos(j),v+.053*sin(j),1.291+.027*cos(j)),.008,.008,'D4A550')
    else:
        _b(x+2.084,y-.77,1.166,.463,1.104,.19,'A99879')
        _b(x+2.104,y-.77,1.297,.437,1.081,.104,'glass:CDDED7')
        _b(x+2.108,y-.77,1.351,.447,1.093,.023,BRUSH)
        _b(x+.153,y,2.172,.081,w-.354,.448,'55524F')
        for j in range(4):
            _b(x+.186,y,2.039+j*.089,.051,w-.455,.018,'9A9086')
    kit.block(x-.12,y-w/2,x+2.445,y+w/2,F)


def _easel(x,y,key,n=S):
    dx,dy=n
    _b(x,y,.033,.639,.641,.066,DARK)
    for s in (-1,1):
        _b(x+dy*.266*s,y+dx*.266*s,.378,.03,.03,.719,DARK)
    _board(x,y,1.052,.69,1.171,key,n,depth=.063)
    _block(x,y,.67,.67)


def _meals():
    _batch('court')
    _kitchen(809.688,-923.829,True)
    _kitchen(809.688,-930.47,False)
    _wall(810.837,-926.184,2.824,.482,3.274,'9A6848')
    kit.block(809.39,-934.529,812.126,-921.695,F)
    # The return sign and hanging paper lantern flank the house counter.
    _tube((811.887,-934.882,3.224),(811.887,-934.882,4.063),.015,BRUSH)
    _tube((811.887,-934.882,2.342),(811.887,-934.882,3.425),.178,'F0DDB5',12)
    for z in (2.317,3.443):
        _tube((811.887,-934.882,z-.042),(811.887,-934.882,z+.04),.148,'4D352F',10)
    _label(812.069,-934.882,2.873,.234,.876,'lit_lantern',E)
    # Pastry chiller. A real pane ahead of three set-back shelves.
    _wall(812.527,-922.32,.624,.976,.307,BRUSH)
    _b(812.24,-922.32,.957,.059,.966,1.303,'4B4643')
    for side in (-1,1):
        _b(812.53,-922.32+side*.462,.946,.572,.039,1.302,BRUSH)
    for j in range(4):
        z=.321+.421*j
        _b(812.528,-922.32,z,.583,.962,.026,ALU)
        if j==3:
            break
        _b(812.748,-922.32,z+.391,.058,.881,.027,NEUTRAL)
        for i in range(5):
            v=-922.662+i*.171
            _b(812.584,v,z+.134,.317,.119,.226,'EFEAE1')
            _b(812.744,v,z+.14,.011,.106,.068,('B08352','75A15B','CD6B46')[(i+j)%3])
    _b(812.842,-922.32,.954,.018,.908,1.226,'glass:C3DAD9')
    _easel(816.949,-921.115,'lcd_toast')
    _easel(817.695,-921.115,'lcd_onigiri')
    # Short service return on the open end by the digital easels in photo 20.
    _wall(812.574,-921.523,.902,.622,1.009,'936B45')
    _b(812.574,-921.522,1.037,.923,.631,.071,'5B4030')
    _wall(814.554,-921.542,3.063,.599,1.03,'9D744F')
    _b(814.553,-921.542,1.042,3.142,.655,.058,'593D31')
    _b(814.553,-921.222,.105,3.048,.042,.208,BRUSH)
    for i in range(5):
        _b(813.271+i*.635,-921.237,.594,.018,.015,.764,'754F3C')
    _b(814.146,-921.513,1.218,.996,.244,.301,'413C3B')
    _b(814.146,-921.417,1.214,.763,.129,.195,'24292D')
    _b(815.291,-921.646,1.192,.054,.071,.263,'302A2A')
    _b(815.291,-921.628,1.455,.466,.088,.304,'393637')
    # Thin warm LED rings over the Kagonoya tables.
    for x,y,r in ((814.441,-925.085,1.527),(815.923,-929.206,1.774),
                  (814.192,-934.214,1.962)):
        for i in range(24):
            a,b=i*pi/12,(i+1)*pi/12
            _beam((x+r*cos(a),y+r*sin(a),3.813),(x+r*cos(b),y+r*sin(b),3.813),.033,.031,WARM)
            if i%6==0:
                u,v=x+r*cos(a),y+r*sin(a)
                if u<=816.:
                    _b(u,v,3.961,.011,.011,.279,BRUSH)
                else:
                    _suspend(u,v,3.823,.011,.011,BRUSH)
    tables=[(x,y) for x in (815.768,819.175) for y in (-924.481,-928.441,-932.401,-936.361)]
    _copies('court.tables',tables,lambda:_table(True),62)
    for p in tables:
        _table_block(*p)
    _batch('retail')
    _store(815.829,-960.5)
    _store(757.743,-967.25,True)
    _store(757.743,-953.75)


def _counter(pos):
    x,y=pos
    _wall(x,y,.821,3.815,1.043,'9F7955')
    _b(x,y,1.08,.942,3.946,.074,'DBB07A')
    _b(x+.152,y+.773,1.245,.048,.068,.29,DARK)
    _b(x+.152,y+.778,1.421,.094,.399,.271,'343434')
    _b(x+.16,y-.733,1.362,.274,.761,.489,'glass:B8C7CB')
    _b(x+.16,y-.733,1.612,.31,.789,.034,BRUSH)
    for j in range(3):
        _b(x+.156,y-.733,1.149+.151*j,.311,.754,.016,'DBDBCE')
        for s in (-1,1):
            _b(x+.159,y-.731+s*.157,1.204+.15*j,.242,.239,.088,'CEA26A')


def _public_food():
    # Two landside cafés in the general area. The fronts and case widths are
    # estimates. COCO'S 28 April 2023 and LAWSON 1 July 2023 releases:
    # https://assets.kansai-airports.co.jp/33b26d09-cocos.pdf
    # https://assets.kansai-airports.co.jp/2d2e145b-t2lawson.pdf
    # https://tabelog.com/osaka/A2705/A270503/27136043/ light oak fascia
    # https://fukkun0322.hatenablog.com/entry/kix24m11 PRONTO dark lintel
    # https://kaigai-note.com/kansai-airport-terminal2/ July 2026 field notes
    # https://www.kansai-airport.or.jp/shop-and-dine/shop/s129 lobby shop
    _batch('public.dining',98)
    for i,y in enumerate((-896.5,-883.5)):
        mat='463B33' if i else '997757'
        _b(757.949,y,3.111,.187,12.599,.672,mat)
        _label(758.049,y,3.113,3.635,.501,'lit_pronto' if i else 'lit_cocos',E)
        for s in (-1,1):
            _wall(757.909,y+4.081*s,.168,4.324,1.049,mat)
            _b(757.936,y+4.081*s,1.094,.233,4.371,.091,WOOD)
            for t in (-1,1):
                _b(757.931,y+(4.081+2.127*t)*s,1.931,.107,.094,1.733,mat)
            _b(757.926,y+4.081*s,1.949,.027,4.139,1.653,'glass:C2D2CD')
        _counter((752.145,y+.45))
        _b(751.055,y+.527,2.516,.318,6.119,.597,mat)
        for j in (-1,0,1):
            _board(751.245,y+.526+j*1.389,2.477,1.335,.723,
                   (('lcd_blend','lcd_public','lcd_juice') if i
                    else ('lcd_public','lcd_juice','lcd_blend'))[j+1],E)
        _easel(758.547,y+2.425,'print_cafe',E)
        tables = [(u,y+j) for u in (753.756,756.35) for j in (-4.64,-2.218,2.218,4.64)]
        key='window.square' if i else 'court.tables'
        _copies(key,tables,lambda: _table(not i),52)
        for p in tables:
            _table_block(*p)
    # Lit sample case. Each shelf holds separate tilted plates and food models.
    _wall(758.172,-898.724,.733,1.842,.682,'AA8C60')
    # Single panes outside the plates retain the display depth across the
    # different glass paths in the offline and run-time renderers.
    _face([(758.501,y,z) for y,z in ((-899.615,.681),(-897.833,.681),
                                     (-897.833,1.843),(-899.615,1.843))],'glass:C3DFDB')
    for s in (-1,1):
        y=-898.724+s*.884
        corners=[(u,y,z) for u,z in ((757.874,.681),(758.503,.681),
                                     (758.503,1.843),(757.874,1.843))]
        _face(corners[::-1] if s==1 else corners,'glass:C3DFDB')
        _b(758.497,y,1.268,.027,.027,1.175,BRUSH)
    _b(758.171,-898.724,1.88,.728,1.834,.091,'AD895D')
    _b(757.875,-898.724,1.245,.079,1.802,1.164,'AA8759')
    for j in range(3):
        z=.708+.383*j
        _b(758.189,-898.724,z,.644,1.767,.029,'EED9BC')
        _b(758.323,-898.724,z+.339,.072,1.732,.038,WARM)
        for i in range(5):
            y=-899.409+i*.343
            _tube((758.131,y,z+.14),(758.151,y,z+.149),.142,'FCF5DF',12)
            _tube((758.153,y,z+.156),(758.196,y,z+.174),.106,
                  ('C99039','7E9857','CB7C44','8D4930','BD703F')[(i+j)%5],9)
    # Self-service point by the entrance.
    _b(758.303,-894.876,.022,.376,.398,.044,BRUSH)
    _b(758.27,-894.876,.524,.066,.151,.996,'ACADB0')
    _board(758.318,-894.876,1.286,.451,.621,'lcd_cocos',E)
    _block(758.303,-894.876,.391,.451)


def _hang(x,y,z,w,h,key,n,back=None):
    _board(x,y,z,w,h,key,n,depth=.089,back=back)
    u,v=n
    low=z+h*.5
    for s in (-1,1):
        _suspend(x+v*w*.394*s,y-u*w*.394*s,low,.018,.018,BRUSH)


def _vending():
    _b(0,0,.085,.728,.921,.17,'565A5D')
    _b(0,0,1.012,.76,.953,1.754,'D1D2CE')
    _b(-.384,0,1.388,.038,.895,.86,'36373D')
    _label(-.408,0,1.399,.849,.794,'lit_cold')
    _b(-.388,-.263,.718,.075,.227,.367,'303640')
    _b(-.435,-.263,.773,.022,.176,.085,'486A79')
    _b(-.388,0,.377,.044,.687,.197,'535758')
    _b(-.415,0,.414,.029,.629,.085,'969B9A')


def _bank():
    # Resona's KIX map link is in the domestic building (confirmed against
    # GSI, 34.43774752 N / 135.23068646 E). The July account groups this
    # photograph with the international services. Follow the airport's
    # location and the photograph's order of machines. Recess depth and
    # placement against the arrival service wall are estimated.
    # https://www.kansai-airport.or.jp/service/money_insurance/atm
    # https://www.kansai-airport.or.jp/spot/atm/8021
    # https://platinumaps.jp/maps/kix-airport/@34.43774752,135.23068646,19-18z?floor=1F
    # https://kaigai-note.com/kansai-airport-terminal2/
    _batch('public.cash',100)
    x,y=789.963,-1014.71
    _b(x-.756,y,2.852,1.495,6.924,1.056,'E3E2D9')
    _b(x-.754,y,2.315,1.502,6.899,.116,'C9CECB')
    _b(x-1.525,y,2.526,.138,6.863,.471,BRUSH)
    _label(x-1.6,y+.318,2.519,6.082,.346,'lit_cashmachines')
    _label(x-1.51,y+.043,3.058,6.719,.511,'panel_facilities')
    for dy in (-3.343,-.374,.972,2.333,3.343):
        _wall(x-.746,y+dy,1.503,.128,2.302,'E4E1DB')
        _b(x-1.501,y+dy,.058,.042,.129,.116,BRUSH)
    _wall(x-.729,y+2.816,1.412,.85,2.254,'DDDCD4')
    _b(x-1.456,y+2.816,1.064,.037,.809,2.128,'C6C9C1')
    _b(x-1.481,y+3.074,1.041,.035,.179,.036,BRUSH)
    for i,v in enumerate((y+1.657,y+.296)):
        front=x-1.027
        mat='8B9698' if not i else 'DEDCD7'
        _b(x-.531,v,.381,.981,.814,.762,mat)
        _b(x-.287,v,1.309,.518,.832,1.091,mat)
        _b(x-.515,v,1.875,.994,.914,.124,ALU)
        _b(x-.596,v,1.799,.775,.815,.028,NEUTRAL)
        for s in (-1,1):
            _b(x-.535,v+s*.422,1.018,.942,.088,1.802,mat)
            _b(x-.556,v+s*.36,1.465,.029,.032,.316,BRUSH)
        _label(x-.551,v,1.519,.679,.289,'panel_bank'+str(i))
        _b(x-.778,v,.829,.551,.765,.139,mat)
        _b(front-.027,v,.821,.027,.55,.034,DARK)
        _b(x-.818,v,.939,.392,.663,.092,mat)
        _terminal(x-.966,v,1.119,.551,.317,.712,mat,'lcd_cash',.034,.074)
        _b(x-.616,v,1.182,.173,.644,.321,mat)
        _b(x-.705,v,1.268,.043,.532,.047,'80CCD7')
        for dz in (.05,.693):
            _b(front,v,dz,.014,.776,.031,BRUSH)
        _block(x-.557,v,1.142,.949)
    # Shallow side bank of closed lockers, with a latch and a metal foot.
    for i in range(5):
        v=y-.779-i*.534
        _wall(x-.348,v,.688,.53,2.122,'808989')
        for j in range(3):
            h=.456+j*.662
            _b(x-.71,v,h,.051,.505,.639,'D1D4CD')
            _b(x-.744,v+.179,h,.025,.081,.197,'45525D')
            _b(x-.761,v+.179,h-.021,.015,.052,.029,ALU)
    _b(x-1.41,y-1.829,2.194,.166,2.186,.154,ALU)
    _label(x-1.498,y-1.829,2.194,2.06,.122,'panel_locker')
    # Unused spaces on either side of the equipment are inside the casing.
    kit.block(x-1.091,y-.37,x+.036,y+3.38,F)
    kit.block(x-.808,y-3.38,x+.036,y-.371,F)


def _public_sofa():
    # Double-sided russet lobby islands, small arm dividers and dark plinth.
    # Different furniture from the April boarding lounge across security.
    # https://kaigai-note.com/kansai-airport-terminal2/
    _b(0,0,.068,2.811,1.232,.136,'48312E')
    for i in (-1,0,1):
        for s in (-1,1):
            _rounded(.996*i,.38*s,.284,.989,.752,.32,.062,'A85944',2)
        _rounded(.996*i,0,.599,.977,.262,.369,.048,'8C4737',2)
    for s in (-1,1):
        _rounded(1.311*s,.418*s,.532,.361,.619,.254,.054,'884333')
        _rounded(-1.41*s,.427*s,.458,.177,.58,.032,.033,'825541')


def _public_seating():
    _batch('public.seating',113)
    sofas=[(x,y) for x in (765.441,772.256,779.071) for y in (-1007.56,-995.82)]
    _copies('public.sofa',sofas,_public_sofa,104,(3.003,1.52))
    _copies('public.power',[(x+1.671,y) for x,y in sofas],_power,61,(.26,.249))
    for y in (-1007.56,-995.82):
        x=770.25
        _b(x,y,.044,.477,1.008,.088,BRUSH)
        _b(x,y,1.271,.126,.876,2.486,'252830')
        _b(x,y,.243,.177,.88,.331,'35373B')
        _label(x-.068,y,1.537,.812,1.803,'lcd_lobby')
        _label(x+.068,y,1.537,.812,1.803,'lcd_lobby',E)
        _block(x,y,.483,1.016)
    # White service band and small high return grilles, carried over the
    # domestic arrivals lobby. Relief stays clear of the recessed exit.
    _b(789.762,-1017.012,3.92,.469,43.842,.906,'F1F1ED')
    _b(789.553,-1017.012,3.485,.056,43.846,.061,ALU)
    for k in range(8):
        v=-1036.064+k*5.425
        _tube((790.002,v,5.014),(789.946,v,5.014),.152,BRUSH,10)
        if k%2:
            _b(789.792,v+.803,5.739,.416,1.367,.621,'CDD1CA')
            for j in range(8):
                _b(789.578,v+.803,5.535+.057*j,.049,1.306,.026,BRUSH)
    for v in (-1034.57,-1029.813,-1025.05,-1007.352,-997.209):
        _wall(789.941,v,.117,2.65,2.534,'B6BAB6')
        for s in (-1,1):
            _b(789.86,v+s*.64,1.253,.049,1.254,2.506,'D9DAD5')
            _b(789.82,v+s*.11,.974,.047,.044,.169,BRUSH)
        _label(789.831,v+.604,1.589,.336,.105,'panel_staff')
        _block(789.891,v,.215,2.651)


def _hall():
    _batch('public',159)
    # Three advertising banners across the lobby appear before the counters
    # in opening photographs 04 and Peach 03. Use drawn plates only.
    for j,y in enumerate((-980.243,-950.331,-919.392)):
        k='print_aso' if j!=1 else 'print_aso_b'
        _hang(770.265,y,5.119,5.794,2.891,k,S,k)
    for j,y in enumerate((-973.29,-886.835)):
        _hang(828.004,y,4.927,4.894,2.151,'print_trip',S,'print_trip')
    _hang(762.963,-992.14,3.328,4.693,.704,'panel_arrive',S,'panel_departs')
    _hang(774.845,-920.044,3.375,5.22,.72,'panel_screening',N,'panel_arrive')
    _hang(774.754,-971.29,3.269,5.22,.72,'panel_screening',N,'panel_arrive')
    _board(789.866,-966.245,3.205,5.319,2.,'lcd_guide',W,depth=.173,edge=.043)
    _b(789.976,-966.245,3.204,.068,5.05,1.852,'555557')
    _board(789.835,-983.21,2.712,3.806,.93,'panel_info',W)
    _b(789.94,-983.21,2.711,.156,3.697,.844,'555557')
    _counter((786.466,-983.209))
    _b(786.376,-983.208,1.162,.663,3.71,.074,'E8DAC4')
    _label(786.047,-983.209,.626,1.928,.458,'panel_info')
    _copies('drinks',[(789.428,y) for y in (-899.004,-897.968,-894.034,-892.99,-972.15,-971.112)],
            _vending,71,(.821,.954))
    for y in (-1027.239,-1021.41,-978.503,-970.163):
        for j,x in enumerate((765.441,772.256,779.071)):
            if j==2 and y>-981:
                continue
            for s in (-1,1):
                _bench(x,y+s*.395,(0,s),5,'gray' if j==1 else 'orange')
    for y in (-898.045,-892.083,-886.121,-880.159,-874.197):
        for x in (765.903,773.385):
            for s in (-1,1):
                _bench(x,y+s*.395,(0,s),5,'gray')
    # Return openings, equipment hatches and wall colour breaks at the
    # northern and southern edges. The facade itself belongs to t2.py.
    for x in (755.282,763.66,783.173,806.925,832.044):
        _b(x,-870.333,1.215,2.423,.136,2.43,'AEAFAB')
        for side in (-1,1):
            _b(x+side*.583,-870.412,1.176,1.134,.038,2.352,'D3D4C9')
            _b(x+side*.119,-870.446,1.028,.038,.051,.164,BRUSH)
        _label(x-.541,-870.438,1.645,.326,.105,'panel_staff',N)


def _store_lights():
    kit.batch('t2.lights.dom.tenant',95)
    for x in (752.317,755.944):
        for y in (-972.06,-968.641,-965.222,-961.803,-959.223,-956.321,-952.745,-949.169,
                  -901.098,-897.785,-894.472,-891.159,-888.82,-885.52,-882.22,-878.92):
            mat=NEUTRAL if y<-904 else WARM
            _tube((x,y,4.018),(x,y,4.074),.106,mat,9)
    for x in (811.993,814.779):
        for y in (-968.528,-965.463,-962.398,-959.333,-956.268,-953.203,-936.41,
                  -932.98,-929.55,-926.12,-922.69):
            _tube((x,y,4.014),(x,y,4.068),.118,NEUTRAL if y<-950 else WARM,10)


def build():
    _strip()
    _checkin()
    _security()
    _lounge()
    _meals()
    _public_food()
    _bank()
    _public_seating()
    _hall()
    _lighting()
    _store_lights()
