"""Two paths between the Aeroplaza atrium and the south shuttle stand.

The 2F hall outline is a fit to the three bridge centres and the inset in
https://www.chuokai-wakayama.or.jp/uploads/2014/061/kankuu.pdf . The older
plan gives adjacency only. For the actual door, shop and stair configuration
use https://www.jre-sl.co.jp/news/20260304_ho01/ and the summer 2026 views
https://kaigai-note.com/kansai-airport-terminal2/ . The window-side 1F exit
and covered footway are visible at https://scroll-map-japan.com/kix_terminal2_direction/
and the return porch at https://www.timescar-rental.com/en/osaka/shop/2760/route03.html
and https://scroll-map-japan.com/kix_terminal2-to-1_jp/ . Historic photos show
a former convenience store at street level. Its logo is deliberately absent
from the opaque glazing, consistent with the later pictures and the 2F listing
https://www.kansai-airport.or.jp/shop/s091 . The temporary 2F Edion fascia
is visible on the approach and confirmed by https://www.kansai-airport.or.jp/shop/s175 .
Door spacing, glazing panels, soffits and wall joints are photo fits, ±2–4 m
in plan. Only the fronts visible from the public transfer corridor are shown.
"""
from math import pi

from kit import batch, beam, block, box, duplicate, lightbox, prototype, sign, tri, tube
from aeroplaza_fit import (F, F1, FRONT, INSIDE, INNER_Y,
                           TOP, BOTTOM, RUN, AL, SATIN, STEEL, GLASS, SEAL,
                           SKIN, PLASTER, NAVY, WHITE, XP, XM, YP, YM,
                           part, wall, panel, post, downlight, slide, guide,
                           cornice, arc_face, foliage, rail, warning)
H=3.16
U=INSIDE+RUN
EXIT=-221.05


def _lift(z):
    box((21.619,-218.22,z+1.133),(1.859,.118,2.266),STEEL)
    for s in (-1,1):
        box((21.619+s*.383,-218.304,z+1.069),(.757,.066,2.127),'metal:B1A799')
        box((21.619+s*.813,-218.318,z+1.091),(.089,.086,2.182),AL)
        box((21.619+s*.394,-218.34,z+1.375),(.176,.026,.952),SEAL)
        box((21.619+s*.394,-218.36,z+1.375),(.136,.016,.897),'304348')
        box((21.619+s*.394,-218.369,z+.965),(.132,.009,.031),SATIN)
        # A pair of small orange warning stickers by the window slots.
        u=21.619+s*.211
        box((u,-218.34,z+1.315),(.129,.009,.165),'F2E9D3')
        tri((u-.056,-218.347,z+1.269),(u+.056,-218.347,z+1.269),
            (u,-218.347,z+1.371),'DC8430')
        box((u,-218.349,z+1.309),(.009,.005,.042),'66482D')
    box((21.619,-218.359,z+.012),(1.682,.151,.024),AL,caps=(False,True))
    box((21.619,-218.376,z+.025),(1.62,.021,.004),STEEL,caps=(False,True))
    for h in (1.13,1.32):
        tube((22.974,-218.371,z+h),(22.974,-218.382,z+h),.038,STEEL,10)
    block(20.68,-218.391,23.1,-218.15,z)
    # Pale stone reveal to the closed lift.
    box((21.619,-218.237,z+2.409),(2.437,.304,.315),'CDBEA4')
    for s in (-1,1):
        box((21.619+s*1.067,-218.204,z+1.158),(.303,.319,2.316),'CFC1A6')
    block(20.365,-218.389,22.844,-218.172,z)
    for u in (21.33,21.907):warning(u,-218.99,z)
    box((23.102,-218.252,z+1.46),(.819,.224,2.92),NAVY)
    block(22.672,-218.372,23.537,-218.174,z)
    box((22.966,-218.355,z+1.214),(.237,.04,.592),AL)
    box((23.815,-218.192,z+.079),(2.012,.163,.158),STEEL)
    block(23.375,-218.296,24.848,-218.171,z)
    box((21.619,-218.403,z+2.405),(.488,.037,.156),SEAL)
    # Both lanterns face the waiting passenger. Highlight the direction
    # actually served from this lip of the two-level transfer.
    up=z==F1
    for h in (1.13,1.32):
        tube((22.974,-218.382,z+h),(22.974,-218.385,z+h),.024,
             'light:EDD9A7' if (h>1.2)==up else 'D8D4C6',10,caps=(False,True))
    for d in (-1,1):
        x=21.619+d*.081
        h=z+2.406
        tri((x-d*.051,-218.425,h-d*.042),(x+d*.051,-218.425,h-d*.042),
            (x,-218.425,h+d*.043),'light:EBBC80' if (d>0)==up else '9D8E76')
    if z==F1:
        sign((23.301,-218.368,z+1.496),.39,1.594,YM,'aero_film_up')
    else:
        sign((23.169,-218.368,z+2.156),.64,1.216,YM,'aero_film_floors')


def _landing():
    batch('aero.gallery.elevator',128)
    # Closed lift immediately beside the first pair of moving stairs.
    _lift(F)
    _lift(F1)
    wall(19.04,-218.17,25.62,FRONT,F,H)
    # Centre the 128 × 427 film on the exposed return with a 13 mm border.
    reveal=-218.442
    box((25.222,reveal,F+1.51),(.744,.545,3.02),NAVY)
    sign((24.845,reveal,F+1.62),.518,.518*427/128,XM,'aero_film_descent')
    block(24.83,-218.735,25.62,-218.08,F)
    # Return wall beside the opening. Keep its inside face behind the
    # moving shaft edge. The inner gallery continues on the other side.
    wall(25.61,-226.03,40.15,-222.778,F,H)
    wall(U,-222.778,40.15,FRONT,F,H)
    wall(40.12,-226.03,53.4,FRONT,F,H)
    wall(19.04,-234.94,55.13,-233.40,F,H)
    wall(55.13,-234.94,68.53,-232.44,F,H)
    wall(53.4,-217.12,64.48,FRONT,F,H)
    wall(64.18,-232.46,68.60,-225.32,F,H)
    # The back of the window-side well seen through the first glass slide.
    part(25.60,INNER_Y+1.948,U,FRONT,F,H,PLASTER)
    for a,b,d in ((19.,INSIDE+6.42,.0),(INSIDE+6.42,64.18,.0),
                  (64.18,68.60,-.042)):
        part(a,-234.78,b,FRONT,F+H+d,.29,'wall:EFECE4')
    # Narrow exposed Edion reveal. No inferred shelving beyond the grille.
    x=25.05
    part(x-2.74,-233.40,x+2.74,-233.341,F,2.71,'77736C')
    for i in range(28):
        box((x,-233.318,F+.13+.085*i),(5.42,.042,.023),SATIN)
    for d in (-1,1):
        box((x+d*2.619,-233.241,F+1.317),(.208,.263,2.635),SKIN)
    box((x,-233.193,F+2.683),(5.52,.216,.448),'204878')
    block(x-2.81,-233.4,x+2.81,-233.068,F)
    # Mounted on the corner, readable along the traveller's sightline.
    box((27.794,-232.892,F+1.273),(.238,.816,2.546),'wall:DFCDB2')
    lightbox((27.617,-232.89,F+1.388),.734,1.371,XM,'aero_lit_edion',depth=.139)
    block(27.535,-233.42,27.96,-232.456,F)
    # Times and Nippon blades beside the approach to the last exit.
    wall(53.4,-225.972,55.83,-217.04,F,H)
    x,y=57.861,-221.695
    box((x,y,F+.038),(.76,.597,.076),SATIN)
    box((x,y+.075,F+.875),(.68,.124,1.604),AL)
    sign((x,y+.005,F+.878),.633,1.583,YM,'aero_panel_cars')
    block(x-.394,y-.319,x+.394,y+.32,F)


def _exit():
    # Two straight pairs of sliders lead to the sheltered rotary lobby:
    # one exit towards the forecourt, one opposite the up escalator.
    batch('aero.gallery.vestibule',149)
    for d in (-1,1):
        slide(64.20,EXIT+d*2.13,F,XM,1.952,1.014,2.347)
    wall(64.074,EXIT-.16,64.326,EXIT+.16,F,2.56)
    part(64.068,EXIT-4.245,64.313,EXIT+4.245,F+2.535,.431,'11141B')
    lightbox((63.995,EXIT,F+2.76),4.953,.476,XM,'aero_way_exit',depth=.153)
    lightbox((64.395,EXIT,F+2.76),4.93,.481,XP,'aero_way_straight')
    # Glazed returns and swept metal header, on the same tangent as the
    # clear thresholds. Neither sightline contains a stationary centre leaf.
    axis=-222.40
    slide(68.35,axis,F,XP,2.12,1.04,2.314)
    slide(66.312,-216.96,F,YP,2.068,1.022,2.314)
    wall(68.23,-220.294,68.455,-216.89,F,2.65,GLASS)
    wall(68.24,-225.39,68.465,-224.491,F,2.65,PLASTER)
    part(68.07,-225.37,68.604,-216.75,F+2.514,.57,'metal:656468')
    part(64.13,-217.22,68.07,-216.76,F+2.514,.57,'metal:656468')
    cx=63.93
    cornice(cx,axis,F+2.516,5.34,-.5,.5,.548,.69,'metal:635E5E')
    arc_face(cx,axis,F+2.561,5.347,-.457,.457,.482,'aero_way_return')
    # Underside of the connecting canopy. The separate 30° canopies begin
    # at x=70.30 and diverge in height immediately beyond the landing.
    part(68.6,-225.,70.30,-210.87,F+3.06,.201,'metal:D8DAD5')
    for y in (-224.95,axis,-216.84,-214.39,-210.93):
        # Recess both ribs that pass over the 5.12 m span of the curved header.
        z=3.101 if abs(y-axis)<2.56 else 3.068
        box((69.45,y,F+z),(1.696,.102,.097),SATIN)
    rail(68.548,-225.93,TOP-.116,-225.93,F,glass=True)
    rail(68.55,-206.48,TOP-.114,-206.48,F,glass=True)
    rail(68.55,-206.48,68.55,-205.953,F,glass=True)
    part(68.60,-235.,69.5,-226.02,F,9.93,'wall:C7C4B9')
    part(68.60,-226.02,69.5,FRONT,F+3.47,6.46,'wall:D6D1C3')


def _lower():
    # Through the first indoor descent, turn towards the station (+Y)
    # under the terrace before passing south along the street-side arcade.
    batch('aero.gallery.street',250)
    # The 1F diagram shows a parallel path from the lift to the same
    # street-side vestibule. Retain the solid underside of the moving stairs.
    wall(-22.33,-235.,19.22,FRONT,F1,6.32,'wall:C1C5C3')
    wall(19.22,-235.,47.82,-227.36,F1,6.32)
    wall(19.22,-218.17,INSIDE,FRONT,F1,6.32,'wall:C1C5C3')
    wall(INSIDE-.008,-223.51,INSIDE+.131,-218.17,F1,6.32)
    block(INSIDE,-223.51,U,INNER_Y-1.939,F1)
    part(19.22,-227.36,INSIDE,-218.17,F1+3.18,.26,'wall:ECEBE3')
    part(INSIDE,-227.36,U,-223.51,F1+3.18,.26,'wall:ECEBE3')
    wall(INSIDE,INNER_Y+2.052,U,FRONT,F1,6.32,'wall:C1C5C3')
    # Box in both ends of the slope. Otherwise a sliver of the space under
    # the slab shows next to the balustrade when approaching from street level.
    part(INSIDE+.131,-223.51,U,INNER_Y-2.04,F1,6.32,PLASTER)
    part(U-.137,INNER_Y+1.928,U,INNER_Y+2.265,F1,3.185,PLASTER)
    part(U-.137,INNER_Y-2.04,U,INNER_Y-1.928,F1,3.185,PLASTER)
    wall(47.35,-235.,69.50,FRONT,F1,6.32,'wall:D2D5D1')
    wall(U,-218.5,38.16,FRONT,F1,3.18)
    part(U,-227.36,47.4,FRONT,F1+3.18,.26,'wall:ECEBE3')
    x=42.66
    slide(x,FRONT,F1,YP,2.266,1.178,2.305)
    for a,b in ((U,x-2.31),(x+2.31,47.41)):
        wall(a,FRONT-.115,b,FRONT+.115,F1,3.18,GLASS)
    part(U,FRONT-.217,47.36,FRONT+.166,F1+2.547,3.747,SKIN)
    cornice(x,FRONT+.072,F1+2.565,2.702,-pi+.029,-.029,.411,.557,'metal:757576')
    cornice(x,FRONT+.072,F1+2.977,2.702,-pi+.029,-.029,.204,.639,SKIN)
    cornice(x,FRONT+.072,F1+2.544,2.641,-pi+.029,-.029,.027,.147,AL)
    box((x+2.476,FRONT-.312,F1+1.287),(.369,.351,2.574),NAVY)
    sign((x+2.286,FRONT-.312,F1+1.284),.343,2.433,XM,'aero_film_lower')
    block(x+2.27,FRONT-.515,x+2.676,FRONT-.119,F1)
    # Opaque ground floor glazing on the old shopfront, with a clear
    # exterior passage from its first mullion to the ramp crossings.
    panel(47.41,FRONT+.012,69.47,FRONT+.012,F1+.201,2.54,'ACC3C1')
    for i in range(13):
        box((47.46+i*1.83,FRONT+.022,F1+1.43),(.086,.138,2.862),SATIN)
    for h in (.124,1.105,2.729):
        box((58.42,FRONT+.034,F1+h),(21.99,.164,.104),STEEL)
    part(47.45,FRONT,69.51,FRONT+.93,F1+3.24,.57,SKIN)
    # Colonnade at the street edge. Use an unobstructed wheelchair path
    # across the lower landing rather than cutting through a stringer.
    for x in (36.74,44.06,51.38,58.7,66.02):
        box((x,-207.01,F1+3.162),(.781,.829,6.324),'C9C9C0')
        box((x,-207.01,F1+.387),(.806,.856,.774),'959999')
        block(x-.408,-207.45,x+.408,-206.567,F1)
    guide(42.66,-214.86,42.66,-211.942,F1)
    warning(42.66,-211.65,F1)
    guide(42.95,-211.65,68.45,-211.65,F1)
    warning(68.74,-211.65,F1)
    guide(68.74,-211.359,68.74,-208.79,F1)
    warning(68.74,-208.50,F1)
    guide(69.03,-208.50,BOTTOM,-208.50,F1)
    rail(69.64,-210.206,BOTTOM-.04,-210.206,F1,glass=True)


def _terrace():
    batch('island.aero.terrace.bays',1081)
    # The glazing and its sill project 0.244 m beyond the backing wall.
    block(19.084,FRONT,63.495,-215.051,F)
    for i in range(7):
        x=19.36+7.31*i
        wall(x-.277,-215.30,x+.277,-213.67,F,9.84,SKIN)
        # Duplex ribbon of blue awnings, with a separate high return.
        u=x+3.653
        if i<6:
            part(x+.27,-215.29,x+7.02,-215.14,F,9.85,'72909C')
            box((u,-215.027,F+4.87),(6.736,.312,1.443),SKIN)
            box((u,-215.024,F+8.931),(6.736,.331,1.805),SKIN)
            for h in (3.434,7.51):
                box((u,-214.626,F+h),(6.225,1.18,.145),'719CAC')
                for side in (-1,1):
                    beam((u+side*3.048,-214.03,F+h),(u+side*3.048,-215.06,F+h-.32),.057,.079,AL)
            box((u,-206.913,F+.517),(6.521,1.447,1.034),SKIN)
            box((u,-206.907,F+1.021),(6.175,1.186,.063),'75655A')
            box((u,-206.907,F+1.096),(5.972,.914,.153),'leaf:4D6439')
            # Include both ends of the 6.53 m metal belt course.
            block(u-3.267,-207.662,u+3.267,-206.18,F)
            # Horizontal mullions, narrow ventilation split and window sill.
            for h in (.19,1.171,3.209,5.624,7.302):
                box((u,-215.106,F+h),(6.734,.101,.079),SATIN)
            for s in (-1,0,1):
                box((u+s*1.683,-215.113,F+1.667),(.067,.112,3.309),AL)
                box((u+s*1.683,-215.113,F+6.49),(.067,.112,1.762),AL)
            for h in (.216,1.01):
                box((u,-207.638,F+h),(6.53,.041,.028),SATIN)
    # The sheltered terrace steps down to the lighter bridge canopy.
    part(19.153,-215.20,63.28,-205.77,F+5.149,.166,'metal:CBCECD')
    part(19.15,-205.88,63.28,-205.711,F+5.008,.322,'metal:B3B7B7')
    part(63.225,FRONT-.067,68.633,FRONT,F+3.449,6.27,'wall:B8BFBF')
    part(63.25,-216.75,68.60,-205.59,F+3.062,.218,'metal:D6D7D2')
    part(68.60,-210.87,70.30,-206.31,F+3.06,.201,'metal:D8DAD5')
    for x in (63.31,65.44,68.46):
        box((x,-211.084,F+3.025),(.141,11.068,.156),AL)
    for y in (-206.02,-208.44,-210.86,-213.28,-215.70):
        box((65.913,y,F+3.01),(5.331,.085,.142),SATIN)
    for x in (63.124,68.326):
        box((x,-206.31,F+1.533),(.202,.247,3.066),SATIN)
        block(x-.108,-206.44,x+.108,-206.179,F)
    for x in (21.20,28.51,35.82,43.13,50.44,57.75):
        box((x,-206.02,F+2.561),(.419,.474,5.122),SKIN)
        box((x,-210.52,F+5.093),(.284,9.426,.296),'ADB9B9')
    # Near the main door the glazed balustrade is interrupted only by
    # the moving walks. Keep its ends outside their full-width exit.
    for a,b in ((-22.30,-5.22),(5.22,19.61),(62.13,62.94),(67.93,68.61)):
        rail(a,-205.953,b,-205.953,F,glass=True)
    rail(19.62,-205.953,62.12,-205.953,F,glass=True)
    # The low baggage rails at the mouth of the south link can be seen
    # looking back through the porch on the return walk. That link ends
    # outside the modelled central station concourse.
    batch('aero.terrace.returns',109)
    rail(63.18,-206.49,68.24,-206.49,F,base=0.,height=.81,spacing=1.31)
    rail(63.18,-207.40,66.41,-207.40,F,base=0.,height=.81,spacing=1.62)
    rail(66.41,-207.40,66.41,-206.49,F,base=0.,height=.81)
    rail(63.18,-207.40,63.18,-206.49,F,base=0.,height=.81)
    block(63.137,-207.445,66.454,-206.47,F)
    part(63.087,-207.469,66.504,-207.328,F,.004,'floor:7E8081',caps=(False,True))
    part(65.036,-216.461,67.56,-215.19,F,.005,'645F5D',caps=(False,True))
    # Reuse the leaf fan and grouted front of each planter on six bays.
    prototype('aero.terrace.trough')
    for j in range(3):
        foliage(1.933*(j-1),0,.078,2.141,.934,.431,139+j,leaves=24)
    for h in range(6):
        panel(-3.251,-.735,3.251,-.735,-.863+h*.145,.009,'9F9F96')
    for j in range(44):
        u=-3.145+j*.145
        panel(u,-.734,u+.009,-.734,-.995,.943,'ACAFA8')
    for j in range(6):
        duplicate('aero.terrace.trough',(23.013+j*7.31,-206.907,F+1.034),86)


def _arcade():
    # Street-side grey tiles, warm square insets, stone plinths and the
    # shadow return behind the glazing in the 1F approach photographs.
    batch('aero.gallery.arcade',138)
    for x in (36.74,44.06,51.38,58.70,66.02):
        for j in range(7):
            box((x,-207.01,F1+.789+j*.786),(.796,.844,.023),'9FA09B')
        box((x,-207.01,F1+6.159),(1.034,1.062,.324),'B9B9B2')
        box((x,-210.713,F1+6.263),(.209,8.752,.156),'B7B9B4')
        for w,c,h in ((2.30,'888888',.002),(1.839,'A4A5A1',.004),
                      (1.379,'949591',.006),(.459,'BA9076',.008)):
            box((x,-213.411,F1+h/2),(w,w,h),'floor:'+c,caps=(False,True))
        part(x-.12,-210.532,x+.12,-207.512,F1,.003,'floor:979693',caps=(False,True))
    part(47.38,-215.146,69.43,-214.651,F1,.004,'floor:555E60',caps=(False,True))
    part(47.39,-215.24,69.438,-215.156,F1,.157,'metal:5D6463',caps=(False,True))
    for j in range(12):
        x=48.375+1.83*j
        panel(x-.854,-215.284,x+.854,-215.284,F1+.223,2.405,GLASS)
        box((x,-215.188,F1+2.527),(1.715,.085,.162),'758686')
    for x in (49.67,57.05,64.43):
        box((x,-214.546,F1+3.209),(.077,.421,.068),AL)
        box((x,-214.379,F1+3.131),(.127,.105,.112),SATIN)
    # The end wall is visible between the stair flights. Match the joints
    # to the rear podium without giving it invented public doors.
    batch('island.aero.gallery.end',306)
    part(69.502,-266.36,69.593,-226.04,F1,.614,'wall:929999')
    for h in (2.746,5.61,6.931,9.73,12.75,15.721):
        box((69.504,-246.2,F1+h),(.034,40.29,.041),'84908F')
    for j in range(10):
        box((69.508,-227.382-j*4.169,F1+8.372),(.028,.047,16.51),'909B9B')
    for y in (-229.531,-247.278,-263.516):
        post(69.671,y,F1,16.573,.072,SATIN,8)
        for j in range(6):
            box((69.599,y,F1+.65+j*3.023),(.187,.191,.056),STEEL)


def _lamps():
    batch('aero.lights.gallery',151)
    for x in (20.74,23.81,27.92,31.48,35.04,38.6,42.16,45.72,49.28,52.84,56.4,59.96,63.52):
        for y in (-227.03,-229.85,-232.072):
            downlight(x,y,F+H,.085,WHITE)
        if x<25.6 or x>55.9:
            for y in (-219.19,-221.87,-224.508):downlight(x,y,F+H,.085,WHITE)
    for x in (39.62,42.823,45.993):
        for y in (-221.984,-219.025,-216.55):downlight(x,y,F1+3.18,.09,WHITE)
    for x in (65.35,67.46):
        for y in (-218.143,-220.738,-223.639):downlight(x,y,F+H-.042,.089,WHITE)
    for i in range(8):
        downlight(48.367+i*2.75,-214.59,F1+3.24,.084)


def build():
    import aeroplaza_passage
    _landing()
    _exit()
    _lower()
    _terrace()
    _arcade()
    _lamps()
    aeroplaza_passage.build()
