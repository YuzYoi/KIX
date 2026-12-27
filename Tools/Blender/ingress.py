"""T1 international arrivals. +X south, +Y apron, absolute feet in metres.

The binary split at quarantine, two halls, apron promenade, connection
before immigration and two direct reclaim descents are taken from the
operator's renovated plan and passenger guides.
https://kar.or.jp/review/wp-content/uploads/2026/11/スライド30-scaled.png
https://www.mlit.go.jp/koku/content/001982331.pdf#page=7
https://www.jal.co.jp/jp/ja/inter/airport/kix/info/index.html
https://www.kansai-airport.or.jp/node/86
https://www.customs.go.jp/osaka/kanku_t1_tetsuzuki.pdf#page=5
https://rs.kansai-airports.co.jp/business/advertising/kaa_ad_map_kix.pdf#page=7
The advertising map's indexed station, 2F to 3F and baggage-claim arrows
corroborate the route. Do not date the illustrated content using ad bookings.

Aviation Wire reports 38 lanes and 2,071 m² per side, Travel Watch
roughly 2,300 m². Treat these as scope indicators, not measured plans.
https://www.aviationwire.jp/archives/318504
https://www.aviationwire.jp/archives/320349
https://travel.watch.impress.co.jp/docs/news/1670582.html
Views 0008, 0066, 0200, 0220, 0248, 0267, 0278 and 0362 show oak
pillars, the corner media ribbon, acoustic ceiling and inspection fronts.
The working fit uses 14 dual desks, 8 reader lanes and 2 walk-through
lanes per hall. Subdivision, lane order, lighting, room boundaries and
positions along the existing 14.4 m grid are estimates. See the local
modules for photographic references and adjustments around other floors.
This is a reversible public walkthrough. Checkpoints are static exhibits.
"""
from math import ceil
from kit import batch, prototype, duplicate, box, tube, block, sign, spot, beam
import ingress_central
import ingress_desks
import ingress_gallery
import ingress_shop
import ingress_stairs
import ingress_transit
from ingress_stairs import NORTH, SOUTH, SHOP_Y
from ingress_fit import (F3, SIDES, OAK, ASH, SEAM, SILVER, METAL, TRIM, PEARL,
                         PLASTER, CLOUD, GLASS, LIGHT, OCHRE, segment, panel,
                         deck, ceiling, dots, board, oak, fins)
from terminal import roof

EDGE, BACK = 94.5, 65.8
EAVE, INNER, OUTER = 79.85, 50.4, 129.6
H = 3.48
SOFFIT = F3+H
GATE, ROW, Y_GATE = 59.9, 71.2, 86.84
WTG = (79.31,81.14)
MANUAL = tuple(round(63.6+i*3.6,2) for i in range(14))
KIOSKS = tuple((round(x+i*1.3,2),78.06) for x in (68.45,81.5,95.77,109.20)
               for i in range(5))


def _span(s,a,b):
    return (a,b) if s>0 else (-b,-a)


def _screen(x,y,u,v,h=2.08,first=True):
    """Post-mounted glass closures at the ends of a staffed bank."""
    length=abs(u-x)+abs(v-y)
    n=max(1,ceil(length/1.8))
    for i in range(0 if first else 1,n+1):
        t=i/n
        a,b=x+(u-x)*t,y+(v-y)*t
        box((a,b,F3+h/2),(.057,.057,h),SILVER,caps=(False,True))
    if not first:
        y+=.027
    segment(x,y,u,v,F3+.126,F3+h,GLASS)
    for z,d in ((.079,.158),(1.087,.037),(h,.043)):
        box(((x+u)/2,(y+v)/2,F3+z),(abs(u-x) or .054,abs(v-y) or .054,d),SILVER)
    block(min(x,u)-.031,min(y,v)-.031,max(x,u)+.031,max(y,v)+.031,F3)


def _posts(name):
    """Brushed steel crowd posts. The dark retractable tape clears the base."""
    prototype(name)
    for z0,z1,r,m in ((0,.038,.152,METAL),(.038,.074,.095,SILVER),
                       (.074,.89,.029,SILVER),(.89,1.035,.047,TRIM)):
        tube((0,0,z0),(0,0,z1),r,m,8,caps=(False,True))


def _tape(x,y,u,v):
    n=max(1,ceil((abs(u-x)+abs(v-y))/2.50))
    for i in range(n+1):
        t=i/n
        duplicate('ingress.hall.post',(x+t*(u-x),y+t*(v-y),F3),58)
    box(((x+u)*.5,(y+v)*.5,F3+.962),(abs(u-x) or .019,abs(v-y) or .019,.066),'313D4B')
    block(min(x,u)-.082,min(y,v)-.082,max(x,u)+.082,max(y,v)+.082,F3)


def _pillar():
    prototype('ingress.hall.pier')
    box((0,0,.075),(1.114,1.14,.15),SILVER,caps=(False,True))
    box((0,0,(H+.15)/2),(1.108,1.134,H-.15),ASH,caps=(False,False))
    for s in SIDES:
        box((s*.556,0,1.788),(.006,.013,3.281),'977051')
        box((0,s*.569,1.788),(.013,.006,3.281),'977051')
        for j in (-.094,.094):
            box((j,s*.575,.318),(.096,.018,.141),METAL)
            for k in (-1,1):
                box((j+k*.018,s*.587,.328),(.01,.01,.034),TRIM)
    # A black information display attached to the projecting service bracket.
    box((0,.608,2.947),(.325,.09,.222),TRIM)
    box((0,.688,2.958),(1.15,.117,.671),TRIM)
    box((0,.748,2.958),(1.092,.01,.612),'metal:1D2D36')
    prototype('ingress.hall.extinguisher')
    box((0,0,.024),(.291,.264,.048),'A34531',caps=(False,True))
    tube((0,0,.049),(0,0,.536),.093,'AE3228',12)
    tube((0,0,.537),(0,0,.583),.061,'A13227',10)
    tube((0,0,.578),(0,0,.638),.022,SILVER,8)
    box((-.036,0,.644),(.182,.044,.039),TRIM)
    tube((.049,0,.632),(.137,0,.537),.016,TRIM,6)
    tube((.137,0,.538),(.12,0,.175),.016,TRIM,6)
    box((0,-.119,.741),(.063,.022,1.45),SILVER)
    box((0,-.098,1.38),(.285,.021,.212),PLASTER)
    sign((0,-.083,1.38),.269,.198,(0,1),'ingress_print_fire')
    box((0,.093,.357),(.114,.006,.181),PLASTER)
    for i in range(3):
        box((0,.098,.385-i*.021),(.084,.003,.009),'243657')


def _hall_floor(s):
    a,b=_span(s,INNER,OUTER)
    # Only the southern post-control corridor turns inwards over reclaim.
    # The 4F stair and 3F departure deck are never additional walk patches.
    for j,(l,r) in enumerate(((INNER,79.2),(79.2,108.),(108.,OUTER))):
        batch('ingress.hall.paving.%d.%d'%(s,j),162)
        lo,hi=_span(s,l,r)
        deck(lo,BACK,hi,EDGE)
    batch('ingress.hall.closure.'+str(s),164)
    ceiling(a,BACK,b,EAVE,SOFFIT)
    c,d=_span(s,INNER,62.1)
    ceiling(c,EAVE,d,EDGE,SOFFIT)
    c,d=_span(s,115.20,OUTER)
    ceiling(c,EAVE,d,86.47,SOFFIT)
    # On the inner long edge the transfer room and airside lounge are
    # sealed independently. The door here is a closed public washroom.
    lo,hi=_span(s,INNER,INNER+.108)
    panel(lo,BACK if s<0 else 70.20,hi,EDGE,F3,SOFFIT,PLASTER)
    l,r=_span(s,INNER,INNER+.119)
    block(l,BACK if s<0 else 70.20,r,EDGE,F3)
    # An inaccessible service pocket behind the health consultation desk.
    lo,hi=_span(s,115.20,OUTER)
    block(lo,BACK,hi,86.47,F3)
    lo,hi=_span(s,115.20,OUTER-.122)
    panel(lo,86.372,hi,86.47,F3,SOFFIT,PLASTER)
    x=s*115.2
    segment(x,BACK+.076,x,86.372,F3,SOFFIT,PLASTER)
    segment(x-s*.018,BACK,x-s*.018,86.372,F3,F3+.139,METAL)
    # The bridge to the south well is outside the office footprint. At
    # x=50.4 only this 4.4 m span is opened in the shared inner partition.
    if s==1:
        deck(39.6,BACK,INNER,70.2)
        ceiling(39.6,BACK,INNER,70.2,SOFFIT)
        panel(39.718,70.08,INNER,70.2,F3,SOFFIT,PLASTER)
        block(39.6,70.08,INNER,70.2,F3)
        panel(39.6,BACK,39.718,70.08,F3,SOFFIT,PLASTER)
        block(39.6,BACK,39.718,70.08,F3)
    xs=((-115.2,-82.8),(-75.6,-INNER)) if s<0 else ((46.8,115.2),)
    for l,r in xs:
        panel(l,BACK,r-.108 if r==-INNER else r,BACK+.076,F3,SOFFIT,PLASTER)
        block(l,BACK,r,BACK+.105,F3)
        oak(r,BACK+.079,l,BACK+.079,F3,SOFFIT,pitch=7.2,wide=True)
        n=ceil((r-l)/12.6)
        for i in range(n):
            u=l+(r-l)*(i+.5)/n
            turn='left' if u<NORTH else 'right'
            box((u,BACK+.146,F3+H*.5),(1.209,.097,H),'25252A',caps=(False,False))
            sign((u,BACK+.198,F3+1.862),1.051,2.411,(0,1),'ingress_panel_bag_'+turn)
            block(u-.605,BACK+.092,u+.605,BACK+.201,F3)
    x=NORTH if s<0 else SOUTH
    board(x,BACK+.36,F3+2.89,2.44,.61,(0,1),'way_arrive',SOFFIT)
    # Shallow closure joining the two independently finished ceilings.
    segment(x-3.6,BACK,x+3.6,BACK,SOFFIT,F3+3.58,PLASTER)


def _doors(s):
    # Aviation Wire 0248 and 0362. Large mint wall graphic to one side of
    # the passage, with the all-gender door and narrow obscured glass.
    x=s*(INNER+.112)
    oak(x,70.20 if s>0 else EDGE,x,EDGE if s>0 else BACK,F3,SOFFIT,pitch=2.4)
    signx=x+.076*s
    box((x+.033*s,92.898,F3+1.397),(.067,2.946,2.672),'26282C')
    sign((signx,92.898,F3+1.374),2.847,1.942,(s,0),
         'ingress_lit_wc'+('_right' if s<0 else ''))
    l,r=_span(s,INNER+.106,INNER+.202)
    block(l,90.828,r,94.371,F3)
    fins(x+.047*s,90.828,x+.047*s,91.388,F3+.136,F3+3.07,.112,.071,.043)
    for y in (78.04,87.1):
        box((x+.018*s,y,F3+1.211),(.036,1.544,2.422),SEAM,caps=(False,True))
        box((x+.057*s,y,F3+1.189),(.046,1.446,2.37),'D2C6B4',caps=(False,True))
        box((x+.092*s,y-.39*s,F3+1.56),(.028,.27,1.168),SILVER)
        box((x+.111*s,y-.39*s,F3+1.56),(.012,.22,1.123),'metal:526266')
        for j in range(9):
            box((x+.087*s,y-.396*s,F3+.304+j*.039),(.013,.322,.017),'847767')
        sign((x+.088*s,y+.233*s,F3+1.46),.391,.483,(s,0),'ingress_film_access')
        box((x+.046*s,y+1.161*s,F3+1.265),(.089,.768,2.53),'39383D',
            caps=(False,True))
        sign((x+.095*s,y+1.161*s,F3+1.932),.682,1.048,(s,0),'ingress_panel_wc')
        a,b=_span(s,INNER+.1,INNER+.228)
        block(a,y-1.569,b,y+1.569,F3)


def _checkline(s):
    _screen(s*61.717,ROW,s*GATE,ROW)
    _screen(s*112.283,ROW,s*115.18,ROW)
    _screen(s*GATE,ROW,s*GATE,WTG[0]-.813,first=False)
    _screen(s*GATE,Y_GATE+4*ingress_desks.PITCH+.25,s*GATE,EDGE)
    # Low indexing tape to either side of the reader bank and a continuous
    # orange wait band in front of the manual positions.
    # End the shorter walk-through dividers clear of the corner pier.
    # It leaves a 1.40 m turn beside the first lane on both approaches.
    for y,reach in ((WTG[0]-.615,2.85),(WTG[0]+.768,2.85),
                    (Y_GATE+4*ingress_desks.PITCH,3.807)):
        _tape(s*(GATE+1.825),y,s*(GATE+reach),y)
    for x in (67.2,77.96,89.40,102.16,114.57):
        _tape(s*x,80.513,s*x,84.81)
    for u in (64.8,79.2,93.6,108):
        x,y=s*u,78.63
        duplicate('ingress.hall.pier',(x,y,F3),122)
        block(x-.563,y-.596,x+.563,y+.757,F3)
        if u in (64.8,93.6):
            a,b=x+s*.396,y+.754
            duplicate('ingress.hall.extinguisher',(a,b,F3),46)
            block(a-.149,b-.134,a+.149,b+.134,F3)
    for j,x in enumerate((67.2,81.60,96.0,106.8)):
        board(s*x,73.11,F3+2.867,2.465,.672,(0,1),
              'way_foreign' if j else 'way_japan',SOFFIT)


def _veneer(s):
    # The black and yellow header faces the incoming stream. Project the
    # folded channel clear of the timber battens in front of the façade.
    key='n' if s<0 else 's'
    batch('ingress.hall.reveal.'+key,172)
    x=s*62.1
    a,b=_span(s,INNER,62.1)
    z0=SOFFIT+.273
    z1=F3+5.273
    z2=F3+7.755
    # 4F ends at y=79.85. A real cladding return fills the height between
    # 3F's acoustic soffit and that existing slab without copying the deck.
    l,r=_span(s,62.1,OUTER)
    panel(l,EAVE+.004,r,EAVE+.086,SOFFIT,z0,CLOUD)
    lo,hi=_span(s,62.1,115.2)
    ceiling(lo,EAVE,hi,EAVE+.086,SOFFIT)
    panel(l,EAVE+.004,r,EAVE+.083,z0,z1,'29272A')
    fins(l,EAVE+.129,r,EAVE+.129,z0,z1,.136,.081,.053)
    box(((l+r)/2,EAVE+.133,z0), (r-l-.01,.143,.055),OAK)
    box(((l+r)/2,EAVE+.127,z1), (r-l-.01,.142,.056),ASH)
    lo,hi=_span(s,62.1,80.1)
    panel(lo,EAVE+.004,hi,EAVE+.134,z1,z2,'wall:EDECEA',(False,True))
    lo,hi=_span(s,100.8,OUTER)
    panel(lo,EAVE+.004,hi,EAVE+.067,z1,roof(EAVE),'wall:D3D3CB')
    # The inner portal above automated gates meets the lounge screen at
    # y=94.50. The upper metre returns into the rolled ceiling at this end.
    lo,hi=_span(s,61.968,62.1)
    panel(lo,EAVE,hi,EDGE,SOFFIT,z0,CLOUD)
    panel(lo,EAVE,hi,EDGE,z0,z1,'282729')
    panel(lo,EAVE,hi,EDGE,z1,z2,'wall:E5E6E2',(False,True))
    fins(x+s*.047,EAVE,x+s*.047,EDGE,z0,z1,.137,.083,.05)
    for z in (z0,z1):
        box((x+s*.053,(EAVE+EDGE)/2,z),(.113,EDGE-EAVE-.01,.049),OAK)
    segment(a,EDGE,b,EDGE,SOFFIT,z2,'wall:D6D7D2')
    segment(a,EAVE+.007,b,EAVE+.007,SOFFIT,z2,'wall:DBDCD6')
    ceiling(a,EAVE,b,EDGE,z2,'wall:E3E2D9')
    # In view 0200 the two LCDs turn the corner, but the yellow legend
    # is confined to the incoming face. The adjacent face has speakers.
    board(x+s*.172,86.841,F3+4.483,7.132,1.091,(s,0),'way_entry_'+key,depth=.147)
    # The cast arm at x=±64.8, y=82.8 enters the lining near y=84.1.
    # Terminate the inset screen past its collar, as in image 0200.
    board(x+s*.172,89.314,F3+6.50,8.846,1.504,(s,0),'lcd_bay',depth=.148)
    board(s*70.67,EAVE+.251,F3+6.50,11.803,1.997,(0,1),'lcd_bay',depth=.148)
    for d in SIDES:
        box((x+s*.054,86.841,F3+4.483+d*.362),(.114,6.56,.064),TRIM)
        box((x+s*.054,89.314,F3+6.50+d*.539),(.114,8.44,.077),TRIM)
        box((s*70.67,EAVE+.157,F3+6.50+d*.729),(11.17,.073,.077),TRIM)
    for i in range(9):
        u=s*(65.32+6.06*i)
        box((u,EAVE+.192,F3+4.497),(.493,.054,.486),'29292B')
        tube((u,EAVE+.221,F3+4.497),(u,EAVE+.243,F3+4.497),.179,TRIM,12)
        tube((u,EAVE+.243,F3+4.497),(u,EAVE+.247,F3+4.497),.141,'191E22',12)
    # At the consultation end the suspended wall is continuous with the
    # partition. A soffit and glazed brow meet the wing's lower ceiling.
    lo,hi=_span(s,115.2,OUTER)
    panel(lo,86.37,hi,86.47,SOFFIT,F3+5.074,PLASTER,(False,True))
    u=s*115.2
    segment(u,EAVE,u,86.37,SOFFIT,F3+5.074,PLASTER)
    for i in range(12):
        x=s*(63.08+i*4.55)
        for d in SIDES:
            tube((x+d*.142,EAVE+.188,SOFFIT+.093),
                 (x+d*.142,EAVE+.188,SOFFIT+.046),.063,LIGHT,8)
            box((x+d*.142,EAVE+.135,SOFFIT+.094),(.151,.143,.04),PEARL)


def _booth(s):
    """Low paired worktop, belt rails and counter optics.

    Public consultation on arrival is confirmed by JAL and the local
    Quarantine Station. The latter's keneki-counter.gif is an earlier
    view, used for the folded steel desk, paired stands and consultation
    screen only. Refit positions and colours are estimated. No lane
    numbers are carried over from the pre-renovation photograph.
    https://www.forth.go.jp/keneki/kanku/intro/sodan.html
    https://www.forth.go.jp/keneki/kanku/intro/keneki-counter.gif
    """
    x,y=s*116.0,91.744
    block(x-.476,y-.776,x+.476,y+.776,F3)
    box((x,y,F3+.066),(.812,1.431,.132),TRIM,caps=(False,False))
    box((x,y,F3+.541),(.865,1.519,.818),'metal:B7BBB9',caps=(False,False))
    box((x,y,F3+.976),(.933,1.541,.052),PEARL)
    box((x+s*.437,y,F3+.459),(.014,.014,.638),METAL)
    for j in SIDES:
        u,v=x-.092*s,y+j*.532
        for k in SIDES:
            box((u+s*.064,v+k*.087,F3+1.027),(.024,.021,.076),METAL)
        box((u+s*.064,v,F3+1.118),(.047,.37,.164),PEARL)
        sign((u+s*.089,v,F3+1.118),.333,.113,(s,0),'ingress_lcd_passengers')
        # Raised steel mounts with a separate shallow information plate.
        tube((u-.111*s,v,F3+1.005),(u-.111*s,v,F3+1.69),.028,TRIM,8)
        tube((u-.111*s,v,F3+1.46),(u-.111*s,v,F3+1.526),.049,SILVER,8)
        for k in SIDES:
            beam((u-.111*s,v,F3+1.323),(u-.208*s,v+.138*k,F3+1.003),.024,.022,TRIM)
        box((u-.078*s,v,F3+1.743),(.226,.137,.118),METAL)
        tube((u+.034*s,v,F3+1.742),(u+.071*s,v,F3+1.742),.047,TRIM,12)
        tube((u+.071*s,v,F3+1.742),(u+.074*s,v,F3+1.742),.032,'metal:314157',10)
        # Restrained rubber caps and narrow, folded yellow edge strip.
        box((u-.079*s,v,F3+1.816),(.201,.122,.026),OCHRE)
        box((u-.044*s,v-.254*j,F3+1.032),(.183,.243,.061),'E5E9E8')
    # A hinged barrier closes the back of the equipment strip. The through
    # lines on each side and the turn into the gallery remain entirely open.
    for j in SIDES:
        a,b=sorted((x+j*.542,x+j*1.441))
        segment(a,y,b,y,F3+.128,F3+.96,GLASS)
        for z in (.101,.987):
            box(((a+b)*.5,y,F3+z),(b-a,.069,.055),SILVER)
        for i in range(8):
            u=a+(b-a)*(i+.5)/8
            box((u,y,F3+.544),(.031,.064,.834),SILVER)
        block(a-.039,y-.038,b+.039,y+.038,F3)
        for u in (a,b):
            tube((u,y,F3),(u,y,F3+1.054),.037,METAL,8,caps=(False,True))
    # A dedicated blue/white display points back to the staffed side room.
    board(s*120.41,92.81,F3+2.653,1.659,.926,(s,0),
          'lcd_consult_'+('left' if s>0 else 'right'),ingress_gallery.underside)


def _health(s):
    """Consultation counter beside the through lanes. No inspection simulation."""
    batch('ingress.hall.health.'+str(s),111)
    x=s*120.6
    y=86.992
    for dx in (-1,1):
        p=x+dx*1.136
        box((p,y,F3+.079),(2.23,.775,.158),METAL,caps=(False,True))
        box((p,y,F3+.566),(2.265,.816,.816),ASH,caps=(False,False))
        box((p,y,F3+.998),(2.265,.901,.048),CLOUD)
        box((p,y+.462,F3+.56),(1.978,.03,.416),'628D92')
        for j in SIDES:
            box((p+j*1.086,y+.325,F3+1.417),(.036,.039,.794),SILVER)
        segment(p-1.095,y+.332,p+1.095,y+.332,F3+1.162,F3+1.818,GLASS)
        box((p,y+.328,F3+1.821),(2.167,.041,.038),SILVER)
        box((p-.491,y,F3+1.19),(.044,.068,.34),TRIM)
        box((p-.491,y,F3+1.422),(.529,.06,.356),'292F34')
        box((p-.491,y+.031,F3+1.419),(.442,.015,.292),'metal:4C565E')
        box((p+.478,y+.361,F3+1.453),(.363,.02,.474),PEARL)
        sign((p+.478,y+.376,F3+1.453),.341,.46,(0,1),'ingress_print_health')
    block(x-2.276,y-.468,x+2.276,y+.499,F3)
    box((x,86.477,F3+2.482),(2.375,.026,.439),TRIM)
    board(x,86.548,F3+2.482,2.843,.883,(0,1),'way_health',depth=.139)
    # A folded stainless dado and writing ledges give the consultation
    # desk a readable back and a visible contact with the screen frame.
    l,r=_span(s,115.20,129.46)
    panel(l,86.47,r,86.485,F3,F3+.143,METAL,(False,True))
    block(l,86.47,r,86.49,F3)
    for u in (x-1.136,x+1.136):
        box((u,y+.413,F3+.913),(2.099,.016,.017),SILVER)
        box((u,y+.427,F3+.559),(1.979,.045,.266),'6C9494')
        for d in SIDES:
            box((u+d*.97,y+.487,F3+.56),(.021,.014,.419),SILVER)
        for j in range(3):
            box((u+.369,y-.099,F3+1.034+j*.026),(.291,.192,.026),
                ('73818A','93B6BB','E1E4D8')[j])
        box((u-.493,y+.19,F3+1.046),(.451,.124,.047),TRIM)
    # Light grey health room and the small opaque leaf behind the desk.
    u=s*125.077
    box((u,86.506,F3+1.142),(1.495,.07,2.284),METAL,caps=(False,True))
    box((u,86.545,F3+1.124),(1.406,.026,2.242),PLASTER,caps=(False,True))
    box((u+.504,86.592,F3+1.049),(.059,.066,.468),SILVER)
    block(u-.748,86.47,u+.748,86.63,F3)
    for i in range(9):
        box((u-.391,86.564,F3+.353+i*.032),(.297,.016,.016),'888A86')
    box((u-.392,86.572,F3+1.58),(.279,.029,.863),SILVER)
    box((u-.392,86.593,F3+1.58),(.226,.016,.803),'metal:435965')
    for d in SIDES:
        p=u+d*.765
        box((p,86.476,F3+1.81),(.016,.012,3.18),'A4A8A4')
    # Open straight lines to the hall, plus the pre-screen transfer branch.
    for y in (88.03,93.728):
        _tape(s*113.59,y,s*118.41,y)
    _booth(s)
    # A visible consultation notice at the start of the checking lanes.
    u=s*118.82
    for dy in (88.10,93.961):
        box((u,dy,F3+.045),(.467,.695,.09),SILVER,caps=(False,True))
        box((u,dy,F3+.657),(.066,.069,1.139),METAL)
        box((u,dy,F3+1.468),(.084,.603,.798),TRIM)
        sign((u+s*.046,dy,F3+1.468),.566,.759,(s,0),'ingress_print_health')
        block(u-.235,dy-.349,u+.235,dy+.349,F3)


def _ceiling(s):
    # The principal luminous surfaces are warm round spots in a recessed
    # black slot and diffuse short strips. Each group is baked once.
    batch('ingress.ceiling.track.'+str(s),154)
    points=[]
    for i in range(18):
        x=s*(52.2+i*3.6)
        for j in range(4):
            y=67.56+j*3.592
            points.append((x,y,SOFFIT-.035))
        box((x,72.793,SOFFIT-.0175),(.197,13.502,.035),TRIM,caps=(True,False))
        for y in (69.18,75.96):
            box((x,y,SOFFIT-.04),(.194,.026,.014),SILVER)
    for x in (52.2,55.8,59.4):
        for y in (81.18,84.78,88.38,91.98):
            points.append((s*x,y,SOFFIT))
    for x in (117,120.6,124.2,127.8):
        for y in (81.51,85.58):
            points.append((s*x,y,SOFFIT))
    if s>0:
        for x in (41.4,45.,48.6):
            points.append((x,67.56,SOFFIT))
    dots('check.'+str(s),points)


def _spots():
    spot('ingressNorth','3F · 北翼到达连廊',-128.901,90.31,F3,89,5)
    spot('ingressSouth','3F · 南翼到达连廊',128.901,90.31,F3,-89,5)
    spot('ingressCentral','3F · 本馆到达连廊',-74.4,97.24,F3,91,3)
    spot('entryQuarantine','3F · 检疫',126.64,90.90,F3,-111.6,3)
    spot('entryImmigration','3F · 入境审查',-77.14,91.,F3,119,7)
    spot('entryDfs','3F · 到达免税店',-78.4,60.4,F3,-94,-2)
    spot('entryTransfer','3F · 国际转机检查',-45.6,92.05,F3,180,1)
    spot('entryReclaim','3F · 行李提取下行口',43.2,62.31,F3,180,-5)


def build():
    _posts('ingress.hall.post')
    _pillar()
    for s in SIDES:
        _hall_floor(s)
        _doors(s)
        _checkline(s)
        _veneer(s)
        _health(s)
        _ceiling(s)
    ingress_desks.build([(s*x,ROW) for s in SIDES for x in MANUAL],
                        [(s*x,y) for s in SIDES for x,y in KIOSKS],
                        [(s*GATE,Y_GATE) for s in SIDES],ceiling=H,
                        wtg=[(s*GATE,y) for s in SIDES for y in WTG])
    ingress_gallery.build()
    ingress_central.build()
    ingress_transit.build()
    ingress_stairs.build()
    ingress_shop.build(NORTH-3.6,SOUTH+3.6,SHOP_Y,ceiling=3.58)
    _spots()
