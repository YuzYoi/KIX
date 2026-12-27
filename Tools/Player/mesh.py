"""Small metre-space surface builder for the skinned NASA character.

Positions stay in bind space. All attributes, including mixed joint weights,
are computed once at build time. No Blender, image decoder or runtime Python.
"""
from math import atan2, cos, sin, pi, sqrt, isfinite
from struct import Struct


def add(a, b):
    return (a[0]+b[0], a[1]+b[1], a[2]+b[2])


def sub(a, b):
    return (a[0]-b[0], a[1]-b[1], a[2]-b[2])


def mul(a, s):
    return (a[0]*s, a[1]*s, a[2]*s)


def lerp(a, b, t):
    return add(a, mul(sub(b, a), t))


def dot(a, b):
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def unit(a):
    return mul(a, 1.0/sqrt(max(1.e-36, dot(a, a))))


def rgb(c):
    return tuple(bytes.fromhex(c.lstrip('#'))) if isinstance(c, str) else tuple(c)


def mix(a, b, t):
    return lerp(rgb(a), rgb(b), t)


def _byte(v):
    return max(0, min(255, round(v)))


def _weights(skin):
    if isinstance(skin, int):
        if not 0 <= skin < 48:
            raise ValueError(f"Invalid joint {skin}")
        return (skin, 0, 0, 0, 255, 0, 0, 0)
    influences = sorted(((w, j) for j, w in skin.items() if w > 0), reverse=True)
    if not 0 < len(influences) <= 4 or any(not 0 <= j < 48 for w, j in influences):
        raise ValueError(f"Invalid skin {skin}")
    scale = 255/sum(w for w, _ in influences)
    weights = [round(w*scale) for w, _ in influences]
    weights[0] += 255-sum(weights)
    return tuple([j for _, j in influences]+[0]*(4-len(weights))+weights+[0]*(4-len(weights)))


def _at(f, i, j, p):
    return f(i, j, p) if callable(f) else f


# Material slots shared with Shaders/Player.metal. RGB values are sRGB,
# roughness and ambient visibility are linear. On hair the second byte
# measures distance around a lock and the fourth stores its tangent angle
# in bind space. Decode both before interpolation in Player.metal.
_ROUGH = (.86, .72, .56, .28, .9, .18, .8, .34)
_POSITION = Struct('<3f')
_VERTEX = Struct('<6f16B')
_HEADER = Struct('<4s7I')
_TRI = Struct('<3I')
_X, _Y, _Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def _comb(n, t):
    # Evaluate the frame switch at the packed normal's precision. The GPU
    # uses the same canonical basis in Shaders/Player.metal.
    n = unit(_POSITION.unpack(_POSITION.pack(*n)))
    u = unit(cross(_Z if abs(n[2]) < .9 else _Y, n))
    v = cross(n, u)
    if t is None:
        t = (0., 0., -1.)
    x, y = dot(t, u), dot(t, v)
    if x*x+y*y < 1.e-20:
        return 1
    return 1+round(atan2(y, x)*(255/(2*pi))) % 255


class Mesh:
    def __init__(self):
        self.vertices = []
        self.triangles = []
        self.body_count = 0

    def vertex(self, p, normal, color, skin, mat=0, *, rough=None, ao=1.0, tangent=None):
        color = rgb(color)
        if len(color) != 3 or not 0 <= mat < len(_ROUGH):
            raise ValueError(f"Invalid color {color} or material {mat}")
        if not all(isfinite(x) for x in (*p, *normal)) or dot(normal, normal) < 1.e-26:
            raise ValueError(f"Invalid position/normal {p}, {normal}")
        rough = _ROUGH[mat] if rough is None else rough
        n = unit(normal)
        flow = _comb(n, tangent) if mat == 2 else 0
        v = (_POSITION.unpack(_POSITION.pack(*p)), n, tuple(map(_byte, color))+(255,), _weights(skin),
             (mat, _byte(rough*255), _byte(ao*255), flow))
        self.vertices.append(v)
        return len(self.vertices)-1

    def tri(self, a, b, c):
        p, q, r = (self.vertices[i][0] for i in (a, b, c))
        n = cross(sub(q, p), sub(r, p))
        if dot(n, n) > 1.e-24:
            self.triangles.append((a, b, c))

    def grid(self, rows, color, skin, mat=0, *, wrap=False, loop=False, flip=False,
             rough=None, ao=1.0, normals=None):
        """Smooth patch, oriented column tangent cross row tangent.

        Collapsed tips get the shared area normal of the corresponding pole.
        Repeated indices and zero-area triangles never enter the element list.
        """
        height, width = len(rows), len(rows[0])
        if height < 2 or width < 2 or any(len(row) != width for row in rows):
            raise ValueError("A grid requires at least two rows and columns")
        # Test for collapsed faces at the precision used by the GPU.
        # At the poles of a hand or brow, distinct doubles can map to
        # the same float. Filtering before indexing also preserves body_count.
        points = [_POSITION.unpack(_POSITION.pack(*p)) for row in rows for p in row]
        faces = []
        sums = [(0., 0., 0.)]*len(points)
        for i in range(height if loop else height-1):
            for j in range(width if wrap else width-1):
                ij, ii = i*width, (i+1) % height*width
                k = (j+1) % width
                a, b, c, d = ij+j, ij+k, ii+k, ii+j
                for f in ((a, b, c), (a, c, d)):
                    x, y, z = f[::-1] if flip else f
                    n = cross(sub(points[y], points[x]), sub(points[z], points[x]))
                    if dot(n, n) <= 1.e-24:
                        continue
                    faces.append((x, y, z))
                    for u in f:
                        sums[u] = add(sums[u], n)
        if normals is None:
            for i, row in enumerate(rows):
                if all(dot(sub(p, row[0]), sub(p, row[0])) < 1.e-20 for p in row):
                    total = tuple(map(sum, zip(*sums[i*width:i*width+width])))
                    sums[i*width:i*width+width] = [total]*width
        # Hair rows run from root to tip. An entire collapsed end row must
        # share one tangent, normal and index even at a sharp crown.
        poles = set()
        if mat == 2:
            poles = {i for i, row in enumerate(rows) if all(p == row[0] for p in row)}
        ids = []
        for index, p in enumerate(points):
            i, j = divmod(index, width)
            n = _at(normals, i, j, p) if normals is not None else sums[index]
            if dot(n, n) < 1.e-26:
                n = sums[index] if dot(sums[index], sums[index]) > 1.e-26 else _Z
            tangent = None
            if mat == 2:
                column = 0 if i in poles else j
                tangent = sub(rows[min(height-1, i+1)][column], rows[max(0, i-1)][column])
            finish = (0. if i in poles else j/width) if mat == 2 else rough
            ids.append(self.vertex(p, n, _at(color, i, j, p), _at(skin, i, j, p), mat,
                                   rough=finish, ao=_at(ao, i, j, p), tangent=tangent))
        self.triangles.extend((ids[x], ids[y], ids[z]) for x, y, z in faces)

    def sphere(self, center, radii, color, skin, mat=0, *, seg=16, rings=10, axes=None,
               rough=None, ao=1.0):
        if isinstance(radii, (float, int)):
            radii = (radii,)*3
        ax, ay, az = axes or (_X, _Y, _Z)
        rx, ry, rz = radii
        rows, ns = [], []
        for i in range(rings+1):
            angle = pi*(i/rings-.5)
            z, r = sin(angle), cos(angle)
            row, nrow = [], []
            for j in range(seg):
                u = j*2*pi/seg
                x, y = cos(u)*r, sin(u)*r
                row.append(add(center, add(add(mul(ax, rx*x), mul(ay, ry*y)), mul(az, rz*z))))
                nrow.append(add(add(mul(ax, x/rx), mul(ay, y/ry)), mul(az, z/rz)))
            rows.append(row)
            ns.append(nrow)
        self.grid(rows, color, skin, mat, wrap=True, normals=lambda i, j, p: ns[i][j],
                  rough=rough, ao=ao)

    def tube(self, points, radii, color, skin, mat=0, *, seg=8, closed=False,
             caps=True, rough=None, ao=1.0):
        """Sweep with a parallel-transported frame, even through a vertical tangent."""
        count = len(points)
        if isinstance(radii, (float, int)):
            radii = [radii]*count
        if count < 2 or len(radii) != count:
            raise ValueError("Tube requires at least two centres and one radius per centre")
        rows, tangents = [], []
        for i, p in enumerate(points):
            prev = points[(i-1) % count if closed else max(0, i-1)]
            nxt = points[(i+1) % count if closed else min(count-1, i+1)]
            t = unit(add(unit(sub(nxt, p)), unit(sub(p, prev))))
            if not i:
                x = unit(cross(_Z if abs(t[2]) < .8 else _X, t))
            else:
                v = cross(tangents[-1], t)
                x = unit(add(add(x, cross(v, x)),
                             mul(cross(v, cross(v, x)), 1/max(1.e-8, 1+dot(tangents[-1], t)))))
            y = cross(t, x)
            tangents.append(t)
            rows.append([add(p, mul(add(mul(x, cos(2*pi*j/seg)), mul(y, sin(2*pi*j/seg))),
                                    radii[i])) for j in range(seg)])
        self.grid(rows, color, skin, mat, wrap=True, loop=closed, rough=rough, ao=ao)
        if not closed and caps:
            for i in (0, count-1):
                if radii[i] < 1.e-7:
                    continue
                normal = mul(tangents[i], 1 if i else -1)
                cap = [self.vertex(p, normal, _at(color, i, j, p), _at(skin, i, j, p), mat,
                                   rough=rough, ao=_at(ao, i, j, p)) for j, p in enumerate(rows[i])]
                for j in range(1, seg-1):
                    self.tri(cap[0], cap[j], cap[j+1]) if i else self.tri(cap[0], cap[j+1], cap[j])

    def append_scaled(self, other, scale, offset):
        """Place a separately sculpted group in this mesh's bind space."""
        if isinstance(scale, (float, int)):
            scale = (scale, scale, scale)
        if min(scale) <= 0 or other is self:
            raise ValueError("Invalid group placement")
        base = len(self.vertices)
        for p, normal, color, skin, mat in other.vertices:
            q = add(tuple(a*s for a, s in zip(p, scale)), offset)
            n = unit(tuple(a/s for a, s in zip(normal, scale)))
            if mat[0] == 2 and mat[3]:
                # Reproject the comb tangent in the new normal frame.
                old = unit(_POSITION.unpack(_POSITION.pack(*normal)))
                u = unit(cross(_Z if abs(old[2]) < .9 else _Y, old))
                a = (mat[3]-1)*(2*pi/255)
                tangent = add(mul(u, cos(a)), mul(cross(old, u), sin(a)))
                mat = (*mat[:3], _comb(n, tuple(t*s for t, s in zip(tangent, scale))))
            self.vertices.append((_POSITION.unpack(_POSITION.pack(*q)), n, color, skin, mat))
        for a, b, c in other.triangles:
            self.tri(base+a, base+b, base+c)

    def pack(self):
        # Weld only identical attributes. Seams in UV-free eye, fabric or hair
        # details may be coincident but must retain independent normals/weights.
        data, elements, lookup, ids = bytearray(), bytearray(), {}, {}
        for f in self.triangles:
            tri = []
            for k in f:
                if k not in ids:
                    p, n, c, s, m = self.vertices[k]
                    v = _VERTEX.pack(*p, *n, *c, *s, *m)
                    if v not in lookup:
                        lookup[v] = len(lookup)
                        data.extend(v)
                    ids[k] = lookup[v]
                tri.append(ids[k])
            elements.extend(_TRI.pack(*tri))
        return (_HEADER.pack(b'NASA', 1, len(lookup), len(self.triangles)*3, self.body_count,
                             48, _VERTEX.size, 0)+data+elements)
