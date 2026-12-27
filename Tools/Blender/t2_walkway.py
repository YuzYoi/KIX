"""Ground-level walk boarding at KIX T2.

Order and gate labels (including 97A and the two bus gates)
https://rs.kansai-airports.co.jp/business/advertising/kaa_ad_map_kix.pdf#page=12
https://assets.kansai-airports.co.jp/954436bf-t2airconditioningsystem.pdf#page=9
https://visit.jorudan.co.jp/kix/Access?lng=1
https://www.flypeach.com/lm/ai/airports/airportguide_domestic/kix
The 2012 photo set predates international expansion and renumbering. It
informs wall lettering, metal downstands, fencing, planting and light strips,
not today's numbers. Photos 91–92 of the 2017 opening show the outside
of door 81 and the corrugated eave above the walking lane.
https://www.kansai-osaka.com/sp/t2_report/departure.html
https://travel.watch.impress.co.jp/docs/news/1039976.html

Gate spacing, portal widths and offsets, guide graphics, partitions and
apron equipment are photo/map fits. The walkthrough connects both passenger
directions for exploration. No live gate assignments, one-way interlocks,
aircraft access or T1 flight records are inferred from this street plan.
"""
from math import ceil
import kit
import t2_gate_details as details
from kit import box,beam,tube,quad,sign
from t2_geometry import (F,G,E,W,N,S,SILVER,STEEL,FRAME,EDGE,WHITE,GLASS,LAMP,
                         batch,instance,b,top,floor,obstacle,fixed,line,wall,
                         glazing,face,hanging)
from t2_shell import INT_DOORS, DOM_LINKS, DOM_BACK, DOM_RETURN, DOM_BRIDGE

WEST=(('80',-1004.),('81',-1029.),('82',-1055.),('83',-1084.))
NORTH=tuple((str(84+i),x) for i,x in enumerate((466.,511.,556.,600.,644.,681.,732.,776.,820.,861.)))
EAST=(('94',-1067.),('95',-1031.),('96',-986.),('97A',-949.),
      ('97',-930.),('98',-888.),('99',-846.))
GATE301=(580.36,-1057.136)
GATE302=(443.,-989.)
H=4.31
M='metal:D4D7D3'
WALL='wall:E2E4E1'
SLAB='B6B5B0'


def positions():
    for n,y in WEST:yield n,438.,y
    for n,x in NORTH:yield n,x,-1092.
    for n,y in EAST:yield n,882.,y
    yield '301',*GATE301
    yield '302',*GATE302


def _module(norm,draw,*args):
    """Rotate a repeated local assembly, +Y normal to the passenger face."""
    k=kit.cur
    i=len(k.v)
    draw(*args)
    a,b=norm
    if (a,b)!=S:k.v[i:]=[(b*u+a*v,-a*u+b*v,z) for u,v,z in k.v[i:]]


def _gate_front():
    # A glazed double door with a recessed drop seal. The glass behind the
    # idle rope line closes the route at the building edge, not on the apron.
    def case(u,v,z,w,d,h,mat):box((u,v,z),(w,d,h),mat)
    quad((3.97,0,.024),(-3.97,0,.024),(-3.97,0,2.739),(3.97,0,2.739),GLASS)
    for j in range(-3,4):
        u=j*1.313
        case(u,.005,1.372,.084,.128,2.744,SILVER)
        case(u,.074,1.38,.041,.016,2.71,FRAME)
        if j==0:
            for s in (-1,1):
                case(s*.137,.102,1.144,.033,.043,.458,EDGE)
    for z,t in ((.075,.149),(.843,.038),(2.327,.096),(2.684,.114)):
        case(0,.014,z,7.87,.16,t,FRAME)
    case(0,.164,2.439,2.81,.19,.168,SILVER)
    case(0,.273,2.381,.279,.065,.067,EDGE)
    for s in (-1,1):
        for i in range(5):
            x=s*(.23+.239*i)
            case(x,.016,1.346,.149,.022,.038,'E6E9EC')
        case(3.832*s,.128,1.368,.047,.169,2.736,PROFILE)
    # A folded canopy and corrugated edge, with shallow triangular ribs.
    case(0,-1.84,2.883,4.36,3.77,.096,STEEL)
    for j in range(10):
        x=-2.16+j*.432
        for s in (-1,1):
            p=x+(.0 if s==1 else .432)
            quad((p,-3.733,2.924),(p+s*.216,-3.733,3.022),
                 (p+s*.216,-.14,3.022),(p,-.14,2.924),'B8C1C3' if s==1 else 'E3E4E0')
    case(0,-3.735,2.869,4.415,.095,.175,FRAME)
    for s in (-1,1):
        x=s*1.964
        case(x,-3.53,1.343,.129,.132,2.976,SILVER)
        case(x,-3.53,-.048,.302,.32,.214,'969A9B')
        case(x,-1.786,2.77,.166,3.551,.163,FRAME)
        beam((x,-3.53,2.148),(x,-2.831,2.749),.097,.097,SILVER)
        # Low apron wheel-stop rail on concrete blocks, as at door 81.
        x=s*2.735
        case(x,-2.433,.42,.144,4.618,.281,'D8DEDF')
        case(x,-2.433,.425,.184,4.623,.091,FRAME)
        for v in (-.56,-3.96):
            case(x,v,.078,.472,.432,.466,'999D9D')
        case(s*2.1,-2.494,-.151,.088,4.679,.006,'DDE0E0')
    case(0,-2.504,-.2,7.893,5.004,.091,'777E82')
    # A low divider across the second pair of doors, facing the hall.
    for u in (-1.31,1.31):
        tube((u,2.072,0),(u,2.072,.048),.179,EDGE,10,caps=(False,True))
        tube((u,2.072,.047),(u,2.072,.937),.032,STEEL,8)
        tube((u,2.072,.893),(u,2.072,.989),.051,'39464C',8)
    case(0,2.072,.916,2.6,.024,.057,'435F86')
    # The illuminated emergency exit pictogram is separate from gate paint.
    case(0,.279,2.635,.545,.117,.211,EDGE)
    sign((0,.342,2.635),.514,.184,S,'t2_lit_escape')


def _gate_console():
    box((0,0,.076),(1.38,.689,.152),EDGE,caps=(False,True))
    box((0,0,.539),(1.48,.728,.864),'D1D6D7')
    box((0,.362,.536),(1.434,.027,.755),'E5E4DE')
    box((0,0,1.012),(1.539,.774,.085),FRAME)
    box((0,.273,1.116),(1.509,.196,.131),'E5E6E1')
    for u in (-.534,.534):box((u,.388,.552),(.016,.027,.76),STEEL)
    box((.297,-.05,1.157),(.048,.071,.238),EDGE)
    box((.295,-.095,1.346),(.455,.055,.278),'33383A')
    box((.295,-.125,1.346),(.43,.012,.245),'1C282E')
    box((-.408,.024,1.116),(.342,.31,.122),'495055')
    box((-.408,.024,1.183),(.185,.191,.021),'56757C')
    tube((-.51,.262,1.182),(-.51,.262,2.206),.016,STEEL,6)
    box((-.51,.262,2.009),(.628,.084,.329),EDGE)
    sign((-.51,.309,2.009),.601,.295,S,'t2_panel_board')
    # Exposed conduits are especially visible at the last domestic gate.
    for j in range(3):
        u=.461+j*.088
        tube((u,-.613,.142),(u,-.613,3.642),.028,PROFILE,6)
        for z in (.42,1.74,3.509):
            box((u,-.618,z),(.093,.11,.048),STEEL)


def _gate(key,x,y,n):
    a,d=n
    def pt(u,v):return x+d*u+a*v,y-a*u+d*v
    def solid(u,v,w,h):
        fx,fy=pt(u,v)
        obstacle(fx,fy,w if d else h,h if d else w)
    sig=str(a)+'.'+str(d)
    instance('walk.gate.'+sig,(x,y,F),155,_module,n,_gate_front)
    blue=key in ('80','81','82','83','84','85','90','302')
    instance('walk.inner.'+sig+'.'+str(int(blue)),(x,y,F),108,_module,n,details.vestibule,blue)
    solid(0,.735,8.047,1.65)
    solid(0,2.072,2.979,.36)
    for side in (-1,1):
        warm=key not in ('80','81','82','83','84','85','86','90','302')
        instance('walk.trolley.'+str(int(warm)),(*pt(2.241*side,1.907),F),75,details.shroud,warm)
        solid(2.241*side,1.907,.775,.775)
    if key in ('81','84','88','90','91','94','96','97A','99'):
        instance('walk.air.'+sig,(*pt(-3.34,2.035),F),79,_module,n,details.ac)
    u=4.92
    if key!='302':
        instance('walk.podium.'+sig,(*pt(u,.745),F),64,_module,n,_gate_console)
        solid(u,.745,1.544,.782)
        solid(u+.557,.13,.32,.146)
    # Single-use number plates share a material on both building faces.
    name='t2_panel_gate'+key
    fx,fy=pt(1.301,1.536)
    sign((fx,fy,F+2.485),.549,.429,n,name)
    fx,fy=pt(0,-.125)
    sign((fx,fy,F+3.584),1.183,.89,(-a,-d),name)
    # The projecting blade is anchored to the front jamb, offset from
    # both the split A/C and the aperture of the service shutter.
    fx,fy=pt(-1.15,1.917)
    face(fx,fy,2.712,.773,.573,(d,-a),name[3:],back=name[3:],depth=.08)
    fx,fy=pt(-1.15,1.492)
    b(fx,fy,2.711,.104,.118,.623,STEEL)
    if key=='302':
        fx,fy=pt(0,1.512)
        sign((fx,fy,F+3.079),1.849,.322,n,'t2_panel_bus302')


PROFILE='metal:BCC4C5'


def _outside(axis,at,lo,hi,n,gates):
    batch('walk.envelope.'+gates[0][0],1410)
    wall(axis,at,lo,hi,H,tuple((c,8.,2.743) for _,c in gates),WALL,thick=.221)
    for i,(num,c) in enumerate(gates):
        if i%3==0:batch('walk.numbers.'+num,216)
        x,y=(at,c) if axis=='x' else (c,at)
        _gate(num,x,y,n)


def _edge_span(axis,at,lo,hi,n):
    if hi-lo<1.3:return
    a,d=n
    for offset,z,h,t,mat in ((.154,0,.482,.167,'A9ACAC'),(.16,.482,.028,.183,FRAME),
                             (.139,1.051,.072,.068,FRAME),(.142,2.431,.067,.069,FRAME),
                             (.125,3.145,.416,.035,'737F85')):
        gap=.006 if z>3 else 0.
        line(axis,at+(a+d)*offset,lo+gap,hi-gap,z,z+h,t,mat,z==0)
    for j in range(5):
        z=3.175+j*.079
        line(axis,at+(a+d)*.162,lo,hi,z,z+.039,.054,FRAME)
    count=ceil((hi-lo)/5.68)
    width=(hi-lo)/count
    for i in range(count):
        u=lo+(i+.5)*width
        x,y=(at,u) if axis=='x' else (u,at)
        instance('walk.plinth.%d.%d'%n,(x,y,F),77,_module,n,details.edge)
        obstacle(x+a*.307,y+d*.307,.329,.329)


def _facilities():
    for axis,at,n,gates,lo,hi in (
            ('x',438,E,WEST,-1088,-994),('y',-1092,S,NORTH,443,878),
            ('x',882,W,EAST,-1085,-826)):
        batch('walk.kerbs.'+gates[0][0],96)
        for key,c in gates:
            _edge_span(axis,at,lo,c-6.37,n)
            lo=c+6.37
        _edge_span(axis,at,lo,hi,n)


def _inside_line(axis,at,lo,hi,holes):
    wall(axis,at,lo,hi,H,tuple((c,5.,3.12) for c in holes),WALL)


def _slab(tag,x1,y1,x2,y2,z=H,mat=SLAB):
    batch('walk.floor.'+tag,716)
    floor(x1,y1,x2,y2,mat)
    b((x1+x2)/2,(y1+y2)/2,z+.105,x2-x1,y2-y1,.21,'roof:C2C9C9')
    kit.cur.m[-6]='roof:DFE0DD'


def _shell():
    _slab('north',438,-1092,882,-1080)
    _slab('west',438,-1080,448,-989)
    _slab('east',872,-1080,882,-824)
    _outside('x',438,-1092,-989,E,WEST)
    _outside('y',-1092,438,882,S,NORTH)
    _outside('x',882,-1092,-824,W,EAST)
    _outside('y',-989,438,448,N,(('302',443.),))
    batch('walk.sides',1518)
    _inside_line('y',-1080,448,872,(*INT_DOORS,DOM_BACK))
    _inside_line('x',448,-1080,-989,(-1027,-993.5))
    _inside_line('x',872,-1080,-824,DOM_LINKS)
    wall('y',-824,872,882,H,mat=WALL)
    _facilities()
    # One set of continuous floors, no planes through the doorway corners.
    _slab('westLink',448,-1029.5,462,-1024.5)
    _slab('arrivalLink',448,-996,462,-991)
    batch('walk.floor.intArrival',195)
    floor(462,-997,502,-990,SLAB)
    floor(502,-997,516,-974,SLAB)
    _slab('domesticLong',851,-1059,861,-870,4.28)
    _slab('domesticBack',774,-1059,851,-1049,4.28)
    _slab('domesticCourt',840,-949,851,-943,3.484,'CAC9C3')
    for x in (*INT_DOORS,DOM_BACK):
        end=-1059 if x==DOM_BACK else -1063
        _slab('northLink.'+str(x),x-2.5,-1080,x+2.5,end)
    for y in DOM_LINKS:_slab('eastLink.'+str(-y),861,y-2.5,872,y+2.5)
    batch('walk.connectors',219)
    for x in (*INT_DOORS,DOM_BACK):
        for v in (-1,1):_glazed_walk('x',x+v*2.54,-1080,-1059 if x==DOM_BACK else -1063,H)
    for y in (-1027,-993.5,*DOM_LINKS,DOM_BRIDGE):
        if y==DOM_BRIDGE:lo,hi,span,h=840.,851.,3.,3.484
        elif y in DOM_LINKS:lo,hi,span,h=861.,872.,2.5,H
        else:lo,hi,span,h=448.,462.,2.5,H
        for v in (-1,1):_glazed_walk('y',y+v*(span+.04),lo,hi,h)


def _glazed_walk(axis,at,lo,hi,h):
    glazing(axis,at,lo,hi,.239,2.72,1.57)
    line(axis,at,lo,hi,-.143,.239,.154,FRAME,True)
    line(axis,at,lo,hi,2.72,h,.154,WALL)
    line(axis,at,lo+.009,hi-.009,.931,1.017,.094,STEEL)
    for v in (1.346,1.407):line(axis,at,lo,hi,v,v+.018,.031,'D6DADB')


def _section(length,span,h,at_ramp=False):
    # White painted exposed rafters. The long strip fixture is on one
    # centre channel, with separate grey conduits, hangers and cross braces.
    half=length*.5
    for y in (-half+.065,):
        box((0,y,h-.138),(span-.18,.113,.276),M)
        box((0,y,h-.281),(span-.173,.208,.036),PROFILE)
    for x in (-.7,.7):
        box((x,0,h-.293),(.034,length,.057),PROFILE)
    for x in (span*.5-.324,-span*.5+.474):
        tube((x,-half,h-.521),(x,half,h-.521),.054,STEEL,6,caps=(False,False))
        box((x,.014,h-.292),(.026,.044,.521),STEEL)
    x=span*.5-.324
    for v in (.13,.238):
        box((x-v,0,h-.515),(.059,length,.046),PROFILE)
    # Both the 0.825 m and 1.65 m sightlines need to clear the last
    # strip before the 2.81 m arrivals sign, centred 1 m off the axis.
    stems=(-2.84,2.84) if at_ramp else ((-.97,.97) if span>=7 else (0,))
    for x in stems:
        box((x,0,h-.606),(.161,length-.041,.108),FRAME)
        box((x,0,h-.677),(.106,length-.295,.034),LAMP)
        for s in (-1,1):
            box((x,half*.65*s,h-.286),(.021,.018,.542),PROFILE)


def _run(axis,at,lo,hi,span,h=H,*,at_ramp=False):
    length=hi-lo
    count=max(1,round(length/5.43))
    step=length/count
    n=S if axis=='x' else E
    for i in range(count):
        u=lo+(i+.5)*step
        x,y=(at,u) if axis=='x' else (u,at)
        key='ceiling.gallery.%s.%s.%s.%s'%(axis,span,h,round(step,6))
        if at_ramp:key+='.ramp'
        instance(key,(x,y,F),131,_module,n,_section,step,span,h,at_ramp)
        if h==H and span>=10:
            instance('walk.ribs.'+key[16:],(x,y,F),46,_module,n,details.section,step,span)


def _lanes():
    _run('y',-1086,438,882,12)
    _run('x',443,-1080,-989,10)
    _run('x',877,-1080,-824,10)
    _run('x',856,-1059,-870,10,4.28)
    _run('y',-1054,774,851,10,4.28)
    _run('y',-946,840,851,6,3.484)
    _run('y',-993.5,462,508.5,7,4.28)
    # Leave the last 118 mm clear for the arrivals portal and its sign.
    _run('x',510,-991,-974.118,10,4.28,at_ramp=True)
    for x in (*INT_DOORS,DOM_BACK):_run('x',x,-1080,-1059 if x==DOM_BACK else -1063,5)
    for y in DOM_LINKS:_run('y',y,861,872,5)
    for y in (-1027,-993.5):_run('y',y,448,462,5)
    # Shallow signed service cabinets and red extinguisher stations along
    # the floor. These are visual references, not an emergency egress plan.
    for x in (477,534,573,622,679,715,752,804,853):
        _station(x,-1080.125,N)
    for y in (-1009,-1057):_station(447.87,y,W)
    for y in (-1058,-1042,-993,-955,-929,-882,-835):_station(872.13,y,E)
    for y in (-1043,-1007,-984,-966,-926,-891):_station(860.86,y,W)
    for x in (794,839):_station(x,-1049.13,N)
    _station(496,-996.877,S)


def _equipment():
    box((0,.134,1.041),(1.296,.303,2.082),'CDD0CE',caps=(False,True))
    for s in (-1,1):
        box((s*.313,.298,1.058),(.604,.037,1.954),'E4E6E2')
        box((s*.049,.327,1.151),(.03,.031,.137),EDGE)
    box((.924,.121,.039),(.395,.301,.078),'B42720',caps=(False,True))
    box((.924,.014,.744),(.351,.043,1.473),'A82D27',caps=(False,True))
    tube((.941,.158,.079),(.941,.158,.514),.093,'C53A2C',9)
    tube((.941,.158,.516),(.941,.158,.593),.053,EDGE,6)
    box((.988,.16,.617),(.211,.064,.037),EDGE)
    sign((.925,.045,1.294),.283,.28,S,'t2_panel_fire')
    box((.941,.248,.33),(.132,.026,.234),'E7E7DC')
    for j in range(4):
        box((-.312,.319,1.749+j*.048),(.46,.024,.02),STEEL)


def _station(x,y,n):
    a,d=n
    instance('walk.cabinet.%d.%d'%(a,d),(x,y,F),64,_module,n,_equipment)
    obstacle(x+d*.245+a*.17,y-a*.245+d*.17,1.80 if d else .38,1.80 if a else .38)


def _passage(x,end):
    # White steel double doors held open beside the blue heading, as
    # photographed approaching 90 / 91. The apron plan gives the order
    # only. The length of the returns and 3 m passage width are estimates.
    # Keep the public game walk reversible through these swing gates.
    batch('walk.partition.'+str(end),173)
    c=-1086.
    wall('x',x,-1091.79,-1080.095,3.33,((c,3.10,2.481),),WALL,thick=.163)
    for s in (-1,1):
        y=c+s*1.611
        b(x+.819,y,1.21,1.482,.083,2.397,FRAME)
        b(x+.819,y,1.377,1.337,.091,1.893,'E6E8E4')
        for u in (.246,1.403):
            b(x+u,y-s*.075,1.014,.047,.091,.177,STEEL)
        b(x+.825,y-s*.11,1.016,1.202,.036,.038,SILVER)
        obstacle(x+.814,y-s*.031,1.54,.224)
        for z in (.282,1.658,2.177):
            b(x+.112,y,z,.094,.122,.143,STEEL)
        b(x,c+4.066*s,3.807,.091,.113,.973,FRAME)
    face(x+.116,c,2.828,2.942,.554,E,'panel_route_west'+str(end),depth=.075)
    face(x-.116,c,2.828,2.942,.554,W,'panel_route_claim',depth=.075)


def _guide(x,y,n,key,h=H,w=3.36,back=None):
    hanging(x,y,2.795,w,.607,n,'panel_route_'+key,h,
            'panel_route_'+back if back else None)


def _routes():
    # Normal towards the reader. At the domestic court, facing +X, +Y
    # is to the left. Facing -Y at the apron, +X is to the left.
    _passage(721.,89)
    _passage(765.,90)
    batch('walk.guide.domestic',148)
    _guide(853.4,-946,W,'forkD',4.28,4.689)
    _guide(856,-910.98,N,'to96',4.28,back='claim')
    _guide(856,-1020.5,S,'to94',4.28)
    _guide(856,-1050.26,S,'to86',4.28)
    _guide(856,-1031.13,N,'returnD',4.28)
    _guide(855.2,-1027,E,'claim',4.28)
    _guide(852.6,-1054,W,'returnD',4.28)
    _guide(784.8,-1054,E,'to86L',4.28,back='claim')
    _guide(781,-1057.27,N,'returnDL',4.28)
    _guide(781,-1083,S,'northD',H,4.58,back='claim')
    _guide(874.6,-1024,W,'eastN',H,4.1)
    _guide(874.6,-907,W,'eastS',H,4.1)
    _guide(877,-1026.97,N,'returnD',back='east94')
    _guide(877,-1020.78,S,'returnDL',back='east96')
    # Arriving from either end of the north gallery, turn *towards*
    # the domestic link at 781 instead of continuing along the apron.
    _guide(777,-1086,W,'returnD')
    _guide(785,-1086,E,'returnDL')
    for x in (574.,638.,688.):_guide(x,-1086,W,'claim')
    _guide(814,-1086,E,'claim')
    for y,back in ((-1002.,'east96'),(-957.,'east97'),(-909.,'east98')):
        _guide(877,y,S,'claim',back=back)
    batch('walk.guide.int',155)
    _guide(445.3,-1027,E,'westI',H,4.466)
    _guide(447.9,-1086,E,'returnI')
    _guide(443,-998.82,N,'returnI')
    _guide(519,-1083,S,'northI',H,4.46)
    _guide(583,-1083,S,'northE',H,4.46)
    for x in (481.,542.,616.):_guide(x,-1086,E,'border')
    _guide(451,-993.5,W,'border')
    _guide(487,-993.5,W,'border',4.28)
    _guide(505.29,-993.5,W,'turnBorder',4.28)
    _guide(509,-980.56,N,'border',4.28)


def build():
    _shell()
    _lanes()
    _routes()
