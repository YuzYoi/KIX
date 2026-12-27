"""Metric datums for the two airside satellite lounges. +Y towards apron A.

Door centres are referenced to existing gate sight lines and to the elevators,
not to an assumed mirror plane through the check-in hall. In particular the
north lift is a through lift in this fit. See card.py for evidence and limits.
"""
from dataclasses import dataclass
from math import ceil
import kit
from kit import beam, box, block, quad, tube, walk

F2, F3 = -11.70, -4.80
LAND, WINDOW = 100.25, 109.85
CEILING, SILL, REVEAL = 2.45, 2.18, 108.80
DEPTH = .44
N_LENGTH = (318.0+6.80*4.00)/9.60
STEEL = 'metal:AFB7B8'
SATIN = 'metal:D4D7D2'
CHROME = 'metal:939D9F'
DARK = 'metal:484C50'
BLACK = '28282B'
WHITE = 'wall:DFDFD8'
CREAM = 'wall:EAE7DD'
GLASS = 'glass:C2DDE2'
GRIP = 'metal:278356'
LAMP = 'light:FFF5E4'


@dataclass(frozen=True)
class Side:
    key: str
    name: str
    direction: int
    door: float
    length: float
    notch: float
    cut: float
    gate: tuple   # clear opening, counted from the shared landside datum
    head: float   # X where the upper stair blends into the lobby
    stair_y: float
    shaft: tuple  # left, front, right, far face

    @property
    def span(self):
        return tuple(sorted((self.door, self.door+self.direction*self.length)))

    @property
    def entrance(self):
        return tuple(LAND+y for y in self.gate)

    @property
    def porch(self):
        return tuple(sorted((self.door,self.head)))


# 3F shell extents are exterior faces. The inset at the remote end of
# each lounge is real, though its depth and the structural offsets are fitted.
NORTH = Side('n','North',-1,-110.,N_LENGTH,6.80,4.00,(1.68,3.62),
             -105.30,101.60,(-105.30,105.25,-98.95,107.48))
SOUTH = Side('s','South',1,131.80,46.08,17.28,3.60,(4.58,6.56),
             124.10,105.70,(125.76,107.23,130.58,109.45))
SIDES = (NORTH,SOUTH)


def panel(a,b,c,d,z0,z1,mat,*,caps=(True,True)):
    """A panel between two measured faces, in absolute world coordinates."""
    box(((a+c)*.5,(b+d)*.5,(z0+z1)*.5),(c-a,d-b,z1-z0),mat,caps=caps)


def stop(x,y,u,v,z):
    block(min(x,u),min(y,v),max(x,u),max(y,v),z)


def patch(a,b,c,d,z,mat):
    assert a<c and b<d
    quad((a,b,z),(c,b,z),(c,d,z),(a,d,z),mat)


def deck(a,b,c,d,z=F3,finish=None,depth=DEPTH):
    """Solid bottom with open upper cap. A single finish carries the walker."""
    panel(a,b,c,d,z-depth,z,'wall:CFD1CD',caps=(True,False))
    if finish:
        patch(a,b,c,d,z,finish)
    walk(a,b,c,d,z)


def screen(a,b,z,h=1.67,*,hand=0,step=1.5,post_a=True,post_b=True):
    """Thin glass guard with metal glazing shoes. Hand is left (+1) or right
    (-1) of the directed line looking from above, zero for a plain windscreen.
    The physical grip, including its end treatment, is part of the keep-out.
    """
    x,y=a
    u,v=b
    length=abs(u-x)+abs(v-y)
    assert x==u or y==v
    dx,dy=(u-x)/length,(v-y)/length
    count=max(1,ceil(length/step))
    def p(t,k,off=0):
        return x+t*dx-dy*off,y+t*dy+dx*off,z+k
    beam(p(0,.044),p(length,.044),.080,.088,SATIN)
    for i in range(count):
        l,r=i*length/count+.006,(i+1)*length/count-.006
        quad(p(l,.078),p(r,.078),p(r,h),p(l,h),GLASS)
    for i in range(count+1):
        if (i==0 and not post_a) or (i==count and not post_b):
            continue
        t=i*length/count
        beam(p(t,.004),p(t,h-.118),.056,.071,STEEL)
        box(p(t,.019),(.119,.118,.038),CHROME,caps=(False,True))
        for side in (-1,1):
            box(p(t,.762,.034*side),(.023*abs(dy)+.043*abs(dx),
                .023*abs(dx)+.043*abs(dy),1.23),SATIN)
        if hand:
            tube(p(t,.93,.035*hand),p(t,.93,.098*hand),.013,CHROME,7)
    if hand:
        tube(p(0,.93,.104*hand),p(length,.93,.104*hand),.025,CHROME,9)
    r=.061
    ex,ey=-dy*hand*.070,dx*hand*.070
    block(min(x,u)-r+min(0,ex),min(y,v)-r+min(0,ey),
          max(x,u)+r+max(0,ex),max(y,v)+r+max(0,ey),z)
