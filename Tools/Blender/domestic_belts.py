"""Paired moving walks, post-security dogleg and south transfer gallery.

The four approach walks are described by Travel Watch. Re-urbanization
photos 18–20 and 55–57 show the light outbound and dark inbound paving,
red loops, silver posts, split ceiling, charcoal columns, wood publicity
wall, windows and the reverse turn to baggage reclaim.
https://travel.watch.impress.co.jp/docs/news/1451530.html
https://saitoshika-west.com/blog-entry-8334.html
https://tabicoffret.com/article/80853/
Lengths, the exact positions of the columns, the publicity art and speed
are fitted to the game's wing clearance, not operator specifications.
"""
from math import cos, sin, pi
import kit
from kit import batch, beam, block, box, quad, ramp, sign, spot, tube
from terminal import F2
from domestic_fit import (SILVER, STEEL, TRIM, FRAME, SEAL, OAK, GLASS, WHITE,
                          COOL, WARM, ceiling, edge, floor, line_light, pin, plane, repeat,
                          suspended, wall, window)

RED = '872229'
RUBBER = '292931'
SILL = 'metal:7D8283'
UNIT = 38.
INBOUND = 58.97
OUTBOUND = 66.93


def _loop(x,y,length,z):
    # Half-round mitres on the belt, with one continuous top cap. The
    # low skirt disappears into the return cover underneath the comb.
    r=.381
    points=[]
    for i in range(10):
        a=pi*(1+i/9)
        points.append((x-length/2+r+r*sin(a),z+.557+r*cos(a),a))
    for i in range(10):
        a=-pi*i/9
        points.append((x+length/2-r-r*sin(a),z+.557+r*cos(a),-a))
    def point(p,offset,rad):
        u,h,a=p
        return u+sin(a)*rad,y+offset,h+cos(a)*rad
    # Rail centreline progresses from left bottom to right bottom.
    shape=((-0.041,-.019),(-.041,.009),(-.029,.022),(.029,.022),
           (.041,.009),(.041,-.019))
    rings=[[point(p,*pair) for pair in shape] for p in points]
    for a,b in zip(rings,rings[1:]):
        for i in range(5):
            quad(a[i],b[i],b[i+1],a[i+1],RED if i in (1,2,3) else RUBBER)
    for p in (rings[0],rings[-1]):
        quad(p[0],p[1],p[4],p[5],RUBBER)
    for u in (x-length/2+r,x+length/2-r):
        box((u,y,z+.154),(.197,.131,.111),FRAME)


def _indicator(x,y,z,s,forward,pier):
    if pier:
        # The green-railed entrance beyond the shops has square posts.
        box((x,y,z+.012),(.171,.161,.024),TRIM,caps=(False,True))
        box((x,y,z+.533),(.138,.137,1.018),STEEL,caps=(False,True))
        box((x,y,z+1.051),(.141,.14,.018),TRIM,caps=(False,True))
    else:
        tube((x,y,z),(x,y,z+1.04),.079,SILVER,10,caps=(False,True))
        tube((x,y,z+1.04),(x,y,z+1.061),.078,TRIM,10)
    box((x+s*.074,y,z+.893),(.023,.127,.255),SEAL)
    sign((x+s*.087,y,z+.893),.115,.239,(s,0),
         'dom_lit_auto' if forward else 'dom_lit_stop')
    if forward and not pier:
        sign((x+s*.083,y,z+.588),.093,.342,(s,0),'dom_print_step')


def _landing(cx,y,z,s,direction,fence,pier):
    u=cx+s*1.14
    box((u,y,z+.008),(2.27,1.339,.016),SILVER,caps=(False,True))
    for j in range(-8,9):
        plane(u-1.09,y+j*.074-.004,u+1.09,y+j*.074+.004,z+.018,'4B5151')
    box((u+s*1.01,y,z+.018),(.12,1.318,.012),'D1A82E')
    for t in (-1,1):
        p=y+t*.868
        _indicator(cx+s*2.177,p,z,s,direction*s<0,pier)
        if t==fence and not pier:
            a,b=cx+s*.073,cx+s*1.711
            tube((a,p,z+.838),(b,p,z+.838),.028,SILVER,8)
            tube((a,p,z+.158),(b,p,z+.158),.019,TRIM,6)
            for i in range(10):
                x=a+(b-a)*i/9
                tube((x,p,z),(x,p,z+.837),.016 if i in (0,9) else .011,SILVER,6,
                     caps=(False,False))


def _unit(x,y,z,length,direction,fence,pier):
    box((x,y,z+.016),(length,1.44,.032),FRAME,caps=(False,True))
    plane(x-length/2+.039,y-.617,x+length/2-.039,y+.617,z+.034,'424544')
    for s in (-1,1):
        u=x+s*length/2
        _landing(u,y,z,s,direction,fence,pier)
        v=y+s*.715
        plane(x-length/2+.04,v-s*.121-.012,x+length/2-.04,v-s*.121+.012,z+.037,'B99A4A')
        box((x,v,z+.118),(length-.34,.119,.236),SILL,caps=(False,True))
        box((x,v,z+.255),(length-.725,.093,.039),SILVER)
        box((x,v,z+.896),(length-.762,.054,.035),TRIM)
        a,b=x-length/2+.38,x+length/2-.38
        quad((a,v,z+.274),(b,v,z+.274),(b,v,z+.88),(a,v,z+.88),GLASS)
        for i in range(1,round(length/2.65)):
            q=a+(b-a)*i/round(length/2.65)
            box((q,v,z+.577),(.013,.024,.602),TRIM,caps=(False,False))
        _loop(x,v,length,z)
        # The silver turnback at the half-round ends.
        for u in (a,b):
            box((u,v,z+.556),(.032,.057,.7),TRIM)
        for i in range(5):
            u=x+(.5*length-1.1)*s+s*.178*i
            box((u,y,z+.035),(.008,1.151,.004),TRIM)
    for j in (-1,1):
        u=x+j*(length/2-.061)
        box((u,y,z+.031),(.121,1.35,.026),'metal:CED1CD')
        box((u-j*.082,y,z+.034),(.034,1.29,.011),'ECC735')


def belts(key,centers,length,direction,fence,pier=False):
    repeat('walk.'+key,[(x,y,F2) for x,y in centers],
           lambda x,y,z:_unit(x,y,z,length,direction,fence,pier),106)
    for x,y in centers:
        a,b=x-length/2,x+length/2
        ramp(a,y,F2,b,y,F2,1.285,.7*direction)
        for t in (-1,1):
            v=y+t*.715
            block(a-.022,v-.066,b+.022,v+.066,F2)
            for u,s in ((a,-1),(b,1)):
                p=y+t*.868
                q=u+s*2.177
                block(q-.087,p-.082,q+.087,p+.082,F2)
                if t==fence:
                    block(min(u,q)+.05,p-.029,max(u,q)-.05,p+.029,F2)


def _return_side():
    """Photo 55 looks back at the first pair of moving walks.

    Display, column blade and pennant are scaled against the red rail.
    Exact distance from the turn and kiosk contents are estimates.
    """
    batch('dom.walk.inbound',83)
    x,y=191.52,61.384
    box((x,y,F2+.043),(.416,1.007,.086),FRAME,caps=(False,True))
    box((x,y,F2+1.376),(.273,.903,2.58),SEAL)
    for s in (-1,1):
        box((x+s*.146,y,F2+1.793),(.023,.886,1.622),'171620')
        sign((x+s*.161,y,F2+1.793),.828,1.469,(s,0),'dom_lcd_welcome')
        box((x,y+s*.433,F2+1.376),(.279,.026,2.573),FRAME)
        for i in range(6):
            box((x+s*.139,y,F2+.176+i*.018),(.006,.637,.007),FRAME)
    block(x-.208,y-.504,x+.208,y+.504,F2)
    x=204.45
    box((x+.374,60.6,F2+2.166),(.067,.381,1.159),SEAL)
    sign((x+.411,60.6,F2+2.166),.362,1.099,(1,0),'dom_way_inbound')
    block(x+.333,60.409,x+.412,60.791,F2)
    v=64.495
    box((x,v,F2+3.216),(.012,.554,.862),'E0E1DE')
    sign((x+.009,v,F2+3.216),.539,.836,(1,0),'dom_print_welcome')
    for h in (2.783,3.649):
        box((x,v,F2+h),(.023,.581,.023),TRIM)
    for s in (-1,1):
        tube((x,v+s*.179,F2+3.661),(x,v+s*.179,F2+4.05),.006,TRIM,5,
             caps=(False,False))
    # Recessed supply slots and small access panels in the high side
    # of the split soffit, between adjacent rows of downlights.
    def slot(x,y,z):
        for v in (60.174,64.699):
            for t in (-1,1):
                box((x,v+t*.046,z+4.041),(3.482,.032,.018),FRAME,caps=(True,False))
        box((x,59.317,z+4.034),(1.644,.454,.032),STEEL,caps=(True,False))
        for t in (-1,1):
            box((x,59.317+t*.173,z+4.013),(1.498,.052,.01),FRAME,caps=(True,False))
        for t in (-1,1):
            box((x+t*.27,63.068,z+4.044),(.012,.951,.012),TRIM,caps=(True,False))
            box((x,63.068+t*.469,z+4.044),(.525,.012,.012),TRIM,caps=(True,False))
    repeat('walk.vents',[(176.624+3.63*i,0,F2) for i in range(24)],slot,50)


def _gallery():
    batch('dom.floor.stone.gallery',185)
    floor(172.8,57.6,264,63,'85898A')
    floor(172.8,63,264,68.4,'C8C5BF')
    ceiling(172.8,57.6,264,68.4,4.05)
    for y in (57.6,68.4):
        edge(172.8,y,264,y)
    # The return around the service block precedes the actual retail island.
    floor(264,45,274.8,68.4,'BAB7AF')
    floor(274.8,45,316.8,55,'C0BEB8')
    ceiling(264,45,274.8,68.4,4.05)
    ceiling(274.8,45,316.8,55,4.05)
    for a,b,c,d in ((264,45,264,57.6),(264,45,316.8,45),
                    (264,68.4,274.8,68.4),(274.8,55,274.8,68.4),
                    (274.8,55,316.8,55)):
        edge(a,b,c,d)
    batch('dom.walk.envelope',186)
    window(172.96,263.84,57.6,4.05)
    wall(172.8,68.48,274.88,68.48,4.05,OAK)
    wall(263.92,45,263.92,57.69,4.05)
    wall(263.84,44.92,316.8,44.92,4.05)
    wall(274.88,55.16,274.88,68.4,4.05,OAK)
    wall(274.8,55.08,316.8,55.08,4.05,OAK)
    for x,y1,y2 in ((172.8,57.6,68.4),(316.8,45,55)):
        box((x-.001,(y1+y2)/2,F2+4.424),(.19,y2-y1,.756),WALL_MAT)
    for i in range(8):
        x=176.6+12.*i
        # Expansion strips divide the timber wall without an extra backing.
        for j in range(3):
            box((x+j*.098,68.371,F2+1.925),(.041,.063,3.552),'wall:8B5A40')
            block(x+j*.098-.021,68.339,x+j*.098+.021,68.4,F2)
        box((x,57.635,F2+1.917),(.175,.196,3.514),TRIM)
        block(x-.088,57.6,x+.088,57.734,F2)
    # The advertising side has a low, shadowed soffit. The windows keep
    # the higher ceiling and a regular line of mullions on the arrival side.
    box((218.4,66.79,F2+3.882),(91.195,3.22,.336),'roof:B4B4AE')
    box((218.4,65.189,F2+3.88),(91.196,.078,.36),FRAME)
    def column(x,y,z):
        tube((x,y,z),(x,y,z+4.05),.371,'metal:495154',16,caps=(False,False))
        tube((x,y,z),(x,y,z+.188),.381,SILVER,16,caps=(False,True))
        tube((x,y,z+1.156),(x,y,z+1.38),.373,TRIM,16,caps=(False,False))
    columns=[(x,y,F2) for x in (175.65,204.45,233.25,262.05) for y in (60.6,65.26)]
    repeat('walk.columns',columns,column,142)
    for x,y,z in columns:
        block(x-.381,y-.381,x+.381,y+.381,z)
    batch('dom.lights.gallery',119)
    for i in range(25):
        x=174.45+3.63*i
        pin(x,66.88,3.714,r=.073,light=WARM)
        pin(x,62.28,4.05)
        pin(x,58.87,4.05)
        if i%2==0:
            box((x+.36,61.394,F2+4.017),(.104,7.51,.066),FRAME)
            line_light(x+.36,61.411,.098,6.64,3.984)
    for i in range(3):
        for j in range(6):
            pin(265.8+3.6*i,46.8+j*3.84,4.05)
    for i in range(11):
        for y in (46.68,50,53.32):
            pin(276.6+3.81*i,y,4.05)
    batch('dom.walk.keys',112)
    suspended(171.34,63,(-1,0),'gate_band','bag_band',6.59,.686,3.06,4.8)
    # At the first pair the instruction repeats vertically on the black
    # post. The shallow plate sits just outside the cylinder's tangent.
    box((175.276,65.26,F2+2.166),(.067,.381,1.159),SEAL)
    sign((175.239,65.26,F2+2.166),.362,1.099,(-1,0),'dom_way_column')
    block(175.238,65.069,175.317,65.451,F2)
    # The opening photograph shows one large pastry lightbox continuing
    # into the wood wall. Its recessed perimeter is distinct from the
    # four matte travel posters along the moving walkway.
    kit.lightbox((167.4,68.328,F2+1.886),9.72,2.374,(0,-1),
                 'dom_lit_financier',depth=.138,trim=.026)
    block(162.54,68.258,172.26,68.4,F2)
    for x in (163.,166.,169.,172.):
        box((x,68.257,F2+.348),(.046,.285,.048),TRIM)
    tube((162.778,68.116,F2+.348),(172.222,68.116,F2+.348),.026,SILVER,8)
    block(162.777,68.089,172.223,68.263,F2)
    suspended(218.55,63,(-1,0),'gates','bags',3.96,.562,3.06,4.05)
    suspended(265.48,63,(-1,0),'gates_right','bags',4.56,.633,3.04,4.05)
    suspended(269.4,52.2,(0,1),'gates_left','bags_left',4.22,.621,3.04,4.05)
    suspended(304.52,49.92,(-1,0),'market','bags_right',3.83,.591,3.04,4.05)
    for i,(x,key) in enumerate(((184.4,'bake'),(203.1,'sky'),(231.,'route'),(251.4,'kansai'))):
        box((x,68.336,F2+2.035),(6.04,.126,1.89),BRONZE)
        sign((x,68.267,F2+2.035),5.914,1.746,(0,-1),'dom_panel_'+key)
        block(x-3.02,68.267,x+3.02,68.4,F2)
    for x in (283.,302.3):
        box((x,54.934,F2+1.919),(3.68,.132,1.581),TRIM)
        sign((x,54.859,F2+1.919),3.558,1.437,(0,-1),'dom_panel_map')
        block(x-1.84,54.859,x+1.84,55.,F2)
    belts('out',[(197.2,OUTBOUND),(240.4,OUTBOUND)],UNIT,1,-1)
    belts('in',[(197.2,INBOUND),(240.4,INBOUND)],UNIT,-1,1)
    # Both the four-language post and the comb stay in frame at 16:10.
    spot('domWalk','2F · 国内线步道',172.65,66.976,F2,96,-5)


WALL_MAT='wall:E3E0DB'
BRONZE='metal:A27650'


def build():
    _gallery()
    _return_side()
