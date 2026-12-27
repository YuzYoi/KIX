"""Shared fit-out for T1's 3F public gallery, in metres at the foot datum.

Source for the four-language blades, returns, stainless kick plates, leaf
hardware and white acoustic lining: https://invest.kenchiqoo.net/?p=2601
(IMG_8016, IMG_8017, IMG_8018 and IMG_8020, Aug 2025).
The facade lives in the missing half-bays of arcade.F3_RUNS. Open leaves
show the building in use. These are estimated clearances, not a survey.
"""
from math import ceil, cos, pi, sin
import kit
from kit import batch, block, box, duplicate, lightbox, quad, sign, tube, walk
from terminal import F3_PUBLIC as Z, FLOOR, PINK, slab

FRONT, INNER, REAR = 3.78, 3.95, 10.05
H = 2.89
FACING = (0, -1)
STEEL = 'metal:ADB4B2'
SATIN = 'metal:C8CBC7'
CHARCOAL = 'metal:464946'
REVEAL = 'metal:858782'
BASE = 'metal:ACADA5'
PLASTER = 'wall:DFDCD5'
LINER = 'wall:D7D6D0'
OAK = 'wall:BE9C78'
PAPER = 'wall:EFEDE7'
BLACK = '222227'
LENS = 'light:FFF8E9'
STRIP = 'light:FFF7EC'
# Carpet or resilient flooring overlaps the existing tile bed only at the
# entrance. One continuous finish, raised 12 mm and returned at the sill.
OVERLAY = .012


def part(x1, y1, x2, y2, z, h, col, *, caps=(False, True)):
    box(((x1+x2)*.5, (y1+y2)*.5, z+h*.5), (x2-x1, y2-y1, h), col, caps=caps)


def wall(x1, y1, x2, y2, col=PLASTER, height=H, z=Z):
    part(x1, y1, x2, y2, z, height, col, caps=(False, height<H))
    block(x1, y1, x2, y2, z)


def fixture(name, x, y, z, make, *args, quarter=0, far=37):
    """One prototype per quarter-turn, no Blender objects for the individual parts."""
    q = quarter % 4
    key = 'service.'+name+('.'+str(q) if q else '')
    if key not in kit._meshes:
        previous = kit.cur
        kit.prototype(key)
        make(*args)
        if q:
            a, b = (0, 1, 0, -1)[q], (1, 0, -1, 0)[q]
            # q=1 rotates the local +X into world +Y.
            kit.cur.v = [(u*b-v*a, v*b+u*a, w) for u,v,w in kit.cur.v]
        kit.cur = previous
    duplicate(key, (x, y, z), far)


def rounded(x, y, z, w, d, h, r, col, bevel=.008, n=3):
    """Upholstery / solid surface with a rounded plan and rolled top edge."""
    radius = min(w*.49, d*.49, r)
    e = min(bevel, radius*.6, h*.36)
    points, faces = [], []
    for rise, cut in ((0, e), (e, 0), (h-e, 0), (h, e)):
        for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for k in range(n+1):
                a = (i+k/n)*pi/2
                points.append((x+sx*(w*.5-radius)+(radius-cut)*cos(a),
                               y+sy*(d*.5-radius)+(radius-cut)*sin(a), z+rise))
    m = 4*(n+1)
    for j in range(3):
        for i in range(m):
            a, b = m*j+i, m*j+(i+1)%m
            faces.append((a,b,b+m,a+m))
    faces.extend([tuple(reversed(range(m))),tuple(range(m*3,m*4))])
    kit.cur.add(points, faces, col, m*3)


def downlight(x, y, top):
    tube((x,y,top-.018),(x,y,top+.001),.098,REVEAL,12,caps=(True,False))
    tube((x,y,top-.023),(x,y,top-.018),.078,LENS,12,caps=(True,False))


def fitting(x, y, top, length=1.23, width=.16):
    box((x,y,top-.009),(length+.052,width+.044,.018),SATIN,caps=(True,False))
    box((x,y,top-.021),(length,width,.006),STRIP,caps=(True,False))


def diffuser(x, y, top):
    """Stepped square return with a recessed dark grille."""
    box((x,y,top-.012),(.491,.491,.024),PAPER,caps=(True,False))
    for i,w in enumerate((.443,.388,.339,.279,.224,.159,.105)):
        box((x,y,top-.026-.004*i),(w,w,.004),REVEAL if i%2==0 else LINER,
            caps=(True,False))


def roof(x1, y1, x2, y2, top=Z+H):
    # Soffit perimeter is enclosed by a wall or a full-height well sleeve.
    # One downward sheet avoids a second lit return on those same edges.
    quad((x1,y1,top),(x1,y2,top),(x2,y2,top),(x2,y1,top),'roof:E1DFD8')


def floor_skin(name, x1, y1, x2, y2, color):
    # The original Canyon slab ends at Y=5. Face only the exposed surface,
    # including a real lip at the front. Walls cover the other three edges.
    batch('service.floor.'+name, 94)
    h = Z+OVERLAY
    quad((x1,y1,h),(x2,y1,h),(x2,y2,h),(x1,y2,h),'floor:'+color)
    quad((x1,y1-.003,Z),(x2,y1-.003,Z),(x2,y1,h),(x1,y1,h),STEEL)


def shell(name, a, b, back=REAR, *, ceiling=True):
    """Bounded interior with no walk surface through the rear partition."""
    batch('service.shell.'+name, 115)
    slab(a,5,b,back+.12,Z,.78,PINK,FLOOR)
    walk(a,3.60,b,back,Z)
    if ceiling:
        # Front 3.94 m is owned by arcade.ceiling3().
        roof(a,3.94,b,back+.12)
    # Include the 17–19 mm skirting projection in the foot boundary.
    for l,r in ((a,a+.12),(b-.12,b)):
        part(l,INNER,r,back,Z,H,PLASTER,caps=(False,False))
    part(a,back,b,back+.12,Z,H,PLASTER,caps=(False,False))
    block(a,INNER,a+.137,back,Z)
    block(b-.137,INNER,b,back,Z)
    block(a,back-.019,b,back+.12,Z)
    part(a+.12,back-.019,b-.12,back,Z,.102,BASE)
    for x in (a+.12,b-.137):
        part(x,INNER,x+.017,back-.019,Z,.102,BASE)


def fascia(a, b, openings, col=LINER):
    """Frame occupied bays, never closing across a clear door or its walk."""
    def solid(l, r):
        if r-l < .001:
            return
        part(l,FRONT,r,INNER,Z,H,col,caps=(False,False))
        block(l,FRONT-.037,r,INNER+.016,Z)
        part(l,FRONT-.029,r,FRONT,Z+.019,.203,BASE)
        part(l,FRONT-.037,r,FRONT,Z,.019,CHARCOAL)
        # The return moulding stops just before each door reveal and
        # runs to the inside face of the two perpendicular end walls.
        part(l+(.137 if l==a else .004),INNER,r-(.137 if r==b else .004),
             INNER+.016,Z,.096,BASE)
        count = ceil((r-l)/1.84)
        for j in range(1,count):
            x = l+(r-l)*j/count
            box((x,FRONT-.0015,Z+1.55),(.005,.003,2.652),'999A95')
    start = a
    for x,w in openings:
        l,r = x-w*.5,x+w*.5
        assert start < l and r < b
        solid(start,l)
        part(l,FRONT,r,INNER,Z+2.33,H-2.33,col,caps=(True,False))
        part(l,FRONT-.021,r,INNER+.012,Z+2.256,.074,SATIN,caps=(True,False))
        for u in (l,r-.046):
            wall(u,FRONT-.021,u+.046,INNER+.012,SATIN,height=2.256)
        # A sill, not a visual-only gap in the collision wall.
        part(l+.046,FRONT-.052,r-.046,INNER+.018,Z,.015,STEEL)
        start = r
    solid(start,b)


def label(x, name, *, side=1, number=0):
    """Photo-backed 3F wall panel and projecting marker. Reuse existing art."""
    if number:
        face = 'arc_panel_wait'+(str(number) if number>1 else '')
        blade = 'arc_lit_room'+str(number)
        width = .433
    elif name == 'smoke':
        face,blade,width = 'arc_panel_smoking','arc_lit_smoking',.50
    else:
        face,blade,width = 'service_panel_'+name,'service_lit_'+name,.57
    middle = x+side*(width*.5+.008)
    box((middle,FRONT-.014,Z+1.549),(width,.028,2.644),BLACK)
    sign((middle,FRONT-.030,Z+1.61),width-.022,(width-.022)*1.10,FACING,face)
    p = middle+side*(width*.5-.044)
    w,h = (.394,.301) if number else (.336,.32)
    lightbox((p,FRONT-.025-w*.5,Z+H-h*.5-.032),w,h,(1,0),blade,blade,depth=.073,trim=.015)
    block(middle-width*.5,FRONT-.032,middle+width*.5,FRONT,Z)


def hatch(x):
    # Flush maintenance door visible between Rooms 2 and 3.
    box((x,FRONT-.008,Z+1.33),(1.055,.016,2.655),REVEAL)
    box((x,FRONT-.020,Z+1.33),(1.039,.008,2.638),LINER)
    box((x+.431,FRONT-.030,Z+1.079),(.037,.012,.116),STEEL)
    box((x+.431,FRONT-.038,Z+1.079),(.019,.006,.091),CHARCOAL)
    block(x+.4215,FRONT-.041,x+.4405,FRONT,Z)


def swung_leaf(x, y, width, side, col='wall:EAE9E3', *, handle=True, notice=None):
    """One inward-folded leaf, with its hardware in the solid footprint."""
    end = y+width
    wall(x-.026,y,x+.026,end,col,height=2.226)
    block(x-.031,y-.016,x+.031,y+.046,Z)
    for h in (.265,1.132,2.032):
        tube((x,y+.015,Z+h),(x,y+.015,Z+h+.119),.031,SATIN,10)
    if handle:
        at = end-.089
        for s in (-1,1):
            tube((x+s*.026,at,Z+.978),(x+s*.045,at,Z+.978),.035,STEEL,12)
            tube((x+s*.045,at,Z+.978),(x+s*.105,at,Z+.978),.014,REVEAL,8)
            tube((x+s*.105,at+.006,Z+.978),(x+s*.105,at-.117,Z+.978),.014,STEEL,8)
        block(x-.119,at-.131,x+.119,at+.035,Z)
    if notice:
        sign((x+side*.029,end-.298,Z+1.453),.197,.277,(side,0),notice)
        l,r = sorted((x+side*.026,x+side*.029))
        block(l,end-.3965,r,end-.1995,Z)
