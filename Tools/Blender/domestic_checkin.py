"""KIX T1 2F domestic check-in and consolidated south security entrance.

The 2022 move, one domestic entrance, ANA/SFJ, JAL and Jetstar Japan:
https://assets.kansai-airports.co.jp/fc684fa7-newdomesticarea.pdf#page=5
https://www.kansai-airport.or.jp/faq/466
https://www.starflyer.jp/checkin/kanku/counter.html
https://www.junchans123.com/entry/2023/06/10/080211

The ANA diagram is schematic. Use it for order and connections only:
References/04_Station/ANA_Domestic/01_ana_8.jpg
https://www.ana.co.jp/ja/jp/guide/prepare/airport-guide/domestic/kix/
https://www.ana.co.jp/ja/jp/guide/boarding-procedures/baggage/domestic/baggagetagkiosk/
JAL low desk, red chairs, wood & white fronts and LCDs: 2022-08-30 release
https://press.jal.co.jp/ja/areanews/items/uploads/【関西】関西国際空港　国内線チェックインカウンターをリニューアル.pdf
https://www.jal.co.jp/jp/ja/dom/airport/kix/
https://www.jetstar.com/jp/ja/help/airports-and-terminals

ANA, Tasty Street, screening portal, priority lane and triple monitors:
https://tabicoffret.com/article/80853/ photos IMG_6461, IMG_6463, IMG_6466
Tasty Street's entrance and current MH-5 listing; wood edging / rear seating /
left lockers / right directory: opening photos 13–14, IMG_9398 and IMG_8011.
https://www.kansai-airport.or.jp/spot/locker/13331
https://www.jre-sl.co.jp/news/20260304_ho01/ (2026, MH-5 map)
Two entrances, open south lintel, north-side 551 HORAI counter:
https://www.favy.jp/topics/34734
https://kaigai-note.com/kansai-airport-terminal1-map/
https://jayandmegstory.com/osaka-kix-terminal1-restaurants/
https://www.551horai.co.jp/shop/list/53/
https://www.kansai-airport.or.jp/dine/d088
https://coinlocker-shiori.com/kansai-airport/
https://scroll-map-japan.com/kix_renewal_renewal_1st/
References/03_Renovation/02_T1_Phase1.pdf fig. 10
Kansai Airports, T1 completion report, slide 17, six 15 m smart lanes:
https://kar.or.jp/review/seminar/関西国際空港t1-リノベーション完成報告/

The building grid is shared with domestic.py. Bay offsets, desk and kiosk
counts, movable queue furniture, dimensions except the 15 m runs, colours
and equipment details are visual estimates. Tasty Street continues through
both openings at y=18 to food.py. No operational screening model is used.
"""
from math import cos, pi, sin

import kit
from kit import box, block, beam, lightbox, quad, sign, spot, tube
from grove import _leaf
from domestic_fit import STREET_PORTALS
from terminal import F2

PREFIX = 'dom.checkin.'
FRONT = (0,-1)
STEEL = 'metal:B3BDC1'
AL = 'metal:D1D6D6'
DARK = 'metal:404950'
GUN = 'metal:7A8389'
SHELL = 'wall:E7E6E1'
IVORY = 'EDEDE7'
LIP = 'C9CCC9'
SHADOW = '292F33'
BLACK = '161E26'
RUBBER = '35383D'
OAK = 'wall:C69870'
BRONZE = 'metal:A98864'
BLUE = '1C4C98'
RED = 'A72537'
JET = 'E35925'
WARM = 'light:FFE2B0'
COOL = 'light:FFF7EA'
READY = 'light:78ECC4'
CEILING = 4.80

# Walk axis is the middle of the clear portal, not the belt axis.
LANES = tuple(120.4+4*i for i in range(6))
LANE_START = 21.8
LANE_LENGTH = 15.


def _batch(key, far=74):
    kit.batch(PREFIX+key, far)


def _repeat(key, offsets, draw, far):
    """Small pieces have their own far distance. Collision is always in situ."""
    name = PREFIX+key
    kit.prototype(name)
    draw()
    for x, y in offsets:
        kit.duplicate(name, (x,y,0), far)


def _case(x,y,z,w,d,h,mat):
    assert 0 <= z and z+h <= CEILING+.0001, (x,y,z,w,d,h)
    box((x,y,F2+z+h/2),(w,d,h),mat,caps=(z>0, z+h<CEILING-.0001))


def _stop(x,y,w,d):
    block(x-w/2,y-d/2,x+w/2,y+d/2,F2)


def _post(x,y,z,a,r,mat,n=8):
    tube((x,y,F2+z),(x,y,F2+a),r,mat,n,caps=(z>0,a<CEILING))


def _face(x,y,z,w,h,key):
    sign((x,y,F2+z),w,h,FRONT,'dom_'+key)


def _lit(x,y,z,w,h,key,depth=.092):
    lightbox((x,y,F2+z),w,h,FRONT,'dom_'+key,depth=depth,trim=.012)


def _lcd(x,y,z,w,h,key,depth=.066):
    _case(x,y,z-h/2,w,depth,h,BLACK)
    _face(x,y-depth/2-.004,z,w-.032,h-.032,'lcd_ck_'+key)


def _mould(x,y,z,w,d,h,r,mat):
    """Extruded cupboard, quarter round on the two exposed corners."""
    points = []
    for s in (-1,1):
        for j in range(4):
            # The outline runs from the left return across the front.
            a = pi+j*pi/6 if s<0 else (j-3)*pi/6
            points.append((x+s*(w/2-r)+r*cos(a),y-d/2+r+r*sin(a)))
    points.extend(((x+w/2,y+d/2),(x-w/2,y+d/2)))
    n = len(points)
    faces = [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    faces.append(tuple(range(n,n*2)))
    if z>0:
        faces.append(tuple(range(n-1,-1,-1)))
    kit.cur.add([(u,v,F2+k) for k in (z,z+h) for u,v in points],faces,mat)


def _rope(routes):
    """Index posts once even at shared queue corners. No diagonal collision."""
    posts = set()
    for points, color in routes:
        posts.update(points)
        for (x,y), (u,v) in zip(points,points[1:]):
            assert (x==u) != (y==v)
            w, d = (abs(u-x)-.052 if x!=u else .018), (abs(v-y)-.052 if y!=v else .018)
            _case((x+u)/2,(y+v)/2,.87,w,d,.055,color)
            _stop((x+u)/2,(y+v)/2,w,d)
    for x,y in sorted(posts):
        _stop(x,y,.286,.286)
    return sorted(posts)


def _stanchion():
    _post(0,0,0,.027,.143,GUN,12)
    _post(0,0,.027,.045,.102,STEEL,10)
    _post(0,0,.045,.855,.029,STEEL)
    _post(0,0,.855,.952,.046,DARK)
    _post(0,0,.952,.962,.043,AL)


def _pylon(x,y,key):
    # IMG_6463: tall black freestanding queue marker with a white icon panel.
    _case(x,y,0,.56,.45,.072,DARK)
    _case(x,y,.072,.36,.164,1.015,BLACK)
    _case(x,y,1.087,.529,.168,1.038,BLACK)
    _face(x,y-.089,1.606,.515,1.005,'panel_ck_'+key)
    _stop(x,y,.56,.45)


def _advisory(x,y):
    _case(x,y,0,.536,.41,.041,DARK)
    _post(x,y,.041,1.23,.027,STEEL)
    _case(x,y-.052,.66,.517,.052,.792,AL)
    _face(x,y-.081,1.056,.483,.752,'print_ck_cabin')
    _stop(x,y,.536,.41)


def _touch(key, tone):
    """Blue or orange pedestal with a leaning front and a hooded reader."""
    _mould(0,0,0,.646,.61,.061,.08,DARK)
    _mould(0,0,.061,.55,.503,.849,.061,tone)
    _case(0,-.257,.122,.465,.014,.625,DARK)
    _case(0,-.266,.133,.455,.009,.604,tone)
    _case(0,.124,.91,.527,.217,.583,tone)
    # Top edge recedes into the podium at 19 degrees from the vertical.
    def point(x,t,offset):
        return x,-.225+.152*t-offset,F2+1.024+.448*t
    def patch(w,s,t,offset,mat):
        quad(point(-w,s,offset),point(w,s,offset),point(w,t,offset),point(-w,t,offset),mat)
    patch(.264,0,1,0,BLACK)
    kit.cur.uv[len(kit.cur.f)] = [(0,0),(1,0),(1,1),(0,1)]
    patch(.232,.162,.832,.004,'sign:dom_lcd_ck_'+key)
    for s in (-1,1):
        x = s*.264
        p = [point(x,0,0),(x,.021,F2+1.024),(x,.021,F2+1.472),point(x,1,0)]
        quad(*(p if s>0 else p[::-1]),tone)
    _case(0,-.02875,1.472,.529,.0885,.021,tone)
    _mould(0,-.086,.91,.588,.474,.114,.052,IVORY)
    _case(-.094,-.326,.952,.228,.013,.035,BLACK)
    _case(-.094,-.333,.982,.206,.009,.008,READY)
    _case(.166,-.279,1.024,.119,.071,.03,BLACK)
    _case(.166,-.285,1.054,.086,.031,.005,'457384')
    _case(0,-.254,.819,.284,.017,.044,SHADOW)
    _case(0,-.27,.809,.297,.05,.011,STEEL)
    _face(0,-.273,.589,.308,.099,'panel_ck_'+('gk' if tone==JET else 'nh'))


def _touch_trim():
    """Recessed locks, reader hood, paper guides and ventilation slots."""
    for x in (-.191,.191):
        for z in (.191,.688):
            tube((x,-.271,F2+z),(x,-.278,F2+z),.012,STEEL)
            _case(x,-.279,z-.002,.014,.003,.004,BLACK)
    for i in range(7):
        _case(0,-.272,.257+i*.023,.212,.006,.006,DARK)
    for x in (-.148,.148):
        _case(x,-.269,.804,.009,.055,.071,AL)
    # Bar-code window and deep paper exit, both reachable from the front.
    _case(.166,-.287,1.059,.068,.023,.002,'7795AD')
    _case(-.094,-.318,.987,.241,.04,.009,STEEL)
    _case(-.094,-.328,.939,.242,.027,.009,STEEL)
    for x in (-.208,.02):
        _case(x,-.332,.946,.005,.009,.034,STEEL)
    # The side grille sits in the cabinet, not on the touch surface.
    for s in (-1,1):
        x = s*.275
        _case(x,.028,.239,.006,.288,.322,'3E4952')
        for j in range(8):
            _case(s*.28,.03,.268+j*.032,.005,.216,.008,SHADOW)


def _scale():
    # ANA step 1 is a scale beside a tag issuer. It is not an enclosed
    # automatic bag drop. The next step uses the scanner above the slot.
    _mould(0,0,0,.89,.713,.074,.053,DARK)
    _mould(0,0,.074,.859,.69,.033,.048,STEEL)
    _mould(0,0,.107,.806,.649,.009,.031,RUBBER)
    _case(0,.331,.116,.845,.039,.136,AL)
    for s in (-1,1):
        _case(s*.419,0,.108,.024,.668,.045,STEEL)
    for x in (-.28,-.14,0,.14,.28):
        _case(x,0,.116,.006,.544,.004,'555A61')
    for s in (-1,1):
        for t in (-1,1):
            _post(s*.368,t*.287,.116,.119,.009,STEEL,6)
    _case(0,.307,.162,.172,.011,.072,DARK)
    _face(0,.298,.198,.149,.06,'lcd_ck_mass')


def _desk(tone, low):
    """One repeating desk module, including the public writing ledge."""
    height = .778 if low else 1.015
    _case(0,0,0,1.239,.831,.114,GUN)
    _mould(0,-.012,.114,1.302,.903,height-.151,.055,tone)
    _mould(0,-.039,height-.037,1.333,.996,.037,.058,IVORY)
    _case(0,-.47,.173,1.16,.016,.025,AL)
    if not low:
        _case(0,-.478,.835,1.212,.034,.104,LIP)
        _mould(0,-.502,.939,1.289,.236,.025,.025,AL)
        _case(0,.205,1.016,.382,.224,.016,SHADOW)
    # Back of the agent screen, its mount, and a separate document reader.
    _case(.282,.08,height,.302,.18,.018,DARK)
    _case(.282,.092,height+.018,.062,.061,.293,DARK)
    _case(.282,.047,height+.148,.486,.074,.306,SHADOW)
    _case(.282,.003,height+.198,.304,.02,.182,DARK)
    _case(-.37,-.203,height,.189,.217,.032,DARK)
    _case(-.37,-.197,height+.032,.164,.186,.016,BLACK)
    _case(-.37,-.238,height+.048,.105,.063,.005,'527881')


def _desk_trim():
    for j in range(5):
        _case(.282,-.009,1.237+j*.02,.136,.006,.005,BLACK)
    _case(-.37,-.14,1.063,.118,.014,.005,READY)
    _case(.046,-.55,.733,.142,.036,.058,BLACK)
    _face(.046,-.571,.762,.124,.048,'lcd_ck_mass')
    _case(.046,-.499,.747,.065,.076,.029,DARK)
    _case(.286,-.017,1.347,.066,.013,.017,GUN)
    _case(-.368,-.312,1.024,.123,.013,.019,STEEL)
    for s in (-1,1):
        _case(s*.544,-.47,.284,.008,.023,.509,LIP)
    # A recessed dark strip between the steel edge and the fascia.
    _case(0,-.48,.814,1.189,.037,.02,SHADOW)


def _supplies():
    # A loose set of forms and carbon copies on selected desks only.
    for i in range(4):
        box((-.086+.002*i,-.334,F2+1.016+i*.002),(.174,.23,.002),
            ('F4F0E6','D0DEE7','FAF6EF','F9F8F2')[i],.016*i)
    _case(-.086,-.432,1.023,.151,.018,.002,'708B99')
    for j in range(4):
        _case(-.092,-.386+j*.019,1.023,.122,.003,.002,'98A6AE')
    tube((.031,-.439,F2+1.02),(.05,-.293,F2+1.02),.005,'253C59',6)
    tube((.05,-.293,F2+1.02),(.053,-.27,F2+1.02),.004,STEEL,6)
    # A small upright A5 flight-service notice on the agent's left.
    _case(-.523,.06,1.015,.174,.103,.011,AL)
    _case(-.523,.06,1.026,.164,.012,.252,AL)
    _face(-.523,.051,1.153,.151,.235,'print_ck_cabin')


def _belt_trim():
    for s in (-1,1):
        for y in (-1.419,-.71,.407,1.276):
            _post(s*.45,y,.247,.249,.011,GUN,6)
        _case(s*.451,-1.57,.142,.037,.011,.054,DARK)
    for j in range(5):
        _case(0,-1.201+j*.013,.16,.819,.005,.002,'494B4F')
    _case(0,1.541,.16,.834,.067,.009,STEEL)


def _tag_stock():
    # The exposed paper leader curls over the feed lip. No fictitious PNR.
    path = ((-.332,.967),(-.375,.967),(-.397,.957),(-.408,.934),
            (-.409,.892),(-.401,.81),(-.413,.749))
    for i,((v,a),(w,b)) in enumerate(zip(path,path[1:])):
        quad((-.124,w,F2+b),(-.064,w,F2+b),(-.064,v,F2+a),(-.124,v,F2+a),
             'F2EFE8' if i!=2 else 'BDD6E2')
    for i in range(15):
        z = .829+i*.0036
        y = -.401-(z-.81)*.008/.082-.001
        _case(-.094,y,z,.042,.0015,.0011+(i%4)*.0004,'24313A')


def _belt():
    """Recessed weigh belt with steel returns and a rounded front roller."""
    _case(0,0,0,.952,3.116,.118,DARK)
    _case(0,0,.118,.862,3.068,.042,RUBBER)
    tube((-.423,-1.535,F2+.116),(.423,-1.535,F2+.116),.043,RUBBER,12)
    for s in (-1,1):
        _case(s*.457,0,.118,.052,3.144,.117,STEEL)
        _case(s*.451,0,.235,.056,3.144,.012,AL)
    for y in (-1.273,.921):
        _case(0,y,.16,.838,.007,.003,'575D60')
    _case(0,-1.365,.16,.792,.034,.005,'E3C157')


def _access_seat(tone):
    _mould(0,0,.405,.48,.465,.093,.061,tone)
    _mould(0,-.194,.498,.477,.089,.297,.029,tone)
    tube((-.216,-.194,F2+.795),(.216,-.194,F2+.795),.044,tone,12)
    _case(0,-.233,.543,.392,.014,.224,tone)
    for s in (-1,1):
        _case(.149*s,.008,.386,.032,.326,.026,DARK)
        for t in (-1,1):
            beam((s*.192,t*.194,F2+.012),(s*.158,t*.148,F2+.414),.025,.026,STEEL)
            _post(s*.192,t*.194,0,.023,.024,DARK,6)


def _bank(code,a,b,count,scheme,tone,low_index):
    """Parallel public front and recessed return belt. Service labels vary."""
    width = b-a
    cx = (a+b)/2
    pitch = (width-.19)/count
    assert pitch>2.304
    _batch('bank.'+code,94)
    # The fascia sits down inside the high ceiling seen from the Canyon.
    _case(cx,14.99,3.12,width,5.81,1.68,'wall:B7B9B9')
    _case(cx,12.069,3.087,width-.016,.12,.063,AL)
    _case(cx,12.2,2.378,width,.21,.709,IVORY if code=='nh' else DARK)
    _case(cx,12.117,2.342,width,.334,.036,STEEL)
    _case(cx,16.67,0,width,2.454,3.12,SHELL)
    _case(cx,15.333,0,width,.22,.466,GUN)
    _case(cx,15.04,0,width,.366,.437,SHADOW)
    _case(cx,15.027,.437,width,.337,.023,RUBBER)
    for s in (-1,1):
        x = cx+s*(width/2-.053)
        _case(x,13.504,0,.088,2.696,3.12,AL)
        _stop(x,13.504,.088,2.696)
    # From the middle of the desks to the baggage return is staff-only.
    # Include the spaces between adjacent feeds in the same footprint.
    block(a,12.68,b,17.898,F2)
    for j in range(1,count):
        x = a+.095+pitch*j
        _case(x,12.089,2.381,.014,.02,.702,STEEL)
        _case(x,15.424,.466,.012,.044,2.646,LIP)
        _case(x,12.077,3.156,.014,.018,1.621,'939CA1')
    centers = [a+.095+pitch*(i+.5) for i in range(count)]
    if code=='nh':
        for start,stop,key in scheme:
            x = (centers[start]+centers[stop])/2
            _lit(x,12.055,2.731,2.166,.643,'lit_ck_'+key)
    else:
        assert len(centers) == len(scheme)
        for x,key in zip(centers,scheme):
            _lcd(x,12.066,2.731,1.189,.681,key)
    for i in range(1 if code=='gk' else 2):
        x = cx if code=='gk' else cx+(-.248 if i==0 else .248)*width
        h = .69
        w = h*(232/86 if code=='jl' else 212/68)
        _case(x,15.415,1.369,w+.052,.057,h+.052,IVORY)
        _face(x,15.383,1.395+h/2,w,h,'panel_ck_'+code)
    _batch('lights.'+code,68)
    for x in centers:
        _case(x,13.451,3.074,pitch-.118,.14,.046,AL)
        _case(x,13.451,3.057,pitch-.192,.093,.017,COOL)
    desks, belts = [], []
    for i,x in enumerate(centers):
        dx = x-.489
        bx = x+.67
        stop = 12.143
        if i==low_index:
            _repeat('low.'+code,[(dx,12.68)],lambda: _desk(tone,True),54)
            # Tuck the chair under the public edge with 16 cm knee space.
            seat_y = stop-.4
            _repeat('seat.'+code,[(dx,seat_y)],lambda: _access_seat(RED if code=='jl' else BLUE),43)
            _stop(dx,seat_y,.48,.48)
        else:
            desks.append((dx,12.68))
            stop = 12.06
        _stop(dx,(stop+13.139)/2,1.333,13.139-stop)
        belts.append((bx,13.266))
        _stop(bx,13.266,.966,3.156)
    _repeat('desk.'+code,desks,lambda: _desk(tone,False),69)
    return desks, belts


def _street_floor():
    # Exact cut-outs in domestic._main_deck, which owns the slab and walk.
    # The staggered borders at both entrances run up to the food.py seam.
    rows = []
    for k,(left,right) in enumerate(STREET_PORTALS):
        for i in range(25):
            lo,hi = 12.1+i*.236, 12.1+(i+1)*.236
            a = left+(.466,.305,.383,.537,.341)[(i+k)%5]
            b = right-(.293,.491,.327,.562)[(i+2*k)%4]
            rows.append((lo,hi,left,a,b,right))
    def strip(l,r,y,v,color):
        quad((l,y,F2),(r,y,F2),(r,v,F2),(l,v,F2),'floor:'+color)
    _batch('floor.stone.street',202)
    for y,v,left,a,b,right in rows:
        strip(a,b,y,v,'514D49')
    _batch('floor.veneer.street',202)
    for i,(y,v,left,a,b,right) in enumerate(rows):
        color = ('E0C7AB','DCC4AC','D9BFA3')[i%3]
        strip(left,a,y,v,color)
        strip(b,right,y,v,color)


def _locker_column():
    # Enamel doors and aluminium rails. Three heights and a separate latch
    # on the right edge when facing the unit (photo 14, looking towards -X).
    for z,h in ((.108,.844),(.965,.487),(1.465,.342)):
        _case(0,0,z,.027,.346,h,'D8DADA')
        _case(.02,.175,z+h*.44,.013,.051,.179,GUN)
        _case(.042,.175,z+h*.48,.031,.052,.079,SHADOW)
        _case(.033,.175,z+h*.44+.143,.017,.041,.023,READY)
    _case(.022,.002,1.401,.017,.17,.024,BLACK)
    _case(.024,.002,1.369,.019,.157,.01,AL)


def _street_details():
    """Entrance to Tasty Street. The seating beyond the lockers is in food.py."""
    _batch('street.interior',60)
    # Current MH-5 front, https://multiecube.com/location/1295 . The new
    # pale cabinet has a portrait screen in the seventh of twelve bays.
    # The older 2022 photo shows a different terminal in bay six.
    _case(34.281,14.919,0,.565,4.656,.088,DARK)
    _case(34.287,14.919,.088,.596,4.686,1.747,'metal:969C9E')
    y = 15.1135
    _case(34.609,y,.089,.047,.373,1.729,'D2D3D4')
    _case(34.645,y,1.192,.038,.319,.521,'8B9294')
    _case(34.667,y,1.223,.013,.274,.453,'light:B7D9EA')
    _case(34.679,y,1.224,.012,.271,.032,'4589A5')
    _case(34.652,y,1.097,.045,.106,.078,'29353B')
    _case(34.678,y,1.111,.009,.078,.041,'light:5AC2D5')
    _case(34.653,y-.069,.95,.041,.089,.101,'853B32')
    _case(34.662,y+.056,.952,.06,.099,.093,STEEL)
    _case(34.651,y,.610,.057,.278,.136,'52483C')
    _case(34.683,y,.666,.011,.243,.019,DARK)
    _case(34.657,y,.109,.052,.337,.458,'DADADC')
    _case(34.674,y+.111,.407,.028,.034,.102,SHADOW)
    block(33.989,12.576,34.692,17.262,F2)
    _repeat('street.locker',[(34.596,y+.3885*(i-6)) for i in range(12) if i!=6],
            _locker_column,39)

    # Dark display wall on the right. Public restaurant and locker guide.
    _batch('street.guide',52)
    _case(39.376,15.123,0,.112,2.94,2.824,'171719')
    _case(39.293,14.67,.578,.069,.914,1.513,DARK)
    _case(39.255,14.67,.591,.081,.864,1.472,BLACK)
    sign((39.21,14.67,F2+1.363),.829,1.281,(-1,0),'dom_lcd_ck_food')
    _case(39.207,14.67,.642,.022,.158,.021,GUN)
    for y in (13.75,13.949,15.343,15.543,15.743,15.943,16.143,16.343):
        _case(39.313,y,.152,.017,.028,2.517,'303033')
    block(39.196,13.653,39.436,16.593,F2)


def _bao_box():
    """A six-piece sample pack. Alternating radii form the gathered seam."""
    scarlet = 'AF251D'
    _case(0,0,.497,.476,.294,.026,scarlet)
    for s in (-1,1):
        _case(s*.232,0,.523,.012,.294,.048,scarlet)
        _case(0,s*.141,.523,.452,.012,.048,'CC3425')
    for i in range(6):
        x,y = (i%3-1)*.145, (i//3-.5)*.137
        rings = ((.033,.523,0),(.063,.549,0),(.066,.577,.004),
                 (.05,.602,.006),(.019,.623,.004),(.007,.617,0))
        n = 12
        pts = []
        for j,(r,z,t) in enumerate(rings):
            for k in range(n):
                a = 2*pi*k/n+i*.31+j*.095
                radius = r-t*(k%2)
                pts.append((x+radius*cos(a),y+radius*sin(a),F2+z-.002*(k%2)))
        faces = []
        for j in range(len(rings)-1):
            for k in range(n):
                a,b = j*n+k,j*n+(k+1)%n
                faces.append((a,b,b+n,a+n))
        faces.append(tuple(range(len(pts)-n,len(pts))))
        kit.cur.add(pts,faces,'F2DEBB' if i%2 else 'F8E7C6',1)


def _horai_gifts():
    """Pale cartons with red bands behind the lower sample shelf."""
    for i in range(2):
        z = .714+i*.068
        _case(0,0,z,.333,.202,.052,'F3E3CF')
        _case(0,0,z+.052,.34,.212,.016,'BB2119')
        _case(-.078,-.103,z+.004,.044,.004,.047,'B5392B')
        _case(.034,-.103,z+.024,.143,.004,.009,'A77751')
    _case(0,-.082,.85,.213,.038,.023,'EFE6D5')
    _case(0,-.082,.873,.207,.033,.038,'BD1915')


def _horai():
    """Recessed public face at the left of the north food court entrance.
    The 551 shop photograph and Jay & Meg's frontal view show a red fascia,
    circular sign, long LCD, glazed heated case and boxes. Geometry is fitted
    around the existing kiosks. food_signs.py supplies both food_* textures.
    """
    cx = 31.27
    red = 'AB1814'
    _batch('horai',91)
    _case(cx,14.995,3.676,4.82,5.8,CEILING-3.676,'wall:B9BCBC')
    _case(cx,12.114,3.622,4.807,.062,.074,'302C2A')
    _case(cx,12.935,3.581,4.608,1.637,.095,'E6E0D3')
    for s in (-1,1):
        x = cx+s*2.359
        _case(x,14.995,0,.102,5.8,3.676,'wall:DDD3C4')
        _case(x,12.089,0,.088,.022,3.622,'39302A')
        _case(x-s*.055,13.212,0,.016,2.217,.124,BRONZE)
        _stop(x,14.986,.126,5.818)
    for j in range(5):
        _case(29.335+.967*j,12.938,3.565,.956,1.601,.016,'ECE3D7')
    # The artwork is shared with the food atlas. The fascia has no black
    # frame around the white wordmark, unlike the suspended menu below.
    _case(cx,15.624,2.487,4.614,3.921,1.188,'wall:A3231B')
    _case(cx,13.636,2.481,4.611,.071,1.081,red)
    _case(cx,13.619,2.448,4.615,.051,.033,'78211D')
    sign((30.602,13.597,F2+3.022),1.315,.925,FRONT,'food_lit_horai')
    # The suspended display is above the showcase, clear of the queue.
    for x in (30.177,31.59,33.037):
        _post(x,14.54,2.435,2.487,.021,STEEL)
    _case(31.584,14.53,1.865,3.121,.116,.57,AL)
    _case(31.584,14.463,1.874,3.107,.021,.552,'42372E')
    sign((31.584,14.448,F2+2.15),3.035,.531,FRONT,'food_lcd_horai')
    _post(29.477,14.548,2.382,2.488,.019,AL)
    for y,d,r,tone in ((14.539,.111,.241,STEEL),(14.475,.021,.221,'light:FFF7DC')):
        tube((29.477,y+d/2,F2+2.145),(29.477,y-d/2,F2+2.145),r,tone,24)
    for j in range(8):
        a = j*pi/4
        beam((29.477+.032*cos(a),14.46,F2+2.145+.032*sin(a)),
             (29.477+.128*cos(a+.16),14.46,F2+2.145+.128*sin(a+.16)),.006,.011,'D2AA71')
    # Back wall: herringbone tile, brushed steel hatch and bamboo trays.
    _case(cx,17.609,0,4.61,.57,2.565,'wall:DED2BE')
    _case(cx,16.992,0,4.577,.702,.932,STEEL)
    _case(cx,16.97,.932,4.593,.748,.04,AL)
    _case(30.039,17.216,.979,1.892,.205,1.442,GUN)
    _case(30.039,17.106,1.005,1.798,.035,1.37,'332D29')
    for x in (29.559,30.48):
        for j in range(5):
            z = .972+j*.132
            _case(x,16.982,z,.635,.41,.115,'BC8045' if j%2 else 'CE9252')
            _case(x,16.973,z+.115,.658,.43,.017,'906037')
            _case(x,16.774,z+.055,.134,.018,.031,'6E4830')
    for i in range(18):
        x=31.072+.134*i
        for j in range(6):
            z=1.048+.213*j
            beam((x,17.316,F2+z),(x+.134,17.316,F2+z+(.092 if i%2==0 else -.092)),
                 .007,.007,'B3A38B')
    # A glazed counter encloses forward samples and a raised shelf. Keep
    # the work aisle behind the counter out of the public walk graph.
    _case(cx,14.788,0,4.582,.736,.092,GUN)
    _case(cx,14.788,.092,4.602,.734,.378,'E5D9C8')
    _case(cx,14.786,.47,4.605,.757,.027,'F6E7CC')
    _case(cx,14.782,.96,4.61,.784,.038,STEEL)
    _case(cx,14.778,.998,4.616,.798,.023,'EFE1C9')
    _case(cx,15.067,.497,4.573,.147,.463,'B42521')
    _case(cx,14.878,.497,4.561,.231,.2,'CF6746')
    _case(cx,14.867,.697,4.569,.269,.017,'F4DAC0')
    for i in range(5):
        x=29.001+1.1345*i
        _case(x,14.398,.091,.026,.029,.868,STEEL)
        if i<4:
            # This is one cover sheet, in four panels between the rails.
            quad((x+.013,14.395,F2+.497),(x+1.1215,14.395,F2+.497),
                 (x+1.1215,14.395,F2+.96),(x+.013,14.395,F2+.96),'glass:E6EAE7')
    # Terminal and receipt printer at opposite ends of the service top.
    for x in (29.665,32.872):
        _case(x,14.939,1.021,.295,.203,.029,DARK)
        _case(x,14.962,1.05,.118,.077,.188,SHADOW)
        _case(x,14.919,1.17,.314,.067,.211,BLACK)
        _case(x,14.88,1.265,.255,.016,.053,'283E41')
        _case(x,14.869,1.286,.147,.009,.01,READY)
        _case(x+.263,14.985,1.021,.165,.188,.137,'EBE5DA')
        _case(x+.263,14.885,1.121,.127,.013,.018,DARK)
    # Takeaway cartons and the folded bundle of bags beside the till.
    for i in range(3):
        x,z = 30.476+.009*(i%2),1.021+.081*i
        _case(x,14.939,z,.328,.203,.06,'F5EDDE')
        _case(x,14.939,z+.06,.339,.214,.021,'B9271A')
        _case(x-.101,14.833,z+.007,.051,.013,.046,'BA251C')
    _case(32.343,14.991,1.021,.374,.191,.076,'B9251C')
    for i in range(9):
        y = 14.914+.019*i
        _case(32.344,y,1.097,.317,.016,.158+i%3*.022,'F1ECE3' if i%2 else 'E1DBD1')
    # Customer trays sit on the case and retain a dark rolled edge.
    for x in (30.036,32.78):
        _mould(x,14.578,1.021,.258,.167,.013,.024,'244573')
        _mould(x,14.578,1.034,.231,.143,.002,.021,'6A8DAF')
    block(28.956,14.377,33.584,17.895,F2)
    _repeat('horai.buns',[(29.34+.549*i,14.578) for i in range(8)],_bao_box,13)
    _repeat('horai.gifts',[(29.413+.413*i,14.868) for i in range(10)],_horai_gifts,22)
    _batch('lights.horai',65)
    for x in (29.421,30.648,31.887,33.121):
        _post(x,12.927,3.548,3.565,.067,'light:FFF3DA',10)
        _post(x,16.243,2.46,2.487,.062,'light:FFF4DF',10)
    _case(cx,14.553,.936,4.534,.043,.024,'light:FFDBA8')


def _street():
    """Luminous entrance frame, dark vestibule and oak return (IMG_9398)."""
    _street_floor()
    _horai()
    _batch('street',98)
    _case(36.707,14.995,3.01,6.014,5.8,CEILING-3.01,'wall:181A1C')
    _case(36.707,12.065,3.084,5.996,.084,.801,'121414')
    _lit(36.707,11.986,3.483,3.40,.712,'lit_ck_street')
    _case(36.707,12.862,2.802,5.447,1.547,.208,DARK)
    _case(36.707,12.086,2.822,5.435,.047,.241,'light:F2DCC5')
    _case(36.707,13.722,2.574,5.447,.165,.436,'1A191A')
    for s in (-1,1):
        x = 36.707+s*2.864
        _case(x,14.992,0,.281,5.804,3.01,'wall:D0BB9F' if s<0 else '15171A')
        _case(x,12.041,0,.295,.107,3.079,'141716')
        _case(x,11.982,.138,.267,.023,2.895,'light:EED4B7')
        _case(x,11.98,0,.297,.027,.138,BRONZE)
        _case(x-s*.146,12.875,.133,.018,1.516,2.658,'light:F2DAC5')
        _case(x-s*.147,15.316,0,.023,4.98,.132,DARK)
        # Bronze kick plates project 25 mm beyond the reveal.
        block(x-.159,11.966,x+.159,17.895,F2)
    # Unequal translucent panels and fine dark metal reveals overhead.
    for i,(a,b) in enumerate(zip((33.997,35.01,36.57,37.674,38.691),
                                  (35.01,36.57,37.674,38.691,39.417))):
        mid = 12.617 if i%2 else 12.994
        for l,r in ((12.105,mid),(mid,13.634)):
            _case((a+b)/2,(l+r)/2,2.776,b-a-.017,r-l-.017,.026,'light:F6E5CF')
    for i in range(6):
        x = 34.453+.9*i
        for j in range(2):
            _case(x,16.09+j*.906,2.975,.883,.893,.035,'A88158')
    _batch('lights.street',57)
    for x in (34.57,38.844):
        for y in (13.993,15.204,16.63):
            _post(x,y,2.95,2.975 if y>16 else 3.01,.081,'light:FFF4E2',12)
    _street_details()


def _bench():
    """One small bank beneath the public information screens."""
    _case(0,0,.292,2.264,.105,.098,GUN)
    for s in (-1,1):
        _case(.84*s,0,.046,.066,.104,.248,STEEL)
        _case(.84*s,0,.018,.094,.513,.034,STEEL)
        for t in (-1,1):
            _post(.84*s,.203*t,0,.02,.045,DARK)
    for j in range(4):
        x = (j-1.5)*.577
        _mould(x,0,.39,.542,.496,.08,.045,'475665')
        beam((x,.177,F2+.445),(x,.289,F2+.863),.533,.068,'414F5B')
    for s in (-1,1):
        x = s*1.151
        _case(x,.091,.315,.046,.051,.311,STEEL)
        _case(x,-.042,.612,.057,.327,.041,DARK)


def _directory():
    # The airline guide occupies the bay between ANA and the second entrance.
    # Keep an open path from the promenade to the information displays.
    _batch('info',82)
    cx = 72.324
    _case(cx,16.331,0,8.392,3.128,CEILING,'wall:C5C7C7')
    _case(cx,14.735,0,8.37,.068,.147,GUN)
    _case(cx,14.732,3.041,8.39,.077,.079,STEEL)
    block(68.128,14.694,76.52,17.895,F2)
    for i in range(1,6):
        _case(68.128+i*8.392/6,14.756,.147,.012,.027,4.649,'9C9F9E')
    for s in (-1,1):
        x = cx+s*4.152
        _case(x,13.418,0,.084,2.694,CEILING,'wall:ADB2B3')
        _stop(x,13.418,.084,2.694)
        _case(cx+s*2.16,14.732,1.03,.14,.096,1.57,STEEL)
    _case(cx,14.618,.568,5.378,.163,2.408,DARK)
    _case(cx,14.527,.662,5.226,.077,2.238,BLACK)
    for i,key in enumerate(('guide','directory')):
        _lcd(cx+(i-.5)*2.517,14.423,1.864,2.468,1.402,key,.138)
    _case(cx,14.453,.804,4.994,.092,.023,GUN)
    _stop(cx,14.524,5.378,.351)
    seats = [(cx-2.63,12.497),(cx+2.63,12.497)]
    _repeat('bench',seats,_bench,45)
    for x,y in seats:
        _stop(x,y,2.385,.657)
    _batch('lights.info',59)
    for x in (cx-2.,cx+2.):
        _case(x,13.66,4.724,3.64,.166,.076,GUN)
        _case(x,13.66,4.709,3.584,.089,.015,COOL)


def _south_street():
    """Aug 2026 photo 19. Left directory, cantilevered right-hand entrance.
    The host supplies the stone floor, walk and the cut in the y=18 wall.
    Only the left jamb is solid. The entire 6.28 m opening is clear at 3.01 m.
    """
    _batch('street.south',95)
    # From left to right the sign and panel grid end before the open return.
    _case(79.8,14.995,3.047,6.56,5.8,CEILING-3.047,'wall:141719')
    _case(79.8,12.053,3.052,6.554,.09,1.74,'16191B')
    _lit(79.517,11.965,4.234,3.648,.761,'lit_ck_street')
    glow = 'light:F7E4C1'
    panels = (76.837,77.646,78.922,79.917,81.508,82.234)
    for i,(a,b) in enumerate(zip(panels,panels[1:])):
        x,w = (a+b)*.5,b-a-.018
        if i in (1,3):
            for z in (3.034,3.419):
                _case(x,11.978,z,w,.064,.366,glow)
        else:
            _case(x,11.978,3.034,w,.064,.751,glow)
        cut = 12.518 if i%2 else 12.917
        for l,r in ((12.014,cut),(cut,13.414)):
            _case(x,(l+r)*.5,3.01,w,r-l-.016,.037,glow)
    _case(79.536,11.993,3.011,5.43,.187,.02,GUN)
    _case(82.663,12.74,3.011,.81,1.458,.036,'171B1D')
    # The left panel and monitor are recessed inside the jamb. Keep the
    # same flush cut at the back as food.py to avoid a projecting wall edge.
    _case(76.575,14.995,0,.11,5.8,3.047,'17191D')
    _case(76.705,12.723,0,.15,1.338,3.047,'1D2226')
    _case(76.661,12.048,0,.274,.101,3.041,'141616')
    _case(76.666,11.991,1.518,.233,.023,1.448,glow)
    for y in (12.307,12.835,13.224):
        _case(76.789,y,1.519,.022,.021,1.473,'181E23')
    _case(76.792,12.746,1.543,.012,1.294,1.431,glow)
    _case(76.669,15.642,0,.079,4.499,3.046,'191D20')
    _case(76.729,14.79,.34,.055,1.135,2.142,'090F15')
    _case(76.76,14.79,.548,.036,.924,1.583,DARK)
    _case(76.778,14.79,.603,.029,.883,1.455,BLACK)
    sign((76.797,14.79,F2+1.366),.83,1.283,(1,0),'dom_lcd_ck_food')
    _case(76.783,14.79,.488,.014,.207,.034,STEEL)
    _case(76.723,15.645,0,.028,4.49,.14,GUN)
    for i in range(7):
        _case(76.72,15.604+i*.334,.154,.024,.023,2.851,'363536')
    block(76.52,11.979,76.8,13.393,F2)
    block(76.52,13.393,76.737,17.895,F2)
    block(76.709,14.2225,76.798,15.3575,F2)
    _batch('lights.street.south',64)
    for x in (77.654,79.506,81.768):
        for y in (14.383,16.684):
            _post(x,y,3.012,3.047,.074,'light:FFF0D7',12)


def _checkin():
    _street()
    _directory()
    _south_street()
    ana = ((0,1,'tag'),(2,2,'access'),(3,4,'bags'),(5,6,'ticket'),
           (7,7,'transfer'),(8,9,'premium'),(10,11,'groups'))
    jal = ('jlticket','jlticket','jlcheck','jlcheck','jlbag','jlbag',
           'jlbag','jlcheck','jlcheck','jlaccess')
    desks, belts = [], []
    for layout in (('nh',39.76,68.1,12,ana,IVORY,2),
                   ('jl',83.1,106.72,10,jal,OAK,9),
                   ('gk',106.76,114.79,3,('gkdesk',)*3,IVORY,None)):
        d,b = _bank(*layout)
        desks.extend(d)
        belts.extend(b)
    _repeat('belts',belts,_belt,57)
    _repeat('belts.near',belts,_belt_trim,10)
    _repeat('desks.near',desks,_desk_trim,15)
    _repeat('documents.near',[desks[i] for i in (1,3,6,8,11,13,15,18,20)],_supplies,13)

    # Kiosk footprints are separate from the scale trays and queue pylons.
    machines = {
        'auto': [(30.141,11.52),(31.264,11.52),(32.387,11.52)],
        'scale': [(40.482,9.693),(42.571,9.693)],
        'jet': [(108.15,8.923),(109.438,8.923)]}
    for key, locations in machines.items():
        _repeat('kiosk.'+key,locations,lambda: _touch(key,JET if key=='jet' else BLUE),48)
        for x,y in locations:
            _stop(x,y-.017,.646,.653)
    _repeat('kiosk.near',[p for locs in machines.values() for p in locs],_touch_trim,14)
    _repeat('stock.near',machines['scale'][1:],_tag_stock,8)
    # Only this kiosk has a paper leader curling forward over the lip.
    for x,y in machines['scale'][1:]:
        block(x-.124,y-.413,x-.064,y-.332,F2)
    scales = [(x+.843,y-.083) for x,y in machines['scale']]
    _repeat('weigh',scales,_scale,38)
    for x,y in scales:
        _stop(x,y,.89,.713)

    _batch('queue',59)
    for x,y,key in ((40.027,6.992,'tag'),(44.248,6.91,'access'),
                    (47.093,6.791,'bags'),(92.883,6.834,'bags'),(105.85,6.903,'access')):
        _pylon(x,y,key)
    for x,y in ((52.536,7.203),(90.686,7.136),(110.538,7.134)):
        _advisory(x,y)
    routes = []
    # Individual approaches remain open from the promenade. The gaps in the
    # cross belts line up with assistance, bag, regular and group service.
    for color, rows in (
            (BLUE,(44.25,46.853,51.57,56.12,58.534,63.07,67.747)),
            (RED,(83.529,88.029,92.378,99.536,103.795,106.375)),
            ('565A5D',(107.36,110.708,114.317))):
        for i,x in enumerate(rows):
            y = 7.695 if i%2==0 else 7.588
            routes.append(([(x,y),(x,9.389),(x,11.135)],color))
    routes.extend((
        ([(48.784,7.695),(50.157,7.695),(51.57,7.695)],BLUE),
        ([(84.56,7.695),(86.069,7.695)],RED),
        ([(94.199,7.695),(95.858,7.695),(97.52,7.695)],RED),
        ([(96.813,9.389),(98.177,9.389),(99.536,9.389)],RED),
        ([(112.97,7.695),(114.317,7.695)],'565A5D')))
    return _rope(routes)


def _notice_board(x,y):
    """Portrait monitor, at the side of the queue clear of both belts."""
    for u in (x-.252,x+.252):
        for t in (-1,1):
            v = y+t*.179
            tube((u-.026,v,F2+.044),(u+.026,v,F2+.044),.044,DARK,8)
        _case(u,y,.081,.072,.499,.049,STEEL)
        _post(u,y,.13,.846,.022,STEEL)
    _case(x,y,.588,.684,.099,1.155,DARK)
    _lcd(x,y-.082,1.157,.649,1.09,'battery')
    _stop(x,y,.684,.499)


def _planter():
    """Low container and a compact evergreen beside the screening gates."""
    _mould(0,0,0,.352,.358,.049,.026,DARK)
    _mould(0,0,.049,.386,.392,.337,.03,'575857')
    _mould(0,0,.386,.412,.419,.044,.027,'706D64')
    _mould(0,0,.43,.373,.38,.008,.023,'4A372B')
    palette = ('leaf:31502D','leaf:486535','leaf:395932','leaf:657C44','leaf:54713B')
    for i in range(15):
        angle = i*2.39996
        r = .022+.108*(i/15)
        x, y = r*cos(angle),r*sin(angle)
        v = (.48+.186*cos(1.71*i))*(1.-r)
        root = (x*.38,y*.38,F2+.436)
        tip = (x,y,F2+.436+v)
        tube(root,tip,.0053,'5D6A39',5,caps=(False,False))
        for j in range(8):
            t = .36+.09*j
            length = .122+.032*sin(i*4+j*1.2)
            p = kit.add(root,kit.mul(kit.sub(tip,root),t))
            _leaf(p,angle+j*2.40,length,.247*length,.36+.037*j,
                  .341*cos(2*i+j),palette[(i+j//2)%5],.247)


def _cart():
    """Parked green-handled, three-wheel KIX bag cart in the public corral."""
    green = 'metal:357964'
    for x,y in ((-.236,-.307),(.236,-.307),(0,.338)):
        tube((x-.028,y,F2+.084),(x+.028,y,F2+.084),.084,SHADOW,12)
        tube((x-.033,y,F2+.084),(x+.033,y,F2+.084),.052,GUN,8)
        for s in (-1,1):
            beam((x+s*.038,y,F2+.071),(x+s*.038,y-.03,F2+.192),.017,.029,STEEL)
        _post(x,y-.031,.179,.22,.032,GUN,6)
    _case(0,.037,.208,.466,.774,.026,STEEL)
    for j in range(7):
        _case((j-3)*.061,.025,.234,.023,.702,.006,'717F85')
    for s in (-1,1):
        x = s*.24
        tube((x,-.335,F2+.217),(x,.433,F2+.217),.024,AL,6)
        tube((x,-.197,F2+.211),(x,-.407,F2+.994),.022,STEEL)
        tube((x,-.311,F2+.211),(x,-.293,F2+.641),.015,AL,6)
        for z in (.669,.887):
            tube((x,-.335,F2+z),(x,.013,F2+z),.012,STEEL,6)
        for y in (-.308,-.153,.013):
            _post(x,y,.67,.889,.009,STEEL,6)
    for y,z,r,mat in ((-.422,.995,.028,green),(.429,.223,.029,green),
                      (-.424,.928,.012,DARK),(-.314,.272,.014,AL),
                      (-.324,.668,.016,STEEL),(.013,.669,.016,STEEL),
                      (-.324,.887,.016,STEEL),(.013,.887,.016,STEEL)):
        tube((-.262,y,F2+z),(.262,y,F2+z),r,mat,8)
    for x in (-.178,-.119,-.06,0,.06,.119,.178):
        _case(x,.015,.666,.01,.01,.217,STEEL)
        _case(x,-.15,.663,.009,.335,.011,STEEL)
    _case(0,-.334,.673,.441,.026,.209,green)
    _case(0,-.351,.696,.404,.013,.031,AL)


def _corral():
    # Trolley banks are visible from the ANA queue in IMG_6463. Approximate
    # their location at the side return, outside the wheelchair approach.
    carts = [(137.69,16.942),(138.378,16.997),(139.066,16.951),(139.754,16.982)]
    _repeat('trolley',carts,_cart,29)
    for x,y in carts:
        _stop(x,y,.562,.926)
    _batch('corral',48)
    for x in (137.236,140.214):
        for y in (16.39,17.533):
            _post(x,y,0,.027,.082,GUN)
            _post(x,y,.027,.798,.026,STEEL)
        for h in (.264,.797):
            tube((x,16.386,F2+h),(x,17.533,F2+h),.026,AL)
        _stop(x,16.961,.164,1.307)
    for h in (.264,.797):
        tube((137.236,17.533,F2+h),(140.214,17.533,F2+h),.023,STEEL)
    _stop(138.725,17.533,2.978,.046)


def _basket_rack():
    # Stacked grey trays on a low rolling rack to the right in IMG_6466.
    for x in (-.342,.342):
        for y in (-.245,.245):
            tube((x-.021,y,F2+.047),(x+.021,y,F2+.047),.047,DARK)
            _post(x,y,.047,.139,.019,GUN)
            _post(x,y,.139,1.482,.015,STEEL)
        tube((x,-.245,F2+1.483),(x,.245,F2+1.483),.015,AL)
    _case(0,0,.127,.739,.553,.049,DARK)
    for j in range(10):
        z = .176+.121*j
        _case(0,0,z,.679,.486,.031,AL)
        _mould(0,0,z+.031,.589,.441,.073,.026,'77828C' if j%3 else '64717C')
        _mould(0,0,z+.104,.619,.453,.016,.026,'B0B6BA')
        _case(0,-.223,z+.068,.173,.011,.022,'4D565F')


def _portal():
    """A separate priority opening to the left of the main bank, IMG_6466."""
    _batch('portal',90)
    for a,b in ((115.2,122.2),(124.59,125.95),(132.35,143.8)):
        x = (a+b)/2
        _case(x,18.206,0,b-a,.412,CEILING,'wall:C8CBCA')
        _case(x,17.978,0,b-a-.014,.046,.138,GUN)
        _stop(x,18.183,b-a,.458)
    for a,b in ((122.2,124.59),(125.95,132.35)):
        for x in (a+.031,b-.031):
            _case(x,18.19,0,.062,.463,2.395,AL)
            _stop(x,18.19,.062,.463)
        _case((a+b)/2,18.206,2.426,b-a,.412,CEILING-2.426,'wall:C8CBCA')
        _case((a+b)/2,18.109,2.395,b-a,.32,.031,AL)
    for i in range(23):
        x = 115.8+1.237*i
        if not (122.17<x<124.64 or 125.91<x<132.4):
            _case(x,17.993,.138,.012,.017,CEILING-.138,'969E9F')
        else:
            _case(x,17.993,4.552,.012,.017,.248,'969E9F')
    _case(127.339,17.992,3.279,11.173,.096,1.174,DARK)
    _lit(127.339,17.868,3.866,11.38,1.354,'way_ck_entry',.197)
    _case(123.395,17.973,2.564,2.163,.087,.574,DARK)
    _lit(123.395,17.876,2.835,2.27,.683,'way_ck_priority',.127)
    _case(129.15,17.938,2.433,4.048,.139,.75,DARK)
    for j,key in enumerate(('trays','help','directory')):
        _lcd(127.807+j*1.343,17.794,2.812,1.331,.751,key,.149)
    for x in (125.254,132.88):
        _case(x,17.966,1.235,.621,.073,.364,AL)
        _face(x,17.923,1.417,.571,.322,'lcd_ck_help')
        block(x-.3105,17.923,x+.3105,17.955,F2)

    # The entry posts below each screen frame four open positions.
    pedestals = [(x,16.655) for x in (126.15,127.65,129.15,130.65,132.15)]
    _repeat('reader',pedestals,_reader,55)
    for x,y in pedestals:
        _stop(x,y,.348,1.185)
    _batch('portal.queue',60)
    _advisory(132.666,14.711)
    _case(120.784,16.58,0,1.47,.787,1.013,OAK)
    _case(120.784,16.539,1.013,1.519,.918,.043,IVORY)
    _case(120.784,16.151,0,1.468,.053,.127,STEEL)
    _case(120.784,16.143,.918,1.462,.027,.027,BRONZE)
    _case(121.138,16.565,1.056,.312,.127,.099,DARK)
    _case(121.138,16.504,1.154,.437,.06,.259,SHADOW)
    _stop(120.784,16.539,1.519,.918)
    _notice_board(125.262,12.29)

    # The straight portion of the centre aisle is kept at x=128.4 so
    # the arrival of the 2F bridge path can be checked without teleporting.
    paths = []
    for x in (122.455,124.334,126.15,127.65,129.15,130.65,132.15):
        v = 15.849 if 125<x<133 else 17.39
        start = 9.376 if x in (122.455,124.334,127.65,129.15) else 13.861
        n = 4 if start<10 else 2
        paths.append(([(x,start+(v-start)*i/n) for i in range(n+1)],
                      '2C2B32' if x<125 else '365274'))
    paths.extend((
        ([(132.15,13.861),(133.975,13.861),
          (135.8,13.861),(137.62,13.861),(139.42,13.861)],'365274'),
        ([(131.02,9.376),(132.664,9.376),
          (134.421,9.376),(136.178,9.376),(137.935,9.376),
          (139.692,9.376),(141.449,9.376),(141.449,11.606),
          (141.449,13.861),(141.449,15.963)],'365274'),
        ([(131.292,11.61),(133.111,11.61),(134.93,11.61),
          (136.749,11.61),(138.568,11.61),(140.01,11.61)],'365274')))
    posts = _rope(paths)
    _corral()
    plants = [(121.864,16.948),(133.131,16.902)]
    _repeat('plants',plants,_planter,46)
    for x,y in plants:
        # Outermost leaves extend slightly past the aluminium base.
        block(x-.206,y-.225,x+.222,y+.21,F2)
    racks = [(134.071,16.977),(134.943,16.977)]
    _repeat('bins',racks,_basket_rack,41)
    for x,y in racks:
        _stop(x,y,.739,.553)
    # Continue the host 3.6 m grid across the only two bays with no desk
    # bulkhead. The rest of this row is lit by recessed counter soffits.
    _batch('lights.portal',90)
    for i in range(8):
        x = 117.+3.6*i
        for y in (13.18,16.78):
            tube((x,y,F2+4.769),(x,y,F2+4.8),.097,DARK,10,caps=(True,False))
            tube((x,y,F2+4.765),(x,y,F2+4.769),.081,COOL,10,caps=(True,False))
    return posts


def _reader():
    _mould(0,0,0,.348,1.185,.074,.076,DARK)
    _mould(0,0,.074,.313,1.115,.788,.061,AL)
    _case(0,-.557,.397,.147,.018,.174,'264057')
    _case(0,-.569,.445,.087,.011,.019,READY)
    _case(0,-.569,.477,.05,.011,.011,READY)
    _mould(0,0,.862,.335,1.148,.074,.064,'425268')
    _case(0,-.29,.936,.241,.229,.043,SHADOW)
    _case(0,-.315,.979,.173,.105,.011,'547790')
    _case(0,-.111,.936,.209,.092,.212,STEEL)
    _case(0,-.14,1.111,.235,.138,.085,BLACK)
    _case(0,-.211,1.142,.155,.008,.011,READY)
    _case(0,.438,.936,.257,.087,.079,'30598B')


def _tray(x,y,z):
    """Shallow, hollow tray on the handling surface."""
    _mould(x,y,z,.596,.463,.017,.033,'8E9DA9')
    _mould(x,y,z+.017,.569,.44,.007,.024,'B6C1C8')
    for s in (-1,1):
        _case(x+s*.291,y,z+.017,.014,.456,.084,'95A5AF')
        _case(x,y+s*.223,z+.017,.564,.015,.084,'A6B6C0')
        _case(x+s*.291,y,z+.101,.024,.469,.011,'CAD2D4')
        _case(x,y+s*.223,z+.101,.558,.024,.011,'CAD2D4')


def _lane():
    """15 m from first shelf to reclaim end. Repeated six times."""
    bx = -1.633
    # The white wrapping cabinet has separate, open passenger cubbies.
    _case(bx,7.5,0,1.35,LANE_LENGTH,.121,GUN)
    _case(bx-.329,7.5,.121,.709,LANE_LENGTH,.603,IVORY)
    _case(bx+.03675,7.5,.121,.0225,LANE_LENGTH,.603,'97A0A6')
    _case(bx+.368,7.5,.124,.64,LANE_LENGTH,.046,IVORY)
    _case(bx+.368,7.5,.352,.64,LANE_LENGTH,.038,LIP)
    _case(bx+.368,7.5,.573,.64,LANE_LENGTH,.038,LIP)
    for y in (.045,1.42,2.795,4.17,5.545,9.455,10.83,12.205,13.58,14.955):
        _case(bx+.372,y,.17,.626,.067,.554,'E0E4E2')
    _case(bx,7.5,.724,1.411,LANE_LENGTH,.059,IVORY)
    for y in (.088,14.912):
        _case(bx,y,.12,1.386,.174,.603,IVORY)
        _case(bx,y,.8,1.423,.177,.067,AL)
    for s in (-1,1):
        _case(bx+s*.674,7.5,.783,.061,14.656,.058,STEEL)
        _case(bx+s*.672,7.5,.841,.055,14.656,.018,AL)
    _case(bx,7.5,.782,1.263,14.65,.014,'565D61')
    # Navy portals and light outer shells are abstractions of the housings
    # in the operator's photo. No interior moving parts are represented.
    for s in (-1,1):
        _case(bx+s*.697,7.5,.8,.133,3.437,1.131,'D6DBDA')
        _case(bx+s*.697,7.5,.823,.145,3.198,.071,STEEL)
    _case(bx,7.5,1.761,1.532,3.438,.302,IVORY)
    _case(bx,7.5,.801,1.239,3.221,.96,'242D32')
    _case(bx,7.5,.132,1.522,3.647,.652,IVORY)
    for y in (5.738,9.262):
        for s in (-1,1):
            _case(bx+s*.689,y,.753,.145,.102,1.156,'245384')
        _case(bx,y,1.786,1.233,.102,.124,'245384')
        _case(bx,y,1.922,1.524,.087,.071,AL)
    # Walk-through surround. Neutral open state for both walking directions.
    for s in (-1,1):
        _case(s*.69,7.5,0,.184,.772,.085,DARK)
        _case(s*.69,7.5,.085,.152,.694,2.219,'315C89')
        _case(s*.69,7.145,.117,.115,.033,2.103,'D1D9DE')
        _case(s*.69,7.856,.117,.115,.031,2.103,'D1D9DE')
        _case(s*.69,7.122,1.925,.037,.022,.176,READY)
    _case(0,7.5,2.217,1.221,.693,.122,'30547D')
    _case(0,7.5,2.339,1.534,.699,.064,AL)
    _case(0,7.135,2.247,.213,.047,.047,READY)


def _lane_near():
    bx = -1.633
    for start in (.263,9.408):
        for i in range(36):
            y = start+.1516*i
            tube((bx-.648,y,F2+.818),(bx+.648,y,F2+.818),.022,
                 STEEL if i%3 else GUN,6,caps=(False,False))
    for i,y in enumerate((.762,2.147,3.503,4.891,10.164,11.497,12.886,14.265)):
        if i<4 or i==6:
            _tray(bx+.189,y,.84)
        for k,z in enumerate((.17,.39)):
            if (i+k)%3:
                _tray(bx+.359,y,z)
        _case(bx+.69,y,.579,.011,.211,.025,'4C6E97')
    for y in (5.695,9.305):
        for i in range(14):
            _case(bx+(i-6.5)*.085,y,1.063,.079,.014,.744,
                  '222B32' if i%2==0 else '2F3940')


def _security():
    line = [(x,LANE_START) for x in LANES]
    _repeat('smart',line,_lane,63)
    _repeat('smart.near',line,_lane_near,19)
    _batch('partition',70)
    # Close actual gaps beside the fixtures. Transparent dividers sit in
    # metal shoes, each with a visible rail and contrasting safety stripe.
    y = LANE_START+7.5
    start = 115.2
    for x in (*LANES,None):
        end = x-2.4025 if x is not None else 143.8
        w = end-start
        u = (start+end)/2
        _case(u,y,0,w,.115,.157,STEEL)
        _case(u,y,.157,w,.023,1.434,'glass:A0C5C7')
        _case(u,y,1.591,w,.071,.053,STEEL)
        _case(u,y,1.122,w-.012,.029,.043,'F4F4F2')
        _stop(u,y,w,.115)
        if x is None:
            break
        # 1.196 m clear at the narrowest part of every passenger lane.
        _stop(x-1.633,LANE_START+7.5,1.426,LANE_LENGTH)
        _stop(x-1.633,y,1.539,3.655)
        for s in (-1,1):
            _stop(x+s*.69,y,.184,.772)
        start = x+.782
    # The 2022 opening photo also shows timber cladding and a grey pier.
    for x in (116.01,142.869):
        _case(x,26.407,0,.641,.687,CEILING,'wall:ACAFAE')
        _case(x,26.407,0,.691,.737,.164,GUN)
        _stop(x,26.407,.691,.737)
    for i in range(14):
        _case(115.255,19.21+i*1.334,0,.102,1.329,3.082,
              ('wall:D1AF8A','wall:C9A684','wall:CFAC89')[i%3])
    _case(115.321,27.88,0,.034,18.674,.142,BRONZE)
    _case(115.318,27.88,3.021,.034,18.674,.048,WARM)
    _stop(115.271,27.88,.134,18.674)


def build():
    """Called once from domestic.build() after the host floor is in place."""
    posts = _checkin()+_portal()
    _repeat('posts',posts,_stanchion,50)
    _security()
    # Frame the ANA check-in lightbox. A straight-on view at this point
    # crops the neighbouring international transfer legend mid-word.
    spot('domCheckin','2F · 国内线值机',55.9,5.21,F2,-47.5,.4)
    spot('domDrop','2F · 国内线托运',42.34,7.18,F2,10,-12)
    spot('domSecurity','2F · 国内线安检',128.4,7.4,F2,-4,4)
