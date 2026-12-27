"""Nankai articulated shuttle between Aeroplaza and KIX T2, stationary.

Kansai Airports / Nankai Bus, 13 April 2017 p.2: 18.12 x 2.55 x 3.10 m.
https://www.nankai.co.jp/library/groupinfo/news/pdf/170413.pdf
Manufacturer's Citaro G template (18.125 m): axle pitch 5.900 / 5.990,
2.805 m front overhang, 1.250 m door openings, 320 / 370 mm step / floor.
The 5 mm rounding difference is taken at the rear. This is a dimensional
proxy for the Japanese version, including the 2.95 m mirror clearance.
https://www.mercedes-benz-bus.com/int/en/models/citaro/facts-citaro.html
T2 pictures 0238 / 0371 / 0376 / 0447, cabin 0295 / 0396 / 0421 / 0444:
https://www.aviationwire.jp/archives/117961
The January 2026 photographs still show the red and orange livery. These
show several fleet variants, so only paint and trim were taken from them.
https://note.com/torioftarumi/n/nacdfb7872c0f
https://www.kate.co.jp/kix_busstop/  (T2 curb order only)
Aeroplaza boarding reference, August 2026. The side display reads T2.
https://kaigai-note.com/kansai-airport-terminal2/
Door centres, bellows pitch, furnishings and paint are photo fits. The
middle door is visible open at Aeroplaza. Opening the rear pair uses
photo 0387 as a proxy. The cord marks the driver area in 0411. The return
matrix follows the T1 photo near the end of the airport access guide:
https://roote.ekispert.net/en/info/access-from-kansai-international-airport
Fitting front destination artwork to the rear and the inbound side screens
is an estimate. No plate number or service assignment on 13 Aug is asserted.
"""
from math import cos, sin, pi
import kit
from kit import beam, box, quad, tri, tube
from roadstock import _frame, _strip, _roll, _tyres

BASE = 'cars.coach.nankai.'
WHITE = 'eceeea'
FASCIA = '20282d'
SEAL = '11171a'
SIDE = 'glass:48575f'
SCREEN = 'glass:93acac'
RED, AMBER = 'd83621', 'f38d24'
GRIP = 'df6422'
TRIM, RIM = 'metal:475256', 'metal:bec6c6'
TUB = .654                     # clear of the inner rear tread
W = 1.264                       # arch return adds 11 mm
REAR, FRONT = -8.76, 8.76       # rounded end caps add 300 mm
JOINT = -2.84, -1.16
BODIES = ((REAR, JOINT[0]), (JOINT[1], FRONT))
AXLES = (-5.635, .355, 6.255)
DOORS = (-4.045, 1.972, 7.987)
JAMB = .721
GLAZE = 2.358
EAVE = 2.833


def _sign(p, u, v, h, width, height, d, s, name):
    """Normals in car coordinates. Keep the offside print readable."""
    c, t = cos(p.angle), sin(p.angle)
    kit.sign(p(u,v,h), width, height, (d*c-s*t, d*t+s*c), 'cars_'+name)


def _side(p, s, a, b, lo, hi, mat, w=W):
    q = [p(u,s*w,z) for u,z in ((a,lo),(b,lo),(b,hi),(a,hi))]
    quad(*(q[::-1] if s>0 else q),mat)


def _arch(p, s, x):
    """A return in the panel skin, with a real opening down to the sill."""
    def arc(r,w):
        return [p(x-r,s*w,.222)] + [
            p(x-r*cos(j*pi/12),s*w,.502*cos(pi/24)+r*sin(j*pi/12)) for j in range(13)
        ] + [p(x+r,s*w,.222)]
    lip = arc(.548,W+.011)
    paint = arc(.589,W)
    back = arc(.548,TUB)
    _strip(back,lip,'292e30')
    _strip(lip,paint,WHITE,smooth=True)
    # The outer skin continues upwards into the shoulder, never across
    # the tyre itself. A narrow inner tub screens the cabin from the road.
    flat = [p(x-.589*cos(j*pi/12),s*W,1.123) for j in range(13)]
    _strip(paint[1:-1],flat,WHITE)
    low = [p(x-.589,s*TUB,.222),p(x+.589,s*TUB,.222)]
    _strip(low,[p(x-.589,s*TUB,1.123),p(x+.589,s*TUB,1.123)],'3e474a')
    for u in (x-.589,x+.589):
        quad(p(u,s*TUB,.222),p(u,s*W,.222),p(u,s*W,1.123),p(u,s*TUB,1.123),'3e474a')
    quad(p(x-.589,s*TUB,1.123),p(x-.589,s*W,1.123),
         p(x+.589,s*W,1.123),p(x+.589,s*TUB,1.123),'454e52')


def _shoulder(x):
    """The white sill rises around each wheel and falls away ahead of it."""
    d = min(abs(x-a) for a in AXLES)
    t = min(1.,max(0.,(.965-d)/.376))
    return .970+.153*t*t*(3.-2.*t)


def _window_run(p,s,a,b,posts,vent=False):
    # Generate the two sides of the belt at the same stations as the
    # arch. An opening is cut out around each whole tyre and every door.
    arches = [x for x in AXLES if a<x<b]
    stations = [a,b]
    for x in arches:
        _arch(p,s,x)
        stations.extend(x+i*r for i in (-1,1) for r in (.589,.713,.863,.965)
                        if a<x+i*r<b)
    for x in posts:
        stations.extend((x-.029,x+.029))
    stations = sorted(set(stations))
    for l,r in zip(stations,stations[1:]):
        m = (r+l)*.5
        def row(h):
            return [p(u,s*W,h) for u in (l,r)]
        upper = [p(u,s*W,_shoulder(u)) for u in (l,r)]
        lower = [p(u,s*W,_shoulder(u)+.066) for u in (l,r)]
        if all(abs(m-x)>.589 for x in arches):
            _strip(row(.222),upper,WHITE)
        _strip(upper,lower,FASCIA)
        # One optical interface on each window. The driver's window has
        # a lighter tint. The last bay covers the vertical engine tower.
        bar = any(abs(m-x)<.029 for x in posts) or b-a<.08
        grille = vent and m < -7.524
        col = SEAL if bar or grille else SCREEN if m>7 else SIDE
        _strip(lower,row(GLAZE),col)
    _side(p,s,a,b,GLAZE,EAVE,FASCIA)
    for x in posts:
        _side(p,s,x-.014,x+.014,GLAZE,EAVE,SEAL,W+.003)
    if vent:
        _side(p,s,-8.69,-7.638,1.284,2.29,'303637',W+.005)
        for i in range(10):
            z=1.317+i*.095
            _side(p,s,-8.664,-7.664,z,z+.054,'111719',W+.011)
        _side(p,s,-8.559,-7.931,2.494,2.712,SEAL,W+.006)
    # Top-hung ventilators above selected panes.
    for x in (.252,4.38):
        if a+.61 < x < b-.61:
            for h in (2.019,2.302):
                _side(p,s,x-.59,x+.59,h,h+.028,SEAL,W+.009)
            for d in (-1,1):
                _side(p,s,x+.577*d-.013,x+.577*d+.013,2.047,2.302,SEAL,W+.009)


def _rail(points,normal,r,mat,n=7):
    """Sweep a tube in one plane, sharing rings through the bends."""
    rings=[]
    for i,q in enumerate(points):
        tangent=kit.sub(points[min(i+1,len(points)-1)],points[max(i-1,0)])
        radial=kit.unit(kit.cross(normal,tangent))
        ring=[kit.add(q,kit.add(kit.mul(normal,r*cos(j*2*pi/n)),
                                kit.mul(radial,r*sin(j*2*pi/n)))) for j in range(n)]
        rings.append(ring+[ring[0]])
    _roll(rings,mat)


def _door(p,x):
    """Fixed double-leaf frame, reveal, tread and 50 mm low-floor ramp."""
    a,b=x-JAMB,x+JAMB
    _side(p,1,a,b,.222,.275,SEAL)
    _side(p,1,a,b,.275,.320,RIM)
    _side(p,1,a,b,GLAZE+.048,EAVE,FASCIA)
    _side(p,1,a,b,GLAZE,GLAZE+.048,SEAL)
    for t in (-1,1):
        edge=x+t*.625
        l,r=sorted((edge,x+t*JAMB))
        _side(p,1,l,r,.32,GLAZE,SEAL)
        quad(p(edge,W,.32),p(edge,1.208,.32),p(edge,1.208,GLAZE),p(edge,W,GLAZE),TRIM)
        tube(p(x+t*.602,1.228,.35),p(x+t*.602,1.228,GLAZE),.023,TRIM,8,caps=(True,False))
    section=((W,.32),(1.239,.326),(1.212,.332),(1.184,.338),(1.047,.37),(.784,.37))
    for (v,h),(w,k),tint in zip(section,section[1:],(RIM,'d2a341',TRIM,'d2a341','c8a347')):
        quad(p(a,v,h),p(a,w,k),p(b,w,k),p(b,v,h),tint)
    quad(p(a,W,.222),p(a,.784,.222),p(b,.784,.222),p(b,W,.222),'2b3034')
    quad(p(a,W,GLAZE),p(b,W,GLAZE),p(b,1.185,GLAZE),p(a,1.185,GLAZE),SEAL)
    _sign(p,a-.148,W+.008,1.119,.231,.132,0,1,'film_doorway')


def _leaves(p,boarding):
    """Inward folding pairs as seen at the curb in 0387. Angle estimated."""
    for x in DOORS:
        opened=boarding and x!=DOORS[-1]
        for t in (-1,1):
            # Move glass, lower bar, controls and grips together. The door
            # edges tuck inside the jamb above the yellow raised threshold.
            if opened:
                angle=t*84*pi/180
                c,s=cos(angle),sin(angle)
                def leaf(u,v,z):
                    a=u-x-t*.625
                    b=v-1.237
                    return p(x+t*.588+a*c-b*s,1.225+a*s+b*c,max(.398,min(2.34,z)))
                leaf.angle=p.angle+angle
                tube(leaf(x,1.219,.398),leaf(x,1.219,2.34),.02,SEAL,7)
            else:
                leaf=p
            l,r=sorted((x,x+t*.625))
            y=1.237
            _side(leaf,1,l,r,.32,.425,SEAL,y)
            _side(leaf,1,l,r,.425,.463,RIM,y)
            _side(leaf,1,l,r,.463,.527,SEAL,y)
            _side(leaf,1,l,r,2.272,GLAZE,SEAL,y)
            for u in (l,r-.028):
                _side(leaf,1,u,u+.028,.527,2.272,SEAL,y)
            _side(leaf,1,l+.028,r-.028,.527,2.272,SIDE,y)
            rail=((.041,1.115),(.166,1.086),(.331,.982),(.468,.77),(.573,.722))
            _rail([leaf(x+t*u,1.175,h) for u,h in rail],
                  (-sin(leaf.angle),cos(leaf.angle),0.),.016,GRIP)
            for u,h in (rail[0],rail[-1]):
                tube(leaf(x+t*u,1.161,h),leaf(x+t*u,1.237,h),
                     .023,'333b40',6,caps=(True,False))
            u=x+t*.128
            _side(leaf,1,u-.046,u+.046,1.199,1.289,'d1ccb5',1.242)
            _side(leaf,1,u-.037,u+.037,1.21,1.278,'233036',1.245)
            _side(leaf,1,u-.022,u+.022,1.221,1.247,'df972f',1.248)


def _displays(p,destination):
    """Single outward-facing matrix on each of the four fixed housings."""
    key='lcd_'+destination
    side='lcd_shuttle2' if destination=='terminal2' else key
    for x in (6.486,-5.298):
        _sign(p,x,1.244,1.985,.832,.173,0,1,side)
    _sign(p,8.935,0,2.646,1.44,.30,1,0,key)
    _sign(p,-9.045,0,2.719,.758,.158,-1,0,key)


def _livery(p,s):
    """Two sweeps, clipped at the door and arch returns on the near side."""
    def stroke(points,colour):
        # Fit the lower and upper edge of each swatch on the same skin.
        bottom=[p(u,s*(W+.004),z) for u,z,h in points]
        top=[p(u,s*(W+.004),h) for u,z,h in points]
        _strip(bottom,top,colour)
    def wedge(points,colour=AMBER):
        tri(*(p(u,s*(W+.004),z) for u,z in points),colour)
    stroke([(-8.76,.306,.704),(-7.894,.281,.735),(-7.63,.275,.744),
            (-7.375,.276,.278)],AMBER)
    stroke([(-7.54,.737,.744),(-7.259,.283,.76),(-6.81,.338,.745),
            (-6.246,.428,.716)],RED)
    stroke([(-5.031,.325,.724),(-4.787,.331,.739)],AMBER)
    # The narrow join across the bellows is a break in the paint film.
    stroke([(-3.278,.733,.741),(-3.083,.376,.75),(-2.846,.351,.742)],RED)
    wedge([(-3.292,.249),(-3.292,.501),(-2.898,.253)])
    stroke([(-1.154,.348,.744),(-.786,.32,.714),(-.246,.268,.596)],RED)
    stroke([(.956,.26,.765),(1.232,.25,.72)],AMBER)
    stroke([(2.94,.76,.768),(3.173,.372,.775),(3.576,.347,.753),
            (4.078,.283,.700),(4.936,.254,.486),(5.631,.251,.258)],RED)
    wedge([(2.71,.252),(2.71,.492),(3.278,.252)])
    wedge([(5.625,.265),(5.645,.707),(5.41,.722)])
    stroke([(6.868,.269,.698),(7.248,.283,.65)],AMBER)
    if s<0:
        # No door leaves on the driver's side. Continue the ribbons.
        stroke([(-4.787,.331,.739),(-4.211,.311,.683),(-3.791,.275,.528),
                (-3.348,.255,.27)],AMBER)
        stroke([(1.232,.25,.72),(1.53,.266,.693),(2.093,.274,.527),
                (2.631,.246,.263)],AMBER)
        stroke([(7.248,.283,.65),(7.767,.275,.548),(8.27,.269,.284)],AMBER)
    _sign(p,-7.68,s*(W+.009),.87, .918,.170,0,s,'film_nankai')
    _sign(p,-6.631,s*(W+.007),2.60,1.98,.18,0,s,'film_articulated')


def _sides(p):
    for s in (-1,1):
        if s>0:
            d,e,f=DOORS
            _window_run(p,s,REAR,d-JAMB,(-7.524,-6.513),True)
            _window_run(p,s,d+JAMB,JOINT[0],(-2.93,))
            _window_run(p,s,JOINT[1],e-JAMB,(-1.07,1.099))
            _window_run(p,s,e+JAMB,f-JAMB,(2.811,3.43,5.394,7.113))
            # The stripe from the rounded nose reaches the door jamb.
            a=f+JAMB
            _side(p,s,a,FRONT,.222,.267,'363e40')
            _side(p,s,a,FRONT,.267,.638,WHITE)
            _side(p,s,a,FRONT,.638,.708,RED)
            _side(p,s,a,FRONT,.708,.97,WHITE)
            _side(p,s,a,FRONT,.97,EAVE,SEAL)
            for x in DOORS:_door(p,x)
        else:
            _window_run(p,s,REAR,JOINT[0],(-8.622,-7.524,-6.512,-5.024,-3.56,-2.935))
            _window_run(p,s,JOINT[1],FRONT,(-1.07,1.105,2.814,3.43,5.394,7.113,8.66))
            _side(p,s,7.123,8.65,1.517,1.559,SEAL,W+.008)
        _livery(p,s)
    # Small operator displays are behind glass, with a single black return.
    for x in (6.486,-5.298):
        box(p(x,1.197,1.985),(.89,.088,.223),SEAL,p.angle)


# Half section at the rounded corners: breadth, longitudinal setback, roof.
_PROFILE = ((0,0,2.978),(.46,0,2.975),(.65,.001,2.969),(.774,.002,2.963),
            (.83,.003,2.961),(.972,.012,2.954),(1.052,.029,2.95),
            (1.116,.049,2.945),(1.174,.084,2.936),(1.224,.136,2.916),
            (1.251,.211,2.886),(W,.300,EAVE))
_SECTION = tuple((-v,u,h) for v,u,h in _PROFILE[:0:-1])+_PROFILE


def _end_u(d,v,h):
    """The front section recedes at the top of the black windshield."""
    y=abs(v)
    for (y0,x0,_),(y1,x1,_) in zip(_PROFILE,_PROFILE[1:]):
        if y<=y1:
            depth=x0+(y-y0)*(x1-x0)/(y1-y0)
            break
    inset=.022
    if d>0:
        inset+=.112*min(1.,max(0.,(h-.94)/1.525))
    inset*=min(1.,max(0.,(h-.267)/.043))
    return d*(9.06-depth-inset*(1-depth/.30))


def _cap(p,d):
    """Front / rear between the corner tangencies, seams on actual returns."""
    def row(h):
        def vertex(v):
            z=h if not callable(h) else h(abs(v))
            return p(_end_u(d,v,z),v,z)
        return [vertex(v) for v,_,_ in _SECTION]
    def span(a,b,col):
        _strip(a,b,col,smooth=True)
    floor=row(.222)
    roll=row(.267)
    lip=row(.31)
    span(floor,roll,'363e40')
    span(roll,lip,WHITE if d>0 else AMBER)
    if d>0:
        lo=row(lambda v: .475+.163*min(1.,(v/1.09)**3))
        hi=row(lambda v: .695+.013*min(1.,v))
        line=row(lambda v: .935 if v<=.774 else .892 if v<=1.116 else .97)
        span(lip,lo,WHITE)
        span(lo,hi,RED)
        span(hi,line,WHITE)
        window=row(lambda v: 1.045-.048*min(1.,v))
        head=row(2.459)
        sill,band=line,SEAL
    else:
        line=row(.803)
        span(lip,line,AMBER)
        seam=row(lambda v: 1.847 if v<=.774 else 1.791 if v<1.116 else 1.876)
        span(line,seam,WHITE)
        window=row(1.974)
        head=row(2.62)
        sill,band=seam,FASCIA
    span(sill[4:-4],window[4:-4],band)
    for i in (1,-1):
        span(sill[::i][:5],window[::i][:5],WHITE)
    # Ceramic border and side returns continue vertically. A single pane
    # spans the centre, without duplicated alpha or a centre mullion.
    n=5
    span(window[n:-n],head[n:-n],SCREEN if d>0 else SIDE)
    top=row(EAVE)
    for a,b,col in ((window,head,WHITE),(head,top,WHITE)):
        if a is head:span(a[n:-n],b[n:-n],SEAL)
        for i in (1,-1):
            l,r=a[::i],b[::i]
            span(l[:n],r[:n],col)
            span(l[n-1:n+1],r[n-1:n+1],SEAL)
    # Rounded brow folds back to the same transverse section as the roof.
    end=d*8.76
    crest=[p(end,v,h) for v,_,h in _SECTION]
    fillet=[p(end+.68*(_end_u(d,v,EAVE)-end),v,EAVE+.76*(h-EAVE))
            for v,_,h in _SECTION]
    _roll((top[1:-1],fillet[1:-1],crest[1:-1]),WHITE)
    for i,j in ((0,1),(-1,-2)):
        tri(top[i],top[j],fillet[j],WHITE)
        tri(top[i],fillet[j],crest[j],WHITE)
    # At ground level and around the engine there is no open view through
    # the end cap. Parallel infill meets the underside at the tangent.
    inner=[p(end,v,.222) for v,_,_ in _SECTION]
    span(floor[1:-1],inner[1:-1],'252a2f')
    for i,j in ((0,1),(-1,-2)):
        tri(floor[i],floor[j],inner[j],'252a2f')
    if d>0:
        _sign(p,9.041,0,.813,.81,.15,1,0,'film_nankai')
    else:
        _sign(p,-9.046,0,2.108,1.476,.214,-1,0,'film_longbus')
        _sign(p,-9.041,0,1.584,.81,.15,-1,0,'film_nankai')
    # Commercial plate colour only, with a plain rolled edge.
    box(p(9.04*d,0,.377),(.04,.429,.206),'35483d',p.angle)
    for s in (-1,1):
        if d>0:_headlamp(p,s)
        else:_tail(p,s)


def _headlamp(p,s):
    # Taper up to the white corner return, then wrap the reflector around
    # the side. Separate dark lens carrier, chrome bowl and guide.
    profile=((.724,.45,.025),(.78,.45,.112),(.884,.469,.197),
             (1.008,.504,.203),(1.116,.591,.134),(1.154,.661,.03))
    def line(t):
        def at(v,h):
            return p(_end_u(1,v,h)+.009,s*v,h)
        return [at(v,h+t*height) for v,h,height in profile]
    for a,b,m in ((0,.108,SEAL),(.108,.291,'metal:d5dddc'),
                  (.291,.79,'metal:889a9f'),(.79,.928,RIM),(.928,1,SEAL)):
        _strip(line(a),line(b),m,smooth=True)


def _tail(p,s):
    # Three clear horizontal inserts, inset in one curved red unit.
    def row(z,span=1.,gap=.01):
        return [p(_end_u(-1,v,z)-gap,s*v,z)
                for v in (1.026,1.026+.089*span,1.026+.167*span,
                          1.026+.209*span,1.026+.229*span)]
    _roll((row(.726,.68),row(.795,.99),row(1.426),row(1.484,.73)),'812324')
    for z in (.849,1.061,1.274):
        _strip(row(z,.903,.016),row(z+.099,.903,.016),'ba2929',smooth=True)
        _strip(row(z+.101,.903,.016),row(z+.141,.903,.016),RIM,smooth=True)


def _roof(p):
    for a,b in BODIES:
        _roll([[p(u,v,z) for u in (a,b)] for v,_,z in _SECTION],WHITE)
    # Low fairings and the engine cowling have curved shoulders. The
    # bottom edges land in the curved sheet of the roof, hiding no decals.
    for x,L,h in ((1.14,2.63,3.10),(-5.658,2.45,3.10),(-8.027,1.389,3.092)):
        def ring(l,w,r,z):
            return [p(x+u,v,z) for u,v in (
                (l-r,-w),(l-.27*r,-w+.27*r),(l,-w+r),(l,w-r),(l-.27*r,w-.27*r),
                (l-r,w),(-l+r,w),(-l+.27*r,w-.27*r),(-l,w-r),(-l,-w+r),
                (-l+.27*r,-w+.27*r),(-l+r,-w))]
        a=ring(L*.5,.838,.194,2.95)
        b=ring(L*.5-.041,.803,.213,3.044)
        c=ring(L*.5-.119,.728,.236,h)
        _strip(a,b,WHITE,True,True)
        _strip(b,c,WHITE,True,True)
        kit.cur.add(c,[tuple(range(12))],WHITE)


def _joint(p):
    """Two ten-pleat bellows separated by the vertical black joint band."""
    a,b=JOINT
    centre=(a+b)*.5
    def hoop(x,r):
        top=2.834+(r-1.151)*1.09
        y=r-.091
        foot=.213+(1.27-r)*.59
        return [p(x,v,z) for v,z in ((-r,foot),(-r,top-.101),(-r+.023,top-.033),
            (-y,top),(0,top+.024),(y,top),(r-.023,top-.033),(r,top-.101),(r,foot))]
    for l,r in ((a,centre-.022),(centre+.022,b)):
        for j in range(10):
            t=(r-l)/10
            u=l+j*t
            _strip(hoop(u,1.151),hoop(u+t*.55,1.269),'768489')
            _strip(hoop(u+t*.55,1.269),hoop(u+t,1.151),'a6b3b4')
    for x in (a,b):
        end=[p(x,v,z) for v,z in ((-W,.222),(-W,EAVE),(-1.224,2.916),
                (-1.116,2.945),(0,2.978),(1.116,2.945),(1.224,2.916),(W,EAVE),(W,.222))]
        _strip(end,hoop(x,1.151),FASCIA)
    _strip(hoop(centre-.022,1.151),hoop(centre-.017,1.271),TRIM)
    _strip(hoop(centre-.017,1.271),hoop(centre+.017,1.271),SEAL)
    _strip(hoop(centre+.017,1.271),hoop(centre+.022,1.151),TRIM)
    # Inward folds and a turntable cheek close the underframe, leaving
    # the sightline down the gangway open behind the passenger windows.
    for s in (-1,1):
        _side(p,s,a,b,.222,.397,'353c40',1.13)
        for x in (a,b):
            edge=hoop(x,1.151)[::(-s)]
            quad(p(x,s*TUB,.222),p(x,s*TUB,2.767),edge[1],edge[0],TRIM)


def _floor(p):
    # Split both outer floor strips at the actual wheel tubs and door
    # ramps. The route in the cabin rises 50 mm back from each threshold.
    def rectangle(a,b,u,v,z,mat):
        quad(p(a,u,z),p(b,u,z),p(b,v,z),p(a,v,z),mat)
    rectangle(REAR,FRONT,-TUB,TUB,.37,'4c5760')
    rectangle(REAR,FRONT,-TUB,TUB,.222,'262d30')
    for s in (-1,1):
        holes=[(x-.589,x+.589,0.) for x in AXLES]
        holes.append((*JOINT,1.13))
        if s>0:holes.extend((x-JAMB,x+JAMB,.784) for x in DOORS)
        u=REAR
        for a,b,width in sorted(holes)+[(FRONT,FRONT,0.)]:
            rectangle(u,a,s*TUB,s*W,.37,'59636a')
            rectangle(u,a,s*TUB,s*W,.222,'2b3034')
            if width:
                rectangle(a,b,s*TUB,s*width,.37,'525c63')
                rectangle(a,b,s*TUB,s*width,.222,'2b3034')
            u=b
        # The ceiling, upper cable race and recessed translucent diffuser.
        for a,b in BODIES:
            points=((0,2.705),(.683,2.691),(.801,2.686),(1.113,2.594),(1.239,2.36),(W,2.36))
            # The four warm diffusers visible in 0444 are luminous faces
            # only. The vehicle is excluded from the static building bake.
            for (v,z),(w,h),m in zip(points,points[1:],
                                     ('a6a49e','light:ffebcc','b0aca5','b3b6b4',TRIM)):
                quad(p(a,s*v,z),p(a,s*w,h),p(b,s*w,h),p(b,s*v,z),m)


def _mirrors(p):
    """White hood and two dark returns on staggered black extension arms."""
    for s in (-1,1):
        z=2.411 if s>0 else 2.178
        x=9.276 if s>0 else 9.147
        v=1.398
        a=p(8.811,s*1.201,2.604)
        b=p(8.981,s*1.376,2.611)
        c=p(x,s*v,z+.191)
        beam(a,b,.068,.090,'293338')
        beam(b,c,.064,.076,SEAL)
        def rim(u,size):
            return [p(x+u,s*(v+t*.077*size),z+h*.24*size)
                    for t,h in ((-1,-.84),(-.69,-1),(.69,-1),(1,-.84),
                                (1,.84),(.69,1),(-.69,1),(-1,.84))]
        r0,r1,r2,r3=rim(-.062,.865),rim(-.051,1.),rim(.047,.971),rim(.091,.773)
        _strip(r0,r1,SEAL,True,True)
        _strip(r1,r2,WHITE,True,True)
        _strip(r2,r3,WHITE,True,True)
        kit.cur.add(r0,[tuple(range(8))],'metal:799095')
        kit.cur.add(r3,[tuple(range(8))],WHITE)
        if s>0:
            box(p(x-.019,s*v,z-.288),(.122,.134,.106),WHITE,p.angle)
            box(p(x-.081,s*v,z-.288),(.009,.111,.078),'metal:768f95',p.angle)


def _seat(p,x,y,z,d=1):
    """Blue moquette, rounded separate back and seat pan, 430 mm wide."""
    def point(u,v,h):return p(x+d*u,y+v,z+h)
    def line(dx,w,h,c):
        return [point(dx+k,v,h+t) for k,v,t in
                ((.012,-w,-c),(0,-w+c,0),(0,w-c,0),(.012,w,-c))]
    front=[line(.037,.216,.047,.026),line(.014,.215,.255,.02),
           line(-.054,.205,.613,.024),line(-.077,.174,.664,.026)]
    rear=[line(-.022,.216,.047,.026),line(-.061,.215,.255,.02),
          line(-.131,.205,.613,.024),line(-.142,.174,.664,.026)]
    _roll(front,'22385b')
    _roll(rear,'575c61')
    _strip(front[-1],rear[-1],'293e58',smooth=True)
    for n in (0,-1):
        _strip([r[n] for r in front],[r[n] for r in rear],'434b53')
    def rim(w,h,r):
        return [point(u,v,h) for u,v in
                ((-.023,-w+r),(.01,-w),(.365,-w),(.412,-w+r),
                 (.412,w-r),(.365,w),(.01,w),(-.023,w-r))]
    a,b,c=rim(.215,0.,.026),rim(.215,.041,.026),rim(.192,.094,.042)
    _strip(a,b,'6b7073',True,True)
    _strip(b,c,'283e5f',True,True)
    kit.cur.add(c,[tuple(range(8))],'293e62')


def _lining(p,s,a,b):
    """Standing bay side panel, fluted kick plate and stainless handrail."""
    profile=((1.034,.37),(1.034,.491),(1.067,.533),(1.173,.536),
             (1.173,.961),(1.24,.986),(1.255,.986))
    for (v,h),(w,k),mat in zip(profile,profile[1:],
                              ('464d50','59636c','4c5459','999ea1',TRIM,'adb3b6')):
        quad(p(a,s*v,h),p(b,s*v,h),p(b,s*w,k),p(a,s*w,k),mat)
    for u in (a,b):
        edge=[p(u,s*v,h) for v,h in profile]
        kit.cur.add(edge+[p(u,s*1.255,.37)],[(0,1,2,3,7),(3,4,5,6,7)],'626c73')
    # Two anti-slip inserts along the lower kick plate.
    for h in (.406,.453):
        _side(p,s,a+.016,b-.016,h,h+.015,'30373d',1.031)
    tube(p(a+.037,s*1.118,.952),p(b-.037,s*1.118,.952),.018,RIM,8)
    for u in (a+.058,b-.058):
        tube(p(u,s*1.118,.952),p(u,s*1.182,.952),.021,TRIM,7,caps=(True,False))


def _cabin(p):
    """A clear aisle ahead of the bellows and raised seating over the axles."""
    # Luggage racks at the front and seats in the rear. Tops are outside
    # the tyre tubs, with a centre passage through the low-floor portion.
    for s in (-1,1):
        for x in AXLES:
            # The tub already supplies the outboard face of the seat base.
            path=((-1,TUB),(-1,.299),(1,.299),(1,TUB))
            low,high=([p(x+i*.589,s*v,h) for i,v in path] for h in (.37,1.123))
            _strip(low,high,'5e686f')
            quad(*high,'5e686f')
        if s>0:
            _lining(p,s,2.718,5.157)
        else:
            _lining(p,s,.968,5.157)
            _lining(p,s,-5.026,-2.907)
        # Thin silver edge, blue non-slip surface and bright tubular lip.
        box(p(6.12,s*.829,1.145),(1.945,.727,.044),'697680',p.angle,caps=(False,True))
        box(p(6.12,s*.829,1.169),(1.862,.662,.013),'364e76',p.angle,caps=(False,True))
        for a,b in ((5.265,5.872),(5.997,6.965)):
            tube(p(a,s*.488,1.233),p(b,s*.488,1.233),.019,GRIP,7,caps=(False,False))
            for x in (a,b):tube(p(x,s*.488,1.162),p(x,s*.488,1.234),.018,RIM,6)
        box(p(5.215,s*.823,.751),(.139,.759,.765),'959ca0',p.angle,caps=(False,False))
        box(p(6.975,s*.823,.751),(.19,.759,.765),'727d84',p.angle,caps=(False,False))
        # A pair of seats facing the bellows and a bay over the drive axle.
        for y in (.536,.979):
            _seat(p,.688,s*y,1.123,-1)
            _seat(p,-5.438,s*y,1.123,1)
            _seat(p,-5.862,s*y,1.123,-1)
        # The aft two seats flank the engine on the raised rear platform.
        box(p(-6.81,s*.729,.617),(.87,.897,.494),'5e646b',p.angle,caps=(False,True))
        for y in (.534,.979):_seat(p,-7.085,s*y,.864)
    box(p(-8.062,0,.682),(1.65,2.358,.624),'555f65',p.angle,caps=(False,True))
    box(p(-8.117,.683,1.812),(1.283,.989,1.636),'585e62',p.angle,caps=(False,True))
    for v in (-.916,-.47):_seat(p,-8.358,v,.994)
    box(p(-7.087,0,.531),(.316,.54,.322),'737b7b',p.angle,caps=(False,True))
    # Conceal the interior faces of the door lintels. Parallel tubes over
    # the standing saloon fan out towards alternate vertical grab poles.
    for x in DOORS:
        box(p(x,1.041,2.417),(1.439,.299,.11),'565f64',p.angle)
    for s in (-1,1):
        for a,b in ((-.253,6.912),(-7.15,-3.066)):
            tube(p(a,s*.543,2.279),p(b,s*.543,2.279),.021,GRIP,8)
            for x in (a+.066,(a+b)*.5,b-.066):
                tube(p(x,s*.543,2.279),p(x,s*.704,2.69),.017,GRIP,6,caps=(False,False))
        for x in (1.199,2.797,5.249,6.977,-3.116,-4.916):
            v=.987 if 1.19<=x<=2.80 or x<0 else .515
            h=.368 if v>.8 else 1.166
            rail=((v,h),(v,1.924),(.91*v+.044,2.072),
                  (.79*v+.088,2.166),(.48*v+.286,2.25),(.543,2.279))
            _rail([p(x,s*u,h) for u,h in rail],(cos(p.angle),sin(p.angle),0.),.021,GRIP)
        for x in (1.199,2.797,-3.116,-4.916):
            # Yellow request pads and dark mount on the orange poles.
            tube(p(x,s*.987,1.279),p(x,s*.987,1.371),.034,'4a5558',8)
            tube(p(x,s*.976,1.322),p(x,s*.941,1.322),.023,'fac047',8,caps=(False,True))
    _cockpit(p)


def _cockpit(p):
    """A right-hand drive cab and the farebox retained on the free shuttle."""
    box(p(7.959,-.548,.508),(1.712,1.263,.276),'4c5457',p.angle,caps=(False,True))
    box(p(7.475,-.655,.808),(.369,.378,.324),SEAL,p.angle,caps=(False,False))
    _seat(p,7.294,-.661,.962)
    # Centred panel rolls towards the base of the laminated windscreen.
    profile=((8.189,.715),(8.132,1.071),(8.236,1.161),
             (8.518,1.185),(8.806,1.125),(8.943,1.022),(8.943,.715))
    a=[p(u,-1.091,h) for u,h in profile]
    b=[p(u,.312,h) for u,h in profile]
    _strip(a,b,'393f44',True,True)
    for edge in (a,b):kit.cur.add(edge,[tuple(range(len(edge)))],'3f454a')
    box(p(8.233,-.627,1.163),(.333,.592,.196),'242a2d',p.angle)
    box(p(8.223,-.153,1.247),(.092,.191,.193),'1e292d',p.angle)
    tube(p(7.96,-.651,1.369),p(8.196,-.651,.866),.058,SEAL,8)
    def steering(r,z):
        return [p(7.94+r*.918*cos(i*pi/9),-.65+r*sin(i*pi/9),
                  1.326+r*.397*cos(i*pi/9)+z) for i in range(18)]
    a,b,c,d=(steering(.224,0),steering(.208,.017),steering(.192,0),steering(.208,-.017))
    for start,end in ((a,b),(b,c),(c,d),(d,a)):_strip(start,end,SEAL,True,True)
    beam(p(7.94,-.846,1.326),p(7.94,-.454,1.326),.055,.034,TRIM)
    box(p(7.94,-.65,1.326),(.121,.144,.051),'303638',p.angle)
    # Shield behind the driver, ticket reader and narrow yellow cord.
    box(p(7.135,-.642,1.186),(.087,.977,1.413),'353c40',p.angle)
    box(p(7.887,.137,.773),(.422,.351,.803),'969797',p.angle,caps=(False,True))
    box(p(7.883,.135,1.221),(.454,.373,.113),'aaaead',p.angle,caps=(False,True))
    box(p(7.881,.169,1.314),(.212,.224,.074),'242c30',p.angle,caps=(False,True))
    cord=[p(8.504-.431*t,1.119-.847*t,.931-.070*t-.112*sin(pi*t))
          for t in (0.,.21,.4,.57,.78,1.)]
    _rail(cord,kit.unit(kit.cross(kit.sub(cord[-1],cord[0]),(0.,0.,1.))),.012,'e9b635',6)
    # The catch on the front bulkhead is inboard of the door leaves.
    box(p(8.632,.692,.691),(.166,.915,.646),'454f56',p.angle,caps=(False,True))
    box(p(8.528,1.079,.937),(.126,.143,.126),'30383f',p.angle)
    box(p(8.414,0.,2.481),(.238,2.144,.339),'343b3f',p.angle)
    beam(p(8.607,.051,2.492),p(8.617,.036,2.274),.019,.032,TRIM)
    box(p(8.628,.041,2.243),(.044,.229,.117),SEAL,p.angle)


def _oval(p,d,v,h,width,height,gap,mat,rim=None,n=14):
    """Stamped apertures follow the end panel, including the lamp returns."""
    def ring(scale,offset):
        points=[]
        for i in range(n):
            y=v+width*.5*scale*cos(i*2*pi/n)
            z=h+height*.5*scale*sin(i*2*pi/n)
            points.append(p(_end_u(d,y,z)+d*offset,y,z))
        return points
    ring1=ring(1.,gap)
    if rim:
        ring2=ring(.847,gap+.001)
        _strip(ring1,ring2,rim,True,True)
        ring1=ring2
    centre=p(_end_u(d,v,h)+d*gap,v,h)
    kit.cur.add(ring1+[centre],[(i,(i+1)%n,n) for i in range(n)],mat,n)


def _badge(p,d,h,gap):
    # The smaller hatch badge sits below the length warning in 0376.
    scale=1. if d>0 else .73
    _oval(p,d,0,h,.207*scale,.207*scale,gap,SEAL,'metal:dbe0df',18)
    def at(a,r):
        return p(d*(9.038+gap+.003),scale*r*sin(a),h+scale*r*cos(a))
    for i in range(3):
        a=i*2*pi/3
        tri(at(a-.59,.023),at(a,.09),at(a+.59,.023),RIM)
        tri(at(a-.59,.023),at(a+.59,.023),at(a,0),RIM)


def _access(p,d,v,h):
    # White pictogram on the blue mobility decals at the nose and rear.
    _oval(p,d,v,h,.163,.163,.005,'19447b',WHITE,16)
    _oval(p,d,v-d*.019,h+.042,.022,.022,.009,WHITE,n=8)
    arc=[(v+d*(.032*cos(i*pi/7)-.02),h+.032*sin(i*pi/7)-.018)
         for i in range(4,15)]
    for line in (arc,[(v+d*t,h+z) for t,z in
                      ((-.019,.028),(-.014,.008),(-.011,-.006),(.023,-.006),
                       (.044,-.039),(.055,-.035))]):
        pts=[p(_end_u(d,y,z)+d*.009,y,z) for y,z in line]
        _rail(pts,(cos(p.angle),sin(p.angle),0.),.0054,WHITE,5)


def _face_details(p):
    _badge(p,1,.588,.009)
    _badge(p,-1,1.911,.009)
    _access(p,1,.56,.373)
    _access(p,-1,.918,2.422)
    for s in (-1,1):
        # Low beams in fluted chrome, little outboard reflector and black
        # recesses below. No white emissive point lights on a parked bus.
        _oval(p,1,s*.963,.593,.172,.162,.016,'37484f',RIM,18)
        _oval(p,1,s*.963,.593,.114,.110,.019,'71888f','metal:e3e5df')
        _oval(p,1,s*.963,.593,.074,.071,.021,'29414e')
        _oval(p,1,s*.981,.614,.027,.018,.024,'ebf5f8',n=7)
        _oval(p,1,s*.856,.546,.059,.064,.017,'d3dcda',RIM,10)
        _oval(p,1,s*1.073,.642,.061,.046,.018,'edf1e8',RIM,10)
        _oval(p,1,s*.836,.366,.143,.089,.006,SEAL,'6b7475')
        # Twin wipers with staggered rubber blades across the lower screen.
        def w(v,z,depth):
            return p(_end_u(1,v,z)+depth,v,z)
        _oval(p,1,s*.84,.975,.069,.065,.009,SEAL,n=10)
        arm=[(.84,.975),(.696,1.063),(.478,1.136),(.274,1.15)]
        _rail([w(s*v,h,.015) for v,h in arm],
              (cos(p.angle),sin(p.angle),0.),.011,SEAL,6)
        z=1.142+s*.017
        beam(w(s*.662,z,.011),w(-s*.108,z+.009,.011),.014,.018,SEAL)
        beam(w(s*.278,z,.011),w(s*.274,1.15,.015),.024,.019,TRIM)
        # Breaks in the engine hatch and formed orange bumper.
        for line in (((1.005,1.827),(1.005,.724),(.94,.628),(.745,.509),(.713,.31)),
                     ((.99,.72),(.728,.676),(.433,.599),(0,.599))):
            a=[p(_end_u(-1,v,h)-.005,s*v,h) for v,h in line]
            b=[p(_end_u(-1,v,h)-.005,s*max(0.,v-.008),h+.008) for v,h in line]
            _strip(a,b,'6a5443')
    # Green lamps on the offset rear indicator strip.
    box(p(-9.036,.773,1.23),(.027,.119,.533),'232e32',p.angle)
    for h in (1.127,1.232,1.337):
        _oval(p,-1,.773,h,.078,.078,.018,'244d32',n=10)


def _side_details(p):
    for s in (-1,1):
        # Panel seams stop at the shoulder, clear of the actual tyre cuts.
        for x in (-8.342,-7.524,-6.501,-5.023,-3.266,-.253,1.097,2.807,5.394,7.121):
            _side(p,s,x-.003,x+.003,.229,_shoulder(x)-.005,'7f7770',W+.007)
        for x,h in ((-8.381,.428),(-6.405,.381),(-4.936,.68),(-.482,.366),
                    (1.101,.63),(3.616,.381),(7.063,.655)):
            _side(p,s,x-.043,x+.043,h-.024,h+.024,'985028',W+.008)
            _side(p,s,x-.035,x+.035,h-.017,h+.017,'f7a63c',W+.011)
    for x in DOORS:
        # The small green door marks are only colour blocks at this scale.
        for t in (-1,1):
            u=x-JAMB-.15+.094*t
            _side(p,1,u-.046,u+.046,1.214,1.317,'c7e3ce',W+.006)
            _side(p,1,u-.038,u+.038,1.221,1.308,'288757',W+.009)
            _side(p,1,u-.025,u+.025,1.249,1.257,'ecf5db',W+.011)


def _straps(p):
    # Open triangular hand grips. The lower bar clears the tops of the
    # raised seats. Each loop hangs from its own twin flat straps.
    points=((-1.,-.69),(-.49,.53),(-.31,.89),(.31,.89),(.49,.53),
            (1.,-.69),(.98,-.91),(.78,-1.),(-.78,-1.),(-.98,-.91))
    for s in (-1,1):
        for x in (.974,1.499,1.987,2.442,3.076,3.677,4.254,4.852,5.545,6.187,
                  -3.581,-4.042,-4.503,-5.477,-6.04,-6.61):
            def ring(t):
                return [p(x+.072*t*u,s*.543,2.005+.071*t*h) for u,h in points]
            _strip(ring(1.),ring(.715),'e2cf9f',True)
            for t in (-1,1):
                z=2.005+.071*.89
                quad(p(x+t*.018,s*.543,z),p(x+t*.003,s*.543,z),
                     p(x+t*.033,s*.543,2.285),p(x+t*.047,s*.543,2.285),'d19e69')


def _body(p):
    _sides(p)
    _cap(p,1)
    _cap(p,-1)
    _roof(p)
    _joint(p)
    _floor(p)
    _mirrors(p)
    _tyres(p,AXLES,True,2,dual=(0,1))


def _fittings(p):
    _face_details(p)
    _side_details(p)
    _straps(p)


def build(x,y,angle,road,*,boarding=True,returning=False):
    """Place a shuttle centred at x, y on an absolute road elevation.

    The angle turns forward +X towards +Y in radians. The boarding side
    is the local left. The fleet gathers wheel inserts in details().
    Boarding opens the middle and rear pairs. The front remains closed.
    """
    # The scene supports translations only. Bake each heading once, keeping
    # the layers and the axle metadata relative to the same origin. A door
    # or destination change does not fork the body, cabin or close fittings.
    heading=angle%(2*pi)
    key=round(heading*1e9)%round(2*pi*1e9)
    p=_frame(0.,0.,heading,0.)
    destination='terminal1' if returning else 'terminal2'
    state='open' if boarding else 'closed'
    for part,far,make,args in (('body',410,_body,()),
                               ('cabin',82,_cabin,()),
                               ('fittings',48,_fittings,()),
                               ('doors.'+state,410,_leaves,(boarding,)),
                               ('display.'+destination,220,_displays,(destination,))):
        name=f'{BASE}{part}.{key}'
        if name not in kit._meshes:
            kit.prototype(name)
            make(p,*args)
        kit.duplicate(name,(x,y,road),far)
