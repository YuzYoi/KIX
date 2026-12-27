"""Metric fittings used only on the JR – Aeroplaza transfer, in station axes.

The roof and glass datum come from the existing station. Side clearances and
door hardware are photo fits. Upper floor tile edges and the bus boarding
kerb are modelled at the same elevation as the corresponding walk surfaces.
"""
from math import cos, hypot, pi, sin, sqrt
from random import Random

import kit
from kit import beam, block, box, quad, sign, tri, tube
from station import F, G
from terminal import F1

BRIDGE = -205.60
FRONT = -215.30
ARCH = -224.40
# The inner and outer pairs both descend towards the south (+X). This is
# the position of each upper comb. Lower combs are RUN metres farther south.
RUN = (F-F1)*sqrt(3)
INSIDE, INNER_Y = 25.60, -220.70
TOP = 71.85
BOTTOM = TOP+RUN
ROAD = G+.10
KERB = 95.40
AL = 'metal:B9BABA'
SATIN = 'metal:909191'
STEEL = 'metal:62696D'
SEAL = '2E3133'
SKIN = 'D6D5CD'
PLASTER = 'wall:E7E2D9'
GLASS = 'glass:B4D0CF'
STONE = 'floor:D6CFC1'
GREY = 'floor:B5B4AF'
PAVE = 'floor:ABA9A0'
NAVY = '192552'
WARM = 'light:FFF1D9'
WHITE = 'light:FFF9F1'
XP, XM, YP, YM = (1,0), (-1,0), (0,1), (0,-1)


def part(a,b,c,d,z,h,mat,*,caps=(True,True)):
    box(((a+c)/2,(b+d)/2,z+h/2),(c-a,d-b,h),mat,caps=caps)


def slab(a,b,c,d,z,mat,depth=.58):
    # One finished top, no hidden coplanar second skin.
    part(a,b,c,d,z-depth,depth,SKIN,caps=(True,False))
    quad((a,b,z),(c,b,z),(c,d,z),(a,d,z),mat)


def post(x,y,z,rise,radius,mat=SATIN,n=10):
    tube((x,y,z),(x,y,z+rise),radius,mat,n,caps=(False,False))


def downlight(x,y,soffit,r=.092,light=WARM):
    tube((x,y,soffit-.021),(x,y,soffit+.002),r+.017,SATIN,10,caps=(True,False))
    tube((x,y,soffit-.026),(x,y,soffit-.020),r,light,10,caps=(True,False))


def wall(a,b,c,d,z,h,mat=PLASTER):
    part(a,b,c,d,z,h,mat,caps=(False,False))
    block(a,b,c,d,z)


def panel(a,b,c,d,z,h,mat):
    """Vertical single pane. Frame posts can overlap its ends without caps."""
    quad((a,b,z),(c,d,z),(c,d,z+h),(a,b,z+h),mat)


def rail(a,b,c,d,z,*,height=1.02,base=.07,spacing=1.6,glass=False):
    """The physical end posts and the collision rail share their endpoints."""
    length=hypot(c-a,d-b)
    count=max(1,round(length/spacing))
    block(min(a,c)-.044,min(b,d)-.044,max(a,c)+.044,max(b,d)+.044,z)
    for i in range(count+1):
        post(a+(c-a)*i/count,b+(d-b)*i/count,z+base,height-base,.032,SATIN,8)
    tube((a,b,z+height),(c,d,z+height),.037,AL,8)
    tube((a,b,z+height*.51),(c,d,z+height*.51),.022,SATIN,6)
    if glass:
        panel(a,b,c,d,z+.105,height-.14,GLASS)
        beam((a,b,z+.061),(c,d,z+.061),.085,.122,AL)


def slide(x,y,z,norm,opening=1.96,leaf=1.035,head=2.31,*,decals=None):
    """One open sliding doorway. Stacked glazed leaves have real jamb depth.

    The normal points towards the entering passenger. Viewed from outside
    the left leaf takes the first decal. Lock the aluminium sill to z.
    """
    nx,ny=norm
    def at(u,t,h):
        return (x-ny*u+nx*t,y+nx*u+ny*t,z+h)
    def trim(u,t,h,w,depth,rise,mat):
        box(at(u,t,h),(w,depth,rise) if nx==0 else (depth,w,rise),mat)
    end=opening*.5+leaf
    trim(0,0,.003,2*end,.19,.006,AL)
    trim(0,0,head+.125,2*end,.226,.25,STEEL)
    for f in (-1,1):
        trim(0,.126*f,head+.034,.248,.031,.057,SEAL)
        trim(0,.145*f,head+.031,.16,.01,.021,'485452')
    for s in (-1,1):
        a,b=s*opening*.5,s*end
        u=(a+b)*.5
        trim(u,0,.094,leaf,.128,.188,SATIN)
        trim(u,0,head-.055,leaf,.134,.11,AL)
        trim(a,0,head/2,.075,.142,head,AL)
        trim(a-.041*s,0,head/2,.013,.126,head,SEAL)
        trim(b,0,head/2,.081,.16,head,AL)
        trim(u,-.037,head/2,.034,.065,head-.06,STEEL)
        # Fixed leaf + retracted leaf are a single optical interface.
        quad(at(a,.021,.175),at(b,.021,.175),at(b,.021,head-.054),
             at(a,.021,head-.054),GLASS)
        if decals:
            sign(at(u,.079,1.375),leaf*.89,leaf*.89/2.615,norm,decals[s>0])
        else:
            for f in (-1,1):
                trim(u,.032*f,1.168,leaf-.081,.008,.038,'C0C7C2')
                trim(u,.032*f,1.12,leaf-.081,.008,.012,'9CABA9')
        p,q=at(a-.052*s,.09,0),at(b+.044*s,-.09,0)
        block(min(p[0],q[0]),min(p[1],q[1]),max(p[0],q[0]),max(p[1],q[1]),z)


def arc_face(cx,cy,z,radius,a,b,h,key,segments=12):
    """A curved diffuser with continuous U along the arc (viewed outside)."""
    def p(t,k):
        return (cx+radius*cos(t),cy+radius*sin(t),z+k*h)
    for j in range(segments):
        u,v=j/segments,(j+1)/segments
        s,t=a+(b-a)*u,a+(b-a)*v
        kit.cur.uv[len(kit.cur.f)]=[(u,0),(v,0),(v,1),(u,1)]
        quad(p(s,0),p(t,0),p(t,1),p(s,1),'sign:'+key)


def cornice(cx,cy,z,r,a,b,h,d,mat,n=16):
    """Annular beam, including the two reveals. No centre disc over the aisle."""
    def p(i,u,k):
        t=a+(b-a)*i/n
        return (cx+u*cos(t),cy+u*sin(t),z+k)
    for j in range(n):
        for (u,k),(v,l) in (((r,0),(r,h)),((r,h),(r-d,h)),
                             ((r-d,h),(r-d,0)),((r-d,0),(r,0))):
            quad(p(j,u,k),p(j+1,u,k),p(j+1,v,l),p(j,v,l),mat)
    for j in (0,n):
        pts=[p(j,r,0),p(j,r,h),p(j,r-d,h),p(j,r-d,0)]
        quad(*(pts if j==n else pts[::-1]),mat)


def guide(a,b,c,d,z):
    assert (a==c) != (b==d)
    l=hypot(c-a,d-b)
    for offset in (0,-.111,-.037,.037,.111):
        width=.306 if not offset else .023
        p=((a+c)*.5+(offset if a==c else 0),(b+d)*.5+(offset if b==d else 0),
           z+(.006 if not offset else .013))
        box(p,((width,l) if a==c else (l,width))+(.01 if not offset else .005,),
            'DFB446' if not offset else 'F6CD5B',caps=(False,True))


def warning(x,y,z):
    box((x,y,z+.006),(.575,.575,.012),'DEB147',caps=(False,True))
    for i in range(-3,4):
        for j in range(-3,4):
            a,b=x+i*.075,y+j*.075
            quad((a-.017,b,z+.016),(a,b-.017,z+.016),
                 (a+.017,b,z+.016),(a,b+.017,z+.016),'F3D068')


def foliage(x,y,z,w,d,h,seed,leaves=54):
    """Small arcing leaves for the troughs and the queue planter."""
    rng=Random(seed)
    for j in range(leaves):
        t=rng.random()*2*pi
        u,v=cos(t),sin(t)
        a,b=x+rng.uniform(-.39,.39)*w,y+rng.uniform(-.39,.39)*d
        length=rng.uniform(.18,.41)
        half=rng.uniform(.033,.081)
        lift=rng.uniform(.34,1)*h
        root=(a,b,z-.01)
        tip=(a+u*length,b+v*length,z+lift*.74)
        m=(a+u*length*.45,b+v*length*.45,z+lift)
        left=(m[0]-half*v,m[1]+half*u,m[2]-.026)
        right=(m[0]+half*v,m[1]-half*u,m[2]-.026)
        tint=rng.choice(('leaf:51713C','leaf:6C8447','leaf:3B5937','leaf:788D52'))
        for p,q in ((root,right),(right,tip),(tip,left),(left,root)):
            tri(p,q,m,tint)
