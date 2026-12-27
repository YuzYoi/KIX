"""NORTH LOUNGE, T1 international departures 3F, after 1 April 2026.

https://www.kansai-airports.co.jp/news/j-260304-pressrelease-northlounge/
https://prtimes.jp/main/html/rd/p/000000369.000045236.html
https://www.kansai-airport.or.jp/spot/18446
The operator publishes 318 m², 105 seats. The gate 19 stair and lift are
outside this room, opposite the *south* end of the lounge. +Y is the apron.
https://ci159.com/kansai-airport-202605/ (IMG_1519-2, photographed directory,
plus IMG_1520 through 1532) fixes the notch, three diagonal/linear partitions,
toilet lobby, drinks recesses, telephone booth, lounge and vending locations.
https://blog.ruikorea.com/kixlounge/ and
https://kumonoue.hateblo.jp/entry/20260517kixnorthlounge give opening-season
furnishings and equipment. Later independent views of the same fittings:
https://averylives.com/kansai-airport-north-lounge-jcb-review/
https://nrtlog.com/entry/lounge/kix/north-lounge
https://tatsuyayabuuchi.com/?p=10838

This is a fit to the printed diagram and the host roof, not a survey.
The plan has 109 seat-like marks. The four symbols behind the long glazed
bench correspond to a newspaper ledge in the photographs. Reconstructing
that ledge without chairs gives the published 105. Types in blind corners,
partition thickness, heights and the exact tile joints are inferred. Staff
and privacy doors stay shut. No old wing lounge is carried over.
"""
from math import cos, sin, pi, atan2, hypot, ceil

import kit
from kit import box, tube, quad, beam, sign


H = 2.45
W = 35.95833333333333
INK = '28252A'
STEEL = 'metal:BDB4A4'
GILT = 'metal:C2A074'
PEARL = 'E5DFD4'
WHITE = 'wall:E8E4DF'
IVORY = 'D6CCB8'
WALNUT = '543A30'
OAK = 'A37C5A'
SOFT = 'light:FFF3DB'
GLOW = 'light:FFDA93'
GLASS = 'glass:CFDFDC'
X, Y, NX, NY = (1, 0), (0, 1), (-1, 0), (0, -1)


def _b(x, y, z, w, d, h, m, a=0, *, top=True):
    """Centred in plan, bottom datum in z."""
    box((x, y, z+h*.5), (w,d,h), m, a, caps=(z > 0, top))


def _wall(x1,y1,x2,y2,m=WHITE,z=0,h=H):
    if y2>8.55 and h==H:
        if y1<8.55:
            _wall(x1,y1,x2,8.55,m,z,h)
            y1=8.55
        # Match the host's apron fascia. No top cap beneath its soffit.
        p=[(x1,y1),(x2,y1),(x2,y2),(x1,y2)]
        pts=[(x,y,z) for x,y in p]+[(x,y,H-.27*(y-8.55)/1.05) for x,y in p]
        kit.cur.add(pts,[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],m)
        return
    _b((x1+x2)/2,(y1+y2)/2,z,x2-x1,y2-y1,h-z,m,top=h<H)


def _round(x,y,z,w,d,h,r,mat,bevel=.009,n=3):
    """Rounded plan solid with a rolled cushion / countertop edge."""
    r=min(r,w*.495,d*.495)
    b=min(bevel,r*.85,h*.45)
    pts=[]
    steps=4*(n+1)
    rings=((0,b),(b,0),(h-b,0),(h,b)) if b else ((0,0),(h,0))
    for dz,inset in rings:
        for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(n+1):
                a=(i+j/n)*pi/2
                pts.append((x+sx*(w/2-r)+(r-inset)*cos(a),
                            y+sy*(d/2-r)+(r-inset)*sin(a),z+dz))
    faces=[]
    for k in range(len(rings)-1):
        for i in range(steps):
            a=k*steps+i
            b=k*steps+(i+1)%steps
            faces.append((a,b,b+steps,a+steps))
    smooth=len(faces)
    if z>0:faces.append(tuple(range(steps-1,-1,-1)))
    faces.append(tuple(range(len(pts)-steps,len(pts))))
    kit.cur.add(pts,faces,mat,smooth)


def _cyl(x,y,z,r,h,m,n=12):
    tube((x,y,z),(x,y,z+h),r,m,n,caps=(z>0,True))


def _face(x,y,z,w,h,normal,key):
    """Graphic datum already includes its mounting offset."""
    kind,art=key.split('_',1)
    sign((x,y,z),w,h,normal,'card_'+kind+'_north_'+art)


def _placard(x,y,z,w,h,normal,key,mat=INK):
    nx,ny=normal
    _b(x-.009*nx,y-.009*ny,z-h/2,.018 if nx else w,w if nx else .018,h,mat)
    _face(x+.002*nx,y+.002*ny,z,w-.008,h-.008,normal,key)


def _paper(x,y,z,w,h,key,a=0):
    # Top-facing printed sheet, its heading away from the reader.
    c,s=cos(a),sin(a)
    kit.cur.uv[len(kit.cur.f)]=[(0,0),(1,0),(1,1),(0,1)]
    quad(*[(x+c*i-s*j,y+s*i+c*j,z)
           for i,j in ((-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2))],
         'sign:card_print_north_'+key)


class _Room:
    """All detailed meshes in metres local to the footprint. Bake each
    orientation only once so translations stay native instances in the GLB."""
    def __init__(self,x,y,z):
        self.x,self.y,self.z=x,y,z
        self.seats=0

    def zone(self,name,far=60,lights=False):
        label=('card.lights.north.' if lights else 'card.north.')+name
        kit.prototype(label)
        kit.duplicate(label,(self.x,self.y,self.z),far)

    def prop(self,name,x,y,make,a=0,z=0,far=47):
        key='card.north.'+name
        if a:key+='.'+str(round(10000*a))
        if key not in kit._meshes:
            old=kit.cur
            try:
                kit.prototype(key)
                make()
                if a:
                    c,s=cos(a),sin(a)
                    kit.cur.v=[(c*u-s*v,s*u+c*v,h) for u,v,h in kit.cur.v]
            finally:
                kit.cur=old
        kit.duplicate(key,(self.x+x,self.y+y,self.z+z),far)

    def block(self,l,b,r,t):
        kit.block(self.x+l,self.y+b,self.x+r,self.y+t,self.z)

    def strip(self,x,y,length,lo,hi,a):
        """Tight x-slices of the shallow diagonal bars. Keep usable corners."""
        c,s=cos(a),sin(a)
        count=ceil(length/.32)
        for i in range(count):
            u=length*i/count
            v=length*(i+1)/count
            self.block(x+c*u-s*hi,y+s*u+c*lo,x+c*v-s*lo,y+s*v+c*hi)


def _socket(x,y,z,facing=1,bright=False):
    # The high window sill has AC, USB-A and USB-C. Bench backs have two.
    col='C7BCAF' if bright else '5D5657'
    edge='9A8E80' if bright else '383538'
    n=3 if bright else 2
    width=.067*n+.016
    _b(x,y,z-.027,width,.014,.054,col)
    for i in range(n):
        u=x+(i-(n-1)*.5)*.067
        _b(u,y+facing*.008,z-.019,.054,.004,.038,edge)
        _b(u,y+facing*.011,z-.017,.050,.003,.034,col)
        if i==0:
            for dx in (-.008,.008):
                _b(u+dx,y+facing*.013,z-.008,.003,.002,.016,'252326')
        else:_b(u,y+facing*.013,z-.0025,.014 if i==1 else .009,.002,.005,'1C1E20')


def _wing():
    """Teal wing chair. A changing plan section forms the curved high back,
    flared ears, lowered arms and upholstered front returns as one shell."""
    for i in (-1,1):
        for j in (-1,1):
            tube((i*.255,j*.236,.010),(i*.208,j*.182,.37),.022,'47332F',7,caps=(False,False))
            _cyl(i*.255,j*.236,0,.024,.021,'242022',7)
    _round(0,.008,.301,.573,.537,.110,.107,'20434A',.021)
    _round(0,.037,.391,.517,.501,.098,.101,'855D42',.018)
    pts=[]
    count=20
    for i in range(count+1):
        t=i/count*2-1
        theta=t*1.97
        a=abs(t)
        rise=1/(1+(a/.715)**13)
        top=.64+.564*rise
        for h,tuck,r in ((.314,0,.294),(.522,.03,.309),
                         (top-.039,.092*rise,.324+.030*rise),
                         (top,.092*rise,.305+.029*rise),
                         (top-.018,.092*rise,.267+.03*rise),
                         (.510,.03,.244),(.314,0,.230)):
            pts.append((r*sin(theta),-.008-tuck-r*1.035*cos(theta)+.104*a**7,h))
    fs=[]
    for i in range(count):
        for j in range(7):
            u=i*7+j
            v=i*7+(j+1)%7
            fs.append((u,u+7,v+7,v))
    k=len(fs)
    for end in (0,count):
        q=end*7
        fs.extend(tuple(q+i for i in (j,j+1,5-j,6-j))[::1 if end else -1] for j in range(2))
        fs.append(tuple(q+i for i in (2,3,4))[::1 if end else -1])
    kit.cur.add(pts,fs,'29464F',k)


def _side_chair(style):
    # Square timber legs taper into the underframe. A bent rail holds the
    # flat-backed cafe chairs. The far alcove has blue seats and red fabric.
    mat='574137' if style!='black' else '352F2D'
    for i in (-1,1):
        for j in (-1,1):
            beam((i*.214,j*.202,.0024),(i*.171,j*.159,.428),.030,.033,mat)
    _round(0,0,.382,.44,.42,.035,.038,mat,.006,2)
    _round(0,.005,.407,.449,.431,.066,.071,
           {'cafe':'9C7257','nook':'535B75','black':'382F32'}[style],.016)
    for i in (-1,1):
        beam((i*.188,-.16,.390),(i*.205,-.217,.747),.031,.032,mat)
    if style=='cafe':
        _round(0,-.219,.467,.451,.081,.355,.04,'AB9C8C',.019)
        for i in (-1,1):
            tube((i*.06,-.257,.745),(i*.06,-.277,.745),.006,STEEL,6)
        tube((-.06,-.277,.745),(.06,-.277,.745),.007,STEEL,7)
    else:
        # Continuous bent timber rail, with cloth seated in the lower channel.
        for z,h,t,m in ((.544,.152,.020,'894F45' if style=='nook' else mat),
                        (.696,.030,.0215,mat)):
            pts=[]
            for i in range(15):
                a=-1.14+i*2.28/14
                for r,w in ((t,0),(t,h),(-t,h),(-t,0)):
                    pts.append(((.247+r)*sin(a),.018-(.256+r)*cos(a),z+w+.073*cos(a)))
            faces=[(4*i+j,4*i+j+4,4*i+(j+1)%4+4,4*i+(j+1)%4)
                   for i in range(14) for j in range(4)]
            kit.cur.add(pts,faces+[(0,1,2,3),(59,58,57,56)],m,len(faces))
        if style=='black':
            for i in (-1,1):
                _b(.228*i,.035,.645,.032,.264,.037,mat)
                _b(.228*i,.131,.449,.029,.033,.197,mat)


def _armchair(color,side=False):
    """Club chair with a recessed base and an optional power console."""
    w=.641
    for i in (-1,1):
        for j in (-1,1):
            _b(i*.263,j*.240,0,.035,.041,.249,'403434')
    _round(0,0,.195,w,.61,.154,.052,WALNUT,.010,2)
    _round(0,.044,.335,.558,.538,.107,.042,color,.021)
    _round(0,-.252,.324,.641,.120,.462,.043,color,.017)
    for i in (-1,1):
        _round(.299*i,.037,.318,.079,.545,.447 if side else .337,.019,color,.011,2)
        _b(.332*i,.028,.291,.014,.556,.484 if side else .380,'624537')
        if side:
            _b(.329*i,.029,.773,.023,.555,.011,'4C3429')
    if side:
        _b(.436,.005,0,.189,.588,.555,WALNUT)
        _b(.436,.301,.041,.141,.009,.383,'302528')
        _b(.436,.004,.555,.186,.586,.022,'805D49')
        _socket(.436,.305,.496)
        _paper(.436,.19,.579,.108,.058,'rule',pi)
    else:
        for i in (-1,0,1):
            tube((i*.145,-.189,.564),(i*.145,-.176,.564),.014,'946348',8)


def _table(diameter,square=False):
    if square:_round(0,0,0,.355,.355,.019,.050,'342E2D',.004,2)
    else:_cyl(0,0,0,.197,.018,'342E2D',20)
    _cyl(0,0,.018,.028,.644,'3D3332')
    _cyl(0,0,.656,.090,.032,'3D3332')
    if square:
        _round(0,0,.688,diameter,diameter,.029,.017,OAK,.006,2)
    else:
        _cyl(0,0,.688,diameter/2,.020,'73533D',24)
        _cyl(0,0,.708,diameter/2,.009,'A57C5A',24)


def _c_table():
    """One continuous, bent white laminate C table (no seams in the bends)."""
    path=[(.264,.023),(.793,.023)]
    for i in range(1,6):
        a=i*pi/10
        path.append((.793+.08*sin(a),.103-.08*cos(a)))
    for i in range(6):
        a=i*pi/10
        path.append((.793+.08*cos(a),.529+.08*sin(a)))
    path.append((.241,.609))
    pts=[]
    for i,(v,h) in enumerate(path):
        a=path[max(0,i-1)]
        b=path[min(len(path)-1,i+1)]
        d=hypot(b[0]-a[0],b[1]-a[1])
        dy,dz=-(b[1]-a[1])*.012/d,(b[0]-a[0])*.012/d
        for u,r in ((-.133,-1),(.133,-1),(.133,1),(-.133,1)):
            pts.append((u,v+r*dy,h+r*dz))
    fs=[]
    for k in (0,2,1,3):
        for i in range(0,len(pts)-4,4):
            u,v=i+k,i+(k+1)%4
            fs.append((u,v,v+4,u+4))
    t=len(pts)-4
    fs.extend(((3,2,1,0),(t,t+1,t+2,t+3)))
    kit.cur.add(pts,[face[::-1] for face in fs],'E8E4DF',2*(len(path)-1))
    _b(0,.534,0,.240,.421,.012,'9A9087')
    _paper(0,.667,.623,.104,.045,'rule',pi)


def _bench(pitch,style):
    seat,lower,upper={
        'charcoal':('393438','3C393D','423D43'),
        'cocoa':('674A3E','50413F','635453'),
        'pearl':('594943','9B9591','D2CBC6')
    }[style]
    _b(0,.284,0,pitch-.003,.406,.278,'433A38')
    _round(0,.365,.271,pitch-.003,.584,.169,.031,seat,.015,2)
    _round(0,.079,.427,pitch-.003,.156,.309,.028,lower,.017,2)
    _round(0,.069,.736,pitch-.003,.136,.501,.027,upper,.015,2)
    _socket(0,.160,.602)


def _row(room,x,y,pitch,count,style,a=0,front='c',chair='cafe',square=False):
    """Wall datum to the right and forward. The normal is local +Y."""
    c,s=cos(a),sin(a)
    key=style+str(round(pitch*1000))
    for i in range(count):
        u=(i+.5)*pitch
        px,py=x+c*u,y+s*u
        room.prop('seat.'+key,px,py,lambda:_bench(pitch,style),a)
        if front=='c':
            room.prop('folded',px,py,_c_table,a)
        elif front=='pair':
            room.prop('square' if square else 'round',px-.765*s,py+.765*c,
                      lambda:_table(.510,square),a)
            room.prop('chair.'+chair,px-1.183*s,py+1.183*c,lambda:_side_chair(chair),a+pi)
        room.seats+={'pair':2,'c':1,'none':0}[front]
    depth=.893 if front=='c' else (1.473 if front=='pair' else .666)
    if 0<a<.25:
        room.strip(x,y,pitch*count,0,depth,a)
    else:
        corners=[(x+c*u-s*v,y+s*u+c*v) for u in (0,pitch*count) for v in (0,depth)]
        xx,yy=zip(*corners)
        room.block(min(xx),min(yy),max(xx),max(yy))


def _window(room):
    # The narrow counter follows four structural bays. The opaque north
    # end is occupied by the dining alcove and smoking room.
    room.zone('apron')
    piers=(12.70,19.90,27.10,34.30)
    for x in piers:
        _wall(x-.1715,8.915,x+.1715,9.475,'wall:E1DCD3')
        _wall(x+.080,8.884,x+.168,8.918,'3B3943')
        _b(x+.080,8.894,.074,.025,.033,2.274,'light:183CFF')
        _b(x+.080,8.900,2.324,.044,.039,.021,'light:1E3AFF')
        _placard(x-.060,8.897,1.41,.185,.195,NY,'panel_wifi')
        room.block(x-.175,8.868,x+.175,9.486)
    left=7.881
    for n,(right,seats) in enumerate(zip((*[p-.172 for p in piers],W-.112),(4,6,6,8,1))):
        w=right-left
        _b(left+w/2,9.204,.696,w,.493,.045,'D6B18B')
        _b(left+w/2,9.398,.741,w,.106,.084,'D3BD9B')
        _b(left+w/2,9.264,.658,w,.051,.038,'584944')
        room.block(left,8.952,right,9.466)
        for j in range(1+max(1,round(w/2.1))):
            x=left+.095+(w-.190)*j/max(1,round(w/2.1))
            _b(x,9.132,0,.035,.210,.696,'403F40')
        for i in range(seats):
            x=left+w*(i+.5)/seats
            _socket(x,9.341,.782,-1,True)
            room.prop('wingback',x,8.605,_wing)
            room.block(x-.365,8.137,x+.365,8.963)
            room.seats+=1
        left=right+.344


def _flower_box():
    """A few small branches visible at the check-in desk and smoking niche."""
    _round(0,0,0,.239,.134,.124,.017,'7D7773',.005,2)
    for i in range(11):
        a=i*2.4
        r=.066+i%3*.037
        x,y,z=r*cos(a),r*.69*sin(a),.175+.031*(i%4)
        tube((.30*x,.18*y,.119),(x,y,z),.0027,'585739',5)
        for s in (-1,1):
            u,v=x*.81+s*.066*cos(a+.43),y*.80+s*.056*sin(a+.43)
            quad((x*.62,y*.62,z-.074),(u+.021,v-.008,z-.02),(u,v,z+.009),
                 (u-.017,v+.012,z-.055),'leaf:687043')
        for j in range(5):
            t=j*pi*.4+a
            v=(x+.026*cos(t),y+.026*sin(t),z+.018)
            quad((x,y,z),(v[0]+.011*sin(t),v[1]-.011*cos(t),v[2]),v,
                 (v[0]-.011*sin(t),v[1]+.011*cos(t),v[2]),
                 ('A8544D','D98F51','ECA971','D18A8C','DDC997')[i%5])


def _dining(room):
    room.zone('back')
    # Photographs show a padded U with two lines of square cafe tables
    # and six off-white bent shelves along the opposite wall.
    _wall(.107,4.10,.166,9.48,'wall:E3D7C4')
    _wall(.166,9.42,4.70,9.48,'wall:E3D7C4')
    _wall(.166,4.098,6.80,4.16,'wall:E3D7C4')
    room.block(.10,4.095,.181,9.48)
    room.block(.16,4.094,6.81,4.165)
    _row(room,.173,8.763,.846,3,'charcoal',-pi/2,'pair','nook',True)
    _row(room,4.609,6.225,.846,3,'charcoal',pi/2,'pair','nook',True)
    _row(room,.186,4.166,.867,6,'charcoal')
    _row(room,4.612,9.418,.887,5,'charcoal',pi,'none')
    # The return is unallocated padded infill, with no additional table
    # settings. It bridges the two last backs around the corner.
    for x,y,length,n in ((.169,6.235,3.166,X),(4.612,6.235,3.165,NX),
                         (.18,9.414,4.425,NY),(.18,4.162,5.255,Y)):
        w=round(length/.97)
        for i in range(w):
            t=length*(i+.5)/w
            hi=2.167 if y+abs(n[0])*(t+length/w*.5)>8.55 else 2.414
            _face(x+abs(n[1])*t,y+abs(n[0])*t,(hi+1.27)/2,length/w,hi-1.27,n,'panel_rhombus')
        _b(x+abs(n[1])*length/2,y+abs(n[0])*length/2,1.244,
           length if n[1] else .024,.024 if n[1] else length,.016,GLOW)
    _placard(.189,7.30,1.394,.198,.212,X,'panel_wifi')
    _placard(2.90,4.188,1.410,.198,.212,Y,'panel_wifi')
    # Flush, unmarked exit beside the group tables.
    _b(.169,5.586,.005,.017,.984,2.12,'A2998E')
    _b(.180,5.586,.012,.012,.958,2.093,WHITE)
    room.block(.161,5.084,.195,6.080)
    # Smoking room door faces the small aisle between the two six-seaters.
    # Above it the maido script follows the smoke trail in the operator art.
    _wall(4.62,6.082,7.86,9.471,'wall:6A635F')
    _wall(4.778,6.035,6.827,6.082,'3A3637')
    _wall(4.62,6.035,4.778,6.082,'262225')
    _wall(4.613,6.082,4.620,9.462,'wall:E4DDCF')
    for x in (4.891,6.225,6.765):
        _b(x,5.999,0,.054,.076,2.108,STEEL)
    _b(5.809,5.996,2.054,1.919,.087,.123,STEEL)
    _b(5.591,6.018,.013,1.191,.034,2.031,'666469')
    _b(6.466,6.015,.016,.407,.032,2.028,'8B8985')
    for j in range(26):
        _b(4.805,5.992,.058+j*.077,.115,.037,.026,'metal:ACA699')
    for z in (.867,1.302):
        _b(6.077,5.952,z,.025,.128,.026,STEEL)
    _b(6.077,5.883,.817,.027,.028,.552,STEEL)
    _face(5.596,5.997,1.55,.139,.139,NY,'panel_smoke')
    _b(7.347,6.042,0,.988,.074,.878,'3F3736')
    _b(7.347,5.986,.848,.985,.154,.043,'383337')
    _b(7.352,6.042,1.89,1.012,.074,.56,'635F5C')
    _placard(7.341,6.064,1.54,.491,.33,NY,'panel_maido')
    _placard(7.878,6.509,1.54,.463,.313,X,'panel_maido')
    room.prop('buds',7.314,5.991,_flower_box,z=.891,far=21)
    room.block(4.606,5.863,7.90,9.48)
    # Seating between the smoking room and the first diagonal divider.
    for j in range(2):
        y=6.381+j*.644
        for i in range(3):
            x=8.355+1.015*i
            room.prop('buttons',x,y,lambda:_armchair('A5724E'),pi if j==0 else 0)
            room.seats+=1
        for x in (8.8625,9.8775):
            _b(x,y,0,.329,.619,.524,'624638')
            _b(x,y,.524,.322,.619,.03,'8C674F')
            _paper(x,y+(.224 if j else -.224),.555,.112,.052,'rule',pi if j else 0)
            _socket(x,y+(.31 if j else -.31),.458,1 if j else -1)
    room.block(8.005,6.044,10.732,7.361)


def _vending(room):
    """Wood-clad FamilyMart food dispenser. Six racks of individual stock
    sit behind the glass, with a separate payment column at the right."""
    from retail import art
    room.zone('vending')
    _wall(6.822,.10,6.971,4.62,'wall:8F7D70')
    _wall(6.960,.101,12.33,.16,'wall:AC9989')
    room.block(6.820,.10,6.979,4.620)
    room.block(6.957,.10,12.33,.178)
    # Four round tables on a tan upholstered banquette and an opposing pair.
    _b(7.275,2.886,0,.510,3.242,.325,'4E3C34')
    for i in range(4):
        y=1.675+i*.811
        _round(7.326,y,.307,.656,.801,.154,.035,'886044',.014,2)
        _round(7.053,y,.427,.160,.799,.524,.030,'624030',.012,2)
        _round(7.137,y,.622,.118,.757,.277,.053,'BFB5A8',.015)
        for dy in (-.289,.289):
            _b(7.17,y+dy,.621,.081,.024,.329,'83573D')
        room.prop('round',7.756,y,lambda:_table(.510))
        room.prop('chair.black',8.170,y,lambda:_side_chair('black'),pi/2)
    room.seats+=8
    room.block(6.971,1.252,8.466,4.513)
    _placard(6.991,2.81,1.53,.212,.217,X,'panel_wifi')
    _wall(6.971,.195,6.982,1.178,'393336',.011,2.147)
    _wall(6.982,.229,6.996,1.141,'wall:837769',.021,2.115)
    room.block(6.968,.188,7.001,1.183)
    _placard(7.001,.687,2.253,.366,.164,X,'lit_exit')
    a=.238
    x,y=11.013,3.003
    room.prop('round',x,y,lambda:_table(.510))
    for i in (-1,1):
        room.prop('chair.black',x-i*.461*sin(a),y+i*.461*cos(a),
                  lambda:_side_chair('black'),a+(pi if i==1 else 0))
    room.block(10.590,2.228,11.452,3.774)
    room.seats+=2
    # Slim standing ledge against the angled return.
    _cyl(11.422,1.765,0,.215,.026,INK,16)
    _cyl(11.422,1.765,.026,.027,1.012,INK,10)
    _cyl(11.422,1.765,1.038,.291,.031,OAK,24)
    room.block(11.129,1.471,11.715,2.06)
    # Looking at this cabinet, the payment column is at its right (-X).
    for x in (9.558,10.638):
        for y in (.270,.894):
            _b(x,y,0,.159,.318,.016,'3B3330')
            _cyl(x,y,.015,.048,.079,STEEL,8)
    _wall(9.428,.170,10.758,.772,'A38164',.091,1.892)
    _wall(9.428,.767,10.758,.901,'B19372',.090,.359)
    _wall(9.428,.767,9.746,.901,'B39574',.352,1.890)
    _wall(10.666,.767,10.758,.901,'B39574',.352,1.890)
    _wall(9.745,.767,10.672,.901,'B39574',1.758,1.890)
    _b(10.206,.775,.359,.929,.014,1.399,'7D807D')
    _b(10.206,.883,.359,.922,.009,1.400,GLASS)
    _b(10.206,.825,1.727,.921,.112,.032,'metal:B6B9B4')
    _b(10.206,.845,1.717,.728,.038,.010,'light:E9FAFB')
    for x in (9.757,10.655):
        _b(x,.853,.359,.018,.034,1.396,'light:DFFAFF')
    _face(9.587,.905,1.821,.281,.082,Y,'panel_family')
    _face(9.587,.905,1.751,.281,.043,Y,'print_machine')
    _b(9.580,.915,1.446,.246,.037,.267,'A1A19A')
    _face(9.580,.938,1.642,.211,.103,Y,'lcd_payment')
    _b(9.580,.913,1.592,.23,.045,.125,'433B37')
    _b(9.580,.935,1.492,.158,.058,.052,INK)
    _b(9.580,.966,1.506,.105,.009,.013,'797F72')
    _face(9.580,.903,1.375,.193,.138,Y,'print_help')
    _b(9.582,.912,1.196,.180,.061,.105,'231E21')
    _b(9.582,.945,1.226,.127,.064,.019,'light:93E2B2')
    _b(9.586,.923,.831,.228,.062,.330,'9E9B86')
    _face(9.586,.958,1.094,.159,.069,Y,'lcd_paynum')
    for sx in (-1,1):
        for h in (.924,1.052):
            tube((9.586+sx*.092,.953,h),(9.586+sx*.092,.962,h),
                 .008,'light:88FB75',8,caps=(False,True))
    for i in range(3):
        for j in range(4):
            x,z=9.644-.058*i,1.013-.050*j
            _b(x,.965,z,.044,.038,.039,
               'D9CFBB' if j!=3 else ('B65030','CAB79E','277A86')[i])
            art(x,.985,z+.0195,.040,.035,'card_panel_north_keys',j*3+i,3,4,
                inset=(.046,.045))
    _b(9.581,.953,.737,.211,.135,.073,'ABA48E')
    _b(9.581,.920,.205,.124,.054,.113,'382F2A')
    _b(10.205,.913,.209,.525,.031,.113,'272226')
    _face(10.205,.932,.265,.246,.056,Y,'print_pickup')
    for j in range(8):
        _b(10.217,.906,.116+.009*j,.465,.014,.004,'614F42')
    _round(8.998,.537,.015,.366,.428,.790,.064,'metal:918B81')
    _round(8.998,.537,.800,.384,.445,.041,.064,INK)
    _b(8.998,.537,0,.307,.367,.018,'222026')
    room.block(8.803,.302,9.199,.770)
    room.block(9.421,.166,10.765,1.031)
    room.zone('vending.near',16)
    # Opening-season machine. Track numbers, shared wider pastry slots,
    # the sandwiches and the three narrow bottom-row packets at the right:
    # https://www.kurashi-tabi.com/entry/north-lounge
    # https://tatsuyayabuuchi.com/?p=10838
    # https://blog.ruikorea.com/kixlounge/
    # Shelf depth, folds and foil graphics are illustrative. The trays
    # and every product are distinct from the fixed retail glass.
    for j,stock in enumerate(((16,17,16,18,18,19,17,17,16),
                              (3,3,3,4,4,4,5,5,5),
                              (12,12,13,14,15,15),
                              (7,9,11,6,10),(8,7,9,10,8),
                              (0,0,0,0,1,1,2,2,2))):
        z=.387+j*.222
        _b(10.206,.828,z,.875,.091,.020,'E1E1D2')
        art(10.206,.875,z+.010,.868,.019,'card_print_north_slots',j,1,6,
            inset=(.001,.033))
        for i,t in enumerate(stock):
            if len(stock)==6:
                u,v=(0,1,2,4,6,8,10)[i:i+2]
                u,v=u/10,v/10
            else:
                u,v=i/len(stock),(i+1)/len(stock)
            left=10.6395-.867*u
            span=.867*(v-u)
            x=left-span*.5
            # Six shelves interleave single- and double-width bays. Even
            # the narrow ones hold their own bent retaining wire and stop.
            _packet(x,z+.020,t,span*.875,((i*5+j*7)%11)*.0013)
            _b(x,.863,z+.020,.034,.016,.031,'DBDBCF')
            ring=[]
            for k in range(13):
                a=-pi*.5+k*pi/6
                ring.append(tuple((x+r*cos(a),.870,z+.057+r*sin(a))
                                  for r in (.032,.028)))
            for (a,b),(u,v) in zip(ring,ring[1:]):
                quad(b,v,u,a,STEEL)
            # Thin blade behind the glass, between products.
            quad((left,.785,z+.020),(left,.858,z+.020),
                 (left,.858,z+.102),(left,.785,z+.136),'DEDED5')


def _packet(x,z,t,w,dz):
    """A tapered bag, darker side gussets and a single sealed top."""
    rice=t<3
    height=(.146 if rice else .141 if t<6 else .115 if t<16 else .15)+dz
    l=w*.5
    r=l*(.21 if rice else .77 if t<6 else .926)
    color=('403E38' if rice else 'E4D9AC' if t<6 else 'AF7850' if t<12 else '665043')
    a,b,c,d=((x+l,.854,z),(x-l,.854,z),(x-r,.854,z+height),(x+r,.854,z+height))
    p,q,u,v=((x+l,.788,z),(x-l,.788,z),(x-r,.823,z+height),(x+r,.823,z+height))
    # The face itself bears the wrapping, no detached floating labels.
    i,j=t%4,t//4
    kit.cur.uv[len(kit.cur.f)]=[((i+k)/4,1-(j+h)/5)
                                 for k,h in ((.024,.98),(.976,.98),(.976,.02),(.024,.02))]
    quad(a,b,c,d,'sign:card_print_north_wrapping')
    quad(b,q,u,c,color)
    quad(p,a,d,v,color)
    quad(d,c,u,v,'DCD5BD')
    quad(q,p,v,u,color)


def _hall_seats(room):
    room.zone('glazed')
    # Short partition, just round the corner from the FamilyMart machine.
    a=atan2(.425,3.72)
    x,y=12.015,5.269
    _row(room,x,y,.94,4,'pearl',a,'pair')
    u,v=x+cos(a)*1.880,y+sin(a)*1.880
    _b(u+.053*sin(a),v-.053*cos(a),0,3.780,.104,1.272,'CDC6BD',a)
    _b(u+.053*sin(a),v-.053*cos(a),1.271,3.777,.111,.036,PEARL,a)
    room.strip(x-.009,y,3.780,-.116,0,a)
    # The glazed linear bench faces the apron. Its reverse is the bar's
    # granite newspaper top, below the little gold cylindrical pendants.
    a=atan2(.505,6.55)
    x,y=17.198,5.600
    length=7*.938
    _row(room,x,y,.938,7,'pearl',a)
    def p(u,v):
        return (x+cos(a)*u-sin(a)*v,y+sin(a)*u+cos(a)*v)
    for t,w,z,h,m in ((-.074,.142,0,1.246,'D1CBC5'),(-.071,.168,1.245,.038,PEARL),
                      (-.286,.377,0,.886,'524139'),(-.298,.439,.886,.037,'514943'),
                      (-.074,.033,1.278,.025,STEEL),(-.074,.033,2.416,.034,STEEL)):
        _b(*p(length/2,t),z,length,w,h,m,a,top=z+h<H)
    for i in range(4):
        u,v=i*length/4,(i+1)*length/4
        q,r=p(u+.002,-.074),p(v-.002,-.074)
        quad((*q,1.303),(*r,1.303),(*r,2.416),(*q,2.416),GLASS)
        if i:_b(*p(u,-.074),1.303,.006,.010,1.113,'metal:B0ADA2',a)
    for i in (0,length):
        _b(*p(i,-.064),0,.056,.163,H,PEARL,a,top=False)
    room.strip(x-.035,y-.003,length+.072,-.531,.029,a)
    # A low-contrast, tactile row of periodicals, rather than stand-up cards.
    for i in range(12):
        u=.471+i*.411
        b=a+(.012 if i%3==0 else -.004)
        xx,yy=p(u,-.319)
        h=(.024,.011,.016,.033)[i%4]
        _b(xx,yy,.923,.267,.333,h,'D9CEB5',b)
        _paper(xx,yy,.924+h,.266,.332,'news'+str(i%4),b)
    xx,yy=p(5.935,-.286)
    _b(xx,yy,.923,.237,.107,.031,OAK,a)
    _b(xx,yy,.954,.213,.009,.279,'BDAE98',a)
    _face(xx+.006*sin(a),yy-.006*cos(a),1.093,.204,.272,
          (sin(a),-cos(a)),'print_menu')
    # L-shaped high partition between the entry, the book room and the
    # five round tables. Distinct leather and carpet colours in this bay.
    room.zone('commons')
    _wall(24.962,5.399,32.712,5.524,'wall:E3DED8')
    _wall(32.712,5.448,32.873,5.747,'wall:97694F')
    _wall(32.873,5.602,35.847,5.728,'wall:B07C50')
    room.block(24.955,5.393,32.72,5.533)
    room.block(32.704,5.437,32.880,5.756)
    room.block(32.860,5.595,35.855,5.731)
    _row(room,24.973,5.528,.858,4,'cocoa')
    _row(room,28.405,5.528,.858,5,'cocoa',front='pair')
    _wall(35.776,5.730,35.849,9.476,'wall:B58359')
    for i in range(3):
        y=6.24+i*.701
        room.prop('east_end',35.410,y,lambda:_armchair('403A3C'),pi/2)
    room.block(35.076,5.895,35.850,8.000)
    room.block(35.770,5.727,35.857,9.478)
    for i in (-1,1):
        room.prop('chair.cafe',34.00+i*.493,6.117,lambda:_side_chair('cafe'),i*pi/2)
    room.prop('round',34.00,6.117,lambda:_table(.510))
    room.block(33.195,5.838,34.804,6.378)
    room.seats+=5
    _placard(30.696,5.378,1.525,1.022,.594,NY,'panel_plan')
    room.block(30.177,5.366,31.219,5.411)


def _door(x,y,w,key):
    # Door opens towards the lounge. Raised frame, brushed strike plate
    # and pull occupy the real 70 mm in front of the wall in the footprint.
    _b(x,y,.011,w,.027,2.073,'383030')
    _b(x,y+.020,.016,w-.048,.016,2.040,'845F4E' if key else '81736B')
    for dx in (-1,1):
        _b(x+dx*(w/2-.006),y+.016,.000,.024,.051,2.090,'metal:6B5F54')
    _b(x,y+.023,2.072,w+.012,.040,.024,'metal:756A63')
    _b(x+w*.365,y+.034,.905,.051,.021,.198,STEEL)
    _b(x+w*.365,y+.067,.965,.022,.071,.019,STEEL)
    _b(x+w*.365-.051,y+.099,.965,.119,.020,.020,STEEL)
    _b(x,y+.029,.021,w-.055,.011,.093,'metal:756A63')
    if key:_placard(x,y+.051,1.531,.179,.222,Y,'panel_'+key)


def _services(room):
    room.zone('service')
    # North side of the lavatories is splayed on the on-site plan.
    # Successive panels share the same plane. Seal the non-public volume.
    a=atan2(.863,4.30)
    _b(11.992,2.250,0,.158,4.406,H,'wall:E7E1DA',a,top=False)
    for i in range(12):
        room.block(12.329-.07192*(i+1),.100+i*4.30/12,12.56,.100+(i+1)*4.30/12)
    _wall(11.54,4.295,14.176,5.063,WHITE)
    _wall(11.928,5.063,14.176,5.152,WHITE)
    _wall(12.391,.10,14.176,4.295,WHITE)
    _wall(14.176,.100,16.439,2.328,WHITE)
    _wall(16.439,.100,17.379,3.594,WHITE)
    _wall(17.379,.100,17.573,4.246,WHITE)
    _b(11.723,4.895,0,.437,.591,H,WHITE,.268,top=False)
    room.block(11.422,4.278,11.984,5.130)
    room.block(11.427,5.071,12.100,5.247)
    room.block(12.382,.094,14.185,4.405)
    room.block(11.945,4.399,14.178,5.157)
    room.block(14.170,.09,16.445,2.454)
    room.block(16.431,.09,17.385,3.725)
    room.block(17.37,.09,17.584,4.253)
    _door(15.319,2.336,1.207,'access')
    _door(16.895,3.602,.867,'women')
    # Men's room, on the side of the little lobby. Build and yaw the
    # complete door with its matching inset frame rather than flip text.
    room.prop('gents',14.184,3.393,lambda:_door(0,0,.964,'men'),-pi/2)
    room.block(14.170,2.888,14.306,3.890)
    _placard(14.200,4.534,1.524,.453,.303,X,'panel_restroom')
    room.block(14.17,4.298,14.208,4.770)
    _b(17.084,4.129,1.982,.596,.039,.269,'332D2E')
    _face(17.084,4.152,2.118,.556,.246,Y,'panel_restroom')
    _face(17.084,4.106,2.118,.556,.246,NY,'panel_restroom')
    # A capped service spine. Two overlapping returns screen any space
    # behind the self-serve counter without creating inaccessible walk cells.
    _wall(17.551,.10,25.127,3.159,'wall:A9A199')
    _wall(17.558,3.135,19.41,3.315,'wall:B6ACA4')
    _wall(20.300,3.135,24.029,3.314,'wall:B6ACA4')
    _wall(24.92,3.135,25.125,3.915,'wall:B6ACA4')
    room.block(17.545,.09,25.131,3.177)
    for x,w in ((19.855,.844),(24.475,.85)):
        _door(x,3.172,w,'')
        room.block(x-.447,3.144,x+.447,3.301)
        for s in (-1,1):
            _b(x+s*.477,3.575,0,.065,.836,H,'wall:8F8985',top=False)
            room.block(x+s*.477-.038,3.105,x+s*.477+.038,4.005)


def _clock(room,y,hour,city):
    # Open dial, no numerals, mounted against the timber. Same 14:22 JST
    # as the host terminal snapshot, with August daylight time in Paris.
    x,z=25.254,1.796
    for i in range(24):
        a=i*pi/12
        b=(i+1)*pi/12
        tube((x,y+.162*cos(a),z+.162*sin(a)),
             (x,y+.162*cos(b),z+.162*sin(b)),.0047,STEEL,6)
    tube((x-.038,y,z),(x+.018,y,z),.050,'metal:9C886E',16)
    for i,(k,d) in enumerate((((hour+22/60)/12,.094),(22/60,.143))):
        a=2*pi*k
        u=x+.020+i*.010
        beam((u,y-.026*sin(a),z-.026*cos(a)),(u,y+d*sin(a),z+d*cos(a)),
             .008,.012 if i==0 else .007,'metal:D7CDC2')
    tube((x+.019,y,z),(x+.036,y,z),.012,'metal:E0CBAE',8)
    _placard(x-.015,y,1.530,.413,.067,X,'panel_'+city,'4C3730')
    room.block(25.183,y-.222,25.303,y+.222)


def _study(room):
    room.zone('study')
    # Floor-guide block to the left of reception. The first-party inset
    # and the close-up at nrtlog agree on open dials over the amber seats.
    _wall(25.114,.093,25.220,4.160,'4F382F')
    _wall(30.844,.097,31.002,4.162,'4F382F')
    _wall(25.217,.103,30.848,.185,'51392D')
    for x1,x2 in ((25.135,27.405),(28.787,30.996)):
        _wall(x1,4.062,x2,4.172,'523A31')
        room.block(x1-.008,4.048,x2+.007,4.184)
    room.block(25.109,.090,25.24,4.170)
    room.block(30.823,.093,31.017,4.170)
    room.block(25.209,.094,30.859,.199)
    for z in (.152,.591,1.031,1.471,1.989,2.383):
        for x in (25.225,30.839):
            _b(x,2.118,z,.014,3.858,.022,'725143')
        _b(28.02,.190,z,5.60,.016,.022,'765949')
    for i,(hour,city) in enumerate(((14,'osaka'),(13,'hongkong'),(7,'paris'),(19,'honolulu'))):
        _clock(room,1.01+i*.692,hour,city)
    # Broad, recessed bookcase with two glazed-height rows and narrow
    # end frames. Printed spines share the four periodical covers.
    _wall(26.30,.196,29.83,.239,'33241F',.862,1.828)
    for z in (.852,1.324,1.806):
        _b(28.065,.314,z,3.551,.237,.029,'85624A')
        if z>.90:_b(28.065,.399,z-.012,3.485,.018,.012,GLOW)
    for i in range(5):
        _b(26.313+i*.876,.316,.868,.032,.229,.956,WALNUT)
    for j in range(2):
        for i in range(4):
            x0=26.355+i*.876
            z=(.881,1.353)[j]
            for k in range(8):
                h=.214+((k*3+i+j*3)%7)*.015
                _b(x0+.016+k*.037,.319,z,.033,.153,h,
                   ('CDBDA6','836452','5A534F','E1D7BC','7E4235','496360')[(k+i+j)%6])
            _b(x0+.54,.304,z,.223,.068,.285,'CEBA92')
            _face(x0+.54,.341,z+.141,.216,.278,Y,'print_news'+str((i+j*2)%4))
    room.block(26.283,.103,29.852,.445)
    # Club chairs on either wall, six upholstered seats back-to-back
    # inside the chamfered central screen. Open aisles on all four sides.
    for i in range(3):
        y=.800+i*.933
        for s in (-1,1):
            x=28.030+s*2.424
            room.prop('study.arm',x,y-.083*s,lambda:_armchair('CD9348',True),s*pi/2)
            room.prop('study.pod',28.03+s*.397,y+.170,lambda:_armchair('346567'),-s*pi/2)
        room.seats+=4
    room.block(25.210,.167,25.944,3.241)
    room.block(30.116,.167,30.847,3.282)
    _b(28.030,1.900,0,.109,2.746,1.249,'74513B')
    for j in range(4):
        y=.501+j*.932
        # Folded ends lose the top two corners, as in the operator view.
        _b(28.03,y,0,1.552,.059,1.046,WALNUT)
        for h in (-.029,.029):
            pts=[(28.03+u,y+h,v) for u,v in
                 ((-.776,1.046),(.776,1.046),(.628,1.251),(-.628,1.251))]
            quad(*(pts if h<0 else pts[::-1]),'684835')
        for u in (-1,1):
            beam((28.030+u*.776,y,1.046),(28.030+u*.628,y,1.251),.059,.011,WALNUT)
        _b(28.030,y,1.247,1.262,.061,.011,WALNUT)
    room.block(27.243,.452,28.817,3.337)
    _placard(30.816,3.678,1.553,.213,.22,NX,'panel_wifi')
    room.block(30.808,3.550,30.855,3.798)
    _b(28.049,2.100,2.401,5.59,3.971,.049,'615149',top=False)


def _reception_shell(z,h,cut,mat):
    """Continuous L-shaped front, with a quarter-round on the visitor side.
    The inside elbow sees all of the outline so both caps are triangle fans."""
    r=.140-cut
    p=[(32.956+cut,1.799+cut),(32.956+cut,.267+cut),(33.552-cut,.267+cut)]
    for i in range(11):
        a=i*pi/20
        p.append((33.412+r*cos(a),2.247+r*sin(a)))
    for i in range(6):
        a=pi/2+i*pi/10
        p.append((31.665+cut+.053*cos(a),2.334-cut+.053*sin(a)))
    p.append((31.612+cut,1.799+cut))
    n=len(p)
    pts=[(x,y,zz) for zz in (z,z+h) for x,y in p]
    faces=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    for i in range(1,n-1):
        if z>0:faces.append((0,i+1,i))
        faces.append((n,i+n,i+1+n))
    kit.cur.add(pts,faces,mat)


def _welcome(room):
    """The wide south-end opening has a separate check-in to its left.
    The telephone booth and posted floor guide are to the right."""
    room.zone('entry')
    _wall(31.004,.097,34.864,.166,'44312C')
    _wall(31.002,.166,31.073,2.398,'3B3433')
    room.block(30.99,.090,31.09,2.408)
    room.block(31.00,.092,35.861,.199)
    for i in range(5):_b(32.949,.174,.322+.432*i,3.827,.022,.018,'795947')
    # Entry photographs place the reader against the black ventilation
    # grille, across the aisle from arrivals. A brown wall is to its left.
    # The front of the desk faces +X. Its shorter return faces +Y.
    for z,t,cut,m in ((0,.058,.061,'6A5041'),(.058,.083,.058,GLOW),
                      (.141,.903,0,'E5DECD'),(1.044,.047,-.007,'F4F0E6')):
        _reception_shell(z,t,cut,m)
    _b(33.247,1.270,1.091,.406,1.702,.009,'776754')
    _b(32.776,1.789,0,.483,.682,.840,'857669')
    _b(31.166,1.292,1.423,.195,1.911,.606,'302B2C')
    _b(31.166,.304,0,.195,.27,H,INK,top=False)
    for i in range(35):
        _b(31.119,.444+i*.054,.195,.030,.015,1.227,'9A9284')
    for i in range(33):
        _b(31.143,1.363,.215+i*.036,.024,1.870,.009,'C4B5A3')
    _b(31.225,1.333,1.405,.035,1.837,.018,GLOW)
    for i in range(12):
        _b(31.148,1.346,2.044+i*.035,.086,2.019,.009,'928477')
    room.prop('buds',33.230,.625,_flower_box,-pi/2,z=1.100,far=26)
    _b(33.794,.477,.581,.429,.427,.046,'815537')
    for i in (-1,1):
        for j in (-1,1):
            _b(33.794+.187*i,.477+.185*j,0,.036,.035,.581,'55382D')
    _placard(33.823,.184,1.524,.195,.208,Y,'panel_wifi')
    room.block(31.073,.161,33.567,2.398)
    room.block(33.543,.235,34.021,.705)
    # Worktop, reader with a small LCD, print terminal, tablet and notice.
    _b(32.809,1.272,.840,.422,1.260,.091,'594843')
    _round(32.704,1.190,.931,.251,.313,.205,.018,'464144')
    _b(32.696,1.191,1.136,.138,.235,.014,INK)
    _b(32.688,1.203,1.151,.092,.189,.006,'E0DCCA')
    _round(33.249,1.815,1.099,.155,.263,.066,.017,'28282C')
    _b(33.232,1.815,1.155,.069,.205,.111,'393C40')
    _face(33.270,1.815,1.214,.141,.061,X,'lcd_pos')
    _b(33.187,1.997,1.100,.151,.208,.022,'514947')
    _b(33.161,1.997,1.12,.035,.026,.120,INK)
    _round(33.162,1.997,1.166,.029,.230,.164,.013,'565255',.005)
    _b(33.419,.949,1.1,.067,.201,.012,STEEL)
    _b(33.432,.949,1.11,.010,.192,.246,'453D3A')
    _face(33.440,.949,1.233,.181,.235,X,'print_notice')
    _door(35.285,.209,.912,'')
    room.block(34.803,.094,35.792,.328)
    _placard(35.288,.212,2.298,.386,.143,Y,'lit_exit')
    # Closed, smoked telephone booth at the right of reception. The
    # directory fixes its position. The frame and handset are inferred.
    _wall(33.636,4.092,34.764,5.599,'wall:4F4644',0,2.261)
    _wall(34.762,4.416,35.856,5.601,'wall:8B6D59')
    _wall(32.712,4.927,33.636,5.448,'wall:86614E')
    _wall(32.873,5.448,33.636,5.602,'wall:86614E')
    _wall(33.725,4.029,34.671,4.092,'322D2E',.012,2.153)
    _wall(33.778,4.015,34.615,4.032,'51504D',.111,1.993)
    _wall(33.778,4.000,34.615,4.011,'glass:ABC2B3',.112,1.990)
    _placard(34.165,3.985,1.548,.271,.354,NY,'panel_tel')
    _b(34.567,3.973,.764,.024,.029,.535,STEEL)
    for z in (.798,1.258):_b(34.567,3.999,z,.022,.059,.020,STEEL)
    room.block(33.630,3.950,34.771,5.604)
    room.block(34.752,4.409,35.861,5.604)
    room.block(32.704,4.922,33.645,5.604)


def _lighting(room):
    room.zone('downlights',74,lights=True)
    # Small down-facing apertures and cove returns. Keep the glass column
    # accents and the counter lamps separate from the baked ceiling budget.
    for xs,ys,h in (
            ((.72,2.31,4.01),(5.27,7.72),2.444),
            ((5.31,7.40),(5.11,),2.444),
            ((7.68,10.80),(1.36,3.565),2.444),
            ((9.96,12.72,15.12,17.97,20.82,23.66,26.39,29.26,32.06,34.91),
             (6.42,8.174),2.444),
            ((15.44,17.93,20.38,22.97,25.55,28.08,30.60,33.26,35.10),(4.68,),2.444),
            ((25.85,27.87,30.28),(.673,3.521),2.396),
            ((31.43,33.33,35.15),(1.31,2.979),2.444),
            ((15.63,),(3.24,),2.444)):
        for x in xs:
            for y in ys:
                _cyl(x,y,h-.019,.073,.025,'metal:827468',10)
                _cyl(x,y,h-.024,.056,.006,SOFT,10)
    for x,w in ((18.485,1.714),(22.132,3.625)):
        _b(x,3.981,2.255,w,.054,.017,'light:FFE3AF')
    _b(31.213,1.294,2.419,.060,2.185,.031,'light:FFE3AF',top=False)
    _b(9.644,.585,2.408,4.743,.053,.027,'light:FFEBCA')
    room.zone('ceiling',52)
    _b(9.644,.402,2.435,4.744,.441,.015,'wall:CCA784',top=False)
    # Green sign in the window aisle, over the turn towards the entrance.
    _b(25.410,7.535,2.206,.058,.302,.244,'wall:F7F6EE',top=False)
    _face(25.378,7.535,2.318,.265,.177,NX,'lit_right')
    _face(25.442,7.535,2.318,.265,.177,X,'lit_exit')
    for x in (10.14,14.73,19.34,23.92,28.50,33.11):
        for y in (6.973,7.026,7.079):
            _b(x,y,2.439,2.417,.025,.011,'645C59',top=False)
        _cyl(x-.33,7.588,2.44,.096,.010,'BFBAB1',16)
    for x in (8.61,13.31,18.01,22.71,27.41,32.11):
        l,r=max(7.86,x-2.347),x+2.347
        _b((l+r)/2,7.920,2.437,r-l,.038,.013,'615B5B',top=False)
    for x in (17.733,18.991,20.249,21.507,22.765,23.478):
        y=5.009+(x-17.733)*.076
        _cyl(x,y,2.17,.005,.280,'metal:6C6258',6)
        _cyl(x,y,2.063,.029,.118,'metal:BDAD95',10)
        _cyl(x,y,1.993,.025,.073,'light:FFCE75',10)
        _cyl(x,y,1.992,.03,.071,'glass:F5E0AA',10)


def _lathe(x,y,profile,mat,n=12):
    pts=[(x+r*cos(j*2*pi/n),y+r*sin(j*2*pi/n),z) for r,z in profile for j in range(n)]
    faces=[]
    for i in range(0,len(pts)-n,n):
        for j in range(n):
            u=i+j
            v=i+(j+1)%n
            faces.append((u,v,v+n,u+n))
    kit.cur.add(pts,faces,mat,len(faces))


def _dispenser(kind):
    # Open cup well, separate nozzle and a stainless grate in the drip tray.
    coffee=kind=='coffee'
    _round(0,-.113,.021,.318,.283,.598,.022,'28262B')
    _round(0,-.017,0,.329,.479,.036,.016,'302F34')
    _b(0,.104,.035,.260,.214,.011,STEEL)
    for i in range(10):
        _b((i-4.5)*.024,.100,.046,.007,.196,.003,'535258')
    for s in (-1,1):
        _b(s*.148,.089,.044,.026,.138,.258,'302E33')
        if coffee:
            _b(s*.144,.159,.087,.009,.005,.206,'light:4089FF')
            _b(s*.167,.104,.266,.008,.137,.236,'light:4366FF')
    _b(0,.086,.247,.099,.083,.039,STEEL)
    _cyl(0,.088,.224,.018,.026,INK,8)
    if coffee:
        _round(0,.092,.279,.345,.196,.255,.017,'232126')
        _b(0,.190,.312,.303,.017,.199,'121821')
        _face(0,.202,.412,.283,.176,Y,'lcd_coffee')
        for s in (-1,1):
            _b(.077*s,-.125,.619,.134,.204,.089,'4C3F39')
            _b(.077*s,-.125,.708,.142,.208,.012,INK)
        _b(0,.024,.553,.298,.011,.082,'37333A')
        _face(0,.032,.594,.286,.075,Y,'print_blend')
    else:
        _round(0,.095,.269,.303,.181,.403,.032,'2C292F')
        _round(0,.190,.354,.213,.038,.270,.016,'141418',.007)
        _face(0,.212,.490,.165,.226,Y,'lcd_'+kind)
        for x in ((-.052,.052) if kind=='soup' else (0,)):
            tube((x,.186,.314),(x,.205,.314),.023,STEEL,10)
            tube((x,.205,.314),(x,.209,.314),.020,'29574D',10)
            _b(x,.210,.308,.009,.002,.013,'E2D1B4')


def _soft_cups():
    _b(0,0,0,.132,.317,.501,'302E32')
    for i in range(3):
        h=.093+.153*i
        tube((0,.149,h),(0,.180,h),.058,'161415',12)
        tube((0,.175,h),(0,.230,h),.041,'E0BC80',12)
        tube((0,.230,h),(0,.240,h),.037,'F0DBB5',12)
        for j in range(3):
            tube((0,.180+j*.011,h),(0,.183+j*.011,h),.045,'FFF0D8',12)


def _coffee_station(room):
    for kind,x in (('soup',23.724),('coffee',23.171),('coffee',22.781),
                   ('soda',21.544),('soda',21.120)):
        room.prop('tap.'+kind,x,3.781,lambda:_dispenser(kind),z=.894,far=29)
    room.prop('cups',23.436,3.763,_soft_cups,z=.894,far=24)
    # Shared hood and the two columns of nested paper cups in rui8.
    _b(21.336,3.741,1.566,.813,.530,.139,'metal:756E69')
    for x in (21.332,21.738):
        _b(x,3.836,.894,.058,.129,.505,INK)
        for i in range(3):
            h=1.002+i*.143
            tube((x,3.892,h),(x,3.982,h-.018),.034,'DAA95D',10)
            tube((x,3.976,h-.016),(x,3.985,h-.018),.037,'FFF3DC',10)
    # Ice dispenser followed by a paper-cup caddy and two-tier tea rack.
    _round(21.970,3.652,.925,.363,.558,.622,.021,'36353A')
    _b(21.970,3.795,.894,.348,.434,.039,'1C1B1E')
    _b(21.970,3.945,1.189,.298,.043,.342,'26272A')
    _b(21.970,3.960,1.177,.068,.043,.026,'88878C')
    _face(21.970,3.970,1.278,.098,.088,Y,'panel_ice')
    _b(22.264,3.627,.894,.201,.263,.522,'2B2830')
    for i in range(4):
        _b(22.264,3.825,.914+i*.123,.201,.147,.018,'343238')
        _b(22.264,3.814,.932+i*.123,.181,.127,.065,
           ('E6E1D5','AE8567','499990','EEE6CF')[i])
    for s in (-1,1):
        x=22.264+s*.050
        _lathe(x,3.664,[(.030,1.416),(.045,1.590),(.042,1.590),(.030,1.558)],'D6AE68')
        for i in range(6):
            _cyl(x,3.664,1.530+i*.012,.045,.003,'FCE8C1')
    for j in range(2):
        _b(22.488,3.885-j*.139,.894,.224,.133,.028+.132*j,'8C8274')
        for i in range(2):
            x=22.433+i*.110
            y=3.877-j*.139
            z=.922+.132*j
            _cyl(x,y,z,.046,.113,'976F56')
            _cyl(x,y,z,.050,.116,'glass:DDDED7')
            _cyl(x,y,z+.116,.050,.007,STEEL)
            _b(x,y+.054,z-.017,.10,.014,.042,
               ('485F4C','BD8247','BAA63C','77598C')[j*2+i])
    # Two illuminated cooler compartments behind a separate glass door.
    _wall(20.361,3.331,20.903,3.559,'BEB8AC',.061,2.017)
    _b(20.632,3.687,0,.500,.578,.072,'423A34')
    _b(20.632,3.703,1.847,.527,.634,.213,'metal:9B958D')
    for x in (20.386,20.875):
        _b(x,3.780,.081,.046,.503,1.789,STEEL)
        _b(x+(.029 if x<20.4 else -.029),3.940,.121,.011,.013,1.662,'light:EFFFF6')
    for z in (.080,.912):
        _b(20.632,3.735,z,.498,.536,.048,'D4CEC4')
        _b(20.632,3.989,z+.059,.438,.005,.760,'glass:DAF0F0')
        _b(20.857,4.043,z+.328,.016,.022,.244,'524C48')
        for h in (.344,.554):
            _b(20.857,4.021,z+h,.016,.066,.016,STEEL)
        for h in (.15,.444,.807):_b(20.630,3.774,z+h,.462,.397,.015,'F2F1E7')
    for i,m in enumerate(('566D3E','EFE5D0','AB4137')):
        x=20.482+i*.149
        _cyl(x,3.803,1.077,.064,.137,m)
        _cyl(x,3.803,1.077,.067,.218,'glass:E5E2DC')
        _cyl(x,3.803,1.295,.069,.014,'ECDCC5')
        _b(x+.066,3.814,1.192,.017,.038,.104,'E2DCCB')
    room.block(20.354,3.205,20.922,4.067)


def _soda_station(room):
    # Giffard French soda station as photographed in May/July, with two
    # tiers of three syrup pumps, ice bucket and short stemless glasses.
    _b(18.488,3.677,.894,1.536,.571,.009,STEEL)
    _b(18.477,3.341,1.038,.594,.053,.732,INK)
    _face(18.477,3.371,1.405,.566,.709,Y,'print_summer')
    _b(18.978,3.548,.903,.422,.173,.131,'27262A')
    _b(18.978,3.746,.903,.422,.182,.044,'27262A')
    for j in range(2):
        z=1.034-j*.087
        y=3.548+j*.198
        for i in range(3):
            x=18.845+i*.133
            col=('DB8E2F','85353A','A2B851','4352A0','EACC80','92AA68')[3*j+i]
            _cyl(x,y,z,.048,.237,col,12)
            _lathe(x,y,[(.053,z),(.053,z+.214),(.025,z+.260),(.024,z+.302)],
                   'glass:FFF5DC',12)
            _cyl(x,y,z+.024,.055,.139,'E7E3D4')
            _cyl(x,y,z+.033,.056,.018,col)
            k=5-j*3-i
            _face(x,y+.057,z+.093,.071,.122,Y,'print_syrup'+str(k))
            v=3.846+j*.046
            h=.993-j*.058
            _b(x,v,.903,.106,.014,h-.871,INK)
            _face(x,v+.009,h,.099,.061,Y,'print_flavor'+str(k))
            _cyl(x,y,z+.269,.027,.044,'292530')
            _cyl(x,y,z+.310,.017,.050,PEARL)
            _b(x,y+.028,z+.349,.036,.091,.015,PEARL)
            _b(x,y+.066,z+.339,.016,.013,.012,PEARL)
    _cyl(18.607,3.706,.903,.110,.210,'2E2B2D',20)
    _cyl(18.607,3.706,1.101,.112,.018,GILT,20)
    _cyl(18.607,3.706,1.118,.021,.018,GILT)
    _b(18.594,3.910,.903,.265,.085,.011,STEEL)
    for y in (3.901,3.923):
        _b(18.599,y,.915,.227,.007,.006,'metal:C9C9C1')
    for j in range(2):
        y=3.848-.246*j
        z=.903+.123*j
        if j:_b(18.094,y,.903,.629,.229,.123,'342D2D')
        _round(18.094,y,z,.619,.232,.027,.033,'29272A',.006)
        _b(18.094,y,z+.027,.572,.196,.004,'B5AA90')
        for k in range(2):
            for i in range(5):
                room.prop('tumbler',17.892+i*.101,y+(k-.5)*.096,
                          lambda:_lathe(0,0,[(.025,0),(.043,.026),(.042,.061),
                                             (.033,.108),(.031,.108)],'glass:EAF4F6',10),
                          z=z+.031,far=14)


def _drinks(room):
    room.zone('counter')
    for x,w in ((18.488,1.71),(22.433,3.021)):
        _b(x,3.641,.000,w-.047,.612,.129,'282626')
        _b(x,3.662,.121,w,.720,.735,'3C3231')
        _b(x,3.673,.855,w+.012,.759,.039,'463C39')
        room.block(x-w/2-.017,3.127,x+w/2+.017,4.065)
        n=round(w/.504)
        for j in range(n):
            u=x-w/2+w*(j+.5)/n
            _b(u,4.027,.145,w/n-.007,.015,.696,'423634')
            if j<2:
                _b(u,4.037,.222,w/n-.051,.012,.198,INK)
                for k in range(8):
                    _b(u,4.046,.226+k*.024,w/n-.052,.012,.008,STEEL)
            else:
                _b(u+.151,4.042,.769,.089,.026,.013,STEEL)
    for x,w in ((18.488,1.71),(22.152,3.576)):
        _b(x,3.684,2.272,w+.069,.844,.178,'wall:CDC1B3',top=False)
    _coffee_station(room)
    _soda_station(room)


def build(x0,y0,z0):
    """The host supplies the continuous floor, facade and outer walk bounds."""
    room=_Room(x0,y0,z0)
    _window(room)
    _dining(room)
    _vending(room)
    _hall_seats(room)
    _services(room)
    _study(room)
    _welcome(room)
    _drinks(room)
    _lighting(room)
    assert room.seats==105,room.seats
    kit.spot('cardNorth','3F · NORTH LOUNGE',x0+11.213,y0+7.55,z0,91,-9)
