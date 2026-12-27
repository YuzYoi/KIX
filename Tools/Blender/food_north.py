"""Public north return off the 2F canyon, as of 13 August 2026.

https://assets.kansai-airports.co.jp/8bac804b-t1newshops.pdf#page=3
https://www.kansai-airport.or.jp/t1renovation/assets/img/phase3.pdf#page=2
https://note.com/kankoku_mania/n/n2bbd6e32e2ea (2026 plan, front and aisle)
https://kaigai-note.com/kansai-airport-terminal1-map/ (dated tenant check)
A…H registered to terminal.DOORS give u = 674.9 + 3.285*x on the 1200px
whole-floor plan. Its perspective changes pitch along Y. Approximate fit at
the storefronts is u = 669 + 3.06*x. Side passage, furniture, soffit heights
and all depths are estimates from the grid and photographs, not a survey.
The public room starts at y=4. The north reveal meets arcade.end at
y=3.98, the only trim crossing that datum. The facing island, police
box and MH-3/4 lockers are farther toward the entrance doors. Locator plan
https://multiecube.com/location/1294 . No public route into staff rooms.
"""
from math import cos, pi, sin
import kit
from food_fit import (F2, FRONT, LEFT, RIGHT, INK, IRON, STEEL, GLASS,
                      OAK, MAPLE, WALNUT, CREAM, EDGE, WHITE, WARM, bar, rect,
                      post, rail, repeat, batch, graphic, housing, surface,
                      stop, dot, Front)

PLASTER = 'wall:DBD9D2'
SOFFIT = 'roof:EEEDE7'
SKIRT = 'metal:777974'
BLACK = 'metal:212021'
PORCELAIN = 'wall:F2F0E9'
DARK = 'wall:282629'
SILVER = 'metal:CFD0CA'
HEIGHT = 4.20
CROWN = 3.24
MOUTH = 11.80
TURN = 16.60
BACKWALL = 19.12


def _wall(a,b,c,d,m=PLASTER,h=HEIGHT,base=True):
    rect(a,b,c,d,0,h,m,caps=(False,False))
    if base:
        if c-a>d-b:
            a,b,c,d=a+.002,b-.012,c-.002,d+.012
        else:
            a,b,c,d=a-.012,b+.002,c+.012,d-.002
        rect(a,b,c,d,0,.104,SKIRT)
    stop(a,b,c,d)


def _room():
    # Adjacent F2 arcade walk and deck finish at 4.02 / 4.00. Leave the
    # existing structural header intact, including the last vertical return.
    batch('north.envelope',145)
    for a,b,c,d in ((-143.61,4,-72,TURN),(-130.64,TURN,-125.5,26.85),
                    (-125.5,TURN,-87.94,19.28)):
        surface(a,b,c,d,-.68,'roof:8E9397',True)
    for a,b,c,d in ((-137.74,4,-72,TURN),(-143.61,4.19,-137.74,12.50),
                    (-129.22,TURN,-125.50,26.7),(-125.50,TURN,-87.94,BACKWALL)):
        kit.walk(a,b,c,d,F2)
    # Stone and veneer are split at real thresholds, with a flush metal seam.
    batch('floor.stone.north',142)
    for a,b,c,d,colour in ((-143.61,4,-137.7,TURN,'DDDCD7'),
                            (-137.7,4,-72,MOUTH,'C9C6BF'),
                            (-137.7,MOUTH,-125.50,TURN,'C9C6BF'),
                            (-87.94,MOUTH,-72,TURN,'C9C6BF'),
                            (-130.64,TURN,-125.50,26.85,'CFCFC9'),
                            (-125.5,MOUTH,-87.94,MOUTH+.036,'736E66'),
                            (-125.5,MOUTH+.036,-92.16,19.28,'675849')):
        surface(a,b,c,d,0,'floor:'+colour)
    batch('floor.veneer.north',105)
    surface(-92.16,MOUTH+.036,-87.94,19.28,0,'floor:BD945E')
    batch('north.shell',145)
    # West and east returns stop just inside the open bays.
    # Butt up to the 73 mm end panel of arcade.end, behind its existing
    # block, and carry the reveal up to the underside of the 3F slab.
    rect(-143.8465,3.98,-143.61,4.164,0,5.92,PLASTER,caps=(False,False))
    _wall(-143.61,4,-143.45,TURN,base=False)
    _wall(-143.45,4,-137.7,4.19,base=False)
    _wall(-143.45,12.50,-137.70,TURN,base=False)
    _wall(-72.18,4,-72,TURN,base=False)
    _wall(-87.94,MOUTH,-72.18,TURN,base=False)
    _wall(-130.64,TURN,-129.14,21.34,h=2.8,base=False)
    _wall(-130.64,21.34,-130.48,25.12,h=2.8,base=False)
    _wall(-130.64,25.12,-129.14,26.70,h=2.8,base=False)
    _wall(-130.64,26.70,-125.50,26.85,h=2.8,base=False)
    _wall(-125.64,19.28,-125.5,26.70,h=2.8)
    _wall(-125.64,MOUTH,-125.50,19.28,base=False)
    _wall(-125.50,BACKWALL,-87.94,19.28,DARK,base=False)
    # The clinic access extends past the restaurant and drops below the
    # ceiling of the public route. All clerestories have a solid backing.
    rect(-143.45,4.456,-72.18,4.56,3.58,HEIGHT-3.58,PLASTER,caps=(True,False))
    rect(-137.70,TURN-.16,-129.14,TURN-.035,2.96,HEIGHT-2.96,PLASTER,caps=(False,False))
    rect(-129.14,TURN-.16,-125.64,TURN,2.8,HEIGHT-2.8,PLASTER)
    rect(-125.50,MOUTH,-87.94,MOUTH+.19,CROWN,HEIGHT-CROWN,PLASTER,caps=(False,False))
    rect(-137.70,12.63,-129.14,12.80,2.96,HEIGHT-2.96,PLASTER,caps=(False,False))
    rect(-129.14,12.63,-129.0,TURN-.16,2.96,HEIGHT-2.96,PLASTER)
    surface(-143.61,4,-72,MOUTH,HEIGHT,SOFFIT,True)
    surface(-143.61,MOUTH,-125.5,TURN,HEIGHT,SOFFIT,True)
    surface(-137.70,12.63,-129.14,TURN,2.96,SOFFIT,True)
    surface(-130.64,TURN,-125.50,26.70,2.8,SOFFIT,True)
    surface(-125.5,MOUTH,-87.94,BACKWALL,CROWN,'roof:292729',True)
    surface(-137.75,4.19,-137.68,12.50,3.10,SOFFIT,True)
    surface(-143.45,4.19,-137.75,12.50,3.10,SOFFIT,True)
    # Recessed vertical joints in the ash-gray return, with matching skirting.
    for y in (5.2,6.4,7.6,8.8):
        bar(-72.184,y,0,.008,.009,3.22,SKIRT)
    bar(-72.19,6.666,0,.024,5.306,.107,SKIRT)
    stop(-72.21,4,-72.18,9.32)
    # Longitudinal service pipes in the white soffit, seen end-on from
    # the Canyon. Thin silver hoops tie both sides to ceiling rails.
    def duct():
        kit.tube((0,4.56,F2+3.877),(0,MOUTH,F2+3.877),.216,'metal:9C9C96',16)
        for y in (5.10,7.80,10.50):
            kit.tube((0,y-.019,F2+3.877),(0,y+.019,F2+3.877),.224,SKIRT,16)
            post(0,y,4.08,.12,.011,STEEL,6)
    repeat('north.duct',[(-136.6+i*3.6,0) for i in range(14)],duct,67)
    batch('north.ceiling',79)
    for x in range(-135,-74,6):
        for y in (5.85,10.38):
            if x>-89 and y>9:continue
            bar(x,y,4.185,1.68,.244,.016,'696B69')
            for j in range(5):
                bar(x,y-.105+j*.052,4.177,1.67,.011,.016,STEEL)
    batch('lights.north.hall',86)
    for i in range(18):
        for y in (5.72,8.96):
            x=-134.8+i*3.6
            if x>-88.0 and y>7: continue
            dot(x,y,HEIGHT,.119,WHITE)
    for x in (-136.05,-133.3,-130.4):
        dot(x,14.18,2.96,.096)
    for y in (13.2,15.35,17.88,20.48,23.08,25.68):
        dot(-127.24,y,HEIGHT if y<16 else 2.8,.097,WHITE)


def _rails(x1,x2,y):
    for x in (x1,x2):
        post(x,y,0,.027,.163,STEEL,12)
        post(x,y,.027,.86,.024,STEEL)
        post(x,y,.887,.112,.039,IRON)
        stop(x-.167,y-.167,x+.167,y+.167)
    rect(x1,y-.009,x2,y+.009,.918,.055,INK)
    stop(x1,y-.014,x2,y+.014)


def _lawson():
    """https://www.kansai-airport.or.jp/shop/s093
    https://kens-osaka-taxi.com/kansai-airport-kix/convenience-stores-kansai-airport-arrival/
    The older photographs establish the blue line, timber ribs, glazed
    threshold and bank to its right. Fit out just the shallow public bay.
    """
    batch('north.lawson',112)
    f=Front(-137.70,8.34,RIGHT)
    f.bar(0,0,2.27,8.32,.23,1.93,PLASTER)
    f.bar(0,.152,2.73,8.27,.106,1.15,'wall:311E1D')
    for i in range(16):
        f.bar(0,.222,2.755+i*.069,8.25,.047,.037,'472924')
    f.bar(0,.267,2.963,8.23,.071,.096,'metal:1B359F')
    f.bar(0,.312,2.992,8.21,.026,.053,'light:1149EA')
    f.face(.1,.251,3.37,3.62,.577,'lit_nlawson')
    # Clear doorway is 1.93 m even with the sliding doors stacked.
    for l,r in ((-4.15,-3.42),(3.44,4.15)):
        f.bar((l+r)/2,0,0,r-l,.214,2.27,PLASTER,caps=(False,False))
        f.stop((l+r)/2,0,r-l,.217)
    for l,r in ((-3.42,-2.49),(-2.49,-1.10),(-1.10,.38),(2.32,3.44)):
        f.bar((l+r)/2,0,0,r-l,.014,2.268,GLASS)
        f.bar((l+r)/2,0,0,r-l-.03,.021,.79,'BED2CC')
        f.bar((l+r)/2,0,0,r-l-.012,.081,.091,STEEL)
        f.bar((l+r)/2,.018,.787,r-l,.01,.019,STEEL)
        f.stop((l+r)/2,.011,r-l,.15)
    for u in (-3.42,-2.49,-1.1,.38,2.32,3.44):
        f.bar(u,0,0,.042,.10,2.27,STEEL)
        f.stop(u,0,.05,.11)
    for u in (-.126,2.82):
        f.bar(u,-.072,0,.932,.012,2.25,GLASS)
        for z in (.014,2.10):
            f.bar(u,-.072,z,.961,.046,.101,SILVER)
        f.stop(u,-.072,.97,.06)
    f.bar(1.35,0,2.18,2.12,.18,.102,STEEL)
    f.bar(1.35,.094,2.19,.21,.05,.06,BLACK)
    f.bar(-1.78,.025,.305,1.341,.04,.746,PORCELAIN)
    f.face(-1.78,.048,.677,1.32,.726,'film_natm')
    f.face(2.95,.011,1.79,.56,.33,'film_npay')
    # Low merchandise gondola leaves a full path round both ends.
    batch('north.lawson.stock',46)
    for l,r,b,t,h in ((-143.45,-142.88,4.26,12.46,2.26),
                      (-141.05,-140.09,5.34,8.42,1.38),
                      (-141.66,-138.02,11.26,12.48,.91)):
        rect(l+.04,b+.04,r-.04,t-.04,0,.11,IRON)
        rect(l,b,r,t,.11,h-.11,PORCELAIN)
        stop(l,b,r,t)
    for x,y,w,h,sides in ((-142.88,8.36,8.15,2.26,(1,)),
                           (-140.09,6.88,3.08,1.38,(1,)),
                           (-141.05,6.88,3.08,1.38,(-1,))):
        for side in sides:
            face=Front(x,y,RIGHT if side==1 else LEFT)
            n=6 if h>2 else 4
            for i in range(n):
                u=w*((i+.5)/n-.5)
                face.face(u,.006,h/2+.027,w/n-.058,h-.195,'panel_nrack')
                face.bar(u-w/n/2+.012,.019,.114,.022,.048,h-.174,STEEL)
            face.bar(0,.043,h-.056,w-.006,.107,.055,STEEL)
            face.bar(0,.071,h-.068,w-.03,.027,.014,WHITE)
            for j in range(4):
                face.bar(0,.039,.13+j*(h-.174)/4,w-.006,.05,.009,CREAM)
            face.stop(0,.05,w+.032,.112)
    # Scan counter, bagging shelf and nested blue baskets at the jamb.
    bar(-139.84,11.81,.91,3.72,1.14,.055,CREAM)
    stop(-141.71,11.235,-137.97,12.50)
    for x in (-140.62,-139.27):
        _terminal(x,11.66,.965)
    bar(-138.34,11.006,0,.45,.425,.084,STEEL)
    for i in range(9):
        bar(-138.34,11.006,.084+.072*i,.39,.34,.070,'1A4F97')
        bar(-138.34,11.006,.146+.072*i,.412,.359,.014,'4B78B8')
    stop(-138.574,10.786,-138.10,11.235)
    batch('lights.north.lawson',55)
    for x in (-142.18,-140.53,-138.79):
        for y in (5.56,8.31,11.06):
            bar(x,y,3.074,.184,2.095,.026,WHITE,caps=(True,False))


def _terminal(x,y,z):
    bar(x,y,z,.324,.204,.039,IRON)
    bar(x,y+.048,z+.039,.064,.077,.175,BLACK)
    bar(x,y,z+.131,.351,.069,.222,'373A39')
    graphic(x,y-.036,z+.243,.324,.192,FRONT,'monitor_nregister')
    bar(x+.26,y-.039,z,.111,.16,.054,INK)
    bar(x+.26,y-.06,z+.054,.091,.076,.007,'778D93')


def _bank():
    """MUFG branch signage and ATM lobby. No foreign-exchange counter.
    https://www.kansai-airport.or.jp/spot/atm/7976
    https://map.bk.mufg.jp/b/bk_mufg/info/BA592533/
    """
    batch('north.mufg',72)
    _wall(-137.7,16.42,-129.14,TURN,h=2.96,base=False)
    _wall(-137.7,15.95,-136.14,16.42,h=2.96,base=False)
    _wall(-129.89,15.95,-129.14,16.42,h=2.96,base=False)
    rect(-136.14,15.95,-129.89,16.42,2.162,.798,PORCELAIN)
    graphic(-133.016,15.947,2.475,6.21,.541,FRONT,'lit_nmufg')
    rect(-136.14,16.38,-129.89,16.42,0,2.162,'wall:A49A86')
    for x in (-136.10,-135.14,-134.18,-133.22,-132.26):
        bar(x,16.18,0,.036,.055,2.162,STEEL)
    for x in (-135.62,-134.66,-133.70,-132.74):
        bar(x,16.18,0,.923,.015,2.162,GLASS)
        bar(x,16.164,.79,.923,.013,.327,'B7C0B8')
        bar(x,16.164,.953,.913,.018,.032,'AA1725')
    for x in (-135.24,-135.04):
        post(x,16.094,.814,.604,.018,STEEL)
        for z in (.85,1.373):
            bar(x,16.132,z,.032,.083,.033,STEEL)
    stop(-136.14,16.064,-132.245,16.42)
    for x in (-131.69,-130.47):
        bar(x,16.10,0,.961,.557,1.63,'D9D9D1')
        bar(x,15.722,.16,.954,.23,.78,'E6E5DE')
        bar(x,15.59,.865,.982,.141,.10,'9E9B96')
        bar(x,15.603,.965,.579,.141,.022,'313A40')
        bar(x,15.799,1.055,.54,.091,.396,IRON)
        graphic(x,15.751,1.252,.451,.309,FRONT,'touch_nmufg')
        bar(x,15.793,1.532,.94,.066,.084,'BA1626')
        for dx in (-.49,.49):
            bar(x+dx,15.921,.86,.026,.851,.84,'D7DCD9')
        stop(x-.512,15.49,x+.512,16.42)
    rect(-132.25,16.28,-129.89,16.38,0,2.162,'C5C6C2')
    stop(-132.26,16.275,-129.89,16.42)


def _clinic():
    """Visitor side of the closed doors only. The older wayfinding PDF
    corroborates the direction of approach. Its temporary PCR notices
    have been omitted. https://www.kansai-airport.or.jp/faq/751
    https://www.med.kindai.ac.jp/kanku/ (img/entrance.jpg)
    https://www.med.kindai.ac.jp/kanku/overseas_traveler_PCRinspection_ja202211.pdf#page=4
    """
    batch('north.clinic',73)
    # Side-facing plaque and hanging hand symbol are distinct from the
    # illuminated blue wayfinding totem on the far jamb.
    f=Front(-129.14,23.23,RIGHT)
    f.bar(-2.98,.018,1.081,1.926,.072,1.282,'D5D1C7')
    f.face(-2.98,.056,1.722,1.90,1.258,'print_nclinic')
    f.stop(-2.98,.027,1.93,.073)
    f.bar(-2.075,.049,.83,.126,.098,.224,BLACK)
    f.bar(-2.075,.103,1.018,.081,.01,.015,'light:4AAB78')
    f.stop(-2.075,.067,.142,.107)
    f.bar(-2.134,.095,2.375,.056,.19,.088,STEEL)
    housing(-128.69,21.096,2.413,.626,.626,FRONT,'way_nhand','way_nhand',.116)
    # Warm recessed reveals and a shallow opaque return behind the frosted
    # stripes let the visible vestibule end without inventing treatment rooms.
    for u in (-1.89,1.89):
        f.bar(u,-.69,0,.036,1.354,2.8,PLASTER,caps=(False,False))
    f.bar(0,-.62,2.32,3.78,1.398,.48,PLASTER)
    f.bar(0,.029,2.238,3.79,.11,.104,STEEL)
    for u in (-1.87,-.937,0,.937,1.87):
        f.bar(u,.016,0,.041,.083,2.27,STEEL)
    for i in range(4):
        u=(i-1.5)*.937
        f.bar(u,.012,.038,.894,.014,2.194,GLASS)
        f.bar(u,.022,.945,.888,.009,.953,'E9EBDE')
        f.bar(u,.012,0,.894,.067,.038,SILVER)
        f.bar(u,.028,.941,.881,.01,.017,'C4CEC0')
        if i in (1,2):
            for j,col in enumerate(('2A92B5','E8B032','2CA899')):
                f.bar(u+(j-1)*.062,.031,1.043,.058,.01,.053,col)
    for u in (-.092,.092):
        f.bar(u,.0625,.938,.035,.059,.507,STEEL)
    f.stop(0,-.199,3.85,.607)
    f.bar(0,-1.315,.049,3.74,.047,2.217,'F1E2BF')
    f.bar(0,-.694,2.298,3.26,.189,.022,WARM)
    f.bar(0,-1.042,0,3.735,.50,.812,'D4B179')
    f.bar(0,-1.034,.812,3.733,.534,.045,CREAM)
    # Freestanding rolling blue box, twin feet and discreet castors.
    x,y=-128.716,25.482
    for dx in (-.243,.243):
        for dy in (-.181,.181):
            post(x+dx,y+dy,0,.048,.03,BLACK)
        bar(x+dx,y,.047,.038,.482,.04,STEEL)
        post(x+dx,y,.083,.127,.011,STEEL)
    housing(x,y,1.037,.566,1.693,FRONT,'way_nclinic',depth=.133)
    stop(x-.292,y-.252,x+.292,y+.252)
    # Recessed terminal fire cabinet and skirting at the corridor end.
    bar(-126.18,26.674,.35,.575,.063,.818,'B0B4B3')
    bar(-126.18,26.639,.365,.537,.021,.788,'DDDDD7')
    post(-126.17,26.598,.44,.456,.085,'B42C2D',10)
    bar(-126.145,26.586,.895,.179,.04,.05,BLACK)
    bar(-126.17,26.632,1.01,.372,.033,.098,'A41B29')
    stop(-126.495,26.50,-125.875,26.70)
    for y in (17.62,18.87,20.12,25.67):
        bar(-129.132,y,0,.016,1.248,.089,SKIRT)
    stop(-129.14,TURN,-129.117,21.34)
    stop(-129.14,25.12,-129.117,26.70)
    # Narrow blade visible along the arcade from the McDonald's fascia.
    housing(-127.384,16.307,2.535,2.964,.44,FRONT,'way_nbranch',depth=.12)
    for x in (-128.555,-126.213):
        bar(x,16.384,2.641,.067,.125,.102,STEEL)
        post(x,16.307,2.755,HEIGHT-2.755,.012,SILVER)
    kit.spot('foodClinic','2F · 关西机场诊所',-126.236,20.537,F2,-69,-3)


def _information():
    """Card desk next to the north information counter during the target
    period. The later service change is outside this reconstruction.
    https://www.kansai-airport.or.jp/faq/526
    https://www.kansai-airport.or.jp/kc/files/doc/kix_itm_mnt230228.pdf#page=1
    https://prtimes.jp/main/html/rd/p/000000414.000045236.html
    https://www.japaholic.com/tw/article/detail/938179
    https://ameblo.jp/www-sujeong/entry-12870750706.html
    """
    batch('north.info',103)
    for a,c in ((-87.94,-85.32),(-74.41,-72.18)):
        _wall(a,9.32,c,MOUTH,h=HEIGHT,base=False)
    rect(-85.32,9.32,-74.41,MOUTH,2.596,HEIGHT-2.596,PLASTER)
    rect(-85.32,9.276,-74.41,9.32,2.597,.86,PORCELAIN)
    graphic(-79.865,9.273,3.028,8.505,.813,FRONT,'panel_ninfo')
    # Projecting round two-sided illuminated information marker.
    bar(-74.37,9.136,2.66,.069,.413,.668,IRON)
    kit.tube((-74.438,8.779,F2+3.022),(-74.302,8.779,F2+3.022),.409,BLACK,24)
    for dx,n in ((-.071,LEFT),(.071,RIGHT)):
        graphic(-74.37+dx,8.779,3.022,.80,.8,n,'way_ninfo')
    # T1 OC door, blue card counter and walnut backdrop at right.
    rect(-85.32,11.35,-83.68,MOUTH,0,2.596,PORCELAIN)
    rect(-85.142,11.312,-83.859,11.35,0,2.136,SKIRT)
    rect(-85.091,11.28,-83.91,11.312,0,2.091,'B8B7B1')
    graphic(-84.506,11.346,2.344,1.18,.301,FRONT,'panel_noc')
    rect(-84.155,11.206,-83.985,11.28,.927,.044,STEEL)
    stop(-85.32,11.20,-83.68,MOUTH)
    rect(-83.68,11.674,-80.42,MOUTH,0,2.596,'wall:699BB7')
    rect(-80.42,11.674,-74.41,MOUTH,0,2.596,'wall:423034')
    graphic(-82.06,11.669,1.938,3.22,1.244,FRONT,'panel_ncard')
    graphic(-76.627,11.669,2.11,2.07,.806,FRONT,'panel_nhelp')
    bar(-79.12,11.64,1.98,1.15,.07,.116,IRON)
    housing(-79.12,11.567,2.038,1.762,.993,FRONT,'lcd_nguide')
    # Shared low writing desk and taller information position.
    for a,b,z in ((-85.32,-80.42,.745),(-80.42,-76.72,.894)):
        rect(a+.064,9.703,b-.063,10.489,0,.083,BLACK)
        rect(a+.024,9.646,b-.024,10.534,.083,z-.083,'302C2D')
        rect(a,9.507,b,10.589,z,.055,PORCELAIN)
        for x in (a+.74,(a+b)/2,b-.74):
            _terminal(x,10.224,z+.055)
            bar(x,9.831,z+.058,.65,.021,.66,GLASS)
            for dx in (-.239,.239):
                bar(x+dx,9.83,z+.055,.041,.162,.063,STEEL)
        for i in range(1,4):
            bar(a+(b-a)*i/4,9.636,.102,.012,.021,z-.121,'514E51')
    # The side opening leads to a staff desk. Physical end panels close it.
    rect(-77.041,10.31,-74.41,10.478,0,.964,'392E30')
    stop(-85.32,9.491,-76.72,MOUTH)
    stop(-77.042,10.30,-74.41,MOUTH)
    for x in (-83.75,-82.51,-81.29):
        for dx in (-.228,.228):
            for dy in (-.203,.203):
                post(x+dx,9.284+dy,0,.441,.015,STEEL,6)
        bar(x,9.285,.441,.529,.481,.051,'444849')
        bar(x,9.041,.479,.512,.049,.378,'363C3E')
        stop(x-.27,9.01,x+.27,9.5)
    # Tilted, free-standing directory with an open base and blue inlay.
    x=-75.60
    for dx in (-.944,.944):
        bar(x+dx,9.562,0,.157,.826,.092,STEEL)
        bar(x+dx,9.562,.092,.158,.826,.794,CREAM)
        bar(x+dx,9.143,.096,.096,.025,.815,'70BDC5')
    bar(x,9.561,.79,2.035,.826,.142,CREAM)
    bar(x,9.144,.806,1.944,.021,.081,'70BDC5')
    for dx in (-.941,.941,0):
        rail((x+dx,9.211,.89),(x+dx,9.923,1.68),
             .158 if dx else 1.728,.168,PORCELAIN)
    def plane(w,d,t,m,uv=False):
        v=[]
        for u,q in ((-w,-d),(w,-d),(w,d),(-w,d)):
            v.append((x+u*.5,9.567+.335*q-.743*t,F2+1.285+.372*q+.67*t))
        if uv:kit.cur.uv[len(kit.cur.f)]=[(0,0),(1,0),(1,1),(0,1)]
        kit.quad(*v,m)
    plane(1.682,.933,.087,INK)
    plane(1.613,.884,.094,'sign:food_touch_ndirectory',True)
    stop(-76.65,9.102,-74.562,10.32)
    _rails(-84.336,-81.201,8.114)
    bar(-80.397,9.501,0,.044,.912,1.674,PORCELAIN)
    stop(-80.424,9.035,-80.36,9.966)
    # Do not extend tactile wayfinding out into the Canyon blindly.
    for a,b,c,d in ((-78.735,4,-78.425,8.674),(-79.2,8.674,-77.96,9.296)):
        rect(a,b,c,d,0,.004,'E9C05E')
    for x in range(4):
        bar(-78.691+.074*x,6.337,.004,.03,4.659,.004,'F6D375')
    for i in range(16):
        for j in range(8):
            bar(-79.162+.077*i,8.715+.077*j,.004,.024,.024,.005,'FFE397')
    batch('lights.north.information',57)
    for x in (-84.39,-82.36,-80.33,-78.30,-76.27,-75.1):
        dot(x,9.786,2.596,.071,WHITE)
        dot(x,11.023,2.596,.067,WHITE)


def _dining():
    """https://www.kansai-airport.or.jp/dine/d037 (about 120 seats)
    https://map.mcdonalds.co.jp/map/27751 (125)
    Estimated seating plan preserves the published capacity, not an exact
    seating chart. Black upholstered bays, olive stools, ash ledges and
    three-wire disk pendants follow the 2026 view toward LAWSON.
    """
    # Each four-top has two places on the upholstered perimeter banquette
    # and two individual chairs on the aisle side. Five 589 mm gaps lead
    # from the transverse route into each row, including its two end tables.
    leather='383436'
    def banquette():
        bar(0,0,0,9.277,.435,.11,BLACK)
        bar(0,0,.11,9.415,.484,.284,'B79569')
        for i in range(6):
            x=(i-2.5)*1.585
            bar(x,0,.394,1.478,.498,.073,'A89648')
            bar(x,0,.466,.008,.481,.003,'8F7A36')
    def back():
        for i in range(6):
            x=(i-2.5)*1.585
            bar(x,0,.348,1.480,.129,.667,leather)
            bar(x,0,1.015,1.482,.124,.014,'514A49')
    def pair():
        bar(0,0,0,.585,.356,.026,IRON)
        for dx in (-.197,.197):
            post(dx,0,.026,.66,.037,BLACK,8)
        bar(0,0,.686,.993,.629,.025,EDGE)
        bar(0,0,.711,.996,.633,.019,MAPLE)
    def chair():
        for dx in (-.168,.168):
            for dy in (-.163,.163):
                bar(dx,dy,0,.032,.034,.404,IRON)
        bar(0,0,.402,.421,.405,.026,WALNUT)
        bar(0,0,.428,.426,.409,.046,leather)
    def backrest():
        for dx in (-.168,.168):
            bar(dx,0,.4,.034,.035,.296,'9C7045')
        bar(0,0,.639,.425,.043,.152,leather)
    pairs,benches,backs,chairs,rests=[],[],[],[],[]
    for a in (-125.371,-101.693):
        for y,s in ((12.933,-1),(18.027,1)):
            benches.append((a+4.754,y+s*.755))
            backs.append((a+4.754,y+s*.955))
            l,r=sorted((y+s*.495,y+s*1.029))
            stop(a+.044,l,a+9.466,r)
            for i in range(6):
                x=a+.792+i*1.585
                pairs.append((x,y))
                for dx in (-.251,.251):
                    chairs.append((x+dx,y-s*.597))
                    rests.append((x+dx,y-s*.777))
                l,r=sorted((y+s*.323,y-s*.811))
                stop(x-.505,l,x+.505,r)
    repeat('north.booth',pairs,pair,49)
    repeat('north.banquette',benches,banquette,49)
    repeat('north.banquette.back',backs,back,49)
    repeat('north.chair',chairs,chair,41)
    repeat('north.chair.back',rests,backrest,41)
    # Three short communal tables, two round ottomans and two continuous
    # bench places at each. Dark rear cushions with mustard seat piping.
    def ottomans():
        bar(0,.725,0,1.312,.541,.402,'28262A')
        bar(0,.715,.402,1.315,.53,.054,'A58F43')
        bar(0,.933,.451,1.314,.103,.549,leather)
        post(0,.029,0,.025,.234,BLACK,10)
        post(0,.029,.025,.666,.041,BLACK,8)
        bar(0,.029,.691,1.191,.664,.036,MAPLE)
        for x in (-.282,.282):
            post(x,-.622,0,.072,.182,BLACK,10)
            post(x,-.622,.072,.338,.227,leather,14)
            post(x,-.622,.410,.055,.233,'A79337',14)
    repeat('north.ottoman',[(-115.111+1.359*i,12.83) for i in range(3)],ottomans,46)
    stop(-115.773,11.964,-111.721,13.825)
    batch('north.bar',56)
    # Eight at the communal table, nine on the long rear outlet ledge.
    for l,r,y,depth in ((-111.54,-108.23,12.823,.814),(-114.18,-108.23,18.785,.585)):
        rect(l,y-depth/2,r,y+depth/2,.971,.054,MAPLE)
        for x in (l+.046,r-.046):
            bar(x,y,.067,.066,depth-.053,.905,OAK)
            for dy in (-1,1):
                bar(x,y+dy*(depth/2-.052),0,.058,.047,.068,IRON)
        for x in (l+.864,r-.864):
            post(x,y,0,.971,.041,IRON)
            post(x,y,0,.015,.133,IRON,10)
        if y>18:
            for i in range(9):
                x=l+.323+i*.66
                bar(x,y+.29,1.071,.17,.021,.085,'F9F8F2')
                for dx in (-.038,.038):
                    bar(x+dx,y+.278,1.089,.028,.007,.039,IRON)
    def stool():
        post(0,0,0,.022,.177,IRON)
        post(0,0,.022,.648,.034,IRON)
        post(0,0,.22,.019,.147,IRON,10)
        post(0,0,.664,.047,.218,'875734',12)
        post(0,0,.71,.044,.217,leather,12)
    barstools=[(-111.105+.818*i,12.823+s*.628) for s in (-1,1) for i in range(4)]
    barstools += [(-113.857+.66*i,18.188) for i in range(9)]
    assert 4*len(pairs)+12+len(barstools)==125
    repeat('north.stool',barstools,stool,42)
    stop(-111.55,11.966,-108.219,13.68)
    stop(-114.192,17.958,-108.218,19.12)
    # Over-table suspended luminaires, three attachment points on a disk.
    def pendant():
        for i in range(3):
            x,y=.486*cos(i*2*pi/3),.486*sin(i*2*pi/3)
            post(x,y,2.269,.971,.007,STEEL,6)
        post(0,0,2.177,.094,.622,BLACK,24)
        post(0,0,2.163,.014,.59,'light:FFEAC3',24,caps=(True,False))
        post(0,0,2.16,.006,.517,'roof:3A3734',24,caps=(True,False))
    repeat('north.pendant',[(x,12.83) for x in (-116.57,-114.68,-112.79)],pendant,62)


def _fascia():
    """https://jayandmegstory.com/osaka-kix-terminal1-restaurants/
    Ribbed timber wraps the McCafé corner. Raised lettering, track lamps,
    diagonal braces, a perforated finish and a contrasting black fascia.
    """
    batch('north.fascia',118)
    rect(-125.46,11.532,-87.954,12.101,2.541,.654,'wall:17171A')
    for x in (-122.24,-105.635,-93.478):
        graphic(x,11.526,2.861,3.288,.455,FRONT,'lit_nmc')
    for x in (-114.19,-98.94):
        graphic(x,11.527,2.863,.503,.51,FRONT,'lit_narch')
    rect(-88.416,9.381,-87.955,11.532,2.541,.654,'wall:17171A')
    graphic(-90.19,11.487,2.868,1.834,.541,FRONT,'lit_ncafe')
    graphic(-88.186,9.376,2.868,.418,.418,FRONT,'lit_narch')
    # Open corner column behind the small café lettering.
    _wall(-88.241,9.426,-87.94,12.09,DARK,h=2.541,base=False)
    rect(-88.243,9.38,-87.94,11.8,3.195,HEIGHT-3.195,PLASTER)
    for j in range(9):
        z=2.564+j*.071
        rect(-91.644-.056*(j%3),11.493,-88.741,11.532,z,.049,'864728')
        rect(-88.441,9.387,-88.414,11.528,z,.049,'6D3C25')
    batch('north.suspension',69)
    for i in range(23):
        x=-124.79+1.647*i
        post(x,11.659,3.195,1.005,.019,SILVER,8)
        rail((x,11.659,3.212),(x+.436,11.659,4.2),.019,.021,STEEL)
        if not i%3:
            rail((x,11.659,3.212),(x-.436,11.659,4.2),.018,.021,STEEL)
    for y in (12.537,15.843,18.768):
        bar(-106.723,y,3.141,37.404,.049,.099,BLACK,caps=(True,False))
    for i in range(24):
        x=-124.56+1.556*i
        dot(x,11.792,2.541,.04,WARM)
        for y in (12.537,15.843,18.768):
            post(x,y,3.014,.13,.042,IRON)
            post(x,y,3.005,.01,.034,WARM,8,caps=(True,False))
    batch('lights.north.dining',74)
    for i in range(14):
        x=-124.11+2.648*i
        for y in (13.9,17.108):
            dot(x,y,CROWN,.073,WARM)
    # The entrance floor remains flush with the polished public walk.
    kit.spot('foodNorth','2F · 北侧餐饮区',-105.27,6.26,F2,-5,-4)


def _orders():
    # Low timber collection counter, order monitors and cup racks.
    batch('north.order',68)
    rect(-108.206,16.973,-101.7,BACKWALL,0,.111,BLACK)
    rect(-108.206,16.862,-101.7,17.812,.111,.915,'wall:BB855A')
    rect(-108.206,16.787,-101.7,17.832,1.026,.064,PORCELAIN)
    rect(-105.712,16.841,-104.17,16.862,.115,.86,'383539')
    rect(-103.5,16.872,-101.7,17.684,1.09,2.15,OAK)
    stop(-108.218,16.77,-101.697,19.12)
    for i in range(2):
        x=-107.491+1.07*i
        _terminal(x,17.253,1.09)
        housing(x,17.863,2.188,.883,.507,FRONT,'lcd_ncollect')
    for i in range(2):
        housing(-105.244+1.139*i,17.863,2.313,1.127,.634,
                FRONT,('lcd_nburgers','lcd_ndrinks')[i])
    bar(-105.887,17.918,2.108,3.934,.026,.17,IRON)
    rect(-108.15,17.929,-103.55,18.121,2.025,1.215,'252429')
    rect(-108.143,18.475,-103.55,19.09,0,.945,STEEL)
    for i in range(7):
        x=-107.798+.650*i
        bar(x,18.782,.945,.606,.591,.733,'64696C' if i%3 else '30353A')
        bar(x,18.484,1.066,.534,.02,.431,BLACK)
        bar(x,18.47,1.558,.436,.036,.045,STEEL)
        for dx in (-.135,0,.135):
            post(x+dx,18.429,.945,.134,.052,CREAM)
            post(x+dx,18.429,1.075,.019,.059,'D8C7B9')
    # Warm wood field with relief, patterned arches and lime stucco section.
    for a,c,col in ((-125.5,-120.49,'C29868'),(-120.49,-115.85,'F3DDB0'),
                    (-115.85,-108.22,'ACAC79'),(-101.7,-92.109,'CFA46F')):
        rect(a,19.076,c,19.12,0,CROWN,'wall:'+col)
        if col=='C29868':
            for i in range(44):
                bar(a+.052+.114*i,19.071,0,.018,.014,CROWN-.01,'8A6341')
        if col in ('F3DDB0','CFA46F'):
            for x in ((a+c)/2,) if c-a<6 else (a+2.40,c-2.40):
                graphic(x,19.071,2.137,min(c-a-.02,4.786),2.177,FRONT,'panel_nmural')
    # Low leaf door between the two rear seating runs.
    bar(-114.962,19.016,0,1.144,.14,2.368,INK)
    bar(-114.962,18.935,0,1.028,.033,2.249,OAK)
    bar(-114.554,18.881,1.016,.184,.083,.028,IRON)
    stop(-115.561,18.824,-114.379,19.12)
    stop(-125.50,19.052,-108.208,19.12)
    stop(-101.708,19.052,-92.106,19.12)
    _rails(-108.013,-106.773,12.223)
    # Three double-sided kiosks. Keep both sides accessible between banks.
    def kiosk():
        bar(0,0,0,.535,.557,.022,BLACK)
        bar(0,0,.022,.109,.126,3.218,IRON)
        for side in (1,-1):
            f=Front(0,0,RIGHT if side==1 else LEFT)
            f.bar(0,.126,.739,.45,.145,1.204,PORCELAIN)
            f.bar(0,.21,1.069,.387,.035,.831,'19191A')
            f.face(0,.229,1.483,.349,.755,'touch_norder')
            f.bar(-.103,.219,.842,.134,.085,.166,BLACK)
            f.bar(.066,.214,.882,.132,.044,.05,INK)
            f.bar(.069,.219,.824,.026,.041,.012,'light:73B97A')
    coords=[(-102.617,y) for y in (12.321,13.943,15.565)]
    for x,y in coords:
        stop(x-.274,y-.286,x+.274,y+.286)
    repeat('north.order.kiosk',coords,kiosk,51)


def _coffee():
    batch('north.cafe',76)
    # Black masonry piers behind the service opening and timber blades
    # on its short return frame two backlit drink boards.
    _wall(-92.109,15.742,-87.94,BACKWALL,DARK,h=CROWN,base=False)
    for x in (-91.942,-88.407):
        _wall(x-.14,12.996,x+.14,15.742,DARK,h=CROWN,base=False)
        for i in range(39):
            bar(x,12.993,.035+.081*i,.276,.011,.007,'81817A')
        stop(x-.146,12.979,x+.146,13.002)
    rect(-92.117,11.923,-88.233,12.75,0,.099,BLACK)
    rect(-92.117,11.848,-88.233,12.832,.099,.932,'292828')
    rect(-92.163,11.789,-88.233,12.891,1.031,.061,CREAM)
    graphic(-90.177,11.845,.556,3.851,.898,FRONT,'panel_ncoffee')
    stop(-92.172,11.779,-88.229,12.90)
    # Counter end gates and under-counter equipment keep service space private.
    rect(-92.102,12.823,-91.817,15.745,0,1.00,DARK)
    rect(-88.544,12.823,-87.94,15.718,0,1.016,DARK)
    stop(-92.11,12.82,-87.94,15.76)
    bar(-90.182,14.102,2.055,3.384,.117,1.185,BLACK)
    bar(-90.182,14.033,2.512,2.784,.025,.114,IRON)
    for i in range(2):
        housing(-90.973+i*1.574,13.979,2.568,1.559,.878,FRONT,'lcd_ndrinks' if not i else 'lcd_ncafe')
    _terminal(-89.267,12.087,1.092)
    # Espresso machine, cup dispensers, pastry showcase and two glazed shelves.
    bar(-91.514,12.377,1.092,.97,.582,.527,STEEL)
    bar(-91.514,12.066,1.503,.991,.053,.055,BLACK)
    bar(-91.514,12.064,1.122,.98,.054,.041,IRON)
    for j in range(5):
        x=-91.862+j*.171
        post(x,12.384,1.619,.11,.056,CREAM)
        post(x,12.384,1.725,.011,.061,'EFE9DF')
    for x in (-90.89,-90.749):
        post(x,12.379,1.092,.433,.063,'AD966F')
        post(x,12.379,1.52,.046,.071,'2C2521')
    bar(-90.203,12.179,1.111,.832,.532,.331,GLASS)
    for z in (1.092,1.267,1.442):
        bar(-90.203,12.179,z,.844,.54,.019,STEEL)
        if z>1.4:continue
        for i in range(4):
            post(-90.495+i*.193,12.098,z+.019,.059,.067,'D89F59' if i%2 else '71452E',10)
    rect(-91.8,15.056,-88.55,15.74,0,1.089,SKIRT)
    for x in (-91.442,-90.617,-89.794,-88.971):
        bar(x,15.383,1.089,.745,.602,.769,STEEL)
        bar(x,15.036,1.338,.647,.093,.381,BLACK)


def build():
    _room()
    _lawson()
    _bank()
    _clinic()
    _information()
    _fascia()
    _dining()
    _orders()
    _coffee()
