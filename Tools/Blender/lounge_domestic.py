"""T1 domestic Lounge KANSAI, the single shared room over the south market.

ANA's old domestic room closed 25 October 2022. ANA, JAL and airport maps:
https://www.ana.co.jp/ja/jp/guide/lounge/domestic/kix/
https://www.jal.co.jp/ja-at/jal-experience-dom/lounge/kix.html
https://assets.kansai-airports.co.jp/fc684fa7-newdomesticarea.pdf#page=9
References/04_Station/ANA_Domestic/01_ana_8.jpg (lift, stairs, gates 25/26).

The photographed LOUNGE FLOOR MAP and close-ups of the phone alcove,
sockets, service wall and seating govern the interior, including its handedness:
https://torihikolife.com/kix-lounge-kansai
https://rtwtabizuki.com/airportlounge/15943/
https://saitoshika-west.com/blog-entry-8334.html (red belts, windows and soffit)
https://airportdays.net/kix-lounge-kansai-domestic/ (later 2026 cross-check).
The last set confirms the same furniture without the early acrylic screens.
Temporary concessions, launch flowers and movable partitions are omitted.

Plan registration, not a survey: the diagram's upper left (68,163) and lower
right (1485,697) correspond approximately to (331.6,38.1) and (367.9,21.6).
+X is south, -Y faces the domestic apron. Width and depth are fitted separately
to the existing 2F store entrance and real-size chair pitch. The paired flights,
two turns at the upper landing, floor heights, opaque plant plinth, underside
and non-public boundaries are estimates. Only vestibules of private rooms and
the lift landing doors are modelled. The two escalators are traversable.
The lift uses a direct two-stop transfer at the actual closed door fronts.
"""
from math import cos, sin, pi, sqrt
import kit
from kit import batch, beam, block, box, duplicate, lightbox, quad, sign, tube, walk
from terminal import F2, escalators

F = -4.8
H = 3.16
TOP = F+H
LOW, CY = 345.8, 40.95
HIGH = LOW-(F-F2)*sqrt(3)
N, S, A, L = (-1,0), (1,0), (0,1), (0,-1)
BLACK = '292932'
TRIM = 'metal:747478'
INOX = 'metal:BCBFBE'
BRASS = 'metal:C7B998'
WALL = 'wall:E8E4DC'
BOARD = 'wall:DCD7CC'
CHAR = 'wall:363438'
OAK = 'wall:D2B48E'
MAPLE = 'wall:CCB18A'
FRAME = 'metal:414044'
GLASS = 'glass:A7BFCA'
WHITE = 'F1EBE1'
WARM = 'light:FFF2DB'
COOL = 'light:FFF8ED'


def _zone(key, far=94):
    batch('lounge.dom.'+key, far)


def _array(key, positions, draw, far=46):
    """Bake the first item in place and reuse it with translation only."""
    u,v = positions[0]
    _zone(key, far)
    draw(u,v)
    for x,y in positions[1:]:
        duplicate('lounge.dom.'+key, (x-u,y-v,0), far)


def _part(x,y,h,w,d,t,mat,z=F,*,bottom=True,top=True):
    box((x,y,z+h+t*.5), (w,d,t), mat, caps=(bottom and h!=0,top))


def _surface(l,b,r,t,z,mat,down=False):
    assert l<r and b<t
    pts = ((l,b,z),(r,b,z),(r,t,z),(l,t,z))
    quad(*(pts[::-1] if down else pts),mat)


def _obstacle(x,y,w,d,z=F):
    block(x-w*.5,y-d*.5,x+w*.5,y+d*.5,z)


def _wall(a,b,c,d,mat=WALL,*,w=.14,z=F,h=H,skirt=True):
    """An axis-aligned centreline. Include the kick strip in the collision."""
    assert (a==c) != (b==d)
    x,y = (a+c)*.5,(b+d)*.5
    u,v = abs(c-a) or w,abs(d-b) or w
    _part(x,y,0,u,v,h,mat,z,top=False)
    if skirt:
        u += .018 if a==c else 0
        v += .018 if b==d else 0
        _part(x,y,0,u,v,.083,TRIM,z)
    _obstacle(x,y,u,v,z)


def _lamp(x,y,h,r=.066,color=WARM):
    tube((x,y,h-.025),(x,y,h),r+.012,TRIM,10,caps=(True,False))
    tube((x,y,h-.029),(x,y,h-.025),r,color,10,caps=(True,False))


def _graphic(x,y,z,w,h,n,key):
    kind,art = key.split('_',1)
    sign((x,y,z), w,h,n, 'lounge_'+kind+'_dom_'+art)


def _flat_door(x,y,w,n,paint=BOARD,h=2.16,z=F):
    """Closed door in an opaque wall. The reference only shows the outer leaf."""
    a,b = n
    def part(l,t,s,d,u,col):
        _part(x-b*l+a*t,y+a*l+b*t,s,
              d if b else .027,.027 if b else d,u,col,z)
    part(0,.011,0,w+.075,h+.036,TRIM)
    part(0,.031,.012,w,h-.012,paint)
    part(w/2-.097,.06,.87,.042,.235,INOX)
    part(w/2-.14,.089,1.018,.156,.028,TRIM)
    # The face (including its plaque) and pull need different depths.
    # Protect just the short lever run at the extra 54 mm projection.
    for l,t,u,v in ((0,.0245,w+.075,.049),(w/2-.14,.074,.156,.057)):
        _obstacle(x-b*l+a*t,y+a*l+b*t,u if b else v,v if b else u,z)


def _flight():
    """Rotate just this 30° assembly about Z. All steps travel on axis 3, -X."""
    i,j = len(kit.world['ramp']),len(kit.world['block'])
    key = 'lounge.dom.flight'
    escalators(key,0.,0.,F2,LOW-HIGH,F,handrail='B92440',tread=1.24)
    kit.world['steps'][key][:2] = (3,LOW)
    m = kit._meshes[key]
    m.v = [(LOW-v,CY+u,h) for u,v,h in m.v]
    # Lettered tread noses and the continuously swept rails are shared
    # with T1. These steps are dark grey rather than the lobby silver.
    for k,col in enumerate(m.m):
        if col.startswith(('up:','down:')):
            m.m[k] = col.replace('69747A','404248').replace('48525B','282931')
    for r in kit.world['ramp'][i:]:
        r[0],r[1],r[3],r[4] = LOW-r[1],CY+r[0],LOW-r[4],CY+r[3]
    for r in kit.world['block'][j:]:
        r[:4] = LOW-r[3],CY+r[0],LOW-r[1],CY+r[2]


def _landing(x,s,z):
    # The yellow strips, posts and steel hoops follow th_IMG_7775.
    # The signed upper and lower approaches each have an unobstructed lane.
    y = CY-s*.95
    for side in (-1,1):
        u = CY+side*.95
        _part(x+s*1.644,u,.001,.318,1.168,.009,'D9AC34',z,bottom=False)
        for i in range(11):
            _part(x+s*1.644,u+(i-5)*.102,.010,.188,.036,.009,'EDC653',z,bottom=False)
        c = x+s*2.33
        ok = s==-side
        tube((c,u,z+.001),(c,u,z+.004),.289,
             '318765' if ok else 'C54A41',20,caps=(False,True))
        if ok:
            _part(c+s*.058,u,.004,.21,.058,.003,WHITE,z,bottom=False)
            kit.tri((c-s*.19,u,z+.007),(c-s*.044,u-s*.145,z+.007),
                    (c-s*.044,u+s*.145,z+.007),WHITE)
        else:
            _part(c,u,.004,.063,.355,.003,WHITE,z,bottom=False)
    for v in (y-.742,y+.742):
        for t in (1.07,1.998):
            a = x+s*t
            tube((a,v,z),(a,v,z+.675),.032,INOX,8,caps=(False,False))
        tube((x+s*1.07,v,z+.675),(x+s*1.998,v,z+.675),.029,INOX,8)
        for i in range(1,6):
            a = x+s*(1.07+.154*i)
            tube((a,v,z+.116),(a,v,z+.675),.011,TRIM,5,caps=(False,False))
        tube((x+s*1.07,v,z+.116),(x+s*1.998,v,z+.116),.013,TRIM,6)
        a = x+s*2.045
        for h,r,dh,col in ((0,.089,.038,TRIM),(.038,.059,.307,INOX),
                           (.345,.06,.361,WHITE),(.706,.061,.02,BLACK),
                           (.726,.057,.076,INOX)):
            tube((a,v,z+h),(a,v,z+h+dh),r,col,10,caps=(False,h>.7))
        for h in (.418,.578):
            _graphic(a+s*.062,v,z+h,.084,.084,(s,0),'film_trolley')
        _obstacle((a+x+s*1.07)*.5,v,1.146,.175,z)


def _notice(x,y,z,n):
    """One low status insert and one higher A-board, as in the 2026 photos."""
    a,b = n
    tube((x,y,z),(x,y,z+.024),.178,TRIM,14,caps=(False,True))
    tube((x,y,z+.024),(x,y,z+.976),.016,INOX,9,caps=(False,False))
    _part(x,y,.945,.456 if b else .026,.026 if b else .456,.282,INOX,z)
    _graphic(x+a*.016,y+b*.016,z+1.086,.44,.263,n,'print_pass')
    _obstacle(x,y,.36 if a else .46,.46 if a else .36,z)
    # In the 2F approach photograph the larger board stands on the
    # left. The same notices are reversed at the 3F stone portal.
    u,v = x+b*.62,y+a*.62
    for d in (-1,1):
        for s in (-1,1):
            q,t = u+b*.194*d,v-a*.194*d
            # Front feet end at the lower rail. Rear braces meet the back
            # of the board higher up, clear of its printed face.
            h = .432 if s>0 else .958
            tube((q+a*s*.184,t+b*s*.184,z+.012),
                 (q-a*.022,t-b*.022,z+h),.014,TRIM,6)
            tube((q+a*s*.184,t+b*s*.184,z),(q+a*s*.184,t+b*s*.184,z+.022),
                 .023,BLACK,7,caps=(False,True))
    _part(u,v,.422,.608 if b else .041,.041 if b else .608,.947,TRIM,z)
    _graphic(u+a*.024,v+b*.024,z+.899,.595,.923,n,'print_rules')
    _obstacle(u,v,.39 if a else .61,.61 if a else .39,z)


def _lift(z,level):
    # The two landing fronts share one shaft. The closed doors stay
    # solid during the direct 2F/3F transfer registered in build().
    x,y = 328.56,32.53
    _part(x,y,0,1.63,.12,2.36,TRIM,z)
    for s in (-1,1):
        _part(x+s*.344,y+.066,.011,.678,.028,2.211,'metal:A9A8A5',z)
        _part(x+s*.766,y+.077,0,.104,.115,2.352,INOX,z)
    _part(x,y+.107,2.23,1.406,.098,.115,INOX,z)
    _part(x,y+.163,2.241,.256,.023,.094,BLACK,z)
    _graphic(x,y+.177,z+2.288,.179,.081,A,'lit_'+str(level))
    _part(x+1.011,y+.006,.852,.156,.034,.45,INOX,z)
    _part(x+1.011,y+.031,.978,.053,.018,.068,BLACK,z)
    _part(x+1.011,y+.043,1,.033,.007,.029,'light:E8D493',z)
    _part(x,y+.486,.001,1.08,.31,.014,'E4BE4E',z,bottom=False)
    for k in range(9):
        _part(x+(k-4)*.114,y+.486,.015,.037,.208,.008,'EDC951',z,bottom=False)
    _obstacle(x,y+.052,1.641,.233,z)
    _obstacle(x+1.011,y+.018,.156,.059,z)


def _lower():
    # The adjoining market owns everything from y=45 up. Its masked
    # facade continues at y=44.84 to either side of the 11.2 m opening.
    _zone('lower.shell',155)
    rects = ((341.,44.8,352.2,45.),(326.4,43.01,352.2,44.8),
             (326.4,32.45,331.6,43.01),(LOW,38.0,352.2,43.01),
             (344.12,38.0,LOW,38.89))
    for l,b,r,t in rects:
        if b==43.01:
            # A short run of the 2F pattern turns into the landing. The
            # alternating stone colours follow the photo; joints remain
            # aligned to the project's 1.2 m shader grid. Exact tiles vary.
            _surface(l,b,340.8,t,F2,'floor:BCB8B2')
            palette = ('888787','B6B4AF','BEBAB1','B3ADA5','A59E95','BBB7AF')
            for i in range(19):
                a = 340.8+i*.6
                for j,(v,w) in enumerate(((b,43.2),(43.2,43.8),(43.8,44.4),(44.4,t))):
                    color = palette[(i*19+j*7+i*j*5+i//2)%len(palette)]
                    _surface(a,v,min(a+.6,r),w,F2,'floor:'+color)
        else:
            _surface(l,b,r,t,F2,'floor:BEBAB1' if t==45. else 'floor:BCB8B2')
        walk(l,b,r,t,F2)
    # Conceal the drive heel, which goes below the usual .68 m slab.
    # Top of the service plinth terminates underneath the actual landing.
    box((339.30,40.95,F2-.783),(14.46,4.44,1.542),'wall:9CA0A3')
    _surface(326.4,32.45,344.12,44.8,F2-.68,'roof:A7A6A3',True)
    _surface(344.12,38.0,352.2,44.8,F2-.68,'roof:A7A6A3',True)
    _surface(341.,44.8,352.2,45.,F2-.68,'roof:A7A6A3',True)
    # The service deck seen at a grazing angle through the low glazed
    # return ends at the actual slab edge. No paper-thin overhang here.
    _surface(331.6,32.45,344.12,38.89,F2-.038,'roof:969DA0')
    for l,b,r,t in ((331.6,32.45,344.12,32.45),(344.12,32.45,344.12,38.),
                    (344.12,38.,352.2,38.)):
        quad((l,b,F2-.68),(r,t,F2-.68),(r,t,F2-.03),(l,b,F2-.03),TRIM)
    for a,b,c,d in ((326.4,32.45,326.4,44.8),(326.4,32.45,331.6,32.45),
                    (331.6,32.45,331.6,43.01),(331.6,43.01,HIGH,43.01),
                    (326.4,44.78,341.,44.78),(352.12,38.,352.12,45.),
                    (344.12,38.,344.12,38.89)):
        _wall(a,b,c,d,mat=BOARD if c==352.12 else WALL,z=F2,h=4.8)
    # A full-height glazed return next to the *up* lane.
    for i in range(5):
        a = 344.12+i*1.6
        quad((a+1.6,38.,F2+.093),(a,38.,F2+.093),
             (a,38.,F2+4.75),(a+1.6,38.,F2+4.75),GLASS)
        _part(a,38.,0,.084,.159,4.80,FRAME,F2,top=False)
    _part(348.12,38.,0,8.,.174,.095,FRAME,F2)
    _part(348.12,38.,4.747,8.,.171,.053,FRAME,F2,top=False)
    block(344.08,37.91,352.12,38.09,F2)
    for l,b,r,t in rects:
        # The market has a 163 mm roof edge at the shared y=45 seam.
        box(((l+r)/2,(b+t)/2,F2+4.8815),(r-l,t-b,.163),'roof:E8E6E1')
    _lift(F2,2)
    _zone('well',147)
    for y in (38.89,43.01):
        _wall(HIGH,y,LOW,y,w=.125,mat='wall:DFDEDA',z=F2,h=TOP-F2,skirt=False)
        block(HIGH,y-.067,LOW,y+.067,F)
    # Upper and lower landing closures, with a full 30° clear tunnel.
    _part(HIGH,40.95,.001,.142,4.016,F-F2-.012,BOARD,F2,top=False)
    _part(LOW+.075,40.95,4.8,.15,4.022,TOP-F2-4.8,BOARD,F2,top=False)
    for y in (CY-1.916,CY+1.916):
        beam((LOW,y,F2+.08),(HIGH,y,F+.08),.066,.162,INOX)
        a,b = sorted((y,38.956 if y<CY else 42.944))
        _surface(HIGH-.003,a,LOW+.003,b,F2,'metal:88888B')
    for t in (HIGH-.04,LOW+.04):
        for y in (CY-1.91,CY+1.91):
            _part(t,y,0,.08,.165,.095,TRIM,F if t<HIGH else F2)
    _zone('lower.return',76)
    for x,y in ((351.815,44.602),(345.982,43.152)):
        _part(x,y,0,.375,.239,4.795,'wall:333137',F2,top=False)
        _obstacle(x,y,.375,.239,F2)
    # The 2F sign is suspended under a white boxed return. Its back
    # stays inside the lounge envelope, behind the shared market seam.
    _part(346.25,44.545,3.479,3.052,.125,1.321,BOARD,F2,top=False)
    _part(346.25,44.545,3.479,3.13,.19,.049,WHITE,F2,bottom=False)
    for x in (349.577,349.799):
        tube((x,38.168,F2+2.854),(x,38.168,F2+4.8),.008,TRIM,6,caps=(False,False))
    box((349.688,38.168,F2+2.765),(.343,.095,.178),WHITE)
    _graphic(349.688,38.220,F2+2.765,.323,.161,A,'lit_escape')
    lightbox((346.25,44.545,F2+3.204),3.16,.55,A,'lounge_way_dom_entry',
             depth=.153,trim=.016)
    # A second blade at the end of the turning aisle, by the actual landing doors.
    lightbox((327.97,43.90,F2+2.939),1.482,.354,S,'lounge_way_dom_lift',
             depth=.095,trim=.014)
    for y in (43.42,44.38):
        tube((327.97,y,F2+3.114),(327.97,y,F2+4.8),.014,TRIM,7,caps=(False,False))
    _landing(LOW,1,F2)
    _notice(350.8,38.39,F2,A)
    batch('lounge.lights.dom.landing',109)
    for x in (328.0,330.32):
        for y in (34.02,37.64,41.1):
            _lamp(x,y,F2+4.8,.084,COOL)
    for x in (332.6,335.95,339.25,342.8):
        _lamp(x,43.83,F2+4.8,.086,COOL)
    for x in (346.79,349.04,351.04):
        for y in (39.07,42.14,44.0):
            _lamp(x,y,F2+4.8,.074,COOL)
    for i in range(4):
        # A recessed channel follows the incline above the handrail.
        x = HIGH+1.08+2.97*i
        h = TOP-(TOP-F2-4.8)*(x-HIGH)/(LOW-HIGH)-.051
        for y in (CY-1.72,CY+1.72):
            tube((x,y,h),(x,y,h+.102),.079,TRIM,8,caps=(False,False))
            _lamp(x,y,h,.078)


def _base():
    """External silhouette. No fictitious public rooms under the lounge."""
    _zone('base',860)
    # Solid strip behind the open service recess on the low side. Stop
    # below the boarded deck. Keep the service lane at y<=18 untouched.
    box((349.75,27.065,(-18.84+F-.54)/2),(36.17,10.83,F-.54+18.84),
        'wall:ACB3B4',caps=(False,False))
    box((328.56,31.37,(-18.84+F-.54)/2),(2.83,2.22,F-.54+18.84),
        'wall:B3B6B4',caps=(False,False))
    for z,t,col in ((-15.31,.54,'wall:8B9294'),(-14.71,.108,TRIM),
                    (F2-1.12,.78,'wall:C4C6C1'),(F2+3.534,.17,TRIM),
                    (F2+3.774,.424,'wall:CBD0CB')):
        box((349.75,21.61,z),(36.21,.113,t),col)
    for x in (326.93,337.69,346.61,351.68):
        box((x,44.075,(-18.84+F2-.68)/2),(.66,.66,F2-.68+18.84),
            'wall:ABAFAD',caps=(False,False))
    for x in (334.31,347.24,358.03,367.17):
        box((x,22.04,(-18.84+F-.54)/2),(.69,1.047,F-.54+18.84),
            'wall:BABEBB',caps=(False,False))
    # The slab and two external returns end on real cut edges at the well.
    for l,b,r,t in ((331.6,21.60,367.9,38.22),(326.4,32.45,331.6,38.22),
                    (326.4,38.22,HIGH,43.10)):
        box(((l+r)/2,(b+t)/2,F-.27),(r-l,t-b,.54),'metal:A2A5A6',caps=(True,False))
        box(((l+r)/2,(b+t)/2,TOP+.176),(r-l,t-b,.352),'roof:D9D9D5')
    # Sloping interior soffit below a closed, horizontal outer weather
    # deck. The hidden roof build-up is inferred; no roof access assumed.
    quad((HIGH,43.07,TOP),(LOW,43.07,F2+4.8),
         (LOW,38.83,F2+4.8),(HIGH,38.83,TOP),'roof:E2E2DF')
    box(((HIGH+LOW+.15)/2,40.96,TOP+.176),(LOW+.15-HIGH,4.28,.352),
        'roof:D9D9D5',caps=(False,True))
    box(((HIGH+LOW+.15)/2,38.52,(TOP+.352+F-.54)/2),
        (LOW+.15-HIGH,.60,TOP+.352-F+.54),'roof:D9D9D5')
    # The plant side opposite the passenger corridor is unoccupied.
    for x,y,w,d in ((349.75,38.17,36.3,.089),(349.75,21.64,36.3,.089),
                    (367.85,29.91,.089,16.62),(331.64,27.025,.089,10.85),
                    (329.,32.49,5.2,.089),(326.44,37.775,.089,10.65),
                    (330.12,43.06,7.44,.089)):
        box((x,y,TOP+.414),(w,d,.153),'metal:C3C8C8',caps=(False,True))
    for x,y,w,d in ((326.435,38.56,.063,12.24),(329.05,32.51,5.24,.063),
                    (352.14,41.39,.063,6.78),(333.72,44.72,14.56,.063)):
        box((x,y,F2-.341),(w,d,.674),'metal:909795')
    # No gaps through the opaque transition into the higher lift lobby.
    box((326.49,37.78,F2+5.58),(.16,10.65,1.56),BOARD,caps=(False,False))
    box((329.,32.501,F2+5.58),(5.02,.143,1.56),BOARD,caps=(False,False))
    # Exposed edges where the upper lift lobby steps away from the 2F return.
    for x,y,w,d in ((330.15,43.02,7.43,.15),(331.56,35.31,.15,5.63)):
        box((x,y,(F-.54+F2+4.963)/2),(w,d,F-.54-F2-4.963),BOARD,caps=(False,False))


def _floor():
    _zone('floor.tiles',128)
    # Partitioned finish, so the carpet cannot z-fight the porcelain floor.
    zones = [
        (339.62,24.52,345.07,30.92,'B2AEA4'),
        (345.47,24.52,350.1,30.92,'A9A49D'),
        (350.6,24.78,358.4,30.79,'B6ADA0'),
        (359.07,24.79,365.98,30.74,'A9A49E'),
        (339.37,21.60,367.90,22.995,'777277'),
        (345.39,32.19,354.14,34.42,'817C7D'),
        (338.26,34.32,345.39,38.22,'999393'),
    ]
    cols = sorted({331.6,367.9}|{v for rect in zones for v in (rect[0],rect[2])})
    for l,r in zip(cols,cols[1:]):
        b = 21.60
        for a,c,d,t,col in sorted(zones,key=lambda q:q[1]):
            if a<=l and d>=r:
                if c>b:
                    _surface(l,b,r,c,F,'floor:D4CCC0')
                b = t
        if b<38.22:
            _surface(l,b,r,38.22,F,'floor:D4CCC0')
    # Ambience derives soft footfall rectangles from batch bounds. Keep
    # the exposed porcelain in the intervening aisles out of those bounds.
    for i,(a,b,c,d,col) in enumerate(zones):
        batch('lounge.floor.carpet.dom.'+str(i),115)
        _surface(a,b,c,d,F,'floor:'+col)
    _zone('floor.lobby',93)
    for l,b,r,t in ((326.4,32.45,331.6,38.22),(326.4,38.22,HIGH,43.10)):
        if b==32.45:
            _surface(l,b,r,33.237,F,'floor:A7A29F')
            b = 33.237
            walk(l,32.45,r,b,F)
        _surface(l,b,r,t,F,'floor:DAD5CC')
        walk(l,b,r,t,F)
    walk(331.6,21.60,367.9,38.22,F)


def _glazing():
    """Opaque piers, one glass interface per bay, clerestory and escape rail."""
    _zone('window.dark',227)
    _wall(331.67,21.6,331.67,32.40)
    _wall(331.60,21.67,334.27,21.67,CHAR)
    _wall(331.6,38.145,367.91,38.145)
    _wall(367.83,26.03,367.83,38.075,CHAR)
    _wall(367.83,21.60,367.83,22.19,CHAR)
    _wall(367.23,21.67,367.90,21.67,CHAR)
    _wall(331.6,38.22,331.6,38.84)
    _wall(331.53,38.84,HIGH,38.84)
    _wall(HIGH-.048,38.84,HIGH-.048,38.93)
    _wall(326.48,32.45,326.48,43.10)
    _wall(326.55,43.03,HIGH,43.03)
    _wall(326.55,32.45,331.60,32.45)
    block(334.27,21.60,367.23,21.793,F)
    block(367.71,22.19,367.9,26.03,F)
    for x in (334.27,347.23,358.05,367.23):
        _part(x,21.995,0,.695,.778,H,CHAR,top=False)
        _obstacle(x,21.995,.695,.778)
    # Full-height -Y side. The middle pair of mullions bounds the
    # emergency exit, with no counter or wing seat across its passage.
    for l,r,n in ((334.27,343.97,5),(343.97,345.55,2),(345.55,347.23,1),
                  (347.23,358.05,6),(358.05,367.23,5)):
        w = (r-l)/n
        for i in range(n):
            x = l+i*w
            _part(x,21.724,0,.065,.132,H,FRAME,top=False)
            quad((x+w,21.67,F+.081),(x,21.67,F+.081),
                 (x,21.67,TOP),(x+w,21.67,TOP),GLASS)
        _part((l+r)*.5,21.712,0,r-l,.148,.086,FRAME)
        _part((l+r)*.5,21.727,2.617,r-l,.128,.065,FRAME)
    _part(344.76,21.754,2.155,1.582,.14,.073,FRAME)
    block(343.908,21.791,345.612,21.806,F)
    block(344.675,21.806,344.845,21.844,F)
    for x in (344.689,344.831):
        _part(x,21.825,.91,.027,.037,.365,INOX)
        for h in (.943,1.242):
            tube((x,21.67,F+h),(x,21.82,F+h),.013,TRIM,7,caps=(False,False))
    for x in (343.97,345.55):
        _part(x,21.74,0,.123,.132,2.208,FRAME)
    # Short return window beyond the two shared work tables.
    for i in range(2):
        y = 22.15+1.96*i
        quad((367.826,y,F+.082),(367.826,y+1.96,F+.082),
             (367.826,y+1.96,TOP),(367.826,y,TOP),GLASS)
        _part(367.791,y,0,.128,.074,H,FRAME,top=False)
    _part(367.785,24.1,0,.139,3.894,.087,FRAME)
    _part(367.791,24.1,2.617,.129,3.894,.066,FRAME)
    _part(367.79,26.033,0,.128,.074,H,FRAME,top=False)
    # Exterior maintenance/escape ledge and closely spaced vertical fins
    # seen beyond the seats, th_20221030_202747 and torihiko's night view.
    _part(350.737,21.045,-.16,33.456,1.11,.16,'roof:969DA0')
    _part(350.737,20.592,1.07,33.456,.091,.072,INOX)
    _part(350.737,20.592,.617,33.456,.053,.032,TRIM)
    def fins(x,y):
        for i in range(8):
            _part(x+i*.168,y,0,.031,.056,1.07,'metal:838B8F',top=False)
    _array('window.fins',[(334.022+i*1.344,20.592) for i in range(25)],fins,167)


def _entry():
    _zone('reception.face',71)
    _landing(HIGH,-1,F)
    _lift(F,3)
    # Pale mineral slabs meet the anodised open jamb. The only passage is
    # a continuous 1.43 m through the cut, with no backing behind the sign.
    _wall(331.60,32.52,331.60,35.10,'wall:B7AB96',w=.155,skirt=False)
    _wall(331.60,36.60,331.60,38.22,'wall:B7AB96',w=.155,skirt=False)
    _part(331.6,35.85,2.17,.155,1.50,H-2.17,'wall:B7AB96',top=False)
    # The limestone veneer starts above the skirting and terminates at
    # the jamb. The matching lintel leaves the frame reveal exposed.
    for j,(b,t) in enumerate(((32.535,35.072),(36.628,38.073))):
        _graphic(331.517,(b+t)/2,F+(H+.079)/2,t-b,H-.079,N,
                 'panel_portal' if not j else 'panel_stone')
        _part(331.496,(b+t)/2,0,.051,t-b,.077,INOX)
        block(331.517,b,331.60,t,F)
    _graphic(331.517,35.85,F+(H+2.213)/2,1.445,H-2.213,N,'panel_lintel')
    for y in (35.10,36.60):
        _part(331.59,y,0,.239,.053,2.211,BRASS)
        _obstacle(331.59,y,.239,.053)
    _part(331.59,35.85,2.164,.235,1.451,.048,BRASS)
    _part(331.60,35.85,.001,.171,1.446,.005,BRASS,bottom=False)
    _notice(331.182,34.63,F,N)
    # Low stainless cart rail and dark paving band beside the hoistway.
    # Interrupted in front of the doors, as in the entry photograph.
    for x,w in ((327.188,1.046),(330.571,1.619)):
        for side in (-1,1):
            u = x+side*(w/2-.14)
            tube((u,32.674,F),(u,32.674,F+.117),.018,INOX,8,caps=(False,False))
        tube((x-w/2,32.674,F+.129),(x+w/2,32.674,F+.129),.026,INOX,9)
        _obstacle(x,32.625,w,.157)
    # The 2026 photo shows a wide green landscape divided into four panels
    # over the white slat screen. This texture is a procedural interpretation.
    _part(329.98,38.282,0,3.241,.212,H,'wall:E4DFD8',top=False)
    _obstacle(329.98,38.181,3.245,.416)
    # The panel backs into a closed nib along the upper return.
    _part((331.60+HIGH)/2,38.501,0,HIGH-331.60,.550,H,BOARD,top=False)
    _obstacle((331.60+HIGH)/2,38.501,HIGH-331.60,.550)
    for i in range(23):
        _part(328.401+i*.143,38.131,0,.027,.176,H,WHITE,top=False)
    _part(329.94,38.015,.597,2.888,.065,1.692,FRAME)
    _graphic(329.94,37.979,F+1.443,2.884,1.689,L,'panel_forest')
    for i in (-1,0,1):
        _part(329.94+i*.721,37.976,.598,.005,.004,1.69,BLACK)
    # Public-facing gate corridor and the unmarked Room A and B dividers.
    _wall(331.60,32.51,333.94,32.51)
    _wall(333.94,32.445,333.94,33.71)
    _wall(333.87,33.71,334.61,33.71)
    _wall(334.61,30.68,334.61,33.779)
    _wall(331.74,30.682,335.59,30.682)
    # The corridor dogleg in the map really ends here. Close off Room A
    # at its threshold instead of leaving a view into unsupported interiors.
    _flat_door(335.065,30.756,.669,A,BOARD,2.10)
    _wall(335.525,21.79,335.525,30.675)
    _wall(335.59,30.03,339.277,30.03)
    _wall(339.342,21.79,339.342,30.096,BOARD)
    for i in range(5):
        _part(339.421,22.62+i*1.606,0,.021,1.598,2.72,'wall:E9E6DE')
    _part(339.421,25.832,2.725,.028,8.04,.035,TRIM)
    block(339.41,21.821,339.432,29.843,F)
    # Guest arrival, wall map and the scan counter seen through the portal.
    _part(334.03,38.070,1.235,.989,.013,.572,FRAME)
    _graphic(334.03,38.061,F+1.521,.972,.556,L,'panel_plan')
    _obstacle(334.03,38.0695,.989,.017)
    _part(336.915,36.94,0,2.373,2.15,.135,TRIM)
    _part(336.92,36.214,.135,2.481,.824,.846,BOARD,bottom=False,top=False)
    _part(335.988,37.279,.135,.617,1.302,.846,BOARD,bottom=False,top=False)
    _part(336.92,36.214,.981,2.561,.869,.054,'FAF6F0')
    _part(335.988,37.303,.981,.686,1.309,.054,'FAF6F0')
    _obstacle(336.92,36.932,2.569,2.306)
    for x,tint in ((336.086,'174374'),(337.435,'913742')):
        _part(x,36.040,1.035,.235,.224,.027,TRIM,bottom=False)
        _part(x,36.04,1.062,.134,.089,.121,BLACK,bottom=False)
        _part(x,36.02,1.183,.174,.148,.035,tint,bottom=False)
        _part(x+.265,36.378,1.035,.063,.078,.212,TRIM,bottom=False)
        _part(x+.265,36.365,1.193,.402,.039,.246,BLACK)
    _zone('entry.lighting.track',38)
    for x in (328.8,330.73):
        _part(x,35.39,H-.036,.041,4.46,.036,TRIM,top=False)
        for y in (33.62,35.42,37.23):
            tube((x,y,TOP-.201),(x,y,TOP-.038),.064,WHITE,9,caps=(True,False))
    batch('lounge.lights.dom.entry',67)
    for x in (328.8,330.73):
        for y in (33.62,35.42,37.23):
            tube((x,y,TOP-.207),(x,y,TOP-.202),.055,WARM,9,caps=(True,False))
    for x in (327.53,329.98,332.31):
        for y in (39.48,41.82):
            _lamp(x,y,TOP)
    for x in (327.11,329.64):
        _lamp(x,35.39,TOP,.071,COOL)


def _fids(x,y,n,z=F+2.093):
    a,b = n
    box((x,y,z),(.096,1.214,.691) if a else (1.214,.096,.691),BLACK)
    _graphic(x+a*.052,y+b*.052,z,1.173,.659,n,'lcd_departures')


def _services():
    """Phone and copier bay on the left, accessible WC and parents' room beyond."""
    _zone('services',66)
    _wall(338.24,34.37,338.24,38.085)
    _wall(338.31,34.37,340.877,34.37)
    _wall(340.90,36.014,340.90,38.085)
    _wall(343.006,34.37,345.40,34.37)
    _wall(345.401,32.316,345.401,38.084)
    _wall(343.048,36.221,345.331,36.221,BOARD)
    _wall(343.059,34.424,343.059,38.075,CHAR)
    # Doors flank the recess. No invisible collider across its entrance.
    _wall(340.91,34.42,340.91,36.019,BOARD)
    _flat_door(340.983,35.281,1.153,S,'wall:5E5D59')
    for y in (35.317,37.102):
        _flat_door(342.985,y,.97,N,'wall:534F4D')
        _graphic(342.9375,y,F+1.53,.213,.205,N,'panel_phone')
    _graphic(341.031,35.261,F+1.52,.21,.206,S,'panel_phone')
    for x,y,w,d in ((339.572,36.30,2.50,3.61),(344.201,36.26,2.223,3.612)):
        _obstacle(x,y,w,d)
    # White floor-standing copier with separate feeder and recessed output.
    _obstacle(342.45,37.306,.886,.863)
    for h,w,d,t,c in ((0,.61,.622,.089,BLACK),(.089,.681,.703,.591,'D9D6D0'),
                      (.68,.691,.691,.123,WHITE),(.803,.62,.632,.207,BLACK),
                      (1.01,.731,.69,.112,WHITE),(1.122,.677,.641,.081,BOARD),
                      (1.203,.584,.527,.033,'88837F')):
        _part(342.45,37.29,h,w,d,t,c,bottom=False)
    for i in range(3):
        _part(342.45,36.932,.225+.155*i,.646,.021,.146,'E9E8E1')
        _part(342.42,36.91,.317+.155*i,.218,.037,.014,TRIM)
    _part(342.635,36.982,1.048,.284,.125,.17,BLACK)
    _part(342.64,36.915,1.087,.207,.017,.098,'light:86BAD6')
    _part(342.182,37.029,.803,.103,.153,.207,WHITE)
    _part(342.915,37.27,.723,.312,.48,.043,BLACK)
    _part(342.976,37.29,.749,.215,.468,.019,WHITE)
    # Flight information above the light return wall.
    _fids(338.128,36.552,N, F+2.228)
    _fids(345.225,33.347,N)
    _obstacle(345.223,33.347,.100,1.214)
    _part(345.30,33.347,1.977,.06,.148,.242,TRIM)
    _wall(345.475,34.329,355.598,34.329,CHAR)
    _wall(354.063,32.442,354.063,34.314,CHAR)
    _wall(354.13,32.442,355.274,32.442,CHAR)
    _wall(356.55,32.442,361.4805,32.442)
    _wall(362.5065,32.442,366.864,32.442)
    _wall(366.853,32.45,366.853,38.075)
    _wall(354.484,34.396,354.484,38.075)
    # The diagram shows a short shared landing for the accessible WC.
    _wall(354.536,36.35,357.154,36.35)
    _wall(357.14,32.45,357.14,38.08)
    _flat_door(355.911,36.276,1.285,L,'wall:86857F')
    _flat_door(357.064,33.47,.829,N,BOARD)
    _wall(355.614,34.26,355.614,36.29,BOARD)
    _wall(361.4975,32.45,361.4975,36.379)
    _wall(362.5075,32.45,362.5075,36.379)
    _wall(361.5255,36.405,362.4985,36.405,WALL)
    # The unmeasured restroom vestibule is fitted to preserve a straight
    # 693 mm passage even at the projecting handles. Each frame sits
    # 21 mm into the reveal; the room lines retreat 79.5 mm per side.
    for x,n in ((361.5535,S),(362.4515,N)):
        _flat_door(x,34.18,.924,n,'wall:ACA69B')
    for x in (354.82,361.216):
        _part(x,32.039,2.063,.037,.677,.198,BLACK)
        for s in (-1,1):
            _graphic(x+s*.021,32.039,F+2.161,.634,.174,(s,0),
                     'panel_access' if x<357 else 'panel_rest')
    _part(367.41,32.45,0,1.003,.152,H,CHAR,top=False)
    _obstacle(367.41,32.45,1.003,.152)
    _flat_door(367.41,32.368,.81,L,CHAR)
    # Concealed rooms have sealed thresholds. Their private layouts
    # are deliberately absent from the navigable floor.
    for a,b,c,d in ((331.715,21.78,335.5,30.66),(331.718,30.66,334.606,32.503),
                    (333.939,32.501,334.61,33.71),(335.52,21.78,339.35,30.02),
                    (345.48,34.347,355.63,38.1),(354.56,36.39,357.12,38.075),
                    (357.117,32.447,361.5005,38.08),(362.4925,32.447,367.817,38.081),
                    (361.4305,36.381,362.5405,38.081)):
        block(a,b,c,d,F)
    _part(353.324,34.245,0,.954,.088,2.29,'wall:363435')
    _graphic(353.324,34.198,F+1.524,.401,.115,L,'panel_staff')
    _part(353.605,34.181,.95,.025,.074,.203,INOX)
    _part(353.52,34.139,1.085,.19,.051,.026,INOX)
    _obstacle(353.324,34.227,.954,.058)
    _obstacle(353.521,34.160,.194,.097)
    _part(353.31,34.228,2.513,.753,.119,.293,TRIM)
    for j in range(8):
        _part(353.31,34.16,2.525+.034*j,.745,.021,.016,INOX)
    _fids(351.923,34.212,L,F+2.421)
    _graphic(352.203,34.256,F+1.909,.495,.158,L,'print_announce')
    for x in (344.681,344.899):
        tube((x,21.904,TOP-.138),(x,21.904,TOP-.073),.008,TRIM,6,caps=(False,False))
    for x,y,n in ((344.79,21.904,A),(365.904,32.341,L)):
        box((x,y,TOP-.225),(.343,.091,.176),WHITE)
        _graphic(x,y+.049*n[1],TOP-.225,.321,.161,n,'lit_escape')


def _counter():
    """The single grey drinks recess in th_20221030_202739 and April 2023."""
    _zone('drinks.case',64)
    _obstacle(349.393,33.485,5.998,1.526)
    # The appliance bench runs to the return wall. Eliminate the
    # inaccessible slot between equipment and the dark rear panels.
    _part(349.393,33.905,0,5.95,.656,.902,CHAR,top=False)
    _part(349.393,33.924,.902,5.991,.642,.043,WHITE,bottom=False)
    # Individual cup shelves under a continuous ivory counter. The six
    # machines are arranged from the soft-drink end towards the return.
    _part(349.393,33.175,0,5.878,.745,.114,'343332')
    _part(349.393,33.175,.114,5.95,.802,.492,CHAR,bottom=False)
    _part(349.393,33.48,.606,5.95,.182,.284,'302F30',bottom=False)
    _part(349.393,33.17,.89,5.991,.866,.055,WHITE)
    for j in range(6):
        x = 346.92+j*.99
        for dx in (-.243,.243):
            _part(x+dx,32.765,.122,.478,.026,.465,'504D4A')
        _part(x-.491,33.171,.606,.024,.796,.284,'484543',top=False,bottom=False)
    _part(352.37,33.171,.606,.031,.796,.284,'484543',top=False,bottom=False)
    # Recessed return immediately beside the stacked trays, visible on
    # the right of th_20221030_202739. The wall access door stays clear.
    _part(352.612,33.524,0,.438,1.432,.876,CHAR,top=False)
    _part(352.612,33.516,.876,.441,1.451,.041,'4E433C')
    _part(352.612,32.80,.048,.405,.018,.814,'4C4949')
    _part(352.612,33.038,.917,.221,.179,.007,INOX,bottom=False)
    _part(352.612,33.038,.924,.179,.143,.005,'171617',bottom=False)
    _part(352.612,33.54,.917,.433,.148,.301,FRAME,bottom=False)
    _part(352.612,33.447,1.162,.434,.062,.052,CHAR)
    _obstacle(352.612,33.504,.444,1.46)
    _part(352.184,33.034,.945,.392,.553,.214,BLACK)
    for j in range(8):
        _part(352.184,32.745,.956+.024*j,.394,.031,.012,'494748')
    _part(346.935,33.213,.945,.728,.604,1.229,'DDDDD7',bottom=False)
    _part(346.935,32.902,1.188,.63,.039,.915,INOX)
    _graphic(346.935,32.88,F+1.646,.599,.874,L,'lit_cooler')
    _part(346.931,32.897,1.057,.193,.031,.067,BLACK)
    for x in (347.645,348.108):
        _part(x,33.241,.945,.421,.539,.821,BLACK,bottom=False)
        _part(x,32.959,1.247,.413,.039,.508,'metal:ABAAA3')
        _part(x,32.921,1.45,.381,.047,.235,'252630')
        _part(x,32.898,.945,.397,.278,.041,INOX,bottom=False)
        for j in range(3):
            _part(x-.116+.116*j,32.899,1.488,.093,.011,.157,
                  ('B0563D','6C9666','D5AA42')[j])
        _part(x,32.888,1.201,.054,.152,.084,TRIM)
        for i in range(5):
            _part(x,32.795+.034*i,.986,.344,.019,.005,'6F7376',bottom=False)
        for i in range(4):
            _part(x,32.964,1.059+.026*i,.343,.017,.014,TRIM)
        _part(x,32.931,1.705,.174,.021,.019,WHITE)
    for x in (349.527,351.356):
        # Aluminium reveal, vertical status lamps and the two-piece
        # espresso spouts. The small interface artwork is representative.
        _part(x,33.296,.945,.566,.588,.831,BLACK,bottom=False)
        _part(x,33.178,1.776,.443,.289,.087,'5A5148',bottom=False)
        _part(x,33.178,1.863,.452,.298,.017,CHAR,bottom=False)
        _part(x,33.013,1.286,.541,.158,.467,'metal:A9A9A5')
        _part(x,32.925,1.314,.431,.021,.402,FRAME)
        _graphic(x,32.911,F+1.536,.366,.248,L,'lcd_coffee')
        _part(x,32.984,.985,.473,.061,.305,INOX)
        _part(x,32.979,.945,.544,.397,.042,TRIM,bottom=False)
        for i in range(7):
            _part(x,32.809+i*.036,.987,.422,.017,.006,FRAME,bottom=False)
        for side in (-1,1):
            _part(x+side*.255,32.971,.983,.041,.109,.760,INOX)
            for i in range(5):
                _part(x+side*.251,32.911,1.313+.085*i,.018,.016,.059,'light:DBF0F2')
            tube((x+side*.068,32.932,F+1.225),(x+side*.068,32.932,F+1.319),.025,INOX,8)
        tube((x,32.875,F+1.342),(x,32.928,F+1.342),.043,INOX,10)
    _part(350.448,33.274,.945,.575,.526,.872,'metal:BFC0B9',bottom=False)
    _part(350.448,33.002,1.133,.493,.072,.636,'metal:706F6B')
    _graphic(350.448,32.963,F+1.457,.418,.536,L,'lit_select')
    _part(350.448,32.987,.991,.091,.081,.055,TRIM)
    for x in (350.208,350.688):
        _part(x,32.959,1.147,.012,.019,.599,'light:CDE3E6')
    # Two serving bottles at the short end. Avoid text on any tiny label.
    for x,shade in ((348.586,'946436'),(348.833,'B89D63')):
        for h,r,t,col in ((.945,.05,.201,shade),(1.146,.027,.072,'846636'),
                          (1.218,.029,.022,'6D2823')):
            tube((x,33.046,F+h),(x,33.046,F+h+t),r,col,8,caps=(False,True))
        _part(x,32.996,.98,.079,.014,.115,'DDD1BA')
    def cup(xx,yy):
        tube((xx,yy,F+.606),(xx,yy,F+.693),.047,WHITE,10,caps=(False,True))
        tube((xx,yy,F+.693),(xx,yy,F+.704),.037,WHITE,8,caps=(False,True))
        for h in (.633,.678):
            tube((xx+.04,yy,F+h),(xx+.071,yy,F+h),.007,WHITE,5,caps=(False,False))
        tube((xx+.07,yy,F+.632),(xx+.07,yy,F+.679),.007,WHITE,5,caps=(False,False))
    _array('drinks.cups',[(a+.168*i,b) for a in (349.57,350.573,351.57)
                          for b in (32.854,32.987) for i in range(4)],cup,16)
    def tumbler(xx,yy):
        tube((xx,yy,F+.606),(xx,yy,F+.73),.036,'glass:CDDEE3',8,caps=(False,True))
        tube((xx,yy,F+.73),(xx,yy,F+.738),.033,'C7D2CE',8,caps=(False,True))
    _array('drinks.glasses',[(346.588+.98*j+i*.118,32.877) for j in (1,2)
                             for i in range(7)],tumbler,16)
    _zone('drinks.dishes',19)
    for x in (350.921,351.818):
        for i in range(7):
            z = F+.945+.014*i
            tube((x,32.936,z),(x,32.936,z+.014),.082,WHITE,10,caps=(False,True))
    _part(348.926,32.88,.945,.342,.224,.025,'473B31',bottom=False)
    for i in range(3):
        x = 348.811+.108*i
        tube((x,32.901,F+.97),(x,32.901,F+1.06),.039,WHITE,8,caps=(False,True))
    for j in range(12):
        a = 2*pi*j/12
        x,y = 348.421+.024*cos(a),32.826+.024*sin(a)
        beam((x,y,F+.948),(x+.032*cos(a),y+.032*sin(a),F+1.184),.004,.005,WHITE)
    tube((348.421,32.826,F+.945),(348.421,32.826,F+1.057),.038,INOX,10,caps=(False,True))


def _shape(path,width,material,bevel=.012):
    """Extrude a closed section in Y,Z across the width of a fabric shell.
    The two edge rings turn under the sides, avoiding hard-edged seat fronts.
    """
    xy = sum(v*b-u*h for (v,h),(u,b) in zip(path,path[1:]+path[:1]))
    if xy<0:
        path = path[::-1]
    n = len(path)
    pts,faces = [],[]
    for i,(u,k) in enumerate(((-width/2,bevel),(-width/2+bevel,0),
                              (width/2-bevel,0),(width/2,bevel))):
        for j,(v,h) in enumerate(path):
            a,b = path[j-1]
            c,d = path[(j+1)%n]
            r = sqrt((a-c)**2+(b-d)**2)
            pts.append((u,v-(d-b)*k/r,F+h+(c-a)*k/r))
            if i:
                s,t = (i-1)*n+j,(i-1)*n+(j+1)%n
                faces.append((s,t,t+n,s+n))
    faces += [tuple(reversed(range(n))),tuple(range(3*n,4*n))]
    kit.cur.add(pts,faces,material,n*3)


def _seat(name,x,y,turn,draw):
    """Discrete orientations share one mesh. Front is +Y before rotation."""
    key = 'lounge.dom.chair.'+name+str(turn)
    if key not in kit._meshes:
        parent = kit.cur
        kit.prototype(key)
        draw()
        if turn:
            c,s = (1,0,-1,0)[turn],(0,1,0,-1)[turn]
            kit.cur.v = [(c*u-s*v,c*v+s*u,z) for u,v,z in kit.cur.v]
        kit.cur = parent
    duplicate(key,(x,y,0),52)


def _sled():
    _shape([(.209,.412),(.247,.42),(.253,.459),(.232,.473),
            (-.131,.466),(-.159,.483),(-.234,.822),(-.258,.842),
            (-.294,.837),(-.298,.821),(-.213,.442),(-.186,.414)],
           .465,'8FBFC7')
    for s in (-1,1):
        x = s*.213
        for v,u in ((-.165,-.251),(.172,.247)):
            tube((x,v,F+.414),(x,u,F+.011),.009,'343038',6,
                 caps=(False,False))
        tube((x,-.254,F+.011),(x,.251,F+.011),.011,'343038',8)
    for y in (-.161,.164):
        beam((-.211,y,F+.408),(.211,y,F+.408),.022,.017,BLACK)


def _leg(x,y,u,v,h,w,d,col):
    """Saw a horizontal bottom onto a raked wooden or metal leg."""
    i = len(kit.cur.v)
    beam((x,y,F),(u,v,F+h),w,d,col)
    kit.cur.v[i:i+4] = [(a,b,F) for a,b,z in kit.cur.v[i:i+4]]


def _dining():
    _shape([(.161,.411),(.212,.429),(.221,.457),(.204,.475),(.136,.48),
            (-.156,.477),(-.204,.456),(-.197,.412)],.404,'344563',.013)
    _shape([(-.224,.579),(-.207,.607),(-.241,.805),(-.254,.821),
            (-.286,.815),(-.282,.77),(-.254,.591)],.425,'2A2828',.008)
    _part(0,0,.391,.408,.401,.024,'2D2A2B')
    for s in (-1,1):
        for d in (-1,1):
            _leg(s*.202,d*.211,s*.174,d*.163,.398,.031,.032,'302C29')
        beam((s*.169,-.179,F+.39),(s*.145,-.25,F+.767),.023,.034,'2B2826')


def _wing():
    # The lounge's low four-point chair has a deeply sloped seat and a
    # gently kicked-out headrest, distinct from the central tub armchairs.
    _shape([(.327,.367),(.374,.395),(.367,.472),(.323,.491),
            (-.096,.403),(-.161,.444),(-.304,.769),(-.357,1.119),
            (-.396,1.157),(-.47,1.144),(-.487,1.088),(-.404,.672),
            (-.281,.347),(-.217,.298),(-.086,.293),(.282,.324)],.632,'455D85',.025)
    for s in (-1,1):
        a = s*.259
        beam((a,-.19,F+.297),(a,.305,F+.349),.022,.022,'282731')
        # Low floating arm pads and black risers, visible in the window
        # row of the 2026 wide shot. Clear the adjacent writing ledges.
        beam((s*.284,-.091,F+.353),(s*.305,-.108,F+.589),.017,.022,FRAME)
        _part(s*.303,-.069,.585,.045,.338,.032,'455D85')
        for t,v,h in ((-.32,-.162,.308),(.363,.274,.346)):
            beam((s*.304,t,F+.016),(a,v,F+h),.021,.019,FRAME)
            tube((s*.304,t,F),(s*.304,t,F+.02),.017,'232125',7,caps=(False,False))


def _tub(color):
    # Lined, open-front box with narrow rolled bolsters and four black feet.
    _part(0,.004,.068,.655,.659,.256,color)
    _shape([(.327,.311),(.346,.334),(.348,.415),(.324,.441),
            (-.187,.442),(-.215,.422),(-.217,.337),(-.198,.311)],
           .496,color,.014)
    _shape([(-.20,.312),(-.185,.394),(-.23,.786),(-.273,.816),
            (-.339,.802),(-.343,.316)],.639,color,.013)
    for t in (-1,1):
        s = len(kit.cur.v)
        _shape([(.334,.304),(.335,.761),(.316,.793),(-.257,.802),
                (-.296,.751),(-.288,.304)],.079,color,.011)
        kit.cur.v[s:] = [(x+t*.291,y,z) for x,y,z in kit.cur.v[s:]]
        for v in (-.272,.284):
            tube((t*.272,v,F),(t*.272,v,F+.068),.025,'242125',6,caps=(False,False))


def _counter_chair():
    """A bent wood bow, two splayed supports and a round pale seat."""
    tube((0,0,F+.423),(0,0,F+.473),.209,'E9DDC8',14)
    tube((0,0,F+.403),(0,0,F+.423),.192,'654431',12,caps=(False,False))
    for k in (-1,1):
        for d in (-1,1):
            _leg(k*.189,d*.177,k*.133,d*.096,.411,.028,.034,'684638')
        beam((k*.138,-.125,F+.398),(k*.19,-.224,F+.774),.03,.029,'694638')
    pts,faces = [],[]
    for i in range(11):
        a = (i/10-.5)*1.96
        for r,h in ((.258,.699),(.289,.699),(.289,.779),(.258,.779)):
            pts.append((sin(a)*r,.007-cos(a)*r,F+h))
        if i:
            for j in range(4):
                u,v = 4*(i-1)+j,4*(i-1)+(j+1)%4
                faces.append((u,v,v+4,u+4))
    kit.cur.add(pts,faces+[(3,2,1,0),(40,41,42,43)],'734833',len(faces))


def _oak_top(x,y,h,w,d,t,r=0):
    """Veneered top with thin matching band, on real furniture geometry.

    The long grain follows each table in plan. The same laminate is
    reused on both orientations. Outside corners of desks have a radius.
    """
    if r:
        ring = []
        for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for i in range(3):
                a = (2*j+i)*pi/4
                ring.append((sx*(w/2-r)+r*cos(a),sy*(d/2-r)+r*sin(a)))
        n = len(ring)
        # Solid end bands take the curved edges. Leave one continuous
        # rectangular field of laminate inside those hardwood ends.
        sides = [(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
        caps = [tuple(reversed(range(n))),tuple(range(n,n+6)),tuple(range(n+6,2*n))]
        kit.cur.add([(x+u,y+v,F+z) for z in (h,h+t) for u,v in ring],sides+caps,MAPLE)
        ring = [ring[j] for j in (6,11,0,5)]
    else:
        ring = [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]
        _part(x,y,h,w,d,t,MAPLE,top=False)
    uv = [(.5+u/w,.5+v/d) if w>d else (.5+v/d,.5-u/w) for u,v in ring]
    kit.cur.uv[len(kit.cur.f)] = [(min(1,max(0,u)),min(1,max(0,v))) for u,v in uv]
    kit.cur.add([(x+u,y+v,F+h+t) for u,v in ring],[tuple(range(len(ring)))],
                'sign:lounge_film_dom_oak')


def _mobile_table(x,y,across,black):
    w,d = (1.23,.722) if across else (.722,1.23)
    _oak_top(x,y,.708,w,d,.039,.017)
    if black:
        for s in (-1,1):
            u,v = x+(.43*s if across else 0),y+(.43*s if not across else 0)
            _part(u,v,0,.065 if across else .648,.648 if across else .065,.032,BLACK)
            _part(u,v,.032,.049,.05,.676,BLACK,top=False,bottom=False)
        _part(x,y,.644,.888 if across else .053,.053 if across else .888,.064,BLACK,top=False)
    else:
        for s in (-1,1):
            u,v = x+(.306*s if across else 0),y+(.306*s if not across else 0)
            _part(u,v,0,.592,.059,.021,BLACK)
            _part(u,v,.021,.059,.602,.018,BLACK)
            tube((u,v,F+.021),(u,v,F+.708),.041,BLACK,8,caps=(False,False))
    for s in (-1,1):
        for t in (-1,1):
            u,v = ((x+s*.307,y+t*.578) if across else (x+t*.578,y+s*.307))
            angle = (2 if t>0 else 0) if across else (1 if t>0 else 3)
            _seat('dining' if black else 'sled',u,v,angle,_dining if black else _sled)
    _obstacle(x,y,1.238 if across else 1.756,1.756 if across else 1.238)


def _furniture():
    # Four light sled groups and four black dining groups. The map leaves
    # this whole area flexible, so no fixed screens / promotion displays.
    _zone('tables.flex',61)
    for j,(x,across) in enumerate(((340.87,False),(343.32,True),
                                   (346.24,False),(349.01,True))):
        for i,y in enumerate((26.11,29.393)):
            _mobile_table(x,y,across if i else not across,j>=2)
    # Five blue seats facing the windows. Keep x=343.97…345.55 free at the
    # emergency exit, including the removable triangular writing surfaces.
    for x in (340.02,341.035,342.05,343.065,346.278):
        _seat('wing',x,22.75,2,_wing)
        _obstacle(x,22.80,.658,.879)
        u,v = x+.355,22.182
        beam((u-.177,v,F+.0125),(u+.143,v,F+.0125),.025,.025,BLACK)
        beam((u,v-.171,F+.017),(u,v+.152,F+.017),.025,.024,BLACK)
        tube((u,v,F+.025),(u,v,F+.562),.018,BLACK,7,caps=(False,False))
        # Rounded three-corner ledge on a splayed cruciform foot.
        shape = [(-.198,.092),(-.201,.046),(-.114,-.116),(-.071,-.136),
                 (.20,-.095),(.22,-.064),(.013,.149),(-.034,.167)]
        faces = [(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)]
        kit.cur.add([(u+a,v+b,F+h) for h in (.562,.587) for a,b in shape],
                    faces+[tuple(reversed(range(8))),tuple(range(8,16))],WHITE)
        # The footwell is in use all the way to the window sill.
        block(x-.326,21.792,x+.576,22.389,F)
    # Seven rows perpendicular to the windows, with tan powered end tables
    # between alternate pairs. A back-to-back pair shares one divider.
    _zone('tables.sofa',53)
    for j,x in enumerate((351.875,353.994,356.113,358.232)):
        _part(x,27.774,0,.052,5.508,.824,OAK)
        for side in ((-1,1) if j<3 else (-1,)):
            u = x+side*.374
            v = 25.02
            color = '91BDC5' if j==1 else 'CFC7BB'
            key = 'teal' if j==1 else 'linen'
            for k in range(7):
                _seat(key,u,v+.334,1 if side<0 else 3,lambda:_tub(color))
                v += .668
                if k%2 or k==6:
                    continue
                _part(u,v+.133,0,.684,.263,.578,'wall:C5AD90')
                _oak_top(u,v+.133,.578,.694,.268,.029)
                # Flush black outlet plate under the front lip, as seen
                # in the armchair close-up. Its trim stays under the oak.
                _part(u+side*.342,v+.133,.505,.004,.222,.047,BLACK)
                for h in (-.081,-.047,.047,.081):
                    _part(u+side*.3455,v+.133+h,.523,.003,.017,.009,INOX)
                v += .266
            _obstacle(x+side*.348,27.774,.748,5.508)
    # Two oak worktables with five dark seats per long edge.
    _zone('tables.work',58)
    for x in (360.81,364.08):
        _oak_top(x,27.789,.716,1.236,5.068,.046,.057)
        for s in (-1,1):
            for d in (-1,1):
                _leg(x+s*.508,27.789+d*2.436,x+s*.443,27.789+d*2.211,
                     .719,.059,.059,'38363A')
            _part(x+s*.442,27.789,.644,.055,4.52,.072,FRAME,top=False)
            for i in range(-2,3):
                u,v = x+s*.813,27.789+i*.957
                _seat('dining',u,v,1 if s>0 else 3,_dining)
                _part(x+s*.55,v+.24,.762,.085,.142,.005,TRIM,bottom=False)
                _part(x+s*.55,v+.24,.767,.061,.119,.003,BLACK,bottom=False)
        _obstacle(x,27.789,2.208,5.085)
    # Twelve, nine and seven stools on the two perpendicular window fronts.
    _zone('tables.ledge',80)
    for a,b,n in ((347.89,357.49,12),(358.63,366.86,9)):
        w = (b-a)/n
        for j in range(4):
            _oak_top(a+(b-a)*(j+.5)/4,22.07,.736,(b-a)/4-.001,.537,.047)
        _part((a+b)/2,21.91,.61,b-a,.052,.126,'674B39',top=False)
        for j in range(n):
            x = a+w*(j+.5)
            _seat('walnut',x,22.542,2,_counter_chair)
            _part(x+.251,22.248,.783,.123,.06,.005,TRIM,bottom=False)
            _part(x+.251,22.248,.788,.107,.039,.003,BLACK,bottom=False)
        for j in range(5):
            _part(a+.092+j*(b-a-.184)/4,22.032,0,.052,.372,.736,FRAME,top=False)
        block(a,21.804,b,22.843,F)
    for j in range(3):
        _oak_top(367.325,26.529+(j-1)*2.2373,.736,.52,2.2363,.047)
    for i in range(7):
        y = 26.529+(i-3)*.887
        _seat('walnut',366.858,y,3,_counter_chair)
        _part(367.13,y+.23,.783,.059,.125,.005,TRIM,bottom=False)
        _part(367.13,y+.23,.788,.036,.107,.003,BLACK,bottom=False)
    for i in range(4):
        _part(367.338,23.372+i*2.053,0,.349,.051,.736,FRAME,top=False)
    block(366.559,23.156,367.633,29.89,F)
    # Inner corner between the two ledges, with no access from the aisle.
    block(366.86,22.18,367.705,23.156,F)


def _ceiling():
    # Pale acoustic strips with narrow black control joints. The dark soffit
    # is recessed over the drinks case. No luminous backing behind the LCDs.
    _zone('ceiling.lining',85)
    _part(349.779,33.304,H-.26,8.738,2.096,.256,CHAR)
    _part(349.779,32.23,H-.28,8.84,.108,.278,'wall:DCD7CE')
    _part(353.528,22.031,H-.08,28.45,.717,.078,CHAR)
    _part(367.392,24.19,H-.08,.865,3.587,.078,CHAR)
    for j in range(15):
        x = 340.58+j*1.864
        _part(x,27.249,H-.012,.013,9.652,.011,'72716E')
    for i in range(13):
        x = 340.776+i*2.093
        for y in (22.974,23.023):
            _part(x,y,H-.018,2.023,.026,.012,FRAME)
    for x in (341.63,347.16,352.73,358.37,363.97):
        for y in (26.317,30.308):
            _part(x,y,H-.029,.761,.77,.027,INOX)
            _part(x,y,H-.046,.685,.687,.019,'3E3F40')
            _part(x,y,H-.061,.606,.599,.015,'A6A6A2',top=False)
            _part(x,y,H-.077,.537,.53,.017,WHITE,top=False)
            _part(x,y,H-.085,.412,.417,.013,BOARD,top=False)
        for y in (24.97,29.036):
            _part(x+.18,y,H-.025,.204,.637,.023,TRIM)
            for j in range(6):
                _part(x+.107+j*.029,y,H-.035,.019,.611,.012,INOX)
    # The downlights are intentionally in an independent static batch.
    # Dark trim and air grilles do not contribute to the baked light set.
    batch('lounge.lights.dom.room',84)
    for x in (332.79,335.15,337.339):
        for y in (36.621,34.189,31.87):
            _lamp(x,y,TOP,.063)
    for x in (339.867,342.378,344.695,355.974,362.061):
        _lamp(x,35.038,TOP,.064,COOL)
    for j in range(11):
        x = 340.286+j*2.498
        for i,y in enumerate((23.819,26.85,29.249,31.384)):
            _lamp(x+.23*(i%2),y,TOP,.067,COOL)
    for i in range(5):
        x = 346.558+i*1.624
        _lamp(x,32.679,TOP-.26,.071)
    for j in range(7):
        _lamp(356.784+j*1.441,31.918,TOP,.049)


def _leaf(p,theta,tilt,rng):
    """A curved, ovate blade folded lightly along its midrib."""
    c,s = cos(theta),sin(theta)
    length = rng.uniform(.091,.151)
    width = length*rng.uniform(.188,.267)
    twist = rng.uniform(-.64,.64)
    curl = rng.uniform(.023,.045)
    bend = rng.uniform(.013,.054)
    def point(u,k):
        r = length*u*cos(tilt)
        v = k*width*sin(pi*u)**.68
        h = length*u*sin(tilt)+curl*sin(pi*u)-bend*u**3 + v*twist-.19*abs(v)
        return p[0]+c*r-s*v,p[1]+s*r+c*v,p[2]+h
    pts = [p]
    faces = [(0,1,2),(0,2,3)]
    for j,u in enumerate((.14,.39,.69,.91)):
        pts.extend(point(u,k) for k in (-1,0,1))
        if j:
            i = (j-1)*3+1
            faces.extend(((i,i+3,i+4,i+1),(i+1,i+4,i+5,i+2)))
    pts.append(point(1,0))
    faces.extend(((10,13,11),(11,13,12)))
    color = rng.choice(('34482C','304431','52683F','617647','425A35','778B4F'))
    kit.cur.add(pts,faces,color,len(faces))


def _ficus(x,y):
    # Bifurcating compact tree and pale, rounded planter by the short
    # window wall. The branches and leaf distribution are procedural.
    from random import Random
    rng = Random(87)
    profile = ((.134,0),(.143,.014),(.169,.041),(.196,.137),(.207,.228),
               (.193,.342),(.186,.353),(.171,.353),(.168,.325))
    n = 18
    pts = [(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n),F+h)
           for r,h in profile for i in range(n)]
    faces = []
    for j in range(len(profile)-1):
        for i in range(n):
            a,b = n*j+i,n*j+(i+1)%n
            faces.append((a,b,b+n,a+n))
    kit.cur.add(pts,faces,'B9AB96',len(faces))
    tube((x,y,F+.317),(x,y,F+.331),.172,'493C2C',16,caps=(False,True))
    p = (x,y,F+.322)
    for j,(dx,dy,h,count) in enumerate(((.023,.007,.594,1),(-.045,.021,.798,3),
            (-.013,-.008,1.092,0),(.047,-.035,1.262,3),(.016,.018,1.467,4),
            (-.011,.038,1.575,2))):
        u = (x+dx,y+dy,F+h)
        tube(p,u,.015-.0019*j,'63513B',7,caps=(False,False))
        for i in range(count):
            theta = 2*pi*i/count+2.39*j+rng.uniform(-.33,.33)
            r = rng.uniform(.112,.203) if j<5 else .082
            tip = (u[0]+r*cos(theta),u[1]+r*sin(theta),u[2]+rng.uniform(.077,.164))
            elbow = (.41*u[0]+.59*tip[0],.41*u[1]+.59*tip[1],u[2]+.041)
            tube(u,elbow,.0068,'645138',5,caps=(False,False))
            tube(elbow,tip,.0049,'7C6345',5,caps=(False,False))
            for k in range(3):
                phi = theta+(k-1)*1.72+rng.uniform(-.27,.27)
                q = (tip[0]+.062*cos(phi),tip[1]+.062*sin(phi),
                     tip[2]+rng.uniform(-.016,.061))
                tube(tip,q,.0026,'6D7544',4,caps=(False,False))
                for m in range(4):
                    _leaf(q,phi+m*1.59+rng.uniform(-.26,.26),rng.uniform(-.46,.73),rng)
        p = u


def _details():
    trees = [(367.21,30.71),(347.33,22.843),(339.013,31.107)]
    _array('greenery',trees,_ficus,43)
    _zone('safety',37)
    for x,y in trees:
        # Three narrow bands follow the foliage at body height. Keep
        # the corners open rather than boxing the entire crown.
        block(x-.241,y-.362,x+.270,y-.105,F)
        block(x-.324,y-.105,x+.351,y+.226,F)
        block(x-.286,y+.226,x+.199,y+.337,F)
    for x,y in ((346.862,22.626),(358.043,22.642)):
        _part(x,y,0,.213,.213,.041,BLACK)
        tube((x,y,F+.041),(x,y,F+.471),.087,'B23335',9,caps=(False,True))
        _part(x,y,.474,.144,.054,.051,BLACK)
        _part(x,y-.074,.135,.063,.041,.203,WHITE)
        tube((x,y,F+.49),(x-.093,y,F+.433),.013,BLACK,6,caps=(False,False))
        _obstacle(x,y,.213,.213)


def build():
    _flight()
    _lower()
    _base()
    _floor()
    _glazing()
    _entry()
    _services()
    _counter()
    _furniture()
    _ceiling()
    _details()
    # Leave both landings facing +Y, with a clear 40 cm step forward.
    kit.world.setdefault('elevators',[]).append([
        'loungeDomesticLift','国内线贵宾厅',
        [328.56,33.49,F2,0,-3],[328.56,33.49,F,0,-3]])
    kit.spot('loungeDomestic','3F · 国内线贵宾厅 KANSAI',341.66,31.694,F,116,-6.6)
