"""Parked Nankai ISUZU ERGA EV, KIX apron passenger transfer.

Kansai Airports and Nankai Bus assign three 68-person ERGA EVs to ramp
service from 6 Nov 2025. Their press photograph still shows an Expo
destination, so use the idle 南海 matrix and registration recorded at KIX.
https://www.kansai-airports.co.jp/news/j%E2%80%90251104-pressrelease-expo-shuttlebus/
https://www.nankaibus.jp/uploads/2025/11/EV%E3%83%97%E3%83%AC%E3%82%B9.pdf
https://minamikawachi-busfun.hateblo.jp/entry/2025/11/14/061035
https://minamikawachi-busfun.hateblo.jp/entry/2025/10/18/050149
The KIX photographs document the vehicle at the landside stop, not its
dispatch to this bay. Parking, headsign state, cabin and paint coverage
on the unseen side are estimates. No dated flight assignment is implied.

ZAC-LV828L1 factory envelope, overhangs, door widths, track, wheelbase
and 275/70R22.5 tyres. The 21+46+1 configuration uses the manufacturer's
suburban I layout as a proxy. The side decals follow Nankai photographs.
https://www.isuzu.co.jp/product/bus/erga_ev/common/pdf/erga_ev_sunpou.pdf
https://www.isuzu.co.jp/product/bus/erga_ev/common/pdf/erga_ev_syogen.pdf
https://www.isuzu.co.jp/product/bus/erga_ev/lineup.html
https://www.isuzu.co.jp/product/bus/erga_ev/interior.html
https://www.isuzu.co.jp/product/bus/erga_ev/cockpit.html
"""
from math import ceil, cos, pi, sin

import kit
from kit import beam, box, quad, tube
from roadstock import _frame, _pane, _roll, _strip, _tyres

LENGTH, WIDTH, HEIGHT = 10.545, 2.485, 3.330
AXLES = (-2.0425, 2.9475)
DOORS = (.10, 4.34)
RADIUS = .275*.70 + .0254*22.5/2
# Tangencies of the corner returns, ends of the level window band.
BACK, FRONT = -5.005, 4.91
W = WIDTH/2 - .012
SILL, LINTEL = 1.265, 2.450
SEAL, TRIM, BLACK = '11171b','303942','171c23'
SIDE, SCREEN = 'glass:485a62','glass:91a8ad'
SKY, AQUA, CYAN, OCEAN = '82d0ec','60c4eb','47b7e4','2456a7'
RIM, ALLOY, SMOKE = 'metal:bec6c6','metal:79888e','metal:414d57'
SHELL, GRIP = 'd9dce0','e67e29'


def _side(s, a, b, lo, hi, mat, v=W):
    q = [(a,s*v,lo),(b,s*v,lo),(b,s*v,hi),(a,s*v,hi)]
    quad(*(q[::-1] if s>0 else q),mat)


def _stamp(key, pos, width, height, normal):
    kit.sign(pos,width,height,normal,'busgate_'+key)


def _low(u):
    if u>3.53:
        return .267+(u-3.53)*.060
    return .267+max(0.,-u-3.80)*.155


def _arch(s,u):
    """Squared shoulder over a circular tread. Continuous inward return."""
    tub=.645 if u<0 else .824
    def path(w,r):
        xy=[(-1,.267),(-1,.516),(-.97,.718),(-.91,.864),(-.84,.94),
            (-.72,.997),(-.58,1.026),(-.36,1.037),(0,1.038)]
        xy += [(-x,z) for x,z in reversed(xy[:-1])]
        return [(u+x*r,s*w,z+(r-.542)*min(1.,max(0.,(z-.52)/.46))) for x,z in xy]
    inside, lip = path(tub,.542), path(W+.012,.542)
    edge = path(W,.583)
    _strip(inside,lip,'2b2f33')
    _strip(lip,edge,SEAL,smooth=True)
    _strip(edge[1:-1],[(x,s*W,SILL) for x,_,_ in edge[1:-1]],SKY)
    # Floor and wheel tub close inside the arch without crossing the tyre.
    _side(s,u-.583,u+.583,.235,1.093,'45494b',tub)
    for x in (u-.583,u+.583):
        quad((x,s*tub,.267),(x,s*W,.267),(x,s*W,1.093),(x,s*tub,1.093),'373e44')
    quad((u-.583,s*tub,1.093),(u+.583,s*tub,1.093),
         (u+.583,s*W,1.093),(u-.583,s*W,1.093),SHELL)


def _skirts(s):
    """The two door openings are cut into the left body skin only."""
    for u in AXLES:
        _arch(s,u)
    a,b=AXLES
    runs=[(BACK,-3.80,SKY),(-3.80,a-.583,SKY),(a+.583,-.48,AQUA),(.68,b-.583,CYAN)]
    if s<0:
        runs.extend(((-.48,.68,AQUA),(b+.583,FRONT,SKY)))
    else:
        runs.extend(((b+.583,3.805,SKY),(4.875,FRONT,SKY)))
    for left,right,paint in runs:
        quad((left,s*W,_low(left)),(right,s*W,_low(right)),
             (right,s*W,SILL),(left,s*W,SILL),paint)
        if right-left>.35:
            _side(s,left,right,.692,.701,'345671',W+.004)
    # Layers of the blue globe wrap, cut off by the centre door.
    for j in range(18):
        x0,x1=.68+.062*j,.742+.062*j
        c=_blend('1d418d',CYAN,j/17)
        _strip([(x0,s*(W+.001),.267),(x1,s*(W+.001),.267)],
               [(.68+.031*j,s*(W+.001),SILL),(.711+.031*j,s*(W+.001),SILL)],c)
    for u,c in ((-.49,'225dad'),(-.63,'2873bf'),(-.77,'308ad1'),(-.91,'459edb')):
        quad((u-.14,s*(W+.001),.267),(u,s*(W+.001),.267),
             (u+.01,s*(W+.001),SILL),(u-.13,s*(W+.001),SILL),c)
    if s<0:
        _side(s,-.48,.68,.267,SILL,OCEAN,W+.001)
    for pts,c in ((((.682,.382),(.798,.43),(.885,.634),(.981,.662),
                    (1.038,.79),(.976,.766),(.843,.669),(.762,.674),(.682,.57)),'183e86'),
                  (((.929,.267),(1.09,.322),(1.173,.424),(1.043,.395),
                    (.99,.369),(.921,.344)), '1b4792'),
                  (((2.02,.267),(2.29,.267),(2.223,.423),(2.12,.498),(2.11,.389)),'319bd1')):
        kit.cur.add([(u,s*(W+.003),z) for u,z in pts],[tuple(range(len(pts)))],c)
    # The lower rear sash sweeps upward toward the battery service doors.
    for x,z,y,h,c in ((-4.73,1.265,-3.20,.267,'97c749'),
                       (-4.47,1.265,-2.94,.267,'acd45a')):
        quad((x,s*(W+.002),z),(x+.26,s*(W+.002),z),
             (y+.26,s*(W+.002),h),(y,s*(W+.002),h),c)
    _stamp('film_ev',(1.731,s*(W+.009),1.031),.92,.205,(0,s))


def _blend(a,b,t):
    return bytes(round(u+(v-u)*t) for u,v in zip(bytes.fromhex(a),bytes.fromhex(b))).hex()


def _glazing(s):
    def window(a,b,top=LINTEL,lo=SILL,glass=SIDE):
        v=s*W
        _side(s,a,a+.044,lo,top,BLACK)
        _side(s,b-.044,b,lo,top,BLACK)
        _side(s,a+.044,b-.044,lo,lo+.039,BLACK)
        _side(s,a+.044,b-.044,top-.047,top,BLACK)
        l,r=(b-.044,a+.044) if s>0 else (a+.044,b-.044)
        _pane((l,v,lo+.039),(r,v,lo+.039),(r,v,top-.047),(l,v,top-.047),.038,glass)
    _side(s,BACK,-4.35,SILL,LINTEL,BLACK)
    if s>0:
        window(-4.35,-3.055,1.963)
        window(-4.35,-3.055,lo=1.963)
        window(-3.055,-1.926)
        window(-1.926,-.48)
        window(.68,1.945)
        window(1.945,3.505)
        _side(s,3.505,3.805,SILL,LINTEL,BLACK)
        _side(s,4.875,FRONT,SILL,LINTEL,BLACK)
        # The little side matrix is recessed behind the forward window.
        box((2.72,1.164,2.083),(.84,.073,.431),BLACK)
        _stamp('lcd_nankai',(2.72,1.204,2.084),.707,.15,(0,1))
    else:
        # The emergency exit and sliding driver's light are unique to the right.
        cuts=(-4.35,-3.814,-3.164,-1.928,-.57,.74,1.945,3.51)
        for a,b in zip(cuts,cuts[1:]):
            window(a,b)
        for x in (-3.814,-3.164):
            _side(s,x-.007,x+.007,_low(x),SILL,TRIM,W+.007)
        _side(s,-3.56,-3.42,.925,1.087,SEAL,W+.007)
        _side(s,-3.545,-3.44,.948,.961,'b6493e',W+.01)
        for a,b in ((3.51,4.27),(4.27,FRONT)):
            window(a,b,2.127,glass=SCREEN)
            _side(s,a,b,2.127,LINTEL,BLACK)
    _side(s,BACK,FRONT,LINTEL,2.625,BLACK)
    _side(s,BACK,FRONT,2.487,2.503,SMOKE,W+.006)
    _side(s,BACK,FRONT,2.506,2.542,SEAL,W+.006)


def _door(u,front):
    # Glazed folding leaves at the driver and single plug-in sliding leaf
    # amidships. These are closed, with the yellow ramp edge behind the seals.
    r=.535 if front else .58
    a,b=u-r,u+r
    bottom=.355 if front else .274
    top=2.204 if front else 2.318
    _side(1,a,b,bottom,.392,SEAL)
    quad((a,W,_low(a)),(b,W,_low(b)),(b,W,bottom),(a,W,bottom),TRIM)
    _side(1,a,b,top,LINTEL,BLACK)
    _side(1,a+.114,b-.114,top+.028,top+.089,SEAL,W+.007)
    _side(1,a+.142,b-.142,top+.05,top+.068,ALLOY,W+.01)
    for x in (a,b-.042):
        _side(1,x,x+.042,.392,top,SEAL)
    def leaf(l,t,floor):
        y=W-.007
        _side(1,l,l+.038,.392,top,BLACK,y)
        _side(1,t-.038,t,.392,top,BLACK,y)
        _side(1,l+.038,t-.038,.392,floor,BLACK,y)
        _side(1,l+.038,t-.038,top-.046,top,BLACK,y)
        _pane((t-.038,y,floor),(l+.038,y,floor),
              (l+.038,y,top-.046),(t-.038,y,top-.046),.031,SIDE)
        _side(1,l+.022,t-.022,.429,.454,RIM,W-.003)
    if front:
        leaf(a+.042,u,.544)
        leaf(u,b-.042,.544)
        _side(1,u-.009,u+.009,.393,top,SEAL,W+.002)
        for z in (.52,1.09,1.82):
            box((u,W+.005,z),(.053,.012,.069),SMOKE)
        for x in (a+.133,b-.133):
            tube((x,1.155,.692),(x,1.155,1.641),.019,GRIP)
            for z in (.692,1.641):
                tube((x,1.155,z),(x,1.224,z),.019,GRIP)
        # The yellow retractable cord is visible through the entry door.
        for d in (-1,1):
            tube((u+d*.485,1.094,.972),(u,1.094,.934),.009,'d3aa34',6)
    else:
        leaf(a+.042,b-.042,SILL+.027)
        _side(1,a+.059,b-.059,SILL,SILL+.019,RIM,W-.003)
    _side(1,a+.081,b-.081,bottom+.014,bottom+.027,RIM,W+.002)
    # Tiny recessed door jambs keep an unglazed line from opening at grazing angles.
    for x in (a+.042,b-.042):
        quad((x,W-.007,.392),(x,W,.392),(x,W,top),(x,W-.007,top),TRIM)
    for z in (.392,top):
        quad((a+.042,W,z),(b-.042,W,z),(b-.042,W-.007,z),(a+.042,W-.007,z),TRIM)


def _roof():
    # Along-body stations follow the fairing line on the ISUZU side view.
    # Black shoulder, rounded pool-blue crown and dark modules above it.
    profile=[(BACK,2.698,2.808),(-.46,2.698,2.808),(-.22,2.701,2.829),
             (.07,2.798,2.991),(.34,2.946,3.119),(.61,3.024,3.180),
             (.93,3.054,3.211),(4.02,3.054,3.211),(4.32,3.049,3.19),
             (4.56,2.980,3.114),(4.755,2.839,3.006),(FRONT,2.704,2.846)]
    for s in (-1,1):
        rows=[[(x,s*W,2.625),(x,s*W,z),(x,s*1.219,z+(h-z)*.48),
               (x,s*1.183,z+(h-z)*.81),(x,s*1.110,h-.012),(x,s*.986,h)]
              for x,z,h in profile]
        _roll([r[:2] for r in rows],BLACK)
        _roll([r[1:] for r in rows],SKY)
        _stamp('film_electric',(2.626,s*(W+.006),2.842),2.28,.315,(0,s))
    for (x,z,h),(u,q,k) in zip(profile,profile[1:]):
        quad((x,-.986,h),(u,-.986,k),(u,.986,k),(x,.986,h),SKY)
    # Curved shoulders of the three battery covers, rear A/C and charge duct.
    for a,b,base,height,w in ((.984,1.933,3.211,HEIGHT,.948),
                              (1.953,2.904,3.211,HEIGHT,.948),
                              (2.924,3.892,3.211,HEIGHT,.948),
                              (-2.286,-.472,2.808,3.094,.970),
                              (-4.80,-3.946,2.808,3.073,.826)):
        rows=[]
        for z,dx,dy in ((base,.0,.0),(height-.055,.03,.012),
                        (height-.016,.055,.048),(height,.109,.083)):
            rows.append([(x,y,z) for x,y in ((a+dx,-w+dy),(b-dx,-w+dy),
                                                (b-dx,w-dy),(a+dx,w-dy))])
        for r,t in zip(rows,rows[1:]):
            _strip(r,t,TRIM,True,True)
        quad(*rows[-1],BLACK)
    for y in (-.397,.397):
        tube((-1.38,y,3.094),(-1.38,y,3.112),.357,SMOKE,20,caps=(False,True))
        tube((-1.38,y,3.112),(-1.38,y,3.117),.322,SEAL,20,caps=(False,True))
        for k in range(-4,5):
            box((-1.38+.066*k,y,3.128),(.023,2*(.316**2-(.066*k)**2)**.5,.018),TRIM)
    for y in (-.57,.57):
        box((-3.116,y,2.85),(1.66,.106,.084),SMOKE,caps=(False,True))


def _end(d,v,z,lift=0.):
    """Return the glazing toward the side tangent, including windscreen rake."""
    x = 5.225-.081*max(0.,z-SILL) if d>0 else -5.243
    t = min(1.,max(0.,(abs(v)-1.004)/(W-1.004)))
    flat = x-d*.039*min(1.,v*v)
    return (flat+((FRONT if d>0 else BACK)-flat)*(1-(1.-t*t)**.5)+d*lift,v,z)


def _caps():
    across=(-W,-1.226,-1.214,-1.184,-1.131,-1.072,-1.002,-.86,-.68,
            -.46,-.232,0.,.232,.46,.68,.86,1.002,1.072,1.131,1.184,1.214,1.226,W)
    for d in (-1,1):
        front=d>0
        x=FRONT if front else BACK
        # Seal the underside and the two curved roof fillets to the side shell.
        start=_low(x)
        top=2.704 if front else 2.698
        h=2.846 if front else 2.808
        profile=[(start,SKY),(1.208 if front else 2.233,BLACK),
                 (1.284 if front else 2.257,SCREEN if front else BLACK),
                 (2.344,BLACK),(top,SKY)]
        for (a,col),(b,_) in zip(profile,profile[1:]):
            l=[_end(d,v,a) for v in across]
            r=[_end(d,v,b) for v in across]
            if col==SCREEN:
                _strip(l[4:-4],r[4:-4],SCREEN,smooth=True)
                _strip(l[:5],r[:5],BLACK,smooth=True)
                _strip(l[-5:],r[-5:],BLACK,smooth=True)
            else:
                _strip(l,r,col,smooth=True)
        base=[_end(d,v,start) for v in across]
        kit.cur.add(base,[tuple(range(len(base)))],'404447')
        # The innermost cap ring ties into the longitudinal roof mesh.
        previous=[_end(d,v,top) for v in across]
        for w,z,dx in ((1.219,top+(h-top)*.48,.018),(1.183,top+(h-top)*.81,.049),
                       (1.110,h-.012,.093),(.986,h,.126)):
            ring=[]
            for v in across:
                u=v*w/W
                q=_end(d,v,z)
                ring.append((q[0]-d*dx*(1.-(v/W)**8),u,z))
            _strip(previous,ring,SKY,smooth=True)
            previous=ring
        # A concave tangent at each corner needs a separate top strip.
        seam=[(x,v,h) for _,v,_ in previous[1:-1]]
        _strip(previous[1:-1],seam,SKY)
        kit.tri(previous[0],previous[1],seam[0],SKY)
        kit.tri(previous[-2],previous[-1],seam[-1],SKY)
        face=1 if front else -1
        px=d*(LENGTH/2)
        box((px-d*.024,0,.485 if front else .603),(.044,.464,.239),SEAL)
        _stamp('film_plate',(px,0,.485 if front else .603),.44,.22,(face,0))
        if front:
            # Deep black display reveal with the older person's and wheelchair signs.
            box((5.120,0,2.535),(.064,1.991,.332),SEAL)
            _stamp('lcd_nankai',(5.156,0,2.544),1.35,.285,(1,0))
            _stamp('film_evfront',(5.239,0,.908),.78,.164,(1,0))
        else:
            _stamp('lcd_nankai',(-5.250,0,2.493),1.026,.218,(-1,0))
            box((-5.25,0,2.322),(.016,.411,.031),'8a212c')


def _stroke(points,diam,mat,at):
    """Mitred strip. Adjacent portions share their end cuts."""
    closed=points[0]==points[-1]
    normals=[kit.unit((z-h,v-u)) for (u,z),(v,h) in zip(points,points[1:])]
    a,b=[],[]
    for j,(x,y) in enumerate(points[:-1] if closed else points):
        prev=normals[j-1] if j or closed else normals[0]
        nxt=normals[min(j,len(normals)-1)]
        k=diam*.5/(1+prev[0]*nxt[0]+prev[1]*nxt[1])
        dx,dy=kit.mul(kit.add(prev,nxt),k)
        a.append(at(x+dx,y+dy))
        b.append(at(x-dx,y-dy))
    _strip(a,b,mat,closed)


def _outline(d,pts,diam,mat,lift=.007):
    _stroke(pts,diam,mat,lambda v,z:_end(d,v,z,lift))


def _headlights():
    """Individual swept DRLs, projectors and chrome fog lamp rings."""
    for s in (-1,1):
        def reflector(nodes,col,off):
            coords=[(5.205+off-(v-1.0)*.143,s*v,z) for v,z in nodes]
            kit.cur.add(coords,[tuple(range(len(coords)))],col)
            if col==SEAL:
                _strip([_end(1,s*v,z,-.006) for v,z in nodes],coords,TRIM,True)
        reflector(((.849,.515),(.958,.971),(1.002,1.031),(1.135,1.135),
                   (1.158,1.134),(1.158,.476),(1.121,.422),(1.066,.399),(.993,.397)),SEAL,.010)
        reflector(((.882,.665),(.972,.947),(1.024,1.018),(1.132,1.088),
                   (1.132,.968),(1.009,.889)),RIM,.017)
        reflector(((.926,.768),(.984,.957),(1.122,1.058),(1.122,.988),
                   (1.008,.921)), 'e8eee9',.021)
        reflector(((.885,.605),(.908,.713),(1.129,.739),(1.129,.599)),SMOKE,.021)
        reflector(((.883,.568),(.889,.591),(1.138,.594),(1.136,.569)),RIM,.024)
        for v,z,r in ((1.041,.483,.062),(.981,.657,.041)):
            u=5.205-(v-1.0)*.143
            for offset,length,rad,mat in ((.016,.037,r*1.38,BLACK),(.037,.042,r,RIM),
                                          (.042,.046,r*.805,SMOKE),(.046,.049,r*.606,'dae4e3')):
                tube((u+offset,s*v,z),(u+length,s*v,z),rad,mat,12,caps=(False,True))
        _outline(1,[(s*v,h) for v,h in ((.869,1.189),(.832,1.094),(.764,.842),
                                         (.734,.771),(.692,.709),(.622,.674),(.535,.655),
                                         (.349,.648),(.175,.645),(0,.645))],.010,TRIM)
        _outline(1,[(s*.57,.651),(s*.517,.366)],.009,TRIM)
        _outline(1,[(s*v,z) for v,z in ((.268,.582),(.443,.582),(.451,.553),
                                         (.436,.441),(.267,.441),(.257,.545),(.268,.582))],.005,SMOKE)
        # Wiper arms mount at the lower gasket, with blades parked upright.
        shaft=_end(1,s*.539,1.240,.021)
        tip=_end(1,s*.079,1.695,.033)
        beam(shaft,tip,.023,.024,BLACK)
        beam(_end(1,s*.481,1.240,.026),_end(1,s*.064,1.662,.033),.015,.014,SMOKE)
        beam(_end(1,s*.101,1.347,.038),_end(1,s*.038,2.074,.038),.021,.020,SEAL)
        # Inset rear hatch contour and two rows of individual coloured lenses.
        _outline(-1,[(s*v,h) for v,h in ((1.023,2.233),(.887,1.354),(.825,1.081),
                                          (.754,.953),(.651,.865),(.542,.837),(0,.827))],.013,TRIM)
        box((-5.204,s*1.018,.820),(.078,.292,.153),SEAL)
        for i in range(2):
            for j in range(5):
                v=s*(.918+.049*j)
                c='b9222b' if i==1 else 'b65d2c' if j>2 else RIM
                box((-5.251,v,.789+.063*i),(.014,.038,.044),c)
    # Segmented globe behind the white Nankai lettering. Each curved strip
    # follows the nose skin, with a solid centre matching the logo panel.
    def row(s,t):
        return [_end(1,s*(.395+u*t),z,.004)
                for u,z in ((.135,.655),(.254,.779),(.298,.987),(.23,1.204))]
    for s in (-1,1):
        for j in range(15):
            _strip(row(s,j/15),row(s,(j+1)/15),_blend(OCEAN,AQUA,j/14))
    middle=[_end(1,0,z,.004) for z in (.655,.779,.987,1.204)]
    _strip(row(-1,0),middle,OCEAN)
    _strip(middle,row(1,0),OCEAN)
    box((5.242,0,.68),(.018,.321,.083),SEAL)
    box((-5.244,.136,1.252),(.017,.179,.159),AQUA)
    box((-5.255,.073,1.251),(.012,.026,.073),BLACK)


def _mirrors():
    for s in (-1,1):
        # The passenger mirror projects ahead. The driver's mirror hangs
        # outside the sliding panel, less prominent in the approach view.
        x=5.479 if s>0 else 4.948
        y=s*1.422
        beam((4.799,s*1.219,2.619),(x-.066,y,2.61),.079,.073,SEAL)
        beam((x-.066,y,2.61),(x,y,2.536),.068,.068,BLACK)
        tube((x,y,2.542),(x+.003,y,2.02),.022,SEAL)
        for h,k,w in ((2.256,.145,.143),(2.034,.281,.180)):
            def frame(dx,dr):
                r,t=w*.5-dr,k*.5-dr
                return [(x+dx,y+a,h+b) for a,b in ((.66*r,t),(-.66*r,t),
                    (-r,t-.024),(-r,-t+.024),(-.66*r,-t),(.66*r,-t),(r,-t+.024),(r,t-.024))]
            top=frame(.052,.016)
            front=frame(-.037,.016)
            _strip(frame(.027,0.),top,'e1e5e2',True,True)
            _strip(frame(-.022,0.),frame(.027,0.),'e1e5e2',True,True)
            _strip(frame(-.022,0.),front,TRIM,True,True)
            kit.cur.add(top,[tuple(range(8))],'e1e5e2')
            kit.cur.add(front,[tuple(range(8))],'metal:849ca6')
        if s>0:
            beam((x+.036,y,2.201),(x+.046,1.155,2.276),.016,.016,BLACK)
            tube((x+.044,1.155,2.276),(x+.057,1.155,2.268),.092,RIM,12)
            tube((x+.032,1.155,2.285),(x+.044,1.155,2.276),.084,'metal:79939f',12)


def _rolling():
    # Share the fleet's loaded contact section. Its auxiliary axle metadata
    # is consumed locally because these hubs have a black EV-specific insert.
    _tyres(_frame(0,0,0,0),AXLES,True,2,radius=RADIUS,width=.275,
           faces=(1.2015625,1.173875))
    del kit.cur.axles
    for x in AXLES:
        tube((x,-.792,.434),(x,.792,.434),.128,'2c3134',10)
    # Low chassis members. The manufacturer's 145 mm floor clearance is
    # maintained even on the reinforcing crossmembers.
    box((.369,0,.225),(8.008,1.214,.113),'272c31')
    for u in (-2.77,-1.33,2.214,3.687):
        box((u,0,.182),(.138,1.787,.074),'373c3f')


def _hubs():
    z=RADIUS*cos(pi/24)
    for u,face in zip(AXLES,(1.2015625,1.173875)):
        rear=u<0
        for s in (-1,1):
            def ring(r,dy,n=24):
                return [(u+r*cos(j*2*pi/n),s*(face+dy),z+r*sin(j*2*pi/n)) for j in range(n)]
            for r,t,h,k,c in ((.298,.003,.279,.018,ALLOY),(.279,.018,.263,.013,RIM),
                              (.263,.013,.246,-.028 if rear else .012,ALLOY)):
                _strip(ring(r,t),ring(h,k),c,True,True)
            # Dished rear and outward front hubs sit inside the rolled rim.
            y=-.028 if rear else .012
            _strip(ring(.246,y),ring(.147,y+.007),SMOKE if rear else 'metal:c9cccc',True,True)
            _strip(ring(.147,y+.007),ring(.113,y+.020),ALLOY,True,True)
            tube((u,s*(face+y+.018),z),(u,s*(face+y+.026),z),.115,BLACK,16,caps=(False,True))
            for i in range(10):
                a=i*pi/5
                if not rear:
                    x,h=u+.206*cos(a),z+.206*sin(a)
                    tube((x,s*(face+y+.002),h),(x,s*(face+y+.008),h),.036,SEAL,8,caps=(False,True))
                a+=pi/10
                x,h=u+.133*cos(a),z+.133*sin(a)
                tube((x,s*(face+y+.008),h),(x,s*(face+y+.025),h),.014,SMOKE,6,caps=(False,True))


def _linework():
    # Recessed vent and catches in the offside and nearside service panels.
    for s in (-1,1):
        panel=W+.006
        _side(s,-4.921,-4.437,1.907,2.39,SEAL,panel)
        for i in range(9):
            h=1.931+.048*i
            _side(s,-4.906,-4.454,h,h+.011,TRIM,panel+.003)
        for u in (-4.868,-4.539):
            _side(s,u,u+.275,.876,1.208,'468bab',panel)
            _side(s,u+.008,u+.267,.885,1.199,SKY,panel+.002)
            _side(s,u+.056,u+.095,.99,1.095,BLACK,panel+.004)
        for u in (-4.61,-2.788,-1.293,1.803,3.675):
            h=.599 if u<-4 else .475
            tube((u,s*W,h),(u,s*1.238,h),.041,SMOKE,8,caps=(False,True))
            tube((u,s*1.238,h),(u,s*1.242,h),.031,'db8725',8,caps=(False,True))
        for u in (-4.157,-1.098,1.581):
            _side(s,u-.006,u+.006,_low(u),.689,'345671',panel)
        for u in AXLES:
            box((u-.597,s*.984,.311),(.025,.438,.284),SEAL)
        _side(s,3.552,3.717,.871,.993,SMOKE,panel)
        _side(s,3.565,3.704,.881,.983,RIM,panel+.004)
        _side(s,3.579,3.661,.891,.974,SHELL,panel+.005)
    # The small print on the rear service decal is unresolved in the KIX views.
    _side(1,-3.966,-3.331,.81,1.124,'e6e8df',W+.008)
    for k in range(3):
        _side(1,-3.926,-3.445,.875+k*.083,.896+k*.083,SMOKE,W+.010)
    quad(_end(1,-.758,1.035,.011),_end(1,-.453,1.035,.011),
         _end(1,-.453,1.181,.011),_end(1,-.758,1.181,.011),'e8eeee')
    _outline(1,((-.669,1.14),(-.530,1.14)),.013,TRIM,.016)
    _outline(1,((-.657,1.079),(-.476,1.079)),.012,TRIM,.016)
    # Small chrome manufacturer's wordmark in the wiper cowl.
    shapes={'I':((0,1),(0,0)), 'S':((1,1),(0,1),(0,.5),(1,.5),(1,0),(0,0)),
            'U':((0,1),(0,0),(1,0),(1,1)), 'Z':((0,1),(1,1),(0,0),(1,0))}
    for i,ch in enumerate('ISUZU'):
        _outline(1,[(-.087+.046*i+(.031*v-.018 if i else 0),1.23+.035*z)
                    for v,z in shapes[ch]],.007,RIM,.007)
    # Simple vector strokes keep the actual 入/出/口 marks legible without
    # another sign atlas page. With +Y facing the eye, writing runs toward -X.
    for x,entry in ((3.67,True),(-.676,False)):
        _side(1,x-.127,x+.127,1.047,1.237,'eeeeec',W+.007)
        def glyph(points,tint=BLACK,w=.009,extra=0):
            _stroke(points,w,tint,lambda u,z:(x-u,W+.011+extra,z))
        glyph(((.049,1.134),(.049,1.206),(.105,1.206),(.105,1.134),(.049,1.134)))
        if entry:
            glyph(((-.081,1.072),(-.081,1.21),(-.11,1.165)))
            glyph(((-.081,1.21),(-.054,1.165)),extra=.00045)
            glyph(((-.025,1.206),(-.009,1.206),(.006,1.161),(.027,1.129)))
            glyph(((-.007,1.191),(-.018,1.151),(-.034,1.132)),extra=.00045)
        else:
            tube((x+.08,W+.008,1.148),(x+.08,W+.01,1.148),.041,'bd3128',12,caps=(False,True))
            glyph(((-.109,1.148),(-.051,1.148)),SHELL,.012)
            glyph(((-.034,1.156),(-.034,1.131),(.025,1.131),(.025,1.156)))
            glyph(((-.026,1.201),(-.026,1.172),(.019,1.172),(.019,1.201)))
            glyph(((-.004,1.212),(-.004,1.131)),extra=.00045)
    # White accessibility pictograms on the square blue decals at the front.
    for s in (-1,1):
        y=s*.854
        box((5.155,y,2.544),(.009,.216,.252),'1c6bb2')
        def mark(pts,depth):
            _stroke(pts,.012,SHELL,lambda v,z:(depth,y+v,2.544+z))
        if s>0:
            mark(((-.033,.052),(-.017,-.006),(.04,-.006),(.069,-.068)),5.161)
            mark(((-.024,.022),(.022,.022)),5.162)
            mark([(-.014+.055*cos(pi*(.565+i*.16)),-.026+.055*sin(pi*(.565+i*.16)))
                  for i in range(10)],5.163)
            head=-.034
        else:
            mark(((.02,.05),(.017,-.021),(.046,-.083)),5.161)
            mark(((.017,-.021),(-.006,-.077)),5.162)
            mark(((.016,.034),(-.035,-.016),(-.067,-.063)),5.163)
            mark(((-.083,-.05),(-.042,-.05)),5.164)
            head=.02
        tube((5.162,y+head,2.617),(5.169,y+head,2.617),.018,SHELL,9,caps=(False,True))


def _badges():
    # The separate blue 22710 badge and 60 sticker are legible on the
    # 30-12 in both KIX views. The tiny header is left as an impression.
    # https://minamikawachi-busfun.hateblo.jp/entry/2025/11/14/061035
    def ticket(a,b,z,h,color):
        quad(_end(1,a,z,.009),_end(1,b,z,.009),
             _end(1,b,h,.009),_end(1,a,h,.009),color)
    ticket(-.829,-.586,.401,.574,'153d7b')
    _outline(1,((-.789,.545),(-.716,.545)),.009,SHELL,.015)
    digits={'0':((0,.85),(.18,1),(.82,1),(1,.85),(1,.15),
                 (.82,0),(.18,0),(0,.15),(0,.85)),
            '1':((.16,.80),(.58,1),(.58,0)),
            '2':((0,.79),(.15,1),(.84,1),(1,.83),(.96,.61),(0,0),(1,0)),
            '6':((.90,1),(.42,.97),(0,.58),(0,.12),(.18,0),(.82,0),
                 (1,.12),(1,.41),(.82,.53),(.12,.53)),
            '7':((0,1),(1,1),(.33,0))}
    for text,v,z,pitch,h,color,lift in (('22710',-.810,.435,.043,.068,SHELL,.016),
                                         ('60',-.742,1.053,.041,.052,TRIM,.017)):
        for j,ch in enumerate(text):
            pts=[(v+pitch*(j+.68*u),z+h*t) for u,t in digits[ch]]
            _outline(1,pts,.006,color,lift)
    # Sliding centre door: blue sill, yellow ramp lip, flanking caution
    # labels and the blue wheelchair mark at the bottom of the window.
    _side(1,-.474,.675,.272,.331,'21499d',W+.005)
    _side(1,-.295,.484,.345,.365,'e9c46a',W+.006)
    _side(1,-.986,-.815,1.058,1.228,SHELL,W+.008)
    for z in (1.078,1.159):
        _side(1,-.981,-.820,z,z+.033,'a33e42',W+.010)
    _side(1,-.673,-.572,1.356,1.515,SHELL,W+.007)
    _side(1,-.664,-.582,1.371,1.509,'26594d',W+.009)
    _side(1,-.651,-.596,1.398,1.421,SHELL,W+.010)
    _side(1,.693,.854,1.269,1.399,'195595',W+.006)
    def badge(pts,v):
        _stroke(pts,.007,SHELL,lambda x,z:(.772-x,W+v,1.334+z))
    badge(((-.021,.025),(-.011,-.006),(.022,-.006),(.040,-.040)),.008)
    badge([(-.008+.033*cos(pi*(.6+i*.175)),-.01+.033*sin(pi*(.6+i*.175)))
           for i in range(9)],.010)
    tube((.794,W+.007,1.372),(.794,W+.011,1.372),.011,SHELL,8,caps=(False,True))


def _deck():
    # One low, level passenger aisle, split at wheel wells. The islands
    # between the axle stations support the folding seat and two rear pairs.
    rear,front=AXLES
    for a,b,w in ((BACK,-3.80,W),(-3.80,rear-.583,W),(rear-.583,rear+.583,.645),
                  (rear+.583,front-.583,W),(front-.583,front+.583,.824),
                  (front+.583,FRONT,W)):
        low_a,low_b=_low(a),_low(b)
        top=max(a,-4.42)
        quad((top,-w,.38),(b,-w,.38),(b,w,.38),(top,w,.38),'383e47')
        quad((a,-w,low_a),(a,w,low_a),(b,w,low_b),(b,-w,low_b),'2c3338')
    box((-4.704,0,1.430),(.611,2.384,1.911),SHELL)
    box((-.023,0,2.523),(9.846,2.361,.118),SHELL)
    for s in (-1,1):
        # Bright inner lining catches daylight entering through the side glass.
        for a,b in ((BACK,-.48),(.68,3.805)) if s>0 else ((BACK,FRONT),):
            _side(s,a,b,1.094,SILL,SHELL,1.16)
        for u in (-3.055,-1.926,.68,1.945,3.51):
            if s<0 and abs(u+3.055)<.01:
                u=-3.164
            box((u,s*1.19,1.889),(.057,.075,1.22),SHELL)
        box((-.038,s*.541,2.434),(9.026,.121,.047),'c9cacf')
        box((-.038,s*.541,2.404),(8.993,.093,.013),'f3e8cf',caps=(True,False))
    for u,width in zip(DOORS,(1.005,.85)):
        box((u,.941,.383),(width,.541,.006),'c6a33f',caps=(False,True))
        box((u,.94,.387),(width-.081,.447,.003),'454953')
        box((u,1.16,.389),(width,.049,.006),'eab337',caps=(False,True))
    # Raised seat risers stop at the rear axle boxes and leave a clear aisle.
    for s in (-1,1):
        for u in (-3.019,-1.065):
            box((u,s*.737,.55),(.715,.811,.34),TRIM,caps=(False,True))
    box((-4.123,0,.544),(.534,2.22,.328),TRIM,caps=(False,True))


def _seat(d):
    """A local seat and upper grab bar, instanced for both orientations."""
    blue,edge='26487a','355b92'
    def ring(x,h,a,b):
        return [(x+a*i,b*j,h) for i,j in ((-1,-.78),(-.82,-1),(.77,-1),(1,-.77),
                                             (1,.77),(.77,1),(-.82,1),(-1,.78))]
    for bot,top,material in ((ring(.015,.000,.196,.18),ring(.022,.038,.217,.197),TRIM),
                             (ring(.022,.038,.217,.197),ring(.019,.104,.211,.191),blue),
                             (ring(-.152,.072,.057,.182),ring(-.213,.562,.048,.187),blue),
                             (ring(-.213,.562,.048,.187),ring(-.215,.603,.039,.164),edge)):
        _strip(bot,top,material,True,True)
    for r in (ring(.019,.104,.211,.191),ring(-.215,.603,.039,.164)):
        kit.cur.add(r,[(0,1,2,3),(0,3,4,7),(4,5,6,7)],edge)
    for y in (-.143,.143):
        tube((-.224,y,.589),(-.225,y,.648),.014,TRIM,6,caps=(False,False))
    tube((-.225,-.157,.646),(-.225,.157,.646),.014,TRIM,6)
    if d<0:
        kit.cur.v=[(-x,-y,z) for x,y,z in kit.cur.v]


def _places():
    for u in (1.969,1.242):
        for v in (-.943,-.534,.92):
            yield u,v,.711,1
    for u in (.507,-.227):
        yield u,-.918,.711,1
    for s in (-1,1):
        for v in (.535,.938):
            yield -1.071,s*v,.72,1
            yield -3.013,s*v,.72,-1
    for i in range(-2,3):
        yield -4.096,i*.424,.708,1


def _cabin():
    for x,y,z,d in _places():
        if x>=-.3:
            tube((x,y,.38),(x,y,z),.03,SMOKE,6,caps=(False,False))
    for s in (-1,1):
        tube((-4.198,s*.52,2.156),(3.613,s*.52,2.156),.02,RIM)
        for u in (-3.665,-1.53,.93,2.854):
            tube((u,s*.52,2.156),(u,s*.52,2.468),.021,SHELL)
        for x in (-3.285,-.782,.96,2.278,3.571):
            v=.312 if x<0 else .619
            # Share rings along each bend so the tube never intersects
            # itself. Stand the forward posts in the floor beside the tub.
            rails=[]
            for y,z in ((v,.38),(v,1.746),(v+(.52-v)*.085,1.809),
                        (.52,2.13),(.52,2.155)):
                rail=[(x+.017*cos(i*2*pi/8),s*y+.017*sin(i*2*pi/8),z) for i in range(8)]
                rails.append(rail+[rail[0]])
            _roll(rails,GRIP)
            box((x+.022,s*v,1.585),(.043,.066,.096),'e2b644')
            box((x+.048,s*v,1.585),(.014,.042,.051),'ac3b22')
        for i in range(15):
            x=-3.09+.424*i
            if s>0 and abs(x-.10)<.62:
                continue
            v=s*.52
            box((x,v,2.082),(.036,.023,.164),'c9c9c3')
            # A continuous white hand ring, separated from the support rail.
            a,b=[],[]
            for j in range(10):
                angle=2*pi*j/10
                a.append((x+.074*cos(angle),v,1.938+.081*sin(angle)))
                b.append((x+.056*cos(angle),v,1.938+.063*sin(angle)))
            _strip(a,b,SHELL,True)
    for u in (-.662,.853):
        box((u,.871,1.046),(.029,.524,.63),'glass:97afba')
        tube((u,.603,.38),(u,.603,1.41),.019,GRIP,caps=(False,True))
        tube((u,.603,1.41),(u,1.175,1.41),.019,GRIP)
    for s in (-1,1):
        for u in (-2.44,-1.646):
            tube((u,s*.819,1.09),(u,s*.819,1.212),.02,RIM)
        tube((-2.44,s*.819,1.212),(-1.646,s*.819,1.212),.018,RIM)
    # Right hand drive. A grey console, pair of displays, steering column
    # and wheel are visible behind the clear nose and the entrance glass.
    box((4.213,-.672,.508),(1.284,.932,.256),TRIM,caps=(False,True))
    box((4.788,-.397,.887),(.305,1.585,.812),TRIM)
    box((4.769,-.379,1.339),(.397,1.523,.115),SMOKE)
    box((4.030,-.693,.781),(.344,.354,.297),BLACK)
    box((4.025,-.693,.962),(.478,.468,.11),'295688')
    beam((3.834,-.693,1.003),(3.765,-.693,1.701),.456,.107,'274c7e')
    tube((4.728,-.701,.88),(4.457,-.701,1.411),.052,TRIM)
    wheel=[(4.457+.204*cos(i*pi/9),-.701+.237*sin(i*pi/9),1.411+.112*cos(i*pi/9))
           for i in range(18)]
    for a,b in zip(wheel,wheel[1:]+wheel[:1]):
        tube(a,b,.021,BLACK,6,caps=(False,False))
    for i in (4,9,14):
        beam((4.457,-.701,1.411),wheel[i],.034,.021,BLACK)
    box((4.457,-.701,1.411),(.104,.107,.06),BLACK)
    for v in (-1.031,-.224):
        box((4.664,v,1.449),(.066,.193,.134),BLACK)
        box((4.626,v,1.449),(.011,.167,.111),'30435b')
    tube((4.694,.363,.385),(4.694,.363,1.595),.023,GRIP)
    tube((4.694,.363,1.595),(4.918,.363,1.595),.023,GRIP)
    box((4.855,.159,2.157),(.048,.283,.175),TRIM)
    tube((4.855,.159,2.232),(4.855,.159,2.472),.018,SMOKE)


def _shell():
    for s in (-1,1):
        _skirts(s)
        _glazing(s)
    for i,u in enumerate(DOORS):
        _door(u,bool(i))
    _roof()
    _caps()
    _mirrors()
    _headlights()
    _deck()
    _rolling()


def _close():
    _linework()
    _badges()
    _hubs()


def _collision(p,z):
    # In cardinal bays this is one body rectangle and two small mirrors.
    # For arbitrary headings bound the oriented rectangle in thin slices,
    # avoiding an invisible solid across the full diagonal bounding box.
    def hull(a,b,c,d):
        pts=[p(x,y,0) for x,y in ((a,c),(b,c),(b,d),(a,d))]
        xs,ys,_=zip(*pts)
        if abs(sin(2*p.angle))<1e-7:
            kit.block(min(xs),min(ys),max(xs),max(ys),z)
            return
        axis=int(abs(cos(p.angle))<abs(sin(p.angle)))
        lo,hi=min((xs,ys)[axis]),max((xs,ys)[axis])
        count=ceil((hi-lo)/.112)
        for j in range(count):
            start=lo+j*(hi-lo)/count
            end=lo+(j+1)*(hi-lo)/count
            edges=[pt[1-axis] for pt in pts if start<=pt[axis]<=end]
            for q,r in zip(pts,pts[1:]+pts[:1]):
                for t in (start,end):
                    if min(q[axis],r[axis])<t<max(q[axis],r[axis]):
                        f=(t-q[axis])/(r[axis]-q[axis])
                        edges.append(q[1-axis]+(r[1-axis]-q[1-axis])*f)
            low,high=min(edges),max(edges)
            kit.block(*((low,start,high,end) if axis else (start,low,end,high)),z)
    hull(-LENGTH/2,LENGTH/2,-WIDTH/2,WIDTH/2)
    hull(4.88,5.03,-1.517,-1.238)
    hull(5.40,5.56,1.306,1.517)


def coach(x,y,z,yaw=0):
    """Place the vehicle centre on a level road z. Yaw is radians, +X to +Y.

    Passenger side faces +Y at zero yaw. Closed doors, no interior walk
    or transfer. Repeated calls at equal headings instance all parts.
    """
    previous=kit.cur
    angle=yaw%(2*pi)
    c,s=cos(angle),sin(angle)
    p=_frame(x,y,angle,z)
    base='busgate.coach.erga.'+str(round(angle*1e7))+'.'
    def place(label,make,far,point):
        name=base+label
        if name not in kit._meshes:
            kit.prototype(name)
            make()
            kit.cur.v=[(u*c-v*s,u*s+v*c,h) for u,v,h in kit.cur.v]
        kit.duplicate(name,point,far)
    try:
        place('body',_shell,236,(x,y,z))
        place('fittings',_close,57,(x,y,z))
        place('cabin',_cabin,79,(x,y,z))
        for u,v,h,d in _places():
            place('seat'+str(d),lambda:_seat(d),79,p(u,v,h))
        _collision(p,z)
    finally:
        kit.cur=previous
