"""Continuous 3F route with separate openings for stairs and train platforms.

Dimensions and provenance in wingin.py. The walking passage narrows where
the original hall, its retaining columns and the inner line converge.
The historical South Wing photographs Kansai-AA-3462/3466 show the
green tubular handrail, glazed screen, round wall lamps and blue panel
at the station return. The old gate numbers are not used as assignments.
https://economytraveller.com/kansai-international-airport-osaka-good-know/
"""
from math import cos, sin, pi
import kit
from kit import batch, box, beam, block, tube, quad, sign, duplicate, spot
from airside import U, STOPS
from wingin import (ALLOY, BACK, FRONT, JOIN, STEEL, WHITE, MIST, SEAL,
                    GLASS, LAMP, _deck, _screen, _suspended)
from wingin_stairs import openings

NECK=80.22
FIRST,LAST=151.2,835.2
INNER=133.74
STONE='floor:9B9C98'


def gaps(side):
    return sorted([*openings(side),*((x+23.54,x+28.51) for x in STOPS[1:])])


def _main(side):
    batch('wingin.link.'+str(side),219)
    a,b,c=side*JOIN,side*INNER,side*FIRST
    _deck(a,b,NECK,86.50,STONE)
    _deck(b,c,NECK,BACK,STONE)
    _screen((a,NECK),(c,NECK),ends=(True,False))
    _screen((a,NECK),(a,86.75),glass=False)
    _screen((b,BACK),(b,86.58))
    _screen((b,BACK),(c,BACK),glass=False)
    _screen((c,FRONT),(c,NECK))
    # The station itself already has a continuous 15.68 m soffit.
    kit.continuous_x(((a+c)/2,(NECK+BACK)/2,U+3.17),
                     (FIRST-JOIN,BACK-NECK,.20),MIST)
    kit.continuous_x(((a+b)/2,(BACK+82.785)/2,U+3.17),
                     (INNER-JOIN,82.785-BACK,.20),MIST)
    _suspended((a+b)/2,84.93,2.625,(0,-1),3.22,'wingin_lit_transfer_up',8)
    batch('wingin.lights.link.'+str(side),79)
    for j in range(5):
        box((side*(131.76+4.32*j),81.17,U+3.042),(2.933,.234,.056),LAMP)
    box(((a+b)/2,83.55,U+3.042),(2.32,.234,.056),LAMP)


def _passage(side):
    tag='n' if side<0 else 's'
    batch('wingin.spine.'+tag,560)
    a,b=side*FIRST,side*LAST
    kit.walk(min(a,b),FRONT,max(a,b),BACK,U)
    _screen((b,FRONT),(b,BACK))
    block(min(a,b),FRONT-.07,max(a,b),FRONT+.13,U)
    last=FIRST
    for start,end in gaps(side)+[(LAST,LAST)]:
        l,r=sorted((side*last,side*start))
        block(l,BACK-.070,r,BACK+.052,U)
        if end>start:
            for jamb in (side*start,side*end):
                block(jamb-.046,BACK-.076,jamb+.046,BACK+.076,U)
        last=end
    x=-472.3 if side<0 else 786.85
    label='北翼中间站到达连廊' if side<0 else '南翼先端站到达连廊'
    spot('wingin_'+tag+'_gallery',label,x,80.77,U,-90*side,0)


def build():
    _equipment()
    for name,draw in (('gallery',_bay),('rib',_ribs),('lights.gallery',_lamp_pair)):
        kit.prototype('wingin.'+name)
        draw()
    for side in (-1,1):
        _main(side)
        _passage(side)
        _envelope(side)
        _signs(side)
        for index in range(3):
            _bank(side,index)


# IESJ 1995, fig.14, gives 7.2 m between pairs of up/down lights,
# 3.5 m mounting height and a 9.6 m reference ceiling. The original
# section shares the full departure hall volume. This return on the
# opposite side of the tracks gets a lower independent fitted vault.
PITCH=7.2
ARCH=((77.79,2.635),(78.26,3.195),(78.94,3.772),(79.69,4.178),
      (80.48,4.436),(81.28,4.577),(82.12,4.628))
FRAME='metal:DEE0DA'
SOFFIT='wall:DFDFD8'
GREEN='277360'


def _vault(y):
    """Return the inner sheet height at a particular sign hanger."""
    for (a,h),(b,k) in zip(ARCH,ARCH[1:]):
        if a<=y<=b:return h+(k-h)*(y-a)/(b-a)
    raise ValueError(f'Hanger outside the curved roof at {y}')


def _bay():
    """Standing seams, lower curved chord, glazed side and apron spandrel."""
    w=PITCH
    p=FRONT
    def run(y,z,width,height,mat):
        kit.continuous_x((w/2,y,U+z),(w,width,height),mat)
    run((BACK+FRONT)/2,-.21,BACK-FRONT,.42,STONE)
    # Folded roof. The two skins have opposite winding and no hidden caps.
    for (y,h),(v,k) in zip(ARCH,ARCH[1:]):
        quad((0,y,U+h),(0,v,U+k),(w,v,U+k),(w,y,U+h),SOFFIT)
        quad((0,y,U+h+.14),(w,y,U+h+.14),(w,v,U+k+.14),(0,v,U+k+.14),
             'roof:AAB7BB')
    run(77.795,2.683,.102,.254,ALLOY)
    run(82.084,4.683,.076,.173,ALLOY)
    quad((0,p,U+.113),(w,p,U+.113),(w,p,U+3.195),(0,p,U+3.195),GLASS)
    run(p,.062,.195,.124,ALLOY)
    run(p,3.141,.14,.114,FRAME)
    tube((0,p+.088,U+.946),(w,p+.088,U+.946),.031,GREEN,8,caps=(False,False))
    run(p+.081,.153,.073,.037,STEEL)
    run(p,-.248,.241,.454,'metal:889AA1')
    # The 2F wall top and this cantilever have distinct elevations.
    run(80.217,-.772,.348,.724,'metal:91A0A6')
    run(79.814,-.482,.293,.124,STEEL)
    for x in (0.,3.60):
        beam((x,p-.007,U+.114),(x,p-.007,U+3.105),.077,.079,FRAME)
    for x in (1.80,5.40):
        beam((x,p,U+.114),(x,p,U+3.115),.036,.055,STEEL)
    # Two slightly offset braces below the arch remain readable in profile.
    beam((0,78.317,U+2.98),(w,82.012,U+4.056),.081,.081,FRAME)
    beam((w,78.317,U+2.91),(0,82.012,U+3.973),.079,.079,FRAME)
    box((0,81.945,U+4.003),(.235,.136,.281),FRAME)


def _ribs():
    w=PITCH
    for j,((y,h),(v,k)) in enumerate(zip(ARCH,ARCH[1:])):
        beam((0,y,U+h-.111),(0,v,U+k-.111),.134,.165,FRAME)
        # Parallel sheet grooves face the floor, clear of the roof.
        for t in (.33,.67):
            u=y+t*(v-y)
            z=U+h+t*(k-h)-.004
            quad((0,u,z),(0,u+.012,z+.012*(k-h)/(v-y)),
                 (w,u+.012,z+.012*(k-h)/(v-y)),(w,u,z),'B7BAB7')
    for p in ((0,78.366,U+.05),(0,78.366,U+3.071)):
        box(p,(.128,.171,.095),STEEL)
    tube((0,78.319,U+.084),(0,78.319,U+3.11),.068,FRAME,8,caps=(False,False))
    lower=(0,78.31,U+1.924)
    apex=(0,79.915,U+_vault(79.915)-.111)
    joint=tuple(a+.55*(b-a) for a,b in zip(lower,apex))
    tube(lower,apex,.053,FRAME,7,caps=(False,False))
    tube((0,78.31,U+2.338),joint,.036,FRAME,6,caps=(False,False))
    for t in (0,1.80,3.6,5.40):
        box((t,FRONT+.063,U+.899),(.042,.106,.052),STEEL,caps=(True,False))
        quad((t,FRONT+.097,U+.002),(t+.007,FRONT+.097,U+.002),
             (t+.007,BACK-.06,U+.002),(t,BACK-.06,U+.002),'838787')
    for y in (FRONT+.288,BACK-.265):
        quad((0,y,U+.002),(w,y,U+.002),(w,y+.014,U+.002),(0,y+.014,U+.002),'747E7D')
    # A short diagonal brace carries the outer edge of the cantilever.
    beam((0,78.318,U-.492),(0,80.141,U-1.039),.131,.165,STEEL)


def _lamp_pair():
    """A wall arm with a warm downlight and an indirect uplight."""
    box((3.60,81.972,U+3.486),(.627,.079,.23),FRAME)
    for k in (-1,1):
        x=3.60+k*.177
        box((x,81.818,U+3.477),(.063,.302,.088),ALLOY)
        y,z=81.598,U+3.482
        tube((x,y,z-k*.089),(x,y,z+k*.089),.14,'metal:DFDBC9',8,
             caps=(True,False))
        # One luminous face per lamp, with an annular metal bezel.
        # The cooker uses only the downward aperture for direct light.
        h=z+.089*k
        def rim(r):
            return [(x+r*cos(i*pi/4),y+r*sin(i*pi/4),h) for i in range(8)]
        outside,inside=rim(.14),rim(.12)
        for i in range(8):
            quad(*((outside[i-1],outside[i],inside[i],inside[i-1]))[::k],STEEL)
        kit.cur.add(inside,[tuple(range(8))[::k]],LAMP)


def _end(x,main):
    bottom=3.07
    if main:
        # Close the head above the narrower, flat main-hall neck.
        box((x,79.24,U+3.102),(.115,1.96,.086),FRAME)
        box((x,81.14,U+3.156),(.115,1.84,.172),FRAME)
    for (a,h),(b,k) in zip(ARCH[1:],ARCH[2:]):
        quad((x,a,U+bottom),(x,b,U+bottom),(x,b,U+k),(x,a,U+h),GLASS)
        beam((x,a,U+h),(x,b,U+k),.071,.288,FRAME)
    # Roof and deck have open longitudinal ends. The fascia closes them
    # only at the two free ends, not at every repeated structural bay.
    if not main:
        box((x,(BACK+FRONT)/2,U-.244),(.092,BACK-FRONT,.48),ALLOY)
    else:
        box((x,(NECK+FRONT)/2,U-.244),(.092,NECK-FRONT,.48),ALLOY)


def _back(side):
    """Full-depth jambs and separate lintels. No wall behind a doorway."""
    tag='n' if side<0 else 's'
    last=FIRST
    for k,(start,end) in enumerate(gaps(side)+[(LAST,LAST)]):
        # Long walls are frustum culled in chunks near station returns.
        count=int((start-last)/55.)+1
        for j in range(count):
            l=last+j*(start-last)/count
            r=last+(j+1)*(start-last)/count
            p=side*(l+r)/2
            batch(f'wingin.back.{tag}.{k}.{j}',348)
            kit.continuous_x((p,BACK,U+2.309),(r-l,.102,4.618),WHITE)
            kit.continuous_x((p,BACK-.008,U+.068),(r-l,.122,.136),ALLOY)
            # Narrow shadows in the pale panelled service wall.
            for h in (1.881,3.091):
                quad((l*side,82.006,U+h),(r*side,82.006,U+h),
                     (r*side,82.006,U+h+.009),(l*side,82.006,U+h+.009),'B9BCB9')
            n=max(1,round((r-l)/1.80))
            for t in range(n):
                u=side*(l+t*(r-l)/n)
                quad((u,82.006,U+.137),(u+.009*side,82.006,U+.137),
                     (u+.009*side,82.006,U+4.58),(u,82.006,U+4.58),'C0C3C0')
        if start<end:
            u=side*(start+end)/2
            box((u,BACK,U+3.84),(end-start,.102,1.556),WHITE)
            box((u,BACK,U+3.044),(end-start,.133,.052),STEEL)
            for v in (start,end):
                box((v*side,BACK,U+1.535),(.089,.147,3.07),STEEL)
        last=end


def _envelope(side):
    tag='n' if side<0 else 's'
    batch('wingin.gables.'+tag,398)
    _end(FIRST*side,True)
    _end(LAST*side,False)
    for i in range(round((LAST-FIRST)/PITCH)):
        u=side*(FIRST+(i+(side<0))*PITCH)
        duplicate('wingin.gallery',(u,0,0),477)
        duplicate('wingin.rib',(u,0,0),141)
        duplicate('wingin.lights.gallery',(u,0,0),116)
    _back(side)


def _direction(right):
    return 'wingin_way_arrive_'+('right' if right else 'left')


def _signs(side):
    """Directions refer to the viewer. A two-sided arrow must reverse."""
    tag='n' if side<0 else 's'
    batch('wingin.guides.'+tag,141)
    _suspended(side*133.09,81.137,2.605,(side,0),1.659,_direction(side>0),5.5)
    _suspended(side*131.76,94.45,2.615,(0,-1),2.841,_direction(side<0),5.5)
    # Direction of travel seen on passing through each stair doorway.
    for a,b in openings(side):
        x=(a+b)/2
        target=min(STOPS[1:],key=lambda s:abs(x-s-26.025))+26.025
        _suspended(side*x,79.52,2.682,(0,1),2.66,_direction(side*(target-x)<0),
                   5.5,roof=_vault)
    for k,stop in enumerate(STOPS[1:]):
        batch('wingin.corner.'+tag+str(k),141)
        at=side*(stop+26.025)
        _suspended(at,80.43,2.66,(side,0),2.893,_direction(side>0),5.5,
                   back=_direction(side<0),roof=_vault)
        # Blue wall-mounted marker at the bend, as photographed at Stop 2.
        edge=side*(stop+28.51)
        box((edge-side*.067,83.282,U+1.487),(.045,1.938,2.153),SEAL)
        sign((edge-side*.093,83.282,U+1.487),1.89,2.10,(-side,0),'wingin_panel_shuttle')
        block(edge-.096,82.313,edge+.096,84.251,U)
        _suspended(side*(stop+6.27),87.89 if k else 93.36,2.62,
                   (side,0),2.251,'wingin_way_arrive_up',5.5)
    # Sparse reassurance boards are visible to a walker headed to the
    # terminal. Their backs do not promise travel between remote stations.
    for i,p in enumerate((177.9,260.7,343.5,411.9,505.5,577.5,649.5,717.9)):
        batch(f'wingin.way.{tag}.{i}',112)
        _suspended(p*side,80.392,2.729,(side,0),2.631,
                   'wingin_way_arrive_up',5.5,roof=_vault)


def _stanchion():
    black='metal:34363B'
    for z,h,r in ((0,.027,.139),(.027,.041,.115),(.068,.038,.064),
                  (.106,.606,.022),(.712,.052,.029),(.764,.055,.046)):
        tube((0,0,z),(0,0,z+h),r,black,9,caps=(False,True))
    for k in (-1,1):
        box((0,k*.033,.707),(.016,.036,.031),STEEL)


def _rope(x,y,z,u,v):
    # Short removable links at the queue ends, open across the reader.
    def pt(t):
        return x+(u-x)*t,y+(v-y)*t,z+.707-.632*t*(1-t)
    for j in range(8):
        tube(pt(j/8),pt((j+1)/8),.008,'E1E2DC',5,caps=(False,False))


def _bank(side,index):
    """Shared immigration/customs machines on the 3F arrival route.

    The airport overview says 'arrival shuttle stations'. Use the more
    specific Osaka Customs plan and its South Midway exception, rather
    than placing a bank at every portal.
    https://www.customs.go.jp/osaka/kanku_t1_tetsuzuki.pdf#page=4
    https://www.customs.go.jp/osaka/news/news_pdf/gyoseikon_shiryou2_kanshi.pdf#page=8
    Banks and roped returns follow the 2025 photos. Counts are estimates.
    """
    if side>0 and index==1:return
    tag=('n' if side<0 else 's')+str(index)
    if index:
        x,y,d,n,pitch=side*(STOPS[index]+32.645),78.822,1,4,1.201
    else:
        x,y,d,n,pitch=side*131.96,94.135,-1,3,.961
    batch('wingin.queue.'+tag,67)
    for i in range(n):
        p=x+(i-(n-1)/2)*pitch
        duplicate('wingin.kiosk.'+str(d),(p,y,U),87)
        block(p-.36,y-.348,p+.36,y+.348,U)
    # Keep the end posts clear of the high glass foot and the waist rail.
    for t in (-1,1):
        u=x+t*n*pitch/2
        a,b=y-d*.111,y+d*.914
        for v in (a,b):
            duplicate('wingin.post',(u,v,U),59)
        block(u-.14,min(a,b)-.14,u+.14,max(a,b)+.14,U)
        _rope(u,a,U,u,b)
    if index:
        u=x-side*(n*pitch/2+.55)
        v=79.001
        # Scribe the four faces to the sloping ceiling. A rectangular
        # cap would stand proud of the exterior roof towards the apron.
        a,b=v-.351,v+.351
        for s in (-1,1):
            l=u+s*.27
            for p,q in ((a,78.94),(78.94,b)):
                quad(*((l,p,U+.69),(l,q,U+.69),(l,q,U+_vault(q)),
                       (l,p,U+_vault(p)))[::s],WHITE)
            y=v+s*.351
            quad(*((u-.27,y,U+.69),(u+.27,y,U+.69),(u+.27,y,U+_vault(y)),
                   (u-.27,y,U+_vault(y)))[::-s],WHITE)
        box((u,v,U+.358),(.555,.717,.716),MIST)
        box((u,v,U+.057),(.565,.726,.114),ALLOY)
        block(u-.296,FRONT,u+.296,v+.365,U)
        # The bottom of the printed panel clears the adjacent rope finial.
        for t in (-1,1):
            box((u+t*.279,v,U+1.71),(.022,.645,1.783),'metal:475261')
            sign((u+t*.294,v,U+1.71),.616,1.725,(t,0),'wingin_panel_kiosk')


def _equipment():
    # One shared design and matching tray/display artwork across all zones.
    import ingress_desks
    for d in (-1,1):
        kit.prototype('wingin.kiosk.'+str(d))
        ingress_desks._kiosk()
        if d<0:
            kit.cur.v[:]=[(-x,-y,z) for x,y,z in kit.cur.v]
    kit.prototype('wingin.post')
    _stanchion()
