"""KIX Lounge Kansai, international 3F. Two self-service Buffet Corners.

Public service inventory and the plan seen on the reception directory:
https://www.kansai-airport.or.jp/service/business/kixlounge
https://happy-ambassador.net/2026/02/02/in-kansai-international-aiport-kix-lounge-kanasai/
North: concave green tile bar, a separate island, coolers and a noodle table:
https://www.pointsearch.jp/kix-lounge-kansai-report/ (North Side, buffet)
https://riztrip.com/202607swiss2kixlounge-doha/ (July 2026, IMG_8277-8293)
South: the cream stone top, open walnut ribs, bronze card stands, square
chafing dishes, glass chiller, tea, paired black coffee and tap machines:
https://rtwtabizuki.com/airportlounge/33167/ and the same July photographs
(IMG_8255, 8262-8271). The luminous blue brick is on the *seating* parapet.
Counter lengths, radii, display quantities and the division of the staff
bays are fitted estimates. Dishes are examples from the photographic record,
not a reconstruction of service at one particular hour. Walk, ceiling,
walls and the dining furniture belong to the adjoining lounge modules.
"""
from contextlib import contextmanager
from math import pi, cos, sin, hypot, ceil

import kit
from kit import block, quad, sign, tube
from lounge_parts import Z, part, cyl, instance, film
from retail import slab, turned, art

IVORY = 'E8E1D3'
BONE = 'F4F0E5'
WHITE = 'FBFAF4'
ASH = 'CCA676'
WOOD = '775239'
WALNUT = '533A2E'
PEARL = 'metal:C2BEB5'
STEEL = 'metal:A4A8A8'
CHROME = 'metal:CAD0D0'
BRASS = 'metal:AC8B5A'
PEWTER = 'metal:6E6B65'
CHARCOAL = '29272A'
RUBBER = '17181C'
BLACK = 'metal:27282A'
WARM = 'light:FFE3AE'
COLD = 'light:DAF1FF'
GLASS = 'glass:C4D7DD'
ZINC = 'wall:E2D8C8'
TOP = .914
# (X,Y) centre of the north and south food islands, both along the Y axis.
ISLANDS = ((-33.55,71.80),(33.25,64.50))


def _batch(name,far=50):
    kit.batch('lounge.buffet.'+name,far)


def _box(x,y,z,w,d,h,mat,base=False,cap=True):
    part(x,y,z,w,d,h,mat,bottom=base,top=cap)


def _tube(x,y,z,r,h,mat,n=8):
    cyl(x,y,z,r,h,mat,n,bottom=False)


def _rod(p,q,r,mat,n=6):
    tube((*p[:2],Z+p[2]),(*q[:2],Z+q[2]),r,mat,n,caps=(False,True))


def _spun(x,y,z,profile,mat,n=8,cap=True):
    turned(x,y,Z+z,profile,mat,n,cap)


@contextmanager
def _place(x,y,z,side=1,slope=0.,height=1.):
    """Local +u is right when facing an appliance, +v points away from us."""
    mesh=kit.cur
    start=len(mesh.v)
    yield
    p=hypot(slope,side)
    c,s=slope/p,side/p
    mesh.v[start:]=[(x+c*u-s*v,y+s*u+c*v,Z+z+(t-Z)*height) for u,v,t in mesh.v[start:]]


def _front(side,y):
    # Arc fitted to the directory and the front edge in IMG_8283.
    return -37.32+.011*(y-69.55)**2 if side>0 else 36.40


def _on_bar(side,y,d=.51,z=TOP,height=1.):
    return _place(_front(side,y)-d*side,y,z,side,.022*(y-69.55) if side>0 else 0.,height)


def _facets(side,a,b):
    return max(1,ceil((b-a)/.60)) if side>0 else 1


def _band(side,a,b,d,e,z,h,mat,*,base=False,cap=True,ends=False):
    """One continuous fascia with a tangent-matched rear edge and open joins."""
    pts=[]
    n=_facets(side,a,b)
    for j in range(n+1):
        y=a+(b-a)*j/n
        pts.extend((_front(side,y)-side*u,y,Z+t) for t in (z,z+h) for u in (d,e))
    fs=[]
    for k in range(0,n*4,4):
        fs.extend(((k,k+4,k+6,k+2),(k+1,k+3,k+7,k+5)))
    for k in range(0,n*4,4):
        if cap:fs.append((k+2,k+6,k+7,k+3))
        if base:fs.append((k,k+1,k+5,k+4))
    if ends:
        k=n*4
        fs.extend(((0,2,3,1),(k,k+1,k+3,k+2)))
    if side<0:fs=[f[::-1] for f in fs]
    kit.cur.add(pts,fs,mat,n*2)


def _stock_glasses():
    """A single tray prototype. The two rings describe the upturned lip."""
    _box(0,0,0,.263,.488,.012,ASH)
    for i in range(3):
        for j in range(5):
            x,y=.082*(i-1),.091*(j-2)
            _spun(x,y,.012,((.037,0),(.031,.122)),GLASS,7)


def _plates():
    _box(0,0,0,.263,.488,.015,ASH)
    for d in (-1,1):
        x,y=0,d*.115
        for j in range(7):
            _spun(x,y,.015+.014*j,((.079,0),(.107,.014)),WHITE,10,j==6)


def _stock(x,y,z,index):
    if index%3:
        instance('buffet.tray.glasses',x,y,z,_stock_glasses,14.)
    else:
        instance('buffet.tray.plates',x,y,z,_plates,17.)


def _counter(side,a,b,dark=False,cooler=False):
    """Plate shelf recessed into a quartz lip. The work aisle is staff side."""
    front=CHARCOAL if dark else IVORY
    if cooler:
        _band(side,a,b,0,1.028,.724,TOP-.724,front,base=True)
        # Frame the under-counter chiller. Its transparent doors sit
        # .074 behind the nosing and the interior stays visible.
        _band(side,a,b,.404,1.,0,.724,PEWTER,cap=False)
        for u,v in ((a,a+.047),(b-.047,b)):
            _band(side,u,v,.066,.404,0,.724,PEWTER,ends=True,cap=False)
        _band(side,a+.047,b-.047,.066,.404,0,.015,PEWTER)
        _band(side,a+.047,b-.047,.066,.404,.7044,.0196,PEWTER,cap=False)
        _band(side,a,b,2.,2.61,0,.922,WOOD)
        _band(side,a,b,2.61,2.631,.922,1.918,ZINC,cap=False)
        return
    _band(side,a,b,.09,.96,0,.095,BRASS,cap=False,ends=True)
    _band(side,a,b,.035,1.,.095,.228,front,base=True,ends=True)
    _band(side,a,b,.035 if dark else .435,1.,.323,.401,
          front if dark else ZINC,cap=False,ends=True)
    if not dark:
        _band(side,a,b,.076,.407,.707,.017,WARM,base=True,cap=False,ends=True)
    # The south chiller has the same stone top as its neighbours. Do not
    # double-cap it at a join. The north ends meet recessed, curved piers.
    _band(side,a,b,0,1.028,.724,TOP-.724,front,base=True,ends=side>0)
    n=0 if dark else round((b-a)/1.08)
    for j in range(1,n):
        y=a+j*(b-a)/n
        _band(side,y-.013,y+.013,.041,.438,.323,.398,
              WOOD if side<0 else front,ends=True,cap=False)
    for j in range(n):
        y=a+(j+.5)*(b-a)/n
        if j%4 or side<0:
            _stock(_front(side,y)-side*.235,y,.323,j)
    # Rear worktop against the wall, with a lit display shelf above it.
    _band(side,a,b,2.035,2.611,0,.866,WOOD if side>0 else WALNUT,cap=False,ends=side>0)
    _band(side,a,b,2.,2.62,.866,.056,ASH if side>0 else WOOD,base=True,ends=side>0)
    if side>0:
        _band(side,a,b,2.32,2.61,1.785,.052,BRASS,base=True,ends=True)
        _band(side,a,b,2.352,2.61,1.837,.014,WARM)
        _band(side,a,b,2.393,2.61,.922,.023,WARM)
        for j in range(max(1,int((b-a)/2.1))):
            v=a+1.22+j*2.1
            with _on_bar(side,v,2.47,1.851):
                _spun(0,0,0,((.049,0),(.071,.081),(.027,.135),(.027,.157)),BONE,8)
    def corner(y,z):
        return _front(side,y)-side*2.61,y,Z+z
    def sheet(u,v,lo,hi):
        return corner(u,lo),corner(v,lo),corner(v,hi),corner(u,hi)
    if side>0:
        # Match every chord of the bent brass shelf. The two courses of
        # glazed tile finish against the countertop LED, the 52 mm brass
        # channel and its top LED. A tile repeat spans two chords.
        count=_facets(side,a,b)
        for j in range(count):
            u=a+(b-a)*j/count
            v=a+(b-a)*(j+1)/count
            s=.5*(j%2)
            for lo,hi in ((.945,1.785),(1.851,2.84)):
                t=(lo-.922)/1.918
                r=(hi-.922)/1.918
                film(sheet(u,v,lo,hi),'lounge_panel_buffet_tile',
                     ((s,t),(s+.5,t),(s+.5,r),(s,r)))
    else:
        count=max(1,round((b-a)/1.21))
        for j in range(count):
            u=a+j*(b-a)/count
            v=a+(j+1)*(b-a)/count
            quad(*sheet(u,v,.922,2.84)[::-1],ZINC)
            for s in (1.54,2.2):
                _box(_front(side,v)+2.606,(u+v)*.5,s,.006,v-u,.004,'B9AE9C',True)
            _box(_front(side,u)+2.606,u,.922,.006,.005,1.91,'B9AE9C',True)


def _bar(side):
    north=side>0
    a,b=(55.33,79.06) if north else (58.29,70.73)
    rear=-40.60 if north else 39.40
    if north:
        _counter(side,55.64,60.60,True)
        _counter(side,60.88,75.55)
        _counter(side,77.06,78.75)
        walls=((a,55.64),(60.60,60.88),(75.55,77.06),(78.75,b))
    else:
        _counter(side,58.59,61.66)
        _counter(side,61.66,62.86,cooler=True)
        _counter(side,62.86,70.43)
        walls=((a,58.59),(70.43,b))
    for u,v in walls:
        edge=_front(side,(u+v)*.5)
        if north and u==75.55:
            # The display case is inserted into the pier. Leave no wall
            # face across the view through the four glass doors. The
            # returns and the backing meet on one continuous curved edge.
            _band(side,u,v,.411,2.665,0,2.84,ZINC,cap=False,ends=True)
            _band(side,u,v,.106,.411,0,.695,ZINC,cap=False,ends=True)
            _band(side,u,v,.106,.411,2.457,.383,ZINC,base=True,ends=True)
            for y,t in ((u,75.725),(76.875,v)):
                _band(side,y,t,.106,.411,.695,1.762,ZINC,ends=True)
            continue
        _box((rear+edge)*.5,(u+v)*.5,0,abs(rear-edge)-.014,v-u,2.84,
             'wall:DBCEB9' if north else 'wall:CFBDA4',False,False)
    # Stepped cornice stops short of the host's 3.12 m ceiling.
    _band(side,a,b,-.112,2.67,2.84,.056,BRASS if north else WOOD,base=True,cap=False,ends=True)
    _band(side,a,b,-.102,2.67,2.896,.196,ZINC,ends=True)
    _band(side,a+.12,b-.12,.028,.068,2.824,.016,WARM,base=True,cap=False,ends=True)
    n=ceil((b-a)/.475) if north else 1
    for j in range(n):
        u,v=a+(b-a)*j/n,a+(b-a)*(j+1)/n
        # The patch closes behind the bar all the way to the lounge wall.
        x=max(_front(side,u),_front(side,v))+.012 if north else _front(side,u)-.012
        block(min(x,rear),u,max(x,rear),v,Z)


def _card(u,v,z,index):
    _tube(u,v,z,.028,.004,BRASS)
    _tube(u,v,z+.004,.003,.060,BRASS,6)
    _box(u,v,z+.058,.111,.004,.062,PEWTER,True)
    art(u,v-.0034,Z+z+.089,.108,.059,'lounge_print_buffet_menu',index,4,3,(0,-1))


def _coffee(accent):
    # Twin bean chambers, recessed spout, steam wand and ribbed drip tray.
    _box(0,.089,0,.321,.32,.642,PEWTER)
    _box(0,-.038,.021,.34,.421,.103,BLACK,True)
    _box(0,-.156,.124,.315,.168,.013,STEEL)
    for j in range(7):
        _box(0,-.225+j*.019,.137,.25,.007,.003,RUBBER)
    _box(0,-.078,.124,.265,.015,.236,STEEL)
    _box(0,-.123,.371,.34,.204,.26,BLACK,True)
    _box(0,-.13,.36,.341,.197,.011,accent,True,False)
    _box(0,-.238,.402,.294,.026,.212,RUBBER,True)
    sign((0,-.253,Z+.508),.259,.17,(0,-1),'lounge_lcd_buffet_coffee')
    for s in (-1,1):
        _tube(s*.031,-.156,.301,.017,.059,CHROME)
        _spun(s*.078,.040,.642,((.058,0),(.068,.041),(.068,.147)),WALNUT,8,False)
        _tube(s*.078,.04,.789,.073,.023,BLACK,8)
    _rod((.132,-.111,.36),(.145,-.218,.217),.008,CHROME)


def _soft():
    _box(0,.075,0,.417,.395,.897,BLACK)
    _box(0,-.04,.035,.41,.453,.111,BLACK,True)
    _box(0,-.203,.146,.37,.122,.01,PEWTER)
    _box(0,-.143,.327,.423,.242,.568,BLACK,True)
    _box(0,-.284,.47,.275,.041,.38,RUBBER,True)
    sign((0,-.307,Z+.659),.22,.329,(0,-1),'lounge_lcd_buffet_soda')
    _rod((0,-.264,.398),(0,-.281,.398),.044,STEEL,10)
    _rod((0,-.281,.398),(0,-.283,.398),.03,'light:95D1A4',10)
    _tube(0,-.192,.305,.036,.022,CHARCOAL,8)


def _taps(index):
    silver=index==2
    base=PEARL if silver else BLACK
    _box(0,.047,0,.423,.387,.804,PEARL)
    _box(0,-.179,.084,.398,.071,.673,base,True)
    _box(0,-.187,.076,.425,.277,.068,BLACK,True)
    for j in range(13):
        _box(.031*(j-6),-.258,.144,.010,.11,.007,PEWTER)
    for u in (-.106,.106):
        _box(u,-.219,.61,.204,.133,.226,base,True)
        if silver:_box(u,-.286,.625,.179,.01,.196,'light:44A8DE',True)
        _box(u,-.292,.629,.171,.014,.187,CHARCOAL,True)
        art(u,-.301,Z+.757,.15,.079,'lounge_panel_buffet_taps',index,3,1,(0,-1))
        for k in (-1,1):
            _rod((u+.04*k,-.299,.663),(u+.04*k,-.305,.663),.017,
                 'light:ACD4FF' if k<0 else STEEL,9)
            _rod((u+.04*k,-.305,.663),(u+.04*k,-.307,.663),.011,BLACK,9)
        _box(u,-.224,.207,.132,.024,.357,STEEL,True)
        _box(u,-.257,.192,.16,.105,.018,base,True)
        _tube(u,-.253,.547,.021,.063,BLACK)
        _rod((u,-.245,.554),(u,-.267,.534),.009,PEARL)


def _cup_tray():
    _box(0,0,0,.353,.42,.011,ASH)
    for j in range(2):
        for i in range(3):
            x,y=(i-1)*.108,.05+.103*j
            _spun(x,y,.011,((.033,0),(.045,.081),(.037,.081),(.029,.024)),WHITE,8)
            _rod((x+.037,y,.08),(x+.059,y,.066),.006,WHITE,5)
            _rod((x+.059,y,.066),(x+.037,y,.04),.006,WHITE,5)
    for i in (-1,1):
        for j in range(4):
            _spun(i*.081,-.11,.011+.014*j,((.058,0),(.074,.014)),WHITE,9,j==3)


def _glassware():
    _box(0,0,0,.356,.426,.012,ASH)
    for i in range(3):
        for j in range(4):
            _spun((i-1)*.103,(j-1.5)*.097,.012,
                  ((.041,0),(.031,.116),(.032,.128)),GLASS,7)


def _bottles(single=False):
    # The backbar is a single row of labels, as seen above the glasses in
    # IMG_8277. The guest-side wine trays take two shorter rows (IMG_8271).
    rows,cols,pitch=(1,8,.087) if single else (2,5,.135)
    _box(0,0,0,.72,.24 if single else .421,.014,WOOD)
    for j in range(rows):
        for i in range(cols):
            k=(i+j*2)%5
            col=('293420','472B19','3C2522','648280','304430')[k]
            x,y=(i-(cols-1)*.5)*pitch,(j-(rows-1)*.5)*.159
            h=.21+.013*((i+2*j)%3)
            _spun(x,y,.014,((.038,0),(.038,.72*h),(.015,.84*h),
                             (.015,h+.061)),col,7,False)
            _tube(x,y,.075,.039,.078,('E7D9B5','F7EBDA','BCA15F','D8DACE','AFB299')[k],7)
            _tube(x,y,.075+h,.016,.032,BRASS if i%2 else WALNUT,7)


def _broth_station():
    # The dark counter in IMG_8277 has a covered rice tray, condiment bowls,
    # a boiler and a back shelf of bottles. Its frontage is an estimate.
    def rack():
        # All three trays on this short section share the central tangent.
        with _place(0,0,0,1,-.257):
            _bottles(single=True)
    # Keep the feet in front of the countertop light reveal. The tray
    # extends on both sides of its support, just inside the stone nosing.
    setback=2.205
    for y in (57.06,57.89,58.72):
        with _on_bar(1,y,setback,.922):
            _box(0,0,0,.022,.235,.253,BLACK)
            _box(0,0,.253,.841,.334,.022,WOOD,True)
        instance('buffet.spirits',_front(1,y)-setback,y,1.197,rack,24.)
    with _on_bar(1,58.2):
        _box(0,0,0,.77,.47,.052,ASH)
        _box(0,0,.052,.69,.403,.023,BLACK)
        for n in range(3):
            for j in (-1,0,1):
                _spun(j*.178,(n-1)*.118,.075,
                      ((.045,0),(.056,.037),(.038,.111),(.021,.122)),BONE,7)
        _cover(0,0,.075,.344,.201,.163)
        _card(0,-.34,0,10)
        _box(.747,.062,0,.372,.385,.386,PEWTER)
        _box(.747,.062,.386,.385,.408,.046,BLACK,True)
        _box(.747,-.146,.287,.219,.118,.112,BLACK,True)
        _tube(.747,-.168,.261,.017,.026,CHROME)
        for j in range(3):
            for n in range(2):
                x,y=-.648-.254*j,-.164+.272*n
                _spun(x,y,0,((.053,0),(.112,.099),(.103,.099)),CHARCOAL,9,False)
                _tube(x,y,.071,.094,.011,('60644A','A68D50','DECAA3')[(n+j)%3],9)
        for x in (1.246,1.486):
            for i in range(4):
                _spun(x,0,.033*i,((.047,0),(.097,.076)),CHARCOAL,8,i==3)


def _arrangement(x,y,z,size=1.,pink=True):
    # IMG_8265 (south bread display), 8263 (coffee backdrop) and 8292
    # (north noodle shelf). Leaf heights and the cut flowers vary in service.
    _spun(x,y,z,((.04,0),(.062,.12),(.026,.17),(.026,.195)),
          '333333' if pink else '778276',8)
    def blade(p,q,r,s,col):
        quad(*((a,b,Z+c) for a,b,c in (p,q,r,s)),col)
    for i in range(5):
        t=i*2.4
        a,b=cos(t),sin(t)
        h=(.222+.037*(i%3))*size
        r=.131*size
        def at(u,v,w):
            return x+a*u-b*v,y+b*u+a*v,z+.194+w
        _rod(at(0,0,0),at(r,0,h),.0034,'485136',5)
        for k in range(4):
            f=.18+k*.179
            s=.077*(1 if k%2 else -1)*size
            p=at(f*r,0,h*f)
            q=at(f*r+.028,s,h*f+.069)
            t1=at(f*r+.032,s*.39,h*f+.033)
            t2=at(f*r-.012,s*.52,h*f+.027)
            blade(p,t1,q,t2,('8C994C','536F40','597638','789241')[k])
        if pink:
            col=('D57289','EFB7C2','F7E5CA','C98198','B66B81')[i]
            for j in range(6):
                a0=j*pi/3
                def pt(radius,dt,elev):
                    return at(r+radius*cos(a0+dt),radius*sin(a0+dt),h+elev)
                blade(at(r,0,h),pt(.044,-.64,.017),pt(.059,0,.031),pt(.044,.64,.017),col)
            _tube(*at(r,0,h),.014,.016,'EBC77B',6)


def _cooler(side,y,d,h,height=1.):
    """Two bronze-edged single-pane doors with trays recessed behind them."""
    with _on_bar(side,y,d,h,height):
        _box(0,.12,0,1.108,.122,.766,STEEL)
        _box(0,-.01,.011,1.089,.301,.053,PEARL,True)
        _box(0,-.017,.7,1.093,.302,.066,PEARL,True)
        _box(0,-.028,.675,1.015,.024,.024,COLD,True)
        for u in (-.523,0,.523):
            _box(u,-.053,.064,.052,.223,.636,PEARL,True)
        for s in (-1,1):
            u=.26*s
            quad((u-.237,-.149,Z+.064),(u+.237,-.149,Z+.064),
                 (u+.237,-.149,Z+.700),(u-.237,-.149,Z+.700),GLASS)
            _box(.067*s,-.174,.187,.023,.058,.405,BLACK,True)
            for n in range(2):
                z=.155+n*.23
                _box(u,-.042,z,.461,.204,.015,STEEL,True)
                for k in (-1,0,1):
                    _spun(u+k*.115,-.04,z+.015,((.042,0),(.035,.133)),GLASS,7)


def _drinks(side):
    north=side>0
    _batch(('north' if north else 'south')+'.bar',60.)
    _bar(side)
    _batch(('north' if north else 'south')+'.dispensers',35.)
    if north:
        for h in (.695,1.461):
            _cooler(side,76.30,.213,h)
        with _on_bar(side,76.30,.126,2.227):
            _box(0,0,0,1.106,.149,.230,STEEL)
            for i in range(6):
                _box(0,-.078,.053+.019*i,.956,.007,.008,BLACK,True)
        _broth_station()
        coffee=(63.85,64.70,65.55)
        soda=(66.58,67.46)
        taps=(73.41,74.12)
        cups=(62.64,63.26,65.11,66.04,68.07,78.03)
        glasses=(68.89,69.45,70.01)
        wine=71.73
    else:
        _cooler(side,62.26,.223,.015,.90)
        coffee=(67.63,66.61)
        soda=(65.42,)
        taps=(61.04,60.34)
        cups=(68.17,67.12,66.07)
        glasses=(64.68,64.18)
        wine=59.55
        for y in (64.46,68.44):
            with _on_bar(side,y,2.32,.922):
                _arrangement(0,0,0,1.63,False)
        with _on_bar(side,69.25):
            for i in range(3):
                _box((i-1)*.262,-.03,0,.24,.33,.042,WOOD)
                _card((i-1)*.262,-.236,0,8 if i==0 else 9)
                for j in range(8):
                    _box((i-1)*.262,-.146+.034*j,.042,.138,.021,.047+.009*(j%2),
                         ('865345','9DA26C','53644D')[i])
    for i,y in enumerate(coffee):
        with _on_bar(side,y):
            _coffee('light:64C6D7' if i==1 else 'light:426ACB')
    for y in soda:
        with _on_bar(side,y):
            _soft()
    for i,y in enumerate(taps):
        with _on_bar(side,y):
            _taps(i if north else 2*i)
    _batch(('north' if north else 'south')+'.glasses',20.)
    # The square trays are independently moveable. Their axes follow the
    # terminal grid while the fixed machines follow the counter tangent.
    def tray():
        with _place(0,0,0,side):
            _cup_tray()
    for y in cups:
        instance('buffet.coffee.cups.'+('n' if north else 's'),
                 _front(side,y)-.51*side,y,TOP,tray,19.)
    for y in glasses:
        instance('buffet.coffee.glass',_front(side,y)-.51*side,y,TOP,_glassware,16.)
    with _on_bar(side,wine):
        _bottles()
    with _on_bar(side,70.77 if north else 63.04):
        _box(0,0,0,.5,.393,.01,STEEL)
        _box(0,0,.010,.44,.346,.006,BLACK)
        _rod((0,.147,.016),(0,.147,.238),.014,CHROME)
        _rod((0,.151,.238),(0,-.03,.238),.014,CHROME)
        _rod((0,-.03,.238),(0,-.03,.196),.014,CHROME)


def _island():
    # Both islands have a broad rounded stone lip and lit open bays below it.
    slab(0,0,Z,1.344,8.265,.093,.29,BRASS,4,base=False)
    slab(0,0,Z+.093,1.474,8.381,.241,.338,IVORY,4)
    slab(0,0,Z+.334,.654,7.975,.39,.136,WALNUT,2,base=False)
    slab(0,0,Z+.724,1.56,8.48,TOP-.724,.39,IVORY,5)
    for side in (-1,1):
        _box(side*.531,0,.709,.023,7.715,.015,WARM,True,False)
        for i in range(9):
            _box(side*.54,.963*(i-4),.334,.426,.028,.39,WOOD,False,False)


def _warm_pan(u,index):
    # Rounded stainless steam dome, brass post, spoon pot and hinged handle.
    _box(u,-.303,0,.537,.396,.084,WALNUT)
    _box(u,-.303,.084,.493,.364,.034,BLACK)
    slab(u,-.303,Z+.118,.524,.397,.105,.036,STEEL,2,base=False)
    slab(u,-.303,Z+.223,.563,.419,.017,.063,CHROME,2)
    points=[]
    for dx,dy,h in ((.272,.199,.24),(.268,.194,.268),(.228,.158,.322),
                    (.185,.12,.343),(.135,.093,.347)):
        for sx,sy,k in ((1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)):
            r=min(.079,dy*.78)
            for j in range(3):
                a=(k+.5*j)*pi*.5
                points.append((u+(dx-r)*sx+r*cos(a),-.303+(dy-r)*sy+r*sin(a),Z+h))
    sides=[(k+i,k+(i+1)%12,k+(i+1)%12+12,k+i+12)
           for k in range(0,48,12) for i in range(12)]
    kit.cur.add(points,sides+[tuple(range(48,60))],CHROME,len(sides))
    _tube(u,-.303,.347,.024,.029,PEARL)
    _tube(u,-.303,.376,.034,.014,STEEL)
    _rod((u-.106,-.539,.25),(u+.106,-.539,.25),.012,STEEL)
    for d in (-.087,.087):
        _rod((u+d,-.539,.25),(u+d,-.486,.25),.008,CHROME)
    x=u+.334
    _spun(x,-.328,0,((.036,0),(.055,.158),(.05,.158),(.036,.045)),STEEL,8)
    _rod((x,-.328,.034),(x+.058,-.355,.279),.009,PEARL)
    _card(u,-.61,0,index)


def _toaster():
    # Roll-through toaster: a recessed dark throat, visible wire rack and tray.
    u=-3.592
    _box(u,0,0,.547,.485,.60,BLACK)
    _box(u,-.28,.038,.5,.167,.024,BLACK,True)
    _box(u,-.308,.062,.437,.103,.012,PEWTER)
    _box(u,-.248,.338,.419,.018,.207,RUBBER,True)
    _box(u,-.348,.573,.186,.008,.024,'E1AB46',True)
    _box(u,-.272,.552,.554,.145,.065,BLACK,True)
    for s in (-1,1):
        _box(u+s*.246,-.278,.113,.067,.13,.44,BLACK,True)
    for j in range(6):
        x=u+.064*(j-2.5)
        _rod((x,-.355,.37),(x,-.257,.327),.003,STEEL)
    _rod((u-.22,-.355,.37),(u+.22,-.355,.37),.005,STEEL)
    _box(u,-.27,.115,.367,.067,.196,BLACK,True)
    _box(u+.039,-.305,.153,.124,.009,.097,'light:668FBF',True)
    # Keep the tent card on the toaster side of the cutlery pot, which
    # projects ahead of the bread display on both islands.
    _card(u+.173,-.662,0,0)


def _cover(x,y,z,w,d,h):
    # One optical interface and a pair of closed half-ellipse ends.
    def edge(k,s):
        t=pi*k/6
        return x+s*w,y+d*cos(t),Z+z+h*sin(t)
    for j in range(6):
        quad(edge(j+1,-1),edge(j+1,1),edge(j,1),edge(j,-1),GLASS)
    for s in (-1,1):
        indices=tuple(range(7))
        kit.cur.add([edge(j,s) for j in indices],[indices if s>0 else indices[::-1]],GLASS)
    _rod((x-.079,y-d*.971,z+h*.241),(x+.079,y-d*.971,z+h*.241),.008,STEEL)


def _pastries():
    u=-2.735
    _box(u,-.129,0,.963,.515,.032,WOOD)
    for s in (-1,1):
        _box(u+.474*s,-.129,.032,.015,.513,.105,ASH)
        _box(u,-.129+.249*s,.032,.929,.015,.105,ASH)
    for j in range(3):
        for i in range(6):
            x=u+(i-2.5)*.148+.008*(j%2)
            y=-.128+(j-1)*.139
            _spun(x,y,.032,((.048,0),(.068,.068),(.056,.108),(.022,.129)),
                  ('EAC184','BD7E40','DAA563')[(i+j)%3],6)
    _cover(u,-.129,.137,.475,.253,.161)


def _bread_baskets():
    # At the north toaster the open wicker trays sit on two different
    # levels (IMG_8288). The clear roll-top in IMG_8265 is south only.
    for j in (0,1):
        z=.025+j*.107
        v=-.278+.472*j
        _box(-2.736,v,0,.989,.462,z,PEWTER)
        for i in (-1,1):
            u=-2.736+.245*i
            _box(u,v,z,.466,.438,.027,ASH)
            _box(u,v,z+.027,.432,.401,.009,BONE)
            for d in (-1,1):
                _box(u+.225*d,v,z+.027,.016,.438,.067,WOOD)
                _box(u,v+.211*d,z+.027,.434,.016,.067,WOOD)
            if j and i<0:
                continue
            for n in range(6):
                x=u+.137*(n%3-1)
                y=v+.169*(n//3-.5)
                _spun(x,y,z+.036,((.045,0),(.066,.045),(.053,.089),(.021,.115)),
                      'EDCC8C' if j else ('AA6732' if i>0 else 'EDDCB2'),6)


def _utensils(x,y):
    _spun(x,y,0,((.041,0),(.058,.154),(.048,.154),(.041,.051)),STEEL,8)
    for i in (-1,1):
        _rod((x+i*.015,y,.043),(x+i*.055,y-.024,.236),.009,CHARCOAL)


def _tray_stack():
    # Seen in the empty bays between plate stacks on the island fronts.
    for j in range(7):
        _box(0,0,.014*j,.304,.447,.014,WOOD if j%2 else WALNUT,cap=j==6)


def _bread_display(south):
    _utensils(-3.218,-.47)
    if south:
        _pastries()
        for x,h in ((-2.985,.042),(-2.554,.192),(-2.158,.092)):
            for d in (-1,1):
                _box(x+.07*d,.331,0,.013,.141,h,BLACK)
            _box(x,.331,h,.16,.16,.014,BLACK,True)
            _arrangement(x,.331,h+.014)
        for i in range(2):
            _card(-2.933+i*.334,-.662,0,0)
    else:
        _bread_baskets()
        for i in range(2):
            _card(-2.993+i*.483,-.662,0,0)
    _box(-3.585,.439,0,.62,.269,.014,ASH)
    for i in (-1,1):
        for j in range(8):
            _box(-3.585+i*.152,.439,.014+j*.014,.238,.238,.014,
                 WHITE if j%2 else BONE,cap=j==7)


def _salad(u,v,h,r,colours):
    _spun(u,v,h,((r*.46,0),(r*.93,.071),(r,.106),(r*.93,.106),
                  (r*.81,.075)),WHITE,12,False)
    _tube(u,v,h+.062,r*.814,.017,colours[0],12)
    for i in range(12):
        angle=i*2.4
        x=u+cos(angle)*r*(.41+.21*(i%2))
        y=v+sin(angle)*r*(.41+.21*(i%2))
        part(x,y,h+.078,.062,.043,.029+.007*(i%3),colours[i%3],angle,bottom=False)


def _cold_case():
    # Recessed cold bar with two shallow sides for service from either aisle.
    u=-1.127
    _box(u,0,0,1.85,1.047,.104,STEEL)
    _box(u,0,.104,1.82,1.018,.018,BONE)
    for s in (-1,1):
        _box(u,s*.521,.104,1.85,.018,.044,PEARL,True)
        _box(u+s*.911,0,.104,.028,1.024,.044,PEARL,True)
        y=.516*s
        quad((u-.923,y,Z+.148),(u+.923,y,Z+.148),
             (u+.923,y,Z+.271),(u-.923,y,Z+.271),GLASS)
        _box(u,y,.271,1.854,.011,.008,CHROME,True)
    for i,palette in enumerate((('699051','A8B766','EBE7BB'),
                                ('E58A3E','E9BD56','E7E4A1'),('9B7060','D88F76','F2BBA4'))):
        x=u+.568*(i-1)
        _salad(x,-.234,.122,.183,palette)
        _card(x,-.623,0,i+1)
        _box(x,.212,.122,.493,.353,.023,WHITE)
        for j in range(4):
            for k in range(2):
                _box(x+.102*(j-1.5),.212+.134*(k-.5),.145,.092,.108,.058,
                     ('DDB36E','CF9752','C67548')[i])


def _sushi():
    _box(.725,.304,0,1.243,.429,.075,BLACK)
    for u in (.423,1.025):
        _box(u,.304,.075,.563,.387,.026,WHITE)
        for j in range(3):
            for i in range(5):
                x,y=u+.095*(i-2),.304+.108*(j-1)
                if u<.6:
                    _tube(x,y,.101,.043,.059,'353935',7)
                    _tube(x,y,.16,.037,.002,'F4EFD7',7)
                    _tube(x,y,.162,.016,.005,('DF894B','9DA754')[i%2],6)
                else:
                    _box(x,y,.101,.078,.091,.064,'DDA358')
                    _box(x,y,.165,.047,.061,.004,'EBDEBE')
    with _place(.722,.616,0,0,-1):
        _card(0,0,0,6)


def _kettle(u,v):
    _spun(u,v,0,((.159,0),(.196,.076),(.19,.208),(.174,.215)),BLACK,12,False)
    _tube(u,v,.215,.196,.029,CHROME,12)
    _tube(u,v,.244,.162,.016,STEEL,12)
    _rod((u,v-.115,.291),(u,v+.115,.291),.013,BLACK)
    for t in (-.093,.093):
        _rod((u,v+t,.260),(u,v+t,.291),.01,BLACK)
    _box(u,v-.194,.077,.143,.018,.063,RUBBER,True)
    _box(u,v-.205,.085,.071,.006,.042,'9B403B',True)


def _hot_and_cold():
    with _place(0,0,0):
        _toaster()
        _cold_case()
        for i,n in enumerate((4,5,11)):
            _warm_pan(.327+i*.753,n)
        _sushi()
        _salad(1.71,.287,0,.217,('EDA74D','968943','C88556'))
        for x in (2.68,3.234):
            _kettle(x,-.24)
        _card(2.68,-.606,0,7)
        _card(3.234,-.606,0,5)
        for x in (2.374,2.89,3.407):
            _box(x,.318,0,.464,.363,.013,ASH)
            for s in (-1,1):
                for j in range(3):
                    _spun(x+.112*s,.319,.013+j*.028,
                          ((.043,0),(.09,.06)),CHARCOAL,8,j==2)


def _standee(x,index):
    # UVs follow the cup taper, with the paper design facing the outer aisle.
    n=14
    for j in range(n):
        def corner(i,z):
            a=2*pi*(i-3)/n
            r=.143+.043*(z/.396)
            return x+r*sin(a),.043-r*cos(a),Z+z
        p=(corner(j,0),corner(j+1,0),corner(j+1,.396),corner(j,.396))
        if j<6:
            u,v=(index+.032+.156*j)*.5,(index+.032+.156*(j+1))*.5
            film(p,'lounge_print_buffet_cup',[(u,.018),(v,.018),(v,.982),(u,.982)])
        else:
            quad(*p,WHITE)
    _tube(x,.043,.396,.192,.015,WHITE,n)
    _tube(x,.043,.411,.179,.004,'B43436' if index==0 else '335779',n)


def _noodles():
    # The mirrored red and blue dispensers, central stack of cups and boilers
    # appear together on IMG_8292. Temporary promotions are omitted.
    for side in (-1,1):
        _box(0,side*.988,0,1.07,.661,.817,WOOD)
        for d in (-1,1):
            _box(d*.538,side*.988,.637,.012,.571,.062,BLACK,True)
    slab(0,0,Z+.817,1.17,3.84,.063,.088,IVORY,2)
    with _place(0,0,.88,-1):
        _box(0,-.128,0,.521,.689,.012,ASH)
        for i in range(4):
            for k in range(3):
                x,y=(i-1.5)*.119,.119-.153*k
                for j in range(3 if k<2 else 2):
                    z=.012+.075*j
                    _spun(x,y,z,((.036,0),(.046,.081),(.039,.081),(.034,.021)),
                          BONE,7,j==(1 if k==2 else 2))
                    _rod((x+.041,y,z+.073),(x+.065,y,z+.044),.006,BONE,5)
                    _rod((x+.065,y,z+.044),(x+.039,y,z+.021),.006,BONE,5)
        for x in (-.162,.002,.166):
            _spun(x,-.376,.012,((.039,0),(.052,.088),(.046,.088),(.036,.021)),WHITE,8)
            _tube(x,-.376,.055,.048,.008,'CB9E5C')
        for side in (-1,1):
            _standee(1.638*side,(side+1)//2)
            u=side*1.046
            _box(u,0,0,.344,.389,.446,PEWTER)
            _box(u,0,.446,.364,.403,.063,BLACK,True)
            _box(u,-.205,.455,.156,.008,.04,STEEL,True)
            _box(u,-.21,.46,.084,.006,.03,'ACC3CF',True)
            _box(u,-.210,.312,.236,.092,.163,BLACK,True)
            _tube(u,-.234,.278,.022,.034,STEEL)
            _box(u,-.389,.134,.387,.24,.031,ASH,True)
            for d in (-.17,.17):
                for v in (-.482,-.296):
                    _box(u+d,v,0,.019,.019,.134,BLACK)
                _box(u+d,-.389,.003,.019,.171,.019,BLACK)
            col='C34843' if side<0 else '335779'
            u=.55*side
            _box(u,0,0,.481,.453,.073,col)
            for i in range(4):
                for j in range(2):
                    x,y=u+.108*(i-1.5),.176*j-.095
                    _box(x,y,.073,.096,.109,.087+.049*j,WHITE)
                    _box(x,y-.056,.082,.084,.007,.023+.018*j,col)
                    _box(x,y,.16+.049*j,.078,.079,.006,col)
            # The back row has a raised ledge. The whole printed card
            # must sit above those cups and below the edge of its board.
            _box(u,.207,.073,.48,.023,.472,BONE)
            art(u,.193,Z+.374,.23,.293,'lounge_print_buffet_cup',(side+1)//2,2,1,(0,-1))
        _box(0,.356,.264,1.75,.237,.021,ASH,True)
        for x in (-.348,.027,.38):
            _arrangement(x,.356,.285,.80+abs(x),False)
        for d in (-.824,.824):
            _box(d,.356,0,.027,.21,.264,BLACK)


def _food():
    for x,y in ISLANDS:
        instance('buffet.island',x,y,0,_island,65.)
        instance('buffet.service',x,y,TOP,_hot_and_cold,33.)
        _batch(('north' if x<0 else 'south')+'.bread',24.)
        with _place(x,y,TOP):
            _bread_display(x>0)
        for i in range(8):
            side=-1 if i%2 else 1
            instance('buffet.serving.trays',x-.541*side,y+.963*(i-3.5),.334,_tray_stack,18.)
            _stock(x+.541*side,y+.963*(i-3.5),.334,0)
        # The player can round both ends without striking a square proxy.
        block(x-.78,y-3.85,x+.78,y+3.85,Z)
        for end in (-1,1):
            for j in range(4):
                a,b=(.39*j/4,.39*(j+1)/4)
                w=.39+(.39**2-a*a)**.5
                lo,hi=sorted((y+end*(3.85+a),y+end*(3.85+b)))
                block(x-w,lo,x+w,hi,Z)
    _batch('noodles',35.)
    x,y=-33.55,61.80
    with _place(x,y,0,0,1):
        _noodles()
    block(x-.585,y-1.92,x+.585,y+1.92,Z)


def build():
    for side in (1,-1):
        _drinks(side)
    _food()
