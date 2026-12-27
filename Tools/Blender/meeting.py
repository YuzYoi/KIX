"""Landside furniture on 4F, in metres.

nkh_6 and daas02 inform the open sightlines, polished metal and service
islands. The twin seats use pop0_01 as a *gate-side* design reference.
Furniture locations, dimensions, colours and signage are interpretive.
"""
from math import pi, sin, cos
from random import Random

from kit import batch, duplicate, block, box, beam, tube, quad, tri, sign, lightbox
from terminal import B

CHROME = 'metal:CBD2D4'
ALLOY = 'metal:9AA8AF'
GRAPHITE = 'metal:3A474F'
SHADE = '1D2B38'
IVORY = 'E3E4DE'
WOOD = 'C19767'
LIGHT = 'light:FFF2DA'


def place(label, centres, cutoff, draw, footprints):
    """Share geometry and derive each walk blocker from the same placement."""
    key='dep.meeting.'+label
    a,b=centres[0]
    batch(key,cutoff)
    draw(a,b)
    for x,y in centres[1:]:
        duplicate(key,(x-a,y-b,0),cutoff)
    for x,y in centres:
        for l,m,r,n in footprints:
            block(x+l,y+m,x+r,y+n,0)


def seating(x,y):
    # Two rows of moulded shells facing the counter aisles. The turned edge
    # of the seat and tip of the back follow one continuous section.
    profile=((.718,.406),(.71,.452),(.676,.473),(.36,.439),
             (.29,.451),(.251,.494),(.134,.974),(.112,.997),
             (.07,.988),(.207,.46),(.263,.406),(.352,.388))
    for s in (-1,1):
        box((x+s*.397,y,.338),(.136,3.31,.086),GRAPHITE)
        for dy in (-1.064,1.064):
            beam((x+s*.376,y+dy,.352),(x+s*.665,y+dy,.046),.092,.073,CHROME)
            beam((x+s*.399,y+dy,.322),(x+s*.186,y+dy,.049),.088,.069,ALLOY)
            for dx in (.181,.683):
                tube((x+s*dx,y+dy,0),(x+s*dx,y+dy,.036),.063,SHADE,8)
                box((x+s*dx,y+dy,.047),(.145,.102,.03),ALLOY)
        for j in (-2,-1,1,2):
            v=y+j*.675
            colour='364F64' if j*s in (-2,1) else '294255'
            def vertex(i,k):
                u,z=profile[i]
                # A small taper keeps the back visibly lighter than the pan.
                return x+s*u,v+k*(.302-.033*max(0,z-.51)),z
            # A chamfer, not a second skin over the last 31 mm of fabric.
            # Follow the joint at the lumbar bend on both sides of the shell.
            rim=((.711,.413),(.704,.448),(.674,.466),(.36,.432),
                 (.287,.445),(.245,.491),(.128,.971),(.11,.99),
                 (.078,.983),(.213,.463),(.266,.412),(.352,.395))
            for i in range(len(profile)):
                # Opposing rows mirror X. Keep the fabric normal outward.
                quad(vertex(i-1,-s),vertex(i-1,s),vertex(i,s),vertex(i,-s),
                     colour if i in range(1,9) else SHADE)
            for k in (-1,1):
                def inner(i):
                    u,z=rim[i]
                    return x+s*u,v+k*(.313-.033*max(0,z-.51)),z
                for i in range(len(profile)):
                    a,b=(i-1,i) if s*k<0 else (i,i-1)
                    quad(vertex(a,k),vertex(b,k),inner(b),inner(a),SHADE)
                for a,b,c in ((0,1,2),(0,2,3),(0,3,11),(11,3,4),(11,4,10),
                              (10,4,5),(10,5,9),(9,5,6),(9,6,8),(8,6,7)):
                    if s*k>0:
                        b,c=c,b
                    tri(inner(a),inner(b),inner(c),colour)
            box((x+s*.541,v,.394),(.105,.349,.056),ALLOY)
        for slot in (-2.5,-1.5,-.5,.5,1.5,2.5):
            v=y+slot*.675
            beam((x+s*.349,v,.346),(x+s*.24,v,.67),.042,.052,ALLOY)
            beam((x+s*.268,v,.636),(x+s*.584,v,.629),.046,.038,CHROME)
            box((x+s*.42,v,.667),(.391,.057,.044),GRAPHITE)
            tube((x+s*.61,v-.029,.667),(x+s*.61,v+.029,.667),.022,GRAPHITE,8)
    # Shared timber writing surface and a pair of low-voltage outlets.
    box((x,y,.42),(.672,.5,.167),GRAPHITE)
    box((x,y,.524),(1.282,.597,.061),WOOD)
    for s in (-1,1):
        box((x+s*.639,y,.526),(.015,.598,.063),ALLOY)
        box((x+s*.339,y,.425),(.028,.287,.11),SHADE)
        for d in (-1,1):
            box((x+s*.354,y+d*.065,.43),(.003,.047,.019),CHROME)
            box((x+s*.356,y+d*.065,.43),(.002,.034,.009),SHADE)
        box((x+s*.355,y,.461),(.005,.018,.006),'light:6BEFC3')
        # Flip-up power grommet and thin stainless surround.
        box((x+s*.16,y,.555),(.139,.231,.003),ALLOY)
        box((x+s*.16,y,.558),(.12,.216,.005),GRAPHITE)
        for k in (-1,1):
            box((x+s*.158,y+k*.05,.562),(.056,.037,.004),SHADE)
            box((x+s*.158,y+k*.05,.565),(.023,.009,.003),CHROME)
        box((x+s*.194,y,.563),(.008,.014,.004),'light:6BEFC3')


def planter(x,y,form=0):
    # Dense aspidistra in tapered powder-coated planters. Each blade folds
    # along its midrib, catching light differently on each side.
    rng=Random(42+form*29)
    tube((x,y,0),(x,y,.078),.266,GRAPHITE,16)
    for i in range(20):
        def corner(j,r,z):
            angle=j*pi/10
            return x+r*cos(angle),y+r*sin(angle),z
        quad(corner(i,.286,.074),corner(i+1,.286,.074),
             corner(i+1,.354,.502),corner(i,.354,.502),IVORY)
    tube((x,y,.502),(x,y,.529),.362,ALLOY,20)
    tube((x,y,.529),(x,y,.534),.335,'564336',20)
    for i in range((58,50,55)[form]):
        a=i*2.39996+form*1.44
        c,s=cos(a),sin(a)
        d=rng.uniform(.105,.55)
        h=(1.125,1.238,1.013)[form]-d*.955+rng.uniform(-.24,.1)
        width=rng.uniform(.035,.081)
        tint=rng.choice(('2F5743','46694A','638447','4C7244','577D42','365336'))
        def blade(t,k):
            reach=.148+(d-.148)*t*t
            w=sin(t*pi)*width*k
            return (x+c*reach-s*w, y+s*reach+c*w,
                    .535+h*sin(t*1.93)+abs(w)*.366)
        for k in (-1,1):
            tri(blade(0,0),blade(.47,k),blade(.47,0),'leaf:'+tint)
            quad(blade(.47,0),blade(.47,k),blade(.76,k),blade(.76,0),'leaf:'+tint)
            tri(blade(.76,0),blade(.76,k),blade(1,0),'leaf:'+tint)


def repack(x,y):
    # A low plate with a separate readout, plus a two-case sorting bench.
    box((x+.39,y,.326),(2.054,.855,.042),GRAPHITE)
    for side in (-1,1):
        u=x+.39+side*.916
        for dy in (-.334,.334):
            box((u,y+dy,.256),(.074,.075,.456),ALLOY)
            box((u,y+dy,.021),(.115,.128,.042),SHADE)
        box((u,y,.12),(.064,.69,.055),ALLOY)
    box((x+.39,y,.471),(2.05,.854,.062),CHROME)
    for j in range(13):
        box((x+.39,y+(j-6)*.064,.509),(2.04,.035,.015),GRAPHITE)
    for side in (-1,1):
        box((x+.39,y+side*.416,.481),(2.061,.037,.028),WOOD)
        tube((x+.39+side*.99,y-.362,.564),(x+.39+side*.99,y+.362,.564),
             .014,CHROME,8)
        for v in (y-.361,y+.361):
            tube((x+.39+side*.99,v,.504),(x+.39+side*.99,v,.567),.014,CHROME,8)
    u=x-1.036
    box((u,y,.044),(.739,.741,.088),SHADE)
    box((u,y,.098),(.772,.772,.039),ALLOY)
    for j in range(-8,9):
        box((u+j*.042,y,.122),(.018,.731,.01),GRAPHITE)
    box((u,y+.395,.622),(.066,.061,1.24),CHROME)
    box((u,y+.391,1.17),(.329,.083,.165),SHADE)
    box((u,y+.346,1.172),(.302,.012,.124),'163F42')
    # Small zeroed readout, made from the same geometry as the fittings.
    for k in (-1,1):
        for j in (-1,1):
            box((u+k*.039+j*.018,y+.338,1.172),(.009,.007,.07),'light:95EEC7')
            box((u+k*.039,y+.338,1.172+j*.036),(.043,.007,.008),'light:95EEC7')
    box((u,y+.338,1.137),(.009,.007,.009),'light:95EEC7')
    # The weighed value is electronic. The header above it is a fixed
    # two-sided enamel plate with a folded rim and black centre gasket.
    # The post ends between the two recessed enamel sheets. A full-width
    # 51 mm stem would protrude through both faces of the 57 mm case.
    box((u,y+.395,1.334),(.045,.031,.184),ALLOY)
    lightbox((u,y+.395,1.614),.409,.398,(0,-1),'can_scale','can_scale',
             depth=.057,trim=.014)


def locator(x,y,z):
    """One small four-sided diffused box on a ferrule, as in daas01."""
    tube((x,y,z-.219),(x,y,z-.137),.071,GRAPHITE,10)
    box((x,y,z),(.486,.486,.288),SHADE)
    for s in (-1,1):
        sign((x,y+s*.245,z),.444,.259,(0,s),'can_i')
        sign((x+s*.245,y,z),.444,.259,(s,0),'can_i')
        box((x,y,z+s*.146),(.508,.508,.016),ALLOY)
        for r in (-1,1):
            box((x+s*.235,y+r*.235,z),(.024,.024,.279),GRAPHITE)


def console(x,y,z):
    # Operators face the passengers. The monitor and keyboard are on
    # the same side; the aisle sees a metal back with a restrained vent.
    box((x,y,z+.011),(.302,.204,.022),ALLOY)
    box((x,y-.038,z+.154),(.063,.046,.272),GRAPHITE)
    box((x,y,z+.318),(.511,.047,.31),SHADE)
    box((x,y+.024,z+.32),(.482,.007,.277),'16232B')
    box((x,y-.04,z+.295),(.202,.037,.142),GRAPHITE)
    for j in range(4):
        box((x,y-.06,z+.328+j*.008),(.165,.005,.004),SHADE)
    box((x,y+.265,z+.012),(.377,.137,.024),GRAPHITE)
    for j in range(4):
        box((x,y+.216+j*.028,z+.025),(.351,.021,.006),ALLOY)
    box((x+.256,y+.25,z+.017),(.063,.096,.034),CHROME)


def handset(x,y,z):
    # Pale desk phone and cradle, after the counter photograph, JATA p.8.
    box((x,y,z+.028),(.203,.219,.056),'DAD9CD')
    box((x-.057,y,z+.069),(.064,.183,.029),ALLOY)
    box((x-.056,y,z+.112),(.043,.17,.029),IVORY)
    for s in (-1,1):
        box((x-.056,y+s*.076,z+.094),(.054,.053,.058),IVORY)
    box((x+.033,y+.057,z+.058),(.076,.04,.007),GRAPHITE)
    for i in range(4):
        box((x+.033,y+.014-i*.023,z+.061),(.074,.015,.009),'AEAD9D')


def notice(x,y,z,key):
    # Folded A4 sign holder. The dark clips sit under the printed area.
    box((x,y,z+.007),(.254,.133,.014),ALLOY)
    box((x,y,z+.173),(.229,.017,.326),IVORY)
    sign((x,y-.01,z+.178),.211,.301,(0,-1),key)
    box((x,y-.007,z+.0195),(.23,.022,.011),GRAPHITE,caps=(False,True))


def rack(x,y,z,order):
    # Separate pockets so all three destinations are readable. Distinct
    # stock levels keep the edges of the guidebooks visible behind the lip.
    width=len(order)*.159
    box((x,y,z+.011),(width+.008,.145,.022),ALLOY)
    box((x,y+.068,z+.138),(width,.011,.251),IVORY)
    for j,city in enumerate(order):
        u=x+(j-(len(order)-1)*.5)*.159
        h=.254
        rise={'Osaka':.012,'Kyoto':.026,'Nara':.0}[city]
        if rise:
            box((u,y,z+.022+rise/2),(.139,.121,rise),ALLOY)
        depth=(.046,.068,.037)[j%3]
        box((u,y+.06-depth/2,z+.022+rise+h/2),(.137,depth,h),'E3DECF')
        sign((u,y+.059-depth,z+.022+rise+h/2),.134,h-.003,(0,-1),'can_leaflet'+city)
        box((u-.076,y,z+.098),(.006,.14,.166),ALLOY)
    box((x+width/2-.002,y,z+.098),(.006,.14,.166),ALLOY)
    box((x,y-.067,z+.073),(width,.009,.106),'glass:C1D7E3')



def information(x,y):
    # Returned counter with a lower accessible shelf and radiused end panels.
    # One stepped shell. Each return runs counter-clockwise with its side,
    # so the light strip, shelf and body have no coincident end caps.
    def rim(w,d,z):
        return [(x+s*(w+d*cos(a)),y+s*d*sin(a),z)
                for s in (1,-1) for a in ((i-6)*pi/12 for i in range(13))]
    def join(lo,hi,mat):
        for i in range(len(lo)):
            quad(lo[i-1],lo[i],hi[i],hi[i-1],mat)
    z=0.
    previous=None
    for top,w,d,mat in ((.122,1.375,.431,GRAPHITE),(.2315,1.434,.476,ALLOY),
                        (.8555,1.435,.477,IVORY),(.9285,1.44,.48,GRAPHITE),
                        (.9495,1.441,.484,LIGHT),(1.0325,1.478,.502,WOOD)):
        bottom=rim(w,d,z)
        if previous is not None:
            join(previous,bottom,mat)
        previous=rim(w,d,top)
        join(bottom,previous,mat)
        z=top
    for i in range(len(previous)):
        tri((x,y,z),previous[i-1],previous[i],WOOD)
    # A narrow blue enamel sign faces arriving passengers only.
    for s in (-1,1):
        for j in (-1,1):
            box((x+.958*j,y+s*.48,.539),(.014,.007,.612),ALLOY)
    lightbox((x,y-.485,.553),1.215,.404,(0,-1),'can_infoDesk',depth=.031,trim=.013)
    box((x+2.344,y,.754),(1.049,.946,.067),WOOD)
    box((x+2.353,y,.708),(.994,.834,.039),GRAPHITE)
    box((x+2.788,y,.379),(.089,.79,.716),ALLOY)
    box((x+2.788,y,.035),(.127,.817,.07),GRAPHITE,caps=(False,True))
    console(x+.47,y-.045,1.033)
    notice(x-.89,y-.291,1.033,'can_helpGround')
    handset(x-.495,y-.064,1.033)
    rack(x+1.272,y-.16,1.0325,('Kyoto','Osaka','Nara'))
    u=x-1.503
    tube((u,y,1.026),(u,y,2.784),.055,ALLOY,12)
    locator(u,y,2.956)
    # Retaining clips on the return side of the 4F guide. A staff member
    # behind the desk sees a brushed aluminium back rather than a second map.
    for h in (1.305,2.242):
        box((u,y-.076,h),(.112,.147,.042),ALLOY)
    box((u,y-.155,1.777),(.548,.066,1.185),ALLOY)
    box((u,y-.189,1.777),(.51,.005,1.14),SHADE)
    sign((u,y-.193,1.777),.49,1.12,(0,-1),'can_directory4')
    for s in (-1,1):
        box((u+s*.26,y-.19,1.777),(.013,.015,1.151),CHROME)



def build():
    # The long cross-aisle and the D/E centreline stay empty. All placements
    # lie in the gaps between BANKS or on the landside of the check-in desks.
    pairs=[(i*B,y) for i in (-5.5,-2.75,2.75,5.5) for y in (23.2,34.6)]
    pairs.extend((i*B,29.2) for i in (-8.,-.75,.75,8.))
    place('seats',pairs,69,seating,[(-.76,-1.74,.76,1.74)])
    pots=[(x,y+(2.32 if y<30 else -2.32)) for x,y in pairs]
    # Standard planters, with three independently grown canopies. Keep
    # the blocker order identical to the original aisle arrangement.
    for i,(x,y) in enumerate(pots):
        form=i%3
        key='dep.meeting.pots'+(str(form) if form else '')
        if i<3:
            batch(key,48)
            planter(x,y,form)
        else:
            a,b=pots[form]
            duplicate(key,(x-a,y-b,0),48)
        block(x-.555,y-.555,x+.555,y+.555,0)
    scales=[(i*B,y) for i,y in ((-8,16.3),(-5.5,40),(-2.75,17),(2.75,17),(5.5,39.2),(8,16.3))]
    place('repack',scales,57,repack,[(-1.46,-.44,1.46,.44)])
    place('information',[(3*B,8.6)],115,information,
          [(-1.5,-.504,2.87,.504),(-1.98,-.42,-1.5,.42)])
