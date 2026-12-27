"""KIX high-deck coaches, in metres, with separate headsign placements.

Dimensions are a representative long SELEGA/GALA high-decker, including the
6.080 m wheelbase. Hino's RU1ASDY provides the 3.500 m height and 12 rows.
Use the GALA drawing as the proxy for front/rear wheel positions and pitch.
They do not identify a series or chassis of a particular KATE bus.
Door width, trim, glazing, seats, tyre compression,
panel breaks and roof channels are inferred from public photographs.
https://www.hino.co.jp/corp/news/assets/20250918JP.pdf#page=3
https://www.isuzu.co.jp/product/bus/gala/common/pdf/gala_syogen.pdf
https://www.isuzu.co.jp/product/bus/gala/common/pdf/gala_sunpou.pdf
https://www.hino.co.jp/selega/lineup/index.html

KATE front roof, silver curve, ticket counter, rear intake and white bands:
https://www.kate.co.jp/kix_busstop/img/img_kix01.jpg
https://www.kate.co.jp/kix_busstop/img/img_kix02.jpg
References/05_Site/04_KIX_Promotion_2021.pdf p. 8 (blue side elevation).
White coach in the bus lane, Nara joint operator livery:
https://livejapan.com/ja/in-kansai/in-pref-osaka/in-kansai-airport/article-a2000334/
https://www.narakotsu.co.jp/wordpress/wp-content/uploads/2025/12/press_20251120.pdf
The stop diagram gives Osaka/Kyoto as T1 5/8 and T2 1/2, JR Nara and
JR Wakayama as T1 9 and 3. The amber names
are illustrative destination settings, with no fictitious service number.
https://www.kate.co.jp/kix_busstop/
"""
from math import sin, cos, pi, sqrt
import kit
from kit import beam, box, tube, quad, tri, sign
from roadstock import (_frame, _strip, _roll, _tyres, _skirt, _pane, _squab, close_mesh,
                       SEAL, GASKET, TRIM, RIM, RUBBER, LENS, PANE)

W=1.245
AXLES=(-2.705,3.375)  # 3.285 + .005 from tail, 2.590 + .030 from nose
# Stop a hand's breadth further along the kerb to centre the entry on the
# tactile strip and clear an expansion seal. Preserve the T1 decal datum.
T1_ADVANCE=.136
LOW=.234
BELLY=1.138
WAIST=1.681
HEADER=2.994
ROOF=3.239
REAR=-5.671
DOOR=4.452
FRONT=5.579
BLUE='3b5690'
WHITE='eeeee9'
BAND='17232d'
SIDE='glass:364e5c'
CAB='glass:52737e'


def _mix(a,b,t):
    return a+(b-a)*min(1,max(0,t))


def _width(z):
    if z<=HEADER:return _mix(W,1.207,(z-WAIST)/(HEADER-WAIST))
    if z<=3.084:return _mix(1.207,1.188,(z-HEADER)/.090)
    if z<=3.172:return _mix(1.188,1.119,(z-3.084)/.088)
    return _mix(1.119,.978,(z-3.172)/.067)


def _side(p,s,x,z,d=0):
    # Rake both ends of the roof inwards, retaining a near-vertical door jamb.
    if x>DOOR:x-=((x-DOOR)/(FRONT-DOOR))*_mix(0,.253,(z-BELLY)/(ROOF-BELLY))
    if x<-4.96:x+=((-4.96-x)/(-4.96-REAR))*_mix(0,.123,(z-WAIST)/(ROOF-WAIST))
    return p(x,s*(_width(z)+d),z)


def _face(p,e):
    """One rounded, crowned end. k ranges from -1 to +1 across the width."""
    def at(k,z,d=0):
        edge=FRONT if e>0 else REAR
        if e>0:
            mid=5.995-_mix(.047,0.,(z-LOW)/.298)-_mix(0,.232,(z-1.299)/1.784)
            mid-=_mix(0,.222,(z-3.083)/.156)
            depth=mid-FRONT+_mix(0,.253,(z-BELLY)/(ROOF-BELLY))
        else:
            mid=5.995-_mix(.042,0.,(z-LOW)/.228)-_mix(0,.053,(z-WAIST)/1.313)
            mid-=_mix(0,.166,(z-HEADER)/.245)
            depth=mid+REAR+_mix(0,.123,(z-WAIST)/(ROOF-WAIST))
        if abs(k)>=1 and d==0:return _side(p,1 if k>0 else -1,edge,z)
        # Nearly flat in the centre with a generous shoulder radius.
        t=max(0,(abs(k)-.748)/.252)
        u=mid-.026*k*k-(depth-.026)*(1-sqrt(max(0,1-t*t)))
        return p(e*(u+d),k*_width(z),z)
    return at


HALF=(0.,.245,.478,.625,.748,.826,.889,.939,.975,.994,1.)
CROSS=tuple(-k for k in HALF[:0:-1])+HALF


def _end_sections(p,e,color):
    at=_face(p,e)
    # The front glass starts over half a metre below the saloon's lower
    # sightline. There is no bar down the middle of the windscreen.
    if e>0:
        rows=((LOW,.299,RUBBER),(.299,.532,color),(.532,1.020,color),
              (1.020,1.124,RIM),(1.124,1.470,BAND),(1.470,2.794,CAB),
              (2.794,HEADER,BAND),(HEADER,3.084,BAND),(3.084,3.172,color),(3.172,ROOF,color))
    else:
        rows=((LOW,.322,RUBBER),(.322,.462,color),(.462,1.019,color),(1.019,1.571,color),
              (1.571,2.354,color),(2.354,2.414,GASKET),(2.414,2.905,SIDE),
              (2.905,HEADER,BAND),(HEADER,3.084,BAND),(3.084,3.172,color),(3.172,ROOF,color))
    for a,b,mat in rows:
        extra=(BELLY,1.299,WAIST) if e==1 else (WAIST,)
        zz=[a]+[z for z in extra if a<z<b]+[b]
        def sheet(ks,m):
            _roll([[at(k,z) for k in ks] for z in zz],m)
        if mat in (CAB,SIDE):
            n=2 if e>0 else 5
            sheet(CROSS[:n+1],BAND)
            sheet(CROSS[n:-n],mat)
            sheet(CROSS[-n-1:],BAND)
        else:
            sheet(CROSS,mat)
    # The shallow barrel vault between the two returned roof edges.
    u=(FRONT-.253 if e>0 else REAR+.123)
    kit.cur.add([at(k,ROOF) for k in CROSS]+[p(u,0,ROOF)],
                [(j,j+1,len(CROSS)) for j in range(len(CROSS)-1)],color)
    return at


def _flank(p,s,color):
    side=lambda x,z,d=0:_side(p,s,x,z,d)
    _skirt(p,AXLES,REAR,DOOR,s,W,BELLY,color,True,r=.513,base=LOW)
    # The stainless belt turns up towards the rear edge of the cab.
    xs=(-5.671,-4.99,2.996,3.309,3.570,3.844,4.173,DOOR,4.801,5.213,FRONT)
    lower=(WAIST,WAIST,WAIST,WAIST,1.498,1.349,1.233,1.163,1.086,1.040,1.020)
    upper=(WAIST,WAIST,WAIST,WAIST+.152,1.672,1.497,1.361,1.288,1.212,1.147,1.124)
    # Paint the upper luggage panels up to the arc. The door has its own
    # glass and movable lower skin, so there is no blue panel across it.
    end=8 if s>0 else len(xs)
    for i in range(end-1):
        a,b=xs[i:i+2]; ha,hb=lower[i:i+2]
        if i<=6:
            quad(side(a,BELLY),side(b,BELLY),side(b,hb),side(a,ha),color)
        if i>=7:
            quad(side(a,LOW),side(b,LOW),side(b,hb),side(a,ha),color)
        if i>=3:
            _strip([side(a,ha),side(b,hb)],[side(a,upper[i]),side(b,upper[i+1])],RIM)
    # One uninterrupted upper belt split into six paired side lights. The
    # last window is raked in front of the blue D-pillar.
    a=side(REAR,WAIST);b=side(-4.951,WAIST);c=side(-5.388,HEADER);d=side(REAR,HEADER)
    quad(a,b,c,d,color)
    quad(b,side(-3.598,WAIST),side(-3.598,HEADER),c,SIDE)
    posts=(-3.598,-2.188,-.779,.629,2.039,3.309)
    for x,y in zip(posts,posts[1:]):
        def pane(u,z):
            if y==posts[-1]:
                u-=.327*(z-WAIST)/(HEADER-WAIST)*(u-x)/(y-x)
            return side(u,z)
        for ax,bx,az,bz,mat in (
                (x,x+.068,WAIST,HEADER,BAND),
                (x+.068,y,WAIST,WAIST+.076,BAND),
                (x+.068,y,WAIST+.076,2.58,SIDE),
                (x+.068,y,2.58,2.613,BAND),
                (x+.068,y,2.613,HEADER,'glass:304753')):
            quad(pane(ax,az),pane(bx,az),pane(bx,bz),pane(ax,bz),mat)
        m=(x+.068+y)*.5
        offset=kit.sub(p(0,s*.005,0),p(0,0,0))
        quad(*(kit.add(pane(u,z),offset) for u,z in
               ((m-.011,WAIST+.076),(m+.011,WAIST+.076),(m+.011,2.58),(m-.011,2.58))),GASKET)
    # A separate oblique bright return, continuing above the arc.
    quad(side(3.309,WAIST),side(3.309,WAIST+.152),side(3.062,HEADER),
         side(2.982,HEADER),RIM)
    for i in range(3,7):
        a,b=xs[i:i+2]
        quad(side(a,upper[i]),side(b,upper[i+1]),side(b,HEADER),
             side(3.062 if i==3 else a,HEADER),SIDE)
    if s<0:
        for i in range(7,10):
            a,b=xs[i:i+2]
            quad(side(a,upper[i]),side(b,upper[i+1]),
                 side(b,1.371),side(a,1.371),BAND)
            _pane(side(a,1.371),side(b,1.371),side(b,2.765),side(a,2.765),.022,CAB)
            quad(side(a,2.765),side(b,2.765),side(b,HEADER),side(a,HEADER),BAND)
    else:
        _entry(p,side,color)
    for a,b,mat in ((HEADER,3.084,color),(3.084,3.172,color),(3.172,ROOF,color)):
        _roll([[side(u,z) for u in (REAR,-4.960,DOOR,FRONT)] for z in (a,b)],mat)
    # Double rubber seals on the full-height front door and driver's side.
    for u,t in ((DOOR,.069),(FRONT-.096,.093)):
        a=LOW if s>0 else 1.226
        _roll([[side(x,z,.007) for x in (u,u+t)] for z in (a,WAIST,HEADER)],BAND)


def _entry(p,side,color):
    """Kerb-side stepwell. The glazed lower light actually sees the stairs."""
    a,b=DOOR,FRONT
    _roll([[side(u,z) for u in (a,b)] for z in (LOW,.337)],RUBBER)
    corners=((a+.089,.483),(b-.116,.584),(b-.105,.889),(a+.098,1.028))
    inner=[side(u,z) for u,z in corners]
    _strip([side(a,.337),side(b,.337),side(b,.914),side(a,1.064)],inner,BAND,True)
    _pane(*inner,.071,'glass:476270')
    top=((a,1.163,1.288),(4.801,1.086,1.212),(5.213,1.040,1.147),(b,1.020,1.124))
    _strip([side(u,1.064-.150*(u-a)/(b-a)) for u,_,_ in top],
           [side(u,z) for u,z,_ in top],color)
    _strip([side(u,z) for u,z,_ in top],[side(u,w) for u,_,w in top],RIM)
    _strip([side(u,w) for u,_,w in top],[side(u,1.366) for u,_,_ in top],BAND)
    _pane(side(a,1.366),side(b,1.366),side(b,2.749),side(a,2.749),.081,CAB)
    quad(side(a,2.749),side(b,2.749),side(b,HEADER),side(a,HEADER),BAND)
    for j in range(4):
        u=5.016
        v=1.096-j*.269;z=.333+j*.243
        box(p(u,v,z),(.975,.269,.046),'3f484a',p.angle)
        box(p(u,v+.128,z+.024),(.945,.026,.024),'cb9f43',p.angle)
        box(p(u,v-.128,z+.130),(.968,.022,.230),'384247',p.angle)
    for x in (4.585,5.369):
        beam(p(x,1.139,.662),p(x-.128,.992,1.958),.035,.034,'c59741')


def _interior(p):
    # The upper floor stops at the saloon-to-cab drop. The cockpit floor
    # does not extend across the open stairwell on the left.
    box(p(-.642,0,1.417),(10.145,2.319,.072),'2b3540',p.angle)
    box(p(5.017,-.581,.895),(1.241,1.170,.066),'2b3439',p.angle)
    box(p(.0,0,LOW+.031),(11.224,1.236,.060),'242d31',p.angle)
    box(p(5.387,-.470,1.503),(.479,1.320,.279),'303b42',p.angle)
    box(p(5.313,-.636,1.683),(.376,.587,.104),'202931',p.angle)
    _squab(p,4.659,-.632,1.161,1.915,2.223,'29363e','3e4d55')
    for s in (-1,1):
        # Pleated curtains gathered at the wide posts and an inner hat rack.
        for x in (-3.598,-2.188,-.779,.629,2.039,3.309):
            _strip([p(x-.060,s*1.159,1.696),p(x+.030,s*1.190,1.696),p(x+.132,s*1.160,1.696)],
                   [p(x-.098,s*1.124,2.871),p(x+.030,s*1.151,2.871),p(x+.169,s*1.123,2.871)],'3a4850')
        bins=((1.168,2.966),(1.163,2.711),(.703,2.724),(.654,2.838),(.655,3.078))
        _strip([p(-5.462,s*v,z) for v,z in bins],
               [p(4.160,s*v,z) for v,z in bins],'26323b')
        quad(p(-5.390,s*.761,2.712),p(4.108,s*.761,2.712),
             p(4.108,s*.839,2.710),p(-5.390,s*.839,2.710),'8b989b')
        # Offset pairs keep a central aisle and a view through to the driver.
        for j in range(12):
            x=-5.048+.805*j
            def back(offset,top):
                return [p(x+offset,s*v,z if top else 1.491) for v,z in
                        ((.181,2.197),(.243,2.295),(.552,2.295),(.619,2.205),
                         (.669,2.205),(.735,2.295),(1.048,2.295),(1.098,2.197))]
            a,b,c=back(.058,False),back(-.070,True),back(-.173,True)
            _strip(a,b,'233443')
            _strip(b,c,'4d5c66')
            quad(a[-1],b[-1],c[-1],p(x-.083,s*1.098,1.491),'25343a')
            quad(a[0],b[0],c[0],p(x-.083,s*.181,1.491),'25343a')
            quad(p(x-.083,s*.181,1.491),p(x-.083,s*1.098,1.491),c[-1],c[0],'23313c')
            for v in (.243,.735):
                quad(p(x-.053,s*(v+.033),2.143),p(x-.053,s*(v+.271),2.143),
                     p(x-.078,s*(v+.271),2.268),p(x-.078,s*(v+.033),2.268),'808889')
    quad(p(-5.573,-1.165,1.476),p(-5.573,1.165,1.476),
         p(-5.573,1.165,2.344),p(-5.573,-1.165,2.344),'263444')


def _roof(p,color):
    # The terminal bridge looks directly onto this. Use a front fairing
    # continuous with the roof and a transverse row of THREE recessed fans,
    # as in KATE img_kix01. The exact pitch and cover sections are estimated.
    quad(p(REAR+.123,-.978,ROOF),p(FRONT-.253,-.978,ROOF),
         p(FRONT-.253,.978,ROOF),p(REAR+.123,.978,ROOF),color)
    for s in (-1,1):
        beam(p(-5.46,s*1.017,3.225),p(5.35,s*1.017,3.225),.024,.022,color)
        for v in (.224,.477,.736):
            beam(p(-5.319,s*v,ROOF+.003),p(.742,s*v,ROOF+.003),.042,.015,color)
    shell=((.249,.654,.008),(.554,.827,.101),(1.083,.914,.218),
           (1.774,.924,.244),(3.966,.931,.244),(4.728,.916,.169),
           (5.319,.793,.044),(5.463,.701,.006))
    def section(u,width,h):
        return [p(u,width*v,ROOF+q*h) for v,q in
                ((-1.,-.03),(-.972,.402),(-.893,.781),(-.801,.914),
                 (-.69,.986),(0.,1.),(.69,.986),(.801,.914),(.893,.781),(.972,.402),(1.,-.03))]
    _roll([section(*row) for row in shell],color)
    for u,width,h in (shell[0],shell[-1]):
        cap=section(u,width,h)
        kit.cur.add(cap,[tuple(range(len(cap)))],color)
    box(p(3.367,0,3.478),(.630,1.562,.023),'28394a',p.angle)
    for v in (-.499,0.,.499):
        def circle(r,z):return [p(3.367+r*cos(i*pi/10),v+r*sin(i*pi/10),z) for i in range(20)]
        a,b=circle(.228,3.499),circle(.206,3.493)
        _strip(a,b,TRIM,True,True)
        kit.cur.add(b,[tuple(range(len(b)))],'18232d')
        for i in range(8):
            def blade(r,t):
                t+=i*pi/4
                return p(3.367+r*cos(t),v+r*sin(t),3.496)
            quad(blade(.054,.00),blade(.193,.224),blade(.185,.621),blade(.058,.374),'404d59')
        tube(p(3.367,v,3.495),p(3.367,v,3.500),.053,TRIM,10,caps=(False,True))
    # Longitudinal roof ribs continue past the leading end of the fan tray.
    for v in (-.58,-.282,.0,.282,.58):
        for profile in (((1.190,3.460),(1.743,3.483),(2.933,3.483)),
                        ((3.810,3.483),(3.958,3.483),(4.651,3.414))):
            _roll([[p(x,v+j,z+h) for j,h in
                    ((-.012,-.010),(-.009,.010),(.009,.010),(.012,-.010))]
                   for x,z in profile],color)


def _flashes(p,s,blue,t1):
    from station import panel
    def pt(u,z,d=.006):return p(u,s*(W+d),z)
    def stripe(stations,col,d=.006):
        _strip([pt(x,h,d) for x,h,t in stations],[pt(x,h+t,d) for x,h,t in stations],col)
    if blue:
        # Two separate pairs of stripe ends on either side of each real
        # opening. None of the decals bridges over the tyres or wheel arch.
        stripe(((-5.67,1.150,.108),(-3.294,1.152,.102),(-.734,1.17,.090),
                (.535,1.219,.069),(1.786,1.312,.036),(2.66,1.430,.003)),WHITE)
        stripe(((.181,1.291,.021),(.536,1.565,.056),(1.256,1.487,.056),
                (1.968,1.450,.043),(2.642,1.432,.004)),WHITE)
        for j in range(2):
            stripe(((-5.667,.285+j*.256,.139),(-4.783,.288+j*.253,.133),
                    (-3.377,.311+j*.240,.137)),WHITE)
            a=1.211+j*.328
            stripe(((-2.064,.302+j*.269,.186),(-.957,.421+j*.250,.158),
                    (a-.291,.723+j*.216,.148),(a,.834+j*.194,.026)),WHITE)
            stripe(((1.337+j*.281,.921+j*.086,.019),(1.621+j*.202,.700+j*.156,.101),
                    (2.153,.520+j*.135,.078),(2.709,.451+j*.092,.055)),WHITE)
            stripe(((4.004,.445+j*.091,.051),(4.441,.430+j*.087,.051)),WHITE)
        if t1:
            # Original station print registration (Tests/Artwork.py). The
            # return is a narrow mounting recess for the existing panel.
            surround=[(-2.925,1.262),(.073,1.262),(.073,1.628),(-2.925,1.628)]
            _strip([pt(u-T1_ADVANCE,z,0.) for u,z in surround],
                   [pt(u-T1_ADVANCE,z,.020) for u,z in surround],BLUE,True)
            quad(*[pt(u-T1_ADVANCE,z,.020) for u,z in surround],BLUE)
            panel(pt(-1.425-T1_ADVANCE,1.445,.024),2.938,.326,p.normal(0,s),'st_slot',5)
        else:
            sign(pt(-1.425,1.445),2.938,.294,p.normal(0,s),'cars_film_limousine')
        sign(pt(-3.786,1.048,.014),.616,.101,p.normal(0,s),'cars_film_operator')
        sign(pt(3.224,1.479,.008),.244,.245,p.normal(0,s),'cars_film_kate')
    else:
        # Curved vermilion and graphite pair of the Nara Airport Line.
        for i,col in enumerate(('33435a','c4b498','e36a3f')):
            for curve in (((-4.607,1.608),(-4.208,1.516),(-3.602,1.364),(-3.073,1.213),
                           (-2.427,1.125),(-2.036,1.075),(-1.507,.819),(-.707,.611),
                           (.481,.426),(1.412,.384),(2.708,.365)),
                          ((4.005,.364),(4.419,.372))):
                rows=[]
                for x,z in curve:
                    scale=min(1.,(.0 if x< -4.606 else (1.664-z)/.341))
                    scale=max(.043,scale)
                    rows.append((x,z+scale*(.0,.109,.195)[i],scale*(.098,.071,.129)[i]))
                stripe(rows,col)
    # Engine cooling louvers are behind the rear axle and over the stripes.
    for i in range(8):
        z=.387+.106*i
        a,b=-5.478,-4.422
        pts=[pt(x,h,.016) for x,h in ((a+.042,z),(b-.041,z),(b,z+.024),(b,z+.059),
                                      (b-.052,z+.078),(a+.067,z+.078),(a,z+.048),(a,z+.019))]
        kit.cur.add(pts,[tuple(range(8))],GASKET)
        quad(pt(a+.044,z+.012,.017),pt(b-.042,z+.012,.017),
             pt(b-.057,z+.026,.025),pt(a+.062,z+.026,.025),TRIM)
    # Flush marker lamps, no day-time emissive billboards.
    for x,z in ((-5.58,.643),(-3.731,.519),(-1.644,.514),(.268,.588),(2.555,.845),(4.181,.424)):
        quad(pt(x-.054,z-.024,.014),pt(x+.054,z-.024,.014),
             pt(x+.054,z+.024,.014),pt(x-.054,z+.024,.014),'e88c32')
    if s<0:
        quad(pt(4.586,.503),pt(5.438,.558),pt(5.483,.947),pt(4.738,.928),SEAL)


def _inset(face,steps,color,d):
    _strip([face(k,a,d) for k,a,b in steps],[face(k,b,d) for k,a,b in steps],color)


def _mirror(p,s):
    # Extend forward on an elbow, with a trapezoidal mirror looking back
    # along each side. The glass stays inside the 3.04 m total width.
    beam(p(5.229,s*1.153,2.872),p(5.676,s*1.374,2.884),.091,.094,BAND)
    beam(p(5.670,s*1.374,2.884),p(5.968,s*1.418,2.833),.076,.095,SEAL)
    beam(p(5.948,s*1.418,2.849),p(6.006,s*1.433,2.485),.078,.091,BAND)
    def rim(x,w,h):
        return [p(x,s*(1.423+w*j),2.426+h*k) for j,k in
                ((-.658,-1.),(.646,-.961),(.993,-.727),(.910,.786),
                 (.605,1.),(-.636,1.),(-1.,.826),(-.983,-.771))]
    a,b,c=rim(5.924,.100,.247),rim(6.050,.098,.243),rim(6.095,.058,.212)
    _strip(a,b,BAND,True,True)
    _strip(b,c,'28333c',True,True)
    kit.cur.add(c,[tuple(range(8))],BAND)
    lens=rim(5.920,.081,.218)
    _strip(a,lens,GASKET,True,True)
    kit.cur.add(lens,[tuple(range(8))],'metal:8eabb6')


def _lighting(p,front,back,blue):
    from station import panel
    ks=(-.659,-.478,-.245,0.,.245,.478,.659)
    # A shallow trapezoid with a bright tapered blade, between the two
    # painted diagonal braces above the number plate.
    _strip([front(k*.673,.702+.059*k*k,.007) for k in ks],
           [front(k,.998,.007) for k in ks],BAND,smooth=True)
    _inset(front,[(k*.693,.731+.078*k*k,.755+.080*k*k) for k in ks],RIM,.012)
    _inset(front,[(k*.832,.844+.106*k*k,.879+.094*k*k) for k in ks],TRIM,.012)
    # Plate carriers. The registration numbers in the photos are omitted.
    for e,face in ((1,front),(-1,back)):
        box(p(e*5.995,0,.493),(.038,.475,.259),TRIM,p.angle)
        box(p(e*6.018,0,.493),(.014,.438,.215),'284536',p.angle)
    if blue:
        panel(p(6.006,0,1.289),1.445,.256,p.normal(1,0),'st_slot',6)
    else:
        ring=[p(5.998,.096*cos(i*pi/8),1.299+.096*sin(i*pi/8)) for i in range(16)]
        kit.cur.add(ring,[tuple(range(16))],'e5e4da')
    for s in (-1,1):
        _mirror(p,s)
        for a,d,col in ((0.,.008,SEAL),(.043,.014,RIM),(.058,.019,'84969b')):
            _inset(front,[(s*k,x+a,y-a) for k,x,y in
                          ((.539+a,.481,.662),(.649,.499,.743),(.748,.513,.770),
                           (.826,.517,.801),(.887-a*.5,.555,.790))],col,d)
        _inset(front,[(s*k,.369,.403) for k in (.612,.748,.824)],LENS,.012)
        # Three red lenses arranged on the curved rear corner. Small
        # reflector cores are packed into the close mesh below.
        _inset(back,[(s*k,a,1.026) for k,a in ((.718,.465),(.826,.428),(.887,.446),
               (.939,.478),(.975,.493),(.994,.526))],'63222d',.009)
        for j in range(3):
            z=.506+.171*j
            _inset(back,[(s*k,z,z+rise) for k,rise in
                        ((.746,.084),(.826,.132),(.889,.143),(.939,.137),(.973,.085))],
                   '9c232a' if j!=1 else 'b2292e',.016)
        _inset(back,[(s*k,2.957,3.002) for k in (.585,.742,.816)],'a42f32',.009)
        _inset(front,[(s*k,3.008,3.045) for k in (.518,.683,.733)],'e3dcc7',.009)
    # Service hatch and trailer access above the rear bumper.
    for z in (1.065,1.482,2.225):
        _inset(back,[(k,z,z+.019) for k in (-.861,-.748,-.478,0.,.478,.748,.861)],TRIM,.006)


def _detail(p,front,back):
    for s in (-1,1):
        for k,z,r,col in ((.647,.614,.061,LENS),(.755,.641,.065,LENS),(.841,.669,.034,'d38a38')):
            def ring(t,d):
                return [front(s*(k+t*cos(j*pi/6)),z+t*W*sin(j*pi/6),d) for j in range(12)]
            a,b=ring(r,.026),ring(r*.674,.036)
            _strip(a,b,RIM,True,True)
            kit.cur.add(b,[tuple(range(12))],col)
        for j in range(3):
            z=.567+.171*j
            pts=[back(s*(.815+.038*cos(a*pi/5)),z+.051*sin(a*pi/5),.031) for a in range(10)]
            kit.cur.add(pts,[tuple(range(10))],'e45953' if j!=1 else 'deb377')
        # Twin wipers sweep in from their outer pivots.
        beam(front(s*.763,1.414,.029),front(s*.416,1.560,.038),.029,.025,GASKET)
        beam(front(s*.715,1.474,.036),front(s*.079,1.646,.037),.022,.027,RUBBER)
        def panel(u,z,t=.015):return p(u,s*(W+t),z)
        for j in range(4):
            x=-2.086+1.194*j
            quad(panel(x-.006,.271),panel(x+.006,.271),
                 panel(x+.006,1.137),panel(x-.006,1.137),'314555')
            box(panel(x+.562,.589,.016),(.153,.024,.056),TRIM,p.angle)
            box(panel(x+.562,.596,.031),(.118,.014,.027),RUBBER,p.angle)
        for x in (-3.997,4.179):
            a,b=x-.124,x+.124
            loop=[(a,.681),(b,.681),(b,.954),(a,.954)]
            _strip([panel(u,h) for u,h in loop],
                   [panel(x+(u-x)*.918,.817+(h-.817)*.927) for u,h in loop],TRIM,True)
            box(panel(x+.073,.814),(.032,.014,.058),SEAL,p.angle)
        for x in (-4.677,-3.241,-1.791,-.139,1.726,3.029,4.217):
            box(p(x,s*1.085,3.198),(.080,.065,.027),RIM,p.angle)
    # Steering wheel and instrument cluster under the raked screen.
    def ring(r):
        return [p(5.101+r*.884*sin(i*pi/8),-.609+r*cos(i*pi/8),1.802+r*.467*sin(i*pi/8)) for i in range(16)]
    _strip(ring(.238),ring(.209),SEAL,True,True)
    beam(p(5.094,-.609,1.776),p(5.231,-.609,1.367),.066,.066,RUBBER)
    for q in (0,5,11):beam(ring(.214)[q],p(5.092,-.609,1.792),.043,.041,TRIM)
    box(p(5.094,-.609,1.794),(.161,.114,.054),GASKET,p.angle)
    for v in (-.451,.0,.451):box(p(5.512,v,2.774),(.087,.438,.160),SEAL,p.angle)


def _display(p,route):
    # The main amber matrix is behind the windscreen under the sun visor.
    # A second unit in the left luggage fascia faces the passengers.
    box(p(5.669,0,2.623),(.086,1.271,.282),GASKET,p.angle)
    sign(p(5.717,0,2.623),1.198,.246,p.normal(1,0),'cars_lcd_'+route)
    box(p(2.673,W+.006,1.548),(.563,.016,.149),GASKET,p.angle)
    sign(p(2.673,W+.018,1.548),.522,.109,p.normal(0,1),'cars_lcd_'+route)


def build(x,y,angle,road,paint,*,t1=False,route=None):
    """Body, cabin, destination and short-range hardware are culled separately."""
    blue=paint==BLUE
    if route is None:route=('osaka' if x>0 else 'kyoto') if t1 else 'kix'
    assert route in ('osaka','kyoto','nara','wakayama','kix')
    orient=str(round(angle*1e6))
    name='cars.coach.'+('kate.' if blue else 'nara.')+orient
    if t1 and blue:name='station.road.coaches'
    p=_frame(0.,0.,angle,0.)
    if name not in kit._meshes:
        kit.prototype(name)
        for s in (-1,1):
            _flank(p,s,paint)
            _flashes(p,s,blue,t1)
        nose=_end_sections(p,1,paint)
        rear=_end_sections(p,-1,paint)
        _lighting(p,nose,rear,blue)
        _roof(p,paint)
        _tyres(p,AXLES,True,2,radius=.513,faces=(1.182,1.191),width=.295)
        with close_mesh(48):_detail(p,nose,rear)
    place=(x+(T1_ADVANCE if t1 else 0.),y,road)
    kit.duplicate(name,place,322)
    cabin='cars.coach.cabin.'+orient
    if cabin not in kit._meshes:
        kit.prototype(cabin)
        _interior(p)
    kit.duplicate(cabin,place,89)
    display='cars.coach.lcd.'+orient+'.'+route
    if display not in kit._meshes:
        kit.prototype(display)
        _display(p,route)
    kit.duplicate(display,place,86)
