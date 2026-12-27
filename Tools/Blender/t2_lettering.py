"""Raised face letters for T2 and film strokes on the glazed sidelights.

The entrance photograph in the July 2026 report shows luminous white letters,
a taller "2", and blue lettering mounted to the panels on the approach to D.
https://kaigai-note.com/kansai-airport-terminal2/
https://travel.watch.impress.co.jp/docs/news/2097942.html (A, photograph 03)
Hand-drawn centre lines, letter heights and tracking are visual estimates.
"""
from math import hypot

import kit

# Glyphs in the passenger's plane, +u right, +v up. Leave the transparent
# counters open, even with the overhead camera looking through the door.
_O=((.67,.36),(.65,.52),(.58,.63),(.46,.697),(.33,.71),(.195,.691),
    (.098,.63),(.028,.51),(0,.355),(.028,.2),(.098,.084),(.19,.018),
    (.331,0),(.469,.018),(.578,.084),(.65,.201),(.67,.36))
_N=((0,.467),(.042,.567),(.152,.667),(.265,.701),(.4,.702),(.503,.639),
    (.56,.545),(.58,.411),(.58,0))
_GLYPHS={
    'T':(.76,((0,1),(.76,1)),((.38,.95),(.38,0))),
    'I':(.08,((.04,1),(.04,0))),
    'e':(.67,((.631,.11),(.483,.018),(.316,0),(.17,.035),(.062,.138),
              (.009,.274),(.003,.397),(.03,.524),(.091,.621),(.202,.683),
              (.351,.71),(.474,.683),(.582,.605),(.639,.493),(.65,.373),(.06,.373))),
    'r':(.444,((0,.7),(0,0)),((.033,.432),(.111,.595),(.201,.671),(.302,.706),(.43,.699))),
    'm':(1.002,((0,.702),(0,0)),
         tuple((x*.86+.016,y) for x,y in _N),tuple((x*.84+.518,y) for x,y in _N)),
    'i':(.075,((.037,.702),(.037,0)),((.037,1),(.037,.877))),
    'n':(.607,((0,.702),(0,0)),tuple((x+.025,y) for x,y in _N)),
    'a':(.615,((.026,.573),(.155,.669),(.315,.704),(.445,.684),(.547,.615),
              (.585,.515),(.585,.113),(.614,.003)),
        ((.554,.413),(.408,.371),(.186,.341),(.076,.295),(.009,.216),(.016,.113),
         (.083,.031),(.214,0),(.349,.024),(.478,.081),(.558,.152))),
    'l':(.077,((.037,1),(.037,0))),
    't':(.42,((0,.718),(.416,.718)),((.155,.956),(.155,.124),(.19,.039),(.263,.002),(.414,.012))),
    'o':(.67,_O),
    '2':(.657,((.024,.802),(.087,.909),(.195,.978),(.32,1),(.451,.978),(.559,.921),
              (.62,.816),(.626,.689),(.583,.58),(.47,.455),(.262,.312),(.096,.161),
              (.018,0),(.666,0))),
    'A':(.92,((0,0),(.426,1),(.495,1),(.92,0)),((.176,.33),(.744,.33))),
    'B':(.77,((0,0),(0,1),(.466,1),(.622,.96),(.697,.872),(.709,.762),(.677,.654),
             (.606,.579),(.449,.522),(0,.522)),((.449,.522),(.63,.488),(.728,.401),
             (.762,.27),(.739,.139),(.655,.05),(.505,0),(0,0))),
    'C':(.838,((.81,.81),(.73,.923),(.564,.989),(.373,.995),(.185,.911),
             (.057,.741),(0,.515),(.034,.304),(.134,.136),(.291,.033),(.487,0),
             (.671,.036),(.771,.113),(.845,.201))),
    'D':(.772,((0,0),(0,1),(.353,1),(.525,.958),(.662,.861),(.74,.714),(.77,.53),
             (.74,.29),(.655,.141),(.523,.035),(.354,0),(0,0))),
    'E':(.732,((.731,1),(0,1),(0,0),(.731,0)),((0,.514),(.672,.514))),
}


def _stroke(p,points,width,depth,front,edge):
    """Sweep a squared channel with mitred bends instead of overlapping bars."""
    closed=points[0]==points[-1]
    perp=[]
    for (x,y),(u,v) in zip(points,points[1:]):
        k=1/hypot(x-u,y-v)
        perp.append(((y-v)*k,(u-x)*k))
    if closed:points=points[:-1]
    rows=[]
    for i,(x,y) in enumerate(points):
        m,n=perp[i-1] if i or closed else perp[0]
        a,b=perp[min(i,len(perp)-1)]
        r=.5*width/max(.45,1+a*m+b*n)
        dx,dy=r*(a+m),r*(b+n)
        rows.append([p(x+s*dx,y+s*dy,t) for t in (depth,0.) for s in (-1,1)])
    for i,row in enumerate(rows):
        if not i and not closed:continue
        prev=rows[i-1]
        kit.quad(prev[0],row[0],row[1],prev[1],front)
        if depth:
            kit.quad(prev[2],prev[3],row[3],row[2],edge)
            kit.quad(prev[2],row[2],row[0],prev[0],edge)
            kit.quad(prev[1],row[1],row[3],prev[3],edge)
    if depth and not closed:
        a,b=rows[0],rows[-1]
        kit.quad(a[0],a[1],a[3],a[2],edge)
        kit.quad(b[2],b[3],b[1],b[0],edge)


def door(center,n,letter):
    x,y,z=center
    a,b=n
    w,*lines=_GLYPHS[letter]
    for side in (-1,1):
        def p(u,v,t):
            off=side*(.007+t)
            return x-b*side*(u-w/2)*.221+a*off,y+a*side*(u-w/2)*.221+b*off,z+(v-.5)*.231
        for line in lines:
            _stroke(p,line,.254,0.,'F1F1EB',None)
            def inner(u,v,t):return p(u,v,.003)
            _stroke(inner,line,.172,0.,'1B294A',None)


def international(x,y,z):
    """Channel letters fixed directly to the +Y face of the cladding."""
    def run(start,text,w,h,stroke,mat):
        for k,letter in enumerate(text):
            if letter==' ':
                start-=.308
                continue
            width,*lines=_GLYPHS[letter]
            if letter=='2':h=1.22
            def p(u,v,t):return start-u*w,y+t,z+v*h
            for j,ln in enumerate(lines):
                # Tiny stand-off between adjoining strokes, away from the wall.
                _stroke(p,ln,stroke,.077+j*.002,mat,'metal:525B68')
            start-=w*(width+.251)
        return start
    u=run(x,'Terminal 2',.852,.888,.143,'light:F8F9F4')
    run(u-.855,'International',1.011,1.356,.097,'132C6E')
