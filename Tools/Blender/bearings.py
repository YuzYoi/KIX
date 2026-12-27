"""Four-way steel support, KAN_DW_086/088, KAN_MD_002_T and Kan_004.
The arm radii, clevis hardware and local clearances are visual estimates.
The x coordinates straddle the bay. Chamber dimensions use Blender metres.
"""
from math import cos,sin,pi,ceil
import kit
from kit import sub,add,mul,cross,unit,tube,box,beam,batch,duplicate,block

ALLOY='metal:CDD3D3'
PAINT='metal:D8DEDD'
PIN='metal:8D9290'
SEAL='metal:444C51'


def loft(a,b,sections,material,n=14):
    axis=unit(sub(b,a))
    u=unit(cross(axis,(0,0,1)))
    v=cross(axis,u)
    verts,quads=[],[]
    for j,(t,r) in enumerate(sections):
        p=add(a,mul(sub(b,a),t))
        for i in range(n):
            angle=2*pi*i/n
            verts.append(add(p,add(mul(u,r*cos(angle)),mul(v,r*sin(angle)))))
            if j:
                f=j*n+i
                g=j*n+(i+1)%n
                quads.append((f-n,g-n,g,f))
    kit.cur.add(verts,quads,material,len(quads))


def fit_arm(a,b,near):
    axis=unit(sub(b,a))
    u=unit(cross(axis,(0,0,1)))
    v=cross(axis,u)
    def at(t):
        return add(a,mul(sub(b,a),t))
    if near:
        # Plate clevis, spine and six opposing fasteners. The tubular part
        # becomes wider midspan and narrows again at its cast shoulder.
        for side in (-1,1):
            off=mul(u,side*.092)
            beam(add(at(.048),off),add(at(.152),off),.019,.223,ALLOY)
        beam(at(.036),at(.154),.188,.052,PIN)
        for t in (.083,.109,.135):
            for side in (-1,1):
                p=add(at(t),mul(v,side*.065))
                tube(add(p,mul(u,-.127)),add(p,mul(u,.127)),.031,SEAL,6)
        for pos,r in ((.148,.197),(.154,.184),(.296,.265),(.701,.295),(.858,.217)):
            tube(at(pos-.00155),at(pos+.00155),r,ALLOY,12)
    else:
        # Circular sections keep the large silhouette smooth from a distance.
        beam(at(.0),at(.16),.165,.141,PAINT)
        loft(a,b,[(.144,.163),(.16,.178),(.295,.257),(.322,.262),
                  (.695,.289),(.72,.283),(.854,.209),(.918,.201),
                  (.964,.224),(.986,.268),(1.002,.297)],PAINT)
        tube(at(.146),at(.15),.184,PAINT,12)
        tube(at(.155),at(.163),.17,PAINT,12)
        tube(at(.972),at(1.),.246,PAINT,12)


def build(lower, pitch, span):
    for high in (False,True):
        for y in (0,span):
            key='Bearing '+('near ' if high else 'body ')+str(int(y))
            far=32 if high else 243
            batch(key,far)
            x=pitch*.5
            # The landside and airside supports are mirrored in section.
            ends=(y-3.6,y+7.2) if y==0 else (y-7.2,y+3.6)
            if not high:
                box((x,y,.054),(1.43,1.29,.108),SEAL)
                box((x,y,.126),(1.41,1.27,.036),ALLOY)
                box((x,y,.18),(1.21,1.07,.075),PIN)
                tube((x,y,.2),(x,y,.319),.474,SEAL,24)
                tube((x,y,.288),(x,y,.396),.487,PAINT,24)
                tube((x,y,.394),(x,y,.445),.408,ALLOY,24)
            else:
                for a in range(12):
                    s,t=cos(a*pi/6),sin(a*pi/6)
                    p=(x+s*.547,y+t*.475,.218)
                    tube(p,add(p,(0,0,.015)),.049,SEAL,10)
                    tube(add(p,(0,0,.015)),add(p,(0,0,.062)),.039,ALLOY,6)
                for s in (-1,1):
                    for j in range(-2,3):
                        q=(x+.646*s,y+.231*j,.14)
                        tube(q,add(q,(0,0,.037)),.023,PIN,6)
            for side in (-1,1):
                for ey in ends:
                    a=(x+.155*side,y+(.11 if ey>y else -.11),.361)
                    b=(x+side*pitch*.5,ey,lower(ey)[2])
                    fit_arm(a,b,high)
                    if not high and side==-1:
                        # Cast transition, smooth round collar around the chord.
                        h=b[2]
                        c=lower(ey-.39)
                        d=lower(ey+.39)
                        tube(c,d,.252,PAINT,14)
                        for endpoint in (c,d):
                            v=unit(sub(d,c))
                            tube(sub(endpoint,mul(v,.036)),add(endpoint,mul(v,.036)),.272,ALLOY,14)
            for i in range(-10,10):
                if i:duplicate(key,(pitch*i,0,0),far)
                if high or y!=0:continue
                cx=x+pitch*i
                block(cx-.72,y-.65,cx+.72,y+.65,0)
                # Project only the piece below head clearance, with closely
                # spaced segments. The walk solver expands these by body radius.
                for side in (-1,1):
                    for ey in ends:
                        a=(cx+.155*side,y+(.11 if ey>y else -.11),.361)
                        b=(cx+side*pitch*.5,ey,lower(ey)[2])
                        count=10
                        for j in range(count+1):
                            t=(j/count)*(2.12-a[2])/(b[2]-a[2])
                            p=add(a,mul(sub(b,a),t))
                            r=.18+min(.143,t*.48)
                            block(p[0]-r,p[1]-r,p[0]+r,p[1]+r,0)
