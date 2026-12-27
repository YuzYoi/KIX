"""Side stairs at the outer edges of the D/E station footbridges.

The Cars sign, rail break, tactile stop and light canopy are visible in
https://note.com/juicy_carp8036/n/n4ee452d8c12f (D), and the opposite
awning in https://prtimes.jp/main/html/rd/p/000000382.000045236.html (E).
The 1F kerb reopened 18 July 2026. Airport FAQ 191 and operator notice:
https://prtimes.jp/main/html/rd/p/000000396.000045236.html
Opening estimated from both views against the decorated post pitch.
Step count, intermediate rests and lower guard limits are model choices.
"""
from math import ceil, cos, pi, sin
from kit import batch, beam, block, box, quad, ramp, tri, tube, walk
from station import F, G, AL
from forecourt import HALF, THROAT, STAIRS, LANDING

EDGE=HALF+THROAT/2
PAVING=G+.53
TREAD=.292
RISER=(F-PAVING)/40
CLEAR=1.70
DARK='metal:44494c'
RIM='metal:868c8d'
PANEL='glass:mesh:adb2b2'
DECK='floor:a2a29d'


def _profile():
    """Local X increases outwards. Flat and inclined segments share endpoints."""
    u=EDGE+.65
    points=[(EDGE,F),(u,F)]
    steps=[0]
    flights=(13,14,13)
    level=0
    for i,n in enumerate(flights):
        level+=n
        u+=n*TREAD
        points.append((u,F-level*RISER))
        steps.append(n)
        if i+1<len(flights):
            u+=1.46
            points.append((u,F-level*RISER))
            steps.append(0)
    return points,steps


def _stair(side):
    points,steps=_profile()
    end=points[-1][0]
    def p(u,v,h):
        return side*u, STAIRS+v, h

    def sheet(a,b,c,d,mat):
        if side>0:quad(a,b,c,d,mat)
        else:quad(d,c,b,a,mat)

    def flat(u,v,left,right,z,mat):
        sheet(p(u,left,z),p(v,left,z),p(v,right,z),p(u,right,z),mat)

    def run(a,h,b,z,ring,mat,close=False):
        # Cut on the same vertical section at each change of pitch. A pair
        # of sloping boxes leaves overlapping mitres in the top rails.
        A=[p(a,y,h+t) for y,t in ring]
        B=[p(b,y,z+t) for y,t in ring]
        for i in range(len(ring)):
            sheet(A[i-1],A[i],B[i],B[i-1],mat)
        if len(ring)==4:
            if a==EDGE:sheet(*reversed(A),mat)
            if b==end or close:sheet(*B,mat)
        elif a==EDGE or b==end:
            cap=A[::-1] if a==EDGE else B
            if side<0:cap.reverse()
            for i in range(2,len(cap)):
                tri(cap[0],cap[i-1],cap[i],mat)

    def rect(fn,u,v,left,right,z):
        a,b=sorted((side*u,side*v))
        fn(a,STAIRS+left,b,STAIRS+right,z)

    def painted(a,b,z):
        # Flush nosing inserts. No second face behind the contrasting edge.
        for u,v,color in ((a,b-.063,DECK),(b-.063,b-.026,'535854'),
                          (b-.026,b,'d1b765')):
            flat(u,v,-.998,.998,z,color)

    batch('station.pickup.'+('D' if side<0 else 'E'),240)
    for (a,h),(b,z),n in zip(points,points[1:],steps):
        # A continuous carrier and a flight of separate treads. The walking
        # plane goes through their midpoints, half a rise from either nose.
        if n:
            ramp(side*a,STAIRS,h,side*b,STAIRS,z,CLEAR)
            for i in range(n):
                u=a+(i-.5)*TREAD if i else a
                v=a+(i+.5)*TREAD
                top=h-i*RISER
                painted(u,v,top)
                sheet(p(v,-.998,top-RISER),p(v,.998,top-RISER),
                      p(v,.998,top),p(v,-.998,top),'777e7b')
            if b<end:
                flat(v,b,-.998,.998,z,DECK)
            else:
                # A shallow drain cover finishes the last half tread on the
                # kerb. Keep its lips above the expansion joints in the road.
                for i in range(9):
                    u=v+i*(b-v)/9
                    flat(u,u+(b-v)/9,-.998,.998,z+.009,RIM if i%2==0 else DARK)
                sheet(p(b,-.998,z),p(b,.998,z),p(b,.998,z+.009),p(b,-.998,z+.009),RIM)
        else:
            rect(walk,a,b,-CLEAR/2,CLEAR/2,h)
            flat(a,b,-.998,.998,h,DECK)
        sheet(p(a,-.998,h-.292),p(a,.998,h-.292),
              p(b,.998,z-.292),p(b,-.998,z-.292),'wall:979c9b')
        for s in (-1,1):
            y=s*.998
            # Continuous side stringer, ventilated infill and handrail.
            for u,v,color in ((-.292,.143,RIM),(.143,.191,AL),(.191,1.026,PANEL)):
                sheet(p(a,y,h+u),p(b,y,z+u),p(b,y,z+v),p(a,y,h+v),color)
            for v,t,w,color in ((s*.979,.147,.043,AL),(y,1.044,.0385,RIM)):
                run(a,h,b,z,[(v-w,t-w),(v+w,t-w),(v+w,t+w),(v-w,t+w)],color)
            run(a,h,b,z,[(s*.892+.029*cos(j*pi/5),.909+.029*sin(j*pi/5))
                         for j in range(10)],DARK)
            bays=ceil((b-a)/1.43)
            for i in range(bays+(b==end)):
                t=i/bays
                u=a+t*(b-a)
                if u==EDGE:u+=.106
                r=h+t*(z-h)
                box(p(u,y,r+.592),(.058,.068,.986),AL,caps=(False,False))
                tube(p(u,s*.976,r+.909),p(u,s*.892,r+.909),.016,RIM,7,caps=(False,False))
    # Steel bents at the two intermediate landings support both stringers.
    for (u,h),(v,z),n in zip(points[1:],points[2:],steps[1:]):
        if n:continue
        x=(u+v)*.5
        box(p(x,0,h-.414),(.386,2.061,.244),RIM,caps=(True,False))
        for s in (-1,1):
            height=h-.536-PAVING
            box(p(x,s*.76,PAVING+height/2),(.264,.264,height),AL,caps=(False,False))
            rect(block,x-.134,x+.134,s*.76-.134,s*.76+.134,PAVING)

    # Shallow folded roof over the rail gap, continuing down the side flight.
    # Measured first post top roughly 2.9 m from the bridge paving.
    start=EDGE+.282
    last=end+.37
    def roof(u):
        return F+3.103-(F-PAVING)*max(0.,u-start)/(last-start)
    section=[(-1.155,-.134),(1.155,-.134),(1.155,0),(-1.155,0)]
    run(EDGE,roof(EDGE),start,roof(start),section,'roof:c2c3c3')
    run(start,roof(start),last,roof(last),section,'roof:c2c3c3',True)
    for s in (-1,1):
        y=s*1.067
        beam(p(start,y,roof(start)-.196),p(last,y,roof(last)-.196),.089,.12,DARK)
        beam(p(start,s*1.155,roof(start)-.058),p(last,s*1.155,roof(last)-.058),
             .044,.159,AL)
    for i in range(5):
        u=start+(end-start)*i/4
        z=roof(u)
        beam(p(u,-1.017,z-.184),p(u,1.017,z-.184),.083,.093,DARK)
        for (a,h),(b,r) in zip(points,points[1:]):
            if a<=u<=b:
                bottom=h+(r-h)*(u-a)/(b-a)
                break
        for s in (-1,1):
            box(p(u,s*1.042,(bottom+z-.16)*.5),(.072,.083,z-.16-bottom),DARK,
                caps=(False,False))

    # The July map connects the stair to the continuous pickup pavement.
    # curb_paving owns that plane up to the kerb, without a closed U-rail.
    # Keep walkers clear of the second landing and the low end stringers.
    # Stop the underside block before the toe, where both elevations merge.
    rect(block,19.56,end-.73,-1.091,1.091,PAVING)
    for s in (-1,1):
        a,b=sorted((.851*s,1.09*s))
        rect(block,end-.73,end+.06,a,b,PAVING)
        # At the 2F rail break, the first hand grips project inboard
        # beyond the bridge balustrade. Extend the return to the opening.
        rect(block,EDGE-.046,EDGE+.97,a,b,F)
        # Reflective return on the end post, above the half-tread drain.
        box(p(end+.034,s*.998,PAVING+.685),(.013,.066,.118),'E6C35B')
        box(p(end+.034,s*.998,PAVING+.546),(.013,.066,.043),'E9E8DC')


def build():
    assert LANDING>=CLEAR*.5+.152
    for side in (-1,1):_stair(side)
