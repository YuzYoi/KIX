"""Original adults at the station, on the public decks and inside Terminal 1.

Metres in Blender space. The sculpting frame looks along +Y, with +Z up.
The waiting queues and chair dimensions follow terminal.py and airside.py.
"""
from contextlib import contextmanager
from math import pi, sin, cos, radians, copysign, exp, sqrt
import kit as k
from kit import add, sub, mul, unit, cross, tube, box

SOFT='28313B'
SOLE='E7E3D8'
SILVER='metal:ACB2B5'
BROWN='674638'
INDIGO='354564'
SAND='CFAD80'
RUBBER='292B32'
VISIBLE_DISTANCE=57
DETAIL_DISTANCE=15


def tint(color, value):
    return ''.join('%02X' % min(round(v*value),255) for v in bytes.fromhex(color))


def mix(a,b,t):
    return ''.join('%02X'%round(i*(1-t)+j*t) for i,j in zip(bytes.fromhex(a),bytes.fromhex(b)))


@contextmanager
def fine(enabled=True):
    """Select a contiguous set of faces for the close-up pass, after posing."""
    obj=k.cur
    start=len(obj.f)
    yield
    if enabled:
        obj.details.update(range(start,len(obj.f)))


def group(name,visible=VISIBLE_DISTANCE,detail=DETAIL_DISTANCE):
    k.batch('people.'+name,visible)
    k.cur.details=set()
    k.cur.first_block=len(k.world['block'])
    k.cur.distances=(visible,detail)


def finish_group(offsets=()):
    """Partition after authoring so offset, joint UV and normals stay in sync."""
    src=k.cur
    near=k.Mesh(src.name+'.near')
    body=k.Mesh(src.name)
    remap=[{},{}]
    for i,poly in enumerate(src.f):
        fine_part=i in src.details
        dst=near if fine_part else body
        ids=remap[fine_part]
        for p in poly:
            if p not in ids:
                ids[p]=len(dst.v)
                dst.v.append(src.v[p])
        if i in src.uv:
            dst.uv[len(dst.f)]=src.uv[i]
        dst.f.append(tuple(ids[p] for p in poly))
        dst.m.append(src.m[i])
        dst.smooth.append(src.smooth[i])
    src.v,src.f,src.m,src.smooth,src.uv=body.v,body.f,body.m,body.smooth,body.uv
    visible,detail=src.distances
    k.batch(near.name,detail)
    k.cur.v,k.cur.f,k.cur.m,k.cur.smooth,k.cur.uv=near.v,near.f,near.m,near.smooth,near.uv
    boxes=k.world['block'][src.first_block:]
    for dx,dy in offsets:
        k.duplicate(src.name,(dx,dy,0),visible)
        k.duplicate(near.name,(dx,dy,0),detail)
        for x1,y1,x2,y2,z in boxes:
            k.block(x1+dx,y1+dy,x2+dx,y2+dy,z)


def turn(start, pivot=(0,0,0), angle=0, nod=0, scale=1):
    """Local nod, then turn. Keep the supplied pivot anchored at its world point."""
    c,s=cos(radians(angle)),sin(radians(angle))
    j,l=cos(radians(nod)),sin(radians(nod))
    for i in range(start,len(k.cur.v)):
        x,y,z=mul(k.cur.v[i],scale)
        y,z=y*j+z*l,z*j-y*l
        k.cur.v[i]=add(pivot,(c*x-s*y,s*x+c*y,z))


def curve(points, radius, color, n=5):
    sweep([(*p,radius,radius) for p in points],color,n,caps=False)


def shell(rings, color, caps=True):
    """Loft smooth sections, keeping flat caps only at exposed ends."""
    n=len(rings[0])
    strips=[]
    for j in range(len(rings)-1):
        for i in range(n):
            a=j*n+i
            b=j*n+(i+1)%n
            strips.append((a,b,b+n,a+n))
    k.cur.add([p for ring in rings for p in ring],strips,color,len(strips))
    if caps is True or caps=='start':
        k.cur.add(rings[0],[tuple(reversed(range(n)))],color)
    if caps is True or caps=='end':
        k.cur.add(rings[-1],[tuple(range(n))],color)


def shaped(x,power):
    return copysign(abs(x)**power,x)


def loft(sections,color,n=12,power=1,wrinkle=0,caps=True):
    # Each section has height, centre, lateral and fore-aft radii.
    rings=[]
    for j,(z,x,y,w,d) in enumerate(sections):
        ring=[]
        for i in range(n):
            a=2*pi*i/n
            t=wrinkle*(.62*sin(5*a+j*.16)+.38*sin(3*a+j*.84))
            ring.append((x+w*(1+t)*shaped(cos(a),power),
                         y+d*(1+t)*shaped(sin(a),power),z+wrinkle*.084*sin(2*a+j*1.45)))
        rings.append(ring)
    shell(rings,color,caps)


def sweep(sections,color,n=10,caps=True,crease=0):
    """Continuous sections perpendicular to the sleeve or leg centreline."""
    rings=[]
    u=(1,0,0)
    for j,(x,y,z,w,d) in enumerate(sections):
        p=sections[max(j-1,0)][:3]
        q=sections[min(j+1,len(sections)-1)][:3]
        t=unit(sub(q,p))
        if abs(sum(a*b for a,b in zip(t,u)))>.996:
            u=(0,1,0) if abs(t[1])<.8 else (0,0,1)
        v=unit(cross(t,u))
        u=cross(v,t)
        ring=[]
        for i in range(n):
            a=i*2*pi/n
            bulge=1+crease*(.6*sin(3*a+1.24*j)+.4*cos(5*a-.32*j))
            radial=add(mul(u,w*cos(a)),mul(v,d*sin(a)))
            fold=mul(t,crease*.11*sin(2*a+j*.8))
            ring.append(add((x,y,z),add(mul(radial,bulge),fold)))
        rings.append(ring)
    shell(rings,color,caps)


def pad(x,y,z,w,d,h,color,n=12,power=.42,r=.014):
    u,v,t=w/2,d/2,h/2
    r=min(r,u*.8,v*.8,t*.7)
    loft([(z-t,x,y,u-r,v-r),(z-t+r,x,y,u,v),
          (z+t-r,x,y,u,v),(z+t,x,y,u-r,v-r)],color,n,power)


def strip(rows,color):
    """Swept curved panel with an open edge, e.g. a collar, flap or eyelid."""
    faces=[(i,i+1,i+3,i+2) for i in range(0,2*len(rows)-2,2)]
    k.cur.add([p for row in rows for p in row],faces,color,len(faces))


def shape_head(skin,hair,cut,glasses,gaze):
    # Sculpt the nose, cheek, brow and eye socket in one continuous surface.
    # Height, half width, forward extent, back extent, nose rise, socket depth.
    head_start=len(k.cur.v)
    petite=cut in ('tail','bob','bun')
    mature=hair=='6C6561'
    breadth={'bob':.963,'tail':.931,'bun':.986,'swept':1.028,'cap':1.032}.get(cut,1)
    profile=[(.001,.019,.068,.004,0,0),(.009,.033,.086,-.004,0,0),
             (.023,.049,.093,-.023,0,0),(.034,.058,.092,-.038,0,0),
             (.047,.067,.098,-.053,0,0),(.062,.070,.097,-.071,.003,0),
             (.071,.072,.096,-.078,.016,0),(.079,.074,.097,-.087,.023,.001),
             (.086,.076,.097,-.092,.020,.002),(.096,.076,.096,-.096,.016,.006),
             (.105,.075,.095,-.098,.012,.009),(.113,.076,.096,-.100,.009,.006),
             (.123,.078,.099,-.097,.004,.001),(.135,.078,.099,-.091,.002,0),
             (.161,.074,.094,-.080,0,0),(.189,.059,.078,-.064,0,0)]
    def surface(x,section):
        z,w,front,back,nose,socket=section
        u=min(1.,abs(x)/w)
        r=abs(x)
        center=(front+back)*.5
        y=center+(front-center)*sqrt(1-u**2.55)
        y+=nose*exp(-((r/(.0115 if z<.09 else .009))**2))*(.92 if petite else 1.05)
        y+=.0063*exp(-((z-.074)/.0064)**2-((r-.012)/.0053)**2)
        y+=.0048*exp(-((z-.080)/.021)**2-((r-.043)/.017)**2)
        y+=.0027*exp(-((z-.121)/.009)**2-((r-.028)/.026)**2)
        y-=.0024*exp(-((z-.053)/.018)**2-((r-.025)/.008)**2)
        y-=socket*exp(-((r-.031)/.019)**2)
        return y
    rings=[]
    front_arc=[1,.91,.69,.465,.275,.15,.072,0,-.072,-.15,-.275,-.465,-.69,-.91,-1]
    for section in profile:
        z,w,front,back,nose,socket=section
        jaw=1+(-.072 if petite else .089 if mature else .022)*max(0,1-z/.092)
        points=[(w*u*jaw,surface(w*u,section),z) for u in front_arc]
        for j in range(1,5):
            a=pi+j*pi/5
            points.append((w*jaw*cos(a),(front+back)*.5+(front-back)*.5*sin(a),z))
        rings.append(points)
    first=len(k.cur.f)
    shell(rings,skin,'start')
    # Slight variation between sunlit cheeks, recessed lids and lower jaw.
    for j in range(len(profile)-1):
        for i in range(len(front_arc)-1):
            x=abs((front_arc[i]+front_arc[i+1])*.5)
            f=first+j*len(rings[0])+i
            if 6<=j<9 and .44<x<.76:
                k.cur.m[f]=mix(skin,'CF7565',.128 if petite else .086)
            elif 5<=j<7 and x<.21:
                k.cur.m[f]=mix(skin,'824B41',.16)
            elif 9<=j<=11 and .26<x<.67:
                k.cur.m[f]=mix(skin,'563B37',.13 if mature else .082)
            elif j<=3 and not petite and cut in ('cap','swept'):
                k.cur.m[f]=mix(skin,hair,.16 if j<2 else .09)
            elif j<6 and x>.7 and not petite:
                k.cur.m[f]=mix(skin,hair,.13 if mature else .07)
    for s in (-1,1):
        loft([(.059,s*.073,-.002,.005,.006),(.070,s*.078,-.002,.010,.011),
              (.099,s*.077,-.004,.012,.017),(.112,s*.075,-.005,.009,.014),
              (.117,s*.074,-.005,.004,.007)],mix(skin,'B26650',.14),6)
    # The mouth has a cupid's bow, lifted corners and a separate lower lip.
    with fine():
        upper,lower,seam=[],[],[]
        for j in range(-4,5):
            u=j/4
            x=u*(.022 if petite else .025)
            y=surface(x,profile[4])+.0007
            lift={'tail':.0022,'bun':.0012,'crop':.0005,'swept':.0014}.get(cut,-.0006)
            z=.045+lift*u*u+.00053*u-.00063*exp(-(u/.28)**2)
            t=.13+.87*(1-u*u)
            upper.append(((x,y+.003*t,z),(x,y,z+t*(.004+.0024*sin(abs(u)*pi)))))
            seam.append(((x,y+.0031*t,z-.0013*t),(x,y+.003*t,z)))
            lower.append(((x,y,z-.0059*t),(x,y+.0031*t,z-.0013*t)))
        lip=mix(skin,'964C46' if petite else '8A4B41',.62 if petite else .52)
        strip(upper,lip)
        strip(seam,tint(lip,.55))
        strip(lower,mix(skin,lip,.74))
        for s in (-1,1):
            curve([(s*.013,.106,.072),(s*.009,.110,.071),(s*.005,.111,.070)],.0012,tint(skin,.67),4)
            # Ear cartilage and concha. A small silver stud accents the updo.
            curve([(s*.086,.000,.074),(s*.089,-.006,.093),(s*.087,-.003,.105),
                   (s*.085,.004,.106)],.0023,tint(skin,.76),5)
            if petite and cut!='bob':
                tube((s*.083,.001,.068),(s*.088,.001,.068),.0041,'metal:F0C693',6)
            # Eyelids and iris follow the orbit, so the eyes stay embedded
            # when the head turns in profile or the light catches the glasses.
            eye,upper,lower,brow=[],[],[],[]
            for u in (-1,-.65,-.28,0,.28,.65,1):
                x=.031+u*.015
                y=surface(x,profile[10])+.0033+.0021*(1-u*u)
                t=.06+.94*(1-u*u)
                z=.104+.0013*u
                top=(s*x,y,z+.0046*t)
                bottom=(s*x,y,z-.0032*t)
                eye.append((bottom,top))
                upper.append((top,(s*x,y+.0009,z+.0061*t+.0006)))
                lower.append(((s*x,y+.0007,z-.0064*t),bottom))
                x=.033+.021*u
                y=surface(x,profile[12])+.0017
                z=.120+(.0044 if petite else .0031)*(1-u*u)-.0017*u+.00058*s
                brow.append(((s*x,y,z),(s*x,y+.0003,z+.001+(.0032 if petite else .0045)*(1-u*u))))
            if s<0:
                eye.reverse()
                upper.reverse()
                lower.reverse()
                brow.reverse()
            strip(eye,mix('E1DACE',skin,.26))
            strip(upper,'553A34')
            strip(lower,mix(skin,'844C45',.32 if mature else .24))
            strip(brow,mix(hair,'38241E',.30))
            iris=[]
            for j in range(8):
                a=j*pi/4
                x=s*.031+.0059*cos(a)+gaze[0]
                y=surface(abs(x),profile[10])+.0061
                z=.1047+.0054*sin(a)+gaze[1]
                iris.append((x,y,min(.1091,max(.101,z))))
            center=(s*.031+gaze[0],surface(abs(s*.031+gaze[0]),profile[10])+.0071,
                    .1042+gaze[1])
            k.cur.add([center]+iris,[(0,1+(j+1)%8,1+j) for j in range(8)],'514035',8)
            pupil=[add(mul(p,.45),mul(center,.55)) for p in iris]
            k.cur.add([add(p,(0,.00023,0)) for p in pupil],[tuple(reversed(range(8)))],'271E1D')

    if glasses:
        with fine():
            spectacles()

    hair_style(cut,hair)
    for index in range(head_start,len(k.cur.v)):
        x,y,z=k.cur.v[index]
        k.cur.v[index]=(x*breadth,y,z)


def headphones():
    arch=[]
    for i in range(-7,8):
        a=pi*i/14
        arch.append((.110*sin(a),-.009,.104+.159*cos(a),.015,.006))
    sweep(arch,'A59983',7)
    for s in (-1,1):
        sweep([(s*.078,-.004,.099,.033,.043),(s*.087,-.004,.099,.036,.051),
               (s*.1,-.004,.099,.035,.048)],'444540',10)
        sweep([(s*.098,-.004,.099,.034,.048),(s*.11,-.004,.099,.034,.048),
               (s*.12,-.003,.099,.029,.038),(s*.124,-.002,.099,.020,.021)],'C3BBA9',10)
        with fine():
            tube((s*.12,-.002,.099),(s*.126,-.002,.099),.017,'metal:9C9C95',9)


def spectacles():
    for s in (-1,1):
        ring=[(s*(.033+.027*shaped(cos(i*pi/5),.77)),
               .113-.009*cos(i*pi/5),.105+.017*shaped(sin(i*pi/5),.77)) for i in range(11)]
        curve(ring,.0018,SOFT,4)
        curve([ring[0],(s*.078,.053,.115),(s*.080,-.002,.106)],.0019,SOFT)
    tube((-.007,.122,.107),(.007,.122,.107),.0019,SOFT,5)


def hair_style(cut,hair):
    # Turn under the edge of the hairline at the temples and nape. Skew
    # successive rows around the part rather than making a spherical cap.
    rings=[]
    rows=3 if cut=='cap' else 6
    sides=20
    for j in range(rows):
        t=max(0,j-1)/(rows-2)
        ring=[]
        for i in range(sides):
            a=2*pi*i/sides
            f=sin(a)
            h=.11+.05*f+.008*sin(4*a)+.004*cos(7*a)
            if f>0:
                h+=.009-.024*exp(-((f-.255)/.19)**2)
                if cut=='crop': h-=.013*f+.007*sin(5*a)
                if cut=='bob': h-=.016*f*cos(3*a)+.007*f
                if cut=='swept': h+=.009*cos(3*a)
            # Start inside the skin, turn out, then flow into the crown.
            b=(h-.110)/.130
            b=b+((.32 if cut=='cap' else 1.497)-b)*t
            q=.0018*sin(7*a-2*t)+.001*cos(3*a+3*t)
            r=cos(b)*(.77 if j==0 else 1)
            x=(.094+q)*cos(a)*r-.006*t
            y=-.005+(.121+q)*f*r-.007*t
            z=.110+(.132+q)*sin(b)
            if cut in ('swept','crop') and f>.18:
                x-=.017*sin(t*pi)*f
                y+=.005*sin(t*pi)*f
                z+=.008*sin(t*pi)*f
            if j==1 and f>.42:
                y+=.004
                z-=.007
            if cut=='cap' and z>.13:
                x*=.94
                y*=.94
            ring.append((x,y,z))
        rings.append(ring)
    start=len(k.cur.f)
    shell(rings,hair,False)
    for i in range(sides):
        for j in range(rows-1):
            tone=.78 if j==0 else (.98+.045*sin(i*1.87)+.067*j/6)
            k.cur.m[start+j*sides+i]=tint(hair,round(tone,2))
    if cut!='cap':
        k.cur.add(rings[-1],[tuple(range(sides))],hair)

    def lock(points,value):
        # Tapered sections along a lock of hair. The tips
        # break the hairline in profile, the broad roots merge into the crown.
        sweep([(x,y,z,w,w*.63) for x,y,z,w in points],tint(hair,value),4,False)

    for s in (-1,1):
        lock([(s*.073,.032,.148,.019),(s*.078,.026,.110,.012),(s*.074,.022,.084,.003)],.88)
    if cut in ('bun','tail'):
        with fine():
            for s in (-1,1):
                lock([(s*.039,.084,.176,.012),(s*.066,.068,.150,.009),
                      (s*.077,.045,.128,.005),(s*.077,.046,.099,.0014)],1.16)
                lock([(s*.066,-.055,.174,.016),(s*.058,-.083,.160,.012),
                      (s*.044,-.099,.139,.009),(s*.026,-.120,.132,.002)],1.15)
        loft([(.108,0,-.105,.037,.028),(.130,.002,-.122,.056,.048),
              (.167,.004,-.121,.059,.051),(.196,.007,-.113,.048,.042),
              (.206,0,-.107,.023,.021)],hair,12,.94,.055)
        if cut=='tail':
            loft([(-.148,.051,-.134,.008,.008),(-.110,.045,-.144,.034,.028),
                  (-.067,.043,-.161,.046,.038),(.018,.017,-.173,.049,.041),
                  (.072,.006,-.161,.037,.038),(.12,0,-.128,.030,.029)],hair,12,.96,.085)
            tube((0,-.139,.105),(0,-.133,.119),.040,'854638',10)
            lock([(.013,-.177,.081,.014),(.022,-.210,.01,.016),
                  (.053,-.209,-.064,.015),(.064,-.149,-.133,.003)],1.23)
        else:
            lock([(.052,-.119,.124,.012),(.035,-.158,.148,.022),
                  (0,-.167,.161,.021),(-.043,-.157,.152,.012),(-.049,-.138,.111,.004)],1.19)
    elif cut=='bob':
        # One continuous, concave U-section flows under the jaw and around
        # the back. The far side tucks a little higher behind the ear.
        rows=[]
        for z,w,d,fringe in [(-.033,.083,.087,.040),(-.011,.099,.111,.058),
                             (.064,.105,.126,.067),(.131,.095,.117,.056),
                             (.180,.079,.091,.047),(.201,.061,.062,.022)]:
            row=[]
            for j in range(13):
                a=-pi/2+(j-6)*2.20/6
                x=w*shaped(cos(a),.75)
                y=d*sin(a) if sin(a)<0 else fringe*sin(a)/.81
                row.append((x,y,z+.014*cos(a)+.004*sin(6*a)))
            for j in range(12,-1,-1):
                x,y,h=row[j]
                row.append((x*.73,y*.58,h+.007))
            rows.append(row)
        shell(rows,hair)
        with fine():
            for s in (-1,1):
                lock([(s*.018,.063,.215,.015),(s*.054,.082,.175,.023),
                      (s*.075,.067,.130,.018),(s*.085,.056,.069,.014),
                      (s*.074,.058,.004,.003)],1.13)
                lock([(s*.080,.006,.149,.018),(s*.101,-.012,.086,.016),
                      (s*.102,-.041,.013,.014),(s*.086,-.066,-.032,.002)],1.20)
    elif cut=='cap':
        fabric='475E59'
        loft([(.132,0,0,.097,.122),(.154,0,0,.098,.123),(.199,0,-.005,.091,.105),
              (.227,0,-.013,.072,.078),(.246,0,-.013,.043,.045),
              (.251,0,-.013,.015,.018)],fabric,16,.96)
        brim=[]
        for j in range(-6,7):
            t=j/6
            z=.129+.015*(1-t*t)
            y=.193-.047*t*t
            brim.append([(t*.080,.052,z),(t*.087,y,z-.012),
                         (t*.087,y,z-.019),(t*.080,.052,z-.007)])
        shell(brim,'344541')
        with fine():
            tube((0,-.014,.249),(0,-.014,.257),.011,'364D46',8)
            strip([((-.029,.125,.157),(.028,.125,.157)),
                   ((-.025,.119,.175),(.023,.119,.175)),
                   ((-.022,.113,.185),(.018,.113,.185))],'ADAA96')
    else:
        # Separate the side part from the shorter, swept crop.
        offset=.010 if cut=='swept' else -.003
        lock([(.047,.055,.177,.018),(.012,.078,.196+offset,.021),
              (-.028,.091,.184+offset,.020),(-.059,.072,.155+offset,.018),
              (-.075,.042,.127,.002)],1.06)
        with fine():
            for i in range(3):
                x=.038-.006*i
                lock([(x,.077,.183+offset,.011),(.004,.096,.191+offset-.008*i,.010),
                      (-.030,.099,.175+offset-.009*i,.009),
                      (-.057+.012*i,.091,.152+offset-.006*i,.0017)],1.21-i*.063)
            lock([(.041,.068,.190,.012),(.064,.069,.163,.014),
                  (.079,.035,.123,.008),(.077,.038,.102,.0016)],1.17)



def trainer(side,color,formal):
    # Trace an asymmetric shoe last from heel to toe. The toe curls upward,
    # the inside waist is narrower and the collar turns in above the vamp.
    footprint=[(.048,-.046),(.056,.098),(.049,.151),
               (.027,.178),(-.009,.186),(-.041,.175),(-.057,.135),
               (-.043,.021),(-.045,-.045),(-.019,-.079),(.021,-.079)]
    if side<0: footprint.reverse()
    def section(z,w,d,b):
        return [(x*w*side,y*(d if y>0 else b),z+.009*max(0,(y-.125)/.061)**2)
                for x,y in footprint]
    sole='3B302B' if formal else 'DFDCD3'
    top=.026 if formal else .035
    start=len(k.cur.f)
    shell([section(.001,.92,.96,.96),section(.009,1,1,1),
           section(top,.991,.99,.986)],sole)
    for i in range(len(footprint)):
        k.cur.m[start+i]=tint(sole,.83)
    start=len(k.cur.f)
    shell([section(top-.002,.963,.976,.953),section(.055,.974,.94,.96),
           section(.076,.95,.62,.91),section(.101,.88,.34,.82),
           section(.127,.81,.226,.75)],color,'end')
    n=len(footprint)
    for j in range(4):
        for i,(x,y) in enumerate(footprint):
            nxt=footprint[(i+1)%n]
            y=(y+nxt[1])*.5
            shade=1
            if y<-.036:
                shade=.79
            elif y>.12 and j==0:
                shade=.92 if formal else 1.17
            elif y<.064 and j==2 and not formal:
                shade=1.23
            if shade!=1:
                k.cur.m[start+j*n+i]=tint(color,shade)
    with fine():
        lace='332B28' if formal else mix(SOLE,color,.20)
        for j in range(3):
            y=.070+j*.019
            z=.113-j*.008
            t=.005 if j%2 else -.005
            strip([((.032,y-t,z-.014),(.032,y-t+.005,z-.016)),
                   ((0,y,z),(0,y+.005,z-.002)),
                   ((-.032,y+t,z-.015),(-.032,y+t+.005,z-.017))],lace)


def legs(trouser,shoe,style,seat,stride,pose,petite):
    formal=style=='suit'
    width=.94 if petite else 1
    for s in (-1,1):
        if seat:
            # Cushion front is +352 mm, top is 484.5 mm. The shins clear its
            # lip even where a heel is drawn back under the seat.
            foot,knee,spread={
                'lap':((.076*s+.043,.350+.036*s),(.086*s-.011,.459),-4*s-10),
                'type':((.159*s,.354-.043*s),(.132*s,.464),-11*s),
                'read':((.091*s-.025,.355-.033*s),(.086*s+.017,.459),-5*s+7),
                'knee':((.141*s,.357+.037*s),(.123*s,.462),-10*s)
            }[pose]
            x,y=foot
            a,b=knee
        else:
            x=s*(.096 if petite else .112)
            y=s*stride
            spread=-s*(5 if y<0 else 15)
            a=x*.93+stride*.104
            b=y*.55+(.039 if y>0 else .013)
        start=len(k.cur.v)
        trainer(s,shoe,formal)
        turn(start,(x,y,0),spread)
        hem=.091 if formal else (.117 if petite else .101)
        sec=[(hem,x,y-.006,.058,.066),(hem+.022,x,y-.007,.062,.063),
             (hem+.042,x,y-.006,.056,.058),(.178,x,y,.061,.065),
             (.210,x,y-.012,.056,.058)]
        band=len(k.cur.f)
        if seat:
            thigh=[(.079*s,.004,.583,.092,.097),(.084*s,.149,.582,.093,.095),
                   (a*.94,.272,.574,.086,.087),(a,.359,.569,.082,.081),
                   (a,b-.032,.553,.077,.077),(a,b-.008,.531,.071,.071),
                   (a,b,.499,.074,.073),(a,b,.454,.070,.069)]
            shin=[]
            for z,u,v,w,d in [(.392,x,y,.071,.075),(.319,x,y-.012,.071,.079),
                              (.258,x,y-.011,.066,.071),*reversed(sec)]:
                t=max(0,(z-.115)/.339)
                shin.append((u+(a-x)*t,v+(b-y)*t,z,w,d))
            sweep([(u,v,z,w*width,d) for u,v,z,w,d in thigh+shin],trouser,8,crease=.041)
            band=len(k.cur.f)-10
        else:
            sec.extend([(.286,x*.976,y*.78+b*.22-.019,.065,.071),
                        (.361,x*.966,y*.53+b*.47-.017,.071,.080),
                        (.439,a,b-.023,.065,.069),(.474,a,b-.011,.069,.078),
                        (.506,a,b+.003,.074,.077),(.539,a,b-.002,.069,.068),
                        (.563,a,b-.009,.076,.074),(.679,x*.83+stride*.08,b*.57-.014,.084,.087),
                        (.793,x*.79+stride*.07,b*.35-.013,.086,.095),
                        (.873,x*.73+stride*.04,-.004,.071,.078)])
            if style=='coat':
                sec=[(z,u,(v*.63 if z>.56 else v),w,d*(.87 if z>.56 else 1)) for z,u,v,w,d in sec]
            loft([(z,u,v,w*width,d) for z,u,v,w,d in sec],trouser,8,.95,.054,caps='start')
        # A turned hem catches a little less light, without a second shell.
        for j in range(8):
            k.cur.m[band+j]=tint(trouser,.90)



def bag(shell_color,side,model):
    # Four cabin cases share the grip and caster heights, but have different
    # shell proportions, wall profiles and hardware. W and D are half sizes.
    w,d,h={'alloy':(.174,.114,.513),'soft':(.167,.101,.466),
           'strap':(.163,.107,.478),'wave':(.170,.112,.495)}[model]
    dark=tint(shell_color,.62)
    accent=tint(shell_color,1.13)
    floor=.070
    top=floor+h
    z=(floor+top)*.5
    r=.039 if model=='soft' else .033
    def rim(y,inset):
        ring=[]
        for a,b,c in ((1,-1,0),(-1,-1,1),(-1,1,2),(1,1,3)):
            for j in range(3):
                t=(c+j/2)*pi/2
                ring.append((a*(w-r)+(r-inset)*cos(t),y,
                             z+b*(h/2-r)-(r-inset)*sin(t)))
        return ring
    # Roll the end faces into one continuous two-piece shell with a recessed
    # expansion zip. The centre seam is part of the contour, not an overlay.
    contour=[(-d,.018),(-d+.007,.006),(-d+.023,0),(-.016,0),(-.011,.003),
             (.011,.003),(.016,0),(d-.023,0),(d-.007,.006),(d,.018)]
    start=len(k.cur.f)
    shell([rim(y,rim_inset) for y,rim_inset in contour],shell_color)
    for i in range(12):
        k.cur.m[start+4*12+i]=SILVER if model=='alloy' else SOFT
        for j in (3,5):
            k.cur.m[start+j*12+i]=dark
        if model=='alloy' and i%3!=2:
            for j in (0,1,2,6,7,8):
                k.cur.m[start+j*12+i]='8B949B'
    if model=='soft':
        # Expandable zipped pockets, broad stitched welt and a folded pull.
        pad(0,-d-.012,z-.051,.274,.052,h*.62,tint(shell_color,.96),12,.45,.018)
        pad(0,-d-.009,z+.129,.271,.038,.098,accent,12,.48,.018)
        box((-.058,-d-.03,z+.134),(.071,.009,.031),'88583D')
        with fine():
            curve([(-.127,-d-.026,z+.053),(-.111,-d-.033,z+.076),
                   (-.073,-d-.038,z+.080),(.073,-d-.038,z+.080),
                   (.111,-d-.033,z+.076),(.127,-d-.026,z+.053)],.004,SOFT)
            box((.072,-d-.042,z+.062),(.012,.009,.041),SILVER)
    else:
        # A moulded relief is a continuous corrugated panel, so its highlights
        # roll over the ridges as the camera moves. Edge vertices turn inward.
        for s in (-1,1):
            verts=[]
            faces=[]
            count=16 if model=='alloy' else 12
            for j,t in enumerate((-.5,-.437,.42,.5)):
                for i in range(count+1):
                    u=i/count
                    x=(2*u-1)*(w-.05)
                    height=t*(h-.09)
                    if model=='wave':
                        x+=sin(2.9*t)*.017
                        height+=.034*(u-.5)
                    relief=-.001 if i in (0,count) or j in (0,3) else .002+.008*(1-cos(i*pi/2))*.5
                    verts.append((x,s*(d+relief),z+height))
                    if i and j:
                        q=len(verts)-count-3
                        face=(q,q+count+1,q+count+2,q+1)
                        faces.append(face if s==1 else face[::-1])
            with fine():
                start=len(k.cur.f)
                k.cur.add(verts,faces,shell_color,len(faces))
                for i in range(count):
                    f=start+count+i
                    k.cur.m[f]=tint(shell_color,(.975,1.012,1.026,.987)[i%4])
    if model=='strap':
        # A luggage belt follows all four rounded edges and closes at the front.
        canvas='B68A52' if shell_color=='8C3D43' else '5A817B'
        band=[(0,-d-.013),(w-.046,-d-.013),(w-.011,-d-.006),(w+.006,-d+.019),
              (w+.006,d-.019),(w-.011,d+.006),(w-.046,d+.013),
              (-w+.046,d+.013),(-w+.011,d+.006),(-w-.006,d-.019),
              (-w-.006,-d+.019),(-w+.011,-d-.006),(-w+.046,-d-.013),(0,-d-.013)]
        strip([((x,y,z+.061),(x,y,z+.013)) for x,y in band],canvas)
        pad(.022,-d-.018,z+.036,.081,.016,.059,SOFT,8)
        box((.031,-d-.028,z+.036),(.041,.006,.030),RUBBER)
    # Paired swivel casters. The last few millimetres of hub detail disappear
    # with the small hardware at distance, leaving the silhouette intact.
    for a in (-1,1):
        for b in (-1,1):
            start=len(k.cur.v)
            for j in (-1,1):
                with fine(j!=a):
                    tube((.015*j-.008,0,.029),(.015*j+.008,0,.029),.028,RUBBER,8)
            box((0,0,.054),(.022,.032,.050),SOFT)
            with fine():
                tube((a*.021,0,.029),(a*.025,0,.029),.013,'868B8E',7)
            turn(start,(a*(w-.043),b*(d-.038),0),a*14+b*11)
    for s in (-1,1):
        x=s*.069
        box((x,.041,(top+.897)/2),(.014,.018,.897-top+.006),SILVER)
        box((x,.041,top+.058),(.020,.024,.117),'metal:797E86')
        box((x,.041,top+.008),(.029,.031,.021),SOFT)
    # Moulded grip for the telescopic handle, plus the short carry handle.
    sweep([(x,.041,z0,.017,.016) for x,z0 in
           ((-.069,.868),(-.069,.888),(-.056,.901),(-.027,.903),
            (.027,.903),(.056,.901),(.069,.888),(.069,.868))],RUBBER,7)
    with fine():
        sweep([(x,-.037,top+dz,.014,.008) for x,dz in
               ((-.083,-.002),(-.061,.021),(.056,.021),(.082,-.003))],dark,6)
        if model=='alloy':
            for i in (-1,1):
                box((side*(w+.002),0,z+.151*i),(.013,.058,.048),'metal:8C969E')
                box((side*(w+.010),.003,z+.151*i),(.006,.034,.025),RUBBER)
        box((side*(w+.003),.001,z+.089),(.014,.038,.074),SOFT)
        for j in (-1,1):
            box((side*(w+.010),.004,z+.089+.017*j),(.005,.022,.010),SILVER)
    if model in ('alloy','wave'):
        # Retain the high-contrast tag even from the far end of the queue.
        path=[(-.018,.008),(-.035,.030),(-.066,.025),(-d,.004),
              (-d-.014,-.024),(-d-.016,-.077),(-d-.023,-.102)]
        strip([((.068+j*.002,y,top+dz),(.023+j*.002,y,top+dz))
               for j,(y,dz) in enumerate(path)],'E9E6D9')
        k.cur.m[-1]='536B88' if model=='alloy' else '976149'


def backpack(color,trim):
    # Padded shoulder yokes narrow into webbing at the bottom. They follow
    # the chest, turn over the shoulders and return to the pack at the waist.
    daypack=color=='373F4A'
    leather='835934' if daypack else '674538'
    for s in (-1,1):
        p=[(.098,-.181,1.041,.016),(.149,-.089,1.088,.014),
           (.169,.015,1.129,.013),(.152,.064,1.195,.021),
           (.133,.102,1.309,.028),(.119,.089,1.378,.027),
           (.118,.058,1.419,.027),(.124,.007,1.441,.026),
           (.128,-.047,1.423,.025),(.119,-.087,1.398,.024),
           (.089,-.158,1.356,.020)]
        sweep([(s*x,y,z,w,.008) for x,y,z,w in p],trim,6,False)
        with fine():
            box((s*.144,.099,1.260),(.046,.015,.025),RUBBER)
            box((s*.144,.107,1.263),(.029,.006,.013),'636669')
            sweep([(s*.144,.102,1.256,.013,.004),(s*.144,.103,1.192,.013,.004),
                   (s*.156,.089,1.153,.013,.004)],trim,5)
    # The flared body settles against the lower back. Darker cordura base.
    first=len(k.cur.f)
    loft([(.963,0,-.178,.109,.067),(.986,0,-.178,.144,.091),
          (1.039,0,-.182,.149,.095),(1.095,0,-.181,.153,.094),
          (1.212,0,-.179,.149,.094),(1.323,0,-.172,.143,.089),
          (1.374,0,-.169,.116,.069),(1.400,0,-.161,.083,.048),
          (1.413,0,-.151,.045,.036)],color,16,.69,.028)
    for i in range(32):
        k.cur.m[first+i]=tint(trim,.95)
    for s in (-1,1):
        # Gusset on each side; one holds a small insulated bottle.
        if s==1 and daypack:
            loft([(1.088,.157,-.186,.030,.030),(1.206,.157,-.186,.033,.033),
                  (1.231,.157,-.186,.030,.030),(1.245,.157,-.186,.022,.022)],'8DA39B',10)
            tube((.157,-.186,1.242),(.157,-.186,1.270),.023,'4F5C54',10)
        loft([(1.017,.127*s,-.188,.022,.035),
              (1.058,.149*s,-.187,.039,.048),(1.140,.150*s,-.186,.042,.057),
              (1.16,.151*s,-.184,.040,.050)],trim,9,.78,.035)
        with fine():
            curve([(s*.149,-.205,1.14),(s*.145,-.206,1.286),(s*.123,-.204,1.353),
                   (s*.080,-.201,1.391),(0,-.193,1.408)],.0048,trim)
            box((s*.133,-.211,1.320),(.013,.012,.041),leather)
    if daypack:
        loft([(1.022,0,-.251,.098,.026),(1.047,0,-.260,.121,.040),
              (1.154,0,-.264,.121,.036),(1.199,0,-.258,.107,.034),
              (1.216,0,-.250,.084,.026)],tint(color,1.08),12,.57,.027)
        pad(0,-.262,1.278,.063,.014,.036,'997054',8)
        with fine():
            curve([(-.113,-.278,1.128),(-.091,-.294,1.154),(-.025,-.300,1.168),
                   (.041,-.299,1.180),(.090,-.290,1.188)],.0054,trim)
            box((.068,-.302,1.166),(.012,.008,.039),leather)
            box((0,-.271,1.277),(.035,.004,.010),trim)
    else:
        pad(0,-.262,1.108,.242,.062,.152,trim,12,.59,.024)
        loft([(1.202,0,-.265,.096,.016),(1.240,0,-.254,.127,.037),
              (1.346,0,-.208,.137,.067),(1.395,0,-.167,.098,.057)],
             tint(color,1.09),12,.57,.032)
        for s in (-1,1):
            sweep([(s*.074,y,z,.013,.005) for y,z in
                   ((-.297,1.102),(-.291,1.242),(-.266,1.339),(-.204,1.387))],leather,6)
            with fine():
                box((s*.074,-.297,1.215),(.038,.013,.044),'metal:B89867')
                box((s*.074,-.304,1.215),(.024,.006,.031),RUBBER)
    curve([(-.049,-.148,1.38),(-.039,-.158,1.428),(0,-.160,1.436),
           (.038,-.158,1.429),(.051,-.151,1.38)],.009,trim,6)



def satchel(color):
    # The shoulder strap runs diagonally to the two ends of the bag. The
    # back and front attachment points are independent of the hip pocket.
    edge=tint(color,.73)
    brass='metal:BA9766'
    outline=[(-.173,-.213,.959),(-.151,-.138,1.001),(-.123,-.111,1.073),
             (.012,-.119,1.287),(.112,-.086,1.409),(.129,-.033,1.436),
             (.127,.023,1.437),(.116,.073,1.421),(.096,.099,1.392),
             (.058,.119,1.345),(.017,.137,1.308),
             (-.096,.113,1.138),(-.161,.070,1.055),(-.191,-.028,.944)]
    sweep([(x,y,z,.015,.005) for x,y,z in outline],edge,6)
    # The main gusset bows slightly. The flap rolls out over the side seam.
    loft([(.775,-.161,-.126,.052,.097),(.793,-.164,-.126,.072,.124),
          (.857,-.169,-.128,.073,.126),(.935,-.167,-.130,.070,.116),
          (.957,-.168,-.129,.053,.099)],color,14,.55,.022)
    loft([(.870,-.186,-.139,.048,.105),(.886,-.184,-.132,.063,.126),
          (.943,-.174,-.135,.073,.126),(.965,-.164,-.135,.062,.114),
          (.978,-.153,-.125,.034,.093)],tint(color,1.1),12,.52)
    pad(-.243,-.132,.865,.016,.041,.074,edge,8)
    box((-.254,-.131,.866),(.010,.043,.025),brass)
    with fine():
        for y in (-.217,-.047):
            curve([(-.209,y,.945),(-.212,y,.973),
                   (-.197,y,.981),(-.179,y,.972),(-.179,y,.945)],.004,brass,5)
        curve([(-.218,-.245,.896),(-.237,-.205,.876),(-.240,-.118,.873),
               (-.236,-.059,.882),(-.222,-.022,.901)],.004,edge,5)
        box((-.174,-.257,.900),(.041,.009,.021),brass)
        box((-.256,-.131,.870),(.011,.024,.013),edge)



def holdall():
    """Soft overnight bag on the spare seat. The chair already owns its block."""
    start=len(k.cur.v)
    leather='825039'
    start_face=len(k.cur.f)
    loft([(0,0,0,.205,.096),(.028,0,.003,.23,.114),(.13,.005,.01,.233,.121),
          (.208,-.002,.011,.215,.097),(.247,-.002,.015,.197,.053),
          (.256,.003,.017,.191,.022)],'B58D67',16,.60,.037)
    for j in range(5):
        for i in (0,1,6,7,8,9,14,15):
            k.cur.m[start_face+j*16+i]='97664B'
    pad(0,0,.024,.463,.234,.045,leather,16,.51)
    for s in (-1,1):
        x=s*.117
        contour=[(x,-.12,.04),(x,-.12,.157),(x,-.083,.216),
                 (x,-.029,.261),(x,.065,.25),(x,.128,.148),(x,.114,.04)]
        sweep([(*pt,.018,.004) for pt in contour],leather,6)
        with fine():
            box((x,-.122,.14),(.041,.011,.040),'metal:C4A467')
            box((x,-.129,.14),(.027,.006,.028),leather)
            curve([(s*.182,-.109,.030),(s*.184,-.102,.128),(s*.176,-.078,.203),
                   (s*.169,-.020,.251),(s*.164,.056,.248),(s*.175,.094,.180),
                   (s*.181,.109,.031)],.0052,leather)
    for s in (-1,1):
        curve([(-.12,s*.064,.22),(-.094,s*.038,.302),(-.057,s*.032,.336),
               (.05,s*.041,.336),(.091,s*.052,.322),(.117,s*.081,.213)],.011,leather,6)
    pad(0,-.118,.129,.085,.014,.046,leather,8)
    with fine():
        curve([(-.199,.014,.239),(-.172,.016,.257),(.162,.016,.257),
               (.203,.016,.237)],.0053,'4B362A')
        box((.138,-.002,.255),(.016,.042,.011),'metal:C4A467')
        box((0,-.128,.132),(.052,.004,.012),'D5AC76')
    turn(start,(14.94,104.24,-11.7+.486),-11)


def palm(wrist,centre,side,skin,gesture):
    x,y,z=centre
    s=side
    pinch=gesture in ('phone','type','read','passport')
    if gesture=='ticket':
        across=(.57,0,.82)
        thumb=(x-s*.029,y+.004,z+.022)
    elif pinch:
        across=(0,.48,.88)
        thumb=(x-s*.035,y-.011,z+.016)
    elif gesture=='rail':
        across=(1,0,0)
        thumb=(x+s*.035,y-.024,z-.017)
    elif gesture=='knee':
        across=(1,0,.13*s)
        thumb=(x-s*.041,y+.025,z+.008)
    elif gesture=='lap':
        across=(0,1,0)
        thumb=(x-s*.016,y-.038,z+.007)
    else:
        across=(.41,.91,.08)
        thumb=(x-s*.010,y+.032,z-.011)
    axis=unit(sub(centre,wrist))
    back=unit(cross(axis,across))
    rings=[]
    for t,w,d in ((-.14,.026,.019),(.51,.033,.022),(.89,.035,.018),(1.14,.030,.013)):
        c=add(wrist,mul(sub(centre,wrist),t))
        rings.append([add(c,add(mul(across,w*cos(j*pi/3)),mul(back,d*sin(j*pi/3))))
                      for j in range(6)])
    shell(rings,skin,'end')
    base=mul(add(wrist,centre),.5)
    joint=add(mul(add(base,thumb),.5),(0,-.005,.004))
    sweep([(*base,.014,.012),(*joint,.012,.011),(*thumb,.007,.008)],skin,5,'end')
    for j,length in enumerate((.058,.065,.062,.051)):
        dx=(j-1.5)*.0156
        if gesture=='ticket':
            a=add(centre,mul(across,dx))
            if j==3:
                b=(a[0],y+.023,a[2]+.009)
                c=(a[0],y+.047,a[2]+.016)
                d=(a[0],y+.069,a[2]+.021)
            else:
                b=(a[0],y+.022,a[2])
                c=(a[0]-s*.013,y+.032,a[2]-.014)
                d=(a[0]-s*.025,y+.020,a[2]-.021)
        elif gesture=='rail':
            a=(x+dx,y,z-.002)
            b=(x+dx,y+.023,z-.010)
            c=(x+dx,y+.020,z-.036)
            d=(x+dx,y+.004,z-.042)
        elif pinch:
            a=add(centre,mul(across,dx))
            b=(x+s*.001,y+.025+dx*.52,z+dx*.76)
            c=(x-s*.016,y+.033+dx*.52,z+dx*.76)
            d=(x-s*(length-.032),y+.031+dx*.52,z+dx*.76)
        elif gesture=='knee':
            a=(x+dx,y,z+dx*s*.13)
            b=(x+dx-s*.009,y+length*.39,z+.001)
            c=(x+dx-s*.013,y+length*.77,z-.001)
            d=(x+dx-s*.016,y+length,z-.009)
        elif gesture=='lap':
            a=(x,y+dx,z)
            b=(x-s*.023,y+dx+.005,z+.003)
            c=(x-s*.041,y+dx+.008,z-.008)
            d=(x-s*length,y+dx+.004,z-.016)
        else:
            a=add(centre,mul(across,dx))
            b=(x+dx*.40,y+dx+.003,z-length*.43)
            c=(x+dx*.41-s*.012,y+dx+.002,z-length*.8)
            d=(x+dx*.49-s*.029,y+dx-.003,z-length*.89)
        with fine(j in (0,3)):
            sweep([(*a,.009,.0092),(*b,.0084,.0082),(*c,.0075,.007),(*d,.005,.0057)],skin,5,'end')


def mobile():
    # The screen is on the passenger's side. A raised pair of lens housings
    # on the opposite face is visible from the queue.
    pad(0,0,0,.078,.012,.149,'2A303B',10,.43,.004)
    box((0,-.007,0),(.069,.003,.132),'688295')
    with fine():
        box((0,-.009,.043),(.053,.0015,.017),'D1E3E8')
        box((.003,-.009,-.012),(.055,.0015,.062),'B3C9D3')
        box((-.022,.007,.054),(.024,.004,.033),'404650')
        for j in (-1,1):
            tube((-.022,.008,.054+j*.007),(-.022,.012,.054+j*.007),.006,'1B1E2A',7)


def paperback():
    # The book lies across both palms. Its spine and curled pages turn as one.
    for s in (-1,1):
        for j,(d,w,h,material) in enumerate(((.005,.114,.085,'3A5E69'),(-.006,.111,.081,'E4DDCB'))):
            top=[]
            for t in (0,.12,.37,.8,1):
                x=s*t*w
                y=d-.019*sin(pi*t*.87)-.004*t
                thick=.0015 if j==0 else .009
                top.append([(x,y-thick,-h),(x,y+thick,-h),(x,y+thick,h),(x,y-thick,h)])
            shell(top if s>0 else top[::-1],material)
    with fine():
        box((.045,-.011,-.084),(.009,.002,.023),'A64F3B')


def sleeve(side,coat,trim,skin,gesture,style,petite):
    # The shoulder cap turns into a rounded elbow before reaching the watch,
    # wrist or cuff. Keep palm contact points in the hand-held prop's frame.
    s=side
    shoulder=(s*.190,.002,1.344)
    if gesture=='rail':
        elbow=(s*.262,.021,1.120)
        wrist=(s*.318,.106,.974)
        hand=(s*.364,.140,.924)
    elif gesture=='ticket':
        elbow=(s*.210,.229,1.251)
        wrist=(s*.118,.489,1.384)
        hand=(s*.090,.551,1.426)
    elif gesture in ('phone','type'):
        both=gesture=='type'
        elbow=(s*.223,.079,1.099)
        wrist=(s*(.089 if both else .123),.283,1.222)
        hand=(s*(.044 if both else .088),.326,1.256)
        if s<0 or not both:
            start=len(k.cur.v)
            mobile()
            turn(start,(0 if both else s*.049,.343,1.277),0 if both else -s*14,31)
    elif gesture=='passport':
        elbow=(s*.246,.057,1.113)
        wrist=(s*.159,.227,1.056)
        hand=(s*.111,.263,1.033)
        start=len(k.cur.v)
        pad(0,0,0,.099,.012,.132,'702F3C',8,.34,.003)
        box((.005,-.007,.034),(.086,.005,.161),'F0EEDF')
        with fine():
            box((0,.007,.036),(.049,.003,.007),'C7B076')
            tube((0,.006,0),(0,.009,0),.013,'BDA466',10)
            box((.005,-.004,.096),(.086,.004,.015),'416781')
        turn(start,(s*.073,.282,1.027),s*14,17)
    elif gesture=='read':
        elbow=(s*.222,.074,1.112)
        wrist=(s*.146,.256,1.112)
        hand=(s*.109,.307,1.135)
        if s<0:
            start=len(k.cur.v)
            paperback()
            turn(start,(0,.339,1.158),0,43)
    elif gesture=='lap':
        elbow=(s*.219,.038,1.113)
        wrist=(s*.070,.231-.012*s,1.042+.018*s)
        hand=(s*.015,.266-.013*s,1.028+.019*s)
    elif gesture=='knee':
        elbow=(s*.213,.040,1.115)
        wrist=(s*.139,.264,1.080)
        hand=(s*.114,.326,1.058)
    elif gesture=='pocket':
        elbow=(s*.259,-.063,1.164)
        wrist=(s*.159,.071,.996)
        hand=(s*.118,.080,.945)
    else:
        elbow=(s*.236,-.024,1.108)
        wrist=(s*.226,.043,.861)
        hand=(s*.215,.060,.799)
    def at(a,b,t,w,d):
        return (*add(mul(a,1-t),mul(b,t)),w,d)
    def arm(t,w,d):
        x,y,z=add(mul(shoulder,1-t),mul(elbow,t))
        return (x,y+.010*sin(t*pi),z,w,d)
    def fore(t,w,d):
        return at(elbow,wrist,t,w,d)
    crease=.036 if style in ('suit','coat') else .062
    elbow_in=arm(.61,0,0)[:3]
    elbow_out=fore(.4,0,0)[:3]
    def bend(t,w,d):
        a=add(mul(elbow_in,1-t),mul(elbow,t))
        b=add(mul(elbow,1-t),mul(elbow_out,t))
        return at(a,b,t,w,d)
    sec=[(s*.158,.003,1.393,.018,.024),(s*.170,.002,1.385,.042,.052),
         (s*.181,.001,1.370,.059,.067),(*shoulder,.070,.078),
         arm(.23,.072,.079),arm(.56,.066,.071),
         bend(.29,.063,.064),bend(.55,.056,.060),bend(.82,.062,.062),
         fore(.35,.054,.053),fore(.43,.058,.057),fore(.76,.050,.049),fore(.89,.043,.044)]
    formal=style=='suit'
    sec.extend([fore(.927,.045,.046),fore(.975 if formal else .987,.039,.040)])
    if petite:
        sec=[(x,y,z,w*.92,d*.94) for x,y,z,w,d in sec]
    # Use one continuous sweep through the ribbed cuff to avoid intersecting
    # sleeve and cuff rims when the forearm turns towards a held object.
    sweep(sec,coat,8,caps='end',crease=crease)
    if not formal:
        for i in range(len(k.cur.f)-17,len(k.cur.f)):
            k.cur.m[i]=trim
    if formal:
        sweep([fore(.968,.034,.035),at(wrist,hand,.103,.033,.033)],'E5E2D9',8)
        with fine():
            for t in (.74,.80,.86):
                v=fore(t,0,0)[:3]
                tube(add(v,(s*.038,0,0)),add(v,(s*.051,0,0)),.0055,'2A2D37',5)
    elif gesture in ('phone','type') and (gesture!='type' or s==-1):
        with fine():
            p=at(wrist,hand,.14,0,0)[:3]
            tube(wrist,at(wrist,hand,.27,0,0)[:3],.030,'4B423B',8)
            pad(*add(p,(side*.026,.008,.011)),.015,.034,.033,'596273',8)
    if gesture!='pocket':
        palm(wrist,hand,side,skin,gesture)
    else:
        # Only the heel of the palm is visible inside the pocket opening.
        sweep([(*wrist,.026,.021),(*hand,.030,.018)],skin,8)



def jacket(color,trim,style,scarf,petite):
    formal=style in ('coat','suit')
    lining='E9E7DF' if formal else 'DFD9CD'
    # Cut the jacket on a curved, asymmetric waist. Front fasteners and panels
    # below all use this same profile, including the turn from chest to neck.
    sections=[(.843,.003,-.003,.181,.123),(.894,.003,0,.182,.124),
              (.952,0,.002,.174,.116),(.996,0,.001,.168,.110),
              (1.061,-.002,.002,.163,.105),(1.114,-.003,.002,.164,.109),
              (1.266,0,.002,.181,.122),
              (1.321,0,.001,.188,.118),(1.368,0,0,.199,.106),
              (1.401,0,0,.199,.094),(1.422,0,.002,.166,.083),
              (1.436,0,.004,.121,.076),(1.454,0,.009,.069,.067)]
    if style=='coat':
        sections[:4]=[(.648,.005,-.004,.218,.171),(.687,.004,-.006,.214,.164),
                      (.823,.008,-.009,.196,.140),(.954,0,-.001,.183,.123),
                      (1.022,-.001,.002,.166,.110)]
    if not formal:
        sections[:5]=[(.845,.006,-.002,.174,.120),(.881,.003,.001,.175,.119),
                      (.894,.003,.003,.184,.128),(.921,0,.004,.186,.130),
                      (.954,.005,.002,.174,.123),(.987,0,-.004,.178,.121),
                      (1.037,-.003,0,.169,.111)]
    if petite:
        sections=[(z,x,y+.007*exp(-((z-1.254)/.093)**2),w*(1-.109*exp(-((z-1.085)/.136)**2)),
                   d-.007*exp(-((z-1.089)/.123)**2)) for z,x,y,w,d in sections]
    power=.91
    rings=[]
    for j,(z,x,y,w,d) in enumerate(sections):
        row=[]
        for i in range(12):
            a=2*pi*i/12
            # Diagonal compression folds, stronger on the turned hip.
            edge=abs(cos(a))
            drape=(.027 if formal else .055)*(.53*sin(5*a+j*.22)+.47*sin(3*a+j*1.13))
            drape*=edge*(.21+.79*exp(-((z-.975)/.225)**2))
            row.append((x+w*(1+drape)*shaped(cos(a),power),
                        y+d*(1+drape)*shaped(sin(a),power),
                        z+edge*(.012*sin(2*a+j*1.11)+.004*sin(5*a))*min(1,(1.46-z)*8)))
        rings.append(row)
    start=len(k.cur.f)
    shell(rings,color,'start')
    if not formal:
        for i in range(12):
            k.cur.m[start+i]=trim

    def front(x,z,offset=0):
        for a,b in zip(sections,sections[1:]):
            if z<=b[0]: break
        t=max(0,min(1,(z-a[0])/(b[0]-a[0])))
        cx,cy,w,d=[u*(1-t)+v*t for u,v in zip(a[1:],b[1:])]
        return (x,cy+offset+d*max(0,1-(abs(x-cx)/w)**(2/power))**(power/2),z)

    def panel(rows,offset,material,columns=2):
        # Cloth follows the actual chest radius across its width. Row fields
        # are height, left and right edges, with an optional raised outer lip.
        verts=[]
        faces=[]
        for j,(z,left,right,*extra) in enumerate(rows):
            for i in range(columns+1):
                t=i/columns
                lip=(extra[0] if extra else 0)*t
                verts.append(front(right*(1-t)+left*t,z,offset+lip))
                if j and i:
                    a=len(verts)-columns-3
                    faces.append((a,a+1,a+columns+2,a+columns+1))
        k.cur.add(verts,faces,material,len(faces))

    if formal:
        # Collar stand, shirt, narrow fold-back collar and a notched lapel.
        loft([(1.408,0,.010,.078,.069),(1.439,0,.012,.081,.075),
              (1.472,0,.014,.070,.069)],lining,12,.91)
        panel([(1.158,-.004,.004),(1.237,-.031,.031),(1.313,-.048,.048),
               (1.374,-.063,.063),(1.415,-.070,.070),(1.446,-.054,.054)],.004,lining,4)
        for s in (-1,1):
            def lapel(rows,depth,mat):
                panel([(z,min(s*a,s*b),max(s*a,s*b)) for z,a,b in rows],depth,mat,3)
            lapel([(1.143,.001,.008),(1.234,.022,.066),(1.304,.041,.103),
                   (1.335,.049,.118),(1.349,.054,.085),(1.409,.062,.072)],
                  .012,mix(color,trim,.5))
            if not scarf:
                lapel([(1.331,.058,.082),(1.363,.055,.102),(1.419,.061,.087),
                       (1.445,.057,.066)],.017,tint(color,1.09))
            if style=='suit':
                lapel([(1.376,.036,.038),(1.413,.012,.051),(1.446,.018,.059),
                       (1.461,.022,.047)],.010,'F5F2EA')
                lapel([(.956,.066,.145),(.982,.070,.148)],.007,trim)
            else:
                lapel([(.856,.140,.151),(.891,.128,.143),(.972,.084,.099)],
                      .007,trim)
        if style=='suit':
            tie='753948' if color=='364355' else '3F516B'
            panel([(1.172,-.005,.005),(1.235,-.020,.020),(1.315,-.016,.016),
                   (1.380,-.011,.011),(1.420,-.009,.009)],.013,tie)
            loft([(1.393,0,.106,.010,.009),(1.42,.001,.101,.019,.011),
                  (1.431,.001,.098,.017,.009)],tint(tie,1.12),8,.58)
            panel([(1.292,-.143,-.063),(1.303,-.143,-.063)],.008,trim,4)
            with fine():
                panel([(1.303,-.127,-.076),(1.309,-.127,-.079),
                       (1.322,-.116,-.105)],.005,'C5B9B1')
        else:
            waist=.151 if petite else .169
            loft([(1.015,0,.002,waist+.004,.110),
                  (1.067,0,.002,waist,.105)],trim,16,.91)
            box((0,.118,1.040),(.059,.011,.034),'metal:BC9F6B')
            panel([(.923,.053,.082),(1.013,.023,.055),(1.057,.017,.049)],.014,trim)
            panel([(.655,-.017,.008),(.817,-.012,.011),(.958,-.009,.013),
                   (1.143,-.007,.009)],.006,tint(color,.925))
        with fine():
            for i in range(2 if style=='suit' else 3):
                z=1.14-i*.073
                p=front(.004,z,.004)
                tube(p,add(p,(0,.007,0)),.0085,'393332' if style=='suit' else '765340',7)
    else:
        if style!='pullover':
            edge=[front(.002,z,.003) for z in (.851,.883,.919,.953,1.036,1.12,1.27,1.35,1.408,1.447)]
            sweep([(*p,.005,.004) for p in edge],trim,5,False)
            for s in (-1,1):
                p=[front(s*x,z,.007) for x,z in ((.133,.911),(.111,.96),(.088,1.016))]
                sweep([(*v,.008,.004) for v in p],trim,5,False)
            with fine():
                box(front(.002,1.382,.011),(.011,.007,.032),SILVER)
        if style=='hood':
            loft([(1.219,0,-.117,.056,.038),(1.272,0,-.123,.109,.061),
                  (1.37,0,-.109,.161,.091),(1.426,0,-.084,.143,.081),
                  (1.463,0,-.061,.114,.068)],trim,12,.89,.078)
            loft([(1.414,0,.004,.105,.091),(1.45,0,.007,.116,.101),
                  (1.482,0,.009,.095,.086)],tint(color,.91),12,.94,.062)
            with fine():
                for s in (-1,1):
                    tip=front(s*.060,1.273+.017*s,.012)
                    curve([(s*.062,.091,1.429),(s*.061,.114,1.361),
                           (s*.057,.131,1.317),tip],.0034,SOLE)
                    tube(tip,add(tip,(0,0,-.02)),.0041,SILVER,5)
        elif style=='pullover':
            loft([(1.427,0,.006,.095,.076),(1.449,0,.01,.075,.067),
                  (1.467,0,.014,.063,.063)],trim)
        else:
            loft([(1.412,0,.006,.100,.085),(1.452,0,.012,.091,.082),
                  (1.476,0,.014,.088,.078)],trim,12,.89)
    if scarf:
        # Two folds cross at the throat, then a short end tucks under the long one.
        loft([(1.365,0,.013,.104,.093),(1.404,.004,.015,.127,.116),
              (1.443,0,.010,.118,.102),(1.47,-.009,.014,.119,.110),
              (1.497,-.004,.012,.102,.097)],scarf,14,1,.047)
        loft([(1.209,.062,.141,.033,.012),(1.298,.042,.145,.034,.016),
              (1.393,-.020,.128,.044,.020)],tint(scarf,.85),8,.71,.033)
        loft([(1.061,-.032,.135,.039,.012),(1.141,-.046,.141,.042,.016),
              (1.263,-.040,.161,.042,.016),(1.32,-.024,.166,.045,.018),
              (1.405,.035,.125,.048,.021)],scarf,10,.61,.038)



def adult(at,angle,size,look,cut,style,clothes,gesture,*,case=None,pack=None,purse=None,
          scarf=None,glasses=False,stride=.048,seat=False):
    skin,hair,coat,pants,shoe=clothes
    start=len(k.cur.v)
    petite=cut in ('bob','tail','bun')
    legs(pants,shoe,style,seat,stride,gesture[0],petite)
    body=len(k.cur.v)
    first_part=len(k.cur.f)
    trim=tint(coat,.82)
    jacket(coat,trim,style,scarf,petite)
    # Continue the neck into the skull. The nape of someone looking down
    # must still meet the head when the animation turns it to either side.
    neck=len(k.cur.v)
    loft([(1.438,0,.014,.061,.063),
          (1.499,0,.023,.056,.059),(1.544,0,.036,.054,.060),
          (1.583,0,.048+.036*sin(radians(look[1])),.047,.054)],skin,10,caps=False)
    head=len(k.cur.v)
    focused=any(g in gesture for g in ('phone','type','read'))
    gaze=(-.0015*sin(radians(look[0])), -.0023 if focused else -.0003)
    shape_head(skin,hair,cut,glasses,gaze)
    if 'type' in gesture:
        headphones()
    turn(head,(.004,.045,1.488),*look)
    last_head=len(k.cur.v)
    if pack:
        backpack(pack,tint(pack,.72))
    if purse:
        satchel(purse)
    for s,action in zip((-1,1),gesture):
        sleeve(s,coat,trim,skin,action,style,petite)
    last_part=len(k.cur.f)
    if seat:
        # Keep the pelvis 10 cm over the cushion as the upper body leans.
        bend={'type':14,'read':9,'lap':4}.get(gesture[0],11)
        for i in range(body,len(k.cur.v)):
            k.cur.v[i]=sub(k.cur.v[i],(0,0,.926))
        turn(body,(0,0,.59),angle=look[0]*.12,nod=bend)
        for i in range(body,len(k.cur.v)):
            x,y,z=k.cur.v[i]
            if z<.488:
                k.cur.v[i]=(x,y,.488)
    else:
        lean=.074 if focused else (.031 if 'passport' in gesture else .008)
        for i in range(body,len(k.cur.v)):
            x,y,z=k.cur.v[i]
            progress=max(0,z-.974)
            turn_in=stride*min(1,progress/.36)
            k.cur.v[i]=(x+stride*.51*progress-y*turn_in,
                        y+lean*progress+x*turn_in,z-.39*turn_in*x)
    if case:
        s=1 if gesture[1]=='rail' else -1
        begin=len(k.cur.v)
        bag(case[0],s,case[1])
        turn(begin,(s*.364,.10,0))
    turn(start,at,angle,scale=size)
    # On the untextured upper body, store each vertex relative to the final
    # neck pivot. Use the third ring, below the part tucked into the head.
    # Offsets 2 and 4 identify torso and rigid head. Legs and cases stay put.
    ax,ay=tuple(sum(v[j] for v in k.cur.v[neck+20:neck+30])/10 for j in (0,1))
    for i in range(first_part,last_part):
        face=k.cur.f[i]
        offset=4 if head<=face[0]<last_head else 2
        k.cur.uv[i]=[(offset+k.cur.v[v][0]-ax,1-(k.cur.v[v][1]-ay)) for v in face]
    # Clearance for both the figure and the case, bounded by the queue rails.
    points=k.cur.v[start:]
    k.block(min(p[0] for p in points)-.01,min(p[1] for p in points)-.01,
            max(p[0] for p in points)+.01,max(p[1] for p in points)+.01,at[2])


def public_concourse():
    # Heights are Blender Z, identical to terminal.F1, F2 and F3_PUBLIC.
    # Keep the two station gate lines and the full tactile path unobstructed.
    f1,f2,f3=-18.6,-11.7,-5.0
    group('station',36,12)
    # JR screen at X=13.465, in the middle of the bank. The extended
    # index finger stops just short of the LCD, above the payment shelf.
    adult((12.818,-99.23,f2),-90,1.017,(3,7),'crop','knit',
          ('CC9775','302B28','72918E','323C4D','615C51'),('ticket','rail'),
          case=('805055','wave'),stride=.036)
    # Look up to the fare map from a second row, not through the touch screen.
    adult((10.74,-96.86,f2),-77,.954,(-11,-17),'bob','coat',
          ('E3BA9C','44372F','D0B890','424D5D','E2DDD2'),('rail','relax'),
          case=('415970','soft'),purse='764632',stride=-.061)
    # Waiting near the timetable across from the machines.
    adult((2.51,-99.26,f2),153,1.047,(-29,-9),'swept','hood',
          ('B87E5A','302F36','384B63','A09580','343235'),('pocket','rail'),
          case=('AFB6BC','alloy'),stride=.099)
    adult((12.26,-85.762,f2),-93,.959,(-15,22),'tail','pullover',
          ('DCA581','50352E','954C43','40434B','DDCFBF'),('rail','phone'),
          case=('617F78','strap'),stride=.031)
    finish_group()

    # The 2F side bridge runs from X=12.2 to 16.6. Both figures are behind
    # the glazed rail opposite the Canyon viewpoint, off the guided crossing.
    # The pair is also used at the airside shop and kiosk, 100 m away.
    group('crossing',37,13)
    adult((15.97,-14.09,f2),153,.968,(-7,24),'tail','knit',
          ('DFB294','352A28','A4513E','464756','CFC7BA'),('rail','phone'),
          case=('B8B7AA','alloy'),stride=.075)
    adult((15.86,-10.90,f2),13,1.021,(-12,-6),'crop','pullover',
          ('BB8264','363234','48616F','40474B','78644D'),('pocket','relax'),
          pack='825C41',glasses=True,stride=-.07)
    finish_group([(2.40,99.61)])

    # Waiting outside the arrivals lanes. Leave the cart bank, transverse
    # tactile strip and the lift approach at X=18.2 clear.
    group('arrivals',36,12)
    adult((8.60,-3.66,f1),17,1.034,(-6,-5),'swept','knit',
          ('D6A282','3C3631','92816B','384250','453D35'),('rail','passport'),
          case=('415662','wave'),stride=-.083)
    adult((5.38,-3.16,f1),-39,.954,(-13,23),'bun','pullover',
          ('C28D6C','352E2C','557A76','493F3B','DBC8AF'),('relax','phone'),
          purse='874B39',scarf='C18558',stride=.05)
    finish_group()
    # Public 3F gallery, outside the operating lift and behind the handrail.
    group('gallery',32,11)
    adult((23.49,-.055,f3),151,.993,(18,11),'bob','knit',
          ('D3A380','3D322B','A56B4E','495166','DDDFD4'),('relax','rail'),
          case=('7A614E','soft'),stride=.063)
    finish_group()


def build():
    # Each person stays within a roped switchback alongside the check-in desks.
    group('queue.north')
    adult((4.49,21.95,0),14,1.017,(14,25),'crop','knit',
          ('D49C76','302D2E','467074','384358','4D504E'),('phone','rail'),
          case=('A3B3B9','alloy'),pack='373F4A',glasses=True,stride=.079)
    adult((4.48,23.73,0),33,.955,(8,3),'tail','coat',
          ('E2B798','4A3028',SAND,'374355','E3DBCD'),('passport','rail'),
          case=('8C3D43','strap'),scarf='A7513D',stride=-.062)
    adult((4.53,25.31,0),3,1.061,(26,1),'swept','suit',
          ('BC845C','343234','364355','404758',BROWN),('relax','rail'),
          case=('434958','soft'),stride=.044)
    finish_group([(14.4,8.48)])
    group('queue.south')
    adult((9.92,22.89,0),-26,.962,(-21,24),'bob','pullover',
          ('E4B899','3A3532','A34835',INDIGO,'D3C2AA'),('rail','phone'),
          case=('6D8781','wave'),stride=.051,purse='764E3B')
    adult((9.83,24.50,0),-10,1.028,(7,-5),'cap','hood',
          ('C9946D','433632','898D74','B4A791','333A43'),('rail','pocket'),
          case=('BB8355','soft'),stride=.103)
    adult((9.96,28.56,0),-51,.944,(-7,7),'bun','coat',
          ('BF8A69','312B2F','566486','30374A','F0E7D8'),('passport','relax'),
          scarf='DBAA52',glasses=True,stride=-.039)
    finish_group([(-14.4,4.23)])
    group('queue.documents')
    adult((4.58,31.34,0),47,1.019,(25,7),'crop','suit',
          ('BB825D','6C6561','575E69','575E69','3E3025'),('passport','relax'),
          glasses=True,stride=.038)
    adult((4.50,32.64,0),26,.956,(37,9),'bob','knit',
          ('E3B88E','3B3130','CAC1B1','696555','493E31'),('relax','rail'),
          case=('435D7A','strap'),purse='9B6249',stride=-.085)
    adult((4.45,35.90,0),-7,.998,(12,23),'cap','knit',
          ('CB9774','282D2D','455975','484249','CBD0C9'),('phone','rail'),
          pack='845B39',case=('435E66','wave'),stride=.094)
    adult((9.92,34.39,0),-37,.982,(-12,-2),'tail','coat',
          ('D1A286','4D342B','837464','3C4E5C','E6CEB8'),('rail','passport'),
          case=('A9B6C0','alloy'),stride=.039)
    adult((9.86,36.12,0),-27,1.05,(-29,2),'swept','knit',
          ('BD845F','372E28','805345','394354','A6A498'),('pocket','passport'),
          pack='4C4740',stride=-.093)

    finish_group()
    # The first seat pair faces the concourse. A second group faces the apron.
    # Seat centres follow the 660 mm pitch on the rows at 104.73 and 108.13.
    group('gates.window')
    adult((14.28,104.312,-11.7),180,1,(6,18),'crop','knit',
          ('AB7457','373332','456977','3B454E','CCC3B3'),('knee','phone'),
          seat=True,glasses=True)
    adult((15.60,104.312,-11.7),180,1,(-33,1),'bun','hood',
          ('DDAC83','2E2924','BA7556','47586E','A69683'),('lap','lap'),
          seat=True)
    holdall()
    finish_group([(43.2*16,0),(-43.2*17,0)])
    group('gates.aisle')
    adult((.12,105.148,-11.7),0,1,(5,28),'bob','pullover',
          ('E8BDA3','503B2E','6F5749','3A423C','524240'),('read','read'),
          seat=True,scarf='B37D44')
    adult((-.54,105.148,-11.7),0,1,(-3,21),'cap','hood',
          ('C9966F','28252A','6B735F','443735','334959'),('type','type'),seat=True)
    finish_group([(43.2*15,3.4),(-43.2*16,0)])
    public_concourse()
