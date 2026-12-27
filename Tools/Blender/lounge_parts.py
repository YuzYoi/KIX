"""Shared fittings for the T1 international lounges. All heights relative to 3F."""
from math import pi, sin, cos
from contextlib import contextmanager
import kit
from kit import batch, box, quad, tube, block, sign, duplicate

Z = -4.80
F2 = -11.70
WHITE = 'wall:E6E1D8'
PLASTER = 'wall:DAD1C1'
STONE = 'wall:CFBFA8'
GILT = 'metal:B99B67'
BRONZE = 'metal:876A51'
STEEL = 'metal:B4B4AE'
BLACK = '2B2728'
WOOD = 'AA7852'
DARK = '4D3C34'
LAMP = 'light:FFF1D8'
COVE = 'light:FFE4B0'


def part(x, y, h, w, d, t, mat, a=0., *, bottom=None, top=True):
    box((x,y,Z+h+t*.5),(w,d,t),mat,a,caps=(h!=0 if bottom is None else bottom,top))


def panel(l, b, r, t, mat=PLASTER, *, h=3.62, base=0., solid=True, caps=(False,False)):
    """A floor-to-ceiling panel, or a cabinet with independently visible caps."""
    box(((l+r)*.5,(b+t)*.5,Z+base+h*.5),(r-l,t-b,h),mat,caps=caps)
    if solid:
        block(l,b,r,t,Z)


def barrier(x, y, w, d, z=Z):
    block(x-w*.5,y-d*.5,x+w*.5,y+d*.5,z)


def flat(x0, y0, x1, y1, h, mat, *, up=True):
    assert x0<x1 and y0<y1
    p=[(x0,y0,Z+h),(x1,y0,Z+h),(x1,y1,Z+h),(x0,y1,Z+h)]
    quad(*(p if up else p[::-1]),mat)


def cyl(x, y, h, r, t, mat, n=12, *, bottom=None, top=True):
    tube((x,y,Z+h),(x,y,Z+h+t),r,mat,n,caps=(h!=0 if bottom is None else bottom,top))


def lamp(x, y, h, r=.071, *, seat=None):
    """Down-facing aperture. Housing is recessed into the gypsum ceiling."""
    cyl(x,y,h-.021,r+.016,.025 if seat is None else seat-h+.022,'metal:746A5D',8,top=False)
    points=[(x+r*cos(i*pi/4),y-r*sin(i*pi/4),Z+h-.025) for i in range(8)]
    kit.cur.add(points,[tuple(range(8))],LAMP)


def plate(x, y, h, w, d, n, key, frame=BRONZE, depth=.027):
    """Front datum at (x,y). A separate folded backing is set behind the art."""
    a,b=n
    u,v=(d,w) if a else (w,d)
    box((x-a*depth*.5,y-b*depth*.5,Z+h),((depth if a else u),
        (v if a else depth),d),frame)
    sign((x+.003*a,y+.003*b,Z+h),w-.012,d-.012,n,key)


def film(points, key, uv=((0,0),(1,0),(1,1),(0,1))):
    kit.cur.uv[len(kit.cur.f)]=list(uv)
    quad(*points,'sign:'+key)


def badge(x,y,h,n,index,w=.252):
    """Door pictograms shared between the two lounges, on dark trim."""
    from retail import art
    a,b=n
    part(x-.009*a,y-.009*b,h-w*.375-.005,
         .018 if a else w+.01,w+.01 if a else .018,w*.75+.01,BRONZE)
    art(x+.003*a,y+.003*b,Z+h,w,w*.75,'lounge_panel_prem_rooms',
        index,5,2,n,inset=(.014,.018))
    barrier(x-.007*a,y-.007*b,.023 if a else w+.01,w+.01 if a else .023)


@contextmanager
def drawing():
    """Restore the parent batch after instancing a fitting or building a subassembly."""
    previous=kit.cur
    try:
        yield
    finally:
        kit.cur=previous


def instance(name, x, y, h, make, far=48.):
    """Prototype in local XY, 3F-relative Z. Collision is added at every placement."""
    name='lounge.'+name
    if name not in kit._meshes:
        with drawing():
            kit.prototype(name)
            make()
    duplicate(name,(x,y,h),far)


def disk_block(x, y, r, n=4):
    """Circumscribed horizontal strips limit invisible corners on round seating."""
    for i in range(n):
        a,b=r*i/n,r*(i+1)/n
        w=(r*r-a*a)**.5
        if i==0:
            block(x-w,y-b,x+w,y+b,Z)
        else:
            block(x-w,y+a,x+w,y+b,Z)
            block(x-w,y-b,x+w,y-a,Z)


def arc_box(x,y,h,r0,r1,a,b,height,mat,n=18,*,bottom=True,top=True,ends=True):
    """Arc with flush joints at the cut planes and smooth cylindrical faces."""
    pts=[]
    for i in range(n+1):
        t=a+(b-a)*i/n
        pts.extend((x+r*cos(t),y+r*sin(t),Z+u) for r,u in (
            (r0,h),(r1,h),(r1,h+height),(r0,h+height)))
    fs=[(i+1,i+5,i+6,i+2) for i in range(0,4*n,4)]
    fs.extend((i+4,i,i+3,i+7) for i in range(0,4*n,4))
    if top:fs.extend((i+3,i+2,i+6,i+7) for i in range(0,4*n,4))
    if bottom:fs.extend((i+4,i+5,i+1,i) for i in range(0,4*n,4))
    if ends:fs.extend(((0,1,2,3),(4*n+3,4*n+2,4*n+1,4*n)))
    kit.cur.add(pts,fs,mat,2*n)


def polygon_block(points, step=.103):
    """Tight conservative strips for oblique faces on an axis-aligned world.

    The outer boundary follows the solid, including its actual wall thickness.
    Clip each pair of x limits against the original edges before taking y
    extrema. Avoid blocking the empty corner of an enclosing rectangle.
    """
    l=min(x for x,y in points)
    r=max(x for x,y in points)
    count=max(1,int((r-l)/step+.99999))
    edges=list(zip(points,points[1:]+points[:1]))
    for j in range(count):
        a=l+j*(r-l)/count
        b=l+(j+1)*(r-l)/count
        ys=[y for x,y in points if a<=x<=b]
        for (x,y),(u,v) in edges:
            for t in (a,b):
                if min(x,u)<t<max(x,u):
                    ys.append(y+(v-y)*(t-x)/(u-x))
        if ys:block(a,min(ys),b,max(ys),Z)
