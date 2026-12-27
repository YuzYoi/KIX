"""Repeated physical parts for the public T1 2F food court, in metres.

+X is south, +Y is airside. Heights here are relative to the finished
public floor. Faces are specified by their outward normals. The same
counter joinery is used on the straight run and its perpendicular return.
"""
from math import atan2
import kit
from terminal import F2

INK = '211F20'
IRON = 'metal:363333'
STEEL = 'metal:B0B4B3'
BRONZE = 'metal:A27A53'
OAK = 'wall:CEA371'
MAPLE = 'wall:DBB987'
EDGE = 'B68855'
WALNUT = '6A4933'
CREAM = 'F4EDDE'
MILK = 'wall:ECE0CA'
WARM = 'light:FFF0CF'
WHITE = 'light:FFFAE7'
GLASS = 'glass:BDD2D6'
FRONT = (0,-1)
BACK = (0,1)
LEFT = (-1,0)
RIGHT = (1,0)


def batch(key, far=68):
    kit.batch('food.'+key,far)


def repeat(name, positions, make, far):
    """Translation-only prototypes. Their physical stops are authored in situ."""
    if not positions:
        return
    key = 'food.'+name
    kit.prototype(key)
    make()
    for x,y,*off in positions:
        kit.duplicate(key,(x,y,off[0] if off else 0),far)


def bar(x,y,z,w,d,h,mat,angle=0,*,caps=None):
    """Horizontal placement by centre, vertical by underside."""
    kit.box((x,y,F2+z+h/2),(w,d,h),mat,angle,caps=caps or (z>0,True))


def rect(a,b,c,d,z,h,mat,*,caps=None):
    bar((a+c)/2,(b+d)/2,z,c-a,d-b,h,mat,caps=caps)


def stop(a,b,c,d):
    kit.block(a,b,c,d,F2)


def post(x,y,z,h,r,mat,n=8,*,caps=None):
    kit.tube((x,y,F2+z),(x,y,F2+z+h),r,mat,n,
             caps=caps or (z>0,True))


def rail(a,b,w,h,mat):
    x,y,z = a
    u,v,t = b
    kit.beam((x,y,F2+z),(u,v,F2+t),w,h,mat)


def surface(a,b,c,d,z,mat,down=False):
    assert a<c and b<d
    points=((a,b,F2+z),(c,b,F2+z),(c,d,F2+z),(a,d,F2+z))
    kit.quad(*(points[::-1] if down else points),mat)


def graphic(x,y,z,w,h,n,key):
    kit.sign((x,y,F2+z),w,h,n,'food_'+key)


def housing(x,y,z,w,h,n,key,back=None,depth=.094):
    kit.lightbox((x,y,F2+z),w,h,n,'food_'+key,
                 ('food_'+back) if back else None,depth=depth,trim=.012)


def dot(x,y,top,r=.058,colour=WARM):
    post(x,y,top-.024,.024,r+.012,IRON,10,caps=(True,False))
    post(x,y,top-.029,.005,r,colour,10,caps=(True,False))


class Front:
    """Local +u moves to the observer's right, +v out into the public aisle."""
    def __init__(self,x,y,n=FRONT):
        self.x,self.y,self.n = x,y,n
        self.a,self.b=n
        self.angle=atan2(self.a,-self.b)

    def pos(self,u,v):
        return (self.x-self.b*u+self.a*v,self.y+self.a*u+self.b*v)

    def bar(self,u,v,z,w,d,h,mat,*,caps=None):
        bar(*self.pos(u,v),z,w,d,h,mat,self.angle,caps=caps)

    def post(self,u,v,z,h,r,mat,n=8):
        post(*self.pos(u,v),z,h,r,mat,n)

    def face(self,u,v,z,w,h,key):
        graphic(*self.pos(u,v),z,w,h,self.n,key)

    def panel(self,u,v,z,w,h,key,depth=.073):
        housing(*self.pos(u,v),z,w,h,self.n,key,depth=depth)

    def stop(self,u,v,w,d):
        x,y=self.pos(u-w/2,v-d/2)
        a,b=self.pos(u+w/2,v+d/2)
        stop(min(x,a),min(y,b),max(a,x),max(b,y))
