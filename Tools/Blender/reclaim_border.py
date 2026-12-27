"""Passenger-side inspection counters for the August 2026 walkthrough.

Osaka Customs shows a central paper area, electronic areas on both
sides, two kinds of channel a/d and b/c, and the kiosk and gate casings:
https://www.customs.go.jp/osaka/kanku_t1_tetsuzuki.pdf#page=7
https://www.customs.go.jp/osaka/news/news_pdf/gyoseikon_shiryou2_kanshi.pdf#page=6
https://jpn.nec.com/press/202503/20250325_02.html (equipment renewal)
https://www.customs.go.jp/osaka/news/images/ugoki_20201002_2.jpg
The last source is a 2020 view; only the finishes and blue markings are
retained. The green and red desk lights follow JAL's arrival guide:
https://www.jal.co.jp/jp/ja/inter/airport/kix/info/
The desk numbers 14 and 16, steel tray and retractable red belts can be
seen in https://abc-magazine.asahi.co.jp/post-74683/ . Lane pitch, other
numbers, quantities, open leaves and all poses are illustrative.
"""
from math import pi, cos, sin
import kit
from kit import batch, block, duplicate, beam, tube, quad
from reclaim_layout import (
    F1, CENTRE, BACK, CEILING, SILVER, SATIN, PEWTER, GRAPHITE, COAL,
    SHELL, WHITE, LINER, GREEN, GLASS, piece, pole, face, stripe,
    footprint, pendant, decal,
)

BANKS = (-86.4,14.4)
INSPECTION = 12.42
DESKS = (-73.4,-69.,-64.6,-60.2,-55.8,-51.4,-47.,-42.6,-38.2,
         -33.8,-29.4,-25.,-20.6,-16.2,-11.8,-7.4,-3.,1.4)
PAPER = 'EADDA3'
LANGUAGES = ('jp','zh','en','ko')
BELT = 'B72E42'
ORANGE = 'light:F86341'
CLOUD = 'wall:EBEBE6'


def _quarantine(x,y,d):
    """Front at y, facing +Y in the south and -Y in the middle.

    KIX sign and literature case (terminal unspecified) MAFF Dec 2024 p.6:
    https://www.maff.go.jp/pps/j/guidance/pps_info/attach/pdf/index-18.pdf#page=6
    T1 posters and counter finishes:
    https://www.maff.go.jp/aqs/topix/attach/pdf/mizugiwa-39.pdf
    https://abc-magazine.asahi.co.jp/post-74683/
    https://www.maff.go.jp/j/pr/aff/2311/img/spe_1_03/pt04_ph01.jpg
    The last general illustration informs the animal sign only.
    """
    name = 'central' if d<0 else 'south'
    batch('reclaim.quarantine.'+name,136)
    def p(dx,v,z,w,depth,h,mat):
        piece(x+dx,y+d*v,z,w,depth,h,mat)
    def label(dx,v,z,w,h,key):
        face(x+dx,y+d*v,z,w,h,key,(0,d))
    if d<0:
        length = BACK-y
        piece(x,y+length/2,CEILING/2,11.76,length,CEILING,LINER,caps=(False,False))
        footprint(x,y+length/2,11.844,length)  # include both kick plates
        for s in (-1,1):
            u = x+s*5.88
            piece(u+s*.021,y+length/2,.105,.042,length,.21,PEWTER)
            for z in (1.14,2.281,3.422):
                piece(u+s*.005,y+length/2,z,.01,length,.014,'85898B')
            for i in range(1,9):
                piece(u+s*.004,y+i*2.4,2.35,.008,.009,4.7,'888D91')
            # In the #5 photograph the turn arrow sits over a personnel
            # door and a bank of notices. The far side is inferred.
            # https://ameblo.jp/greenrose1/entry-12957002739.html
            piece(u+s*.014,y+1.36,3.08,.021,2.662,1.162,GRAPHITE)
            face(u+s*.028,y+1.36,3.08,2.62,1.124,
                 'way_1_4' if s>0 else 'way_5_8',(s,0))
            piece(u+s*.015,y+.763,1.165,.022,1.281,2.33,GRAPHITE)
            piece(u+s*.029,y+.763,1.14,.009,1.211,2.28,LINER)
            piece(u+s*.044,y+1.227,1.042,.023,.079,.185,SILVER)
            piece(u+s*.072,y+1.167,1.06,.044,.193,.032,PEWTER)
            footprint(u+s*.068,y+1.16,.055,.221)
            for j in range(4):
                face(u+s*.015,y+1.813+j*.56,1.785,.498,.702,
                     'print_'+('food' if j in (0,3) else 'fruit'),(s,0))
    p(0,.033,2.313,11.72,.066,4.626,'wall:C7C9C6')
    p(0,.079,1.839,11.7,.026,1.263,CLOUD)
    p(0,.182,3.437,11.737,.364,.195,SATIN)
    p(0,.256,3.328,11.61,.111,.023,'light:FFF4DC')
    for z in (.996,2.465,3.914):
        p(0,.068,z,11.72,.005,.012,'7E8386')
    for j in range(-2,3):
        p(j*2.34,.071,3.486,.008,.01,2.018,'8E9393')
    # The personnel door and its jamb sit between the two work areas.
    p(0,.107,1.197,1.052,.034,2.394,GRAPHITE)
    p(0,.137,1.164,.981,.043,2.328,LINER)
    p(.368,.174,1.024,.181,.046,.023,SILVER)
    for s in (-1,1):
        u = s*3.147
        key = 'plant' if s<0 else 'animal'
        kit.lightbox((x+u,y+d*.192,F1+2.895),2.787,.738,(0,d),
                     'reclaim_way_'+key,depth=.202,trim=.028)
        # White worktop, stainless foot and an inset notice under the lip.
        p(u,2.102,.127,5.096,.754,.254,PEWTER)
        p(u,2.102,.57,5.142,.803,.66,CLOUD)
        p(u,2.102,.936,5.209,.921,.076,WHITE)
        p(u,2.557,.898,5.187,.021,.023,SATIN)
        footprint(x+u,y+d*2.102,5.209,.934)  # include the edge of the tray
        label(u,2.511,.579,1.983,.417,'panel_'+key)
        # The lateral work surface joins the front counter back to the wall.
        p(s*5.38,.87,.448,.619,1.528,.896,LINER)
        p(s*5.38,.87,.933,.658,1.528,.079,WHITE)
        footprint(x+s*5.38,y+d*.87,.66,1.55)
        for j in range(3):
            label(u+s*(.152+.61*j),.096,1.819,.529,.769,
                  'print_'+('food' if (j==1)==(s<0) else 'fruit'))
        # Rows of illustrated leaflets in acrylic pockets.
        for k in range(3):
            a = u-s*(.5+k*.321)
            for j in range(2):
                p(a,.139+j*.023,1.452+j*.209,.282,.079,.149,CLOUD)
                label(a,.185+j*.023,1.492+j*.209,.242,.184,'print_leaflet')
                p(a,.199+j*.023,1.405+j*.209,.302,.023,.042,SILVER)
        p(u+s*1.55,2.092,1.191,.358,.071,.437,PEWTER)
        label(u+s*1.55,2.134,1.205,.328,.39,'print_'+('fruit' if s<0 else 'food'))
        p(u+s*1.55,2.091,.992,.391,.235,.036,PEWTER)
        for k in (-1,1):
            a = u+s*.45+k*.693
            pole(x+a,y+d*1.889,.974,1.858,.014,PEWTER)
        a,b = x+u+s*.45-.689,x+u+s*.45+.689
        v = y+d*1.889
        quad((a,v,F1+1.252),(b,v,F1+1.252),(b,v,F1+1.841),(a,v,F1+1.841),GLASS)
        # Low scanner and a tray on the clear end of the public desk.
        p(u-s*1.571,2.084,1.038,.528,.526,.128,SILVER)
        p(u-s*1.571,2.084,1.11,.461,.467,.016,GRAPHITE)
        p(u-s*1.571,2.106,1.121,.398,.38,.006,COAL)
        p(u-s*.924,2.078,1.011,.521,.376,.074,'DCE0DD')
        p(u-s*.924,2.078,1.053,.479,.343,.01,'AAB9BD')
    # The slider opening is staff-side. A low return keeps its face
    # behind the public counters, without a freestanding invisible wall.
    p(0,2.096,.411,1.153,.07,.822,SHELL)
    p(0,2.096,.838,1.158,.094,.031,PEWTER)
    footprint(x,y+d*2.096,1.16,.094)
    # The U-shaped counter and its latched panel enclose one staff zone.
    # Its floor cannot be reached from any public passenger aisle.
    footprint(x,y+d*1.048,11.38,2.096)
    footprint(x,y+d*.09,11.72,.18)


def _table():
    """Writing tables seen below the descending flight and near the desks.
    https://voyage.pen-and.co.jp/br132-report/
    https://money.udn.com/money/story/5599/8665324 (Apr 2025, last image)
    """
    for u in (-1.621,0,1.621):
        piece(u,0,.496,.093,1.141,.992,LINER,caps=(False,True))
        piece(u,0,.048,.155,1.163,.096,PEWTER)
    piece(0,0,1.021,3.401,1.23,.092,CLOUD)
    piece(0,0,1.071,3.345,1.183,.008,'C7C2B0')
    piece(0,0,1.158,3.336,.077,.165,GRAPHITE)
    for side in (-1,1):
        for j,lang in enumerate(LANGUAGES):
            x = (j-1.5)*.802
            piece(x,side*.137,1.093,.611,.204,.036,COAL)
            key = 'print_form' if lang=='jp' else 'print_form_'+lang
            for k in (-1,1):
                u = x+k*.143
                for n in range(3):
                    v = side*(.066+n*.064)
                    h = .243-.042*n
                    piece(u,v,1.111+h/2,.25,.054,h,PAPER)
                    # The tops of successive pages remain visible above
                    # the black stepped organiser, even behind the front row.
                    piece(u,v+side*.029,1.111+h-.018,.248,.004,.036,'F3E9BB')
                    piece(u,v+side*.031,1.111+h-.032,.221,.002,.003,'927E59')
                    if n==2:
                        face(u,v+side*.034,1.19,.236,.156,key,(0,side))
            # The printed face is the top of the 3 mm laminated guide.
            # Only its edges run down to the writing mat at 1.075 m.
            piece(x-.053,side*.423,1.0765,.494,.295,.003,'D1C6AA',caps=(False,False))
            decal(x-.053,side*.423,1.078,.494,.295,'print_example',2 if side>0 else 0)
            # Leave the example clear. Rest the lowest edge of the seven-
            # sided barrel on the bare mat beside it, with the nib raised.
            barrel = 1.075+.009*sin(4*pi/7)
            piece(x+.287,side*.212,1.119,.027,.034,.016,GRAPHITE,caps=(False,True))
            start = (x+.287,side*.212,F1+1.127)
            for dx,dy,z in ((.304,.29,1.088),(.343,.325,1.077),
                            (.354,.399,1.079),(.313,.463,barrel)):
                end = (x+dx,side*dy,F1+z)
                beam(start,end,.004,.004,'22232C')
                start = end
            tip = x+.235,side*.378,F1+barrel
            tube(start,tip,.009,GRAPHITE,7)
            tube(tip,(x+.219,side*.361,F1+barrel),.004,SILVER,6,caps=(False,True))
    for j,key in enumerate(LANGUAGES):
        u = (j-1.5)*.802
        piece(u,0,1.41,.276,.023,.127,LINER)
        piece(u,.001,1.283,.013,.018,.13,PEWTER)
        for side in (-1,1):
            face(u,.014*side,1.41,.264,.117,'panel_lang_'+key,(0,side))


def _casting(x,y,z,w,d,h,r,mat, *, vertical=False, slope=0, caps=(True,True)):
    """Rounded injection-moulded housings. Vertical ones face +Y."""
    a,b,c = (w/2,h/2,d/2) if vertical else (w/2,d/2,h/2)
    assert 0<r<min(a,b)
    def ring(t):
        points = []
        for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for k in range(4):
                angle = pi*(j/2+k/6)
                u = sx*(a-r)+r*cos(angle)
                v = sy*(b-r)+r*sin(angle)
                points.append((x+u,y-t,F1+z+v) if vertical else
                              (x+u,y+v,F1+z+t-slope*v))
        return points
    n = 16
    faces = [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    if caps[0]:
        faces.append(tuple(reversed(range(n))))
    if caps[1]:
        faces.append(tuple(range(n,2*n)))
    kit.cur.add(ring(-c)+ring(c),faces,mat,n)


def _kiosk():
    # March 2026 Customs guide p.8, front view of A03. The span of the
    # casing above the portrait screen is 59% of the work surface in that
    # view. Sloping tray and curved privacy fins from the NEC press photo:
    # https://www.watch.impress.co.jp/docs/news/1672567.html
    _casting(0,-.011,.009,.51,.645,.018,.026,GRAPHITE,caps=(False,True))
    _casting(0,-.01,.04,.391,.602,.044,.14,CLOUD)
    _casting(0,-.076,.268,.338,.321,.412,.038,CLOUD,caps=(False,False))
    _casting(0,-.076,.479,.336,.319,.01,.037,LINER,caps=(False,False))
    _casting(0,-.076,.693,.338,.321,.418,.038,CLOUD,caps=(False,False))
    slope = .157
    _casting(0,.028,.916,.778,.636,.086,.092,CLOUD,slope=slope)
    _casting(0,-.165,1.315,.453,.156,.699,.028,CLOUD,vertical=True)
    piece(0,-.084,1.299,.27,.021,.46,COAL)
    face(0,-.07,1.299,.249,.434,'lcd_kiosk',(0,1))
    for s in (-1,1):
        piece(s*.187,-.079,1.287,.05,.024,.163,GRAPHITE)
        # A translucent D-shaped cheek runs from the tray to the hood.
        edge = []
        for i in range(11):
            t = pi*i/10
            v = -.109+.235*sin(t)
            edge.append((s*(.218+.098*(v+.116)),v,F1+1.30-.292*cos(t)))
        for a,b in zip(edge,edge[1:]):
            quad((s*.214,-.133,a[2]),a,b,(s*.214,-.133,b[2]),GLASS)
            quad(a,(a[0]+s*.006,a[1],a[2]),(b[0]+s*.006,b[1],b[2]),b,'649CAA')
        _casting(s*.288,-.15,1.025,.153,.079,.153,.034,CLOUD,vertical=True)
        _casting(s*.288,-.107,1.046,.107,.012,.087,.021,PEWTER,vertical=True)
    _casting(0,-.163,1.718,.46,.163,.411,.053,SATIN,vertical=True)
    _casting(0,-.076,1.718,.453,.014,.403,.051,'20232A',vertical=True)
    _casting(0,-.066,1.904,.162,.008,.018,.008,GREEN,vertical=True)
    piece(0,-.068,1.726,.032,.007,.143,'171B20')
    tube((0,-.065,F1+1.692),(0,-.059,F1+1.692),.012,'10202B',8)
    # Centre black glass and shallow white tray. Match the pitch so the
    # scanner, right recess and two small thumb rests touch the counter.
    for x,y,w,d,mat in ((.073,.166,.233,.235,GRAPHITE),(-.142,.166,.139,.181,SILVER),
                        (-.302,.137,.062,.053,COAL),(.302,.137,.062,.053,COAL)):
        z = .959-slope*(y-.028)
        _casting(x,y,z+.004,w,d,.008,.012,mat,slope=slope,caps=(False,True))
        if abs(x)<.2:
            _casting(x,y,z+.01,w-.027,d-.026,.004,.009,
                     '181B20' if x>0 else WHITE,slope=slope,caps=(False,True))


def _reader():
    # Transparent rails and white head at the far end in the 2026 drawing.
    for v in (-1.095,0.,1.095):
        pole(0,v,0,1.043,.054 if v else .079,CLOUD,10)
        pole(0,v,0,.062,.086,PEWTER,10)
    piece(0,0,1.035,.151,2.338,.071,CLOUD)
    piece(0,0,1.08,.146,2.328,.022,GRAPHITE)
    piece(0,0,.016,.166,2.341,.032,SILVER,caps=(False,True))
    for v in (-.55,.55):
        quad((0,v-.488,F1+.055),(0,v+.488,F1+.055),
             (0,v+.488,F1+1.013),(0,v-.488,F1+1.013),GLASS)
        piece(0,v,.062,.038,1.016,.053,SILVER)
    piece(0,1.175,1.032,.097,.014,.027,GREEN)
    pole(0,-1.093,1.086,1.93,.022,SILVER)
    piece(0,-1.093,1.92,.094,.063,.137,CLOUD)
    _casting(0,-1.058,1.917,.041,.011,.085,.019,COAL,vertical=True)


def _optic():
    # One pill-shaped reader per lane side. Adjacent lanes share a rail
    # and place two readers back to back across its width, as in NEC's view.
    pole(0,0,1.094,1.226,.034,CLOUD)
    _casting(0,0,1.421,.192,.125,.496,.095,CLOUD,vertical=True)
    _casting(0,.063,1.421,.166,.012,.469,.082,'0E1015',vertical=True)
    for i,(r,mat) in enumerate(((.061,PEWTER),(.054,COAL),(.038,'111D26'),(.021,'0D1320'))):
        v = .069+.004*i
        tube((0,v,F1+1.562),(0,v+.004,F1+1.562),r,mat,14,caps=(False,True))
    face(0,.072,1.372,.123,.208,'lcd_lane',(0,1))


def _desk(red):
    # Brushed stepped tray, low steel base, separate higher worktop,
    # shallow white basket and pump bottle. Model the visible fittings.
    piece(0,0,.111,1.409,2.581,.222,PEWTER,caps=(False,True))
    piece(0,0,.39,1.476,2.689,.448,CLOUD)
    piece(-.354,0,.641,.838,2.73,.087,SILVER)
    for u in (-.735,.031):
        piece(u,0,.698,.071,2.729,.034,SATIN)
    piece(.391,0,.763,.694,2.23,.349,SHELL)
    piece(.395,0,.955,.742,2.301,.061,SATIN)
    piece(.401,0,.99,.675,2.239,.014,CLOUD)
    for s in (-1,1):
        pole(.702,s*1.019,.18,.94,.063,'D7DAD6')
        piece(.38,s*1.13,.791,.569,.032,.032,PEWTER)
        piece(.375,s*1.358,.399,.499,.031,.168,PEWTER)
        for h in (.363,.394,.425):
            piece(.368,s*1.376,h,.402,.009,.013,GRAPHITE)
    piece(.386,.647,1.021,.427,.271,.049,'E3E6DF')
    for s in (-1,1):
        piece(.387+s*.207,.647,1.082,.014,.262,.096,WHITE)
        piece(.387,.647+s*.13,1.082,.401,.012,.096,WHITE)
    pole(.367,.292,.992,1.184,.047,WHITE,10)
    pole(.367,.292,1.182,1.241,.016,SATIN)
    piece(.355,.292,1.24,.098,.024,.014,WHITE)
    piece(.387,-.229,1.016,.328,.253,.043,GRAPHITE)
    pole(.388,-.22,1.036,1.242,.031,PEWTER)
    piece(.391,-.22,1.304,.437,.074,.281,GRAPHITE)
    piece(.391,-.259,1.309,.406,.009,.249,'1D2532')
    piece(.402,-.544,1.01,.288,.231,.025,'DBDDD5')
    decal(.402,-.544,1.026,.265,.184,'print_form')
    pole(.568,.946,.994,2.382,.028,SILVER)
    piece(.568,.946,2.309,.621,.146,.417,GRAPHITE)
    marker = 'lit_red' if red else 'lit_green'
    face(.568,1.024,2.309,.586,.384,marker,(0,1))
    piece(.568,.944,2.556,.598,.129,.061,ORANGE if red else GREEN)


def _divider(x1,x2,y):
    if x2<=x1:
        return
    x = (x1+x2)/2
    for u in (x1+.033,x2-.033):
        pole(u,y,0,1.125,.032,SILVER)
    piece(x,y,1.114,x2-x1,.068,.052,SATIN)
    piece(x,y,.131,x2-x1,.043,.072,PEWTER)
    quad((x1,y,F1+.144),(x2,y,F1+.144),(x2,y,F1+1.107),(x1,y,F1+1.107),GLASS)
    piece(x,y,.857,x2-x1,.015,.067,'5E7B86')
    block(x1,y-.037,x2,y+.037,F1)


def _queue(x,y1,y2):
    for y in (y1,(y1+y2)/2,y2):
        pole(x,y,0,.049,.164,PEWTER,10)
        pole(x,y,.048,.962,.032,SILVER)
        pole(x,y,.879,.976,.048,GRAPHITE)
        footprint(x,y,.317,.317)
    piece(x,(y1+y2)/2,.908,.015,y2-y1,.057,BELT)
    block(x-.034,y1,x+.034,y2,F1)


def _station(u,n,red=False):
    y = INSPECTION
    duplicate('reclaim.inspection.'+('tax' if red else 'green'),(u,y,0),91)
    footprint(u,y,1.55,2.765)  # outer edges of the sill and grille
    # Numbers on independent enamel tiles on the staff-facing back.
    for k,ch in enumerate(str(n)):
        a = u+.568+(k-(len(str(n))-1)/2)*.111
        face(a,y+.868,2.312,.111,.17,'panel_digit'+ch)


def _banks():
    # Single shared inspection line. Keep the gallery behind every desk
    # continuous to both public exits. One guarded opening per lane.
    y = INSPECTION
    for red in (False,True):
        kit.prototype('reclaim.inspection.'+('tax' if red else 'green'))
        _desk(red)
    kit.prototype('reclaim.reader')
    _reader()
    kit.prototype('reclaim.optic')
    _optic()
    kit.prototype('reclaim.kiosk')
    _kiosk()
    for index,c in enumerate(BANKS):
        batch('reclaim.electronic.'+str(index),137)
        if index:
            _divider(c+10.8,c+21.6,y)
        else:
            _divider(c-21.6,c-10.8,y)
        _divider(c-10.8,c-7.56,y)
        for n in range(5):
            x = c-7.56+n*1.68
            duplicate('reclaim.reader',(x,y,0),84)
            footprint(x,y,.176,2.368)
            # Green leaves are parked along the side, outside the aisle.
            # End rails carry a single head, the interior rails carry two.
            a,b = (-.213 if n else -.063),(.213 if n<4 else .063)
            piece(x+(a+b)/2,y-.34,1.107,b-a,.161,.032,CLOUD)
            block(x+a,y-.423,x+b,y-.255,F1)
            for s in (-1,1):
                if not 0<=n+s<=4:
                    continue
                duplicate('reclaim.optic',(x+s*.111,y-.34,0),52)
                piece(x+s*.072,y-.384,.743,.013,.604,.236,'glass:83D6A7')
                piece(x+s*.078,y-.384,.857,.007,.597,.014,'63BD8D')
            if n<4:
                stripe(x+.84,y,.007,1.51,3.441,'747986')
                for s in (-1,1):
                    stripe(x+.84,y+s*1.736,.007,1.51,.031,GRAPHITE)
                decal(x+.84,y+2.198,.008,.594,.761,'film_gate',2)
        _divider(c-.84,c+1.055,y)
        for j in range(3):
            u = c+1.84+j*3.6
            _station(u,(1 if not index else 22)+j,red=j==2)
            if j<2:
                _divider(u+.775,u+1.45,y)
        _divider(c+9.82,c+10.8,y)
        for x in (c-7.56,c-.84,c+6.14):
            _queue(x,y+1.58,y+5.217)
        for x in (c-10.005,c-8.821,c+.72,c+1.896,c+9.324,c+10.508):
            duplicate('reclaim.kiosk',(x,y+6.779,0),67)
            footprint(x,y+6.786,.786,.686)
        pendant(c-4.2,y+2.5,2.979,2.009,1.411,'way_ad')
        pendant(c+5.4,y+2.5,2.979,2.009,1.411,'way_bc')
        # Portrait totems on the approach, with colour-matched routes.
        for u,key in ((c-8.91,'lcd_routes'),(c+4.301,'lcd_bc')):
            v = y+4.519
            piece(u,v,.072,.848,.544,.144,GRAPHITE)
            piece(u,v,.957,.819,.263,1.626,COAL)
            face(u,v+.135,1.005,.776,1.38,key,(0,1))
            footprint(u,v,.848,.544)
    # The clearance at either end of the paper area is closed by a
    # physical divider. The offset leaves an aisle beside each tray.
    batch('reclaim.paper',143)
    for j,u in enumerate(DESKS):
        _station(u,4+j,red=j in (8,9))
        _divider(u-2.2,u-.773,y)
        if j%3==1:
            _queue(u-.172,y+1.58,y+4.818)
    _divider(DESKS[-1]+.776,BANKS[1]-10.8,y)
    for u in (-62.4,-36.,-9.6):
        pendant(u,y+2.38,3.149,3.098,.936,'way_paper')
    for x in (-103.2,-72.,-43.2,-14.4,28.8):
        piece(x,8.17,CEILING/2,.832,.832,CEILING,LINER)
        piece(x,8.17,.158,.891,.891,.316,PEWTER)
        footprint(x,8.17,.892,.892)
        face(x,8.594,1.923,.619,.369,'panel_wifi',(0,1))
    for x in (-97.2,-61.2,-21.6,25.2):
        towards_north = x in (-61.2,25.2)
        pendant(x,9.35,2.984,2.232,.728,
                'way_right' if towards_north else 'way_left')


def build():
    _quarantine(CENTRE,32.84,-1)
    _quarantine(45.2,20.03,1)
    _banks()
    kit.prototype('reclaim.forms')
    _table()
    for x,y in ((-86.4,36.1),(-72.,36.1),(36.,36.1),(50.4,36.1),
                (-56.4,19.93),(-33.6,19.93),(-16.8,19.93)):
        duplicate('reclaim.forms',(x,y,0),57)
        footprint(x,y,3.405,1.24)
