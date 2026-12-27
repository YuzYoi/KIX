"""Suspended fabric studies for the check-in aisles.

The two independent folded elements are an interpretation of the scale, colour
and lightness of the suspended accents in the hall photographs. No mechanism
or outline has been traced. All fastener and cable dimensions are inferred.
"""
from math import sin, pi
from kit import tube, add, quad, tri, batch, duplicate

STEEL='metal:C2C8C7'
PAINT='metal:E9ECE7'
RIM='metal:A78E5F'


def lantern(x,y,attachment,drop,angle):
    z=attachment-drop
    scale=1.30
    drop/=scale
    def pt(a,b,c):
        return x+a-b*angle,y+b+a*angle,z+scale*c

    # Narrow central rig, swivel knot, two counterweights and stays.
    tube(pt(0,0,-.02),pt(0,0,drop+.018),.026,STEEL)
    for h in (drop-.06,3.07,2.40,2.29,1.26,.24):
        tube(pt(0,0,h-.04),pt(0,0,h+.04),.044,STEEL)
    tube(pt(-.075,0,3.085),pt(.075,0,3.085),.025,PAINT)
    for side in (-1,1):
        tube(pt(.075*side,0,3.085),pt(.143*side,0,2.4),.021,PAINT)
        tube(pt(.14*side,0,2.378),pt(.143*side,0,2.48),.037,STEEL)
        tube(pt(.143*side,0,2.36),pt(.178*side,-.06,1.66),.014,PAINT)
        p=pt(0,0,2.345)
        for j in range(1,9):
            t=j/8
            q=pt(side*1.194*t,.006,2.4-.055*(1-t)**2)
            tube(p,q,.024,PAINT,6)
            p=q
        tube(pt(side*1.142,0,2.28),pt(side*1.142,0,2.48),.013,PAINT,6)
        tube(pt(0,0,2.50),pt(side*1.142,0,2.37),.010,STEEL,5)
        tube(pt(.24*side,0,2.364),pt(.28*side,0,.018),.015,PAINT,6)
        tube(pt(0,0,.01),pt(.724*side,-.024,.01),.012,STEEL,6)
        for t in (-1,1):
            tube(pt(.22*side,.03*t,.26),pt(.22*side,.03*t,2.41),.006,STEEL,5)
        # The two pairs overlap in elevation, separated along the aisle.
        # Maintain a gap around the central mast. There is a break in slope
        # at the horizontal rib rather than a flat, uniformly lit canvas.
        for layer,mid in enumerate((.68,1.57)):
            extent=.748 if layer==0 else 1.125
            stagger=.056 if layer==0 else -.101
            def knot(i,spine):
                t=i/6
                root=(.24,.282,.35) if layer==0 else (.252,.289,.364)
                u=root[spine]+t*(extent-root[spine])
                h=mid+(spine-1)*(1-t)*(.59 if layer==0 else .62)
                fold=-.143*(spine==1)*(1-t)+.039*sin(t*pi)
                return pt(side*u,stagger+fold,h-.022*sin(t*pi))
            tip=pt(side*extent,stagger,mid)
            for i in range(5):
                for j in range(2):
                    q=knot(i,j);r=knot(i+1,j)
                    quad(q,r,knot(i+1,j+1),knot(i,j+1),
                         'veil:FFDF2C' if j else 'veil:FFC612')
            for j in range(2):
                tri(knot(5,j),tip,knot(5,j+1),'veil:FFE124')
            for j in (0,2):
                for i in range(6):
                    tube(knot(i,j),knot(i+1,j) if i<5 else tip,.0076,RIM,5)
            tube(pt(0,0,mid-.018),knot(0,1),.008,PAINT,5)
            tube(knot(0,1),tip,.008,RIM,5)
        # Folded blue heel. Keep the silhouette narrow between the aisles.
        for j in range(5):
            def shoe(i):
                u=i/5
                return (pt(side*(.724*u),.166,.01),
                        pt(side*(.382*u),.239-.08*u*u,.446-.023*u))
            (a,b),(c,d)=shoe(j),shoe(j+1)
            quad(a,c,d,b,'veil:0A57AD')


def build(diffuser,pitch):
    batch('Kinetic pennants',145)
    # One suspended group per aisle. Match the apparent width and drop
    # separately, keeping contact with the actual curved fabric above.
    y=18.5
    lantern(pitch*.5,y,diffuser(y),diffuser(y)-6.10,.072)
    for i in range(-6,7,2):
        if i:duplicate('Kinetic pennants',(i*pitch,0,0),145)
