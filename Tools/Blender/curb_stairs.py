"""T1 central bridge, external stairs to the coach pavement.

https://www.maff.go.jp/aqs/sosiki/attach/pdf/address-21.pdf#page=1
From the railway take the escalator before entering the terminal, towards
stands 5/6. https://www.forth.go.jp/keneki/kanku/access/basyo.html
and its map01-2.gif show both outside escalators at the bridge throat.
https://quinniesodyssey.com/kix-to-kyoto-limousine-bus/
The view south from stop 8 shows dark red belts above white-lit glazing,
then open fixed treads with green handrails on the kerb side. The south
stair pairing, operating directions, landing details and dimensions are
estimates. Both escalators use the standard 30° pitch, joining the actual
in-scene floor levels.
"""
from math import cos, pi, sin, sqrt

import kit
from kit import batch, beam, block, box, quad, ramp, tri, tube, walk
from station import F as F2, G
from terminal import _balustrade

F1 = G+.537
EDGE, TOP = 10.95, 12.82
RUN = (F2-F1)*sqrt(3)
LOW = TOP+RUN
ESC, STAIR = -37.95, -39.48
ENDS = ((TOP,F2,-1), (LOW,F1,1))
# Offset the manual stair by less than half a metre at each end to keep
# the two public flights at a 276 mm going, with a 1.24 m rest between.
MANUAL = ((12.47,F2,-1), (24.75,F1,1))
JOIN = -38.739
SIDES = (-1,1)
COUNT = 30
PITCH = RUN/COUNT
BELT = '70332D'
DARK = 'metal:475153'
GREEN = 'metal:248654'
INOX = 'metal:C3C7C5'
SILL = 'metal:909A9E'
BACK = 'metal:576367'
SIDE = 'wall:B7BDBD'
LINER = 'metal:D2D5D2'
# A low return at the back of the inaccessible part under the stringers.
SCREEN = LOW-3.42*sqrt(3)


def _navigation(side):
    def close(a,p,b,q,z):
        x,u = sorted((side*a,side*b))
        block(x,p,u,q,z)
    x,u = sorted((side*EDGE,side*TOP))
    walk(x,JOIN,u,-37.01,F2)
    a,b = sorted((side*EDGE,side*MANUAL[0][0]))
    walk(a,-40.20,b,JOIN,F2)
    ramp(side*TOP,ESC,F2,side*LOW,ESC,F1,1.08,.49*side)
    points = _bus_profile()
    for (a,h),(b,z) in zip(points,points[1:]):
        if h!=z:
            ramp(side*a,STAIR,h,side*b,STAIR,z,1.09)
        else:
            p,q = sorted((side*a,side*b))
            walk(p,STAIR-.545,q,STAIR+.545,z)
            for s in SIDES:
                v,w = sorted((STAIR+.548*s,STAIR+.727*s))
                close(a-.41,v,b+.41,w,z)
    # The station guard continues along y=-37. Return the outer guard to
    # the new fixed stair, without stealing width from the through-bridge.
    close(EDGE-.063,-40.70,EDGE+.064,-40.104,F2)
    close(EDGE,-40.218,MANUAL[0][0]+.32,-40.105,F2)
    for ends,y,reach,inner,outer in ((ENDS,ESC,1.46,.541,.775),(MANUAL,STAIR,.651,.548,.731)):
        for x,z,d in ends:
            a,b = sorted((x+d*reach,x-d*.69))
            for sign in SIDES:
                p,q = sorted((y+sign*inner,y+sign*outer))
                close(a,p,b,q,z)
    # Leave the tall half open below the flights. The bounding wall ends
    # before the last risers so it cannot block an uphill foot at +0.24 m.
    close(SCREEN-.065,-40.206,MANUAL[1][0]-.69,JOIN,F1)
    close(SCREEN-.065,JOIN,LOW-.69,-37.174,F1)


def _channel(path,z,w,h,mat):
    """Mitred rectangular channel through square turns in a horizontal path."""
    normals = [kit.unit((y-v,u-x)) for (x,y),(u,v) in zip(path,path[1:])]
    ring = None
    for i,(x,y) in enumerate(path):
        a,b = normals[0] if i==0 else normals[-1] if i==len(path)-1 else (
            kit.add(normals[i-1],normals[i]))
        prev = ring
        ring = [(x+s*w*a*.5,y+s*w*b*.5,z+t*h*.5) for s,t in
                ((-1,-1),(1,-1),(1,1),(-1,1))]
        if prev is None:
            quad(*ring[::-1],mat)
        else:
            for j in range(4):
                quad(prev[j-1],prev[j],ring[j],ring[j-1],mat)
    quad(*ring,mat)


def _deck():
    # Omit the west and north faces shared with the station slabs. The
    # existing bridge fills x<=EDGE, the forecourt fills y>=-37.
    c,d = F2-1.12,F2
    end = MANUAL[0][0]
    for a,b,u,x in ((-40.20,JOIN,end,EDGE),(JOIN,-37.,TOP,end)):
        quad((EDGE,a,d),(u,a,d),(u,b,d),(EDGE,b,d),'floor:B6B7B5')
        quad((EDGE,b,c),(u,b,c),(u,a,c),(EDGE,a,c),SIDE)
        quad((x,a,c),(u,a,c),(u,a,d),(x,a,d),SIDE)
        quad((u,a,c),(u,b,c),(u,b,d),(u,a,d),SIDE)
    path = ((EDGE,-40.70),(EDGE,-40.16),(end,-40.16))
    for h,w,t,m in ((.089,.090,.171,SILL),(1.092,.079,.075,INOX)):
        _channel(path,F2+h,w,t,m)
    for (x,y),(u,v) in zip(path,path[1:]):
        quad((x,y,F2+.174),(u,v,F2+.174),(u,v,F2+1.055),(x,y,F2+1.055),
             'glass:mesh:B2B7B8')
    for x in (EDGE,end-.042):
        box((x,-40.16,F2+.55),(.076,.076,1.1),SILL,caps=(False,True))


def _underflight():
    # Side panels follow the incline, terminating at paving level under
    # the last steps. Running the whole underside as one folded channel
    # avoids extruding beams into the usable approach outside the stair.
    a,b = -38.697,-37.203
    x = LOW-1.10*sqrt(3)
    top = F2-1.10
    quad((TOP,a,top),(TOP,b,top),(x,b,F1),(x,a,F1),SIDE)
    for y,sign in ((a,-1),(b,1)):
        p = ((TOP,y,top),(x,y,F1),(LOW,y,F1),(TOP,y,F2))
        quad(*(p if sign<0 else p[::-1]),LINER)
        for i in range(1,9):
            u = TOP+i*1.01
            z = F2-(u-TOP)/sqrt(3)
            box((u,y+.002*sign,z-.70),(.014,.006,.783),SILL)
    s,t = SCREEN,LOW-1.08*sqrt(3)
    h = F1+2.34
    quad((s,b,F1),(s,a,F1),(s,a,h),(s,b,h),SIDE)
    for y in (a+.044,b-.044):
        tri((s,y,F1),(t,y,F1),(s,y,h),SIDE)
        box((s,y,F1+1.17),(.097,.091,2.34),SILL,caps=(False,False))
    box((s,(a+b)/2,F1+.092),(.109,b-a,.184),BACK,caps=(False,True))
    for i in range(1,4):
        box((s-.002,a+i*(b-a)/4,F1+1.24),(.016,.018,2.121),SILL)


def _carrier():
    # Reuse the curved newel, clear glazing and recessed channel of the
    # Canyon belts. Rotate the original downhill +Y sweep onto +X.
    start = len(kit.cur.v)
    for s in SIDES:
        _balustrade(-(ESC+s*.65),TOP,F2,LOW,F1,BELT)
    kit.cur.v[start:] = [(v,-u,z) for u,v,z in kit.cur.v[start:]]
    beam((TOP,ESC,F2-.367),(LOW,ESC,F1-.367),1.465,.372,SILL)
    for s in SIDES:
        y = ESC+s*.65
        beam((TOP,y,F2),(LOW,y,F1),.19,.399,INOX)
        beam((TOP,y,F2+.23),(LOW,y,F1+.23),.171,.025,BACK)
        for x,z,d in ENDS:
            box((x+d*.54,y,z),(1.137,.193,.39),INOX)
            box((x+d*.57,y,z+.278),(1.015,.184,.185),SILL)
            box((x+d*1.099,y,z+.245),(.218,.205,.666),BACK)
    for x,z,d in ENDS:
        # Cover the full swept tread range at both combs, with an apron
        # overlapping the edge of the landing plate by a few millimetres.
        high = d<0
        box((x+d*.65,ESC,z+.006),(1.314,1.431,.012),SILL,caps=(False,True))
        a,b = .004,PITCH*(.52 if high else .502)
        box((x-d*(a+b)/2,ESC,z-(.008 if high else .01625)),
            (b-a,1.124,.035),SILL if high else '616969')
        box((x+d*(-PITCH*.47 if high else .026),ESC,z+.014),(.053,1.12,.013),'E8B635')
        if high:
            box((x+PITCH*.494,ESC,z-.123),(.026,1.117,.246),BACK)
        for i in range(1,5):
            u = x+d*i*.258
            quad((u,ESC-.55,z+.013),(u+.008,ESC-.55,z+.013),
                 (u+.008,ESC+.55,z+.013),(u,ESC+.55,z+.013),BACK)


def _signals(side):
    for x,z,d in ENDS:
        enter = side*d<0
        for s in SIDES:
            y = ESC+s*.65
            u = x+d*1.099
            tube((u,y,z+.578),(u,y,z+.60),.047,'D8A437',10,caps=(False,True))
            tube((u,y,z+.60),(u,y,z+.62),.031,'B03423',10,caps=(False,True))
            v = x+d*1.209
            tube((v,y,z+.475),(v+d*.011,y,z+.475),.064,'313638',12)
            tube((v+d*.011,y,z+.475),(v+d*.016,y,z+.475),.051,
                 'light:40B977' if enter else 'light:C74736',12,caps=(False,True))
            e = v+d*.019
            if enter:
                box((e,y,z+.464),(.002,.014,.041),'F3F2DC')
                tri((e,y-d*.031,z+.48),(e,y+d*.031,z+.48),(e,y,z+.511),'F3F2DC')
            else:
                box((e,y,z+.475),(.002,.072,.012),'F3F2DC')


def _moving(key,side):
    # World motion and the shader both refer to the low comb. North rises
    # towards +X (axis 2), while south descends towards +X (axis 3).
    kit.world.setdefault('steps',{})[key] = [2 if side<0 else 3,side*LOW,PITCH]
    direction = 'up:' if side<0 else 'down:'
    dz = (F2-F1)/COUNT
    profile = ((-PITCH,0,'616B6D'),(-.038,0,'EDBD32'),(-.038,.003,'F9C535'),
               (.006,.003,'D8A527'),(.011,-.004,'393D41'),(.011,-dz-.012,None))
    a,b = ESC-.56,ESC+.56
    for i in range(COUNT):
        x,z = TOP+(i+1)*PITCH,F2-(i+.5)*dz+.004
        for (p,q,col),(u,v,_) in zip(profile,profile[1:]):
            quad((x+p,a,z+q),(x+u,a,z+v),(x+u,b,z+v),(x+p,b,z+q),direction+col)


def _open_bank(y,half,points,counts,taxi):
    # Fabricated open risers and continuous edge beams. Each section ends
    # on the same vertical cut, giving clean joints through the rests.
    def run(a,h,b,z,ring,mat,covered=False):
        p = [(a,y+r,h+t) for r,t in ring]
        q = [(b,y+r,z+t) for r,t in ring]
        for i in range(len(p)):
            if covered and i==3:continue
            quad(p[i-1],p[i],q[i],q[i-1],mat)
        for u,edge in ((a,p[::-1]),(b,q)):
            if u in (points[0][0],points[-1][0]):
                for j in range(1,len(edge)-1):
                    tri(edge[0],edge[j],edge[j+1],mat)

    def tread(a,b,z,step):
        # Air remains visible between the folded steel pans, as at stop 8.
        c,d = y-half+.024,y+half-.024
        row = ((a,b-.066,'A8A99F'),(b-.066,b-.024,'474B4B'),(b-.024,b,'C8C7C0'))
        for u,v,col in (row if step else ((a,b,'A4A59F'),)):
            quad((u,c,z),(v,c,z),(v,d,z),(u,d,z),col)
        g = z-(.067 if step else .192)
        quad((a,c,g),(a,d,g),(b,d,g),(b,c,g),SILL)
        quad((b,d,z),(b,c,z),(b,c,g),(b,d,g),INOX)
        if not step or all(a!=v for v,_ in points):
            quad((a,c,z),(a,d,z),(a,d,g),(a,c,g),BACK)

    last = points[-1][0]
    carry = 0.
    for (a,h),(b,z),n in zip(points,points[1:],counts):
        if n:
            dx,dz = (b-a)/n,(h-z)/n
            for j in range(n):
                u = a+max(0,j-.5)*dx
                v = a+(j+.5)*dx
                tread(u,v,h-j*dz,True)
            carry = .5*dx
        else:
            tread(a-carry,b,h,False)
        for s in SIDES:
            v = s*half
            for low,high,w,c in ((-.286,.139,.041,LINER),(.139,.179,.044,SILL)):
                run(a,h,b,z,[(v-w,low),(v+w,low),(v+w,high),(v-w,high)],c,low<0)
            top = .758 if taxi else 1.02
            quad((a,y+v,h+.177),(b,y+v,z+.177),(b,y+v,z+top),(a,y+v,h+top),
                 'glass:mesh:AEB7B9')
            for r,t,w,col in ((v,1.076,.032,DARK if taxi else GREEN),
                              (v-s*.068,.849,.024,DARK if taxi else INOX),
                              (v,.748,.018,SILL)):
                run(a,h,b,z,[(r+w*cos(j*pi/4),t+w*sin(j*pi/4))
                             for j in range(8)],col)
            bays = max(1,round((b-a)/1.26))
            for i in range(bays+(b==last)):
                r = i/bays
                u,g = a+r*(b-a),h+r*(z-h)
                if u==EDGE:u+=.039
                box((u,y+v,g+.611),(.046,.049,.958),SILL,caps=(False,False))
                tube((u,y+v,g+.849),(u,y+v-s*.068,g+.849),.014,SILL,6,caps=(False,False))


def _bus_profile():
    # A shallow central rest breaks the slope of both handrails at stop 8.
    h = .5*(F2+F1)
    a,b = MANUAL[0][0],MANUAL[1][0]
    return ((a,F2),(a+5.52,h),(b-5.52,h),(b,F1))


def _fixed():
    points = _bus_profile()
    _open_bank(STAIR,.671,points,(20,0,20),False)
    for s in SIDES:
        y = STAIR+s*.603
        for x,z,d in MANUAL:
            a,b = x+d*.562,x+d*.591
            # Recess the returned ends inside the flat landing blocks.
            tube((x,y,z+.849),(a,y,z+.849),.024,INOX,8,caps=(False,False))
            tube((a,y,z+.849),(b,y,z+.819),.024,INOX,8,caps=(False,False))
            tube((b,y,z+.819),(b,y,z+.675),.024,INOX,8)
            v = STAIR+s*.671
            box((a,v,z+.435),(.045,.043,.87),SILL,caps=(False,True))
            tube((a,v,z+.793),(b,y,z+.793),.017,SILL,6,caps=(False,False))
    # Support for the rest, with a see-through low barrier extending under
    # the last flight. The full-height casing is confined to the escalator.
    u = .5*(points[1][0]+points[2][0])
    h = points[1][1]
    box((u,STAIR,h-.316),(.327,1.391,.248),SILL,caps=(True,False))
    for s in SIDES:
        v = STAIR+s*.553
        height = h-.44-F1
        box((u,v,F1+height*.5),(.161,.175,height),INOX,caps=(False,False))
        box((u,v,F1+.093),(.197,.221,.186),SILL,caps=(False,True))
    a,b = SCREEN,points[-1][0]-1.926
    path = ((a,STAIR+.66),(a,STAIR-.66),(b,STAIR-.66))
    for z in (.11,.851):
        _channel(path,F1+z,.046,.053,SILL)
    for (x,y),(u,v) in zip(path,path[1:]):
        quad((x,y,F1+.11),(u,v,F1+.11),(u,v,F1+.851),(x,y,F1+.851),
             'glass:mesh:98A4A3')
        for j in range(0 if x==u else 1,3):
            box((x+(u-x)*j*.5,y+(v-y)*j*.5,F1+.432),(.049,.049,.864),INOX,
                caps=(False,False))


def _warnings():
    for ends,y in ((ENDS,ESC),(MANUAL,STAIR)):
        for x,z,d in ends:
            u = x+d*(1.671 if y==ESC else .986)
            for j in (-1,0,1):
                v = y+j*.30
                quad((u-.149,v-.149,z+.006),(u+.149,v-.149,z+.006),
                     (u+.149,v+.149,z+.006),(u-.149,v+.149,z+.006),'D9B259')
                for k in range(-2,3):
                    for l in range(-2,3):
                        p,q = u+.055*k,v+.055*l
                        quad((p-.013,q-.013,z+.012),(p+.013,q-.013,z+.012),
                             (p+.013,q+.013,z+.012),(p-.013,q+.013,z+.012),'E8C363')


def build():
    for side in SIDES:
        _navigation(side)
        prefix = 'curb.stairs.'+('north.' if side<0 else 'south.')
        parts = []
        def group(name,far):
            batch(prefix+name,far)
            parts.append(kit.cur)
        group('structure',190)
        _deck()
        _underflight()
        group('escalator',159)
        _carrier()
        group('fixed',159)
        _fixed()
        group('indicators',47)
        _signals(side)
        _warnings()
        group('treads',139)
        _moving(prefix+'treads',side)
        if side<0:
            for mesh in parts:
                mesh.v = [(-x,y,z) for x,y,z in mesh.v]
                mesh.f = [face[::-1] for face in mesh.f]
