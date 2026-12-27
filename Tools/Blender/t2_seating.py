"""Linked seats, relative dimensions in metres.

The folded legs, beam and grey/mint breaks follow the opening-day views
32–34 at https://travel.watch.impress.co.jp/docs/news/2097942.html .
The older seats in the public hall use a different colourway. Width, bend
sections and fastener positions are inferred from people and floor courses.
"""
import kit
from kit import beam, block, box, duplicate, prototype, tube

_SHELL = {'gray':'ACAFAE', 'teal':'89B9B4', 'orange':'DEA452', 'blue':'54728C'}
_DARK = 'metal:646B71'
_FRAME = 'metal:B6BCBA'


def _seat(u, mat):
    # A pressed shell with a rounded front lip, ischial depression and
    # reclined back. Sweep the full thickness around the two end returns.
    edge = ((.324,.414),(.320,.446),(.292,.460),(.096,.448),
            (-.128,.413),(-.192,.426),(-.216,.46),(-.250,.660),
            (-.301,.855),(-.326,.863),(-.334,.834),(-.290,.654),
            (-.258,.446),(-.219,.390),(-.146,.376),(.310,.405))
    pts = []
    rails=((-.293,.006),(-.269,.021),(0,.003),(.269,.021),(.293,.006))
    for x,h in rails:
        for v,z in edge:
            pts.append((u+x,v+h*max(0.,(z-.45)*2.),z+h*min(1.,max(0.,(.6-z)*6.))))
    n = len(edge)
    faces = [(j*n+i, j*n+(i+1)%n, (j+1)*n+(i+1)%n, (j+1)*n+i)
             for j in range(len(rails)-1) for i in range(n)]
    # Closed end plates. Blender tessellates the non-convex profile.
    faces.extend((tuple(reversed(range(n))),tuple(range(len(pts)-n,len(pts)))))
    kit.cur.add(pts, faces, mat, len(faces)-2)


def _run(count, tone, detail):
    w=.6*count
    # Supports sit under joins in the shells. The bright runner on the
    # common dark box rail is small enough to omit in the long views.
    if not detail:
        box((0,-.026,.321),(w-.113,.092,.081),_DARK)
        for i in range(count):
            x=.6*(i-(count-1)*.5)
            _seat(x,_SHELL[tone])
            box((x,-.013,.378),(.228,.292,.038),'metal:939896')
    else:
        box((0,.022,.333),(w-.127,.007,.018),_FRAME)
    for x in (-w*.5+.345,w*.5-.345)+((0,) if count>5 else ()):
        if not detail:
            box((x,-.024,.322),(.067,.105,.104),_FRAME)
        for s in (-1,1):
            foot=(x,s*.285,.045)
            knee=(x,s*.083,.280)
            if detail:
                tube((x-.037,s*.063,.298),(x+.037,s*.063,.298),.018,_DARK,6)
                box((x,s*.281,.012),(.07,.083,.024),'43474B',caps=(False,True))
            else:
                beam(foot,knee,.052,.042,_FRAME)
                beam(knee,(x,.003,.323),.052,.042,_FRAME)
                box((x,s*.281,.0245),(.066,.080,.049),_DARK,caps=(False,True))


def bench(x,y,facing=(0,1),count=4,tone='gray',z=-18.6):
    """Centred row at floor z. Normal points out of the seat toward feet.

    Width .60 * count, depth .68, including feet. The shared prototypes
    preserve the caller's active drawing batch and use independent culling.
    """
    fx,fy=facing
    assert (fx,fy) in ((0,1),(1,0),(0,-1),(-1,0))
    assert 2<=count<=12 and tone in _SHELL
    old=kit.cur
    for fine,far in ((False,111),(True,24)):
        key='t2.bench.%d.%d.%d.%s'%(fx,fy,count,'feet' if fine else tone)
        if key not in kit._meshes:
            prototype(key)
            _run(count,tone,fine)
            kit.cur.v[:]=[(fy*u+fx*v,-fx*u+fy*v,h) for u,v,h in kit.cur.v]
        duplicate(key,(x,y,z),far)
    kit.cur=old
    a,b=(.30*count,.34) if fy else (.34,.30*count)
    block(x-a,y-b,x+a,y+b,z)
