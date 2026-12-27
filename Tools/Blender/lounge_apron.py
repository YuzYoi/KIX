"""North Side window bays. +Y faces the apron through the arrival corridor.

https://www.kawashimaselkon.co.jp/case/other-floor-materials/1501/
The manufacturer shows the graduated woven shades and the ash communal
table. There is an ivory hard-floor dining section before the printed tile.
https://www.nomurakougei.co.jp/en/achievements/page/kansai-international-airport-kix-lounge-kansai/
https://rtwtabizuki.com/airportlounge/33167/
https://quirrow.wordpress.com/2026/12/19/kix-lounge-kansai/
See the reverse side of the pierced screens, blue settees with reading ledges,
round ottoman at the column, the upright seals and paired shades. Number of
repeated furniture bays and exact colour transition are fitted to the grid.
"""
from math import pi,cos,sin
import kit
from kit import batch, quad, block, tube, beam
from retail import slab, turned
from lounge_parts import (Z, WHITE, STONE, PLASTER, GILT, BRONZE, STEEL, COVE,
                          BLACK, part, panel, plate, lamp, cyl, flat, barrier,
                          disk_block, arc_box, instance)
from lounge_furniture import (ASH, BEECH, OAK, TEAK, MARBLE, IVORY, PEACH, CORAL,
                              MUSTARD, BLUE, OCEAN, NAVY, LAKE, OLIVE, MOSS, MINT,
                              TAUPE, BISCUIT, GOLD, chair, square_table,
                              round_table, sofa, at, footprint, strip, pillow)
from lounge_reception import gate_board
ANGLE=pi/2
WASH='paper:FFE3A5'
CLOUD='wall:E5E1D7'
LINEN='CABDB0'
WALNUT='6D4936'
HEM='metal:C7B282'
UPHOLSTERY='103C68'


def _shade():
    # One light-transmitting textile surface per opening. Slight curvature
    # at the lower hem and a narrow returning fold hide the bottom weight.
    # Do not close the travel corridor with another solid window.
    stops=((.947,-.101),(.984,-.111),(1.066,-.048),(1.235,-.021),(1.471,-.010),
           (1.877,-.007),(2.277,-.003),(2.522,-.002),(2.693,.0))
    shades=('697D92','99B0C6','B6C7D0','BFCAD2','C8CECE','D9D0BE','DBAF8F','CEA087')
    def corner(k,j):
        u=k/8-.5
        z,d=stops[j]
        return 2.362*u,d+.009*sin(18*pi*u),Z+z-.037*cos(pi*u)*(1-j/8)**2
    for j,c in enumerate(shades):
        for k in range(8):
            quad(corner(k,j),corner(k+1,j),corner(k+1,j+1),corner(k,j+1),'glass:'+c)
    for k in range(8):
        beam(corner(k,0),corner(k+1,0),.019,.018,'metal:64788D')
    for k in (-1,1):
        part(k*1.184,-.011,.998,.007,.017,1.669,'B6957C',top=False)
    # Soft warm change near the head. The small series of ribs is behind
    # the face of the valance, as seen at grazing angles from the tables.
    part(0,-.238,2.647,2.398,.348,.307,CLOUD,top=False)
    part(0,-.423,2.657,2.398,.026,.027,WASH)
    part(0,-.371,2.954,2.398,.039,.168,'metal:927752',top=False)
    for j in range(30):
        part((j-14.5)*.08,-.407,2.954,.025,.053,.17,HEM,top=False)


def _windows():
    batch('lounge.north.blinds',106)
    for j in range(20):
        x=-39.3+2.4*j
        instance('north.roman',x,94.346,0,_shade,73)
        for t in (-1,1):
            part(x+t*1.19,94.376,.948,.019,.153,1.747,BRONZE)
        if j%2==0:
            part(x,93.49,3.1,1.891,.037,.024,'5D5448',top=False)
            part(x,93.555,3.101,1.891,.023,.024,'706453',top=False)
        lamp(x,93.18,3.12,.047)
    # The window base belongs to ingress. Tuck the ledge just below
    # the termination of each Roman shade.
    panel(-40.60,94.252,7.98,94.46,STONE,h=.886)
    part(-16.31,94.298,.886,48.58,.317,.033,HEM)
    block(-40.60,94.138,7.98,94.46,Z)
    for x in (-40.565,-28.50,-14.10,.30,7.73):
        w=.07 if x<-40.5 else .48 if x>7 else .629
        part(x,94.095,0,w,.694,3.12,STONE,top=False)
        part(x,94.091,0,w+.006,.703,.071,BRONZE)
        if w>.4:
            part(x,93.72,1.874,.123,.095,.354,BRONZE)
            for h in (1.858,2.227):
                part(x,93.699,h,.117,.114,.017,WASH)
        barrier(x,94.091,w+.006,.706)


def _butterfly(x,y):
    # The bar wraps a tapered white column, with a lower rounded return
    # towards the end of the counter. Tapered cups follow the photo.
    turned(x,y,Z,((.292,0),(.321,1.03),(.481,3.076),(.483,3.13)),CLOUD,22,False)
    cyl(x,y,3.081,.592,.043,'wall:D7D1C5',24,top=False)
    cyl(x,y,1.032,.338,.025,STEEL,22,bottom=False)
    disk_block(x,y,.406)


def _dining():
    batch('lounge.north.windowtables',64)
    for i in range(10):
        x=-39.717+1.003*i
        square_table(x,92.840,0,.623,.663,.722,'F3EADA')
        for s in (-1,1):
            chair(x,92.840+s*.675,-s*ANGLE,LINEN,'timber')
    # Double-width raised central board and paired lower ledges at the end.
    for s in (-1,1):
        u=-35.925+s*2.377
        _butterfly(u,87.412)
        part(u,87.412,0,.655,1.011,.997,'metal:AA8A5B',top=False)
    slab(-35.925,87.412,Z+.963,6.883,1.412,.079,.187,'D8AF82',3)
    slab(-35.925,87.412,Z+1.042,6.913,1.454,.029,.182,'E7C496',3,base=False)
    barrier(-35.925,87.412,6.913,1.454)
    for s in (-1,1):
        for i in range(6):
            x=-38.856+i*.991
            part(x,87.412+s*.709,.975,.147,.04,.055,BLACK)
            chair(x,87.412+s*1.003,-s*ANGLE,
                  (CORAL,BLUE,IVORY,BLUE,PEACH,BLUE)[i],'bar')
    # Short lower tier at the dining end of the raised board.
    slab(-31.925,87.412,Z+.707,1.904,3.06,.051,.26,'E6C699',4)
    slab(-31.925,87.412,Z,1.003,2.13,.707,.192,'metal:BA955E',3,base=False)
    barrier(-31.925,87.412,1.904,3.06)
    part(-32.69,87.412,.758,.374,1.064,.206,ASH,bottom=False,top=False)
    for j in range(4):
        chair(-30.663,87.412+(j-1.5)*.729,pi,LINEN,'timber')
    for s in (-1,1):
        for k in (0,1):
            chair(-32.172+.789*k,87.412+s*1.914,-s*ANGLE,LINEN,'timber')
    # Two-leaf service door at the end of the window dining aisle.
    part(-40.595,90.577,0,.025,2.025,2.431,'685747')
    for s in (-1,1):
        part(-40.577,90.577+s*.493,.009,.022,.981,2.404,'C0A67D')
        part(-40.545,90.577+s*.088,.955,.049,.044,.194,BRONZE)
    barrier(-40.554,90.577,.093,2.025)


def _lattice(l,r,b,t):
    # Slender expanded brass. The renderer's roadside mesh has a solid
    # area over 80%, inappropriate for this lighter room divider.
    # Clipping both edges on the frame makes every diamond terminate at
    # the rail, without a second sheet covering the open view.
    for s in (-1,1):
        y=s*.0017
        def pt(u,h):
            return (l+u if s>0 else r-u,y,Z+b+h)
        w,h=r-l,t-b
        count=round((w+h)/.043)
        for j in range(count):
            q=(w+h)*(j+.5)/count
            def edge(k):
                return pt(max(k-h,0),min(k,h)),pt(min(k,w),max(k-w,0))
            a,c=edge(q-.00274)
            d,e=edge(q+.00274)
            quad(a,c,e,d,'metal:A48162' if s>0 else 'metal:94795B')


def _loom(i):
    # Hanging metal frames with alternating broad and narrow areas of
    # expanded sheet. A through-view remains to the apron.
    n=1 if i==0 else -1
    for s in (-1,1):
        part(s*.521,0,.922,.033,.053,1.979,BRONZE)
        part(s*.346,0,2.895,.033,.053,.228,BRONZE,top=False)
    for h in (.928,2.869):
        part(0,0,h,1.01,.052,.026,HEM)
    v=(.966,1.311,1.789,2.429,2.857)
    for j,(h,t) in enumerate(zip(v,v[1:])):
        part(0,0,t,1.01,.046,.013 if (j+i)%2==0 else .007,BRONZE)
        w=(.435,.807,.352,.666)[(i+j)%4]
        x=(.994-w)*n*(.5 if j<2 else -.5)
        _lattice(x-w/2,x+w/2,h,t)
        for s in (-1,1):
            part(x+s*w/2,0,h,.005,.009,t-h,'metal:997750')
    part(0,0,.881,1.041,.046,.046,HEM,top=False)


def _screens():
    batch('lounge.north.screen',71)
    y=79.52
    for x,n in ((-24.107,9),(-13.821,7)):
        w=.969*n
        sofa(x,y+.464,ANGLE,n,.969,UPHOLSTERY,'B6B7BF',True)
        panel(x-w/2,y-.081,x+w/2,y+.08,STONE,h=.88,caps=(False,True))
        part(x,y,.88,w+.027,.18,.032,HEM,bottom=False)
        barrier(x,y,w+.027,.182)
        count=round(w/1.38)
        for j in range(count):
            instance('north.mesh.'+str(j%3),x+(j+.5-count/2)*w/count,y,
                     0,lambda:_loom(j%3),54.)
    part(-18.607,y,0,2.206,.241,3.13,STONE,top=False)
    part(-18.607,y,0,2.224,.26,.078,BRONZE)
    barrier(-18.607,y,2.224,.26)
    gate_board(-18.607,y+.212,(0,1))
    barrier(-18.607,y+.168,1.541,.094)
    # White riser, two fine return grilles and continuous low-intensity
    # light. These stay on the window side of the metal north canopy.
    part(-19.499,y+.065,2.979,18.034,.224,.147,CLOUD,top=False)
    part(-19.499,y+.185,3.051,18.034,.027,.055,WASH)
    for j in range(8):
        x=-26.931+j*2.243
        part(x,81.576,3.095,1.61,.034,.029,'83735E',top=False)
        part(x,81.65,3.091,1.61,.023,.033,'655847',top=False)


def _roundel(x,y):
    # The sectional join lines, round trays and cream scatter cushions
    # wrap the column. No fictitious lower legs inside the kick reveal.
    from lounge_north import _sweep
    def make():
        for r,h,d,c in ((1.493,.002,.129,GOLD),(1.503,.131,.049,WASH)):
            arc_box(0,0,h,.557,r,0,2*pi,d,c,32,bottom=False,top=False,ends=False)
        for j in range(10):
            a=j*pi/5
            b=a+pi/5
            _sweep(0,0,a+.001,b-.001,
                    ((.61,.178),(1.535,.178),(1.612,.229),(1.612,.387),
                     (1.564,.436),(.602,.436)),UPHOLSTERY,3)
            _sweep(0,0,a+.001,b-.001,
                    ((.595,.426),(.943,.426),(.908,.83),(.845,.905),(.604,.9)),
                   UPHOLSTERY,3)
            t=a+.1*pi
            pillow(*at(0,0,t,.987,0),t,'DEC6B3')
            if not j%2:
                u,v=at(0,0,a,1.282,0)
                cyl(u,v,.43,.044,.228,HEM,8,top=False)
                cyl(u,v,.658,.212,.026,ASH,14)
    instance('north.roundel',x,y,0,make,68)
    disk_block(x,y,1.613,8)


def _island(x,y):
    # The second column has a *long* settee, with a shared maple cap,
    # round reading tablets and the pale ceramic on the central ledge.
    # https://quirrow.wordpress.com/2026/12/19/kix-lounge-kansai/
    blue='115371'
    pitch=.838
    length=4*pitch
    w=1.394
    part(x,y,0,w,length,.858,STONE,top=False)
    part(x,y,.858,w+.013,length,.031,ASH,bottom=False)
    barrier(x,y,w+.013,length)
    for s in (-1,1):
        sofa(x+s*1.084,y,0 if s>0 else pi,4,pitch,blue,table=2)
        sofa(x,y+s*(length/2+.39),s*ANGLE,3,.979,blue,table=2)
    turned(x,y+.132,Z+.889,((.475,0),(.481,.567),(.63,2.18),(.623,2.234)),CLOUD,24,False)
    cyl(x,y+.132,.889,.487,.017,BRONZE,22,bottom=False)
    # Rounded vase and finial. The decorative piece is visible only at
    # a few metres and the precise surface pattern is not established.
    turned(x,y-1.071,Z+.889,((.082,0),(.151,.042),(.186,.169),(.153,.258),
                              (.079,.292),(.072,.312),(.018,.332)),CLOUD,12)
    tube((x,y-1.071,Z+1.218),(x+.009,y-1.058,Z+1.302),.009,WHITE,6)
    round_table(x,y-3.552,.392,.633,ASH)
    for s in (-1,1):
        chair(x+s*.653,y-4.087,ANGLE+s*.245,blue,'dine')


def _cluster(x,y,n=4,alt=0):
    round_table(x,y,.421,.562,ASH)
    colors=(PEACH,LINEN,MINT,IVORY) if not alt else (CORAL,BLUE,MUSTARD,IVORY)
    for k in range(n):
        a=pi/2+k*2*pi/n
        chair(*at(x,y,a,.927,0),a+pi,colors[k],'club')


def _window_lounge():
    batch('lounge.north.salon',68)
    _roundel(-21.6,82.8)
    _island(-13.71,87.82)
    # The row against the windows alternates deep blue and warm pearl.
    for j in range(12):
        x=-27.124+1.746*j
        round_table(x,92.411,.355,.616,ASH)
        for s in (-1,1):
            chair(x+s*.429,93.237,-ANGLE,(BLUE,IVORY,CORAL,IVORY)[(j+(s>0))%4],'club')
            if s==1:
                chair(x,91.602,ANGLE,(TAUPE,MINT,PEACH)[j%3],'club')
    for i,(x,y) in enumerate(((-26.483,82.926),(-26.483,87.184),(-22.603,87.184),
                              (-18.622,87.184),(-17.175,82.913),(-11.329,82.913),
                              (-9.313,87.184))):
        _cluster(x,y,4,i%2)
    # The quieter stretch of the hard-floor dining zone terminates against
    # the existing buffet return and structural pier. The aisle beside
    # the service door continues uninterrupted between these two pairs.
    for x in (-38.646,-33.111):
        round_table(x,82.812,.493,.727,MARBLE)
        for j in range(4):
            a=ANGLE*j
            chair(*at(x,82.812,a,.871,0),a+pi,
                  (PEACH,IVORY,MINT,BLUE)[j],'timber')


def build():
    _windows()
    _dining()
    _screens()
    _window_lounge()
