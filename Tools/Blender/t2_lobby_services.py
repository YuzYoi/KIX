"""Landside cluster beside T2 international check-in, metrical estimates.

https://townwifi.com/receive/kansai/ (Terminal 2, kansai_2t_1f_map,
counter, locker, returnbox) locates the shop beyond the check-in desks,
before the corner. Its blue/white back wall, green carpet, SIM dispenser,
ten columns of locker doors and separate return slot follow those images.
https://www.vision-net.co.jp/news/20241018120529.html (opened 20 Oct 2024)
https://www.kansai-airport.or.jp/spot/rentalwifisim/13321
https://www.kansai-airport.or.jp/spot/rentalwifisim/17146
https://kaigai-note.com/kansai-airport-terminal2/ (July 2026) shows the
peg racks at the entrance and the exchange counter visible along the same
wall. https://shushu172.com/kix-2nd-departure/ (dep003 and dep014)
places the older currency counter on the right, when facing the desk row.
https://www.kansai-airport.or.jp/spot/currencyexchange/7936 for its current
name. Dimensions, neighbouring doors, fittings and merchandise are inferred,
including the offset from the rear hall wall. No price, rate or live data.
"""
import kit
from math import pi,sin,cos
from t2_geometry import (F,E,S,FRAME,EDGE,SILVER,STEEL,WHITE,GLASS,
                         b,line,top,fixed,instance,obstacle,batch,face)
from kit import box,beam,tube,sign,quad

PAPER='EEEAE0'
PINE='E5D4B7'
MILK='E7E6E0'
DARK='2D3540'
TINT='1E3A71'
KERB='metal:9F9D97'


def _plate(x,y,z,w,h,n,key):
    sign((x,y,F+z),w,h,n,'t2_'+key)


def _booths():
    # Back partitions cover the hall's horizontal steel girts. The wall
    # beside the checks belongs to t2_international and remains unchanged.
    batch('int.lobby.shell',120)
    line('y',-1055.43,592.095,613.48,0,3.762,.179,WHITE,True)
    for x in (600.22,607.62,613.273):
        line('x',x,-1055.34,-1047.847,0,3.829,.222,WHITE,True)
        line('x',x,-1055.333,-1047.828,0,.133,.252,KERB)
    line('y',-1048.045,592.1,613.48,2.815,4.042,.397,WHITE)
    line('y',-1047.842,592.114,613.472,2.812,2.89,.047,FRAME)
    b(602.785,-1051.69,3.852,21.383,7.605,.178,WHITE)
    for x in (592.94,599.55,607.28):
        b(x,-1048.065,1.413,.398,.455,2.826,WHITE)
        b(x,-1048.064,.064,.439,.472,.128,KERB)
        obstacle(x,-1048.065,.433,.472)
    # A short service vestibule at the end of the check-in row.
    fixed(610.421,-1052.807,5.365,5.058,3.764,MILK)
    b(610.42,-1050.264,.088,5.33,.047,.176,KERB)
    for u in (609.198,611.683):
        b(u,-1050.227,1.173,1.14,.14,2.346,KERB)
        b(u,-1050.146,1.131,1.00,.053,2.262,'D6D6CD')
        b(u,-1050.116,1.633,.234,.017,.243,TINT)
        b(u+.358,-1050.08,1.039,.166,.097,.039,STEEL)
        obstacle(u,-1050.19,1.151,.322)
    face(610.42,-1047.804,3.232,1.647,.826,S,'way_int_wc',depth=.087)
    for x in (599.228,600.516,607.261,612.897):
        b(x,-1048.42,2.785,.101,.673,.092,STEEL)
    batch('lights.int.services',74)
    # A lower shop soffit shades the three bays beneath the high-bay lights.
    for x in (601.73,604.21,606.65,609.41,611.89):
        for y in (-1048.94,-1051.31,-1054.042):
            if x>608 and y<-1050:continue
            tube((x,y,F+3.713),(x,y,F+3.770),.093,FRAME,8,caps=(False,False))
            tube((x,y,F+3.706),(x,y,F+3.715),.078,'light:FFF7E6',8,caps=(True,False))

    for x in (594.297,595.171,596.772,598.256,599.493):
        tube((x,-1048.45,F+2.79),(x,-1048.45,F+2.817),.081,FRAME,8,caps=(False,False))
        tube((x,-1048.45,F+2.788),(x,-1048.45,F+2.791),.068,'light:FFF7E6',8,caps=(True,False))


def _speaker(u,y):
    # Shallow circular intercom with a perforated, pale central disk.
    for r,d,c in ((.126,.019,EDGE),(.106,.025,FRAME)):
        tube((u,y,F+1.538),(u,y+d,F+1.538),r,c,16)
    for i in range(8):
        a=pi*i/4
        b(u+.073*cos(a),y+.027,1.538+.073*sin(a),.013,.008,.013,EDGE)
    b(u,y+.029,1.538,.023,.009,.023,EDGE)


def _exchange():
    batch('int.lobby.exchange',96)
    fixed(596.102,-1053.552,8.004,3.573,3.764,MILK)
    # Recessed teller glazing in an opaque return. One walk obstruction
    # seals the entire staff-only volume behind the service sill.
    x,y=596.239,-1049.073
    kit.block(592.097,-1051.774,600.339,-1048.759,F)
    for a,c in ((592.113,594.094),(598.384,600.11)):
        b((a+c)/2,-1049.404,1.529,c-a,1.135,3.058,MILK)
        b((a+c)/2,-1048.832,.08,c-a-.012,.048,.16,KERB)
        b((a+c)/2,-1050.868,1.715,c-a,1.807,3.43,MILK)
    b(x,y,.568,4.293,.462,1.136,MILK)
    b(x,y+.245,.074,4.291,.042,.148,KERB)
    b(x,y,1.131,4.321,.665,.07,'DAD1BE')
    b(x,y,2.474,4.292,.491,.692,MILK)
    b(x,y+.181,2.363,4.309,.217,.49,STEEL)
    _plate(x,y+.294,2.359,4.213,.436,S,'lit_int_forex')
    b(596.105,-1050.602,3.28,7.993,4.422,.965,WHITE)
    for side in (-1,1):
        u=x+side*1.059
        quad((u+1.043,y,1.162+F),(u-1.043,y,1.162+F),
             (u-1.043,y,2.137+F),(u+1.043,y,2.137+F),GLASS)
        _speaker(u,y+.001)
        b(u,-1050.027,1.134,1.943,1.24,.108,PAPER)
        b(u,-1050.211,1.259,.071,.087,.237,EDGE)
        b(u,-1050.257,1.469,.531,.077,.303,DARK)
        b(u,-1050.217,1.462,.147,.042,.184,EDGE)
        b(u,y+.162,1.173,.428,.23,.015,STEEL)
        for j in range(4):
            t=u-side*(.368+.118*j)
            b(t,y+.209,1.24,.113,.065,.147,'F1EEE3')
            b(t,y+.243,1.277,.099,.008,.022,TINT if j==0 else STEEL)
    for u in (x-2.127,x,x+2.127):
        b(u,y,1.646,.053,.057,.976,SILVER)
    # Bilingual vertical return on the right and a paper easel at the jamb.
    b(593.78,-1048.365,1.407,.572,1.06,2.814,MILK)
    b(593.78,-1048.363,.071,.611,1.09,.142,KERB)
    face(594.082,-1048.408,2.029,.667,.948,E,'panel_int_money',depth=.044)
    obstacle(593.78,-1048.368,.619,1.102)
    u,v=594.565,-1048.318
    for i in (-1,1):
        for j in (-1,1):
            beam((u+i*.223,v+j*.196,F),(u+i*.223,v,F+1.14),.021,.024,EDGE)
    face(u,v+.111,.916,.566,.773,S,'print_int_money',depth=.041)
    obstacle(u,v,.579,.413)


def _rack():
    # One wire lattice and twin casters shared by the display stands.
    for s in (-1,1):
        x=s*.424
        box((x,0,.924),(.023,.023,1.632),FRAME)
        box((x,0,.112),(.032,.491,.033),FRAME)
        for v in (-.194,.194):
            tube((x-.026,v,.048),(x+.026,v,.048),.048,EDGE,8)
    for j in range(9):
        box((-.34+.085*j,-.014,.959),(.007,.007,1.53),FRAME)
    for j in range(19):
        box((0,-.008,.19+.085*j),(.858,.007,.007),FRAME)
    for z in (.159,.45,1.761):
        box((0,.109,z),(.917,.281,.027),FRAME)
        box((0,.248,z+.047),(.912,.016,.082),MILK)
    # The card hanging holes, printed panels and blister packs have depth.
    tones=('D6AC7A','9AB2C3','ACB69D','DBA29D','EEE7DC')
    for i in range(6):
        x=-.338+i*.136
        for j in range(5):
            if (i,j) in ((0,0),(4,1),(2,3)):continue
            z=.633+j*.221
            box((x,.035,z+.089),(.009,.089,.011),STEEL)
            box((x,.069,z),(.121,.027,.197),tones[(i+3*j)%5])
            box((x,.089,z-.018),(.095,.027,.127),PAPER)
            box((x,.106,z-.019),(.061,.014,.087),tones[(2*i+2*j)%4])
    box((0,0,1.861),(.05,.026,.18),FRAME)
    box((0,0,2.008),(.541,.043,.294),TINT)
    sign((0,.026,2.01),.517,.265,S,'t2_panel_int_sim')


def _locker():
    # Two banks of five columns, electric orange and cyan fascia, with
    # a control panel in the middle. No simulated slot assignments.
    box((0,0,.993),(1.663,.622,1.986),'292B2C',caps=(False,True))
    box((0,.316,.167),(1.622,.026,.32),TINT)
    box((0,.32,1.818),(1.668,.037,.332),DARK)
    sign((0,.343,1.824),1.593,.306,S,'t2_lcd_int_pickup')
    for s in (-1,1):
        box((s*.41,.322,1.579),(.816,.043,.125),'C4492C' if s==1 else '008BAF')
        for j in range(5):
            u=s*(.088+.158*j)
            for k in range(10):
                if j==2 and k in (6,7,8):continue
                z=.391+.118*k
                box((u,.319,z),(.146,.025,.102),'51493D')
                box((u,.336,z+.019),(.098,.012,.025),'A49479')
            if j==2:
                box((u,.327,1.217),(.145,.051,.333),EDGE)
                box((u,.36,1.239),(.119,.015,.162),'6B9DAE')
                box((u,.365,1.115),(.071,.018,.014),DARK)


def _wifi():
    batch('int.lobby.wifi',75)
    top(600.335,-1055.31,607.493,-1047.885,.010,'floor:5D7450')
    b(603.92,-1055.267,1.524,7.153,.141,3.048,'C7D9DB')
    b(603.92,-1055.164,.171,7.152,.071,.341,'89AA54')
    b(603.92,-1055.168,2.129,3.286,.083,.836,FRAME)
    _plate(603.92,-1055.122,2.129,3.217,.773,S,'lit_int_wifi')
    # Recessed white desk with a separate router return opening.
    fixed(604.11,-1053.181,2.58,.791,1.046,MILK)
    b(604.11,-1053.167,.112,2.603,.821,.224,EDGE)
    b(604.11,-1053.158,1.077,2.688,.873,.066,TINT)
    b(604.11,-1052.773,.611,2.602,.043,.777,'E8E9E7')
    _plate(604.11,-1052.746,.628,2.514,.613,S,'lit_int_wifi')
    b(603.771,-1053.244,1.221,.049,.068,.245,EDGE)
    b(603.771,-1053.244,1.439,.479,.071,.279,DARK)
    u,v=605.629,-1053.005
    fixed(u,v,.392,.472,.863,'345185')
    b(u,v,.091,.414,.479,.182,EDGE)
    b(u,v,1.009,.404,.466,.292,'DFC341')
    b(u,v+.24,1.05,.267,.023,.081,DARK)
    _plate(u,v+.244,.704,.366,.154,S,'film_int_return')
    # SIM card dispenser beside the smart pickup locker.
    instance('int.lobby.lockers',(606.665,-1053.10,F+.011),55,_locker)
    obstacle(606.665,-1053.07,1.679,.712)
    fixed(606.888,-1050.591,1.148,.85,1.971,'C4D2DC')
    b(606.888,-1050.107,1.834,1.16,.161,.247,TINT)
    _plate(606.888,-1050.021,1.834,.513,.235,S,'panel_int_sim')
    b(606.888,-1050.117,1.193,1.074,.126,.998,DARK)
    for j in range(4):
        for k in range(5):
            x,z=606.493+.197*k, .859+.226*j
            b(x,-1050.048,z,.164,.042,.184,('F8F2DA','D6ECDF','DEC8BB')[(j+k)%3])
            b(x,-1050.022,z+.048,.161,.021,.033,TINT)
    b(606.89,-1050.143,.352,.823,.088,.28,EDGE)
    b(606.89,-1050.084,.351,.71,.055,.19,DARK)
    obstacle(606.89,-1050.07,1.166,.178)
    # Shelves in front of a dark feature wall and a short central gondola.
    for u,v,w,d in ((600.626,-1051.378,.55,6.189),(603.392,-1050.403,.945,2.308)):
        fixed(u,v,w,d,.751,'E2DCCE')
        b(u,v,.077,w+.035,d+.038,.154,KERB)
        b(u,v,.769,w+.047,d+.039,.053,PINE)
    b(600.387,-1051.374,1.764,.108,6.213,2.103,'292929')
    for i in range(4):
        z=.834+.389*i
        b(600.672,-1051.396,z,.477,5.932,.047,PINE)
        for j in range(8):
            y=-1053.851+.673*j
            b(600.691,y,z+.138,.154,.265,.231,PAPER)
            b(600.777,y,z+.125,.027,.137,.148,('CCB497','A7B9C5','DDDCD7')[(i+j)%3])
    for a,y in enumerate((-1051.26,-1050.71,-1050.16,-1049.61)):
        b(603.392,y,.827,.639,.237,.063,FRAME)
        b(603.392,y,.953,.411,.128,.197,('8BB2BB','D6A36C')[a%2])
    for x,y in ((601.763,-1048.605),(603.355,-1048.454),(605.763,-1048.81)):
        instance('int.lobby.rack',(x,y,F+.011),36,_rack)
        obstacle(x,y,.92,.553)
    # Flush white fascia above the opening, with a perpendicular blade.
    b(603.702,-1047.772,3.357,6.758,.118,.933,'D0D0C8')
    _plate(603.702,-1047.709,3.357,3.248,.762,S,'lit_int_wifi')
    face(606.982,-1047.442,2.596,.632,.321,E,'panel_int_sim',
         back='panel_int_sim',depth=.051)
    b(606.982,-1047.802,2.591,.058,.093,.361,STEEL)


def build():
    _booths()
    _exchange()
    _wifi()
