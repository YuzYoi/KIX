"""Canyon fit-out derived from daas01 and Kan_008. Locations and fabrication
dimensions are visual estimates. Slotted skylight follows the fitted roof curve.
The 1F circulation and service footprints are registered by arrivals.py.
"""
from math import ceil, sin, cos, pi
from kit import batch, duplicate, box, beam, quad, tri, tube, sign, block, walk, lightbox, continuous_x
from terminal import (slab, F1, F2, F3_PUBLIC, B, TOP, roof, ARCADE_EDGE,
                      BAYS, LIMIT, DOORS, LOW_JOIN, HIGH_JOIN, LIFT_X, LIFT_HALF, guard_runs, LINK_AXES,
                      LINK_X, LINK_GLASS, LINK_HALF, CORE_AXES, RED_AXES,
                      CORE_X, CORE_Y, OCHRE_Y, CLAIM_DOORS, PUBLIC_LANDING, solid_intervals)

METAL='metal:A6B1B6'
AL='metal:CFD3D4'
SILL='metal:535D65'
FRAME='metal:253946'
BRONZE='metal:A27951'
TEAL='metal:1A6956'
PANE='glass:659496'
BULB='light:FFF4DB'
BLUE='wall:4485A6'
TINT='wall:41585C'
RUBBER='303C3D'


def repeat(name,offsets,width,far):
    for i in offsets:
        if i:
            duplicate(name,(i*width,0,0),far)


def skylight():
    # Each bay has eight slotted light wells, collinear with the glazing bars.
    # Shade the sides and the lane between the slots, not the whole roof.
    batch('can.daylight',270)
    mat='roof:B8B1A7'
    def p(x,y):
        return (x,y,roof(y)-.205)
    def panel(x0,x1,y0,y1):
        quad(p(x0,y0),p(x1,y0),p(x1,y1),p(x0,y1),mat)
    for a,b in ((-23.4,-20.75),(-6.75,-5.4),(-5.4,-1.8),(-1.8,1.8)):
        panel(0,B,a,b)
    stride=B/8
    r=.666
    for i in range(8):
        x=(i+.5)*stride
        for s in (-1,1):
            panel(x+s*r,x+s*stride/2,-20.75,-6.75)
        for end,y in ((-1,-20.75),(1,-6.75)):
            for j in range(6):
                u=pi*j/6
                v=pi*(j+1)/6
                a=x-r*cos(u)
                b=x-r*cos(v)
                ax=p(a,y-end*(1-sin(u))*r)
                bx=p(b,y-end*(1-sin(v))*r)
                # A continuous rounded end on the opaque strip.
                if j==2:
                    tri(p(a,y),p(b,y),ax,mat)
                elif j==3:
                    tri(p(a,y),p(b,y),bx,mat)
                else:
                    quad(p(a,y),p(b,y),bx,ax,mat)
    repeat('can.daylight',BAYS,B,270)
    batch('can.lamps',92)
    # Suspend each pendant from a glazing bar at the mid-bay cross beam.
    # The old 3.6 / 10.8 m row put alternate lamps inside the ochre roofs.
    for x in (1.8,9.0):
        y=-19.8
        t=roof(y)-.39
        box((x,y,t+.147),(.141,.118,.052),SILL)
        tube((x,y,t-1.66),(x,y,t+.139),.019,SILL,6)
        box((x,y,t-1.54),(.22,.19,.26),AL)
        tube((x,y,t-1.825),(x,y,t-1.661),.24,AL,12)
        tube((x,y,t-1.85),(x,y,t-1.821),.208,BULB,12)
    repeat('can.lamps',range(-9,10),B,92)


def section():
    # Complete the rear arcade and register the outer edge of the 2F floor.
    # The central section is already meshed by terminal.entrance().
    batch('can.arcade.deck',260)
    slab(-2*B,ARCADE_EDGE,-B,4,F2,.885,'wall:E69B88','floor:BCB8AF')
    for i in BAYS:
        if i not in (-2,-1,0,1):
            duplicate('can.arcade.deck',((i+2)*B,0,0),260)
    batch('can.arcade',150)
    for z in (F2,F3_PUBLIC,0):
        box((B/2,.245,z-.91),(B,.18,.043),BULB)
    box((B/2,TOP-.013,-.131),(B,.032,.105),METAL)
    box((B/2,TOP-.013,-.82),(B,.029,.067),SILL)
    repeat('can.arcade',BAYS,B,150)
    batch('can.arcade.headers',175)
    for z,d,h in ((F1,6.01,4.18),(F2,5.91,4.18),(F3_PUBLIC,4.1,3.88)):
        # Dark head panel, recessed window and narrow backlit reveal.
        cuts=[PUBLIC_LANDING] if z==F2 else []
        for a,b in solid_intervals(-10*B,10*B,cuts):
            box(((a+b)/2,4.30,z+(d+h)/2),(b-a,.30,d-h+.04),TINT)
            box(((a+b)/2,4.034,z+3.97),(b-a,.076,.189),FRAME)
            box(((a+b)/2,3.97,z+3.61),(b-a,.08,.038),BULB)
        # On 2F/3F the closed, backed cases in showcases() and arcade.py
        # already have their own fronts. Keep the rear windows on 1F only.
        if z==F1:
            for i in range(-60,60):
                x=1.2+i*2.4
                for l,r in solid_intervals(x-1.18,x+1.18,CLAIM_DOORS):
                    quad((l,4.003,z+.15),(r,4.003,z+.15),
                         (r,4.003,z+3.47),(l,4.003,z+3.47),PANE)
    # Keep the outer faces on the original datum. The metal returns
    # butt against the deck without cutting across its end caps.
    def fascia(a,b):
        for z in (F2,F3_PUBLIC):
            box(((a+b)/2,ARCADE_EDGE-.0145,z-.131),(b-a,.029,.105),METAL)
            box(((a+b)/2,ARCADE_EDGE-.01375,z-.82),(b-a,.0275,.067),SILL)
    batch('can.arcade.fascia',150)
    fascia(0,B)
    repeat('can.arcade.fascia',(i for i in BAYS if i!=1),B,150)
    batch('can.arcade.reveal',150)
    fascia(B,LIFT_X-LIFT_HALF)
    fascia(LIFT_X+LIFT_HALF,2*B)
    public_galleries()
    # High exit signs belong above the closed 4F sliding modules.
    batch('can.doorheads',112)
    for x in DOORS:
        lightbox((x,-26.734,2.93),.68,.34,(0,1),'can_exit',depth=.104,trim=.019)
        box((x,-26.738,2.49),(3.72,.13,.063),AL)
        box((x,-26.689,2.448),(3.61,.052,.017),BULB)


def public_galleries():
    """The two galleries share only the operating elevator landing."""
    for z in (F2,F3_PUBLIC):
        walk(-LIMIT,ARCADE_EDGE,LIMIT,3.7,z)
        for i in range(-10,11,2):
            block(i*B-.72,-.36,i*B+.72,1.1,z)
        openings=[(LIFT_X-LIFT_HALF,LIFT_X+LIFT_HALF)]
        if z==F2:
            openings.extend((x-LINK_GLASS,x+LINK_GLASS) for x in DOORS)
        batch('can.arcade.second' if z==F2 else 'can.arcade.third',160)
        guard_runs(ARCADE_EDGE,z,-LIMIT,LIMIT,openings)


def glass_seat(x,a,b,h):
    # Two sloping compression lips on the existing aluminium shoe. Their
    # lower edges tuck into the metal. The centre meets the single pane.
    lip=((x-.021,h-.001),(x,h+.010),(x+.021,h-.001))
    for (u,p),(v,q) in zip(lip,lip[1:]):
        quad((u,a,p),(v,a,q),(v,b,q),(u,b,p),RUBBER)


def rail_fittings():
    """JATA 2021 p.19, right photo. The saddle joins the two parallel rails.
    Shoe, sleeve and seal dimensions are visual estimates. The low 2F rail
    has its own post spacing and no intermediate rail.
    """
    # One pair of castings serves both levels. Cull pairs away from the eye
    # independently of the long screen. Their 46 mm rings disappear first.
    name='can.bridge.fittings'
    far=12
    batch(name,far)
    first=HIGH_JOIN+(TOP-HIGH_JOIN)/ceil((TOP-HIGH_JOIN)/1.55)
    for s in (-1,1):
        x=LINK_X+s*LINK_GLASS
        # The glass is clamped behind the post. A small boot spreads
        # the post load into the continuous 194 mm floor channel.
        box((x,first,1.206),(.018,.049,2.102),RUBBER)
        box((x,first,.049),(.171,.156,.017),SILL)
        box((x,first,.126),(.111,.094,.153),METAL)
        u=x-s*.092
        tube((u,first-.023,1.01),(u,first+.023,1.01),.040,AL,8)
        box((x-s*.071,first,.913),(.067,.039,.173),AL)
    # Cast sleeves match the tall upper walk, with low glass below.
    for z,axes,start,end in ((F2,DOORS,LOW_JOIN,ARCADE_EDGE),(0,LINK_AXES,HIGH_JOIN,TOP)):
        if z:continue
        count=ceil((end-start)/1.55)
        for j in range(1,count):
            y=start+(end-start)*j/count
            for cx in axes:
                if cx==LINK_X and j==1:continue
                duplicate(name,(cx-LINK_X,y-first,z),far)


def links():
    for z,axes,a,end in ((F2,DOORS,LOW_JOIN,ARCADE_EDGE),(0,LINK_AXES,HIGH_JOIN,TOP)):
        name='can.soffit.'+('2' if z else '4')
        batch(name,105)
        base=axes[0]
        length=end-a
        mid=a+length*.5
        for side in (-1,1):
            pane=base+side*LINK_GLASS
            glass_seat(pane,a+.02,end-.02,z+.164)
            box((pane,mid,z+(1.106 if z else 2.255)),(.023,length-.04,.010),RUBBER)
            x=base+side*(LINK_HALF-.17)
            box((x,mid,z-1.17),(.145,length-.024,.165),SILL)
            box((x,mid,z-1.265),(.211,length-.015,.07),METAL)
            edge=base+side*(LINK_HALF+.005)
            box((edge,mid,z-.072),(.041,length,.068),AL)
            box((edge,mid,z-1.095),(.034,length-.026,.048),SILL)
        for k in range(1,ceil(length/3)):
            box((base,a+k*3,z-1.185),(2*LINK_HALF-.36,.083,.109),METAL)
        for x in axes[1:]:duplicate(name,(x-base,0,0),105)

    # JATA p.19. The blue infill sits behind the existing full-height pane
    # in terminal.canyon_repeat(). No second reflecting sheet on the insert.
    batch('can.bridge.inserts',83)
    for side in (-1,1):
        x=LINK_X+side*LINK_GLASS
        a,b=-13.90,-11.82
        mid=(a+b)/2
        box((x+side*.084,mid,1.261),(.073,b-a,2.474),'5994B4')
        for y in (a,b):
            box((x+side*.053,y,1.251),(.156,.088,2.502),AL)
            box((x-side*.031,y,1.279),(.018,.049,2.394),SILL)
        box((x+side*.041,mid,2.507),(.185,b-a+.108,.086),AL)
        box((x+side*.053,mid,2.451),(.157,b-a-.077,.023),FRAME)
        box((x+side*.085,mid,.142),(.105,b-a,.24),METAL)
    duplicate('can.bridge.inserts',(2*B,0,0),83)
    rail_fittings()


def lifts():
    # Stationary cars, counterweight runs and green car-top rails are visible
    # through the glass. They stay inside the existing shaft envelope.
    batch('can.shafts',116)
    for x,y,z in ((CORE_X,OCHRE_Y,F2),(CORE_X,CORE_Y,0)):
        if z==0:
            batch('can.redshafts',116)
        for side in (-1,1):
            box((x+side*1.31,y,-6.42),(.092,.19,24.16),SILL)
            box((x+side*.95,y-1.26,-6.42),(.03,.025,24.1),BRONZE)
            box((x+side*1.337,y-2.49,-6.42),(.113,.127,24.16),AL)
            box((x+side*1.18,y,z+1.23),(.087,2.34,.19),TEAL)
            # End the head rail inside the corner post, before the jamb.
            box((x+side*1.20,y+.03,z+2.43),(.087,2.31,.106),METAL)
            box((x+side*1.18,y-1.18,z+1.31),(.105,.15,2.39),AL)
            box((x+side*1.18,y+1.18,z+1.31),(.105,.15,2.39),AL)
            box((x+side*.525,y-1.134,z+1.19),(1.033,.063,2.16),SILL)
            box((x+side*1.31,y,z+2.85),(.048,2.47,.062),TEAL)
        box((x,y+1.22,z+1.23),(2.42,.085,.087),TEAL)
        box((x,y,z+2.67),(2.55,2.54,.087),SILL)
        box((x,y,z+2.78),(2.16,1.42,.196),METAL)
        for side in (-1,1):
            box((x,y+side*1.222,z+2.85),(2.62,.047,.062),TEAL)
            for s in (-1,1):
                box((x+s*1.31,y+side*1.22,z+2.76),(.052,.047,.193),TEAL)
            quad((x+side*1.21,y-1.178,z+.13),(x+side*1.21,y+1.178,z+.13),
                 (x+side*1.21,y+1.178,z+2.38),(x+side*1.21,y-1.178,z+2.38),PANE)
        for k in (F1,F2,-5,0):
            for j in (-1,1):
                box((x+j*1.228,y-.721,k+.185),(.239,.545,.146),METAL)
            box((x,y-1.243,k+.07),(2.68,.18,.063),SILL)
            box((x,y-1.237,k+2.441),(2.66,.21,.128),FRAME)
            box((x,y-1.108,k+2.393),(1.76,.038,.041),BULB)
        box((x,y,5.69),(2.82,2.82,.187),FRAME)
    for x in CORE_AXES:
        if x!=CORE_X:
            duplicate('can.shafts',(x-CORE_X,0,0),116)
    for x in RED_AXES:
        if x!=CORE_X and x!=LIFT_X:
            duplicate('can.redshafts',(x-CORE_X,0,0),116)


def services():
    """1F service islands. Keep the seven exact arrivals.existing footprints.

    daas01 shows narrow blue markers and amber beacons. Only the two
    information desks receive question marks. The remaining islands are
    illustrative self-service counters, with no invented tenant names.
    """
    import meeting
    sites=((-144.3,'write'),(-98.7,'sort'),(-29.1,'info'),(30.5,'visit'),
           (99.5,'guides'),(145.7,'power'))
    # Only standard hardware is instanced: plinths, metal stems, timber seats
    # and the underside of the worktop. Signs, stock and covers are site-specific.
    x=sites[0][0]
    batch('can.information',96)
    box((x,-11.14,F1+.068),(5.258,1.227,.136),SILL,caps=(True,False))
    box((x,-11.14,F1+.514),(5.368,1.276,.756),'DAD9D0')
    box((x,-11.14,F1+.907),(5.444,1.359,.036),FRAME)
    for s in (-1,1):
        for j in range(-2,3):
            box((x+j*1.067,-11.14+s*.639,F1+.514),(.012,.006,.751),METAL)
        xx=x+s*1.52
        box((xx,-9.49,F1+.117),(.663,1.125,.234),FRAME)
        box((xx,-9.49,F1+.244),(.632,1.092,.033),METAL)
        xx=x+s*3.64
        tube((xx,-9.74,F1),(xx,-9.74,F1+3.269),.055,AL)
        tube((xx,-9.74,F1),(xx,-9.74,F1+.135),.059,SILL)
        xx=x+s*5.8
        for v in range(4):
            box((xx,-12.12+.211*v,F1+.455),(2.619,.17,.105),'966E4D')
        for v in (-1,1):
            box((xx+v*.837,-11.81,F1+.21),(.121,.73,.422),SILL)
            box((xx+v*.837,-11.81,F1+.596),(.073,.729,.109),AL)
            for dy in (-.289,.289):
                box((xx+v*.837,-11.81+dy,F1+.51),(.046,.058,.157),METAL)
    for u,_ in sites[1:]:
        duplicate('can.information',(u-x,0,0),96)

    for idx,(x,use) in enumerate(sites):
        batch('can.information.'+use,72)
        staffed=use in ('info','visit')
        guide_side=-1 if idx%2==0 else 1
        top=F1+1.004
        finish='ECEBE4' if staffed else METAL if use=='sort' else 'BE9365'
        box((x,-11.14,top-.04),(5.482,1.391,.08),finish)
        for s in (-1,1):
            u=x+s*1.52
            z=F1+(3.33 if staffed else 2.72 if s==guide_side else 2.183)
            color=BLUE if staffed or s==guide_side else 'wall:78858A'
            box((u,-9.49,(F1+.252+z)/2),(.59,1.05,z-F1-.252),color)
            box((u,-9.49,z+.039),(.625,1.112,.078),AL)
            box((u,-9.49,z-.041),(.599,1.064,.022),SILL)
            box((u,-9.49,F1+.576),(.595,1.057,.029),METAL)
            if staffed and s==guide_side:
                # An inset upper grille like the dark panel on the near post in
                # daas01; the guide face remains clear on the long return.
                box((u,-10.022,z-.529),(.469,.018,.568),METAL)
                box((u,-10.031,z-.529),(.432,.012,.535),FRAME)
                for j in range(9):
                    box((u,-10.04,z-.307-j*.055),(.409,.021,.017),SILL)
                box((u,-10.029,z-.919),(.271,.019,.043),METAL)
            if s==guide_side:
                # One marked directory per approach, facing the long aisle.
                lightbox((u+s*.31,-9.49,F1+1.651),.666,1.484,(s,0),
                         'can_directory1',depth=.042,trim=.017)
            elif staffed:
                lightbox((u,-8.999,F1+1.965),.414,1.593,(0,1),'can_info',
                         depth=.125,trim=.012)
            else:
                # The short return has an inset access door and metal pull.
                box((u,-8.958,F1+1.241),(.482,.021,1.19),SILL)
                box((u,-8.945,F1+1.241),(.458,.012,1.161),METAL)
                box((u-.153,-8.934,F1+1.241),(.029,.021,.127),FRAME)
            u=x+s*3.64
            if staffed and s==guide_side:
                meeting.locator(u,-9.74,F1+3.445)
            else:
                # A warm task lamp; an unstaffed writing ledge is not an
                # information desk. Mounting hardware stays above head height.
                tube((u,-9.74,F1+3.162),(u,-9.74,F1+3.305),.087,SILL)
                box((u-s*.217,-9.74,F1+3.268),(.475,.078,.062),METAL)
                box((u-s*.455,-9.74,F1+3.215),(.317,.206,.105),SILL)
                box((u-s*.455,-9.74,F1+3.156),(.272,.165,.019),BULB)
        if staffed:
            key='can_infoDesk' if use=='info' else 'can_infoVisit'
            lightbox((x,-11.797,F1+.551),1.548,.505,(0,-1),key,depth=.047,trim=.014)
            side=1 if use=='info' else -1
            meeting.console(x-.808*side,-11.27,top)
            meeting.handset(x+.412*side,-11.114,top)
            meeting.notice(x-.08*side,-11.553,top,
                           'can_helpFlights' if use=='info' else 'can_helpGround')
            if use=='visit':
                meeting.rack(x-1.547,-11.535,top,('Osaka','Kyoto','Nara'))
                # A low writing mat at the public end of the tourist desk.
                box((x+1.896,-11.343,top+.004),(.863,.589,.008),'355656')
            else:
                meeting.notice(x-1.84,-11.37,top,'can_helpArrive')
        elif use=='sort':
            lightbox((x,-11.797,F1+.552),1.544,.505,(0,-1),'can_sort',depth=.047,trim=.014)
            for j in range(11):
                box((x,-11.14+(j-5)*.119,top+.005),(5.145,.032,.01),RUBBER)
            for s in (-1,1):
                u=x+s*2.618
                tube((u,-11.746,top+.099),(u,-10.534,top+.099),.024,AL)
                for yy in (-11.739,-10.541):
                    tube((u,yy,top),(u,yy,top+.101),.024,AL)
        elif use=='guides':
            for j,key in enumerate(('can_helpGround','can_helpArrive','can_helpFlights')):
                u=x-1.748+j*1.716
                meeting.notice(u-.338,-11.205,top,key)
                meeting.rack(u+.234,-11.282,top,
                             (('Osaka','Kyoto'),('Nara','Osaka','Kyoto'),('Kyoto','Nara'))[j])
        else:
            for j in range(4 if use=='power' else 3):
                u=x+((j-1.5)*1.328 if use=='power' else (j-1)*1.732)
                if use=='power':
                    box((u,-11.125,top+.023),(.333,.189,.046),AL)
                    for s in (-1,1):
                        box((u+s*.078,-11.125,top+.048),(.114,.107,.009),FRAME)
                        box((u+s*.078,-11.125,top+.053),(.025,.009,.005),AL)
                else:
                    box((u,-11.186,top+.006),(1.236,.884,.012),'355656')
                    box((u+.511,-10.956,top+.022),(.098,.246,.032),SILL)
                    tube((u+.511,-11.031,top+.025),(u+.492,-10.916,top+.112),.009,AL)


def section_model(x):
    # Interpretive case. Use the schematic roof profile from KAN_E_139.
    # A full 14.4 m bay at 1:60 fits behind glass.
    from terminal import profile
    scale=1/60
    y=3.838
    z=F2+1.329
    box((x,y,F2+.816),(1.564,.237,.956),'wall:AD8D66')
    box((x,y,z-.022),(1.619,.253,.053),AL)
    def joint(t,k,v):
        return x+(t-41.4)*scale,v,z+profile(t,k)*scale
    for i in range(23):
        a,b=i*3.6,(i+1)*3.6
        beam(joint(a,1,y),joint(b,1,y),B*scale,.012,'D7D9D7')
        for v in (y-.103,y+.103):
            beam(joint(a,2,v),joint(b,2,v),.008,.008,AL)
            for end in (a,b):
                beam(joint((a+b)/2,2,v),joint(end,1,v),.005,.005,BRONZE)
    for v in (y-.103,y+.103):
        for t in (0.,82.8):
            u=x+(t-41.4)*scale
            beam((u,v,z),joint(t,2,v),.018,.018,AL)
    box((x,3.922,F2+2.112),(1.214,.088,.402),FRAME)
    sign((x,3.875,F2+2.112),1.163,.363,(0,-1),'can_caseT1')


def coffee(x,z,variant):
    # Coffee service on low trays. The cups and handled pots stay inside
    # the 275 mm case, in front of the inset back panel.
    import arcade
    box((x,3.837,z+.014),(1.427,.244,.028),BRONZE)
    z+=.028
    for i in range(4):
        u=x+(i-1.5)*.35
        if i==variant:
            arcade.turned(u,z,((.107,0),(.098,.18),(.078,.212),(.074,.28),
                               (.082,.301),(.042,.312)),SILL,3,AL)
            box((u+.108,3.84,z+.151),(.057,.061,.113),FRAME)
            tube((u-.083,3.84,z+.138),(u-.195,3.84,z+.225),.019,AL,8)
            continue
        tint=('DCE1D7','D3AF70','9A674C','6A827F')[(i+variant)%4]
        arcade.turned(u,z,((.076,0),(.103,.015),(.103,.027)),tint,1,AL)
        arcade.turned(u,z+.027,((.045,0),(.062,.041),(.077,.128),
                               (.066,.128),(.056,.049)),tint,2,'EBE1C5')
        def pt(theta):
            return u+.052+.061*sin(theta),3.848,z+.096+.041*cos(theta)
        for j in range(4):
            a=j*pi/4
            tube(pt(a),pt(a+pi/4),.009,tint,6)


def tea(x,z,j,k):
    # Distinct loose-leaf tins, paper sleeves and teaware. Match the
    # existing shelf depth. A ceramic set replaces the centre run.
    import arcade
    if (j,k)==(1,1):
        box((x,3.844,z+.017),(1.296,.237,.034),BRONZE)
        z+=.034
        arcade.turned(x,z,((.069,0),(.116,.071),(.106,.15),(.061,.174),
                           (.073,.19),(.018,.209),(.017,.228)),TEAL,3,BRONZE)
        tube((x-.081,3.847,z+.094),(x-.193,3.847,z+.171),.023,TEAL,8)
        tube((x+.091,3.847,z+.105),(x+.247,3.814,z+.13),.025,TEAL,8)
        for i in (-2,-1,1,2):
            u=x-.168+i*.171 if i<0 else x+.233+i*.16
            arcade.turned(u,z,((.046,0),(.058,.022),(.07,.116),(.062,.116),
                                (.047,.042)),('E2DACA','CEE2D8')[i%2],2,BRONZE)
        return
    label,tone=(('arc_sencha','6E8551'),('can_caseGyokuro','365649'),
                ('can_caseMatcha','989E67'))[(2*k+j)%3]
    count=(3,4,2)[(k+j)%3]
    for i in range(count):
        u=x+(i-(count-1)/2)*{2:.572,3:.451,4:.36}[count]
        h=(.164,.237,.331)[(j+i//2+k)%3]
        if count==2:
            # Matching tin and matching gift carton, sold as a pair.
            box((u+.093,3.855,z+h*.53),(.213,.19,1.06*h),tone)
            box((u+.093,3.751,z+h*.53),(.034,.018,1.06*h),'D8BF83')
            u-=.15
        arcade.turned(u,z,((.091,0),(.099,.014),(.099,h),(.102,h+.008),
                           (.102,h+.032)),tone,3,BRONZE)
        sign((u,3.745,z+h*.515),.069,.132,(0,-1),label)


def carry_on(x,z,colors):
    # Ribbed sample cases; keep the rollers and telescoping handles in
    # the same shallow display, leaving clearance below each shelf.
    for i in (-1,0,1):
        u=x+i*.46
        h=(.424,.451,.379)[i+1]
        for s in (-1,1):
            v=u+s*.112
            tube((v,3.764,z+.028),(v,3.871,z+.028),.028,FRAME,8)
            box((u+s*.071,3.893,z+h+.082),(.012,.015,.106),METAL)
        box((u,3.893,z+h+.133),(.165,.036,.028),RUBBER)
        box((u,3.848,z+.048+h/2),(.314,.202,h),colors[2+i])
        for j in range(-2,3):
            box((u+j*.051,3.743,z+.047+h/2),(.018,.019,h-.081),colors[2+i])
        box((u,3.731,z+h-.038),(.071,.005,.026),AL)


def showcases():
    # Six original 5.7 m frames. Share just the rails and the glazing.
    # The cafe and travel goods headers are owned by terminal.entrance().
    import arcade
    batch('can.shopfront.ceiling',94)
    arcade.soffit(B/4,F2,5.875)
    repeat('can.shopfront.ceiling',range(-2,4),B/2,94)
    batch('can.shopfront.wayfinding',86)
    for z,h in ((F1,5.835),(F2,5.875)):
        arcade.suspended(LIFT_X,z+.944,h-.944,'lift_right','lift_left')
    # This back panel also closes the line of sight from the station
    # through the entry doors. Shelves and contents can still fade sooner.
    batch('can.shopfront',180)
    x=3.6
    box((x,3.993,F2+1.86),(5.694,.012,3.72),FRAME)
    box((x,3.832,F2+3.29),(5.659,.221,.951),arcade.OAK)
    box((x,3.79,F2+.141),(5.67,.295,.282),SILL)
    box((x,3.808,F2+.311),(5.669,.284,.053),arcade.BRASS)
    box((x,3.79,F2+2.789),(5.67,.293,.11),arcade.BRASS)
    box((x,3.756,F2+2.728),(5.651,.108,.026),BULB)
    for j in range(4):
        u=x+(j-1.5)*1.815
        box((u,3.691,F2+1.54),(.047,.057,2.442),METAL)
        if j in (0,3):
            box((u,3.75,F2+2.029),(.122,.174,3.482),arcade.BRASS)
        if j<3:
            arcade.pane(u+.9075,3.67,F2+.338,1.79,2.389,PANE)
    repeat('can.shopfront',range(-2,4),5.7,180)
    batch('can.shopfront.inserts',71)
    for i,key in ((1,'can_craft'),(3,'can_tea')):
        lightbox((3.6+i*5.7,3.71,F2+3.3),5.116,.901,(0,-1),key,depth=.137,trim=.023)
    # One public floor guide and one local exhibit. The two travel prints
    # are used here once each. All other bays have product-specific stock.
    for i,keys in ((-1,('can_helpFlights','can_directory2','can_helpGround')),
                   (2,('arc_spring',None,'arc_bay'))):
        x=3.6+i*5.7
        color=arcade.SHELL if i<0 else 'wall:506468'
        box((x,3.765,F2+3.326),(5.589,.167,.942),color)
        for j,key in enumerate(keys):
            u=x+(j-1)*1.815
            box((u,3.97,F2+1.527),(1.808,.013,2.371),color)
            if key is None:
                section_model(u)
                continue
            w,h=((.753,1.724) if j==1 else (1.139,1.685) if i==2 else (1.054,1.502))
            box((u,3.881,F2+1.528),(w+.11,.174,h+.11),arcade.BRASS)
            box((u,3.775,F2+1.528),(w+.056,.052,h+.056),arcade.SHELL)
            sign((u,3.747,F2+1.528),w,h,(0,-1),key)

    batch('can.shopfront.stock',45)
    shelves=((-2,'sweets',(.58,1.187,1.846)),(0,'goods',(.554,1.237,1.926)),
             (1,'craft',(.791,1.657)),(3,'tea',(.599,1.239,1.832)))
    for i,style,rows in shelves:
        x=3.6+i*5.7
        colors=arcade.PALETTES[style]
        arcade.pane(x,3.983,F2+.338,5.538,2.391,'wall:'+colors[0])
        for j,level in enumerate(rows):
            z=F2+level
            box((x,3.842,z-.025),(5.396,.248,.05),arcade.SHELL)
            box((x,3.728,z-.058),(5.366,.017,.016),BULB)
            for k in range(3):
                u=x+(k-1)*1.815
                v=1+(3*j+k+2*i)%9
                if style=='sweets' and (j,k) in ((1,0),(1,2),(2,1)):
                    coffee(u,z,1+(k+j)%3)
                elif style=='tea':
                    tea(u,z,j,k)
                elif style=='goods' and ((j,k)==(2,1) or j==0 and k!=1):
                    carry_on(u,z,colors[k:]+colors[:k])
                elif style=='craft' and (j,k) in ((0,1),(1,0)):
                    box((u,3.842,z+.106),(.769,.246,.212),'D7C096')
                    arcade.pottery(u,z+.212,1,colors[2+k])
                else:
                    arcade.merchandise(u,z,style,j,k,colors,variant=v)
    batch('can.shopfront.level',75)
    for i in (0,2):
        x=i*B
        # Retain the plate facing the Canyon and give the public gallery
        # its own visible side of the column, inside the 1.10 m guard.
        for s in (-1,1):
            y=.36+s*.67
            box((x,y,F2+1.76),(.728,.05,.781),AL)
            lightbox((x,y+s*.035,F2+1.76),.696,.751,(0,s),'can_level',
                     depth=.028,trim=.015)


def build():
    skylight()
    section()
    links()
    lifts()
    services()
    showcases()
