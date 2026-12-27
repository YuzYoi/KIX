"""P5 surface edge north of the main lot and details of the T2 loop.

https://www.kansai-airport.or.jp/access/parking
https://www.kate.co.jp/kix_busstop/img/new_img_kix04.gif
https://maps.gsi.go.jp/#18/34.438308/135.233411/&ls=seamlessphoto
https://kaigai-note.com/kansai-airport-terminal2/ (July 2026 return stop,
dark low fence, grass, corner mast, white diamond and curved road edge)
https://travel.watch.impress.co.jp/docs/news/2097942.html (02 drain, lid)
https://travel.watch.impress.co.jp/docs/news/1039976.html (09–10)
An estimated continuation of the two-way rows on either side of the
covered crossing. No count of spaces, signs for reserved use, parking
occupancy or traffic regulations are inferred. Vehicles, lot south of
-957.5, and through roads remain with horizon and roadstock.
"""
from math import ceil,cos,sin,pi,hypot
from kit import box,quad,tube,beam,tri
from t2_geometry import F,G,b,top,line,batch,instance,SILVER,STEEL,FRAME,EDGE
import streetside

PAVE=G+.042
KERB='ABAFA9'
BLACK='metal:434949'
MARK='D7DACE'


def _inlet():
    # Stainless surround with a perforated cover just off the wheel path.
    box((0,0,.003),(.491,.786,.006),STEEL,caps=(False,True))
    box((0,0,.007),(.411,.697,.006),EDGE,caps=(False,True))
    for i in range(11):
        box((0,-.314+i*.0628,.011),(.409,.031,.006),SILVER,caps=(False,True))
    for side in (-1,1):
        box((side*.134,0,.012),(.018,.682,.007),FRAME,caps=(False,True))


def _drains(road):
    for x,rows in ((742.63,(-997.56,-984.7,-958.26,-942.86,-923.83,-907.,-868.23,-844.43)),
                   (600.366,(-1005.38,-985.38,-965.38,-945.71,-924.42,-911.29)),
                   (730.644,(-976.,-956.,-936.,-913.,-892.,-872.))):
        for y in rows:instance('curb.inlet',(x,y,F+road),38,_inlet)
    batch('curb.lids',55)
    for x,y in ((745.77,-984.44),(745.76,-971.18),(745.72,-923.81),
                (696.11,-1017.37),(720.23,-1017.33),(596.18,-932.38)):
        tube((x,y,F+.001),(x,y,F+.005),.364,EDGE,16,caps=(False,True))
        tube((x,y,F+.005),(x,y,F+.007),.319,'797D7D',16,caps=(False,True))
        for s in (-1,1):
            b(x+s*.247,y,.008,.021,.114,.004,EDGE)


def _row():
    # One head-to-head pair of spaces, open ends facing the two aisles.
    for s in (-1,1):
        x=s*1.352
        quad((x-.058,-4.91,0),(x+.058,-4.91,0),(x+.058,4.91,0),(x-.058,4.91,0),MARK)
        for u in (-.738,.738):
            box((u,.87*s,.051),(.625,.159,.12),KERB,caps=(False,True))
            box((u,.87*s,.114),(.239,.153,.013),'D6AD49',caps=(False,True))


def _lamp():
    # Ground fixed, tapered foot and twin heads as in the corner photo.
    box((0,0,.228),(.612,.612,.456),KERB,caps=(False,True))
    tube((0,0,.439),(0,0,.524),.226,STEEL,8)
    tube((0,0,.5),(0,0,2.636),.129,STEEL,8)
    tube((0,0,2.622),(0,0,9.28),.091,SILVER,8)
    for s in (-1,1):
        beam((0,0,9.112),(s*.696,0,9.41),.084,.075,STEEL)
        box((s*.708,0,9.336),(.771,.388,.152),EDGE)
        box((s*.708,0,9.249),(.703,.302,.036),'DEE0D6')


def _paint(x,y,u,v,z,w):
    a,b=u-x,v-y
    r=w/(2*hypot(a,b))
    dx,dy=b*r,-a*r
    quad((x+dx,y+dy,z),(u+dx,v+dy,z),(u-dx,v-dy,z),(x-dx,y-dy,z),MARK)


def _corner(x,y,side,r,z):
    return [(x+side*r*cos(i*pi/20),y-r*sin(i*pi/20),z) for i in range(11)]


def _loop(road):
    # Concentric painted kerb and fence. Give both bends a common centre
    # and retain the bus tyre plane at G+.100.
    batch('curb.p5.surface',550)
    top(610,-1005,725,-957.5,PAVE-F,'616C70')
    top(610,-957.5,620.5,-921.24,PAVE-F,'616C70')
    top(610,-916.76,620.5,-894,PAVE-F,'616C70')
    for y in (-986.35,-967.57):
        top(622.397,y-5.112,721.11,y+5.112,PAVE-F+.011,'757F80')
        for v in (y-5.011,y+5.011):
            top(622.398,v-.098,721.109,v+.098,PAVE-F+.021,MARK)
        for i in range(35):
            instance('curb.p5.bay',(624.183+2.82*i,y,PAVE+.02),129,_row)
    for y in (-995.72,-977.067,-958.481):
        for x in range(627,720,11):
            top(x,y-.066,x+3.06,y+.066,PAVE-F+.018,MARK)
    # A narrow island shields the parking rows from the two bus lanes.
    top(616.709,-1005,718.31,-1004.04,road,'626B70')
    line('y',-1003.764,616.708,718.311,PAVE-F,-.017,1.518,KERB)
    line('y',-1003.771,616.71,718.29,-.019,-.008,1.219,'535B40')
    for x,w in ((629.5,23.39),(664.1,42.91),(701.92,28.96)):
        streetside.bed(x,-1003.774,F-.008,w,1.041,.402,round(x*3),True)
    for x in (637.57,684.71,714.94):
        instance('curb.p5.lamp',(x,-998.886,PAVE),314,_lamp)
    for x,u in ((610.659,616.709),(724.36,718.31)):
        side=-1 if x<650 else 1
        start=-997.705
        line('x',x,start,-923.52,PAVE-F,-.016,.367,KERB)
        z,w=road+.007,.134
        _paint(x+.782*side,start,x+.782*side,-924.3,F+z,w)
        inside=_corner(u,start,side,6.832-w*.5,F+z)
        outside=_corner(u,start,side,6.832+w*.5,F+z)
        for j in range(10):
            v=(inside[j],outside[j],outside[j+1],inside[j+1])
            quad(*(v if side<0 else v[::-1]),MARK)
        # The parking surface lies below the road in this corner.
        # Draw the painted wedge's backing road between the lane and kerb.
        pts=_corner(u,start,side,6.05,F+road)
        corner=(610 if side<0 else 725,-1005,F+road)
        edge=[(corner[0],start,F+road),*pts,(u,-1005,F+road)]
        # The two corners have opposite winding. Orient all pavement up.
        if side<0:edge.reverse()
        for p,q in zip(edge,edge[1:]):tri(corner,p,q,'626B70')
        for p,q in zip(pts,pts[1:]):
            beam((p[0],p[1],F-.106),(q[0],q[1],F-.106),.358,.188,KERB)
    _paint(616.709,-1004.537,718.31,-1004.537,F+road+.007,.137)
    for x,y in ((720.43,-1006.265),(705.068,-1006.265)):
        corners=((x+1.566,y),(x,y+.483),(x-1.566,y),(x,y-.483),(x+1.566,y))
        for p,q in zip(corners,corners[1:]):
            _paint(*p,*q,F+road+.007,.124)


def _fence():
    # Thin wire infill is a separate, short-distance batch. The rails
    # alone carry the silhouette beyond the walking path in lower LODs.
    segments=[((616.709,-1003.755),(718.31,-1003.755))]
    for x,side in ((616.709,-1),(718.31,1)):
        pts=[p[:2] for p in _corner(x,-997.705,side,6.05,F)]
        segments.extend(zip(pts,pts[1:]))
        segments.append((pts[0],(x+side*6.05,-923.52)))
    batch('curb.p5.rail',227)
    for (u,v),(x,y) in segments:
        n=ceil(hypot(x-u,y-v)/2.43)
        for i in range(n):
            a=u+(x-u)*i/n
            c=v+(y-v)*i/n
            if i or abs(x-u)>1e-6:b(a,c,.493,.058,.058,1.053,BLACK)
        for z in (.129,.946):
            beam((u,v,F+z),(x,y,F+z),.03,.052,BLACK)
    b(718.31,-1003.755,.494,.058,.058,1.053,BLACK)
    for x in (610.659,724.36):
        b(x,-923.52,.496,.059,.059,1.053,BLACK)
    batch('curb.p5.mesh',58)
    for (u,v),(x,y) in segments:
        for z in (.274,.418,.567,.693,.823):
            beam((u,v,F+z),(x,y,F+z),.011,.011,BLACK)
        count=ceil(hypot(x-u,y-v)/.131)
        for j in range(count):
            a=u+(x-u)*(j+.5)/count
            c=v+(y-v)*(j+.5)/count
            r,t=(.006,0) if abs(x-u)>abs(y-v) else (0,.006)
            quad((a-r,c-t,F+.121),(a+r,c+t,F+.121),(a+r,c+t,F+.95),(a-r,c-t,F+.95),BLACK)


def build(road):
    _drains(road)
    _loop(road)
    _fence()
