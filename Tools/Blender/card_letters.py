"""Shallow built-up lettering at the two international lounge doors.

The oblique side views show the projected faces and metal reveals:
https://blog.ruikorea.com/kixlounge/  (North)
https://b0y0.com/blog/articles/76  (South)
The geometric sans capitals below are hand drawn to fit the two fascias.
Track, thicknesses and the white diffuser are estimates from the photos.
"""
from math import sin,cos,hypot,pi
from kit import quad

RIM='metal:BEB6A7'
FACE='light:FFF8EA'
WIDTH={'N':.79,'O':.93,'R':.77,'T':.78,'H':.79,'L':.65,'U':.80,
       'G':.93,'E':.70,'S':.77}


def _outline(ch,t):
    """Pairs of inner and outer points along a stroke in cap-height units."""
    w=WIDTH[ch]
    def bar(a,b,c,d):
        return [((a,b),(a,d)),((c,b),(c,d))],False
    def arc(x,y,r,h,start,end,steps):
        pts=[]
        for i in range(steps+1):
            a=start+(end-start)*i/steps
            pts.append(((x+(r-t)*cos(a),y+(h-t)*sin(a)),
                        (x+r*cos(a),y+h*sin(a))))
        return pts,abs(end-start-2*pi)<1e-6
    if ch in 'NHRLE':
        yield bar(0,0,t,1)
    if ch in 'NH':
        yield bar(w-t,0,w,1)
    if ch=='N':
        h=t*1.77
        yield [((t,1-h),(t,1)),((w-t,0),(w-t,h))],False
    elif ch in 'OG':
        if ch=='O':
            yield arc(w/2,.50,w/2,.511,0,2*pi,22)
        else:
            yield arc(w/2,.49,w/2,.502,.655,2*pi,20)
            yield bar(.515*w,.49,w,.49+t)
    elif ch=='R':
        yield bar(t,.43,.52*w,.43+t)
        yield bar(t,1-t,.52*w,1)
        yield arc(.52*w,.715,.45*w,.285,-pi/2,pi/2,11)
        yield [((.39*w,.43),(.39*w+t*1.16,.43)),((w-t*1.16,0),(w,0))],False
    elif ch=='T':
        yield bar(0,1-t,w,1)
        yield bar((w-t)*.5,0,(w+t)*.5,1-t)
    elif ch=='H':
        yield bar(t,.514-t/2,w-t,.514+t/2)
    elif ch in 'EL':
        yield bar(t,0,w,t)
        if ch=='E':
            yield bar(t,1-t,w,1)
            yield bar(t,.512-t/2,w*.923,.512+t/2)
    elif ch=='U':
        yield bar(0,.357,t,1)
        yield bar(w-t,.357,w,1)
        yield arc(w/2,.357,w/2,.363,pi,2*pi,12)
    elif ch=='S':
        # A pair of eased bends joined at the diagonal. Use analytic
        # tangents to preserve the weight near the curved ends.
        knots=[(.665,.750),(.602,1.034),(.090,.976),(.095,.727),
               (.100,.455),(.681,.612),(.677,.285),
               (.673,.021),(.160,-.007),(.076,.279)]
        pts=[]
        for j in range(3):
            p,q,r,s=knots[j*3:j*3+4]
            for i in range(7 if j==2 else 6):
                a=i/6
                b=1-a
                x,y=(b*b*b*h+3*a*b*b*k+3*a*a*b*l+a*a*a*m for h,k,l,m in zip(p,q,r,s))
                dx,dy=(b*b*(k-h)+2*a*b*(l-k)+a*a*(m-l) for h,k,l,m in zip(p,q,r,s))
                v=t*.5/hypot(dx,dy)
                pts.append(((x-v*dy,y+v*dx),(x+v*dy,y-v*dx)))
        yield pts,False


def title(f,y,z,width,h,depth,north):
    """Unboxed acrylic faces, each attached to the actual wall or rail."""
    words=('NORTH' if north else 'SOUTH')+'LOUNGE'
    track=(.246,.102) if north else (.298,.304)
    gaps=[.571 if j==4 else track[int(j>=5)] for j in range(len(words)-1)]+[0.]
    scale=width/(sum(map(WIDTH.get,words))+sum(gaps))
    x=-width*.5
    d=depth+(.023 if north else .017)
    def vertex(p,offset):
        return f.p(y+f.n*(x+p[0]*scale),z+(p[1]-.5)*h,offset)
    def edge(a,b):
        quad(vertex(a,depth),vertex(b,depth),vertex(b,d),vertex(a,d),RIM)
    for i,ch in enumerate(words):
        weight=(.174 if north else .151) if i<5 else (.106 if north else .092)
        for strip,loop in _outline(ch,weight):
            # The outside of the arc lies to the right of its tangent,
            # whereas the rectangular strokes are specified bottom first.
            # Wind both around +depth to keep the face and returns lit.
            (a,b),(u,_) = strip[:2]
            if (u[0]-a[0])*(b[1]-a[1])<(u[1]-a[1])*(b[0]-a[0]):
                strip=[(r,l) for l,r in strip]
            for (a,b),(u,v) in zip(strip,strip[1:]):
                quad(vertex(a,d),vertex(u,d),vertex(v,d),vertex(b,d),FACE)
                edge(a,u)
                edge(v,b)
            if not loop:
                edge(*reversed(strip[0]))
                edge(*strip[-1])
        x+=scale*(WIDTH[ch]+gaps[i])
