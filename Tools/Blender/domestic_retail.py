"""KIX T1, post-security domestic market. Metres, +X to the south.

The airport's six original leases were drawn looking the other way:
https://botejyu.co.jp/jp/lib/img/news/220421_JTR_release.pdf#page=2
Rotate that plan 180 degrees. The southbound photo 03_pop5_04 in
References/03_Renovation/Populous_Domestic puts Tabi Nikki on the left.
https://www.aviationwire.jp/archives/263067 (0840, 1062, 0036, 0948)
confirms the 24/25 fork, opposite-facing signs and curved shopfronts.
https://www.fly-kix.jp/efforts/report/article/2022/10/24593/ shows the opening.

The four-bay envelope and north/south openings are fitted to this project's
existing wing and entrance axes. Lease depths, cabinet dimensions, interior
aisles and millwork are estimates, not measured as-built data. The parent
supplies the exterior walls, floor, lounge door and main ceiling at F2+4.8.
"""
from math import pi, sin, cos, hypot, ceil, sqrt, atan2
import kit
from terminal import F2 as F

INK='29282A'
AL='metal:C2C3BD'
BRASS='metal:C8B189'
TRIM='metal:A18C74'
DARK='metal:383538'
WOOD='wall:C89867'
ASH='wall:DEBC95'
WALNUT='wall:93613E'
BEIGE='wall:F1E8D6'
PAPER='F6EFE1'
WARM='light:FFE6C2'
BULB='light:FFF4E2'
CHERRY='wall:AD5437'
LEATHER='98523A'
GLASS='glass:CBE1E4'
SOUTH=(1,0)
NORTH=(-1,0)
AIR=(0,1)
LAND=(0,-1)
# The tilted footprint follows the lease plan. Aisles go BOTH ways around it.
CX,CY,ANGLE=344.95,56.68,.228
CS,SN=cos(ANGLE),sin(ANGLE)
PREFIX='dom.retail.'


def zone(name, far):
    kit.batch(PREFIX+name, far)


def cafe_point(u,v):
    return CX+u*CS-v*SN,CY+u*SN+v*CS


def series(name, points, draw, far, cafe=False):
    """One absolute prototype, then translation-only instances for the baker."""
    zone(name,far)
    x,y=points[0]
    draw(x,y)
    if cafe:
        kit.cur.v=[(*cafe_point(u,v),z) for u,v,z in kit.cur.v]
        x,y=cafe_point(x,y)
    for u,v in points[1:]:
        if cafe:
            u,v=cafe_point(u,v)
        kit.duplicate(PREFIX+name,(u-x,v-y,0),far)


def part(x,y,z,w,d,h,mat,turn=0,base=True):
    """Local z is the bottom edge above the finished floor."""
    kit.box((x,y,F+z+h*.5),(w,d,h),mat,turn,caps=(base and z>.006,True))


def post(x,y,z,h,r,mat,n=10):
    kit.tube((x,y,F+z),(x,y,F+z+h),r,mat,n,caps=(z>.006,True))


def beam(a,b,z,w,h,mat):
    kit.beam((*a,F+z),(*b,F+z),w,h,mat)


def obstacle(x,y,w,d):
    kit.block(x-w/2,y-d/2,x+w/2,y+d/2,F)


def cafe_block(x,y,w,d):
    # Slice long rotated footprints before projection. A single AABB would
    # make the walk camera bump into air by the end of a banquette.
    # At 0.42 m the two staggered side aisles remain connected.
    n=max(1,ceil(w/.42))
    m=max(1,ceil(d/.42))
    dw,dd=w/n,d/m
    for i in range(n):
        for j in range(m):
            a,b=cafe_point(x+(i+.5)*dw-w/2,y+(j+.5)*dd-d/2)
            obstacle(a,b,CS*dw+SN*dd,SN*dw+CS*dd)


def face(x,y,h,w,d,normal,key):
    kit.sign((x,y,F+h),w,d,normal,'dom_'+key)


def tile(x,y,z,w,h,normal,key,i):
    """Centre each crop just inside its own panel to leave a mip gutter."""
    columns,rows={'print_rt_wrap':(6,3),'lit_rt_valance':(4,2),
                  'print_rt_poster':(4,1),'lcd_rt_menu':(3,3)}[key]
    assert 0<=i<columns*rows
    if key=='lit_rt_valance':
        # Fit the printed area inside each housing. In particular the
        # low, wide two-sided island must not stretch Japanese lettering.
        ratio=(116*.964)/(32*.948)
        w,h=min(w,h*ratio),min(h,w/ratio)
    u,v=i%columns,i//columns
    a,b=normal
    def p(s,t):
        return x-b*w*s,y+a*w*s,F+z+h*t
    kit.cur.uv[len(kit.cur.f)]=[((u+s)/columns,1-(v+t)/rows)
                                for s,t in ((.018,.974),(.982,.974),(.982,.026),(.018,.026))]
    kit.quad(p(-.5,-.5),p(.5,-.5),p(.5,.5),p(-.5,.5),'sign:dom_'+key)


def side(p,q,lo,hi,mat):
    kit.quad((*p,F+lo),(*q,F+lo),(*q,F+hi),(*p,F+hi),mat)


def panel(a,b,c,d,z,mat):
    kit.quad((*a,F+z),(*b,F+z),(*c,F+z),(*d,F+z),mat)


def arc(x,y,rx,ry,i,j,n):
    return [(x+rx*cos(i+(j-i)*k/n),y+ry*sin(i+(j-i)*k/n)) for k in range(n+1)]


def bent(p,q,z,h,mat,ends=False,covered=False):
    """Closed section along paired CAD curves, no intersecting box ends."""
    for a,b,c,d in zip(p,p[1:],q[1:],q):
        side(a,b,z,z+h,mat)
        side(c,d,z,z+h,mat)
        if not covered:
            panel(a,b,c,d,z+h,mat)
            # Floor and 6 mm inlays already close the bottoms of skirtings.
            if z>.006:
                panel(d,c,b,a,z,mat)
    if ends is True or ends=='start':
        side(q[0],p[0],z,z+h,mat)
    if ends is True or ends=='finish':
        side(p[-1],q[-1],z,z+h,mat)


def cap(x,y,z,rx,ry,mat,n=48,down=False):
    ring=arc(x,y,rx,ry,0,2*pi,n)
    for a,b in zip(ring,ring[1:]):
        if down:
            a,b=b,a
        kit.tri((*a,F+z),(*b,F+z),(x,y,F+z),mat)


def globe(x,y,z,r,mat,n=10):
    # Revolved opaline diffuser. Poles are single vertices, seams are smooth.
    vertices=[(x,y,F+z-r)]
    faces=[]
    for j in range(1,6):
        a=j*pi/6-pi/2
        start=len(vertices)
        vertices.extend((x+r*cos(a)*cos(i*2*pi/n),y+r*cos(a)*sin(i*2*pi/n),
                         F+z+r*sin(a)) for i in range(n))
        for i in range(n):
            p,q=start+i,start+(i+1)%n
            faces.append((0,q,p) if j==1 else (p-n,q-n,q,p))
    top=len(vertices)
    vertices.append((x,y,F+z+r))
    faces.extend((top-n+i,top-n+(i+1)%n,top) for i in range(n))
    kit.cur.add(vertices,faces,mat,len(faces))


def till(x,y,z,s):
    # Receipt printer, customer display, card terminal and the pin pad.
    part(x,y,z,.30,.21,.049,INK)
    part(x,y,z+.049,.072,.066,.18,DARK)
    part(x,y,z+.16,.347,.068,.212,DARK)
    part(x,y+.036*s,z+.173,.323,.009,.188,'203644')
    for j,w in enumerate((.17,.226,.132)):
        part(x-.025,y+.042*s,z+.217+j*.042,w,.004,.008,'86D3D5')
    part(x+.255,y,z,.122,.188,.143,INK)
    part(x+.255,y+s*.08,z+.125,.085,.021,.071,PAPER)
    part(x-.23,y+s*.048,z,.113,.163,.064,'52555A')
    part(x-.23,y+s*.071,z+.064,.084,.061,.007,'304E5D')


def downlights(label,locations,ceiling):
    zone('lights.'+label,61)
    for x,y in locations:
        post(x,y,ceiling-.031,.029,.098,AL,12)
        post(x,y,ceiling-.039,.008,.072,BULB,12)


def directions():
    # Respect the black suspended boxes over the circulation axes. In
    # particular, 211/212 belong with 24/25 and the turn is BEFORE the café.
    zone('way',130)
    for x,y,w,h,normal,front,back in (
            (330.22,52.01,4.20,.84,NORTH,'split','arrivals'),
            (335.2,68.30,3.15,.666,LAND,'bus','arrivals'),
            (356.37,63.09,3.90,.809,NORTH,'south','return'),
            (369.45,65.33,3.72,.75,NORTH,'south','arrivals')):
        a,b=normal
        z=3.06+h/2
        kit.lightbox((x,y,F+z),w,h,normal,'dom_way_rt_'+front,
                     'dom_way_rt_'+back,.176,.023)
        for s in (-1,1):
            u,v=x+b*s*w*.358,y-a*s*w*.358
            post(u,v,z+h/2,4.78-z-h/2,.016,DARK,6)
            post(u,v,4.78,.02,.083,AL)


def stone_border(points):
    """Broken-up stone border just outside the tenant's flush floor finish.

    See the restaurant operator's views 2–6 and IMG_7783 at the Lawson
    threshold. The rectangular accents vary in colour and length. Their
    exact joints are inferred. The single walk plane belongs to the shell.
    """
    palette=('655C51','E4D6B7','AB8660','DFC790','8B8478','CEAD81',
             'D8D2C6','8E7252','D5C09E','675C57','A49788','BDAD92')
    for (x,y),(u,v) in zip(points,points[1:]):
        side((x,y),(u,v),0,.006,TRIM)
        if abs(x-u)<.20:
            continue
        length=hypot(u-x,v-y)
        n=round(length/.326)
        dx,dy=(u-x)/length,(v-y)/length
        # The concave Lawson run is on the orthogonal floor grid. Following
        # each local normal there would cause overlapping tiles at its joints.
        orthogonal=0<=dy<.27 and dx>0
        def outside_cafe(px,py):
            a=(px-CX)*CS+(py-CY)*SN
            b=(py-CY)*CS-(px-CX)*SN
            return (a/9.80)**2+(b/5.31)**2>1
        for i in range(n):
            j=round(x*3.1)+i
            swatch=(j*37+j*j*5) % 17
            inset=.018+.115*(swatch%3)
            start=(i+.01)*length/n
            for row in range(3):
                width=.315*(1+(swatch+row+j%2)%2)
                def end(a,b):
                    if orthogonal:
                        return x+dx*a,y+dy*start-b
                    return x+dx*a+dy*b,y+dy*a-dx*b
                p=[end(a,b) for a,b in ((start,inset),(start,inset+width),
                   ((i+.99)*length/n,inset+width),((i+.99)*length/n,inset))]
                if (row==0 or (swatch+row)%3) and all(outside_cafe(*q) for q in p):
                    panel(*p,.005,'floor:'+palette[(swatch+row*5+j)%len(palette)])
                inset+=width+.005


def oak_inlay():
    """Parallel boards clipped at two ellipses, with staggered end joints."""
    palette=('CBA578','B79572','D9B98E','AC815A','E5CDA6','C6986E')
    # Include exact tangent lines where a board changes from two strips into
    # one. Pinched ends use one triangle, avoiding zero-area quads.
    cuts=sorted({-8.65,8.65}|{round(j*9.73/70,7) for j in range(-70,71)})
    for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
        def point(x,r):
            return (4.15+1.08*r)*sqrt(max(0.,1-(x/(8.65+1.08*r))**2))
        ia,ib=point(a,0),point(b,0)
        oa,ob=point(a,1),point(b,1)
        def strip(y,z,u,v,mat):
            if y==u:
                kit.tri((a,y,F+.006),(b,z,F+.006),(b,v,F+.006),mat)
            elif z==v:
                kit.tri((a,y,F+.006),(b,z,F+.006),(a,u,F+.006),mat)
            else:
                panel((a,y),(b,z),(b,v),(a,u),.006,mat)
        if ia or ib:
            strip(-ia,-ib,ia,ib,'D8CCC0')
        for s in (-1,1):
            start=0
            while start<1:
                stop=min(1.,start+.54+.04*((j*11+s*7)%9))
                l,r=(start,stop) if s>0 else (stop,start)
                k=(j*7+j//5+s*13+int(start*7))%len(palette)
                strip(s*(ia+l*(oa-ia)),s*(ib+l*(ob-ib)),
                      s*(ia+r*(oa-ia)),s*(ib+r*(ob-ib)),palette[k])
                start=stop


def cafe_deck(x,y):
    # LUCK LAND, the actual fit-out contractor, photos 01 through 05:
    # https://www.luckland.co.jp/result/stores/restaurant/2210_saintmarccafe_kansai_airport/
    # Beech inlay, inner ceramic field, rim-light and a separate cloud of
    # mortised timber blades. Both sides of the café can be approached.
    rx,ry=9.26,4.71
    oak_inlay()
    # At the entry the contrasting mosaic band ends at the front of the till.
    part(-1.8,2.24,.007,1.59,2.77,.003,'423C39',base=False)
    part(-1.8,2.24,.010,1.37,2.58,.002,'E4DACE',base=False)
    for i in range(-3,4):
        for j in range(-6,7):
            u,v=-1.8+i*.19,2.24+j*.19
            panel((u-.069,v),(u,v-.069),(u+.069,v),(u,v+.069),.013,'7D7771')

    outer=arc(0,0,rx,ry,0,2*pi,96)
    inner=arc(0,0,rx-1.56,ry-1.56,0,2*pi,96)
    bent(outer,inner,3.635,.174,BEIGE)
    cap(0,0,3.661,rx-1.56,ry-1.56,'EEEAE3',96,True)
    cap(0,0,3.809,rx-1.56,ry-1.56,BEIGE,96)
    bent(arc(0,0,rx+.018,ry+.018,0,2*pi,96),outer,3.745,.043,WARM)
    for i in range(152):
        t=2*pi*i/152
        c,s=cos(t),sin(t)
        beam(((rx-1.61)*c,(ry-1.61)*s),((rx+.075)*c,(ry+.075)*s),
             3.52,.053,.23,('wall:D2A274','wall:DEB68C','wall:CC9F70')[i%3])
    # Coffered interior, visible when stepping into the order queue.
    for i in range(-3,4):
        u=i*1.96
        part(u,0,3.612,.087,6.26*sqrt(1-(u/7.65)**2),.049,WALNUT)
        for v in (-1.53,1.53):
            if abs(u)<5.9:
                post(u,v,3.809,.991,.034,AL,8)
    for v in (-1.73,0,1.73):
        part(0,v,3.587,15.31*sqrt(1-(v/3.14)**2),.084,.025,WALNUT)


def cafe_edge(x,y):
    # Split the low upholstered outer wall at the order passage, then
    # transition to the see-through black rail around the south-facing tip.
    for t0,t1,count,solid,end in ((-.87,1.60,32,False,'finish'),(1.92,3.56,29,True,'start'),
                                  (3.56,2*pi-.87,23,False,False)):
        r=arc(0,0,8.65,4.15,t0,t1,count)
        def ring(delta):
            return arc(0,0,8.65+delta,4.15+delta,t0,t1,count)
        if solid:
            bent(r,ring(-.105),.006,1.029,WOOD,True)
            bent(ring(.006),ring(-.075),1.035,.029,WARM,True)
            for a,b in r[1:-1]:
                part(a,b,.052,.019,.026,.954,WALNUT)
        else:
            for h in (.113,.568):
                bent(ring(.014),ring(-.014),h,.024,DARK,end)
            for a,b in r[::2]:
                post(a,b,.006,1.058,.021,DARK,6)
        bent(ring(.042),ring(-.071),1.064,.062,WALNUT,end)
        for a,b in zip(r,r[1:]):
            cafe_block((a[0]+b[0])/2,(a[1]+b[1])/2,abs(b[0]-a[0])+.12,
                       abs(b[1]-a[1])+.12)


def cafe_order(x,y):
    # Brown roll-top partitions frame a luminous pastry vitrine and a run
    # of three digital menu panels, as seen in the contractor's second view.
    part(-1.87,-.73,.006,5.73,.88,3.655,'wall:999085')
    part(-1.87,-1.183,.006,5.73,.026,1.07,WALNUT)
    for i in range(22):
        part(-4.55+i*.253,-1.21,.006,.022,.035,1.062,WOOD)
    for i in range(4):
        u=-4.01+i*1.39
        part(u,-1.214,1.60,.62,.039,.845,INK)
        part(u,-1.237,1.64,.56,.007,.765,PAPER)
        tile(u,-1.243,2.025,.47,.625,LAND,'print_rt_poster',i%2)
    for s in (-1,1):
        u=-1.87+s*2.69
        part(u,.03,.006,.39,1.25,3.655,'wall:66615B')
        part(u,.664,.006,.394,.028,3.63,'wall:867E74')
        # The medallions are cylinders with a cropped graphic on the end.
        a=(u,.685,F+2.23)
        b=(u,.733,F+2.23)
        kit.tube(a,b,.168,BRASS,20)
        disc_logo(u,.735,2.23,.157,AIR)
    part(-1.87,.16,.006,4.97,.91,.848,CHERRY)
    part(-1.87,.16,.854,5.03,.93,.072,'F5E9D9')
    part(-1.87,.625,.788,4.95,.025,.036,WARM)
    for i in range(3):
        a=-3.023+1.155*i
        part(a,.513,2.142,1.148,.092,.668,DARK)
        tile(a,.564,2.476,1.106,.624,AIR,'lcd_rt_menu',3+i)
        post(a,.491,2.81,.851,.023,DARK)
    # Staggered syrup bottles on the illuminated shelf behind the till,
    # the stainless backsplash and paper-cup rack in LUCK LAND view 02.
    part(-1.441,-.264,.926,3.923,.052,1.257,'metal:BFB5A8')
    for j in range(6):
        part(-1.441,-.235,1.096+.186*j,3.917,.009,.008,TRIM)
    part(-1.04,-.082,1.619,2.955,.333,.049,WOOD)
    part(-1.04,.038,1.596,2.873,.037,.023,WARM)
    for i in range(15):
        u=-2.351+.172*i
        h=.164+.013*(i%3)
        post(u,-.071,1.668,h,.051,'66402C',8)
        post(u,-.071,1.668+h,.063,.023,'46392D',8)
        post(u,-.071,1.731+h,.019,.025,TRIM,8)
        post(u,-.071,1.704,.072,.052,(PAPER,'D4A45F','F6E3AD')[i%3],8)
    for k in range(3):
        u=-2.815-k*.151
        post(u,.184,.926,.372-.034*k,.061,PAPER,12)
        for j in range(8):
            post(u,.184,1.271-.034*k-.024*j,.009,.064,'D4C7B7',10)
    part(-.216,-.108,.926,.704,.201,.238,'535056')
    for j in range(5):
        part(-.496+.14*j,-.062,1.164,.111,.034,.093+.025*(j%2),PAPER)
    # Side coffee brewer with hopper and drip tray.
    part(-3.88,.081,.926,.604,.541,.418,'metal:555453')
    part(-3.88,.315,1.32,.62,.139,.126,AL)
    part(-3.88,.437,.926,.548,.167,.049,AL)
    for i in (-1,1):
        u=-3.88+.151*i
        post(u,.066,1.344,.257,.107,'503629')
        post(u,.066,1.601,.033,.115,INK)
        post(u,.396,1.228,.105,.025,DARK,8)
        post(u,.431,.976,.139,.065,PAPER)
    # Shelf, side glazing and framed pastry doors.
    part(-1.78,.527,.581,1.79,.55,.092,AL)
    part(-1.78,.533,1.298,1.79,.57,.066,AL)
    part(-1.78,.527,.928,1.74,.52,.032,AL)
    for u in (-2.655,-.905):
        part(u,.52,.674,.039,.53,.624,DARK)
    side((-.929,.812),(-2.63,.812),.673,1.298,GLASS)
    for u in (-2.52,-2.23,-1.94,-1.65,-1.36,-1.07):
        for j in range(2):
            h=.968+.141*j
            part(u,.666,h-.011,.251,.211,.021,PAPER)
            for k in (-1,0,1):
                part(u+.057*k,.67-.035*abs(k),h+.01,.053,.105,.052,
                     ('B86D36','D9A050')[j],k*.32)
    till(-.305,.361,.926,1)
    # Suspended brand rail and lamps over the ordering aisle.
    for q in (-1,1):
        for v in (1.04,2.62):
            u=-1.8+q*1.48
            post(u,v,2.593,1.068,.011,INK,6)
            globe(u,v,2.48,.119,'light:FFF8E6')
        post(-1.8+q*.78,1.83,2.996,.665,.012,DARK,6)
    kit.lightbox((-1.80,1.83,F+2.802),2.16,.389,AIR,
                 'dom_lit_rt_marc',None,.087,.01)
    # Leave both lateral exits between the counter and the fins. The return
    # beside the order queue is also the entrance to the seating bays.
    for u in (-2.81,-.79):
        part(u,2.783,.006,.088,1.73,1.03,WOOD)
        part(u,2.783,1.036,.113,1.73,.022,WARM)
        part(u,2.783,1.058,.139,1.76,.047,WALNUT)
        for j in range(6):
            part(u,1.962+j*.327,.029,.105,.032,1.007,WALNUT)
        for h in (.294,.624):
            part(u,2.783,h,.111,1.731,.028,WALNUT)
        cafe_block(u,2.783,.139,1.76)
    # Include the picture rail on the rear wall. The display case projects
    # past the counter, but only across its own 1.79 m of frontage.
    cafe_block(-1.87,-.284,5.778,1.932)
    cafe_block(-1.78,.672,1.796,.30)
    # Copper-clad structural drum and its stainless plinth.
    post(-7.61,-1.70,.006,.165,.404,AL,20)
    post(-7.61,-1.70,.171,3.462,.399,CHERRY,20)
    for h in (1.25,2.48):
        post(-7.61,-1.70,h,.018,.404,INK,20)
    cafe_block(-7.61,-1.70,.797,.797)
    # The illuminated +R medallion on the short end faces the travelator.
    for s in (-1,1):
        u=-1.87+s*2.865
        kit.tube((u,.0,F+2.286),(u+.068*s,0,F+2.286),.274,BRASS,28)
        disc_logo(u+.074*s,0,2.286,.251,(s,0))


def disc_logo(x,y,z,r,n):
    for i in range(20):
        a,b=i*pi/10,(i+1)*pi/10
        kit.cur.uv[len(kit.cur.f)]=[(.5,.5),(.5+.5*cos(a),.5+.5*sin(a)),
                                   (.5+.5*cos(b),.5+.5*sin(b))]
        def point(t):
            return (x-n[1]*r*cos(t),y+n[0]*r*cos(t),F+z+r*sin(t))
        kit.tri((x,y,F+z),point(a),point(b),'sign:dom_lit_rt_medallion')


def chair(x,y,dx,dy,tone,frame,soft=False):
    """Back towards (dx,dy). Tapered feet, scooped rail and separate upholstery."""
    angle=atan2(-dx,dy)
    def point(a,b,z):
        return x+dy*a+dx*b,y-dx*a+dy*b,F+z
    part(x,y,.412,.425,.401,.061,tone,angle)
    for i in (-1,1):
        for j in (-1,1):
            kit.beam(point(i*.177,j*.171,.006),point(i*.156,j*.148,.412),
                     .026,.026,frame)
        kit.beam(point(i*.166,.169,.465),point(i*.175,.213,.801),.028,.027,frame)
    part(x+dx*.206,y+dy*.206,.664,.402,.042,.154,tone if soft else frame,angle)
    if soft:
        for i in (-1,1):
            part(x+dy*i*.195+dx*.018,y-dx*i*.195+dy*.018,.473,.049,.37,.128,tone,angle)


def bistro(x,y,cross=False):
    post(x,y,.006,.027,.195,DARK)
    post(x,y,.033,.653,.029,DARK)
    post(x,y,.686,.049,.248,INK if cross else PAPER,16)
    for s in (-1,1):
        dx,dy=(s,0) if cross else (0,s)
        chair(x+dx*.446,y+dy*.446,dx,dy,LEATHER if cross else (INK if s>0 else '89776D'),
              DARK,cross)


def stools(x,y):
    post(x,y,.714,.056,.174,'513932',12)
    for side_x in (-1,1):
        for side_y in (-1,1):
            kit.beam((x+.151*side_x,y+.151*side_y,F+.006),
                     (x+.092*side_x,y+.092*side_y,F+.715),.024,.022,DARK)
    for s in (-1,1):
        part(x+s*.126,y,.235,.023,.273,.024,DARK)
        part(x,y+s*.126,.235,.236,.023,.024,DARK)


def cafe_booth(x,y):
    part(x,y,.006,3.916,.82,.318,'684934')
    part(x,y,.324,4.03,1.014,.131,LEATHER)
    part(x,y,.455,4.01,.148,.477,LEATHER)
    for i in range(-2,3):
        part(x+.666*i,y,.455,.009,.152,.457,'8A4B3A')


def booth_place(x,y):
    for s in (-1,1):
        post(x,y+s*.802,.006,.018,.187,DARK)
        post(x,y+s*.802,.024,.659,.024,DARK,8)
        post(x,y+s*.802,.683,.051,.248,'E4D3C0',14)
        chair(x,y+s*1.241,0,s,'453934',DARK)


def cafe():
    # 93 covers, the airport's published total (d079). Positions per type
    # are fitted. Two ways around the seating plus a distinct order aisle.
    for label,draw,far in (('deck',cafe_deck,102),('edge',cafe_edge,83),
                          ('order',cafe_order,65)):
        series('cafe.'+label,[(0,0)],draw,far,True)
    pairs=[(-4.067+i*.62,-2.899) for i in range(14)]
    pairs.extend([(-4.72+i*.64,2.62) for i in range(3)])
    pairs.extend([(-.204+i*.652,2.931) for i in range(7)])
    ends=[(u,-1.05+i*.731) for i,u in enumerate((-7.22,-7.52,-7.52,-7.22))]
    ends.extend([(6.94,-1.26+i*.84) for i in range(4)])
    pairs.append((7.943,0))
    high=[(-5.374,-.705+i*.72) for i in range(3)]
    booth=[(2.19+.643*i,0) for i in range(6)]
    for label,pts,draw,w,d in (('twin',pairs,bistro,.497,1.361),
                               ('club',ends,lambda x,y:bistro(x,y,True),1.361,.497),
                               ('bar',high,stools,.351,.351),
                               ('lounge',booth,booth_place,.5,2.92)):
        series('cafe.'+label,pts,draw,46,True)
        for a,b in pts:
            if label!='lounge':
                cafe_block(a,b,w,d)
    series('cafe.sofa',[(3.798,0)],cafe_booth,60,True)
    # One continuous booth bank. Inter-seat gaps are narrower than a player.
    cafe_block(3.798,0,4.03,2.92)
    def bar(x,y):
        part(x,y,.006,.162,2.143,.993,CHERRY)
        part(x-.044,y,.999,.441,2.199,.061,WALNUT)
        part(x-.18,y,.958,.039,2.114,.041,WARM)
    series('cafe.perch',[(-4.823,0)],bar,52,True)
    cafe_block(-4.867,0,.441,2.199)
    downlights('island',[cafe_point(u,v) for u in (-5.22,-2.64,0,2.64,5.22)
                         for v in (-1.43,1.43)],3.661)


def dining_room():
    # The restaurant operator's own photos 1–7: both fronts share a kitchen
    # and its 135 places. The light meal counter has a bank of display plates.
    # https://botejyu.co.jp/shop_detail/shop_botejyu1946/
    # https://www.kansai-airport.or.jp/dine/d081
    zone('osaka.shell',101)
    def edge(d):
        return ([(374.36,61.10+d)]
                +arc(364,51,10.1+d,10.1+d,pi/2,pi,26)
                +[(353.9-d,45.06)])
    mouth=edge(0)
    outline=mouth+[(374.36,45.06),mouth[0]]
    for a,b in zip(outline,outline[1:]):
        kit.tri((364,51,F+3.276),(*b,F+3.276),(*a,F+3.276),'EEE0CF')
        kit.tri((364,51,F+3.83),(*a,F+3.83),(*b,F+3.83),BEIGE)
        kit.tri((364,51,F+.006),(*a,F+.006),(*b,F+.006),'floor:95806D')
    stone_border(mouth)
    bent(mouth,edge(-.156),3.276,.554,TRIM,True,covered=True)
    bent(edge(-.008),edge(-.124),3.83,.034,WARM,True)
    bent(edge(.014),edge(-.025),3.276,.037,BRASS,True)
    # Fascia letters conform approximately to the centre of each shop sign.
    face(365.20,61.12,3.54,3.09,.526,AIR,'lit_rt_jtr')
    face(371.88,61.12,3.54,2.31,.511,AIR,'lit_rt_bote')
    face(353.878,49.37,3.54,2.31,.511,NORTH,'lit_rt_bote')
    # Open, waist-high rail at the seating corner. No fictitious glass wall.
    def corner(d):
        return arc(364,51,10.06+d,10.06+d,2.24,pi,23)+[(353.94-d,45.084)]
    for z,h,w,m in ((.044,.033,.021,DARK),(.94,.065,.082,WOOD)):
        bent(corner(w),corner(-w),z,h,m,True)
    run=corner(0)
    for a,b in zip(run,run[1:]):
        kit.block(min(a[0],b[0])-.084,min(a[1],b[1])-.084,
                  max(a[0],b[0])+.084,max(a[1],b[1])+.084,F)
    for x,y in run[:-1:2]+[run[-2]]+[(353.94,50-j*1.18) for j in range(5)]:
        part(x,y,.006,.037,.037,.934,DARK)
    part(364.18,45.116,.006,20.286,.103,3.27,WOOD)
    part(364.18,45.173,.006,20.286,.025,.162,'674C3B')
    part(364.18,45.204,3.112,20.286,.079,.045,WARM)
    for i in range(17):
        part(354.49+i*1.21,45.173,.168,.012,.018,2.943,'A87B53')
    # Horizontal wainscot below the reliefs, as seen behind the benches
    # in views 6 and 7 of the Botejyu gallery.
    for j in range(6):
        part(364.18,45.208,.147+.107*j,20.252,.041,.102,WALNUT)
    part(364.18,45.227,.784,20.263,.096,.039,ASH)
    kit.block(354.037,45.,374.39,45.292,F)
    part(374.301,52.998,.006,.103,15.89,3.27,WALNUT)
    part(374.224,51.638,.006,.051,12.723,.151,'4B3529')
    part(374.215,51.638,3.115,.068,12.724,.046,WARM)
    for i in range(13):
        part(374.242,45.364+i*1.031,.157,.013,.016,2.958,WOOD)
    kit.block(374.196,45.053,374.4,60.95,F)
    for x,y in ((363.87,47.88),(363.87,53.18)):
        part(x,y,.006,.673,.673,3.271,WALNUT)
        part(x,y,1.089,.691,.691,2.187,BEIGE)
        for s in (-1,1):
            face(x,y+s*.352,2.15,.618,.139,(0,s),'lit_rt_bote')
        obstacle(x,y,.699,.699)
    pine(358.38)
    pine(369.0)
    # The seven light-meal stools face an inset rack of porcelain plates.
    part(372.005,58.291,.006,4.412,.222,3.27,WALNUT)
    part(372.005,58.417,.006,4.40,.066,2.498,'453327')
    for j in range(2):
        for k in range(7):
            u=370.216+k*.593
            z=1.510+j*.627
            kit.tube((u,58.426,F+z),(u,58.502,F+z),.214,'E0BD8B',16)
            kit.tube((u,58.502,F+z),(u,58.510,F+z),.182,'F1E7D1',16)
            kit.tube((u,58.511,F+z),(u,58.514,F+z),.007+.019*(k%3),'BB9073',8)
    for z in (1.174,1.823,2.456):
        part(372.005,58.504,z,4.35,.113,.044,WOOD)
    part(372.005,58.761,.984,4.40,.605,.072,WOOD)
    for u in (369.98,372.,374.056):
        part(u,58.759,.006,.079,.482,.978,DARK)
    # White noren on the gate-26 end of the divided snack counter,
    # visible in IMG_7788. Tie the flanking panels away from the entry.
    beam((371.062,60.772),(374.239,60.772),3.051,.038,.039,TRIM)
    for u in (371.103,374.20):
        post(u,60.772,3.071,.205,.014,AL)
    for j in range(5):
        u=371.444+j*.60
        slip=(j-2)*.069
        for strip in (-1,1):
            right=u+strip*.281
            kit.quad((u+slip,60.817,F+1.024),(right+slip*.52,60.762,F+1.024),
                     (right,60.772,F+3.05),(u,60.791,F+3.05),'F6F0E9')
    face(372.644,60.825,2.012,.488,1.678,AIR,'print_rt_noren')
    kit.block(371.061,60.743,374.217,60.836,F)
    kit.block(369.795,58.172,374.21,59.082,F)
    series('osaka.perch',[(370.219+.593*i,59.422) for i in range(7)],stools,48)
    for i in range(7):
        obstacle(370.219+.593*i,59.422,.352,.352)

    centers=[(355.591+2.117*i,46.622+2.597*j)
             for i in (0,1,2,3,5,6,7,8) for j in range(4)]
    series('osaka.four',centers,dining_table,63)
    for x,y in centers:
        obstacle(x,y,1.243,1.692)
    series('osaka.pendants',centers[1::2],lantern,62)
    downlights('osaka',[(x,y) for x in (356.54,360.79,366.98,371.218)
                         for y in (46.625,49.206,51.801,54.402,56.478)],3.276)


def pine(x):
    """Copper trunk with separate tiers of hammered green foliage."""
    nodes=[(1.99,.83),(1.46,1.22),(1.18,1.91),(.51,2.14),
           (.11,2.53),(-.71,2.64),(-2.21,2.22)]
    for i,((a,z),(b,h)) in enumerate(zip(nodes,nodes[1:])):
        kit.beam((x+a,45.207,F+z),(x+b,45.207,F+h),.044,.26-i*.036,'metal:845036')
    for j,(u,z) in enumerate(((-2.12,2.22),(-1.29,2.39),(-.53,2.70),(.398,2.525),
                              (1.595,2.481),(.902,1.99),(.251,1.883),(-1.33,1.856))):
        kit.beam((x+u*.57,45.223,F+z-.15),(x+u,45.246,F+z),.044,.047,'86593C')
        for i in range(3):
            center=(x+u+(i-1)*.221,45.269+i*.011,F+z+.087*(i%2))
            for k in range(7):
                def leaf(n):
                    return (center[0]+.294*cos(n*2*pi/7),center[1]-.015,
                            center[2]+.141*sin(n*2*pi/7))
                kit.tri(center,leaf(k+1),leaf(k),('metal:207966','metal:286750',
                        'metal:3A8C71')[(j+k//2)%3])


def dining_table(x,y):
    for j in (-1,1):
        part(x+j*.34,y,.006,.351,.473,.032,DARK)
        part(x+j*.34,y,.038,.076,.097,.649,DARK)
        for i in (-1,1):
            chair(x+j*.322,y+i*.589,0,i,'BCAA91',WALNUT)
    part(x,y,.687,1.246,.703,.058,ASH)
    # Timber caddy, chopsticks, two condiment bottles, removable lid.
    part(x+.477,y,.745,.226,.13,.122,WALNUT)
    for i in (-1,1):
        post(x+.482+i*.051,y,.867,.062,.034,'664238',8)
        post(x+.482+i*.051,y,.929,.029,.022,INK if i==1 else 'AE4237',8)
    part(x+.37,y,.745,.055,.107,.182,'714729')
    for i in range(4):
        post(x+.37,y-.034+i*.021,.927,.081,.006,'DAB78B',5)


def lantern(x,y):
    post(x,y,2.823,.453,.008,INK,6)
    globe(x,y,2.603,.224,'light:FFE2BB',12)
    for j in range(5):
        a=j*pi/5
        for i in range(12):
            def at(k):
                t=k*pi/6
                return (x+.227*sin(t)*cos(a),y+.227*sin(t)*sin(a),F+2.603+.227*cos(t))
            kit.beam(at(i),at(i+1),.006,.006,'CCA07B')


def open_kitchen():
    """Japan Traveling Restaurant and Botejyu share a visible hot line."""
    zone('osaka.griddle',72)
    x=364.57
    # Back of house: stainless steel hot line, tile, twin extractors, heat lamps.
    part(x,57.074,.006,8.15,.17,3.27,'wall:CEAC83')
    part(x,56.979,.006,8.15,.020,1.039,WALNUT)
    part(x,56.967,1.045,8.15,.044,.044,ASH)
    for i in range(10):
        part(x+(i-4.5)*.806,56.986,1.089,.013,.015,2.171,WOOD)
    for i in range(2):
        u=x+(-1 if not i else 1)*2.016
        part(u,56.961,1.241,.872,.052,1.041,TRIM)
        part(u,56.931,1.268,.814,.011,.986,PAPER)
        tile(u,56.922,1.769,.619,.849,LAND,'print_rt_poster',2+i)
    part(x,57.601,.006,8.115,.868,.867,AL)
    part(x,57.614,.873,8.146,.898,.063,'metal:7D8284')
    for j in range(8):
        part(x,57.167,.968+j*.159,8.06,.011,.012,AL)
    for j in range(10):
        u=x+(j-4.5)*.792
        part(u,57.871,1.956,.76,.702,.285,AL)
        part(u,58.226,2.035,.634,.028,.119,'metal:666B6D')
        part(u,58.229,1.968,.68,.041,.035,BULB)
        if j%3==1:
            post(u,57.775,.936,.171,.17,'metal:979C9F')
            post(u,57.775,1.107,.031,.174,AL)
            post(u,57.775,1.138,.048,.038,DARK)
        else:
            part(u,57.778,.936,.57,.405,.027,INK)
            for k in range(3):
                post(u-.17+.167*k,57.753,.963,.027,.075,'B6612E')
        part(u,58.03,.25,.764,.035,.534,'metal:92989B')
        part(u,58.069,.719,.228,.053,.022,DARK)
    # Curved point-of-sale projection, double-sided end counters.
    for s in (-1,1):
        u=x+s*3.91
        part(u,58.84,.006,.352,3.443,1.035,WOOD)
        part(u,58.84,1.041,.425,3.468,.064,PAPER)
        part(u,58.8565,2.112,.365,3.395,1.164,WALNUT)
        for j in range(3):
            v=57.695+j*1.123
            part(u+s*.189,v,2.159,.043,1.112,.667,DARK)
            tile(u+s*.214,v,2.488,1.063,.603,(s,0),'lcd_rt_menu',(8,7,6)[j])
        for j in range(5):
            part(u,57.23+j*.796,1.105,.071,.059,1.007,DARK)
        side((u,57.2),(u,60.41),1.12,2.102,GLASS)
        part(u,58.84,1.652,.069,3.35,.034,DARK)
    part(x,60.086,.006,7.42,.644,1.033,WOOD)
    part(x,60.084,1.039,7.42,.676,.066,PAPER)
    # Stop the soffit flush against the inside faces of both returns.
    part(x,60.146,2.112,2*3.91-.365,.552,1.164,WOOD)
    for j in range(7):
        u=x+(j-3)*1.05
        part(u,60.448,2.147,1.043,.072,.665,INK)
        tile(u,60.488,2.479,1.01,.607,AIR,'lcd_rt_menu',(8,6,1,2,0,7,8)[j])
    side((368.268,60.127),(360.87,60.127),1.111,2.112,GLASS)
    for j in range(9):
        part(x+(j-4)*.924,60.127,1.105,.048,.067,1.007,DARK)
    part(x,60.127,1.646,7.451,.069,.032,DARK)
    def front(d):
        return [(x+3.68-i*.46,60.989-.026*(3.68-i*.46)**2+d) for i in range(17)]
    bent(front(0),front(-.469),.006,.89,WOOD,True)
    bent(front(.015),front(-.31),.896,.032,WARM,True)
    bent(front(.026),front(-.485),.928,.066,PAPER,True)
    for k in (-1,1):
        till(x+k*.485,60.72,.994,1)
    kit.block(x-4.125,56.92,x+4.125,60.578,F)
    for a,b in zip(front(.025),front(.025)[1:]):
        kit.block(b[0],min(a[1],b[1])-.5,a[0],max(a[1],b[1]),F)
    # Clip board and timber slat return by the two entries.
    part(369.91,60.246,.006,.756,.183,2.882,INK)
    tile(369.91,60.343,1.618,.664,.912,AIR,'print_rt_poster',2)
    # part() takes the bottom edge. Leave 5 mm of frame on each side.
    for z in (1.618-.456-.005-.032,1.618+.456+.005):
        part(369.91,60.347,z,.664,.027,.032,AL)
    obstacle(369.91,60.246,.756,.231)
    # Take-away counter at the other end, set back behind the circulation arc.
    part(358.572,58.096,.006,1.699,.712,.893,ASH)
    part(358.572,58.1,.899,1.744,.731,.049,PAPER)
    for i in range(3):
        part(358.572,57.849,.949+.502*i,1.681,.27,.043,WOOD)
    for j in (-1,1):
        part(358.572+j*.82,57.85,.949,.041,.273,1.532,WOOD)
    for i in range(6):
        j=i%3
        level=i//3
        u=358.081+j*.49
        for k in (-1,1):
            part(u+.102*k,57.86,.992+level*.502,.168,.196,.245,'C88F56')
            tile(u+.102*k,57.963,1.114+level*.502,.164,.237,AIR,'print_rt_wrap',i)
    part(358.571,57.923,2.292,1.687,.139,.194,WALNUT)
    for j in range(3):
        tile(358.031+j*.54,57.997,2.384,.524,.174,AIR,'lit_rt_valance',(0,2,6)[j])
    obstacle(358.572,58.089,1.747,.757)


PACK=('B26A54','CA9584','E6BD70','689068','50637B','783F4C')
CANS=('75472F','E5E9F0','65975B','79B3C3','CA9838','986534')
SNACK=('385047','D46746','DDAB32','6D4C42','D3687C','AF432C')


def carton(x,y,z,k,w,h,depth=.164):
    part(x,y,z,w,depth,h,PACK[k%6])
    tile(x,y-depth*.5-.0025,z+h/2,w*.966,h*.964,LAND,'print_rt_wrap',k%6)


def gift_case(x,y,pattern=0):
    # Champagne reveal and ivory backboard, grouped shelf labels and product
    # facings following the actual shop at 02_pop5_03 rather than a wall print.
    part(x,y+.19,.355,1.532,.079,2.103,ASH,base=False)
    part(x,y,.006,1.532,.459,.349,BEIGE)
    part(x,y-.235,.006,1.515,.021,.076,TRIM)
    for s in (-1,1):
        part(x+s*.749,y,.355,.032,.455,2.103,BRASS)
    for j in range(5):
        z=.355+j*.334
        part(x,y,z,1.462,.461,.033,PAPER)
        part(x,y-.235,z+.004,1.46,.012,.019,BRASS)
    part(x,y,2.025,1.452,.44,.058,WARM)
    part(x,y,2.083,1.455,.418,.377,'7C6658')
    tile(x,y-.214,2.271,1.429,.351,LAND,'lit_rt_valance',pattern)
    for j in range(5):
        z=.388+j*.334
        for k in range(7):
            u=x+(k-3)*.201
            h=.212+.023*((k//3+j)%3)
            carton(u,y-.092,z,(pattern+2*j+k//3)%6,.18,h)
            if not k%2:
                part(u,y-.242,z-.025,.101,.005,.027,PAPER)


def gift_stand(x,y,flavor=0):
    part(x,y,.006,1.421,.86,.078,DARK)
    part(x,y,.084,1.484,.925,.568,BEIGE)
    part(x,y,.652,1.50,.943,.055,TRIM)
    part(x,y-.012,.707,1.496,.916,.027,PAPER)
    for i in range(5):
        u=x+(i-2)*.283
        for j in range(3):
            v=y-.286+.287*j
            k=(flavor+i//2+j)%6
            for layer in range(1+(i+j+flavor)%3):
                h=.734+.068*layer
                part(u,v,h,.258,.256,.049,PACK[k])
                part(u,v,h+.049,.263,.259,.019,PAPER if layer%2 else PACK[(k+1)%6])
            if j==1:
                carton(u,v,.734+.068*(1+(i+j+flavor)%3),k,.192,.229,.136)
    for s in (-1,1):
        part(x+s*.7,y+.316,.734,.023,.027,.698,TRIM)
    part(x,y+.316,1.408,1.427,.087,.187,TRIM)
    tile(x,y+.269,1.502,1.375,.157,LAND,'lit_rt_valance',flavor)
    tile(x,y+.363,1.502,1.375,.157,AIR,'lit_rt_valance',flavor)


def sweets(x,y):
    # Freestanding glass patisserie case with two trays and separate shelves.
    part(x,y,.006,2.35,.733,.073,TRIM)
    part(x,y,.079,2.439,.808,.516,WOOD)
    part(x,y,.595,2.481,.832,.046,BRASS)
    part(x,y,.641,2.423,.765,.036,PAPER)
    for s in (-1,1):
        part(x+s*1.197,y,.677,.029,.763,.576,BRASS)
    part(x,y,.921,2.362,.727,.027,AL)
    part(x,y,1.253,2.464,.826,.037,PAPER)
    part(x,y-.345,1.228,2.341,.036,.025,WARM)
    side((x-1.178,y-.376),(x+1.178,y-.376),.677,1.252,GLASS)
    for j in range(2):
        h=(.677,.948)[j]
        for i in range(6):
            u=x+(i-2.5)*.377
            part(u,y,h,.333,.542,.022,PAPER)
            for r in (-1,1):
                col=('D9AA77','AE6F4B','7F563D','EBBD83','C9986A','BD7766')[(i+3*j)%6]
                post(u,y+.117*r,h+.022,.089,.107,col,8)
                post(u,y+.117*r,h+.111,.012,.085,'EDDFBD',8)
                post(u,y+.117*r,h+.123,.021,.032,'A74C3F',6)
            part(u,y-.31,h+.021,.158,.027,.055,'D5CBB8')


def racks():
    # Repeated components are instanced separately from the long shop shells.
    # The number is the department on the printed sheet in the Cook module.
    # Centre all five Quality bays between the fluted post and the pier.
    # The end lights and cartons stay entirely inside the timber returns.
    quality_start=(337.569+345.855)/2-2*1.545
    rows=((317.884,60.661,8),(quality_start,70.369,5),(347.164,72.852,6))
    for variant in range(3):
        coords=[(start+i*1.545,y) for start,y,n in rows for i in range(n) if i%3==variant]
        series('tabi.wall.'+str(variant),coords,
               lambda x,y:gift_case(x,y,variant),38)
        for u,v in coords:
            obstacle(u,v,1.54,.49)
    blocks=(
        ((321.991,55.94),(326.39,58.363),(339.20,67.67),
         (348.03,66.30),(353.09,69.00),(355.54,69.42)),
        ((324.998,55.94),(322.22,58.363),(342.06,67.67),
         (350.87,66.72),(348.14,69.18),(355.54,67.396)),
        ((328.93,58.39),(344.72,67.67),(350.63,70.914),(353.07,66.96)))
    for variant,coords in enumerate(blocks):
        series('tabi.gondola.'+str(variant),coords,
               lambda x,y:gift_stand(x,y,variant*2),42)
        for u,v in coords:
            obstacle(u,v,1.50,.946)
    pastry=[(339.05,64.678),(344.456,64.678),(347.993,71.164)]
    series('tabi.pastry',pastry,sweets,35)
    for x,y in pastry:
        obstacle(x,y,2.48,.834)


def checkout(x,y):
    part(x,y,.006,2.567,.828,.093,TRIM)
    part(x,y,.099,2.63,.879,.812,BEIGE)
    part(x,y,.911,2.675,.905,.051,PAPER)
    part(x,y-.439,.783,2.629,.024,.032,WARM)
    till(x-.382,y,.962,-1)
    part(x+.564,y,.962,.34,.24,.186,INK)
    for i in range(3):
        carton(x+.415+i*.198,y-.25,.962,i+2,.177,.195,.098)
    post(x-1.026,y-.05,.962,.148,.102,'688450',10)
    post(x-1.026,y-.05,1.032,.008,.103,BRASS,10)


def blank_lease():
    # Opening lease 4 was Endo. The December 2024 closure is reported by
    # https://johokotu.seesaa.net/article/149720940.html, the listing at
    # https://tabelog.com/osaka/A2705/A270503/27132724/ is on hold. No
    # replacement was verified for August 2026. Only the curved reveal is
    # retained, with a neutral infill. Its current surface is an estimate.
    zone('tabi.return',94)
    def trim(d):
        return arc(333.93,45.061,5.01+d,4.96+d,pi,pi/2,18)+[(340.74,50.021+d)]
    l=trim(0)
    bent(trim(.12),trim(-.124),2.967,.622,TRIM,True)
    bent(trim(.087),trim(-.082),3.589,.043,WARM,True)
    bent(trim(0),trim(-.053),.151,2.816,BEIGE,True)
    bent(trim(.019),trim(-.054),0,.151,TRIM,True)
    for a,b in zip(l,l[1:]):
        side(a,b,3.632,4.776,'wall:D9CEBB')
        if b[0]-a[0]<1.0:
            kit.block(a[0]-.025,45,b[0]+.025,max(a[1],b[1])+.021,F)
    for j in range(8):
        part(334.15+j*.899,50.032,.151,.018,.023,2.816,BRASS)
    # Return into the adjacent lounge entrance at x=341.
    part(340.687,47.522,0,.106,5.023,4.771,WOOD)
    kit.block(333.93,45,340.74,50.048,F)


def fascia(profile,center,signs,brand='tabi'):
    """Shared curved champagne brow, closed above and below its ceiling."""
    f=profile(0)
    bent(f[:-2],profile(.128)[:-2],2.943,.613,TRIM,True,covered=True)
    # The brass overlaps the champagne rail. Cap only its exposed lip.
    lip=profile(-.012)[:-2]
    bent(lip,profile(.055)[:-2],2.948,.033,BRASS)
    side(f[0],lip[0],2.948,2.981,BRASS)
    side(lip[-1],f[-3],2.948,2.981,BRASS)
    bent(profile(.018)[:-2],profile(.108)[:-2],3.556,.046,WARM,True)
    stone_border(f[:-2])
    surface='floor:E8DCBE' if brand=='lawson' else 'floor:E6D9C8'
    for a,b in zip(f,f[1:]):
        kit.tri((*center,F+2.943),(*b,F+2.943),(*a,F+2.943),'EDE6D8')
        kit.tri((*center,F+3.556),(*a,F+3.556),(*b,F+3.556),'DBCAB6')
        kit.tri((*center,F+.006),(*a,F+.006),(*b,F+.006),surface)
    for x,y,angle in signs:
        normal=(sin(angle),-cos(angle))
        face(x,y,3.263,2.279,.512,normal,'lit_rt_'+brand)


def find_department():
    zone('tabi.find',91)
    # Find sits on the left as one leaves the moving walkway. The first bay
    # pivots around the cylindrical column and returns towards the 24/25 fork.
    def edge(d):
        return ([(316.824,55.177+d)]+arc(327.035,61.15,5.973-d,5.973-d,-pi/2,0,21)
                +[(333.008-d,61.192),(316.824,61.192),(316.824,55.177+d)])
    fascia(edge,(324,59.51),[(325.733,55.145,0)])
    part(324.916,67.495,0,16.179,12.558,4.58,BEIGE)
    kit.block(316.82,61.209,333.02,73.8,F)
    part(324.025,61.073,.006,14.352,.293,2.94,ASH)
    kit.block(316.847,60.926,331.202,61.223,F)
    # This blank return backs the shops. The pedestrian branch stays exactly
    # four metres wide from x=333.2 to x=337.2 above the market.
    part(333.049,67.493,0,.083,12.549,3.676,WOOD)
    for i in range(11):
        part(333.103,61.675+i*1.146,.1,.027,.027,3.426,BRASS)
    for j in range(2):
        v=65.053+j*1.274
        part(333.106,v,.01,.027,1.265,2.486,'wall:B88962')
        part(333.139,v+(1 if j==0 else -1)*.523,1.01,.043,.048,.413,AL)
    kit.block(333.003,61.185,333.164,73.8,F)
    part(316.966,58.154,.006,.253,5.938,2.937,WALNUT)
    for i in range(30):
        part(317.12,57.482,.104+i*.085,.051,4.458,.026,BRASS)
    kit.block(316.83,55.156,317.17,61.231,F)
    post(328.566,54.803,0,.145,.559,AL,28)
    post(328.566,54.803,.145,4.655,.549,'202329',28)
    for h in (1.236,2.387,3.61):
        post(328.566,54.803,h,.014,.552,DARK,28)
    obstacle(328.566,54.803,1.114,1.114)
    # Spun brass pedestals and the curved endcap at the 'recommend' bay.
    for j in (0,1):
        u=330.36+j*.807
        post(u,57.375,.006,.64+j*.23,.315,BRASS,18)
        post(u,57.375,.646+j*.23,.035,.318,PAPER,18)
        for k in range(2):
            carton(u+(k-.5)*.163,57.375,.681+j*.23,3-j,.136,.213,.149)
        obstacle(u,57.375,.644,.644)
    # The wide rear panel is the illuminated gift recommendation shelf.
    part(330.91,60.416,.006,1.655,.86,2.309,BEIGE)
    part(330.91,59.958,2.099,1.69,.103,.31,'FFF3DF')
    tile(330.91,59.901,2.253,1.66,.291,LAND,'lit_rt_valance',6)
    for j in range(4):
        z=.26+j*.447
        part(330.91,59.85,z,1.66,.292,.036,BRASS)
        for k in range(4):
            carton(330.345+k*.376,59.868,z+.036,(2*j+k)%6,.293,.358)
    obstacle(330.91,60.282,1.697,1.17)
    downlights('find',[(u,v) for u in (318.49,321.27,324.04,326.96,329.39)
                       for v in (56.36,59.399)],2.943)


def quality_fun():
    # Three connected but distinct departments on the apron side. A sawcut
    # and bullnose close the stone floor at the two skybridge returns.
    zone('tabi.quality',89)
    def front(d):
        return ([(337.266+d,73.762)]
                +arc(339.91,66.415,2.644-d,2.644-d,pi,1.5*pi,16)
                +[(345.98,63.771+d),(345.98,73.762),(337.266+d,73.762)])
    fascia(front,(341.724,68.34),[(342.534,63.749,0)])
    part(341.626,72.345,.006,8.679,2.849,4.443,WALNUT)
    part(337.405,68.635,.006,.217,4.529,2.937,WALNUT)
    for i in range(19):
        part(337.538,66.582+i*.228,.105,.052,.038,2.701,BRASS)
    part(345.933,68.547,.006,.139,4.808,2.937,WOOD)
    kit.block(337.266,70.896,345.973,73.776,F)
    kit.block(337.285,66.369,337.569,70.964,F)
    kit.block(345.855,66.118,346.013,70.964,F)
    part(341.6885,70.753,.006,8.35,.234,2.937,'5A4636')
    kit.block(337.425,70.636,345.936,70.881,F)
    downlights('quality',[(u,v) for u in (338.386,340.887,343.085,345.141)
                           for v in (66.051,69.332)],2.943)

    zone('tabi.fun',87)
    def fun(d):
        return [(345.995,63.771+d),(348.304,63.992+d),(350.623,64.301+d),
                (352.961,64.719+d),(355.481,65.257+d),(357.837,65.829+d),
                (357.837-d,73.76),(345.995,73.76),(345.995,63.771+d)]
    fascia(fun,(351.57,69.39),[(351.63,64.451,.1769)])
    # Portrait-sized gift samples on the partition by the pastry shop.
    part(346.213,65.036,.006,.421,2.304,2.937,BEIGE)
    part(346.218,63.864,.869,.368,.069,1.278,DARK)
    for j in range(3):
        tile(346.218,63.824,1.12+.389*j,.309,.371,LAND,'print_rt_wrap',2*j)
    obstacle(346.213,65.013,.451,2.383)
    part(346.192,69.931,.006,.343,7.451,2.937,ASH)
    kit.block(346.009,66.169,346.391,73.799,F)
    part(351.991,73.48,.006,11.491,.533,2.941,BEIGE)
    kit.block(346.221,73.197,357.752,73.78,F)
    part(357.711,69.82,.006,.194,7.885,2.937,WALNUT)
    kit.block(357.476,65.861,357.822,73.79,F)
    for j in range(4):
        v=66.649+j*1.776
        part(357.54,v,1.28,.108,.874,1.275,BRASS)
        tile(357.48,v,1.912,.751,1.078,NORTH,'print_rt_wrap',(0,4,3,1)[j])
    downlights('fun',[(u,v) for u in (347.617,350.787,354.125,356.543)
                       for v in (66.581,69.575,72.16)],2.943)
    tills=[(319.033,55.949),(319.034,57.846),(343.944,69.346),(355.475,71.15)]
    series('tabi.register',tills,checkout,41)
    for x,y in tills:
        obstacle(x,y,2.679,.915)


def cold_case(x,y):
    part(x,y,.006,1.379,.704,.316,BEIGE)
    part(x,y+.332,.322,1.368,.042,1.892,'E2EDF0')
    for s in (-1,1):
        part(x+s*.667,y,.322,.032,.702,1.9,AL)
    for i in range(5):
        h=.322+i*.325
        part(x,y-.0175,h,1.302,.657,.024,AL)
        part(x,y-.353,h,.99,.014,.026,'F4EBCF')
    part(x,y,1.959,1.367,.694,.236,BEIGE)
    part(x,y-.287,1.932,1.265,.107,.027,BULB)
    tile(x,y-.351,2.073,1.317,.196,LAND,'lit_rt_valance',5)
    side((x-.645,y-.366),(x+.645,y-.366),.348,1.934,GLASS)
    for i in (-1,1):
        part(x+i*.032,y-.386,.886,.031,.051,.378,AL)


def bottles(x,y,shift):
    for row in range(5):
        h=.346+.325*row
        for j in range(9):
            k=(j//3+2*row+shift)%6
            u=x+(j-4)*.138
            post(u,y-.164,h,.189,.059,CANS[k],8)
            post(u,y-.164,h+.189,.039,.033,'C7DBDA',8)
            post(u,y-.164,h+.228,.029,.034,'307F92' if k%2 else 'F4F3DB',8)
            tile(u,y-.224,h+.102,.101,.148,LAND,'print_rt_wrap',6+k)


def shelf(x,y):
    part(x,y,.006,1.464,.661,.129,AL)
    part(x,y,.167,1.458,.067,1.523,PAPER)
    for i in range(5):
        h=.135+i*.318
        part(x,y,h,1.454,.697,.032,'CCCFCD')
        for s in (-1,1):
            part(x,y+.347*s,h+.007,1.452,.017,.035,'EEE4DB')
            for k in range(-2,3):
                part(x+k*.254,y+.358*s,h+.011,.116,.007,.022,'CF875F')


def snacks(x,y,shift):
    for s in (-1,1):
        for i in range(5):
            h=.167+i*.318
            for j in range(8):
                k=(j//2+shift+2*i+s)%6
                u,v=x+(j-3.5)*.177,y+s*.202
                high=.199+.026*((i+j//3)%3)
                # A sealed packet, with a squat gusset and thinner crimp.
                part(u,v,h,.153,.131,high,SNACK[k])
                part(u,v,h+high,.164,.054,.022,'D2B077')
                tile(u,v+s*.069,h+high*.5,.149,high*.945,(0,s),'print_rt_wrap',k+12)


def lawson():
    # The as-opened champagne brow supersedes the white and blue rendering.
    # https://saitoshika-west.com/blog-entry-8334.html (IMG_7783, 7788)
    zone('lawson.shell',89)
    def edge(d):
        return ([(357.837,65.829+d),(360.09,66.388+d),(362.413,66.847+d),
                 (364.62,67.218+d)]
                +arc(365.776,71.325,3.961-d,3.96-d,-pi/2,0,19)
                +[(369.737-d,73.762),(357.837,73.762),(357.837,65.829+d)])
    fascia(edge,(363.24,71.336),[(362.153,66.738,.176)],'lawson')
    part(357.985,69.929,.006,.259,7.651,2.937,'423D39')
    kit.block(357.847,66.076,358.12,73.762,F)
    part(363.35175,73.595,.006,10.3755,.345,2.937,'EEE1C4')
    kit.block(358.133,73.391,369.455,73.798,F)
    part(369.115,72.095,.006,1.151,3.304,2.937,'E5DBBF')
    face(369.698,72.179,1.665,1.625,1.764,SOUTH,'panel_rt_milk')
    kit.block(368.533,70.44,369.71,73.792,F)
    # Folding partition visible in the gate-26 reverse view.
    for j in range(11):
        part(369.638+.032*(j%2),73.153+j*.058,.134,.071,.052,2.796,'C2B598')
    for u in (370.875,372.295,373.705):
        part(u,73.697,0,1.333,.123,3.726,WOOD)
        part(u,73.619,.027,1.347,.034,.19,TRIM)
    kit.block(370.199,73.599,374.393,73.795,F)
    part(359.442,67.009,.006,2.416,.894,.903,'534239')
    part(359.442,67.012,.909,2.436,.925,.062,PAPER)
    for u in (358.872,360.083):
        till(u,67.01,.971,-1)
        for t in (-1,1):
            part(u+.521*t,67.119,.971,.021,.022,.848,AL)
        side((u-.51,67.125),(u+.51,67.125),1.124,1.797,GLASS)
    obstacle(359.442,67.009,2.449,.941)
    # Shopping baskets and the narrow basket dolly.
    part(358.631,66.045,.068,.585,.436,.041,AL)
    for i in range(11):
        part(358.631,66.045,.109+.047*i,.537,.367,.046,'426999')
    for s in (-1,1):
        for t in (-1,1):
            post(358.631+.237*s,66.045+.172*t,0,.068,.027,INK,6)
    obstacle(358.631,66.045,.592,.439)
    part(363.8,71.858,2.842,10.671,.069,.061,BULB)
    part(363.8,69.322,2.842,9.764,.069,.061,BULB)
    trays=[(359.005+i*1.397,73.036) for i in range(7)]
    series('lawson.fridge',trays,cold_case,49)
    for x,y in trays:
        # Include the refrigerator door handles, 26 mm beyond the trim.
        obstacle(x,y,1.382,.826)
    for i in (0,1):
        series('lawson.bottles.'+str(i),trays[i::2],
               lambda x,y:bottles(x,y,i),16)
    aisles=[(358.920,70.038),(360.409,70.038),
            (362.753,68.338),(364.267,68.338),(362.753,70.697),
            (364.267,70.697),(366.637,69.911),(368.151,69.911)]
    series('lawson.rack',aisles,shelf,46)
    for x,y in aisles:
        obstacle(x,y,1.468,.731)
    for i in (0,1):
        series('lawson.snacks.'+str(i),aisles[i::2],lambda x,y:snacks(x,y,i),23)
    downlights('shop',[(u,v) for u in (359.032,362.004,364.732,367.275)
                       for v in (69.019,71.596)],2.943)



def build():
    directions()
    cafe()
    dining_room()
    open_kitchen()
    blank_lease()
    find_department()
    quality_fun()
    racks()
    lawson()
    kit.spot('domMarket','2F · 国内线商业区',331.2,52.3,F,70,3)
