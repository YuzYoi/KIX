"""International arrivals, Terminal 1, after the 2022 consolidation.

Passenger sequence and shared exit hall:
https://www.kansai-airport.or.jp/en/map  (the live floor guide is not a survey)
https://www.jal.co.jp/jp/en/inter/airport/kix/info/
https://assets.kansai-airports.co.jp/c32ad757-e_250919_pressrelease_phase4_newopen.pdf#page=18
References/04_Station/ANA_International/02_jalt_27.png is a schematic.
For the order and current count use the 2026 Customs plan in
reclaim_layout.py. Interior offsets, heights and routing in the model
are fitted to existing metre datums, not measurements for wayfinding.
The ceiling wells belong to ingress, the three open door sets to arrivals.
"""
from math import cos, sin, pi
import kit
from kit import batch, duplicate, block, quad, walk, tube
from terminal import slab
import reclaim_belts as belts
import reclaim_border as border
import reclaim_carts as carts
import reclaim_lifts as lifts
from reclaim_layout import (
    F1, CEILING, LEFT, RIGHT, FRONT, BACK, EXITS, WELLS, WELL_HALF, LOWER,
    UPPER, CENTRE, BELTS, SILVER, SATIN, PEWTER, GRAPHITE, COAL, LINER, SHELL,
    WHITE, GREEN, piece, pole, face, footprint, pendant,
)

PLASTER = 'wall:E5E3DB'
TILE = 'floor:C9C7BF'
HEADER = 3.12
JAMB = 3.78
# The service cores step in towards the inspection hall. Both accessible
# toilet alcoves face the main through route in the Customs plan, p.6.
CORES = ((LEFT,-108.,18.0), (36.,RIGHT,20.0))


def _gaps(start, end, cuts):
    x = start
    for a,b in sorted(cuts):
        if a > x:
            yield x,a
        x = max(x,b)
    if end > x:
        yield x,end


def _wall(a,b,y,lo,hi,d,mat):
    piece((a+b)/2,y,(lo+hi)/2,b-a,d,hi-lo,mat,caps=(lo>0,hi<CEILING))


def _hall():
    batch('reclaim.shell',252)
    slab(LEFT-.1,4.,RIGHT+.1,BACK+.25,F1,.36,LINER,TILE)
    # The floor is uninterrupted under both inclines. The ramp grid takes
    # priority over a lower flat walk at the same world X,Y.
    walk(LEFT,4.,RIGHT,BACK,F1)
    for x,s in ((LEFT,-1),(RIGHT,1)):
        piece(x+s*.09,(4.+BACK)/2,CEILING/2,.18,BACK-4.,CEILING,LINER)
        piece(x-s*.012,(4.+BACK)/2,.115,.024,BACK-4.,.23,PEWTER)
        block(x-.026,4.,x+.026,BACK,F1)
        for j in range(10):
            piece(x-s*.004,20.8+3.6*j,2.41,.008,.012,4.36,'878D90')
        for z in (1.28,2.46,3.64):
            piece(x-s*.005,36.41,z,.01,33.86,.01,'878D90')
    y = (4.85+FRONT)/2
    mouths = [(x-JAMB,x+JAMB) for x in EXITS]
    for l,r in _gaps(LEFT,RIGHT,mouths):
        _wall(l,r,y,0,CEILING,FRONT-4.85,SHELL)
        _wall(l,r,FRONT+.014,0,.20,.028,PEWTER)
        block(l,4.,r,FRONT+.028,F1)
        for z in (1.19,2.38,3.57):
            piece((l+r)/2,FRONT+.004,z,r-l,.008,.009,'9A9D9B')
    for j in range(-29,10):
        u = 3.6*j
        if all(abs(u-x)>JAMB+.02 for x in EXITS):
            piece(u,FRONT+.003,2.484,.011,.006,4.568,'9A9D9B')
    for x in EXITS:
        _wall(x-JAMB,x+JAMB,y,HEADER,CEILING,FRONT-4.85,SHELL)
        piece(x,y,2.921,JAMB*2,FRONT-4.84,.398,SATIN)
        for s in (-1,1):
            u = x+s*(JAMB-.052)
            piece(u,y,1.36,.104,FRONT-4.84,2.72,PEWTER)
            piece(u,FRONT+.008,1.364,.134,.016,2.728,SATIN)
            footprint(u,y,.136,.224)
        # The through signs behind the e-gates are visible over the
        # translucent side fences. Photo in May 2026, pen-and.co.jp below.
        piece(x,FRONT+.044,3.35,4.89,.088,1.19,'wall:C7CBC9')
        key = 'north' if x<0 else 'south'
        piece(x,FRONT+.101,3.472,1.075,.038,1.019,'222F5D')
        face(x,FRONT+.125,3.472,1.042,.986,'panel_'+key,(0,1))
        piece(x,FRONT+.113,2.772,7.58,.082,.299,'203460')
        face(x,FRONT+.158,2.772,2.59,.273,'panel_exit',(0,1))
    lift_gaps = lifts.openings()
    for l,r in _gaps(LEFT,RIGHT,belts.openings()+lift_gaps):
        _wall(l,r,BACK+.111,0,2.009,.222,LINER)
        _wall(l,r,BACK-.011,0,.139,.022,GRAPHITE)
    for l,r in _gaps(LEFT,RIGHT,lift_gaps):
        _wall(l,r,BACK+.111,2.009,CEILING,.222,LINER)
        block(l,BACK-.024,r,BACK,F1)
        for z in (2.323,3.126):
            piece((l+r)/2,BACK-.005,z,r-l,.01,.012,'8A8E90')
    for l,r in lift_gaps:
        _wall(l,r,BACK+.111,lifts.LINTEL,CEILING,.222,LINER)
    for i in range(1,90):
        u = -144+i*2.4
        if not any(l-.01<u<r+.01 for l,r in lift_gaps):
            piece(u,BACK-.006,2.755,.009,.012,1.477,'899298')
    # Service-door recesses beyond the shoulders in the May 2026 view.
    for u in (-124.2,-106.2,-89.,-68.4,-16.2,9.,34.2,51.3):
        piece(u,BACK-.04,1.176,1.30,.08,2.352,GRAPHITE)
        piece(u,BACK-.087,1.141,1.20,.031,2.282,'wall:7E8587')
        piece(u+.434,BACK-.111,1.06,.092,.022,.217,PEWTER)
        piece(u+.366,BACK-.147,1.089,.193,.051,.032,SATIN)
        piece(u,BACK-.106,1.59,.167,.009,.057,WHITE)
        piece(u,BACK-.116,1.6,.131,.013,.015,GRAPHITE)
        piece(u,BACK-.027,2.56,.429,.068,.184,WHITE)
        piece(u,BACK-.064,2.56,.366,.012,.136,GREEN)
        footprint(u,BACK-.09,1.3,.18)


def _ceiling_panel(a,b,c,d,level,mat):
    # Clockwise when seen from above. Do not bridge the two shaft cuts.
    z = F1+level
    quad((a,b,z),(a,d,z),(c,d,z),(c,b,z),mat)


def _ceiling():
    # 2025 terminal view shows a white soffit, downlights, shadow slots
    # and linear diffusers; 2026 shows the lower valance at the feed wall.
    # https://money.udn.com/money/story/5599/8665324
    # https://voyage.pen-and.co.jp/br132-report/
    batch('reclaim.soffit',248)
    wells = [(x-WELL_HALF,x+WELL_HALF) for x in WELLS]
    for a,c in _gaps(LEFT,RIGHT,wells):
        _ceiling_panel(a,FRONT,c,51.,CEILING,PLASTER)
        _ceiling_panel(a,51.,c,BACK,3.512,PLASTER)
        _wall(a,c,51.052,3.512,CEILING,.104,PLASTER)
        piece((a+c)/2,50.987,3.565,c-a,.026,.034,PEWTER)
    for a,c in wells:
        _ceiling_panel(a,FRONT,c,LOWER,CEILING,PLASTER)
        _ceiling_panel(a,UPPER,c,BACK,CEILING,PLASTER)
        # The shaft walls end against the underside at -13.8. The
        # stair module continues the returns on the upper side.
        for v,s in ((LOWER,-1),(UPPER,1)):
            piece((a+c)/2,v+s*.047,CEILING+.08,c-a,.094,.16,LINER)
        for u,s in ((a,-1),(c,1)):
            piece(u+s*.039,(LOWER+UPPER)/2,CEILING+.08,
                  .078,UPPER-LOWER,.16,LINER)
            piece(u+s*.063,52.9,4.156,.126,3.8,1.288,PLASTER)
            # Match the last steel skirt on the stair incline. A closed
            # return hides the 1 m gap to the back of the feed enclosure.
            piece(u-s*.048,(UPPER+BACK)/2,1.756,.076,BACK-UPPER,
                  3.512,LINER,caps=(False,False))
        block(a+.01,UPPER,c-.01,BACK,F1)
    # Texture-independent trim stops at the well sides. The long services
    # alternate shadow joints with deeper slotted cross-beams.
    for j in range(1,26):
        v = 5.+j*1.8
        for a,b in _gaps(LEFT,RIGHT,wells if v>LOWER else ()):
            heavy = j%4==0
            piece((a+b)/2,v,CEILING-.008,b-a,.12 if heavy else .011,.016,
                  'AAAFAE' if not heavy else '72787A')
            if heavy:
                for s in (-1,1):
                    piece((a+b)/2,v+s*.079,CEILING-.014,b-a,.038,.028,SATIN)
    for i in range(1,60):
        u = -144+i*3.6
        in_well = any(a-.01<u<b+.01 for a,b in wells)
        end = LOWER if in_well else 51.
        piece(u,(FRONT+end)/2,CEILING-.004,.008,end-FRONT,.008,'BBBAB3')
    # The punched acoustic soffit carries concentric square air outlets.
    # The #5 photograph shows metal-clad beams directly behind the displays.
    # Their spacing and sections are visual fits to the ceiling, not surveyed.
    # https://ameblo.jp/greenrose1/entry-12957002739.html
    def occupied(x,y):
        return ((LOWER-.32<y<UPPER+.32 and any(a-.32<x<b+.32 for a,b in wells))
                or (abs(x-CENTRE)<6.21 and y>32.52)
                or any(a-.32<x<b+.32 and y<t-.2 for a,b,t in CORES)
                or (30.3<y<51.32 and any(abs(x-u)<.98 for u in BELTS)))
    kit.prototype('reclaim.diffuser')
    _diffuser()
    for x in (-139.67+10.8*i for i in range(20)):
        for j in range(6):
            y = 9.55+7.2*j
            if not occupied(x,y):
                duplicate('reclaim.diffuser',(x,y,0),59)
    # Repeat finite 14.4 m strips. No lights through the stair voids,
    # inside closed service rooms or above lowered feed-wall soffits.
    kit.prototype('reclaim.ceiling.strip')
    for i in range(4):
        _luminaire(i*3.6,0)
    kit.prototype('reclaim.ceiling.single')
    _luminaire(0,0)
    for j in range(14):
        y = 5.+(j+.5)*3.6
        z = 0. if y<51 else 3.512-CEILING
        for k in range(15):
            xs = [-142.2+k*14.4+i*3.6 for i in range(4)]
            clear = [x for x in xs if not occupied(x,y)]
            if len(clear)==4:
                duplicate('reclaim.ceiling.strip',(xs[0],y,z),121)
            else:
                for x in clear:
                    duplicate('reclaim.ceiling.single',(x,y,z),121)


def _luminaire(x,y,height=CEILING):
    # One open-backed concentric trim and a single downward cap. Keep the
    # diffuser one connected surface for lights._patches, at 1.18 per lamp.
    def ring(r,h):
        return [(x+r*cos(i*pi/5),y+r*sin(i*pi/5),F1+height-h) for i in range(10)]
    outer = ring(.142,.001)
    for r,h,mat in ((.122,.018,SATIN),(.105,.013,GRAPHITE)):
        inner = ring(r,h)
        _rim(outer,inner,mat)
        outer = inner
    kit.cur.add(outer,[tuple(reversed(range(10)))],'light:FFF8E8')


def _rim(outer,inner,mat):
    n = len(outer)
    kit.cur.add(outer+inner,[((i+1)%n,i,i+n,(i+1)%n+n) for i in range(n)],mat)


def _diffuser():
    def square(r,h):
        return [(i*r,j*r,F1+CEILING-h) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    outer = square(.299,.002)
    for r,h,mat in ((.27,.013,SILVER),(.238,.015,LINER),(.215,.006,GRAPHITE),
                    (.18,.044,PEWTER),(.17,.052,SATIN),(.16,.007,GRAPHITE),
                    (.117,.056,PEWTER),(.105,.06,SATIN),(.095,.01,GRAPHITE),
                    (.052,.061,PEWTER)):
        inner = square(r,h)
        _rim(outer,inner,mat)
        outer = inner
    quad(*reversed(outer),SATIN)


def _board(landing):
    # Black pedestal, framed map, swivel cheeks, horizontal FIDS, then a
    # two-sided illuminated header. Pen & Voyage BR132, 8 May 2026, shows
    # the passengers' view from the 3/4 landing and the two side monitors.
    # https://voyage.pen-and.co.jp/br132-report/
    # https://g8906011.pixnet.net/blog/posts/9577793736
    piece(0,0,.087,1.932,.724,.174,GRAPHITE,caps=(False,True))
    piece(0,0,.208,1.852,.561,.068,SILVER)
    cabinet_top = 1.537+2.591/2
    piece(0,-.01,1.537,1.776,.379,2.591,LINER,caps=(False,False))
    piece(0,.192,.988,1.754,.075,1.074,COAL)
    if not landing:
        face(0,.234,.988,1.702,1.021,'panel_directory',(0,1))
    piece(0,.204,2.166,2.167,.128,1.253,COAL)
    face(0,.272,2.166,2.105,1.184,'lcd_claim',(0,1))
    # The reverse face and section depth are fitted. Both faces stand
    # just proud of the case below. End the hangers on the top return
    # so neither post passes in front of either language panel.
    centre, height = .036, .486
    top = cabinet_top+height
    for s in (-1,1):
        u=s*1.111
        tube((u-s*.036,.178,F1+2.16),(u+s*.055,.178,F1+2.16),.111,SILVER,12)
        piece(u,-.043,2.154,.062,.419,.131,PEWTER)
        piece(s*.718,centre,(top+CEILING)/2,.097,.104,CEILING-top,
              GRAPHITE,caps=(False,False))
    kit.lightbox((0,centre,F1+cabinet_top+height/2),2.193,height,(0,1),
                 'reclaim_way_info','reclaim_way_info',depth=.504,trim=.021)
    piece(0,-.228,1.857,1.589,.057,.93,PEWTER)
    face(0,-.261,1.857,1.55,.882,'lcd_claim')
    if landing:
        for s,key in ((-1,'lcd_routes'),(1,'lcd_declare')):
            u = s*1.845
            piece(u,0,.056,.991,.579,.112,GRAPHITE,caps=(False,True))
            piece(u,-.041,.361,.819,.258,.498,PEWTER)
            piece(u,.028,1.436,.949,.147,1.654,COAL)
            face(u,.106,1.436,.894,1.59,key,(0,1))
            # Centre the key in the lower 32 mm bezel below the LCD.
            piece(u,.11,.625,.086,.018,.011,'858784')


def _boards():
    for landing in (True,False):
        key = 'reclaim.info.'+('landing' if landing else 'mid')
        kit.prototype(key)
        _board(landing)
        for u in (WELLS if landing else (BELTS[3],BELTS[4],BELTS[5])):
            y = 24.42 if landing else 25.37
            duplicate(key,(u,y,0),109)
            footprint(u,y,2.332,.725)
            if not landing:
                continue
            name = 'north' if u<0 else 'south'
            batch('reclaim.info.map.'+name,90)
            face(u,y+.234,.988,1.702,1.021,'panel_directory_'+name,(0,1))
            for s in (-1,1):
                footprint(u+s*1.845,y,.991,.58)
            pendant(u,27.53,3.65,4.178,.697,'way_'+name)
    batch('reclaim.info.customs',107)
    for x in (-86.4,CENTRE,14.4):
        pendant(x,22.04,3.47,3.746,.616,'way_customs')


def _amenities():
    # Information in the Customs guide: accessible facilities at each
    # end. Only the public recesses are represented. The entrance returns
    # screen the closed rooms and there is no collision-only doorway.
    for i,(l,r,y) in enumerate(CORES):
        batch('reclaim.services.'+str(i),145)
        x = l+12.1 if not i else r-10.3
        _wall(l,r,y-1.916,0,CEILING,.21,LINER)
        block(l,4.,r,y-1.811,F1)
        # Close the customs-facing return of the inaccessible service
        # core. The end nearest the hall doors is visible from the gates.
        u,s = (l,-1) if i else (r,1)
        depth = y-2.021-FRONT
        mid = FRONT+depth/2
        piece(u-s*.09,mid,CEILING/2,.18,depth,CEILING,LINER)
        piece(u+s*.012,mid,.0715,.024,depth,.143,PEWTER)
        block(u-.024,FRONT,u+.024,y-1.81,F1)
        for z in (1.04,2.071,3.118,4.166):
            piece(u+s*.006,mid,z,.012,depth,.012,'898E91')
        alcoves = [(x+d-1.078,x+d+1.078) for d in (-3.,0.,3.)]
        for a,b in _gaps(l,r,alcoves):
            _wall(a,b,y-.906,0,CEILING,1.812,LINER)
            _wall(a,b,y+.012,0,.143,.024,PEWTER)
            block(a,y-1.812,b,y+.024,F1)
            for z in (1.04,2.071,3.118,4.166):
                piece((a+b)/2,y+.006,z,b-a,.012,.012,'898E91')
        for j,(a,b) in enumerate(alcoves):
            u = (a+b)/2
            _wall(a,b,y-.906,2.584,CEILING,1.812,LINER)
            piece(u,y-1.762,1.167,1.817,.098,2.334,GRAPHITE)
            piece(u,y-1.693,1.131,1.732,.061,2.262,'wall:E6E5DD')
            piece(u+.719,y-1.609,1.088,.036,.09,.563,SILVER)
            face(u,y-1.658,1.65,.298,.298,'panel_wc'+str(j),(0,1))
            footprint(u,y-1.699,1.817,.273)
            piece(u,y+.043,2.967,.691,.086,.682,GRAPHITE)
            face(u,y+.09,2.967,.661,.654,'way_wc'+str(j),(0,1))
            piece(u,y-1.055,2.562,1.8,.094,.037,'light:FFF4DD')
        for u in (x-4.26,x+4.26):
            piece(u,y+.04,1.295,.059,.08,2.59,SATIN)
            footprint(u,y+.04,.06,.08)
        pendant(x,y+1.09,3.34,3.23,.712,'way_toilets')


def _carts():
    # Leave the handles projecting into the pickup side of the corral.
    carts.prototypes()
    for stock,x in enumerate((-125.1,-105.8,-87.3,-71.1,-18.,8.,35.,51.4,-34.24)):
        count = (3,4,3,4,3,4,3,3,4)[stock]
        y = 32.27
        half = .332*count+.12
        batch('reclaim.cart.rails.'+str(stock),66)
        for side in (-1,1):
            u = x+side*half
            for v in (y-.44,y+.49):
                pole(u,v,0,.672,.031,SILVER)
                pole(u,v,0,.052,.079,PEWTER)
            tube((u,y-.44,F1+.664),(u,y+.49,F1+.664),.033,SILVER)
        tube((x-half,y+.49,F1+.665),(x+half,y+.49,F1+.665),.031,SILVER)
        for i in range(count):
            u = x+.664*(i-(count-1)/2)
            carts.park(u,y-.062-.034*((i+stock)%3),stock,i)
        footprint(x,y-.034,half*2+.153,1.25)


def build():
    _hall()
    _ceiling()
    lifts.build(_luminaire,TILE)
    _boards()
    _amenities()
    _carts()
    belts.build()
    border.build()
    # The route map reads the physical number-column positions.
    kit.world['baggageBelts'] = [[i,x,36.72,F1] for i,x in enumerate(BELTS,1)]
    kit.spot('reclaimNorth','1F · 北侧行李提取',-108.85,30.14,F1,-38,2)
    kit.spot('reclaimSouth','1F · 南侧行李提取',15.1,30.11,F1,36,2)
    kit.spot('quarantineDesk','1F · 动植物检疫',CENTRE+1.22,24.17,F1,-9,3)
    # Both headings let the visitor continue straight through the
    # inspection line. Leave the North/South header visible beyond it.
    kit.spot('customsNorth','1F · 北侧海关',-93.07,23.10,F1,162.8,2)
    kit.spot('customsSouth','1F · 南侧海关',17.54,24.35,F1,177.4,-2)
