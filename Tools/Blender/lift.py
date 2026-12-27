"""Public Canyon elevator and 1F–2F escalators. Dimensions are in metres.

Historical palette and glazing: daas01, KAN_E_141, Fujitec T1 pp. 2–3.
Fujitec lists 1.2 m treads and a 30 degree pitch. Its equipment list spans
multiple buildings; the position, 6.9 m rise and four stops here are inferred.
"""
from math import sqrt

from kit import batch, duplicate, box, beam, tube, quad, tri, sign, lightbox, block, walk, spot, world
from terminal import (B, F1, F2, F3_PUBLIC, LINK_GLASS, LIFT_X as X, LIFT_Y, LIFT_HALF,
                      LIFT_FACE, TOP, ARCADE_EDGE, ARRIVAL_BASE, cross_flight, slab,
                      rail, CORAL, TEAL, CHROME, GLASS, DARK, GLOW)

LEVELS=(F1,F2,F3_PUBLIC,0.)
AL='metal:D4D9D7'
BRUSH='metal:B5BDBD'
RIM='metal:76838B'
SEAL='metal:2A353D'
BLACK='15212A'
GOLD='metal:BC9259'
SAFETY='EAB438'
LED='light:B1FEE7'
RED='wall:CC6D5B'
# All door pockets, sills, car fittings and safety margins are measured
# from the face of the reveal. Move the assembled shaft just once.
LOCAL_Y=-1.4
GATE_Y=-.765
CAR_Y=-.877
BACK=-2.64
DOOR_TRAVEL=.63  # kept in sync with Renderer::State::pass


def arrivals_flight():
    for side in (-1,1):
        cross_flight('Arrivals flight '+str(side),side*ARRIVAL_BASE,-side,F1,F2,arrivals_detail)


def arrivals_detail(key,start,end):
    x=0.
    # The carrier has a 1.23 m vertical depth. Enclose its low end to keep
    # pedestrians out of the taper; the upper span remains open underneath.
    heel=start+.94*sqrt(3)
    toe=start+6.40
    h=(toe-heel)/sqrt(3)
    batch(key+'.skirt',118)
    for side in (-1,1):
        u=x+1.87*side
        tri((u,heel,F1),(u,toe,F1),(u,toe,F1+h),BRUSH)
        box((u,(heel+toe)/2,F1+.071),(.045,toe-heel,.142),RIM)
        for j in range(1,4):
            t=j/4
            box((u+side*.004,heel+(toe-heel)*t,F1+h*t/2),(.011,.022,h*t),RIM)
        beam((u,start,F1-.694),(u,end,F2-.694),.056,.68,AL)
        beam((u,start,F1-.985),(u,end,F2-.985),.059,.048,RIM)
    # Start the end plate at the edge of both triangular side skins.
    # A centred plate doubles their last 32.5 mm and shimmers from 2F.
    box((x,toe+.0325,F1+h/2),(3.74,.065,h),BRUSH,caps=(False,True))
    box((x,toe+.059,F1+.071),(3.75,.018,.142),RIM,caps=(False,True))
    # Ignore the ground block after .24 m of rise to stay on the ramp.
    block(x-1.919,start+.71,x+1.919,toe+.07,F1)
    for y,z,s in ((start,F1,-1),(end,F2,1)):
        lo,hi=sorted((y-s*.76,y+s*1.46))
        block(x-.292,lo,x+.292,hi,z)
        for side in (-1,1):
            u=x+1.72*side
            block(u-.111,lo,u+.111,hi,z)

    # One reusable escalator insert. Metal guides close the gap beside the
    # 1.2 m moving treads. Polished ferrules divide the sloping glass.
    batch(key+'.trim',60)
    u=x-.95
    for s in (-1,1):
        g=u+s*.649
        beam((g,start,F1+.016),(g,end,F2+.016),.116,.206,RIM)
        beam((g,start,F1+.13),(g,end,F2+.13),.084,.036,AL)
        for j in range(1,8):
            t=j/8
            v=start+(end-start)*t
            z=F1+(F2-F1)*t
            p=u+s*.762
            box((p,v,z+.55),(.019,.012,.689),CHROME)
            for r in (.282,.831):
                tube((p-.018,v,z+r),(p+.018,v,z+r),.027,AL,8)
        for y,z,k in ((start,F1,-1),(end,F2,1)):
            a=u+s*.762
            box((a,y+.542*k,z+.19),(.138,1.116,.35),BRUSH)
            box((a,y+.89*k,z+.519),(.165,.279,.145),RIM)
    for y,z,k in ((start,F1,-1),(end,F2,1)):
        box((u,y+1.74*k,z+.006),(1.217,.344,.012),SAFETY)
        for j in range(-8,9):
            box((u+j*.071,y+1.74*k,z+.014),(.018,.307,.006),'F6CB50')
        for j in range(-13,14):
            box((u+j*.044,y+k*.63,z+.013),(.009,1.138,.003),'54626D')
        box((u,y+k*1.217,z+.013),(1.44,.029,.003),RIM)
    duplicate(key+'.trim',(1.9,0,0),60)


def well():
    # Place the landing doors behind the reveal.
    batch('can.lift.well',220)
    top=4.71
    base=F1-.211
    tall=top-base
    mid=(base+top)/2
    box((X,LOCAL_Y,base-.061),(2*LIFT_HALF,2*LIFT_HALF,.12),SEAL)
    box((X,LOCAL_Y,top+.029),(2.915,2.947,.165),DARK)
    box((X,LOCAL_Y,top+.141),(2.855,2.871,.064),AL)
    # Keep a vertical slot in the coral backing, so that the cabin looks
    # out into the Canyon as well as along the stacked galleries.
    for s in (-1,1):
        box((X+s*1.188,-4.4,mid),(.467,2.86,tall),CORAL)
        box((X+s*1.406,-2.902,mid),(.104,.156,tall),RED)
        for y in (-2.792,-.78,-.015):
            box((X+s*1.398,y,mid),(.082,.09,tall),DARK)
        box((X+s*1.399,-2.787,mid),(.091,.038,tall),AL)
        # Solid stainless rails touch the car only at its four guide shoes.
        box((X+s*1.325,-2.512,mid),(.085,.105,tall),RIM)
        box((X+s*1.293,-2.505,mid),(.032,.055,tall),AL)
        box((X+s*1.142,-2.852,mid),(.303,.138,tall),RED)
        for j in (-1,1):
            tube((X+s*1.205+j*.042,-2.761,base),
                 (X+s*1.205+j*.042,-2.761,top),.014,GOLD,6)
        u=X+s*1.386
        quad((u,-2.796,base),(u,-.013,base),
             (u,-.013,top),(u,-2.796,top),'glass:7BA9B0')
    quad((X-1.398,-2.789,base),(X+1.398,-2.789,base),
         (X+1.398,-2.789,top),(X-1.398,-2.789,top),GLASS)
    for z in (*LEVELS,top):
        box((X,-4.4,z-.203),(1.918,2.86,.407),CORAL)
        box((X,-2.786,z-.08),(2.859,.072,.161),SEAL)
        # The little steel threshold and its liner fill the deep portal.
        if z!=top:
            box((X,-.358,z-.246),(2.899,.796,.48),RIM)
            box((X,-.359,z-.006),(2.896,.802,.018),AL)
            box((X,-.793,z-.021),(1.373,.076,.038),AL)
    # Fixed side ties at slab height and halfway up each large pane. The
    # centre of each window remains clear at human eye height.
    for z in (*LEVELS,-15.28,-8.46,-2.16,3.12):
        for s in (-1,1):
            box((X+s*1.393,LOCAL_Y,z-.052),(.091,2.823,.101),SEAL)
            box((X+s*1.395,LOCAL_Y,z+.011),(.097,2.819,.027),RIM)
        box((X,-2.798,z+.013),(2.831,.092,.033),AL)
        box((X,-.759,z-.058),(2.732,.061,.101),SEAL)

    batch('can.lift.windows',102)
    # Horizontal fins, gaskets, gussets and corner brackets. No floating
    # rigging within the car path.
    for lo,hi in zip(LEVELS,(*LEVELS[1:],top)):
        m=(lo+hi+2.72)/2
        box((X,-.736,m),(2.863,.054,hi-lo-2.72),RED)
        for s in (-1,1):
            box((X+s*1.358,-.3525,m),(.062,.713,hi-lo-2.72),RIM)
            for z in (lo+.164,lo+2.683):
                box((X+s*1.36,-2.561,z),(.124,.382,.09),AL)
                box((X+s*1.396,-.878,z),(.085,.331,.091),TEAL)
                for y in (-2.553,-.891):
                    tube((X+s*1.419,y,z),(X+s*1.451,y,z),.032,AL,8)
        # Deep returns on the fixed rear reveal are most apparent from the car.
        for s in (-1,1):
            box((X+s*.936,-2.959,(lo+hi)/2),(.059,.137,hi-lo),RIM)
        box((X,-2.991,lo+.114),(1.945,.252,.138),BRUSH)
        box((X,-2.979,hi-.434),(1.914,.207,.044),AL)
    # Fixed upper mechanism behind the glass, clear of the moving roof.
    box((X,-1.72,3.64),(2.654,1.91,.177),RIM)
    for s in (-1,1):
        u=X+s*.747
        box((u,-1.69,3.891),(.799,1.55,.353),DARK)
        tube((u-.34,-1.763,4.07),(u+.34,-1.763,4.07),.338,BRUSH,20)
        for d in (-1,1):
            tube((u+d*.34,-1.763,4.07),(u+d*.381,-1.763,4.07),.259,RIM,18)
            tube((u+d*.38,-1.763,4.07),(u+d*.409,-1.763,4.07),.095,AL,12)


def arrow(x,y,z,direction,scale,mat):
    for s in (-1,1):
        x1=x+s*scale
        t=z+direction*scale*.5
        v=z-direction*scale*.4
        quad((x,y,t),(x1,y,v),(x1,y,v-direction*.42*scale),
             (x,y,t-direction*.42*scale),mat)


def portals():
    batch('can.lift.portals',136)
    for s in (-1,1):
        # A pair of deep silver jambs and inset pockets for the landing leaves.
        u=X+s*1.037
        box((u,-.348,1.249),(.714,.719,2.498),RED)
        box((u,-.711,1.21),(.741,.031,2.42),SEAL)
        box((X+s*.674,-.342,1.16),(.053,.719,2.32),BRUSH)
        box((X+s*.648,-.682,1.144),(.044,.074,2.288),DARK)
        box((X+s*.657,-.619,1.152),(.021,.047,2.304),AL)
        # Step each jamb back above the crossbar so the recessed floor
        # legend is fully exposed. Keep the clear opening below unchanged.
        box((X+s*.684,.021,1.104),(.137,.064,2.208),BRUSH)
        box((X+s*.702,.021,2.474),(.101,.064,.532),BRUSH,caps=(False,True))
        box((X+s*.761,.026,1.37),(.021,.026,2.74),SEAL)
        box((X+s*1.397,.021,1.317),(.092,.079,2.634),RIM)
        box((X+s*1.051,.027,.091),(.623,.039,.182),AL)
        box((X+s*1.054,.025,.198),(.622,.026,.022),SEAL)
        box((X+s*1.057,.021,2.126),(.597,.026,.024),RIM)
        box((X+s*.647,-.392,1.124),(.018,.531,.044),AL)
    # Recess the floor legend over the door so the complete transom stays
    # legible from the centre of the compact 1.4 m-deep landing.
    box((X,-.531,2.521),(1.37,.355,.446),CORAL)
    for s in (-1,1):
        box((X+s*1.047,-.347,2.521),(.725,.723,.446),CORAL)
        box((X+s*.699,-.179,2.511),(.055,.401,.368),AL)
        box((X+s*1.036,.022,2.483),(.649,.033,.128),DARK)
        box((X+s*1.036,.041,2.483),(.581,.014,.021),GOLD)
    box((X,-.199,2.701),(1.388,.428,.088),AL)
    box((X,-.511,2.297),(1.345,.469,.084),RIM)
    beam((X,-.319,2.29),(X,.012,2.178),1.345,.058,RIM)
    box((X,-.537,2.248),(1.184,.138,.026),GLOW)
    box((X,-.183,2.196),(.183,.083,.044),BLACK)
    box((X,-.143,2.19),(.111,.013,.015),LED)
    box((X,-.347,2.49),(1.362,.093,.343),DARK)
    box((X,-.296,2.49),(1.307,.015,.293),BLACK)
    box((X,.027,2.176),(1.376,.032,.063),BRUSH)
    # Destination directory at the left, elevator call buttons on the right.
    box((X+1.064,.034,1.398),(.501,.053,1.117),BRUSH)
    box((X+1.064,.061,1.398),(.479,.004,1.075),SEAL)
    for s in (-1,1):
        # A narrow satin lip retains the floor guide. A painted slip sits
        # 1–2 mm above its backing, within the metal return.
        box((X+1.064+s*.239,.064,1.398),(.014,.011,1.089),AL)
        box((X+1.064,.064,1.398+s*.537),(.464,.012,.014),RIM)
        box((X+s*.654,-.285,2.49),(.012,.021,.309),BRUSH)
        box((X,-.285,2.49+s*.147),(1.296,.021,.011),RIM)
    box((X-1.022,.028,1.251),(.229,.052,.731),RIM)
    box((X-1.022,.053,1.251),(.202,.015,.698),BRUSH)
    box((X-1.022,.059,1.452),(.149,.011,.108),BLACK)
    for s in (-1,1):
        tube((X-1.022,.06,1.251+s*.318),(X-1.022,.063,1.251+s*.318),.007,RIM,8)
    for j in range(4):
        box((X,-.605-j*.044,.008),(1.236,.013,.009),SEAL)
    box((X,.584,.006),(1.295,.279,.012),SAFETY)
    for i in range(18):
        box((X+(i-8.5)*.07,.584,.016),(.023,.224,.008),'F7CA48')
    for z in LEVELS[:-1]:
        duplicate('can.lift.portals',(0,0,z),136)

    batch('can.lift.indicators',66)
    for n,z in enumerate(LEVELS,1):
        # One floor-specific set per landing, outside the instanced portal.
        sign((X,-.287,z+2.49),1.29,.278,(0,1),f'can_lit_landing{n}')
        sign((X+1.064,.0645,z+1.398),.462,1.056,(0,1),f'can_directory{n}')
        sign((X-1.022,.066,z+1.452),.084,.084,(0,1),f'can_num{n}')
        for s in (-1,1):
            if not 1<=n+s<=4:
                continue
            x=X-1.022
            t=z+1.171+s*.081
            tube((x,.059,t),(x,.069,t),.061,RIM,16)
            tube((x,.068,t),(x,.076,t),.052,SEAL,16)
            # No permanently illuminated call state at every stop.
            arrow(x,.078,t,s,.029,'ECEDE5')


def leaf(name,s,y,z):
    # The paired doors part by 630 mm on each side. They fit inside the
    # pockets when fully open, including the centre gaskets.
    batch(name,126)
    centre=X+s*.315
    for j in (-1,1):
        box((centre+j*.289,y,z+1.115),(.047,.044,2.204),AL)
    box((X+s*.005,y,z+1.126),(.009,.048,2.214),SEAL)
    for t,h,mat in ((.115,.2,BRUSH),(.225,.020,SEAL),
                    (1.012,.096,TEAL),(1.087,.021,AL),
                    (2.094,.036,SEAL),(2.166,.108,AL)):
        box((centre,y,z+t),(.533,.045 if mat==SEAL else .043,h),mat)
    quad((centre-.266,y,z+.228),(centre+.266,y,z+.228),
         (centre+.266,y,z+2.101),(centre-.266,y,z+2.101),'glass:91BAC2')
    # Anti-impact dots in the interlayer. Slightly offset the dots on
    # the hall leaves so that two sets never coincide at the eye.
    if y==GATE_Y:
        for i in range(-2,3):
            box((centre+i*.093,y,z+1.338),(.047,.008,.047),'E7EEE8')


def buttons():
    # The car faces +Y. The compact call panel and directory flank the door.
    # Mount the lower edge of the directory clear of the handrail return.
    x,h=X+.931,1.429
    box((x,-.989,h),(.369,.024,.901),BRUSH)
    box((x,-1.001,h),(.353,.004,.796),SEAL)
    sign((x,-1.004,h),.343,.784,(0,-1),'can_directory')
    x=X-.93
    box((x,-.99,1.225),(.361,.033,1.19),RIM)
    box((x,-1.006,1.225),(.34,.013,1.148),AL)
    box((x,-1.018,1.609),(.278,.017,.178),SEAL)
    sign((x,-1.028,1.608),.249,.152,(0,-1),'can_car')
    for n in range(1,5):
        z=.84+.145*n
        tube((x+.046,-1.01,z),(x+.046,-1.024,z),.056,RIM,18)
        tube((x+.046,-1.023,z),(x+.046,-1.032,z),.047,BLACK,18)
        sign((x+.046,-1.034,z),.056,.056,(0,-1),f'can_num{n}')
        # Raised number sign followed by the digit, at tactile scale.
        box((x-.055,-1.014,z),(.071,.004,.043),RIM)
        for offset,dots in ((-.008,(3,4,5,6)),(.008,((1,),(1,2),(1,4),(1,4,5))[n-1])):
            for k in dots:
                px=x-.055+offset+(.0013 if k>3 else -.0013)
                pz=z+(1-(k-1)%3)*.0026
                tube((px,-1.016,pz),(px,-1.0167,pz),.0008,AL,6)
    for s in (-1,1):
        u=x+s*.067
        box((u,-1.02,.842),(.1,.021,.08),SEAL)
        for side in (-1,1):
            a=u+side*.014
            b=a+s*side*.018
            tri((a,-1.033,.842),(b,-1.033,.822),(b,-1.033,.862),AL)
    box((x,-1.017,.736),(.221,.016,.023),GOLD)


def car():
    # This batch is authored at floor zero, independently of the four
    # landings. Only lift.car* moves vertically at runtime.
    batch('lift.car',175)
    cy=-1.766
    box((X,cy,-.091),(2.484,1.84,.124),DARK)
    box((X,cy,-.028),(2.475,1.838,.044),AL)
    box((X,cy,-.005),(2.282,1.641,.016),'floor:B9B2A9')
    box((X,-.929,-.007),(1.376,.173,.019),RIM)
    for i in range(4):
        box((X,-.864-i*.035,.005),(1.282,.013,.008),AL)
    for s in (-1,1):
        u=X+s*1.19
        # Clear view through laminated side windows at seated and standing
        # eye heights, with a satin base and a narrow luggage rub rail.
        quad((u,BACK,.136),(u,-.94,.136),(u,-.94,2.36),(u,BACK,2.36),GLASS)
        # Stop the sill and post behind the fully-open car door pockets.
        for y in (BACK,-.972):
            box((u,y,1.205),(.087,.083,2.411),BRUSH)
            box((u-s*.043,y,1.208),(.021,.064,2.373),RIM)
        for h,t,mat in ((.087,.174,BRUSH),(.206,.061,TEAL),
                        (.451,.068,RIM),(2.292,.142,BRUSH),(2.177,.031,TEAL)):
            box((u,cy,h),(.101,1.69,t),mat)
        for t in (-2.376,-1.215):
            tube((u-s*.046,t,.92),(u-s*.13,t,.92),.021,CHROME)
            tube((u-s*.125,t,.92),(u-s*.125,t,.981),.02,AL)
            tube((u-s*.025,t,.917),(u-s*.061,t,.917),.051,RIM,12)
        tube((u-s*.125,-2.473,.981),(u-s*.125,-1.109,.981),.035,AL,12)
        for y in (-2.481,-1.112):
            tube((u-s*.125,y,.981),(u-s*.125,y+.019,.981),.036,RIM,12)
        box((X+s*.955,-.946,1.21),(.572,.061,2.415),BRUSH)
        box((X+s*.652,-.956,1.14),(.049,.067,2.27),DARK)
        box((X+s*.635,-.966,1.14),(.024,.057,2.27),AL)
        box((X+s*.925,-.984,.104),(.486,.017,.176),RIM)
    quad((X-1.19,BACK,.134),(X+1.19,BACK,.134),
         (X+1.19,BACK,2.323),(X-1.19,BACK,2.323),GLASS)
    for h,t,mat in ((.085,.17,BRUSH),(.206,.061,TEAL),
                    (.451,.068,RIM),(2.292,.142,BRUSH),(2.177,.031,TEAL)):
        box((X,BACK,h),(2.368,.086,t),mat)
    for dx in (-.873,0,.873):
        # The rail socket passes through the pane to its exterior cap.
        tube((X+dx,BACK-.006,.934),(X+dx,BACK+.131,.934),.023,RIM)
        tube((X+dx,BACK+.125,.934),(X+dx,BACK+.125,.981),.022,CHROME)
    tube((X-1.066,BACK+.126,.981),(X+1.066,BACK+.126,.981),.035,AL,12)
    buttons()
    box((X,-.955,2.293),(1.362,.107,.109),AL)
    box((X,-1.009,2.269),(1.182,.026,.028),GLOW)
    # Indirect luminous ceiling, ventilation slots, car-top return rail.
    box((X,cy,2.423),(2.486,1.835,.146),RIM)
    box((X,cy,2.354),(2.361,1.722,.064),'metal:E2E1D8')
    box((X,cy,2.316),(1.673,1.342,.056),SEAL)
    box((X,cy,2.289),(1.578,1.246,.026),'light:FFF2D8')
    for s in (-1,1):
        for i in range(5):
            box((X+s*(.921+i*.029),cy,2.319),(.012,1.272,.008),DARK)
        u=X+s*1.14
        for v in (-2.514,-.961):
            box((u,v,2.667),(.046,.046,.361),RIM)
            box((u,v,2.501),(.134,.128,.057),AL)
        box((u,cy,2.85),(.041,1.613,.055),TEAL)
        box((X,cy+s*.776,2.85),(2.318,.041,.055),TEAL)
    box((X,cy,2.574),(1.795,1.135,.157),DARK)
    box((X,cy,2.674),(1.681,1.034,.055),AL)
    for suffix,s in (('left',-1),('right',1)):
        leaf('lift.car.'+suffix,s,CAR_Y,0.)
        for n,z in enumerate(LEVELS,1):
            leaf(f'lift.gate.{n}.'+suffix,s,GATE_Y,z)


def landings():
    """Bridge the 2F and public 3F void. The 1F and 4F halls already meet
    the shaft, so neither requires freestanding railings across the floor.
    """
    left,right=X-LIFT_HALF,X+LIFT_HALF
    front=LIFT_Y+1.44
    end=ARCADE_EDGE
    mid=(front+end)/2
    batch('can.lift.landings',165)
    for z in (F2,F3_PUBLIC):
        slab(left,front,right,end,z,.78)
        walk(left,front,right,end,z)
        block(X-1.5,LIFT_Y-4.48,X+1.5,LIFT_FACE,z)
        for s in (-1,1):
            u=X+s*LIFT_HALF
            rail((u,front),(u,end),z)
            # Return the upper rail to the 29 mm gallery reveal. Recess
            # both lower profiles 6 mm from the slab ends.
            box((u,mid-.0145,z-.131),(.032,end-front-.029,.105),CHROME)
            box((u,mid,z-.807),(.028,end-front-.012,.047),SEAL)
            box((u-s*.131,mid,z-.838),(.133,end-front-.012,.047),BRUSH)
            box((u-s*.131,mid,z-.866),(.062,end-front-.153,.019),GLOW)
    # Cover the movement joint between the sill trim and the 4F slab.
    box((X,(front+TOP)/2,-.027),(2*LIFT_HALF,TOP-front+.014,.057),AL)

    batch('can.lift.lights',92)
    for z in LEVELS:
        # Short cantilevered canopy clears the splayed truss at the 4F exit.
        a=LIFT_FACE+.263
        box((X,a,z+2.697),(2.846,.696,.127),BRUSH)
        box((X,a+.349,z+2.68),(2.807,.026,.043),SEAL)
        box((X,a+.298,z+2.628),(2.674,.049,.022),GLOW)
        for s in (-1,1):
            u=X+s*.974
            tube((u,a,z+2.617),(u,a,z+2.641),.106,SEAL,12)
            tube((u,a,z+2.614),(u,a,z+2.628),.084,GLOW,12)
            # A fine stainless threshold border frames the call area.
            box((X+s*1.288,mid,z+.002),(.022,end-front-.28,.004),BRUSH)
        box((X,end-.151,z+.002),(2.554,.022,.004),BRUSH)


def verify_motion():
    """Check swept volumes that the static free-walking test cannot enter.

    Use the actual model bounds, including the seals and the sliding pocket.
    A 9 mm overlap at the sill is easy to miss in a closed-door capture.
    """
    import kit
    def sweep(name,movement):
        axes=zip(*kit._meshes[name].v)
        return [(min(a)+min(delta,0),max(a)+max(delta,0)) for a,delta in zip(axes,movement)]

    def clear(volume,name,offset):
        # These local fittings are axis-aligned. Reserve their whole bounding
        # boxes, even for shallow bevels, to leave the guide channel clear.
        extents=[(lo-d,hi-d) for (lo,hi),d in zip(volume,offset)]
        mesh=kit._meshes[name]
        for face in mesh.f:
            for (lo,hi),a in zip(extents,zip(*(mesh.v[i] for i in face))):
                if max(a)<=lo or min(a)>=hi:
                    break
            else:
                raise ValueError(f'Glass elevator sweep obstructed by {name} at {offset}')

    # A sign attached to the instanced jamb would silently repeat on every
    # floor. Verify the destination actually painted at each landing using
    # the exported face heights, including the instance translation.
    prefixes=('sign:can_lit_landing','sign:can_directory','sign:can_num')
    required={(f'{key}{n}',n) for n in range(1,len(LEVELS)+1) for key in prefixes}
    for name,(_,_,dz),_ in kit._instances:
        if not name.startswith('can.lift.'):
            continue
        mesh=kit._meshes[name]
        for i in mesh.uv:
            key=mesh.m[i]
            if key.startswith(prefixes):
                height=dz+sum(mesh.v[j][2] for j in mesh.f[i])/len(mesh.f[i])
                tag=key,next((j for j,z in enumerate(LEVELS,1) if 0<height-z<2.75),0)
                if tag not in required:
                    raise ValueError(f'Incorrect or duplicated elevator sign {tag}')
                required.remove(tag)
    if required:
        raise ValueError(f'Missing elevator signs: {sorted(required)}')

    cabin=sweep('lift.car',(0,0,F1))
    for suffix,d in (('left',-DOOR_TRAVEL),('right',DOOR_TRAVEL)):
        door=sweep('lift.car.'+suffix,(d,0,0))
        clear(door,'lift.car',(0,0,0))
        moving=sweep('lift.car.'+suffix,(d,0,F1))
        cabin=[(min(a,c),max(b,d1)) for (a,b),(c,d1) in zip(cabin,moving)]
        for i,z in enumerate(LEVELS,1):
            gate=sweep(f'lift.gate.{i}.'+suffix,(d,0,0))
            clear(gate,'can.lift.portals',(0,0,z))
            clear(gate,'can.lift.well',(0,0,0))
    for name,offset,_ in kit._instances:
        if name.startswith(('can.lift.','lift.gate.','Bearing ','Canyon links ')) or name in (
                'Canyon well opening','Entry and bridge','Hall walk surface','arr.arcade',
                'can.soffit','can.arcade.second','can.arcade.third'):
            clear(cabin,name,offset)


def build():
    import kit
    world['lift']=[X,LIFT_Y,*LEVELS]
    world['liftLobby']=[-2.,-3.05,2.,1.18]
    arrivals_flight()
    well()
    portals()
    car()
    dy=LIFT_Y-LOCAL_Y
    for name,mesh in kit._meshes.items():
        if name.startswith(('can.lift.','lift.gate.','lift.car')):
            mesh.v[:]=[(x,y+dy,z) for x,y,z in mesh.v]
    landings()
    verify_motion()
    spot('arcade','3F · 中庭回廊',X,.85,F3_PUBLIC,90,3)
