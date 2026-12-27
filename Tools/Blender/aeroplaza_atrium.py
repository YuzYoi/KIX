"""Fittings in the line of sight between the station and the T2 arch.

The 2F installation diagram and the MultiCube cabinet are in
https://www.jre-sl.co.jp/news/20260304_ho01/ . The fluted column lights,
balconies and two bands of polished stone are visible at
https://scroll-map-japan.com/kix_terminal2_direction/ and in the summer
2026 shot at https://kaigai-note.com/kansai-airport-terminal2/ .
For the shallow background use the orientation on https://aprecio.jp/nodoka/
and the approach photos https://torihikolife.com/kix-lounge-nodoka .
The drawing is schematic. Fittings, planters and recesses here are scaled
from the doorway, not measured. Cut off at the visible shop faces.
"""
from math import cos, pi, sin

from kit import batch, beam, block, box, duplicate, prototype, quad, sign, tube
from aeroplaza_fit import (F, ARCH, FRONT, AL, STEEL, SATIN, SEAL, WARM,
                           PLASTER, GLASS, YP, part, panel, post, downlight,
                           foliage)


def _counterfronts():
    batch('aero.hall.recess',165)
    # The turn to T2 is in front of these shallow shop returns. NODOKA
    # and Lawson face one another in the corridor, on the left and right
    # respectively as one enters from the bridge.
    part(-22.33,-234.98,4.624,-219.48,F+3.252,1.154,PLASTER)
    part(4.624,-234.98,15.09,-229.545,F+3.252,1.154,PLASTER)
    part(-22.33,-219.48,-12.86,FRONT,F+3.252,1.154,PLASTER)
    for s in (-1,1):
        nodoka=s>0
        x,y=(5.63,-232.013) if nodoka else (-5.894,-230.872)
        t=-s
        h=2.68
        w=6.68 if nodoka else 7.15
        width=.691
        lo,hi=sorted((x,x+s*w))
        a,b=sorted((x,x+s*(w+.46)))
        # Turn one bay of the film around the corner. Opaque backing
        # a little way beyond the glazing gives a dark reveal, not a room.
        mat='B8A082' if nodoka else 'DADAD8'
        back='5E4438' if nodoka else '858D8C'
        part(a,-234.96,b,y-1.26,F,3.252,back)
        part(a,y-1.278,b,y+.111,F+2.36,.89,mat)
        block(a-.147,-234.982,b+.147,y+.17,F)
        for j in range(4):
            u=x+s*j*w/3
            box((u,y,F+1.175),(.061,.107,2.35),SATIN)
        panel(lo,y,hi,y,F+.13,2.223,GLASS)
        for c,d,color in ((.071,.142,STEEL),(.196,.102,'254232' if nodoka else '7197B5'),
                          (.613,.741,'CAD5D1' if nodoka else '98B7BF')):
            box(((lo+hi)/2,y+.006,F+c),(w,.019,d),color)
        for c in (1.002,1.036,1.08,1.14):
            box(((lo+hi)/2,y+.014,F+c),(w,.007,.015),'D8D9CF')
        for u in (lo+.5,hi-.5):
            box((u,y-.47,F+2.328),(.46,.31,.039),WARM)
        box((x+s*(w+.137),y-.595,F+1.626),(.417,1.44,3.252),mat)
        signkey='aero_panel_nodoka' if nodoka else 'aero_lit_lawson'
        panelw,panelh=(1.57,.628) if nodoka else (3.294,.488)
        fascia='193729' if nodoka else '3177BC'
        u=x+s*2.06
        box((u,y+.17,F+h),(3.983,.164,.653),fascia)
        sign((u,y+.257,F+h),panelw,panelh,YP,signkey)
        v=(y-234.93)*.5
        box((x+t*.044,v,F+h),(.103,y+234.93,.651),fascia)
        box((x+t*.015,v,F+1.196),(.074,y+234.93,2.392),back)
        for j in range(3):
            q=y-.623-.573*j
            box((x+t*.061,q,F+1.322),(.023,.433,.722),STEEL)
            box((x+t*.08,q,F+1.406),(.022,.39,.427),('B16E47','AD9B7C','C8B79E')[j])
        # A dark timber surround to either side of the inset.
        for u in (x+s*.069,x+s*(w-.04)):
            box((u,y+.079,F+1.183),(.15,.144,2.366),mat)
    # Grey stone pilasters and the frosted end window, seen behind the
    # bench and trailing plants. No connecting route through the hotel.
    part(-5.89,-234.951,5.63,-234.68,F,3.252,'B6CDD6')
    for i in range(11):
        x=-5.871+i*1.148
        box((x,-234.646,F+1.626),(.076,.146,3.252),STEEL)
    for h in (.84,2.34):
        box((-.13,-234.613,F+h),(11.57,.105,.086),STEEL)
    for x,y in ((-4.541,-227.),(4.18,-229.708),(-11.07,-221.75),
                (-18.085,-222.),(12.844,-230.185)):
        _pier(x,y,3.252)
    box((-.22,-233.03,F+.37),(8.766,1.083,.74),'B9B3A4')
    box((-.22,-233.03,F+.78),(8.848,1.127,.091),'6F6658')
    for u in (-3.87,-1.55,.71,3.01):
        foliage(u,-232.961,F+.824,2.08,.829,.73,int((u+5)*100),26)
    # Single settee faces the bridge at the back of the photographed hall.
    for x in (-3.02,.79):
        box((x,-230.498,F+.21),(2.643,.721,.42),'65503F')
        box((x,-230.497,F+.433),(2.78,.819,.116),'85705D')
        box((x,-230.824,F+.739),(2.775,.119,.501),'745B4A')
        block(x-1.41,-230.947,x+1.41,-230.08,F)
    # The edge visible over the transfer hall, with its polished return.
    for a,b,c,d in ((-22.3,FRONT,-12.86,FRONT),(-12.86,FRONT,-12.86,-219.48),
                    (-12.86,-219.48,4.624,-219.48),(4.624,-219.48,4.624,-229.545),
                    (4.624,-229.545,14.869,-229.545)):
        beam((a,b,F+3.329),(c,d,F+3.329),.102,.05,'metal:B8AD9C')
        beam((a,b,F+4.396),(c,d,F+4.396),.134,.095,AL)
        panel(a,b,c,d,F+4.437,1.194,GLASS)
        tube((a,b,F+5.634),(c,d,F+5.634),.041,'metal:9F8D78',8)
        intervals=max(1,round(((c-a)**2+(d-b)**2)**.5/1.94))
        for i in range(intervals):
            t=i/intervals
            post(a+(c-a)*t,b+(d-b)*t,F+4.434,1.2,.033,AL,8)
    part(-22.328,-234.97,17.99,-234.573,F+4.41,5.616,'wall:D7CBB4')
    part(-22.32,-234.96,-17.048,FRONT,F+4.41,5.61,'wall:D7CBB4')
    part(-22.31,-234.944,-16.511,FRONT,F,3.252,'wall:BDB8AD')
    part(-16.52,-234.941,-12.926,-226.341,F,3.252,'wall:AD9C86')
    for s in (-1,1):
        for i in range(5):
            x=s*(1.28+i*2.154)
            box((x,-234.553,F+5.88),(1.819,.141,2.889),'6E746D')
            box((x,-234.472,F+5.88),(1.697,.027,2.739),'A2B5B8')
    batch('aero.lights.recess',108)
    for y in (-221.,-224.75,-228.5,-231.867):
        for x in (-12.925,-9.634,-6.34,-3.05,.25,3.55):
            if x<=-6.34 and y<-230:continue
            downlight(x,y,F+3.252,.083)
    for x in (5.32,7.4,9.48,11.56,13.64):
        downlight(x,-230.18,F+3.252,.084)


def _pier(x,y,h):
    angle=pi/8
    box((x,y,F+.84),(.834,.834,1.68),'816653',angle)
    box((x,y,F+1.674),(.855,.855,.08),'metal:9D8874',angle)
    box((x,y,F+(h+1.699)*.5),(.76,.76,h-1.68),AL,angle)
    # Include the widest corners of the turned metal collar.
    half=.855*(cos(angle)+sin(angle))*.5+.003
    block(x-half,y-half,x+half,y+half,F)


def _locker(x,y,nx,ny):
    """Seven folded steel bays and one terminal. Enamel, masked door gaps,
    individual recessed pulls and tiny status slits on each rental door.
    Local U runs towards the viewer's right. All gaps expose the dark body.
    """
    pitch=.431
    w=8*pitch
    def loc(u,b,h):return x-ny*u+nx*b,y+nx*u+ny*b,F+h
    def case(u,b,h,a,d,r,mat):
        box(loc(u,b,h),(a,d,r) if ny else (d,a,r),mat)
    def print_(u,b,h,a,r,mat):
        quad(loc(u-a/2,b,h-r/2),loc(u+a/2,b,h-r/2),
             loc(u+a/2,b,h+r/2),loc(u-a/2,b,h+r/2),mat)
    case(0,0,.062,w-.072,.557,.124,STEEL)
    case(0,0,1.011,w,.641,1.884,'565A59')
    case(0,.007,1.954,w+.013,.695,.045,'D6D1C9')
    for d in (-1,1):
        case(d*(w/2-.008),.005,1.04,.039,.664,1.86,'C7C6C0')
    cols=('F3C119','E89C24','DD6C38','BB5460','986394','666BA3','639EB8')
    for i in range(8):
        center=(i-3.5)*pitch
        if i==1:
            case(center,.328,1.018,.42,.039,1.844,'D1CFC9')
            for z,width,rise,m in ((1.58,.314,.479,'F8F8EF'),(1.178,.139,.102,STEEL),
                                    (.603,.319,.124,SEAL),(.921,.114,.109,'656360')):
                print_(center,.355,z,width,rise,m)
            for u in (-.12,.11):print_(center+u,.355,1.088,.089,.016,SEAL)
            print_(center,.357,1.605,.211,.067,'689BBC')
            continue
        levels=(.107,.597,.844,1.082,1.327,1.561,1.932) if i==0 else (
                (.107,1.023,1.559,1.932) if i<6 else (.107,1.022,1.932))
        for j,(lo,hi) in enumerate(zip(levels,levels[1:])):
            mid=(lo+hi)*.5
            case(center,.33,mid,pitch-.014,.036,hi-lo-.009,'D7D3CD')
            # Coloured overlapping square motif clipped by each door seam.
            if i>1:
                for l in range(6,-1,-1):
                    u=-.463+l*.159
                    v=.573+l*.145
                    a,b=max(u-.502,center-pitch/2+.009),min(u+.502,center+pitch/2-.009)
                    c,d=max(v-.465,lo+.007),min(v+.465,hi-.007)
                    if b>a and d>c:
                        print_((a+b)/2,.356-.001*l,(c+d)/2,b-a,d-c,cols[l])
            print_(center+.116,.361,mid,.052,.121,SEAL)
            print_(center+.132,.364,mid,.009,.102,STEEL)
            print_(center+.181,.361,mid,.042,.166,STEEL)
            print_(center+.181,.364,mid+.044,.033,.022,
                   'light:83CF82' if (i+j)%5 else '91A99D')
    a,b=loc(-w*.5-.033,.383,0),loc(w*.5+.033,-.339,0)
    block(min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1]),F)


def _kiosks():
    batch('aero.hall.multicube',72)
    # Back-to-back MH-10 and MH-11 on the bus side. MH-12 is set across
    # the aisle, perpendicular to them. The release does not specify sizes.
    _locker(8.55,-216.232,0,1)
    _locker(8.55,-216.886,0,-1)
    _locker(-6.387,-216.609,-1,0)
    batch('aero.hall.stanchions',109)
    for s in (-1,1):
        x=s*5.638
        box((x,-216.54,F+1.18),(.813,4.193,2.36),'metal:928E82')
        box((x,-216.54,F+1.287),(.894,4.212,1.921),'454848')
        block(x-.47,-218.679,x+.47,-214.401,F)
        # Black freestanding information cases by the station doors.
        # https://hfoeg.jp/archives/78036 shows the side and 'i' locator.
        # Repeat the two existing orientation panels on the recessed face.
        face=x-s*.452
        for j,key in enumerate(('directory','nikko')):
            y=-215.79-j*1.439
            box((face,y,F+1.25),(.022,1.228,1.781),SATIN)
            sign((face-s*.017,y,F+1.25),1.048,1.665,(-s,0),'aero_panel_'+key)
        for j in (-1,1):
            y=-216.54+j*1.729
            for k in range(4):
                box((face,y,F+.54+k*.11),(.017,.351,.019),STEEL)
            tube((face,y,F+1.995),(face-s*.014,y,F+1.995),.118,'ECEEE6',14)
            box((face-s*.019,y,F+1.973),(.012,.029,.089),SEAL)
            tube((face-s*.014,y,F+2.045),(face-s*.026,y,F+2.045),.019,SEAL,8)
        for a in (-1,1):
            panel(x-.4,-216.54+2.116*a,x+.4,-216.54+2.116*a,
                  F+.74,1.22,'67797C')
        for d in (-1,1):
            y=-216.54+d*2.43
            post(x,y,F,.919,.024,SATIN,8)
            tube((x-.47,y,F+.918),(x+.47,y,F+.918),.021,AL,8)
            for u in (-.47,.47):post(x+u,y,F,.926,.021,AL,8)
            block(x-.506,y-.064,x+.506,y+.064,F)


def _standard():
    # The characteristic free-standing silver clusters have separate upper
    # and lower dark grilles and a shallow, upturned luminaire at the apex.
    prototype('aero.hall.standard')
    for i in range(5):
        x,y=(.248*cos(pi*i/2),.248*sin(pi*i/2)) if i<4 else (0.,0.)
        r=.164 if i<4 else .175
        height=2.154 if i<4 else 2.779
        tube((x,y,0),(x,y,height),r,AL,10,caps=(False,True))
        for h in ((.289,1.846) if i<4 else (2.485,)):
            post(x,y,h,.191,r+.004,'27292B',10)
            for step in range(1,4):
                post(x,y,h+step*.045,.012,r+.012,SATIN,8)
    post(0,0,2.77,.59,.028,SATIN,8)
    tube((0,0,3.343),(0,0,3.394),.289,WARM,12)
    # Rolled, perforated shade, approximated by six bent aluminium strips.
    for i in range(-3,3):
        def rim(t,u):return (t*.187,u*.414,3.319+.018*t*t)
        quad(rim(i,-1),rim(i+1,-1),rim(i+1,1),rim(i,1),'metal:AAA59B')
    for x,y in ((10.66,-226.785),(-9.732,-221.491),(9.677,-214.472)):
        duplicate('aero.hall.standard',(x,y,F),77)
        block(x-.44,y-.44,x+.44,y+.44,F)


def _planters():
    batch('aero.hall.planters',102)
    for i,(x,y,w,d) in enumerate(((10.668,-228.303,6.32,1.244),
                                  (-10.799,-217.684,1.344,6.17),
                                  (-10.764,-225.455,1.412,5.833))):
        box((x,y,F+.174),(w,d,.348),'C5B59E',caps=(False,True))
        box((x,y,F+.344),(w+.062,d+.062,.062),'ECDFCC')
        box((x,y,F+.366),(w-.216,d-.212,.029),'605341')
        block(x-w/2-.166,y-d/2-.165,x+w/2+.166,y+d/2+.165,F)
        for j in range(5):
            a,b=x+(j-2)*w/5 if w>d else x,y+(j-2)*d/5 if d>w else y
            foliage(a,b,F+.38,1.13,.986,.591 if j%2 else .442,61+i*10+j,24)
        if i!=2:
            x+=1.24 if w>d else 0
            for h,direction in ((1.842,1),(1.178,-1)):
                p=(x,y,F+.376)
                q=(x+.11*direction,y+.062,F+h)
                tube(p,q,.042,'725234',7)
                for j in range(3):
                    a=q[0]+.392*cos(2*pi*j/3)
                    b=q[1]+.35*sin(2*pi*j/3)
                    tube(q,(a,b,q[2]+.248),.014,'7D653A',5)
                    foliage(a,b,q[2]+.242,.321,.276,.193,j+17*i+82,11)


def _stone():
    # The 0.8m tile joints and roughness come from the station shader.
    # Here only the continuous brown inlay bands and entrance mat are added.
    batch('aero.hall.paving',110)
    for x in (-4.8,4.8):
        part(x-.391,-232.12,x+.391,-211.96,F,.0032,'floor:B9A38F',
             caps=(False,True))
    for y in (-220.84,-227.96):
        part(-4.4,y-.28,4.4,y+.28,F,.003,'floor:CAB5A1',caps=(False,True))
        part(5.19,y-.28,15.59,y+.28,F,.003,'floor:CAB5A1',caps=(False,True))
    for j in range(20):
        def p(j,r):
            t=pi-.558+j*.0558
            return 23.05+r*cos(t),ARCH+r*sin(t),F+.006
        quad(p(j,6.596),p(j,5.782),p(j+1,5.782),p(j+1,6.596),'floor:978270')
    for u in (-1,1):
        y=ARCH+u*4.44
        box((9.791,y,F+.002),(9.197,.491,.004),'floor:A08C78',caps=(False,True))


def build():
    _counterfronts()
    _kiosks()
    _standard()
    _planters()
    _stone()
