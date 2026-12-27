"""KIX carts in the international reclaim room, 1F.

https://www.kansai-airport.or.jp/faq/636
https://wrpgu.livedoor.blog/archives/33025121.html (Sep 2025, IMG_5912–15)
https://ameblo.jp/greenrose1/entry-12957002739.html (Feb 2026, belt 5)

The first photo set shows the front caster, black brake handle, rear wheel
fairings, wire basket and tall rounded double-sided enclosure. The second
shows the DHC panels still present beside the central inspection wall.
Dimensions and stock in each corral are estimates. The lettering varies
as in those photographs, not a schedule of the media bought for August.
"""
from math import cos, sin, pi
import kit
from kit import tube
from reclaim_layout import F1, PEWTER, SATIN, SILVER, piece, face

TYRE = '27282C'
MOULD = '303746'
SKINS = ('kix','dhc','taka')


def _profile(a,b,outline,mat):
    """Closed section extruded along X. Outline is counterclockwise in YZ."""
    n = len(outline)
    vertices = [(x,y,F1+z) for x in (a,b) for y,z in outline]
    faces = [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    faces.extend((tuple(reversed(range(n))),tuple(range(n,2*n))))
    kit.cur.add(vertices,faces,mat)


def _bow(handle):
    # Both U-shaped parts bend continuously. They have opposite tangents
    # at the left end. Use a circular grip and a box extrusion for the rail.
    if handle:
        section = [(.014*cos(i*pi/4),.014*sin(i*pi/4)) for i in range(8)]
        left = [(-.237,-.265,.982,1,0)]
        for i in range(4):
            a = i*pi/6
            left.append((-.202-.035*cos(a),-.381-.035*sin(a),.989,cos(a),sin(a)))
        left.append((-.161,-.416,.989,0,1))
    else:
        section = ((-.028,-.0195),(.028,-.0195),(.028,.0195),(-.028,.0195))
        left = [(-.241,-.223,.155,-1,0)]
        for i in range(5):
            a = i*pi/8
            left.append((-.129-.064*cos(a),.363+.064*sin(a),.168,-cos(a),sin(a)))
    path = left+[(-x,y,z,-u,v) for x,y,z,u,v in reversed(left)]
    n = len(section)
    faces = [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    previous = None
    for j,(x,y,z,u,v) in enumerate(path):
        ring = [(x+u*r,y+v*r,F1+z+h) for r,h in section]
        if not handle and j in (0,len(path)-1):
            cap = tuple(range(n))
            kit.cur.add(ring,[cap if j else cap[::-1]],SILVER)
        if previous is not None:
            if handle:
                mat = SATIN if j==len(left) else MOULD
            else:
                mat = SILVER if j in (1,len(path)-1) else MOULD
            kit.cur.add(previous+ring,faces,mat,n if handle else 0)
        previous = ring


def _running_gear():
    for x,y in ((-.241,-.303),(.241,-.303),(0,.322)):
        for r,w,material,n in ((.082,.021,TYRE,12),(.059,.024,PEWTER,8)):
            tube((x-w,y,F1+.082),(x+w,y,F1+.082),r,material,n)
        if x:
            # Both halves of the injection-moulded fender capture the
            # axle, leaving the lower tread open and flush with the floor.
            for s in (-1,1):
                c = x+s*.033
                _profile(c-.008,c+.008,((-.331,.073),(-.211,.092),(-.177,.164),
                         (-.177,.238),(-.282,.238),(-.331,.159)),SILVER)
                tube((c-.01,y,F1+.082),(c+.01,y,F1+.082),.013,MOULD,6)
            _profile(x-.044,x+.044,((-.372,.146),(-.315,.198),(-.272,.217),
                     (-.169,.217),(-.173,.248),(-.291,.248),(-.365,.181)),MOULD)
        else:
            # Single caster set back from the front bumper.
            for s in (-1,1):
                piece(s*.031,.322,.121,.013,.054,.113,MOULD)
            tube((-.041,y,F1+.082),(.041,y,F1+.082),.011,PEWTER,6)
            piece(0,.322,.178,.114,.082,.022,SILVER)
    _bow(False)
    for s in (-1,1):
        piece(s*.088,.088,.199,.039,.614,.027,SATIN)
    piece(0,.322,.197,.399,.042,.019,PEWTER)
    piece(0,-.202,.181,.481,.043,.03,SILVER)


def _sides(skin):
    for s in (-1,1):
        x = s*.237
        piece(x,-.205,.613,.031,.042,.769,SATIN)
        # Cut the vinyl to the perimeter, leaving a thin silver reveal.
        c = s*.26
        rim = ((-.347,.362),(-.33,.344),(-.179,.344),(-.164,.36),(-.164,.894),
               (-.18,.909),(-.316,.909),(-.338,.898),(-.347,.875))
        _profile(c-.009,c+.009,rim,SILVER)
        panel = [(c+s*.011,-.2555+(y+.2555)*.94,F1+.6265+(z-.6265)*.976)
                 for y,z in rim[::s]]
        kit.cur.uv[len(kit.cur.f)] = [(.5+s*(y+.2555)/.183,(z-.344)/.565)
                                      for y,z in rim[::s]]
        kit.cur.add(panel,[tuple(range(len(rim)))],'sign:reclaim_film_cart_side_'+skin)
        # Press-to-release lever and pivot, with short curved returns.
        _profile(x-.028,x+.028,((-.284,.963),(-.247,.946),(-.182,.95),
                 (-.16,.969),(-.16,1.007),(-.185,1.028),(-.245,1.022),
                 (-.284,.993)),MOULD)
    _bow(True)


def _basket(skin):
    # Framed lower advertising panel. Keep the same artwork visible
    # from the belt and from the handle side of the parked cart.
    piece(0,-.201,.495,.456,.032,.325,SILVER)
    for s in (-1,1):
        face(0,-.201+s*.018,.494,.44,.266,'film_cart_base_'+skin,(0,s))
    # A wire basket can be seen behind and above the short handle card.
    for y in (-.347,-.137):
        for z in (.685,.84):
            tube((-.224,y,F1+z),(.224,y,F1+z),.006,SILVER,6,caps=(False,False))
    for x in (-.216,-.147,-.074,0,.074,.147,.216):
        piece(x,-.242,.684,.008,.218,.009,SILVER)
        for y in (-.347,-.137):
            piece(x,y,.763,.008,.008,.157,SILVER)
    for s in (-1,1):
        piece(s*.218,-.242,.84,.009,.21,.009,SILVER)
        piece(s*.215,-.205,.67,.029,.034,.053,PEWTER)
    piece(0,-.347,.762,.426,.014,.132,PEWTER)
    face(0,-.356,.762,.414,.12,'film_cart_bar_'+skin)
    piece(0,-.138,.761,.427,.012,.136,SATIN)
    face(0,-.13,.761,.417,.127,'film_cart_bar_'+skin,(0,1))
    face(0,-.146,.761,.417,.127,'film_cart_notice')


def prototypes():
    for skin in SKINS:
        kit.prototype('reclaim.cart.'+skin)
        _running_gear()
        _sides(skin)
        _basket(skin)


def park(x,y,stock,i):
    # Most of the carts at #5 carry the blue vertical lettering.
    skin = 'dhc' if stock==8 and i!=2 else SKINS[(stock*2+i)%len(SKINS)]
    kit.duplicate('reclaim.cart.'+skin,(x,y,0),55)
