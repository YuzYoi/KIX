"""Outer domestic corridor and the 211–212 bus gates.

The signs and glazed cross passage are visible in
https://tabicoffret.com/article/80853/ (photo 61) and the two opposing
secondary desks in https://saitoshika-west.com/blog-entry-8334.html
(52–53). The airline guide and the photograph of the floor directory
locate the bus turn between 24 and 25:
https://www.ana.co.jp/ja/jp/guide/prepare/airport-guide/domestic/kix/
https://momotaro777.exblog.jp/32961998/
https://abc-magazine.asahi.co.jp/post-69244/
The first-floor room is a fitted reconstruction. Neither the location
of the two coach stops, their spacing nor the stair size is surveyed.
The on-site directory in photo 33 distinguishes the lift by 24 from
the escalator farther toward 25. The dogleg at ground level is fitted
to the original annexe columns and the apron road starting at x=231.
Closed leaves prevent inadvertent access to the apron or through to
the separate international terminal. No coach or service is scheduled.
"""
from math import ceil, sqrt
import kit
from kit import batch, beam, block, box, quad, sign, spot, tube
from terminal import F1, F2, escalators
from domestic_fit import (SILVER, TRIM, STEEL, FRAME, SEAL, WALL, OAK, GLASS,
                          COOL, WARM, ceiling, edge, floor, line_light, pin,
                          plane, repeat, suspended, wall, window)
from domestic_furniture import seats, desk
from domestic import BUS_TOP, BUS_FOOT, BUS_X, BUS_WELL

GATES=((211,278.4,39.,F1),(212,295.2,39.,F1))
H=4.05
L,_,R,_=BUS_WELL
CAR_A,CAR_B=226.84,229.56
HALL_A,HALL_B=60.16,64.44


def _glazed(a,b,c,d):
    """Full-height single partitions with a green horizontal safety stripe."""
    n=ceil((c-a+d-b)/2.25)
    dx,dy=(c-a)/n,(d-b)/n
    for i in range(n):
        x,y=a+i*dx,b+i*dy
        quad((x,y,F2+.106),(x+dx,y+dy,F2+.106),
             (x+dx,y+dy,F2+H-.107),(x,y,F2+H-.107),GLASS)
        box((x,y,F2+H/2),(.084,.088,H),SILVER,caps=(False,False))
    for h,t,w,mat in ((.053,.106,.104,TRIM),(H-.053,.106,.107,FRAME),
                      (1.012,.043,.026,'6AB789')):
        box(((a+c)/2,(b+d)/2,F2+h),(c-a or w,d-b or w,t),mat)
    box((c,d,F2+H/2),(.084,.088,H),SILVER,caps=(False,False))


def _secondary():
    # At this date the two desks on this side are behind closed glass.
    # Their international faces remain in the original wing, with the
    # dated departures in Flights.json. No passenger link across the wall.
    batch('dom.bus.gallery',139)
    floor(216.,69.8,316.8,79.2,'C1C1BB')
    floor(316.8,73.8,337.2,79.2,'C1C1BB')
    floor(L,BUS_TOP,R,69.8,'B7B8B1')
    ceiling(216.,69.8,316.64,79.2,H)
    ceiling(316.64,73.8,316.8,79.2,H)
    ceiling(316.8,73.96,333.2,79.2,H)
    ceiling(333.2,73.8,337.2,79.2,H)
    wall(215.92,69.72,215.92,79.3,H)
    wall(216.,69.72,CAR_A,69.72,H)
    wall(CAR_B,69.72,L,69.72,H)
    wall(R,69.72,316.64,69.72,H)
    wall(216.,79.25,337.2,79.25,H,mat='wall:D8DDD9',w=.1)
    wall(337.28,73.96,337.28,79.3,H)
    for a,b,c,d in ((216.,69.8,CAR_A,69.8),(CAR_B,69.8,L,69.8),(R,69.8,316.8,69.8),
                    (216.,79.2,337.2,79.2),(216.,69.8,216.,79.2),
                    (L,BUS_TOP,R,BUS_TOP),(L,BUS_TOP,L,69.8),(R,BUS_TOP,R,69.8),
                    (337.2,73.8,337.2,79.2)):
        edge(a,b,c,d)
    box((335.2,73.7335,F2+4.425),(4.,.133,.75),WALL)
    batch('dom.bus.separation',118)
    for a,b in ((216.,271.6),(292.8,314.55)):
        _glazed(a,74.02,b,74.02)
        if a!=216.:
            _glazed(a,74.108,a,79.2)
        _glazed(b,74.108,b,79.2)
        block(a-.057,73.965,b+.057,79.2,F2)
    for i in range(14):
        x=219.6+7.2*i
        if 270<x<291 or abs(x-309.6)<2.3:
            continue
        box((x,73.944,F2+H/2),(.56,.423,H),WALL,caps=(False,False))
        box((x,73.944,F2+.103),(.583,.444,.206),TRIM,caps=(False,True))
        block(x-.292,73.72,x+.292,74.168,F2)
    for i in range(7):
        x=222.9+i*14.4
        if x>=L and x<=R: continue
        for j in range(3):
            box((x+j*.14,69.839,F2+H/2),(.07,.076,H),OAK,caps=(False,False))
            block(x+j*.14-.036,69.8,x+j*.14+.036,69.878,F2)
    # Official map photos show a small information unit on the approach.
    x,y=310.72,73.715
    box((x,y,F2+.467),(2.116,.453,.934),STEEL,caps=(False,True))
    box((x,y,F2+1.607),(2.11,.39,1.38),SEAL)
    sign((x,y-.198,F2+1.61),1.983,.799,(0,-1),'dom_panel_map')
    block(x-1.058,y-.227,x+1.058,y+.227,F2)
    desk('d24',[(24,223.2,76.6,F2)],(1,0),H,2.358)
    desk('d25',[(25,309.6,76.6,F2)],(-1,0),H,2.358)
    seats('swing',[(x,76.57,F2) for x in
                   (231.9,236.25,240.6,244.95,249.3,253.65,258.,262.35,266.7,
                    296.68,301.03)],5,True,'red')
    seats('north',[(x,78.11,F2) for x in (275.6,281.8,288.,322.2,328.4)],5,True,'blue')
    batch('dom.lights.bus.cross',112)
    for i in range(28):
        x=217.8+3.6*i
        for y in (71.66,75.37,78.14):
            pin(x,y,H,r=.079)
    for i in range(6):
        pin(318.5+3.39*i,76.37,H)
    batch('dom.bus.cross.keys',108)
    suspended(335.12,75.38,(0,-1),'bus_left',w=3.12,h=.562,top=H)
    suspended(317.22,76.37,(1,0),'bus_left','market',3.16,.562,top=H)
    suspended(291.45,71.92,(1,0),'cross','market',3.16,.562,top=H)
    suspended(BUS_X,70.49,(0,1),'bus','market_right',3.86,.598,top=H)
    suspended(269.81,71.92,(-1,0),'bus_right','north',3.13,.56,top=H)
    suspended(239.88,71.88,(1,0),'bus_lift','market',3.13,.56,top=H)


def _elevator():
    """Through car with upper doors by 24 and lower doors on the bus side.

    The sign beside '211–212' on the actual directory matches the lift
    in its key. This short two-stop connection is independent of the
    lounge lift to 3F and of the domestic baggage-reclaim lifts.
    https://saitoshika-west.com/blog-entry-8334.html (33, 52, 53)
    """
    from domestic_claim import lift_front,call_plate
    l,r=CAR_A,CAR_B
    a,b=HALL_A,HALL_B
    x=(l+r)*.5
    low,high=68.58,70.91
    kit.world.setdefault('elevators',[]).append(
        ['domBusLift','国内线巴士登机厅',[x,low-1.10,F1,180,-3],[x,high+1.10,F2,0,-3]])
    batch('dom.bus.elevator',121)
    # Service traffic runs along y=69.3 only beyond x=231. Neither the
    # tower nor its passenger passage extends into that pavement.
    floor(l,a,270.,b,'B7B5B1',F1)
    floor(l,b,r,low,'B7B5B1',F1)
    ceiling(l,a,270.,b,H,z=F1)
    ceiling(l,b,r,low,H,z=F1)
    wall(l-.08,a-.16,l-.08,low,H,z=F1)
    wall(l,a-.08,269.84,a-.08,H,z=F1)
    wall(r+.16,b+.08,269.84,b+.08,H,z=F1)
    wall(r+.08,b,r+.08,low,H,z=F1)
    box((x,(low+high)*.5,(F1+F2+H)*.5),(r-l,high-low,F2-F1+H),
        'wall:ADB1AE',caps=(True,False))
    ceiling(l,low,r,69.8,H,z=F2)
    block(l,69.64,r,high+.103,F2)
    block(l,low-.103,r,low,F1)
    for z,y,side,level in ((F1,low,-1,1),(F2,high,1,2)):
        lift_front(x,y,z,side,level)
        call_plate(x-side*1.085,y,z,side)
        for s in (-1,1):
            box((x+s*1.271,y+side*.015,z+H/2),(.087,.031,H),
                'metal:9F3F3F',caps=(False,False))
        for i in (-1,0,1):
            for j in range(9):
                u,v=x+(j-4)*.109,y+side*(.588+i*.102)
                tube((u,v,z),(u,v,z+.006),.021,'D4B146',6,caps=(False,True))
    kit.lightbox((x,high+.059,F2+3.375),2.014,.346,(0,1),
                 'dom_way_bus',depth=.112,trim=.01)
    # A continuous wall rail turns the blind return into a single
    # legible path. Fit the blocks to the full grip and its wall shoes.
    for h,radius in ((.716,.017),(.925,.024)):
        tube((227.,a+.089,F1+h),(269.92,a+.089,F1+h),radius,STEEL,8)
        tube((r+.3,b-.089,F1+h),(269.92,b-.089,F1+h),radius,STEEL,8)
    for v,s,left in ((a,1,227.1),(b,-1,r+.4)):
        for i in range(13):
            p=left+(269.804-left)*i/12
            box((p,v+s*.037,F1+.818),(.024,.078,.219),TRIM)
            box((p,v+s*.004,F1+2.03),(.014,.009,3.75),'AAAAA6')
        block(left-.14,min(v,v+s*.114),269.95,max(v,v+s*.114),F1)
    # A passenger facing -X sees the car on the right (+Y) after
    # traversing the bend. Both return blades point back to 2F.
    suspended(231.89,62.34,(1,0),'lift_turn','bus',2.65,.471,3.09,H,F1)
    suspended(268.43,62.34,(1,0),'lift_up','bus_right',2.65,.471,3.09,H,F1)
    batch('dom.lights.bus.lift',82)
    pin(x,66.726,H,F1)
    for i in range(12):
        u=228.63+i*3.578
        pin(u,62.3,H,F1)
        for v in (60.985,63.61):
            box((u,v,F1+H-.021),(3.57,.085,.042),TRIM,caps=(True,False))
            if i%2==0:
                line_light(u,v,2.834,.079,H-.042,F1)


def _facilities():
    """The 24/25 branch has accessible facilities and a nursery.

    See the black blade at the fork in Aviation Wire, 0840, and the
    pictograms in the on-site area directory (photo 33). The passenger
    simulation ends at the doors. Their exact spacing is inferred.
    https://www.aviationwire.jp/archives/263067
    """
    batch('dom.bus.facilities',86)
    for x,key in ((321.94,'wc'),(325.35,'access'),(328.76,'baby')):
        box((x,74.006,F2+1.249),(1.843,.088,2.498),FRAME,caps=(False,True))
        box((x,74.065,F2+1.213),(1.71,.042,2.426),'wall:C7C7BF',caps=(False,True))
        box((x-.686,74.121,F2+1.04),(.04,.055,.514),SILVER)
        box((x+1.297,74.013,F2+1.335),(.638,.102,2.67),SEAL,caps=(False,True))
        sign((x+1.297,74.072,F2+1.806),.526,.523,(0,1),'dom_panel_'+key)
        kit.lightbox((x,74.294,F2+2.974),.613,.599,(1,0),
                     'dom_panel_'+key,'dom_panel_'+key,.065,.009)
        box((x,74.148,F2+2.976),(.035,.373,.138),SEAL)
        block(x-.922,73.96,x+1.616,74.152,F2)
        for i in (-1,0,1):
            for j in (-2,-1,0,1,2):
                tube((x+j*.101,74.46+i*.101,F2),(x+j*.101,74.46+i*.101,F2+.005),
                     .018,'E2C259',6,caps=(False,True))
    for x in (318.85,320.38,324.03,327.38,331.76,332.81):
        box((x,73.964,F2+1.339),(.01,.008,2.678),TRIM,caps=(False,True))


def _shaft():
    escalators('dom.bus.stairs',BUS_X,BUS_FOOT,F1,BUS_TOP,F2,'982835',tread=1.20)
    batch('dom.bus.shaft',97)
    ceiling(L,BUS_FOOT-.148,R,69.8,H)
    box((BUS_X,BUS_FOOT-.08,F1+(H+F2-F1+H)/2),(R-L,.136,F2-F1),WALL,
        caps=(False,False))
    # Close the void above the 1F ceiling. The lower edges facing the
    # service road climb with the carrier; the road stays free below.
    for x,side in ((L,-1),(R,1)):
        box((x+side*.075,(BUS_FOOT+65.6)/2,(F1+F2+H)/2),
            (.15,65.6-BUS_FOOT,F2-F1+H),WALL,caps=(False,True))
        block(min(x,x+side*.15),BUS_FOOT,max(x,x+side*.15),65.6,F1)
        for u in (x,x+side*.15):
            quad((u,65.6,F2-3.14),(u,BUS_TOP,F2-1.18),
                 (u,BUS_TOP,F2+H),(u,65.6,F2+H),WALL)
        beam((x+side*.075,65.6,F2-3.14),(x+side*.075,BUS_TOP,F2-1.18),
             .15,.084,SILVER)
        wall(x+side*.075,BUS_TOP,x+side*.075,69.64,H,w=.15)
        beam((x-side*.014,BUS_FOOT,F1+.415),(x-side*.014,BUS_TOP,F2+.415),
             .027,.062,TRIM)
        for j in range(1,9):
            y=BUS_FOOT+(BUS_TOP-BUS_FOOT)*j/9
            z=F1+(F2-F1)*j/9
            box((x-side*.006,y,(z+F2+H)/2),(.012,.014,F2+H-z),'AAAFAA')
        for y,z,s in ((BUS_FOOT,F1,-1),(BUS_TOP,F2,1)):
            a,b=sorted((x,x-side*.269))
            c,d=sorted((y,y+s*.91))
            box(((a+b)/2,(c+d)/2,z+.138),(b-a,d-c,.276),SILVER,caps=(False,True))
            block(a,c,b,d,z)
    box((BUS_X,65.537,F1+1.865),(4.2,.126,3.73),WALL,caps=(False,True))
    batch('dom.lights.bus.shaft',71)
    for i in range(4):
        for x in (BUS_X-.95,BUS_X+.95):
            pin(x,58.47+3.14*i,H)
    # Reveal lights along the climbing handrails.
    for x,s in ((L,1),(R,-1)):
        beam((x+s*.039,BUS_FOOT+.15,F1+2.94),(x+s*.039,BUS_TOP-.15,F2+2.76),
             .075,.064,FRAME)
        beam((x+s*.047,BUS_FOOT+.15,F1+2.904),(x+s*.047,BUS_TOP-.15,F2+2.724),
             .064,.017,COOL)


def _bays():
    batch('dom.bus.floor',156)
    # A single public plane below the lower comb. The maintenance strip
    # under the truss has a physical plinth but no walk plane, including
    # the first 0.76 m where the step and ground tolerances overlap.
    floor(270.,34.,302.4,BUS_FOOT,'AFAFA8',F1)
    floor(270.,BUS_FOOT,L-.15,65.6,'AFAFA8',F1)
    floor(R+.15,BUS_FOOT,302.4,65.6,'AFAFA8',F1)
    plane(L-.15,BUS_FOOT,R+.15,65.6,F1,'AFAFA8')
    ceiling(270.,34.,302.4,BUS_FOOT,H,z=F1)
    ceiling(270.,BUS_FOOT,L-.15,65.6,H,z=F1)
    ceiling(R+.15,BUS_FOOT,302.4,65.6,H,z=F1)
    wall(269.92,33.92,269.92,HALL_A,H,z=F1)
    wall(269.92,HALL_B,269.92,65.68,H,z=F1)
    wall(302.48,33.92,302.48,65.68,H,z=F1)
    wall(270.,65.68,L-.15,65.68,H,z=F1)
    wall(R+.15,65.68,302.4,65.68,H,z=F1)
    window(270.,302.4,34.,H,F1,.16)
    # Closed sliding glass leaves between two full-height metal jambs.
    for n,x,y,z in GATES:
        box((x,34.166,z+2.472),(3.04,.324,.327),FRAME)
        for s in (-1,1):
            box((x+s*1.41,34.188,z+1.156),(.147,.281,2.312),STEEL,caps=(False,False))
            box((x+s*.664,34.31,z+1.161),(1.318,.035,2.304),GLASS)
            box((x+s*.029,34.332,z+1.155),(.047,.062,2.31),SILVER)
            box((x+s*.668,34.341,z+1.037),(1.318,.047,.057),OAK)
        block(x-1.52,34.,x+1.52,34.365,z)
        # An exaggerated blanket of asphalt would cover the existing
        # apron. Only a narrow shelter over the two boarding doors.
        box((x,32.125,z+3.1),(7.412,3.573,.218),TRIM)
        for s in (-1,1):
            tube((x+s*3.46,30.69,z-.22),(x+s*3.46,30.69,z+3.),.092,STEEL,10)
    desk('bus',GATES,(0,1),H)
    for i,colour in enumerate(('green','lime','orange')):
        seats('bus.'+colour,[(x,y,F1) for x in (274.12,279.54,292.54,297.94)
                             for y in (44.9+i*3.78,)],6,True,colour)
    seats('bus.side',[(x,61.74,F1) for x in (274.39,289.66,296.26)],5,True,'blue')
    batch('dom.lights.bus.hall',90)
    for i in range(9):
        x=271.8+3.6*i
        for j in range(9):
            y=35.76+3.51*j
            if y>BUS_FOOT and L<x<R: continue
            pin(x,y,H,F1)
        if i%2:
            for y in (42.3,53.72):
                line_light(x,y,6.94,.144,H,F1)
    batch('dom.bus.hall.keys',90)
    suspended(BUS_X,55.28,(0,1),'coach','market',3.82,.618,top=H,z=F1)
    spot('domBus','1F · 国内线巴士登机口',286.78,51.42,F1,180,-2)


def build():
    _secondary()
    _facilities()
    _shaft()
    _bays()
    _elevator()
