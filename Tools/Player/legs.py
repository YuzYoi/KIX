"""Joined trousers and articulated canvas sneakers for NASA.

The supplied hero view sets the wide strap on the rounded violet
sneakers. The turnaround and motion sheets show the ankle folds,
stacked cuff and sole profile. The tread is inferred from the sole rim.
"""
from math import cos, sin, exp, pi, copysign, tau, sqrt

from mesh import add, cross, mix, mul, sub, unit


def _smooth(a, b, x):
    t = max(0., min(1., (x-a)/(b-a)))
    return t*t*(3.-2.*t)


def _bell(x):
    return exp(-x*x)


# z, leg centre from the midline, half width, y centre, half depth, crease.
# Above the crotch the two closed leg tubes fan into two halves of one waist.
_FIT = (
    (.074, .084, .044, -.017, .046, .64),
    (.077, .084, .048, -.017, .050, .26),
    (.081, .084, .049, -.016, .051, .13),
    (.085, .084, .049, -.015, .052, .54),
    (.089, .084, .049, -.015, .053, .16),
    (.098, .084, .050, -.013, .054, .07),
    (.106, .083, .051, -.012, .055, .10),
    (.114, .083, .050, -.011, .052, .22),
    (.121, .083, .048, -.010, .051, .30),
    (.128, .082, .050, -.008, .052, .13),
    (.139, .081, .051, -.006, .053, .09),
    (.150, .080, .051, -.004, .054, .07),
    (.161, .079, .051, -.002, .054, .06),
    (.174, .078, .051,  .002, .055, .05),
    (.184, .077, .051,  .007, .055, .04),
    (.195, .076, .050,  .010, .054, .10),
    (.203, .075, .049,  .013, .053, .17),
    (.208, .075, .050,  .015, .054, .07),
    (.214, .074, .050,  .017, .055, .05),
    (.220, .073, .050,  .018, .055, .08),
    (.226, .073, .050,  .019, .054, .09),
    (.232, .073, .051,  .018, .054, .08),
    (.238, .072, .052,  .017, .055, .08),
    (.245, .072, .053,  .016, .056, .10),
    (.251, .071, .053,  .015, .057, .13),
    (.258, .071, .054,  .014, .057, .11),
    (.266, .070, .055,  .012, .058, .08),
    (.274, .069, .056,  .010, .059, .05),
    (.282, .068, .057,  .008, .060, .06),
    (.290, .067, .058,  .007, .061, .07),
    (.297, .066, .060,  .006, .062, .08),
    (.305, .064, .062,  .004, .064, .10),
    (.310, .064, .064,  .003, .065, .10),
    (.315, .063, .063,  .001, .066, .11),
    (.321, .062, .062,  .000, .067, .15),
    (.329, .062, .062, -.001, .069, .21),
    (.341, .061, .061, -.003, .073, .37),
    (.354, .060, .060, -.004, .075, .47),
    (.372, .059, .059, -.005, .074, .53),
    (.398, .057, .057, -.005, .072, .61),
)


def _pants(m, sign, hip):
    def tailored(i, t):
        z, cx, rx, cy, ry, seam = _FIT[i]
        cy -= .011*_bell((z-.224)/.067)
        u, v = cos(t), sin(t)
        shared = _smooth(.310, .345, z)
        lower = 1-_smooth(.266, .310, z)
        # Compression folds wrap around the calf and bunch in the knee pit.
        turn = .009*v + .011*u*sign
        pinch = (_bell((z-.119-turn)/.008)*.0035 +
                 _bell((z-.220+.021*u)/.007)*max(0., -v)*.0056 +
                 _bell((z-.200-.024*u)/.008)*max(0., v)*.0032 +
                 _bell((z-.238+.017*u)/.007)*max(0., -v)*.0029)
        flute = (.0014*sin(6*t+.9*sign+9*z)+.0019*cos(3*t+sign-6*z))*lower
        taper = .65*flute-.57*pinch
        x = (cx+(rx+taper)*u)*(1-shared) + shared*(2*rx*cos(t*.5))
        y = cy + (ry+taper)*((1-shared)*v + shared*sin(t*.5))
        y += .004*min(v, 0.)*_smooth(.109, .072, z)
        # Relax the cuff over the instep. The fabric has a stitched return.
        z += (.004*v+.011*max(v, 0.)+.002*cos(3*t+.7*sign)+.002*u*sign)*_smooth(.138, .078, z)
        # Fan out from the crotch into the drawing's broad, balanced stance.
        # Extra fabric stacks in two soft diagonal rolls above each strap.
        fan = _smooth(.325, .087, z)
        fold = .010*sign*u+.016*v
        rib = .0027*_bell((z-.091-fold)/.016)+.0035*_bell((z-.123+fold)/.016)
        rib -= .00175*_bell((z-.104+.28*fold)/.014)
        x = .82*x + .039*fan + .008*fan*u + rib*u
        # Ease out the inner thigh below the shared rise. Leave room for
        # the forward leg as the pelvis swivels through a side step.
        x += .0095*_bell((z-.271)/.068)*_smooth(.312,.282,z)*max(0., -u)**3
        y = .82*y + (.004*fan+rib)*v
        z = z*(.48/.68)+.004*_smooth(.13, .074, z)
        return (sign*max(0., x), y, z), mix('#5b546a', '#4f475e', seam)

    def skin(i, j, p):
        x, _, z = p
        z *= .68/.48
        # A common, pelvis-bound seam prevents the two thighs splitting open.
        split = _smooth(.012, .052, abs(x))
        thigh = (1.-_smooth(.31, .384, z)) * (1.-(1.-split)*_smooth(.219, .297, z))
        calf = _smooth(.277, .175, z)
        foot = _smooth(.141, .073, z)*.51
        return {0: 1-thigh, hip: thigh*(1-calf),
                hip+1: thigh*(calf-foot), hip+2: thigh*foot}

    n = 40
    rings = [[tailored(i, tau*j/n-pi) for j in range(n+1)] for i in range(len(_FIT))]
    rows = [[p for p, c in row] for row in rings]
    m.grid(rows, lambda i, j, p: rings[i][j][1], skin, flip=sign < 0)
    # Fold the exposed lower edge inward so an upward camera never sees a gap.
    inner = [((x-.108*sign)*.65+.108*sign, y*.69-.004, z+.012) for x, y, z in rows[0]]
    m.grid([inner, rows[0]], '#373444', skin, flip=sign < 0)
    seam = [(x+sign*.0007, y, z) for row in rows[2:38] for x, y, z in [row[n//2]]]
    m.tube(seam, .00105, '#38374c', skin, seg=5)


def _power(x, e):
    return copysign(abs(x)**e, x)


def _sneaker(m, sign, ankle):
    # The sole rolls up slightly at both ends. Keep the two load pads
    # flat at the heel and metatarsal joints specified in Rig.hpp.
    def pt(x, y, z):
        flare = .012*_smooth(-.027, .095, y)
        return (.108*sign+x*1.036+sign*flare, y, z)

    def skin(i, j, p):
        toe = _smooth(.031, .054, p[1])
        return {ankle: 1-toe, ankle+1: toe}

    def last(t, rx, ry, cy):
        u, v = _power(cos(t), .92), _power(sin(t), .85)
        return rx*u*(.97+.048*v), cy+ry*v

    count = 48
    def ring(z, sx, sy, cy, turn=0., front=0.):
        pts = []
        for j in range(count):
            x, y = last(tau*j/count, sx, sy, cy)
            rocker = .005*_smooth(.054, .091, y)+.0015*_smooth(-.037, -.060, y)
            raised = front*_smooth(.050, .083, y)
            pts.append(pt(x, y, z+turn*rocker+raised))
        return pts

    # A thin charcoal tread, rolled foam sidewall and continuous soft
    # white toe guard. There is no painted stripe or separate flat cap.
    sole = ((.0016,.049,.062,.013),(.0022,.054,.067,.013),(.0034,.057,.069,.013),
            (.0040,.058,.070,.013),(.005,.060,.071,.013),(.008,.062,.072,.013),
            (.014,.0628,.072,.013),(.021,.062,.071,.012),(.023,.061,.070,.012),
            (.024,.060,.069,.012),(.024,.058,.067,.012),(.022,.056,.065,.012))
    base = [ring(*row, 1., .013*_smooth(4, 9, i)) for i, row in enumerate(sole)]
    rubber = '#e8e0f3'
    m.grid(base, lambda i,j,p: '#443850' if i<=2 else rubber, skin, 6, wrap=True, rough=.71)
    m.grid([[pt(0, .012, .0016)]*count, base[0]], '#574761', skin, 6, wrap=True)
    for k, (y, width) in enumerate(((-.046,.025),(-.033,.036),(-.020,.042),(-.007,.045),
                                    (.006,.046),(.019,.046),(.032,.045),(.045,.042),
                                    (.058,.035),(.071,.021))):
        for side in (1, -1):
            outline = [(.003*side,y-.0062),((width-.002)*side,y-.0006),(width*side,y+.0044),
                       ((width-.002)*side,y+.006),(.003*side,y+.0008)]
            if side<0:
                outline.reverse()
            level = .0027*_smooth(.054, .072, y)
            bottom = [pt(x,v,level) for x,v in outline]
            top = [pt(x,v,level+.0036) for x,v in outline]
            m.grid([bottom,top], '#504257', skin, 6, wrap=True)
            m.grid([[pt(.42*width*side,y,level)]*5,bottom],
                   '#4b3e52' if k%4 else '#695476', skin, 6, wrap=True)

    # Raised rounded vamp and an inset padded collar under the trouser cuff.
    upper = ((.014,.057,.068,.012),(.022,.060,.069,.012),(.026,.060,.069,.012),
             (.031,.059,.067,.011),(.039,.058,.064,.009),(.047,.055,.059,.006),
             (.053,.051,.053,0.),(.059,.049,.048,-.005),(.064,.047,.044,-.009),
             (.069,.045,.041,-.012),(.073,.040,.036,-.012),(.074,.035,.031,-.012),
             (.071,.031,.027,-.012))
    panels = [ring(*row) for row in upper]
    m.grid(panels, '#a06bd6', skin, wrap=True, rough=.80)
    m.grid([panels[-1],[pt(0.,-.012,.062)]*count], '#78528f', skin, wrap=True)
    # Subtle raised quarter panels, with the same violet cloth along the heel.
    for side in (-1, 1):
        path = []
        for i, j in ((2,4),(3,4),(4,3),(5,3),(6,2),(7,1),(8,1)):
            x,y,z = panels[i][j if side>0 else count//2-j]
            path.append((x+side*.00018,y,z))
        m.tube(path, .00094, '#995fc5', skin, seg=5)

    # Intersect the actual triangles to seat each padded strap. The lower
    # return of each strip lies inside the shoe and the top rolls smoothly
    # over its edge so a toe bend cannot expose an open back.
    def surface(x, y):
        px, py, _ = pt(x,y,0.)
        for hi,lo in zip(panels[:0:-1],panels[-2::-1]):
            for i in range(count//2):
                a,b,c,d = lo[i],lo[i+1],hi[i+1],hi[i]
                for u,v in ((b,c),(c,d)):
                    ux,uy,vx,vy = u[0]-a[0],u[1]-a[1],v[0]-a[0],v[1]-a[1]
                    det=ux*vy-uy*vx
                    if abs(det)<1.e-11:
                        continue
                    f=((px-a[0])*vy-(py-a[1])*vx)/det
                    g=(ux*(py-a[1])-uy*(px-a[0]))/det
                    if min(f,g,1-f-g)>=-1.e-5:
                        return (px,py,a[2]*(1-f-g)+u[2]*f+v[2]*g)
        raise ValueError(f"Strap outside vamp at {x}, {y}")

    # The padded hook-and-loop band wraps down along the quarter panels.
    rows = []
    for i in range(29):
        t = sin(pi*(i/28-.5))
        roll = _smooth(.79,1.,abs(t))
        fold = .22+.78*sqrt(max(0., 1.-roll**2))
        row = []
        for j in range(20):
            a = tau*j/20
            x = .0343*t
            y = .040+.005*(1-t*t)-.0012*t*sign
            y += .0117*fold*_power(cos(a), .55)
            px,py,z = surface(x,y)
            pad = .0029+.0045*_power(sin(a),.55)-.0086*roll
            row.append((px,py,z+pad))
        rows.append(row)
    m.grid(rows, '#fffbff', skin, wrap=True, rough=.81)


def build(m):
    for sign, hip in ((1,5),(-1,9)):
        _pants(m, sign, hip)
        _sneaker(m, sign, hip+2)
