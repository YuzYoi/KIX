"""T1 arrivals promenade, bus ticket offices A to D, August 2026.

Counter groups and map: https://www.kate.co.jp/kix_busstop/
https://www.kansai-airport.or.jp/access/from-airport/bus
https://www.kansai-airport.or.jp/service/traffic/06
Opposite ends, clock, mint cladding, panels and protruding blade:
https://www.kate.co.jp/kix_busstop/img/img_kix01.jpg
https://resources.matcha-jp.com/resize/720x2000/2025/11/25-250976.webp
https://nihonkotsu.co.jp/bus/limousine/limousine/img/img_kix1_1.jpg
https://nihonkotsu.co.jp/bus/limousine/limousine/img/img_kix1_4.jpg
https://michiannai.net/kix-dotombori/
Four front views corroborate the handedness of windows and machines:
https://ameblo.jp/223ys/entry-12501544854.html
Use those earlier photos for the shell only. WELLNET's March 2026
release shows the replacement floor units and inclined touch screens:
https://assets.minkabu.jp/news/article_media_content/urn%3Anewsml%3Atdnet.info%3A20260303574181/140120260303574181.pdf

Dimensions, alcove depth, ancillary fittings and lateral registration are
photo estimates, not survey data. Each office has a local horizontal datum
at the front fascia. The plinth underneath follows the pavement crossfall.
Local +Y goes into the recess and the passenger looks towards +Y.
"""
from math import cos, sin, pi

import kit
from kit import box, quad, tube, beam, lightbox
from curb_paving import level


FRONT=-28.53
BACK=-27.34
DEPTH=BACK-FRONT
BASE=level(FRONT)
GRADE=(BASE-level(BACK))/DEPTH
OFFICES=(('A',-95,1,-1),('B',-36,1,1),('C',36,-1,-1),('D',95,-1,1))
SPAN=6.8
BANK=2.12
PITCH=.791
OUT=(0,-1)
MINT='wall:A1C5B8'
PANEL='CDCFC9'
SATIN='metal:A9ADAA'
INOX='metal:747C7E'
BLACK='252931'
WHITE='E4E3DE'
TURQ='236C98'


def _art(x,v,z,w,h,name):
    kit.sign((x,v,z),w,h,OUT,'curb_'+name)


def _face(x,v,z,w,h,mat):
    quad((x-w/2,v,z-h/2),(x+w/2,v,z-h/2),
         (x+w/2,v,z+h/2),(x-w/2,v,z+h/2),mat)


def _disc(x,v,z,r,d,mat,n=12):
    tube((x,v+d,z),(x,v,z),r,mat,n,caps=(False,True))


def _foot(a,b,z,mat):
    # A level cap above the gently sloping paving. Leave the underside open.
    y=DEPTH
    p=[(a,0,0),(b,0,0),(b,y,-GRADE*y),(a,y,-GRADE*y)]
    q=[(x,v,z) for x,v,_ in p]
    for i in range(4):
        j=(i+1)%4
        quad(p[i],p[j],q[j],q[i],mat)
    quad(*q,mat)


def _numerals():
    # Four inked cardinal numbers on the small clock in the information
    # window photograph. The strokes stay on the dial below both hands.
    def line(points):
        for (x0,z0),(x1,z1) in zip(points,points[1:]):
            dx,dz=x1-x0,z1-z0
            scale=.00128/(dx**2+dz**2)**.5
            u,w=dz*scale,-dx*scale
            quad((x0+u,-.097,2.593+z0+w),(x1+u,-.097,2.593+z1+w),
                 (x1-u,-.097,2.593+z1-w),(x0-u,-.097,2.593+z0-w),'333940')
    def arc(x,z,r,a,b):
        return [(x+r*cos(a+(b-a)*j/12),z+r*sin(a+(b-a)*j/12)) for j in range(13)]
    line([(-.016,.115),(-.01,.121),(-.01,.096)])
    line(arc(.007,.114,.007,pi,.24*pi)+[(0,.096),(.015,.096)])
    for s in (-1,1):
        line(arc(.108,s*.006,.0065,s*.925*pi,-s*.504*pi))
    line(arc(-.108,.003,.0079,0,2*pi))
    line([(-.100,.003),(-.103,-.008),(-.107,-.012),(-.114,-.012)])
    line(arc(0,-.112,.008,0,2*pi))
    line([(-.008,-.112),(-.006,-.101),(-.002,-.096),(.005,-.096)])


def _case():
    kit.prototype('curb.tickets.shell')
    # The surround and the service wall are continuous between the reveals.
    box((0,DEPTH-.058,1.43),(7.18,.096,2.856),'869691')
    box((0,DEPTH/2,3.28),(13.6,DEPTH,.84),MINT)
    box((0,DEPTH/2-.009,3.71),(13.6,DEPTH+.018,.02),'metal:8FAFA4')
    box((0,.01,2.857),(7.23,.082,.058),SATIN)
    for x in (-5.99,-4.04,-2.06,0,2.06,4.04,5.99):
        _face(x,-.002,3.29,.009,.814,'749587')
    for s in (-1,1):
        _foot(min(s*3.59,s*SPAN),max(s*3.59,s*SPAN),.096,'metal:ABAFAB')
        box((s*5.195,DEPTH/2,1.478),(3.21,DEPTH,2.764),MINT,caps=(False,False))
        box((s*3.586,.15,1.416),(.086,.36,2.83),SATIN,caps=(False,False))
        box((s*.667,.118,1.418),(.055,.297,2.832),SATIN,caps=(False,False))
        _face(s*5.99,-.002,1.48,.009,2.763,'78988B')
        _face(s*5.218,-.002,.107,3.143,.021,'688778')
        _face(s*5.218,-.002,2.856,3.143,.008,'7C9E92')
        _face(s*6.79,-.002,1.479,.014,2.759,'91B0A5')
    # Clock flanked by a pair of black ventilation grilles.
    _foot(-.667,.667,.105,INOX)
    box((0,.305,1.47),(1.3,.601,2.731),PANEL,caps=(False,False))
    _face(0,.001,.465,.009,.716,'727676')
    box((0,.002,.86),(1.344,.115,.033),SATIN)
    box((0,.001,2.59),(1.301,.08,.48),SATIN)
    for s in (-1,1):
        _face(s*.437,-.041,2.594,.402,.415,'21232A')
        for i in range(9):
            box((s*.437,-.055,2.408+.046*i),(.399,.032,.012),'metal:444748')
    _disc(0,-.079,2.593,.205,.044,'metal:6B6F70',32)
    _disc(0,-.092,2.593,.189,.016,'metal:C9C6B9',32)
    _disc(0,-.095,2.593,.178,.008,'light:D3C7AB',32)

    # Keep the dial legible past the fine detail cutoff. Painted minute
    # strokes are single faces. The two physical hands follow the 14:22 JST
    # schedule snapshot used by station.station_clock().
    for i in range(60):
        a=i*pi/30
        r,w=(.135,.0045) if i%5==0 else (.152,.0015)
        def mark(lateral,radius):
            return (radius*sin(a)+lateral*cos(a),-.097,
                    2.593+radius*cos(a)-lateral*sin(a))
        quad(mark(-w,r),mark(w,r),mark(w,.163),mark(-w,.163),'414343')
    _numerals()
    for a,r,w,v in ((142*pi/360,.096,.012,-.101),(22*pi/30,.137,.008,-.107)):
        beam((0,v,2.593),(sin(a)*r,v,2.593+cos(a)*r),.004,w,BLACK)
    _disc(0,-.112,2.593,.014,.017,'515152')


def _alcove():
    kit.prototype('curb.tickets.bay')
    _foot(-1.451,1.451,.007,'metal:B4AAA0')
    box((0,1.021,1.06),(2.878,.092,2.106),'56595C',caps=(False,False))
    for s in (-1,1):
        box((s*1.425,.523,1.081),(.045,.945,2.129),INOX,caps=(False,False))
    box((0,.522,2.114),(2.831,1.046,.07),'696967')
    box((0,.274,2.493),(2.865,.492,.69),PANEL)
    # Folded corrugations are visible behind and between the three machines.
    kit.prototype('curb.tickets.bay_detail')
    for i in range(-31,32):
        x=.0445*i
        # Correct front normals keep the rib crests distinct at oblique views.
        quad((x-.016,.975,.008),(x-.007,.962,.008),
             (x-.007,.962,2.08),(x-.016,.975,2.08),'metal:6E7374')
        _face(x,.962,1.044,.014,2.072,'metal:808282')
        quad((x+.007,.962,.008),(x+.016,.975,.008),
             (x+.016,.975,2.08),(x+.007,.962,2.08),'metal:464C4F')
    for x in (-PITCH,0,PITCH):
        box((x,.951,1.71),(.087,.04,.159),SATIN)
        _disc(x,.922,1.708,.024,.013,'3B3C40')
        box((x,.317,2.072),(.135,.104,.025),INOX)
        _disc(x,.262,2.066,.019,.008,'262E32')


def _tilt(start):
    # Transform both the screen and its fittings in one local frame, so the
    # reader, language panel, amber strip and their supports share the rake.
    c,s=cos(.305),sin(.305)
    mesh=kit.cur
    for i in range(start,len(mesh.v)):
        x,v,z=mesh.v[i]
        mesh.v[i]=(x,.21+v*c+z*s,1.21+z*c-v*s)


def _screen_housing():
    """Rolled upper corners and a small chamfer, extruded to a vertical back."""
    # The front outline is in inclined display coordinates, not vertical ones.
    def edge(r):
        line=[(-.312-r,.007),(.312+r,.007)]
        for j in range(6):
            a=j*pi/10
            line.append((.312+r*cos(a),.382+r*sin(a)))
        line.extend([(-x,z) for x,z in line[2:][::-1]])
        return line

    start=len(kit.cur.v)
    outer=edge(.056)
    inner=edge(.05)
    n=len(outer)
    front=[(x,0,h) for x,h in inner]
    trim=[(x,.006,h) for x,h in outer]
    rear=[(x,.902,1.21+h*cos(.305)-.006*sin(.305)) for x,h in outer]
    kit.cur.add(front+trim,(tuple(range(n)),)+tuple(
        (i,n+i,n+(i+1)%n,(i+1)%n) for i in range(1,n)),WHITE)
    _tilt(start)
    rim=kit.cur.v[start+n:start+2*n]
    kit.cur.add(rim+rear,tuple((i,n+i,n+(i+1)%n,(i+1)%n)
                for i in range(1,n))+(tuple(reversed(range(n,2*n))),),'CFD0CC')


def _machine():
    kit.prototype('curb.tickets.vendor')
    for s in (-1,1):
        box((s*.324,.546,.029),(.068,.642,.044),INOX,caps=(False,True))
    box((0,.566,.629),(.744,.682,1.156),WHITE)
    # Distinct lower cabinet, scalloped hopper surround and dark edge reveals.
    _face(0,.222,.725,.741,.009,'797F80')
    box((0,.211,.974),(.661,.043,.456),'D9DAD5')
    box((0,.185,.99),(.636,.033,.415),'E7E6E0')
    box((0,.561,1.211),(.742,.682,.014),BLACK)
    _screen_housing()
    start=len(kit.cur.v)
    box((0,-.005,.216),(.554,.018,.347),'35383C')
    _art(0,-.015,.216,.528,.321,'touch_tickets_welcome')
    box((-.32,-.014,.262),(.104,.028,.125),SATIN)
    _art(-.32,-.029,.262,.099,.117,'print_tickets_payment')
    _art(-.004,-.004,.412,.246,.04,'film_tickets_yellow')
    _art(.313,-.004,.324,.068,.077,'film_tickets_tap')
    box((.317,-.039,.144),(.081,.083,.184),'171B22')
    _tilt(start)
    # Blue-bordered cash intake, silver coin slot and three separate returns.
    _disc(.004,.156,1.124,.043,.013,TURQ,20)
    _disc(.004,.149,1.124,.035,.009,'232633',20)
    box((.004,.145,1.124),(.056,.012,.006),SATIN)
    box((.186,.159,1.071),(.166,.026,.126),TURQ)
    box((.186,.143,1.071),(.151,.019,.113),'202632')
    for x,w in ((-.232,.133),(.015,.122),(.213,.129)):
        box((x,.161,.883),(w+.022,.018,.128),SATIN)
        box((x,.145,.883),(w,.021,.111),BLACK if x<.1 else 'C1C5C2')
        box((x,.11,.827),(w+.014,.085,.018),PANEL)
        for s in (-1,1):
            box((x+s*(w/2+.003),.107,.848),(.009,.079,.026),SATIN)
    _face(-.232,.132,.88,.096,.067,'C4C8C4')
    _face(.213,.132,.886,.081,.028,BLACK)

    kit.prototype('curb.tickets.vendor_detail')
    # Black contactless pin pad projecting from the upper right of the lid.
    start=len(kit.cur.v)
    _face(.317,-.082,.176,.068,.088,'0C141D')
    box((.317,-.085,.215),(.047,.007,.004),'6BA888')
    for i in range(4):
        for j in range(4):
            color=('B38878','D3AE58','42816C','42816C')[j] if i==3 else '555962'
            box((.292+.0165*i,-.084,.064+.017*j),(.013,.008,.012),color)
    _art(.31675,-.089,.0895,.066,.068,'film_tickets_keys')
    box((.318,-.057,.045),(.065,.04,.018),BLACK)
    _face(.318,-.079,.045,.05,.005,'ADB7B4')
    # Short retaining loop runs to the top edge of the terminal.
    tube((.302,-.055,.233),(.302,-.023,.263),.005,BLACK,6)
    tube((.302,-.023,.263),(.332,-.01,.246),.005,BLACK,6)
    tube((.332,-.01,.246),(.332,-.025,.231),.005,BLACK,6)
    _tilt(start)
    _art(-.144,.166,1.121,.094,.132,'print_tickets_fares')
    _art(.186,.166,1.163,.112,.031,'film_tickets_cash')
    for x,label in ((-.232,'ticket'),(.015,'coin'),(.213,'code')):
        _art(x,.166,.975,.098,.027,'film_tickets_'+label)
    _face(.186,.131,1.093,.125,.021,'070A10')
    _face(.186,.131,1.06,.086,.01,'9EA3A0')
    _face(.186,.131,1.03,.116,.009,'090D14')
    _disc(.077,.15,1.117,.014,.021,'metal:B8BCBA')
    _disc(-.267,.155,1.065,.011,.015,INOX)
    _disc(-.267,.163,1.14,.026,.009,'D2D3CE')
    _disc(-.288,.217,.654,.015,.011,INOX)
    _face(-.288,.214,.656,.003,.014,BLACK)
    _face(.288,.223,.655,.043,.042,'242F71')
    _face(.288,.221,.665,.022,.003,'E5E8F6')
    _face(-.232,.13,.899,.078,.008,'373E49')
    _face(.015,.132,.864,.095,.008,'909DA4')
    _face(.213,.13,.885,.049,.005,'8C3534')


def _counter(s):
    """Service glass, a recessed information board and a counter terminal."""
    kit.prototype('curb.tickets.office_'+('left' if s>0 else 'right'))
    c=-s*BANK
    window=-s*3.058
    info=-s*1.562
    _foot(c-1.451,c+1.451,.105,INOX)
    box((c,.384,.472),(2.88,.752,.734),PANEL,caps=(False,True))
    for i in range(-2,3):
        _face(c+i*.485,.005,.475,.009,.73,'8F9695')
    box((c,.187,.855),(2.867,.524,.038),SATIN)
    box((window,.416,.96),(.976,.826,.179),PANEL)
    box((window,.131,1.052),(.976,.393,.041),SATIN)
    # Counter lip, lower transfer slot and folded steel change tray.
    box((window,.015,1.118),(.379,.041,.084),INOX)
    _face(window,-.008,1.117,.353,.057,'20282A')
    box((window,-.032,1.081),(.39,.086,.012),SATIN)
    for t in (-1,1):
        box((window+t*.189,-.036,1.096),(.008,.071,.022),INOX)
    box((-s*2.51,.183,1.83),(.102,.405,2.003),SATIN)
    box((c,.219,2.481),(2.887,.409,.7),PANEL)
    lightbox((window,.005,2.485),.986,.689,OUT,
             'curb_way_tickets_question',depth=.102,trim=.018)
    lightbox((info,.005,2.485),1.698,.689,OUT,
             'curb_way_tickets_information',depth=.102,trim=.018)
    # Passenger window: rear lining, desk and screen stay behind one pane.
    _face(window,1.062,1.607,.964,1.082,'424C50')
    box((window,.635,1.114),(.932,.731,.079),'918974')
    box((window+s*.122,.77,1.221),(.047,.039,.19),INOX)
    box((window+s*.122,.737,1.395),(.45,.073,.271),'24242A')
    _face(window+s*.122,.696,1.395,.412,.232,'364249')
    for t in (-1,1):
        box((window+t*.469,.163,1.597),(.037,.316,1.073),INOX)
        box((window,.066,1.6+t*.515),(.935,.095,.024),INOX)
    _face(window,.059,1.603,.902,1.023,'glass:96C2C2')
    for dx,z,w,h,key in ((-.284,1.784,.239,.293,'print_tickets_payment'),
                         (.283,1.339,.223,.319,'print_tickets_fares')):
        _art(window+s*dx,.062,z,w,h,key)
    _disc(window,-.009,1.439,.15,.072,'metal:C1C2B9',28)
    _disc(window,-.014,1.439,.131,.009,'444947',28)
    # The second counter has a recessed bulletin board, a glazed pass-through
    # and a small desktop terminal in the operator's photo.
    box((info,.419,1.495),(1.764,.16,1.293),'A2A6A4')
    for t in (-1,1):
        box((info+t*.84,.208,1.501),(.046,.391,1.256),INOX)
    box((info,.175,2.119),(1.719,.322,.041),SATIN)
    box((info,.238,2.091),(1.522,.058,.017),'light:FFF4DD')
    box((info,.324,1.641),(.339,.048,.739),INOX)
    _face(info,.298,1.641,.303,.694,'CBD0CA')
    for i in range(6):
        _face(info,.296,1.378+i*.104,.282,.005,'969C98')
    _art(info-s*.487,.332,1.698,.408,.48,'print_tickets_payment')
    _art(info-s*.487,.332,1.231,.26,.366,'print_tickets_fares')
    _art(info+s*.479,.332,1.831,.263,.373,'print_tickets_fares')


def _counter_details():
    kit.prototype('curb.tickets.speaker')
    for i in range(-6,7):
        _face(0,-.016,i*.018,2*(.122**2-(i*.018)**2)**.5,.007,'22282B')
    for t in (-1,1):
        _disc(.14*t,-.012,0,.004,.004,INOX,6)

    kit.prototype('curb.tickets.pickup')
    box((0,.167,1.141),(.409,.326,.534),'CECFCA',caps=(False,True))
    box((0,.157,1.42),(.417,.35,.027),INOX)
    box((0,-.009,1.256),(.364,.057,.258),'323843')
    _art(0,-.039,1.256,.195,.235,'lcd_tickets_exchange')
    box((0,-.006,1.004),(.211,.042,.209),'24282C')
    _face(0,-.029,1.013,.159,.067,'0B131B')
    _face(0,-.031,1.016,.131,.003,'BA544E')
    _face(.142,-.004,1.067,.037,.014,'529A85')
    box((0,-.019,.901),(.248,.087,.016),INOX)


def _hardware():
    kit.prototype('curb.tickets.guide')
    lightbox((0,-.069,2.241),2.571,.978,OUT,'curb_lit_tickets_guide',
             depth=.152,trim=.024)
    # D's wall photograph shows paired red service plates below the guide.
    kit.prototype('curb.tickets.outlets')
    for side in (-1,1):
        x=side*.389
        box((x,-.017,.869),(.706,.043,.356),INOX)
        for i in (-1,0,1):
            u=x+i*.216
            _face(u,-.041,.934,.199,.141,'A43838')
            _face(u,-.042,.932,.097,.011,'D6B8A8')
            _disc(u,-.063,.78,.08,.027,'metal:434747')
            _disc(u,-.083,.78,.064,.023,'metal:848888')
            _disc(u,-.087,.78,.046,.011,'metal:373A3A')
    kit.prototype('curb.tickets.bracket')
    box((0,-.02,2.915),(.16,.057,.479),INOX)
    for z in (2.786,3.051):
        box((0,-.066,z),(.073,.05,.04),'metal:939898')
    box((0,-.04,3.47),(.146,.112,.232),INOX)
    tube((0,-.06,3.421),(0,-.225,3.421),.028,SATIN)
    tube((0,-.216,3.415),(0,-.216,3.56),.031,SATIN)
    # Short protective hood and dark lens of the camera above the blade.
    box((0,-.248,3.586),(.152,.263,.113),'CFD0C8')
    box((0,-.274,3.649),(.178,.316,.018),SATIN)
    _disc(0,-.398,3.579,.052,.021,'metal:757975')
    _disc(0,-.409,3.579,.045,.012,'141923')


def _inscriptions(letter,s,t):
    kit.prototype('curb.tickets.panels_'+letter)
    lightbox((s*BANK,.017,2.487),2.846,.684,OUT,
             'curb_lit_tickets_routes_'+letter,depth=.094,trim=.02)
    lightbox((0,-.015,1.61),1.281,1.466,OUT,
             'curb_lit_tickets_index_'+letter,depth=.108,trim=.019)
    # Letter always sits at the projecting end on the approach side.
    lightbox((t*4.128,-.443,2.915),.714,.333,(1,0),
             'curb_way_tickets_blade_'+letter+'f',
             'curb_way_tickets_blade_'+letter+'r',depth=.096,trim=.012)
    # Paper notices clipped to the side wall vary between the two middle
    # offices and the outer windows.
    if letter in 'BC':
        _art(t*4.002,-.005,1.576,.293,.409,'print_tickets_fares')
        if letter=='B':
            _art(t*4.002,-.005,1.953,.315,.278,'print_tickets_pass')
        else:
            _art(t*4.002,-.005,1.973,.298,.351,'print_tickets_payment')
    else:
        for i in range(3):
            _art(t*(3.789+.242*i),-.005,1.848,.223,.264,'print_tickets_payment')


def build():
    _case()
    _alcove()
    _machine()
    _counter(1)
    _counter(-1)
    _counter_details()
    _hardware()
    for letter,x,s,t in OFFICES:
        _inscriptions(letter,s,t)

        def place(name,u,far,z=0):
            kit.duplicate('curb.tickets.'+name,(x+u,FRONT,BASE+z),far)

        place('shell',0,158)
        place('bay',s*BANK,125)
        place('bay_detail',s*BANK,22)
        place('office_'+('left' if s>0 else 'right'),0,125)
        place('speaker',-s*3.058,18,1.439)
        place('pickup',-s*1.083,54)
        for dx in (-PITCH,0,PITCH):
            place('vendor',s*BANK+dx,78)
            place('vendor_detail',s*BANK+dx,19)
        place('panels_'+letter,0,125)
        place('bracket',t*4.128,125)
        if letter in 'AD':
            place('guide',s*5.204,95)
        if letter=='D':
            place('outlets',s*5.204,45)

        # The ticket and information bays are recesses in a continuous wall.
        # Follow the projecting sill and the hopper trays at shoulder height.
        def stop(a,b,v):
            xa,xb=sorted((x+s*a,x+s*b))
            kit.block(xa,FRONT+v,xb,BACK,level(FRONT+v))

        stop(-SPAN,-3.59,0)
        stop(-3.59,-.66,-.075)
        stop(-.66,.69,-.069)
        stop(.69,3.54,.067)
        stop(3.54,SPAN,0)
        if letter in 'AD':
            stop(3.918,6.49,-.145)
