"""Recesses in the two principal ceiling fields of KIX Lounge Kansai.

Designer installation views:
https://www.nomurakougei.co.jp/en/achievements/page/kansai-international-airport-kix-lounge-kansai/
The fabricator identifies the two materials and their sheet gauges:
https://digitalpr.jp/pdf.php?r=111931#page=1
North is 0.5 mm rippled anodised aluminium. South is 1.5 mm expanded,
baked-finish aluminium with a copper tone. Thin sheets are drawn on their
exposed face. Rib pitch, fold angles and recess depth are fitted estimates.
"""
from math import pi,cos,sin
from random import Random
import kit
from kit import batch, quad, beam, tube
from lounge_parts import (Z, GILT, BRONZE, COVE, WHITE, LAMP, part, lamp, flat,
                          arc_box, instance)

CX,CY=-21.90,70.85
BACK=-6.88
NORTH=(CX-6.47,CY-6.42,BACK,CY+6.42)
SOUTH=(12.78,55.12,29.41,73.99)
RIM='metal:CEB584'
SLOT='metal:54493D'
AMBER='metal:B99763'
DARK='34302B'
PAPER='paper:FFEDBA'


def _returns(rect,z,mat):
    l,b,r,t=rect
    for a,c in (((l,b),(l,t)),((l,t),(r,t)),((r,t),(r,b)),((r,b),(l,b))):
        quad((*a,Z+3.12),(*c,Z+3.12),(*c,Z+z),(*a,Z+z),mat)


def _pressed(i,w,d):
    # Each pattern has a watertight border on a 1 m module. Light catches
    # a very small, smoothly interpolated change of facet inclination.
    rng=Random(614+i)
    n=8
    v=[]
    for j in range(n+1):
        for k in range(n+1):
            u=k/n
            t=j/n
            dz=0.
            if 0<j<n and 0<k<n:
                u+=rng.uniform(-.026,.026)
                t+=rng.uniform(-.026,.026)
                dz=rng.uniform(-.014,.014)
            v.append((u*(w-.009),t*(d-.009),Z+3.502+dz))
    faces=[]
    for j in range(n):
        for k in range(n):
            z=j*(n+1)+k
            faces.append((z,z+n+1,z+n+2,z+1))
    # Apply a split boundary normal at the pressed edge. Neutral/warm
    # alloy reflectance varies slightly across the stamped relief.
    kit.cur.add(v,faces,('metal:B7A789','metal:CBBCA5','metal:B3A891',
                          'metal:B7B5A7','metal:CDC2A6')[i],len(faces))
    for idx in range(len(faces)):
        if rng.random()<.13:
            kit.cur.m[idx]=rng.choice(('metal:C9BBA5','metal:938C80','metal:C0AA8B'))


def _mirror():
    w=(BACK-CX+4.50)/19
    d=7.48/8
    for k in range(19):
        for j in range(8):
            i=(k*7+j*2+k*j)%5
            x=CX-4.5+k*w
            y=CY-3.74+j*d
            instance('north.stamped.'+str(i),x,y,0.,lambda:_pressed(i,w,d),69)
    # Dark joints are visible even at grazing angles under the canopy.
    # Cross-rails stop just above the long channels to leave a clean edge.
    for j in range(1,8):
        part(BACK-9.5*w,CY+(j-4)*d-.0045,3.482,19*w,.021,.039,
             '302D2B',top=False)
    for j in range(1,19):
        part(BACK-j*w-.0045,CY,3.484,.019,7.48,.037,'302D2B',top=False)


def _rims():
    x,y=CX,CY
    h=2.601
    length=BACK-x
    batch('lounge.north.cove',82)
    def rim(r0,r1,z,b,m,n=42):
        arc_box(x,y,z,r0,r1,pi/2,3*pi/2,b,m,n,top=False,ends=False)
        for s in (-1,1):
            part(x+.5*length,y+s*(r0+r1)*.5,z,length,r1-r0,b,m,top=False)
    # Eight channels with narrow satin brass reveals between the shadows.
    rim(4.543,6.216,h+.079,.078,DARK)
    for j in range(8):
        r=4.668+.192*j
        rim(r,r+.043,h,.080,'metal:AA8662')
        rim(r-.007,r+.051,h-.006,.008,RIM)
    rim(4.527,4.656,h-.004,.094,AMBER)
    rim(6.086,6.217,h-.004,.148,RIM)
    rim(6.108,6.212,h+.144,.028,PAPER)
    rim(4.555,4.604,h+.091,.059,PAPER)
    rim(5.972,6.051,h+.159,.409,'wall:C7B796')
    # Soft ivory vertical scallops at the outside of the dropped ring.
    for i in range(94):
        a=pi/2+(i+.5)*pi/94
        part(x+6.062*cos(a),y+6.062*sin(a),h+.166,.041,.046,3.127-h-.166,
             'metal:D4C8AD',a,top=False)
    for s in (-1,1):
        for i in range(81):
            part(x+(i+.5)*length/81,y+s*6.063,h+.166,.031,.035,
                 3.127-h-.166,'metal:CFBE9C',top=False)
    # Usable internal height rises through the comb to the hammered panels.
    # Each blade folds back over the inner edge of the upper light reveal.
    def blade(xa,ya,xb,yb):
        beam((xa,ya,Z+h+.128),(xa,ya,Z+3.12),.034,.063,AMBER)
        beam((xa,ya,Z+3.112),(xb,yb,Z+3.505),.033,.064,RIM)
    for s in (-1,1):
        for i in range(73):
            a=x+(i+.5)*length/73
            blade(a,y+s*4.596,a,y+s*3.59)
        part(x+length*.5,y+s*4.67,h+.142,length,.042,.64,'292522',top=False)
    for i in range(69):
        a=pi/2+(i+.5)*pi/69
        blade(x+4.596*cos(a),y+4.596*sin(a),x+3.59*cos(a),y+3.59*sin(a))
    for i in range(44):
        u=CY+(i-21.5)*.207
        part(BACK-.027,u,h+.067,.048,.038,.824,RIM,top=False)
    part(BACK-.062,CY,h+.089,.081,9.12,.035,PAPER)
    batch('lounge.lights.north.ring',72)
    for i in range(15):
        a=pi/2+(i+.5)*pi/15
        lamp(x+5.325*cos(a),y+5.325*sin(a),h+.011,.048,seat=h+.082)
    for s in (-1,1):
        part(x+length*.5,y+s*4.633,h+.166,length,.022,.041,COVE)
        for i in range(13):
            lamp(x+(i+.5)*length/13,y+s*5.325,h+.011,.052,seat=h+.082)
        for i in range(8):
            lamp(BACK-1.35-2.06*i,y+s*2.978,3.458,.062,seat=3.54)


def north():
    batch('lounge.north.upper',112)
    l,b,r,t=NORTH
    flat(l,b,r,t,3.581,'262320',up=False)
    _returns(NORTH,3.581,WHITE)
    # Gypsum outside the D profile. No plaster remains across the mirror.
    r0=6.012
    flat(l,b,r,CY-r0,3.12,WHITE,up=False)
    flat(l,CY+r0,r,t,3.12,WHITE,up=False)
    for i in range(50):
        a=pi*(.5+i/50)
        c=pi*(.5+(i+1)/50)
        x0,y0=CX+r0*cos(a),CY+r0*sin(a)
        x1,y1=CX+r0*cos(c),CY+r0*sin(c)
        quad((l,y0,Z+3.12),(x0,y0,Z+3.12),(x1,y1,Z+3.12),(l,y1,Z+3.12),WHITE)
    _mirror()
    _rims()


# The long centre fold runs parallel to the cross-terminal aisle. The
# recess begins above the built-in work bay and ends over the green seats.
RIDGE=(SOUTH[1]+SOUTH[3])*.5
COPPER='metal:805038'
SOOT='metal:3D2B25'


def _pitch(y):
    return 3.49-abs(y-RIDGE)*.091


def _sheet(u,v,a,b,z,m):
    # Isolate the gradient break at the ridge. Top and bottom have the
    # same slope so there is real depth even where the face is perforated.
    quad((u,a,Z+_pitch(a)+z),(u,b,Z+_pitch(b)+z),
         (v,b,Z+_pitch(b)+z),(v,a,Z+_pitch(a)+z),m)


def _cassette(size,i):
    # Both long edges of a strip turn up in front of the dark service
    # space. The material's analytic holes remain filtered at a distance.
    for q in (-1,1):
        tip=SOUTH[1 if q<0 else 3]-RIDGE
        for j in range(6):
            a=RIDGE+tip*j/6
            b=RIDGE+tip*(j+1)/6
            lo,hi=min(a,b),max(a,b)
            c=('956444','9B6743','90604A','9A6948')[(i+j//3)%4]
            _sheet(-size,size,lo+.004,hi-.004,.0,'glass:mesh:'+c)
            # Linen-coloured acoustic baffle several centimetres behind
            # the mesh. No solid coplanar duplicate of the perforated face.
            _sheet(-size,size,lo,hi,.072,'metal:9D6D4C')
            y=b if q<0 else a
            part(0,y,_pitch(y)+.001,2*size,.012,.081,SOOT)
        for t in (-1,1):
            start=(t*size,RIDGE,Z+_pitch(RIDGE)+.027)
            end=(t*size,RIDGE+tip,Z+_pitch(RIDGE+tip)+.027)
            beam(start,end,.024,.081,COPPER)


def south():
    """Pitched expanded-metal ceiling, copper returns and slot-mounted lamps."""
    l,b,r,t=SOUTH
    n=16
    pitch=(r-l)/n
    batch('lounge.south.plenum',105)
    flat(l,b,r,t,3.624,'2C2321',up=False)
    _returns(SOUTH,3.624,'wall:A2917D')
    for y in (b,t):
        part((l+r)*.5,y,_pitch(y)-.024,r-l,.036,.083,COPPER)
        part((l+r)*.5,y,_pitch(y)+.059,r-l,.051,3.131-_pitch(y)-.059,
             'wall:AD9982',top=False)
    # Capped ridge and recessed triangular cheeks meet the adjacent flat
    # ceiling. The diagonal truss closes the opening wherever the folded
    # surface slopes below the field ceiling, without an exposed plenum.
    part((l+r)*.5,RIDGE,3.478,r-l,.043,.034,COPPER)
    for x in (l,r):
        for y in (b,t):
            beam((x,y,Z+_pitch(y)),(x,RIDGE,Z+_pitch(RIDGE)),.055,.067,COPPER)
            edge=RIDGE+(1 if y>RIDGE else -1)*(3.49-3.12)/.091
            kit.tri((x,y,Z+_pitch(y)),(x,y,Z+3.12),(x,edge,Z+3.12),'wall:ACA18E')
    for i in range(n):
        x=l+(i+.5)*pitch
        instance('south.fold.'+str(i%4),x,0,0,lambda:_cassette((pitch-.134)*.5,i),89)
        # Cross-bearers pick up the mesh sheet through the dark slot.
        for j in range(6):
            u=RIDGE+(j-2.5)*(t-b)/6
            part(x,u,_pitch(u)+.073,pitch,.09,.055,SOOT)
    batch('lounge.lights.south.recess',81)
    for j in range(n-1):
        x=l+(j+1)*pitch
        for y in (b,t):
            beam((x,RIDGE,Z+3.553),(x,y,Z+_pitch(y)+.063),.045,.044,SOOT)
        offsets=(-7.154,-2.681,2.733,7.081) if j%2==0 else (-4.941,.013,4.90)
        for offset in offsets:
            y=RIDGE+offset
            lamp(x,y,_pitch(y)-.021,.042,seat=_pitch(y)+.077)
