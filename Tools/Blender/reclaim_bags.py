"""Resting, unbranded checked bags. Dimensions are in metres.

The size range and fittings use published examples of hard and soft cases:
https://www.muji.com/jp/ja/store/cmdty/detail/4548076431015
https://www.samsonite.co.jp/samsonite/b-lite4/spinner63exp/black/ss-124899-1041.html
https://www.ana.co.jp/anamail/team_ana/team_baggage/ shows paper tags in use.
The blue ribbed shell is visible on #5 on 17 February 2026:
https://ameblo.jp/greenrose1/entry-12957002739.html
The profiles, colours and loading are illustrative. No flight or passenger
data is encoded in the stripes. These are not surveyed objects at KIX.
"""
from math import cos, sin, pi, hypot

import kit
from kit import box, quad, tube

__all__ = ('place',)

_RUBBER = '20212A'
_TRIM = '343844'
_SATIN = 'metal:9BA4AC'

# Half length/width of the case, top of shell, finish, rib count (0 for
# fabric), wrap strap. Wheels add 62 mm and the folded handle adds 32 mm.
_STYLES = (
    (.310, .219, .252, '356BCB', 6, None),
    (.266, .197, .218, '43454E', 0, None),
    (.348, .240, .280, 'metal:A4AAB1', 7, '416E70'),
    (.288, .209, .248, '8A4148', 4, 'CAA253'),
    (.311, .215, .245, '546255', 0, None),
    (.325, .231, .270, 'D5C7AF', 5, None),
)


def _rim(a, b, r, inset, z):
    # Counterclockwise from the right edge. Straight walls remain straight
    # through the zipper recess and the smaller rounds at the lid.
    return [(sx*(a-r)+(r-inset)*cos(t), sy*(b-r)+(r-inset)*sin(t), z)
            for n,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
            for t in (n*pi/2, n*pi/2+pi/4, (n+1)*pi/2)]


def _loft(rings, colours, *, bottom=False, top=False):
    n = len(rings[0])
    assert len(colours)==len(rings)-1 and all(len(row)==n for row in rings)
    start = len(kit.cur.f)
    faces = []
    for k in range(len(rings)-1):
        for i in range(n):
            j = k*n+i
            q = k*n+(i+1)%n
            faces.append((j,q,q+n,j+n))
    smooth = len(faces)
    if bottom:
        faces.append(tuple(reversed(range(n))))
    if top:
        faces.append(tuple(range(n*(len(rings)-1), n*len(rings))))
    kit.cur.add([p for ring in rings for p in ring], faces, colours[-1], smooth)
    for k,colour in enumerate(colours):
        kit.cur.m[start+k*n:start+(k+1)*n] = [colour]*n


def _lid(rim, ribs, colour):
    # The rolled ends meet a single fluted top. There is no flat face
    # underneath the flutes. Their highlights run out into both ends.
    for i in (3,9):
        kit.cur.add([rim[k%12] for k in range(i,i+6)], [tuple(range(6))], colour)
    a,b,z = rim[2]
    vertices, faces = [], []
    for j in range(3*ribs+1):
        t = j/(3*ribs)
        y = (2*t-1)*b
        dz = .008 if j%3 else 0
        offset = .022*sin(t*2*pi) if ribs in (4,5) else 0
        for x,h in ((-a,0),(-a+.036+offset,dz),(a-.036+offset,dz),(a,0)):
            vertices.append((x,y,z+h))
        if j:
            for i in range(4*j-4,4*j-1):
                faces.append((i,i+1,i+5,i+4))
    start = len(kit.cur.f)
    kit.cur.add(vertices, faces, colour, len(faces))
    if not colour.startswith('metal:'):
        # The shallow valleys in matte plastic collect a little less light.
        shade = ''.join(f'{round(v*.93):02X}' for v in bytes.fromhex(colour))
        for i in range(start+6,start+len(faces),9):
            kit.cur.m[i:i+3] = [shade]*3


def _pocket(x, a, b, z, rise, colour):
    # A padded front with a zipped gusset, piping and folded metal pull.
    def outline(inset, h):
        return [(x+sx*(a-inset-dx),sy*(b-inset-dy),z+h)
                for sx,sy in ((1,1),(-1,1),(-1,-1),(1,-1))
                for dx,dy in (((0,.030),(.030,0)) if sx==sy else ((.030,0),(0,.030)))]
    _loft([outline(0,-.002),outline(.001,.011),outline(.004,.018),
           outline(.009,rise-.007),outline(.028,rise)],
          (colour,_RUBBER,_TRIM,colour),top=True)
    u = x+a-.022
    box((u,b-.066,z+rise-.005),(.037,.011,.011),_SATIN,-.35)


def _casters(a, b, h, strap):
    # Low runners carry the back of the shell between the casters. Both
    # lower tyres are tangent to the same contact plane at z=0.
    runs = ((-a+.065,.120),(.172,a-.065)) if strap else ((-a+.065,a-.065),)
    for s in (-1,1):
        for left,right in runs:
            box(((left+right)/2,s*(b-.065),.0025),(right-left,.024,.005),_TRIM,
                caps=(False,False))
        for z in (.026,h-.033):
            u,v = -a-.036, s*(b-.049)
            box((u+.018,v,z+.003),(.044,.014,.032),_TRIM)
            tube((u,v-s*.006,z),(u,v-s*.021,z),.026,_RUBBER,8)
            tube((u,v+s*.006,z),(u,v+s*.021,z),.026,_RUBBER,8,caps=(True,False))
            # Bevel the outside tyre into its hub using a common rim.
            rings = [(u+r*cos(j*pi/4),v+s*d,z-r*s*sin(j*pi/4))
                     for r,d in ((.026,.021),(.012,.022)) for j in range(8)]
            kit.cur.add(rings,[(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)]
                        +[tuple(range(8,16))],_RUBBER)
            kit.cur.m[-1] = _SATIN


def _grip(a, b, z, side):
    # A bent rectangular section returns into the wall at either end.
    def ring(t, depth):
        return [(t,-b-r,h) if side else (a+r,t,h)
                for r,h in ((depth-.007,z-.014),(depth-.007,z+.014),
                            (depth+.007,z+.014),(depth+.007,z-.014))]
    rings = [ring(t,d) for t,d in ((-.085,-.013),(-.069,.020),(-.055,.025),
                                   (.055,.025),(.069,.020),(.085,-.013))]
    _loft(rings, (_TRIM,_RUBBER,_RUBBER,_RUBBER,_TRIM))


def _strap(b, h, colour):
    # The continuous belt clears the ribs, the folded side grip and the
    # runners. The buckle is on the exposed face.
    x = .146
    path = [(-b+.023,.003),(-b+.012,.006),(-b-.003,.026),
            (-b-.003,h-.019),(-b+.007,h+.002),(-b+.032,h+.0088),
            (b-.032,h+.0088),(b-.007,h+.002),(b+.003,h-.019),
            (b+.003,.026),(b-.012,.006),(b-.023,.003)]
    for (y,z),(v,w) in zip(path,path[1:]+path[:1]):
        quad((x-.024,y,z),(x+.024,y,z),(x+.024,v,w),(x-.024,v,w),colour)
    box((x,-.035,h+.016),(.057,.079,.015),_RUBBER)
    box((x,-.028,h+.024),(.038,.044,.004),_TRIM,caps=(False,True))


def _tag(a, z, offset):
    # A paper loop around the short handle trails down the end. A few
    # irregular ink bars survive at arm's length without a texture page.
    path = [(.031,-.025),(.014,-.019),(.011,.005),(.014,.0145),
            (.032,.0145),(.039,.012),(.039,-.014),(.031,-.025),
            (.015,-.049),(.013,-.100)]
    def strip(p,q,w,mat):
        x,h = p
        u,k = q
        quad((a+x,offset+w,z+h),(a+x,offset-w,z+h),
             (a+u,offset-w,z+k),(a+u,offset+w,z+k),mat)
    for p,q in zip(path,path[1:]):
        strip(p,q,.024,'F0EEE5')
    def ink(t):
        return .0155-.002*(t-.049)/.051,-t
    for t,w in ((.052,.002),(.057,.004),(.065,.002),(.070,.003),(.079,.006)):
        strip(ink(t),ink(t+w),.017,_TRIM)


def _case(style):
    a,b,h,colour,ribs,strap = _STYLES[style]
    mid = h*(.50 if ribs else .74)
    curve = .044 if ribs else .057
    layers = ((.020,.004),(0,.032),(0,mid-.015),
              (.004,mid-.010),(.004,mid+.010),(0,mid+.015),
              (0,h-.024),(.005,h-.008),(.020,h))
    rings = [_rim(a,b,curve,inset,z) for inset,z in layers]
    seam = _SATIN if style==2 else _RUBBER
    _loft(rings,(colour,colour,_TRIM,seam,_TRIM,colour,colour,colour),
          bottom=True,top=not ribs)
    if ribs:
        _lid(rings[-1],ribs,colour)
        box((-.151,-b-.003,mid),(.073,.017,.040),_TRIM)
        for x in (-.161,-.141):
            v = -b-.012
            quad((x-.006,v,mid-.015),(x+.006,v,mid-.015),
                 (x+.006,v,mid+.008),(x-.006,v,mid+.008),_SATIN)
    else:
        _pocket(-.27*a,.60*a,b-.039,h,.042,colour)
        _pocket(.61*a,.23*a,b-.045,h,.032,colour)
        box((.60*a,.03,h+.034),(.030,.079,.005),'956F4C',caps=(False,True))
    _casters(a,b,h,strap)
    _grip(a,b,h*.54,False)
    _grip(a,b,h*.34,True)
    box((a+.004,0,.057),(.017,.169,.031),_TRIM)
    if strap:
        _strap(b,h,strap)
    _tag(a,h*.54,.021 if style%2 else -.019)


def place(x, y, base, variant, *, angle=0, slope=0):
    """Place one bag at a world-space belt point. Angle in radians along
    the long axis. In that frame the belt rises by slope per metre of +Y.
    Reuse angle and slope on straight runs to share mesh data.
    """
    style = variant % len(_STYLES)
    name = f'reclaim.bag.{style}_{round((angle%(2*pi))*1e9)}_{round(slope*1e9)}'
    if name not in kit._meshes:
        previous = kit.cur
        try:
            kit.prototype(name)
            _case(style)
            c,s = cos(angle),sin(angle)
            # Rotate the rigid object about the long axis first. Alternating
            # ends point upstream without reversing the crossfall.
            d = (-1 if style%2 else 1)
            k = 1/hypot(1,slope)
            def transform(u,v,w):
                u = d*(u+.012)
                v = d*(v+.011)
                q = (v-w*slope)*k
                return c*u-s*q,s*u+c*q,(w+v*slope)*k
            kit.cur.v[:] = [transform(*p) for p in kit.cur.v]
        finally:
            kit.cur = previous
    kit.duplicate(name,(x,y,base),58)
