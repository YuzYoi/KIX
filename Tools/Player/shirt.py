"""Chibi NASA pullover, in metres in the shared garment sculpt frame.

The supplied 3D turnaround, bust image and xk.PNG set the collar, print and
colours. Assets/Source/Character/NASA.webp (rows 0, 1, 5, 9) shows the
pocket, hem and side silhouette. The shirt and sleeves are scaled together
in build.py to fit the 0.85 m character. Hidden surfaces, back
seams and their depths are inferred. The animation character page is a
proportion check only: https://tonikawa.com/character/nasa-yuzaki/
"""
from math import asin, cos, exp, sin, tau


WHITE = '#f6f3fa'


def _smooth(a, b, x):
    q = max(0., min(1., (x-a)/(b-a)))
    return q*q*(3-2*q)


def _bell(x):
    return exp(-x*x)


def _skin(i, j, p):
    # The rear moves with the trousers. The front travels over the knee
    # on the two hem pivots in Rig::compose. Blend across the full centre
    # of the pouch so raising one leg does not pinch it at the midline.
    x, y, z = p
    waist = _smooth(.357, .464, z)
    chest = _smooth(.465, .556, z)
    front = _smooth(-.025, .042, y)
    right = _smooth(-.073, .073, x)
    thigh = (1-_smooth(.320, .394, z))*_smooth(0., .050, abs(x))*(1-front)
    # Let the rear drape instead of following a fully flexed thigh down
    # into the turned-up cuff during running steps across steep slopes.
    thigh *= 1-.30*_smooth(.020, -.060, y)
    hem = front*(1-waist)
    # Only the inner return can reach both hem bones and the rear thigh
    # falloff at once. Keep that tiny residual with the pelvis.
    if hem and 0 < right < 1:
        thigh = 0.
    return {0: 1-waist-thigh-hem, 1: waist-chest, 2: chest,
            (5 if x > 0 else 9): thigh, 22: hem*right, 23: hem*(1-right)}


# Height, half-width and half-depth of the gathered shell.
# The thick lower welt returns inside to hide the back of the fabric.
_FIT = (
    (.3380, .1248, .0878), (.3385, .1307, .0909),
    (.3405, .1321, .0916), (.3459, .1321, .0916),
    (.3538, .1314, .0909), (.3558, .1307, .0909),
    (.3578, .1299, .0901), (.3588, .1299, .0901),
    (.3603, .1314, .0924), (.3637, .1343, .0947),
    (.3677, .1358, .0963), (.3741, .1351, .0963),
    (.3816, .1336, .0955), (.3915, .1314, .0947),
    (.4019, .1278, .0932), (.4123, .1248, .0916),
    (.4231, .1234, .0909), (.4330, .1241, .0909),
    (.4420, .1226, .0893), (.4533, .1212, .0886),
    (.4682, .1183, .0870), (.4811, .1161, .0855),
    (.4939, .1146, .0862), (.5038, .1146, .0870),
    (.5152, .1161, .0886), (.5241, .1175, .0909),
    (.5355, .1205, .0924), (.5454, .1226, .0939),
    (.5543, .1241, .0947), (.5657, .1263, .0947),
    (.5756, .1278, .0939), (.5825, .1285, .0924),
    (.5900, .1299, .0916), (.5994, .1307, .0893),
    (.6068, .1285, .0855), (.6122, .1248, .0793),
    (.6172, .1168, .0732), (.6211, .1007, .0670),
    (.6236, .0810, .0616), (.6246, .0599, .0547),
)


def _section(z):
    taper = _bell((z-.476)/.052)
    extra = .0115*_smooth(.451, .370, z)+.003*_smooth(.365, .358, z)
    for a, b in zip(_FIT, _FIT[1:]):
        if z <= b[0]:
            w = max(0., (z-a[0])/(b[0]-a[0]))
            return a[1]+w*(b[1]-a[1])-.0028*taper+extra, a[2]+w*(b[2]-a[2])-.0023*taper
    return _FIT[-1][1:3]


def _drape(t, z):
    u, v = -sin(t), cos(t)
    low = _smooth(.359, .375, z)*_smooth(.474, .367, z)
    pleats = low*(.0011+.0015*u*u)*(sin(9*t-24*z)+.39*sin(16*t+14*z))
    shear = (u*u*.72+.28)*_smooth(.368, .385, z)
    roll = .0028*_bell((z-.415-.021*v-.006*u)/.013)
    groove = .0024*_bell((z-.432-.028*v-.007*u)/.0065)
    fold = .0035*_bell((z-.540+.031*v)/.010)*u**4
    # Shallow ridges are sculpted into the knit. Each grain changes the
    # surface normal, leaving the lights to determine the shaded side.
    rib = .00051*(.5+.5*cos(24*t))*_smooth(.338, .342, z)*_smooth(.358, .354, z)
    gather = _smooth(.359, .376, z)*_smooth(.46, .366, z)
    tuck = gather*(.0019*sin(7*t+27*z)+.0011*sin(12*t-18*z))
    # Compression under each arm and a soft diagonal tuck at the waist.
    pull = _bell((abs(u)-.81)/.135)
    seam = z-.562-.073*(.89-abs(u))-.004*sin(3*t)
    armpit = pull*(.0031*_bell((seam-.015)/.011)-.0033*_bell(seam/.009))
    sash = z-.438-.029*v+.010*u
    flank = abs(u)**2*(.0032*_bell((sash+.012)/.013)-.0036*_bell(sash/.010))
    return pleats+rib+tuck+shear*(roll-groove)-fold+armpit+flank


def _ring(t, z):
    rx, ry = _section(z)
    d = _drape(t, z)
    u, v = -sin(t), cos(t)
    hem = _smooth(.464, .364, z)*(.0016*sin(3*t+.3)-.0013*cos(2*t))
    notch = max(0., z-.577)*.89*max(0., v)**6
    notch += .010*u*u*_smooth(.573, .612, z)
    notch += .022*max(0., -v)**2*_smooth(.560, .624, z)
    notch += .004*_smooth(.079, .121, abs((rx+d)*u))*_smooth(.575, .608, z)
    # Ease the waistband over the seat and the upper thighs. Its section
    # is slightly fuller towards the front quarter than at the side seam.
    y = (ry+d)*v
    ease = _smooth(.450, .395, z)
    extra = _smooth(-.023, .047, y)*(.012+.007*u*u)
    # A little ease above each back hip accommodates a lateral first step.
    extra -= .0045*_smooth(-.025, -.080, y)*_bell((abs(u)-.64)/.29)
    lift = .022*_smooth(.420, .607, z)
    return (rx+d)*u, y+(.042*y-.002+extra)*ease, z+lift+hem-notch+.004*_smooth(.580, .613, z)


def _front(x, z, offset):
    rx, _ = _section(z)
    t = -asin(x/rx)
    for _ in range(2):
        t = -asin(x/(rx+_drape(t, z)))
    _, y, h = _ring(t, z)
    return x, y+offset, h


def _pouch_row(n, z):
    # Shape the pocket directly into the shell. The two rolled mouths
    # follow the palm's path to a loose space behind the front of the bag.
    w = .118-.045*_smooth(.378, .475, z)-.004*_smooth(.382, .372, z)
    taper = _smooth(.353, .376, z)*_smooth(.499, .475, z)
    mouth = _smooth(.374, .394, z)*_smooth(.474, .457, z)
    turn = _smooth(.365, .388, z)*_smooth(.473, .453, z)
    # Allow the welt to cover the heel of the hand. Its outer turn
    # reaches about 7 mm further over the wrist after body scaling.
    w += .0088*mouth
    width, _ = _section(z)
    dt = tau/n
    row = []
    for j in range(-18, 19):
        k = abs(j)
        u = k*.104 if k < 8 else (.825, .889, .948, .993, 1.012)[min(k-8, 4)]
        q = asin(w*u/width)
        if k > 12:
            q += (19*dt-q)*(k-12)/7
        t = (k*dt+(q-k*dt)*taper)*(1 if j >= 0 else -1)
        x, y, h = _ring(t, z)
        # Round the ends up at the wrists. Keep the centre seam tucked
        # below the lettering, where the printed jersey lies flat.
        h += .011*_smooth(.073, .086, abs(x))*_smooth(.427, .462, z)*_smooth(.499, .468, z)
        if k < 12:
            welt = mouth*(.0165*_bell((u-.946)/.096)-.0040*_bell((u-.822)/.037))
            depth = .013+.006*_bell((z-.411)/.028)+u*u*.016
            y += turn*(depth+welt)*_smooth(1.012, .984, u)
            y += .0019*_bell((z-.469)/.003)*_smooth(.996, .939, u)
            h -= .0018*(1-u*u)*turn
        row.append((x, y, h))
    return row


def _body(m):
    n = 88
    rows = []
    for z in sorted([s[0] for s in _FIT]+[.372, .3775, .396, .406, .417, .437, .451, .459, .464, .472, .474]):
        row = [_ring(tau*j/n, z) for j in range(n)]
        if .353 < z < .499:
            patch = _pouch_row(n, z)
            row[-18:], row[:19] = patch[:18], patch[18:]
        rows.append(row)

    m.grid(rows, WHITE, _skin, wrap=True, rough=.86)
    lining = [[(-w*sin(tau*j/n), d*cos(tau*j/n), z) for j in range(n)]
              for z, w, d in ((.386, .094, .056), (.361, .113, .077),
                              (.341, .121, .086))]
    m.grid(lining+[rows[0]], WHITE, _skin, wrap=True)
    # Carry the lining all the way into the waistband. Otherwise a
    # raised knee can lift the fold above the waist and show through it.
    inner = [(-.086*sin(tau*j/n), .051*cos(tau*j/n), .381) for j in range(n)]
    m.grid([[(0., 0., .378)]*n, inner, lining[0]], WHITE,
           lambda i, j, p: _skin(i, j, p) if i == 2 else 0, wrap=True)
    m.grid([rows[-1], [(0., 0., .615)]*n], WHITE, 2, wrap=True)


# Each ring runs from the collar point, over the shoulder and around
# the back. The same open hood turns continuously into the inner facing.
# Half-width, front depth, rear depth, neckline, shoulder and nape.
_HOOD = (
    (.066, .075, .069, .597, .610, .544),
    (.095, .086, .088, .595, .614, .521),
    (.108, .095, .102, .594, .617, .507),
    (.118, .102, .112, .594, .621, .505),
    (.123, .106, .119, .595, .627, .507),
    (.126, .108, .124, .596, .633, .512),
    (.127, .109, .128, .597, .640, .521),
    (.127, .109, .135, .598, .648, .532),
    (.126, .109, .140, .599, .653, .544),
    (.124, .108, .143, .601, .658, .557),
    (.121, .107, .143, .603, .662, .570),
    (.118, .105, .139, .604, .666, .585),
    (.115, .102, .135, .606, .669, .601),
    (.111, .099, .130, .607, .672, .620),
    (.107, .096, .129, .608, .674, .638),
    (.102, .092, .127, .609, .675, .654),
    (.096, .087, .123, .609, .675, .666),
    (.089, .081, .116, .609, .673, .676),
    (.082, .075, .107, .608, .670, .681),
    (.076, .070, .096, .607, .665, .682),
    (.071, .066, .084, .605, .658, .679),
    (.067, .063, .074, .603, .649, .672),
    (.064, .062, .066, .601, .637, .661),
    (.059, .063, .061, .599, .621, .637),
)


def _hood(m):
    n = 112

    def point(i, t):
        rx, front, back, v, shoulder, nape = _HOOD[i]
        a, c = abs(sin(t)), cos(t)
        if c >= 0:
            # Pinch the two inflated sides together at the base of the V.
            rise = 1-(1-a)**(1.40+.68*_smooth(6, 17, i))
            point = _bell(a/.103)
            z = v+(shoulder-v)*rise-.0038*point
            y = c*(front-.0054*point+.0031*a)
            rx *= 1+.012*_bell((i-13)/4)
        else:
            # Broad rounded bottom and a softly gathered, sagging back.
            # The low centre seam is a shallow depression in the cloth.
            tucks = .0098*_bell((i-12.8-4.2*a*a)/2.55)
            seam = .0025*_bell(a/.042)*_smooth(1, 6, i)
            y = c*back*(1+.45*a*a+.10*a**4)+c*c*(tucks+seam)
            z = shoulder+(nape-shoulder)*(1-a**2.23)
            z += .0038*a*a*c*c-.0016*c*c*sin(t*3)*_bell((i-9)/6)
            rx *= 1+.049*_smooth(0., .63, -c)
        # Raise only the rolled facing. The lower seam and both cord
        # anchors stay on the chest while the opening cups the jaw.
        rim = _smooth(7, 14, i)*_smooth(24, 20, i)
        z += rim*(.007+.018*max(c, 0.)**4)
        return -rx*sin(t), y, z

    def hood_skin(i, j, p):
        follow = .26*_smooth(.609, .671, p[2])
        return {2: 1-follow, 21: follow}

    rows = [[point(i, j*tau/n) for j in range(n)] for i in range(len(_HOOD))]
    m.grid(rows, WHITE, hood_skin, wrap=True, loop=True, rough=.86)

    # A narrow dark undershirt is visible in the bottom of the V.
    inset = []
    for z, depth, width in ((.597, .095, .024), (.609, .092, .038),
                             (.618, .090, .046), (.627, .085, .047),
                             (.632, .082, .046), (.633, .080, .046),
                             (.633, .077, .046), (.631, .070, .046)):
        row = []
        for j in range(-10, 11):
            t = j/10
            lift = .018*_smooth(.597, .631, z)
            row.append((-width*t, depth-.016*t*t, z+lift+.003*t*t))
        inset.append(row)
    m.grid(inset, '#61576a', 2, rough=.85)


def _drawstrings(m):
    # Both cords curve forward from beneath the rolled facing. The soft
    # overhand knots are continuous with a short fabric tail.
    n = 14
    for sign, joint in ((1, 19), (-1, 20)):
        def string_skin(i, j, p):
            w = _smooth(.606, .594, p[2])
            return {2: 1-w, joint: w}

        rows = []
        profile = ((.541, .000), (.542, .0034), (.543, .0055),
                   (.545, .0066), (.547, .0067), (.548, .0060),
                   (.549, .0085), (.551, .0101), (.554, .0109),
                   (.557, .0105), (.560, .0090), (.562, .0067),
                   (.563, .0053), (.568, .0051), (.579, .0052),
                   (.591, .0052), (.600, .0054), (.606, .0055),
                   (.610, .0054), (.613, .0045), (.614, .000))
        for z, r in profile:
            s = _smooth(.561, .614, z)
            cx = sign*(.0322+.0008*s)
            cy = .109-.007*s-.005*_smooth(.606, .614, z)
            row = []
            for j in range(n):
                a = tau*j/n
                bulge = _bell((z-.554)/.005)
                twist = .0011*sign*cos(a-.7)*bulge if r else 0.
                width = r*(1+.052*sin(2*a+.89)*bulge)
                row.append((cx+width*cos(a), cy+width*sin(a), z+twist+sign*.0005+.0035*(1-s)))
            rows.append(row)
        m.grid(rows, '#f7f5f5', string_skin, wrap=True, rough=.88)


def _print(m):
    # The user's model sheet shows a moderately slanted sans serif. The
    # five shapes share a baseline and use the same skin as the fabric.
    ink = '#1b8b97'

    def point(x, y):
        return _front(.0771-.0422*(x+.187*y), .475+.0416*y, .00068)

    def strip(*bands):
        steps = max(2, round(10*max(r-l for y, l, r in bands)))
        rows = []
        for (y0, l0, r0), (y1, l1, r1) in zip(bands, bands[1:]):
            n = max(1, round(9*(y1-y0)))
            for i in range(n):
                u = i/n
                a, b = l0+u*(l1-l0), r0+u*(r1-r0)
                rows.append([point(a+(b-a)*j/steps, y0+u*(y1-y0))
                             for j in range(steps+1)])
        y, a, b = bands[-1]
        rows.append([point(a+(b-a)*j/steps, y) for j in range(steps+1)])
        m.grid(rows, ink, _skin, rough=.77)

    def band(y, z, a, b):
        strip((y, a, b), (z, a, b))

    # E and equals sign.
    strip((0., .015, .591), (.022, .0, .610), (.207, .0, .610))
    band(.207, .4, .0, .212)
    band(.4, .598, .0, .573)
    band(.598, .79, .0, .212)
    strip((.79, .0, .610), (.978, .0, .610), (1., .015, .591))
    band(.263, .422, .702, 1.195)
    band(.542, .701, .702, 1.195)
    # M, with an open counter and an uninterrupted central join.
    band(.0, 1., 1.283, 1.481)
    band(.0, 1., 1.953, 2.151)
    strip((.254, 1.660, 1.774), (.508, 1.558, 1.876))
    strip((.508, 1.558, 1.717), (.737, 1.481, 1.626), (1., 1.481, 1.516))
    strip((.508, 1.717, 1.876), (.737, 1.808, 1.953), (1., 1.918, 1.953))
    # Rounded bowl of C. Keep the leading edge clear of the right stem.
    arc = []
    for i in range(33):
        t = .622+(tau-1.244)*i/32
        x, y = cos(t), sin(t)
        u, v = x*max(.001, abs(x))**(-.27), y*max(.001, abs(y))**(-.27)
        arc.append([point(2.642+u*(.185+.205*j/3), .501+v*(.284+.219*j/3))
                    for j in range(4)])
    m.grid(arc, ink, _skin, rough=.77)
    # Superscript 2.
    band(.644, .767, 3.035, 3.435)
    strip((.767, 3.035, 3.248), (.930, 3.228, 3.410),
          (.974, 3.262, 3.434), (1.051, 3.271, 3.438),
          (1.100, 3.244, 3.422), (1.13, 3.206, 3.402))
    strip((1.041, 3.052, 3.174), (1.102, 3.052, 3.176), (1.13, 3.064, 3.206))
    strip((1.13, 3.064, 3.402), (1.188, 3.105, 3.355),
          (1.219, 3.177, 3.298), (1.226, 3.212, 3.262))


def neck(m):
    # Separate pass so the inside of the hood is visible in first person.
    bands = ((.592, .046, .046, .032),
             (.608, .060, .052, .036),
             (.621, .075, .069, .019),
             (.634, .076, .063, .013),
             (.644, .062, .058, .012),
             (.652, .054, .053, .011),
             (.660, .049, .049, .010),
             (.671, .045, .045, .008),
             (.680, .044, .044, .007),
             (.694, .046, .046, .008),
             (.716, .049, .049, .009),
             (.742, .054, .055, .009))
    rows = [[(-rx*sin(j*tau/32), cy+ry*cos(j*tau/32), z) for j in range(32)]
            for z, rx, ry, cy in bands]

    def skin(i, j, p):
        n = _smooth(.631, .668, p[2])
        h = _smooth(.672, .730, p[2])
        return {2: 1-n, 3: n-h, 4: h}

    # Same albedo as the hands. The occlusion pass shades the jaw and collar.
    m.grid(rows, '#f8dcc8', skin, 1, wrap=True, rough=.72)


def build(m):
    _body(m)
    _hood(m)
    _print(m)
    _drawstrings(m)
