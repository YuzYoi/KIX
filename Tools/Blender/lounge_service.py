"""Central service spine of KIX Lounge Kansai, 3F, in the existing annexe.

https://www.kansai-airport.or.jp/en/service/business/kixlounge
The airport specifies 60 doors. Two views of the north runs show 01 / 07 /
13, and 27 / 36. Five pairs including 49 / 54 are visible on the south.
https://quirrow.wordpress.com/2026/12/19/kix-lounge-kansai/
https://rtwtabizuki.com/airportlounge/33167/
The latter's Information sign is the plan for this module. Facing inland
(+X to the left), the showers are on the left, two accessible rooms and
a smoking recess are on the right. Shower 7 is identified on the keycard
and photographed on all four sides. The other doors stay shut. The inner
side of private rooms, WC and smoking partitions is not represented.

This is an architectural fit to the printed diagram, not a survey. Door
swing, widths, level changes under 20 mm, pipes hidden in walls, ceiling,
locker pitches and the distribution of the last two doors are estimates.
"""
from math import pi, sin, cos
import kit
from kit import batch, block, quad, beam, tube
from retail import slab, turned, art
from lounge_parts import (Z,BRONZE,STEEL,GILT,PLASTER,WHITE,BLACK,STONE,COVE,
                          part,panel,cyl,barrier,disk_block,instance,badge,
                          plate,lamp,film,flat,drawing)
from lounge_furniture import at
S=(0,-1)
N=(0,1)
E=(1,0)
W=(-1,0)
IRON='metal:382F2F'
LIP='metal:AA8A5F'
SLIT='metal:363535'
TRIM='metal:786753'
BEIGE='wall:CAB8A1'
LINER='wall:AC8B6A'
LIME='wall:D6CBB9'
OAK='wall:B17F59'
BROWN='wall:754B35'
CHAMPAGNE='metal:AA7C47'
JADE='metal:42635C'
GROUT='C6BEB3'
FLAX='F4EFEB'
TOWEL='E1D9CF'
HALF=pi/2
LOCKS=(4,10,16,25,34,52,57)
STAFF_ONLY=(1.716,46.476,3.315,50.291)


def _iris(x,y,h):
    instance('lights.study.iris',x,y,h,lambda:lamp(0,0,0,.053),58)


def _keypad():
    part(0,0,0,.176,.026,.062,SLIT)
    cyl(0,0,.062,.004,.002,STEEL,6,top=False)
    tube((.052,.014,Z+.031),(.052,.031,Z+.031),.022,IRON,8)
    for j in range(4):
        x=-.061+j*.019
        part(x,.014,.014,.012,.012,.034,BLACK)
        part(x,.021,.023,.007,.004,.014,'C1B5A1')


def _lock_door(tall,dark):
    h=.745 if tall else .497
    c='wall:513D38' if dark else 'wall:A27B57'
    part(0,-.022,.003,.568,.044,h-.006,c)
    # A narrow viewing slot with a chrome reveal, and the instruction
    # sticker below the dial lock. The lock is a separate instanced part.
    part(-.143,.006,h*.24,.132,.011,h*.52,STEEL)
    part(-.143,.014,h*.24+.011,.117,.008,h*.52-.022,'metal:272326')
    part(.152,.002,h*.301,.108,.007,.039,'BBA88F')
    for i in range(2):
        part(.152,.005,h*.306+.017*i,.097,.003,.004,'D1BDA8')


def _wire():
    # Cable loops seen below the cabinets, each end anchored to a lug.
    for s in (-1,1):
        tube((s*.119,0,Z),(s*.119,.046,Z),.012,STEEL,6,caps=(False,True))
    def p(i):return .119*cos(i*pi/8),.043+.067*sin(i*pi/8),Z-.275*sin(i*pi/8)
    for i in range(8):tube(p(i),p(i+1),.0043,TRIM,4,caps=(False,False))


def _bank(x,y,first,cols,rows):
    width=cols*.573
    x0=x-width*.5
    x1=x+width*.5
    h=.745 if rows==2 else .497
    panel(x0-.018,y-.624,x1+.018,y-.044,IRON,base=.699,
          h=1.497,caps=(True,True),solid=False)
    part(x,y-.306,.619,width+.034,.60,.081,IRON)
    # All floor returns are backed by the cupboard carcass. Tall bags
    # stand below the shelf between the steel partitions, as photographed.
    for j in range(cols+1):
        u=x0+j*.573
        for v in (y-.034,y-.596):
            part(u,v,0,.029,.029,.621,SLIT,top=False)
        part(u,y-.314,.042,.034,.577,.041,SLIT)
    barrier(x,y-.296,width+.041,.674)
    for j in range(cols):
        u=x1-(j+.5)*.573
        for i in range(rows):
            k=first+j+i*cols
            z=.702+(rows-1-i)*h
            dark=k in LOCKS
            instance('locker.leaf.%d.%d'%(rows,dark),u,y,z,
                     lambda:_lock_door(rows==2,dark),31)
            instance('locker.dial',u+.157,y+.013,z+.545*h,_keypad,22)
            art(u+.198,y+.006,Z+z+.545*h+.108,.071,.053,
                'lounge_panel_cubbies',k-1,10,6,N,inset=(.024,.024))
        # Cable locations and colour are inferred for the hidden end bay.
        part(u,y-.002,.596,.327,.017,.091,SLIT)
        instance('locker.wire',u,y+.009,.63,_wire,24)
        barrier(u,y+.075,.262,.119)


def _lockers():
    batch('lounge.service.lockers',49)
    # Gallery wall ends turn into the two blind returns of the annexe.
    panel(-13.60,53,-12.94,58.10,PLASTER)
    panel(10.20,53,10.52,58.10,PLASTER)
    panel(-13.40,50.765,-2.97,54.528,LIME)
    panel(1.33,52.49,10.20,54.528,LIME)
    banks=((-5.791,1,6,3),(-10.219,19,9,2),
           (7.094,37,6,2),(3.655,49,5,2),(9.365,59,1,2))
    for x,k,c,r in banks:
        _bank(x,55.152,k,c,r)
        width=c*.573
        if c<3:continue
        part(x,54.567,2.492,width-.346,.077,.27,TRIM)
        for i in range(3):
            part(x,54.609,2.516+.075*i,width-.391,.017,.057,'paper:D7D8C3')
        for s in (-1,1):
            part(x,55.84+s*.057,3.099,width-.36,.023,.024,'3A3634',top=False)
        for i in range((c+2)//3):
            _iris(x+(i-((c+2)//3-1)*.5)*1.487,56.538,3.12)
    for x in (-3.531,1.747):
        plate(x,54.568,1.564,.45,.32,N,'lounge_panel_locker',TRIM,.046)
        barrier(x,54.553,.465,.054)
        # Narrow cream service grille below the illustrated instructions.
        slab(x,54.601,Z,.303,.173,.644,.053,'E0D4BE',2,base=False)
        for i in range(3):part(x,54.691,.534+.017*i,.197,.008,.006,TRIM)
        barrier(x,54.623,.31,.199)
    for x in (-3.02,1.24):
        part(x,58.014,0,.054,.18,3.122,LIP,top=False)
        barrier(x,58.014,.058,.183)
    # The service diagram is on the inside cheek, seen before either turn.
    plate(1.295,53.463,1.514,.891,.684,W,'lounge_panel_facilities',IRON,.046)
    barrier(1.306,53.463,.055,.899)


def _handle(x,y,z,n):
    a,b=n
    def pt(u,v,h):return x+a*u-b*v,y+b*u+a*v,Z+z+h
    tube(pt(0,0,0),pt(.071,0,0),.029,TRIM,8)
    tube(pt(.071,0,0),pt(.071,-.157,0),.013,IRON,7)
    barrier(x+.043*a+.07*b,y+.043*b-.07*a,.102 if a else .216,
            .216 if a else .102)


def _closed(x,y,n,label=None,*,width=1.026,smoke=False,number=0):
    # Unit front normal, hinge at the viewer's left as a visual convention.
    # Numbered shower cards are distinct from the pictograms at the entrance.
    a,b=n
    def pt(u,v):return x+a*u-b*v,y+b*u+a*v
    def rect(u,v,h,w,d,t,c):
        part(*pt(u,v),h,d if a else w,w if a else d,t,c)
    rect(.011,0,.009,width+.098,.029,2.222,TRIM)
    rect(.03,0,.018,width,.032,2.148,LINER if not smoke else SLIT)
    if smoke:
        rect(.047,0,.162,width-.178,.014,1.946,'metal:685A4D')
        for i in range(17):
            rect(.056,0,.577+i*.059,width-.18,.007,.013,'ABA394')
    else:
        rect(.048,0,.019,width-.019,.008,2.137,'B28C65')
    if number:
        art(*pt(.056,0),Z+1.733,.119,.136,'lounge_panel_shower_no',
            number-1,4,2,n,inset=(.052,.038))
        rect(.075,width*.349,1.071,.078,.047,.22,IRON)
        rect(.099,width*.349,1.235,.029,.009,.008,'69AB87')
    if label is not None:badge(*pt(.082,0),1.531,n,label,.265)
    _handle(*pt(.057,width*.353),.985,n)
    X,Y=pt(.041,0)
    barrier(X,Y,.09 if a else width+.1,width+.1 if a else .09)


def _sanitary():
    """The readable public approach, including the paired accessible
    doors and a dogleg to the smoking room. Stop at the privacy screens.
    """
    batch('lounge.service.corridor',65)
    panel(-13.40,41.18,-2.97,46.85,LIME)
    panel(-13.40,46.85,-6.52,50.765,BEIGE)
    panel(1.33,41.18,3.32,46.476,LIME)
    for y in (42.598,45.433):
        _closed(-2.97,y,E,9,width=1.18)
        part(-2.928,y+.78,.947,.072,.185,.214,TRIM)
        part(-2.883,y+.78,1.067,.019,.135,.059,'6D9378')
        part(-2.883,y+.78,.982,.019,.134,.056,'AD7760')
        barrier(-2.918,y+.78,.103,.192)
    _closed(-6.52,48.565,E,2,smoke=True)
    badge(-2.949,46.435,1.5,E,2,.29)
    # Main washroom entrances are separated by the short central return.
    # No invented room interior behind these visual stops.
    panel(-13.4,35.2,10.2,38.306,BEIGE)
    panel(-13.4,38.306,-5.557,41.18,BEIGE)
    panel(3.65,38.306,10.2,41.18,BEIGE)
    panel(-1.602,38.306,-.014,39.542,LIME)
    for x,index in ((-3.512,7),(1.973,8)):
        badge(x,38.327,1.586,N,index,.331)
    for x,n,i in ((-5.557,E,7),(3.65,W,8)):
        _closed(x,39.833,n,i,width=1.131)
    # The service hall has a lower, warmer ceiling than the main lounge.
    part(-.82,47.854,2.685,4.30,13.348,.108,WHITE)
    part(-.9535,39.743,2.685,9.207,2.874,.105,WHITE)
    part(-4.745,48.8075,2.685,3.55,3.915,.107,WHITE)
    part(-.819,54.493,2.762,4.302,.072,.37,LIME,top=False)
    for y in (40.318,42.785,45.35,48.141,50.939,53.361):
        for x in (-2.022,.267):_iris(x,y,2.685)
    for x,y in ((-4.122,39.61),(2.389,39.769),(-4.772,48.625)):_iris(x,y,2.685)
    for y in (43.69,49.55,52.745):
        for x in (-.917,-.866):
            part(x,y,2.664,.026,1.458,.027,SLIT,top=False)
    for x in (-2.944,1.302):
        part(x,44.037,.004,.052,5.704,.074,TRIM,top=False)
        barrier(x,44.037,.053,5.704)


def _curtain():
    """At the jamb left of the desk, draw the green cloth part way open.
    Shape actual folds and repeat the ink on the reverse as a textile
    observed from behind. One continuous, unobstructed strip remains."""
    x=1.734
    tube((x,50.293,Z+2.556),(x,52.49,Z+2.556),.019,LIP,9)
    for y in (50.449,52.365):
        cyl(x,y,2.556,.018,.142,LIP,7,top=False)
    # A side-to-side crease below the top fixing lets the hem spread.
    def p(i,v):
        u=i/34
        t=2*pi*(5*u-.034*v)
        y=52.376-(1.005-.079*v)*u+.008*sin(t*2)
        X=x+.044*cos(t)+.019*cos(.75*t+.7*v)-.018*(1-v)*sin(8*u)
        return (X,y,Z+.688+v*1.815+.018*(1-v)*cos(t)),(u,v)
    for v,w in ((0.,.31),(.31,.73),(.73,1.)):
        for i in range(34):
            points,uv=zip(p(i,v),p(i+1,v),p(i+1,w),p(i,w))
            # Looking down +X, local screen-right is -Y.
            film(points,'lounge_print_jade',uv)
    for i in range(6):
        (u,y,t),_=p(round(34*i/5),1.)
        tube((u,y,t),(x,y,Z+2.556),.009,BRONZE,7)
    barrier(x,51.874,.183,1.035)


def _veins(x,y,z,w,d):
    """A flush marble top under real objects. Each vein is part of the
    stone mesh, without another textured surface over the sink or bell."""
    tall=d>w
    length=max(w,d)
    breadth=min(w,d)
    n=round(length/.327)
    scale=length/n
    def p(u,v):
        a,b=u-length/2,v-breadth/2
        return (x+b,y-a,Z+z) if tall else (x+a,y+b,Z+z)
    for row in range(10):
        bands=[]
        for k in (row,row+1):
            v=breadth*k/10
            positions=[0.]
            for j in range(n):
                u=(j+.5)*scale+.069*cos(1.7*j+v*4)+.025*sin(v*11+1.2*j)
                spread=.001+.004*(1+sin(14*v+j))
                positions.extend([u-3*spread,u,u+.62*spread,u+3*spread])
            positions.append(length)
            bands.append([p(u,v) for u in positions])
        a,b=bands
        for i in range(len(a)-1):
            tone=('E7DDCE','D7CABA','B5A494','D6C4B4')[i%4]
            quad(a[i],a[i+1],b[i+1],b[i],tone)


def _desk():
    """Veined counter on a timber bow, two pendant lights and a call bell.
    At +X is the staff side, +Y the changing corridor, -Y the washrooms.
    The tiny clock, invitations and key stand have no invented legible data.
    """
    batch('lounge.service.reception',51)
    panel(3.154,46.476,3.32,50.29,BEIGE)
    panel(1.33,50.12,3.154,50.29,LIME)
    part(2.325,48.383,2.699,1.993,3.814,.105,WHITE)
    part(1.38,48.298,2.549,.119,3.642,.16,PLASTER)
    panel(1.33,46.476,1.541,46.711,LIME)
    panel(1.33,50.022,1.541,50.123,LIME)
    # The desk meets both upright reveals. Access stays behind the jambs.
    x,y=1.693,48.368
    panel(1.427,46.708,1.995,50.028,BROWN,h=1.029)
    part(x,y,.012,.661,3.315,.157,TRIM)
    part(x,y,.163,.706,3.315,.881,'wall:77432A')
    for i in range(38):
        part(1.337,46.754+.0873*i,.171,.007,.003,.87,'6B3F2E')
    part(x,y,1.042,.824,3.343,.057,'DDD3BC',top=False)
    _veins(x,y,1.099,.824,3.343)
    barrier(x,y,.829,3.347)
    for v in (47.529,49.464):
        cyl(1.882,v,2.624,.067,.076,TRIM,9,top=False)
        cyl(1.882,v,1.977,.008,.651,IRON,6,top=False)
        cyl(1.882,v,1.886,.024,.092,LIP,7)
        turned(1.882,v,Z+1.673,((.075,0),(.054,.208),(.025,.217)),
               'paper:FFCC87',12)
        cyl(1.882,v,1.672,.077,.009,BRONZE,12)
    for v in (46.928,48.519,49.905):_iris(2.758,v,2.699)
    cyl(1.533,47.098,1.099,.071,.024,IRON,12,bottom=False)
    turned(1.533,47.098,Z+1.123,((.062,0),(.061,.019),(.042,.041),
           (.013,.053),(.008,.07),(.017,.076)),STEEL,12)
    for i in range(3):
        part(1.599,47.49+.356*i,1.1,.228,.317,.006,FLAX)
        for j in range(4):
            part(1.566+.015*j,47.49+.356*i,1.107,.005,.237-j*.023,.001,'8C7872')
    part(1.576,48.932,1.099,.204,.178,.176,'EEE4D4')
    for i in range(5):
        part(1.532+.026*i,48.932,1.224,.011,.159,.083+.003*i,'B9D6D3')
    part(1.716,49.761,1.099,.053,.195,.136,FLAX)
    part(1.687,49.761,1.118,.009,.151,.099,SLIT)
    _closed(2.431,46.476,N,width=.875)
    # The operating-hours plate stands to the right of the fabric when
    # facing the counter. Leave space for a full-width passage on its left.
    x,y=1.117,50.041
    cyl(x,y,0,.156,.031,IRON,14)
    cyl(x,y,.031,.013,1.104,SLIT,8,top=False)
    plate(x-.04,y,1.087,.343,.248,W,'lounge_panel_shower_time',IRON,.05)
    barrier(x,y,.314,.356)
    part(2.323,51.385,2.685,1.987,2.213,.128,WHITE)
    _curtain()


def _shower_hall():
    """Numbering and opening sides follow the brown service diagram.
    The short left return behind the noren has a closed maintenance door,
    shown with a freestanding restriction card in the walkthrough.
    """
    batch('lounge.service.shower',57)
    panel(7.568,41.18,10.2,52.49,BEIGE)
    for i in range(5):
        y=42.269+2.25*i
        _closed(7.568,y,W,number=i+1)
        for j in (-1,1):part(7.55,y+j*.579,0,.039,.05,2.236,LIP)
    panel(3.32,41.18,6.004,43.78,BEIGE)
    panel(3.32,43.78,4.086,46.18,BEIGE)
    panel(4.086,43.78,6.004,44.848,BEIGE)
    for x,idx in ((4.574,7),(5.511,8)):_closed(x,44.848,N,idx,width=.816)
    panel(3.32,48.356,6.004,50.29,BEIGE)
    _closed(6.004,42.543,E,number=8,width=1.18)
    _closed(6.004,49.212,E,number=6)
    _closed(6.623,52.49,S,width=.98)
    plate(6.623,52.405,2.351,.352,.176,S,'lounge_lit_dom_escape',STEEL,.092)
    part(6.698,52.089,0,.324,.272,.019,TRIM)
    cyl(6.698,52.089,.019,.009,.821,TRIM,6,top=False)
    plate(6.698,52.052,.842,.301,.099,S,'lounge_panel_dom_staff',TRIM,.041)
    barrier(6.698,52.089,.326,.276)
    # Back of the left end of the shower aisle and a distinct ceiling
    # with recessed points, inspection hatch and linear return wall.
    panel(6.004,41.18,7.568,41.305,BEIGE)
    part(6.786,46.895,2.48,1.564,11.19,.058,WHITE)
    part(4.662,51.39,2.48,2.684,2.2,.058,WHITE)
    part(5.045,45.514,2.48,1.918,1.332,.058,WHITE)
    part(3.337,51.39,2.53,.045,2.202,.181,WHITE)
    for y in (42.395,44.522,46.753,48.868,51.351):
        _iris(6.799,y,2.48)
    _iris(5.044,45.608,2.48)
    _iris(4.792,51.217,2.48)
    _iris(2.622,51.063,2.685)
    for y in (43.255,49.761):
        part(6.778,y,2.469,.552,.548,.014,'B6B3A9',top=False)
        part(6.778,y,2.466,.526,.518,.007,WHITE,top=False)
    # A low handrail follows each return of the shower entry, only where
    # it has an end bracket. No obstacle extends into the door swing.
    for s in (-1,1):
        y=51.39+s*.998
        tube((1.876,y,Z+.766),(5.733,y,Z+.766),.027,BROWN,8)
        for x in (1.893,3.733,5.694):
            tube((x,y,Z+.743),(x,y+s*.107,Z+.743),.017,CHAMPAGNE,7)
        barrier(3.805,y+s*.04,3.912,.15)


def _wall(x,y,n,length,colour,*,count,rows,h0=0,h=2.478):
    """Butted vertical subway tiles or larger porcelain sheets. Backing
    plaster forms the grout, separate glossy faces carry a stepped edge.
    """
    a,b=n
    cell=length/count
    dh=(h-h0)/rows
    def p(u,v,z):return x+a*u-b*v,y+b*u+a*v,Z+z
    p0=-length*.5
    quad(p(0,p0,h0),p(0,-p0,h0),p(0,-p0,h),p(0,p0,h),GROUT)
    for j in range(count):
        l=p0+j*cell+.0025
        r=l+cell-.005
        for i in range(rows):
            z=h0+i*dh+.0025
            t=z+dh-.005
            c=colour[(i*7+j*3+j//5)%len(colour)]
            quad(p(.004,l,z),p(.004,r,z),p(.004,r,t),p(.004,l,t),c)
            if cell>.17:continue
            quad(p(.004,r,z),p(.001,r+.002,z),p(.001,r+.002,t),p(.004,r,t),c)
            quad(p(.001,l-.002,z),p(.004,l,z),p(.004,l,t),p(.001,l-.002,t),c)


def _room7():
    """Keep a traversable strip through both openings. The room number
    remains visible on the swung-in leaf. Shower, vanity and hanging rail
    match the relative sides in the photograph. No mirrored duplicate."""
    batch('lounge.service.seven',46)
    panel(3.32,46.18,3.414,48.356,BEIGE)
    panel(3.414,46.18,6.004,46.287,BEIGE)
    panel(3.414,48.234,6.004,48.356,BEIGE)
    panel(5.891,46.287,6.004,46.398,BEIGE)
    panel(5.891,47.473,6.004,48.234,BEIGE)
    part(5.948,46.9355,2.235,.117,1.075,.272,BEIGE)
    part(4.6525,47.2605,2.48,2.477,1.947,.054,WHITE)
    for i in (-1,1):
        part(5.951,46.9355+i*.527,0,.124,.042,2.249,LIP)
        barrier(5.951,46.9355+i*.527,.13,.043)
    # Open timber leaf and its mechanical lock.
    panel(4.9,46.326,5.93,46.388,'B38C64',h=2.196,caps=(False,True))
    art(5.415,46.393,Z+1.733,.119,.136,'lounge_panel_shower_no',
        6,4,2,N,inset=(.052,.038))
    barrier(5.415,46.389,.125,.012)
    part(5.044,46.406,1.071,.075,.042,.22,IRON)
    _handle(5.052,46.394,.985,N)
    barrier(5.044,46.398,.081,.064)
    # Four porcelain walls ending exactly at shower linings or architraves.
    cobalt=('metal:3F605C','metal:436962','metal:456661','metal:495F5A')
    earth=('wall:795D4F','wall:73574C','wall:785748')
    _wall(3.415,47.2605,E,1.947,earth,count=3,rows=4)
    for y,n in ((46.288,N),(48.233,S)):
        _wall(3.88,y,n,.93,earth,count=2,rows=4)
        _wall(5.118,y,n,1.546,cobalt,count=20,rows=5)
    _wall(5.89,47.8535,W,.754,cobalt,count=10,rows=5)
    for y in (46.294,48.227):barrier(4.652,y,2.481,.016)
    barrier(3.418,47.26,.016,1.947)
    barrier(5.884,47.8535,.016,.754)
    _iris(3.814,47.39,2.48)
    _iris(5.183,47.506,2.48)
    # A horizontal stop below the fixed window. The opening at the other
    # end has only a flush threshold and an open, towel-bearing glass door.
    panel(4.295,47.367,4.399,48.225,BEIGE,h=1.167,caps=(False,True))
    _wall(4.4,47.796,E,.858,cobalt,count=11,rows=3,h=1.167)
    barrier(4.404,47.796,.016,.859)
    part(4.347,47.796,1.167,.196,.858,.056,BROWN)
    barrier(4.347,47.796,.198,.86)
    part(4.347,47.26,2.166,.137,1.936,.104,BROWN)
    part(4.347,47.26,2.27,.121,1.936,.219,LINER,top=False)
    for y in (46.352,47.355,48.178):
        part(4.347,y,0,.093,.064,2.166,CHAMPAGNE,top=False)
        barrier(4.347,y,.095,.066)
    quad((4.35,47.378,Z+1.219),(4.35,48.172,Z+1.219),
         (4.35,48.172,Z+2.168),(4.35,47.378,Z+2.168),'glass:BACAC2')
    quad((3.476,46.378,Z+.035),(4.345,46.378,Z+.035),
         (4.345,46.378,Z+2.149),(3.476,46.378,Z+2.149),'glass:D2D5CF')
    barrier(3.901,46.374,.889,.023)
    for x in (3.514,4.327):
        part(x,46.375,0,.038,.041,2.154,CHAMPAGNE)
        barrier(x,46.375,.042,.044)
    for x in (3.61,4.215):
        tube((x,46.373,Z+.978),(x,46.463,Z+.978),.015,LIP,7)
    tube((3.61,46.463,Z+.978),(4.215,46.463,Z+.978),.016,LIP,7)
    # A white towel folds over the bar with a second, shorter tail.
    for i,y in enumerate((46.482,46.446)):
        part(3.909,y,.503+.162*i,.412,.021,.486-.162*i,TOWEL)
        for j in range(2):
            part(3.909,y+.011,.533+.162*i+j*.017,.411,.006,.008,FLAX)
    barrier(3.913,46.437,.65,.121)
    _water_fittings()
    _vanity()


def _pipe(points,r,c,n=7):
    for a,b in zip(points,points[1:]):
        tube((*a[:2],Z+a[2]),(*b[:2],Z+b[2]),r,c,n,caps=(False,False))


def _water_fittings():
    # One overhead spray and one adjustable handset, the curved line of
    # its hose and a fixed, three-pump rail to the right of the mixer.
    batch('lounge.service.brass',35)
    x=3.788
    for h in (1.018,2.027):
        tube((x,48.227,Z+h),(x,48.143,Z+h),.038,CHAMPAGNE,11)
    _pipe([(x,48.146,1.016),(x,48.146,2.092),(x,48.127,2.146),
           (x,48.064,2.183),(x,47.805,2.183),(x,47.805,2.127)],.017,LIP)
    cyl(x,47.805,2.132,.154,.028,CHAMPAGNE,22)
    cyl(x,47.805,2.128,.148,.006,SLIT,22)
    # Individual orifices on the overhead head, kept flush to the face.
    for count,r in ((9,.035),(16,.066),(23,.098),(29,.129)):
        for j in range(count):
            a=2*pi*j/count+.46
            u=x+r*cos(a)
            v=47.805+r*sin(a)
            z=Z+2.127
            quad((u-.002,v-.002,z),(u-.002,v+.002,z),(u+.002,v+.002,z),
                 (u+.002,v-.002,z),STEEL)
    tube((3.602,48.124,Z+1.017),(3.965,48.124,Z+1.017),.032,LIP,10)
    tube((3.687,48.125,Z+1.469),(3.794,48.125,Z+1.469),.021,TRIM,8)
    tube((3.693,48.133,Z+1.39),(3.693,48.057,Z+1.623),.018,CHAMPAGNE)
    tube((3.693,48.057,Z+1.623),(3.693,48.016,Z+1.598),.063,LIP,12)
    tube((3.693,48.016,Z+1.598),(3.693,48.011,Z+1.595),.058,STEEL,12)
    hose=[(3.922,48.121,.99),(3.934,48.067,.676),(3.948,48.029,.354)]
    hose.extend((3.813+.131*cos(i*pi/12),48.025,.359-.229*sin(i*pi/12))
                for i in range(13))
    hose.extend(((3.672,48.068,.663),(3.684,48.079,1.058),(3.693,48.133,1.395)))
    _pipe(hose,.008,TRIM,5)
    part(4.123,48.166,.772,.289,.122,.039,LIP)
    part(4.123,48.207,.799,.315,.041,.211,CHAMPAGNE)
    for j,c in enumerate(('362F2B','723A20','E4DDD0')):
        u=4.025+j*.097
        turned(u,48.131,Z+.81,((.038,0),(.04,.142),(.031,.16),(.019,.165)),c,9)
        cyl(u,48.131,.974,.019,.029,SLIT,8)
        part(u,48.109,1.005,.019,.069,.012,SLIT)
    barrier(3.941,48.174,.709,.138)
    barrier(3.691,48.083,.139,.257)
    barrier(3.815,48.111,.291,.195)
    # Low drain, wall hook, hanging handrail, and one empty wooden hanger.
    part(3.734,47.842,.002,.25,.141,.004,STEEL,bottom=False)
    for j in range(10):part(3.628+j*.023,47.842,.006,.009,.102,.002,SLIT,bottom=False)
    for x in (4.536,4.802):
        tube((x,46.288,Z+1.167),(x,46.345,Z+1.167),.018,LIP,7)
    tube((4.536,46.345,Z+1.167),(4.802,46.345,Z+1.167),.011,CHAMPAGNE)
    tube((4.68,46.286,Z+1.844),(4.68,46.363,Z+1.844),.018,IRON)
    _pipe([(4.68,46.347,1.758),(4.68,46.347,1.783),(4.706,46.347,1.825),
           (4.702,46.347,1.859),(4.674,46.347,1.873),(4.646,46.347,1.851)],
          .003,STEEL,6)
    for t in (-1,1):
        beam((4.68,46.348,Z+1.75),(4.68+t*.197,46.348,Z+1.635),.019,.027,'D8AE7C')
    barrier(4.68,46.332,.431,.092)


def _bowl(x,y,z):
    """The washbasin is open down to the drain. Rings follow the rounded
    corners of the rectangular rim and turn over inside to the waste."""
    pts=[]
    rings=((.514,.284,0),(.606,.355,.122),(.606,.355,.133),(.561,.315,.142),
           (.495,.257,.062),(.319,.176,.038),(.076,.07,.034))
    n=20
    for w,d,h in rings:
        r=min(.061,d*.39)
        for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for i in range(n//4):
                a=HALF*(j+i/(n//4-1))
                pts.append((x+sx*(w*.5-r)+r*cos(a),y+sy*(d*.5-r)+r*sin(a),Z+z+h))
    fs=[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k)
        for j in range(len(rings)-1) for k in range(n)]
    fs.append(tuple(range(len(pts)-n,len(pts))))
    kit.cur.add(pts,fs,'F6F5EF',len(fs)-1)
    cyl(x,y,z+.034,.03,.007,STEEL,12)
    cyl(x,y,z+.041,.024,.003,TRIM,12)


def _fan(x,y,h):
    # White desk circulator. Double-returning arcs produce the curved
    # radial safety grille in the shower-room photo, without a flat decal.
    slab(x,y,Z+h,.255,.172,.037,.071,FLAX,3,base=False)
    for s in (-1,1):
        part(x+s*.124,y,h+.027,.021,.047,.137,TOWEL)
        tube((x+s*.109,y,Z+h+.161),(x+s*.146,y,Z+h+.161),.024,FLAX,9)
    def ring(r,u,a):return (x+r*cos(a),y+u,Z+h+.162+r*sin(a))
    def band(r,d,u,v,mat,n=23):
        for i in range(n):
            a,b=i*2*pi/n,(i+1)*2*pi/n
            quad(ring(r,u,a),ring(d,v,a),ring(d,v,b),ring(r,u,b),mat)
    band(.112,.104,.083,-.045,FLAX)
    band(.105,.097,-.045,-.049,TOWEL)
    for i in range(5):
        a=i*2*pi/5
        quad(ring(.012,0,a),ring(.084,0,a+.38),ring(.091,.004,a+1.11),
             ring(.03,.016,a+.757),'ADA6A0')
    tube((x,y-.072,Z+h+.162),(x,y+.073,Z+h+.162),.023,FLAX,13)
    for i in range(22):
        a=i*2*pi/22
        for j in range(4):
            r=.02+j*.021
            d=r+.021
            u=-.069+.021*(j/4)**2
            v=-.069+.021*((j+1)/4)**2
            b=a+j*.205
            quad(ring(r,u,b),ring(d,v,b+.205),ring(d,v,b+.27),ring(r,u,b+.065),FLAX)
    band(.071,.074,-.061,-.061,FLAX)
    cyl(x-.026,y-.056,h+.037,.011,.006,STEEL,9)


def _vanity():
    """Stone washstand, baskets, fan and dryer seen in room 7. No copy
    or brand has been conjectured for the small toiletries."""
    batch('lounge.service.vanity',36)
    x=5.1
    panel(4.430,47.734,5.877,48.216,'wall:463A34',h=.728)
    part(5.153,47.912,.724,1.463,.607,.078,'D6C6A9',top=False)
    _veins(5.153,47.912,.802,1.463,.607)
    barrier(5.153,47.912,1.47,.616)
    _bowl(x,47.846,.802)
    # One continuous high faucet, with a tapered bronze plinth.
    cyl(x,48.09,.802,.032,.052,CHAMPAGNE,11)
    points=[(x,48.09,.848),(x,48.09,1.026)]
    points.extend((x,48.0+.09*cos(i*pi/10),1.026+.096*sin(i*pi/10)) for i in range(1,11))
    points.append((x,47.91,.983))
    _pipe(points,.013,CHAMPAGNE,8)
    cyl(x,47.91,.976,.016,.023,STEEL,9)
    part(5.106,48.195,1.137,.713,.07,1.151,IRON)
    part(5.106,48.151,1.154,.688,.022,1.119,'metal:B7C0BD')
    part(5.151,48.169,.802,1.444,.107,.081,'EFE4D6')
    for t in (0,1):
        slab(5.526,47.774,Z+.802+.045*t,.155,.177,.045,.034,TOWEL,2,base=False)
    for s in (-1,1):
        part(5.526+.095*s,47.774,.802,.012,.189,.103,'533B32')
        part(5.526,47.774+.1005*s,.802,.202,.012,.103,'693F32')
    _fan(5.729,48.012,.802)
    # Dark travel dryer, a tissue box, outlet and the small amenity tray.
    tube((5.67,47.702,Z+.844),(5.833,47.711,Z+.847),.043,SLIT,11)
    tube((5.659,47.701,Z+.844),(5.674,47.702,Z+.844),.034,IRON,11)
    tube((5.829,47.711,Z+.847),(5.838,47.711,Z+.847),.044,STEEL,11)
    tube((5.838,47.711,Z+.847),(5.84,47.711,Z+.847),.037,SLIT,11)
    tube((5.766,47.711,Z+.849),(5.747,47.842,Z+.826),.023,IRON,8)
    _pipe([(5.747,47.842,.826),(5.741,47.878,.806),(5.778,47.892,.806),
           (5.85,47.858,.806),(5.871,47.909,.806),(5.871,48.001,.825)],.004,BLACK,5)
    part(4.569,48.059,.802,.206,.155,.148,'573B31')
    part(4.574,48.063,.951,.162,.049,.006,BLACK)
    part(4.584,48.068,.955,.133,.034,.019,FLAX,.058)
    part(4.761,48.163,.883,.115,.073,.1,'D9D1BC')
    for i in range(5):
        part(4.725+i*.017,48.125,.923,.006,.004,.05,TRIM)
    slab(4.606,47.815,Z+.802,.295,.183,.034,.058,IRON,3,base=False)
    for i in range(3):
        part(4.536+.049*i,47.829,.833,.043,.022,.125-.018*i,'DAB582',-.084*(i+1))
    turned(4.696,47.799,Z+.837,((.025,0),(.032,.081),(.029,.084)),BLACK,10)


def build():
    _lockers()
    _sanitary()
    _desk()
    _shower_hall()
    _room7()
