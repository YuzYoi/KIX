"""The sheltered, pedestrian side of the free shuttle stop at Aeroplaza 1F.

https://kaigai-note.com/kansai-airport-terminal2/ shows the aircraft brands,
queue arrow, rail profile, chained front door and usable centre door.
https://gyoshonara.com/kix-t2/ also shows the rear door, kerb planters and
open view towards the adjacent parking area. On the return,
https://scroll-map-japan.com/kix_terminal2-to-1_jp/ shows the unobstructed
walk along the tactile strips to the uphill flight. Use the 2022 GSI canopy
edge and photographic direction of the tower to place the stop. Exact rail
spacing, travelled distances and door positions are estimates. No separate
numeric stop is documented. The P3 legend refers to the parking lot.
"""
from math import cos, pi, sin
from random import Random

from kit import batch, beam, block, box, duplicate, prototype, quad, sign, tri, tube
from aeroplaza_fit import (F1, G, BOTTOM, ROAD, KERB, AL, STEEL, SATIN, NAVY,
                           XM, YP, part, post, downlight, rail,
                           guide, warning, foliage)
HIGH=F1+4.48
SLEEVE=-213.67
ROWS=(-209.5,SLEEVE,-219.56,-225.5,-233.5,-241.5,-249.5)


def _road():
    # Taper into the existing cross-island roadway. No walking plane in
    # the lane, including beneath the two open doors.
    batch('island.aero.road',835)
    part(76.87,-275.62,105.12,-205.46,G,.10,'737774')
    part(95.40,-205.46,105.12,-205.,G,.10,'737774')
    quad((95.40,-205.46,ROAD+.002),(105.12,-205.46,ROAD+.002),
         (105.12,-205.,G+.301),(95.40,-205.,G+.301),'737774')
    # Close the 1.40 m verge from the colonnade to station.streets().
    # The photographer looking towards the covered stair shows the grey
    # apron and a planted strip: https://takayama-gyosei.com/estaで拒否されたらどうする！？-2/
    # The crossfall and breaks between beds are inferred from the two
    # adjoining model levels. The running lane remains entirely separate.
    lip=G+.30
    a,b=34.,KERB
    quad((a,-206.40,F1),(b,-206.40,F1),(b,-205.34,lip),(a,-205.34,lip),'floor:888D8C')
    quad((a,-205.34,lip),(b,-205.34,lip),(b,-205.,lip),(a,-205.,lip),'74797B')
    for x,y,t in ((a,-205.,-206.40),(b,-206.40,-205.)):
        h=lip if x==a else F1
        k=F1 if x==a else lip
        quad((x,y,G),(x,t,G),(x,t,k),(x,y,h),'969B99')
        tri((x,y,h),(x,t,k),(x,-205.34,lip),'969B99')
    # Keep the upstand on the forecourt side of the through road.
    part(a,-205.49,b-.07,-205.28,lip-.02,.151,'B3B5AD',caps=(False,True))
    for x in (38.83,46.15,53.47,60.79,68.11,75.43,82.75,90.07):
        box((x,-205.147,lip+.006),(.576,.245,.012),STEEL,caps=(False,True))
        for i in range(7):
            u=x+i*.076-.228
            quad((u-.017,-205.24,lip+.016),(u+.017,-205.24,lip+.016),
                 (u+.017,-205.06,lip+.016),(u-.017,-205.06,lip+.016),'42494B')
    for x in (73.06,79.06):
        part(x-2.49,-206.34,x+2.49,-205.59,F1,.213,'BCBEB6',caps=(False,True))
        part(x-2.38,-206.24,x+2.38,-205.69,F1+.202,.039,'5B5543',caps=(False,True))
        for i in range(3):
            u=x+(i-1)*1.477
            box((u,-205.963,F1+.299),(1.462,.473,.137),'leaf:51673F',caps=(False,True))
            foliage(u,-205.963,F1+.358,1.38,.36,.18,int(731*u),leaves=13)
    for j in range(10):
        box((100.73,-208.70-6.84*j,ROAD+.009),(.136,3.14,.018),'DBDAD1')
    box((103.957,-240.6,ROAD+.011),(.133,67.41,.022),'DBDAD1')
    for y in (-207.4,-259.32,-268.4):
        box((97.,y-.655,ROAD+.007),(.197,1.78,.014),'E2E1D9')
        quad((96.383,y+.13,ROAD+.016),(97.617,y+.13,ROAD+.016),
             (97.095,y+1.35,ROAD+.016),(96.905,y+1.35,ROAD+.016),'E2E1D9')
    # 150 mm level change, concrete edge units and narrow drainage channel.
    batch('aero.stop.kerb',136)
    for i in range(46):
        y=-252.4935+i*46.60/46
        box((KERB-.101,y,F1+.003),(.199,1.005,.006),'D4D2C4',caps=(False,True))
    part(KERB,-252.99,KERB+.107,-206.41,ROAD+.003,.009,'464B4B',caps=(False,True))
    for j in range(13):
        y=-251.45+j*3.52
        box((KERB+.118,y,ROAD+.016),(.218,.411,.014),STEEL)
        for i in range(5):
            box((KERB+.118,y+(i-2)*.067,ROAD+.026),(.176,.023,.007),'343A3A')


def _shelter():
    batch('island.aero.shuttle.roof',755)
    part(84.70,-253.93,100.07,-205.79,HIGH,.502,'metal:C5C9C6')
    for x in (84.72,100.05):
        box((x,-229.86,HIGH+.243),(.165,48.18,.593),'metal:9A9FA1')
    for y in (-253.93,-205.79):
        box((92.39,y,HIGH+.252),(15.35,.158,.619),'metal:9A9FA1')
    batch('aero.curb.ceiling',152)
    for i in range(12):
        y=-207.855-i*4
        for x in (86.15,89.86,93.15,97.23):downlight(x,y,HIGH,.097)
        box((92.39,y-1.81,HIGH-.008),(15.29,.014,.018),SATIN)
    for x in (87.117,90.72,94.32,97.833):
        box((x,-229.84,HIGH-.008),(.018,48.03,.017),SATIN)
    batch('aero.stop.columns',182)
    for x in (86.80,92.65):
        for j,y in enumerate(ROWS):
            # Stagger the inner return bay to keep the blue upstairs blade
            # visible on the diagonal from the alighting point.
            if x<90 and j==3:
                post(85.086,-227.24,F1,4.48,.139,'metal:85898B',12)
                block(84.936,-227.39,85.236,-227.09,F1)
                for h in (.13,2.74,4.29):
                    post(85.086,-227.24,F1+h,.078,.151,STEEL)
                continue
            for t in (-.112,.112):
                post(x+t,y,F1,4.48,.103,'metal:777F81',10)
            block(x-.246,y-.174,x+.246,y+.174,F1)
            for h in (2.69,3.64,4.08):
                box((x,y,F1+h),(.492,.322,.075),STEEL)
            for s in (-1,1):
                beam((x,y,F1+3.664),(x+s*.91,y,HIGH),.101,.096,STEEL)
    # Blue sleeves on the entrance columns, independent of the light source.
    for x,y in ((86.80,SLEEVE),(92.65,SLEEVE)):
        box((x,y,F1+1.203),(.494,.558,2.406),NAVY)
        sign((x-.25,y,F1+1.198),.551,2.343,XM,'aero_panel_stop')
        sign((x,y+.283,F1+1.198),.48,2.039,YP,'aero_panel_stop')
        block(x-.262,y-.296,x+.262,y+.296,F1)
        for s in (-1,1):
            post(x-.139,y+s*.046,F1+2.371,.272,.012,AL,6)
        box((x-.169,y,F1+2.617),(.129,.188,.129),SATIN)
        box((x,y-.285,F1+1.409),(.322,.029,.466),AL)
        box((x,y-.303,F1+1.411),(.271,.011,.421),'D9D8C7')
        for i in range(9):
            box((x,y-.311,F1+1.552-i*.037),(.237,.006,.009),'939082')
        block(x-.184,y-.325,x+.184,y-.274,F1)
    # Mast brackets, short camera arms and transverse hanger bars under
    # the sheet-metal shelter in the reverse views from the drop-off.
    batch('aero.stop.brackets',77)
    for x,y,d in ((92.65,-219.56,-1),(86.80,-233.50,1),(92.65,-241.50,-1)):
        u=x+d*.593
        box((x+d*.268,y,F1+3.273),(.762,.089,.069),STEEL)
        post(u,y,F1+3.30,.103,.046,STEEL)
        box((u,y,F1+3.431),(.142,.283,.126),'DCDAD0')
        beam((u,y-.139,F1+3.465),(u,y+.176,F1+3.52),.192,.042,AL)
        tube((u,y-.125,F1+3.42),(u,y-.18,F1+3.404),.045,'303439')
        for h in (3.255,3.768):
            box((x,y,F1+h),(.464,.248,.032),AL)
        post(x-d*.065,y-.134,F1+3.23,1.247,.019,STEEL)
    prototype('aero.stop.hangers')
    for x in (-1.287,1.287):
        post(x,0,-.251,.255,.009,SATIN,6)
        box((x,0,-.017),(.076,.073,.031),STEEL)
    box((0,0,-.239),(2.666,.027,.024),AL)
    for y in (-246.184,-238.184,-230.184,-222.184,-214.184,-206.184):
        duplicate('aero.stop.hangers',(88.013,y,HIGH),63)


def _queue():
    batch('aero.stop.rails',98)
    # The entrance is around the left end when facing the bus. There is
    # room for return passengers behind the turn, never through the line.
    # Opposite rails form each hairpin. The intermediate rail stops short
    # of the turn, leaving a continuous optional three-lane queue.
    for x,a,b in ((87.72,-221.47,-211.10),(89.05,-224.73,-213.05),
                  (90.55,-222.46,-211.10),(92.04,-224.73,-211.10)):
        rail(x,a,x,b,F1,height=.901,base=0.,spacing=1.88)
    for x,u,y in ((87.72,90.55,-211.10),(89.05,92.04,-224.73)):
        rail(x,y,u,y,F1,height=.901,base=0.)
    # Vertical Japanese blade with a concrete plinth, then the short rail
    # board. Arrow faces the escalator landing, pointing towards +Y.
    x,y=87.391,-214.674
    box((x,y,F1+.113),(.404,.445,.226),'B6B5A8')
    for t in (-.116,.116):post(x,y+t,F1+.221,1.635,.022,AL)
    box((x,y,F1+1.264),(.145,.289,1.762),AL)
    sign((x-.076,y,F1+1.264),.233,1.703,XM,'aero_panel_post')
    block(x-.21,y-.232,x+.21,y+.232,F1)
    box((87.662,-216.037,F1+.539),(.052,1.829,.783),AL)
    sign((87.632,-216.037,F1+.539),1.783,.742,XM,'aero_panel_queue')
    block(87.616,-216.967,87.768,-215.108,F1)
    # Low planter between doors with its own low frame. Keep a clear
    # 1.30 m radius around both boarding anchors.
    for y in (-214.77,-221.11,-227.19):
        box((94.788,y,F1+.215),(.531,1.44,.43),'AAA99F')
        box((94.788,y,F1+.427),(.49,1.407,.032),'534B3E')
        block(94.145,y-1.00,95.352,y+1.00,F1)
        foliage(94.788,y,F1+.433,.477,1.393,.435,int(-y),31)
        rail(95.135,y-.928,95.135,y+.928,F1,height=.867,base=0.)
    guide(BOTTOM,-208.5,85.582,-208.5,F1)
    warning(85.87,-208.5,F1)
    guide(86.158,-208.5,88.038,-208.5,F1)
    warning(88.328,-208.5,F1)
    guide(88.328,-208.79,88.328,-210.077,F1)
    warning(88.328,-210.365,F1)
    guide(85.87,-208.79,85.87,-215.022,F1)
    guide(85.87,-216.178,85.87,-221.822,F1)
    guide(88.328,-222.69,88.328,-249.787,F1)
    warning(88.328,-250.075,F1)
    warning(88.328,-222.40,F1)
    guide(86.02,-222.40,88.035,-222.40,F1)


def _front_chain():
    # The first door is roped off in the summer 2026 boarding photograph.
    # The centre and rear doors remain clear, with no collision in their
    # action radii. Each run hangs below the two stainless hitch rings.
    batch('aero.stop.chain',47)
    x=95.036
    ends=(-213.686,-212.101,-210.516)
    for y in ends:
        post(x,y,F1,.899,.041,AL,10)
        tube((x,y,F1),(x,y,F1+.052),.146,STEEL,12,caps=(False,True))
        tube((x,y,F1+.874),(x,y,F1+.922),.056,SATIN,10,caps=(False,True))
        for h in (.757,.799):post(x,y,F1+h,.029,.043,'EAD455',10)
    for a,b in zip(ends,ends[1:]):
        def point(t):return x,a+(b-a)*t,F1+.837-.765*t*(1.-t)
        for j in range(24):
            tube(point(j/24),point((j+1)/24),.014,AL if j%2 else STEEL,6,
                 caps=(False,False))
    block(x-.151,ends[0]-.151,x+.151,ends[-1]+.151,F1)


def _leaf_spray(x,y,z,w,d,h,rng,count):
    # Separate light-catching leaves on oblique planes. Changing the
    # inclination as well as the azimuth breaks up the outline from below.
    for i in range(count):
        a=rng.random()*2*pi
        r=rng.uniform(.11,.49)
        u=x+r*w*cos(a)
        v=y+r*d*sin(a)
        t=z+h*(1.-1.36*r*r+rng.uniform(-.26,.09))
        a+=rng.uniform(-.94,.94)
        b=rng.uniform(-.84,.84)
        l=rng.uniform(.081,.188)
        q=l*rng.uniform(.27,.59)
        m,n=l*cos(a)*cos(b),l*sin(a)*cos(b)
        color=rng.choice(('leaf:829E48','leaf:5A8136','leaf:476B3F','leaf:74914D','leaf:91A956'))
        quad((u-m,v-n,t-l*sin(b)),(u+q*sin(a),v-q*cos(a),t+.019),
             (u+m,v+n,t+l*sin(b)),(u-q*sin(a),v+q*cos(a),t-.019),color)


def _bush(x,y,z,w,d,h,rng):
    # Closed centres for the low shrubs beside the sloped enclosure.
    rings=[[],[]]
    for j in range(9):
        a=2*pi*j/9.
        for k in (0,1):
            u=rng.uniform(.8,1.05)*(.49 if not k else .352)
            rings[k].append((x+w*u*cos(a),y+d*u*sin(a),z+h*(.31+.47*k+rng.uniform(-.1,.1))))
    for j in range(9):
        a,b=rings[0][j-1],rings[0][j]
        c,e=rings[1][j],rings[1][j-1]
        def base(p):return x+.76*(p[0]-x),y+.76*(p[1]-y),z-.009
        quad(base(a),base(b),b,a,'leaf:425738')
        quad(a,b,c,e,rng.choice(('leaf:577039','leaf:455F3B','leaf:476C3C')))
        tri(e,c,(x,y,z+h),rng.choice(('leaf:5D753B','leaf:7D904C','leaf:729248')))
    _leaf_spray(x,y,z+.237*h,w,d,h*.799,rng,105)
    _leaf_spray(x,y,z-.106*h,w*1.053,d*1.055,h*.726,rng,61)


def _return_garden():
    # The camera is on the public pavement. Only the panelled front of the
    # low enclosure, a drainpipe, the narrow planting strip and the back
    # of the sign are attested (scroll-map return photos and hfoeg shots).
    # Dimensions and the planting silhouettes are estimated from that view.
    batch('island.aero.return.shed',264)
    part(77.94,-246.73,82.522,-232.571,ROAD,.275,'wall:B5AD96')
    part(78.02,-246.62,82.45,-232.69,ROAD+.269,2.766,'wall:C9CAC6')
    part(77.86,-246.83,82.636,-232.521,ROAD+3.025,.143,'metal:AAB0B0')
    part(77.976,-246.72,82.557,-232.575,ROAD+3.157,.042,'roof:C9CCCA')
    for j in range(9):
        y=-233.531-j*1.536
        box((82.451,y,ROAD+1.638),(.017,.027,2.727),'989D9B')
    for y in (-243.349,-235.291):
        tube((82.68,y,ROAD+3.123),(82.68,y,ROAD+.745),.047,SATIN)
        tube((82.68,y,ROAD+.745),(82.86,y,ROAD+.091),.047,AL)
        box((82.673,y,ROAD+2.825),(.197,.19,.234),STEEL)
        for h in (.796,1.789,2.719):
            box((82.582,y,ROAD+h),(.318,.125,.044),AL)
        box((82.465,y+.738,ROAD+2.317),(.075,.796,.614),SATIN)
        for j in range(8):
            box((82.514,y+.738,ROAD+2.083+j*.067),(.061,.691,.025),'737D7F')
    for i in range(5):
        x=83.163+i*.032
        y=-240.43+i*.084
        post(x,y,ROAD,1.365+i*.129,.023,AL,7)
        tube((x,y,ROAD+1.365+i*.129),(82.454,y,ROAD+1.365+i*.129),.023,AL,7)
    part(79.27,-232.572,83.788,-225.987,ROAD,.11,'6B6757')
    part(82.52,-246.67,83.788,-232.572,ROAD,.065,'958D7A')
    part(83.595,-246.66,83.80,-226.01,ROAD,.156,'C4C1B7')
    for i in range(18):
        y=-226.672-1.122*i
        box((83.709,y,ROAD+.16),(.107,1.082,.015),STEEL)
    batch('island.aero.return.plants',115)
    rng=Random(741)
    for j in range(5):
        _bush(82.562,-231.428+1.079*j,ROAD+.112,1.416,1.43,.911+rng.random()*.24,rng)
    for x,y,s in ((82.84,-233.82,.96),(81.171,-228.9,1.14)):
        base=(x,y,ROAD+.071)
        for j in range(6):
            a=pi*j/3.
            h=s*rng.uniform(2.38,3.783)
            elbow=(x+.243*cos(a),y+.61*sin(a),ROAD+h*.435)
            tip=(x+(.21 if x>82 else .92)*cos(a),y+1.37*sin(a),ROAD+h)
            tube(base,elbow,.044,'6E604B',7,caps=(False,False))
            tube(elbow,tip,.026,'786950',6,caps=(False,False))
            for k in range(4):
                t=a+k*pi/2
                p=(tip[0]+.184*cos(t),tip[1]+.411*sin(t),tip[2]+rng.uniform(-.08,.364))
                tube(tip,p,.013,'6E604B',5,caps=(False,False))
                _leaf_spray(*p,.865,1.049,.343,rng,37)
    # Keep the angled information pedestal and cue panel outside the
    # lane to the up escalator, with plinths grounded in the pavement.
    batch('aero.stop.pedestal',94)
    box((84.083,-229.288,F1+1.084),(.103,1.036,2.168),SATIN)
    box((84.148,-229.288,F1+1.088),(.053,.957,2.063),'969C9D')
    box((84.062,-229.288,F1+.036),(.394,1.138,.072),AL)
    block(83.852,-229.866,84.27,-228.704,F1)
    box((84.45,-225.866,F1+.361),(.24,.395,.722),SATIN)
    beam((84.366,-225.866,F1+.99),(84.544,-225.866,F1+.718),.395,.094,AL)
    beam((84.412,-225.866,F1+1.009),(84.572,-225.866,F1+.777),.323,.025,'DFE2D7')
    box((84.581,-225.866,F1+.426),(.024,.3,.415),'CACAC6')
    block(84.307,-226.078,84.627,-225.654,F1)
    for y in (-244.76,-238.818,-229.894):
        part(BOTTOM+.002,y-.081,95.13,y+.081,F1,.004,'floor:B8B7B1',caps=(False,True))


def build():
    _road()
    _shelter()
    _queue()
    _front_chain()
    _return_garden()
