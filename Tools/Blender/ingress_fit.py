"""Construction details shared by the 3F international arrival rooms.

KIX, metric coordinates. Finishes, reveals and fixture sizes are visual
estimates, from the opening views at https://www.aviationwire.jp/archives/318504
and the airport's gallery https://locally.matcha-jp.com/en/27026 . The rough
slab and the finish have separate upper surfaces only in recessed shop bays.
"""
from math import ceil, hypot, cos, sin, pi
import kit
from kit import prototype, duplicate, block, walk, box, quad, tube, lightbox

F1, F2, F3 = -18.6, -11.7, -4.8
SIDES = (-1, 1)
OAK = 'D0A16D'
ASH = 'DDB789'
SEAM = '805E45'
SILVER = 'metal:AAB0B0'
METAL = 'metal:7E858A'
TRIM = 'metal:43474D'
PEARL = 'metal:E5E5E1'
PLASTER = 'wall:E4E1DB'
CLOUD = 'wall:EDEAE2'
GLASS = 'glass:B4D6DA'
GREEN = 'metal:287962'
LIGHT = 'light:FFF7E9'
WHITE = 'light:FFF7EB'
OCHRE = 'EABA2E'


def segment(x0, y0, x1, y1, z0, z1, mat):
    """An oriented vertical sheet. Normal points right walking along the edge."""
    quad((x0,y0,z0), (x1,y1,z0), (x1,y1,z1), (x0,y0,z1), mat)


def panel(x0, y0, x1, y1, z0, z1, mat, caps=(False,False)):
    box(((x0+x1)*.5,(y0+y1)*.5,(z0+z1)*.5),
        (x1-x0,y1-y0,z1-z0),mat,caps=caps)


def patch(x0, y0, x1, y1, z, mat):
    quad((x0,y0,z), (x1,y0,z), (x1,y1,z), (x0,y1,z), mat)


def deck(x0, y0, x1, y1, z=F3, bed=.478, recess=False, material=None):
    """Square cut porcelain with a staggered stone tonal variation.

    The field is continuous across batches. Exposed corners and returns use
    the slab edge only. There is no underlying second finish or grout overlay.
    """
    assert x1>x0 and y1>y0
    walk(x0,y0,x1,y1,z)
    h=z-.046 if recess else z
    panel(x0,y0,x1,y1,z-bed,h,'wall:C2C4BF',(True,False))
    if recess:
        return
    if material:
        patch(x0,y0,x1,y1,z,material)
        return
    stone=('AAA7A1','ABA9A2','B0AEA6','A8A69D','B0ACA5','AFACA6','A6A59D')
    pale=('CBC7BE','D1CDC2','D2CEBF','CBC6BB','CECBBE','D3CFC5','CCC7BD')
    # Match the 1.2 m physical grout grid in Shaders/Terminal.metal.
    # Light cross-bands below the eave are visible in 0267 and 0369.
    size=1.20
    for i in range(int(x0//size)-1,ceil(x1/size)):
        a,b=max(x0,i*size),min(x1,(i+1)*size)
        if b-a<1e-6: continue
        for j in range(int(y0//size)-1,ceil(y1/size)):
            c,d=max(y0,j*size),min(y1,(j+1)*size)
            if d-c<1e-6: continue
            k = ((i*3547 + j*5573) ^ (i*8123-j*3787) ^ (j*i*751)) % len(stone)
            light_band = 54<abs((a+b)/2)<115.2 and (j in (61,65,66) or
                        (j in range(56,79) and i%12 in (5,6)))
            patch(a,c,b,d,z,'floor:'+(pale if light_band else stone)[k])


def ceiling(x0,y0,x1,y1,z,mat=CLOUD):
    quad((x0,y0,z),(x0,y1,z),(x1,y1,z),(x1,y0,z),mat)


def dots(key, points):
    """Duplicated black reveals around short, warm circular downlights."""
    name='ingress.ceiling.'+key
    prototype(name)
    tube((0,0,-.023),(0,0,0),.093,TRIM,12,caps=(False,False))
    for j in range(12):
        a,b=j*pi/6,(j+1)*pi/6
        def p(r,t):return (r*cos(t),r*sin(t),-.023)
        quad(p(.093,b),p(.093,a),p(.076,a),p(.076,b),SILVER)
    tube((0,0,-.018),(0,0,0),.076,LIGHT,12,caps=(True,False))
    for v in points:
        duplicate(name,v,83)


def slot(x0,y0,x1,y1,z,mat=WHITE,width=.11):
    """Edged, recessed-looking linear lighting just below the room soffit."""
    dx,dy=x1-x0,y1-y0
    assert (dx==0)!=(dy==0) and min(dx,dy)>=0
    u,v=(x0+x1)*.5,(y0+y1)*.5
    box((u,v,z-.022),(dx or width+.03,dy or width+.03,.044),TRIM,caps=(True,False))
    box((u,v,z-.049),(dx-.057 if dx else width,
                       dy-.057 if dy else width,.010),mat,caps=(True,False))


def board(x,y,z,w,h,n,key,top=None,back=None,depth=.136):
    """Suspension rods touch both the overhead structure and the box casing."""
    lightbox((x,y,z),w,h,n,'ingress_'+key,'ingress_'+back if back else None,depth)
    if top is None: return
    for s in SIDES:
        a,b=x-n[1]*w*.367*s,y+n[0]*w*.367*s
        end=top(b) if callable(top) else top
        if end-z-h/2>.005:
            tube((a,b,z+h/2),(a,b,end),.021,TRIM,6,caps=(False,False))


def oak(x0,y0,x1,y1,z0,z1,pitch=2.7,wide=False):
    """A veneer plane + reveals on its exposed side. Order as for segment()."""
    dx,dy=x1-x0,y1-y0
    length=hypot(dx,dy)
    vx,vy=dx/length,dy/length
    count=max(1,round(length/pitch))
    def pt(i,t=0):
        return (x0+i*vx+t*vy,y0+i*vy-t*vx)
    for j in range(count):
        a,b=j*length/count,(j+1)*length/count
        segment(*pt(a),*pt(b),z0,z1, (ASH,'D7AD7B','DAB27F','D8B17E')[j%4])
        if not j: continue
        if wide:
            for i in range(-2,3):
                x,y=pt(a+i*.094,.01)
                box((x,y,(z0+z1)*.5),(.038 if vx else .024,.038 if vy else .024,z1-z0),
                    SEAM if i%2 else 'B7885C',caps=(False,False))
        else:
            segment(*pt(a-.005,.004),*pt(a+.005,.004),z0,z1,SEAM)
    segment(*pt(0,.008),*pt(length,.008),z0,z0+.134,SILVER)


def fins(x0,y0,x1,y1,z0,z1,pitch=.124,depth=.081,width=.046):
    """Separated vertical oak vanes. End grain is hidden by folded metal trim."""
    length=hypot(x1-x0,y1-y0)
    n=max(2,round(length/pitch))
    along_x=y0==y1
    for i in range(n):
        t=(i+.5)/n
        box((x0+(x1-x0)*t,y0+(y1-y0)*t,(z0+z1)*.5),
            (width if along_x else depth,depth if along_x else width,z1-z0),
            (OAK,'C78C55','CB945E','CE9A61')[i%4],caps=(False,False))


def bollard(x,y,z=F3):
    tube((x,y,z),(x,y,z+.05),.127,METAL,10,caps=(False,True))
    tube((x,y,z+.05),(x,y,z+.98),.071,SILVER,12,caps=(False,True))
    tube((x,y,z+.50),(x,y,z+.82),.074,PLASTER,10,caps=(False,False))
    for h in (.47,.82):
        tube((x,y,z+h),(x,y,z+h+.03),.08,TRIM,10)
    tube((x,y,z+.98),(x,y,z+1.012),.064,PEARL,12,caps=(False,True))
    block(x-.093,y-.093,x+.093,y+.093,z)


def decal(x,y,z,w,d,n,key,*,mirror=False):
    """Top face. n points along the reader's direction of travel on the floor."""
    vx,vy=n
    i=len(kit.cur.f)
    kit.cur.uv[i]=[(1,0),(0,0),(0,1),(1,1)] if mirror else [(0,0),(1,0),(1,1),(0,1)]
    quad(*[(x+vy*u+vx*v,y-vx*u+vy*v,z)
           for u,v in ((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))],
         'sign:ingress_'+key)
