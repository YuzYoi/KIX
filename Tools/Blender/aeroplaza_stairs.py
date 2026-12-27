"""Covered south stairs from Aeroplaza 2F to the T2 shuttle shelter.

https://www.kansai-airport.or.jp/access/t2  (Aeroplaza 1F stop)
https://kaigai-note.com/kansai-airport-terminal2/  summer 2026, downhill
view with separate roofs, handrails, bollards, T2/P3 blade and tower ahead
https://gyoshonara.com/kix-t2/  terrace view of the stair on the left
https://hfoeg.jp/archives/78036  uphill view towards the curved entrance
https://www.timescar-rental.com/en/osaka/shop/2760/route03.html  1F portal
https://takayama-gyosei.com/estaで拒否されたらどうする！？-2/  below stairs
https://maps.gsi.go.jp/#18/34.436092/135.241946/&ls=seamlessphoto
GSI 2022 roof traces, registered to station_grid and the shelter outline
in experimental_bvmap/16/57388/26083.pbf. Offsets, widths, step counts,
canopy profile and finishes are visual estimates, not surveyed dimensions.
Both moving flights use the T1 animation convention of a 30 degree incline.
"""
from math import sqrt

import kit
from kit import batch, beam, block, box, duplicate, lightbox, prototype, quad, ramp, sign, tri, tube
from aeroplaza_fit import F1, F as F2, G, TOP, RUN, BOTTOM as LOW, foliage, warning
from terminal import _balustrade


DOWN, UP, STAIR = -215.60, -222.40, -212.40
PITCH = RUN/31
BELT = '202327'
STEEL = 'metal:989D9E'
INOX = 'metal:C3C5C1'
SHADE = 'metal:525960'
PANEL = 'metal:D8DAD5'
DARK = '363C40'
SIDES = (-1,1)
LANDINGS = ((TOP,F2,-1),(LOW,F1,1))


def _gaps(d):
    # Close the full 2F edge. The 1F transverse gallery continues from
    # Y=-210.15 towards the station and remains free of posts and rails.
    end = -206.40 if d<0 else -210.15
    return ((-226.,UP-1.03),(UP+1.03,DOWN-1.03),
            (DOWN+1.03,STAIR-1.375),(STAIR+1.375,end))


def _navigation():
    # The companion module owns the horizontal landings, ending flush on
    # TOP and LOW. Keep the full 1F crossing open towards the station (+Y).
    for y,s in ((DOWN,1),(UP,-1)):
        ramp(TOP,y,F2,LOW,y,F1,1.28,s*.49)
    ramp(TOP,STAIR,F2,LOW,STAIR,F1,2.36)
    for x,z,d in LANDINGS:
        for y in (DOWN,UP,STAIR):
            # Wrap both sides of the transition through the slab cut. The
            # inside face is 10 mm beyond the navigable belt or stair edge.
            manual = y==STAIR
            reach = .65 if manual else 1.46
            inside,outside = (1.19,1.435) if manual else (.65,1.07)
            a,b = sorted((x+d*reach,x-d*.42))
            for s in SIDES:
                p,q = sorted((y+s*inside,y+s*outside))
                block(a,p,b,q,z)
        for lo,hi in _gaps(d):
            a,b = sorted((x+d*.183,x-d*.015))
            block(a,lo,b,hi,z)


def _treads(y, direction):
    """A folded extrusion with its riser at the downhill edge of each step."""
    key = 'aero.stairs.'+direction
    batch(key,136)
    # Axis 3 measures distance uphill from the lower comb, towards -X.
    kit.world.setdefault('steps',{})[key] = [3,LOW,PITCH]
    dz = (F2-F1)/31
    profile = ((-PITCH,0,'5F6669'),(-.038,0,'F9C535'),(-.038,.003,'F9C535'),
               (.006,.003,'D8A527'),(.011,-.004,'393D41'),(.011,-dz-.012,None))
    for i in range(31):
        x = TOP+(i+1)*PITCH
        z = F2-(i+.5)*dz+.004
        for (a,b,col),(u,v,_) in zip(profile,profile[1:]):
            quad((x+a,y-.65,z+b),(x+u,y-.65,z+v),
                 (x+u,y+.65,z+v),(x+a,y+.65,z+b),direction+':'+col)


def _machine():
    # Shared carrier, moulded rubber returns, inset glass and metal skirting.
    # The exported instances differ only in Y. Moving treads have separate
    # materials and remain in their own batches for the motion pass.
    name = 'aero.stairs.carrier'
    prototype(name)
    for side in SIDES:
        _balustrade(side*.758,0,F2,RUN,F1,BELT)
    # Rotate the existing Y-axis handrail profile into the +X descent.
    kit.cur.v = [(TOP+y,-x,z) for x,y,z in kit.cur.v]
    beam((TOP,0,F2-.68),(LOW,0,F1-.68),1.99,.955,'wall:B7BDBE')
    for s in SIDES:
        y = s*.758
        beam((TOP,y,F2),(LOW,y,F1),.208,.392,INOX)
        beam((TOP,y,F2+.224),(LOW,y,F1+.224),.185,.024,SHADE)
        beam((TOP,.989*s,F2-1.18),(LOW,.989*s,F1-1.18),.052,.079,STEEL)
        beam((TOP,.954*s,F2-.097),(LOW,.954*s,F1-.097),.154,.275,PANEL)
        for x,z,d in LANDINGS:
            # Hook, stand and toe overlap the metal bed only outside the
            # moving tread. The rubber newel extends 1.443 m into the flat.
            box((x+d*.54,y,z),(1.13,.202,.388),INOX)
            box((x+d*.572,y,z+.281),(1.019,.198,.192),STEEL)
            box((x+d*1.10,y,z+.245),(.211,.209,.67),SHADE)
            tube((x+d*1.1,y,z+.580),(x+d*1.1,y,z+.597),.046,'D89F25',10)
            tube((x+d*1.1,y,z+.597),(x+d*1.1,y,z+.617),.030,'AD4034',10)
    for x,z,d in LANDINGS:
        box((x+d*.65,0,z+.006),(1.314,1.52,.012),STEEL,caps=(False,True))
        hi = d<0
        # Lap the shelf 3 mm under the landing plate, even at the two
        # extremes of travel where the first or last tread is retracted.
        a,b = .004,(.52*PITCH if hi else .5*PITCH+.001)
        box((x-d*(a+b)*.5,0,z-(.008 if hi else .01625)),
            (b-a,1.308,.035),STEEL if hi else '616969')
        box((x+d*(-PITCH*.47 if hi else .026),0,z+.014),(.053,1.307,.013),'E8B635')
        if hi:
            box((x+PITCH*.494,0,z-.123),(.026,1.298,.246),'48535A')
        for i in range(1,5):
            a = x+d*i*.258
            quad((a,-.645,z+.013),(a+.008,-.645,z+.013),
                 (a+.008,.645,z+.013),(a,.645,z+.013),SHADE)
    for y in (DOWN,UP):
        duplicate(name,(0,y,0),190)


def _access_lights():
    batch('aero.stairs.signals',50)
    for y in (DOWN,UP):
        for x,z,d in LANDINGS:
            enter = (y==DOWN)==(d<0)
            for s in SIDES:
                u,v = x+d*1.208,y+s*.758
                tube((u,v,z+.471),(u+d*.011,v,z+.471),.052,DARK,10)
                col = 'light:4ACC8A' if enter else 'light:DA5551'
                tube((u+d*.011,v,z+.471),(u+d*.014,v,z+.471),.039,col,10,caps=(False,True))
                if enter:
                    e = u+d*.016
                    box((e-d*.001,v,z+.46),(.002,.009,.029),'F1F2D9')
                    tri((e,v-d*.021,z+.474),(e,v+d*.021,z+.474),
                        (e,v,z+.497),'F1F2D9')
                else:
                    box((u+d*.015,v,z+.471),(.002,.052,.009),'F1F2D9')


def _fixed_stair():
    """Wide open stair beside the outbound belt. The slope defines support."""
    batch('aero.stairs.fixed',180)
    n = 41
    dz,dx = (F2-F1)/n,RUN/n
    a,b = STAIR-1.31,STAIR+1.31
    for i in range(n):
        x,z = TOP+i*dx,F2-i*dz
        # Flush first nosing at slab level. The 168 mm risers are seen on
        # the return trip; the dark non-slip insets face the approach.
        for u,v,c in ((x,x+dx-.061,'A8A8A4'),(x+dx-.061,x+dx-.024,'505253'),
                      (x+dx-.024,x+dx,'CFCECA')):
            quad((u,a,z),(v,a,z),(v,b,z),(u,b,z),c)
        u = x+dx
        quad((u,b,z),(u,a,z),(u,a,z-dz),(u,b,z-dz),'909593')
    beam((TOP,STAIR,F2-.216),(LOW,STAIR,F1-.216),2.716,.332,'wall:979FA2')
    for s in SIDES:
        v = STAIR+s*1.34
        beam((TOP,v,F2),(LOW,v,F1),.14,.43,PANEL)
        beam((TOP,v,F2+.24),(LOW,v,F1+.24),.155,.041,STEEL)
        # Grey closed stringer with a fine vertical picket screen, two
        # polished rails inside it, and a capped return at each landing.
        # Leave the 29 mm hook clear of the flat landing's shoulder limit
        # as well as the slightly narrower sloped navigation strip.
        y = v-.117*s
        for h in (.754,1.04):
            tube((TOP,y,F2+h),(LOW,y,F1+h),.028,INOX,8)
            for x,z,d in LANDINGS:
                tube((x,y,z+h),(x+d*.57,y,z+h),.028,INOX,8,caps=(False,False))
        for x,z,d in LANDINGS:
            tube((x+d*.57,y,z+.732),(x+d*.57,y,z+1.062),.029,INOX,8)
            box((x+d*.304,v,z+.13),(.608,.11,.26),PANEL,caps=(False,True))
            box((x+d*.555,v,z+.642),(.055,.058,.821),STEEL)
            for h in (.754,1.03):
                beam((x+d*.555,v,z+h),(x+d*.555,y,z+h),.031,.032,STEEL)
        beam((TOP,v,F2+1.17),(LOW,v,F1+1.17),.065,.049,STEEL)
        for i in range(9):
            x,z = TOP+RUN*i/8,F2-(F2-F1)*i/8
            box((x,v,z+.70),(.048,.043,.931),STEEL,caps=(False,False))
            for h in (.754,1.035):
                beam((x,v,z+h),(x,y,z+h),.031,.025,STEEL)
    batch('aero.stairs.pickets',58)
    for s in SIDES:
        for j in range(1,104):
            if j%13==0:continue
            x,z = TOP+RUN*j/104,F2-(F2-F1)*j/104
            box((x,STAIR+1.34*s,z+.705),(.017,.022,.91),INOX,caps=(False,False))
    # Segmented shadow under the treads, visible along the 1F lateral path.
    batch('island.aero.stairs.stringers',260)
    for i in range(1,n,2):
        x,z = TOP+i*dx,F2-i*dz
        box((x,STAIR,z-.42),(.073,2.68,.077),SHADE)


def _screen(y0,y1,x,z,d):
    """Stainless infill at both platform edges with a tiled parapet foot."""
    w = y1-y0
    y = (y0+y1)*.5
    q = x+.083*d
    box((q,y,z+.149),(.18,w,.298),'D5D4CF',caps=(False,True))
    box((q,y,z+.307),(.194,w,.026),PANEL)
    box((q+.09*d,y,z+.224),(.004,w,.013),'838785')
    tube((q,y0,z+1.20),(q,y1,z+1.20),.033,INOX,8)
    box((q,y,z+.41),(.038,w,.042),STEEL)
    n = max(1,round(w/1.30))
    for i in range(n+1):
        v = y0+.027+(w-.054)*i/n
        box((q,v,z+.751),(.042,.042,.87),STEEL,caps=(False,False))
    count = max(2,round(w/(.112*n)))
    for j in range(1,n*count):
        if j%count==0:continue
        v = y0+.027+(w-.054)*j/(n*count)
        box((q,v,z+.80),(.023,.017,.746),INOX,caps=(False,False))


def _landing_edges():
    batch('aero.stairs.threshold',105)
    for x,z,d in LANDINGS:
        for lo,hi in _gaps(d):
            _screen(lo,hi,x,z,d)
        for y in (DOWN,UP):
            for s in SIDES:
                v = y+s*.985
                box((x+d*.726,v,z+.147),(1.437,.17,.294),'D2D1CC',caps=(False,True))
                box((x+d*.726,v,z+.304),(1.437,.173,.023),PANEL)
                box((x+d*.726,v-s*.085,z+.227),(1.435,.004,.015),'6E7776')
                # Horizontal return visible behind the short anti-cart posts.
                tube((x,v,z+1.198),(x+d*1.40,v,z+1.198),.03,INOX,8)
                box((x+d*.734,v,z+.405),(1.35,.032,.032),STEEL)
                for i in range(13):
                    w = .055+.112*i
                    box((x+d*w,v,z+.753),(.034 if i in (0,12) else .016,
                                            .025,.871),INOX,caps=(False,False))
        # Set the white sleeves forward of the looping belt, with a clear
        # centre for wheeled luggage. No post in front of the exit comb.
        y = DOWN if d<0 else UP
        for s in SIDES:
            u,v = x+d*1.64,y+.742*s
            block(u-.061,v-.061,u+.061,v+.061,z)
            tube((u,v,z),(u,v,z+.036),.059,SHADE,10,caps=(False,True))
            tube((u,v,z+.036),(u,v,z+.773),.042,'EEEAE1',10,caps=(False,False))
            for h,tint in ((.042,STEEL),(.615,'A14337'),(.734,'D99D35'),(.768,SHADE)):
                tube((u,v,z+h),(u,v,z+h+.023),.046,tint,10,caps=(False,h>.75))
    # Match the terminal's yellow guide at X=86.02. Keep the warning
    # surfaces beyond each stationary access plate and outside the steps.
    batch('aero.stairs.warning',52)
    for x,z,d in LANDINGS:
        for y in (DOWN,UP):
            for s in SIDES:
                warning(69.918 if d<0 else 85.7325,y+s*.288,z)
        for j in (-3,-1,1,3):
            warning(x+d*.98,STAIR+j*.288,z)


HEAD, TAIL = 70.30,85.215
EAVE, LIP = F2+3.06,F1+3.18
TURN = 83.80
KNEE = TURN-(EAVE-LIP)*sqrt(3)


def _soffit(x):
    return max(LIP,min(EAVE,EAVE-(x-KNEE)/sqrt(3)))


def _roof(manual):
    """One folded light-grey roof per flight, open to the air on both sides."""
    name = 'aero.stairs.canopy.'+('fixed' if manual else 'moving')
    half = 1.53 if manual else 1.23
    rows = (STAIR,) if manual else (DOWN,UP)
    prototype(name)
    # The lowest panel slips underneath the higher bus shelter at X=84.70.
    # Matching rings rather than closed panels avoid duplicate end surfaces.
    def fold(a,b,l,h,mat):
        last = None
        for x in (HEAD,KNEE,TURN,TAIL):
            z = _soffit(x)
            ring = [(x,a,z+l),(x,b,z+l),(x,b,z+h),(x,a,z+h)]
            if last is None:
                if a<0<b:
                    # At the head, the adjoining terrace roof supplies its
                    # own edge. The outer rails still close their cut ends.
                    last = ring
                    continue
                quad(*ring[::-1],mat)
            else:
                for j in range(4):
                    quad(last[j-1],last[j],ring[j],ring[j-1],mat)
            last = ring
        quad(*last,mat)
    fold(-half+.089,half-.089,0,.108,'metal:CFD0CA')
    for s in SIDES:
        q = s*(half-.04)
        fold(q-.054,q+.054,-.118,.154,STEEL)
        fold(q-.062,q+.062,.142,.169,PANEL)
        v = (half-.118)*s
        # Square posts and cap plates follow the exposed, narrow bays.
        for x in (HEAD+.20,KNEE,KNEE+2.93,TURN-2.93,TURN,TAIL-.15):
            h = _soffit(x)
            base = max(F1,min(F2,F2-(x-TOP)/sqrt(3)))
            box((x,v,(base+h)*.5-.033),(.078,.084,h-base-.066),STEEL)
            box((x,v,h-.12),(.169,.128,.055),INOX)
            if x<TOP or x>LOW:
                box((x,v,base+.047),(.118,.118,.093),INOX,caps=(False,True))
                for y in rows:
                    block(x-.061,y+v-.061,x+.061,y+v+.061,base)
            elif not manual:
                box((x,v-s*.09,base-.047),(.135,.237,.127),STEEL)
        if not manual:
            # A slim continuous safety screen outside the moving handrail.
            beam((TOP,v,F2-.05),(LOW,v,F1-.05),.105,.221,PANEL)
            beam((TOP,v,F2+.096),(LOW,v,F1+.096),.109,.058,STEEL)
            beam((TOP,v,F2+1.09),(LOW,v,F1+1.09),.058,.04,INOX)
            quad((TOP,v,F2+.115),(LOW,v,F1+.115),(LOW,v,F1+1.075),
                 (TOP,v,F2+1.075),'glass:B1C9C9')
    # The cross-girders cast the visible rhythm of shadows on the soffit.
    for x in (HEAD+.20,KNEE,KNEE+2.93,TURN-2.93,TURN,TAIL-.15):
        h = _soffit(x)
        box((x,0,h-.053),(.094,2*half-.148,.127),STEEL)
        box((x,0,h-.122),(.139,2*half-.156,.019),INOX)
    for i in range(1,12):
        x = KNEE+(TURN-KNEE)*i/12
        if not i%3:continue
        box((x,0,_soffit(x)-.008),(.028,2*half-.209,.034),'metal:939B99')
    for y in rows:
        duplicate(name,(0,y,0),265)


def _lighting():
    batch('aero.lights.stairs.main',100)
    for y in (STAIR,DOWN,UP):
        for x in (71.40,75.70,79.96,84.16):
            h = _soffit(x)
            box((x,y,h-.059),(.125,1.07,.139),SHADE)
            box((x,y,h-.132),(.086,1.01,.013),'light:FFF6DF',caps=(True,False))


def _directions():
    batch('aero.stairs.directions',136)
    for x,y,d,key,aspect in ((HEAD+.172,DOWN,-1,'aero_way_down',850/144),
                             (TAIL-.13,UP,1,'aero_way_up',620/108)):
        w = 2.099
        h = w/aspect
        top = _soffit(x)-.181
        lightbox((x,y,top-h*.5),w+.028,h+.028,(d,0),key,trim=.014)
        for s in SIDES:
            box((x,y+s*1.044,top+.036),(.058,.08,.121),SHADE)
    # Wrapped blue guide on the left as seen approaching from 1F. End at
    # the underside of the main bus shelter, not at the escalator hood.
    x,y = 85.80,-223.92
    tube((x,y,F1),(x,y,F1+4.48),.146,STEEL,12,caps=(False,False))
    box((x,y,F1+1.193),(.581,.581,2.386),'202D57',caps=(False,True))
    box((x,y,F1+.038),(.585,.585,.076),SHADE,caps=(False,True))
    sign((x+.292,y,F1+1.238),.556,.556*478/117,(1,0),'aero_film_up')
    # Seen from the set-down pavement, before turning into the up flight.
    sign((x,y-.292,F1+1.238),.556,.556*478/117,(0,-1),'aero_film_up')
    block(x-.296,y-.296,x+.296,y+.296,F1)


def _underside():
    """Posts, service casing and low planting seen from the ground-level path."""
    batch('island.aero.stairs.piers',235)
    # One crosshead carries the stair stringers. The down belt has a
    # separate sheet-metal machinery cover, angled to meet the underside.
    x = 77.10
    bed = F2-(x-TOP)/sqrt(3)-.389
    box((x,STAIR,bed-.12),(.394,2.708,.24),STEEL)
    tube((x,STAIR,G),(x,STAIR,bed-.235),.248,'B3B8B9',12,caps=(False,False))
    box((x,STAIR,G+.26),(.78,.78,.52),'C6C5BD',caps=(False,True))
    box((x,STAIR,bed-.31),(.62,.62,.161),STEEL)
    # Low rectangular curb below the open stair. The foliage stays
    # completely on the planted side of the adjacent walkway.
    box((x,STAIR,G+.164),(5.45,2.62,.328),'C9C5B8',caps=(False,True))
    box((x,STAIR,G+.339),(5.17,2.36,.022),'646048',caps=(False,True))
    for y in (DOWN,UP):
        a,b = 77.46,81.95
        top = F2-(a-TOP)/sqrt(3)-1.11
        base = G+.088
        box(((a+b)*.5,y,G+.044),(b-a+.26,2.31,.09),'AEAFA8',caps=(False,True))
        for s in SIDES:
            v = y+.94*s
            tri((a,v,base),(b,v,base),(a,v,top),'wall:CACCC8')
        box((a,y,(top+base)*.5),(.105,1.89,top-base),'wall:D8D7CF')
        # Access hatch with a single handle, pair of straps and vent.
        box((a-.064,y,base+.912),(.031,1.207,1.653),STEEL)
        box((a-.083,y,base+.912),(.009,1.159,1.602),'C0C3BF')
        box((a-.104,y-.452,base+.94),(.044,.046,.196),SHADE)
        for h in (.279,1.55):
            box((a-.091,y+.589,base+h),(.025,.057,.114),SHADE)
        for j in range(7):
            box((a-.094,y,base+.247+j*.042),(.017,.828,.02),STEEL)
    batch('island.aero.stairs.plants',77)
    for j in range(6):
        foliage(x+(j%3-1)*1.6,STAIR+(-.73 if j<3 else .73),
                G+.355,1.65,.78,.46,164+j,leaves=54)


def build():
    _navigation()
    _machine()
    _treads(DOWN,'down')
    _treads(UP,'up')
    _access_lights()
    _fixed_stair()
    _landing_edges()
    _roof(False)
    _roof(True)
    _lighting()
    _directions()
    _underside()
