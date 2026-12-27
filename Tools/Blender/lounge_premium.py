"""KIX Lounge Premium, T1 international, 3F. World axes in metres.

Official area, hours, 143 places and equipment inventory:
https://www.kansai-airport.or.jp/en/service/business/kixlounge
Access from the central escalators:
https://www.jal.co.jp/jp/ja/inter/service/lounge/kix/
Kansai Airports completion report, slide 32, Premium on the south side:
https://kar.or.jp/review/seminar/関西国際空港t1-リノベーション完成報告/
Installed directory (IMG_5616-30), shower corridor and quiet rooms:
https://rtwtabizuki.com/airportlounge/33077/
Independent May 2026 walk-through showing the entrance lettering, fans,
Oasis, Terrace, Nest, the three dining table types, buffet and copper bar:
https://milelion.com/2026/05/27/kix-lounge-premium-review-surprisingly-good-for-a-common-lounge/

The guide shows relative positions. 42.20 x 18.96 is an area-preserving
fit to the available structural bays, not a measured lease outline. Furniture
pitches and heights, services behind closed doors, finishes and menu selection
are interpretations. A private room features in the operator inventory but
has no clear public location on the photographed directory. Do not place
unverified furniture in the unlabelled areas. No photographic textures.
"""
from math import cos, sin, pi, hypot
from random import Random
import kit
from kit import quad, tri, tube, beam, sign
from retail import slab, turned, art
from airside import globe
from lounge_parts import (part as _r, cyl as _post, barrier as _block, flat as _plane,
                          lamp, instance, arc_box)

F = -4.80
X0, X1, Y0, Y1 = 8., 50.20, 75.50, 94.46
ENTRY = 80.18
TOP = 3.06
OAK = 'wall:CA9769'
MAPLE = 'wall:DCB184'
WALNUT = 'wall:58392D'
COFFEE = 'wall:493129'
BRONZE = 'metal:8C6D50'
DARK = 'metal:433630'
PEWTER = 'metal:AC9C8C'
ONYX = '272125'
SAND = 'wall:D7CABB'
CREAM = 'EADCC8'
LIMESTONE = 'wall:D7C9B6'
COVE = 'light:FFE6BD'
WARM = 'light:FFF2DA'
# Use the engine's transmitting paper finish for the linen lampshades.
# A downlight aperture has a much higher surface luminance than a shade.
LINEN = 'paper:E0EAF3'
SHADE = 'paper:E3DBC1'
GLASS = 'glass:BBD0D8'


def _batch(name, far=72):
    kit.batch('lounge.prem.'+name, far)


def _face(x,y,h,w,d,n,m):
    """A faceplate or line of trim, with no hidden walls or back cap."""
    a,b=n
    def p(i,j):return (x-i*b*w,y+i*a*w,F+h+j*d)
    quad(p(-.5,0),p(.5,0),p(.5,1),p(-.5,1),m)


def _solid(x,y,w,d,m,t=TOP):
    _r(x,y,0,w,d,t,m)
    _block(x,y,w,d)


def _pivot(start,x,y,a):
    c,s=cos(a),sin(a)
    for k in range(start,len(kit.cur.v)):
        u,v,h=kit.cur.v[k]
        kit.cur.v[k]=(x+c*u-s*v,y+s*u+c*v,h)


def _plate(x,y,h,w,d,n,idx):
    art(x,y,F+h,w,d,'lounge_panel_prem_rooms',idx,5,2,n,inset=(.013,.017))
    a,b=n
    _block(x-a*.005,y-b*.005,.012 if a else w,w if a else .012)


def _card(x,y,h,w,d,n,idx):
    a,b=n
    u,v,du=((0,0,1),(1,0,1),(2,0,2),(0,1,2),(2,1,1),(3,1,1))[idx]
    s=(u+.025)/4
    t=(u+du-.025)/4
    e=1-(v+.032)/2
    f=1-(v+.968)/2
    kit.cur.uv[len(kit.cur.f)]=[(s,f),(t,f),(t,e),(s,e)]
    def p(i,j):return x-b*w*i,y+a*w*i,F+h+d*j
    quad(p(-.5,-.5),p(.5,-.5),p(.5,.5),p(-.5,.5),'sign:lounge_print_prem_cards')


def _lcd(x,y,n):
    """A dark frame at the actual screen plane, with a shallow clear cover."""
    a,b=n
    _r(x-a*.044,y-b*.044,1.364,.008 if a else .954,.954 if a else .008,.438,DARK)
    _r(x,y,1.212,.084 if a else 1.338,1.338 if a else .084,.781,ONYX)
    sign((x+a*.044,y+b*.044,F+1.603),1.288,.724,n,'lounge_lcd_prem_dep')
    _r(x+a*.048,y+b*.048,1.237,.003 if a else 1.293,1.293 if a else .003,.731,GLASS)
    _block(x,y,.102 if a else 1.340,1.340 if a else .102)


def _stand(x,y,n,idx):
    """Small free-standing paper placards in front of the door and the Nest."""
    a,b=n
    w=.385
    h=.174
    _post(x,y,0,.151,.019,DARK,12)
    _post(x,y,.019,.013,.978,DARK,8)
    _r(x,y,.995,.017 if a else w,w if a else .017,h,'7F756A')
    _card(x+a*.010,y+b*.010,1.082,w-.007,h-.007,n,idx)
    _block(x,y,.311,.311)
    _block(x,y,.022 if a else w,w if a else .022)


def _socket(x,y,h,n):
    a,b=n
    _r(x,y,h,.016 if a else .132,.132 if a else .016,.046,DARK)
    for i in (-1,1):
        _face(x+a*.010-b*i*.031,y+b*.010+a*i*.031,h+.009,.041,.027,n,'18171C')


def _deck():
    kit.walk(X0,Y0,X1,Y1,F)
    # Partitioned top sheets meet the parent's uncapped structural floor.
    # No rug or inlay is a second opaque plane above a stone floor.
    patches=((9.07,78.68,12.07,81.68,'entry'),
             (20.52,79.895,23.04,80.845,'booth'),
             (20.52,81.225,23.04,82.175,'booth'),
             (23.22,80.90,45.78,87.80,'dining'),
             (13.20,89.62,21.60,Y1,'oasis'),
             (21.60,89.62,40.80,Y1,'terrace'),
             (40.80,89.62,X1,Y1,'nest'))
    xx=sorted({X0,X1,*[x for p in patches for x in (p[0],p[2])]})
    yy=sorted({Y0,Y1,*[y for p in patches for y in (p[1],p[3])]})
    _batch('floor.stone',102)
    for i,a in enumerate(xx[:-1]):
        for j,b in enumerate(yy[:-1]):
            if any(u<=a<r and v<=b<s for u,v,r,s,_ in patches):continue
            _plane(a,b,xx[i+1],yy[j+1],0,'floor:E7DCCC')
    _plane(*patches[0][:4],0,'floor:B9805A')
    kit.batch('lounge.floor.carpet.prem',102)
    rng=Random(327)
    for a,b,c,d,k in patches[1:]:
        if k!='dining':
            m={'booth':'B5A89A','oasis':'657F79','terrace':'466765','nest':'60726C'}[k]
            _plane(a,b,c,d,0,'floor:'+m)
        else:
            # The installed carpet squares form an irregular low-contrast
            # checker, with a few moss, nut and copper inserts.
            for i in range(37):
                for j in range(11):
                    s=(c-a)/37
                    t=(d-b)/11
                    tone=rng.choice(('948675','AB9A86','A59783','A59887','93897F',
                                     'A99A84','8B847A','9C9686','777A61','7A675B','78543C'))
                    _plane(a+i*s,b+j*t,a+(i+1)*s,b+(j+1)*t,0,'floor:'+tone)


def _ceiling():
    _batch('soffit',99)
    # Recess over the inset at the reception desk, flush oak and warm white
    # acoustic panels elsewhere. Openings match the cove geometry.
    for a,b,c,d,m in ((X0,Y0,23.22,78.68,'EAE0CF'),(X0,78.68,9.07,81.68,'EAE0CF'),
                      (12.07,78.68,23.22,81.68,'EAE0CF'),(X0,81.68,23.22,87.8,'EAE0CF'),
                      (X0,87.8,21.6,89.62,OAK),(X0,89.62,21.6,Y1,'E9DFD1'),
                      (23.22,Y0,X1,80.90,'F1E6D8'),(23.22,80.90,X1,87.8,OAK),
                      (21.6,87.8,X1,89.62,OAK),(21.6,89.62,X1,Y1,'wall:AD7D55')):
        _plane(a,b,c,d,TOP,m,up=False)
    _plane(9.07,78.68,12.07,81.68,TOP+.205,'F9F0DC',up=False)
    for s in (-1,1):
        _r(10.57,ENTRY+s*1.514,TOP-.012,3.055,.028,.218,'F3EADA')
        _r(10.57+1.514*s,ENTRY,TOP-.012,.028,3.,.218,'F3EADA')
        _r(10.57,ENTRY+s*1.487,TOP+.076,2.986,.027,.069,COVE)
        _r(10.57+1.487*s,ENTRY,TOP+.076,.027,2.949,.069,COVE)
    for y in (89.33,89.52):
        _r(31.78,y,3.006,29.60,.085,.054,'wall:9F704D')
    _r(31.78,89.684,3.031,29.60,.033,.029,'382A23')
    for x in (15.6,19.2,23.6,28.4,33.2,38.,42.6,46.9):
        for y in (91.3,93.41):
            _r(x,y,3.041,1.32,.078,.019,PEWTER)
            for s in (-.018,.018):
                _r(x,y+s,3.038,1.257,.012,.003,'29262A')
    for x in (25.7,30.7,35.6,40.5,44.7):
        _r(x,83.96,3.04,.092,2.52,.019,PEWTER)
        for s in (-.021,.021):_r(x+s,83.96,3.036,.013,2.45,.004,'383033')
    # Each lamp bottom is clear of its trim. Only these faces are baked.
    kit.batch('lounge.lights.prem.ceiling',68)
    for a,b in ((17.0,31.2),(31.24,46.56)):
        for y in (89.235,89.435):
            _r((a+b)/2,y,3.013,b-a,.062,.037,COVE)
    for side in (-1,1):
        _r(10.57,ENTRY+side*1.448,TOP+.044,2.91,.052,.035,WARM)
    # Limit the grid to exposed ceiling runs. In particular the room
    # blocks, fluted piers and copper vault must not contain baked lamps.
    runs=((76.70,(3,8,9,10,11)),(79.72,(1,2)),(82.52,(0,1,2,*range(5,14))),
          (85.30,(1,2,*range(5,14))),(88.25,range(1,14)),
          (90.85,range(2,15)),(93.01,range(2,15)))
    for j,(y,bays) in enumerate(runs):
        for i in bays:
            x=9.3+i*2.80+.33*(j%2)
            instance('lights.prem.iris',x,y,0,lambda:lamp(0,0,TOP,.058),56)
    for x,y in ((8.88,78.1),(8.88,80.20),(8.88,82.16),(12.83,78.34),
                (14.92,79.13),(14.92,80.24),(14.92,81.35),(11.35,84.25),
                (18.98,81.2),(19.02,84.8),(19.11,77.55),
                (30.45,80.25),(33.25,80.25),(36.05,80.25),(38.85,80.25)):
        instance('lights.prem.iris',x,y,0,lambda:lamp(0,0,TOP,.058),56)


def _letters():
    """Raised bronze strokes on the curved door surround, not a lightbox.

    Glyph centrelines in an eight-unit cap height. Mitres join both faces
    of a stroke. This also keeps the two lines legible at grazing angles.
    """
    glyphs={
        'K':(6,('0800','5803','1350')), 'I':(1,('0800',)), 'X':(6,('0850','0058')),
        'L':(5,('080040',)), 'o':(5,('031535444131100103',)),
        'u':(5,('050111304145','4540')), 'n':(5,('0005','0315354440')),
        'g':(5,('454001','031535444131100103')),
        'e':(5,('03434435150401103041',)),
        'P':(5,('00083847453404',)), 'r':(3,('0005','031535')),
        'm':(8,('0005','0315253430','3355657470')), 'i':(1,('0005','0708',))}
    def pen(p):
        pts=[]
        for i,(u,v) in enumerate(p):
            ux,uy=p[max(i-1,0)]
            vx,vy=p[min(i+1,len(p)-1)]
            s=.0067/hypot(vx-ux,vy-uy)
            r,t=(vy-uy)*s,(ux-vx)*s
            pts.extend((a,u+r*b,F+v+t*b) for a,b in
                       ((8.007,1),(8.007,-1),(8.026,-1),(8.026,1)))
        faces=[]
        for j in range(0,len(pts)-4,4):
            faces.extend(((j,j+4,j+5,j+1),(j+1,j+5,j+6,j+2),(j+3,j+7,j+4,j)))
        faces.extend(((0,1,2,3),tuple(range(len(pts)-1,len(pts)-5,-1))))
        kit.cur.add(pts,faces,'metal:62482D')
    def advance(c):return .067 if c==' ' else .017*glyphs[c][0]+.024
    for row,h in (('KIX Lounge',1.654),('Premium',1.46)):
        y=76.54+sum(map(advance,row))*.5-.019
        for c in row:
            if c==' ':
                y-=advance(c)
                continue
            for s in glyphs[c][1]:
                pts=[(int(s[j]),int(s[j+1])) for j in range(0,len(s),2)]
                if c=='g' and s=='454001':pts=[(4,5),(4,-1),(3,-2),(1,-2),(0,-1)]
                if c in 'oegumnrP' and len(pts)>=3:
                    last=pts[-1]
                    if c=='P':pen([(y,h),(y,h+.12)])
                    if c=='P':pts=pts[1:]
                    smoothed=[]
                    for a,b in zip(pts,pts[1:]):
                        for t in (.18,.82):
                            smoothed.append(tuple(u*(1-t)+v*t for u,v in zip(a,b)))
                    pts=[pts[0]]+smoothed+[last]
                pen([(y-u*.017,h+v*.015) for u,v in pts])
            y-=advance(c)


def _portal():
    _batch('entry',86)
    # Only a single clear interface in each stacked parking pocket. The two
    # leaves have slid open. The centre is 2.40 m wide right down to the tile.
    bronze='metal:B39D8A'
    for s in (-1,1):
        a=ENTRY+s*2.80
        u=Y0 if s<0 else Y1
        _r(8.322,(a+u)/2,0,.592,abs(u-a),3.60,bronze)
        kit.block(8.019,min(a,u),8.618,max(a,u),F)
        x=8.422
        arc_box(x,a,0,.337,.396,pi*.5 if s<0 else pi,
                pi if s<0 else pi*1.5,TOP,bronze,12,bottom=False)
        _r(8.543,a-s*.361,0,.242,.069,TOP,bronze)
        # A visitor can brush both bronze returns from the public concourse.
        # Tangential strips follow each curve without boxing in the recess.
        for j in range(6):
            t0,t1=j*pi/12,(j+1)*pi/12
            v0,v1=.396*sin(t0),.396*sin(t1)
            edge=x-.396*cos(t0)
            _block((edge+8.664)*.5,a-s*(v0+v1)*.5,8.664-edge,v1-v0)
        _r(8.248,(a+u)*.5,0,.458,abs(u-a)-.012,.084,PEWTER)
        for j in range(1,int(abs(u-a)/.825)+1):
            b=a+s*j*.825
            if abs(b-76.54)<.70 or abs(b-84.184)<.594:continue
            for v in (-.012,.012):_r(8.023,b+v,.094,.006,.006,2.94,BRONZE)
        for x1,d in ((8.596,.044),(8.655,.042)):
            for v in (1.225,2.39):
                _r(x1,ENTRY+s*v,0,d,.05,2.841,PEWTER)
            _r(x1,ENTRY+s*1.805,.018,d,1.108,.066,PEWTER)
            _r(x1,ENTRY+s*1.805,2.789,d,1.108,.052,PEWTER)
        _r(8.622,ENTRY+s*1.805,.084,.011,1.114,2.705,GLASS)
        _block(8.61,ENTRY+s*1.819,.145,1.238)
    _r(8.379,ENTRY,2.841,.666,5.58,.768,bronze)
    _r(8.377,ENTRY,2.834,.425,4.837,.007,'50433D')
    _r(8.063,ENTRY,2.831,.048,4.82,.015,PEWTER)
    _letters()
    kit.block(8.006,76.015,8.026,77.065,F)
    _stand(8.909,82.099,(-1,0),2)
    # Flush service door on the far side of the opening.
    _r(8.021,84.184,0,.010,1.104,2.363,'3C2E26')
    _r(8.014,84.184,0,.010,1.078,2.348,'785F49')
    _r(8.005,84.598,.965,.008,.17,.028,BRONZE)
    kit.block(8.008,83.632,8.026,84.736,F)
    kit.block(8.0,84.513,8.009,84.683,F)


def _fan(y,h,r,direction,start,depth):
    """Bent copper leaf relief visible behind the reception counter."""
    x=15.37-depth
    n=round(start*8)*2
    for j in range(n):
        def node(k,q):
            a=direction+start*(k/n-.5)
            return (x-.020*(k%2)*q,y+r*q*cos(a),F+h+r*q*sin(a))
        p,q=node(j,.093),node(j+1,.093)
        u,v=node(j,1),node(j+1,1)
        quad(q,v,u,p,'metal:914725' if j%2 else 'metal:C87642')
        quad(v,(v[0]+.012,v[1],v[2]),(u[0]+.012,u[1],u[2]),u,'metal:854128')
    tube((x-.007,y,F+h),(15.397,y,F+h),.095*r,BRONZE,10)


def _reception():
    _batch('reception',62)
    # Head-on from the central corridor. The counter and its display wall
    # leave the gallery to the passenger's left (positive world Y).
    _solid(12.12,77.196,7.008,.153,'wall:A98B72')
    _solid(15.524,80.146,.248,5.737,'91806C')
    _solid(9.374,83.057,1.51,.174,'wall:BA9F82')
    _solid(14.034,83.057,3.203,.174,'wall:BA9F82')
    _r(11.285,83.057,2.645,2.32,.200,.415,'wall:713B2E')
    for x in (10.136,12.421):_solid(x,83.057,.046,.216,'wall:713B2E',2.645)
    _lcd(9.366,82.927,(0,-1))
    for y in (77.771,82.513):
        _solid(15.383,y,.034,.970,'wall:746E5B',3.055)
        _r(15.330,y,2.952,.072,.964,.049,COVE)
    for y in (78.424,81.862):
        _r(15.271,y,0,.258,.328,3.056,'wall:B5A591')
    _r(15.392,80.141,0,.016,3.11,3.059,'wall:CFBCA5')
    kit.block(15.06,78.249,15.41,82.035,F)
    # Radii and swept angles read from the straight-on reception view
    # in the MileLion photo set. Positive u runs left in that photograph.
    for i,(u,h,r,a,w) in enumerate(((.58,2.588,.36,-.875,3.89),
                                     (.15,2.83,.267,-2.02,2.68),
                                     (-.54,2.449,.317,1.89,3.60),
                                     (.58,1.88,.377,.94,3.00),
                                     (.04,1.98,.56,2.49,3.0),
                                     (-1.,1.92,.458,1.02,3.29),
                                     (-.06,1.57,.517,-.14,1.48),
                                     (-.747,1.45,.35,4.10,3.81))):
        _fan(ENTRY+u,h,r,a,w,.017+i*.035)
    # Underlit limestone front, waterfall edge and smoked marble shelf.
    _solid(13.647,79.643,.674,2.723,'E4D9C8',1.12)
    _r(13.292,79.643,.132,.036,2.728,.988,'F0E2D2')
    _block(13.292,79.643,.036,2.728)
    _r(13.294,79.643,.090,.027,2.654,.041,COVE)
    _solid(13.452,81.498,.521,.948,'382821',.786)
    _r(13.055,80.186,.805,.478,3.469,.107,'wall:594035')
    _solid(13.055,81.858,.478,.125,'wall:594035',.805)
    _r(13.616,80.184,1.120,.689,1.552,.023,'metal:70594D')
    _block(13.365,80.185,1.154,3.48)
    _r(13.257,81.463,.913,.297,.380,.049,'2C2524')
    _r(13.257,81.463,.962,.238,.321,.011,'22232B')
    _r(13.513,78.603,1.121,.109,.197,.024,PEWTER)
    _r(13.506,78.603,1.145,.012,.181,.236,CREAM)
    _card(13.499,78.603,1.303,.174,.077,(-1,0),2)
    for y in (80.61,79.47):
        _r(13.861,y,1.143,.107,.191,.018,ONYX)
        _r(13.877,y,1.161,.03,.028,.054,ONYX)
        _r(13.878,y,1.214,.018,.165,.104,'302C2D')
    for i in range(8):
        x=9.004+i*.864
        if abs(x-11.711)>.185:_r(x,77.277,.092,.005,.008,2.954,'856A56')
    kit.block(9.,77.272,15.06,77.281,F)
    for j in range(24):
        _r(11.711,77.284,.090+.112*j,.358,.022,.059,DARK)
    _block(11.711,77.284,.358,.022)
    for x in (12.80,13.694):_solid(x,82.966,.013,.018,BRONZE,2.314)
    _r(13.246,82.966,2.301,.882,.017,.015,BRONZE)
    _r(12.94,82.936,.932,.15,.072,.023,PEWTER)
    _block(12.94,82.936,.15,.072)


def _mass(a,b,c,d,m):
    assert a<c and b<d
    _solid((a+c)*.5,(b+d)*.5,c-a,d-b,m)


def _door(x,y,n,idx,offset=.749,width=.95):
    """Keyed and staff-only rooms are shut, with all clearance on this side."""
    a,b=n
    def pad(u,p,z,w,d,t,m):
        _r(x+a*p-b*u,y+b*p+a*u,z,d if a else w,w if a else d,t,m)
    pad(0,.013,0,width+.012,.026,2.236,'61412D')
    pad(0,.031,0,width,.014,2.20,'wall:BB8357')
    for s in (-1,1):
        pad(s*(width/2+.04),.036,0,.068,.072,3.034,OAK)
    pad(0,.025,2.236,width+.012,.047,.798,OAK)
    for z in (.798,1.303):
        pad(-width*.394,.078,z,.027,.084,.029,DARK)
    pad(-width*.394,.122,.766,.026,.026,.598,DARK)
    pad(width*.401,.049,1.391,.061,.02,.113,PEWTER)
    if idx is not None:
        _plate(x+.002*a-b*offset,y+.002*b+a*offset,1.537,.264,.198,n,idx)
    _block(x+a*.072,y+b*.072,.144 if a else width+.15,width+.15 if a else .144)


def _directory(x,y,n,locator):
    a,b=n
    _post(x,y,0,.156,.018,DARK,12)
    _post(x,y,.018,.014,1.062,DARK,8,top=False)
    # Printed metal stand at reading angle. Local U points to the right as
    # seen by a visitor, V slopes back into the lectern.
    def p(i,j,k=0):
        u=i*.313
        z=j*.092
        v=-j*.105+k
        return (x-b*u+a*v,y+a*u+b*v,F+1.106+z)
    beam(p(0,-.29,-.023),p(0,.29,-.023),.082,.025,BRONZE)
    quad(p(-1,-1,-.004),p(1,-1,-.004),p(1,1,-.004),p(-1,1,-.004),PEWTER)
    # Five abutting pieces of one printed surface. The marker is inset
    # from the margin of the shared sheet at this lectern's own position.
    def tile(l,t,r,b,marker=False):
        def centre(u,v):return p(1.964*(u/568-.5),1.92*(.5-(v-16)/228))
        def rect(u,v,w,h):return ((u,h),(w,h),(w,v),(u,v))
        region=rect(l,t,r,b)
        sample=rect(2,2,16,14) if marker else region
        kit.cur.uv[len(kit.cur.f)]=[(u/568,1-v/244) for u,v in sample]
        quad(*(centre(u,v) for u,v in region),'sign:lounge_print_prem_directory')
    u,v=locator
    tile(0,16,568,v-6)
    tile(0,v-6,u-7,v+6)
    tile(u-7,v-6,u+7,v+6,True)
    tile(u+7,v-6,568,v+6)
    tile(0,v+6,568,244)
    _block(x,y,.33 if a else .64,.64 if a else .33)


def _locker():
    _r(.003,0,.003,.058,.486,.577,'wall:D5A271')
    _r(-.031,.036,.056,.01,.153,.481,'302C29')
    _r(-.032,-.157,.121,.014,.103,.239,PEWTER)
    _r(-.043,-.157,.129,.01,.086,.222,'463E38')
    for i in range(3):
        for j in range(4):
            _face(-.050,-.157+(i-1)*.021,.228+.027*j,.015,.016,(-1,0),'D7D3C8')
    tube((-.049,-.157,F+.176),(-.066,-.157,F+.176),.033,ONYX,8)
    _r(-.071,-.157,.17,.011,.057,.012,PEWTER,.11)


def _access():
    _batch('passage')
    # Exit the vestibule to the left and turn right towards the long tiled
    # aisle. Enclose every unlabelled service area under the gross floor.
    # The lit display niche faces into the passage next to the lockers.
    # Its one brass ornament is reduced to a silhouette at this scale.
    recess='wall:AD916D'
    _mass(8.619,83.146,10.087,84.041,recess)
    _mass(8.619,84.041,9.787,84.858,recess)
    _mass(8.619,84.858,10.087,89.58,recess)
    _r(9.937,84.4495,0,.3,.817,1.112,recess)
    _r(9.937,84.4495,1.902,.3,.817,TOP-1.902,recess)
    _r(9.947,84.4495,1.112,.323,.813,.016,MAPLE)
    _r(10.009,84.4495,1.895,.042,.809,.007,WARM)
    turned(9.951,84.462,F+1.128,((.057,0),(.043,.104),(.033,.264),
                                (.064,.312),(.012,.355)),'metal:C69658')
    _block(9.947,84.4495,.323,.817)
    _mass(8.619,89.58,13.20,94.41,WALNUT)
    _mass(8.619,Y0,17.219,77.117,SAND)
    _mass(15.649,77.117,17.219,78.203,SAND)
    _mass(15.65,79.67,18.04,86.25,SAND)
    _mass(15.646,78.195,16.448,79.677,SAND)
    _mass(20.074,79.667,20.518,86.25,LIMESTONE)
    _mass(20.518,82.175,23.155,86.25,LIMESTONE)
    _mass(20.518,80.845,23.155,81.225,LIMESTONE)
    _mass(20.518,79.667,23.155,79.895,LIMESTONE)
    _mass(23.155,Y0,29.082,79.862,LIMESTONE)
    _mass(40.609,Y0,47.138,79.862,LIMESTONE)
    _mass(47.138,Y0,50.175,81.104,MAPLE)
    _mass(49.522,81.104,49.58,89.578,OAK)
    kit.block(49.58,81.104,50.2,89.578,F)
    # Twelve keypad lockers, four wide and three high. Slot windows are
    # dark in the photographs. No claim about the locking mechanism.
    _r(15.565,84.453,0,.169,2.219,2.099,OAK)
    _r(15.471,84.453,.112,.018,2.066,1.861,PEWTER)
    for i in range(4):
        for j in range(3):
            instance('prem.locker',15.431,84.453+(.508*(1.5-i)),.133+.615*j,_locker,24)
    _block(15.485,84.453,.335,2.23)
    _door(18.04,81.43,(1,0),2)
    _door(20.074,85.245,(-1,0),9)
    _door(23.155,84.323,(1,0),1)
    _door(17.206,79.67,(0,-1),7,width=.851)
    _door(22.13,79.667,(0,-1),8,offset=-.733)
    _plate(17.333,86.253,1.684,.333,.249,(0,1),4)
    _lcd(21.77,86.295,(0,1))
    _lcd(25.09,79.908,(0,1))
    _lcd(42.494,79.908,(0,1))
    _directory(11.326,89.384,(0,-1),(53,73))
    _directory(20.773,86.559,(0,1),(186,76))
    _directory(26.331,80.152,(0,1),(252,154))
    # Stone reveals along The Dining, not a corridor-wide luminous panel.
    for x0,x1 in ((23.155,29.082),(40.609,47.138)):
        kit.block(x0,79.862,x1,79.866,F)
        for k in range(1,7):
            _r(x0+(x1-x0)*k/7,79.864,0,.004,.004,3.03,'9A8B7C')
        for k in range(1,7):
            _r((x0+x1)*.5,79.864,k*.428,x1-x0,.003,.004,'9C8E84')


def _phone(y):
    """Open sound booths with the striped glass parked against one cheek."""
    for v in (-.475,.475):
        _solid(22.965,y+v,.392,.068,MAPLE,2.256)
        _r(21.638,y+v,0,2.220,.022,.921,OAK)
        _r(21.638,y+v,.921,2.22,.023,.047,MAPLE)
        _block(21.638,y+v,2.22,.023)
    _r(23.018,y,2.255,.279,.885,.797,MAPLE)
    _r(21.65,y,2.483,2.27,.947,.078,'E5D8C5')
    _r(20.888,y,2.465,.088,.83,.017,WARM)
    _r(20.567,y,0,.093,.926,.937,OAK)
    _r(20.774,y,.937,.514,.916,.042,MAPLE)
    _r(20.538,y,.979,.038,.926,.092,MAPLE)
    for j in (-1,1):_socket(20.564,y+j*.275,1.,(1,0))
    for i in range(4):
        a=pi*(.25+.5*i)
        beam((21.428+.214*cos(a),y+.214*sin(a),F+.0011),
             (21.428+.158*cos(a),y+.158*sin(a),F+.604),.023,.023,ONYX)
    slab(21.428,y,F+.599,.331,.367,.049,.123,'817F7E',3)
    _r(21.291,y,.202,.03,.289,.023,ONYX)
    _block(20.913,y,1.445,.925)
    _r(22.613,y-.406,.018,.888,.011,2.212,GLASS)
    _r(22.613,y-.406,0,.889,.034,.018,PEWTER)
    _r(22.613,y-.406,2.229,.889,.035,.035,PEWTER)
    for i in range(24):_r(22.608,y-.398,.675+.036*i,.873,.002,.005,'D8CEC3')
    _r(22.321,y-.329,.812,.020,.023,.565,DARK)
    for h in (.829,1.341):_r(22.321,y-.367,h,.022,.073,.021,DARK)
    _block(22.616,y-.398,.894,.177)


def _shower():
    # The published room count is two. Show one open with the observed
    # vanity and screen, retaining the adjacent keyed room's closed leaf.
    _mass(20.315,Y0,23.155,78.195,LIMESTONE)
    _mass(17.219,78.03,18.695,78.195,LIMESTONE)
    _mass(19.735,78.03,20.315,78.195,LIMESTONE)
    _mass(20.176,Y0,20.315,78.03,LIMESTONE)
    _r(19.215,78.111,2.24,1.042,.165,.82,MAPLE)
    for x in (18.706,19.724):_solid(x,78.111,.022,.176,MAPLE,2.24)
    _r(19.737,77.557,0,.05,.945,2.212,OAK)
    _r(19.678,77.211,.966,.074,.179,.028,PEWTER)
    _block(19.702,77.557,.153,.954)
    _door(21.867,78.195,(0,1),6)
    _plate(18.447,78.198,1.485,.264,.198,(0,1),5)
    _r(17.559,76.763,.74,.68,2.198,.127,'E1D5BF')
    _r(17.267,76.761,1.055,.098,2.203,1.404,'metal:96A19F')
    _r(17.596,76.815,.867,.438,.597,.009,'A0957F')
    _r(17.596,76.815,.876,.402,.558,.005,'F9F4E9')
    _post(17.614,76.815,.881,.025,.009,PEWTER)
    _post(17.325,76.815,.867,.018,.177,PEWTER)
    tube((17.326,76.815,F+1.034),(17.512,76.815,F+1.034),.015,PEWTER)
    for i in range(3):
        slab(17.574,77.508,F+.867+i*.061,.322,.391,.061,.038,'F6F0E9',2,base=False)
    _block(17.559,76.763,.693,2.205)
    _r(19.608,76.95,.006,1.129,.019,2.411,GLASS)
    _r(19.059,76.95,0,.024,.026,2.42,PEWTER)
    _block(19.608,76.95,1.132,.028)
    _r(20.118,76.26,1.015,.069,.077,.881,PEWTER)
    for h in (1.089,1.812):_r(20.163,76.26,h,.034,.057,.042,PEWTER)
    _r(20.031,76.26,.945,.292,.363,.054,PEWTER)
    tube((20.085,76.26,F+1.694),(19.945,76.26,F+1.878),.024,PEWTER)
    tube((19.945,76.26,F+1.88),(19.896,76.26,F+1.84),.067,PEWTER,12)
    for j in range(3):
        _post(19.996,76.156+.098*j,.999,.032,.146,('E2D6C2','9A6A3B','845333')[j])
        _post(19.996,76.156+.098*j,1.145,.016,.026,'241F22')
    _block(20.033,76.26,.311,.371)
    _r(18.666,75.576,2.615,2.65,.149,.445,SAND)
    _r(18.666,75.59,2.541,2.59,.106,.074,WARM)


def _services():
    _batch('amenities',41)
    for y in (80.37,81.70):_phone(y)
    _plate(23.159,81.039,1.502,.296,.222,(1,0),0)
    _shower()


def _plant(seed):
    """Suspended trough with three clumps of strap leaves and broad fronds."""
    rng=Random(seed)
    _r(0,0,.509,1.452,.393,.411,'wall:D4BB93')
    _r(0,0,.912,1.412,.35,.015,'3D3526')
    for s in (-1,1):_r(.53*s,.185,.411,.069,.04,.14,BRONZE)
    for j in range(3):
        x=(j-1)*.445
        for i in range(19):
            a=i*2.399+j
            r=rng.uniform(.11,.34)
            h=(.86 if j==1 else .53)*rng.uniform(.47,1.05)
            w=rng.uniform(.032,.087)
            mat='leaf:'+rng.choice(('335732','688534','305227','466326',
                                    '4A692C','7D9645','8DA343','375F34'))
            def pt(t,s):
                edge=w*s*sin(t*pi)**.6
                return (x+cos(a)*r*t-edge*sin(a),
                        .002+sin(a)*r*t*.53+edge*cos(a),
                        F+.917+h*(1.67*t-.68*t*t)-abs(edge)*.45)
            for s in (-1,1):
                tri(pt(0,0),pt(.42,s),pt(.42,0),mat)
                quad(pt(.42,0),pt(.42,s),pt(.71,s),pt(.71,0),mat)
                tri(pt(.71,0),pt(.71,s),pt(1.,0),mat)


def _sheer():
    # Daylight enters between the folds. There is only one window pane,
    # supplied by the arrivals gallery. Closely bunched at both jambs.
    for j in range(21):
        u=(j-10)*.094
        w=.029 if 1<j<19 else .040
        for s in (-1,1):
            def p(t,v):return (u+t*w+.006*sin(j+v),.031*abs(t)+.004*sin(j),F+v)
            quad(p(0,.946),p(s,.946),p(s,2.667),p(0,2.667),
                 'E4DAC3' if s>0 else 'D0C8BC')
    for s in (-1,1):
        for j in range(3):
            _r((1.015+j*.046)*s,.016,.914,.036,.116,1.777,'BEA480',s*.14)


def _windows():
    _batch('apron',87)
    # Mullions aligned to the other side's 2.4 m module. Keep glass visible,
    # including the strip above the planters in both quiet areas.
    _mass(13.2,94.216,14.392,Y1,'wall:9B846D')
    _mass(48.,94.216,X1,Y1,WALNUT)
    for i in range(14):
        x=15.6+2.4*i
        quiet=i<3 or i>=11
        _r(x,94.335,0,2.399,.218,.948,'wall:907D67' if quiet else 'wall:B9A485')
        _r(x,94.335,2.685,2.399,.219,.374,SAND)
        _r(x,94.201,.924,2.395,.128,.027,WALNUT)
        _r(x,94.211,2.657,2.397,.114,.031,DARK)
        if quiet:
            instance('prem.greenery.'+str(i%2),x,94.028,0,lambda:_plant(i+121),35)
            _block(x,94.118,1.876,.659)
        else:
            instance('prem.sheers',x,94.236,0,_sheer,54)
    for i in range(15):
        x=14.4+i*2.4
        _r(x,94.316,.945,.217,.264,1.744,'wall:AC9980')
        for s in (-1,1):_r(x+.118*s,94.289,.943,.026,.162,1.742,DARK)
        if 3<i<11 and i%2==0:
            _r(x,94.171,1.821,.064,.051,.249,DARK)
            _r(x,94.085,1.98,.028,.181,.029,DARK)
            _post(x,94.014,1.711,.029,.284,COVE)
            for h in (1.682,1.991):_post(x,94.014,h,.064,.044,DARK)
            for s in (-1,1):_post(x+s*.051,94.014,1.725,.008,.268,DARK,6)
            kit.block(x-.064,93.95,x+.064,94.128,F)
    kit.block(13.2,94.128,X1,Y1,F)
    for x in (21.6,40.8):
        for j in range(21):
            _r(x,89.715+j*.214,0,.053,.087,3.043,'wall:C59369',.07)
        _block(x,91.864,.068,4.443)
    # Back wall of Oasis, with its entrance at the dining end.
    _mass(13.2,89.51,20.08,89.717,WALNUT)
    for j in range(3):
        _r(14.416+j*2.268,89.721,0,.38,.018,3.038,'C2A980')
        _r(14.416+j*2.268,89.734,0,.317,.013,3.036,'E9D6B6')
    _r(16.619,89.484,0,6.83,.035,.099,BRONZE)


def _pillow(x,y,h,w,d,t,m,r=.048,lean=0):
    """Four rings round the piping, retaining the flat seat and soft hem."""
    n=12
    verts=[]
    f=[]
    b=min(r*.37,t*.246)
    for z,bias in ((0,b),(b,0),(t-b,0),(t,b)):
        for i,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(3):
                a=(i+j*.5)*pi*.5
                verts.append((x+u*(w*.5-r)+(r-bias)*cos(a),
                              y+v*(d*.5-r)+(r-bias)*sin(a)+lean*(z/t-.5),F+h+z))
    for k in (0,n,2*n):
        for i in range(n):
            j=(i+1)%n
            f.append((k+i,k+j,k+j+n,k+i+n))
    f.extend((tuple(reversed(range(n))),tuple(range(3*n,4*n))))
    kit.cur.add(verts,f,m,3*n)


def _side_table(x,y,r=.198,h=.592,top=WALNUT):
    # Two separate steel rods on a bevelled disc (MileLion, The Terrace).
    # The foot starts at the pile. The rods end on the underside of the lip.
    turned(x,y,F,((r*.853,0),(r*.864,.012),(r*.808,.021)),'metal:645346',14)
    for d in (-.042,.042):
        _post(x+d,y-.039,.021,.0145,h-.044,'metal:8A7664',6,bottom=False,top=False)
    _post(x,y,h-.023,r,.013,DARK,16,top=False)
    _post(x,y,h-.010,r-.002,.010,top,16,bottom=False)


def _spider(x,y,h):
    _post(x,y,.045,.034,h-.045,DARK)
    for j in range(5):
        a=2*pi*j/5
        beam((x,y,F+.121),(x+.31*cos(a),y+.31*sin(a),F+.01276),.032,.027,'metal:2A2322')


def _wingback():
    """The Oasis: a continuous two-tone leather shell, head pad and ottoman."""
    _spider(0,0,.276)
    _pillow(0,.023,.275,.704,.706,.133,'89684F',.087)
    # Reclined upholstered back. Taper in the lumbar region and flare out
    # at the shoulder. Front and rear are separate, joined at the sides.
    rings=((.348,-.27,.381,.140),(.50,-.267,.404,.178),(.617,-.284,.422,.182),
           (.81,-.356,.399,.105),(.957,-.401,.445,.157),
           (1.116,-.453,.478,.202),(1.161,-.454,.464,.18))
    pts=[]
    n=9
    for z,dy,w,curl in rings:
        for offset in (0.,-.083):
            for j in range(n):
                p=(j-4)/4
                pts.append((w*p,dy+curl*p**4+offset,F+z))
    for j in range(len(rings)-1):
        k=2*n*j
        for d in (0,n):
            for i in range(n-1):
                a=k+d+i
                face=(a,a+2*n,a+2*n+1,a+1)
                if d:face=face[::-1]
                quad(*(pts[t] for t in face),'B0997F' if not d and i in (3,4) else '82654F')
        for e in (k,k+n-1):
            quad(*(pts[t] for t in (e,e+n,e+3*n,e+2*n)),'78553D')
    for k in (0,(len(rings)-1)*n*2):
        for j in range(k,k+n-1):quad(pts[j],pts[j+1],pts[j+n+1],pts[j+n],'976F4F')
    _pillow(0,-.367,.944,.342,.117,.195,'795E49',.036,-.053)
    for s in (-1,1):
        _pillow(s*.368,.037,.358,.108,.54,.248,'815F48',.05,-.077)
    _spider(0,1.036,.282)
    _pillow(0,1.036,.279,.651,.468,.125,'A47D59',.064)
    _side_table(.544,.599,.161,.556)


def _oasis():
    for j in range(6):
        x=13.87+1.072*j
        instance('prem.oasis.wing',x,90.401,0,_wingback,48)
        _block(x,90.368,.966,1.039)
        _block(x,91.437,.678,.481)
        _block(x+.544,91.0,.336,.336)
    # Low powered sill and the small USB/AC plates between the planters.
    _batch('oasis.joinery',55)
    for j in range(4):
        _socket(14.4+j*2.4,94.219,.795,(0,-1))


def _shade(x,y,z):
    _post(x,y,z,.036,.024,BRONZE,8,bottom=False)
    _post(x,y,z+.024,.011,.127,BRONZE,6,bottom=False,top=False)
    _post(x,y,z+.151,.059,.274,SHADE,10,top=False)
    _post(x,y,z+.425,.061,.006,PEWTER,10,bottom=False)


def _nest_booth():
    # Bench, separate lumbar pillow and warm lit shelf in each high return.
    _r(0,0,0,1.413,1.102,.218,WALNUT)
    _r(-.666,0,.218,.082,1.099,1.128,WALNUT)
    _r(0,-.501,.218,1.413,.099,1.144,WALNUT)
    _r(.458,.007,.218,.47,.955,.359,WALNUT)
    _r(.458,.007,.577,.49,.962,.024,'wall:72503E')
    _pillow(-.174,.065,.219,.794,.938,.185,'E8D2AF',.055)
    _pillow(-.182,-.324,.402,.764,.191,.39,'A58A6D',.046,-.032)
    _pillow(-.190,-.178,.403,.699,.177,.204,'B59D7E',.069,-.04)
    _pillow(-.562,.078,.405,.128,.69,.178,'E3CEAC',.042)
    for z in (.797,1.038):
        _pillow(.01,-.422,z,1.218,.059,.232,'F1DCBE',.027)
        _pillow(-.589,.055,z,.059,.927,.232,'E8D6BA',.027)
    _shade(.494,-.298,.601)
    _socket(.43,.491,.464,(0,1))
    _side_table(.148,.818,.172,.583)


def _massage():
    # One machine only, at the end of the Nest. Enclosing side wings,
    # head roll and the two calf pads are fitted to the opening photograph.
    _r(0,0,0,.616,.783,.177,ONYX)
    _pillow(0,-.047,.154,.748,.794,.279,'443631',.109)
    _pillow(0,-.419,.353,.71,.288,.876,'3E3330',.1,-.283)
    _pillow(0,-.355,.858,.436,.187,.308,'C4B6A3',.08,-.075)
    for s in (-1,1):
        _pillow(s*.391,-.03,.223,.16,.904,.517,'4B3A33',.069,-.116)
        _pillow(s*.173,.437,.078,.323,.281,.36,'39302E',.095,.117)
    _r(.422,.089,.742,.124,.212,.024,'262527')
    _r(.422,.089,.767,.092,.133,.007,'4E6A75')


def _nest():
    _batch('nest.joinery',54)
    _solid(45.1885,89.688,5.743,.20,WALNUT,1.327)
    for i in range(43):
        _r(42.363+i*.134,89.766,1.378,.041,.149,1.675,MAPLE)
    _r(45.186,89.766,1.327,5.76,.263,.051,COFFEE)
    for j in range(4):
        x=43.037+j*1.414
        instance('prem.nest.suite',x,90.298,0,_nest_booth)
        _block(x,90.298,1.423,1.115)
        _block(x+.148,91.116,.362,.362)
    _solid(48.008,90.758,.104,2.330,WALNUT)
    _solid(47.998,93.89,.094,1.101,WALNUT)
    _r(48.008,92.632,2.28,.102,1.43,.78,WALNUT)
    _solid(49.126,89.703,2.134,.226,WALNUT)
    _solid(49.129,94.221,2.135,.2,WALNUT)
    _solid(50.109,91.941,.137,4.247,WALNUT)
    _plate(47.947,93.515,1.494,.298,.222,(-1,0),3)
    _stand(42.198,89.982,(-1,0),3)
    instance('prem.massage',49.104,91.432,0,_massage,37)
    _block(49.104,91.402,.960,1.402)
    _side_table(49.761,91.846,.211,.61)
    _block(49.761,91.846,.44,.44)


def _cabinet(x,y,w,d,a=0):
    """Oak buffet unit with an open, underlit tray slot facing local +Y."""
    i=len(kit.cur.v)
    _r(0,0,0,w-.056,d-.068,.092,'916342')
    _r(0,0,.092,w,d,.362,OAK)
    _r(0,-.161,.454,w-.064,d-.322,.351,MAPLE)
    _r(0,0,.805,w,d,.066,OAK)
    _r(0,0,.871,w+.014,d+.024,.046,'F1EEE5')
    _r(0,d*.5-.099,.796,w-.071,.021,.009,COVE,top=False)
    for s in (-1,1):_r(s*(w*.5-.016),0,.454,.032,d,.351,OAK)
    n=max(1,round(w/1.85))
    for j in range(n):
        u=w*((j+.5)/n-.5)
        _r(u,d*.5-.159,.454,w/n-.081,.303,.013,WALNUT)
        _r(u,d*.5-.015,.467,w/n-.081,.018,.065,'825131')
        if j:_r(u-w/(2*n),d*.5-.16,.454,.04,.32,.351,OAK)
        for k in (-1,0,1):
            _r(u+k*w/(4*n),d*.5,.093,.005,.003,.36,'734F36')
    _pivot(i,x,y,a)
    _block(x,y,*((d+.024,w+.014) if a else (w+.014,d+.024)))


def _buffet():
    _batch('buffet',55)
    # Wall mosaic is a ceramic finish. Only the thin line underneath
    # the overhead cabinets emits light.
    l,r=29.082,40.609
    cx=(l+r)*.5
    _r(cx,75.531,0,r-l,.061,TOP,SAND)
    _r(cx,75.815,2.596,r-l,.61,.462,OAK)
    _r(cx,75.635,2.572,r-l-.144,.068,.024,COVE)
    for j in range(10):
        w=(r-l)/10
        sign((l+(j+.5)*w,75.566,F+1.751),w,1.631,(0,1),'lounge_panel_prem_mosaic')
    _cabinet(cx,75.972,r-l-.024,.818)
    for x,s,lo in ((l,1,77.425),(r,-1,76.405)):
        _cabinet(x+s*.406,(79.397+lo)*.5,79.397-lo,.785,-s*pi*.5)
        _r(x+s*.301,77.77,2.596,.602,2.75,.462,OAK)
        _r(x+s*.074,77.77,2.572,.062,2.73,.024,COVE)
        w=(79.029-lo)*.5
        for j in range(2):
            sign((x+s*.003,lo+(j+.5)*w,F+1.751),w,1.631,(s,0),'lounge_panel_prem_mosaic')
    _cabinet(34.72,78.29,3.72,1.13)
    for x in (29.215,40.477):
        _post(x,79.588,0,.449,TOP,LIMESTONE,24)
        _block(x,79.588,.911,.911)


def _tent(x,y,h,a):
    """Two faces of a folding paper Wi-Fi card with a no-smoking reverse."""
    start=len(kit.cur.v)
    for s,idx in ((-1,0),(1,1)):
        _card(0,s*.026,.037,.074,.082,(0,s),idx)
        # Pitch each side towards a shared score line on the table.
        for k in range(len(kit.cur.v)-4,len(kit.cur.v)):
            u,v,z=kit.cur.v[k]
            z=(z-F+.004)*.88
            kit.cur.v[k]=(u,s*(.038-.525*z),F+h+z)
    _pivot(start,x,y,a)


def _terrace_seat(s):
    """One upholstered armchair with its own lamp, cupboard and tea table."""
    start=len(kit.cur.v)
    for i in (-1,1):
        for j in (-1,1):
            _r(i*.344,j*.288,0,.046,.048,.218,COFFEE,top=False)
        _r(i*.352,.011,.193,.079,.715,.372,'795136')
        _r(i*.352,.011,.565,.082,.718,.021,WALNUT)
    _r(0,0,.167,.624,.695,.115,'664632')
    _pillow(0,.052,.282,.624,.628,.127,'825840',.056)
    _pillow(0,-.295,.265,.622,.15,.424,'80553C',.051,-.039)
    _pillow(0,-.153,.405,.448,.162,.219,'DBC19B',.074,-.057)
    _pivot(start,.513*s,0,-s*pi*.5)
    _r(s*.407,-.555,0,.63,.281,.473,'wall:5C3D2E')
    _r(s*.407,-.555,.473,.676,.301,.034,'wall:74533D')
    _socket(s*.079,-.555,.635,(s,0))
    _r(s*.119,-.555,.829,.108,.024,.023,BRONZE)
    _post(s*.16,-.555,.852,.01,.04,BRONZE,6,top=False)
    _post(s*.16,-.555,.892,.069,.264,SHADE,10,top=False)
    _post(s*.16,-.555,1.156,.07,.006,'metal:A58155',10,bottom=False)
    _side_table(s*1.105,-.503,.217,.612,'DFCAAA')


def _terrace():
    # Three chairs on each side of a low timber divider. The photograph
    # does not resolve the number of bays along the entire window line.
    _batch('terrace.joinery',65)
    for k in range(6):
        x=21.745+3.782*k
        _r(x,91.833,0,.145,4.208,1.063,WALNUT)
        _r(x,91.833,1.063,.158,4.224,.056,'wall:674533')
        _r(x,89.725,0,.168,.029,1.122,'wall:815638')
        _block(x,91.833,.158,4.224)
        _block(x,89.725,.168,.029)
        for s in (-1,1):
            if (k==0 and s<0) or (k==5 and s>0):continue
            for j in range(3):
                y=90.479+j*1.362
                instance('prem.terrace.'+('east' if s>0 else 'west'),
                         x,y,0,lambda:_terrace_seat(s),55)
                _block(x+s*.499,y-.153,.871,1.132)
                _block(x+s*1.105,y-.503,.448,.448)
        if k in (1,3,5):_tent(x,89.793,1.119,pi*.5)


def _chair(x,y,a,study,green=False):
    """Local positive Y faces the table. The cafe shell arches over a gap.
    Lounge armchairs instead wrap the sides and carry a short dark pull."""
    start=len(kit.cur.v)
    for s in (-1,1):
        for t in (-1,1):
            # Flat feet and a tapered mortise. Both end faces are buried.
            v=[(s*x+i*r,t*y+j*r,F+z) for x,y,z,r in
               ((.208,.198,0,.012),(.163,.156,.333,.017))
               for i,j in ((1,1),(-1,1),(-1,-1),(1,-1))]
            kit.cur.add(v,[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)],COFFEE)
    tone='AE9176' if study else ('284C42' if green else '767655')
    # Follow the curved back: square rear corners would pierce the lining.
    slab(0,.031,F+.311,.443,.435,.071,.174,tone,2)
    slab(0,.037,F+.382,.446,.432,.078,.173,tone,2,base=False)
    # Sweep the outside skin, the edge return and the seat-facing skin
    # through one uninterrupted half ellipse. Flare gently towards the rim.
    v=[]
    faces=[]
    n=14
    for i in range(n+1):
        u=i*2/n-1
        phi=u*(1.86 if study else 1.59)
        lo=.315 if study else .324+.208*(1-abs(u)**3)**.55
        hi=(.81-.208*min(1,abs(u/.655)**3) if study
            else .357+.431*(1-u*u)**.63)
        for h,r in ((lo,.252),(hi,.27),(hi-.003,.23),(lo+.003,.213)):
            v.append((r*sin(phi),.015-r*cos(phi)-.058*(h-.31),F+h))
    for j in range(4):
        for i in range(0,n*4,4):
            k=i+(j+1)%4
            faces.append((i+j,i+j+4,k+4,k))
    faces.extend(((0,1,2,3),(4*n+3,4*n+2,4*n+1,4*n)))
    kit.cur.add(v,faces,'BCA185' if study else 'E0CAA8',2*n)
    if study:
        _r(0,-.289,.686,.132,.015,.025,'42302B')
        for s in (-1,1):_r(.066*s,-.273,.681,.014,.036,.035,BRONZE)
    _pivot(start,x,y,a)


def _cafe(n,sideways=False):
    _post(0,0,0,.286,.023,'metal:6D5647',14)
    _post(0,0,.023,.059,.677,PEWTER,8,bottom=False,top=False)
    if n==4:_post(0,0,.7,.506,.039,'wall:DBA368',24)
    else:_r(0,0,.7,.746 if sideways else .765,.765 if sideways else .746,.039,MAPLE)
    _tent(0,0,.739,pi*.5 if sideways else 0)
    for i in range(n):
        a=i*(2*pi/n)+(.5*pi if sideways else 0)
        r=.714 if n==4 else .556
        _chair(r*sin(a),-r*cos(a),a,False,green=i%2==0 if n==4 else i==0)


def _reading_table():
    """Six seats per side at the shared granite table. Three cloth lanterns
    are suspended on a central spine with two power contacts per place."""
    _r(0,0,0,.585,5.04,.062,'wall:956B47')
    _r(0,0,.062,.671,5.095,.638,OAK)
    _r(0,0,.70,1.314,5.39,.054,'D9CFBB')
    _r(0,0,.754,.236,4.514,.082,'wall:6A5040')
    for s in (-1,1):
        for i in range(6):
            y=(i-2.5)*.828
            _chair(s*.778,y,s*pi*.5,True)
            _socket(.121*s,y,.773,(s,0))
        _tent(.0,1.737*s,.836,-s*pi*.5)
    for y in (-1.574,0.,1.574):
        for s in (-1,1):
            _post(0,y+.484*s,.836,.012,.264,BRONZE,6,bottom=False,top=False)
            _post(0,y+.484*s,.837,.024,.017,BRONZE,7,bottom=False)
        slab(0,y,F+1.10,.292,1.553,.292,.11,LINEN,3)
        for j in (-2,-1,0,1,2):
            for s in (-1,1):_face(s*.147,y+j*.29,1.101,.006,.289,(s,0),'D6BFA6')


def _column():
    # Sleeve on the existing truss pier. The parent owns the round core.
    x,y=36.,82.8
    _solid(x,y,1.583,1.583,'E7DACA')
    _r(x,y,0,1.607,1.607,1.176,'wall:AB754C')
    _r(x,y,1.176,1.613,1.613,.026,'wall:93603B')
    _r(x,y,0,1.617,1.617,.062,'wall:785133')
    _block(x,y,1.627,1.627)
    slab(x,y,F+3.036,2.704,2.097,.024,1.008,'EEE4D6',8)
    for s in (-1,1):
        _socket(x+s*.811,y,.685,(s,0))
        _block(x+s*.811,y,.021,.134)
        _r(x,y+s*.803,2.197,.086,.026,.188,BRONZE)
        _r(x,y+s*.902,2.275,.018,.196,.018,DARK)
        _post(x,y+s*.989,2.222,.014,.159,BRONZE,8)
        _post(x,y+s*.989,2.361,.039,.03,DARK)
        globe(x,y+s*.989,F+2.477,.096,WARM,n=12)


def _dining():
    _batch('dining',57)
    _column()
    # The installed photo resolves three seat types, not a seat-by-seat
    # survey. Leave a continuous main aisle on both sides. Public allowance
    # of 133 includes the Terrace, Oasis, Nest and three places at the bar.
    for x in (30.24,33.135,38.74):
        instance('prem.study',x,84.273,0,_reading_table,53)
        _block(x,84.273,1.326,5.41)
        for s in (-1,1):
            for j in range(6):
                _block(x+s*.783,84.273+(j-2.5)*.828,.583,.559)
    for x in (24.93,27.565,41.47,44.086):
        for y in (82.165,84.83):
            instance('prem.four',x,y,0,lambda:_cafe(4),47)
            _block(x,y,1.024,1.024)
            for s in (-1,1):
                _block(x+s*.748,y,.55,.559)
                _block(x,y+s*.748,.559,.55)
    for x,y in ([(x,86.912) for x in (24.60,26.14,27.69,41.06,42.57,44.08,45.495)]+
                [(45.586,82.165),(45.586,84.83),(35.92,84.95),(35.92,86.93)]):
        side=x==35.92
        instance('prem.pair'+('cross' if side else ''),x,y,0,lambda:_cafe(2,side),47)
        _block(x,y,.772,.772)
        for s in (-1,1):
            if side:_block(x+s*.599,y,.513,.56)
            else:_block(x,y+s*.599,.56,.513)


def _flute():
    """A repeat of eight convex terracotta tiles on the bar front."""
    for k in range(8):
        def p(j,z):
            a=(j-2)*pi/4
            return (-.028*cos(a),.062*k+.030*sin(a),F+z)
        for i in range(4):
            quad(p(i,.12),p(i,1.014),p(i+1,1.014),p(i+1,.12),
                 ('AE6F55','B2775F','B97D65','935E4A')[i])


def _bar_seat():
    # Splayed ash legs, an oval chrome foot rail and a bent ply back.
    for s in (-1,1):
        for t in (-1,1):
            tube((s*.167,t*.157,F+.002),(s*.124,t*.123,F+.704),.018,MAPLE,7)
        tube((-.126,s*.122,F+.681),(-.194,s*.136,F+.854),.017,MAPLE,7)
    arc_box(.009,0,.253,.198,.206,0,2*pi,.027,PEWTER,14,ends=False)
    _post(0,0,.658,.203,.063,MAPLE,14)
    turned(0,0,F+.721,((.184,0),(.19,.018),(.179,.049),(.135,.056)),'AD593D',14)
    arc_box(.171,0,.788,.347,.374,pi-.609,pi+.609,.138,MAPLE,9)


def _bottle(x,y,z,i):
    m=('415432','89611F','50342B','827342','3E4328','CCD8C1')[i%6]
    h=(.239,.195,.212)[i%3]
    turned(x,y,F+z,((.039,0),(.041,.031),(.04,h*.73),(.015,h*.893),
                     (.015,h+.029)),m,8,cap=False)
    _post(x,y,z+h+.029,.016,.029,('B69967','484036')[i%2],7,bottom=False)
    # Restrained unbranded labels. The selection rotates by service period.
    _post(x,y,z+.042,.0418,h*.426,('F0DCB9','DCC6A9','7C4030')[i%3],8,
          bottom=False,top=False)


def _copper_sheet():
    lo,hi=81.112,89.563
    # Satin copper sweeps up from the backbar into the flat ceiling.
    profile=[(49.419,1.010)]+[(48.07+1.349*cos(i*pi/36),1.67+1.349*sin(i*pi/36))
                               for i in range(19)]
    def bent_strip(a,b,m,off):
        v=[]
        for x,z in profile:
            v.extend(((x-off,a,F+z-off),(x-off,b,F+z-off)))
        f=[(j,j+2,j+3,j+1) for j in range(0,len(v)-2,2)]
        kit.cur.add(v,f,m,len(f))
    for j in range(7):
        a=lo+(hi-lo)*j/7
        b=lo+(hi-lo)*(j+1)/7
        bent_strip(a,b,('metal:CA886B','metal:CF8E72','metal:C58367')[j%3],0)
        if j:bent_strip(a-.003,a+.003,'metal:9B624F',.003)
    _r(47.348,85.338,2.954,1.468,8.466,.101,OAK)
    _r(48.055,85.338,2.941,.035,8.439,.036,COVE)
    _r(49.351,85.338,1.011,.046,8.382,.035,'light:FFD0A0')
    # Close the curved cut at each end with oak returns.
    for y in (lo,hi):
        for (x0,h0),(x1,h1) in zip(profile,profile[1:]):
            quad((x0,y,F+h0),(x1,y,F+h1),(49.52,y,F+h1),(49.52,y,F+h0),OAK)


def _copper():
    _batch('bar',56)
    _copper_sheet()
    # The counter joins the end screen. Its closed return keeps visitors
    # out of the staff well on the same collision plane.
    _r(47.494,85.337,0,.551,8.446,.12,DARK)
    _r(47.468,85.337,.12,.66,8.446,.896,'995B44')
    _r(47.413,85.337,1.016,.826,8.466,.09,'D6BEA5')
    _r(47.068,85.337,1.002,.051,8.399,.014,'light:FFD7AA')
    for j in range(17):
        instance('prem.flute',47.137,81.15+j*.496,0,_flute,26)
    for h in (.414,.711):_r(47.115,85.337,h,.02,8.411,.003,'804836')
    _r(49.208,85.338,0,.622,8.464,.97,'wall:9F674A')
    _r(49.208,85.338,.97,.622,8.464,.041,'BD9876')
    _r(48.327,89.545,0,1.168,.076,1.003,OAK)
    kit.block(46.992,81.104,49.535,89.584,F)
    # Follow the visible order of bottles, ice bucket, machines and
    # upright bar menus. Avoid prescribing current prices or a fixed menu.
    for i in range(6):_bottle(49.11,84.785+i*.117,1.011,i)
    turned(49.074,83.64,F+1.011,((.071,0),(.096,.17),(.092,.19)),PEWTER,10)
    _r(49.074,86.475,1.011,.358,.818,.425,ONYX)
    _r(48.886,86.475,1.025,.024,.789,.387,'metal:392E2B')
    _r(49.023,86.475,1.436,.218,.664,.023,PEWTER)
    for j in range(5):
        _post(49.018,86.272+j*.109,1.46,.043,.059,'DFD7CB',8,bottom=False)
    _r(49.13,84.282,1.011,.341,.332,.335,'382F2C')
    _r(48.992,84.282,1.211,.158,.327,.14,'403531')
    for j in range(2):
        y=82.246+j*.196
        _r(47.159,y,1.106,.127,.166,.011,BRONZE)
        _r(47.166,y,1.117,.014,.157,.257,ONYX)
        _card(47.156,y,1.246,.147,.246,(-1,0),4+j)
    for j in range(3):
        y=86.493+j*.83
        instance('prem.stool',46.718,y,0,_bar_seat,40)
        _block(46.718,y,.465,.465)


def _pendant():
    # A dark brass dome, suspended by fine black flex.
    _post(0,0,3.034,.057,.026,DARK,8,top=False)
    _post(0,0,1.989,.005,1.045,ONYX,5,bottom=False,top=False)
    turned(0,0,F+1.858,((.118,0),(.119,.038),(.103,.085),(.068,.12),(.026,.135)),
           'metal:816149',14)
    _post(0,0,1.85,.103,.008,WARM,14,top=False)


def _stack():
    # Omit the occluded dish bottoms. Use a shared core and exposed rim lines.
    turned(0,0,F+.467,((.101,0),(.115,.012),(.115,.085)),'F0EAE2',10)
    for j in range(1,5):
        _post(0,0,.467+.017*j,.117,.003,'D1BBA4',10,bottom=False,top=False)


def _hot_drinks():
    # Grinder with two hoppers and adjacent touch-operated drink machine.
    for u in (-.221,.211):
        tall=u>0
        body=.745 if tall else .528
        slab(u,-.057,F+.917,.398,.281,body,.032,ONYX,2,base=False)
        slab(u,.099,F+.917,.371,.33,.038,.04,'372F2C',2,base=False)
        _r(u,.152,1.177,.393,.198,body-.26,ONYX)
        _r(u,.253,1.234,.227 if tall else .31,.018,.362 if tall else .175,
           'light:4981A9' if tall else 'light:92B2D6')
        _post(u,.173,1.098,.027,.079,PEWTER,7,top=False)
        _r(u,.178,.956,.31,.179,.008,'615A50')
        for i in range(3):
            for j in range(3 if tall else 2):
                _r(u+(i-1)*(.064 if tall else .084),.266,1.266+j*(.078 if tall else .059),
                   .038,.01,.034,('234262','CFD1C5','905443')[i])
    for s in (-.094,.094):
        turned(-.22+s,-.05,F+1.445,((.043,0),(.074,.055),(.078,.152)),'362820',9)
        _post(-.22+s,-.05,1.597,.082,.016,PEWTER,8,bottom=False)


def _cloche():
    """Roll-top bread case. The clear guard is open at its rear edge."""
    _r(0,0,.917,.604,.437,.097,WALNUT)
    _r(0,0,1.014,.576,.422,.014,PEWTER)
    _r(0,0,1.028,.546,.388,.004,'F9F2E9')
    for i in range(3):
        for j in range(3):
            x,y=(i-1)*.167,(j-1)*.114
            if i==0:
                # Three small folded rolls with tapered ends.
                tube((x-.042,y-.01,F+1.051),(x+.042,y-.01,F+1.051),.021,'BC7830',7)
                tube((x-.023,y,F+1.058),(x+.023,y,F+1.058),.026,'DA9B54',8)
            else:
                turned(x,y,F+1.032,((.029,0),(.042,.018),(.035,.037),(.018,.044)),
                       'B88C62' if i==1 else 'CA8E3E',7)
    def p(s,i):return (s*.289,.206*cos(i*pi/12),F+1.032+.196*sin(i*pi/12))
    for i in range(12):
        quad(p(-1,i),p(1,i),p(1,i+1),p(-1,i+1),GLASS)
        for s in (-1,1):
            tri((s*.289,0,F+1.032),p(s,i),p(s,i+1),GLASS)
    for s in (-1,1):
        _r(s*.053,.214,1.081,.009,.041,.008,PEWTER)
    _r(0,.232,1.079,.108,.009,.012,PEWTER)
    for i in (-1,0,1):
        _r(i*.17,.277,.917,.142,.012,.06,'413632')
        _r(i*.17,.284,.954,.09,.002,.003,'DBC6A7')


def _column_flutes():
    # A continuous fluted veneer around the two round buffet returns.
    for i in range(76):
        def p(j,z,r=.452):
            a=(i+j)*pi/38
            return (r*cos(a),r*sin(a),F+z)
        quad(p(0,0),p(.913,0),p(.913,2.723),p(0,2.723),'DCCCA8')
        quad(p(.913,0),p(1,0),p(1,2.723),p(.913,2.723),'958971')
    for j in range(1,8):
        _post(0,0,.341*j,.455,.003,'B8A58E',32,bottom=False,top=False)


def _return_bin():
    _r(0,0,0,.827,.408,.097,'wall:785546')
    _r(0,0,.097,.864,.43,.513,OAK)
    _r(0,-.146,.61,.854,.136,.268,OAK)
    _r(0,0,.878,.866,.444,.047,MAPLE)
    _r(0,-.21,.925,.855,.023,.043,BRONZE)
    for s in (-1,1):_r(.418*s,0,.61,.026,.428,.268,OAK)
    # Inclined receiver and short black aperture. Lower door and service gap.
    quad((-.404,-.079,F+.812),(.404,-.079,F+.812),(.404,.208,F+.61),(-.404,.208,F+.61),OAK)
    tube((0,.024,F+.711),(0,.045,F+.753),.068,ONYX,12)
    _r(0,.181,.636,.146,.034,.011,COFFEE)
    _r(0,.216,.104,.004,.003,.496,'66452F')


def _food_service():
    _batch('serviceware',34)
    _r(34.8455,79.706,2.717,11.527,.312,.342,LIMESTONE)
    for x in (29.215,40.477):instance('prem.batten',x,79.588,0,_column_flutes,28)
    for x in (28.119,41.472):
        instance('prem.return',x,80.086,0,_return_bin,37)
        _block(x,80.086,.885,.456)
    for i in range(5):
        instance('prem.pendant',33.165+i*.778,78.29,0,_pendant,38)
    for x in (35.57,36.25):
        instance('prem.bread',x,78.49,0,_cloche,22)
    # Chilled juice, ice water and cereals on the far side of the island.
    for x,tone in ((34.37,'A4793A'),(34.68,'BCC9C7'),(34.99,'E3B751')):
        _r(x,78.076,.917,.287,.351,.046,DARK)
        _post(x,78.057,.963,.039,.147,PEWTER,8,bottom=False)
        turned(x,78.057,F+1.11,((.106,0),(.121,.025),(.121,.054)),PEWTER,10)
        _post(x,78.057,1.164,.112,.248,tone,12,bottom=False)
        _post(x,78.057,1.164,.118,.303,GLASS,12,bottom=False,top=False)
        _post(x,78.057,1.467,.124,.024,PEWTER,12,bottom=False)
        _post(x,78.057,1.491,.021,.033,DARK,6,bottom=False)
        _r(x,77.939,1.061,.032,.038,.087,DARK)
    instance('prem.brew',37.223,76.123,0,_hot_drinks,28)
    _equipment()
    for i in range(4):
        for j in range(2):
            _bottle(40.024+j*.142,76.812+i*.128,.917,i+j*4)
    for x in (34.11,34.861,35.612,38.30,39.05):
        slab(x,76.114,F+.917,.639,.385,.079,.039,PEWTER,2,base=False)
        slab(x,76.114,F+.996,.61,.375,.039,.035,'metal:C7BDA8',2,base=False)
        _r(x,76.114,1.035,.13,.037,.052,BRONZE)
        _r(x,76.348,.917,.14,.012,.062,'413632')
    for x in (33.243,33.953,34.641):
        slab(x,78.486,F+.917,.585,.383,.061,.042,WALNUT,2,base=False)
        for i in (-1,0,1):
            for j in (-1,1):
                _r(x+i*.154,78.486+j*.08,.978,.113,.118,.062,
                   ('DEB471','F0D8A7','DB9284')[i+1])
    # Shelves have a 32 cm recess. Keep all rim rings clear of the front lip.
    for x in (33.33,33.63,33.93,34.23,34.53,34.98,35.28,35.58,35.88,36.18):
        instance('prem.plates',x,78.69,0,_stack,23)
    for j in range(6):
        x=30.05+j*1.919
        for i in (-1,0,1):
            instance('prem.plates',x+i*.318,76.216,0,_stack,23)


def _equipment():
    """Buffet corner details documented in IMG_5616-61, -62, -64, -67.
    The appliance shapes and inventory follow the photographed service.
    Exact counter widths and sequence across the photographs are estimates."""
    # Double glass-door refrigerator with four handles, next to two taps.
    _solid(29.463,76.911,.761,1.024,'wall:B18053',2.592)
    _r(29.844,76.911,.086,.031,.937,1.923,'302822')
    _r(29.866,76.911,1.667,.034,.928,.343,'metal:70675D')
    for s in (-1,1):
        y=76.911+.234*s
        for h in (.108,.885):
            _r(29.868,y,h,.057,.461,.765,'metal:91877D')
            _face(29.899,y-.039,h+.131,.213,.522,(1,0),'302F2E')
            _r(29.902,y-.039,h+.147,.004,.187,.493,'405265')
            for u in (.271,.405):
                _face(29.906,y-.039,h+u,.184,.008,(1,0),'75818B')
            _r(29.908,y-.039,h+.132,.005,.209,.519,GLASS)
            _r(29.958,y+.162,h+.16,.028,.034,.408,PEWTER)
            for u in (.178,.536):_r(29.924,y+.162,h+u,.071,.028,.022,PEWTER)
    _block(29.91,76.911,.149,.941)
    # Twin steel dispensers. The tabs are deliberately unbranded.
    for y in (77.79,78.321):
        _r(29.601,y,.917,.299,.437,.707,'metal:827973')
        _r(29.751,y,1.023,.009,.428,.59,'28242A')
        _r(29.788,y,1.006,.186,.438,.029,ONYX)
        kit.block(29.892,y-.193,29.896,y+.193,F)
        for s in (-1,1):
            u=y+.106*s
            _r(29.813,u,1.463,.162,.174,.132,ONYX)
            _face(29.896,u,1.501,.143,.082,(1,0),'C7965A' if s<0 else 'E6D29B')
            _r(29.818,u,1.163,.088,.133,.242,PEWTER)
            _post(29.862,u,1.403,.012,.060,PEWTER,7)
            _r(29.862,u,1.207,.135,.022,.022,DARK)
            kit.block(29.892,u-.012,29.93,u+.012,F)
    # Wall-side espresso machine, the rice dispenser and the recessed soup lids.
    i=len(kit.cur.v)
    _hot_drinks()
    _pivot(i,40.052,78.204,pi*.5)
    kit.block(39.780,77.782,39.8,78.620,F)
    _r(32.306,76.035,.917,.523,.21,.364,PEWTER,top=False)
    _r(32.306,76.154,1.281,.523,.432,.246,'E8E1D7')
    _r(32.306,76.254,1.171,.421,.192,.112,'393539')
    _face(32.306,76.372,1.304,.263,.165,(0,1),'202330')
    _face(32.306,76.374,1.337,.169,.101,(0,1),'light:38527B')
    slab(32.306,76.22,F+.917,.438,.295,.019,.059,'DAD2CB',2,base=False)
    for x in (31.177,31.625,32.998,33.463):
        turned(x,76.104,F+.917,((.146,0),(.145,.015),(.127,.021),(.122,.033)),
               'metal:8E8378',16)
        _r(x,76.1,.950,.195,.01,.005,'metal:524C48')
        _r(x,76.165,.951,.058,.018,.034,'metal:65584A')
        _r(x,76.307,.917,.143,.011,.064,ONYX)
        _face(x,76.315,.953,.081,.005,(0,1),'DFD6C5')


def build():
    _deck()
    _ceiling()
    _portal()
    _reception()
    _access()
    _services()
    _windows()
    _oasis()
    _nest()
    _buffet()
    _terrace()
    _dining()
    _copper()
    _food_service()
    kit.spot('loungePremium','3F · KIX Lounge Premium',21.30,88.67,F,87,-6)
