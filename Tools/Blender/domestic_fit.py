"""Shared T1 domestic fit-out details in metres, +X south, +Y apron.

The 14.4 m frame is from terminal.B. The interior fit, finish colours and
joint sections are estimates from the photographs cited in domestic.py.
Each deck has a single walking surface. Subdivisions never add an overlay
to the deck and well edges terminate at the actual inclined structure.
"""
from math import ceil, cos, pi, sin
import kit
from kit import batch, block, box, duplicate, lightbox, quad, sign, tube, walk
from terminal import F1, F2

SILVER = 'metal:B7BEC0'
TRIM = 'metal:858C8D'
STEEL = 'metal:D3D6D5'
FRAME = 'metal:484E53'
SEAL = '252932'
WALL = 'wall:DBDAD5'
OAK = 'wall:B88559'
BRASS = 'metal:B68E60'
WHITE = 'EBEAE5'
GLASS = 'glass:A8CBD1'
WARM = 'light:FFF4E2'
COOL = 'light:FFF7EA'
TILE = 'C7C3BD'
# Matched clear openings at the shared Tasty Street interface (food_shell).
STREET_PORTALS = ((33.985,39.429),(76.800,83.080))


def repeat(name, centers, draw, far):
    if not centers:
        return
    name = 'dom.' + name
    origin = centers[0]
    batch(name, far)
    draw(*origin)
    for p in centers[1:]:
        duplicate(name, kit.sub(p, origin), far)


def plane(l, b, r, t, z, mat, down=False):
    assert l < r and b < t, (l, b, r, t)
    pts = ((l,b,z),(r,b,z),(r,t,z),(l,t,z))
    quad(*(pts[::-1] if down else pts), mat)


def floor(l,b,r,t,colour=TILE,z=F2):
    plane(l,b,r,t,z,'floor:'+colour)
    plane(l,b,r,t,z-.68,'roof:8E9497',True)
    walk(l,b,r,t,z)


def paving(x,y,z,n,m):
    """Mixed stone field in front of the two green handrail ramps."""
    colours=('B8B4AF','D7CFBF','CECAC2','A9A5A0','D5C4A0','C3BDB2',
             'A09E9C','D6D4C9','AEB0AD','736555','645951','E5DBCD')
    for j in range(m):
        for i in range(n):
            a,b=x+i*.6,y+j*.6
            k=(107*i+61*j+7*i*j+53*i**2+j*j*13)%293
            tone=colours[k%len(colours)]
            if k%7 in (1,4):
                plane(a,b,a+.6,b+.3,z,'floor:'+tone)
                plane(a,b+.3,a+.6,b+.6,z,'floor:'+colours[(k//7+5)%len(colours)])
            else:
                plane(a,b,a+.6,b+.6,z,'floor:'+tone)


def ceiling(l,b,r,t,h=4.8,colour='E9E8E4',z=F2,depth=.163):
    # A dark edge at changes of height also conceals the service void.
    box(((l+r)/2,(b+t)/2,z+h+depth/2),(r-l,t-b,depth),'roof:'+colour)


def wall(a,b,c,d,h=4.8,mat=WALL,z=F2,w=.16,base=True,*,end_gap=0.):
    """Keep the full joint in the footprint even if the facing stops short."""
    assert (a == c) != (b == d)
    x,y = (a+c)/2,(b+d)/2
    sx,sy = abs(c-a),abs(d-b)
    width,depth = sx or w,sy or w
    assert 0 <= end_gap < sx+sy
    fraction = end_gap/(sx+sy)
    u,v = x-(c-a)*fraction/2,y-(d-b)*fraction/2
    dx,dy = sx*fraction,sy*fraction
    box((u,v,z+h/2),(width-dx,depth-dy,h),mat,caps=(False,False))
    if base:
        width += 0 if sx else .018
        depth += 0 if sy else .018
        # Stop the trim 3 mm short of each return. Leaving both solids
        # at full length puts the metal ends on the painted end caps.
        box((u,v,z+.069),(width-dx-.006 if sx else width,
                          depth-dy-.006 if sy else depth,.138),TRIM,caps=(False,True))
    block(x-width/2,y-depth/2,x+width/2,y+depth/2,z)


def edge(a,b,c,d,z=F2):
    """Vertical spandrel only on a visible edge, never between adjacent slabs."""
    quad((a,b,z-.68),(c,d,z-.68),(c,d,z),(a,b,z),'metal:909A9F')


def pin(x,y,h,z=F2,r=.081,light=COOL):
    # A single downward luminous face. The metal ring sits behind it.
    tube((x,y,z+h-.031),(x,y,z+h),r+.016,FRAME,10,caps=(True,False))
    tube((x,y,z+h-.035),(x,y,z+h-.031),r,light,10,caps=(True,False))


def line_light(x,y,w,d,h,z=F2,light=COOL):
    box((x,y,z+h-.036),(w,d,.072),TRIM,caps=(True,False))
    box((x,y,z+h-.083),(w-.026,d-.026,.022),light,caps=(True,False))


def suspended(x,y,normal,key,back=None,w=3.20,h=.56,level=3.06,top=4.8,z=F2):
    """Double-sided KIX black channel with an inset diffuser and stems."""
    assert level-h/2 > 2.35 and level+h/2 < top
    lightbox((x,y,z+level),w,h,normal,'dom_way_'+key,
             'dom_way_'+back if back else None,.118,.013)
    a,b = normal
    for dx in (-w*.354,w*.354):
        u,v = x-b*dx,y+a*dx
        tube((u,v,z+level+h/2),(u,v,z+top),.015,TRIM,6,caps=(False,False))
        box((u,v,z+top-.019),(.08,.08,.038),SILVER,caps=(True,False))


def window(a,c,y,h=4.8,z=F2,sill=.18,max_w=2.4):
    """South annexe strip, inside facing +Y, no duplicate glazed layers."""
    n = max(1,round((c-a)/max_w))
    dx = (c-a)/n
    top = h-.35
    box(((a+c)/2,y,z+sill/2),(c-a,.18,sill),FRAME,caps=(False,True))
    box(((a+c)/2,y,z+top+.175),(c-a,.184,.35),TRIM)
    box(((a+c)/2,y,z+top-.315),(c-a-.04,.104,.047),FRAME)
    for i in range(n):
        x = a+i*dx
        a0,a1=x+.076,x+dx-(.068 if i==n-1 else 0.)
        quad((a1,y,z+sill),(a0,y,z+sill),(a0,y,z+top),(a1,y,z+top),GLASS)
        box((x+.038,y,z+(top+sill)/2),(.076,.18,top-sill),FRAME,caps=(False,False))
    box((c-.034,y,z+(top+sill)/2),(.068,.18,top-sill),FRAME,caps=(False,False))
    block(a,y-.092,c,y+.092,z)


def pedestal(x,y,z,r,h,mat,n=12):
    tube((x,y,z),(x,y,z+h),r,mat,n,caps=(False,True))


def shutter(x,y,w,h=2.63,z=F2):
    # Closed access in a service wall, facing the windows (-Y).
    box((x,y,z+h*.5),(w-.214,.071,h),'metal:969C9C',caps=(False,True))
    for side in (-1,1):
        box((x+side*(w/2-.053),y-.043,z+h/2),(.107,.088,h),FRAME)
    for n in range(1,20):
        a=z+n*h/20
        quad((x-w/2+.108,y-.038,a),(x+w/2-.108,y-.038,a),
             (x+w/2-.108,y-.038,a+.011),(x-w/2+.108,y-.038,a+.011),'60676B')
    box((x,y-.054,z+.038),(w-.22,.042,.076),FRAME,caps=(False,True))
    block(x-w/2,y-.087,x+w/2,y+.036,z)
