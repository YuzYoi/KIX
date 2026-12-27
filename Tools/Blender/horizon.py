"""Exterior sightlines beyond T1. Call after island.build().

Osaka FY2024 pp.4–5, figs.1-1/2, KIX 2024 p.4 and grounds set the order:
+Y faces runway A and the mainland, -Y faces island II across the channel.
-X is the link-bridge end. bridge_3/5, rpbw00/03 and daas00 inform the low
relief and breaks in the skyline. takenaka01, rpbw02 and obayashi02/03
inform the paved service strips and low sheds. All terrain profiles, coastal
blocks, ancillary footprints and colours are visual estimates, not surveyed
features. Distances use metres. Heights below are relative to the site slab.
"""
from math import sin, cos, pi, radians, tan
from random import Random

import kit
from kit import batch, box, quad, tri
from station import G
from streetside import bed, fan, spray
from gate_layout import GATES
from control import (_fillet, _ribbon, _turf, TX, TY, CARGO_HALLS,
                     LANDSIDE_SHEDS, T2_HALLS, T2_LOTS, TOWER_LOTS, TANKS,
                     LINKS, CHANNEL, RAMP, BRIDGE_SPANS, ISLANDS, borders,
                     bridge_point, B_FREIGHT)

SEA = -8.38                         # top of station.site's water
LINE = 'D9DAC9'
INK = '404F58'
ROOF = 'B9C2C1'
ALLOY = '8B999D'


def _pad(x,y,w,d,h,tint):
    a,b = x-w*.5,x+w*.5
    c,e = y-d*.5,y+d*.5
    z = G+h
    quad((a,c,z),(b,c,z),(b,e,z),(a,e,z),tint)


def _mass(x,y,w,d,base,top,tint,roof=None, *,fall=0.):
    """Closed sides and roof. The underside always meets solid ground."""
    a,b = x-w*.5,x+w*.5
    c,e = y-d*.5,y+d*.5
    p,q = G+base,G+top
    kit.cur.add(((a,c,p),(b,c,p),(b,e,p),(a,e,p),
                 (a,c,q),(b,c,q-fall),(b,e,q-fall),(a,e,q)),
                ((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)),tint)
    if roof:
        kit.cur.m[-1] = roof


# Approximate tower angles (degrees from +Y, degrees above the eye).
# 出典：国土地理院「標高タイル DEM10B」をもとに作成
# https://maps.gsi.go.jp/development/demtile.html
# PDL 1.0: https://www.gsi.go.jp/kikakuchousei/kikakuchousei40182.html
# Read off a few peaks and saddles from the angular skyline, using a
# 141.55 degree bearing for +Y. Horizontal distances are shortened to
# keep the silhouettes within the atmospheric pass. Valleys, near folds
# and vegetation are reconstructed; this is not a georeferenced DEM.
def _ridge(knots,run,tint,seed,step=.14):
    """Connected slopes with a meandering crest and branching spurs."""
    rng=Random(seed)
    profile=[]
    def subdivide(a,h,b,k):
        if b-a<step*1.43:
            profile.append((a,h))
            return
        t=rng.uniform(.44,.56)
        spread=min(.093,.038*(b-a)**.65)*min(1.,max(.19,(h+k)*.66+.18))
        v=h+(k-h)*t+rng.uniform(-spread,spread)
        q=a+(b-a)*t
        subdivide(a,h,q,v)
        subdivide(q,v,b,k)
    for p,q in zip(knots,knots[1:]):
        subdivide(*p,*q)
    profile.append(knots[-1])
    # One batch per sector. A narrow lens looking across the bay no
    # longer submits both directions of a ridge or the entire coastline.
    verts,faces=[],[]
    start=0
    # Keep each radial line monotone in both altitude and range. Adjacent
    # seams share normals, even on the flanks facing away from the sun.
    for i,(bearing,alt) in enumerate(profile):
        a=radians(bearing)
        u,v=sin(a),cos(a)
        broad=sin(11*a+seed)+.48*cos(36*a+seed)
        spur=sin(43*a+2.1*broad)+.66*cos(91*a+seed)+.31*sin(232*a+1.3*broad)
        fan=sin(68*a+1.7*spur)+.65*cos(127*a+seed)+.52*sin(296*a+seed)
        r=run*(1.+.031*broad+.0048*spur)
        base=SEA-2
        z=max(.32,80.65+r*tan(radians(alt))-base)
        for t,l in ((.813+.017*fan,0.),(.912+.016*spur,.51+.067*fan),
                    (.963+.009*fan,.803+.043*spur),(1.,1.)):
            verts.append((TX+r*t*u,TY+r*t*v,G+base+l*z))
        if i>start:
            for j in range(len(verts)-8,len(verts)-5):
                faces.append((j,j+4,j+5,j+1))
            if bearing-profile[start][0]>=49. or i==len(profile)-1:
                batch('island.horizon.range.%d.%d'%(seed,start),24500)
                kit.cur.add(verts,faces,tint,len(faces))
                verts,faces,start=verts[-4:],[],i


def _ranges():
    # South and east. The Izumi chain rises in several receding layers.
    # Keep the steeper shoulder near 39 degrees and the low saddle behind
    # the runway to the south-west separate from the coastal hills.
    _ridge(((-70,-.33),(-62,.37),(-59,.68),(-55,1.02),(-53,.71),
            (-50,1.24),(-49,1.28),(-46,1.06),(-44,.81),(-41,.9),
            (-39,1.29),(-36,1.49),(-33,1.77),
            (-29,1.66),(-24,2.04),(-21,1.84),(-19,1.9),(-13,1.56),
            (-11,1.21),(-8,1.42),(-4,1.18),(4,.91),(13,.97),(16,.8),
            (21,1.08),(27,.96),(33,.72),(45,.38),(53,-.35)),
           16300,'688084',463,.207)
    _ridge(((-54,-.44),(-46,.4),(-44,.59),(-40,.23),(-35,.56),
            (-30,.86),(-25,.63),(-20,1.04),(-16,1.49),(-11,1.23),
            (-8,1.45),(-6.6,1.61),(-5,1.40),(-2,1.25),(0,1.45),
            (1,1.34),(2,1.44),(3,1.32),(5,1.41),(7,1.37),(11,.73),
            (12,.98),(16,.75),(21,1.16),(23,.83),(26,.68),(30,1.04),
            (33,.98),(35,.88),(36,1.05),(38,1.23),(39.5,1.47),
            (41,1.31),(43,1.13),(44.6,.93),(48,1.18),(50.3,1.3),
            (52,1.06),(53.5,1.16),(55,.98),(56,.66),(59,.89),(61,.63),
            (63,.6),(65,.29),(69,.17),(72,.21),(77,.36),(79,.42),
            (82,.24),(85,-.26)),
           12600,'455F5C',173,.116)
    _ridge(((-32,-.49),(-25,-.07),(-20,.13),(-15,.26),(-11,.4),
            (-8,.84),(-5,.53),(-2,.59),(3,.87),(8,.66),(11,.25),
            (16,.71),(20,.49),(24,.39),(31,.51),(34,.41),(37,.6),
            (39,.88),(40.7,.68),(43,.54),(45,.67),(47,.43),(52,.6),
            (55,.29),(59,.24),(61,.39),(66,.06),(73,-.6)),
           10300,'394F3F',240,.183)
    # Across Osaka Bay keep the channels between islands. The low
    # shoulder of Awaji ends short of Akashi; Rokko rises behind Kobe.
    _ridge(((86,-.28),(89,-.11),(93,-.25),(97,.37),(100,.55),
            (103,.39),(105,.23),(107,-.043),(114,.03),(116,.28),
            (119,.24),(121,.07),(127,.03),(129,.03),(131,-.18)),
           18900,'495E6F',821,.275)
    _ridge(((130,-.33),(136,.27),(138,.32),(141,.47),(144,.66),
            (146,.51),(149,.2),(153,.08),(158,.23),(161,.26),
            (164,.16),(165,.25),(168,.08),(169,-.34)),
           15600,'425D6B',408,.206)
    _ridge(((176,-.34),(182,.0),(185,-.07),(191,.07),(196,.19),
            (201,.46),(205,.43),(210,.51),(213,.87),(216,.96),
            (219,1.08),(222,1.05),(225,.74),(230,.17),(234,.12),
            (236,-.07),(239,.14),(241,.21),(243,.33),(244,.36),
            (245,.18),(246,.04),(248,-.35)),
           17300,'496478',584,.154)
    _ridge(((-99,-.32),(-93,.02),(-88,.16),(-85,.36),(-81,.28),
            (-79,.35),(-74,.03),(-71,.06),(-68,.08),(-66,.35),
            (-64,.22),(-61,.53),(-57,.77),(-49,-.3)),19100,'546C7A',190,.21)
    batch('island.horizon.bay',24500)
    # Extend the station.site water plane out to the distant shore.
    def corner(j,r):
        return ((-1,1,1,-1)[j%4]*r,(-1,-1,1,1)[j%4]*r,G+SEA)
    for i in range(4):
        quad(corner(i,7700),corner(i,23000),corner(i+1,23000),corner(i+1,7700),'5A98AE')


def _coastal_block(x,y,w,d,h,rng,deep):
    """Varied stepped roofs and returns on the Izumisano–Sennan frontage."""
    wall=rng.choice(('687983','8B8880','9BA3A5','85918B','64777D','959B9B'))
    cap=rng.choice(('96A3A7','BAB9AF','899996','9FA8A3'))
    dark=rng.choice(('3F555A','4D626E','536064','394E5C'))
    _mass(x,y,w,d,.76,h,wall,cap)
    v=y-d*.5-.03
    if deep and h<22:
        return
    # A parapet return, lift head or monitor breaks the roofline.
    if w>48. or h>27:
        _mass(x+rng.uniform(-.29,.29)*w,y,w*rng.uniform(.13,.32),d*.53,
              h,h+rng.uniform(1.84,5.52),rng.choice((wall,dark)),cap)
    n=min(8,int(h/5.1))
    if h<18 and w>52:
        n=1
    for i in range(n):
        z=h-(i+1)*(h-2.)/(n+.27)
        a,b=x-.435*w,x+.435*w
        quad((a,v,G+z),(b,v,G+z),(b,v,G+z+2.3),(a,v,G+z+2.3),dark)
    if not deep and w>76:
        _mass(x-.21*w,v-4,w*.49,9.,.6,min(7.,h*.53),'536570','9CA4A3')


def _waterfront(a,b,c,d,rng):
    """Inland street, port, promenade and pines at different distances."""
    def coast(x):
        return b+(d-b)*(x-a)/(c-a)
    # Clusters are denser behind the station. Leave the bridge, hotels,
    # Tajiri harbour and the sweep of the beach front open.
    for back in (True,False):
        left=a+3.
        while left<c-25:
            w=min(c-left-1.,rng.uniform(25.,104. if back else 118.))
            u=left+.5*w
            dep=rng.uniform(27.,69.)
            base=max(coast(left),coast(left+w))
            y=base+(.5*dep+rng.uniform(510.,990.) if back else
                    .5*dep+rng.uniform(126.,323.))
            left+=w+rng.uniform(7.,55. if back else 82.)
            if back:
                dense=abs(u+1200)<2350
                h=9.+rng.random()**2*(55. if dense else 36.)
            else:
                if -2420.<u< -1350. or -968.<u< -104. or abs(u-2360)<230: continue
                h=rng.uniform(8.1,18.3)
            _coastal_block(u,y,w,dep,h,rng,back)
    # White stone beach and the dark pine windbreak, separated from the
    # port frontage by the entrance to the fishing harbour.
    beach=-1480<=a< -730 or 770<=a<2900
    if beach:
        quad((a,b,G+1.22),(c,d,G+1.22),(c,d+42,G+1.25),(a,b+42,G+1.25),'C5C2AB')
    v=60. if beach else 24.
    count=max(1,round((c-a)/25.))
    prev=None
    for j in range(count+1):
        u=a+j*(c-a)/count
        y=coast(u)+v
        h=(7.1 if beach else 5.12)+2.11*sin(u*.033)+rng.uniform(-2.1,2.7)
        edge=((u,y-8,G+.91),(u,y,G+h),(u,y+31,G+h*.69))
        if j:
            quad(prev[0],edge[0],edge[1],prev[1],'354E43')
            quad(prev[1],edge[1],edge[2],prev[2],rng.choice(('536647','687753','576B4F')))
        prev=edge


def _tajiri():
    # Tajiri Sky Bridge. PSC project sheet 2010, twin stay planes on a
    # 90 m H-pylon over the deck. The approaches and harbour are inferred.
    # https://www.psc.co.jp/works/pdf/2010.pdf
    x,y=-534.,5489.
    _mass(x,y,338.1,26.3,12.3,14.8,'71828B','B0B3A8')
    for side in (-1,1):
        v=y+side*9.6
        _mass(x,v,5.1,4.3,SEA-.33,104.8,'CDD0C7','B6C4C8')
        for way in (-1,1):
            for i in range(15):
                z=G+44.+4.1*i
                u=x+way*(14.+9.95*i)
                quad((x,v,z-.48),(u,v,G+14.79),(u,v,G+15.47),(x,v,z+.48),'BABBB1')
        _mass(x+side*168.3,y,4.2,23.15,SEA-.25,12.3,'70848B')
        for j in range(6):
            a=x+side*(169.05+36.*j)
            b=a+side*36.
            z=14.8-2.28*j
            kit.beam((a,y,G+z-1.25),(b,y,G+z-3.53),25.,2.5,'70818A')
            if j<5:_mass(b,y,3.2,18.,SEA-.28,z-3.5,'717E7B')
    _mass(x,y,4.47,17.5,79.54,82.72,'AFB9B8')
    # Pale revetments trace the breakwater in front of the bridge.
    for u,width,v in ((-653.,236.,5247.),(-332.,151.,5239.),(-592.,59.,5191.)):
        _mass(u,v,width,7.3,SEA-.5,SEA+4.28,'566874','A3AA9E')
    for u,w,v in ((-768.,8.,5300.),(-258.,6.,5296.),(-616.,8.,5219.)):
        _mass(u,v,w,111.,SEA-.5,SEA+4.1,'566874','939E97')


def _akashi():
    """The bridge in the opening between Awaji and Kobe, seen in clear air."""
    # JB Honshi: 3,911 m overall, 1,991 m centre span, tower top ~300 m.
    # https://www.jb-honshi.co.jp/corp_index/technology/introduction/introduction_akashi.html
    # The distant narrow silhouette uses the same angular compression
    # about the observer as both coastlines. No sub-pixel suspension mesh.
    batch('island.horizon.akashi',23500)
    a=radians(174.3)
    scale=.587
    u,v=TX+16830*sin(a),TY+16830*cos(a)
    def p(x,h):
        return (u-.934*scale*x,v-.356*scale*x,G+80.65+scale*(h-89.-51.))
    # Thin promontories behind both ends meet the abutments and merge
    # into Awaji and Maiko on either side of the narrow strait.
    for s in (-1,1):
        bank=(13,46,68,139,131,151,122,188,95,58,0) if s<0 else (21,35,51,98,87,101,117,153,98,24,0)
        prev=None
        for i,h in enumerate(bank):
            x=s*(1655.+302.*i)
            a,b,_=p(x,h)
            top=(a,b-8-98*i,p(x,h+23.)[2])
            lower=(a,b-8-98*i,G+SEA-.7)
            if i:
                quad(prev[0],lower,top,prev[1],'536978')
            prev=(lower,top)
    prev=None
    for j in range(-24,25):
        x=995.5*j/12 if abs(j)<=12 else (995.5+(abs(j)-12)*80)*(-1 if j<0 else 1)
        r=abs(x)/995.5
        height=92.+205.*r*r if r<=1 else 297.-225.*(r-1.)**.78
        q=p(x,height)
        if prev:
            quad(prev,q,kit.add(q,(0,0,2.64)),kit.add(prev,(0,0,2.64)),'7D929C')
        prev=q
    kit.beam(p(-1955.5,72),p(1955.5,72),18.,8.3,'566E7C')
    for s in (-1,1):
        for dx in (-10.,10.):
            foot=p(995.5*s+dx,0)
            _mass(foot[0],foot[1],7.7,9.,SEA-.5,p(995.5*s,300)[2]-G,'778D94')
        for h in (115.,198.,278.):
            kit.beam(p(995.5*s-10,h),p(995.5*s+10,h),3.7,4.1,'778D94')


def _port():
    # Industrial waterfront at the head of the bay. Narrow, irregular
    # warehouse roofs step down to the seawall; sparse crane silhouettes
    # line the outside of the piers. Their exact locations are illustrative.
    rng=Random(7091)
    for start,end in ((-152,-125),(-124,-108),(-107,-88),(-87,-73)):
        batch('island.horizon.port'+str(-start),20200)
        x=start
        while x<end:
            w=rng.uniform(.042,.267)
            r=rng.uniform(13100.,14100.)+283.*sin(x*.93)
            a,b=radians(x),radians(x+w)
            q=TX+r*sin(a),TY+r*cos(a)
            t=TX+r*sin(b),TY+r*cos(b)
            z=G+rng.uniform(3.,12.)+rng.random()**6*26.
            tint=rng.choice(('71818A','536A77','839297','405969','60747A'))
            quad((*q,G+SEA-.31),(*t,G+SEA-.31),(*t,z),(*q,z),tint)
            if rng.random()<.4:
                height=rng.uniform(3.,8.4)
                quad((*q,z),(*t,z),(*t,z+height),(*q,z+height),'94A49D')
            x+=w+rng.uniform(-.026,.083)
        # Taller fragments are set back behind low warehouses. Roof
        # shoulders matter more than individual windows across the bay.
        for i in range(round((end-start)*1.36)):
            a=radians(rng.uniform(start+.11,end-.14))
            h=rng.uniform(18.,44.)+rng.random()**6*39.
            r=rng.uniform(14400.,15200.)
            w=rng.uniform(5.,17.)
            def pt(dx,z):
                return (TX+r*sin(a)+dx*cos(a),TY+r*cos(a)-dx*sin(a),G+z)
            # Keep adjoining faces coplanar without overlaid decals at 14 km.
            ink=('536A78','607782','74838A','5C707D')[i%4]
            quad(pt(-w,SEA),pt(w,SEA),pt(w,h-3.),pt(-w,h-3.),ink)
            quad(pt(-w,h-3.),pt(w,h-3.),pt(w,h),pt(-w,h),'4B6068')
            p,q=((-1.,.46),(-.45,.19),(.14,.81),(-.56,.73))[i%4]
            cap=h+2.4+.89*(i%5)
            quad(pt(p*w,h),pt(q*w,h),pt(q*w,cap),pt(p*w,cap),'697D86')
            if i%3==1:
                # Put the low stack on the free shoulder of the same roof.
                left,right=(.70,.91) if p<-.70 else (-.91,-.70)
                quad(pt(left*w,h),pt(right*w,h),pt(right*w,h+2.6),pt(left*w,h+2.6),'778A91')
        for i in range(5):
            a=radians(start+(i+rng.uniform(.22,.86))*(end-start)/5.)
            side=rng.choice((-1,1))
            height=rng.uniform(14.,26.)
            reach=rng.uniform(12.,24.)
            luff=rng.choice((0.,0.,.9,5.,12.))
            def p(s,z):
                return (TX+12870*sin(a)+side*s*cos(a),TY+12870*cos(a)-side*s*sin(a),G+z)
            # The narrow edge of the quay sits in front of the first sheds.
            kit.beam(p(-31,SEA+.7),p(32,SEA+.7),6.7,2.8,'526A76')
            for s in (-6.,6.):
                kit.beam(p(s,SEA+1.),p(s,height),2.45,2.16,'726C6B')
            kit.beam(p(-8,height),p(6,height),2.65,2.32,'8D7773')
            kit.beam(p(6,height),p(reach,height+luff),1.71,1.62,'AA8174')
            kit.beam(p(-5,height),p(-1,height+17.),1.65,1.77,'905D4C')
            kit.beam(p(-1,height+17.),p(reach-2,height+luff),1.1,1.2,'7A8284')


def _mainland():
    rng = Random(79036)
    # GSI coastline cuts at Rinku Town and the white beach. Simplify the
    # distant industrial waterfront but retain both bends and the harbour.
    shore = ((-8250,7320),(-6810,6460),(-5060,5660),(-4410,5640),
             (-4010,5170),(-3030,5080),(-2300,4722),(-2180,4647),
             (-2033,4674),(-1508,5240),(-1400,5201),(-800,5337),
             (-620,5399),(-584,5738),(-310,5766),(-257,5402),
             (0,5452),(460,5548),(1490,5356),(2040,5282),(2890,5290),
             (3650,5270),(4920,5560),(5400,5930),(7210,6260),(8150,6880))
    for (a,b),(c,d) in zip(shore,shore[1:]):
        if a in (-8250,-3030,0,2890):
            batch('island.horizon.coast.%d'%a,14000)
        quad((a,b,G+1.),(c,d,G+1.),(c,8060,G+1.),(a,8060,G+1.),'819088')
        quad((a,b,G+SEA-.8),(c,d,G+SEA-.8),(c,d,G+1.),(a,b,G+1.),'7B9299')
        _waterfront(a,b,c,d,rng)
    batch('island.horizon.coast',14000)
    _tajiri()
    # Lower commercial roofs and the hotel street are modelled in two
    # layers so a long lens reads setbacks rather than stacked white slabs.
    for x,y,w,d,h in ((-2347,5120,45,46,69),(-1954,5077,108,54,56),
                      (-1746,5420,35,53,93),(-955,5520,52,36,78),
                      (-749,5620,93,45,54),(113,5680,72,49,39),
                      (925,5570,69,37,38),(1585,5510,82,51,49),
                      (2365,5483,332,148,27)):
        _coastal_block(x,y,w,d,h,rng,False)
    _mass(2365.,5471.,300.,84.,27.,28.7,'95A19B','A6A8A2')
    for u in (2244.,2271.,2371.,2425.,2451.,2481.):
        _mass(u,5448.,14.,15.,28.7,31.3,'5F7076','929F9C')
    u,v,z=bridge_point(BRIDGE_SPANS)
    _mass(u,v+48.,39.,114.,1.,z-G+2.74,'768589','98A5A4')
    _mass(u,v-6.,23.,19.,SEA-.6,3.47,'75848B')

    # The bridge lands near Rinku Town. Keep its landmarks small in a
    # normal view and recognizable at zoom. The two heights follow Nissei
    # (Gate Tower) and Seacle (Rinku no Hoshi), placement is approximate.
    x,y=-2286,5270
    _mass(x,y,161,82,1,27,'7F8A8E','AEB9BD')
    _mass(x,y,58,51,27,249,'4B626D','A4B3B9')
    for s in (-1,1):
        _mass(x+s*26,y,5,53,27,252,'99A9AC')
    for h in (38,66,99,132,165,193,226,247):
        _mass(x,y,59,52,h,h+2,'A2AFAD')
    _mass(x,y,31,43,249,256,'94A4A4')
    # At 5 km range the rim and spoke silhouette carries the whole wheel.
    u,v=-1887.,5294.
    def point(i,r):
        a=i*pi/24
        return u+r*cos(a),v,G+45.9+r*sin(a)
    for i in range(48):
        quad(point(i,37.7),point(i,39.),point(i+1,39.),point(i+1,37.7),'B7B6AC')
        a,b,z=point(i,39.)
        box((a,b,z-1.2),(2.2,2.5,2.29),'817667' if i%6 else '9A605B')
        if i%4==0:
            tri((u,v,G+45.9),point(i,37.7),point(i+.144,37.56),'B5BBB7')
    for s in (-1,1):
        kit.beam((u+s*15,v-2,G+1),(u,v-2,G+45.9),2.79,1.94,'9BA8A8')
    _mass(u,v,148,91,1.,9.6,'728285','9AABA9')
    # Gate Tower's deep blue curtain wall is recessed between exposed
    # cores and broken into floor bands. The window pattern is simplified
    # to avoid aliasing, keeping the crown readable through the sea haze.
    for side in (-1,1):
        _mass(x+side*17.5,y-26.43,2.36,3.11,28.3,246.6,'87999F')
        _mass(x+side*14.1,y-25.86,1.63,1.03,30.,244.,'6C7F88')
        _mass(x+side*21.3,y-26.86,1.64,3.45,30.,245.,'566875')
    for j in range(49):
        h=33.+4.29*j
        quad((x-13,y-26.19,G+h),(x+13,y-26.19,G+h),(x+13,y-26.19,G+h+.93),
             (x-13,y-26.19,G+h+.93),'768E9C')
    _mass(x,y-23.5,29.,7.43,246,252,'445967','99A8AA')


# Tower panoramas. Register to the runway thresholds and keep the real
# channel, the two taxi routes, the T2 courtyards and the solar arrays as
# distinct silhouettes. The base plates are still owned by station.site.
# References: GSI seamless imagery (KIX, 2022), Kansai Airports corporate
# brochure pp.8–9, KIX access map P5/P6 and the 2025 Sora x Solar release.
# Separate batches keep this work out of reflections at terminal scale.

def _parked_car(pool,x,y,style,direction):
    """Tyres touch the higher parking strip, 11 mm above the lot base."""
    import roadstock_park
    roadstock_park.build(x,y,G+.053,style,direction,pool=pool)


def _lot(pool,x,y,w,d,rows,seed):
    """P5/P6 and landside courts with traffic aisles and groups of cars."""
    rng=Random(seed)
    _pad(x,y,w,d,.042,'616C70')
    pitch=d/rows
    fill=.46 if seed==-962 else .23 if seed==-928 else .086 if seed<0 else .16+.043*(seed%4)
    for j in range(rows):
        v=y-d*.5+(j+.5)*pitch
        _pad(x,v,w-3,10.2,.053,'757F80')
        for k in (-1,1):
            _pad(x,v+k*5.03,w-4,.26,.063,'BABEAD')
        for i in range(int((w-7.)/2.82)):
            u=x-w*.5+4.+2.82*i
            if i%8==7:
                # Butt the bay separators to the inner edges of both kerb lines.
                _pad(u-1.41,v,.29,9.8,.063,'D6D3C4')
            if i%8!=7 and (x==497 or (seed<0 and i%2)):
                _pad(u-1.41,v,.137,9.71,.061,'B9BEAD')
            if i%24 in (1,2): continue
            for side in (-1,1):
                # An overflow court empties first at its far end. Small
                # ownership groups leave coherent gaps, not a uniform grid.
                if rng.random() > fill*(1.31-.59*j/rows)*(.62 if i%17<4 else 1.): continue
                style=rng.choice((0,1,0,1,2,3,4,5))
                # The T2 and P3 photos show long runs of nose-out cars.
                # Preserve the established P5 crossing view and seeded slots.
                bay=v+side*2.48
                facing=-side if abs(bay+919.)<13. else side
                _parked_car(pool,u,bay,style,facing if rng.random()<.76 else -facing)
    for s in (-1,1):
        # The east strip ends at the T2 service block's north face.
        trim=87.4 if x==675 and s>0 else 0.
        runs=((y-d*.5+7+trim,y+d*.5-7),)
        if x==675 and s<0:  # P5 pedestrian crossing into Terminal 2
            runs=((runs[0][0],-922.),(-916.,runs[0][1]))
        for j,(a,b) in enumerate(runs):
            bed(x+s*(w*.5-.71),(a+b)/2,G+.042,1.35,b-a,.53,seed+s+4*j,True)
        _pad(x+s*(w*.5-1.67),y,.41,d-12,.067,'B3B7A7')
    for j in range(-1,2):
        _pad(x+w*(j*.28),y+d*.5-1.48,w*.19,.32,.065,'A4A695')


def _solar(x,y,w,d,h,n,m):
    """PV strings with sloping front faces and visible maintenance aisles.

    KIX lists domestic service in Feb 2020 and the international/check-in
    hall arrays in Dec 2025. Rows, seams and roof equipment are estimates.
    https://www.kansai-airports.co.jp/sustainability/environment/renewable-hydrogen/
    """
    rng=Random(round(7*x+11*y))
    palette=('2F4757','2B4050','344A5C','384F60','2A4355')
    a,b=w/n*.476,d/m*.438
    z=G+h
    if h<1.:
        # Lower contrast under the arrays than along exposed service aisles.
        _pad(x,y,w-.64,d-.61,h-.003,'49595B')
    for j in range(m):
        v=y+(j-(m-1)*.5)*d/m
        ink=rng.choice(palette)
        # Along the short visual axis, neighbouring panels share an
        # aluminium runner and the recessed edge of the complete bank.
        lo,hi=x-w*.5+.31,x+w*.5-.31
        quad((hi,v+b,z+.04),(lo,v+b,z+.04),(lo,v+b,z+.14),(hi,v+b,z+.14),'273B46')
        quad((lo,v-b,z+.61),(hi,v-b,z+.61),(hi,v-b+.18,z+.611),
             (lo,v-b+.18,z+.611),'71818A')
        for i in range(n):
            u=x+(i-(n-1)*.5)*w/n
            quad((u-a,v-b,z+.61),(u+a,v-b,z+.61),(u+a,v+b,z+.14),
                 (u-a,v+b,z+.14),ink if rng.random()<.63 else rng.choice(palette))
            # One runner on narrow strings, two on the longest banks.
            for at in ((u-a*.33,u+a*.33) if a>19. else (u,)):
                g=.076 if h>1. else .145
                quad((at-g,v-b,z+.619),(at+g,v-b,z+.619),
                     (at+g,v+b,z+.149),(at-g,v+b,z+.149),'607582')
    if h<1.:
        # Keep the inverters clear of the tilted modules and the next bank.
        for s in (-1,1):
            u=x+s*(w*.5-1.14)
            _pad(u,y,1.62,d-.42,h+.01,'8E8D7E')
            if w>=170. or s>0:
                _mass(u,y+.29*d,1.48,3.8,h+.014,1.71,'7E898A','ACB4B0')
                _front(u,y+.29*d+1.92,.53,1.05,.69,'4D6066')


def _front(x,v,z,width,height,tint):
    """Single +Y elevation for a deep setback with no visible return."""
    a,b=x-width*.5,x+width*.5
    quad((b,v,G+z),(a,v,G+z),(a,v,G+z+height),(b,v,G+z+height),tint)


def _plant(x,y,w,d,base,h):
    # Outdoor heat exchanger with a recessed top grille and folded lip.
    _mass(x,y,w,d,base,base+h,'788489','A9AFAB')
    _pad(x,y,w*.81,d*.73,base+h+.04,'475D64')
    _pad(x,y,.26,d*.84,base+h+.068,'9EAAA9')
    _front(x,y+.5*d+.02,base+.19*h,w*.84,h*.55,'5B676C')


def _stand(x,y,w,d,side,along,n):
    """Remote parking pavement, red equipment lanes and stop bars."""
    _pad(x,y,w,d,.073,'A7ACAA')
    pitch=(w if along else d)/n
    extent=d if along else w
    def line(u,v,a,b,c,height=.083):
        p=(x+u,y+side*v,a,b) if along else (x+side*v,y+u,b,a)
        _pad(*p,height,c)
    line(0,-extent*.5+8,n*pitch,12,'687379')
    for j in range(1,n*4):
        line((j*.25-n*.5)*pitch,0,.17,extent,'919998',.074)
    for j in range(n):
        u=(j+.5-n*.5)*pitch
        line(u,10,.68,extent-20,'D49D43')
        line(u,-extent*.5+20,17,.81,'D9A851',.085)
        for s in (-1,1):
            line(u+s*pitch*.425,-extent*.125,.51,extent*.45,'B86A50',.077)
            line(u+s*pitch*.338,-extent*.35,pitch*.174,.49,'B86A50',.078)
        if j%3==1:
            line(u-pitch*.29,-extent*.5+7,10,4,'C6CDD0',.117)
    line(0,-extent*.5+14,n*pitch,.56,'EFEADB',.09)


def _road(points,width,z=.08,stripe='BBBEB0'):
    # A continuous strip also works for the access flyovers and curves.
    _ribbon(points,G+z,width,'646E71')
    if stripe: _ribbon(points,G+z+.011,.33,stripe)


def _quay(x,y,w,d):
    _mass(x,y,w,d,SEA-.47,.78,'55676E','A1ABA8')
    # Narrow ledge at the waterline, with a darker wet face.
    _mass(x,y,w+2.9,d+2.9,SEA-.31,SEA+.96,'3E5760','708083')


def _low_bridge(x,width):
    # Separate landside bridge. The two aircraft routes are on the causeway.
    _,_,a,b=CHANNEL
    for i in range(1,8):
        _mass(x,a+i*(b-a)/8,width-2,3.69,SEA-.6,-1.12,'5E7077')
        _mass(x,a+i*(b-a)/8,width+.5,5.4,-1.13,-.45,'849096')
    _mass(x,(a+b)/2,width,b-a,-.52,1.27,'839298','626B70')
    for s in (-1,1):
        _mass(x+s*(width*.5-.59),(a+b)/2,.91,b-a,1.27,1.99,'747D84','ACB4AD')
    _pad(x,(a+b)/2,.38,b-a,1.31,'CED2BF')
    for y,s in ((a,-1),(b,1)):
        for p,q,h,k,tint in ((-6.,6.,1.27,.136,'646E71'),(-.16,.16,1.31,.147,LINE)):
            quad((x+p,y,G+h),(x+q,y,G+h),(x+q,y+s*50,G+k),(x+p,y+s*50,G+k),tint)


def _island_two():
    batch('island.horizon.channel',4800)
    a,b,c,d=CHANNEL
    _mass((a+b)*.5,(c+d)*.5,b-a,d-c,SEA-.6,1.01,'798580','999E87')
    for side,u in ((-1,a),(1,b)):
        _quay(u,(c+d)*.5,5.,d-c)
        for v,t in ((c,1),(d,-1)):
            p,q=(u+side*41,v,G+.29),(u,v+t*41,G+.29)
            tri((u,v,G+.29),p,q,'A6AAA2')
            quad((*p[:2],G+SEA),(*q[:2],G+SEA),q,p,'617277')
    _low_bridge(1685,13.5)
    _pad(210,-566,1580,10,.024,'777E7D')
    _pad(2480,-1194,1468,8,.022,'787974')
    batch('island.horizon.connectors',2700)
    _pad(555,-1352,2180,32,.089,'6B7276')
    _pad(555,-1352,2180,.69,.097,'D7AB53')
    for side,x in zip((-1,1),LINKS):
        # Raise the centre span above the revetment, avoiding the side roads.
        for u,w,tint,line in ((x,45.,'747A7D','D3A447'),(x+side*50,11.46,'686C71',LINE)):
            for half,ink,step in ((w*.5+5,'91928B',0.),(w*.5,tint,.015),(.31,line,.03)):
                lo,hi=u-half,u+half
                spine=((-1336,.087),(-637,.087),(-565,1.064),
                       (-346,1.064),(-267,.087),(-95,.087))
                for (v,h),(q,r) in zip(spine,spine[1:]):
                    p,z=G+h+step,G+r+step
                    quad((lo,v,p),(hi,v,p),(hi,q,z),(lo,q,z),ink)
        _pad(x,-1344,.59,17,.119,'D7AB53')
        for v in (-1156,-934,-242):
            _pad(x+side*85,v,123,39,.078,'757D7E')
            _pad(x+side*68,v,136,.58,.115,'D3A447')
    for v in (-1232,-875,-232):
        _pad(1191,v,121.,46,.078,'777F80')
        _pad(1191,v,166.,.55,.115,'D3A447')
    batch('island.horizon.remote',3800)
    _turf(-1196.,1715.,-1324.6,-564.,393,1.04)
    _turf(1715.,3528.,-1324.6,-1202.,411,.86)
    _pad(-622,-739,1547,8,.028,'808078')
    _pad(-387,-879,9,511,.029,'747B75')
    _pad(-938,-930,432,222,.043,'999E98')
    _pad(-939,-1002,411,37,.054,'6F797B')
    for spec in ((-665,-690,38,26,6.2),(-580,-708,51,35,7.8),
                 (-492,-699,36,26,6.1),(-160,-696,44,31,6.7),(-93,-709,34,25,5.8)):
        _channel_shed(*spec)
    for j in range(9):
        _pad(-933+(j-4)*46,-910,.47,134,.058,'C1BF9D')
    # Newer north-side field follows the 2025 operator scheme. The
    # individual table heights, aisle spacing and tilt are approximate.
    _pad(2490,-1259,1317,88,.036,'7E8076')
    for k in range(9):
        _solar(1910+145*k,-1259,140,80,.051,3,5)
    for x,w in ((-829,206),(-600,207),(-272,186),(-60,199)):
        _solar(x,-1212,w,171,.047,7,12)
    for x in (-1195,-1136,-1088,3368,3417):
        _pad(x,-1615,3.5,365,.016,'80806F')


def _terminal_name(x,y,z):
    """Raised Terminal 2 letters on the single entry portal.

    Kumagai Gumi UPDATE 78, pp. 2–3. The strokes face +Y. From the tower
    left-to-right runs towards -X on this side of the channel. Use real
    shallow returns, so no double-sided texture or back-lit glyphs.
    """
    letters={
        'T':(.814,(((0,1),(.814,1)),((.407,1),(.407,0)))),
        'e':(.63,(((.605,.132),(.47,.035),(.264,.026),(.113,.109),(.05,.29),
                     (.05,.471),(.126,.622),(.278,.702),(.453,.691),
                     (.578,.583),(.615,.364),(.051,.364)),)),
        'r':(.47,(((.066,0),(.066,.71)),((.066,.472),(.181,.636),(.305,.695),(.462,.695)))),
        'm':(1.02,(((.058,0),(.058,.709)),
                   ((.058,.52),(.163,.659),(.308,.70),(.439,.64),(.504,.511),(.504,0)),
                   ((.504,.49),(.609,.646),(.76,.70),(.916,.64),(.963,.488),(.963,0)))),
        'i':(.145,(((.072,0),(.072,.71)),((.072,.876),(.072,1.01)))),
        'n':(.632,(((.052,0),(.052,.704)),
                    ((.052,.493),(.195,.657),(.334,.699),(.494,.643),(.574,.491),(.574,0)))),
        'a':(.61,(((.066,.594),(.218,.689),(.417,.688),(.555,.552),(.555,0)),
                   ((.555,.408),(.25,.351),(.106,.291),(.061,.147),
                    (.176,.033),(.356,.041),(.555,.171)))),
        'l':(.153,(((.077,0),(.077,1.03)),)),
        '2':(.71,(((.05,.778),(.145,.927),(.318,.998),(.518,.975),
                   (.637,.859),(.657,.673),(.543,.508),(.062,.064),(.70,.064)),))
    }
    size=1.94
    text='Terminal 2'
    spacing=.147
    width=sum(letters[c][0]+spacing if c!=' ' else .342 for c in text)-spacing
    offset=-width*.5
    for c in text:
        if c==' ':
            offset+=.342
            continue
        advance,paths=letters[c]
        for path in paths:
            prev=None
            for i,(u,v) in enumerate(path):
                a,b=path[max(i-1,0)],path[min(i+1,len(path)-1)]
                nx,nz=b[1]-a[1],a[0]-b[0]
                k=.063/(nx*nx+nz*nz)**.5
                row=[(x-(offset+u+s*nx*k)*size,y+q,z+(v+s*nz*k)*size)
                     for s,q in ((-1,0),(-1,.175),(1,.175),(1,0))]
                if prev:
                    for j in range(3):
                        quad(prev[j],row[j],row[j+1],prev[j+1],
                             'D4D7D4' if j==1 else '555F63')
                else:
                    quad(*row,'596466')
                prev=row
            quad(*prev[::-1],'5D696A')
        offset+=advance+spacing


def _entry_two():
    # Projecting grey entrance and white steel canopy at the courtyard.
    _mass(545,-906.73,38,4.62,.11,12.52,'65707A','ABB4B7')
    _mass(545,-904.33,31,.82,.31,6.83,'344D5A','8197A1')
    _terminal_name(545,-904.39,G+8.45)
    _mass(545,-897.43,43,13.57,6.25,6.86,'B5BCBF','D2D4CE')
    for u in (-18,-12,-6,0,6,12,18):
        _mass(545+u,-892.77,.58,.58,.19,6.24,'ABB7B6')
        _mass(545+u,-897.63,.35,13.1,5.72,6.25,'8FA4AB')
    for u,v,w,d,h in ((462,-967,19,16,5.3),(488,-960,21,17,6.2),
                       (787,-791,15,11,5.8),(848,-794,18,27,7.8)):
        _mass(u,v,w,d,.13,h,'76919D','B7C0BF')
        _mass(u,v+d*.51,w*.84,1.5,1.74,4.24,'465B64')
    # Both apron return lanes are at _stand's +83 mm. Stay outside the
    # pedestrian galleries along Y=-1092 and X=882. The raised equipment
    # patch on the first stand lane starts at X=636.05.
    for u,v,d,long,style in ((432,-1105,1,True,0),(478,-1109,-1,False,1),
                             (631.5,-1106,1,False,2),(697,-1108,1,True,1),
                             (892,-883,-1,False,3),(887.46,-939,1,True,2)):
        _van(u,v,d,long,deck=.083,style=style)
    for x,v,w in ((774,-796,19),(819,-796,28),(798,-765,32)):
        _mass(x,v,w,5,4.64,5.36,'9FB0B2','C0C9C6',fall=.26)
        for dx in (-w*.38,w*.38):
            _mass(x+dx,v,.42,.54,.17,4.64,'849BA5')
    _road([(742,-779),(817,-779),(843,-778),(871,-790),(874,-817)],10.,.094)


def _t2_skin(hall):
    """Only the roof fittings stay in the island pass. The walkable shell,
    decks, planted court and open bus shelters are built by t2.build().
    """
    from t2_shell import roof_fittings
    roof_fittings(hall,_solar,_plant)


def _sora_park():
    # KIX Sora Park adjoins Terminal 2 and the channel. KIX Environment
    # Report 2013 p.20. Paths, tree groups and the low mounds are estimates.
    batch('island.horizon.sora',1970)
    path=((671,-610),(709,-606),(745,-628),(794,-642),(834,-642),
          (880,-626),(911,-603),(966,-608),(1000,-626))
    _ribbon(path,G+.066,3.86,'B0AA92')
    _ribbon(((666,-586),(846,-590),(925,-585),(1007,-594)),G+.057,2.9,'9FA496')
    rng=Random(12935)
    for x,y,n in ((698,-624,4),(753,-603,6),(800,-614,6),
                  (856,-616,5),(931,-633,7),(978,-596,4)):
        # At this distance show overlapping crowns, not individual twigs.
        for j in range(n):
            u=x+(j-(n-1)*.5)*rng.uniform(2.92,4.02)
            v=y+rng.uniform(-3.44,3.44)
            h=rng.uniform(2.,4.86)
            _crown(u,v,G+.012+h*.49,rng.uniform(1.94,3.76),h,
                   rng.uniform(.1,6.1),rng.choice(('496546','617644','57734F','3A5941')),rng)
    for u,v in ((721,-630),(826,-635),(918,-608)):
        _pad(u,v,12.,9.,.063,'A3AB99')
        _mass(u,v,8.36,4.2,2.82,3.28,'586D71','BBC2B9')
        for side in (-1,1):
            _mass(u+side*3.44,v,.32,.53,.064,2.82,'576369')


def _terminal_two(cars):
    """Low paired halls and the domestic return wing, seen across the channel."""
    batch('island.horizon.terminal2',2900)
    # The footprint is an L around two open vehicle courts. Gate service
    # is at ground level, with neither T1's arches nor boarding bridges.
    _pad(657,-941,442,314,.023,'949B9A')
    _stand(492,-1150,495,102,-1,True,9)
    _stand(947,-940,129,480,1,False,8)
    for hall,*_ in T2_HALLS:
        _t2_skin(hall)
    _mass(804,-811,95,13,.077,6.37,'859599','BAC1BD')
    _mass(804,-804.7,97,1.23,5.97,6.73,'61747D','B5BDB6')
    for j in range(12):
        x=760.+j*8.
        _front(x,-804.,.42,6.73,4.11,'475D68' if j in (1,2,8,10) else '697C83')
        _front(x,-803.99,4.8,6.73,.59,'364D57')
    for x in (775,795,839):
        _plant(x,-811.,5.32,4.43,6.37,1.17)
    for j in range(15):
        _pad(759+j*6.37,-811,.19,11.,6.38,'94A5A6')
    _entry_two()
    batch('island.horizon.busCourt',1420)
    for x,y,w,d,rows in T2_LOTS:
        _lot(cars,x,y,w,d,rows,int(y))
    _road([(-220,-580),(391,-580),(605,-590),(612,-644),(610,-781),(590,-828)],15)
    _road([(605,-590),(910,-574),(988,-574),(1058,-584)],9.,.094)
    _road([(590,-828),(517,-831),(479,-840),(468,-861),(478,-881),
           (503,-887),(567,-887),(583,-876),(590,-828)],10.5)
    _road([(601,-785),(611,-729),(652,-721),(727,-724),(743,-752),
           (742,-840),(745,-924)],9.6,.081)
    import roadstock
    roadstock.bus_court()
    for u in (249,335,419,549,689):
        _light(u,-1096,14.07)
    for y in (-1047,-983,-901):
        _light(869,y,12.67)


def _channel_shed(x,y,w,d,h):
    """Small landside stores with alternating workshops, yards and offices."""
    v=y+d*.5
    count=max(3,round(w/12.))
    color=('7A8A90','718892','8F9A99','667A84')[count%4]
    _mass(x,y,w,d,.042,h,color,'9DAAA7')
    _mass(x,y,w+1.47,d+1.31,h,h+.43,'64747B','ACB8B8')
    _mass(x,v+1.47,w*.91,3.54,4.91,5.29,'485B63','A1AFB4')
    for i in range(count):
        u=x+(.5+i-count*.5)*(w-3.)/count
        bay=(w-3.)/count
        _front(u,v+.035,.43,bay-.53,4.46,'526976')
        _front(u,v+.071,.61,bay-1.38,3.73,
               ('899897','495E68','344851','6E7D80')[(int(x)+2*i+i//2)%4])
        if h>7.1:
            _front(u,v+.053,h-1.72,bay-.91,.84,'384E58')
    for s in (-1,1):
        u=x+s*(w*.5+.03)
        quad((u,v,G+h-2.31),(u,v-d,G+h-2.31),(u,v-d,G+h-1.04),
             (u,v,G+h-1.04),'425968')
    if h>7.4:
        _mass(x+.27*w,y-3,w*.273,d*.32,h+.43,h+2.03,'697980','8C9BA0')
    _plant(x-.23*w,y-2.2,6.81,4.61,h+.43,1.45)
    if w>79.:
        _plant(x-.11*w,y-2.2,6.81,4.61,h+.43,1.45)
    for j in range(round(w/6.)):
        _pad(x-w*.5+3+j*6.,y,.24,d-.43,h+.446,'92A3A3')


def _cargo_two(x,y,w,d,h):
    """Close roof in the B turn, with access gutters, clerestory and plant."""
    top=h+.63
    # Shallow projecting curb, ventilator bays and seams between the PV
    # tables. Vary the clusters on the two long sides of the building.
    for s in (-1,1):
        v=y+s*(d*.5+1.12)
        _mass(x,v,w+2.85,.72,top,top+.47,'778587','ACB4AE')
        _pad(x,v-s*1.35,w+1.22,1.47,top+.016,'859498')
        u=x+s*(w*.5+1.12)
        _mass(u,y,.69,d+1.62,top,top+.42,'768486','B6BEB8')
        _pad(u-s*1.22,y,.91,d-.79,top+.018,'73858A')
        for j in range(17):
            v=y-d*.44+j*.055*d
            _mass(u+s*.091,v,.31,.35,top,top+.89,'758083')
        _mass(u,y,.25,d*.91,top+.87,top+.99,'94A7AB')
        for k in ((-81,-26,32) if s>0 else (-68,-41,12,31)):
            _plant(u-s*3.97,y+k,3.74,7.34,top,1.32)
    for dx in (-32.,-26.,-14.,6.,12.,27.):
        _plant(x+dx,y+118.,4.49,3.62,top,1.64)
    v=y+d*.5
    _front(x,v+1.19,h-3.42,w*.94,.26,'6F8586')
    for i in range(23):
        u=x+(i-11.)*3.91
        _front(u,v+1.21,h-3.72,.28,1.62,'94A2A7')
        _front(u,v+1.45,.67,3.48,3.49,'384A52' if i%5 in (2,3) else '6B8185')
        _pad(u,v+3.16,.19,5.32,5.48,'829395')
        _pad(u,v-5.26,.18,11.77,top+.015,'9CABA6')
    for k in (-1,1):
        _mass(x+k*42.,v-10.27,4.5,8.22,top,top+2.96,'758791','AEBBB8')
        _front(x+k*42.,v-6.13,top+.48,3.54,1.79,'526169')


def _cargo(hall):
    """Repeated loading-bay strip with a low roof crown and a deep canopy."""
    x,y,w,d,h,tint,solar=hall
    _mass(x,y,w+6,d+6,.018,.47,'7C8889','7F8B88')
    _mass(x,y,w,d,.47,h,tint)
    # Metal sheets over twin shallow pitches. No high-frequency ribbing.
    for side in (-1,1):
        u=x+side*(w*.5+.22)
        _mass(u,y,.76,d*.957,4.39,h*.73,'536973')
        _mass(u+side*3.1,y,7.8,d*.96,4.46,5.13,'77878E','B2BBB7')
        for j in range(max(2,round(d/16))):
            v=y+.5*d-(j+.5)*d/round(d/16)
            _mass(u+side*.54,v,.37,9,.59,4.42,('596B77','435261','AAB1AD')[j%3])
    # Keep the facade slightly back from the projecting cap.
    for s in (-1,1):
        v=y+s*(d*.5+.48)
        _mass(x,v,w*.96,1.8,.53,4.97,'536670')
        _mass(x,v+s*1.71,w+2,6.27,4.94,5.46,'6E7E83','AEB6B6')
        _mass(x,v,w*.948,1.36,h-3.7,h-2.19,'4B6570')
        for i in range(round(w/19.)):
            u=x-w*.458+(i+.5)*w*.916/round(w/19.)
            _mass(u,v+s*.88,1.54,1.,.49,h-.17,'ACB6B3')
    _mass(x,y,w+3,d+3,h-.21,h+.63,'919E9F','C2C9C7')
    if solar:
        _solar(x,y,w*.869,d*.871,h+.63,max(2,round(w/29)),max(2,round(d/21)))
    else:
        for i in (-1,0,1):
            _mass(x+i*w*.296,y,3.6,d*.86,h+.63,h+1.2,'A7B4AF','D2D2C9')
    for s in (-1,1):
        _mass(x+s*w*.478,y+d*.26,4.74,d*.25,h+.63,h+2.44,'65777E','B7C2BE')


def _freight():
    batch('island.horizon.import',2900)
    _pad(1528,-1005,224,340,.028,'7E8686')
    _cargo((*B_FREIGHT,'97A5A7',True))
    _cargo_two(*B_FREIGHT)
    _stand(1425,-990,122,326,-1,False,4)
    _stand(1505,-1280,190,100,-1,True,3)
    _mass(1534,-806,52,32,.05,9.45,'6B8286','B3B8BA')
    for u in (1401,1500):
        _mass(u,-714,83,31,.05,5.47,'8B9496','C5CDCA')
    _road([(1334,-662),(1526,-662),(1652,-667),(1685,-606)],12.,.136)
    _road([(1685,-305),(1675,-286),(1634,-275),(1635,-208)],12.,.136)
    for v in (-1148,-1042,-958):
        _light(1490,v,14.28)
    batch('island.horizon.export',2600)
    _pad(1714,-49,696,546,.039,'85908D')
    _stand(1758,249,743,79,1,True,8)
    for v,a,b in ((-318,1368,2091),(-200,1371,2054),(74,1402,2039)):
        _road([(a,v),(b,v)],13)
    for x in (1374,1522,1790,1938):
        _road([(x,-198),(x,74)],10.,.082)
    for hall in CARGO_HALLS:
        _cargo(hall)
    for x,y,w,d,h in ((1391,-228,67,28,8.36),(1486,-260,76,64,11.14),
                      (1580,-256,60,66,12.42),(1717,-258,55,41,9.72),
                      (1834,-282,43,29,7.48),(2137,-239,86,165,13.41)):
        _channel_shed(x,y,w,d,h)
    for x in (1437,1566,1706,1831,1984,2101):
        _light(x,206,19.4)
    batch('island.horizon.utilities',3350)
    _pad(2441,-177,273,204,.047,'797E74')
    for i,j,x,v in TANKS:
        r,h=((24.4,18.7),(21.6,16.2),(18.3,14.7))[2 if i==3 else int(j>1)]
        _mass(x,v,56.7,56.7,.045,1.09,'86918C','969F99')
        kit.tube((x,v,G+.92),(x,v,G+h),r,'B7C1C3',14)
        kit.tube((x,v,G+h),(x,v,G+h+.93),r+.48,'D6D7D3',14)
        _mass(x+(i-2)*1.3,v,3.53,5.04,h+.93,h+1.91,'87989A')
        if (i+j)%4==0:
            kit.tube((x,v,G+h*.78),(x,v,G+h*.84),r+.1,'918276',14)
    _road([(2299,-315),(2299,-75),(2328,-48),(2580,-48)],10.)
    _pad(2302,68,332,228,.032,'8A9187')
    _mass(2154,-24,97,91,.039,24.46,'94A3A8','C5CCCD')
    _mass(2235,-15,52,66,.039,15.38,'7D8B8F','BCC8CA')
    _pad(2518,159,231,235,.041,'929A99')
    for x in (2430,2517,2603):
        _pad(x,167,.54,199,.062,'D2A654')
        _pad(x,66,35,.49,.063,'D1AF65')


def _access(cars):
    """A1 backlot and access roads between the tower and the inner seawall."""
    batch('island.horizon.innerShore',2440)
    _pad(-703,-262,842,166,.011,'8C9182')
    _turf(236.,982.,-348.,-211.,846,-.41)
    _pad(153,-321,312,56,.019,'7F8C85')
    _road([(-1136,-329),(-970,-330),(-292,-334),(-31,-338),(339,-342),
           (721,-337),(902,-328),(983,-282),(1026,-261)],13.,.107)
    # Tie both elevated arrivals to their own point of touchdown. The first
    # segment uses the same tangent and z as exterior._forecourt. Continue
    # behind the hotel rather than through the garage's west elevation.
    _road([(-445,-225),(-475,-256),(-481,-267),(-480,-283),(-469,-295),
           (-446,-300),(-340,-296),(-192,-293),(-126,-292),
           (123,-292),(276,-291),(301,-284),(322,-283.82),(350,-297)],16.,.307)
    _road([(-457,-297),(-421,-324),(-254,-334),(-201,-336)],14,.108)
    _road([(290,-287),(274,-310),(234,-321),(204,-340)],14,.105)
    _road([(-329,-195),(-348,-219),(-357,-268),(-364,-296)],11,.126)
    _road([(324,-195),(339,-224),(338,-267),(312,-287)],11.6,.127)
    # P3 / P4, between the back of the parking decks and the channel road.
    for a,b in ((-293.,-137.),(109.,312.)):
        _road([(a,-277.8),(b,-277.8)],8.,.121)
        for x in (a,b):
            _road([(x,-199.),(x,-278.2)],8.,.154)
    _road([(-336,-201),(-395,-207),(-424,-221),(-453,-236)],9.,.125)
    _road([(348,-198),(377,-212),(398,-222)],9.,.121)
    # North service block. The walkable south bus stop and its road
    # replace the old opaque massing in aeroplaza.build().
    _mass(-161.,-259.69,40.,17.62,.024,9.58,'a8b2b4','c9cbcb')
    _mass(-141.,-252.57,4.68,12.26,.024,10.12,'768e99','aab5b6')
    _mass(-158.,-261.,27.42,4.8,9.58,10.59,'849193','a6b3b3')
    _road([(399,-146),(402,-216),(393,-243),(374,-255),(343,-261)],13,.119)
    _road([(603,-204),(603,-291),(598,-324),(574,-339)],12,.102)
    _road([(896,-204),(894,-265),(891,-305),(876,-330)],14.,.088)
    for x,y,end in ((470,-216,894),(536,-306,897)):
        _road([(x,y),(end,y)],11,.092)
    _road([(457,-216),(433,-238),(433,-297),(535,-297)],9.,.091)
    for x,y,w,d,h in ((765,-256.,32,42,9.),(924,-259.,23,35,7.)):
        _shed(x,y,w,d,h,('748893','8A9A9E','9EA9A9','AEB3AF','879C9E')[int(abs(x)+w)%5],
              Random(int(x)))
    batch('island.horizon.parking',1280)
    for i,(x,y,w,d,rows) in enumerate(((-242,-242,87,59,3),(-169,-227,45,32,2),
                                       (210,-241,182,62,4),*TOWER_LOTS)):
        _lot(cars,x,y,w,d,rows,743+i)
    for x in (407,553,656,711,798,849):
        _light(x,-322,10.81)


def _bridge_edges():
    """Add scale to the two decks while leaving station.sky_gate_bridge in place."""
    # References/05_Site/Access, bridge_3 and bridge_5. Follow the existing
    # 37 span edges exactly. Darker rail girder below, pale fascia and a
    # line of slender luminaires above the deck. Piers stay with station.
    batch('island.horizon.bridge',6500)
    p=bridge_point
    for j in range(BRIDGE_SPANS):
        def flange(u,h,v,z,tint):
            quad(p(j,u,h),p(j+1,u,h),p(j+1,v,z),p(j,v,z),tint)
        flange(14.47,2.838,-14.47,2.838,'515F67')
        flange(.45,3.42,-.45,3.42,'BCC2BA')
        for s in (-1,1):
            flange(s*14.42,2.83,s*14.42,3.92,'D0D2C8')
            flange(s*15.79,-1.81,s*15.79,1.71,'516471')
            flange(s*15.93,-1.95,s*15.93,-1.39,'859694')
            flange(s*15.93,1.48,s*15.93,1.88,'ADB9BA')
            flange(s*8.28,-3.21,s*8.28,-1.88,'4E5C67')
            flange(s*13.47,2.86,s*13.75,2.86,'D5D4CA')
            for k in range(3):
                a,b=j+k/3.,j+(k+1)/3.
                quad(p(a,15.88*s,-1.39),p(b,15.88*s,1.29),
                     p(b,15.88*s,1.88),p(a,15.88*s,-.78),'8297A1')
            if j<16 or s==1:
                for k in (j+.24,j+.74):
                    u=s*14.06
                    x,y,z=p(k,u,3.7)
                    quad((x,y-.19,z),(x,y+.19,z),(x,y+.12,z+7.5),
                         (x,y-.12,z+7.5),'70818B')
                    quad((x,y-.27,z+7.5),(x,y+.27,z+7.5),
                         (x-s*2.46,y+.36,z+7.87),(x-s*2.46,y-.36,z+7.87),'657789')
        if j:
            x,y,z=p(j,0,-1.92)
            _mass(x,y,27.51,4.36,z-G-1.55,z-G,'879598','9AA8AB')
            for s in (-1,1):
                _mass(*p(j,9*s,0)[:2],7.6,8.2,SEA-.2,SEA+1.84,'536A75','7B8B93')
    for side in (-1,1):
        x=RAMP[0][0]+side*18.11
        _mass(x,965.,1.9,52.,.81,6.22,'697981','959F9B')
        _mass(x,965.,2.1,52.,6.22,6.61,'82928F','A9B0B2')
    _mass(RAMP[0][0],965.,33.6,52.,.04,6.74,'737D7D')


def _revetment():
    """Use the actual outlines, including the inclined ends of the dykes."""
    batch('island.horizon.quays',5100)
    for columns in ISLANDS:
        for (a,b),(c,d) in borders(columns):
            # The causeway and road bridge interrupt both channel-facing edges.
            ranges=[(a,c)]
            if b==d and b in CHANNEL[2:]:
                ranges=[]
                for lo,hi in ((-2000.,CHANNEL[0]-41.),(CHANNEL[1]+41.,1677.),(1693.,3100.)):
                    u,v=max(lo,min(a,c)),min(hi,max(a,c))
                    if v>u:ranges.append((u,v) if a<c else (v,u))
            elif b==d==995.:
                ranges=[(a,-1582.),(-1622.,c)]
            for u,v in ranges:
                r=((v-u)**2+(d-b)**2)**.5
                nx,ny=(d-b)/r,(u-v)/r
                def edge(x,y,off,h):
                    return x+off*nx,y+off*ny,G+h
                row=((-2.,.063),(-2.,.62),(1.7,.62),(1.7,-2.1),
                     (6.4,SEA+.54),(7.7,SEA+.54),(7.7,SEA-.3))
                for (o,h),(p,k),tint in zip(row,row[1:],
                    ('747971','B0B5AC','687373','737F84','718287','405862')):
                    quad(edge(u,b,o,h),edge(u,b,p,k),edge(v,d,p,k),edge(v,d,o,h),tint)


def _arrival_road():
    """Curve from the crossing to the landside junction behind P2."""
    batch('island.horizon.skygate',3800)
    path=RAMP
    prev=None
    for j,(x,y,h) in enumerate(path):
        a,b=path[max(j-1,0)],path[min(j+1,len(path)-1)]
        ex,ey=a[1]-b[1],b[0]-a[0]
        r=(ex*ex+ey*ey)**.5
        def p(w,d):
            return x+ex*w/r,y+ey*w/r,G+h+d
        row=[p(w,d) for w,d in ((-12,-1.33),(-12,.84),(-11,.84),(-11,0.),
             (-.28,0.),(.28,0.),(11,0.),(11,.84),(12,.84),(12,-1.33))]
        if prev:
            for i,tint in enumerate(('849394','A7B0B0','717D84','586570',
                                     'B1B39F','626A73','717D84','A7B0B0','849394')):
                quad(prev[i],row[i],row[i+1],prev[i+1],tint)
        if h>2 and j and abs(y-652)>20.:
            _mass(x,y,13.38,4.51,.013,h-1.22,'8E9A9D')
        prev=row
    _ribbon([(x,y) for x,y,_ in path[5:]],G+.041,48,'79876C')
    _road([(-1062,-193),(-942,-188),(-860,-193),(-507,-193),(-459,-221),(-445,-225)],13,.142)
    _road([(-1062,-193),(-1030,-236),(-944,-302),(-900,-320),(-420,-323)],11.26)
    _road([(-465,-226),(-433,-202),(-343,-195)],11.16,.184)
    # Kept clear of the two slip roads to the bridge on the north shore.
    _mass(-1480.3,401.9,37.2,67.3,.02,11.77,'919B9D','BABFB8')
    _mass(-1481,423,26,13,11.77,12.85,'69787C','91A2A1')
    _road([(-1529,324),(-1497,336),(-1448,339),(-1383,341),(-1256,340)],9.4,.096)
    _road([(-1529,324),(-1497,258),(-1456,213),(-1431,166),
           (-1410,138),(-1359,78),(-1319,32),(-1280,4)],10.6,.064)
    _road([(-1255,230),(-1252,64),(-1255,17),(-1264,-18),(-1214,-68)],9.4,.058)
    _road([(-1324,274),(-1324,91),(-1327,83),(-1260,22)],8.9,.086)
    _road([(-1255,-48),(-1250.9,-49.1),(-1214,-68)],9.5,.144)
    _road([(-1343,-106),(-1342,-126.9),(-1294.8,-175.),(-1275.9,-170.8),
           (-1196.,-250.),(-1189.,-257.)],10.,.144)
    _road([(-1456,213),(-1437,203)],9.6,.138)
    _north_loop()


def _north_loop():
    """Two slip-road returns by the crossing. GSI 57390/26082, ftCode 2703.
    Heights are inferred; each arc passes above the railway and trunk road.
    """
    a=((-1300,40),(-1289,27),(-1283,16),(-1280,4),(-1281,-12),(-1287,-27),
       (-1293,-37),(-1303,-47),(-1316,-55),(-1330,-57),(-1344,-58),
       (-1357,-55),(-1372,-45),(-1416,-3),(-1428,10),(-1449,54))
    b=((-1497,100),(-1506,110),(-1512,120),(-1517,131),(-1519,139),
       (-1520,149),(-1518,153),(-1515,160),(-1510,168),(-1500,175),
       (-1496,178),(-1484,183),(-1474,184),(-1459,178),(-1447,169),(-1439,161),
       (-1430,149),(-1417,130),(-1411,119),(-1397,99),(-1387,82),(-1367,58),
       (-1345,33),(-1326,14),(-1255,-48))
    # The two arrivals peel away from ground level along different tangents.
    paths=([(-1437,203),(-1403,148),(-1372,111),(-1346,81),*a],
           [(-1343,-106),(-1413,-21),(-1453,18),*b])
    for n,path in enumerate(paths):
        dist=[0.]
        for (x,y),(u,v) in zip(path,path[1:]):
            dist.append(dist[-1]+((x-u)**2+(y-v)**2)**.5)
        prev=None
        for i,((x,y),d) in enumerate(zip(path,dist)):
            left,right=path[max(0,i-1)],path[min(len(path)-1,i+1)]
            ex,ey=left[1]-right[1],right[0]-left[0]
            size=(ex*ex+ey*ey)**.5
            # The western branch merges with the elevated causeway.
            height=.138+.006*n+min(9.7,d*.057,(dist[-1]-d)*.069+(1.49 if n==0 else 0.))
            span=((-4.9,-1.13),(-4.9,.77),(-4.51,.77),(-4.51,0.),
                  (-.121,0.),(.121,0.),(4.51,0.),(4.51,.77),(4.9,.77),(4.9,-1.13))
            row=[(x+u*ex/size,y+u*ey/size,G+height+z) for u,z in span]
            if prev:
                for j,c in enumerate(('7F8788','ADB6B8','687578','687572','CCCAB6',
                                      '636C69','6F7A7D','A8B0B1','8F9999')):
                    quad(prev[j],row[j],row[j+1],prev[j+1],c)
                quad(prev[9],row[9],row[0],prev[0],'505C5B')
            if i in ((2,4,6,10,14,16) if not n else (1,3,12,15,18,21)) and height>1.42:
                _mass(x,y,2.15,2.28,.018,height-1.11,'8A9393')
            prev=row


def _apron_link():
    batch('island.horizon.crossing',2400)
    _pad(1191,40,306,304,.066,'999F9C')
    for side,x in zip((-1,1),LINKS):
        _pad(x,47.5,46,285,.168,'727979')
        _pad(x,-95,46,2,.169,'727979')
        _pad(x,25,.62,240,.175,'D4AA50')
        for j in (-1,1):
            _fillet(x+j*23,190,j,-1,33,G+.168,'727979')
            _pad(x+j*20.62,26,.38,239,.174,'C29A52')
        pts=[(x+side*60*(1.-cos(i*pi/32)),145+60*sin(i*pi/32)) for i in range(17)]
        _ribbon(pts,G+.176,.62,'D5AB4D')
    # Medians are clear of the transverse links on both sides of the water.
    x=sum(LINKS)*.5
    for v,length in ((61.,116.),(-146.,54.),(-455.,92.),(-787.,50.)):
        h=1.112 if v==-455. else .133
        _pad(x,v,42,length,h,'7D865F')
        for s in (-1,1):
            a=v+s*length*.5
            for j in range(8):
                def end(i):
                    return x+21*cos(i*pi/8),a+s*21*sin(i*pi/8),G+h
                tri((x,a,G+h),end(j),end(j+1),'7D865F')
    for x in (1076.,1306.):
        _mass(x,-356,10,35,.064,1.112,'737F80','778384')
        _mass(x,-557,10,32,.056,1.11,'7B8380','818885')


def _courts():
    """Vary use and occupancy between the terminal, freight sheds and T2."""
    batch('island.horizon.landside',1800)
    # The two annex service courts join this return, clear of their
    # measured eaves. The short loading road stays on the land side.
    for s in (-1,1):
        _pad(s*348,-13,102,36,.044,'8E9A99')
        _road([(s*246,-22),(s*308,-22),(s*365,-13),(s*397,-15)],11.,.103)
        for u in (313,355):
            bed(s*u,-30.,G+.044,17.85,1.76,.68,u+s,True)
    # Inner edge of the northern service court. One storage canopy, two
    # empty truck-length bays, a glazed stair box and a covered walkway.
    _mass(554,-82,58,24,.07,7.56,'6A7883','BAC0BF')
    _mass(553,-69,60.18,3.6,4.23,4.74,'798682','C1C6C4')
    _mass(587.48,-86,9.14,15,.05,10.36,'597488','C0C3C7')
    _mass(546,-82,27,13,7.56,8.11,'9BA5A9','838D91')
    _mass(572,-78,6.33,8.44,7.56,9.65,'7B8793','8E9EA4')
    _mass(529,-102.95,6.54,18.29,.056,4.47,'83929C','A5B2B4')
    for j in range(6):
        _pad(526+j*12,-56,.24,16,.062,'BABDB1')
    # Planted buffers, awnings, air handlers and a small lay-by below the
    # tower. Distances are kept clear of the glazing and the access lane.
    for x,y,w,d,h in ((487,-257,16,17,1.3),(533,-277,31,4,1.6),
                       (648,-160,17,12,1.0),(695,-134,31,8,.72),
                       (765,-254,11,10,1.26),(442,-101,19,9,.75),
                       (460,-60,11,7,.69)):
        deck=9.69 if x==765 else 13.69 if x in (487,533) else 16.69
        _mass(x,y,w,d,deck,deck+h,'8D9799','AAB4B5')
    for x,y,w,d in ((420.2,-265,4.8,31),(669,-297,73,3.24),(563,-319,13,4.1)):
        bed(x,y,G+.008,w,d,.453,round(x),True)
    rng=Random(4172)
    for j in range(9):
        _crown(420.2+rng.uniform(-.52,.52),-277.+3.1*j,G+.93,
               rng.uniform(1.3,1.84),rng.uniform(1.08,1.62),j,
               rng.choice(('485B3C','567344','405E42')),rng)
    # Use the actual 71 mm loading aprons and the adjacent 92 mm road.
    # (478,-282) used to place a vehicle inside the 103 m shed.
    for u,v,d,long,style,deck in ((487.4,-235,1,True,1,.071),(505,-228,-1,False,1,.071),
                                  (544,-232,1,False,2,.071),(562,-235,-1,True,3,.071),
                                  (763.7,-229,1,False,0,.071),(644,-303,1,True,0,.092)):
        _van(u,v,d,long,style=style,deck=deck)


def _crown(x,y,z,r,h,angle,tint,rng,n=5):
    """An irregular off-centre lobe with smoothly joined facets."""
    verts=[(x,y,z-h*.49)]
    faces=[]
    for j in range(n):
        a=angle+2*pi*j/n
        b=a+.48*pi/n
        w=r*rng.uniform(.79,1.09)
        verts.append((x+w*cos(a),y+.87*w*sin(a),z+h*rng.uniform(-.25,.02)))
        verts.append((x+.78*w*cos(b),y+.74*w*sin(b),z+h*rng.uniform(.19,.37)))
        i,k=1+2*j,1+2*((j+1)%n)
        faces.extend(((0,k,i),(i,k,k+1,i+1),(i+1,k+1,2*n+1)))
    verts.append((x+.22*r*cos(angle),y+.21*r*sin(angle),z+.51*h))
    if abs(x-TX)<112 and y>TY-116 and z>G+1.:
        # In the view down from the control rooms the upper side of a
        # solid lobe is much more conspicuous than it is in elevation.
        # Grow sprays out of the branch instead of capping it.
        spray((x,y,z),r,h,angle,'leaf:'+tint)
        return
    if abs(x-TX)<90 and y>TY-65:
        # A low skirt on the same soil as the trunk.
        for j in range(n):
            a=angle+j*2*pi/n
            foot=(x+r*.52*cos(a),y+r*.52*sin(a),G+.201)
            for k in range(7):
                fan(foot,a+2.4*k,.46*r,.155*r,h*(.36+.081*k),.037,tint='leaf:'+tint)
        return
    kit.cur.add(verts,faces,'leaf:'+tint,len(faces))
    # Catch broken skylines without changing the random sequence used
    # by the rest of the island. Keep the original greens in the distance.
    detail=Random(round(x*1013+y*871+z*204))
    for j in range(n):
        a=angle+2*pi*j/n
        p=kit.add(kit.mul(verts[2*j+1],.31),kit.mul(verts[2*j+2],.69))
        w=r*detail.uniform(.248,.474)
        fan(p,a+.61,w,w*.34,h*detail.uniform(-.15,.38),.051*h,'leaf:'+tint)
        if y< -350 or abs(x-TX)>155:continue
        high=kit.add(kit.mul(verts[2*j+2],.69),kit.mul(verts[-1],.31))
        fan(high,a-.91,w*1.29,w*.47,h*detail.uniform(.06,.264),
            -.063*h,'leaf:'+tint)


def _street_tree(x,y,kind,rng):
    # Four habits: spreading, upright, wind-pruned and a low twin crown.
    # Each tree has its own spread, rotation, branching and leaf colours.
    height,radius,depth,branches=(
        (5.6,2.36,.29,3),(6.7,1.74,.44,2),
        (4.7,2.24,.25,3),(4.2,1.73,.33,2))[kind]
    h=height*rng.uniform(.84,1.16)
    r=radius*rng.uniform(.86,1.13)
    angle=rng.uniform(0,2*pi)
    foliage=rng.choice((('344B37','3A5C3B','5B7044','748754'),
                        ('2F493D','395641','456647','658552'),
                        ('344C37','485E3B','65773B','70824D')))
    from grove import _bough
    detail=Random(round(x*1003+y*218))
    root=(x,y,G+.201)
    fork=(x+.18*cos(angle),y+.2*sin(angle),G+h*(.69-depth))
    _bough((root,(x,y,G+.51),fork),(.141,.131,.094),5,'514A3D',detail)
    _bough((fork,(fork[0],fork[1],G+h*(1.-.68*depth))),(.079,.029),
           4,'584F41',detail)
    for j in range(branches):
        a=angle+j*2*pi/branches+rng.uniform(-.46,.46)
        scale=r*rng.uniform(.45,.72)
        u=x+scale*cos(a)
        v=y+scale*sin(a)
        z=G+h*rng.uniform(.52,.73)
        knee=(fork[0]+.41*(u-fork[0]),fork[1]+.41*(v-fork[1]),
              fork[2]+.645*(z-fork[2]))
        _bough((fork,knee,(u,v,z)),(.061,.041,.018),3,'524939',detail)
        _crown(u,v,z,r*rng.uniform(.46,.7),h*depth*1.18,a,foliage[rng.randrange(3)],rng)
    _crown(fork[0],fork[1],G+h*(1.-.68*depth),r*.73,h*depth*1.34,
           angle,foliage[rng.randrange(1,4)],rng,7)


def _verges():
    batch('island.horizon.verges',1030)
    rng=Random(331)
    for u,v,n,spread in ((493,-291.76,6,4.2),(682,-315,5,6.1),(555,-295.1,7,4.3),
                        (389,-283,4,4.2),(313,-172,5,4.1),(737,-317.1,5,4.1),
                        (833,-315.7,8,5.8),(542,-189.4,7,4.1),(380,-161,3,3.31)):
        w=(n-1)*spread+6.8
        # Fit the narrow return between the freight apron and service
        # lane. Leave the marked loading court free of trees.
        depth=1.35 if u==493 else 6.8
        grade=.008 if v< -211 else 0.
        _mass(u,v,w,depth,grade,.198,'747E74','55694B')
        _pad(u,v,w-.76,depth-.24,.201,'4C5C41')
        last=-1
        for j in range(n):
            x=u+spread*(j-(n-1)*.5)+rng.uniform(-.71,.76)
            y=v+rng.uniform(-1.61,1.61)*(.16 if u==493 else 1.)
            kind=rng.choice([k for k in range(4) if k!=last])
            _street_tree(x,y,kind,rng)
            last=kind
            if rng.random()<.74:
                _crown(x+1.28,y,G+.67,.49 if u==493 else 1.47,.958,j,'49603D',rng)


def _shed(x,y,w,d,h,tint,rng):
    """Loading fronts on the service side and flush clerestories at the ends."""
    sign = 1 if x>0 else -1
    extra = 3.8 if x< -1140. else 6.
    _mass(x,y,w+extra,d+extra+1.,0.,.22,'858F8E','8F9895')
    bays = min(8,max(3,round(w/17.)))
    stride = w*.812/bays
    # Dark apron in front of each loading canopy, with truck-width lanes.
    depth = min(29.,-y-d*.5-30.)
    if depth>8.:
        court = y+d*.5+depth*.5
        _pad(x,court,w+3.,depth,.071,'626C70')
        for i in range(bays+1):
            _pad(x+(i-bays*.5)*stride,court,.26,depth,.09,'CDC7A7')
    _mass(x,y,w,d,.21,h,tint)
    roof=('ADB8B9','ABB6B0','B8C0BF','89999F')[int(w+h)%4]
    _mass(x,y,w+1.52,d+1.32,h-.07,h+.69,ALLOY,roof)
    if d>47 and h<18:
        for i in (-1,1):
            _mass(x+w*i*.191,y,w*.048,d*.806,h+.69,h+1.14,'8A9B9F','A4B2B6')
    u = x-sign*(w*.5+.055)
    v = y+d*.5+.061
    def windows(a,b):
        quad((a[0],a[1],G+h*.63),(b[0],b[1],G+h*.63),
             (b[0],b[1],G+h*.795),(a[0],a[1],G+h*.795),'445E6C')
    windows((u,y-d*.467),(u,y+d*.467))
    # Low loading sheds do not have enough height for a clerestory above
    # the shutter canopy. At those doors only the end-wall strip is visible.
    if h*.63>5.01:
        windows((x-w*.484,v),(x+w*.484,v))
    # Alternate open loading bays and pale shutters. The canopy projects
    # from the wall, with a shallow stepped parapet at the stair core.
    for i in range(bays):
        m = x+stride*(i-(bays-1)*.5)
        half = min(stride*.38,5.4)
        paint = rng.choice(('364956','879292','455660','56696D'))
        quad((m-half,v,G+.22),(m+half,v,G+.22),
             (m+half,v,G+4.61),(m-half,v,G+4.61),paint)
        divider = m-stride*.5
        quad((divider-.32,v+.079,G+.22),(divider+.32,v+.079,G+.22),
             (divider+.32,v+.079,G+h),(divider-.32,v+.079,G+h),'C4CAC5')
    box((x,v+.98,G+4.80),(w*.87,2.46,.32),'93A1A3')
    _mass(x+sign*w*.399,y-d*.26,w*.124,d*.335,h+.69,h+rng.uniform(2.4,4.3),ALLOY,ROOF)
    if w>100.:
        _mass(x-sign*w*.178,y+d*.17,w*.25,d*.196,h+.69,h+2.197,'8C999D',ROOF)
        _mass(x-sign*w*.44,v+.81,w*.08,3.41,.22,h+1.487,'657980','B9C1C1')


def _north_apron():
    """Hardstanding behind stands 1–6. No mirrored row of warehouses.
    GSI seamlessphoto and vector tiles at z16, 57389–57390/26082–26083.
    """
    _pad(-774,-89.4,498.,149.8,.1,'A4AEAD')
    _pad(-464.5,-30.25,121.,31.5,.1,'A4AEAD')
    tri((-525,-164.3,G+.1),(-404,-46.,G+.1),(-525,-46.,G+.1),'A4AEAD')
    _ribbon([(-1022.,-162.),(-537.,-162.),(-525.,-160.),(-406.,-44.)],
            G+.113,4.5,'737F7E')
    _ribbon([(-1023.,-28.),(-959.,-28.),(-906.,-24.),(-413.,-24.)],
            G+.117,21.,'9BA5A4')
    _pad(-680.,-22.,516.,.32,.146,'D2A24F')
    # Crossfield asphalt, with a sealed turf island off the turning radius.
    _pad(-1077.,74.3,108.,428.4,.1,'747C7B')
    _pad(-1077.,94.,.37,388.,.152,'D4A84C')
    for u in (-1110.,-1044.):
        _pad(u,113.3,.27,340.,.159,'C8C3A9')
    for z,r,c in ((.115,24.,'817B68'),(.134,22.,'858454')):
        _pad(-983.,11.,2*r,47.,z,c)
        for s in (-1,1):
            for i in range(12):
                def edge(j):
                    a=j*pi/12.
                    return -983.+s*r*cos(a),11.+s*(23.5+r*sin(a)),G+z
                tri((-983.,11.+23.5*s,G+z),edge(i),edge(i+1),c)
    _pad(-1163.,160.,64.,291.,.049,'8C9490')
    for j in range(18):
        _pad(-1163.,29.+15*j,38.,.25,.066,'C3C6B5')
    for i in range(7):
        _pad(-490.-64.*i,-48.,24.,.19,.114,'818C88')
    for x in (-1260.,-1197.):
        _pad(x,183.1,3.8,247.,.071,'758282')
    # The two long volumes share a plinth, avoiding raised aprons
    # occupying the same footprint. Remaining buildings stand separately.
    _mass(-1278.,144.,38.,163.,.072,.207,'889393','959D9A')
    rng=Random(449)
    for i,(x,y,w,d,h) in enumerate(LANDSIDE_SHEDS):
        if x>=0: continue
        if i<2:
            _mass(x,y,w,d-.32,.205,h,'85989B','B5BFBE')
            _mass(x,y,w+.18,d-.38,h,h+.61,ALLOY,'BEC5C6')
            for u in (-1,1):
                _mass(x+u*(w*.5+1.23),y,2.54,d-.85,4.24,4.61,ALLOY,'B0B8B7')
                for j in range(1,round(d/9.)):
                    _mass(x+u*(w*.5+2.17),y-d*.5+9.*j,.23,.25,.207,4.27,'798487')
        else:
            _shed(x,y,w,d,h,rng.choice(('9EA9A8','A8B5B7','B5BBB8','83989F')),rng)
    for x,y,w,d,h in ((-1211.,43.7,20.1,21.4,6.91),(-1235.,46.,23.8,15.3,8.12),
                      (-1640.,180.,23.4,20.7,7.4),(-1639.3,212.9,21.,23.2,8.71)):
        _mass(x,y,w,d,.012,h,'838F91','B3BFBC')


def _buildings(s):
    if s<0:
        _north_apron()
        return
    rng = Random(450+s)
    # Leave the existing tower, fuel tanks, garage approaches and cargo
    # clusters clear. Set the deeper volumes behind open loading courts.
    for x,y,w,d,h in LANDSIDE_SHEDS:
        if s*x>0:
            _shed(x,y,w,d,h,rng.choice(('9EA9A8','A8B5B7','B5BBB8','83989F')),rng)
    # Access to the tower and the aprons, behind the curved landside roads.
    near,span = 667.,542.
    _pad(s*near,-22.,span,15.,.1,'656F70')
    _pad(s*near,-22.,span,.302,.146,'DAA633')
    for a in (-1,1):
        _pad(s*near,-22.+a*6.92,span-1,.21,.123,'B9BDAD')
    for u in (399.,621.,846.):
        _pad(s*u,-93.,10.,127.,.057,'757C79')
    _pad(s*671.,-204.,437.,16.,.072,'6E7879')
    _pad(s*671.,-204.,436.,.24,.083,'CDCDBA')
    # Within the existing grouped shaft and office footprint.
    if s>0:
        _pad(585.,-82.,125.,76.,.049,'858F94')
        _pad(584.,-33.,18.,21.,.051,'878E8A')


def _light(x,y,h):
    # A tapered column and a shallow, two-sided floodlight bank.
    z = G+h
    _mass(x,y,1.35,1.35,0.,.964,'737E81','9BA19D')
    _mass(x,y,.294,.294,.954,h,'697B81')
    box((x,y,z),(3.26,.75,.16),INK)
    box((x,y,z+.419),(2.99,.364,.788),'8B9497')
    for side in (-1,1):
        v = y+side*.21
        quad((x-1.40,v,G+h+.078),(x+1.40,v,G+h+.078),
             (x+1.40,v,G+h+.703),(x-1.40,v,G+h+.703),'D2D9D2')


def _axle(x,y,width,radius,base):
    """Separated tyres on the light trailers and service trucks.

    Height is measured at the local surface. Give each tread a short
    contact patch. Hub and tyre share a ring for a closed outer face.
    """
    z=G+base+radius
    n=8 if radius<.28 else 16
    for side in (-1,1):
        def ring(offset,q):
            points=[]
            for j in range(n):
                t=(j+.5)*2*pi/n
                c=1 if j in (0,n-1) and q==1 else cos(t)
                a=(.164 if j==0 else -.164) if c==1 else sin(t)
                points.append((x+radius*q*a,y+side*(width*.5+offset*radius),z-radius*q*c))
            return points
        tread=ring(-.659,1)+ring(-.065,1)+ring(.018,.56)
        # Skip the fully backed horizontal contact edge.
        faces=[(j,j+1,j+n+1,j+n)[::-side] for j in range(n-1)]
        for j in range(n):
            k=(j+1)%n
            faces.append((j+n,k+n,k+2*n,j+2*n)[::-side])
        kit.cur.add(tread,faces,'252E32',n-1)
        kit.cur.add(tread[:n],[tuple(range(n))[::side]],'282F33')
        if radius<.28:
            kit.cur.add(tread[2*n:],[tuple(range(n))[::-side]],'95A5AA')
            continue
        dish=ring(-.035,.421)
        kit.cur.add(tread[2*n:]+dish,[(j,(j+1)%n,(j+1)%n+n,j+n)[::-side] for j in range(n)],
                    'metal:A3B1B4',n)
        kit.cur.add(dish,[tuple(range(n))[::-side]],'61737C')
        rise=ring(.016,.193)[::2]
        m=len(rise)
        kit.cur.add(ring(-.035,.219)[::2]+rise,
                    [(j,(j+1)%m,m+(j+1)%m,j+m)[::-side] for j in range(m)],'metal:7C8D94',m)
        kit.cur.add(rise,[tuple(range(m))[::-side]],'metal:899FA8')


def _vehicles(x,y,side,loads):
    """Staged trains in the wing service yards.

    References/catalog.json obayashi03/06 and the operator's roller decks
    https://as.kansai-airports.co.jp/services/gse.html guide the colours,
    red locks and cut-away cans. These loads and bay occupations are inferred.
    """
    _mass(x,y,19.,7.,.042,.123,'7A8381','666F71')
    for k in (-1,1):
        _pad(x,y+k*3.18,18.,.101,.14,LINE)
        _pad(x+k*8.93,y,.104,6.36,.142,LINE)
    for j,kind in enumerate(loads):
        u=x+side*(4.19*j-5.98)
        v=y+(j%2)*.142
        for dx in (-1.18,1.18):
            _axle(u+dx,v,1.76,.209,.123)
        _mass(u,v,3.76,1.952,.505,.756,'75888F',INK)
        if j:
            kit.beam((u-side*1.838,v,G+.57),(u-side*2.356,2*y+.142-v,G+.57),.123,.097,ALLOY)
        else:
            for s in (-1,1):
                kit.beam((u-side*1.833,v+s*.436,G+.581),
                         (u-side*1.994,v,G+1.37),.081,.074,'B3C1C0')
        if kind=='-':
            # Empty roller bed with retaining shoulders.
            for s in (-1,1):
                for i in range(-4,5):
                    _pad(u+.385*i,v+s*.515,.197,.669,.767,'B7C3C1')
                _mass(u,v+s*.934,3.6,.08,.75,.93,'88989C')
                for d in (-1,1):
                    _mass(u+d*1.641,v+s*.623,.099,.228,.753,.869,'B84B3D')
        elif kind=='p':
            # Low cargo pallet with crossed webbing and a folded cover.
            _mass(u,v,3.38,1.77,.756,1.42,'897965','9F9385')
            _mass(u+.37,v,2.48,1.67,1.418,1.79,'837866','B8A893')
            for i in (-.51,.96):
                _pad(u+i,v,.074,1.706,1.801,'445660')
                for s in (-1,1):
                    a=u+i
                    for y0,z0,y1,z1 in ((.892,.761,.892,1.42),(.892,1.42,.843,1.801)):
                        quad((a-.037,v+s*y0,G+z0),(a+.037,v+s*y0,G+z0),
                             (a+.037,v+s*y1,G+z1),(a-.037,v+s*y1,G+z1),INK)
        elif kind=='c':
            # An open-sided bag cart with low rails, roof and two end panels.
            _mass(u,v,3.63,1.85,.756,1.06,'718B9D','627782')
            for s in (-1,1):
                _mass(u+s*1.77,v,.098,1.85,1.06,2.15,'748B95')
                _mass(u-.273,v+s*.905,.079,.069,1.05,2.16,INK)
            cross=((-.955,2.149),(-.955,2.218),(-.722,2.292),
                   (.722,2.292),(.955,2.218),(.955,2.149))
            ends=[[(u+t*1.83,v+b,G+h) for b,h in cross] for t in (-1,1)]
            kit.cur.add(ends[0]+ends[1],[(k,k+6,k+7,k+1) for k in range(5)],'AEB9BB')
            kit.cur.add(ends[0]+ends[1],[(0,1,2,3,4,5),(11,10,9,8,7,6),(0,5,11,6)],'849BA8')
        else:
            # A compact can with a sloping lower return and a fabric door.
            p=[(u+side*a,v+s*.872,G+h)
               for s in (-1,1) for a,h in ((-1.42,.758),(.91,.758),(1.42,1.29),
                                              (1.42,2.31),(-1.42,2.31))]
            rim=[(j,j+5,(j+1)%5+5,(j+1)%5) for j in range(5)]
            ends=[(0,1,2,3,4),(9,8,7,6,5)]
            kit.cur.add(p,[f[::side] for f in rim+ends],'B7C1C0' if kind=='u' else '8B999D')
            for s in (-1,1):
                def flap(a,h,k=.884):return u+a,v+s*k,G+h
                quad(flap(-.822,.84),flap(.822,.84),flap(.822,2.191),flap(-.822,2.191),
                     '4B5D68' if kind=='u' else '637E8B')
                quad(flap(-.663,1.884,.898),flap(-.205,1.884,.898),
                     flap(-.205,2.073,.898),flap(-.663,2.073,.898),'D6DDDA')


def _van(x,y,d,long,*,apron=False,deck=None,style=None):
    """Truck orientation d points from the cab into the load body.
    Use +/-1 for the X lanes, +/-2 for the Y-facing equipment bays.

    obayashi08 in References/catalog.json shows the cab-over profile,
    tapered side windows and wheel wells on the apron during construction.
    https://www.isuzu.co.jp/product/elf/exterior/
    https://www.isuzu.co.jp/product/elf/model/d_van/
    These inform the cab, front tiers and cargo variants. The vehicles,
    bay occupations, sizes and colours are illustrative, not a KIX roster.
    """
    idx=(int(abs(x)*10)+int(y)*7)%4 if style is None else style
    base=deck if deck is not None else (.1 if apron else .071)
    name=f'cars.car.gse.{"box" if long else "utility"}.{idx}.{d}'
    # Cull the whole vehicle together, including all wheels and the cab.
    # Translation instances reuse the same stamped body on multiple stands.
    position=(x,y,base)
    far=1500 if y<-800 else 870
    if name in kit._meshes:
        kit.duplicate(name,position,far)
        return
    host=kit.cur
    kit.prototype(name)
    if long:
        length,h,paint,mark=((6.21,3.47,'CCD4D2','3D6477'),
                             (7.14,3.72,'D0D5D2','466B7A'),
                             (5.80,3.09,'8DA0A8','CDB488'),
                             (6.87,3.68,'BEC6C8','6E879F'))[idx]
    else:
        length,h,paint,mark=((3.44,2.84,'B4C6C7','5D707A'),
                             (3.08,1.46,'D8DAD6','536973'),
                             (4.13,2.97,'8B9FA7','A0B5BC'),
                             (3.74,2.68,'CDD2CC','6194A9'))[idx]
    r,w,b=(.419,1.218,1.129) if long else (.351,1.036,.988)
    sill=2*r+.127
    ink='29383F'
    def p(u,v,t):return u,v,G+t
    def panel(u,a,b,lo,hi,c):
        if u*(b-a)<0:a,b=b,a
        quad(p(u,a,lo),p(u,b,lo),p(u,b,hi),p(u,a,hi),c)
    def side_panel(s,a,b,c,d,col):
        quad(*(a,b,c,d)[::-s],col)
    def shell(rows,roof):
        rings=[]
        for z,front,rear,half,t,col in rows:
            rings.append([p(u,v,z) for u,v in (
                (front,-half+t),(front+t,-half),(rear-t,-half),(rear,-half+t),
                (rear,half-t),(rear-t,half),(front+t,half),(front,half-t))])
        faces=[(k,(k+1)%8,(k+1)%8+8,k+8) for k in range(8)]
        for j in range(len(rings)-1):
            kit.cur.add(rings[j]+rings[j+1],faces,rows[j][-1])
        kit.cur.add(rings[-1],[tuple(range(8))],roof)
        kit.cur.add(rings[0],[tuple(range(7,-1,-1))],ink)
    # Independent axle pairs. A narrow ladder frame leaves the wheel wells
    # open all the way around the tyre, including the side facing the wing.
    rear=length-(1.348 if long else .869)
    for u,half in ((-.844,b),(rear,w)):
        _axle(u,0,2*half-.085,r,0)
        box(p(u,0,r),(.142,2*half-.399,.153),ink)
    box(p(length*.5-.979,0,sill-.223),(length+1.861,1.205,.413),ink)
    # Both cab returns reach the arch lip. The short truck runs smaller
    # tyres, so a fixed-width return would leave an open slot at the step.
    fore,aft=-.844-r-.076,-.844+r+.076
    _mass((fore-2.186)*.5,0,fore+2.186,2*b-.074,.372,sill+.019,paint)
    _mass(-1.823,0,.792,2*b+.026,.376,.584,ink)
    _mass((aft-.127)*.5,0,-.127-aft,2*b-.067,r+.014,sill+.018,'64747B')
    # Tapered cab and a single hollow glass belt, with seats and dash
    # silhouetted against the opposite window even from above the canopy.
    ledge=1.51 if long else 1.403
    top=2.532 if long else 2.318
    shell(((sill,-2.154,-.099,b,.164,paint),
           (ledge,-2.09,-.137,b-.029,.161,'glass:solid:6A808B'),
           (top-.164,-1.818,-.192,b-.108,.142,ink),
           (top-.111,-1.843,-.169,b-.068,.118,paint),
           (top,-1.733,-.201,b-.139,.095,paint)),'D5DAD7')
    _mass(-1.704,0,.517,2*b-.444,ledge-.088,ledge+.066,ink)
    _mass(-.217,0,.066,2*b-.383,ledge-.029,top-.124,'3C515F')
    # Wheel and column on the vehicle's right. The camera often looks down
    # from the train, revealing both the lower sill and the dashboard.
    def wheel(a,q):
        return p(-1.382-q*.64*sin(a),.439+q*cos(a),ledge+.178+q*.768*sin(a))
    ring=[wheel(j*pi/6,radius) for radius in (.182,.144) for j in range(12)]
    kit.cur.add(ring,[(j,(j+1)%12,12+(j+1)%12,12+j) for j in range(12)],ink)
    kit.beam(wheel(0,0),p(-1.586,.439,ledge+.026),.077,.067,ink)
    kit.beam(wheel(0,.156),wheel(pi,.156),.042,.054,ink)
    for s in (-1,1):
        _mass(-.747,s*.443,.157,.455,ledge-.099,top-.409,'2D3D45')
        _mass(-.742,s*.443,.119,.327,top-.438,top-.303,'47575D')
        kit.beam(p(-1.966,s*(b-.111),ledge-.027),
                 p(-1.716,s*(b-.186),top-.11),.106,.083,paint)
        kit.beam(p(-.436,s*(b-.04),ledge-.053),
                 p(-.486,s*(b-.127),top-.111),.144,.117,paint)
        kit.beam(p(-1.762,s*(b-.188),top-.253),
                 p(-2.071,s*(b+.177),top-.342),.047,.048,ink)
        box(p(-2.069,s*(b+.177),top-.456),(.131,.128,.296),ink)
        kit.beam(p(-2.088,s*.153,ledge+.037),p(-2.023,s*.746,ledge+.242),.028,.023,ink)
        def side(u,z,t=.009):
            return p(u,s*(b+t-.029*(z-sill)/(ledge-sill)),z)
        side_panel(s,side(-1.833,ledge-.264),side(-1.407,ledge-.116),
                   side(-1.349,ledge-.044),side(-1.833,ledge-.044),'364D58')
        side_panel(s,side(-.711,ledge-.164),side(-.415,ledge-.164),
                   side(-.415,ledge-.092),side(-.711,ledge-.092),ink)
        side_panel(s,side(-.657,ledge-.139,.015),side(-.457,ledge-.139,.015),
                   side(-.457,ledge-.107,.015),side(-.657,ledge-.107,.015),'metal:9DAFB6')
        # Exposed arch lip and the return across the tyre.
        for u,half in ((-.844,b),(rear,w)):
            def arch(a,q):
                return [p(u+(r+q)*cos(j*pi/8),s*a,r+(r+q)*sin(j*pi/8))
                        for j in range(9)]
            a=arch(half-.28,.057)
            e=arch(half+.009,.057)
            f=arch(half+.009,.096)
            for first,last,c in ((a,e,ink),(e,f,paint if u<0 else '75838A')):
                kit.cur.add(first+last,[(j,j+1,j+10,j+9)[::s] for j in range(8)],c,8)
            _mass(u,s*(half-.139),.419,.21,sill-.066,sill+.036,ink)
            if u<0:
                for j in range(8):
                    a1,a2=f[j:j+2]
                    side_panel(s,a2,a1,side(a1[0],sill+.009),side(a2[0],sill+.009),paint)
        panel(-2.19,s*(b-.461),s*(b-.083),.632,sill-.026,ink)
        panel(-2.199,s*(b-.413),s*(b-.217),.658,sill-.061,'DCE4DE')
        panel(-2.208,s*(b-.187),s*(b-.11),.652,sill-.053,'DA873B')
        box(p(.774,s*(w-.176),sill-.183),(1.043,.217,.358),'8B999D')
        for u in (.384,1.156):
            _mass(u,s*(w-.112),.084,.113,sill-.391,sill+.006,'44515B')
    panel(-2.199,-.493,.493,.593,sill-.016,ink)
    panel(-2.232,-.395,.395,.669,.711,ALLOY)
    panel(-2.231,-.221,.221,.409,.53,'D7DBC8')
    for j in range(3):
        low=sill+.054+.068*j
        u=-2.165+.064*(low-sill)/(ledge-sill)
        panel(u,-.548+j*.05,.548-j*.05,low,low+.035,'46565D')
    _mass(length*.5,0,length+.048,2*w,sill-.011,sill+.124,'44515B')
    if not long and idx==1:
        # Recessed utility bed. Do not use the top of a solid box as a bed.
        _pad(length*.5,0,length-.114,2*w-.063,sill+.129,INK)
        for s in (-1,1):
            _mass(length*.5,s*(w-.043),length,.086,sill+.124,h,paint)
        for a in (.077,length-.077):
            _mass(a,0,.128,2*w-.154,sill+.124,h-.012,paint)
        _mass(.488,0,.674,1.502,sill+.122,h+.068,'809399')
    else:
        shell(((sill+.11,0,length,w-.015,.044,paint),
               (h-.109,0,length,w-.015,.044,'A5B1B4'),
               (h,.054,length-.05,w-.084,.059,paint)),'D6DAD5')
        for s in (-1,1):
            t=s*(w-.007)
            side_panel(s,p(.151,t,h-.633),p(length-.155,t,h-.633),
                       p(length-.155,t,h-.42),p(.151,t,h-.42),mark)
            panel(length+.014,s*.04,s*(w-.097),sill+.208,h-.179,'A6B1B2')
            panel(length+.036,s*.21,s*.264,sill+.244,h-.258,'6D8086')
            panel(length+.042,s*.193,s*.457,sill+.509,sill+.579,ink)
            for z in (sill+.392,h-.511):
                panel(length+.026,s*(w-.276),s*(w-.04),z,z+.074,'78898E')
        if long and idx==1:
            _mass(.602,0,1.12,1.613,h-.011,h+.261,'829297','C4CFCB')
            for j in (-1,0,1):
                _pad(.608,j*.388,.655,.148,h+.269,INK)
    _mass(length-.057,0,.141,2*w-.22,sill-.235,sill+.038,ink)
    for s in (-1,1):
        box(p(length+.036,s*(w-.332),sill-.111),(.091,.481,.191),ink)
        panel(length+.089,s*(w-.502),s*(w-.268),sill-.164,sill-.057,'A43A32')
        panel(length+.089,s*(w-.238),s*(w-.156),sill-.164,sill-.057,'D69344')
    if abs(d)==2:
        direction=d//2
        kit.cur.v=[(-direction*v,direction*u,t) for u,v,t in kit.cur.v]
    elif d<0:
        kit.cur.v=[(-u,-v,t) for u,v,t in kit.cur.v]
    kit.duplicate(name,position,far)
    kit.cur=host


def _service(s):
    """The inboard row of stands faces the terminal from the station side.

    Equipment staging and the maintenance courts now fit between adjacent
    stands, away from the two fan-outs around the tips. All positions and
    the depth of the back apron are fitted to the existing landside sheds.
    """
    def strip(l,r,b,t,z,c):
        _pad(s*(l+r)*.5,(b+t)*.5,r-l,t-b,z,c)
    strip(371.,397.,-142.,-40.,.037,'666F73')
    strip(372.,403.,-72.4,-37.6,.047,'646B6F')
    strip(376.,403.,-146.4,-121.6,.047,'646B6F')
    strip(390.,404.,-184.,1.95,.051,'5B646A')
    # Tower service trucks approach at the inner end, clear of every nose.
    strip(392.,401.,-14.5,69.3,.113,'687273')
    for u in ((398.,) if s<0 else (398.,621.,846.)):
        strip(u-5.,u+5.,-30.,-29.5,.086,'626C6D')
    # Equipment courts fit between neighbouring lead-in marks.
    # The vans occupy individual bays, the dolly strip stands separately.
    courts=((415.,2),(493.5,2),(569.,2),(641.,2),(721.,2)) if s<0 else (
            (412.,3),(493.,4),(553.,6),(604.,2),(690.,2),(766.,2))
    for a,bays in courts:
        span=bays*4.25
        strip(a-span-1,a+span+1,36.,48.,.115,'747F82')
        for j in range(bays+1):
            i=a-span+j*8.5
            strip(i-.076,i+.076,36.1,47.9,.128,'B0B29B')
        strip(a-span,a+span,36.06,36.28,.133,'B0B29B')
    # Even the shortest box truck nearly spans the 8.5 m pitch. Use the
    # 12 m depth, leaving the full body and both mirrors inside the lines.
    fleet = ((410.75,44.74,-2,True,3),(497.75,40.91,2,False,1),
             (573.25,39.7,2,True,2),(645.25,43.76,-2,True,0),
             (716.75,43.11,-2,False,3)) if s<0 else (
            (460.,29,1,True,0),(521.,36,-1,False,3),(599.75,44.62,-2,True,1),
            (685.75,40.19,2,True,2),(770.25,40.58,2,False,1))
    for u,y,heading,long,style in fleet:
        deck=.115 if abs(heading)==2 else .1
        _van(s*u,y,heading,long,apron=True,deck=deck,style=style)
    for u in ((422.,505.,582.,662.,727.,798.) if s<0 else (424.,533.,584.,677.,743.,803.)):
        _light(s*u,59.1,16.7)
    # Gate-to-gate centre spacings are no longer constant. Place each
    # apron flood mast in an actual gap, off the service carriageway.
    for n in range(9,33):
        a,b=GATES[n],GATES[n+1]
        x=(a.x+b.x)*.5
        if s*x>0 and b.x-a.x>36.:
            _light(x,123.91,13.49)


def _bend(x,y,r,side,turn,start,end,z,color):
    """Quarter-circle service lane or inset marking, in the local end frame."""
    def p(i,d):
        a = i*pi/24
        return side*(x+(r+d)*sin(a)),y-turn*(r+d)*cos(a),G+z
    for i in range(12):
        quad(p(i,start),p(i,end),p(i+1,end),p(i+1,start),color)


def _end(s):
    tag = 'north' if s<0 else 'south'
    # Split on X. A single span across both wings would also be submitted
    # to the central shadow and reflection passes from the terminal.
    batch('island.horizon.apron.'+tag,1980)
    _buildings(s)
    def area(l,r,b,t,z,c):
        _pad(s*(l+r)*.5,(b+t)*.5,r-l,t-b,z,c)
    # Butt against air_ramp_ground at Y=112 and X=880. Keep the complete
    # footprint of every parked aircraft at one elevation on both sides.
    edge = 1023 if s<0 else 1366
    area(404,880,-14.5,112,.1,'A9B2B2')
    # The apron paving terminates at the y=310 feeder shoulder.
    area(880,edge,-14.5,288.5,.1,'A1ADA9')
    area(937.847,938.153,-22.,205.,.152,'D7AE53')
    if s>0: area(938.,945.5,-29.5,-14.5,.1,'A1ADA9')
    area(880,edge,190,224,.13,'6E7778')
    area(880,edge,263.3,313.6,.118,'6B7175')
    for y in (205.,270.,310.):
        area(880,edge,y-.153,y+.153,.15,'D7AE53')
    # Rounded turf islands beyond the shoulder, with dark sealed edges.
    for j in range(1 if s<0 else 3):
        u = 958.+j*132.
        for r,z,tint in ((12.8,.165,'777B6C'),(11.7,.18,'727F48')):
            area(u-42,u+42,289.-r,289.+r,z,tint)
            for k in (-1,1):
                x = s*(u+k*42)
                def end(i):
                    a = pi*i/9.
                    return x+s*k*r*sin(a),289.+r*cos(a),G+z
                for i in range(9):
                    tri((x,289.,G+z),*(end(i+1),end(i))[::s*k],tint)
    # Yellow lead-in markings, expansion joints and equipment clear zones.
    for j in range(23):
        u = 842.+j*9.
        area(u-.039,u+.039,81.,175. if u>880 else 111.9,.117,'858B87')
    for v in (88.,96.,104.,111.86):
        area(836.,1110.,v-.041,v+.041,.119,'828B88')
    for v in (129.,136.,158.,177.):
        area(880.,1110.,v-.039,v+.039,.119,'7F8989')
    for j in (() if s<0 else (3,)):
        u = 944.+j*78.
        area(u-.158,u+.158,112.22,190.,.128,'D3A13E')
        area(u-15.,u+15.,111.78,112.22,.128,'D3A13E')
        for k in (-1,1):
            v = u+k*26.
            area(v-.14,v+.14,103.,159.,.129,'B87467')
    # Continue to the remote stands beyond the crossovers.
    for u,v in (((1002.,77.),(1171.,92.)) if s<0 else ((1010.,102.),(1162.,77.),(1336.,88.))):
        _light(s*u,v,19.4)

    batch('island.horizon.lanes.'+tag,890)
    area(251.,404.,19.,79.9,.071,'858F91')
    area(381.,404.,1.9,19.,.063,'727C79')
    # Keep the service road under the fixed bridge throat. It wraps the
    # end of the wing inside the three nose-in stands, not under the jets.
    for half,z,c in ((4.6,.136,'929896'),(4.18,.145,'5E686C')):
        area(231.,836.,69.3-half,69.3+half,z,c)
        area(850.-half,850.+half,83.3,104.5,z,c)
        _bend(836.,83.3,14.,s,1,-half,half,z,c)
        _bend(836.,104.5,14.,s,-1,-half,half,z,c)
    for k in (-1,1):
        v=3.86*k
        area(231.,836.,69.2+v,69.4+v,.162,LINE)
        area(849.9+v,850.1+v,83.3,104.5,.162,LINE)
        _bend(836.,83.3,14.,s,1,v-.1,v+.1,.162,LINE)
        _bend(836.,104.5,14.,s,-1,v-.1,v+.1,.162,LINE)
    for i in range(68):
        u=235.+8.88*i
        area(u-1.93,u+1.93,69.197,69.403,.163,LINE)
    for v in (88.4,97.8):
        area(849.883,850.117,v-1.96,v+1.96,.163,LINE)
    # Keep the 19 m dolly strips clear of the parked aircraft and of
    # domestic pier 40's footing (west edge near X=492.4).
    stands = ((414,53.,'uc-'),(493.5,54.,'-c'),(569.,53.,'p-u'),(641.,54.,'cc'),
              (966.7,70.2,'upa'),(986.6,108.1,'a-cp')) if s<0 else (
              (480.5,51.9,'u-'),(552,28,'apc'),(690.,53.5,'-u-c'),(963.,62.,'c-p'))
    for i,y,loads in stands:
        _vehicles(i*s,y,s,loads)
    _service(s)


def build():
    _ranges()
    _mainland()
    _akashi()
    _port()
    _island_two()
    cars={}
    _terminal_two(cars)
    _sora_park()
    _freight()
    _access(cars)
    _arrival_road()
    _bridge_edges()
    _revetment()
    _apron_link()
    _courts()
    _verges()
    for side in (-1,1):
        _end(side)
