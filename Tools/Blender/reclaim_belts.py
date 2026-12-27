"""T1 international baggage reclaim, eight static passenger-facing loops.

Flat rubber plates, low polished fascia, inset black foot, grey cladding
and the trolley boundary:
https://www.customs.go.jp/osaka/news/images/ugoki_20201002_1.jpg
https://sippo.asahi.com/article/10561162
https://www.maff.go.jp/aqs/topix/attach/pdf/mizugiwa-39.pdf#page=1
https://kr.trip.com/moments/detail/izumisano-57088-123479792/
The last picture is a KIX detail, terminal not independently identified.
The 2026 views supersede the earlier white digits and bare metal fascia.
ABC's January report shows a yellow 6 on charcoal. The 8 May arrival
shows a printed wrap below the lip. Both are extended across the bank:
https://abc-magazine.asahi.co.jp/post-74683/
https://voyage.pen-and.co.jp/br132-report/
https://ameblo.jp/greenrose1/entry-12957002739.html (17 Feb 2026, #5)
https://siracco-notes.com/day6-travel-log/ (curved laps and wrap)
The paired overhead blue displays are visible both in the #5 view and
https://www.nkiac.co.jp/uploads/news_2009_918_WelcomeVisionHP.pdf p.1.
Only the passenger side of the slatted curtains is shown. The former
mezzanine, doors and stair positions are not carried over.
Radii, cross-section, belt lengths, luggage and screen assignments inferred.
"""
from math import cos, sin, pi, floor, hypot
import kit
from kit import batch, duplicate, block, quad, tube
import reclaim_bags
from reclaim_layout import (
    F1, BACK, BELTS, CEILING, COAL, LINER, SILVER, SATIN,
    PEWTER, GRAPHITE, piece, pole, face, stripe, decal,
)

RETURN = 1.51                 # radius of centreline at the collecting end
BEND = 1.28
SHOULDER = 6.28
TIP, CROSS = 34.03, 52.32
EDGE, TREAD, HIGH = .673, .593, .374
BASE = '25272A'
RUBBER = ('2B2D31','2C2E32','2C2D31','2A2D30','2C2E31')
ACTIVE = (2,5,7)  # illustrative pairs, see reclaim_signs.EXAMPLES


def _half(short):
    """Rear curtain to straight. Samples carry the *left* unit normal."""
    if short:
        return [(-RETURN,BACK,1.,0.),(-RETURN,TIP,1.,0.)]
    path = [(-SHOULDER,BACK,1.,0.)]
    def turn(x,y,start,spin):
        for i in range(13):
            a = start + spin*pi*i/24
            c,s = cos(a),sin(a)
            path.append((x+BEND*c,y+BEND*s,-spin*c,-spin*s))
    turn(-SHOULDER+BEND,CROSS+BEND,pi,1)
    turn(-RETURN-BEND,CROSS-BEND,pi/2,-1)
    path.append((-RETURN,TIP,1.,0.))
    return path


def _path(short):
    outer = _half(short)
    for i in range(1,32):
        t = pi*i/32
        outer.append((-RETURN*cos(t),TIP-RETURN*sin(t),cos(t),sin(t)))
    return outer+[(-x,y,-a,b) for x,y,a,b in reversed(_half(False))]


def _body(short):
    """Sweep separate bent kick, brushed panel, return lip and wear face.

    Long straight trim is not subdivided at every rubber joint. The dark
    joints replace part of the top surface, avoiding a second overlay.
    """
    path = _path(short)
    def point(p, r, h):
        x,y,a,b = p
        return x+a*r, y+b*r, F1+h
    profile = (
        (EDGE-.071,0.), (EDGE-.071,.105), (EDGE-.012,.105),
        (EDGE,.119), (EDGE,HIGH-.017), (EDGE-.011,HIGH-.003),
        (TREAD+.006,HIGH+.002), (TREAD,HIGH-.008), (TREAD,HIGH),
    )
    finishes = (BASE,GRAPHITE,PEWTER,SILVER,SATIN,SATIN,GRAPHITE,BASE)
    upstand = ((EDGE-.071,.0),(EDGE-.071,.105),(EDGE-.012,.105),
                (EDGE,.119),(EDGE,HIGH+.132),(EDGE-.014,HIGH+.143),
                (TREAD+.011,HIGH+.143),(TREAD,HIGH+.132),(TREAD,HIGH))
    j = 0
    distance = 0.
    for a,b in zip(path,path[1:]):
        span = hypot(b[0]-a[0],b[1]-a[1])
        # The wrap replaces the outer panel. Advance UVs along the bent
        # steel itself, splitting at each repeat to stay inside one tile.
        la,lb = point(a,-EDGE,0),point(b,-EDGE,0)
        size = hypot(lb[0]-la[0],lb[1]-la[1])/4.29
        def panel(start,end,mat):
            def corner(u,z):
                t = (u-distance)/size
                return la[0]+t*(lb[0]-la[0]),la[1]+t*(lb[1]-la[1]),F1+z
            quad(corner(start,.119),corner(end,.119),corner(end,HIGH-.017),
                 corner(start,HIGH-.017),mat)
        # Leave bare steel beside the curtain jamb (110.5 mm projection).
        # Keep its length in the UV run so the print stays aligned along
        # the rest of the belt. These returns replace the film entirely.
        trim = .118/4.29
        pos,stop = distance,distance+size
        if a[1]==BACK:
            pos += trim
            panel(distance,pos,SILVER)
        if b[1]==BACK:
            stop -= trim
            panel(stop,distance+size,SILVER)
        while pos < stop-1e-9:
            tile = floor(pos)
            end = min(tile+1,stop)
            u,v = pos-tile,end-tile
            kit.cur.uv[len(kit.cur.f)] = [(u,0),(v,0),(v,1),(u,1)]
            panel(pos,end,'sign:reclaim_film_wrap')
            pos = end
        distance += size
        for side in (-1,1):
            section = profile if side<0 else upstand
            for (r,h),(v,k),finish in zip(section,section[1:],finishes):
                if side<0 and finish==SILVER:
                    continue
                pts = (point(a,r*side,h),point(a,v*side,k),
                       point(b,v*side,k),point(b,r*side,h))
                if side>0 and finish==SILVER:
                    finish = BASE  # recessed, black inner skirt under the bead
                quad(*(pts if side>0 else pts[::-1]),
                     SILVER if side>0 and h>HIGH else finish)
        steps = max(1,round(span/.192))
        def edge(t):
            p = tuple((1-t)*u+t*v for u,v in zip(a,b))
            # A flared fish-scale lap, sharing the same tangent on either
            # side of the seam. Its ends meet the straight metal beading.
            out = []
            for k in (-1.,-.78,-.4,0.,.4,.78,1.):
                x,y,z = point(p,k*TREAD,HIGH)
                lap = .147*(1-k*k)
                out.append((x+p[3]*lap,y-p[2]*lap,z))
            return out
        previous = edge(0)
        for i in range(steps):
            end = (i+1)/steps
            mid,after = edge(end-.0065/span),edge(end)
            faces = [(k,k+7,k+8,k+1) for k in range(6)]
            kit.cur.add(previous+mid,faces,RUBBER[j%len(RUBBER)])
            kit.cur.add(mid+after,faces,'101318')
            previous = after
            j += 1
    for side in (-1,1):
        _curtain(side*(RETURN if short and side<0 else SHOULDER))


def _curtain(x):
    # The back wall has a real aperture, with two ranks of staggered
    # rubber fingers and a deep, opaque reveal at its back.
    y = BACK
    piece(x,y+.14,1.03,1.54,.042,2.06,'12161A')
    for side in (-1,1):
        piece(x+side*.777,y+.03,.984,.102,.246,1.968,PEWTER)
        piece(x+side*.75,y-.101,.96,.042,.019,1.92,SATIN)
    piece(x,y+.012,1.998,1.66,.271,.117,GRAPHITE)
    piece(x,y-.132,2.013,1.635,.018,.08,SILVER)
    for i in range(15):
        u = x+(i-7)*.096
        base = HIGH+.036+.011*((3*i)%5)
        d = y-.042-.01*(i%2)
        quad((u-.047,d,F1+base),(u+.047,d,F1+base),
             (u+.05,d+.037,F1+1.947),(u-.05,d+.037,F1+1.947),
             ('24282B','171B1F','2D3135')[i%3])
        quad((u+.042,d-.003,F1+base),(u+.047,d-.003,F1+base),
             (u+.05,d+.034,F1+1.947),(u+.045,d+.034,F1+1.947),'44484A')
    # The feed housing sits under the tread, inside both folded skirts.
    piece(x,y-.112,.183,2*TREAD,.192,.326,BASE)
    piece(x,y-.15,2.166,.179,.052,.063,GRAPHITE)
    piece(x,y-.184,2.166,.113,.018,.041,'light:EAA842')


def openings():
    """Cuts in the apron-facing liner, in world metres."""
    return [(x+dx-.736,x+dx+.736) for i,x in enumerate(BELTS)
            for dx in ((-RETURN if not i else -SHOULDER),SHOULDER)]


def _bounds(x, short):
    # Inscribed strips closely follow the short-radius returns. The
    # unoccupied spine is an equipment well enclosed by the continuous belt.
    reach = RETURN+EDGE
    r = BEND+EDGE
    h = BEND-EDGE
    for dx in (-RETURN if short else -SHOULDER,SHOULDER):
        block(x+dx-.829,BACK-.209,x+dx+.829,BACK,F1)
    # The leading edge is rounded in plan. Follow it in short bands.
    for i in range(18):
        a,b = i*pi/36,(i+1)*pi/36
        dx = reach*cos((a+b)/2)
        block(x-dx,TIP-reach*sin(b),x+dx,TIP-reach*sin(a),F1)
    block(x-reach,TIP,x+reach,CROSS-BEND,F1)
    for i in range(6):
        a,b = i*pi/12,(i+1)*pi/12
        dx = RETURN+BEND-h*cos(b)
        block(x-(reach if short else dx),CROSS-BEND+h*sin(a),
              x+dx,CROSS-BEND+h*sin(b),F1)
    block(x-(reach if short else SHOULDER-BEND),CROSS-EDGE,
          x+SHOULDER-BEND,BACK,F1)
    for sign in (-1,1):
        if sign<0 and short:
            continue
        u = x+sign*(SHOULDER-BEND)
        for i in range(12):
            a,b = i*pi/24,(i+1)*pi/24
            v = u+sign*r*cos(a)
            block(min(u,v),CROSS+BEND-r*sin(b),max(u,v),CROSS+BEND-r*sin(a),F1)
        v = u+sign*r
        block(min(u,v),CROSS+BEND,max(u,v),BACK,F1)


def _pier():
    # The column through the open centre carries both side displays.
    y = 36.72
    underside = CEILING-.462
    # Polished, panelled beam above the pair. The column, screen carrier
    # and tray stop at its underside. Photo dated 17 Feb 2026, belt 5.
    piece(0,40.82,CEILING-.218,1.136,20.36,.436,'metal:A5ADB0',caps=(False,False))
    piece(0,40.82,underside+.013,1.147,20.36,.026,PEWTER,caps=(True,False))
    for s in (-1,1):
        for j in range(1,10):
            piece(s*.571,30.64+j*2.036,CEILING-.22,.006,.009,.428,'5C656A')
    piece(0,y,underside/2,1.04,1.04,underside,LINER,caps=(False,False))
    piece(0,y,.173,1.067,1.068,.346,PEWTER,caps=(False,True))
    for z in (1.07,2.156,3.253,4.279):
        piece(0,y,z,1.046,1.046,.009,'808489')
    for s in (-1,1):
        for t in (-1,1):
            piece(.516*s,y+.516*t,1.157,.017,.017,2.005,SILVER)
            piece(.516*s,y+.516*t,3.772,.017,.017,1.126,SILVER)
    for side in (-1,1):
        piece(0,y+side*.528,2.701,1.012,.016,1.014,COAL)
        piece(side*.528,y,2.701,.016,1.012,1.014,COAL)
        face(side*.526,y,1.67,.35,.44,'print_photo',(side,0))
    face(0,y-.526,1.67,.316,.443,'print_photo')
    # Twin 16:9 screens per side sit on a shallow vented carrier.
    for v in (38.202,40.642):
        piece(0,v,(3.632+underside)/2,.114,.069,underside-3.632,PEWTER)
        piece(0,v,underside-.031,.146,.122,.062,GRAPHITE)
    piece(0,39.422,3.252,.344,2.563,.761,PEWTER)
    piece(0,39.422,2.854,.429,2.601,.036,SATIN)
    for v in (38.818,40.026):
        piece(0,v,2.83,.179,.781,.013,GRAPHITE)
        for s in (-1,1):
            piece(s*.195,v,3.245,.069,1.16,.668,COAL)
            piece(s*.234,v-.507,2.928,.008,.027,.006,'light:7ADABD')
            for j in (-1,0,1):
                piece(s*.147,v+j*.258,2.834,.073,.144,.006,PEWTER)
    # A small ventilated cabinet and the stack light in the February view.
    piece(0,37.93,.354,.738,.89,.708,'wall:D0D0C8')
    piece(0,37.93,.707,.753,.904,.029,LINER)
    for u in (-.126,.126):
        pole(u,37.879,.721,.725,.099,PEWTER,10)
        pole(u,37.879,.725,.729,.044,GRAPHITE,8)
    for s in (-1,1):
        piece(s*.371,37.93,.634,.005,.85,.011,PEWTER)
        piece(s*.376,38.216,.547,.01,.113,.03,GRAPHITE)
    for k in range(9):
        piece(-.288+k*.072,38.381,.5,.03,.012,.169,PEWTER)
    pole(0,39.08,0,.951,.023,SILVER)
    for i in range(6):
        pole(0,39.08,.946+i*.064,1.01+i*.064,.044,COAL if i%2==0 else 'EEEADB')
    # The floor finish continues across the equipment well in the #5
    # view. Narrow stainless brackets hold the two illustrated signs.
    for v,key,w in ((42.87,'panel_welcome',1.45),(46.02,'panel_notice',2.14)):
        for s in (-1,1):
            a = v+s*w*.339
            piece(0,a,.024,.618,.123,.048,PEWTER,caps=(False,True))
            piece(0,a,.208,.052,.074,.322,SILVER)
        piece(0,v,.841,.066,w,.944,SILVER)
        for side in (-1,1):
            face(side*.036,v,.844,w-.046,.901,key,(side,0))
    for s in (-1,1):
        pole(s*.454,35.296,.073,.744,.031,SILVER)
        pole(s*.454,35.296,0,.08,.085,PEWTER)
    tube((-.454,35.296,F1+.737),(.454,35.296,F1+.737),.038,SILVER,10)
    piece(0,35.296,.563,.309,.13,.189,GRAPHITE)
    piece(0,35.221,.563,.255,.021,.137,'D5AA32')
    tube((0,35.214,F1+.563),(0,35.164,F1+.563),.049,'B8382D',10)


def _boundary():
    # The printed red stop line bends out around the tip and continues
    # down both sides. No overlapping floor planes: each run has its own UVs.
    a = RETURN+EDGE+1.36
    for s in (-1,1):
        stripe(s*(a+.226),TIP+8.16,.004,.267,16.32,'888B8A')
        for j in range(8):
            decal(s*a,TIP+1.02+j*2.04,.007,2.04,.177,'film_cart',s)
        outer, inner = a+.0885,a-.0885
        for i in range(4):
            def p(j,r):
                theta = j*pi/8
                return s*r*cos(theta), TIP-r*sin(theta), F1+.007
            for r0,r1,mat in ((inner,inner+.019,'B44B46'),
                              (inner+.019,outer-.019,'EBE8DF'),
                              (outer-.019,outer,'B44B46')):
                points = (p(i,r0),p(i,r1),p(i+1,r1),p(i+1,r0))
                quad(*(points if s<0 else points[::-1]),mat)


def _bags(i,x):
    # Scene example only. Three belts unloading at the 14:22 display
    # time. The log has no recorded belt field. See reclaim_signs.
    if i not in ACTIVE:
        return
    for s in (-1,1):
        count = (3 if i==2 else 6 if i==5 else 4)+(s==1)
        for j in range(count):
            style = (i*3+j*5+s)%6
            u = x+s*RETURN+(((3*i+j*7+s)%9)-4)*.044
            v = TIP+1.06+j*1.977+((i*7+j*5+s)%5)*.168
            angle = (pi/2,0.,pi/2+.09)[(i+j+s)%3]
            if i==5 and s==1 and j in (1,4):
                style,angle = (0,pi/2) if j==1 else (3,0.)
            reclaim_bags.place(u,v,F1+HIGH,style,angle=angle)


def build():
    for short in (True,False):
        key = 'reclaim.belt.'+('end' if short else 'standard')
        kit.prototype(key)
        _body(short)
    kit.prototype('reclaim.pier')
    _pier()
    kit.prototype('reclaim.stop')
    _boundary()
    for i,x in enumerate(BELTS,1):
        duplicate('reclaim.belt.'+('end' if i==1 else 'standard'),(x,0,0),162)
        duplicate('reclaim.pier',(x,0,0),166)
        duplicate('reclaim.stop',(x,0,0),62)
        _bounds(x,i==1)
        batch('reclaim.number.'+str(i),163)
        for a,b in ((1,0),(-1,0),(0,1),(0,-1)):
            face(x+a*.539,36.72+b*.539,2.701,1.,1.,'panel_'+str(i),(a,b))
        for s in (-1,1):
            for screen in (-1,1):
                code = 'lcd_belt'
                if screen<0 and i in ACTIVE:
                    code += '_'+str(i)
                face(x+s*.233,39.422+screen*s*.604,3.245,1.115,.627,code,(s,0))
        _bags(i,x)
