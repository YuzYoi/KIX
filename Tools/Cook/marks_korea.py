"""Side-elevation paint for WE512, TW304/322 and BX173 on 13 August 2026.

Flight-to-airframe pairs follow fleet._PARKED and fleet.sources() for
the same date as Assets/Source/Flights.json (KIX departures, 14:22 JST).
The public photos below verify paint states on their own dates.

Coordinates are local to liveries._Paint. The marks are built from curves and
type offline. Photos are visual references only. No image or network inputs.

HL8714 (A330-243), KIX on Aug 12, port at ICN on May 12, starboard at NRT on May 30:
https://ameblo.jp/jyotaki-2077/entry-12975619861.html
https://www.flickr.com/photos/146599298@N05/55358752029/
https://www.flickr.com/photos/79691705@N05/55310013828/
https://brand.parataair.com/en  (emblem and geometric capitals)

HL8300 and HL8564 (737-800). The original T'way scheme precedes the
10 September launch of Trinity. Keep the green comma, tall red dorsal
sweep and cowl URL, without the later TRINITY overprint.
https://ameblo.jp/itazuke1/entry-12951000717.html
https://ameblo.jp/itazuke1/entry-12962097917.html
https://www.sodiumpartners.com/wk-tway  (original identity designer)
https://www.koreatimes.co.kr/business/companies/20260903/tway-air-unveils-fresh-look-ahead-of-rebrand
https://trafficnews.jp/post/717739  (HL8564 in October, comparison only)

HL8504 (A321-251NX), both sides after removal of its EXPO advertising:
https://www.flickr.com/photos/tekken90/54176394322/
https://www.flickr.com/photos/robertfrola/54251601138/
https://www.planespotters.net/airframe/airbus-a321neo-hl8504-air-busan/rz6d7m
No same-day photograph established for all four flights. Small
stencils, paint values, fairing edges and the hidden belly are estimates.
"""

# Extents are fractions of the shell in fleet.legends, not atlas pixels.
# The first two titles cross the windows. BX is wholly below their lower rim.
LEGENDS={
    'WE':(.121,.192,.311,.576),
    'TW':(.130,.091,.328,.940),
    'BX':(.143,.365,.310,.577),
}

# Placement cross-checks for the model UVs. The winglet UVs match the
# PR tip pair. WE cowl uses nose-to-tail UVs on both sides, like its fin.
REG={
    'WE':(.697,.134,.729,.205),
    'TW':(.728,.505,.770,.599),
    'BX':(.867,.652,.910,.753),
}
AFT={'WE':(.653,.463,.717,.519)}

# Primary, secondary, nacelle and tip colours in the fleet.COLORS order.
# BX nacelles are light grey/white. Their registration and maintenance
# lettering are separate from the dark blue and lime of the fin and tip.
COLORS={
    'WE':('134799','113C89','134799','123D88'),
    # Airframe paint measured visually, particularly the greener comma
    # compared with the olive version in the designer's print samples.
    'TW':('C92632','258D54','D8DDDE','C92632'),
    'BX':('192B68','ACC934','DADFE0','ABC92C'),
}
_WHITE='D9DEE0'
_OCEAN='23A9D5'


def _path(s,ink,project,start,*segments):
    """An (x,y) endpoint is a straight run; six values give a cubic."""
    x,y=start
    pts=[project(x,y)]
    for command in segments:
        if len(command)==2:
            x,y=command
            pts.append(project(x,y))
            continue
        ax,ay,bx,by,cx,cy=command
        for j in range(1,17):
            u=j/16
            v=1-u
            a=v*v*v
            b=3*v*v*u
            c=3*v*u*u
            d=u*u*u
            pts.append(project(a*x+b*ax+c*bx+d*cx,a*y+b*ay+c*by+d*cy))
        x,y=cx,cy
    s.poly(ink,*pts)


def _raw(x,y):
    return x,y


def _box(x,y,w,h,reverse=False):
    if reverse:
        return lambda u,v:(x+w*(1-u),y+h*v)
    return lambda u,v:(x+w*u,y+h*v)


def _parata_disk(s,cx,cy,rx,ry,*,reverse=False,reach=1.621):
    """White sky disc, two detached lower lobes and a tapered horizon.

    On the port fin the horizon extends aft, opposite the direction of the
    stationery mark. The right-hand fin gets its reflection from the UVs.
    """
    dx=-rx if reverse else rx
    def xy(u,v):
        return cx+dx*u,cy+ry*v
    _path(s,_WHITE,xy,(-.982,-.188),(-.889,-.650,-.499,-1.,0,-1.),
          (.500,-1.,.890,-.650,.983,-.188))
    _path(s,_WHITE,xy,(-.999,-.133),(-1.079,.477,-.571,1.018,-.002,1.),
          (.016,.999,.027,.995,.034,.986))
    _path(s,_WHITE,xy,(.997,-.105),(1.028,.449,.622,.941,.141,.994),
          (.124,.996,.115,.988,.088,.963),
          (-.05,.834,-.252,.508,-.169,.225),
          (-.101,.033,.124,-.036,.385,-.065),
          (.541,-.079,.848,-.093,.997,-.105))
    _path(s,_WHITE,xy,(.978,-.188),(reach,-.188),(reach,-.163),(.992,-.105))


def _parata_word(s,ink):
    """Flight titles on HL8714 omit both the roundel and the AIR suffix."""
    def xy(x,y):
        return 4.2+x*.483,10.4+y*2.79
    def letter_a(left):
        def at(x,y):
            return xy(left+x,y)
        _path(s,ink,at,(0,28),(11.7,0),(21.2,0),(32.9,28),(24.6,28),
              (22.4,21.95),(10.2,21.95),(7.95,28))
        _path(s,_WHITE,at,(12.2,16.1),(16.35,6.60),(20.09,16.1))
    for off in (0.,66.1):
        def at(x,y):
            return xy(off+x,y)
        _path(s,ink,at,(0,28),(0,0),(16.55,0),(23.38,0,26.3,3.75,26.3,9.05),
              (26.3,15.4,22.15,18.88,16.64,18.88),(7.15,18.88),(7.15,28))
        _path(s,_WHITE,at,(7.15,6.02),(15.9,6.02),(18.13,6.02,19.05,7.2,19.05,9.48),
              (19.05,11.57,17.78,12.8,15.86,12.8),(7.15,12.8))
        if off:
            _path(s,ink,at,(12.56,18.14),(18.65,15.89),
                  (24.64,16.26,25.38,23.42,27.73,28),(19.03,28),
                  (17.52,23.36,17.38,20.75,12.56,18.14))
    for left in (28.1,97.11,156.3):
        letter_a(left)
    _path(s,ink,xy,(129.1,0),(157.34,0),(157.34,6.63),(147.16,6.63),
          (147.16,28),(139.32,28),(139.32,6.63),(129.1,6.63))


def _tway(s,ink,green,x,y,w,h,*,initial=False,reverse=False,counter=_WHITE):
    """Rounded t and a comma with a hooked inner return, not a font apostrophe.
    The fin carries just the first two shapes. The paint's baseline and the
    descender of the y are distinct, as on the two pre-rebrand airframes.
    """
    transform=_box(x,y,w,h,reverse)
    def xy(u,v):
        return transform(u/(265 if initial else 975),v/(362 if initial else 447))
    # The asymmetric t foot and recessed top are part of the painted outline.
    _path(s,ink,xy,(25,32),(25,21,34,13,44,13),(96,13),(110,13,116,21,116,33),
          (116,96),(123,96),(137,96,145,107,145,118),(145,162),
          (145,176,137,185,124,185),(116,185),(116,261),
          (116,272,122,273,129,274),(138,275,144,283,144,297),
          (144,341),(144,357,134,362,120,362),
          (54,362,25,326,25,276),(25,185),(21,185),(9,185,0,175,0,162),
          (0,118),(0,104,10,96,21,96),(25,96))
    _path(s,green,xy,(209,0),(243,0,265,30,265,70),
          (265,118,236,157,200,180),(188,188,175,188,165,181),
          (160,177,161,174,167,167),(186,150,194,138,194,122),
          (194,113,191,109,181,102),(165,90,156,74,156,55),
          (156,24,176,0,209,0))
    if initial:
        return
    _path(s,ink,xy,(274,143),(274,111,279,96,298,96),(342,96),
          (364,96,367,128,369,174),(373,119,375,96,397,96),(441,96),
          (462,96,465,120,468,175),(471,130,473,96,495,96),
          (538,96),(556,96,560,114,560,142),
          (558,198,541,269,518,341),(513,354,506,359,493,359),
          (449,359),(429,359,425,327,417,270),
          (413,326,409,359,388,359),(343,359),
          (327,359,321,351,316,337),(294,264,277,184,274,143))
    _path(s,ink,xy,(574,161),(586,117,611,90,669,90),
          (734,90,768,130,768,206),(768,334),(768,351,761,359,748,359),
          (711,359),(698,359,694,355,688,343),
          (670,360,652,365,631,365),(592,365,565,337,565,290),
          (565,225,618,197,679,186),(679,173,676,167,667,167),
          (660,167,657,172,652,179),(647,186,640,187,629,187),
          (591,187),(576,187,570,179,574,161))
    _path(s,counter,xy,(680,248),(667,253,654,261,654,273),
          (654,284,665,288,680,278))
    _path(s,ink,xy,(777,127),(773,108,780,96,798,96),(841,96),
          (860,96,863,112,867,134),(882,217),(890,125),
          (891,104,895,96,911,96),(954,96),(971,96,978,105,974,127),
          (960,206,934,321,893,404),(876,438,861,447,830,447),
          (804,447),(790,447,785,440,785,424),(785,384),
          (785,367,791,362,809,362),(827,362,831,352,831,340),
          (830,318,790,171,777,127))


def _flag(s,x,y,w,h,reverse=False):
    """Taegeukgi in a 3:2 field. The flag is only ~10px wide on the fin."""
    xy=_box(x-w/2,y-h/2,w,h,reverse)
    _path(s,_WHITE,xy,(0,0),(1,0),(1,1),(0,1))
    # Points in units of flag height rotated along the flag diagonal.
    def at(u,v):
        return xy(.5+(.83205*u-.5547*v)/1.5,.5+.5547*u+.83205*v)
    def orb(ink,u,r):
        cx,cy=at(u,0)
        s.oval(ink,cx,cy,w*r/1.5,h*r)
    orb('154385',0,.25)
    _path(s,'C4223D',at,(-.25,0),(-.25,-.138,-.138,-.25,0,-.25),
          (.138,-.25,.25,-.138,.25,0))
    orb('C4223D',-.125,.125)
    orb('154385',.125,.125)
    for i,j,broken in ((-1,-1,()),(1,1,(0,1,2)),(1,-1,(0,2)),(-1,1,(1,))):
        def trigram(u,v):
            return xy(.5+i*(.83205*u-.5547*v)/1.5,.5+j*(.5547*u+.83205*v))
        for k in range(3):
            left=.375+.0625*k
            for top,bottom in (((-.125,-.011),(.011,.125)) if k in broken else ((-.125,.125),)):
                _path(s,'1E272F',trigram,(left,top),(left+.042,top),
                      (left+.042,bottom),(left,bottom))


def _busan_fin(s,ink,starboard):
    """Three tapering feather shapes continue the swallow on the fuselage."""
    p=_raw
    _path(s,_WHITE,p,(0,0),(100,0),(100,100),(0,100))
    _path(s,ink,p,(86.7,-1),(77,21,58.5,31.1,42.5,55.2),
          (26.6,79.2,24.8,92.1,2,98.3),(1,100),(14.3,100),
          (26.2,95,29.7,86.1,36,74.9),(50.5,49,66,40.7,81,29),
          (88,23.5,96.2,17.1,101,12.3),(101,-1))
    _path(s,_OCEAN,p,(99,29.1),(73,41.4,35.9,62.6,29.8,92.3),
          (46.6,70,65.8,63.8,96.2,55.6))
    _path(s,_OCEAN,p,(95,68.7),(66,65.3,45.2,76.8,34.9,92.6),
          (51.7,82,75,79.3,95,83.4))
    _flag(s,62.6,57.4,8.45,6.88,starboard)


def tail(code,colors,starboard,s):
    if code=='WE':
        s.poly(colors[0],(0,0),(100,0),(100,100),(0,100))
        _parata_disk(s,60.7,55.5,17.75,21.68,reach=2.08)
    elif code=='TW':
        # The UVs already reflect the fin. Reverse the single letter on
        # starboard so the apostrophe still follows it on the real aircraft.
        s.poly(colors[0],(0,0),(100,0),(100,100),(0,100))
        _tway(s,_WHITE,colors[1],63.5,27.2,24.8,43.2,initial=True,reverse=starboard)
    elif code=='BX':
        _busan_fin(s,colors[0],starboard)
    else:
        return False
    return True


def _busan_word(s,ink):
    """Thin AIR, bold BUSAN and the smaller domain share one baseline.

    Relative stem widths, letter advances and x-height follow HL8504 at
    Narita. In particular the R has an angled leg, the N has a broad diagonal,
    and the round letters in .com sit below the neighbouring capitals.
    """
    def xy(x,y):
        return 4+(x-2.45)*.673,9.4+y*5.76
    def shape(start,*pts):
        _path(s,ink,xy,start,*pts)
    def counter(start,*pts):
        _path(s,_WHITE,xy,start,*pts)
    shape((2.35,14),(6.86,0),(8.18,0),(12.75,14),(11.46,14),
          (10.13,9.72),(4.96,9.72),(3.58,14))
    counter((5.34,8.62),(7.48,1.57),(9.78,8.62))
    shape((14.52,0),(15.68,0),(15.68,14),(14.52,14))
    shape((18.92,14),(18.92,0),(22.95,0),(25.56,0,26.74,1.37,26.74,3.9),
          (26.74,6.17,25.48,7.37,23.86,7.67),(27.35,14),(25.93,14),
          (22.56,7.88),(20.07,7.88),(20.07,14))
    counter((20.07,1.12),(22.92,1.12),(24.79,1.12,25.54,2.1,25.54,3.88),
            (25.54,5.64,24.64,6.75,22.86,6.75),(20.07,6.75))
    shape((34,0),(39.79,0),(42.64,0,44.29,1.28,44.29,3.65),
          (44.29,5.06,43.64,6.05,42.45,6.64),
          (43.85,7.11,44.84,8.13,44.84,10.08),
          (44.84,12.63,43,14,40.18,14),(34,14))
    counter((36.95,2.47),(39.43,2.47),(40.66,2.47,41.29,2.94,41.29,3.98),
            (41.29,5.02,40.66,5.61,39.48,5.61),(36.95,5.61))
    counter((36.95,7.87),(39.88,7.87),(41.09,7.87,41.78,8.58,41.78,9.66),
            (41.78,10.85,41.09,11.51,39.88,11.51),(36.95,11.51))
    shape((47,0),(50.05,0),(50.05,8.75),(50.05,10.57,50.9,11.51,52.56,11.51),
          (54.2,11.51,55.05,10.54,55.05,8.75),(55.05,0),(58.03,0),
          (58.03,8.78),(58.03,12.3,56.18,14.21,52.56,14.21),
          (48.8,14.21,47,12.28,47,8.78))
    shape((60.18,9.57),(63.27,9.57),(63.48,11.13,64.57,11.8,66.33,11.8),
          (67.9,11.8,68.62,11.13,68.62,10.14),
          (68.62,9.31,67.97,8.96,66.81,8.62),(64.15,7.92),
          (61.82,7.29,60.73,6.04,60.73,3.93),(60.73,1.44,62.8,-.18,66,-.18),
          (69.22,-.18,71.31,1.54,71.43,4.29),(68.45,4.29),
          (68.33,2.97,67.54,2.31,65.96,2.31),(64.6,2.31,63.8,2.86,63.8,3.73),
          (63.8,4.46,64.27,4.81,65.5,5.13),(68.09,5.82),
          (70.58,6.5,71.77,7.76,71.77,9.93),
          (71.77,12.51,69.75,14.22,66.27,14.22),
          (62.68,14.22,60.32,12.62,60.18,9.57))
    shape((72.82,14),(77.9,0),(81,0),(86.05,14),(82.81,14),
          (81.83,11.08),(76.91,11.08),(75.91,14))
    counter((77.72,8.7),(79.39,3.58),(81.04,8.7))
    shape((88.16,14),(88.16,0),(91.17,0),(96.81,8.88),(96.81,0),
          (99.76,0),(99.76,14),(96.69,14),(91.04,5.09),(91.04,14))
    shape((103.04,11.41),(105.44,11.41),(105.44,14),(103.04,14))
    shape((114.59,8.16),(112.45,8.16),(112.21,7.34,111.83,6.91,110.87,6.91),
          (109.6,6.91,108.89,7.94,108.89,9.62),
          (108.89,11.3,109.6,12.26,110.87,12.26),
          (111.77,12.26,112.29,11.77,112.46,10.95),(114.63,10.95),
          (114.3,13.02,113.12,14.16,110.86,14.16),
          (108.25,14.16,106.67,12.31,106.67,9.62),
          (106.67,6.87,108.25,5,110.86,5),(113.16,5,114.42,6.23,114.59,8.16))
    for color,rx,ry in ((ink,4.33,4.63),(_WHITE,2.11,2.7)):
        s.oval(color,*xy(120.2,9.58),rx*.673,ry*5.76)
    shape((126.4,14),(126.4,5.18),(128.51,5.18),(128.51,6.17),
          (129.1,5.31,129.86,5,130.9,5),(132.11,5,132.84,5.46,133.27,6.27),
          (133.87,5.38,134.74,5,135.87,5),(137.97,5,138.94,6.22,138.94,8.21),
          (138.94,14),(136.68,14),(136.68,8.54),
          (136.68,7.27,136.23,6.89,135.31,6.89),
          (134.27,6.89,133.78,7.62,133.78,8.85),(133.78,14),
          (131.54,14),(131.54,8.54),(131.54,7.29,131.05,6.89,130.21,6.89),
          (129.22,6.89,128.65,7.65,128.65,8.89),(128.65,14))


def title(code,colors,s):
    if code=='WE':
        _parata_word(s,colors[0])
    elif code=='TW':
        _tway(s,colors[0],colors[1],3.4,5.4,91.8,90.2)
    elif code=='BX':
        _busan_word(s,colors[0])
    else:
        return False
    return True


def skin(code,colors,s):
    p=_raw
    if code=='WE':
        _path(s,colors[0],p,(70.3,100),(73.9,97,77.7,34.7,81.2,0),(100,0),(100,100))
        _flag(s,73.85,17.3,1.03,7.64)
    elif code=='TW':
        _path(s,colors[0],p,(36.2,0),(48.8,1.7,61.1,13.8,71.5,18.3),
              (82.7,23.2,91.2,27.5,100,40.2),(100,0))
        _flag(s,78.04,56.8,1.97,15.0)
    elif code=='BX':
        # The lime belly forks around the bird's white chest, clear of
        # the window belt. The two cyan feathers only occur on the fin.
        ink,lime,_,_=colors
        _path(s,lime,p,(28.8,100),(32.5,95.4,34.7,83.1,38.7,84.5),
              (54.2,89.9,70.6,107.2,79.6,58.4),
              (78.5,75.4,76.7,90.5,73.1,100))
        _path(s,lime,p,(81.2,100),(83.3,68.2,85.2,46,87,49.9),
              (90.4,57.2,94.8,95,97,100))
        _path(s,ink,p,(76.6,33.8),(77.2,23.7,78.2,21.9,79.6,20.7),
              (80.15,18.8,79.3,4.8,80.3,0),(83.3,0),
              (80.1,1.1,81.1,14.8,80.6,20.4),
              (81.6,20.2,82.4,22,83,24.7),
              (79.6,23.5,77.5,26,76.6,33.8))
        _path(s,ink,p,(78.2,100),(80.2,72,82.3,54,84.4,39.8),
              (83.8,34.8,82.6,31.4,81.1,28.4),
              (83.2,29.6,84.7,33.4,85.2,38.9),
              (83.6,60.2,81.1,81.9,80,100))
    else:
        return False
    return True


def wingtip(code,colors,starboard,s):
    """Both faces of the bent winglet, in a plane parallel to the fin."""
    if code=='BX':
        # HL8504: dark blue, cyan sliver and broad white gap below lime.
        _path(s,_WHITE,_raw,(0,0),(100,0),(100,100),(0,100))
        _path(s,colors[3],_raw,(0,0),(100,0),(100,18.6),
              (68,36.2,48.4,47.7,16,58.9),(0,61.3))
        _path(s,_OCEAN,_raw,(0,73.7),(25,66.9,50,53.3,72.1,38.5),
              (53.2,56.8,31.4,70.9,0,79.6))
        _path(s,colors[0],_raw,(0,81.4),(22,75.1,46.2,60.5,70.8,43),
              (49.2,68.9,20.8,94.1,0,100))
    elif code=='TW':
        # Keep the t’way lettering upright on both faces of the winglet.
        # At v=56 the 737's swept leading edge already consumes 32.2%
        # of the chart. Keep both the t and y clear of its navigation lamp.
        _tway(s,_WHITE,_WHITE,36.8,56,50.7,18.6,reverse=starboard,counter=colors[3])
    else:
        return False
    return True


def engine(code,colors,s,*,starboard=False):
    if code=='WE':
        _parata_disk(s,74,49,15.1,33.1,reverse=starboard)
    elif code=='TW':
        s.type('www.twayair.com',colors[0],(3,39,97,61),'sans')
    elif code=='BX':
        # Clean white LEAP-1A cowl. No large fin symbol or airline title.
        s.line('7C8A91',.9,(10,72),(14,72))
        s.line('7C8A91',.9,(10,75),(12.8,75))
        s.poly('A34237',(83.8,64.2),(85.1,64.2),(85.1,67),(83.8,67))
    else:
        return False
    return True
