"""The passenger path from 4F to the duty-free threshold. Blender metres.

Kansai Airports, T1 completion report (16 Oct 2026), slides 19, 26, 27,
29 and 34: one central departure entrance, two descents to emigration,
one exit at the north end. The plans reverse between 3F and 2F.
https://kar.or.jp/review/seminar/関西国際空港t1-リノベーション完成報告/
Entrance, oak lining and white gate cases:
https://honyaken.seesaa.net/article/519483890.html (14 Dec 2025)
https://zhizuchangle.hatenablog.com/entry/Airasia_Thai (7 Sep 2024)
The signs and material colours are reconstructed. Locations are fitted to
the 14.4 m grid. Only the visible public-facing architecture is modelled,
with reversible open paths for the walkthrough, not airport operations.
"""
from math import sqrt, pi, cos, sin
import kit
import screening
from kit import batch, duplicate, box, beam, tube, quad, lightbox, walk, block, spot, sign
from terminal import B, TOP, F2, ARRIVAL_WINDOW, slab, escalators, guard, solid_intervals

CX = 0.
F3 = -4.8
HALF = 10*B
SEC = 7*B
FRONT = 48.6
CIQ = (129.60,141.12)  # Osaka Customs kanku-PRroom.pdf, H end, fitted
CONNECT = (36.60,40.80)  # north international transit re-entry on 2F
REAR = 79.85
STAIR = 4.5*B
START = 65.3
IN = START + F3*sqrt(3)
MID = 22.2
END = 29.2
OUT = END - (F3-F2)*sqrt(3)
OPEN = 2.38
BAY = 5.4
LEFT, RIGHT = -STAIR-BAY, -STAIR+BAY
ENTRY = 38.8
EM = 18.
SIDES = (-1,1)
STEEL = 'metal:B8C1C3'
SILVER = 'metal:DFE3E1'
BASE = 'metal:414850'
LINE = 'light:FFF4DD'
JASPER = 'light:4CEA97'
GLASS = 'glass:A5C8CA'
IVORY = 'wall:E7E5DF'
OAK = 'D7B28E'
OCHRE = 'B88553'
CLOUD = 'floor:B7B1A9'
GRAPHITE = '282D30'
WHITE = 'F3F3EC'
WALL = 'wall:DFD7CA'
BRASS = 'metal:B7A782'


def plate(x1,y1,x2,y2,z,h,mat):
    """Fabricate a single surface at each edge, even on a joint floor."""
    box(((x1+x2)*.5,(y1+y2)*.5,z+h*.5),(x2-x1,y2-y1,h),mat,caps=(False,True))


def panel(x1,y1,x2,y2,z,h,mat):
    quad((x1,y1,z),(x2,y2,z),(x2,y2,z+h),(x1,y1,z+h),mat)


def lintel(x,y,z,w,d,h,mat):
    box((x,y,z+h*.5),(w,d,h),mat)


def ceiling(x1,y1,x2,y2,z,mat=IVORY):
    quad((x1,y1,z),(x1,y2,z),(x2,y2,z),(x2,y1,z),mat)


def downlight(x,y,z):
    tube((x,y,z+.005),(x,y,z-.019),.094,BASE,12,caps=(False,True))
    tube((x,y,z-.019),(x,y,z-.029),.078,LINE,12,caps=(False,True))


def floor4():
    # The slab and its cut-outs are authored here, the roof and columns in
    # terminal. No second tiled surface under the timber and carpet bands.
    batch('Hall walk surface')
    # Public 2F–3F–4F express pair. The newel at the north end is open.
    # Carry the same cut through structure, tile bed and collision.
    x2=-26.80
    x1=x2-5.*sqrt(3)
    y1,y2=5.1,9.7
    for a,b,c,d in ((-HALF,TOP,HALF,y1),(-HALF,y1,x1,y2),
                    (x2,y1,HALF,y2),(-HALF,y2,HALF,47.125)):
        slab(a,b,c,d,0)
        walk(max(a,-HALF+.16),b,min(c,HALF-.16),d,0)
    for y in (y1,y2):
        guard(x1,y,x2,y,0)
    guard(x2,y1,x2,y2,0)
    for s in SIDES:
        a,b=sorted((s*7.12,s*HALF))
        slab(a,47.125,b,FRONT,0)
    slab(-7.12,47.125,7.12,49.512,0,tile='floor:85847F')
    for a,b in ((-HALF,-SEC),(SEC,HALF)):
        slab(a,FRONT,b,REAR,0)
    for s in SIDES:
        a,b=sorted((s*7.12,s*SEC))
        slab(a,FRONT,b,54.2,0,tile='floor:D8BB96')
    # The oak joints are cuts in one surface. No thin line decals.
    box((0,51.856,-.466),(14.24,4.688,.84),'wall:D4B393',caps=(True,False))
    z=-.046
    colours=('D9AF80','D6AE81','DBB78C','DAB183','DCB789','D6B48A','D6A977')
    for i in range(59):
        x=-7.12+i*14.24/59
        w=14.24/59
        a=49.512+.7+((i*13)%19)*.162
        for j,(lo,hi) in enumerate(((49.512,a),(a,54.2))):
            quad((x,lo,0),(x+w,lo,0),(x+w,hi,0),(x,hi,0),
                 'floor:'+colours[(i*5+i//7+j*3)%len(colours)])
    for x in (-7.12,7.12):
        panel(x,49.512,x,54.2,z,-z,'DAB688')
    finishes=[]
    for a,b,holes in ((54.2,IN,False),(IN,START,True),(START,REAR,False)):
        spans=((-SEC,-STAIR-OPEN),(-STAIR+OPEN,STAIR-OPEN),
               (STAIR+OPEN,SEC)) if holes else ((-SEC,SEC),)
        for x1,x2 in spans:
            finishes.append((x1,a,x2,b))
            walk(max(-SEC+.2,x1),a,min(SEC-.2,x2),b,0.)
    # The 3F arrivals gallery looks out through the full-height glazing.
    for a,b in solid_intervals(-HALF,HALF,[(-ARRIVAL_WINDOW,ARRIVAL_WINDOW)]):
        slab(a,REAR,b,101,0)
    walk(-HALF+.16,47.125,HALF-.16,FRONT,0)
    # Only the central opening leads through. Timber returns on either
    # side enclose two inaccessible voids, not walkable floor patches.
    walk(-1.84,FRONT,1.84,54.2,0)
    screening.floor_finish(finishes)


def decks():
    floor4()
    batch('transfer.landings',210)
    # On 3F the airside corridor is behind the public gallery. The short
    # approach to the one north descent passes outside the booth bank.
    def deck(x1,y1,x2,y2):
        slab(x1,y1,x2,y2,F3,tile=CLOUD)
        walk(x1,y1,x2,y2,F3)
    end=STAIR+BAY
    deck(-end,10.4,end,OUT)
    slab(LEFT,OUT,-STAIR-OPEN,END,F3,tile=CLOUD)  # sealed service void
    deck(-STAIR+OPEN,OUT,end,END)
    deck(-end,END,end,34.6)
    for s in SIDES:
        x=s*STAIR
        deck(x-BAY,34.6,x+BAY,IN)
    slab(LEFT,END,RIGHT,44.6,F2,tile='floor:D7CDBC')
    walk(LEFT,END,RIGHT,44.6,F2)
    walk(RIGHT-.1,ENTRY-3.6,RIGHT+.05,ENTRY+3.6,F2)

    # A single asset for the north and south descents. Include the newel
    # colliders and both ramps as well as the visible escalator.
    n,m=len(kit.world['ramp']),len(kit.world['block'])
    escalators('transfer.to3',-STAIR,IN,F3,START,0)
    duplicate('transfer.to3',(2*STAIR,0,0),180)
    for x,y,z,u,v,h,w,speed in kit.world['ramp'][n:]:
        kit.ramp(x+2*STAIR,y,z,u+2*STAIR,v,h,w,speed)
    for x,y,u,v,z in kit.world['block'][m:]:
        block(x+2*STAIR,y,u+2*STAIR,v,z)
    escalators('transfer.to2',-STAIR,OUT,F3,END,F2)


def edge(x0,y,z):
    """Ribbed chevrons only on the two flat approaches."""
    for side in SIDES:
        u=x0+side*.95
        plate(u-.718,y-.141,u+.718,y+.141,z,.004,'DFB741')
        for j in range(17):
            x=u+(j-8)*.081
            plate(x-.013,y-.112,x+.013,y+.112,z+.004,.004,'F5D96C')


def well(x,y1,z1,y2,z2):
    """Sleeve, upper glass guards and two closed stainless cheeks."""
    high=max(z1,z2)
    back,front=(y1,y2) if z1<z2 else (y2,y1)
    k=1 if back<front else -1
    edge(x,y1-1.622,z1)
    edge(x,y2+1.622,z2)
    for s in SIDES:
        a=x+s*(OPEN-.017)
        b=x+s*1.84
        # The angled top trim covers the joint to the carrier.
        quad((b,y1,z1-.132),(b,y2,z2-.132),(a,y2,z2-.004),(a,y1,z1-.004),STEEL)
        quad((a,y1,z1-.136),(a,y2,z2-.136),(a,y2,high+.01),(a,y1,high+.01),'wall:D7D4CC')
        for r in (0.,.59):
            beam((a-s*.032,y1,z1+r),(a-s*.032,y2,z2+r),.042,.044,STEEL)
        for n in range(5):
            t=(n+.5)/5
            yy=y1+(y2-y1)*t
            z=z1+(z2-z1)*t
            box((a-s*.013,yy,z+.423),(.034,.218,.067),LINE)
        # Keep supports on the material side, outside clear passage.
        if z2<z1:
            continue  # Enclosed three-sided stair on 3F.
        for i in range(6):
            yy=back+(front-back)*i/5
            plate(a-.025,yy-.025,a+.025,yy+.025,high,1.165,STEEL)
        panel(a,back,a,front,high+.137,.96,GLASS)
        plate(a-.056,y1,a+.056,y2,high,.137,BASE)
        tube((a,back,high+1.136),(a,front,high+1.136),.036,STEEL,10)
        beam((b,y1,z1-.183),(b,y2,z2-.183),.038,.133,STEEL)
    a,b=x-OPEN+.017,x+OPEN-.017
    if z2>z1:
        panel(a,back,b,back,high+.137,.96,GLASS)
        plate(a+.056,back-.056,b-.056,back+.056,high,.137,BASE)
        tube((a,back,high+1.136),(b,back,high+1.136),.036,STEEL,10)
    # The ceiling on the floor below dies into the well end.
    h=3.58 if z1<z2 else 4.30
    base=min(z1,z2)+h
    panel(a,back+k*.021,b,back+k*.021,base,high-base,'wall:D2CFC8')
    for s in SIDES:
        l,r=sorted((x+s*1.84,x+s*OPEN))
        panel(l,front-k*.019,r,front-k*.019,high-.22,.22,STEEL)


def landings():
    batch('transfer.shaft.lining',128)
    well(-STAIR,IN,F3,START,0)
    duplicate('transfer.shaft.lining',(2*STAIR,0,0),128)
    batch('transfer.north.lining',112)
    well(-STAIR,OUT,F3,END,F2)


def build():
    decks()
    landings()
    entrance()
    partitions()
    furniture()
    guides()
    passport_hall()
    threshold()
    spot('security','4F · 国际出发口',CX,43.5,0,0,5)



def cabinet(x,lane):
    # Public-facing white gate, with a rounded head and a captive glazed
    # leaf. The centre pair stay open for the architectural walkthrough.
    y=FRONT
    plate(x-.117,y-.648,x+.117,y+.648,0,.082,STEEL)
    plate(x-.157,y-.691,x+.157,y+.691,.082,.963,WHITE)
    box((x,y,1.068),(.293,1.334,.046),WHITE,caps=(False,True))
    for s in SIDES:
        u=x+s*.161
        box((u,y,.577),(.009,1.245,.91),'D9DCD5')
        for yf in (y-.62,y+.62):
            box((u,yf,.557),(.024,.02,.94),JASPER)
        for yy in (-.487,.463):
            for j in range(8):
                box((x+s*.167,y+yy+j*.008,.819),(.006,.003,.079),'566064')
    box((x,y-.686,.683),(.319,.284,.115),WHITE)
    box((x,y-.737,.744),(.244,.145,.012),'263539')
    box((x,y-.831,.689),(.152,.009,.098),'475354')
    for u,v in ((.034,.72),(.026,.662),(-.033,.721)):
        beam((x-.033,y-.838,.662),(x+u,y-.838,v),.006,.011,JASPER)
    if lane:
        u=x+lane*.172
        if abs(x)<1.:
            # Stack the open glass against its own cabinet.
            u=x+lane*.213
            panel(u,y-.421,u,y-.079,.167,.876,'glass:97D6BD')
            for z in (.167,1.043):
                tube((u,y-.421,z),(u,y-.079,z),.008,BASE,6)
            for yy in (y-.421,y-.079):
                tube((u,yy,.168),(u,yy,1.045),.008,STEEL,6)
            for z in (.242,.932):
                box((x+lane*.196,y-.398,z),(.073,.039,.062),STEEL)
        else:
            a,b=sorted((u,u+lane*.314))
            panel(a,y-.362,b,y-.362,.167,.876,'glass:9DDDC8')
            for v in (a,b):
                tube((v,y-.362,.167),(v,y-.362,1.043),.008,STEEL,6)
            for z in (.167,1.043):
                tube((a,y-.362,z),(b,y-.362,z),.008,BASE,6)
            for z in (.249,.933):
                box((u+lane*.052,y-.364,z),(.106,.055,.062),STEEL)
                beam((u+lane*.054,y-.371,z),(u+lane*.217,y-.371,.61+(z-.61)*.583),
                     .012,.017,STEEL)
    plate(x-.053,y+.19,x+.053,y+.31,1.091,.09,WHITE)
    # The shallow tilt matches the visible viewing angle in gate3_8.
    i=len(kit.cur.v)
    z=1.311
    box((x,y+.25,z),(.285,.087,.326),WHITE)
    sign((x,y+.204,z),.212,.261,(0,-1),'can_lcd_transfer')
    for n in range(i,len(kit.cur.v)):
        a,b,c=kit.cur.v[n]
        kit.cur.v[n]=(a,y+.25+.967*(b-y-.25)+.254*(c-z),z-.254*(b-y-.25)+.967*(c-z))


def entrance():
    batch('transfer.central',172)
    for s in SIDES:
        l,r=sorted((s*1.84,s*7.08))
        plate(l,54.,r,54.286,0,3.52,'wall:D4B393')
        plate(l,53.977,r,54.,0,.103,STEEL)
        for x in range(1,6):
            box((s*(1.84+x*.96),53.996,1.815),(.005,.012,3.389),'BD9D7D')
        plate(s*7.12-.084,FRONT-.115,s*7.12+.084,54.26,0,3.654,'wall:D7B795')
        # Existing bilingual FIDS use only the archived flight board data.
        lightbox((s*4.,53.913,1.738),1.044,1.316,(0,-1),
                 'dep_flights_a' if s<0 else 'dep_flights_b',depth=.146,trim=.018)
        for i in range(4):
            cabinet(s*(2.081+i*1.368),-s if i else 0)
        x=s*6.82
        plate(x-.174,48.112,x+.174,49.189,0,1.04,WHITE)
        plate(x-.196,48.094,x+.196,49.208,1.04,.034,GRAPHITE)
        # The clear lane narrows to a single, central pair.
        cabinet(s*.937,-s)
        block(s*.937-.242,FRONT-.85,s*.937+.242,FRONT+.72,0.)
        plate(s*1.523-.367,FRONT-.603,s*1.523+.367,FRONT+.53,0,.96,'wall:ECEAE3')
        block(s*1.523-.367,FRONT-.61,s*1.523+.367,FRONT+.53,0.)
        x=s*1.512
        for y in (50.,51.774,53.658):
            tube((x,y,0),(x,y,.041),.142,BASE,14,caps=(False,True))
            tube((x,y,.041),(x,y,.912),.025,STEEL,10,caps=(False,False))
            tube((x,y,.912),(x,y,1.068),.044,GRAPHITE,10)
        box((x,51.829,.98),(.008,3.658,.061),GRAPHITE)
        block(x-.046,49.954,x+.046,53.704,0.)
    # One flush insert, in front of a real aperture. No continuous lining
    # under the sign, no generic second overhead board.
    lintel(0,54.124,2.546,3.68,.301,1.018,'wall:C7AA8E')
    lightbox((0,53.888,3.041),3.765,1.043,(0,-1),'k_security',depth=.169,trim=.025)
    box((0,54.112,3.586),(14.276,.338,.058),BRASS)
    for x in (-6,-4.8,-2.4,2.4,4.8,6):
        downlight(x,54.14,3.558)


def partitions():
    batch('transfer.hall_wall',285)
    for s in SIDES:
        # Wall broken into staggered timber-lined panels. There is no
        # artificial repeating set of closed doors across the public lobby.
        a,b=sorted((7.205*s,HALF*s))
        for l,r in solid_intervals(a,b,[CIQ]):
            plate(l,FRONT-.116,r,FRONT+.116,0,3.61,'wall:D7B699')
            for y,h,z,thick,colour in ((FRONT-.132,.119,.0,.032,STEEL),
                    (FRONT-.132,.049,3.462,.024,BRASS),(FRONT-.143,.019,3.527,.05,LINE)):
                plate(l,y-thick/2,r,y+thick/2,z,h,colour)
        plate(a,FRONT-.146,b,FRONT+.146,3.61,.133,'metal:C8C7BF')
        for i in range(1,95):
            x=s*(7.2+i*B*.1)
            if CIQ[0]-.01<x<CIQ[1]+.01:continue
            box((x,FRONT-.119,1.791),(.007,.009,3.314),'A99076')
        # The wing returns close the view above the lower timber lining.
        a,b=sorted((7.2*s,SEC*s))
        plate(a,54.055,b,54.2,0,3.51,'wall:E1DDCD')
        plate(a,54.07,b,54.21,3.51,.086,STEEL)
        x=s*(SEC-.071)
        plate(x-.071,54.211,x+.071,REAR-.17,0,4.5,WALL)
        block(x-.08,54.21,x+.08,REAR,0.)
    plate(-SEC,REAR-.169,SEC,REAR,0,1.035,'wall:D2D7D4')
    panel(-SEC,REAR-.096,SEC,REAR-.096,1.035,3.02,GLASS)
    for z in (1.035,4.05):
        box((0,REAR-.097,z),(2*SEC,.161,.071),STEEL)
    for i in range(-55,56):
        box((i*3.6,REAR-.097,2.539),(.074,.107,2.953),STEEL)


def furniture():
    screening.build()


def overhead(x,y,z,width,face,key,soffit):
    """The enamel rails support the whole lightbox on two spaced rods."""
    nx,ny=face
    h=width*166./748.
    lightbox((x,y,z),width+.04,h+.04,face,key,depth=.124,trim=.020)
    for s in SIDES:
        u,v=x-s*ny*width*.325,y+s*nx*width*.325
        a=z+h*.5+.019
        if soffit>a:
            tube((u,v,a),(u,v,soffit),.014,STEEL,7)
            tube((u,v,soffit-.035),(u,v,soffit),.048,STEEL,8,caps=(True,False))


def guides():
    batch('transfer.wayfinding',156)
    # Lateral, then through. A sign that points left for a traveller
    # heading south has to point right from the opposite approach.
    for s in SIDES:
        x=s*STAIR
        a='right' if s>0 else 'left'
        overhead(s*2.02,71.12,3.462,3.78,(0,-1),'k_transfer_passport_'+a,4.318)
        overhead(x,66.91,2.953,3.16,(0,1),'k_passport',3.703)
        box((x,66.91,3.746),(5.328,.181,.088),STEEL)
        for t in SIDES:
            u=x+t*2.613
            plate(u-.048,66.848,u+.048,66.972,0,3.702,STEEL)
            block(u-.05,66.846,u+.05,66.974,0.)
        overhead(x,36.4,F3+2.916,3.18,(0,1),'k_transfer_passport_'+a,F3+3.58)
        overhead(s*EM,24.42,F3+2.925,3.19,(0,1),'k_passport',F3+3.58)
        overhead(s*EM,14.97,F3+2.937,3.13,(0,1),'k_transfer_gates_right',F3+3.58)
    box((0,71.12,4.372),(8.252,.184,.111),STEEL)
    for s in SIDES:
        u=s*4.061
        plate(u-.054,71.044,u+.054,71.196,0,4.316,STEEL)
        block(u-.056,71.042,u+.056,71.198,0.)
    overhead(-STAIR,15.74,F3+2.962,3.266,(0,-1),'k_gates',F3+3.58)
    overhead(-STAIR,41.71,F2+3.246,3.379,(0,-1),'k_transfer_gates_right',F2+4.30)


def booth():
    # Ticket-side oak desk, silver perimeter, frosted divider, suspended
    # status bar. No security mechanism or operational information.
    y=MID
    plate(-.723,y-.524,.723,y+.524,F3,.1,BASE)
    plate(-.708,y-.517,.708,y+.517,F3+.1,1.031,'B9854E')
    plate(-.774,y-.622,.774,y+.622,F3+1.131,.085,'966438')
    plate(-.782,y-.628,.782,y+.628,F3+1.216,.022,'CFA06B')
    box((0,y+.527,F3+.869),(1.405,.026,.047),'A26B3B')
    for u in (-.538,.548):
        box((u,y+.527,F3+.474),(.017,.026,.726),'D3A46A')
    for t in SIDES:
        v=y+t*.174
        panel(-.72,v,.72,v,F3+1.241,.568,'glass:A5BCC3')
        for a in SIDES:
            box((a*.718,v,F3+1.524),(.018,.025,.572),STEEL)
    # Side bars, the silhouette visible in the completed 3F hall.
    for i in range(15):
        x=.812+i*.0691
        box((x,y+.528,F3+.707),(.018,.024,1.325),STEEL)
    for h in (.046,1.378):
        box((1.3,y+.528,F3+h),(1.03,.046,.038),STEEL)


def passport_hall():
    # The two central openings preserve the branching in slide 19.
    # 26 wooden counters in three non-overlapping banks.
    places=[-58.2+i*3.85 for i in range(10)]
    places += [-13.45+i*3.76 for i in range(8)]
    places += [21.75+i*4.14 for i in range(8)]
    batch('transfer.desk',94)
    booth()
    kit.cur.v[:]=[(x+places[0],y,z) for x,y,z in kit.cur.v]
    for x in places[1:]:
        duplicate('transfer.desk',(x-places[0],0,0),94)
    batch('transfer.hall',174)
    a,b=LEFT,STAIR+BAY
    h=3.58
    z=F3+h
    ceiling(a,10.4,b,34.6,z)
    for s in SIDES:
        x=STAIR*s
        ceiling(x-BAY,34.6,x+BAY,IN,z)
        for t in SIDES:
            u=x+t*BAY
            plate(u-.064,34.594,u+.064,IN,F3,h,WALL)
            u-=t*.091
            plate(u-.026,34.6,u+.026,IN,F3,.179,STEEL)
            for n in range(1,14):
                yy=34.6+n*(IN-34.6)/14.
                box((u+t*.022,yy,F3+1.86),(.021,.008,3.33),'B9AC99')
            yy=(IN+34.6)*.5
            box((x+t*2.847,yy,z-.038),(.23,IN-34.65,.074),BASE)
            for j in range(8):
                downlight(x+t*2.847,35.85+j*2.741,z-.075)
            l,r=sorted((x+t*1.84,x+t*BAY))
            panel(l,IN,r,IN,F3,h,WALL)
        # Silver reveal in front of the long light wood headwall.
        u=x+s*BAY
        plate(u-.065,10.4,u+.065,34.6,F3,h,'wall:D8C3A9')
        u-=s*.093
        plate(u-.028,10.4,u+.028,34.6,F3,.174,STEEL)
    for y,near,x1,x2 in ((10.45,1,a,b),(34.55,-1,RIGHT,-RIGHT)):
        plate(x1,y-.05,x2,y+.05,F3,h,'wall:B98650')
        plate(x1,y+near*.062-.012,x2,y+near*.062+.012,F3,.192,STEEL)
        box(((x1+x2)*.5,y+near*.069,F3+3.379),(x2-x1-.02,.072,.068),LINE)
        n=round((x2-x1)/1.371)
        for i in range(1,n):
            x=x1+i*(x2-x1)/n
            box((x,y+near*.051,F3+1.751),(.008,.008,3.098),'96683F')
    # Recessed black strips in the white soffit. Offset the lowest lens
    # below the channel, avoiding coincident horizontal plates.
    for row,y in enumerate((12.7,18.86,25.61,32.75)):
        x1,x2= (RIGHT+.6,b-.7) if row in (1,2) else (a+.6,b-.7)
        box(((x1+x2)/2,y,z-.04),(x2-x1,.213,.074),'303136')
        for j in range(34):
            x=x1+(j+.5)*(x2-x1)/34
            downlight(x,y,z-.079)
    for n,x in enumerate(places):
        if n%2==0:
            box((x+.21,MID,F3+2.80),(1.697,.378,.324),'373539')
            for s in SIDES:
                u=x+.21+s*.689
                tube((u,MID,F3+2.961),(u,MID,z),.018,STEEL)
                box((u,MID+.198,F3+2.8),(.296,.022,.295),'E9E9DF')
                for j in range(18):
                    t=2*pi*j/18
                    t1=2*pi*(j+1)/18
                    beam((u+.102*cos(t),MID+.213,F3+2.8+.102*sin(t)),
                         (u+.102*cos(t1),MID+.213,F3+2.8+.102*sin(t1)),
                         .008,.011,'A34546')
    # Adjacent bays end on solid jambs. Long gaps still read as a strip of
    # controlled openings rather than unbounded voids behind the counters.
    for x1,x2 in ((RIGHT,-EM-2.40),(-EM+2.40,EM-2.40),(EM+2.40,b-.3)):
        n=round((x2-x1)/1.46)
        for i in range(n):
            x=x1+(i+.5)*(x2-x1)/n
            box((x,MID-.836,F3+.695),((x2-x1)/n-.009,.035,1.384),'C99764')
            panel(x1+i*(x2-x1)/n,MID-.83,x1+(i+1)*(x2-x1)/n,MID-.83,F3+1.387,.36,GLASS)
        # The stripe is a raised graphic across the passenger-facing side,
        # never a complete second floor under the ceramic finish.
        plate(x1,25.96,x2,26.114,F3,.003,'E3B634')
    # Close the 3F return around the down escalator, leaving the upper mouth.
    for s in SIDES:
        l,r=sorted((-STAIR+s*1.84,-STAIR+s*BAY))
        panel(l,OUT+.04,r,OUT+.04,F3,h,WALL)
        for v in (l,r):
            panel(v,OUT+.04,v,END+.012,F3,h,WALL)
        panel(l,OUT+.039,r,OUT+.039,F3,.193,STEEL)
    plate(LEFT,END+.012,RIGHT,END+.084,F3,h,'wall:D3BC99')


def threshold():
    # Bring the returning wall up to the left edge of the shop entrance.
    # The shop owns the wall and jambs on x=-59.4 and the entire lintel.
    batch('transfer.exit',108)
    h=4.30
    z=F2+h
    ceiling(LEFT,END,RIGHT,44.6,z)
    for l,r in solid_intervals(END,44.6,[CONNECT]):
        plate(LEFT-.01,l,LEFT+.085,r,F2,h,'wall:DBCAA9')
        plate(LEFT+.085,l,LEFT+.132,r,F2,.179,BRASS)
    plate(LEFT-.01,CONNECT[0],LEFT+.085,CONNECT[1],F2+3.1,h-3.1,'wall:DBCAA9')
    plate(LEFT+.086,44.49,RIGHT,44.6,F2,h,'wall:EAE1D2')
    plate(LEFT+.135,44.442,RIGHT,44.49,F2,.177,BRASS)
    for s in SIDES:
        l,r=sorted((-STAIR+s*1.84,-STAIR+s*BAY))
        panel(l,END,r,END,F2,h,'wall:C48B51')
    for j in range(15):
        x=LEFT+.48+j*.695
        box((x,44.449,F2+2.193),(.032,.088,3.988),'C7AC80')
    box((-STAIR,44.40,F2+4.10),(10.434,.091,.034),LINE)
    for j in range(7):
        y=30.52+j*2.048
        for s in SIDES:
            downlight(-STAIR+s*3.155,y,z)
