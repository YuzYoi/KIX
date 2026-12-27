"""KIX T1 fleet derived from the 13 August 2026 departure board.

The board is a selection of scheduled gates, not a stand occupancy log.
The flight dates and aircraft are historical, the positions and simultaneous
activity illustrative. All meshes and liveries are built procedurally.
Airport coordinates are Blender metres with -Y forward and +X port.
"""
from dataclasses import dataclass, replace
from functools import lru_cache
from bisect import bisect_left
from math import acos, ceil, cos, sin, pi, sqrt
import kit
from gate_layout import GATES


# General dimensions from Airbus AC 2-2-0 and Boeing ACAP section 2.2:
# A320/321/330/350 aircraft.airbus.com/en/aircraft/airport-operations-and-technical-data
# 737NG Rev B, MAX Rev K, 777-200/300 Rev E and 787 Rev P
# boeing.com/commercial/airports/plan-manuals . Sills, fairings, cockpit
# profiles and engine offsets approximate a parked aeroplane at normal weight.
@dataclass(frozen=True)
class Airframe:
    length: float
    span: float
    top: float
    nosegear: float
    wheelbase: float
    track: float
    radius: float
    width: float
    height: float
    axis: float
    entry: float
    sill: float
    fan_x: float
    fan_y: float
    fan_r: float
    nacelle: float
    tailspan: float
    axles: int
    tip: str

    @property
    def main(self):
        return round(self.nosegear+self.wheelbase,3)

    @property
    def wide(self):
        return self.width>5.

    @property
    def axle_spacing(self):
        return 1.43 if self.axles==3 else 1.55

    @property
    def rear_axle(self):
        return .5*(self.axles-1)*self.axle_spacing


#                              L      span   H    nose   base  track  tyre   W    Hbody ctr   L1   sill   Xeng  Yeng  Reng  Nac   HT    MLG
_TYPES = {
    'A320': Airframe(37.57,35.80,11.76,5.07,12.64, 7.59,.575,3.95,4.14,3.66,5.22,3.41, 5.75,11.14,1.055,4.09,12.45,1,'shark'),
    'A321': Airframe(44.51,35.80,11.76,5.07,16.90, 7.59,.575,3.95,4.14,3.66,5.22,3.41, 5.75,15.40,1.055,4.09,12.45,1,'shark'),
    'A21N': Airframe(44.51,35.80,11.76,5.07,16.90, 7.59,.575,3.95,4.14,3.66,5.22,3.41, 5.75,14.79,1.215,4.46,12.45,1,'shark'),
    'B738': Airframe(39.47,35.79,12.55,4.09,15.60, 5.72,.560,3.76,4.01,3.21,4.54,2.71, 4.83,13.36,1.015,3.85,14.35,1,'blend'),
    'B38M': Airframe(39.47,35.92,12.34,4.09,15.60, 5.72,.560,3.76,4.01,3.21,4.54,2.71, 4.82,13.00,1.125,4.33,14.35,1,'split'),
    'A332': Airframe(58.82,60.30,17.40,6.67,22.18,10.68,.676,5.64,5.64,5.07,5.84,4.78, 9.37,18.22,1.555,6.99,19.40,2,'fence'),
    'A333': Airframe(63.67,60.30,17.39,6.67,25.38,10.68,.676,5.64,5.64,5.07,5.84,4.78, 9.37,21.42,1.555,6.99,19.40,2,'fence'),
    'A359': Airframe(66.80,64.75,17.05,7.79,28.66,10.60,.700,5.96,6.09,5.40,6.42,5.03,10.50,21.97,1.835,7.36,18.79,2,'curve'),
    'A35K': Airframe(73.79,64.75,17.08,7.79,32.48,10.73,.700,5.96,6.09,5.40,6.42,5.03,10.50,25.79,1.86, 7.44,18.79,3,'curve'),
    'B788': Airframe(56.72,60.12,16.92,5.41,22.78, 9.80,.690,5.77,5.94,4.98,6.18,4.42, 9.73,17.76,1.715,6.20,19.81,2,'rake'),
    'B789': Airframe(62.81,60.12,17.02,5.41,25.83, 9.80,.690,5.77,5.94,4.98,6.18,4.42, 9.73,20.80,1.715,6.20,19.81,2,'rake'),
    'B773': Airframe(73.86,60.93,18.51,5.89,31.22,10.97,.700,6.20,6.20,5.46,6.83,4.93, 9.61,25.47,1.825,7.26,21.53,3,'square'),
}
# Flight, ICAO type, registration, Plane Finder playback identifier.
# Gate source https://www.kansai-airport.or.jp/flight/search?duration=all
# 2026-08-13, 14:22 JST. HL8714's aircraft history uses callsign PTA512
# for WE512 that day, superseding the A320 on the launch timetable.
_PARKED = {
     1: ('WE512', 'A332','HL8714',  76493334),
     3: ('TW304', 'B738','HL8300',  76493916),
     4: ('TW322', 'B738','HL8564',  76497566),
     5: ('UO687', 'A21N','B-KKQ',   76494996),
     8: ('BX173', 'A21N','HL8504',  76501562),
    11: ('VJ931', 'A21N','VN-A551', 76495219),
    13: ('TR821', 'B788','9V-OFI',  76500174),
    18: ('CI153', 'A359','B-18910', 76492286),
    21: ('HX615', 'A320','B-LPJ',   76492723),
    23: ('PR411', 'A321','RP-C9918',76496491),
    24: ('JX823', 'A35K','B-58552', 76497433),
    25: ('GK55',  'A320','JA08JJ',  76497971),
    32: ('MU516', 'A333','B-1049',  76493708),
    33: ('SC8086','B738','B-1746',  76500273),
    35: ('LJ236', 'B738','HL8013',  76501387),
    36: ('ZH662', 'B38M','B-20EU',  76502214),
}

_TRAFFIC = (
    ('HO1620','A320','B-304G', 76497413),
    ('ZE916', 'B38M','HL8542', 76503220),
    ('LJ251', 'B738','HL8013', 76489681),
    ('JL894', 'B788','JA833J', 76501828),
    ('CX565', 'B773','B-HNU',  76506900),
    ('VN334', 'B789','VN-A865',76578109),
)


def sources():
    root='https://planefinder.net/data/flight'
    return {flight:f"{root}/{'PTA512' if flight=='WE512' else flight}/history/5-{number}"
            for flight,_,_,number in (*_PARKED.values(),*_TRAFFIC)}


def _type(row):
    t=_TYPES[row[1]]
    if row[0]=='HX615':
        return replace(t,span=34.1,tip='small')
    # V2500s have the longer, slimmer fan cowls. VJ931 is the PW1100G
    # -271NX, not the LEAP -251NX of UO687 and BX173.
    if row[0] in ('PR411','GK55'):
        return replace(t,fan_r=1.006,fan_y=t.fan_y-.309,nacelle=4.53)
    if row[0]=='VJ931':
        return replace(t,fan_r=1.253,fan_y=t.fan_y-.155,nacelle=4.707)
    return t


def _metrics(row):
    t=_type(row)
    return dict(model=row[1],reg=row[2],length=t.length,span=t.span,
                main=t.main,wheelbase=t.wheelbase,track=t.track,radius=t.radius)


def traffic_specs():
    """All distances in metres, rolling contact centre is the origin.

    For nose-up pitch a in radians the wheel contact correction in Z is
    rearAxle*sin(a) + radius*(1-cos(a)). groundPitch (degrees) limits the
    model on the runway with at least 25 cm of belly clearance aft of the
    main gear. These are animation constraints, not operational limits.
    """
    pitch={'A320':8.9,'B38M':7.5,'B738':7.5,'B788':9.3,'B773':7.,'B789':7.5}
    return {row[0]:dict(_metrics(row),rearAxle=_type(row).rear_axle,
                        groundPitch=pitch[row[1]]) for row in _TRAFFIC}


def stands():
    """World coordinates of each static aircraft, including both entry sills."""
    result={}
    for gate,row in _PARKED.items():
        t,g=_type(row),GATES[gate]
        result[gate]=dict(_metrics(row),flight=row[0],heading=g.stand_heading,
                          nose=(g.stand_x,g.stand_y,-18.75),
                          door=(*g.aircraft(t.width/2,t.entry),-18.75+t.sill),
                          doorR=(*g.aircraft(-t.width/2,t.entry),-18.75+t.sill))
    return result


def port_skin(gate,aft,z):
    """Port half-width at a station aft of the nose and an absolute elevation.

    Unlike a world X lookup this also works for head-on and oblique stands.
    The door trim stands 17 mm proud of the skin.
    """
    if gate not in _PARKED:return None
    plane=_Airplane(_PARKED[gate],(0.,0.,-18.75))
    if not 0.<=aft<=plane.end:return None
    center,w,h=plane.shape(aft)
    dh=z+18.75-center
    if h==0.:return 0. if abs(dh)<1.e-6 else None
    cosine=dh/h
    if abs(cosine)>1.:return None
    return w*sqrt(max(0.,1.-cosine*cosine))


# One local tile per livery. The same normalized paths generate vector art
# in the cooker and route the UVs of the actual curved skin in Blender.
TILE=(872,160)
TRIM_SIZE=(724,132)
# Each fin has two independent orthographic charts. On the starboard
# side the whole chart follows the sweep of the tail, so the painter
# reverses any lettering in advance. Pure text on a uniform ground can
# share one title by reversing just its UVs.
TITLE_R={'CI','HX','MU','SC','ZH','TR','HO'}
SIDE_R={'MU','SC','ZH','TR','GK','VJ'}
TOWER={'HO','LJ','ZE','CX','JL','VN'}
RECT={
    'skin':(0,0,407,83),       'title':(0,96,607,159),
    'fin':(620,0,743,159),     'reg':(420,0,607,30),
    'engine':(420,42,511,83),  'aft':(524,69,607,83),
    'wing':(524,42,607,56),
    'finR':(756,0,871,159),
    # These extensions are mutually exclusive for any one livery.
    'titleR':(884,0,1491,63), 'side':(884,76,1181,159),
    'titleBelow':(0,172,607,235),
    'sideR':(1194,76,1491,159),'carbon':(884,10,1146,149),
    'emblem':(884,0,1043,159),'anniversary':(1056,0,1375,71),
    'anniversaryR':(1056,84,1375,155),
    'type_mark':(1504,0,1631,22),
    'engineR':(884,0,975,41),
    'tip':(884,0,991,73), 'tipR':(884,86,991,159),
    'tipVJ':(884,0,979,63),   'tipVJR':(992,0,1087,63),
    'tipCN':(1504,35,1599,104),'inletR':(1504,117,1595,158),
    'flag':(884,0,1043,67),'dream':(884,80,1023,112),'dreamR':(884,125,1023,157),
    'titleTR':(884,0,1339,63),'series':(1352,0,1491,63),
    'titleUO':(0,96,431,159),'tipUO':(444,96,519,159),'tipUOR':(532,96,607,159),
    'titleJX':(0,96,503,159),'inletJX':(516,96,607,137),
    'tipLJ':(884,54,975,100),'tipLJR':(884,113,975,159),
    'tipZE':(884,80,957,159),'tipZER':(970,80,1043,159),
    'tipHO':(620,172,739,235),'tipHOR':(752,172,871,235),
    'alliance':(620,172,683,235),'flagVJ':(1100,0,1207,63),
}
# Independent paint directions for lettering on curved or interrupted skins.
WINGLETS={'PR':'tip','TW':'tip','BX':'tip','VJ':'tipVJ','LJ':'tipLJ','ZE':'tipZE','HO':'tipHO',
          'UO':'tipUO','ZH':'tipCN','SC':'tipCN','MU':'tipCN'}
SAME_TIP={'PR','ZH','SC','MU'}
ENGINE_R={'LJ':'engineR','ZH':'inletR','JX':'inletJX'}
# An additional common chart carries all optical reveals and cast wheels.
# These RGB prints terminate exactly at the edge of their mesh openings.
TRIM='sign:paint_fleet_trim'
RECT.update({f'glass{i}':(4+i*82,10,73+i*82,119) for i in range(5)})
RECT.update(rim=(416,6,535,125),front=(548,6,667,125))
# The outer gutter of the existing trim page can hold the two running
# fan faces. They share the existing draw and do not add a texture page.
RECT.update(rotor=(675,8,720,53),rotorWide=(675,77,720,122))
# Mixed acrylic/urethane enamel, with a separate satin lip on the engine.
# white, company colours, nacelle colour, wingtip colour
WHITE='D9DEE0'
COLORS={
    'WE': ('134799','113C89','134799','123D88'),
    'TW': ('C92632','258D54','D8DDDE','C92632'),
    'UO': ('3B205E','48B9D1','3B205E','48B9D1'),
    'BX': ('192B68','ACC934','DADFE0','ABC92C'),
    'VJ': ('CD2121','F4C929','D51F24','CC1E1F'),
    'TR': ('F4C20B','262323','D9DEE0','F4C20B'),
    'CI': ('243974','E87694','D5D9DC','A5BCCF'),
    'HX': ('B11321','F5A129','D4D7D9','B11321'),
    'PR': ('192953','C6192B','D9DEE0','CE2731'),
    'JX': ('A98A5E','393439','373337','463D3D'),
    'GK': ('EC531E','191F28','BFC5C8','E85727'),
    'MU': ('234C99','C62C3B','D6DADE','D9DEE0'),
    'SC': ('1A4173','DA8C35','D9DEE0','192E4D'),
    'LJ': ('BCD62B','641F45','BCD62B','BCD62B'),
    'ZH': ('B5182B','DEA03D','D9DEE0','CA1028'),
    'HO': ('881635','DEB27F','90183A','881635'),
    'ZE': ('CB2035','253F65','CF2435','CB2035'),
    'JL': ('C51D2C','1D2026','D3D9D7','CBCED0'),
    'CX': ('00565B','B9CDCA','C9D8DA','00565B'),
    'VN': ('075878','D9AC52','075878','075878'),
}
# The two 737s of T'way need separate registrations. Keep titles upright
# on both sides without duplicating all the art. LJ251 has no visible reg:
# its real airframe appears parked on the apron in the same simulation.
def _key(row):
    code=row[0][:2]
    return row[0] if code=='TW' else code


def paint_rows():
    return {_key(row):row for row in (*_TRAFFIC,*_PARKED.values())}


def tile_size(code):
    if code in ('PR','TW','BX'):return RECT['tipR'][2]+1,TILE[1]
    if code in TITLE_R-SIDE_R:return TILE[0],RECT['titleBelow'][3]+1
    if code in ('MU','SC','ZH'):return RECT['type_mark'][2]+1,TILE[1]
    if code in TITLE_R or code in SIDE_R:return RECT['sideR'][2]+1,TILE[1]
    if code=='JX':return RECT['carbon'][2]+1,TILE[1]
    if code=='CX':return RECT['anniversary'][2]+1,TILE[1]
    if code in ('JL','VN','ZE'):return RECT['emblem'][2]+1,TILE[1]
    if code=='LJ':return RECT['engineR'][2]+1,TILE[1]
    return TILE


def _window_height(t):
    if t is _TYPES['B773']:return t.axis+.477
    if t.length==_TYPES['A320'].length:return t.sill+.78
    return t.sill+(1.035 if t.wide else .99)


# Side elevations in fractions of length, measured from the nose. Vertical
# coordinates follow the local crown and keel. Keep this data independent
# of PIL so Blender and the pure-Python mesh tests use the same cuts.
_TITLES={
    'WE':(.121,.192,.311,.576),'TW':(.130,.091,.328,.940),'BX':(.143,.365,.310,.577),
    'HO':(.164,.106,.498,.275),'ZE':(.139,.047,.362,.318),'LJ':(.178,.097,.390,.317),
    'CX':(.110,.120,.384,.338),
    'JL':(.155,.136,.449,.319),'VN':(.169,.115,.375,.306),
    'MU':(.274,.132,.428,.311),'SC':(.283,.108,.654,.301),
    'ZH':(.151,.102,.448,.307),'CI':(.277,.192,.451,.344),
    'HX':(.196,.026,.613,.250),'UO':(.146,.146,.397,.548),
    'JX':(.218,.143,.432,.485),'TR':(.053,.148,.312,.835),
    'GK':(.164,.068,.413,.693),'PR':(.144,.055,.293,.259),
    'VJ':(.542,.071,.746,.542),
}
_SIDE={
    'CI':(.0801,.252,.0871,.331),
    'ZE':(.689,.17,.782,.307),
    'JL':(.450,.164,.471,.292),'VN':(.120,.102,.166,.314),
    'MU':(.055,.128,.219,.431),'SC':(.076,.122,.276,.618),
    'ZH':(.074,.192,.102,.382),'TR':(.773,.0,.962,.992),
    'GK':(.746,0.,.960,.992),'VJ':(.717,.562,.814,.862),
}
_REG={
    'HO':(.694,.193,.741,.284),
    'WE':(.697,.134,.729,.205),'TW':(.728,.505,.770,.599),
    'BX':(.867,.652,.910,.753),
    'JL':(.862,.307,.896,.438),'VN':(.811,.268,.847,.355),
    'HX':(.623,.153,.661,.227),'JX':(.768,.220,.800,.285),
    'ZE':(.864,.172,.911,.285),
    'CX':(.788,.557,.812,.627),
    'TR':(.710,.514,.757,.602),'GK':(.682,.113,.736,.214),
    'VJ':(.748,.092,.791,.171),'PR':(.708,.476,.759,.571),
}
_TYPE_MARK={
    'GK':(.705,.466,.744,.519),'VJ':(.839,.08,.866,.137),
    'TR':(.638,.476,.690,.558),
    'JL':(.862,.704,.895,.906),'VN':(.732,.485,.809,.667),
    'MU':(.887,.357,.936,.455),'SC':(.703,.488,.786,.576),
    'ZH':(.862,.654,.916,.752),
}


def legends(row):
    """Shell coordinates (nose to aft, crown to keel) of applied titles."""
    a=_type(row)
    carrier=row[0][:2]
    # Most registrations sit above the window belt. The exceptions are
    # specified per airframe, including the nose-to-tail colour breaks.
    rear={'A320':.664,'A321':.715,'A21N':.723,'B738':.657,
          'B38M':.657,'A35K':.779}.get(row[1],.724)
    rear={'MU':.739,'SC':.736,'ZH':.706}.get(carrier,rear)
    reg_h=.38 if a.wide else .302
    reg_w=len(row[2])*.817*reg_h
    low=.5-(_window_height(a)+(.341 if a.wide else .281)-a.axis)/a.height
    markings={'title':_TITLES[carrier],
              'reg':_REG.get(carrier,(rear,low-reg_h/a.height,rear+reg_w/a.length,low))}
    if carrier in _SIDE:
        markings['side' if carrier in SIDE_R else 'emblem']=_SIDE[carrier]
    if carrier in _TYPE_MARK:
        markings['type_mark']=_TYPE_MARK[carrier]
    if carrier=='PR':markings['flag']=(.852,.233,.881,.46)
    if carrier=='VJ':markings['flag']=(.072,.374,.096,.612)
    if carrier=='CX':
        markings['emblem']=(.052,.279,.084,.715)
        markings['anniversary']=(.741,.184,.811,.353)
    if carrier=='JX':
        markings['carbon']=(.618,.109,.760,.672)
    if carrier=='WE':
        markings['aft']=(.653,.463,.717,.519)
    return markings


def chart_names(code,key):
    """Return port and starboard chart names, or a single shared title."""
    if key=='forwardReg':return ('reg',)
    if key=='flag':return ('tipR' if code=='PR' else 'flagVJ',)
    if code=='CI' and key=='emblem':return ('alliance',)
    if code=='TR' and key=='title':return key,'titleTR'
    if code in ('UO','JX') and key=='title':return (key+code,)
    if code in ('TR','VJ','GK') and key=='type_mark':return ('series',)
    if code=='ZE' and key=='emblem':return ('flag',)
    if code in ('JL','VN') and key in ('type_mark','emblem'):
        return ('dream','dreamR') if key=='type_mark' else ('flag',)
    if key=='title' and code in TITLE_R-SIDE_R:
        return key,'titleBelow'
    if ((key=='title' and code in TITLE_R) or (key=='side' and code in SIDE_R)
        or key=='anniversary'):
        return key,key+'R'
    return (key,)


def _tile(rect,u,v,size=TRIM_SIZE):
    left,top,right,bottom=RECT[rect]
    return ((left+(right-left)*u)/(size[0]-1),1.-(top+(bottom-top)*v)/(size[1]-1))


def _grid(rows,mat,*,closed=False,flip=False,smooth=True,uv=None,pole=False):
    """A loft with welded normals, independent UV seams and optional returns."""
    n=len(rows[0])
    m=n if closed else n-1
    faces=[]
    materials=[]
    src=kit.cur
    off=len(src.f)
    for i in range(len(rows)-1):
        for j in range(m):
            a=i*n+j
            b=i*n+(j+1)%n
            if pole and i==0:
                # One vertex, shared normal and continuous paint at the
                # radome tip. A separately capped nose left a coloured dot.
                face=(0,b+1,a+1)
            elif pole:
                face=(a-n+1,b-n+1,b+1,a+1)
            else:
                face=(a,b,b+n,a+n)
            if uv:
                chart=uv(i,j)
                if chart is not None:
                    if pole and i==0:chart=[chart[0],chart[2],chart[3]]
                    src.uv[off+len(faces)]=chart[::-1] if flip else chart
            faces.append(face[::-1] if flip else face)
            materials.append(mat(i,j) if callable(mat) else mat)
    if pole:
        assert closed and all(p==rows[0][0] for p in rows[0])
        rows=[[rows[0][0]],*rows[1:]]
    src.add([p for row in rows for p in row],faces,materials[0],len(faces) if smooth else 0)
    src.m[-len(faces):]=materials


def _seal(ring,mat,flip=False):
    kit.cur.add(ring,[tuple(range(len(ring)))[::-1 if flip else 1]],mat)


def _printed(ring,key,uv,flip=False):
    kit.cur.uv[len(kit.cur.f)]=uv[::-1] if flip else uv
    _seal(ring,key,flip)


def _reducer(ring,core,mat,flip):
    """Join a full round cowl to a half-density, recessed exhaust."""
    n=len(ring)
    assert n==2*len(core)
    faces=[]
    for j in range(0,n,2):
        a=n+j//2
        b=n+((j+2)%n)//2
        for f in ((j,j+1,a),(j+1,b,a),(j+1,(j+2)%n,b)):
            faces.append(f[::-1] if flip else f)
    kit.cur.add(ring+core,faces,mat,len(faces))


# Sampled meridians. The forward loft uses a true radome and a second
# knuckle at the visor. Aft-waterline rise controls the rotation clearance.
_NOSE={
    # Closer spacing at the apex of the A320-family radome. Its lower
    # profile is tangent to the cylinder, with a separate windshield break
    # above. A superelliptic plan avoids a crease under long reflections.
    'A32':((0.,-.316,0.,0.),(.0055,-.3176,.1125,.0836),(.019,-.3176,.2082,.1606),
           (.044,-.3177,.3142,.2447),(.078,-.3193,.4136,.3203),(.12,-.3176,.5057,.3916),
           (.174,-.3161,.5975,.4601),(.223,-.313,.6646,.51),(.266,-.3012,.7145,.5552),
           (.313,-.2718,.7615,.6148),(.385,-.2022,.8214,.7202),(.486,-.1242,.886,.8332),
           (.607,-.0661,.9404,.9161),(.747,-.0278,.9789,.9678),(.881,-.0068,.9963,.9928),
           (1.,0.,1.,1.)),
    # Separate plan and profile radii. The 737 radome is much slimmer
    # in plan than a scaled Airbus nose. The upper crown only becomes
    # cylindrical well aft of the first door (Boeing 737 MAX ACAP, 2-10).
    'B73':((0.,-.219,0.,0.),(.031,-.202,.141,.153),(.105,-.207,.255,.279),
           (.202,-.208,.376,.38),(.309,-.201,.467,.475),(.392,-.143,.528,.611),
           (.484,-.117,.615,.709),(.61,-.084,.703,.792),(.761,-.054,.801,.872),
           (.942,-.027,.874,.942),(1.129,-.012,.939,.976),(1.34,-.003,.982,.992),
           (1.587,0.,1.,1.)),
    'A33':((0.,-.316,0.,0.),(.033,-.316,.219,.183),(.092,-.305,.369,.316),
           (.185,-.29,.541,.46),(.254,-.281,.632,.521),(.339,-.231,.723,.609),
           (.449,-.14,.809,.737),(.57,-.079,.882,.856),(.726,-.029,.947,.944),
           (.934,-.004,.989,.989),(1.153,0.,1.,1.)),
    # 777-300: rounded radome below the visor, almost straight lower
    # chine. The upper cylinder is reached just aft of the first door.
    'B77':((0.,-.203,0.,0.),(.021,-.206,.163,.119),(.063,-.212,.279,.215),
           (.136,-.22,.403,.314),(.198,-.221,.478,.391),(.282,-.187,.570,.504),
           (.425,-.127,.709,.681),(.643,-.069,.846,.816),(.88,-.034,.928,.911),
           (1.16,-.009,.982,.977),(1.46,0.,1.,1.)),
    'A35':((0.,-.219,0.,0.),(.012,-.213,.134,.113),(.038,-.211,.241,.198),
           (.073,-.204,.316,.275),(.109,-.197,.382,.339),(.207,-.178,.518,.471),
           (.308,-.151,.638,.574),(.417,-.094,.75,.714),(.528,-.049,.839,.844),
           (.645,-.019,.913,.924),(.77,-.005,.97,.978),(.87,-.001,.994,.994),
           (1.,0.,1.,1.)),
    # 787: the continuous crown meets a full, low-set radome. Keep a
    # rounded apex in both planes, including when seen along the runway.
    'B78':((0.,-.29,0.,0.),(.018,-.283,.173,.123),(.061,-.266,.302,.234),
           (.131,-.235,.433,.355),(.238,-.18,.574,.494),(.361,-.134,.707,.639),
           (.504,-.083,.819,.773),(.677,-.041,.91,.885),(.867,-.015,.971,.957),
           (1.04,-.003,.994,.991),(1.21,0.,1.,1.)),
}
_AFT=((.0,.0,1.,1.),(.112,.019,.982,.979),(.258,.067,.928,.927),
      (.457,.164,.797,.819),(.628,.272,.628,.69),(.791,.397,.425,.491),
      (.911,.487,.232,.286),(1.,.542,.077,.095))


@lru_cache(maxsize=None)
def _loft(profile,density,front):
    """Shape-preserving cubic meridians, sampled more densely by the tip.

    The radial derivative of an ellipsoid diverges at its pole. Fitting
    the radii against sqrt(distance) keeps a round end rather than a cone.
    Interpolating upper and lower waterlines separately also preserves
    the 737 cockpit break without introducing waves under the radome.
    """
    x=[sqrt(q) if front else q for q,*_ in profile]
    def fit(values):
        slopes=[(v-u)/(b-a) for u,v,a,b in zip(values,values[1:],x,x[1:])]
        d=[slopes[0] if front else 0.]
        for i,(left,right) in enumerate(zip(slopes,slopes[1:])):
            w1=2*x[i+2]-x[i+1]-x[i]
            w2=x[i+2]+x[i+1]-2*x[i]
            d.append((w1+w2)/(w1/left+w2/right) if left*right>0 else 0.)
        d.append(0. if front else slopes[-1])
        def value(i,u):
            h=x[i+1]-x[i]
            v=1.-u
            return ((1.+2*u)*v*v*values[i]+(1.+2*v)*u*u*values[i+1]
                    +h*u*v*(v*d[i]-u*d[i+1]))
        return value
    upper=fit([z+h for _,z,r,h in profile])
    lower=fit([z-h for _,z,r,h in profile])
    half=fit([r for _,z,r,h in profile])
    rings=[]
    for i,(a,b) in enumerate(zip(x,x[1:])):
        n=max(1,ceil((b-a)*density))
        rings.append(profile[i])
        for j in range(1,n):
            u=j/n
            q=a+u*(b-a)
            top,bot=upper(i,u),lower(i,u)
            rings.append((q*q if front else q,(top+bot)*.5,half(i,u),(top-bot)*.5))
    rings.append(profile[-1])
    return tuple(rings)


class _Airplane:
    def __init__(self,row,origin,dynamic=False):
        self.row=row
        self.flight,self.model,self.registration,_=row
        self.code=self.flight[:2]
        self.t=_type(row)
        self.origin=origin
        self.dynamic=dynamic
        self.texture='sign:paint_fleet_'+_key(row)
        self.size=tile_size(self.code)
        self.colors=COLORS[self.code]
        self.livery=legends(row)
        if self.flight=='LJ251':self.livery.pop('reg')
        # On these A350s the same black registration is repeated by door
        # 1. Both positions have the same unbroken white lacquer.
        if self.code=='CI':self.livery['forwardReg']=(.109,.274,.134,.336)
        if self.code=='JX':self.livery['forwardReg']=(.0995,.466,.124,.529)
        t=self.t
        self.r=t.width/2
        self.h=t.height/2
        self.a350=self.model.startswith('A35')
        self.dream=self.model.startswith('B78')
        self.ng=self.model.startswith('B73') or self.model=='B38M'
        family='B73' if self.ng else 'A32' if self.model=='A21N' else self.model[:3]
        self.profile=_loft(_NOSE[family],40 if dynamic or self.dream else 30,True)
        self.afterbody=_loft(_AFT,18 if dynamic else 9,False)
        self.nose=t.entry+.02 if family!='B73' else t.entry+.34
        self.end=t.length-(.35 if self.ng else .73 if self.dream else .44)
        self.tail=self.end-(13.8 if self.ng else 12.31 if not t.wide else
                            18.76 if self.dream else 19.68)
        self.tail=max(self.tail,t.main+4.)
        self.win=_window_height(t)

    def p(self,u,v,w):
        x,y,z=self.origin
        return x+u,y+v,z+w

    def shape(self,y):
        if y<self.nose*self.profile[-1][0]:
            meridian=self.profile
            d=y/self.nose
        elif y<=self.tail:
            return self.t.axis,self.r,self.h
        else:
            meridian=self.afterbody
            d=(y-self.tail)/(self.end-self.tail)
        for a,b in zip(meridian,meridian[1:]):
            if d<=b[0]+1.e-7:
                v=max(0.,min(1.,(d-a[0])/(b[0]-a[0])))
                z,r,h=[a[k]+v*(b[k]-a[k]) for k in (1,2,3)]
                return self.t.axis+z*self.h,r*self.r,h*self.h
        raise ValueError((self.model,d))

    def at(self,s,y,z,proud=0.):
        """Point on the fuselage at an actual height, independent of taper."""
        center,rx,rz=self.shape(y)
        k=(z-center)/rz
        if abs(k)>1.000001:
            raise ValueError((self.model,'outside fuselage',y,z,center,rx,rz))
        # Fit the insert to the rendered chord, not an ideal ellipse a
        # few centimetres outside it. That distinction is visible through
        # a long lens looking down the row of windows.
        i=min(len(self._levels)-1,max(1,bisect_left(self._levels,k)))
        u=(k-self._levels[i-1])/(self._levels[i]-self._levels[i-1])
        x=self._widths[i-1]+u*(self._widths[i]-self._widths[i-1])
        return self.p(s*(rx*x+proud),y,z)

    def waterline(self,y):
        """Map local shell V to the undistorted paint height over the nose."""
        if y>=self.nose:return 0.,1.
        z,_,h=self.shape(y)
        mix=min(1.,(1.-y/self.nose)*3.)
        correction=mix*(1.-h/self.h)
        return mix*(self.t.axis-z)/self.t.height+.5*correction,1.-correction

    def hull(self):
        t=self.t
        L=t.length
        # The two sides share vertices and the wrap seam at crown and keel.
        # Label charts use their own UVs on the native loft, never a floating decal.
        lines={u*self.nose for u,*_ in self.profile}
        lines.update(self.tail+u*(self.end-self.tail) for u,*_ in self.afterbody)
        edges={0.,pi}
        for l,u,r,b in self.livery.values():
            lines.update((l*L,r*L))
            edges.update((acos(1.-2*u),acos(1.-2*b)))
        # Retain the complete radome, tail cone and visor in the tower lens.
        # A sparse loft looked angular even from across the runway.
        yy=sorted(lines)
        # Subdivide *between* paint boundaries. Adding every boundary to a
        # uniform cylinder produced thin strips and unnecessary triangles.
        fixed=sorted(edges)
        theta=[]
        for a,b in zip(fixed,fixed[1:]):
            intervals=ceil((b-a)/(.084 if self.dynamic or self.dream else .115))
            theta.extend(a+(b-a)*i/intervals for i in range(intervals))
        theta.append(pi)
        self._levels=[cos(a) for a in reversed(theta)]
        self._widths=[sin(a) for a in reversed(theta)]
        half=len(theta)-1
        theta+=list(2*pi-v for v in reversed(theta[1:-1]))
        rows=[]
        charts=[]
        dye=[]
        for y in yy:
            z,w,h=self.shape(y)
            rows.append([self.p(w*sin(a),y,z+h*cos(a)) for a in theta])
            charts.append([(y/L,.5-.5*cos(a)) for a in theta])
            # Keep the cheatlines on their proper waterline over the nose.
            # Simply stretching a belly pattern to the radome pinched all
            # the stripes into a multicoloured point at the tip.
            bottom,gain=self.waterline(y)
            dye.append([(u,bottom+v*gain) for u,v in charts[-1]])
        def uv(i,j):
            k=(j+1)%len(theta)
            p,q,r,z=charts[i][j],charts[i][k],charts[i+1][k],charts[i+1][j]
            y=(p[0]+z[0])*.5
            h=(p[1]+q[1])*.5
            for key,(left,top,right,bot) in self.livery.items():
                if left<y<right and top<h<bot:
                    choices=chart_names(self.code,key)
                    use_left=(j<half or len(choices)==2 or key=='flag'
                              or (key=='emblem' and self.code not in ('ZE','CI')))
                    chart=choices[0 if j<half else -1]
                    def mapuv(u,v):
                        a=(u-left)/(right-left)
                        return _tile(chart,a if use_left else 1.-a,(v-top)/(bot-top),self.size)
                    return [mapuv(*c) for c in (p,q,r,z)]
            return [_tile('skin',*dye[a][b],self.size)
                    for a,b in ((i,j),(i,k),(i+1,k),(i+1,j))]
        _grid(rows,self.texture,closed=True,uv=uv,pole=True)
        _seal(rows[-1],'344249')
        # Recessed APU outlet on the upward-tapered tail.
        cz,w,h=self.shape(self.end)
        q=min(w,h)
        lip=[[self.p(r*q*sin(j*pi/6),self.end+u,cz+r*q*cos(j*pi/6))
              for j in range(12)] for u,r in ((0.,.94),(.021,.71))]
        _grid(lip,'metal:889297',closed=True)
        _seal(lip[1],'202B31')


    def skin(self,s,y,angle,gap=0):
        z,rx,rz=self.shape(y)
        return self.p(s*(rx+gap)*sin(angle),y,z+(rz+gap)*cos(angle))

    def cockpit(self):
        # Each corner is parametrized on the actual, doubly curved nose,
        # progressing lower centre -> lower side -> upper centre -> upper side.
        if self.dream:
            spans=(((.228,.023),(.377,.86),(.381,.021),(.497,.665)),
                   ((.399,.892),(.665,1.227),(.514,.694),(.668,.959)))
        elif self.a350:
            spans=(((.255,.029),(.402,.868),(.412,.022),(.527,.713)),
                   ((.416,.899),(.602,1.135),(.543,.75),(.654,.902)),
                   ((.621,1.149),(.754,1.216),(.67,.927),(.748,.962)))
        elif self.ng:
            spans=(((.307,.026),(.396,.813),(.389,.021),(.456,.611)),
                   ((.409,.853),(.505,1.08),(.47,.668),(.536,.763)),
                   ((.521,1.099),(.647,1.088),(.55,.794),(.647,.873)))
        elif self.model=='B773':
            spans=(((.284,.023),(.38,.858),(.42,.021),(.481,.638)),
                   ((.398,.89),(.538,1.117),(.5,.694),(.587,.875)),
                   ((.554,1.144),(.687,1.231),(.608,.899),(.724,.973)))
        elif self.model.startswith('A33'):
            spans=(((.277,.027),(.389,.916),(.418,.022),(.522,.732)),
                   ((.405,.954),(.604,1.183),(.539,.768),(.646,.926)),
                   ((.621,1.206),(.762,1.242),(.668,.955),(.782,.994)))
        else:
            spans=(((.248,.028),(.393,.979),(.383,.024),(.49,.783)),
                   ((.406,1.016),(.579,1.264),(.503,.811),(.617,.971)),
                   ((.599,1.292),(.713,1.331),(.637,.994),(.729,1.032)))
        for s in (-1,1):
            if self.a350:
                # A single continuous mask across all three windows.
                # Coordinates are the lower and upper meridian points
                # at each station, from the centreline to the swept tip.
                outline=((.23,0.,.438,0.),(.232,.15,.441,.129),(.252,.32,.456,.265),
                         (.286,.484,.476,.398),(.333,.67,.505,.539),(.388,.856,.55,.675),
                         (.435,.952,.583,.736),(.503,1.066,.618,.793),(.59,1.162,.658,.853),
                         (.681,1.224,.708,.895),(.755,1.256,.758,.923),(.79,1.253,.79,.963),
                         (.81,1.219,.81,1.027),(.821,1.159,.821,1.102))
                def band(v):
                    return [self.skin(s,self.nose*(a+v*(c-a)),b+v*(d-b),.034)
                            for a,b,c,d in outline]
                _grid([band(v) for v in (0,.26,.51,.754,1)],'17242C',flip=s<0)
            for k,(a,b,c,d) in enumerate(spans):
                def point(u,v,gap=.043):
                    y,theta=((1-v)*((1-u)*a[i]+u*b[i])+v*((1-u)*c[i]+u*d[i])
                             for i in (0,1))
                    y-=u*(1-u)*(.081 if k==0 else .027)
                    return self.skin(s,y*self.nose,theta,gap)
                cols=(0,.047,.259,.5,.724,.946,1) if not k else (0,.067,.479,.916,1)
                rows=(0,.062,.4,.813,.935,1)
                if self.dream and k:
                    # A 787 has one long side pane. Sample the lower curve
                    # across the brow instead of cutting through its loft.
                    cols=(0,.067,.295,.528,.748,.916,1)
                def glass(i,j):
                    if i in (0,len(rows)-2) or j in (0,len(cols)-2):
                        return '111F27'
                    return ('162935','1A3341','233948','2C4351','375366')[i]
                _grid([[point(u,v,.071 if self.a350 else .046) for u in cols] for v in rows],
                      glass,flip=s<0)
                if k==0 and not self.dynamic:
                    kit.beam(point(.126,.085,.099),point(.431,.218,.11),.025,.025,'283540')
                    kit.beam(point(.265,.149,.11),point(.784,.286,.109),.029,.027,'1B2532')

    def cabins(self):
        """Door positions and cabin window pitch for each narrow/wide variant."""
        t=self.t
        lst={
            'A320':(.398,.421),'A321':(.317,.649), 'A21N':(.485,.518,.674),
            'B738':(.472,.5),  'B38M':(.472,.5),    'B788':(.267,.626),
            'B789':(.299,.646),'B773':(.241,.459,.643),'A332':(.244,.623),
            'A333':(.262,.657),'A359':(.263,.655),'A35K':(.287,.553),
        }
        rear=(self.end-(7.75 if t.wide else 5.74))
        if self.model=='A320':rear=.802*t.length
        if self.code in ('CX','PR','VJ','JX','BX'):
            rear={'CX':.832,'PR':.836,'VJ':.825,'JX':.819,'BX':.832}[self.code]*t.length
        doors=[(t.entry,False)]+[(f*t.length, self.ng or self.model=='A320'
                           or (self.model=='A21N' and f<.58)) for f in lst[self.model]]+[(rear,False)]
        return doors

    def cabin_positions(self):
        t=self.t
        doors=self.cabins()
        if self.model=='B773':
            # The four rows on B-HNU terminate well short of the exits.
            # Leave the blanked panes blank on both sides of the cabin.
            index=0
            for a,b,count,plugs in ((.125,.221,14,(12,)),(.273,.427,22,(12,17)),
                                    (.483,.621,20,(4,)),(.678,.806,18,())):
                for j in range(count):
                    if j not in plugs:yield index,t.length*(a+(b-a)*j/(count-1))
                    index+=1
            return
        pitch=.711 if t.wide else .511 if self.ng else .535
        start=t.entry+1.07
        length=doors[-1][0]-1.005-start
        count=round(length/pitch)
        for i in range(count+1):
            y=start+length*i/count
            if all(abs(y-d)>=(.49 if tiny else .742) for d,tiny in doors):
                yield i,y

    def windows(self):
        t=self.t
        # The moving proxies use the cooker's laminated-glass palette.
        glass=('182C3C','254459','1A3341','162935','233948','2C4351')
        seed=sum((i+1)*ord(c) for i,c in enumerate(self.registration))
        for s in (-1,1):
            for i,y in self.cabin_positions():
                phase=(i*i+13*i+(seed%53)*(i+1)+7*s*(i+17))%83
                shade=4 if phase<2 else 3 if phase<6 else phase%3
                tint='829199' if shade==4 else glass[phase%len(glass)]
                w=.151 if self.dream else .138 if t.wide else .132
                h=.241 if self.dream else .196 if t.wide else .181
                self.port(s,y,self.win,w,h,tint,shade)
            for y,tiny in self.cabins():
                if tiny and self.model=='A320':
                    self.port(s,y,self.win,.115,.154,'182C3C')
                else:self.port(s,y,self.win+.117,.088,.108,'182C3C')
            if not self.dynamic and self.code!='WE':
                # The small fleet number belongs to this aircraft, not to
                # the common gear mesh used by the other operators.
                self.nose_number(s)

    def nose_number(self,s):
        y,z=self.nose_panel()
        corners=((-1,-1),(1,-1),(1,1),(-1,1))
        _printed([self.p(.422*s,y+s*u*.31,z+.088*v) for u,v in corners],
                 self.texture,[_tile('aft',.5+.5*u,.5-.5*v,self.size) for u,v in corners])

    def nose_panel(self):
        y=self.t.nosegear+.167
        c,r,h=self.shape(y)
        return y,c-h*sqrt(1.-(.397/r)**2)-.128

    def port(self,s,y,z,r,h,tint,shade=0):
        # The rounded rim is part of the silhouette. The seal, shade and
        # glazing share one face so there are no coplanar frame overlays.
        profile=((-1,.359),(-.843,.778),(-.425,1),(.425,1),(.843,.778),(1,.359))
        if self.dynamic:
            # A bevel surrounds the recessed laminated pane. Keep the
            # coloured glass separate from the printed fan disks.
            def band(scale,offset):
                return [[self.at(s,y+u*r*scale,z+v*h*scale,offset)
                         for u in (-w,w)] for v,w in profile]
            def edge(rows):
                return [p[1] for p in rows]+[p[0] for p in reversed(rows)]
            outer,inner=band(1.065,.018),band(.901,.012)
            _grid([edge(outer),edge(inner)],'A9B8BA' if self.code=='VN' else '738089',
                  closed=True,flip=s<0)
            _grid(inner,tint,flip=s<0)
            return
        # Six horizontal samples keep the bevel on the curved shell.
        # Five quads cost the same ten triangles as a single 12-gon.
        rows=[[self.at(s,y+u*r,z+v*h,.009) for u in (-w,w)] for v,w in profile]
        chart=[[_tile(f'glass{shade}',.5+u*.5,.5-v*.5) for u in (-w,w)]
               for v,w in profile]
        _grid(rows,TRIM,flip=s<0,uv=lambda i,j:chart[i]+chart[i+1][::-1])

    def _seal_line(self,s,corners,width,project,ink):
        """Refine only the seal chords that dip into the curved fuselage."""
        outer,inner=[],[]
        def too_close(p,q):
            # Probe both edges of the strip against the actual loft chords.
            # A 4 mm reserve covers tapered quads split into triangles on export.
            for t in (.25,.5,.75):
                x,y,z=[a+(b-a)*t for a,b in zip(p,q)]
                hull=self.at(s,y-self.origin[1],z-self.origin[2])
                if s*(x-hull[0])<.004:return True
            return False
        def edge(a,b):
            p=project(*a,0),project(*a,width)
            q=project(*b,0),project(*b,width)
            du,dv=b[0]-a[0],b[1]-a[1]
            if max(abs(du),abs(dv))>.05 and any(too_close(i,j) for i,j in zip(p,q)):
                mid=(a[0]+du*.5,a[1]+dv*.5)
                edge(a,mid)
                edge(mid,b)
            else:
                outer.append(p[0])
                inner.append(p[1])
        for a,b in zip(corners,corners[1:]+corners[:1]):
            edge(a,b)
        _grid([outer,inner],ink,closed=True,flip=s<0)

    def doors(self):
        t=self.t
        for s in (-1,1):
            for y,tiny in self.cabins():
                # Sliding-door cut lines continue around the curved crown.
                hh=.61 if tiny else 1.016 if t.wide else .947
                hw=.31 if tiny else .538 if t.wide else .457
                z=self.win+.005 if tiny else t.sill+hh
                if tiny and self.model=='A320':
                    hh,z=.529,self.win-.149
                corners=((-1,-.79),(-.911,-.94),(-.67,-1),(.67,-1),(.911,-.94),
                         (1,-.79),(1,-.4),(1,0),(1,.394),(1,.8),(.911,.936),
                         (.67,1),(-.67,1),(-.911,.936),(-1,.8),(-1,.394),(-1,0),(-1,-.4))
                def point(u,v,inset):
                    return self.at(s,y+u*(hw-inset),z+v*(hh-inset),.017)
                if self.dynamic:
                    # A slightly wider gasket survives the tower's subpixel
                    # footprint. Dark blue fuselages use a pale seal.
                    outline='A7C3C9' if self.code=='VN' else '495D68'
                    self._seal_line(s,corners,.047,point,outline)
                else:
                    outline='DDDFDB' if self.code=='ZH' and y>t.length*.8 else '475B66'
                    self._seal_line(s,corners,.029,point,outline)
                # Recessed latch, lever and emergency opening mark.
                h=z-.098
                def plate(u0,u1,v0,v1,mat,proud=.023):
                    _grid([[self.at(s,y+u,h+v,proud) for u in (u0,u1)] for v in (v0,v1)],
                          mat,flip=s<0,smooth=False)
                plate(-.238,.021,-.058,.018,'788890')
                if self.dynamic:
                    plate(.132,.224,.086,.223,'9E443D')
                    continue
                plate(-.221,-.011,-.041,-.005,'B0BDC2',.029)
                plate(.152,.219,.113,.221,'A54139')
                plate(.141,.228,.063,.085,'805449')
                if not tiny:
                    plate(-hw+.024,hw-.024,-hh+.024,-hh+.083,'metal:919DA1')
                    plate(-.22,-.056,hh-.207,hh-.157,'A04C41')
                    for v in (-.61,.607):
                        plate(-hw-.015,-hw+.076,v,v+.066,'71808B',.022)

    def detail(self):
        t=self.t
        self.doors()
        for s in (0,1,-1):self.gear(s,detail=True)
        for s in (-1,1):
            # Pair of probes clear of the chine and an equipment hatch.
            kit.beam(self.skin(s,.52*self.nose,1.61,.012),self.skin(s,.435*self.nose,1.71,.194),
                     .031,.037,'metal:8E969A')
            kit.beam(self.skin(s,.438*self.nose,1.71,.186),self.skin(s,.391*self.nose,1.73,.24),
                     .026,.032,'metal:BFC8CA')
            self.fan(s)
            self.wing_hardware(s)
            self.cowl_hardware(s)
            # Recessed static ports behind the radome, just below the visor.
            k=.593 if self.ng else .538
            for u in (k,k+.062):
                _grid([[self.skin(s,(u+q)*self.nose,a,.016) for a in (1.468,1.562)]
                       for q in (-.012,.012)],'metal:9FA9AD',flip=s<0)
                p=self.skin(s,u*self.nose,1.515,.021)
                kit.tube(p,kit.add(p,(.016*s,0,0)),.021,'303C46',6)
        # Thin radome joint follows the same waterline as the aircraft.
        n=36
        y=self.nose*(.307 if self.ng else .185 if not t.wide else .218)
        _grid([[self.skin(1,dy,i*2*pi/n,.01) for i in range(n)] for dy in (y,y+.018)],
              '879497',closed=True)
        # A few fine diverter strips run over the forward radome, changing
        # curvature with the nose. Keep them off the windshield.
        yy=[self.nose*f for f,*_ in self.profile if .025<f<y/self.nose]+[y]
        for a in (.633,-.633,1.623,-1.623,2.497,-2.497):
            _grid([[self.skin(1,dy,angle,.012) for angle in (a,a+.017)] for dy in yy],
                  'AAB2B6')
        self.fittings()

    def fittings(self):
        """Antennae, beacon housing, fairing and lower hold doors."""
        t=self.t
        for f in (.233,.618):
            y=f*t.length
            z,r,h=self.shape(y)
            panel=[self.p(u,y+a,z+h+b) for u,a,b in
                   ((0,0,-.052),(0,.721,-.052),(0,.536,.322),(0,.379,.322))]
            kit.quad(*panel,'B4C0BF')
        y=t.main-1.047
        z=self.t.axis+self.h
        kit.tube(self.p(0,y,z-.011),self.p(0,y,z+.095),.092,'A53230',8)
        if self.a350 or self.dream:
            # Low-profile satellite antenna fairing above the cabin.
            cy=t.length*(.399 if self.a350 else .34)
            rings=[]
            for scale,height in ((1.,-.078),(.921,.13),(.73,.208)):
                rings.append([self.p(.566*scale*cos(j*pi/6),cy+1.18*scale*sin(j*pi/6),
                                     t.axis+self.h+height) for j in range(12)])
            _grid(rings,'CED5D6',closed=True)
            _seal(rings[-1],'CED5D6')
        # Non-opening lower hold doors on the starboard side.
        for y in (self.t.entry+(3.95 if t.wide else 2.13),self.t.main+(9.44 if t.wide else 4.93)):
            w=1.41 if t.wide else .94
            ring=((-1,-1),(1,-1),(1,-.67),(1,-.33),(1,0),(1,.33),(1,.67),(1,1),
                  (-1,1),(-1,.67),(-1,.33),(-1,0),(-1,-.33),(-1,-.67))
            def point(u,v,h):
                return self.skin(-1,y+u*(w-h),2.145-v*(.303-h/self.h),.016)
            self._seal_line(-1,ring,.043 if self.dynamic else .031,point,
                            '93ADB1' if self.code=='VN' else '657680')

    def trailing_edge(self,x,y0,y1,h,d,u,v):
        """Chord-plane coordinates following the fixed flap setting of a pass.

        The inboard and outboard flaps translate aft on their tracks and
        rotate behind the rear spar. Leave the high-speed aileron and tip
        at neutral. The landing templates carry more flap than departures.
        """
        chord=y1-y0
        y,z=y0+chord*u,h+d*v
        if self.dynamic and u>.785:
            radius=2*x/self.t.span
            root=max(0.,min(1.,(radius-.05)/.093))
            tip=max(0.,min(1.,(.844-radius)/.158))
            deploy=root*tip*chord*(u-.785)/.215
            arrival=self.flight in ('LJ251','JL894','VN334')
            y+=deploy*(.058 if arrival else .035)
            z-=deploy*(.097 if arrival else .052)
        return y,z

    def flap_tracks(self,s,st):
        """Tapered flap-track fairings and a visible hinge at each track."""
        size=1.42 if self.t.wide else 1.
        locations=(.239,.371,.516,.667) if self.t.wide else (.278,.464,.649)
        for fraction in locations:
            x=fraction*self.t.span*.5
            a,b=next((a,b) for a,b in zip(st,st[1:]) if a[0]<=x<=b[0])
            t=(x-a[0])/(b[0]-a[0])
            def pos(u,v):
                p=self.trailing_edge(*a,u,v)
                q=self.trailing_edge(*b,u,v)
                return tuple(j+(k-j)*t for j,k in zip(p,q))
            lead,z=pos(.695,-.184)
            tail,h=pos(1.,-.025)
            rings=[]
            for y,c,r in ((lead,z,.047),(tail-.31*size,h-.077*size,.152),
                          (tail+.682*size,h-.116*size,.043)):
                rings.append([self.p(s*x+r*size*u,y,c+r*size*v)
                              for u,v in ((-.88,.41),(-.41,-.91),(.41,-.91),(.88,.41),(0,.79))])
            _grid(rings,lambda i,j:'87939A' if i==0 else 'A0A9AD',closed=True,flip=True)
            _seal(rings[0],'727D83')
            _seal(rings[-1],'657077',True)
            # Split only the moving surface, beginning at the flap hinge.
            u,v=pos(.785,.193)
            p,q=pos(.994,.035)
            kit.beam(self.p(s*x,u,v+.014),self.p(s*x,p,q+.014),.049,.023,'61707B')

    def wing_hardware(self,s):
        """Panel joints on the cambered upper surface."""
        st=self.wing_stations()
        def pt(q,a,b):
            x,y0,y1,h,d=q
            y,z=self.trailing_edge(*q,a,b)
            return self.p(s*x,y,z+.012)
        # Slat boundary and service-walk limit. Follow the curved leading
        # edge out to the last straight panel, leaving the winglet clean.
        ribs=[v for v in st[1:] if v[0]<=self.t.span*.463]
        _grid([[pt(q,a,b) for a,b in ((.168,.479),(.174,.485))]
               for q in ribs],'71818B',flip=s>0)
        for j,q in enumerate(ribs):
            if not j:continue
            t0=(q[0]-ribs[j-1][0])
            width=.047 if self.dynamic else .021
            r0=tuple(v+(w-v)*(width/t0) for v,w in zip(q,ribs[j-1]))
            cut=((.052,.322),(.173,.484),(.43,.5),(.785,.193),(.994,.035))
            _grid([[pt(r,a,b) for a,b in cut] for r in (r0,q)],
                  '75848C',flip=s>0)
            # Narrow spoiler line splitting the broad upper cover.
            _grid([[pt(r,a,b) for a,b in ((.645,.314),(.651,.309))]
                   for r in (ribs[j-1],q)],'7B898F',flip=s>0)
        q=st[1]
        r=st[2]
        # Integral landing lamp in the fixed leading edge near the root.
        def light(a,b):
            z=tuple(v+(w-v)*a for v,w in zip(q,r))
            return self.p(s*z[0],z[1]-.017,z[3]+z[4]*b)
        lens='light:FFFAE8' if self.dynamic else 'metal:D1D8D6'
        _grid([[light(a,b) for a in (.221,.235,.301,.315)]
               for b in (-.122,-.085,.091,.125)],
              lambda i,j:lens if i==j==1 else '45535C',flip=s<0)

    def cowl_hardware(self,s):
        """Strake, fasteners, inspection hatches and exhaust collector."""
        _,point=self._duct(s)
        # Inboard vortex generator. Metal at the root, painted aerofoil
        # farther out. The leading point tapers back into the cowling.
        pad=((.148,1.004),(.383,1.018),(.408,1.158),(.323,1.17))
        _grid([[point(v,a,r) for v,r in pad] for a in (-1.118,-1.088)],
              '9EAAB3',closed=True)
        for a in (-1.118,-1.088):
            _seal([point(v,a,r) for v,r in pad],'ADB5B8',s*(a+1.1)>0)
        # Fasteners are on the lower service side; leave the painted
        # engine badges unobscured.
        for side in (-1,1):
            for q in (.366,.477,.576):
                _grid([[point(u,side*a,1.026-(u-.288)*.115) for a in (2.167,2.235)]
                        for u in (q,q+.031)],'metal:798588',flip=side*s<0)
            _grid([[point(u,side*a,1.024-(u-.288)*.115) for a in (.817,.953)]
                   for u in (.378,.449)],'74828A',flip=side*s<0)
            _grid([[point(u,side*a,1.026-(u-.288)*.115) for a in (.837,.933)]
                   for u in (.384,.442)],'A7B1B7',flip=side*s<0)
        if self.model not in ('A332','A333') and self.code not in ('PR','GK'):
            # Staggered dark inner ring inside the annular bypass nozzle.
            _grid([[point(q,k*pi/12,r) for k in range(24)] for q,r in
                   ((.802,.517),(.841,.504))],'metal:525D61',closed=True,flip=s<0)


    def wing_stations(self):
        """(semi-span, leading y, trailing y, chord plane, thickness).

        Main-gear-relative chord stations preserve the fixed wing boxes
        when inserting longitudinal fuselage plugs on stretched variants.
        """
        t=self.t
        m=t.main
        h=t.axis
        r=t.span*.5
        tip=t.tip
        if self.ng:
            stations=[(.81,m-6.36,m+1.37,h-.88,1.04),
                      (2.26,m-5.09,m+1.54,h-.838,.88),
                      (5.71,m-2.82,m+1.82,h-.461,.593),
                      (11.86,m+.69,m+3.81,h+.23,.282),
                      (16.38,m+3.08,m+5.09,h+.715,.15),
                      (r-.768,m+3.63,m+5.39,h+.838,.102)]
            if tip=='split':
                stations.extend(((r-.425,m+3.933,m+5.43,h+1.232,.089),
                                 (r,m+5.057,m+5.65,h+2.88,.054)))
            else:
                stations.extend(((r-.362,m+3.886,m+5.452,h+1.156,.091),
                                 (r-.204,m+4.174,m+5.462,h+1.641,.074),
                                 (r,m+5.03,m+5.30,h+3.119,.042)))
        elif not t.wide:
            stations=[(.93,m-6.92,m+2.7,h-1.08,1.123),
                      (2.405,m-5.64,m+2.64,h-.98,.964),
                      (5.96,m-3.46,m+2.68,h-.688,.724),
                      (10.317,m-.926,m+3.511,h-.157,.384),
                      (15.801,m+2.03,m+4.52,h+.324,.145)]
            if tip=='shark':
                stations.extend(((r-1.04,m+2.597,m+4.729,h+.518,.128),
                                 (r-.534,m+3.031,m+4.869,h+.931,.094),
                                 (r-.264,m+3.413,m+4.98,h+1.43,.074),
                                 (r,m+4.971,m+5.58,h+2.6,.052)))
            else:
                stations.append((r,m+2.78,m+4.95,h+.438,.115))
        elif self.dream:
            stations=[(1.43,m-11.669,m+2.277,h-1.48,1.855),
                      (3.46,m-9.19,m+2.313,h-1.042,1.626),
                      (9.94,m-4.671,m+2.604,h-.094,.955),
                      (13.29,m-2.486,m+3.495,h+.318,.664),
                      (19.71,m+2.077,m+6.393,h+1.049,.424),
                      (25.16,m+5.878,m+9.148,h+1.652,.197),
                      (27.82,m+7.916,m+10.74,h+1.941,.121),
                      (29.23,m+9.156,m+11.54,h+2.207,.069),
                      (r,m+11.68,m+12.17,h+2.62,.039)]
        elif self.a350:
            stations=[(1.116,m-15.308,m+1.784,h-1.622,1.986),
                      (3.129,m-13.74,m+1.75,h-1.447,1.804),
                      (10.386,m-8.437,m+1.916,h-.333,1.29),
                      (16.98,m-3.817,m+3.756,h+.329,.816),
                      (25.48,m+1.661,m+6.713,h+1.211,.43),
                      (29.05,m+4.222,m+7.97,h+1.576,.24),
                      (30.56,m+5.505,m+8.518,h+1.846,.152),
                      (31.61,m+6.733,m+9.121,h+2.606,.091),
                      (r-.36,m+7.825,m+9.553,h+3.425,.07),
                      (r,m+9.211,m+10.23,h+4.536,.041)]
        elif self.model=='B773':
            stations=[(1.32,m-12.29,m+3.06,h-1.712,1.906),
                      (3.432,m-10.222,m+3.053,h-1.423,1.651),
                      (10.02,m-5.836,m+3.101,h-.639,1.089),
                      (16.73,m-1.353,m+5.307,h+.155,.881),
                      (25.74,m+4.823,m+8.577,h+1.216,.403),
                      (r,m+8.155,m+10.29,h+1.826,.139)]
        else:
            stations=[(1.19,m-11.853,m+3.36,h-1.478,1.895),
                      (3.42,m-9.99,m+3.409,h-1.311,1.564),
                      (9.86,m-5.628,m+3.526,h-.563,1.21),
                      (15.93,m-1.623,m+4.087,h+.24,.867),
                      (23.16,m+3.164,m+6.483,h+1.038,.497),
                      (r-1.4,m+6.849,m+9.112,h+1.784,.239),
                      (r,m+8.132,m+9.638,h+3.87,.057)]
        return stations

    def wings(self):
        t=self.t
        raw=self.wing_stations()
        silver='metal:B0B9BA'
        underside='8B939A'
        grey='A2ADB2'
        accent=self.colors[3]
        # Airfoil has a rolled nose, camber, painted leading-edge tape,
        # a separate flap return line and a fold at the trailing edge.
        section=((0,0),(.049,.319),(.173,.484),(.43,.5),(.785,.193),
                 (.802,.176),(.994,.035),(1,-.031),(.781,-.163),
                 (.37,-.5),(.099,-.405),(.014,-.168))
        spans=raw
        # Pick one complete wing bay near 2/3 semispan. Registration
        # letters face the leading edge, on the port underside and (for
        # these Korean, Japanese and mainland Chinese operators) also the
        # starboard upper surface. The mask uses the existing airfoil.
        bay=min((i for i,(a,b) in enumerate(zip(spans,spans[1:]))
                 if b[0]-a[0]>.073*t.span),
                key=lambda i:abs(spans[i][0]+spans[i+1][0]-.639*t.span))
        for s in (-1,1):
            upper=s<0
            lo,hi=(2,4) if upper else (8,10)
            wing_id=(self.flight!='LJ251' and (not upper or self.registration.startswith(('HL','JA'))
                     or self.code in ('MU','SC','ZH','HO')))
            def marked(i,j):
                return wing_id and i==bay and lo<=j<hi
            start_tip=len(spans)-(2 if t.tip=='fence' else 3)
            def sharklet(i,j):
                if self.code not in WINGLETS or i<start_tip:return False
                if self.code=='UO':return j<7  # purple inner faces
                return True
            def paint(i,j):
                if sharklet(i,j):
                    # Draw over both faces of the same bent foil. The
                    # inboard faces are seen from the opposite side.
                    starboard=(s>0)==(j<7)
                    key=WINGLETS[self.code]
                    if starboard and self.code not in SAME_TIP:key+='R'
                    a,b=spans[start_tip],spans[-1]
                    end=max(r[2] for r in spans[start_tip:])
                    def uv(r,k):
                        _,y0,y1,z,_=spans[r]
                        u=section[k%len(section)][0]
                        x=(y0+u*(y1-y0)-a[1])/(end-a[1])
                        return _tile(key,x,(b[3]-z)/(b[3]-a[3]),self.size)
                    return [uv(i,j),uv(i,j+1),uv(i+1,j+1),uv(i+1,j)]
                if not marked(i,j):return None
                start,finish=sorted((section[lo][0],section[hi][0]))
                def coord(u,k):
                    v=(section[k][0]-start)/(finish-start)
                    return _tile('wing',u,v,self.size)
                return [coord(0,j),coord(0,j+1),coord(1,j+1),coord(1,j)]
            def rib(x,y0,y1,h,d):
                return [self.p(x*s,y0+(y1-y0)*u,h+d*v) for u,v in section]
            def shade(i,j):
                if sharklet(i,j) or marked(i,j):return self.texture
                if self.code=='UO' and i>=start_tip:return accent
                if i==len(spans)-2 and t.tip not in ('small','square','rake'):
                    return accent
                if j==0 or j==len(section)-1:return silver
                return ('8B989E' if j==1 else '63727C' if j==4 else
                        'ABB6BB' if j==5 else underside if j>=7 else grey)
            ribs=[[self.p(r[0]*s,*self.trailing_edge(*r,u,v)) for u,v in section]
                  for r in spans]
            _grid(ribs,shade,closed=True,flip=s>0,uv=paint)
            _seal(ribs[-1],accent,s>0)
            x,y,b,z,c=raw[-1]
            if t.tip=='split':
                # Downward blade of the MAX advanced-technology winglet.
                f,u,v,h,d=raw[-3]
                tip=[rib(f,u,v,h,.082),rib(x-.055,b-.738,b-.236,h-.718,.042)]
                _grid(tip,accent,closed=True,flip=s>0)
                _seal(tip[-1],accent,s>0)
            elif t.tip=='small':
                tip=[rib(x-.026,b-.487,b-.121,z-.494,.049),rib(x-.022,y,b,z,.067),
                     rib(x,b-.706,b-.131,z+.718,.038)]
                _grid(tip,accent,closed=True,flip=s>0)
                for j in (0,-1):_seal(tip[j],accent,s*(1 if j<0 else -1)>0)
            # Position lights follow the actual sweep and dihedral at
            # the winglet root. A short oval lens seats in a metal bezel.
            end=-1 if t.tip in ('small','square','rake') else -2
            a,b=raw[end-1],raw[end]
            dx,dz=b[0]-a[0],b[3]-a[3]
            run=sqrt(dx*dx+dz*dz)
            cx,cz=dx/run,dz/run
            lamp=[]
            for y0,radius in ((-.033,.21),(-.019,.89),(-.005,1.),(.028,1.06)):
                ring=[]
                for j in range(10):
                    u=.68+.069*cos(2*pi*j/10)*radius/run
                    normal=.033*sin(2*pi*j/10)*radius
                    ring.append(self.p(s*(a[0]+u*dx-normal*cz),
                                       a[1]+u*(b[1]-a[1])+y0,a[3]+u*dz+normal*cx))
                lamp.append(ring)
            lens='light:B62626' if s>0 else 'light:21865F'
            _grid(lamp,lambda i,j:lens if i<2 else 'metal:667476',closed=True,flip=s>0)
            _seal(lamp[0],lens,s<0)
            if self.dynamic:
                self.wing_hardware(s)
                self.flap_tracks(s,raw)
            else:
                for j,(u,v,b,h,d) in enumerate(raw[2:5]):
                    if u>t.span*.41:continue
                    r=.109 if t.wide else .077
                    k=.783 if t.wide else .527
                    # Tapered track fairings below the trailing edge.
                    kit.beam(self.p(u*s,b-1.412*k,h-.19*d),self.p(u*s,b+1.29*k,h-.249*d),
                             r*2.31,r*2.12,'8D999D')
                    kit.beam(self.p(u*s,b+.93*k,h-.233*d),self.p(u*s,b+1.709*k,h-.192*d),
                             r*1.391,r*1.133,'647681')
                    kit.beam(self.p(u*s,v+.792*(b-v),h+.204*d),self.p(u*s,b-.029,h+.032*d),
                             .038,.019,'677580')
            # Tailplane with model-specific span, sweep and dihedral.
            L=t.length
            flip=s>0
            v=t.tailspan*.5
            x0=.199*self.r
            dh=t.height*(.247 if self.ng else .308 if self.dream else .255)
            b0=L-v*.518
            y0=L-v*1.244
            h0=t.axis+dh
            tail=[rib(x0,y0,b0,h0,.579 if t.wide else .383),
                  rib(v*.38,y0+v*.35,b0+v*.176,h0+.508,.328 if t.wide else .214),
                  rib(v,L-v*.215,L,h0+v*.161,.109)]
            def stabilizer(i,j):
                if j==0:return silver
                if not self.dynamic:return grey
                return '566670' if j==4 else 'B7BEC0' if j==5 else (
                    '869298' if j>=7 else grey)
            _grid(tail,stabilizer,closed=True,flip=flip)
            _seal(tail[-1],silver,flip)
        # A gently rounded wing/body fairing covers the low-wing junction.
        d=t.width*.635
        sections=((-.405,.377,.45),(-.211,.854,.824),(.014,1,.955),(.205,.91,.691),(.364,.237,.24))
        points=12 if not self.dynamic else 8
        _grid([[self.p(d*w*sin(i*2*pi/points),t.main+t.width*y*3.,
                       t.axis-.709*self.h+self.h*.411*h*cos(i*2*pi/points))
                for i in range(points)] for y,w,h in sections],underside,closed=True)

    def fin(self):
        t=self.t
        start=t.axis+self.h*.593
        hh=t.top-start
        aft=t.length-(1.156 if self.ng else 2.019 if not t.wide else
                      2.511 if self.model=='B773' else 2.28)
        root=aft-hh*(1.271 if self.ng else 1.221)
        if self.model=='B773':
            aft=t.length-.185
            root=aft-12.44
        chord=aft-root
        # Feed the art in side elevation. A circular motif stays circular
        # even though the rudder tapers and sweeps towards the tip.
        stations=((0.,0.,.892,.031),(.177,.22,.913,.024),(.285,.306,.922,.021),
                  (.876,.627,.985,.011),(1.,.698,1.,.008))
        if self.model=='B773':
            stations=((0.,0.,.696,.035),(.092,.079,.726,.030),(.154,.13,.748,.026),
                      (.76,.615,.928,.013),(1.,.811,1.,.008))
        if self.dream:
            stations=((0.,0.,.668,.031),(.177,.22,.747,.024),(.285,.306,.783,.021),
                      (.876,.711,.961,.011),(1.,.802,1.,.008))
        if self.ng:
            stations=((0.,0.,.839,.031),(.177,.22,.868,.024),(.285,.32,.886,.021),
                      (.876,.764,.977,.011),(1.,.855,1.,.008))
        if self.model.startswith('A33'):
            stations=((0.,0.,.834,.031),(.177,.22,.861,.024),(.285,.31,.882,.021),
                      (.876,.676,.978,.011),(1.,.762,1.,.008))
        foil=((0.,0.),(.105,.77),(.344,1.),(.72,.710),(.727,.686),(1.,0.))
        for s in (-1,1):
            uv=[]
            pts=[]
            chart_name='finR' if s<0 else 'fin'
            for v,f,b,w in stations:
                uv.append([_tile(chart_name,f+u*(b-f),1.-v,self.size) for u,_ in foil])
                pts.append([self.p(s*chord*w*k,root+chord*(f+u*(b-f)),start+hh*v)
                            for u,k in foil])
            def chart(i,j):
                return [uv[i][j],uv[i][j+1],uv[i+1][j+1],uv[i+1][j]]
            # Continue the actual paint through the rudder hinge.
            _grid(pts,self.texture,uv=chart,flip=s<0)
            # The fin cap is visible from the tower. Seal the two halves
            # to a narrow central strip at the very top.
            if s<0:cap=pts[-1]
            else:_seal(cap+pts[-1][-2:0:-1],self.colors[3],True)


    def _duct(self,s):
        t=self.t
        r=t.fan_r
        z=r+(.51 if self.ng else .606 if not t.wide else
             .84 if self.dream else .987)
        def point(q,angle,frac):
            k=cos(angle)
            drop=k
            if self.model=='B738' and k<-.46:
                drop=max(-.842,k+.16*(k+.46)**2)
            return self.p(s*(t.fan_x+frac*r*sin(angle)),t.fan_y+q*t.nacelle,
                          z+drop*frac*r+.097*q)
        return z,point

    def engines(self):
        t=self.t
        n=32
        metal='metal:AAB6BD'
        alloy='metal:828B92'
        cone='metal:666D74'
        shade='1B2630'
        # One seamless nacelle surface from the fan face to the nozzle.
        # The -700 and the V2500 have a long, common-flow exhaust.
        long_duct=self.model in ('A332','A333') or self.code in ('PR','GK')
        jacket=((.242,.788),(.067,.82),(.011,.843),(.001,.921),
                (.031,.973),(.129,1.007),(.28,1.018),(.288,1.016),
                (.659,.975),(.773,.897),(.791,.833),(.677,.702),
                (.683,.548),(.883,.482),(.901,.412),(.862,.33),(1.,.109))
        livery=self.colors[2]
        paints=(shade,'43525B',metal,metal,livery,livery,'59666D',livery,
                livery,alloy,'36404A',shade,alloy,cone,shade,cone)
        if long_duct:
            jacket=jacket[:9]+((.803,.921),(.973,.736),(.986,.667),
                               (.918,.596),(.816,.312),(1.,.173))
            paints=paints[:8]+(livery,livery,alloy,cone,shade,cone)
        if self.dynamic:
            jacket=((.208,.788),)+jacket[1:]
        if self.code=='ZH':
            jacket=jacket[:6]+((.172,1.012),(.18,1.014),(.56,.986))+jacket[9:]
        extended=self.code in ('ZE','LJ')
        if extended:
            jacket=jacket[:9]+((.765,.904),)+jacket[10:]
        for s in (-1,1):
            z,point=self._duct(s)
            def ring(station,frac):
                zig=(self.model=='B38M' or self.dream) and .76<station<.80
                return [point(station+(.039 if zig and j%2 else 0.),2*pi*j/n,frac)
                        for j in range(n)]
            rows=[ring(q,r) for q,r in jacket]
            # Put both engine badges directly onto the cowl's triangles;
            # no second layer and no depth flicker at grazing incidence.
            def badge(i,j):
                return (5<=i<9 if extended else i==7) and (6<=j<10 or 22<=j<26)
            def finish(i,j):
                return self.texture if badge(i,j) else paints[i]
            def chart(i,j):
                if not badge(i,j):return None
                def coord(row,k):
                    v=(k-6)*.25 if j<16 else (26-k)*.25
                    port=(j<16)==(s>0)
                    direct=(port or self.code in ENGINE_R or
                            self.code in ('HO','JL','VN','WE','GK','PR','VJ'))
                    chart='engine' if port else ENGINE_R.get(self.code,'engine')
                    if extended:
                        # The LEAP chevron adds 39 millimetres per metre of
                        # cowl length to alternate tips along the last row.
                        saw=self.code=='ZE'
                        q=jacket[row][0]+(.039 if saw and row==9 and k%2 else 0.)
                        u=(q-.129)/(.675 if saw else .636)
                    else:u=row-i
                    return _tile(chart,u if direct else 1.-u,v,self.size)
                return [coord(i,j),coord(i,j+1),coord(i+1,j+1),coord(i+1,j)]
            _grid(rows[:11],finish,closed=True,flip=s<0,uv=chart)
            if len(rows)>11:
                core=[r[::2] for r in rows[11:]]
                _reducer(rows[10],core[0],paints[10],s<0)
                _grid(core,lambda i,j:paints[i+11],closed=True,flip=s<0)
            # Keep the normals outward even for the two-sided render path:
            # the AO baker traces only the positive normal hemisphere.
            if self.dynamic:
                # One opaque disc with motion-blurred blades rather than
                # motionless spokes. The physical cone intersects its centre.
                face='rotorWide' if t.wide else 'rotor'
                uv=[_tile(face,.5+.5*s*sin(j*2*pi/n),.5-.5*cos(j*2*pi/n)) for j in range(n)]
                _printed(rows[0],TRIM,uv,s>0)
            else:
                _seal(rows[0],'111D26',s>0)
            _seal(rows[-1][::2] if len(rows)>11 else rows[-1],'29323B',s<0)
            x=s*t.fan_x
            r=t.fan_r
            # Broad streamlined pylon blends into the inboard leading edge.
            def fair(u,v):
                return self.p(x+u*r,t.fan_y+v[0]*t.nacelle,v[1])
            h=t.axis-(.787 if t.wide else .51)
            points=[(.18,z+.911*r),(.37,z+1.055*r),(.777,h+.173),
                    (1.473,h-.095),(.963,h-.531),(.546,z+.49*r)]
            kit.cur.add([fair(w,a) for w in (-.157,.157) for a in points],
                        [(j,6+j,6+(j+1)%6,(j+1)%6) for j in range(6)]
                        +[tuple(range(6)),tuple(reversed(range(6,12)))],'9CA9AF')
            # The visible centre cone remains part of the distant silhouette.
            count=12
            cone_rows=[[point(q,j*2*pi/count,w) for j in range(count)] for q,w in self._SPINNER]
            _grid(cone_rows,'303C46',closed=True,flip=s<0)
            _seal(cone_rows[0],'5C6970',s>0)

    _SPINNER=((.092,.012),(.101,.066),(.132,.123),(.225,.181))

    def fan(self,s):
        _,point=self._duct(s)
        n=(18 if self.model in ('A21N','B38M') else 20 if self.dream else
           22 if self.a350 or self.code in ('PR','GK') else
           26 if self.t.wide else 36 if self.model=='A320' else 24)
        if self.code=='VJ':n=20
        pitch=2*pi/n
        # A leading erosion strip and twisted chord on each fan blade.
        # The shallower roots sit behind the spinner. The tips run just
        # inside the inlet liner. Both engines turn in the same sense.
        # Parked engines stop independently. Only geometry shared across
        # genuinely matching gear types is instanced between the stands.
        stop=((self.t.main*17.49+1.871*s)*self.t.fan_r)%(2*pi)
        for j in range(n):
            a=pitch*j+stop
            curve=((.174,.0,.214),(.392,.026,.193),(.626,.129,.179),(.798,.312,.172))
            layers=[[point(q+.022*f,a+s*(sweep+pitch*f),r) for f in (0,.088,.871)]
                    for r,sweep,q in curve]
            _grid(layers,lambda i,k:('586876','74828C','697781')[i] if k==0 else
                  ('202D36','31414D','43515D')[i])
        # The white witness spiral follows all three bands of the cone.
        stroke=[]
        for i in range(16):
            t=i/5
            k=min(2,int(t))
            q,r=(a+(t-k)*(b-a) for a,b in zip(self._SPINNER[k],self._SPINNER[k+1]))
            stroke.append([point(q-.004,stop+s*(1.782*t+phase),r)
                           for phase in (0.,.225/(.318+.25*t))])
        _grid(stroke,'D0D6D2')

    def gear(self,s,detail=False):
        """One of the three wheel assemblies. s == 0 is the nose strut."""
        t=self.t
        x=t.track*.5*s
        y=t.main if s else t.nosegear
        r=t.radius if s else .431 if not t.wide else .523
        axles=t.axles if s else 1
        spacing=t.axle_spacing
        steel='metal:839094'
        hub='A7B1B3'
        rubber='22282D'
        dark='3C474C'
        def pt(a,b,c):
            return self.p(x+a,y+b,c)
        top=t.axis-(.617 if s else .874)*self.h
        if detail:
            upper=r+.471*(top-r)
            kit.tube(pt(0,0,upper),pt(0,0,top+.081),.186 if s else .133,hub,8)
            kit.tube(pt(0,0,upper-.047),pt(0,0,upper+.057),.2 if s else .147,dark,8)
            # Paired scissor links and a visible drag brace behind the leg.
            for edge in (-.084,.084):
                link=pt(edge,-.317,r+(upper-r)*.6)
                kit.beam(pt(edge,-.081,r+.092),link,.054,.073,steel)
                kit.beam(link,pt(edge,-.112,upper+.088),.053,.067,steel)
            if not s:
                for i in (-1,1):
                    kit.tube(pt(.137*i,-.196,upper+.044),pt(.137*i,-.284,upper+.044),
                             .075,'metal:B6BDBF',8)
            return
        n=24 if self.dynamic else 20
        polar=[(sin(j*2*pi/n),cos(j*2*pi/n)) for j in range(n)]
        def wheel(side,v):
            half=(.208 if t.wide else .187) if s else (.137 if t.wide else .122)
            dx=side*((.736 if t.wide else .467) if s else (.33 if t.wide else .249))
            path=((-.96,.87),(-.64,1.),(.63,1.),(.987,.91))
            if self.dynamic:
                path=((-1.,.897),(-.617,1.),(.617,1.),(.985,.895))
            circles=[[pt(dx+half*u*side,v+r*f*a,r*(1+f*b)) for a,b in polar]
                     for u,f in path]
            # At the tyre crown, tangent is +Y, axle is +X.
            _grid(circles,lambda i,j:rubber if i<len(path)-2 else '2D3336',
                  closed=True,flip=side>0)
            _seal(circles[0],rubber,side<0)
            uv=[_tile('rim' if s else 'front',.5+.5*a*side,.5-.5*b) for a,b in polar]
            _printed(circles[-1],TRIM,uv,side>0)
            if self.dynamic and (not s or side==s):
                # The wheel face already carries the brake ring and bolts.
                # Raise the centre hub so the axle is legible in side light.
                a=dx+half*side
                kit.tube(pt(a,v,r),pt(a+.054*side,v,r),
                         r*.196,'metal:9EA9AC',12)
        if axles>1:
            k=(axles-1)*.5*spacing
            kit.beam(pt(0,-k,r),pt(0,k,r),.287,.241,dark)
        for j in range(axles):
            v=(j-(axles-1)*.5)*spacing
            half=.70 if s and t.wide else .475 if s else .29
            kit.tube(pt(-half,v,r),pt(half,v,r),.122,steel,6)
            for side in (-1,1):
                wheel(side,v)
        kit.tube(pt(0,0,r),pt(0,0,top),.152 if s else .102,steel,10)
        if self.dynamic:
            self.gear(s,detail=True)
        if s:
            kit.beam(pt(0,0,r+.281),pt(-x*.459,-.59,top+.42),.133,.149,steel)
            # Tapered, hinged door outside the shock strut.
            panel=((-.627,.037),(.61,.046),(.39,-.484),(-.12,-.625),(-.61,-.503))
            _seal([pt(.302*s,v,top+d) for v,d in panel],'A9B4B6',s>0)
        else:
            kit.beam(pt(0,0,r+.211),pt(0,.741,top+.081),.121,.117,steel)
            kit.box(pt(0,-.185,top-.139),(.48,.075,.378),'AFBBBF')
            v,z=self.nose_panel()
            for i in (-1,1):
                kit.box(self.p(.396*i,v,z+.057),(.046,.818,.363),'B2BEC1')
                if self.dynamic and self.flight!='LJ251':self.nose_number(i)

    def shell(self):
        self.hull()
        self.cockpit()
        self.wings()
        self.fin()
        self.engines()


def build():
    """One painted hull per flight. Share identical mechanical hardware."""
    loc=stands()
    shared={}
    for gate,row in _PARKED.items():
        p=loc[gate]['nose']
        g=GATES[gate]
        # Only translations are supported by the runtime instance stream.
        # Reuse fittings when the complete heading and hardware match.
        suffix='' if not g.stand_heading else '_r%d'%round(g.stand_heading*180/pi)
        def orient():
            g.place(kit.cur,aircraft=True,origin=p[:2])
        jet=_Airplane(row,p)
        kit.batch(f'fleet.{jet.flight}.body',2410)
        jet.shell()
        orient()
        # The rolling silhouette must remain when the tower lens zooms in.
        # Dissimilar fans and blade counts cannot share a detail batch.
        def fitting(part,key,far):
            name=f'fleet.{key}{suffix}.{part}'
            if name in shared:
                kit.duplicate(name,kit.sub(p,shared[name]),far)
                return False
            shared[name]=p
            kit.batch(name,far)
            return True
        if fitting('gear',jet.model,2410):
            for s in (0,1,-1):jet.gear(s)
            orient()
        kit.batch(f'fleet.{jet.flight}.windows',2410)
        jet.windows()
        orient()
        variant=jet.model+{'VJ':'PW','GK':'IAE'}.get(jet.code,'')
        if fitting('detail',variant,139):
            jet.detail()
            orient()
    # These templates use one common pivot and no static world translation.
    # The renderer places all parts of a moving aeroplane in the same frame.
    for row in _TRAFFIC:
        jet=_Airplane(row,(0.,-_type(row).main,0.),True)
        name='traffic.'+jet.flight
        kit.batch(name+'.body',9000)
        jet.shell()
        jet.windows()
        jet.doors()
        jet.fittings()
        for s,group in ((0,'gearN'),(1,'gearL'),(-1,'gearR')):
            kit.batch(name+'.'+group,9000)
            jet.gear(s)


def _check():
    """Fast source-only regressions. Run with python3 -B Tools/Blender/fleet.py."""
    from itertools import combinations
    from math import radians, isfinite
    from pathlib import Path
    import json
    board=json.loads((Path(__file__).resolve().parents[2]/'Assets/Source/Flights.json').read_text())
    assigned={r['gate']:r['flight'] for r in board['departures'] if r['gate'] and r['gate']!=20}
    assert assigned=={gate:r['flight'] for gate,r in stands().items()}
    flights={r['flight'] for r in board['departures']+board['international']}
    assert len(sources())==len(_PARKED)+len(_TRAFFIC) and sources().keys()<=flights
    build()
    for name,m in kit._meshes.items():
        assert all(isfinite(k) for v in m.v for k in v),name
        assert len(m.f)==len(m.m)==len(m.smooth),name
        assert set(m.uv)=={j for j,key in enumerate(m.m) if key.startswith('sign:')},name
        assert all(len(uv)==len(m.f[j]) and all(-1e-6<=k<=1.000001 for p in uv for k in p)
                   for j,uv in m.uv.items()),name
    for row in (*_PARKED.values(),*_TRAFFIC):
        p=_Airplane(row,(0.,0.,0.),row in _TRAFFIC)
        name=('traffic.' if p.dynamic else 'fleet.')+p.flight
        body=kit._meshes[name+'.body']
        # No tiny cap at the pole, no duplicate belt of printed windows.
        if p.dynamic:
            aft=[v[1] for v in body.v]
        else:
            g=GATES[next(n for n,r in _PARKED.items() if r==row)]
            aft=[g.local(x,y,aircraft=True)[1] for x,y,_ in body.v]
            assert abs(max(aft)-p.t.length)<.003,p.flight
        y0=min(aft)
        assert sum(abs(v-y0)<1.e-7 for v in aft)==1,p.flight
        if p.dynamic:
            assert body.m.count(TRIM)==2,p.flight  # fan faces only
        else:
            assert TRIM not in body.m,p.flight
            assert TRIM in kit._meshes[name+'.windows'].m,p.flight
            assert {far for k,_,far in kit._instances if k in (name+'.body',name+'.windows')}=={2410}
        # No two paint rectangles may claim the same shell triangles.
        for (a,(l,t,r,b)),(c,(x,y,u,v)) in combinations(p.livery.items(),2):
            assert r<=x or u<=l or b<=y or v<=t,(p.flight,a,c)
        assert ('reg' not in p.livery)==(p.flight=='LJ251')
        for key in ('reg','forwardReg'):
            if key not in p.livery:continue
            left,top,right,bottom=p.livery[key]
            a,b=left*p.t.length,right*p.t.length
            for door,_ in p.cabins():
                assert door<a-.55 or door>b+.55,p.registration
            for y in (a,(a+b)*.5,b):
                c,_,h=p.shape(y)
                hh=.241 if p.dream else .196 if p.t.wide else .181
                assert (c+(1.-2*bottom)*h>p.win+hh or
                        c+(1.-2*top)*h<p.win-hh),p.registration
    for flight,t in traffic_specs().items():
        prefix=f'traffic.{flight}.'
        parts={name[len(prefix):]:mesh for name,mesh in kit._meshes.items()
               if name.startswith(prefix)}
        assert set(parts)=={'body','gearN','gearL','gearR'},flight
        triangles=sum(len(face)-2 for mesh in parts.values() for face in mesh.f)
        assert triangles<=35000,(flight,triangles)
        for part,x,y in (('gearL',t['track']*.5,0.),('gearR',-t['track']*.5,0.),
                         ('gearN',0.,-t['wheelbase'])):
            v=kit._meshes[prefix+part].v
            assert abs(min(p[2] for p in v))<1e-6,flight
            contact=[p for p in v if abs(p[2])<1e-6]
            for j,expected in enumerate((x,y)):
                assert abs(sum(p[j] for p in contact)/len(contact)-expected)<1e-5,flight
            if part!='gearN':
                assert abs(max(p[1] for p in contact)-t['rearAxle'])<1e-5,flight
        a=radians(t['groundPitch'])
        lift=t['rearAxle']*sin(a)+t['radius']*(1.-cos(a))
        assert min(z*cos(a)-y*sin(a)+lift for x,y,z in kit._meshes[prefix+'body'].v)>.25,flight
    print(f"Fleet checks passed: {len(_PARKED)} stands and {len(_TRAFFIC)} traffic templates.")


if __name__=='__main__':
    _check()
