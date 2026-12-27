"""Exterior set dressing, in metres. No route or collision geometry.

obayashi03, obayashi08, pop0_01, rpbw02, daas00 and nkh_9 inform equipment,
paving, taxiway shoulders and planting. Positions and sizes are estimates.
The fleet, jetways and terminal are built in separate modules. The aircraft
and tow train at gate 20 have dedicated models here.
For the terminal's interior visibility test only island.apron.* is airside.
The island.land.* groups remain in sight from the station footbridge.
"""
from math import acos, cos, sin, pi, sqrt
from random import Random
import kit
from kit import batch, duplicate, box, beam, tube, quad, tri
from airside import G as APRON
from station import G as GROUND, CX
from gate_layout import GATES

CZ_X=GATES[20].stand_x


STEEL = 'metal:919FA1'
ALLOY = 'metal:C1CBCC'
IRON = 'metal:475662'
TIRE = '202B32'
IVORY = 'DBDDD7'
ORANGE = 'E97122'
GOLD = 'E2A12F'
BLUE = '23557F'

# Gate 20, CZ390, B-32M7 (A321-251NX). Airbus A321 AC, July 2026:
# 2-2-0 figs. 991-010/011, 2-7-0 and 2-12-0 fig. 991-057. Longitudinal
# stations are measured aft of the radome, heights above the apron.
# Port is +X. The published envelope constrains an approximate loft.
_NOSE = GATES[20].stand_y
_CZ_SHIFT = _NOSE - GATES[20].template_y
_L1 = 5.04
_SILL = 3.47
_MAIN = 21.97
_TRACK = 7.59
_TYRE = .575
PAINT = 'B8C5CB'
BELLY = 'A3AFB6'
PEARL = '0569A7'
CZ_BLUE = '0064A8'
NAVY = '102F57'
RIM = 'metal:92A7B3'
SEAL = '354858'


def _grid(rows, color, *, wrap=False, smooth=True, reverse=False):
    """One shared vertex per grid intersection. Preserve smooth curved normals."""
    n = len(rows[0])
    faces, materials = [], []
    for i in range(len(rows)-1):
        for j in range(n if wrap else n-1):
            a, b = i*n+j, i*n+(j+1)%n
            face = (a,b,b+n,a+n)
            faces.append(face[::-1] if reverse else face)
            materials.append(color(i,j) if callable(color) else color)
    kit.cur.add([p for row in rows for p in row],faces,materials[0],len(faces) if smooth else 0)
    kit.cur.m[-len(faces):] = materials


def _air(u,v,h):
    return CZ_X+u,_NOSE+v,APRON+h


# Station, centre height, lateral and vertical radii. A single mesh carries
# the fuselage paint, so its normals and its depth survive grazing views.
_SECTIONS = (
    (0,3.213,.029,.028),(.036,3.211,.211,.184),(.098,3.207,.362,.316),
    (.164,3.202,.489,.428),(.275,3.194,.654,.574),(.394,3.184,.782,.672),
    (.529,3.18,.898,.757),(.696,3.189,1.032,.848),(.896,3.206,1.162,.941),
    (1.12,3.222,1.287,1.028),(1.342,3.24,1.394,1.106),
    (1.603,3.303,1.498,1.252),(1.947,3.436,1.631,1.503),
    (2.42,3.594,1.762,1.726),(2.99,3.724,1.874,1.889),
    (3.45,3.766,1.936,1.974),(4.21,3.834,1.968,2.054),
    *((v,3.85,1.975,2.07) for v in (5.04,5.92,13.36,14.96,21.74,30.10,31.09)),
    (32.12,3.862,1.971,2.058),(32.51,3.875,1.967,2.045),
    (32.88,3.88,1.965,2.04),(34.26,3.93,1.931,1.991),
    (36.47,4.068,1.822,1.848),(38.9,4.367,1.599,1.521),
    (41.2,4.663,1.151,1.126),(42.73,4.871,.753,.721),
    (43.97,5.004,.394,.389),(44.51,5.052,.242,.237))
_BAND = ((0,.156,.302,.45) +
         tuple(acos((h-3.85)/2.07) for h in
               (5.58,5.36,5.08,4.78,4.51,4.115,3.922,3.687,3.645,3.47,3.267,3.225,3.037)) +
         (2.122,2.28,2.434,2.592,2.75,2.894,3.02,pi))
_ANGLES = _BAND+tuple(-a for a in _BAND[-2:0:-1])


def _profile(v):
    for a,b in zip(_SECTIONS,_SECTIONS[1:]):
        if v<=b[0]:
            t=(v-a[0])/(b[0]-a[0])
            return tuple(a[k]+(b[k]-a[k])*t for k in (1,2,3))
    raise ValueError(v)


def port_skin(gate,v,z):
    """CZ390 port half-width, aft from nose and absolute Blender Z."""
    end=_SECTIONS[-1][0]
    if gate!=20 or not -1.e-8<=v<=end+1.e-8:
        return None
    h,w,r=_profile(max(0,min(v,end)))
    offset=(z-APRON-h)/r
    return w*sqrt(max(0,1-offset*offset)) if abs(offset)<=1+1e-10 else None


def stand():
    """CZ390 in the same absolute coordinates and units as fleet.stands()."""
    y,z=round(_NOSE+_L1,3),APRON+_SILL
    x=CZ_X+port_skin(20,_L1,z)
    return dict(flight='CZ390',model='A21N',reg='B-32M7',length=_SECTIONS[-1][0],
                span=35.80,main=_MAIN,wheelbase=16.90,track=_TRACK,radius=_TYRE,
                heading=0.,nose=(CZ_X,_NOSE,APRON),door=(x,y,z),doorR=(2*CZ_X-x,y,z))


def _skin(v, angle, proud=0):
    h,w,r=_profile(v)
    return _air((w+proud)*sin(angle),v,h+(r+proud)*cos(angle))


def _side(s,v,h,proud=0):
    z,w,r=_profile(v)
    return _air(s*(w*sqrt(1-((h-z)/r)**2)+proud),v,h)


def _fuselage():
    rows=[]
    for v,h,w,r in _SECTIONS:
        # The stripe follows a shallow drop over the radome.
        row=[]
        drop=.195*max(0,1-v/5.04)**2
        def boundary(k):
            value=(3.85+2.07*cos(_BAND[k])-drop-h)/r
            return acos(max(-.788,min(.788,value)))
        upper,lower=boundary(10),boundary(16)
        for j,a in enumerate(_ANGLES):
            k=min(j,len(_ANGLES)-j)
            if 1.342<=v<5.04:
                # Rescale the arcs above and below the band as well. This
                # keeps every ring strictly ordered even at the small cap.
                if k<=10:
                    t=upper*_BAND[k]/_BAND[10]
                elif k>=16:
                    t=pi-(pi-lower)*(pi-_BAND[k])/(pi-_BAND[16])
                else:
                    p=(cos(_BAND[10])-cos(_BAND[k]))/(cos(_BAND[10])-cos(_BAND[16]))
                    t=acos(cos(upper)+p*(cos(lower)-cos(upper)))
                a=t if a>=0 else -t
            # Stepped, chamfered ends of the three blue stripes.
            if (v,k) in ((31.09,16),(32.88,13),(32.88,14),(34.26,11)):
                vtx=v-.231
            else:
                vtx=v
            row.append(_air(w*sin(a),vtx,h+r*cos(a)))
        rows.append(row)
    def finish(i,j):
        v=_SECTIONS[i][0]
        k=min(j,len(_ANGLES)-1-j)
        if k<10:
            return PAINT
        if k<16:
            if v>=(34.26,34.26,32.88,32.88,32.88,31.09)[k-10]:
                return PAINT if k<14 else BELLY
            return (PEARL,'C4C4B4',NAVY,NAVY,'C4C4B4',PEARL)[k-10]
        return BELLY
    first=len(kit.cur.f)
    _grid(rows,finish,wrap=True)
    # Split the tapered radome on the actual livery waterlines. Sampling
    # a tiny projected decal here broke up the stripes at grazing angles.
    # Share cut vertices between adjacent faces to keep the dome smooth.
    mesh=kit.cur
    cut={}
    def level(i):
        _,y,z=mesh.v[i]
        return round(z-APRON+.195*(1-(y-_NOSE)/5.04)**2,9)
    def split(poly,h):
        high,low=[],[]
        for a,b in zip(poly,poly[1:]+poly[:1]):
            za,zb=level(a),level(b)
            if za>=h: high.append(a)
            if za<=h: low.append(a)
            if (za-h)*(zb-h)<0:
                key=(min(a,b),max(a,b),h)
                if key not in cut:
                    t=(h-za)/(zb-za)
                    cut[key]=len(mesh.v)
                    mesh.v.append(tuple(u+t*(v-u) for u,v in zip(mesh.v[a],mesh.v[b])))
                high.append(cut[key])
                low.append(cut[key])
        return high,low
    dome=sum(v<1.342 for v,*_ in _SECTIONS)
    for face in range(first,first+len(_ANGLES)*dome):
        remaining=list(mesh.f[face])
        pieces=[]
        for h,ink in ((3.922,PAINT),(3.687,PEARL),(3.645,'C4C4B4'),
                      (3.267,NAVY),(3.225,'C4C4B4'),(3.037,PEARL)):
            top,remaining=split(remaining,h)
            if len(top)>=3:
                pieces.append((tuple(top),ink))
            if not remaining:
                break
        if len(remaining)>=3:
            pieces.append((tuple(remaining),BELLY))
        mesh.f[face],mesh.m[face]=pieces[0]
        for poly,ink in pieces[1:]:
            mesh.f.append(poly)
            mesh.m.append(ink)
            mesh.smooth.append(True)
    # The cabin window chart follows the taper aft. It replaces individually
    # modelled glazing and gaskets at 50 window positions per side.
    # On B-32M7 the Chinese titles read nose to tail on both flanks:
    # from starboard the first character is at screen right. Never mirror
    # individual glyphs. Latin text reads left to right from either side.
    stations=[p[0] for p in _SECTIONS]
    for a,b,top,base,key in ((5.92,34.26,7,9,'cabin'),(5.92,13.36,4,7,'zh'),(14.96,21.74,4,7,'en'),
                              (32.51,34.26,6,7,'reg'),(30.10,32.12,12,14,'neo')):
        for s in (-1,1):
            label=key+'_r' if s<0 and key=='zh' else key
            for i in range(stations.index(a),stations.index(b)):
                for j in range(top,base):
                    k=j if s>0 else len(_ANGLES)-1-j
                    idx=first+i*len(_ANGLES)+k
                    direction=1 if key=='cabin' else s
                    def uv(u,t):
                        return (.5+direction*((stations[u]-a)/(b-a)-.5),
                                (cos(_BAND[t])-cos(_BAND[base]))/(cos(_BAND[top])-cos(_BAND[base])))
                    points=[uv(i,j),uv(i,j+1),uv(i+1,j+1),uv(i+1,j)]
                    kit.cur.uv[idx]=points if s>0 else [points[t] for t in (1,0,3,2)]
                    kit.cur.m[idx]='sign:paint_cz_'+label
    kit.cur.add(rows[0],[tuple(range(len(_ANGLES)))],NAVY)
    # Close the annulus to the recessed APU nozzle at the back.
    ring=[_air(.218*sin(a),44.506,5.052+.211*cos(a)) for a in _ANGLES]
    inner=[_air(.162*sin(a),44.485,5.052+.156*cos(a)) for a in _ANGLES]
    _grid([rows[-1],ring,inner],lambda i,j:RIM if i else IRON,wrap=True)
    kit.cur.add(inner,[tuple(range(len(_ANGLES)-1,-1,-1))],'1B2C39')


def _flightdeck():
    # The corners are in longitudinal/angular space. The front windows are
    # raked back from the radome. The rear pane is narrower than the slider.
    panes=(((1.239,.028),(1.969,.979),(1.927,.024),(2.459,.783)),
           ((2.033,1.016),(2.914,1.264),(2.527,.811),(3.104,.971)),
           ((3.019,1.292),(3.584,1.331),(3.207,.994),(3.658,1.032)))
    for s in (-1,1):
        for k,(a,b,c,d) in enumerate(panes):
            def point(u,v,lip=.032):
                y,angle=((1-v)*(a[i]*(1-u)+b[i]*u)+v*(c[i]*(1-u)+d[i]*u)
                         for i in (0,1))
                y-=(.561 if k==0 else .104)*u*(1-u)
                return _skin(y,s*angle,lip)
            # Rounded corners and a narrow annular reveal. Each pane has
            # one tint across its full height; reflections supply the gradient.
            cols=(0,.024,.057,.22,.41,.59,.78,.943,.976,1) if not k else (0,.039,.087,.47,.913,.961,1)
            rows=[]
            for j,v in enumerate((0,.039,.079,.49,.921,.961,1)):
                row=[]
                for i,u in enumerate(cols):
                    edge=min(i,len(cols)-i-1,j,6-j)
                    radius=.036 if k else .023
                    inset=radius if i in (0,len(cols)-1) and j in (0,6) else 0
                    row.append(point(u+(1-2*u)*inset,v+(1-2*v)*inset,
                                     (.022,.039,.027)[min(edge,2)]))
                rows.append(row)
            def pane(i,j):
                edge=min(i,5-i,j,len(cols)-2-j)
                return (RIM,'101E29','254459' if not k else '172C3B')[min(2,edge)]
            _grid(rows,pane,reverse=s<0)
            # Return the metal retainer to the curved shell. The edge
            # remains closed when viewed from the neighbouring gate.
            rim=(rows[0]+[r[-1] for r in rows[1:-1]]+
                 rows[-1][::-1]+[r[0] for r in rows[-2:0:-1]])
            inner=[(CZ_X+(x-CZ_X)*.96,y+.016,z-.043) for x,y,z in rim]
            _grid([inner,rim],BELLY,wrap=True,smooth=False,reverse=s<0)
            if not k:
                beam(point(.105,.115,.061),point(.46,.158,.062),.019,.021,TIRE)
                beam(point(.276,.133,.064),point(.702,.421,.063),.023,.021,'101E29')
                tube(point(.105,.115,.058),point(.105,.115,.081),.034,IRON,8)


def _probes():
    for s in (-1,1):
        # Pitot and angle-of-attack probes project clear of the paint.
        beam(_skin(2.62,s*1.729,.034),_skin(2.25,s*1.758,.212),.045,.051,IRON)
        beam(_skin(2.26,s*1.758,.205),_skin(2.04,s*1.764,.281),.028,.023,RIM)
        # Small service cover and four broken corner markings in the dark
        # band, clear of the actual ground power connector aft of the cover.
        def panel(v,h,w,d,off,ink):
            _grid([[_side(s,v+u,h+t,off) for u in (-w*.5,w*.5)]
                   for t in (-d*.5,d*.5)],ink,reverse=s<0)
        panel(1.874,3.405,.244,.215,.012,'28466A')
        panel(1.874,3.405,.151,.154,.016,RIM)
        panel(1.874,3.405,.083,.087,.019,'B9C7CB')
        for a in (-1,1):
            for b in (-1,1):
                panel(1.874+.142*a,3.405+.117*b,.084,.015,.018,'BFBFAD')
                panel(1.874+.176*a,3.405+.087*b,.016,.065,.018,'BFBFAD')
    for y,w in ((.874,.016),(4.076,.012),(11.95,.009),(30.1,.011)):
        _grid([[_skin(v,i*pi/24,.008) for i in range(48)] for v in (y,y+w)],'8596A1',wrap=True)
    # Static ports, lower nose gear bay doors and small service stencils.
    for s in (-1,1):
        for v,h,w,d,col in ((3.31,2.88,.176,.085,IRON),(3.31,2.88,.133,.043,STEEL),
                             (4.52,3.275,.088,.033,'C4C4B4'),(5.58,3.293,.112,.034,IVORY),
                             (6.04,2.819,.165,.057,'8596A1')):
            _grid([[_side(s,v+dy,h+dz,.019 if col==STEEL else .013) for dy in (-w*.5,w*.5)]
                   for dz in (-d*.5,d*.5)],col,reverse=s<0)
        _grid([[_skin(v,s*t,.012) for t in (2.88,2.902,3.122)]
               for v in (3.389,3.422,4.696,4.719)],
              lambda i,j:'788894' if i!=1 or not j else BELLY,reverse=s<0)


def _port(s,y,h,w,d,border,tint):
    """Chamfered cabin window and reveal on the local pressure shell."""
    pts=((-1,-.53),(-.57,-1),(.57,-1),(1,-.53),(1,.53),(.57,1),(-.57,1),(-1,.53))
    def loop(inset):
        return [_side(s,y+a*(w*.5-inset),h+b*(d*.5-inset),.016) for a,b in pts]
    inside=loop(border)
    _grid([loop(0),inside],'74879A',wrap=True,reverse=s<0)
    kit.cur.add(inside,[tuple(range(8))[::s]],tint)


def _door(s,y,sill,width,height):
    corners=((-1,-.8),(-.89,-.95),(-.69,-1),(.69,-1),(.89,-.95),
             (1,-.8),(1,-.4),(1,0),(1,.4),(1,.8),(.89,.95),(.69,1),
             (-.69,1),(-.89,.95),(-1,.8),(-1,.4),(-1,0),(-1,-.4))
    def loop(inset):
        return [_side(s,y+u*(width*.5-inset),sill+height*.5+v*(height*.5-inset),.022)
                for u,v in corners]
    _grid([loop(0),loop(.032)],'667885',wrap=True,reverse=s<0)


def _cabin():
    for s in (-1,1):
        for y,sill,w,h in ((_L1,_SILL,.81,1.85),(18.7,3.94,.57,1.04),
                           (26.82,3.90,.76,1.37),(36.47,3.53,.81,1.85)):
            _door(s,y,sill,w,h)
            _port(s,y,4.428,.148,.174,.016,'182C3C')
            for off,lo,hi,ink in ((-.168,4.321,4.367,SEAL),(.154,4.529,4.602,'A6513C')):
                _grid([[_side(s,y+off+u,z,.03) for u in (-.068,.068)]
                       for z in (lo,hi)],ink,reverse=s<0)
        # Sill guard over the darker colour band on the entry doors.
        for v,h in ((_L1,_SILL-.011),(36.47,3.519)):
            _grid([[_side(s,v+u,z,.026) for u in (-.463,.463)] for z in (h-.061,h)],
                  RIM,reverse=s<0)
    for y in (5.58,27.38,34.94):
        quad(_air(0,y,5.897),_air(0,y+.393,5.897),_air(0,y+.214,6.201),
             _air(0,y+.124,6.21),STEEL)
    tube(_air(0,14.74,5.903),_air(0,14.74,6.018),.086,'BB3E31')
    _door(-1,29.62,2.08,1.82,1.195)
    _door(-1,33.22,2.465,.96,.922)
    # Starboard forward baggage door, hinged upwards over the loader.
    v=8.16
    rows=[[_side(-1,v+u,h,.028) for u in (-.905,.905)]
          for h in (2.05,2.191,2.374,2.602,2.851,3.12,3.267)]
    _grid(rows,'182730',reverse=True)
    # Lip from the door sill to the first roller, above the belt tread.
    _grid([[_side(-1,v+u,2.153,.037) for u in (-.493,.493)],
           [_air(-1.287,v+u,2.167) for u in (-.493,.493)]],RIM)
    _door(-1,v,2.05,1.867,1.22)
    def hatch(a,b):
        return _air(-1.868-a,v+b,3.263+.745*a-.254*a*a)
    _grid([[hatch(a,b) for b in (-.923,.923)] for a in (0,.48,.949,1.336)],BELLY)
    for b in (-.851,.851):
        beam(_side(-1,v+b,2.761,.021),hatch(.916,b),.041,.043,STEEL)
    for i in range(5):
        b=(i-2)*.436
        beam(hatch(0,b),hatch(1.335,b),.052,.061,IRON)
    beam(hatch(1.333,-.93),hatch(1.333,.93),.067,.078,RIM)


def _fin_uv(v,h):
    # Coordinates match cz390._kapok. Saturate only in plain blue margins.
    return (max(.002,min(.998,(v-36)/9.12)),max(.002,min(.998,(h-6.27)/3.8)))


def _flower(rows,uv,reverse):
    """Map the same original artwork onto both fin faces and sharklets."""
    first=len(kit.cur.f)
    _grid(rows,'sign:paint_cz_flower',reverse=reverse)
    for i in range(len(rows)-1):
        for j in range(len(rows[0])-1):
            corners=(uv[i][j],uv[i][j+1],uv[i+1][j+1],uv[i+1][j])
            kit.cur.uv[first]=corners[::-1] if reverse else corners
            first+=1


def _wings():
    # Half-span, leading and trailing station, datum and local thickness.
    spans=((1.47,15.977,23.286,2.742,.842),(2.29,17.25,23.28,2.787,.762),
           (6.28,19.33,23.28,3.059,.546),(8.22,20.35,23.84,3.234,.461),
           (11.15,21.88,24.69,3.523,.357),(16.13,24.48,26.12,3.913,.164),
           (16.97,24.92,26.4,4.066,.121),(17.46,25.37,26.56,4.412,.106),
           (17.72,25.90,26.88,5.083,.093),(17.734,25.993,26.936,5.197,.090),
           (17.799,26.427,27.195,5.729,.078),(17.813,26.516,27.248,5.838,.075),
           (17.9,27.28,27.72,6.81,.053))
    foil=((0,0),(.017,.342),(.106,.506),(.134,.532),(.146,.532),
          (.332,.573),(.714,.34),(.728,.334),(.982,.078),(1,0),
          (.818,-.127),(.311,-.408),(.106,-.35),(.017,-.232))
    for s in (-1,1):
        # The wing root and gear well have one common belly fairing. It
        # disappears into the pressure shell well ahead of the rear door.
        _fairing(1.385*s,((14.762,2.591,.072,.078),(15.857,2.558,.479,.315),
                          (17.332,2.493,.885,.592),(19.34,2.47,1.121,.678),
                          (22.54,2.459,1.186,.689),(23.84,2.444,1.015,.612),
                          (25.17,2.435,.694,.415),(26.418,2.526,.093,.105)),BELLY,12)
        def section(u,v,b,z,w):
            return [_air(u*s,v+(b-v)*f,z+w*h) for f,h in foil]
        rows=[section(*span) for span in spans]
        def enamel(i,j):
            if j in (0,13):
                return RIM
            if j in (3,6):
                return '50646D'
            if j>8:
                return '697D8B'
            return '8C9DAB' if j in (1,7) else 'A1AFBC'
        _grid(rows[:8],enamel,wrap=True,reverse=s>0)
        # Project in fore/aft metres, not fractions of chord. Otherwise the
        # wingtip logo shears toward the tip along the swept leading edge.
        uv=[[_fin_uv(40.917+(y-_NOSE-26.65)*6.57,8.15+(h-5.46)*6.57)
             for _,y,_ in row] for row,(_,_,_,h,_) in zip(rows[7:],spans[7:])]
        _flower([r+[r[0]] for r in rows[7:]],[r+[r[0]] for r in uv],s>0)
        kit.cur.add(rows[-1],[tuple(range(len(foil)))[::-s]],CZ_BLUE)
        # The retracted slats, spoiler ends and ailerons have distinct
        # panel breaks. Place these lines on the existing airfoil grid.
        for k in (1,2,3,4,5):
            a=rows[k]
            b=rows[k+1]
            gap=.022/(spans[k+1][0]-spans[k][0])
            for lo,hi in ((0,3),(5 if k in (2,4) else 6,9)):
                edge=a[lo:hi+1]
                adjacent=b[lo:hi+1]
                # A mild offset towards the upper surface avoids crossing
                # the lower skin where the wing tapers to the trailing edge.
                def line(t):
                    return [(x+t*(q-x),y+t*(r-y),h+t*(z-h)+.007)
                            for (x,y,h),(q,r,z) in zip(edge,adjacent)]
                _grid([line(0),line(gap)],'6D7C86',reverse=s>0)
        for u,v,b,z,w in spans[2:5]:
            _fairing(u*s,((b-1.122,z-.058,.046,.067),(b-.53,z-.123,.129,.148),
                           (b+.193,z-.129,.107,.107),(b+.736,z-.106,.038,.033)),
                     '8394A0',6)
            # Flush hinge cover above each flap-track fairing.
            beam(_air(u*s,v+(b-v)*.745,z+w*.347),_air(u*s,b-.106,z+.031),.035,.024,'6D7C86')
        # Spanwise tailplane has dihedral and a small elevator break.
        _grid([section(.667,37.2,42.53,4.68,.322),
               section(5.723,40.764,43.228,5.301,.149),
               section(6.225,41.45,43.27,5.35,.098)],enamel,wrap=True,reverse=s>0)
        box(_air(s*17.098,25.076,4.154),(.164,.189,.083),'light:BC2B29' if s>0 else 'light:389478')
        # Vertical stabiliser with a fillet at the root and a separate
        # rudder break. UV uses actual longitudinal and vertical metres.
        fin=((34.384,42.462,5.45,.261),(36.024,42.615,6.101,.256),
             (36.316,42.659,6.27,.249),(37.335,42.812,6.861,.224),
             (40.052,43.334,10.07,.146),(41.387,43.591,11.647,.108),
             (41.724,43.647,11.895,.098))
        # The narrow rudder recess changes the normals without breaking
        # the white outline or repainting the flower at the hinge.
        airfoil=((0,0),(.07,.653),(.244,1),(.579,.815),(.681,.669),
                 (.686,.615),(.691,.652),(1,0))
        rows=[]; uv=[]
        for fore,aft,h,w in fin:
            rows.append([_air(s*w*t,fore+v*(aft-fore),h) for v,t in airfoil])
            uv.append([_fin_uv(fore+v*(aft-fore),h) for v,t in airfoil])
        _flower(rows,uv,s<0)
        if s<0:
            left=rows[-1]
        else:
            right=rows[-1]
    tri(left[0],right[1],left[1],CZ_BLUE)
    _grid([right[1:-1],left[1:-1]],CZ_BLUE,smooth=False)
    tri(left[-2],right[-2],left[-1],CZ_BLUE)


def _fairing(u,profile,colour,n=8):
    """Swept elliptical fairings following the local airfoil or nacelle."""
    rows=[[_air(u+w*sin(k*2*pi/n),v,h+r*cos(k*2*pi/n)) for k in range(n)]
          for v,h,w,r in profile]
    _grid(rows,colour,wrap=True)
    kit.cur.add(rows[0],[tuple(range(n))],colour)
    kit.cur.add(rows[-1],[tuple(range(n-1,-1,-1))],colour)


def _engine(s):
    """LEAP-1A fan diameter, lip rake, bypass exhaust and conical plug."""
    u=5.75*s
    def ring(v,r,h=0,slant=0,n=40):
        return [_air(u+r*sin(2*pi*i/n),v+slant*(1-cos(2*pi*i/n)),
                     1.76+h+r*(1.26/1.30)*cos(2*pi*i/n)) for i in range(n)]
    casing=((16.294,1.024,0,0),(15.983,1.041,0,.028),(15.564,1.055,0,.083),
            (15.435,1.085,0,.091),(15.4,1.124,0,.093),(15.453,1.179,0,.091),
            (15.571,1.223,0,.084),(15.652,1.24,0,.077),(15.679,1.243,0,.075),
            (16.039,1.278,0,.038),(16.065,1.28,0,.038),(16.75,1.3,0,.013),
            (17.603,1.294,.006,0),(17.636,1.292,.006,0),(18.589,1.23,.02,0),
            (18.624,1.226,.02,0),(18.971,1.171,.031,0),(18.95,1.062,.03,0))
    inks=('111E2A','20303E','3D5260','metal:839AA9','metal:C5D4DD',ALLOY,
          RIM,SEAL,'ABBCC4','6D7C86',PAINT,PAINT,'657884',PAINT,'899499',BELLY,IRON)
    rows=[ring(*row) for row in casing]
    _grid(rows,lambda i,j:inks[i],wrap=True)
    kit.cur.add(rows[0],[tuple(range(len(rows[0])))],'09131B')
    # Longitudinal latch lines, weathered metal catches, access placards.
    def cowl(i,a,lift=.012):
        v,r,h,slant=casing[i]
        return _air(u+(r+lift)*sin(a),v+slant*(1-cos(a)),1.76+h+(r+lift)*(1.26/1.30)*cos(a))
    for side in (-1,1):
        for a in (1.895,2.779):
            _grid([[cowl(i,side*(a+t)) for t in (-.008,.008)] for i in range(10,17)],
                  '6D7C86',reverse=side<0)
        for a in (1.528,2.494):
            for i in (11,13):
                x,y,z=cowl(i,side*a)
                box((x,y+.082,z),(.027,.164,.064),IRON)
                box((x+side*.009,y+.081,z),(.032,.115,.038),STEEL)

    # Bypass duct, turbine nozzle, nozzle ring and plug.
    _grid([ring(v,r,.038,n=16) for v,r in ((18.708,.904),(19.07,.739),(19.542,.576),
                                            (19.759,.542),(19.759,.391),(20.48,.106),(20.61,.049))],
          lambda i,j:('283B48','586A74',RIM,'192632','435261',STEEL)[i],wrap=True)
    # Upper pylon and side strakes, separate from the white fan cowl.
    _fairing(u,((16.287,2.979,.028,.041),(16.747,3.015,.112,.125),
                (17.794,3.047,.203,.223),(18.438,3.062,.242,.262),
                (19.193,3.067,.318,.309),(20.68,3.043,.359,.269)),'8596A1')
    for side in (-1,1):
        tri(_air(u+side*1.164,16.787,2.319),_air(u+side*1.152,17.529,2.366),
            _air(u+side*1.445,17.464,2.482),RIM)


def _fan(s):
    """Recessed rotor. The dark duct end stays visible beyond detail range."""
    u=5.75*s
    for j in range(18):
        def blade(r,a,v):
            a+=j*pi/9
            return _air(u+r*sin(a),v,1.76+r*cos(a))
        _grid([[blade(r,a,v),blade(r,a+.017,v+.009),blade(r,a+.151,v+.061),
                blade(r,a+.287,v+.119)]
               for r,a,v in ((.209,0,16.152),(.384,.066,16.111),(.602,.107,16.072),
                             (.748,.159,16.055),(.88,.244,16.062),(.96,.324,16.074),
                             (1.017,.419,16.089))],
              lambda i,k:('5A6E77','304754','293B49')[k])
    spinner=[]
    for i,(v,r) in enumerate(((15.751,.021),(15.794,.081),(15.912,.147),
                              (16.071,.233),(16.227,.277))):
        phase=.745*i
        spinner.append([_air(u+r*sin(t*pi/7+phase),v,1.76+r*cos(t*pi/7+phase))
                        for t in range(14)])
    _grid(spinner,lambda i,j:'C3CED5' if j==3 and i<3 else '23303B',wrap=True)
    kit.cur.add(spinner[0],[tuple(range(14))],STEEL)


def _gear():
    def tyre(u,v,r,width,s):
        circles=[]
        n=24 if r<.4 else 20
        profile=((-.5,.852),(-.414,.972),(-.32,1),(.32,1),(.418,.972),(.5,.86),
                 (.508,.63),(.485,.541),(.476,.504),(.365,.453),(.334,.292),
                 (.407,.241),(.431,.149))
        for dx,scale in profile:
            circles.append([_air(s*(u+dx*width),v+r*scale*sin(2*i*pi/n),r*(1+scale*cos(2*i*pi/n)))
                            for i in range(n)])
        _grid(circles,lambda i,j:TIRE if i<7 else (RIM,STEEL,'697D8B',ALLOY,IRON)[i-7],
              wrap=True,reverse=s>0)
        for k,ink in ((0,TIRE),(-1,'6A7881')):
            kit.cur.add(circles[k],[tuple(range(n))[::s if not k else -s]],ink)
        # Openings around the hub. They sit in the recess behind the lip.
        for j in range(n//2):
            a=j*4*pi/n
            def vent(t):
                angle=a+.211*cos(t)
                scale=.371+.069*sin(t)
                return _air(s*(u+(.361+.164*(scale-.292))*width),v+r*scale*sin(angle),
                            r*(1+scale*cos(angle)))
            kit.cur.add([vent(k*pi/3) for k in range(6)],[tuple(range(6))[::s]],'293B49')
    tube(_air(-.25,5.07,.381),_air(.25,5.07,.381),.089,IRON,8)
    for s in (-1,1):
        tyre(.25,5.07,.381,.224,s)
        axle=s*_TRACK/2
        for u in (_TRACK/2-.9271/2,_TRACK/2+.9271/2):
            tyre(u,_MAIN,_TYRE,.455,s)
        tube(_air(axle-.47,_MAIN,_TYRE),_air(axle+.47,_MAIN,_TYRE),.131,IRON,8)
        tube(_air(axle,_MAIN,_TYRE),_air(axle,_MAIN,2.919),.141,STEEL,8)
        tube(_air(axle,_MAIN,1.38),_air(axle,_MAIN,2.959),.182,IRON,8)
        beam(_air(axle,_MAIN,1.123),_air(2.106*s,21.506,2.626),.141,.12,RIM)
        box(_air(.338*s,5.069,1.606),(.057,.732,.433),PAINT)
        kit.sign(_air(.371*s,5.065,1.614),.578,.223,(s,0),'paint_cz_gear')
    tube(_air(0,5.07,.38),_air(0,5.07,1.449),.097,STEEL,8)
    tube(_air(0,5.07,1.04),_air(0,5.07,1.868),.129,RIM,10)
    beam(_air(0,5.07,.847),_air(0,5.968,1.911),.114,.113,IRON)
    # Torque links, polished oleo collar and dual taxi lights on the nose strut.
    tube(_air(0,5.07,.696),_air(0,5.07,.894),.108,ALLOY,12)
    for s in (-1,1):
        knee=_air(s*.122,4.774,.927)
        beam(_air(s*.109,5.065,.621),knee,.043,.059,RIM)
        beam(knee,_air(s*.109,5.06,1.176),.05,.074,IRON)
        tube(_air(s*.091,4.774,.927),_air(s*.158,4.774,.927),.05,STEEL,8)
        tube(_air(s*.101,4.802,1.38),_air(s*.101,4.828,1.38),.064,RIM,12)
        tube(_air(s*.101,4.797,1.38),_air(s*.101,4.805,1.38),.052,'95A6A5',12)
    box(_air(0,4.923,1.344),(.389,.128,.227),PAINT)
    box(_air(0,4.842,1.381),(.295,.042,.113),NAVY)


def _airliner():
    batch('island.apron.jet20',481)
    _fuselage()
    _wings()
    _flightdeck()
    for s in (-1,1):
        _engine(s)
    _gear()
    # Keep the fine equipment, rotor blades and fuselage trim in a
    # single near batch. The window strip is part of the permanent skin.
    batch('island.apron.cabin20',114)
    _cabin()
    _probes()
    for s in (-1,1):
        _fan(s)


def _patch(x, y, z, w, d, color):
    u, v = w/2, d/2
    quad((x-u,y-v,z), (x+u,y-v,z), (x+u,y+v,z), (x-u,y+v,z), color)


def _wheel(x,y,z,radius,side,n=8,*,along_x=False):
    """Paired contact vertices give the tread a footprint at exactly z - r.

    The sidewall remains round. A metal dish, hub and bolt circle survive
    close views without adding a per-wheel batch or a second ground decal.
    """
    def point(a,b,h):
        return (x-b,y+a,z+h) if along_x else (x+a,y+b,z+h)
    def rim(offset,r):
        ring=[]
        for j in range(n):
            a=j*2*pi/n
            span=((.146,-.146) if r==1 and j*2==n else (sin(a),))
            for v in span:
                ring.append(point(side*offset*radius,radius*r*v,radius*r*cos(a)))
        return ring
    inner,outer=rim(-.31,1),rim(.216,1)
    # The deck closes the small contact patch. Emitting a horizontal
    # rubber polygon there would compete with the pavement at equal depth.
    k=n//2
    run=list(range(k+1,n+1))+list(range(k+1))
    _grid([[ring[j] for j in run] for ring in (inner,outer)],TIRE,reverse=side>0)
    kit.cur.add(inner,[tuple(range(len(inner)))[::side]],'283239')
    shoulder=rim(.302,.851 if radius>=.28 else .554)
    # Stitch the short, flat contact edge back to a circular shoulder.
    faces=[]
    for j in range(n):
        b=(j+1)%n
        faces.append((j+int(j>=k),b+int(b>k),n+1+b,n+1+j)[::-side])
    faces.append((k,k+1,n+1+k)[::-side])
    kit.cur.add(outer+shoulder,faces,'293236',len(faces))
    if radius<.28:
        kit.cur.add(shoulder,[tuple(range(n))[::-side]],STEEL)
        return
    lip,hub=rim(.314,.601),rim(.262,.435)
    _grid([shoulder,lip,hub],lambda i,j:'232B2F' if i==0 else ALLOY,
          wrap=True,reverse=side>0)
    kit.cur.add(hub,[tuple(range(n))[::-side]],'697B83')
    if n<16:return
    # A light centre cap separated from the pressed rim by a darker dish.
    _grid([rim(.262,.224),rim(.337,.183)],STEEL,wrap=True,reverse=side>0)
    kit.cur.add(rim(.337,.183),[tuple(range(n))[::-side]],ALLOY)
    for j in range(6):
        a=j*pi/3
        bolt=[point(side*.269*radius,radius*q*sin(a+t),radius*q*cos(a+t))
              for t,q in ((-.177,.269),(-.142,.389),(.142,.389),(.177,.269))]
        quad(*bolt[::-side],IRON)


def _body(x,y,z,profile,rounded=False):
    """Stamped shell. Apply extra corner segments only to exposed curved panels."""
    rings=[]
    for h,w,front,back,r,ink in profile:
        u=w/2
        ring=[]
        for a,b,d in ((-u,front,pi),(u,front,1.5*pi),(u,back,0),(-u,back,.5*pi)):
            centre=a+(-r if a>0 else r),b+(r if b==front else -r)
            for t in ((0,.25*pi,.5*pi) if rounded else (0,.5*pi)):
                ring.append((x+centre[0]+r*cos(d+t),y+centre[1]+r*sin(d+t),z+h))
        rings.append(ring)
    _grid(rings,lambda i,j:profile[i][5],wrap=True,smooth=False)
    ids=tuple(range(len(rings[0])))
    kit.cur.add(rings[-1],[ids],profile[-1][5])
    kit.cur.add(rings[0],[ids[::-1]],IRON)


def _equipment_label(x,y,z,side,width,height,col):
    """Sheet-metal trim and printed safety plates. No thickness at this scale."""
    a,b=width*.5*side,height*.5
    quad((x,y-a,z-b),(x,y+a,z-b),(x,y+a,z+b),(x,y-a,z+b),col)


def _beacon(x,y,z,r):
    # Retaining base, cylindrical orange lens and shallow domed top.
    loops=[[(x+a*r*cos(i*pi/4),y+a*r*sin(i*pi/4),z+h*r) for i in range(8)]
           for a,h in ((1.12,0),(1.12,.39),(.87,1.76),(.66,1.96))]
    _grid(loops,lambda i,j:('384452',ORANGE,'EEAB4F')[i],wrap=True)
    kit.cur.add(loops[-1],[tuple(range(8))],'EEAB4F')


def _steering(x,y,z):
    # The rim tilts down towards the driver, normal to the rising column.
    def rim(t,r,h=0):
        return x+r*cos(t),y+r*.735*sin(t)+.678*h,z-r*.678*sin(t)+.735*h
    _grid([[rim(i*pi/7,r,h) for i in range(14)]
           for r,h in ((.195,-.016),(.195,.016),(.159,.016),(.159,-.016))],
          TIRE,wrap=True,smooth=False)
    beam(rim(0,.164),rim(pi,.164),.044,.052,SEAL)
    tube(rim(0,0,-.046),rim(0,0,.03),.059,IRON,8)
    beam((x,y,z),(x,y-.166,z-.18),.053,.056,IRON)


def _cab(x,y,z,depth):
    """Empty cab, seen from above through a single layer of sloping glass.
    The equipment is parked, with no occupant or dynamic control geometry.
    """
    box((x,y+.326,z-.038),(2.014,.569,.162),'26353C')
    box((x,y+depth-.061,z+.335),(1.959,.069,.763),'314249')
    for s in (-1,1):
        u=x+s*.489
        box((u,y+1.121,z+.104),(.516,.176,.588),'273843')
        box((u,y+1.121,z+.472),(.319,.163,.205),'435566')
        box((u,y+.884,z-.064),(.518,.396,.112),TIRE)
    _steering(x-.489,y+.638,z+.146)


def _tug(x,y,z,trim,*,hero=False,enclosed=False):
    """Baggage tractor facing -Y. A small TT, not an aircraft pushback.

    https://as.kansai-airports.co.jp/services/gse.html (TT, dollies)
    https://www.konoike.net/news/news_file/file/20240521%20news.pdf p.2
    https://www.toyota-lf.com/pdf/2TDG2025.pdf (specs, side view, steel cab)
    KIX photos show two black seats, double grille, low white hood and
    indicators on the shoulders. Use the standard Toyota 2TG/2TD envelope
    (3.020 x 1.445 m incl. drawbar), track, wheelbase and hitch height.
    Tyre deflection, sheet-metal profiles, cab mix and positions are estimates.
    No operator, number or match to a particular flight is implied.
    """
    paint='DBE0DE' if trim==GOLD else 'D4DADB'
    dark='222D34'
    # Form the flared front wings and rear counterweight from the side
    # elevation. The lower rail drops at the step and opens at both wheels.
    profile=((-1.51,.496,.307,.806),(-1.304,.7225,.303,.826),
             (-1.252,.7225,.303,.833),(-1.197,.7225,.639,.839),
             (-.683,.7225,.679,.889),(-.532,.7225,.675,.904),
             (-.348,.7225,.303,.923),(-.301,.7225,.303,.923),
             (-.158,.7225,.303,.514),(.061,.7225,.303,.514),
             (.202,.7225,.303,.778),(.285,.7225,.588,.822),
             (.398,.7225,.721,.862),(.562,.7225,.789,.916),
             (.711,.7225,.811,.963),(.936,.7225,.761,.969),
             (1.081,.717,.615,.841),(1.164,.708,.303,.752),
             (1.235,.674,.303,.689),(1.28,.599,.321,.641))
    def p(a,b,c):return x+a,y+b,z+c
    rings=[]
    for b,w,lo,hi in profile:
        bend=min(.036,(hi-lo)*.29)
        rings.append([p(a,b,h) for a,h in ((-w,lo),(-w,hi-bend),(-w+bend,hi),
                                            (w-bend,hi),(w,hi-bend),(w,lo))])
    _grid(rings,lambda i,j:dark if j==5 else ('C4CECE' if j in (1,3) else paint),
          wrap=True,smooth=False)
    kit.cur.add(rings[0],[tuple(range(5,-1,-1))],paint)
    kit.cur.add(rings[-1],[tuple(range(6))],paint)
    box(p(0,-.046,.295),(.929,2.498,.29),dark)
    for b,r in ((-.89,.292),(.71,.351)):
        tube(p(-.544,b,r),p(.544,b,r),.081,IRON,6,caps=(False,False))
    # Dark wells behind the open wings. The leading tyres are narrower.
    for s in (-1,1):
        for b,t,r in ((-.89,.6125,.292),(.71,.595,.351)):
            # Leave the pressed rim outside the wing return.
            _wheel(x+s*t,y+b,z+r,r,s,20 if hero else 12)
        for lo,hi in ((2,6),(10,17)):
            row=[p(.477*s,b,h) for b,_,h,_ in profile[lo:hi+1]]
            _grid([row,[(a,b,z+.235) for a,b,_ in row]],dark,reverse=s>0)
    # A separate shallow bonnet. The crease and rolled edges pick up sky.
    def hood(b,h,w):
        return [p(a*w,b,h+c) for a,c in ((-1,0),(-.961,.047),(-.319,.052),(-.229,.065),
                                          (.229,.065),(.319,.052),(.961,.047),(1,0))]
    bonnet=[hood(-1.484,.807,.471),hood(-1.333,.845,.481),hood(-.501,.973,.528),
            hood(-.416,.98,.526)]
    _grid(bonnet,'E2E6E4',smooth=False)
    for s in (-1,1):
        k=0 if s<0 else -1
        edge=[row[k] for row in bonnet]
        _grid([edge,[(a,b,h-.098) for a,b,h in edge]],dark,reverse=s>0)
    kit.cur.add(bonnet[0],[tuple(range(7,-1,-1))],'BEC8C8')
    kit.cur.add(bonnet[-1],[tuple(range(8))],dark)
    # Two inset grilles taper at the bottom, black lamp pockets continue
    # around the chamfer. Daylight lenses are unlit.
    for h,u,v,r in ((.413,.282,.32,.106),(.59,.328,.328,.152)):
        quad(p(-u,-1.516,h),p(u,-1.516,h),p(v,-1.516,h+r),p(-v,-1.516,h+r),dark)
        if hero:
            for j in range(1,4):
                t=h+j*r/4
                quad(p(-u,-1.522,t),p(u,-1.522,t),p(u,-1.522,t+.009),p(-u,-1.522,t+.009),IRON)
    for s in (-1,1):
        def lamp(a,h,k=.006):
            return p(s*a,-1.51+max(0,a-.496)*(.206/.2265)-k,h)
        for a,b in ((.399,.496),(.496,.675)):
            quad(lamp(a,.567),lamp(b,.567),lamp(b,.742),lamp(a,.742),dark)
        if hero:
            def lens(a,r,depth):
                return lamp(.562+.742*r*cos(a),.651+r*sin(a),depth)
            circles=[[lens(j*pi/6,r,t) for j in range(12)]
                     for r,t in ((.062,.009),(.047,.018),(.032,.014))]
            _grid(circles,lambda i,j:IRON if not i else ALLOY,wrap=True,reverse=s<0)
            kit.cur.add(circles[-1],[tuple(range(12))[::s]],'95A9B9')
            quad(lamp(.556,.66,.022),lamp(.577,.66,.022),lamp(.577,.675,.022),
                 lamp(.556,.675,.022),'EDF2EE')
        else:
            quad(lamp(.526,.612,.014),lamp(.596,.612,.014),
                 lamp(.596,.689,.014),lamp(.526,.689,.014),'C3D1D7')
        tube(p(s*.593,-1.298,.857),p(s*.593,-1.379,.859),.055,IRON,8)
        tube(p(s*.593,-1.378,.859),p(s*.593,-1.399,.86),.044,ORANGE,8,caps=(False,True))
        # Low step, side grab and a two-tone mirror on a slender stalk.
        _equipment_label(x+s*.728,y-.46,z+.786,s,.185,.079,trim)
        _equipment_label(x+s*.733,y-.46,z+.789,s,.118,.026,'CFD7D7')
        if not enclosed:
            grab=[p(s*.659,u,h) for u,h in ((.274,.796),(.378,1.084),(.728,1.084),(.774,.938))]
            for a,b,w in zip(grab,grab[1:],(.028,.035,.028)):
                beam(a,b,w,.031,STEEL)
        beam(p(s*.638,-.499,.87),p(s*.676,-.543,1.272),.024,.022,STEEL)
        box(p(s*.673,-.547,1.262),(.091,.044,.174),IRON)
        if hero:
            box(p(s*.673,-.522,1.262),(.074,.009,.149),ALLOY)
        # Rear combination lamps on the sloped counterweight.
        beam(p(s*.178,1.059,.865),p(s*.534,1.059,.865),.078,.102,dark)
        beam(p(s*.244,1.107,.872),p(s*.474,1.107,.872),.036,.055,'A43830')
        # Sculpted seat, rolled backrest and shallow side bolsters.
        u=s*.316
        box(p(u,.523,.809),(.426,.464,.19),'3D4B51')
        _body(x+u,y,z,((.886,.421,.284,.785,.073,dark),
                       (.942,.468,.252,.793,.091,'313A3D'),
                       (.978,.414,.264,.771,.084,'354043')),rounded=hero)
        _body(x+u,y,z,((.956,.39,.669,.802,.047,dark),
                       (1.201,.498,.714,.869,.064,'31393C'),
                       (1.334,.428,.81,.93,.053,'3B4347'),
                       (1.365,.349,.858,.935,.032,dark)),rounded=hero)
        if hero:
            for t in (-1,1):
                beam(p(u+t*.155,.675,1.027),p(u+t*.121,.746,1.301),.022,.034,'273032')
    box(p(0,-.361,.929),(1.095,.191,.271),'263239')
    _steering(x+.307,y+.006,z+1.183)
    beam(p(.307,-.142,1.021),p(.307,-.31,.925),.109,.088,IRON)
    beam(p(0,.514,.793),p(0,.456,1.084),.031,.036,IRON)
    box(p(0,.451,1.093),(.062,.071,.04),TIRE)
    if enclosed:
        # Optional steel cab. One hollow glazed belt with inset seat backs.
        _body(x,y,z,((.943,1.377,-.348,.974,.077,paint),
                     (1.098,1.386,-.332,.991,.078,'glass:solid:6A838D'),
                     (1.801,1.327,-.215,.953,.075,SEAL),
                     (1.866,1.396,-.252,.975,.08,paint),
                     (1.91,1.357,-.212,.963,.082,'A6B7B9')))
        for s in (-1,1):
            sill=[(-.331,.952),(-.283,.897),(-.134,.501),(.108,.501),
                  (.231,.78),(.532,.908),(.875,.952)]
            _grid([[p(s*.711,v,h) for v,h in sill],
                   [p(s*.688,v,1.012) for v,h in sill]],paint,reverse=s<0,smooth=False)
            _equipment_label(x+.711*s,y+.074,z+.889,s,.293,.061,SEAL)
            _equipment_label(x+.72*s,y+.12,z+.889,s,.154,.023,STEEL)
            beam(p(s*.657,-.288,.979),p(s*.624,-.186,1.831),.074,.086,paint)
            beam(p(s*.66,.947,.973),p(s*.627,.911,1.841),.076,.098,paint)
            box(p(s*.67,.56,1.433),(.079,.067,.801),SEAL)
    # The clevis holds a pin at 450 mm. The tongue runs between the jaws.
    for h in (.381,.519):
        box(p(0,1.374,h),(.214,.272,.052),STEEL)
    tube(p(0,1.439,.338),p(0,1.439,.571),.034,IRON,8)


def _tow20():
    """Keep the original stand anchor and the first drawbar eye aligned."""
    x,y,z=CZ_X-9.73,129.5+_CZ_SHIFT,APRON
    batch('island.apron.tow20',160)
    _tug(x,y+.96,z,BLUE,hero=True)
    _scuffs(x,y,z)
    _dollies(x,y,z)
    _staged_dollies(CZ_X-18.56,z)


def _staged_dollies(x,z):
    """One short string inside the starboard stand boundary. Leave the hatched corners
    and both red safety lines clear. Container shape follows obayashi06.
    """
    for j in range(3):
        y=134.735+_CZ_SHIFT+2.866*j
        box((x,y,z+.38),(1.884,2.536,.155),'54636A')
        if j:
            box((x,y-1.4,z+.328),(.136,.483,.083),IRON)
        else:
            # The first towbar is folded up on the parked train. See
            # https://as.kansai-airports.co.jp/services/gse.html, dollies.
            for s in (-1,1):
                beam((x+s*.383,y-1.24,z+.376),(x,y-1.388,z+1.124),.071,.057,ALLOY)
            box((x,y-1.39,z+1.105),(.115,.084,.202),STEEL)
        for s in (-1,1):
            box((x,y+s*.751,z+.228),(1.586,.116,.172),IRON)
            for side in (-1,1):
                _wheel(x+side*.809,y+s*.751,z+.197,.197,side)
            box((x+s*.919,y,z+.46),(.044,2.579,.122),STEEL)
            box((x+s*.797,y-1.273,z+.442),(.155,.043,.103),GOLD)
        if j==1:
            _roller_bed(x,y,z+.4575,.844,1.164,8)
            continue
        for s in (-1,1):
            box((x+s*.488,y,z+.466),(.103,2.24,.039),STEEL)
        # Exposed undercut at the lower edge, folded rails and roll-up flap.
        outline=((-1.046,1.967),(-1.046,1.024),(-.662,.477),(.982,.477),
                 (1.046,.539),(1.046,2.014),(.981,2.091),(-.964,2.091))
        ends=[[(x+s*.793,y+dy,z+h) for dy,h in outline] for s in (-1,1)]
        _grid(ends,lambda i,k:'869698' if k==6 else 'A5B0B2',wrap=True,smooth=False)
        for s in (-1,1):
            kit.cur.add(ends[int(s>0)],[tuple(range(8))[::s]],'8B9EA4')
            for v in (-.853,.894):
                box((x+s*.804,y+v,z+1.51),(.071,.074,1.093),ALLOY)
        if j:
            # Slatted end with no pouch on the following container.
            for k in range(6):
                _patch(x,y-.771+.294*k,z+2.097,1.468,.068,'657984')
            box((x,y-1.061,z+1.485),(1.396,.048,.844),'758689')
            for k in range(4):
                box((x,y-1.092,z+1.169+.201*k),(1.318,.022,.031),STEEL)
            continue
        box((x,y-1.057,z+1.498),(1.372,.047,.847),'617981')
        box((x-.37,y-1.096,z+1.722),(.459,.042,.156),IVORY)
        for s in (-1,1):
            box((x+s*.592,y-1.095,z+1.495),(.049,.031,.862),IRON)


def _roller_bed(x,y,z,w,d,count):
    """Split roller tracks, a walk strip and red stops on empty ULD beds."""
    for s in (-1,1):
        a=x+s*w*.564
        for i in range(count):
            v=y+d*(2*(i+.5)/count-1)
            # A short ridge per roller reads at the gate viewing distance.
            row=[[(a+side*w*.36,v+dv,z+h) for dv,h in ((-.072,0),(0,.037),(.072,0))]
                 for side in (-1,1)]
            _grid(row,'AABABC',reverse=True)
        for t in (-1,1):
            box((a,y+t*(d-.055),z+.058),(.155,.068,.12),'B34635')
    _patch(x,y,z+.012,w*.315,2*d,'758994')


def _dollies(x,y,z):
    """Separate raked container, empty roller pallet and side-open luggage cart."""
    for j in range(3):
        v=y+4.89+3.39*j
        box((x,v,z+.393),(2.062,3.146,.187),IRON)
        if j:
            box((x,v-1.691,z+.344),(.161,.467,.107),STEEL)
        else:
            for s in (-1,1):
                beam((x+s*.386,v-1.519,z+.335),(x,y+2.399,z+.45),.087,.069,STEEL)
        for s in (-1,1):
            box((x+.993*s,v,z+.518),(.111,3.197,.119),BLUE)
            box((x,v+s*1.078,z+.24),(1.816,.135,.146),IRON)
            for d in (-1,1):
                _wheel(x+s*.96,v+d*1.078,z+.238,.238,s,12)
                box((x+.943*s,v+d*1.449,z+.588),(.153,.18,.151),GOLD)
        if j==0:
            for s in (-1,1):
                box((x+s*.48,v,z+.507),(.126,2.852,.055),STEEL)
            # Chamfered lower corners leave clearance for loading rollers.
            cross=((-1.016,1.891),(-1.016,1.094),(-.697,.531),(.697,.531),
                   (1.016,1.094),(1.016,1.891),(.911,2.002),(-.911,2.002))
            rows=[[(x+a,v+b,z+h) for a,h in cross] for b in (-1.404,1.404)]
            _grid(rows,'94A4AD',wrap=True,smooth=False,reverse=True)
            for s in (-1,1):
                kit.cur.add(rows[int(s>0)],[tuple(range(8))[::-s]],'718692')
                # A continuous return around the indented LD3 floor.
                # Individual edge beams would double up at every miter.
                def rim(k,d):
                    return [(x+a*k,v+s*d,z+1.266+(h-1.266)*k) for a,h in cross]
                _grid([rim(1.016,1.392),rim(1.016,1.428),rim(.963,1.428),rim(.963,1.391)],
                      ALLOY,wrap=True,smooth=False,reverse=s>0)
                box((x+.977*s,v,z+1.384),(.113,2.626,.526),'627681')
            box((x,v-1.438,z+1.426),(1.847,.057,.79),'425C6D')
            box((x-.566,v-1.478,z+1.586),(.468,.04,.235),IVORY)
            for k in (0,1,2):
                a=x-.758+.102*k
                quad((a,v-1.504,z+1.505),(a+.058,v-1.504,z+1.505),
                     (a+.106,v-1.504,z+1.666),(a+.048,v-1.504,z+1.666),BLUE)
            for s in (-1,1):
                box((x+.53*s,v-1.476,z+1.296),(.057,.037,.878),TIRE)
        if j==1:
            _roller_bed(x,v,z+.4865,.902,1.43,10)
        if j==2:
            for s in (-1,1):
                box((x,v+s*1.443,z+1.212),(1.971,.078,1.424),STEEL)
                box((x+s*.965,v,z+.784),(.096,2.856,.491),BLUE)
                for d in (-1,1):
                    box((x+s*.962,v+d*1.405,z+1.241),(.078,.082,1.484),IRON)
                # Bags rest on the actual flatbed. Its two open sides
                # show different loads, with one slot left for the next bag.
                loads=(('243C4D',.851),('893E36',.631),('8A7254',.779),('395961',.942)) if s<0 else (
                       ('7D6148',.687),('29374A',.908),('46505B',.764))
                for i,(c,h) in enumerate(loads):
                    u,b=x+s*.513,v-1.013+i*.677
                    box((u,b,z+.4865+h/2),(.778,.581,h),c,caps=(False,True))
                    box((u,b,z+.5045+h),(.28,.061,.036),TIRE,caps=(False,True))
            _body(x,v,z,((1.894,2.108,-1.531,1.522,.091,BLUE),
                         (1.963,2.155,-1.528,1.517,.107,'5686A8'),
                         (2.006,2.081,-1.478,1.476,.122,STEEL),
                         (2.054,1.29,-1.462,1.458,.129,'8D9EA7')),rounded=True)
            for i in range(3):
                _patch(x,v-.918+i*.918,z+2.057,1.225,.035,'758995')
            for side in (-1,1):
                b=v+side*1.491
                for k in range(4):
                    h=z+.794+.255*k
                    quad((x-.867,b,h),(x+.867,b,h),(x+.867,b,h+.031),(x-.867,b,h+.031),IRON)
                box((x-.531,b,z+1.636),(.519,.028,.154),'D7DCCA')
                for k,length in enumerate((.312,.201)):
                    a,h=x-.732,z+1.646-.049*k
                    face=b+side*.018
                    quad((a,face,h),(a+length,face,h),(a+length,face,h+.027),
                         (a,face,h+.027),IRON)
                _equipment_label(x+side*1.021,v+.747,z+.792,side,.354,.127,IVORY)
                _equipment_label(x+side*1.028,v+.703,z+.792,side,.193,.058,'D39D49')


def _tractor(x,y,loads,trim,heading=0):
    """Parked baggage train. Translate and rotate the TT and drawbars together."""
    first=len(kit.cur.v)
    z=APRON
    _tug(x,y+.518,z,trim,enclosed=bool(loads) and trim==GOLD)
    for j,load in enumerate(loads):
        v=y+4.417+j*3.156
        box((x,v,z+.389),(1.945,2.837,.179),IRON)
        if j:
            box((x,v-1.584,z+.356),(.148,.471,.096),STEEL)
        else:
            for s in (-1,1):
                beam((x+s*.319,v-1.386,z+.367),(x,y+1.957,z+.45),.078,.07,STEEL)
        for s in (-1,1):
            axle=v+s*.96
            box((x,axle,z+.241),(1.725,.093,.118),IRON)
            for side in (-1,1):
                _wheel(x+side*.906,axle,z+.221,.221,side)
            box((x+s*.939,v,z+.571),(.077,2.76,.212),STEEL)
        if load:
            # Rounded tarpaulin shoulders and straps down to the lashing rail.
            _body(x,v,z,((.478,1.776,-1.346,1.346,.105,load),
                         (1.498,1.814,-1.362,1.362,.113,load),
                         (1.6545,1.535,-1.285,1.285,.138,load)))
            for end in (-1,1):
                b=v+end*.887
                _patch(x,b,z+1.659,1.547,.072,'9FAAAD')
                for side in (-1,1):
                    _equipment_label(x+side*.911,b,z+1.129,side,.073,.739,STEEL)
                    quad((x+side*.772,b-.036,z+1.659),(x+side*.772,b+.036,z+1.659),
                         (x+side*.911,b+.036,z+1.498),(x+side*.911,b-.036,z+1.498),STEEL)
            _equipment_label(x-.918,v-.338,z+1.194,-1,.382,.146,'D2D7D2')
        else:
            _roller_bed(x,v,z+.4785,.844,1.28,7)
    # Rotate the complete train about the tug, keeping every drawbar coupled.
    if heading:
        c,s=cos(heading),sin(heading)
        kit.cur.v[first:]=[(x+c*(u-x)-s*(v-y),y+s*(u-x)+c*(v-y),h)
                           for u,v,h in kit.cur.v[first:]]


def _scuffs(x,y,z):
    # Tyres turn off the stand towards the road. Worn paint only at the
    # two crossings, with feathered arcs below the remaining red stripe.
    for s in (-1,1):
        radius = 5.17+s*1.112
        def tread(i,dr):
            a = .107*i
            r = radius+dr*(1-.68*(i/12)**3)
            return x+5.17-r*cos(a),y-1.587-r*sin(a),z+.029
        for j in range(12):
            if j==7+s:
                continue
            col = ('858A86','767B79','84877F','91948F')[j//3]
            for a,b,ink in ((-.183,-.101,'939692'),(-.101,.101,col),(.101,.183,'969995')):
                quad(tread(j,a),tread(j,b),tread(j+1,b),tread(j+1,a),ink)
        centre = x+5.17-(radius**2-(y-1.587-126.2-_CZ_SHIFT)**2)**.5
        for du,dv,w in ((-.142,.031,.086),(.003,-.022,.103),(.101,.036,.067)):
            _patch(centre+du,126.2+_CZ_SHIFT+dv,z+.047,w,.081,'9E9188')


def _cone(x, y):
    box((x,y,APRON+.038), (.478,.478,.074), TIRE)
    rings = ((.074,.193),(.32,.131),(.455,.096),(.691,.037))
    for j in range(8):
        def p(k, i):
            h, r = rings[k]
            return x + r*cos(i*pi/4), y + r*sin(i*pi/4), APRON + h
        for k in range(3):
            quad(p(k,j),p(k,j+1),p(k+1,j+1),p(k+1,j),IVORY if k==1 else 'DF4E23')


def _safety(x):
    for u,v in ((-1.57,135.15),(2.09,135.06),(-7.56,146.67),
                (12.4,127.99),(13.78,128.14)):
        _cone(x+u,v+_CZ_SHIFT)
    # Twin nose tyres, radius 381 mm. Keep both blocks below the axle.
    for s in (-1,1):
        box((x,_NOSE+5.07+s*.402,APRON+.085), (.794,.158,.17), GOLD)
        box((x+.265*s,_NOSE+5.07+s*.403,APRON+.181), (.079,.136,.022), IRON)
    # Small chips, rubber and drain slots only read in the foreground.
    rng=Random(811)
    for s in (-1,1):
        for j in range(10):
            u = x+s*rng.uniform(.176,.365)
            y=136+_CZ_SHIFT+.828*j
            if abs(y-(_NOSE+5.07))>.83:
                _patch(u,y,APRON+.021,rng.uniform(.095,.171),rng.uniform(.23,.824),'737B78')
        for v in (134.2,135.6,137):
            for j in range(3):
                _patch(x+s*(.19+.312*j), v+_CZ_SHIFT+rng.uniform(-.041,.041),
                       APRON+.056,rng.uniform(.051,.203),.061,'B0AB8D')
        for j in range(10):
            _patch(x+s*8.4-.536+.12*j,123.05,APRON+.032,.064,.416,IRON)


def _belt(x):
    """Forward hold sill at 2.05 m. The lowered end clears the starboard engine.

    ANA Kansai's loading operation and local belt-loader photos:
    https://www.kixap.ana-g.com/jobs/ground-service/
    https://www.mbs.jp/news_re4/feature/kansai/article/2024/09/103233.shtml
    The control layout is inferred. This is a static transfer to one hold.
    """
    y,z=_NOSE+8.16,APRON
    _body(x+5.35,y,z,((.365,3.873,-.878,.878,.155,IRON),
                       (.436,3.935,-.909,.909,.182,IVORY),
                       (.682,3.935,-.909,.909,.178,'B5C4C9'),
                       (.725,3.808,-.856,.856,.144,'A8B3B6')),rounded=True)
    box((x+5.35,y,z+.361), (3.648,1.738,.188), IRON)
    for u in (3.918,6.789):
        tube((x+u,y-.96,z+.367),(x+u,y+.96,z+.367),.071,IRON,8,caps=(False,False))
    for s in (-1,1):
        for u in (3.918,6.789):
            # Axle parallel to Y. A rolled mudguard follows each tyre.
            _wheel(x+u,y+s*1.03,z+.367,.367,s,16,along_x=True)
            arc=[[(x+u+.431*sin(i*.283),y+s*v,z+.367+.431*cos(i*.283))
                  for i in range(-4,5)] for v in (.814,1.163)]
            _grid(arc,'8CA0A8',reverse=s<0)
        beam((x+4.246,y+s*.501,z+.67),(x+6.53,y+s*.501,z+.913),.116,.103,STEEL)
        beam((x+6.713,y+s*.462,z+.68),(x+3.45,y+s*.462,z+1.501),.111,.142,BLUE)
    def rail(u,v,h=0):
        return x+u, y+v, z+2.055-.206*(u-1.182)+h
    beam(rail(1.182,0),rail(8.134,0),1.04,.176,TIRE)
    tube(rail(8.133,-.534),rail(8.133,.534),.089,'38444C',12)
    for v in (-.564,.564):
        beam(rail(1.363,v),rail(8.135,v),.097,.292,IVORY)
        beam(rail(1.395,v,.168),rail(8.126,v,.168),.085,.053,GOLD)
        beam(rail(2.37,v,.858),rail(6.67,v,.858),.042,.048,ALLOY)
        for u in (2.37,4.52,6.67):
            beam(rail(u,v,.05),rail(u,v,.86),.046,.046,STEEL)
    for j in range(14):
        u = 1.61+j*.479
        beam(rail(u,-.482,.113),rail(u,.482,.113),.054,.026,'536165')
    # Two loads on the actual incline. Keep their undersides on the tread
    # cleats, and leave the transfer to the sill unobstructed.
    for u,v,length,width,height,col in ((3.2865,-.057,.761,.496,.271,'3B5968'),
                                       (5.6815,.098,.671,.445,.232,'794942')):
        start=len(kit.cur.v)
        a,b=length*.5,width*.5
        _body(0,0,0,((0,length-.058,-b+.024,b-.024,.053,col),
                     (.043,length,-b,b,.062,col),
                     (.11,length,-b,b,.062,TIRE),
                     (.132,length,-b,b,.062,col),
                     (height-.032,length,-b,b,.062,col),
                     (height,length-.063,-b+.027,b-.027,.049,col)))
        for k in (-1,0,1):
            box((0,k*.095,height+.003),(length-.164,.021,.009),col)
        box((-a-.008,0,.112),(.028,.114,.03),TIRE)
        box((-a+.061,.031,height+.011),(.082,.137,.008),IVORY)
        # Unit slope tangent and normal preserve the case dimensions.
        c=1/sqrt(1+.206**2)
        kit.cur.v[start:]=[rail(u+c*(du+.206*h),v+dv,.126+h/c)
                           for du,dv,h in kit.cur.v[start:]]
    # Open operator position, seat back, console and safety beacon.
    box((x+5.014,y-.857,z+.806), (1.69,.59,.377), IVORY)
    box((x+5.401,y-.825,z+1.074), (.446,.462,.168), TIRE)
    box((x+5.608,y-.825,z+1.312), (.106,.476,.589), IRON)
    box((x+4.57,y-.811,z+1.155), (.517,.546,.525), BLUE)
    beam((x+4.806,y-.972,z+1.118),(x+4.89,y-1.064,z+1.158),.034,.042,STEEL)
    _beacon(x+4.501,y-.807,z+1.416,.097)
    # Footboard, moulded armrest and the roller safety markings.
    box((x+5.053,y-1.163,z+.517),(.713,.249,.077),STEEL)
    for u in (4.792,5.315):
        beam((x+u,y-.882,z+.561),(x+u,y-1.174,z+.474),.072,.059,IRON)
    for j in range(5):
        _patch(x+4.817+.113*j,y-1.228,z+.562,.041,.114,IRON)
    box((x+5.264,y-.677,z+1.262),(.385,.094,.082),'213848')
    for side in (-1,1):
        for u in (2.133,7.616):
            v=side*.617
            for j in range(4):
                a=u+j*.109
                quad(rail(a,v,-.064),rail(a+.058,v,-.064),
                     rail(a+.135,v,.066),rail(a+.077,v,.066),IRON)
    for i in range(5):
        u=x+6.008+.077*i
        quad((u,y-.914,z+.494),(u+.029,y-.914,z+.494),
             (u+.029,y-.914,z+.622),(u,y-.914,z+.622),IRON)


def _lift(x,y):
    """Stowed food loader. Folded scissors, hydraulic jacks and front deck.

    https://www.inutsuka.co.jp/product/food/ (TLB-6295F-E, 3-axle layout)
    https://oncc.jp/wp/wp-content/uploads/2025/12/burarisansaku-20251210.pdf
    The 2025 KIX visit shows white catering vehicles. The maker's photo
    guides the jack positions and wheel openings. Fit, trim and storage
    equipment are visual estimates, not an identified vehicle at this gate.
    """
    z = APRON
    box((x,y,z+.683), (1.825,7.745,.437), '35434B')
    for v in (-2.731,1.593,2.842):
        tube((x-1.038,y+v,z+.48),(x+1.038,y+v,z+.48),.108,IRON,8,caps=(False,False))
    _body(x,y,z,((.431,2.282,-4.041,-3.312,.183,IRON),
                 (.632,2.408,-4.124,-3.303,.224,STEEL),
                 (.777,2.39,-4.106,-3.302,.191,IVORY),
                 (1.122,2.378,-4.069,-3.298,.14,IVORY)),rounded=True)
    _body(x,y,z,((1.121,2.378,-4.069,-1.953,.14,IVORY),
                 (1.273,2.377,-4.055,-1.953,.14,'526F7D'),
                 (1.356,2.378,-4.031,-1.948,.147,IVORY),
                 (1.661,2.369,-3.992,-1.953,.181,'glass:solid:708892'),
                 (2.542,2.181,-3.748,-2.044,.146,IVORY),
                 (2.717,2.08,-3.623,-2.071,.123,'A3AEAD')),rounded=True)
    _cab(x,y-3.992,z+1.661,1.902)
    box((x,y-4.097,z+.974), (1.376,.082,.387), IRON)
    box((x,y-4.149,z+.598), (.489,.079,.19), 'C3D1BC')
    for j in range(4):
        h=z+.858+.079*j
        quad((x-.581,y-4.146,h),(x+.581,y-4.146,h),
             (x+.581,y-4.146,h+.033),(x-.581,y-4.146,h+.033),TIRE)
    beam((x,y-4.006,z+1.66),(x,y-3.765,z+2.546),.047,.038,IRON)
    box((x,y+.999,z+1.766), (2.472,5.517,.25), STEEL)
    _body(x,y,z,((1.865,2.38,-1.191,3.746,.113,'BBC5C5'),
                 (2.114,2.411,-1.214,3.762,.104,'416481'),
                 (2.272,2.411,-1.214,3.762,.104,'519898'),
                 (2.329,2.411,-1.214,3.762,.104,'D5DBD9'),
                 (3.837,2.412,-1.211,3.762,.104,'728795'),
                 (3.983,2.129,-1.086,3.591,.133,'92A1A1')))
    # Refrigeration housing, slotted grille and formed roof panels, all
    # visible from the elevated departure lounge rather than road level.
    box((x,y-.357,z+4.032),(1.647,1.174,.124),'50616B')
    box((x,y-.355,z+4.104),(1.57,1.068,.083),'A4B0AE')
    for s in (-1,1):
        u=x+.386*s
        for r,h,c in ((.351,4.151,IRON),(.291,4.159,'2A3A40'),(.076,4.187,STEEL)):
            kit.cur.add([(u+r*cos(i*pi/6),y-.358+r*sin(i*pi/6),z+h) for i in range(12)],
                        [tuple(range(12))],c)
        for j in range(-2,3):
            _patch(u,y-.358+.109*j,z+4.171,.596-.055*abs(j),.028,'728187')
        box((x+s*.973,y+1.256,z+3.988),(.064,4.358,.058),STEEL)
    for j in range(4):
        _patch(x,y+.54+j*.843,z+3.991,1.875,.038,'687C82')
    for j in range(6):
        _patch(x,y-3.619+.377*j,z+2.996,1.968,.046,'6F8083')
    box((x,y-1.226,z+3.3), (2.117,.097,1.139), IRON)
    for j in range(7):
        box((x,y-1.298,z+2.86+j*.147), (1.957,.064,.127), STEEL)
    for s in (-1,1):
        def p(u,v,h):
            return x+u*s,y+v,z+h
        for v in (-2.731,1.593,2.842):
            _wheel(x+1.122*s,y+v,z+.48,.48,s,16)
            # A rolled fender, independent of the tyre. Close the front
            # jamb above the opening without filling it through the wheel.
            def arch(w,r):
                return [p(w,v+r*cos(j*pi/10),.48+r*sin(j*pi/10)) for j in range(11)]
            _grid([arch(.894,.538),arch(1.287,.538),arch(1.297,.568)],
                  lambda k,j:('374752','819198')[k],reverse=s<0)
            if v<0:
                jamb=arch(1.188,.562)
                _grid([jamb,[(a,b,z+1.157) for a,b,c in jamb]],IVORY,reverse=s>0,smooth=False)
        box(p(1.045,-2.064,.797),(.275,.224,.696),IVORY)
        box(p(1.071,-2.092,.476),(.381,.252,.108),STEEL)
        box(p(1.063,-3.371,.82),(.257,.183,.677),IVORY)
        box(p(1.055,-3.427,.517),(.281,.22,.176),IRON)
        box(p(1.132,-3.427,.448),(.277,.248,.06),STEEL)
        # Side glazed return under the beltline with a matching door pull.
        quad(p(1.195,-3.778,1.288),p(1.195,-3.234,1.458),
             p(1.19,-3.126,1.608),p(1.19,-3.779,1.608),SEAL)
        _equipment_label(x+s*1.201,y-2.389,z+1.482,s,.247,.064,IRON)
        _equipment_label(x+s*1.208,y-2.389,z+1.485,s,.207,.024,STEEL)
        beam((x+s*1.094,y-3.93,z+1.62),(x+s*1.001,y-3.699,z+2.559),.131,.149,IVORY)
        beam((x+s*1.175,y-2.415,z+1.626),(x+s*1.094,y-2.495,z+2.557),.102,.107,IVORY)
        box((x+s*.923,y-4.062,z+.987), (.381,.127,.224), SEAL)
        box((x+s*.883,y-4.146,z+.977), (.212,.047,.133), 'E4E6D9')
        box((x+s*1.046,y-4.14,z+.977), (.085,.062,.134), ORANGE)
        beam((x+s*.205,y-3.999,z+1.738),(x+s*.906,y-3.923,z+1.995),.038,.042,TIRE)
        beam((x+s*1.033,y-3.732,z+2.333),(x+s*1.462,y-4.043,z+2.22),.051,.052,IRON)
        box((x+s*1.443,y-4.044,z+2.052), (.178,.131,.44), TIRE)
        for d in (-1,1):
            b=.978+2.467*d
            beam(p(.927+d*.09,b,.916),p(.927+d*.09,1.956-b,1.69),.143,.176,'344756')
            box(p(.911,b,.884),(.342,.402,.164),IRON)
            # Stabiliser feet are retracted. Place the aft jackets behind
            # both axles, clear of the dual tyres and the scissor guides.
            v=-1.376 if d<0 else 3.596
            box(p(1.021,v,.72),(.397,.39,.248),IRON)
            box(p(1.193,v,.827),(.201,.302,.752),'DC7332')
            tube(p(1.193,v,.31),p(1.193,v,.492),.068,ALLOY,8)
            box(p(1.193,v,.306),(.289,.348,.066),IRON)
            _equipment_label(x+s*1.3,y+v,z+.901,s,.147,.117,'EADCB3')
        tube(p(.783,.978,1.302),p(1.122,.978,1.302),.103,STEEL,10)
        # Fuel and battery lockers sit in the clear run between the jacks.
        box(p(.993,-.138,.709),(.326,1.686,.421),'B6BEBE')
        for v in (-.794,.509):
            box(p(1.165,v,.709),(.037,.076,.431),IRON)
        box(p(.839,3.872,.568),(.504,.094,.214),IRON)
        for a,col in ((.719,'8F3831'),(.872,'BA483B'),(1.008,'D88B3B')):
            box(p(a,3.924,.562),(.118,.029,.124),col)
        for j in range(5):
            box((x+s*1.2,y-.945+j*1.068,z+3.18), (.047,.043,1.445), STEEL)
        _beacon(x+s*1.071,y-3.565,z+2.707,.109)
        for j in range(4):
            _equipment_label(x+s*1.213,y-.464+1.068*j,z+2.19,s,.264,.054,IVORY)
        # Rear roller-door seam, locking bars and low return.
        box(p(.565,3.774,2.925),(1.065,.042,1.738),'C3CECE')
        box(p(.216,3.837,2.89),(.039,.063,1.627),STEEL)
        box(p(.349,3.882,2.468),(.297,.047,.051),IRON)
        for h in (2.399,3.543):
            box(p(.997,3.813,h),(.214,.049,.072),STEEL)
    box((x,y+3.81,z+1.442),(2.316,.175,.258),IRON)
    box((x,y+3.852,z+.419),(2.307,.142,.125),STEEL)
    box((x,y-3.967,z+3.453), (2.371,.193,1.06), '8D9A9E')
    for j in range(5):
        h=z+3.329+.128*j
        quad((x-1.119,y-4.078,h),(x+1.119,y-4.078,h),
             (x+1.119,y-4.078,h+.032),(x-1.119,y-4.078,h+.032),IRON)
    # Hinged lip and reflective chevrons on the stowed working platform.
    box((x,y-4.087,z+3.134), (2.347,.061,.28), TIRE)
    for j in range(-5,5):
        u=x+(j+.5)*.218-.046+(-.071 if j<0 else .071)
        d=.119 if j<0 else -.119
        quad((u,y-4.132,z+3.013),(u+.092,y-4.132,z+3.013),
             (u+.092+d,y-4.132,z+3.243),(u+d,y-4.132,z+3.243),GOLD)
    box((x,y-2.583,z+2.897), (2.224,2.754,.185), STEEL)
    for s in (-1,1):
        box((x+s*.811,y-4.078,z+3.605), (.109,.072,.602), IRON)
        box((x+s*1.076,y-2.683,z+3.719), (.052,2.542,.063), GOLD)
        for j in range(3):
            box((x+s*1.076,y-1.439-j*1.211,z+3.333), (.055,.056,.768), GOLD)


def _power(x):
    """Mobile ground power unit, parked with the tow eye towards the apron road."""
    u, y, z = x+4.853,132.794+_CZ_SHIFT,APRON
    _body(u,y,z,((.213,1.36,-1.234,1.225,.094,IRON),
                 (.455,1.405,-1.225,1.216,.119,'B5C1BF'),
                 (.802,1.405,-1.204,1.212,.108,IVORY),
                 (1.322,1.384,-1.163,1.175,.132,IRON),
                 (1.357,1.409,-1.187,1.198,.154,BLUE),
                 (1.472,1.369,-1.138,1.17,.157,'315F84'),
                 (1.571,1.286,-1.064,1.134,.134,'34688C'),
                 (1.612,1.138,-.981,1.045,.116,'456F8A')),rounded=True)
    # A raised radiator lip, recessed slats and roof extractor.
    _body(u,y-1.174,z,((.614,1.079,-.073,.052,.028,IRON),
                        (.692,1.17,-.087,.061,.039,TIRE),
                        (1.243,1.17,-.083,.061,.039,IRON),
                        (1.296,1.067,-.069,.055,.026,IRON)))
    for j in range(8):
        h=z+.721+j*.066
        quad((u-.511,y-1.279,h),(u+.511,y-1.279,h),
             (u+.511,y-1.267,h+.026),(u-.511,y-1.267,h+.026),'61747B')
    box((u,y-1.287,z+.964),(.037,.032,.537),'6E858D')
    for r,h,c in ((.395,1.622,STEEL),(.359,1.631,'23394B'),(.107,1.641,'53728B')):
        kit.cur.add([(u+r*cos(i*pi/10),y+.375+r*sin(i*pi/10),z+h) for i in range(20)],
                    [tuple(range(20))],c)
    for i in range(-4,5):
        _patch(u,y+.375+i*.075,z+1.657,2*sqrt(.37**2-(i*.075)**2),.022,'69899B')
    for i in range(5):
        _patch(u,y-.752+i*.108,z+1.621,.774,.038,'284565')
    for v in (-.753,.753):
        tube((u-.757,y+v,z+.291),(u+.757,y+v,z+.291),.062,IRON,8,caps=(False,False))
    for side in (-1,1):
        for v in (-.753,.753):
            _wheel(u+side*.797,y+v,z+.291,.291,side,12)
            # Folded steel fenders over the small tyres.
            _grid([[(u+side*w,y+v+.35*sin(i*.33),z+.291+.35*cos(i*.33))
                    for i in range(-3,4)] for w in (.656,.908)],STEEL,reverse=side>0)
        beam((u+side*.584,y-1.21,z+.376),(u,y-2.38,z+.226),.095,.068,STEEL)
        # Side control panel, gauge faces and recessed maintenance doors.
        box((u+side*.697,y-.552,z+1.053),(.056,.778,.413),'283E4F')
        _equipment_label(u+side*.73,y-.418,z+1.102,side,.37,.152,'728B8E')
        for j,col in enumerate(('59A486','DF9D35','C34839')):
            _equipment_label(u+side*.733,y-.543+.114*j,z+.969,side,.072,.046,col)
        _equipment_label(u+side*.717,y+.469,z+1.047,side,.831,.436,'919FA5')
        _equipment_label(u+side*.722,y+.469,z+1.047,side,.792,.399,'D0D6D4')
        _equipment_label(u+side*.729,y+.819,z+1.037,side,.051,.119,IRON)
        for j in range(5):
            _equipment_label(u+side*.729,y+.261,z+.925+j*.055,side,.279,.019,'667E88')
        # Yellow electrical warning with a dark lightning flash.
        def icon(a,b,offset=.737):
            return u+side*offset,y-.781+a,z+1.062+b
        tri(icon(-.111,-.087,.731),icon(.111,-.087,.731),icon(0,.112,.731),GOLD)
        bolt=((-.037,-.018),(.017,.071),(.009,.007),(.041,.007),(-.012,-.079),(-.004,-.018))
        kit.cur.add([icon(a,b) for a,b in bolt],[tuple(range(6))[::-side]],IRON)
        for j in range(3):
            a=u+side*(.249+j*.148)
            quad((a-.059,y-1.246,z+.315),(a+.011,y-1.246,z+.315),
                 (a+.076,y-1.246,z+.419),(a+.006,y-1.246,z+.419),GOLD)
    tube((u,y-2.306,z+.226),(u,y-2.494,z+.226),.067,IRON,10)
    _grid([[(u+r*cos(i*pi/6),y-2.558+r*sin(i*pi/6),z+h)
            for i in range(12)] for r,h in ((.112,.195),(.112,.268),(.059,.268),(.059,.195))],
          STEEL,wrap=True,smooth=False)
    # The heavy lead has a slack loop on the tarmac, clear of the chocks.
    lead=[]
    def bend(a,b,c,count):
        for i in range(count):
            t=i/count
            lead.append(tuple((1-t)**2*a[j]+2*t*(1-t)*b[j]+t*t*c[j] for j in range(3)))
    bend((4.853,133.938,.91),(4.799,134.694,.054),(4.517,135.043,.054),4)
    bend((4.517,135.043,.054),(3.917,135.792,.054),(4.871,135.931,.054),5)
    bend((4.871,135.931,.054),(5.803,136.016,.054),(5.443,135.209,.054),5)
    bend((5.443,135.209,.054),(5.09,134.523,.054),(4.306,135.363,.173),5)
    bend((4.306,135.363,.173),(3.824,135.879,.055),(3.04,136.655,.054),4)
    socket=_side(1,2.666,3.104,.125)
    end=(socket[0]-x,socket[1]-_CZ_SHIFT,socket[2]-z)
    bend((3.04,136.655,.054),(1.923,137.761,.054),end,9)
    lead.append(end)
    rows=[]
    axis=(1,0,0)
    for i,p in enumerate(lead):
        along=kit.unit(kit.sub(lead[min(i+1,len(lead)-1)],lead[max(0,i-1)]))
        across=kit.unit(kit.cross(along,axis))
        axis=kit.cross(across,along)
        rows.append([kit.add((x+p[0],p[1]+_CZ_SHIFT,z+p[2]),
                     kit.add(kit.mul(axis,.043*cos(j*pi/3)),kit.mul(across,.043*sin(j*pi/3))))
                     for j in range(6)])
    _grid(rows,TIRE,wrap=True)
    # A curved socket plate follows the hull without cutting through it.
    plate=[[_side(1,2.666+v,3.104+h,.014) for v in (-.153,.153)]
           for h in (-.119,0,.119)]
    _grid(plate,IRON)
    arc=[(.068*cos(i*pi/4),.068*sin(i*pi/4)) for i in range(8)]
    cap=[kit.add(socket,(0,dy,dh)) for dy,dh in arc]
    _grid([[_side(1,2.666+dy,3.104+dh,.014) for dy,dh in arc],cap],
          '27333E',wrap=True)
    kit.cur.add(cap,[tuple(range(8))],IRON)


def _ramp_agent():
    """Operator leaning into the belt controls. Eye line faces the hold."""
    x,y,z=CZ_X+4.987,_NOSE+8.16-1.617,APRON
    bib='C7D748'
    uniform='263950'
    tape='C5CFC5'
    def point(u,v,h):
        return x+u,y+v,z+h
    def oval(rows,n=8):
        loops=[[(x+u+w*cos(i*2*pi/n),y+v+d*sin(i*2*pi/n),z+h) for i in range(n)]
               for u,v,h,w,d,ink in rows]
        _grid(loops,lambda i,j:rows[i][5],wrap=True)
        kit.cur.add(loops[-1],[tuple(range(n))],rows[-1][5])
    for s in (-1,1):
        dx=.186*s
        dy=-.138*s
        _body(x+dx,y+dy,z,((.006,.164,-.098,.206,.038,TIRE),
                           (.056,.169,-.103,.205,.047,'273139'),
                           (.136,.139,-.088,.145,.035,uniform)))
        oval(((dx,dy,.093,.085,.095,uniform),(dx,dy,.213,.089,.105,tape),
              (dx,dy,.257,.086,.097,uniform),(.141*s,dy*.68+.061,.497,.088,.105,uniform),
              (.129*s,dy*.55,.72,.119,.133,uniform),(.114*s,.012,.981,.117,.141,uniform)))
    oval(((0,0,.832,.193,.152,uniform),(0,0,.997,.216,.154,bib),
          (-.013,.014,1.079,.216,.152,tape),(-.019,.026,1.138,.219,.158,bib),
          (-.028,.037,1.202,.212,.153,tape),(-.034,.046,1.254,.221,.153,bib),
          (-.059,.071,1.432,.251,.161,bib),(-.069,.078,1.509,.116,.117,uniform)))
    for s in (-1,1):
        beam(point(-.033+.118*s,-.094,1.219),point(-.063+.137*s,-.054,1.466),.053,.019,tape)
    for a,b,c in (((-.229,.065,1.421),(-.402,.19,1.196),(-.424,.458,1.376)),
                  ((.166,.068,1.412),(.192,.267,1.161),(-.086,.467,1.158))):
        tube(point(*a),point(*b),.079,uniform,7)
        tube(point(*b),point(*c),.062,'40546C',7)
        box(point(*c),(.096,.137,.094),IRON)
    oval(((-.069,.071,1.413,.075,.077,'90674B'),(-.071,.097,1.544,.081,.102,'B98760'),
          (-.082,.102,1.604,.11,.123,'79533C'),(-.085,.109,1.696,.106,.114,TIRE)))
    oval(((-.086,.103,1.666,.143,.168,IVORY),(-.086,.103,1.692,.139,.169,STEEL),
          (-.086,.103,1.708,.129,.152,IVORY),(-.086,.103,1.764,.104,.122,IVORY),
          (-.086,.103,1.793,.052,.059,IVORY)),10)
    for s in (-1,1):
        box(point(-.084+s*.115,.094,1.629),(.062,.088,.112),ORANGE)


def _starboard(draw):
    """Place this small batch of service equipment on the -X cargo side."""
    first=len(kit.cur.v)
    start=len(kit.cur.f)
    draw()
    kit.cur.v[first:]=[(2*CZ_X-x,y,z) for x,y,z in kit.cur.v[first:]]
    kit.cur.f[start:]=[f[::-1] for f in kit.cur.f[start:]]
    for face,uv in kit.cur.uv.items():
        if face>=start:
            kit.cur.uv[face]=[(1-u,v) for u,v in reversed(uv)]


def _equipment(occupied):
    """Place complete service vehicles in free strips inside occupied stands.

    Reuse the chassis. A particular combination of cargo, distance to the
    aircraft and longitudinal stop is never stamped along the whole pier.
    """
    def park(name,positions,far,draw,*args):
        key='island.apron.'+name
        bases={}
        for gate,offset,y in positions:
            if gate not in occupied:continue
            g=GATES[gate]
            pose=round(g.stand_heading*180/pi)
            label=key+('_r%d'%pose if pose else '')
            ref=g.template_y
            x0,y0=g.aircraft(offset,y-ref)
            if label in bases:
                duplicate(label,kit.sub((x0,y0,0),bases[label]),far)
            else:
                bases[label]=(x0,y0,0)
                batch(label,far)
                draw(offset,y,*args)
                g.place(kit.cur,aircraft=True,origin=(0.,ref))
    park('tow',((21,-13.45,134.8),(8,-8.7,130.35),(35,-10.4,134.72)),
         98,_tractor,('536C7C',),BLUE)
    park('tow.empty',((3,-12.41,131.9),(25,-8.37,136.22),(32,-12.45,131.56)),
         98,_tractor,(None,None),GOLD)
    # 13 faces the aircraft. At 18 the train angles out past the folded lift.
    park('tow.inbound',((13,-14.28,144.8),),
         98,_tractor,('667987','8D989A',None,'536C7C'),BLUE,pi)
    park('tow.long',((18,-9.23,131.06),),
         98,_tractor,('7C898A',None,'405462'),'387674',-14*pi/180)
    park('tow.return',((23,-10.92,132.06),),88,_tractor,(),GOLD)
    # Identical standard folded lifts are parked well off the bridge axis.
    park('highlift',((20,16.36,136.78),(5,-13.1,137.4),(18,-15.75,139.36),
                     (24,-12.28,134.51),(33,-11.71,141.84)),132,_lift)


def _stand_paint(g,half,stop):
    """One safety envelope in aircraft coordinates. The paint follows the
    turn at the ends of the piers, independently of the boarding desk.
    """
    z=APRON
    _patch(0.,(133.+stop)/2,z+.031,.351,stop-133.,'595F5F')
    _patch(0.,(133.+stop)/2,z+.044,.196,stop-133.,'FFC042')
    for v in (134.2,135.6,137.):
        _patch(0.,v,z+.051,2.95,.178,'FFB13C')
    # At the two forks, taper only the inner return. A rectangular
    # service box here would cross the neighbouring stop or outer stripe.
    shoulder={(6,1):(10.6,43.),(7,-1):(10.2,27.),(10,-1):(26.5,19.),
              (32,1):(13.7,28.),(33,-1):(13.3,20.),(36,-1):(24.,26.)}
    for side in (-1,1):
        # Taper below the flight deck to open the equipment courts.
        default=(half,0.)
        if g.stand_heading==pi:
            default=(22.,24.) if g.number==1 else (15.5,29.)
        neck,run=shoulder.get((g.number,side),default)
        v0=126.2+run
        if run:
            _grid([[(side*(width+dx),v,z+.035) for dx in (-.082,.082)]
                   for width,v in ((neck,126.2),(half,v0))],'C74D44',reverse=side<0)
        _patch(side*half,(v0+182.2)*.5,z+.035,.164,182.2-v0,'C74D44')
        _patch(side*(neck+1.655)/2,126.2,z+.035,neck-1.819,.164,'C74D44')
        def line(u,v):
            spread=(v-126.2)*(half-neck)/run if run else 0.
            return side*(u+spread),v,z+.043
        for j in range(1,7):
            a,b=neck-.16-.968*j,126.344+.968*j
            corners=(line(a,126.344),line(a+.158,126.344),line(neck-.13,b-.13),
                     line(neck-.13,b+.028))
            quad(*corners[::side],'BC5145')
        # Straight bays feed the parallel taxilane. At the tips the fan
        # instead meets one of the two perpendicular crossovers.
        if g.stand_heading not in (0.,pi):continue
        r=min(19.,half-.82)
        for h,d,ink in ((.226,.036,'575D5D'),(.109,.049,'DCA537')):
            split=acos(r/(r+h))
            def curve(w,t):
                return (side*max(0,r-w*cos(t)),stop-r+w*sin(t),z+d)
            angles=[0]+[split+(pi/2-split)*i/9 for i in range(10)]
            _grid([[curve(r+dr,t) for dr in (-h,h)] for t in angles],
                  ink,reverse=side>0)


def _apron(occupied):
    """Edges, reference marks and tyre wear grouped by real pier sector."""
    # The pre-existing edge paint at y=115 and 122 is part of air_ramp_ground.
    batch('island.apron.service',365)
    _patch(0.,118.5,APRON+.012,1672.,6.827,'5D696C')
    for j in range(-96,97):
        _patch(j*8.64,118.55,APRON+.032,4.053,.137,'D2D6CB')
    for g in GATES.values():
        if g.number not in (2,4,6,10,14,17,20,23,27,31,36,38):continue
        for side in (-1,1):
            u=g.x+side*10.432+(.65 if side>0 else 0)
            v=(118.55 if g.heading==0 else 69.3)+side*1.74
            _patch(u-.423*side,v,APRON+.073,1.715,.267,'BAC3BB')
            tri((u+.499*side,v-.496*side,APRON+.073),(u+1.684*side,v,APRON+.073),
                (u+.499*side,v+.496*side,APRON+.073),'C7CEC3')
    for first,last in ((1,7),(8,14),(15,20),(21,26),(27,33),(34,38)):
        batch('island.apron.paving.'+str(first),345)
        for gate in range(first,last+1):
            g=GATES[gate]
            k=len(kit.cur.v)
            if g.stand_heading in (0.,pi):
                ref=g.template_y
                half=min(34.1,min(abs(h.stand_x-g.stand_x)*.5-1.29
                                  for h in GATES.values() if h.stand_heading==g.stand_heading and h!=g))
                if gate==6:half=25.65
                stop=ref+((205.-g.stand_y) if not g.stand_heading else (g.stand_y+22.))
            else:
                ref=g.template_y
                half=20.31
                stop=ref+(938.-abs(g.stand_x))/abs(sin(g.stand_heading)) if gate in (8,33,34) else (
                     ref+((205. if g.heading==0 else -22.)-g.stand_y)/cos(g.stand_heading))
            _stand_paint(g,half,stop)
            g.place(kit.cur,k,aircraft=True,origin=(0.,ref))
        batch('island.apron.wear.'+str(first),125)
        for gate in range(first,last+1):
            if gate not in occupied:continue
            g=GATES[gate]
            first_vert=len(kit.cur.v)
            rng=Random(938+gate)
            plane=occupied[gate]
            half=plane['track']/2
            spread=.464 if half<4 else .723
            for side in (-1,1):
                for u in (half-spread,half+spread):
                    v=plane['main']+rng.uniform(.86,2.24)
                    for j in range(rng.randint(2,4)):
                        length=rng.uniform(1.35,4.29)
                        _patch(side*u,v+length*.5,APRON+.024,rng.uniform(.133,.238),length,
                               rng.choice(('727877','888F8A','777F7E')))
                        v+=length+rng.uniform(.22,.86)
            g.place(kit.cur,first_vert,aircraft=True)


def _maintenance():
    """Patch repairs and markings around the foreground window, not a new apron."""
    batch('island.apron.patch20',147)
    z=APRON
    # Match the shader's 6 × 5.75 m concrete pours. The older large joints in
    # airside.py remain. No second slab grid, no replacement surface texture.
    rng=Random(55467)
    for col in range(-14,17):
        for row in range(21,33):
            if rng.random()<.174:
                _patch((col+.5)*6,(row+.5)*5.75,z+.007,5.939,5.689,
                       rng.choice(('979D98','848E8E','97A2A6','A4A898','A5ACA4')))
    # Dark sealant at cut-and-filled utility trenches with narrow saw cuts.
    for a,b,w,d in ((-10.8,128.4,1.21,10.28),(21.527,125.16,.58,5.47),
                    (36.2,137.4,.911,8.188),(3.99,136.29,4.7,.349)):
        _patch(a,b,z+.012,w,d,'737D7D')
        _patch(a,b,z+.015,w-.096,d-.096,'858D89')
    # Painted parking-box returns below the catering truck and the tug.
    first=len(kit.cur.v)
    for u,v,half,length in ((16.36,136.78,1.672,4.696),(-9.73,135.2,1.54,8.366)):
        for s in (-1,1):
            for d in (-1,1):
                _patch(CZ_X+u+s*half,v+d*(length-.98),z+.028,.096,1.96,'D9DDD3')
                _patch(CZ_X+u+s*(half-.369),v+d*length,z+.028,.636,.096,'D9DDD3')
    # Stencil for the ramp crew, matching the number on this gate.
    u,v=CZ_X,130.316
    _patch(u,v,z+.031,2.82,1.968,'424B4D')
    _patch(u,v,z+.034,2.636,1.785,'D7A437')
    for j,strokes in enumerate(((0,1,3,4,6),(0,1,2,3,4,5))):
        c=u+(j-.5)*1.073
        for k in strokes:
            du,dv=((0,.635),(.364,.327),(.364,-.327),(0,-.635),
                   (-.364,-.327),(-.364,.327),(0,0))[k]
            _patch(c+du,v+dv,z+.043,.806 if not du else .179,.16 if not du else .492,'333D42')
    # Paired, recessed fuel and inspection lids with a broken safety ring.
    for a,b in ((CZ_X+5.83,125.2),(CZ_X+11.99,130.367),(CZ_X-9.546,148.53)):
        for r,h,ink in ((.46,.022,IRON),(.397,.027,'7C8580')):
            kit.cur.add([(a+r*cos(i*pi/6),b+r*sin(i*pi/6),z+h) for i in range(12)],
                        [tuple(range(12))],ink)
        for s in (-1,1):
            _patch(a+s*.221,b,z+.035,.074,.156,TIRE)
        for j in range(4):
            _grid([[(a+r*cos(t),b+r*sin(t),z+.039) for r in (.54,.612)]
                   for t in (j*pi/2+.073,j*pi/2+.551,j*pi/2+.996,j*pi/2+1.498)],'D6A13B')
    kit.cur.v[first:]=[(x,y+_CZ_SHIFT,z) for x,y,z in kit.cur.v[first:]]


def _taxiway(x):
    """Break up the long sightline with rounded infields between lead-outs."""
    z = APRON
    # Dark resurfaced taxi lanes between the pale concrete stands and grass.
    # The paint in airside.apron is above the road layer, below the fillets.
    # Between the +18 mm transverse and +24 mm longitudinal joint layers.
    _patch(x,207,z+.021,129.6,34.5,'707978')
    for side in (-1,1):
        _patch(x,207+side*16.353,z+.028,129.6,1.774,'818783')
        _patch(x,205+side*.251,z+.029,129.6,.176,'4E5758')
        for j in (-1,0,1):
            _patch(x+j*43.2+side*15.9,207+side*9.59,z+.027,9.24,4.65,'66706F')
    _patch(x,288.5,z+.021,129.6,50.25,'626B6F')
    _patch(x,240,z+.009,129.59,5.71,'61696E')
    for side in (-1,1):
        _patch(x,240+side*2.54,z+.036,129.59,.237,IVORY)
    # Narrow darker shoulders, then grass. The original y=270/310 guide
    # lines and the runway-A connectors, which start at y=315, stay free.
    y = 289
    for half,r,h,color in ((39,12.46,.065,'646F70'),(39,10.761,.086,'BA973D'),
                           (39,10.21,.1,'677374'),(39,8.861,.131,'777E46')):
        _patch(x,y,z+h,half*2,2*r,color)
        for s in (-1,1):
            def arc(a):
                return x+s*(half+r*sin(a)),y+s*r*cos(a),z+h
            for i in range(10):
                tri((x+s*half,y,z+h),arc((i+1)*pi/10),arc(i*pi/10),color)
    # Their backs are never seen from the terminal. Two front faces per sign
    # and one small lens per edge light replace distant closed boxes.
    for s in (-1,1):
        def panel(u,v,h,w,d,ink):
            quad((u-w,v,z+h-d),(u+w,v,z+h-d),(u+w,v,z+h+d),(u-w,v,z+h+d),ink)
        for u in (-29,29):
            panel(x+u,y+s*6,.884,2.019,.691,IRON)
            panel(x+u,y+s*6-.11,.884,1.858,.576,'E4B13C')
        for j in range(6):
            panel(x+(j-2.5)*13.1,y+s*12.971,.227,.189,.189,'light:7AA6C0')


def _verge(x,y,rng):
    """Roadside planting clipped to the tree wells and bridge supports."""
    from underpass import BUS_BEDS,BUS_TREES,SOIL
    from streetside import hedge, growth
    runs=[]
    for a,b,y,r in BUS_BEDS:
        if (x<0)!=(b<0):continue
        holes=[u for u,v,*_ in BUS_TREES if v==y and a<u<b]
        lo=a+.157
        for right in sorted(holes)+[b+.139]:
            hi=right-.296
            bed=lo,hi,y,SOIL,r-.165,.774
            hedge(*bed,rng.randrange(44444))
            runs.append(bed)
            lo=right+.296
    tag=kit.cur.name+'.shoots'
    growth(tag,[b for b in runs if b[2]>-40],-1,58)
    growth(tag+'.platform',[b for b in runs if b[2]<-40],-1,58)


def _median():
    """Long guardrail and delineators, below and well outside the 2F link."""
    y,z=-55.74,GROUND+.30
    for s in (-1,1):
        # End each rail before the first ramp pier. Preserve the opening
        # under the middle bridge and put a support at each rail end.
        length=142.37-(s*CX+7.)
        x=CX+s*(7.+length*.5)
        box((x,y,z+.1515), (length,.581,.303), 'ADB3B2',caps=(False,True))
        box((x,y,z+.711), (length,.229,.264), STEEL)
        box((x,y,z+.849), (length+.12,.291,.044), ALLOY,caps=(False,True))
        spans=round(length/4.)
        for j in range(spans+1):
            xx=CX+s*(7.084+j*(length-.168)/spans)
            box((xx,y,z+.464), (.123,.14,.529), IRON)
            if j%3==0 or j==spans:
                box((xx,y,z+.956), (.128,.239,.241), ORANGE)
        for u in (23,68,113,158):
            for d,v in ((1,-49.47),(-1,-60.05)):
                xx = CX+u*s
                _patch(xx,v,z+.056,4.26,.27,'D7D8C8')
                tri((xx+d*2.13,v-.644,z+.056),(xx+d*4.068,v,z+.056),
                    (xx+d*2.13,v+.644,z+.056),'D7D8C8')


def _road_end(s):
    """Ground-level connector inside each 4F approach. The neck runs in
    the gap between the supports of the flyover, not on top of that road."""
    def path():
        # Keep both directions under the higher part of the descending
        # north ramp. The ends still match the full-width straight roads.
        neck=344.3 if s<0 else 358.
        half=6.1 if s<0 else 8.
        r=neck-317.5
        for i in range(11):
            a=i*pi/20
            yield (317.5+r*sin(a),-55.-r*(1.-cos(a)),sin(a),cos(a),
                   half+(17.5-half)*cos(a)**2)
        for i in range(11):
            a=(i+10)*pi/20
            yield (317.5+r*sin(a),-195.+r*(1.+cos(a)),sin(a),cos(a),
                   half+(10.-half)*cos(a)**2)
    rows=list(path())
    def pt(i,d,h=0.):
        x,y,nx,ny,w=rows[i]
        # At the station the pickup strip now occupies the old road
        # shoulder. Taper that edge into the bend without a hanging lip.
        if i<10 and d<0:w-=(72.5-70.379)*ny*ny
        return (s*(x+nx*d*w),y+ny*d*w,GROUND+.30+h)
    for i in range(len(rows)-1):
        def strip(u,v,a,b,color):
            p=(pt(i,u,a),pt(i,v,b),pt(i+1,v,b),pt(i+1,u,a))
            quad(*(p[::-1] if s>0 else p),color)
        strip(-1.,1.,0.,0.,'616A70')
        for d in (-1,1):
            strip(d,d,-.30,0.,'485356')
            strip(d*.942-.008,d*.942+.008,.039,.039,'DCDDCB')
        strip(-.011,.011,.047,.047,GOLD)
        if i%2==0:
            for d in (-.47,.47):strip(d-.008,d+.008,.039,.039,'D5D6CE')
        if i not in (10,11):
            beam(pt(i,.989,.342),pt(i+1,.989,.342),.223,.684,'A9B0AF')
    # Short guide tubes keep the ramp clear even at the low end of 4F.
    for j in (2,4,6,14,16,18):
        tube(pt(j,.99,.684),pt(j,.99,1.221),.069,STEEL,6)
        box(pt(j,.99,1.224),(.136,.172,.074),ORANGE)


def _spiral(s,u,y,exterior):
    """A shaft in the sixth-floor deck, a winding ramp and radial steelwork.
    Only the outer well has an exposed cylindrical facade above the road."""
    from station import PARK_STEP,PARK_TOP
    n=32
    def p(i,r,h):
        a=2*pi*i/n
        return s*(u+r*cos(a)),y+r*sin(a),GROUND+h
    def panel(a,b,c,d,col):
        quad(*( (a,b,c,d) if s>0 else (d,c,b,a) ),col)
    def skin(i,r,z0,z1,col):
        panel(p(i,r,z0),p(i+1,r,z0),p(i+1,r,z1),p(i,r,z1),col)
    r=7.81 if exterior else 7.37
    def border(i):
        a=i*2*pi/n
        if exterior and cos(a)>-1.e-6:return 14.5
        return 17.5/max(abs(cos(a)),abs(sin(a))) if not exterior else 15.5/max(abs(cos(a)),abs(sin(a)))
    for i in range(n):
        a=2*pi*(i+.5)/n
        outside=exterior and cos(a)>0
        b0,b1=border(i),border(i+1)
        if exterior and not outside:
            b0=max(15.5,b0)
            b1=max(15.5,b1)
        panel(p(i,r,PARK_TOP),p(i,b0,PARK_TOP),p(i+1,b1,PARK_TOP),p(i+1,r,PARK_TOP),'b9bfbd')
        skin(i,r,PARK_TOP+.72,2.36,'54626B')
        panel(p(i,r,PARK_TOP+.72),p(i,r+.269,PARK_TOP+.72),
              p(i+1,r+.269,PARK_TOP+.72),p(i+1,r,PARK_TOP+.72),ALLOY)
        skin(i,r+.269,PARK_TOP,PARK_TOP+.72,'899497')
        z=PARK_TOP-.039-PARK_STEP*i/n
        z1=z-PARK_STEP/n
        panel(p(i,r-2.87,z),p(i,r,z),p(i+1,r,z1),p(i+1,r-2.87,z1),'6B7375')
        panel(p(i,r-2.87,z+.62),p(i,r-2.87,z),p(i+1,r-2.87,z1),
              p(i+1,r-2.87,z1+.62),'c1c4c2')
        tri(p(i,r,.27),p(i+1,r,.27),p(i,0,.27),'2F393D')
        if outside:
            skin(i,14.28,.025,PARK_TOP+.762,'566570')
            for j in range(6):
                h=.30+PARK_STEP*j
                skin(i,14.5,max(.02,h-.462),h+.737,'BEC6C6')
                skin(i,14.47,h+.737,h+.914,'7F898E')
                panel(p(i,14.25,h+.914),p(i,14.47,h+.914),
                      p(i+1,14.47,h+.914),p(i+1,14.25,h+.914),ALLOY)
            if i%4==0:
                tube(p(i,14.45,.09),p(i,14.45,PARK_TOP+.679),.147,IRON,6)
    for d in range(4):
        k=2+8*d
        beam(p(k,.32,PARK_TOP+.523),p(k,r+.072,PARK_TOP+.523),.164,.306,ALLOY)
    tube(p(0,0,.25),p(0,0,PARK_TOP+.718),.443,STEEL,10)


def _parking(s):
    """Garage marker, two roof wells and open-air parking with pale lanes.
    P1/P2 are linked to T1 by their 3F doors. Stall occupancy is illustrative."""
    from station import PARK_TOP
    from station_grid import PARKING_AXIS,FRONT
    inset=PARKING_AXIS-79.
    _spiral(s,inset,-166.5,False)
    _spiral(s,273.5,-114.5,True)
    z=GROUND+PARK_TOP
    for j in range(18):
        x=s*(129.94+j*8.)
        box((x,FRONT-.08,z-8.523),(.434,.348,16.94),'A5AEAE')
        box((x,FRONT+.128,z-8.523),(.071,.082,16.88),IRON)
    for j in range(23):
        x=s*(103.36+j*8.41)
        box((x,-183.91,z-8.398),(.64,.44,17.64),'A9B0B1')
    # Closed mitres keep the backlit strokes legible from the footbridge.
    # The observer faces -Y, therefore visual right is -X.
    x,y,h=s*122.4,FRONT+.046,GROUND+10.734
    box((x,y-.133,h),(3.46,.246,1.411),'183F69')
    def mark(points):
        normals=[]
        for (a,b),(c,d) in zip(points,points[1:]):
            scale=.061/sqrt((c-a)**2+(d-b)**2)
            normals.append(((d-b)*scale,(a-c)*scale))
        prev=None
        for i,(u,v) in enumerate(points):
            a,b=normals[max(i-1,0)]
            c,d=normals[min(i,len(normals)-1)]
            den=1+(a*c+b*d)/.061**2
            dx,dz=(a+c)/den,(b+d)/den
            pair=((x+u-dx,y+.013,h+v-dz),(x+u+dx,y+.013,h+v+dz))
            if prev:
                quad(prev[0],pair[0],pair[1],prev[1],'light:909EA2')
            prev=pair
    mark(((.83,-.432),(.83,.405),(.46,.405),(.337,.307),(.337,.129),(.456,.023),(.769,.023)))
    if s>0:
        mark(((-.236,.292),(-.448,.426),(-.448,-.355)))
        mark(((-.193,-.416),(-.699,-.416)))
    else:
        mark(((-.171,.266),(-.295,.418),(-.573,.418),(-.728,.283),(-.728,.126),
              (-.215,-.299),(-.215,-.416),(-.825,-.416)))
    # Roof lanes leave both cylindrical ramps, their throats and the
    # evacuation cores free. Use 2D lane ink and compact low-poly cars.
    import roadstock_park
    rng=Random(1206+s)
    for i in range(4):
        u=147.25+30.5*i
        for d in (-1,1):
            cx=u+4.36*d
            box((s*cx,-140.,z+.018),(1.297,77.04,.036),'72A895',caps=(False,True))
            for j in range(28):
                cy=-177.53+j*2.735
                if j not in (6,15,23):
                    _patch(s*(u+8.38*d),cy,z+.058,5.41,.096,'E6E7E2')
                if j in (5,6,14,15,22,23,27) or rng.random()>.215:continue
                p=s*(u+8.39*d)
                # Preserve the seeded sequence of occupied bays. Only the
                # car in each bay changes, with tyres on the actual roof.
                direction=-s*d if rng.random()<.76 else s*d
                shade=int(rng.random()<.52)
                roadstock_park.build(p,cy+1.37,z,rng.randrange(6),direction,
                                     roof=True,shade=shade)
        for cy in (-176.,-134.,-105.):
            x=s*u
            tube((x,cy,z+.003),(x,cy,z+4.42),.072,STEEL,6,caps=(False,True))
            box((x,cy,z+4.491),(1.842,.356,.182),ALLOY)
    for u,v in ((114.35,-123.4),(270.1,-161.8)):
        x=s*u
        box((x,v,z+1.43),(6.173,9.119,2.831),'B0BDBD')
        box((x,v,z+2.934),(6.431,9.487,.186),ALLOY)
        for k in range(-2,3):
            box((x,v+4.606,z+1.421+k*.281),(5.04,.124,.142),'59676E')


def build():
    _airliner()
    _tow20()
    # Only CZ390 has a modelled open hold, chocks and an attached power
    # lead. Leave the +X side clear for the independently generated L1 bridge.
    batch('island.apron.loaderCrew',79)
    _starboard(_ramp_agent)
    _safety(CZ_X)
    batch('island.apron.loader',127)
    _starboard(lambda: _belt(CZ_X))
    batch('island.apron.power',89)
    _starboard(lambda: _power(CZ_X))
    # Parked trains and folded high lifts occupy a subset of fleet.stands().
    # No cargo interaction, platform or cable at unoccupied gates.
    import fleet
    occupied={**fleet.stands(),20:stand()}
    _equipment(occupied)
    _apron(occupied)
    _maintenance()
    batch('island.apron.infield',483)
    _taxiway(0.)
    for i in range(-6,7):
        if i:duplicate('island.apron.infield',(129.6*i,0.,0.),483)
    rng = Random(71298)
    for s in (-1,1):
        tag = 'north' if s<0 else 'south'
        batch('island.land.verge.'+tag,155)
        _verge(CX+(-107 if s<0 else 10),-38.37,rng)
        batch('island.land.garage.'+tag,1620)
        _parking(s)
        batch('island.land.bend.'+tag,456)
        _road_end(s)
    batch('island.land.median',190)
    # curb_stands has the two interrupted chains on the taxi island.
