"""NASA mini head and facial motion in shared bind coordinates.

The uploaded eight-view Chibi Reference defines the skin, iris palette,
expression shapes and topology. The close portrait guides the eyes,
cheeks, raised brow and mouth in the three-quarter pose. Earlier
xk.PNG and the 8 x 11 NASA.webp sheet still inform colour and blink timing.
The .791 m local frame is shared with the hair sculpt. Unseen depth and the
intermediate poses are estimates. No image is needed to generate the mesh.
"""


from functools import lru_cache
from math import asin, ceil, copysign, cos, exp, pi, sin, sqrt

from mesh import cross, lerp, mix, sub, unit

# The chin is carried forward of the neck, then widens into a soft,
# rounded jaw. Round the crown under the separate hair geometry.
_BOTTOM, _TOP = .819, 1.526
_SHAPE = (
    # z, half width, centre Y, half depth, Lamé parameter
    (.819, .000, .182, .000, .91),
    (.820, .026, .182, .028, .90),
    (.823, .050, .181, .055, .88),
    (.825, .062, .179, .068, .87),
    (.836, .106, .168, .096, .85),
    (.850, .148, .143, .131, .83),
    (.866, .181, .119, .165, .82),
    (.890, .220, .084, .212, .80),
    (.920, .249, .056, .255, .79),
    (.960, .277, .029, .297, .78),
    (1.025, .298, .007, .323, .78),
    (1.100, .314, -.005, .340, .80),
    (1.206, .351, -.012, .339, .90),
    (1.310, .339, -.016, .326, .96),
    (1.420, .287, -.017, .273, .99),
    (1.526, .000, -.018, .000, 1.0),
)


def _blend(x, y, t):
    return x + (y - x) * t


def _smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


def _jaw(z):
    # Widen the cheeks above the collar and fade before the lower lid.
    return _smooth((z - .829) / .048) * _smooth((.948 - z) / .044)


@lru_cache(maxsize=2048)
def section(z):
    """Return half width, Y centre, half depth and exponent at height z."""
    z = max(_BOTTOM, min(_TOP, z))
    i = 1
    while _SHAPE[i][0] < z:
        i += 1
    a, b = _SHAPE[i - 1], _SHAPE[i]
    c, d = _SHAPE[max(0, i - 2)], _SHAPE[min(len(_SHAPE) - 1, i + 1)]
    w = b[0] - a[0]
    t = (z - a[0]) / w

    def val(k):
        m = (b[k] - c[k]) * w / (b[0] - c[0])
        n = (d[k] - a[k]) * w / (d[0] - a[0])
        return _blend(a[k], b[k], _smooth(t)) + t * (1 - t) * ((1 - t) * m - t * n)

    if z > 1.420:
        radius = sqrt(1 - ((z - 1.420) / (_TOP - 1.420))**1.37)
        return .287 * radius, val(2), .273 * radius, val(4)
    return val(1) * (1. + .03 * _jaw(z)), val(2), val(3), val(4)


# Both gaze pivots are shared with Rig::expression. Express distances in
# the sculpt frame. The eye rotates around its own fixed centre.
_EYE_X, _EYE_Y, _EYE_Z, _RADIUS = .095, .185, 1.073, .157


def _nose_cap(x, z):
    # Local support only. The bridge, cheek, mouth and eye socket keep
    # their existing contours outside this small convex tip.
    return max(0., 1. - (x / .0145)**2 - ((z - .982) / .0145)**2)


def _cheek(x, z):
    # Build connected forms on the facial surface. A small upturned tip
    # blends into the bridge and the wings, leaving a groove at the philtrum.
    x = abs(x)

    def bump(x0, z0, w, h):
        return exp(-((x - x0) / w)**2 - ((z - z0) / h)**2)
    return (.014 * bump(.151, .945, .083, .053)
            + .0038 * bump(.157, .901, .066, .060) * _jaw(z)
            + .007 * bump(.125, 1.213, .099, .041)
            - .027 * bump(.128, 1.044, .087, .096)
            + .0052 * bump(0., 1.029, .028, .069)
            + .0055 * bump(0., .984, .023, .021)
            + .0059 * _nose_cap(x, z)**3
            + .0008 * bump(.015, .981, .012, .012)
            - .0003 * bump(.011, .975, .009, .008)
            - .0003 * bump(0., .959, .012, .012)
            + .005 * bump(0., .910, .088, .048)
            + .003 * bump(0., .845, .069, .025)
            - .002 * bump(0., .864, .042, .012))


def point(a, z):
    """Meridian, azimuth zero faces +Y, positive angle toward +X."""
    rx, cy, ry, e = section(z)
    if rx == 0:
        return 0., cy, z
    x = rx * copysign(abs(sin(a)) ** e, sin(a))
    y = cy + ry * copysign(abs(cos(a)) ** e, cos(a))
    if cos(a) > 0:
        y += _cheek(x, z) * _smooth(cos(a) * 3)
    return x, y, z


def front(x, z):
    """Y of the visible side of the head, clamped to its widest point."""
    rx, cy, ry, e = section(z)
    if abs(x) >= rx:
        return cy
    c = sqrt(1 - (abs(x) / rx)**(2 / e))
    return cy + ry * c**e + _cheek(x, z) * _smooth(c * 3)


_HEAD = 4
_SKIN = '#f8dcc8'
_IRIS = ('#0b4d30', '#1e8e5e', '#8fd8ac')


def _complexion(p):
    x, y, z = p
    sunset = _smooth((.902 - z) / .09)
    color = mix(_SKIN, '#ffd4aa', .15 * sunset)
    if y > 0:
        # Blush sampled just under the outside of each eye. Colouring the
        # head itself keeps this visible at grazing angles without a decal.
        blush = exp(-((abs(x) - .155) / .057)**2 - ((z - .950) / .024)**2)
        color = mix(color, '#ffae99', .34 * blush)
        flush = exp(-(x / .039)**2 - ((z - .981) / .030)**2)
        color = mix(color, '#ffd6ad', .17 * flush)
        color = mix(color, '#ffd5a9', .19 * _smooth((z - 1.204) / .08))
    return color


# A rolled lower lip, curved tongue, soft palate and rolled upper lip
# form one continuous surface. Positive depths recede from the face.
_LIP_RADIUS = .054  # Lip half-width in the shared sculpt frame.
_MOUTH = (
    # Cheek height, fraction from bottom to top, recess.
    (.836, -1.0, .0000), (.838, -.80, .0000),
    (.840, -.60, .0000), (.842, -.36, -.0005),
    (.845, -.13, -.0016), (.859, .01, -.0013),
    (.863, .07, .0013), (.868, .16, .0040),
    (.876, .30, .0042), (.885, .46, .0039),
    (.891, .58, .0040), (.895, .66, .0049),
    (.898, .69, .0058), (.902, .76, .0076),
    (.907, .84, .0084), (.910, .89, .0074),
    (.912, .91, .0062), (.917, .98, .0025),
    (.919, 1.0, .0000), (.921, 1.06, -.0019),
    (.927, 1.21, -.0012), (.934, 1.4, -.0005),
    (.941, 1.62, .0000), (.950, 1.80, .0000),
    (.958, 2.0, .0000),
)


_CHIN = (_BOTTOM, .820, .823, .828, .832)
_BRACKETS = (
    *_CHIN,
    *(row[0] for row in _MOUTH),
    .965, .971, .977, .983, .989, .995, 1.001, 1.010, 1.019, 1.030,
    1.048, 1.067, 1.088, 1.110, 1.136, 1.164, 1.195, 1.228, 1.267,
    1.304, 1.341, 1.376, 1.408, 1.435, 1.461, 1.483, 1.501, 1.514, 1.522, _TOP,
)


def _lip(x, index, previous):
    base, t, depth = _MOUTH[index]
    u = abs(x) / _LIP_RADIUS
    rim = _smooth((1.012 - u) / .063)
    taper = _smooth((.081 - abs(x)) / .024)
    d = min(1., u)
    counter = min(1., max(-1., x / _LIP_RADIUS))
    # A small asymmetric smile with softly pinched corners. The inner
    # mouth folds towards the cheeks before it reaches the lip corners.
    curve = .007 * d**2 - .0013 * counter
    extent = sqrt(.030 + .970 * (1 - d*d))
    lo = .899 - .047 * extent
    hi = .899 + (.048 - .005 * counter) * sqrt(.022 + .978 * (1 - d**3.4))
    if t < 0:
        z = _blend(lo, .836, -t)
        corner = 1 + t
    elif t > 1:
        z = _blend(hi, .958, t - 1)
        corner = 2 - t
    else:
        z = _blend(lo, hi, t - .14 * d**2 * (1 - abs(t - .68) / .68)**2 * (1-t) / .32)
        corner = 1.
    z = _blend(base, z, taper)
    tongue = _smooth((1 - ((counter + .119) / .865)**2 - ((t - .267) / .59)**2) / .27)
    color = _complexion((x, front(x, z), z))
    # Pull the lateral commissures into the cheek. The fold dies back at
    # the corners and the tongue keeps its volume at the centre.
    pinch = _smooth((d - .52) / .47)
    x *= 1. - .046 * pinch * taper * _smooth((1.36 - abs(t - .5)) / .43)
    recess = (.47 * depth - .00045 * tongue) * extent * rim
    recess += .00062 * pinch * corner * taper
    p = (x, front(x, z) - recess, z)
    if -.13 <= t <= 1.06:
        if t < .05:
            inner = '#f5cfbb' if t < 0 else '#ee8071'
        elif t > 1:
            inner = '#f4d1ba'
        else:
            cavity = mix('#c25748', '#94342b', _smooth((t - .42) / .57))
            tip = mix('#ffac95', '#ff8978', _smooth((t - .34) / .47))
            inner = mix(cavity, tip, tongue)
        color = mix(color, inner, rim * (.78 + .22 * _smooth(t / .18)))
    target = .902 + curve + .0022 * t + .0009 * _smooth((t - .89) / .11)
    dz = (target - z) * taper * corner
    # Keep neighbours ordered even at UNORM8 precision. A one-byte
    # weight step can exceed the distance between closed lip contours.
    # Integer offsets span the lattice .05 / 255 times (3 up - 2 down).
    # Match that lattice before solving for depth, so curved lines remain
    # smooth at both the centre and the corners of the closed smile.
    unit = .05 / 255
    steps = max(round(dz / unit), ceil((previous + .00042 - z) / unit))
    up = max(0, ceil(steps / 3))
    up += (up - steps) % 2
    down = (3 * up - steps) // 2
    closed = z + steps * unit
    # Two upward and three downward weights form a pure depth change.
    roll = _blend(.0004 + .0016 * extent, -.00012, pinch)
    desired = front(x, closed) + roll * corner * taper - .11 * recess
    extra = ((desired - p[1]) * 255 - (.085 * up - .045 * down)) / .035
    pairs = min(max(0, round(extra)), (255 - up - down) // 5)
    up += pairs * 2
    down += pairs * 3
    return p, color, {_HEAD: 255 - up - down, 32: up, 33: down}, closed


def _front_normal(x, z):
    d = .0002
    return unit((front(x - d, z) - front(x + d, z), 2 * d,
                 front(x, z - d) - front(x, z + d)))


def _signed(x, exponent):
    return copysign(abs(x)**exponent, x)


def _normal(a, z):
    if z <= _BOTTOM or z >= _TOP:
        return (0., 0., -1. if z <= _BOTTOM else 1.)
    d = .0002
    return unit(cross(sub(point(a - d, z), point(a + d, z)),
                      sub(point(a, z + d), point(a, z - d))))


def _head(m):
    rows, colors, bindings, directions = [], [], [], []
    half = (.006, .012, .018, .025, .032, .037, .041, .044, .047, .049, .050, .051,
            .052, .053, .054, .055, .056, .058, .062, .066, .070, .075, .080, .084)
    columns = half[::-1] + (0.,) + tuple(-x for x in half)
    previous = [0.] * len(columns)
    for i, z in enumerate(_BRACKETS):
        rx, _, _, e = section(z)
        edge = min(.084, .904 * rx)
        a = asin((edge / rx)**(1 / e)) if rx else .75
        row, tint, skin, angles = [], [], [], []
        for j, u in enumerate(columns):
            x = edge * u / .084
            angles.append(asin(_signed(x / rx, 1 / e)) if rx else 0.)
            if len(_CHIN) <= i < len(_CHIN) + len(_MOUTH):
                p, c, w, previous[j] = _lip(x, i - len(_CHIN), previous[j])
            else:
                p = (x, front(x, z), z)
                c, w = _complexion(p), _HEAD
            row.append(p)
            tint.append(c)
            skin.append(w)

        # Concentrate angular samples on the blushing cheeks, the eyes
        # and the ear roots. The rear arc mostly lies under the hairstyle.
        sides = [_blend(a, 1.32, j / 18) for j in range(1, 19)]
        sides.extend(_blend(1.32, pi, j / 14) for j in range(1, 15))
        for t in [-u for u in sides] + sides[-2::-1]:
            angles.append(t)
            p = point(t, z)
            row.append(p)
            tint.append(_complexion(p))
            skin.append(_HEAD)
        rows.append(row)
        colors.append(tint)
        bindings.append(skin)
        directions.append(angles)

    def shade(i, j, p):
        n = _normal(directions[i][j], _BRACKETS[i])
        if 0 < j < len(columns) - 1 and len(_CHIN) <= i < len(_CHIN) + len(_MOUTH):
            x, y, z = p
            n = _front_normal(x, z)
            w = (.41 * _smooth((.055 - abs(x)) / .018)
                 * _smooth((z - .854) / .009) * _smooth((.944 - z) / .007))
            a = sub(rows[i][j + 1], rows[i][j - 1])
            b = sub(rows[i + 1][j], rows[i - 1][j])
            n = lerp(n, unit(cross(a, b)), w)
        if p[1] > .2:
            softness = exp(-(p[0]/.033)**2 - ((p[2]-.980)/.041)**2)
            # Preserve the local surface slope at the very tip.
            tip = _smooth(1.6 * _nose_cap(p[0], p[2]))
            softness *= 1. - tip * (.62 + .38 * _smooth((p[2] - .977) / .006))
            n = lerp(n, (0., 1., .03), .76 * softness)
        return n

    first = len(m.vertices)
    m.grid(rows, lambda i, j, p: colors[i][j], lambda i, j, p: bindings[i][j],
           1, wrap=True, normals=shade)

    # A small low-roughness patch lets the moving light pick out the
    # rounded ridge. The skin colour stays continuous over the tip.
    for k in range(first, len(m.vertices)):
        p, n, c, w, material = m.vertices[k]
        tip = _nose_cap(p[0], p[2]) if p[1] > .30 else 0.
        if tip:
            rough = round(_blend(material[1], 255 * .28, _smooth(1.6 * tip)))
            m.vertices[k] = p, n, c, w, (material[0], rough, *material[2:])


def _ear(m, side):
    # The outer edge follows the narrowing temple. It rolls behind the
    # peach-coloured concha and joins the head at the root of the lobe.
    # Radial roll of the helix from the concha to the underside.
    profile = ((0., -.004), (.14, -.003), (.25, -.002), (.34, .000),
               (.41, .002), (.48, .004), (.54, .006), (.60, .008),
               (.66, .010), (.73, .016), (.80, .022), (.87, .024),
               (.94, .018), (1., .002), (1., -.009), (.73, -.036),
               (0., -.049))
    rows, colors = [], []
    for i, (r, base) in enumerate(profile):
        row, tint = [], []
        for j in range(40):
            u, v = r * cos(j * pi / 20), r * sin(j * pi / 20)
            # The inner curved ridge fades into the ear bowl. It shares
            # all its edges with the rest of the pinna.
            arc = sqrt(((u + .16) / .53)**2 + ((v + .018) / .56)**2)
            ridge = exp(-((arc - .99) / .195)**2) * _smooth((u + .42) / .28)
            ridge *= (1 - _smooth((r - .56) / .21)) * (1 - _smooth((v - .46) / .15))
            tragus = exp(-((u + .042) / .21)**2 - ((v + .18) / .14)**2)
            height = base + (.0092 * ridge + .0052 * tragus if i < 14 else 0.)
            z = 1.061 + .099 * v
            w = .070 * u * (1 + .12 * v)
            x = side * (section(z)[0] - .009 + .81 * w + .59 * height)
            y = .066 - .59 * w + .81 * height - .019 * v
            row.append((x, y, z))
            warm = mix('#dd937f', '#ffd2b3', .41 + .58 * _smooth((height + .003) / .017))
            tint.append(mix(warm, _SKIN, _smooth((r - .64) / .20)) if i < 14
                        else '#f1b489')
        rows.append(row)
        colors.append(tint)
    m.grid(rows, lambda i, j, p: colors[i][j], _HEAD, 1, wrap=True, flip=side < 0)


# Local millimetres. Horizontal position, open upper and lower margins,
# closed smile arch, then taper radius. Both eyes share one profile.
_ARC_PROFILE = (
    (40, 1112, 1112, 1033, 0), (43, 1114, 1103, 1034, 0),
    (47, 1117, 1091, 1037, 2.3), (51, 1121, 1071, 1042, 3.8),
    (56, 1125, 1054, 1048, 4.6), (61, 1130, 1038, 1054, 5.3),
    (68, 1135, 1024, 1060, 5.9), (76, 1139, 1012, 1065, 6.7),
    (86, 1143, 1002, 1070, 7.4), (97, 1147, 996, 1074, 8.1),
    (109, 1150, 992, 1077, 8.6), (121, 1153, 990, 1079, 9.2),
    (133, 1155, 990, 1080, 9.8), (145, 1156, 992, 1079, 10.3),
    (157, 1155, 995, 1076, 10.7), (168, 1152, 1001, 1071, 10.9),
    (178, 1147, 1007, 1065, 10.8), (186, 1140, 1015, 1059, 10.3),
    (193, 1131, 1025, 1052, 9.6), (199, 1121, 1035, 1046, 8.7),
    (204, 1110, 1045, 1040, 7.5), (208, 1098, 1054, 1035, 6.1),
    (211, 1089, 1061, 1032, 5.2), (213.5, 1083, 1066, 1030, 4.2),
    (216, 1078, 1070, 1028, 2.5), (218.5, 1074, 1074, 1027, 0),
)


# Keep the inner corner fixed as the aperture narrows towards the temple.
_ARC = tuple((40 + .919 * (x - 40), a, b, c, r) for x, a, b, c, r in _ARC_PROFILE)


def _z(mm):
    return .001 * mm


def _cornea(x, z):
    # A shared spherical base gives the two pivots a constant depth
    # through a glance. The coloured lens bulges gently over the sphere.
    d = _RADIUS**2 - (abs(x) - _EYE_X)**2 - (z - _EYE_Z)**2
    return _EYE_Y + sqrt(max(0., d))


def _sclera(m, side):
    rows = []
    for j in range(15):
        row = []
        for dx, top, bottom, seam, w in _ARC:
            x = side * dx * .001
            t = max(0., min(1., (j - 1) / 12))
            z = _z(_blend(bottom, top, t))
            depth = _cornea(x, z)
            if j in (0, 14):
                depth = min(depth - .007, front(x, z) - .004)
            row.append((x, depth, z))
        rows.append(row)

    def shade(i, j, p):
        if i in (0, 14):
            return (p[0] - side * .132, 0., p[2] - _EYE_Z)
        return sub(p, (side * _EYE_X, _EYE_Y, _EYE_Z))

    m.grid(rows, '#fffaf3', _HEAD, 3, flip=side > 0, rough=.27, normals=shade)


def _green(r, u, v, a):
    # Rich forest green under the top lid, lighter leaf colours in the
    # lower stroma. The small, vertical pupil follows the moving lens.
    deep, leaf, light = _IRIS
    iris = mix(deep, leaf, _smooth((.24 - v) / .79))
    iris = mix(iris, light, _smooth((-.47 - v) / .39))
    # The upper rim receives the shadow of the curved lid. Preserve a
    # broad lower green reflection distinct from the moving corneal gloss.
    iris = mix(iris, '#121e1c', .81 * _smooth((v + .04) / .68))
    rays = .045 + .023 * sin(a * 19. + r) + .021 * sin(a * 11. - 3. * r)
    iris = mix(iris, deep, rays)
    glow = exp(-((v + .73) / .15)**2 - (u / .57)**2)
    iris = mix(iris, light, glow * .34)
    inner = .259 + .156 * v*v
    pupil = mix('#080f12', '#10271f', _smooth((.28 - v) / .82))
    core = mix(pupil, '#0a1b15', _smooth((r - .23) / .12))
    iris = mix(core, iris, _smooth((r - inner) / .090))
    return mix(iris, '#12221c', _smooth((r - .879) / .096))


def _iris(m, side):
    joint = 28 + (side < 0)
    # The upper lid covers the very top of the iris at rest. Converge
    # the two irises very slightly for a relaxed gaze at normal distance.
    xc, zc, rx, rz = side * .1115, _EYE_Z, .039, .0776
    rows, colors = [], []
    radii = (0, .14, .24, .28, .31, .34, .37, .41, .50, .61, .68,
             .74, .82, .88, .93, .975, 1, 1)
    for i, r in enumerate(radii):
        row, tint = [], []
        for j in range(48):
            a = j * pi / 24
            u = r * _signed(cos(a), .88 if sin(a) > 0 else .99)
            v = r * _signed(sin(a), .86 if sin(a) > 0 else .96)
            x = xc + side * rx * u + .0017 * v
            z = zc + rz * v
            lift = .0016 + .0042 * (1. - u*u - v*v)
            if i == len(radii) - 1:
                lift = -.004
            row.append((x, _cornea(x, z) + lift, z))
            tint.append(_green(r, u, v, a))
        rows.append(row)
        colors.append(tint)

    def normal(i, j, p):
        x, y, z = p
        d = max(.01, _cornea(x, z) - _EYE_Y)
        return ((x - side * _EYE_X) / d + .0084 * (x - xc) / rx**2,
                1., (z - _EYE_Z) / d + .0084 * (z - zc) / rz**2)

    # The gloss moves with lighting and view. No fixed white discs.
    m.grid(rows, lambda i, j, p: colors[i][j], joint, 3, wrap=True,
           flip=side < 0, rough=.16, normals=normal)


def _lid_height(x, z, upper):
    inset = _smooth((1.219 - z) / .035) if upper else _smooth((z - .948) / .030)
    rim = _smooth((.107 - abs(abs(x) - .125)) / .027)
    skin = front(x, z) - .0045
    shell = _cornea(x, z) + (.0105 if upper else .0117)
    # Soft maximum blends the ball into the bony surround.
    height = .5 * (skin + shell + sqrt((skin - shell)**2 + .00010))
    return _blend(skin, max(skin + .005, height), rim * inset)


def _lid_track(side, arc, t, upper):
    dx, top, bottom, seam, _ = arc
    x = side * .001 * dx
    distance = (dx - 124.) / 94.
    anchor = 1.221 - .047 * distance**2 if upper else .949 + .033 * distance**2
    open_z = _z(top if upper else bottom) - .0013
    shut_z = _z(seam) + (-.0024 if upper else .0036)
    z0 = _blend(anchor, open_z, t)
    z1 = _blend(anchor, shut_z, t)
    # Solve the tracks directly in byte weights. At the corners both lids
    # slide down. At the middle the lower one rises to meet the upper.
    y0, y1 = _lid_height(x, z0, upper), _lid_height(x, z1, upper)
    down = z1 < z0
    pull = round((z1 - z0) * 255 / (-.48 if down else .12))
    slide = max(0, round(((y1 - y0) * 255 + (.175 if down else .024) * pull) / .27))
    arch = max(0, round((_lid_height(x, (z0 + z1) * .5, upper) - (y0 + y1) * .5) * 255 / .35))
    offset = int(side < 0)
    w = {_HEAD: 255 - pull - slide - arch, (26 if down else 24) + offset: pull,
         34 + offset: slide, 36 + offset: arch}
    return (x, y0, z0), w


def _lid(m, side):
    left = [(x, 1112, 1112, 1033, 0) for x in (18, 27, 34)]
    right = [(x, 1074, 1074, 1027, 0) for x in (211, 223, 235)]
    samples = left + list(_ARC) + right
    for upper, n in ((False, 8), (True, 16)):
        rows, bindings = [], []
        for i in range(n + 1):
            row, weights = zip(*(_lid_track(side, arc, i / n, upper) for arc in samples))
            rows.append(row)
            bindings.append(weights)

        def canthus(x):
            return _smooth((abs(x) - .046) / .026) * _smooth((.204 - abs(x)) / .032)

        # The outer corner rounds into the existing lid margin. Its
        # tapered return follows the lower rim rather than projecting
        # outwards past the eye, including during the wink.
        def return_edge(x):
            x = abs(x)
            bend = _smooth((x - .178) / .019) * _smooth((.211 - x) / .009)
            return bend * (.72 if upper else 1.)

        def tone(i, j, p):
            flush = _smooth((i / n - .70) / .3) * canthus(p[0])
            skin = mix(_complexion(p), '#d38c74', flush * (.41 if upper else .23))
            return mix(skin, '#21161c', return_edge(p[0]) * _smooth((i / n - .89) / .11))

        def normal(i, j, p):
            x, y, z = p
            along = sub(rows[i][min(j+1, len(samples)-1)], rows[i][max(j-1,0)])
            vertical = sub(rows[min(i+1,n)][j], rows[max(i-1,0)][j])
            axis = unit(cross(vertical, along) if (side < 0) == upper else cross(along, vertical))
            blend = _smooth((y - front(x, z) - .001) / .024)
            return lerp(_front_normal(x, z), axis, .26 * blend * canthus(x))

        m.grid(rows, tone, lambda i, j, p: bindings[i][j], 1,
               flip=(side < 0) == upper, rough=.54, normals=normal)

        # Roll the lid margin under the lash and into the cornea. Reuse
        # the edge weights so the fold stays closed throughout a blink.
        margin = []
        for back, raise_by in ((0., 0.), (.0011, .0013), (.004, .0017), (.015, .0006)):
            row = []
            for x, y, z in rows[-1][len(left):-len(right)]:
                dz = (-1 if upper else 1) * raise_by * canthus(x)
                roll = return_edge(x) * .0005 * _smooth(back / .0011) * _smooth(1. - back / .005)
                row.append((x, y - back + roll, z + dz))
            margin.append(row)
        def edge_normal(i, j, p):
            # Longitudinal tangents reverse at each eye corner on closure.
            # A transverse normal stays consistent in both configurations.
            before = margin[max(0, i-1)][j]
            after = margin[min(len(margin)-1, i+1)][j]
            sign = -1. if upper else 1.
            dy = before[1] - after[1]
            root = _smooth((.058 - abs(p[0])) / .009)
            return side * (.0 if upper else .20) * dy * root, sign * (after[2]-before[2]), sign * dy

        def flush(i, j, p):
            skin = mix(_complexion(p), '#ca897c', (.24 + .09*i) * canthus(p[0]))
            return mix(skin, '#24171d', return_edge(p[0]))

        m.grid(margin, flush,
               lambda i, j, p: bindings[-1][j+len(left)], 1,
               flip=(side < 0) == upper, rough=.43, normals=edge_normal)

    # A rounded, tapering dark lash bed follows the upper edge. Its root
    # passes through the lid to prevent a gap in an oblique view.
    lash = []
    contour = _ARC[1:]
    start = len(left) + 1
    for i in range(10):
        a = i * pi / 5
        row = []
        for j, arc in enumerate(contour):
            x, y, z = rows[-1][j + start]
            thick = 1.18 * .00092 * arc[4]
            row.append((x, y + thick * (1.02 * cos(a) - .09), z - thick * sin(a)))
        lash.append(row)

    def lash_normal(i, j, p):
        a = i * pi / 5
        ny, nz = cos(a), -1.02 * sin(a)
        dx, dy, dz = sub(lash[i][min(j + 1, len(contour) - 1)], lash[i][max(0, j - 1)])
        limit = .04 * sqrt(ny * ny + nz * nz)
        nx = -.08 * (dy * ny + dz * nz) / dx
        return max(-limit, min(limit, nx)), ny, nz

    m.grid(lash, '#1f131b', lambda i, j, p: bindings[-1][j + start],
           4, loop=True, flip=side < 0, normals=lash_normal, rough=.58)


def _brow(m, side):
    # Sharp inner end and a tapered tail. A small resting incline leaves
    # enough room for the stronger roll of the raised-fist expression.
    guide = ((38, 1181, 0), (46, 1183, 3.8), (58, 1186, 5.0),
             (79, 1190, 5.1), (104, 1194, 4.7), (130, 1198, 4.0),
             (154, 1201, 3.6), (176, 1204, 3.1), (198, 1206, 2.3),
             (213, 1207, 0))
    # A slight depth correction at the tail keeps the tapered brow above
    # the skin as the eyebrow rotates towards the raised-fist expression.
    path, widths = [], []
    for dx, row, width in guide:
        tail = _smooth((dx - 138) / 75.) if side < 0 else 0.
        x, z = side * .001 * dx, _z(row + 5 * tail)
        y = max(front(x, z), _lid_height(x, z, True))
        bias = .0015 * _smooth((dx - 136) / 63.) - .0013 if width else -.0024
        path.append((x, y + bias, z))
        widths.append(1.08 * width * .001)
    m.tube(path, widths, '#241821', 30 + (side < 0), 4, seg=10, rough=.68)


def _blush(m, side):
    for x, z, w in ((.135, .946, .014), (.151, .948, .015), (.167, .951, .013)):
        path, widths = [], []
        for i in range(6):
            t = i / 5
            dx, dz = side * x - w * (t - .5), z + .019 * (t - .5)
            path.append((dx, front(dx, dz) - .00054, dz))
            widths.append(.00168 * sin(pi * t)**.65)
        m.tube(path, widths, '#ea9d83', _HEAD, 1, seg=6)


def build(m):
    _head(m)
    for side in (1, -1):
        _ear(m, side)
        _sclera(m, side)
        _iris(m, side)
        _lid(m, side)
        _brow(m, side)
        _blush(m, side)
