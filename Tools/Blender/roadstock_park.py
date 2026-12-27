"""Passenger cars behind T1 and in the surface lots. Local +Y is the nose.

KIX P1/P2 3F connections and P3–P6 locations:
https://www.kansai-airport.or.jp/access/parking
https://www.kansai-airport.or.jp/sites/kix/files/2025-09/c-1-1-4_kix_generalcarpark.pdf
Table 2 limits a P1/P2 vehicle to W2.2 x L5.0 x H2.1 m and P4 to W2 x L4.7 m.
References/05_Site/Plan/01_grounds.jpg and 02_Engineering/DAAS/01_daas00.jpg
give broad island context only. The mix of tall vans, kei cars, crossovers
and hatchbacks, dark glass, nose-out parking, cool whites and charcoal paint
comes from these ground photos (T2 in 2018, P3 in 2024, and a KIX garage):
https://taxidriver.blog.jp/archives/26826680.html
https://ameblo.jp/tabitabisan/entry-12864125750.html
https://www.osakaairport.com/kix/facilities/
The existing green stripes mark the driving aisle on the rooftop:
https://www2.nttoryo.co.jp/blog/2016/02/12/10
No registration numbers, measured occupancy, or specific vehicles on the
visit date are inferred. Slots and seed sequence belong to their host lot.
"""
from math import cos, sin, pi
from typing import NamedTuple

import kit
from kit import quad, tri


class Car(NamedTuple):
    length: float
    width: float
    height: float
    wheelbase: float
    # The remaining dimensions are visual estimates in metres.
    front_overhang: float
    radius: float
    belt: float
    bonnet: float          # nose to windscreen base
    rake: float            # horizontal run of windscreen
    boot: float            # tail to rear screen base
    slope: float           # horizontal run of rear screen
    taper: float           # inset of roof sides


# Factory envelopes and wheelbases of representative Japanese 2WD grades.
# The silhouettes are generic. Bumpers, glazing and wheel offsets are fitted
# by eye. The different body types share neither a chassis nor a roof line.
# 0 https://www.honda.co.jp/Nbox/common/pdf/nbox_spec_list.pdf
# 1 https://toyota.jp/pages/contents/sienta/003_p_001/pdf/sienta_spec_202508.pdf
# 2 https://toyota.jp/pages/contents/corolla/002_p_001/pdf/corolla_spec_202605.pdf
# 3 https://toyota.jp/pages/contents/request/webcatalog/noah/noah_main_202510.pdf#page=55
# 4 https://toyota.jp/pages/contents/yariscross/001_p_001/pdf/yariscross_spec_202511.pdf
# 5 https://toyota.jp/pages/contents/yaris/001_p_001/pdf/yaris_spec_202511.pdf
MODELS=(
    Car(3.395,1.475,1.790,2.520,.455,.282,.961,.620,.356,.111,.113,.073),
    Car(4.260,1.695,1.695,2.750,.816,.310,.927,.938,.676,.177,.285,.125),
    Car(4.495,1.745,1.435,2.640,.921,.313,.892,1.314,.723,.604,.682,.179),
    Car(4.695,1.730,1.895,2.850,.945,.332,1.014,.817,.621,.153,.168,.102),
    Car(4.180,1.765,1.590,2.560,.844,.340,.983,1.178,.603,.256,.454,.153),
    Car(3.950,1.695,1.495,2.550,.807,.306,.910,1.006,.702,.211,.448,.161),
)
PAINT=(
    ('283039','E5E3D9','C4CEC9','444F55'),
    ('D9DDDB','364049','AFB6B7','E2E4DE'),
    ('A7AFB5','292E3A','E1E3DB','445768'),
    ('242D37','D9DCD7','C1C3BE','384048'),
    ('DCDEDA','505E64','373D41','ADA398'),
    ('C7CDD0','364756','874743','DDE0D9'),
)
TYRE='202426'
FRAME='1F272C'
ALLOY='metal:AAB2B6'
LAMP='metal:D4DFDF'
RED='9B3435'


def _axles(c):
    front=c.length*.5-c.front_overhang
    return front-c.wheelbase,front


def _ring(w,back,front,z,cut):
    """Counterclockwise in plan. Flat across the grille, turned corners."""
    return [(-w+cut,back,z),(w-cut,back,z),(w,back+cut,z),(w,front-cut,z),
            (w-cut,front,z),(-w+cut,front,z),(-w,front-cut,z),(-w,back+cut,z)]


def _band(a,b,material,omit=()):
    for i in range(len(a)):
        if i in omit:continue
        j=(i+1)%len(a)
        quad(a[i],a[j],b[j],b[i],material(i) if callable(material) else material)


def _corner(row,i):
    p,q=row[i],row[(i+1)%8]
    k=(p[0],q[1],p[2]) if i in (3,7) else (q[0],p[1],p[2])
    return [p,_mix(_mix(p,k,.33),_mix(k,q,.33),.33),
            _mix(_mix(p,k,.67),_mix(k,q,.67),.67),q]


def _rolled(a,b,paint,omit=()):
    """Round each plan corner, keeping the straight flanks and lamp datums."""
    for i in range(8):
        if i in omit:continue
        j=(i+1)%8
        if i%2==0:
            quad(a[i],a[j],b[j],b[i],paint)
            continue
        kit.cur.add(_corner(a,i)+_corner(b,i),[(j,j+1,j+5,j+4) for j in range(3)],paint,3)


def _cap(points,material):
    kit.cur.add(points,[tuple(range(len(points)))],material)


def _wheels(c,close):
    """Visible tyre arcs terminate in a contact edge on the actual slab.

    The tread has no horizontal face coincident with the pavement. At long
    range only the lower arcs, a dark sidewall and a pressed wheel centre
    need to resolve. Close tyres sit inside actual openings in the skirts.
    """
    r=c.radius
    n=16 if close else 8
    for x in (-1,1):
        for y in _axles(c):
            def disk(radius,depth,flat=False,count=n):
                pts=[]
                for j in range(count):
                    a=(j+.5)*2*pi/count
                    z=r-radius*cos(a)
                    if flat and j in (0,count-1):z=0.
                    pts.append((x*(c.width*.5-depth),y+radius*sin(a),z))
                return pts[::x]
            face=disk(r,.023 if close else .009,True)
            inside=disk(r,.184,True)
            # Only the front and rear returns of a far tyre protrude beneath
            # its closed rocker. The central upper tread is hidden.
            _band(inside,face,TYRE,(n-1,) if close else (1,2,3,4,5,7))
            if close:
                _cap(inside[::-1],TYRE)
                shoulder=disk(.869*r,.009)
                dish=disk(.574*r,.013)
                _band(face,shoulder,'303436')
                _band(shoulder,dish,TYRE)
                _cap(dish,'444D51')
            else:
                _cap(face,TYRE)
                _cap(disk(.536*r,.003,count=6),'859092')
                quad(*[inside[i] for i in (1,0,7,6)],TYRE)


def _shadow(c,close=True):
    # Keep the edges inside the contact rectangle and off the bay markings.
    # The long-range shading map alone cannot resolve a tyre-width penumbra.
    a=c.length*.5
    if close:
        _cap(_ring(c.width*.5-.103,-a+.183,a-.183,.004,.206),'444D4E')
    else:
        w=c.width*.5-.119
        quad((-w,-a+.243,.004),(w,-a+.243,.004),
             (w,a-.243,.004),(-w,a-.243,.004),'444D4E')


def _mix(a,b,t):
    return tuple(u+(v-u)*t for u,v in zip(a,b))


def _panel(a,b,material,*,border=.018,bow=0.):
    """Rounded aperture in the A/B/C frame. One optical layer per opening."""
    def at(t,height):
        return _mix(_mix(*a,t),_mix(*b,t),height)
    hw=abs(a[1][0]-a[0][0])+abs(a[1][1]-a[0][1])
    sx,sy=border/hw,border/(b[0][2]-a[0][2])
    x,y=.041/hw,.076
    pts=[at(s,t) for s,t in ((sx+x,sy),(1-sx-x,sy),(1-sx,sy+y),
            (1-sx,1-sy-y),(1-sx-x,1-sy),(sx+x,1-sy),(sx,1-sy-y),(sx,sy+y))]
    corners=[*a,b[1],b[0]]
    for i in range(4):
        tri(corners[i],pts[2*i],pts[2*i-1],FRAME)
        quad(corners[i],corners[(i+1)%4],pts[2*i+1],pts[2*i],FRAME)
    if not bow:
        _cap(pts,material)
        return
    center=at(.5,.5)
    kit.cur.add(pts+[(center[0],center[1]+bow,center[2])],
                [(i,(i+1)%8,8) for i in range(8)],material,8)


def _roof(c,paint):
    a,w,h=c.length*.5,c.width*.5,c.height
    b,f=-a+c.boot,a-c.bonnet
    base=_ring(w-.044,b,f,c.belt,.082)
    top=_ring(w-c.taper,b+c.slope,f-c.rake,h-.081,.127)
    _rolled(base,top,paint,(0,2,4,6))
    privacy='glass:425f6a' if h>1.65 else 'glass:4b6871'
    for i,mat,dy in ((0,privacy,-.024),(4,'glass:7A9194',.036)):
        _panel(base[i:i+2],top[i:i+2],mat,border=.032,bow=dy)
    # Side windows use a lighter film ahead of the B pillar.
    for side,i in ((1,2),(-1,6)):
        splits=(0.,.277,.607,1.) if c.height>1.65 else (0.,.489,1.)
        for start,end in zip(splits,splits[1:]):
            film='glass:627C85' if end==1. else privacy
            def span(ring):
                ends=ring[i:i+2][::side]
                return [_mix(*ends,t) for t in (start,end)][::side]
            _panel(span(base),span(top),film,border=.027)
    cap=_ring(w-c.taper-.052,b+c.slope+.075,f-c.rake-.097,h-.026,.148)
    peak=_ring(w-c.taper-.183,b+c.slope+.217,f-c.rake-.241,h,.149)
    _rolled(top,cap,paint)
    _rolled(cap,peak,paint)
    _cap([v for i in (1,3,5,7) for v in _corner(peak,i)],paint)
    return base


def _skirt(c,paint):
    """Pressed skirts with a real opening and recessed liner at each wheel."""
    a,w,r=c.length*.5,c.width*.5,c.radius
    cut=.059 if c.length<3.6 else .171
    low=.174 if c.height<1.56 else .201
    high=c.belt-.183
    bottom=_ring(w,-a+.043,a-.043,low,cut-.036)
    shoulder=_ring(w,-a+.016,a-.016,high,cut)
    _rolled(bottom,shoulder,paint,(2,6))
    for side in (-1,1):
        def p(y,z,inset=0):return side*(w-inset),y,z
        last=bottom[2][1]
        for u in _axles(c):
            def arch(radius,inset):
                return [p(u-radius,low,inset)]+[
                    p(u-radius*cos(i*pi/8),r+radius*sin(i*pi/8),inset)
                    for i in range(9)]+[p(u+radius,low,inset)]
            outer=arch(r+.047,0)
            inner=arch(r+.026,.011)
            wheelbox=arch(r+.026,.208)
            y=outer[0][1]
            quad(*[p(last,low),p(y,low),p(y,high),p(last,high)][::side],paint)
            for j in range(10):
                if 0<j<9:
                    quad(*[outer[j],outer[j+1],p(outer[j+1][1],high),
                           p(outer[j][1],high)][::side],paint)
                quad(*[inner[j],inner[j+1],outer[j+1],outer[j]][::side],paint)
                quad(*[wheelbox[j],wheelbox[j+1],inner[j+1],inner[j]][::side],FRAME)
            _cap(wheelbox[::-side],TYRE)
            for j,d in ((0,1),(-1,-1)):
                quad(*[outer[j],inner[j],wheelbox[j],p(outer[j][1],low,.208)][::side*d],FRAME)
            last=outer[-1][1]
        stop=bottom[3][1]
        quad(*[p(last,low),p(stop,low),p(stop,high),p(last,high)][::side],paint)
        # Fold back the lower edge at the sills. The underside ends on the
        # inner faces of the wheel boxes without passing through a tyre.
        lo,hi=_axles(c)
        for start,end in ((bottom[2][1],lo-r-.047),(lo+r+.047,hi-r-.047),
                          (hi+r+.047,bottom[3][1])):
            quad(*[p(start,low),p(start,low,.208),
                   p(end,low,.208),p(end,low)][::side],FRAME)
    lo,hi=bottom[2][1],bottom[3][1]
    quad((-w+.208,lo,low),(-w+.208,hi,low),
         (w-.208,hi,low),(w-.208,lo,low),FRAME)
    for i,j in ((1,7),(5,3)):
        _cap(_corner(bottom,i)[::-1]+_corner(bottom,j)[::-1],FRAME)
    rim=_ring(w-.024,-a+.039,a-.072,c.belt-.115,cut+.023)
    _rolled(shoulder,rim,paint)
    return bottom,shoulder,rim


def _ends(c,bottom,shoulder,style):
    """Body-coloured bezels, paired lamps, non-emitting plates and grille."""
    a,w=c.length*.5,c.width*.5
    tall=style in (0,3)
    for end in (-1,1):
        def p(x,z,d=.003):
            t=(z-bottom[0][2])/(shoulder[0][2]-bottom[0][2])
            return x,end*(a-.043+.027*t+d),z
        def patch(x1,x2,z1,z2,d,mat):
            x1,x2=sorted((x1,x2))
            quad(*[p(x1,z1,d),p(x1,z2,d),p(x2,z2,d),p(x2,z1,d)][::end],mat)
        h=shoulder[0][2]
        k=h-(.212 if tall else .149)
        split=(.318,.287,.297,.382,.316,.279)[style]
        def line(points,d,mat):
            _cap([p(x,z,d) for x,z in points][::end],mat)
        if end==1:
            if style==0:
                patch(-split,split,k+.017,h-.022,.004,FRAME)
                for z in (k+.036,k+.078,h-.043):
                    patch(-split,split,z,z+.019,.007,ALLOY)
                patch(-.412,.412,.272,.473,.004,TYRE)
            elif style==3:
                line(((-.347,.271),(-.417,k),(-split,h-.025),(split,h-.025),
                      (.417,k),(.347,.271)),.003,FRAME)
                for i in range(6):
                    z=.309+.082*i
                    patch(-.338,.338,z,z+.025,.007,ALLOY)
            else:
                line(((-split+.06,k+.018),(-split,h-.043),(split,h-.043),
                      (split-.06,k+.018),(.069,k-.013),(-.069,k-.013)),.004,FRAME)
                cut=.054 if style==1 else .029
                lo,hi=(.417,.307) if style in (2,4) else (.398,.453)
                line(((-lo+cut,.265),(-lo,.291),(-hi,k-.097),(-hi+cut,k-.054),
                      (hi-cut,k-.054),(hi,k-.097),(lo,.291),(lo-cut,.265)),.004,TYRE)
                patch(-split+.031,split-.031,h-.083,h-.068,.007,ALLOY)
            for z in (.317,.363):
                patch(-.317,.317,z,z+.011,.008,'3B4449')
        else:
            patch(-split,split,k+.024,k+.044,.004,ALLOY)
            patch(-.213,.213,k-.207,k-.012,.005,FRAME)
            patch(-.097,.097,k-.031,k-.016,.009,'575E60')
        # Profiled lower rim of the radiator badge and its chrome edge.
        # A neutral centre leaves make and registration unspecified.
        height=k+.053 if end>0 else k+.031
        for rx,rz,d,colour in ((.057,.033,.009,ALLOY),(.048,.024,.011,FRAME)):
            _cap([p(rx*cos(j*pi/5),height+rz*sin(j*pi/5),d)
                  for j in range(10)][::-end],colour)
        for s in (-1,1):
            inner=s*split
            outer=s*(w-(.083 if style==0 else .184))
            sweep=(.021 if tall else .057) if end==1 else -.007
            zt=h-(.037 if tall else .059)
            mat='metal:576A75' if end==1 else RED
            for inset,d,material in ((0,.004,FRAME),(.011,.006,mat)):
                lamp=[p(inner+s*inset,k+.014+inset,d),
                      p(inner+s*inset,zt-inset,d),
                      p(outer-s*inset,h-.011-inset,d),
                      p(outer-s*inset,k+sweep+inset,d)]
                quad(*lamp[::s*end],material)
            if end>0:
                # Paired projector and reflector, with a tapered light guide.
                for dx,dz,r in (((.138,.104,.063),(.246,.117,.036)) if tall
                                else ((.104,.068,.026),(.184,.083,.022))):
                    x=inner+s*dx
                    for scale,d,material in ((1.,.008,ALLOY),(.76,.010,'263D4B'),
                                             (.52,.012,'metal:9BACB7')):
                        _cap([p(x+r*scale*cos(j*pi/4),k+dz+r*scale*sin(j*pi/4),d)
                              for j in range(8)][::-1],material)
                quad(*[p(inner+s*.019,zt-.009,.014),p(outer-s*.012,h-.02,.014),
                       p(outer-s*.021,h-.042,.014),p(inner+s*.019,zt-.024,.014)][::s],LAMP)
                patch(inner+s*.019,inner+s*.058,k+.043,k+.061,.008,'BD9F6B')
                patch(s*(w-.307),s*(w-.194),.315,.414,.006,FRAME)
                patch(s*(w-.296),s*(w-.202),.343,.372,.008,ALLOY)
            else:
                quad(*[p(inner+s*.017,zt-.02,.007),p(outer-s*.018,h-.036,.007),
                       p(outer-s*.018,h-.052,.007),p(inner+s*.017,zt-.035,.007)][::-s], 'BF5254')
                patch(inner+s*.031,inner+s*.109,k+.051,k+.069,.009,'CEBBA8')
                patch(s*(w-.386),s*(w-.195),.267,.302,.007,RED)
        patch(-w+.194,w-.194,.224,.251,.004,FRAME)
        z=.411 if end==1 else k-.122
        patch(-.165,.165,z-.081,z+.081,.012,'C8A445' if style==0 else 'D1D5CC')


def _cabin(c):
    """Dark floor, rear parcel shelf, two seat rows and a right-hand dash."""
    a,w=c.length*.5,c.width*.5
    f=a-c.bonnet
    b=-a+c.boot
    z,h=c.belt,c.height
    box=kit.box
    box((0,0,.493),(2*w-.436,c.length-.305,.098),FRAME)
    box((0,b+.157,z-.083),(2*w-.171,.304,.096),'303B41')
    box((0,f-.209,z-.077),(2*w-.171,.404,.108),'31393C')
    box((.43*w,f-.243,z-.008),(.274,.19,.102),'23292C')
    # The seat backs curl into the side bolsters, with a separate rounded
    # head restraint. Dark fabric is visible in daylight through the film.
    for row,y in enumerate((f-.929,max(b+.347,f-1.802))):
        for s in (-1,1):
            x=s*w*.473
            seat=_ring(min(.216,w*.25),y-.043,y+.083,.542,.036)
            shoulder=_ring(.199,y-.112,y+.009,h-.526,.047)
            edge=_ring(.164,y-.132,y-.036,h-.413,.036)
            seat,shoulder,edge=([(u+x,v,t) for u,v,t in ring] for ring in (seat,shoulder,edge))
            _band(seat,shoulder,lambda i:'42494B' if i==4 else '2D3538')
            _band(shoulder,edge,'343C3F')
            _cap(edge,'3A4246')
            top=h-(.302 if row else .256)
            pad=[(u+x,v,t) for u,v,t in _ring(.118,y-.128,y-.042,h-.413,.018)]
            mid=[(u+x,v,t) for u,v,t in _ring(.126,y-.149,y-.037,top-.036,.039)]
            cap=[(u+x,v,t) for u,v,t in _ring(.096,y-.134,y-.052,top,.031)]
            _band(pad,mid,'41484B')
            _band(mid,cap,'464C4F')
            _cap(cap,'494E50')
    # Rear-view mirror mounted underneath the roof header.
    y=f-c.rake-.059
    box((0,y,h-.155),(.232,.037,.072),FRAME)
    # Terminate the post on the rising roof lining without piercing it.
    def stem(side,d):
        return side*.012,y+d,h-.081+.055*(.059-d)/.097
    back,front=y-.011,y+.011
    post=[(-.012,back,h-.119),(.012,back,h-.119),
          (.012,front,h-.119),(-.012,front,h-.119)]
    _band(post,[stem(-1,-.011),stem(1,-.011),stem(1,.011),stem(-1,.011)],FRAME)
    quad((-.107,y-.021,h-.183),(.107,y-.021,h-.183),
         (.107,y-.021,h-.127),(-.107,y-.021,h-.127),ALLOY)


def _near(c,style,paint):
    bottom,shoulder,rim=_skirt(c,paint)
    glass=_roof(c,paint)
    hood=[_mix(p,q,.61) for p,q in zip(rim,glass)]
    hood=[(x,y,z+.023 if i in (3,4,5,6) else z+.012)
          for i,(x,y,z) in enumerate(hood)]
    _rolled(rim,hood,paint)
    _rolled(hood,glass,paint)
    _ends(c,bottom,shoulder,style)
    _shadow(c)
    _wheels(c,True)
    _cabin(c)


def _wipers(c,style):
    """Service blades follow the rake and the shallow bow of each screen."""
    for end in (1,-1):
        if end<0 and style==2:continue
        front=end>0
        angle=c.rake if front else c.slope
        edge=c.length*.5-(c.bonnet if front else c.boot)
        span=c.height-.081-c.belt
        half=c.width*.5-.167
        def point(x,z,lift):
            bow=(.036 if front else .024)*2*max(0,z-.032)/(span-.064)
            return x*half,end*(edge-angle*z/span+bow+lift),c.belt+z
        def strip(x,a,y,b,r,d):
            corners=(point(x,a-r,d),point(x,a+r,d),point(y,b+r,d),point(y,b-r,d))
            quad(*corners[::end],FRAME)
        for s in ((-.89,.019) if front else (-.48,)):
            strip(s,.085,s+.846,.059,.008,.006)
            strip(s+.424,.074,s+.763,.014,.007,.011)
        if end<0 and style in (0,1,3,5):
            # Third brake lens on the tailgate just above the rear glass.
            def lens(x,dz):
                return x,-edge+c.slope*(1.-dz/span)-.004,c.height-.081-dz
            quad(lens(-.193,.021),lens(.193,.021),
                 lens(.193,.004),lens(-.193,.004),RED)


def _details(c,style):
    """Opaque fittings below the 35 m cut. No punched holes in the far car."""
    w,r=c.width*.5,c.radius
    f=c.length*.5-c.bonnet
    h=c.belt
    for s in (-1,1):
        # Folded mirrors at the base of the A pillar, with a reflective face.
        v=f-.184
        kit.beam((s*(w-.043),v,h-.051),(s*(w+.052),v-.105,h+.081),.038,.029,FRAME)
        lower=_ring(.068,v-.157,v-.052,h+.076,.032)
        upper=_ring(.081,v-.168,v-.039,h+.143,.035)
        cap=_ring(.047,v-.151,v-.059,h+.171,.028)
        move=lambda row:[(x+s*(w+.052),y,z) for x,y,z in row]
        _band(move(lower),move(upper),lambda i:ALLOY if not i else FRAME)
        _band(move(upper),move(cap),'38444D')
        _cap(move(cap),'51585A')
        _cap(move(lower)[::-1],FRAME)
        # Door shut lines follow the B pillar, clear of both arch returns.
        tall=c.height>1.65
        b=-c.length*.5+c.boot
        pillar=b+.082+(f-b-.164)*(.607 if tall else .489)
        rear,front=_axles(c)
        start,stop=rear+r+.091,front-r-.087
        def stripe(y0,y1,z0,z1,inset,mat):
            quad(*[(s*(w+inset),y,z) for y,z in
                  ((y0,z0),(y1,z0),(y1,z1),(y0,z1))][::s],mat)
        for y in (start,pillar,stop):
            stripe(y-.004,y+.004,.269,h-.184,.002,'4C5559')
        stripe(start,stop,.252,.268,.003,'424A4D')
        if tall:stripe(rear-.084,pillar-.126,h-.188,h-.176,.003,'414A4F')
        for y in (pillar+.133,pillar-.133 if tall else start+.116):
            z=h-.247
            stripe(y-.075,y+.074,z-.018,z+.015,.004,'525B5F')
            quad(*[(s*(w+.009),y+u,z+t) for u,t in
                  ((-.068,-.012),(.069,-.012),(.056,.021),(-.053,.022))][::s],ALLOY)
        for y in _axles(c):
            def point(t,q,depth):
                return s*(w-depth),y+r*q*cos(t),r+r*q*sin(t)
            spoke_count=6 if style in (1,3,5) else 5
            for j in range(spoke_count):
                angle=2*pi*j/spoke_count
                quad(*[point(angle+t,q,d) for t,q,d in (
                    (-.235,.135,.004),(-.111,.543,.007),
                    (.089,.543,.007),(.235,.135,.004))][::s],ALLOY)
            _cap([point(j*pi/4,.147,.003) for j in range(8)][::s],ALLOY)
    # Small interior cue visible under the near windscreen.
    for i in range(10):
        def wheel(j,radius):
            t=j*pi/5
            return .43*w+radius*cos(t),f-.509+.062*sin(t),h+.042+radius*sin(t)
        quad(wheel(i,.153),wheel(i+1,.153),wheel(i+1,.133),wheel(i,.133),FRAME)
    kit.beam((.43*w,f-.509,h+.042),(.43*w,f-.398,h-.047),.125,.061,FRAME)
    quad((.43*w-.143,f-.511,h+.031),(.43*w+.143,f-.511,h+.031),
         (.43*w+.143,f-.503,h+.053),(.43*w-.143,f-.503,h+.053),FRAME)
    _wipers(c,style)


def _distant(c,paint):
    """Silhouette for rooftop and distant rows. Windows stay opaque here."""
    a,w,h=c.length*.5,c.width*.5-.019,c.height
    b,f=-a+c.boot,a-c.bonnet
    bottom=_ring(w-.034,-a+.025,a-.025,.221,.158)
    top=_ring(w,-a+.009,a-.009,c.belt-.139,.137)
    _band(bottom,top,paint)
    _cap(bottom[::-1],FRAME)
    # Bonnet and boot continue into the rising daylight opening. The long
    # sides have a single shoulder crease and narrow painted end pillars.
    waist=_ring(w-.037,b,f,c.belt,.084)
    roof=_ring(w-c.taper,b+c.slope,f-c.rake,h,.101)
    _band(top,waist,paint)
    _band(waist,roof,lambda i:{0:'293841',2:'25343C',4:'4A606B',6:'26343D'}.get(i,paint))
    for s in (-1,1):
        def pillar(ring,offset):
            x,y,z=_mix(ring[2],ring[3],.607 if h>1.65 else .489)
            return s*(x+.007),y+offset,z
        quad(*[pillar(waist,-.061),pillar(waist,.061),
               pillar(roof,.053),pillar(roof,-.053)][::s],'171F24')
    _cap(roof,paint)
    for end,material in ((1,'metal:9BAEB9'),(-1,RED)):
        y=end*(a-.004)
        for side in (-1,1):
            # Pale and red lenses distinguish the two ends in plan views.
            z=c.belt-.19
            quad(*[(side*(w-.385),y,z-.064),(side*(w-.142),y,z-.084),
                   (side*(w-.142),y,z+.037),(side*(w-.385),y,z+.019)][::-side*end],material)
        if end==1:
            quad((-.375,y,.286),(-.334,y,.504),(.334,y,.504),(.375,y,.286),FRAME)
        quad(*[(-.161,end*a,.327),(-.161,end*a,.479),
               (.161,end*a,.479),(.161,end*a,.327)][::end],
             'BCA250' if c.length<3.6 else 'C0C5C4')
    _shadow(c,False)
    _wheels(c,False)


def garage_car(point,u,level,variant,parking_xs):
    """Keep all regular rows in the garage bay's shared mesh.

    The outside corner has a 1.1 m return at |x|=273.5. Only the six
    cars at |x|=272.128 need to move inboard. Make the affected column
    an independent shared prototype so the other copies stay in place.
    """
    if not any(abs(x+u)>271.5 for x in parking_xs):
        recessed(point,u,level,variant)
        return
    old=kit.cur
    key=f'cars.park.reveal.{old.name}.{level:.3f}'
    try:
        kit.prototype(key)
        recessed(point,u,level,variant)
        for x in parking_xs:
            shift=-.673 if x+u>271.5 else .673 if x+u< -271.5 else 0.
            kit.duplicate(key,(x-parking_xs[0]+shift,0.,0.),292)
    finally:
        kit.cur=old


def recessed(point,u,level,variant):
    """Fit the P1/P2 reveal as built by station._garage_skin.

    At grade, station.site is at G, 30 cm below the bay datum. Use a
    full shorter car with clear space behind the rail and ahead of the
    backing at depth 4.87. Higher up the slab fills the entire recess to
    level+.891. The visible shoulder meets that slab on all eight edges,
    including the far side. No hidden wheels or coincident bottom face.
    """
    lane=round(u/2.528)
    paint=('898F90','484F56','B6B9B2','3E494F','ABB1AF','657280')[(variant+2*lane)%6]
    if level<1.:
        c=MODELS[(0,1,5,4)[(variant+2*lane)%4]]
        center=min(.663+.077*(variant%4),4.803-c.length)+c.length*.5
        start=len(kit.cur.v)
        _distant(c,paint)
        kit.cur.v[start:]=[point(u+x,center-y,z) for x,y,z in kit.cur.v[start:]]
        return
    c=MODELS[(variant+round(level)+lane)%6]
    depth=.615+.093*(variant%4)
    length=min(c.length,4.795-depth)
    w=c.width*.5
    def row(width,rear,front,z,corner):
        return [point(u+x,depth-y,level+h)
                for x,y,h in _ring(width,-rear,-front,z,corner)]
    foot=row(w-.014,length,c.bonnet-.418,.891,.127)
    waist=row(w-.044,length-c.boot,c.bonnet,max(.934,c.belt),.081)
    roof=row(w-c.taper,length-c.boot-c.slope,c.bonnet+c.rake,c.height-.067,.112)
    crown=row(w-c.taper-.097,length-c.boot-c.slope-.126,c.bonnet+c.rake+.128,c.height,.138)
    _band(foot,waist,paint)
    _band(waist,roof,lambda i:paint if i%2 else '394C58' if i==4 else '22313A')
    _band(roof,crown,paint)
    _cap(crown,paint)


def build(x,y,z,style,direction,*,roof=False,shade=None,pool=None):
    """Place one reusable local prototype, then resume the host's lot batch.

    The two double rows flanking T2's pedestrian aisle at y=-919 and
    vehicles within 12 m of the east boarding island have a view into
    the cabin. Roof rows are perpendicular to the P3–6 rows.
    """
    close=not roof and 620.<x<730. and (abs(y+919.)<13. or (x>719. and -981.<y< -864.))
    c=MODELS[style]
    if shade is None:
        # Two finishes per body and direction. Never advance the host RNG.
        shade=(round(x*3)+round(y*7))%2+2*int(direction>0)
    paint=PAINT[style][shade]
    prefix='cars.car.parking.' if close else 'cars.park.roof.' if roof else 'cars.park.lot.'
    name=f'{prefix}{style}.{shade}.{int(direction>0)}'
    far=740 if roof else 1180 if y< -750 else 654
    def place(key,distance,generate):
        if key not in kit._meshes:
            old=kit.cur
            try:
                kit.prototype(key)
                generate()
                if roof:
                    kit.cur.v=[(direction*v,-direction*u,h) for u,v,h in kit.cur.v]
                elif direction<0:
                    kit.cur.v=[(-u,-v,h) for u,v,h in kit.cur.v]
            finally:
                kit.cur=old
        if pool is not None:pool.setdefault(key,(x,y))
        kit.duplicate(key,(x,y,z),distance)
    if close:
        place(name,far,lambda:_near(c,style,'metal:'+paint))
        place(f'cars.park.trim.{style}.{int(direction>0)}',35,lambda:_details(c,style))
    else:
        place(name,far,lambda:_distant(c,paint))
