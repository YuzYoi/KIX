"""Volumetric Q-style NASA hair in the common .791 m head sculpt frame.

Based on the user's 3D hero portrait and eight-view Yuzaki NASA sheet.
The hair diagram separates central bangs, lateral bangs, temple locks,
upper rear locks and lower rear locks. xk.PNG and NASA.webp guide the
moving silhouette. Hidden depth and the section profiles are inferred.
"""
from math import cos, radians, sin, sqrt, tau

from mesh import add, cross, dot, lerp, mix, mul, sub, unit

_HEAD = 4
_HAIR = 2

# The supplied palette places #C9A6E0 in the highlight. The renderer
# produces the sheen from each lock’s root-to-tip tangent and the lights.
_BASE = '#9b6cb2'
_DARK = '#6c4a86'
_TEMPLE = mix(_BASE, _DARK, .12)
_UNDER = mix(_BASE, _DARK, .57)


def _smooth(a, b, x):
    t = min(1., max(0., (x - a) / (b - a)))
    return t * t * (3. - 2. * t)


def _crown(m):
    """Inset scalp, closed beneath the fringe and behind the ears."""
    rows = []
    n = 56
    for i in range(24):
        ring = []
        for j in range(n):
            angle = (j / n - .5) * tau
            side = abs(angle)
            edge = (1430. - 351. * _smooth(.27, 1.31, side)
                    - (166. + 13.*cos(9.*angle+.6)) * _smooth(1.48, 2.04, side))
            v = min(i, 20) / 20.
            z = 1592. - (1592. - edge) * v ** 1.60
            radius = sqrt(max(0., 1. - (max(0., z - 1188.) / 404.) ** 2.10))
            taper = 80. * _smooth(1140., 914., z)
            x = 340. * radius - taper
            y = 345. * radius - taper
            x -= 19. * _smooth(1210., 1110., z) * _smooth(.8, 1.45, side) * _smooth(2., 1.56, side)
            if i > 20:
                z += (5., 36., 85.)[i - 21]
                x *= (.92, .76, .46)[i - 21]
                y *= (.92, .76, .46)[i - 21]
            ring.append((x * sin(angle) * .001, (-16. + y * cos(angle)) * .001, z * .001))
        rows.append(ring)
    rows.append([(0., -.016, 1.193)] * n)

    def normal(i, j, p):
        if i == 0 or i == len(rows)-1:
            return (0., 0., 1. if i == 0 else -1.)
        along = add(unit(sub(rows[i+1][j], p)), unit(sub(p, rows[i-1][j])))
        across = add(unit(sub(rows[i][(j+1)%n], p)), unit(sub(p, rows[i][j-1])))
        return unit(cross(across, along))

    m.grid(rows, _DARK, _HEAD, _HAIR, wrap=True, rough=.64, normals=normal)


def _path(keys, steps):
    """Cubic spline through (x, y, z, half width, half depth), all in mm."""
    lengths = [sqrt(dot(sub(b, a), sub(b, a))) for a, b in zip(keys, keys[1:])]
    for i, (a, b) in enumerate(zip(keys, keys[1:])):
        lo, hi = keys[max(0, i-1)], keys[min(len(keys)-1, i+2)]
        d = lengths[i]
        s0 = d / (d + (lengths[i-1] if i else 0.))
        s1 = d / (d + (lengths[i+1] if i+1 < len(lengths) else 0.))
        count = max(2, round(d / steps))
        for j in range(count):
            t = j / count
            yield tuple(x + (y-x) * t*t*(3.-2.*t)
                        + t*(1.-t)*((1.-t)*s0*(y-l)-t*s1*(h-x))
                        for x, y, l, h in zip(a, b, lo, hi))
    yield keys[-1]


def _shape(x, y, z, joint):
    # A shared shallow dome through the roots softens the crease between
    # neighbouring crests. Leave the crown height and lower fringe alone.
    if z > 1360.:
        r = sqrt(x*x + (y+10.)**2 + (z-1188.)**2)
        blend = .46 * _smooth(1360., 1530., z) * _smooth(357., 411., r)
        envelope = 427.25
        scale = 1. + blend * (envelope / r - 1.)
        x, y, z = x*scale, (y+10.)*scale-10., (z-1188.)*scale+1188.
    if joint >= 41:
        # Reach full volume above the ears and taper the addition to zero
        # near both free tips and the diagonal limit of the moving head.
        radius = sqrt(x*x + (y + 34.73)**2)
        shoulder = _smooth(1490., 1310., z) * _smooth(820., 955., z)
        room = _smooth(429., 404., radius)
        x *= 1. + .028 * shoulder * room
        z -= 6. * shoulder * _smooth(1260., 1120., z) * _smooth(436., 405., abs(x))
    return x*.001, y*.001, z*.001


def _strand(m, joint, keys, tint, *, sway=.46, fine=False, twist=0.):
    """Transport a full elliptical section along a rooted, curved lock."""
    spine = list(_path(keys, 27. if fine else 22.))
    rows = []
    count = 16 if fine else 28
    side = unit((keys[1][1] - keys[0][1], keys[0][0] - keys[1][0], 0.))
    for i, key in enumerate(spine):
        p, w, d = key[:3], key[3], key[4]
        t = i / (len(spine) - 1)
        tangent = unit(sub(spine[min(i+1, len(spine)-1)], spine[max(0, i-1)]))
        side = unit(sub(side, mul(tangent, dot(side, tangent))))
        radial = (p[0], p[1]+16., p[2]-1190.)
        target = unit(cross(tangent, radial))
        if dot(side, target) > .32:
            side = unit(lerp(side, target, .36))
        out = unit(cross(side, tangent))
        angle = twist * _smooth(.18, .98, t)
        lateral = add(mul(side, cos(angle)), mul(out, sin(angle)))
        surface = cross(lateral, tangent)
        row = []
        for j in range(count):
            a = tau * j / count
            # A fuller outer arch and a rounded return give a soft crest.
            across = w * sin(a)
            deep = d * cos(a) * (1. + .065*sin(a) + .17*sin(a)**2 * _smooth(.65, .15, t))
            x, y, z = add(p, add(mul(lateral, across), mul(surface, deep)))
            row.append(_shape(x, y, z, joint))
        rows.append(row)

    def color(i, j, p):
        along = i / (len(spine)-1)
        return mix(_BASE, tint, _smooth(.18, .98, along))

    def skin(i, j, p):
        w = sway * _smooth(.42, .98, i / (len(spine)-1))
        return {_HEAD: 1. - w, joint: w}

    # Soften adjacent channels at the whorl while keeping the curled
    # free ends fully rounded and independent under moving illumination.
    def normal(i, j, p):
        if i == 0:
            return unit(sub(spine[0], spine[1]))
        if i == len(spine)-1:
            return unit(sub(spine[-1], spine[-2]))
        along = add(unit(sub(rows[i+1][j], p)), unit(sub(p, rows[i-1][j])))
        across = add(unit(sub(rows[i][(j+1)%count], p)), unit(sub(p, rows[i][j-1])))
        n = unit(cross(across, along))
        scalp = unit(sub(p, (0., -.010, 1.188)))
        crest = .43 * _smooth(1.24, 1.51, p[2]) + .50 * _smooth(1.34, 1.54, p[2])
        blend = crest * _smooth(.21, .51, dot(n, scalp))
        return unit(lerp(n, scalp, blend))

    m.grid(rows, color, skin, _HAIR, wrap=True, rough=.54, normals=normal)


def _radial(a, r, z, w, d):
    angle = radians(a)
    return (sin(angle)*r, cos(angle)*r - 10., z, w, d)


def _root(a, half, lower):
    """Sweep from a shallow crown part into the individual volume."""
    fall = 11.*cos(radians(a))**4
    return [_radial(a, 3, 1591, 0, 0), _radial(a, 71, 1576.5-fall, half*.47, 35),
            _radial(a, 177, 1521.-.5*fall, half*.95, 56)] + lower


def _centre_bangs(m):
    # In the portrait the central crest bends to screen right. The other
    # edge descends to the outer eyelash in one continuous taper.
    _strand(m, 38, _root(13, 87, [
        (57, 275, 1414, 96, 62), (34, 346, 1312, 84, 44),
        (10, 375, 1217, 58, 27), (-13, 382, 1128, 33, 19),
        (-42, 378, 1043, 0, 0)]), _BASE, twist=.08)
    _strand(m, 40, _root(-16, 94, [
        (-92, 266, 1412, 103, 66), (-144, 325, 1335, 86, 47),
        (-173, 334, 1266, 68, 35), (-194, 339, 1207, 44, 24),
        (-207, 332, 1156, 24, 17), (-215, 318, 1115, 0, 0)]), _BASE, twist=.09)


def _side_bangs(m):
    # Let the far-side tip lie just clear of the outer eyelash.
    _strand(m, 39, _root(40, 88, [
        (184, 215, 1399, 87, 63), (220, 278, 1298, 65, 43),
        (238, 300, 1215, 40, 27), (222, 321, 1145, 23, 17),
        (208, 319, 1091, 0, 0)]), _BASE, twist=.26)
    _strand(m, 39, _root(63, 89, [
        (249, 137, 1385, 88, 64), (299, 177, 1270, 75, 53),
        (300, 211, 1150, 54, 39), (281, 242, 1037, 34, 29),
        (239, 258, 938, 0, 0)]), _TEMPLE, twist=.32)
    _strand(m, 40, _root(-46, 106, [
        (-224, 215, 1350, 100, 68), (-285, 255, 1242, 60, 40),
        (-284, 255, 1131, 53, 37), (-254, 276, 1023, 36, 29),
        (-213, 268, 935, 0, 0)]), _BASE, twist=-.07)


def _fringe(m):
    _centre_bangs(m)
    _side_bangs(m)


def _temples(m, sign):
    joint = 41 if sign > 0 else 42

    def side(a, w, rows, tint, twist):
        path = [(sign*x, y, z, r, d) for x, y, z, r, d in rows]
        _strand(m, joint, _root(sign*a, w, path), tint, twist=sign*twist)

    side(81 if sign > 0 else 72, 105, [
        (267, 92, 1411, 111, 61), (313, 79, 1308, 107, 58),
        (340, 30, 1239, 100, 46), (350, -21, 1152, 76, 38),
        (359, -65, 1054, 48, 31), (372, -80, 944 + sign*19, 0, 0)],
        _TEMPLE, -.28)

    # The nearer wing angles back. Its counterpart sits further forward
    # so the far tip stays clear of the temple in the portrait view.
    sweep = 1 if sign > 0 else 0
    side(103 - 11*sweep, 95, [
        (266, -58 + 37*sweep, 1439, 98, 62),
        (337, -46 + 46*sweep, 1342, 95, 62),
        (378, -50 + 63*sweep, 1257, 70, 45),
        (414, -52 + 74*sweep, 1176 + 19*sign, 42, 30),
        (454, -53 + 77*sweep, 1090 + 36*sign, 0, 0)],
        _BASE, .21)


def _upper_back(m):
    def back(a, width, path, tint, twist=0.):
        _strand(m, 43, _root(a, width, [_radial(*key) for key in path]),
                tint, twist=twist)

    # The middle form runs from the whorl to the upper edge of the hood.
    back(180, 131, [
        (180, 271, 1433, 141, 66), (180, 341, 1310, 158, 69),
        (180, 366, 1182, 149, 54), (180, 347, 1034, 107, 45),
        (180, 309, 926, 72, 39), (180, 266, 819, 0, 0)], _TEMPLE)
    for sign in (1, -1):
        back(sign*147, 98, [
            (sign*145, 267, 1424, 121, 66), (sign*145, 349, 1311, 102, 62),
            (sign*147, 381, 1198, 80, 51), (sign*147, 394, 1116, 55, 37),
            (sign*143, 401, 961, 0, 0)], _BASE, sign*.24)
        back(sign*126, 84, [
            (sign*124, 268, 1420, 108, 65), (sign*121, 346, 1317, 91, 66),
            (sign*124, 382, 1240, 69, 47), (sign*127, 410, 1168, 47, 32),
            (sign*137, 446, 1104, 0, 0)], _TEMPLE, -sign*.12)


def _lower_back(m, sign):
    # The short sections behind the ear follow the temple joint. The
    # longest lower locks shift with the nape to clear the raised collar.
    joint = 41 if sign > 0 else 42

    def side(rows, tint, twist):
        path = [(sign*x, y, z, r, d) for x, y, z, r, d in rows]
        _strand(m, joint, path, tint, twist=sign*twist, fine=True)

    side([(159, -92, 1403, 0, 0), (263, -117, 1327, 105, 67),
          (302, -143, 1218, 95, 57), (294, -178, 1082, 87, 55),
          (283, -180, 947, 62, 43), (242, -170, 819, 0, 0)],
         _UNDER, .18)
    side([(231, -76, 1320, 0, 0), (293, -96, 1198, 82, 57),
          (307, -97, 1074, 66, 52), (316, -106, 958, 38, 27),
          (323, -123, 862, 0, 0)], _DARK, -.20)
    nape = [(sign*147, 200, 1326, 0, 0), (sign*148, 308, 1215, 121, 63),
            (sign*144, 346, 1083, 126, 57), (sign*148, 322, 957, 112, 48),
            (sign*153, 285, 823, 0, 0)]
    _strand(m, 43, [_radial(*key) for key in nape], _UNDER, fine=True)


def build(m):
    _crown(m)
    _fringe(m)
    for sign in (1, -1):
        _temples(m, sign)
    _upper_back(m)
    for sign in (1, -1):
        _lower_back(m, sign)
