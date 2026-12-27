"""JR station 2F → Aeroplaza → the free T2 shuttle on the south kerb.

https://www.kansai-airport.or.jp/access/t2 (operator's transfer map)
https://www.kansai-airport.or.jp/faq/10551 and /faq/10556
https://www.nankaibus.jp/airport/kanku_02/ (single-direction loop)
https://www.flypeach.com/lm/ai/airports/airportguide_international/kix
References/04_Station/01_JR_2025.pdf and 02_Nankai_Map.pdf (public axis).
The stop is by Aeroplaza, separate from the fare-paying buses outside T1.

Where the imagery disagrees in detail, give the summer 2026 sequence at
https://kaigai-note.com/kansai-airport-terminal2/ priority. It shows the
walk to the south end on 2F. The first indoor flight and path beneath the
terrace are also visible on the airport diagram reproduced in
https://scroll-map-japan.com/kix_terminal2_direction/ . Keep the stairs and
the return flight separate, as in https://gyoshonara.com/kix-t2/ and
https://scroll-map-japan.com/kix_terminal2-to-1_jp/ . No hotel rooms or
connections through non-public space are inferred from the exterior.

Plan registration follows Tests/Approach.py, GSI experimental_bvmap tile
https://cyberjapandata.gsi.go.jp/xyz/experimental_bvmap/16/57388/26083.pbf
(features 27, 29–31) and the Jan–Mar 2022 national orthophoto. Horizontal
accuracy is of order 1–2 m at the roof edges, lower for internal partitions.
The 1F and 2F levels are the common scene datums. All kerb furniture and
transfer coordinates are fits to the photos, not a survey or a timetable.
"""
from math import pi

import kit
from kit import batch, block, box, walk
from aeroplaza_fit import (F, F1, BRIDGE, FRONT, ARCH, INSIDE, INNER_Y,
                           TOP, BOTTOM, RUN, KERB, ROAD, AL, SATIN, GREY,
                           STONE, PAVE, part, slab)

BOARD = (94.45,-218.,F1)
ALIGHT = (94.45,-239.50,F1)


def route():
    """Foot positions for the map, through the right-hand atrium door.

    Ramp endpoints are the two combs. Beyond the foot of the escalator
    follow the short-queue arrow around the station end of the rail.
    """
    from aeroplaza_stairs import DOWN
    level2=((0.,-137.7),(0.,-176.),(0.,-208.41),(0.,-217.7),
            (4.18,-221.4),(9.4,-222.235),(12.84,-224.8),
            (17.5,ARCH-2.165),(21.4,ARCH-2.165),(24.28,-229.43),
            (48.72,-229.43),(57.95,-229.43),(59.03,-225.02),
            (60.34,-223.18),(65.51,-223.18),(66.312,-221.78),
            (66.312,DOWN),(69.31,DOWN),(TOP,DOWN))
    level1=((BOTTOM,DOWN),(85.87,DOWN),(85.87,-210.365),
            (90.22,-210.365),(93.67,-210.365),(93.67,BOARD[1]))
    return [[x,y,F] for x,y in level2]+[[x,y,F1] for x,y in level1]+[list(BOARD)]


def _decks():
    # The inner opening is in the slab itself. Cover the narrow shoulders
    # beyond the 1.90 m half-width with the upstands of the well.
    x,u=INSIDE,INSIDE+RUN
    a,b=INNER_Y-1.94,INNER_Y+1.94
    batch('aero.slab.atrium',410)
    slab(-22.33,-235.,19.,FRONT,F,STONE)
    slab(-22.33,FRONT,19.,BRIDGE,F,GREY)
    batch('aero.slab.gallery',360)
    for l,r,v,w in ((19.,x,-235.,FRONT),(x,u,-235.,a),
                    (x,u,b,FRONT),(u,68.60,-235.,FRONT)):
        slab(l,v,r,w,F,GREY)
    slab(19.,FRONT,68.60,BRIDGE,F,PAVE)
    slab(68.60,-226.,TOP,-206.4,F,PAVE)
    slab(68.60,-235.,69.50,-226.,F,GREY)
    # Paths from the station, including the moving walk discharge. Stop
    # short of the non-transfer wings and shop interiors.
    walk(-5.03,-207.11,5.03,BRIDGE+.026,F)
    walk(-10.,-230.10,19.03,-206.16,F)
    walk(18.90,FRONT,68.64,-207.64,F)
    walk(61.1,-216.1,68.62,-206.4,F)
    walk(18.70,-233.72,x,-215.76,F)
    walk(x,-233.72,u,a,F)
    walk(u,-233.72,64.45,-215.76,F)
    walk(64.22,-225.93,68.62,-216.10,F)
    walk(68.60,-226.,TOP,-206.4,F)
    # The north side of the well faces the service wall. No public sliver
    # between the wall and the skirt.
    block(x,b,u,FRONT,F)
    batch('aero.slab.lower',290)
    slab(-22.33,-235.,69.5,FRONT,F1,GREY,.26)
    slab(34.,FRONT,TOP,-206.40,F1,'floor:858889',.26)
    slab(TOP,-210.15,BOTTOM,-206.40,F1,'floor:888B8C',.26)
    slab(BOTTOM,-253.0,KERB,-206.40,F1,'floor:979593',.26)
    walk(19.22,-227.36,x,-218.17,F1)
    walk(x,-227.36,u,-223.51,F1)
    walk(u,-227.36,47.37,FRONT,F1)
    walk(39.7,FRONT-.09,47.02,-206.72,F1)
    walk(39.7,-214.86,TOP,-206.72,F1)
    walk(TOP,-210.15,BOTTOM,-206.72,F1)
    walk(BOTTOM,-252.63,KERB,-206.72,F1)


def _inner_flight():
    """The inboard descent and its independent reverse belt.

    https://scroll-map-japan.com/kix_terminal2_direction/ pictures 2-2,
    12-3, 13-3. Use the project Fujitec motion profile. Both the shaded
    treads and the collision strips rotate around the same lower comb.
    """
    from terminal import escalators
    x,y=INSIDE,INNER_Y
    u=x+RUN
    before={k:len(kit.world[k]) for k in ('ramp','block')}
    name='aero.steps.indoor'
    escalators(name,0.,0.,F,RUN,F1,handrail='242A2B',tread=1.20)
    kit.world['steps'][name][:2]=[3,u]
    mesh=kit._meshes[name]
    mesh.v=[(x+j,y-i,k) for i,j,k in mesh.v]
    for r in kit.world['ramp'][before['ramp']:]:
        r[0],r[1],r[3],r[4]=x+r[1],y-r[0],x+r[4],y-r[3]
    for r in kit.world['block'][before['block']:]:
        r[:4]=x+r[1],y-r[2],x+r[3],y-r[0]
    batch('aero.steps.shaft',106)
    for d in (-1,1):
        t=y+d*1.99
        part(x,t-.052,u,t+.052,F1,F-F1+3.12,'wall:DCD5C6')
        block(x-.04,t-.058,u+.03,t+.058,F)
        block(u-.2,t-.058,u+.04,t+.058,F1)
        # Side flashings conceal the exposed edge of the upper slab.
        box(((x+u)*.5,t-d*.058,F+.09),(RUN,.036,.18),SATIN)
    # Suspended soffit follows the photo. Its leading fascia is above
    # the floor by at least 2.60 m throughout the descent.
    start=x+6.42
    part(start,y-1.94,u,y+1.94,F-.91,.91,'wall:D3CCB9')
    box((start-.019,y,F-.818),(.04,3.878,.167),AL)
    for xx,h in ((x,F),(u,F1)):
        for t in (y-1.842,y+1.842):
            block(xx-.35,t-.115,xx+.35,t+.115,h)


def build():
    import aeroplaza_bridge, aeroplaza_hall, aeroplaza_gallery
    import aeroplaza_stairs, aeroplaza_stop, roadstock
    aeroplaza_bridge.build()
    _decks()
    _inner_flight()
    aeroplaza_hall.build()
    aeroplaza_gallery.build()
    aeroplaza_stairs.build()
    aeroplaza_stop.build()
    # The car group supplies the same vehicle type and art as the T2 end.
    roadstock.shuttle(97.,-219.972,pi/2,ROAD)
    kit.spot('aeroBridge','2F · Aeroplaza 连廊',0.,-176.,F,180,-2)
    kit.spot('aeroBus','1F · T2 免费接驳巴士',*BOARD,90,-7)
    kit.spot('aeroReturn','1F · Aeroplaza 下车',*ALIGHT,-32,-4)
    kit.world['aeroRoute']=route()
    # https://www.kansai-airport.or.jp/faq/10556 confirms the lift stop
    # on 1F and 2F. Keep each passenger pose one metre outside the sill.
    kit.world.setdefault('elevators',[]).append(
        ['aeroLift','Aeroplaza 换乘厅',[21.619,-219.36,F1,180,-3],
         [21.619,-219.36,F,180,-3]])
