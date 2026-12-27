"""Public change of escalator, T1 north of centre.

https://saitoshika-west.com/blog-entry-6607.html  2023-03, IMG_0836,
0840, 0846, 0849: climb north from 2F, return on 3F past the glazing, then
climb north again to 4F. Both flights use paired red belts. IMG_8018 in
https://invest.kenchiqoo.net/?p=2601 (2025-08) shows the 4F/2F blade, the
red arrows, receding piers and two drink machines on the back wall.
https://kar.or.jp/review/seminar/関西国際空港t1-リノベーション完成報告/
slides 20,26,30 place this pair at the front between C and D. Fitted to
the existing floor elevations and project 30 degree incline. Alignment,
landing depths and opening sizes are estimates, not measured dimensions.
"""
from math import sqrt
import kit
import arcade
from kit import batch, box, beam, block, lightbox, quad, sign, tri, tube, walk
from terminal import F2, PINK, slab, escalators
from amenities_shell import (Z, H, STEEL, SATIN, CHARCOAL, LINER, PLASTER,
                             BASE, BLACK, LENS, FRONT, downlight,
                             diffuser, part, wall, roof)

A, B = -43.2, -21.6
LOW, Y = -26.8, 7.4
WEST, EAST = 5.10, 9.70
THIRD = LOW-(Z-F2)*sqrt(3)
FOURTH = LOW+Z*sqrt(3)
HIGH = Z+H
RUBBER = '9D352B'
GLASS = 'glass:86BFB3'
YELLOW = 'EBC037'
ARROW = 'AE2725'
CHEEK = .971


def _flight(key, z, h):
    """Rotate the shared flight, its obstacles and the animated tread axis together."""
    n = len(kit.world['ramp'])
    m = len(kit.world['block'])
    k = 'service.steps.'+key
    escalators(k, 0., 0., z, (h-z)*sqrt(3), h, handrail=RUBBER, tread=1.20)
    kit.world['steps'][k][:2] = [3, LOW]
    mesh = kit._meshes[k]
    mesh.v = [(LOW-v, Y+u, w) for u,v,w in mesh.v]
    mesh.m = [s.replace(':69747A', ':414848').replace(':48525B', ':2E3537')
              if s.startswith(('up:', 'down:')) else s for s in mesh.m]
    for r in kit.world['ramp'][n:]:
        r[0],r[1],r[3],r[4] = LOW-r[1],Y+r[0],LOW-r[4],Y+r[3]
    for r in kit.world['block'][m:]:
        r[:4] = LOW-r[3],Y+r[0],LOW-r[1],Y+r[2]


def _sleeve(top, bottom, edge):
    """Box the plenum, leaving both finished faces of the well unobstructed."""
    for y,d in ((WEST,-1),(EAST,1)):
        v = y+d*.05
        part(edge,v-.05,LOW,v+.05,bottom,top-bottom,LINER,caps=(False,False))
        box(((edge+LOW)*.5,y+d*.036,bottom-.036),(LOW-edge+.162,.09,.072),STEEL)
        # Suspended glass smoke curtain along the well in IMG_0836.
        t = y+d*.058
        quad((edge,t,bottom-.40),(LOW,t,bottom-.40),(LOW,t,bottom-.069),(edge,t,bottom-.069),GLASS)
        box(((edge+LOW)*.5,t,bottom-.407),(LOW-edge,.021,.014),SATIN)
    for x,d in ((edge,-1),(LOW,1)):
        v = x+d*.05
        part(v-.05,WEST,v+.05,EAST,bottom,top-bottom,LINER,caps=(False,False))
        box((x+d*.036,Y,bottom-.036),(.09,EAST-WEST-.018,.072),STEEL)


def _landing(x, z, outward, dest):
    """Mark the two actual belt directions, with no painted false entry lane."""
    a = x+outward*1.635
    for v in (Y-.95,Y+.95):
        box((a,v,z+.003),(.286,1.36,.006),YELLOW,caps=(False,True))
        for i in range(12):
            u = v+(i-5.5)*.108
            box((a,u,z+.009),(.202,.034,.006),'FFE185',caps=(False,True))
    for d in (-1,1):
        b = x+outward*2.235
        v = Y+d*.95
        ok = (d==-outward)
        tube((b,v,z+.002),(b,v,z+.006),.348,'E9EEE4',24,caps=(False,True))
        tube((b,v,z+.006),(b,v,z+.008),.318,'158757' if ok else 'CA3237',24,caps=(False,True))
        if ok:
            _arrow(b,v,z+.009,-outward,0,'F5F2E3')
        else:
            box((b,v,z+.010),(.081,.398,.004),'F5F2E3',caps=(False,True))
    # Low return posts between the moving lanes. The collar never projects
    # into the 1.20 m clear tread. The arrow plate is the nearer face.
    u = x+outward*1.532
    for v in (Y-.126, Y+.126):
        tube((u,v,z),(u,v,z+.014),.052,SATIN,10,caps=(False,True))
        tube((u,v,z+.014),(u,v,z+1.034),.027,STEEL,10,caps=(False,True))
        for h in (.71,.805):
            tube((u,v,z+h),(u,v,z+h+.021),.029,ARROW,10,caps=(False,False))
    tube((u,Y-.126,z+1.035),(u,Y+.126,z+1.035),.029,STEEL,10)
    # The plate sits on the approach side of the tubes, never through them.
    lightbox((u+outward*.052,Y,z+.962),.35,.14,(outward,0),'service_way_to'+str(dest),
             depth=.052,trim=.009)
    block(u-.078,Y-.18,u+.078,Y+.18,z)


def _arrow(x,y,z,dx,dy,col=ARROW):
    def p(t,w):
        return x+t*dx-w*dy, y+t*dy+w*dx, z
    # Three parts share the junction, with no double-drawn head.
    quad(p(-.207,-.029),p(.100,-.029),p(.100,.029),p(-.207,.029),col)
    tri(p(.100,-.029),p(.221,0),p(.100,.029),col)
    for s in (-1,1):
        pts = [p(.050,s*.123),p(.013,s*.082),p(.100,s*.029),p(.221,0)]
        quad(*(pts if s>0 else reversed(pts)),col)


def _carrier():
    """Enclose the low end under 2F–3F and leave the high part walkable."""
    upper = LOW-6.40
    foot = LOW-.16*sqrt(3)
    offset = 1.278
    def z(x):
        return F2+(LOW-x)/sqrt(3)
    bottom = z(upper)-offset
    l,r = Y-1.922,Y+1.922
    # Visible underside meets its vertical return at the face of the plinth.
    quad((THIRD,l,z(THIRD)-offset),(THIRD,r,z(THIRD)-offset),
         (upper,r,bottom),(upper,l,bottom),'wall:C8C8C2')
    for side,v in ((-1,l),(1,r)):
        tri((foot,v,F2),(upper,v,F2),(upper,v,z(upper)-.16),'wall:C6C6C3')
        quad((upper,v,bottom),(THIRD,v,z(THIRD)-offset),
             (THIRD,v,z(THIRD)-.16),(upper,v,z(upper)-.16),'wall:C6C6C3')
        beam((foot,v+side*.007,F2+.025),(THIRD,v+side*.007,Z-.135),.045,.068,SATIN)
        beam((upper+.004,v+side*.008,F2+.064),(foot,v+side*.008,F2+.064),.029,.121,BASE)
        for j in range(4):
            x = upper-1.12-j*1.21
            y = Y+side*1.12
            a = x,y,z(x)-offset
            b = x-.012,y,a[2]-.021
            tube(a,b,.094,STEEL,12,caps=(False,True))
            tube(b,(b[0]-.004,y,b[2]-.007),.071,LENS,12,caps=(False,True))
    part(upper,l,upper+.104,r,F2,bottom-F2,'wall:BABCB6')
    # A flush double service panel under the high end, as seen in IMG_0840.
    for side in (-1,1):
        u = Y+side*.37
        box((upper-.012,u,F2+1.011),(.024,.74,1.992),CHARCOAL)
        box((upper-.028,u,F2+1.011),(.008,.727,1.975),'wall:B2B2AE')
        box((upper-.038,u-side*.309,F2+1.054),(.012,.047,.132),STEEL)
    # Stop only under the enclosed heel, entirely outside the entry incline.
    block(upper-.05,l-.032,LOW-.691,r+.032,F2)
    # The diagonal edge strips run to the tile, 70 mm farther out than
    # the shared newel feet. A diagonal approach can brush the end trim.
    block(LOW-.691,l-.0295,foot+.017,l+.0155,F2)
    block(LOW-.691,r-.0155,foot+.017,r+.0295,F2)
    # 2F continues beneath this flight. Close the gap between the point
    # where the shared centre newels stop and the enclosed heel starts.
    # Both tread strips retain their full clear width.
    block(LOW-.76,Y-.294,LOW,Y+.294,F2)
    # Complete the upper flight soffit over the lower one.
    quad((FOURTH,l,-offset),(FOURTH,r,-offset),
         (LOW,r,Z-offset),(LOW,l,Z-offset),'wall:C8C8C2')
    for v in (l,r):
        quad((LOW,v,Z-offset),(FOURTH,v,-offset),(FOURTH,v,-.16),(LOW,v,Z-.16),LINER)
        beam((LOW,v,Z-.16),(FOURTH,v,-.16),.036,.061,STEEL)
    quad((LOW,l,Z-offset),(LOW,r,Z-offset),(LOW,r,Z-.16),(LOW,l,Z-.16),LINER)


def _glass_edge():
    # At 3F the atrium-side rail is on the gallery edge of the hole. It
    # returns at the low 4F flight, clear of the independent 2F landing.
    for d,y in ((-1,WEST),(1,EAST)):
        v = y+d*.008
        x1,x2 = THIRD,LOW
        # IMG_0846 shows a dark, printed face on the short returns.
        # The grey posts are separate from these panels. Terminate the
        # glass and green grip against the returns, never through them.
        for left,right in ((x1+.012,x1+CHEEK),(x2-CHEEK,x2-.012)):
            # Stop the infill at the edge of the folded steel. The cap on
            # the side of the plenum occupies the upper 72 mm here.
            h = H
            if left>x1+CHEEK:
                h -= .072
                lo,hi = sorted((y-d*.009,v-d*.038))
                part(left,lo,right,hi,Z+h,.072,STEEL,caps=(True,False))
            part(left+.026,v-.035,right-.026,v+.035,Z+.128,h-.128,BLACK,caps=(False,False))
            part(left+.026,v-.037,right-.026,v+.037,Z,.128,BASE)
            for x in (left+.013,right-.013):
                box((x,v,Z+h*.5),(.026,.076,h),STEEL,caps=(False,False))
            key = 'departures' if d<0 else 'gallery'
            sign(((left+right)*.5,v-.039,Z+1.582),.832,1.44,(0,-1),'service_panel_'+key)
        start,end = x1+CHEEK,x2-CHEEK
        for j in range(7):
            a = start+(end-start)*j/7
            b = start+(end-start)*(j+1)/7
            quad((a+.007,v,Z+.11),(b-.007,v,Z+.11),
                 (b-.007,v,Z+1.09),(a+.007,v,Z+1.09),GLASS)
            if j:
                box((a,v,Z+.58),(.038,.051,1.16),STEEL)
        tube((start,v,Z+1.11),(end,v,Z+1.11),.039,'metal:3A796A',10,caps=(False,False))
        box(((start+end)*.5,v,Z+.064),(end-start,.087,.128),SATIN,caps=(False,True))
        block(x1-.05,v-.047,x2+.05,v+.047,Z)
        # Cap the strip between the rail and each stainless stringer.
        a,b = sorted((y,Y+1.87*d))
        for x,s in ((THIRD,-1),(LOW,1)):
            # Narrow side gaps at both ends stop against a short toe guard.
            box((x+s*.051,(a+b)*.5,Z+.062),(.102,b-a,.124),STEEL,caps=(False,True))
            block(x-.015,a,x+.015,b,Z)


def _landing_art():
    batch('service.stair.directions',68)
    # Square emergency marker between the service blade and newels
    # in IMG_8018. Retain its shallow off-white ceiling box.
    y = WEST-.413
    box((-25.38,y,HIGH-.17),(.084,.347,.34),'wall:DADBD2',caps=(True,False))
    for s in (-1,1):
        sign((-25.38+s*.044,y,HIGH-.164),.264,.264,(s,0),'service_lit_exit')
    # A two-sided yellow departures panel and the yellow/mint landing piers.
    for x,z,n,name in ((-24.52,Z,1,'four'),(-40.67,Z,-1,'two'),
                       (-24.54,F2,1,'three')):
        top = HIGH if z==Z else F2+4.32
        h = z+2.534
        # Four-metre paired panel at 3F; from 2F, list the floors above it.
        for y in (Y-1.02,Y+1.02):
            tube((x,y,h+.197),(x,y,top),.018,STEEL,8,caps=(False,False))
        lightbox((x,Y,h),3.67,.394,(n,0),'service_way_'+name,
                 'service_way_'+{'four':'back4','two':'back2','three':'ground'}[name],
                 depth=.109,trim=.014)
    for x,d in ((LOW+1.42,1),(THIRD-1.42,-1)):
        for side in (-1,1):
            # The shallow sign jamb stands outside the curved belt end.
            # Leave a continuous passage around the airfield-side column.
            y = Y+side*1.915
            part(x-.197,y-.12,x+.197,y+.12,Z,H,'wall:B5B6AF',caps=(False,False))
            part(x-.204,y-.126,x+.204,y+.126,Z,.109,BASE)
            box((x+d*.205,y,Z+1.493),(.016,.238,2.768),STEEL)
            box((x+d*.214,y,Z+1.493),(.002,.012,2.768),CHARCOAL)
            block(x-.216,y-.126,x+.216,y+.126,Z)
        # Follow the red route markings round the glass, along the Canyon.
        _arrow(x+d*1.18,4.141,Z+.006,0,-1 if d<0 else 1)
        _arrow(x+d*1.18,3.422,Z+.006,1,0)
    for x in (-36.5,-31.2,-27.9):
        _arrow(x,3.422,Z+.006,1,0)
    for x,z,s,k in ((LOW,F2,1,3),(THIRD,Z,-1,2),(LOW,Z,1,4),(FOURTH,0.,-1,3)):
        _landing(x,z,s,k)


def _cooler_mounts(u):
    # The 3F cases are approachable from the side. Carry the three light
    # strips on rigid clips, down from the shelf above or the cabinet cap.
    for i in range(3):
        h = Z+.906+.318*i
        lo = h+.295
        hi = h+.3035 if i<2 else Z+1.8645
        for d in (-.487,.487):
            box((u+d,3.567,(lo+hi)*.5),(.061,.036,hi-lo),STEEL,caps=(False,False))
    # Folded carrier behind the low vent slots and coin return.
    for x,z,w,h in ((u-.524,.618,.132,.187),(u+.055,.659,.224,.047)):
        box((x,3.48325,Z+z),(w,.0035,h),SATIN)
    tube((u+.111,3.485,Z+.587),(u+.111,3.48,Z+.587),.041,STEEL,10,
         caps=(False,True))


def _machines():
    # IMG_8018: two coolers together in the recess at the south side.
    # Build them in existing arcade coordinates, then translate along the
    # rear wall, keeping shelf lights and the labels in the same instance.
    for side,seq in ((-1,arcade.SHELVES[2][0][1]),(1,('ttwccwwj','wwjjtccc','cjwwttjw'))):
        for detail in (False,True):
            key = 'service.vending.'+('shelf.' if detail else 'case.')+str(side)
            kit.prototype(key)
            if detail:
                arcade.drinks(0,Z,side,seq)
            else:
                arcade.cooler_case(0,Z,side,'metal:CBD0CD' if side<0 else 'metal:B7BFC1')
                _cooler_mounts(side*.696)
            kit.duplicate(key,(-23.2,6.016,0),26 if detail else 58)
    block(-24.57,9.42,-21.83,10.03,Z)


def build():
    _flight('lower',F2,Z)
    _flight('upper',Z,0.)
    batch('service.stair.enclosure',145)
    # 2F deck and walk, 4F hole and upper guard are supplied by the main
    # building. At 3F the existing tile ends at 5.0, its walk at 3.7.
    for a,c,b,d in ((A,5,THIRD,10.17),(LOW,5,B,10.17),
                    (THIRD,5,LOW,WEST),(THIRD,EAST,LOW,10.17)):
        slab(a,c,b,d,Z,.78,PINK)
    for a,c,b,d in ((A,3.60,B,WEST),(A,WEST,THIRD,10.05),
                    (LOW,WEST,B,10.05),(THIRD,EAST,LOW,10.05)):
        walk(a,c,b,d,Z)
    for z,top in ((F2,Z-.826),(Z,HIGH)):
        for a,b in ((A,A+.12),(B-.12,B)):
            wall(a,FRONT,b,10.05,PLASTER,top-z,z)
        wall(A,10.05,B,10.17,PLASTER,top-z,z)
        part(A+.12,10.027,B-.12,10.05,z,.231,BASE)
        block(A+.12,10.027,B-.12,10.05,z)
        for x in (A+.12,B-.148):
            part(x,FRONT,x+.028,10.027,z,.231,BASE)
            block(x,FRONT,x+.028,10.027,z)
    for z,x1,slab_bottom in ((F2+4.32,THIRD,Z-.826),(HIGH,FOURTH,-.886)):
        for a,c,b,d in ((A,3.94,x1,10.17),(LOW,3.94,B,10.17),
                        (x1,3.94,LOW,WEST),(x1,EAST,LOW,10.17)):
            roof(a,c,b,d,z)
        _sleeve(slab_bottom,z,x1)
    _glass_edge()
    _carrier()
    batch('service.ceiling.stairs',91)
    for z in (F2+4.32,HIGH):
        for x in (-41.77,-40.06,-25.32,-22.68):
            for y in (5.57,8.535):
                downlight(x,y,z)
        for i in range(4):
            downlight(-37.18+i*2.914,4.491,z)
        diffuser(-23.94,6.08,z)
        diffuser(-41.04,7.04,z)
    _landing_art()
    _machines()
    kit.spot('serviceEscalators','3F · 公共扶梯厅',-22.64,3.66,Z,-58,2)
