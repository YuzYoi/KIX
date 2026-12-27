"""Passenger links from the G15 and G18 promenades to 1F, both toward -X.

Local references: 07_Fujitec_T1.pdf pp. 2–3 (30° belt, 1200 mm steps);
https://www.sfc-traveler.com/entry/2018/08/30/160740 (red frame lift,
slit windows, green handrails and lamps at the north wing). This is an
older photograph of the wing hardware, not the post-2023 circulation.
https://winningtravel.co.jp/wts/wp-content/uploads/2024/01/IMG_7526.jpg
shows a red core, glass guard, 104,105 overhead and separate blue 1F sign.
One descending machine, a return stair and one accessible connection per
room are fitted here. The G18 lift serves the bus lounge by inference;
the exact shaft and the exit levels of the map's lift symbol are uncertain.
"""
from math import ceil, sqrt
import kit
from kit import batch, beam, block, box, lightbox, quad, ramp, sign, tube, walk
from terminal import F1, F2, _balustrade

SILVER = 'metal:A6AEB0'
BRIGHT = 'metal:D1D7D7'
GREY = 'metal:6D787F'
BASE = 'metal:4E555D'
WALL = 'wall:D7D7D0'
GLASS = 'glass:AED3D5'
BELT = '9F2E37'
GREEN = 'metal:246F4C'
LAMP = 'light:FFF4E0'
DARK = '282D33'
RISE = F2-F1
RUN = RISE*sqrt(3.)
COUNT = round(RISE/.225)
PITCH = RUN/COUNT
MID = (F1+F2)/2
STAIR = -1.04
BELT_Y = 1.15
FLIGHT = 6.30
LID = 3.36


def _pad(x, y, z, n=5, m=14):
    """Dome-shaped warning studs in two stagger-free transverse strips."""
    for i in range(n):
        for j in range(m):
            a, b = x+(i-(n-1)/2)*.06, y+(j-(m-1)/2)*.06
            tube((a,b,z),(a,b,z+.0045),.014,'D3A549',6,caps=(False,True))


def _guard(a,b,level=F2,cap=True):
    """Single glass pane per span. Exposed feet land on the slab edge."""
    x,y=a
    u,v=b
    n=ceil((abs(u-x)+abs(v-y))/1.58)
    quad((x,y,level+.114),(u,v,level+.114),
         (u,v,level+1.07),(x,y,level+1.07),GLASS)
    # One return at each end, with a separate round corner connector.
    # Trim both straight extrusions back to the connector, including the
    # bottom shoe. Consecutive runs do not have two end plates at a corner.
    if cap:
        c=x+.0695
        box(((c+u)/2,y,level+.064),(u-c,.137,.128),SILVER,caps=(False,True))
        tube((x+.044,y,level+1.077),(u,y,level+1.077),.033,GREEN,10,
             caps=(False,True))
        tube((x,y,level+1.036),(x,y,level+1.112),.054,GREEN,12)
    else:
        box((x,(y+v)/2,level+.064),(.139,v-y+.137,.128),SILVER,caps=(False,True))
        tube((x,y+.044,level+1.077),(u,v-.044,level+1.077),.033,GREEN,10,
             caps=(False,False))
    for j in range(int(not cap),n+int(cap)):
        p,q=x+(u-x)*j/n,y+(v-y)*j/n
        box((p,q,level+.566),(.071,.074,1.017),BRIGHT,caps=(False,True))
        box((p,q,level+.086),(.145,.151,.104),GREY,caps=(False,True))
    block(min(x,u)-.074,min(y,v)-.076,max(x,u)+.074,max(y,v)+.076,level)


def _ribbon(a,b,width,height,mat):
    """Open-ended stair stringer. Vertical mitres meet the flat landing."""
    kit._prism(a,b,(0,width/2,0),(0,0,height/2),mat,(False,False))


def _handrail(points,y,side):
    # Green continuous rail, with low lamps carried between metal saddles.
    rail=y+side*1.021
    for (a,h),(b,z) in zip(points,points[1:]):
        u,v=(a,rail,h+1.0),(b,rail,z+1.0)
        tube(u,v,.035,GREEN,10,caps=(False,False))
        _ribbon((a,rail,h+.102),(b,rail,z+.102),.101,.192,SILVER)
        quad((a,rail,h+.18),(b,rail,z+.18),(b,rail,z+.98),(a,rail,h+.98),GLASS)
        if b-a>1.5:
            n=ceil((b-a)/1.65)
            for j in range(n):
                p,q=a+(b-a)*j/n,h+(z-h)*j/n
                box((p,rail,q+.546),(.065,.084,.894),BRIGHT)
                if h!=z:
                    r,s=p+(b-a)/n,q+(z-h)/n
                    beam((p+.16,rail,q+.815),(r-.16,rail,s+.64),.057,.042,LAMP)
    for i,d in ((0,1),(-1,-1)):
        x,z=points[i]
        tube((x,rail,z+.105),(x,rail,z+1.),.034,GREEN,10)
        box((x,rail,z+.098),(.019,.102,.196),SILVER,caps=(False,True))
        block(min(x,x+.99*d)-.048,rail-.061,max(x,x+.99*d)+.048,rail+.061,z)


def _stairs(hall):
    x,u=hall.bottom,hall.top
    y=hall.axis+STAIR
    landing_lo,landing_hi=x+FLIGHT,u-FLIGHT
    edges=((x,F1),(landing_lo,MID),(landing_hi,MID),(u,F2))
    batch('busgate.stair.'+hall.name,77)
    left,right=y-.9815,y+.9815
    for (a,h),(b,z) in zip(edges,edges[1:]):
        if h==z:
            quad((a,left,MID),(b,left,MID),(b,right,MID),(a,right,MID),'floor:B8B5AC')
            walk(a,y-.90,b,y+.90,MID)
            _pad(a+.36,y,MID,3,24)
            _pad(b-.36,y,MID,3,24)
        else:
            rise=(z-h)/20
            step=(b-a)/20
            prior=h
            for j in range(20):
                lo=a+step*j
                k=h+rise*(j+.5)
                # A half riser at each end keeps the walking slope centred
                # on the treads. No upstanding sill across the upper comb.
                quad((lo,left,prior),(lo,left,k),(lo,right,k),(lo,right,prior),'ACA9A2')
                quad((lo,left,k),(lo+step,left,k),(lo+step,right,k),(lo,right,k),'B9B7AE')
                box((lo+.028,y,k+.002),( .036,1.948,.004),'B28B52',caps=(False,True))
                for d in (.063,.077):
                    quad((lo+d,y-.97,k+.001),(lo+d+.006,y-.97,k+.001),
                         (lo+d+.006,y+.97,k+.001),(lo+d,y+.97,k+.001),GREY)
                prior=k
            if z==MID:
                quad((b,left,prior),(b,left,z),(b,right,z),(b,right,prior),GREY)
            # The uppermost half riser is the exposed edge of the 2F slab.
            ramp(a,y,h,b,y,z,1.8)
        _ribbon((a,y,h-.225),(b,y,z-.225),2.093,.255,SILVER)
        # The vertical fascia runs under the tread and down to the web.
        # It is recessed clear of the glazed return and the handrail shoe.
        for side_y in (left,right):
            quad((a,side_y,h-.186),(b,side_y,z-.186),
                 (b,side_y,z+.089),(a,side_y,h+.089),BASE)
    for s in (-1,1):
        _handrail([(x-.76,F1),*edges,(u+.76,F2)],y,s)
        r=y+s*1.021
        block(landing_lo-.12,r-.061,landing_hi+.12,r+.061,MID)
    for a,z,s in ((x,F1,-1),(u,F2,1)):
        _pad(a+.43*s,y,z,4,25)


def _treads(start,y,name):
    """Moving geometry alone receives longitudinal motion in Terminal.metal."""
    batch(name,75)
    kit.world.setdefault('steps',{})[name]=[2,start,PITCH]
    dz=RISE/COUNT
    for j in range(COUNT):
        a,h=start+j*PITCH,F1+(j+.5)*dz+.004
        profile=((PITCH,0),(.036,0),(.035,.003),(-.006,.003),
                 (-.012,-.002),(-.012,-.010),(0,-.012),(0,-dz-.002))
        for i,((p,q),(r,s)) in enumerate(zip(profile,profile[1:])):
            m=('69747A' if i==0 else '48525B' if i==6 else 'F9C535')
            quad((a+p,y-.6,h+q),(a+p,y+.6,h+q),
                 (a+r,y+.6,h+s),(a+r,y-.6,h+s),'down:'+m)


def _escalator(hall):
    end=hall.top
    start=end-RUN
    y=hall.axis+BELT_Y
    _treads(start,y,'busgate.steps.'+hall.name)
    batch('busgate.escalator.'+hall.name,84)
    ramp(start,y,F1,end,y,F2,1.18,-.49)
    walk(hall.bottom,y-.598,start,y+.598,F1)
    beam((start,y,F1-.303),(end,y,F2-.303),1.83,.294,BASE)
    for side in (-1,1):
        r=y+side*.744
        k=len(kit.cur.v)
        _balustrade(0,0,F1,RUN,F2,BELT)
        kit.cur.v[k:]=[(start+v,r-u,z) for u,v,z in kit.cur.v[k:]]
        beam((start,r,F1),(end,r,F2),.292,.395,SILVER)
        beam((start,r,F1+.207),(end,r,F2+.207),.278,.026,BASE)
        for x,z,t in ((start,F1,-1),(end,F2,1)):
            box((x+.55*t,r,z+.095),(1.13,.286,.196),SILVER)
            a=x+t*1.092
            box((a,r,z+.265),(.213,.208,.637),BASE)
            tube((a+.102*t,r,z+.469),(a+.115*t,r,z+.469),.044,
                 'light:58CF82' if t>0 else 'light:EC5441',10,caps=(False,True))
            tube((a,r,z+.58),(a,r,z+.598),.048,'E9BD5D',8)
            tube((a,r,z+.597),(a,r,z+.614),.033,'A83F36',8)
            block(min(x,x+t*1.426)-.1,r-.148,max(x,x+t*1.426)+.1,r+.148,z)
    for x,z,s in ((start,F1,-1),(end,F2,1)):
        box((x+s*.664,y,z+.006),(1.334,1.30,.012),SILVER,caps=(False,True))
        high=s>0
        a,b=(.003,.52*PITCH) if high else (.002,.5*PITCH+.001)
        box((x-s*(a+b)/2,y,z-(.008 if high else .01625)),
            (b-a,1.214,.035),SILVER if high else '69747A')
        box((x+s*(-PITCH*.47 if high else .026),y,z+.014),(.053,1.205,.013),'E5B739')
        if high:
            box((x-PITCH*.494,y,z-.122),(.026,1.199,.244),BASE)
        for u in (.43,.88,1.255):
            box((x+s*u,y,z+.013),(.009,1.19,.002),BASE,caps=(False,True))
        _pad(x+s*1.7,y,z,4,18)


def _well(h):
    x,b,u,t=h.opening
    y=h.axis
    batch('busgate.well.'+h.name,136)
    # High lip of the real opening. The return at the foot is above 3 m.
    for q,s in ((b,-1),(t,1)):
        _guard((x,q+s*.064),(u,q+s*.064))
        box(((x+u)*.5,q+s*.062,(F1+LID+F2-.68)/2),
            (u-x,.124,F2-.68-F1-LID),WALL,caps=(False,False))
        box(((x+u)*.5,q-s*.008,F2-.345),(u-x-.024,.016,.657),BRIGHT)
        box(((x+u)*.5,q-s*.008,F1+LID+.078),(u-x-.024,.016,.154),SILVER)
        for j in range(1,12):
            p=x+1.20*j
            box((p,q-s*.005,F1+(LID+RISE-.68)/2),(.012,.006,RISE-.68-LID),
                GREY,caps=(False,False))
    _guard((x,b-.064),(x,t+.064),cap=False)
    box((x-.068,y,F1+(LID+RISE-.68)/2),(.136,4.4,RISE-.68-LID),WALL,caps=(False,False))
    box((x+.007,y,F2-.343),(.014,4.375,.663),SILVER)
    # Stepped side infill prevents access to the equipment beneath the
    # runs. The top edge follows the incline until it reaches the ceiling.
    a=u-RUN
    # The stair is higher than the belt until their common top landing.
    # A single central web separates them. Only the outer two fascias
    # have skirting along their entire length at the lower level.
    joint=y+.061
    for sides,rims,profile in (
            ((b+.011,joint),((b+.011,y-2.061),(y-.056,joint)),
             ((x,F1),(x+FLIGHT,MID),(u-FLIGHT,MID),(u,F2))),
            ((t-.011,),((joint,y+.317),(y+1.986,t-.011)),((a,F1),(u,F2)))):
        for (p,j),(r,k) in zip(profile,profile[1:]):
            for v in sides:
                quad((p,v,F1-.023),(r,v,F1-.023),
                     (r,v,k-.012),(p,v,j-.012),WALL)
                _ribbon((p,v,j-.091),(r,v,k-.091),.037,.172,BRIGHT)
            for c,d in rims:
                quad((p,c,j-.046),(r,c,k-.046),(r,d,k-.046),(p,d,j-.046),SILVER)
            n=round((r-p)/1.2)
            for i in range(1,n+1):
                mid=p+(r-p)*i/(n+1)
                height=min(LID,j+(k-j)*i/(n+1)-F1-.16)
                if height>.20:
                    for v in sides:
                        box((mid,v,F1+height/2),(.009,.014,height),'888E8D',caps=(False,False))
        w=profile[0][0]
        for v in sides:
            end=a-.012 if v==joint else u
            start=w+.45
            box(((start+end)/2,v,F1+.068),(end-start,.055,.136),GREY,caps=(False,True))
            block(w-.02,v-.036,u+.036,v+.036,F1)
    box((u+.011,y,F1+LID/2),(.046,4.397,LID),WALL,caps=(False,False))
    box((u+.04,y,F1+.072),(.022,4.388,.144),GREY,caps=(False,True))
    block(u-.036,b,u+.053,t,F1)
    # The escalator exits 2.45 m farther into the well than the stair.
    # Solid curbs retain the service channels on the way to the lower lobby.
    for l,r in ((y+.06,y+.551),(y+1.749,t)):
        box(((x+a)/2,(l+r)/2,F1+.126),(a-x,r-l,.252),SILVER,caps=(False,True))
        block(x,l,a,r,F1)
    # Hide the space behind the fixed flight at the lip of its two combs.
    for p,q,z in ((x,y+STAIR,F1),(u,y+STAIR,F2)):
        for s in (-1,1):
            j=q+s*1.026
            block(p-.09,j-.072,p+.09,j+.072,z)


def _lift_car(x,y,s):
    # Static interior at the upper doors. The two landing plaques are floor
    # identifiers, not dynamic car position indicators. No public walk plane
    # enters this shaft. Keep the guards behind the two glazed door lights.
    z=F2+.115
    box((x,y+s*.174,z+.011),(2.019,1.526,.022),'6C7276',caps=(False,True))
    box((x,y+s*.243,z+2.306),(2.086,1.679,.153),'metal:ABB1B1')
    for t in (-1,1):
        a=x+t*.986
        p=y-s*.56
        q=y+s*.929
        box((a,(p+q)/2,z+.319),(.052,1.506,.611),SILVER)
        for c in (.653,1.954):
            box((a,(p+q)/2,z+c),(.069,1.511,.076),BRIGHT)
        quad((a,p,z+.62),(a,q,z+.62),(a,q,z+2.237),(a,p,z+2.237),'glass:8B9699')
        for v in (p,q):
            box((a,v,z+1.423),(.079,.064,1.636),GREY)
        tube((x+t*.853,p,z+.882),(x+t*.853,q,z+.882),.024,BRIGHT,8)
        for v in (p+s*.211,q-s*.211):
            tube((x+t*.853,v,z+.882),(x+t*.967,v,z+.882),.016,GREY,8)
        box((x+t*.576,y+s*.193,z+2.221),(.203,1.064,.023),LAMP)
    p=y-s*.551
    box((x,p,z+.343),(1.959,.058,.642),'metal:8C9598')
    quad((x-.95,p,z+.618),(x+.95,p,z+.618),(x+.95,p,z+2.241),(x-.95,p,z+2.241),
         'glass:92AAAD')
    tube((x-.868,p+s*.102,z+.882),(x+.868,p+s*.102,z+.882),.025,BRIGHT,10)
    for t in (-1,1):
        box((x+t*.644,p+s*.061,z+.882),(.048,.113,.046),GREY)


def _lift(h):
    x,y=h.lift
    s=h.face
    w,d=1.396,1.216
    face=y+s*d
    batch('busgate.lift.'+h.name,111)
    stops=[]
    _lift_car(x,y,s)
    for z,level,ceiling in ((F1,1,LID),(F2,2,4.28)):
        # A closed transparent shaft with a red structural spine. Interaction
        # occurs at the call button landing, not inside a walkable car.
        for j in (-1,1):
            a=x+j*w
            quad((a,y-d,z+.106),(a,y+d,z+.106),
                 (a,y+d,z+ceiling-.161),(a,y-d,z+ceiling-.161),GLASS)
            for c in (-1,1):
                box((a,y+c*d,z+ceiling/2),(.115,.125,ceiling),SILVER,caps=(False,False))
            box((x+j*.961,y-s*.73,z+ceiling/2),(.198,.237,ceiling),'B12A33',caps=(False,False))
            box((x+j*1.07,y-s*.72,z+ceiling/2),(.038,.098,ceiling),BRIGHT,caps=(False,False))
            for v in (y-d/2,y+d/2):
                tube((x+j*1.13,v,z),(x+j*1.13,v,z+ceiling),.018,BASE,6,caps=(False,False))
            box((a,y,z+1.04),(.083,2*d-.123,.049),SILVER)
            # Counterweight guide, retaining clips and the outside red stile.
            box((x+j*1.119,y-s*.718,z+ceiling/2),(.031,.174,ceiling),GREY,caps=(False,False))
            for c in (.351,1.042,1.733,2.424,ceiling-.335):
                box((x+j*1.083,y-s*.725,z+c),(.116,.231,.051),BRIGHT)
                for u in (-1,1):
                    v=y-s*.722+u*.076
                    tube((x+j*1.136,v,z+c),(x+j*1.151,v,z+c),.017,GREY,6)
        for i in (-3,-1,1,3):
            a=x+i*.032
            v=y-s*.931
            limit=3.734 if level==2 else ceiling-.16
            tube((a,v,z+.114),(a,v,z+limit),.009,DARK,6,caps=(False,False))
        if level==1:
            box((x,y-s*.913,z+1.611),(1.64,.179,1.667),BASE)
            for i in range(12):
                box((x,y-s*1.015,z+.91+i*.128),(1.479,.044,.098),'metal:7F888E')
        else:
            # Upper sheave carried by the two red uprights. The moving
            # mechanism is represented at rest; the interaction skips it.
            box((x,y-s*.712,z+3.735),(1.942,.119,.173),'A42D35')
            box((x,y-s*.771,z+3.739),(.512,.083,.309),GREY)
            tube((x,y-s*.933,z+3.734),(x,y-s*.709,z+3.734),.271,BASE,16)
            tube((x,y-s*.961,z+3.734),(x,y-s*.927,z+3.734),.123,SILVER,12)
            for t in (-1,1):
                box((x+t*.894,y-s*.691,z+3.271),(.039,.264,.066),SILVER)
                box((x+t*.959,y-s*.742,z+3.72),(.087,.285,.249),BRIGHT)
                for c in (3.65,3.786):
                    tube((x+t*.962,y-s*.878,z+c),(x+t*.962,y-s*.901,z+c),.022,BASE,8)
        q=y-s*d
        quad((x-w,q,z+.106),(x+w,q,z+.106),
             (x+w,q,z+ceiling-.161),(x-w,q,z+ceiling-.161),GLASS)
        box((x,y-s*.745,z+2.426),(1.91,.212,.176),'B12A33')
        for c,k,tone in ((.057,.114,GREY),(ceiling-.085,.17,SILVER)):
            box((x,y,z+c),(2*w+.124,2*d+.126,k),tone,caps=(c>.2,c<.2 or level==2))
        quad((x-w,face,z+2.511),(x+w,face,z+2.511),
             (x+w,face,z+ceiling-.17),(x-w,face,z+ceiling-.17),GLASS)
        for j in (-1,1):
            a=x+j*.614
            b=x+j*w
            quad((a,face,z+.105),(b,face,z+.105),(b,face,z+2.511),(a,face,z+2.511),GLASS)
            box((x+j*.677,face,z+1.234),(.153,.173,2.468),SILVER,caps=(False,False))
            # Actual openings in the stainless leaves; one optical surface
            # each. The central reveal is a narrow black seal, no slit to air.
            cen=x+j*.299
            for c,height in ((.247,.494),(2.09,.35)):
                box((cen,face,z+c),(.586,.069,height),'metal:B9B9B7',caps=(c>.5,True))
            for k in (-1,1):
                box((cen+k*.205,face,z+1.2045),(.176,.069,1.421),'metal:B9B9B7',
                    caps=(False,False))
            quad((cen-.117,face,z+.494),(cen+.117,face,z+.494),
                 (cen+.117,face,z+1.915),(cen-.117,face,z+1.915),'glass:779297')
        box((x,face,z+1.122),(.019,.049,2.244),DARK,caps=(False,True))
        box((x,face,z+2.392),(1.51,.177,.258),SILVER)
        box((x,face+s*.12,z+.009),(1.497,.188,.018),GREY,caps=(False,True))
        for k in (-1,1):
            box((x,face+s*(.121+k*.035),z+.019),(1.41,.011,.002),DARK,caps=(False,True))
        a=x-s*1.008
        box((a,face+s*.026,z+1.117),(.221,.087,.956),BASE)
        sign((a,face+s*.072,z+1.452),.183,.17,(0,s),'busgate_lcd_floor'+str(level))
        for j in (0,1):
            c=z+.833+j*.238
            tube((a,face+s*.068,c),(a,face+s*.093,c),.061,BRIGHT,12)
            tube((a,face+s*.093,c),(a,face+s*.099,c),.041,'86959C',12,caps=(False,True))
        # Screen-printed glass decals plus a laminated warning. Keep one
        # solid mounting plate immediately behind the two-sided window.
        box((a,face+s*.013,z+1.972),(.242,.024,.242),'metal:DADBD8')
        sign((a,face+s*.029,z+1.972),.241,.241,(0,s),'busgate_panel_access')
        box((a,face+s*.012,z+1.721),(.218,.022,.146),'D0CCC3')
        sign((a,face+s*.026,z+1.721),.214,.139,(0,s),'busgate_print_door')
        block(x-w-.062,y-d-.108,x+w+.062,y+d+.108,z)
        _pad(x,face+s*.527,z+.0001,14,5)
        stops.append([x,face+s*1.18,z,0 if s>0 else 180,0])
    kit.world.setdefault('elevators',[]).append(['busgateLift'+h.tag,
        '国际线巴士登机口 '+('101–103' if s>0 else '104–105'),*stops])


def _wayfinding(h):
    batch('busgate.guides.'+h.name,92)
    # The G19 approach photograph puts the lightbox in front of the red
    # upright. Two short outriggers off the framed shaft clear the entire
    # lift portal and allow the lift symbol to face the approaching crowd.
    a=h.top+6.52
    y=h.axis+h.face*1.08
    for s in (-1,1):
        q=h.axis+s*1.216
        box((a-.259,q,F2+3.318),(.584,.084,.113),SILVER)
        box((a,q,F2+3.212),(.059,.071,.139),BASE)
        for z in (3.28,3.36):
            tube((a+.028,q,F2+z),(a+.039,q,F2+z),.011,GREY,6)
    box((a,h.axis+h.face*.951,F2+3.16),(.086,4.521,.074),BRIGHT)
    lightbox((a,y,F2+2.849),4.199,.558,(1,0),
             'busgate_way_top'+h.tag,depth=.133)
    # Blue portable 1F notice at the entrance, not a third exit.
    p,q=h.top+1.713,h.axis+h.face*2.295
    box((p,q,F2+.022),(.46,.491,.044),BASE,caps=(False,True))
    for s in (-1,1):
        box((p,q+s*.212,F2+.605),(.034,.032,1.174),BRIGHT)
    lightbox((p,q,F2+.922),.477,.578,(1,0),'busgate_print_one'+h.tag,depth=.045,trim=.009)
    block(p-.23,q-.246,p+.23,q+.246,F2)
    # From 1F a traveller sees the arrow and floor from beyond the comb.
    front=h.bottom-.367
    for side in (-1,1):
        box((front,h.axis+side*1.12,F1+3.173),(.026,.027,.374),SILVER)
    lightbox((front,h.axis,F1+2.74),3.204,.514,(-1,0),
             'busgate_way_return','busgate_way_arrive'+h.tag,depth=.119)


def build(hall):
    _stairs(hall)
    _escalator(hall)
    _well(hall)
    _lift(hall)
    _wayfinding(hall)
