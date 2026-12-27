"""Common T2 building sections and signs. All heights above the hall slab.

Estimates from the 2017 check-in and landside photo set 09, 10, 21–23
https://travel.watch.impress.co.jp/docs/news/1039976.html and the 2026
domestic entrance and lounge, photographs 02–04 and 20–34
https://travel.watch.impress.co.jp/docs/news/2097942.html . Door A shows
two glazed leaves, low kick rails, a letter, a backlit bilingual legend,
grey cladding, a pipe hung from every other curbside beam and tactile paving.
Pitch and sections here are visual fits. All glass is single-interface.
"""
from math import ceil
import kit
import t2_lettering
from kit import box, block, quad, duplicate, prototype, walk, tube

F = -18.60
G = -18.85
SILVER='metal:BDC5C8'
STEEL='metal:929CA1'
FRAME='metal:D6DAD9'
EDGE='metal:535D64'
WHITE='wall:E1E1DB'
GLASS='glass:B6D3DD'
BLUE='153A70'
AMBER='D2AA47'
LAMP='light:F7F9F5'
TILE='floor:E1DED8'
STONE='floor:B0AEA6'
CARPET='floor:85888A'
E=(1,0)
W=(-1,0)
N=(0,-1)
S=(0,1)


def batch(key, far=145):
    kit.batch('t2.'+key,far)


def instance(key, xyz, far, build, *args):
    """Define a prototype on demand, without stealing the caller's batch."""
    name='t2.'+key
    old=kit.cur
    if name not in kit._meshes:
        prototype(name)
        build(*args)
    duplicate(name,xyz,far)
    kit.cur=old


def b(x,y,z,w,d,h,mat):
    box((x,y,F+z),(w,d,h),mat,caps=(abs(z-h*.5)>.0001,True))


def top(x1,y1,x2,y2,z,mat):
    """One finished surface. Adjacent finishes share an edge, never a face."""
    assert x2>x1 and y2>y1
    quad((x1,y1,F+z),(x2,y1,F+z),(x2,y2,F+z),(x1,y2,F+z),mat)


def floor(x1,y1,x2,y2,mat=TILE,public=True):
    top(x1,y1,x2,y2,0,mat)
    if public:walk(x1,y1,x2,y2,F)


def obstacle(x,y,w,d,z=F):
    block(x-w*.5,y-d*.5,x+w*.5,y+d*.5,z)


def fixed(x,y,w,d,h,mat,level=F):
    box((x,y,level+h/2),(w,d,h),mat,caps=(False,True))
    obstacle(x,y,w,d,level)


def line(axis,at,lo,hi,z0,z1,thick,mat,solid=False):
    """An axis-aligned wall at fixed X or Y. Openings are literal gaps."""
    if hi-lo<.0001:return
    c=(lo+hi)*.5
    x,y,w,d=(at,c,thick,hi-lo) if axis=='x' else (c,at,hi-lo,thick)
    b(x,y,(z0+z1)*.5,w,d,z1-z0,mat)
    if solid:obstacle(x,y,w,d)


def wall(axis,at,lo,hi,height,doors=(),mat=WHITE,*,thick=.19,trim=True,sill=0):
    """(centre, width, clear height) holes with a pressed aluminium edge."""
    end=lo
    for c,w,h in (*sorted(doors),(hi,0,0)):
        a,t=c-w*.5,c+w*.5
        assert a>=end-.001 and t<=hi+.001,(axis,at,lo,hi,doors)
        if a-end>.001:
            line(axis,at,end,a,sill,height,thick,mat,sill<2.)
            if trim:
                # A short folded return so the toe plate covers the wall end.
                line(axis,at,end-.004,a+.004,sill+.008,sill+.124,thick+.026,STEEL)
        if w:
            if height>h:line(axis,at,a,t,h,height,thick,mat)
            for j in (-1,1):
                u=c+j*(w*.5+.025)
                line(axis,at,u-.027,u+.027,sill,h+.026,thick+.024,SILVER)
            line(axis,at,a,t,h-.012,h+.039,thick+.024,SILVER)
        end=t


def glazing(axis,at,lo,hi,z0,z1,span=1.7,*,solid=True,tint=GLASS,trim=.062):
    if hi-lo<.01:return
    n=max(1,round((hi-lo)/span))
    def p(u,h):
        return (at,u,F+h) if axis=='x' else (u,at,F+h)
    # A single continuous pane, with the gaskets physically over the seams.
    quad(p(lo,z0),p(hi,z0),p(hi,z1),p(lo,z1),tint)
    for i in range(n+1):
        u=lo+trim*.5+(hi-lo-trim)*i/n
        line(axis,at,u-trim*.5,u+trim*.5,z0+.066,z1-.066,trim*1.31,SILVER)
    for z in (z0,z1-.066):
        line(axis,at,lo,hi,z,z+.066,trim*1.55,FRAME)
    if solid:
        if axis=='x':obstacle(at,(lo+hi)*.5,trim*1.55,hi-lo)
        else:obstacle((lo+hi)*.5,at,hi-lo,trim*1.55)


def face(x,y,z,width,height,normal,key,*,back=None,depth=.072,trim=.014):
    """Centre of a panel, normal towards reader, surface type in the key."""
    kit.lightbox((x,y,F+z),width,height,normal,'t2_'+key,
                 't2_'+back if back else None,depth=depth,trim=trim)


def hanging(x,y,z,width,height,normal,key,ceiling,back=None):
    face(x,y,z,width,height,normal,key,back=back)
    a,c=normal
    low=z+.5*height
    for s in (-1,1):
        b(x-c*.37*width*s,y+a*.37*width*s,(ceiling+low)*.5,
          .022,.022,ceiling-low,STEEL)


def port(axis,at,c,normal,letter,span,clear,upper):
    """Open automatic doors, two fixed sidelights and a transom."""
    a,d=normal
    assert (axis=='x')==bool(a)
    def pt(u,p,h):
        return (at+p*a,c+u,F+h) if a else (c+u,at+p*d,F+h)
    # The dark upper band is a housing, never the public collision plane.
    glazing(axis,at,c-span*.5,c+span*.5,2.46,upper,1.56,solid=False)
    for s in (-1,1):
        l,r=sorted((c+clear*.5*s,c+span*.5*s))
        glazing(axis,at,l,r,.008,2.46,1.56)
        if letter:t2_lettering.door(pt(s*(clear*.5+.81),0,1.38),normal,letter)
        # Rail ends return to the slab, with one stub under each corner.
        u0,u1=s*(clear*.5+.14),s*(span*.5-.23)
        if abs(u1-u0)>.56:
            tube(pt(u0,.24,.123),pt(u1,.24,.123),.039,SILVER,8)
            for u,dt in ((u0,-s*.10),(u1,s*.10)):
                tube(pt(u,.24,.123),pt(u+dt,.24,.029),.038,SILVER,8)
                box(pt(u+dt,.24,.014),(.106,.106,.028),EDGE,caps=(False,True))
            if a:obstacle(at+a*.24,(l+r)/2,.084,r-l-.08)
            else:obstacle((l+r)/2,at+d*.24,r-l-.08,.084)
    label='domestic' if letter in ('A','B','') else 'international' if letter in 'CD' else 'arrival'
    w=4.05 if label=='domestic' else 6.004
    if label!='domestic':
        # Continuous deep-blue fascia above the glazed leaves at D, see the
        # July 2026 photographs. Keep both legends outside the mullions.
        outer=at+(a or d)*.141
        line(axis,outer,c-span/2,c+span/2,2.52,3.436,.18,'1A3162')
        line(axis,outer+(a or d)*.091,c-span/2+.034,c+span/2-.034,2.564,2.602,.011,LAMP)
        kit.sign(pt(0,.237,2.996),w,.658,normal,'t2_lit_'+label)
    else:
        face(*pt(0,.115,2.973)[:2],2.973,w,.65,normal,'lit_'+label,depth=.123)
    face(*pt(0,-.116,2.973)[:2],2.973,4.052,.628,(-a,-d),'panel_exit',depth=.123)
    line(axis,at,c-span*.5,c+span*.5,2.376,2.475,.275,FRAME)
    # A low textile entrance mat, separated from the jambs and the way strip.
    low,high=sorted((at-(a or d)*.29,at-(a or d)*2.05))
    if a:top(low,c-clear*.46,high,c+clear*.46,.003,'595B60')
    else:top(c-clear*.46,low,c+clear*.46,high,.003,'595B60')


def facade(axis,at,lo,hi,normal,portals,height,windows=()):
    """Boarded panels above a glazed portal. Dimension values in metres."""
    s=normal[0] or normal[1]
    holes=[(c,w,3.67) for c,letter,w,clear in portals]
    holes.extend((c,w,3.67) for c,w in windows)
    wall(axis,at,lo,hi,height,holes,'wall:C0C6C8',thick=.238)
    outer=at+s*.124
    # Recessed shadow joints. None cross a walkable opening.
    for z in (.83,1.67,2.51,3.35,4.19,5.03,5.87,6.71,7.55,8.39,9.23,10.07,10.91):
        if z>height-.06:continue
        start=lo
        for c,w,h in (*sorted(holes),(hi,0,0)):
            if z<h:
                line(axis,outer,start,c-w/2,z,z+.012,.01,'858E94')
                start=c+w/2
        line(axis,outer,start,hi,z,z+.012,.01,'858E94')
    for c,letter,w,clear in portals:
        port(axis,at,c,normal,letter,w,clear,3.67)
    for c,w in windows:
        glazing(axis,at,c-w*.5,c+w*.5,.008,3.67,1.56)
        line(axis,at,c-w*.5,c+w*.5,2.405,2.48,.137,FRAME)
