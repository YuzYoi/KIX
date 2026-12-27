"""T1 3F before security. Fitted to public bays, August 2026.

https://www.kansai-airport.or.jp/faq/971 and the June 2025 guide reproduced
at https://fooddiversity.today/en/article_1412.html place the two WC groups
and one nursery. https://www.kansai-airport.or.jp/static/images/cs_staff/phb/phb_info.pdf
shows the nursery near the north WC. No connection to the immigration floor.
https://locally.matcha-jp.com/jp/20690 photos 191577, 191579 and 191580
show the airport's nursing room finishes, equipment and shared care area.
https://www.kansai-airport.or.jp/service/bf/accessible-toilets and
References/03_Renovation/04_Accessibility.pdf pp.20–23 inform the controls,
rails and free knee space. https://ikoudesign.com/ja/blog/20250826 shows
KIX's dark wayfinding panels. https://www.com-et.com/jp/file/fetch/130313/
(TOTO, 2015, 3F airside and 4F) shows the sensor taps, folding doors and
accordion curtain. These are terminal precedents. The exact
doors, partitions, fixture counts and dimensions are estimated, including
the south layout for which only the public WC location was available.
"""
from math import cos, sin, pi
import kit
from kit import batch, beam, block, box, quad, sign, tube
from amenities_shell import (Z, H, OVERLAY, INNER, FRONT, REAR, STEEL, SATIN,
                             CHARCOAL, BASE, PAPER, PLASTER, REVEAL, LINER,
                             shell, fascia, label, wall, fixture, part, rounded,
                             floor_skin, downlight, diffuser)

F = Z + OVERLAY
WHITE = 'F0EEE6'
CHINA = 'F3F3EE'
EDGE = 'metal:C2CDCD'
MIRROR = 'metal:B9C8C8'
MAPLE = 'wall:D7BA96'
TRIM = 'wall:C4A486'
ASH = 'wall:CFBDA8'
RED = 'BC5347'
GREEN = '328373'
CHAR = '333632'
TOP = Z + H


def _bowl(rows, material, n=16):
    """Ellipse rings (x radius, y radius, y centre, z). Revolve outside
    bottom to rim, then turn down inside to the small flat drain bed."""
    points, faces = [], []
    for rx,ry,y,z in rows:
        for j in range(n):
            a = j*2*pi/n
            points.append((rx*cos(a), y+ry*sin(a), z))
    for i in range(len(rows)-1):
        for j in range(n):
            k, l = i*n+j, i*n+(j+1)%n
            faces.append((k,l,l+n,k+n))
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range(len(points)-n,len(points))))
    kit.cur.add(points,faces,material,len(faces)-2)


def _sink(w=.94, metal=False):
    """Origin on the wall. The worktop and apron surround a real basin."""
    # A square perimeter and an oval rim share their respective vertices.
    rim = []
    for j in range(16):
        u,v = cos(j*pi/8),sin(j*pi/8)
        m = max(abs(u),abs(v))
        rim.append(((w*.5*u/m,-.305+.305*v/m,.835),
                    (.252*u,-.338+.169*v,.835)))
    for (a,b),(c,d) in zip(rim,rim[1:]+rim[:1]):
        quad(a,c,d,b,WHITE)
        quad(b,d,(d[0],d[1],.817),(b[0],b[1],.817),EDGE if metal else CHINA)
    for x in (-w*.5+.017,w*.5-.017):
        box((x,-.305,.8),(.034,.61,.07),WHITE,caps=(True,False))
    for y in (-.581,-.029):
        box((0,y,.8),(w-.068,.058,.07),WHITE,caps=(True,False))
    _bowl([(.101,.065,-.338,.656),(.22,.138,-.338,.676),
           (.268,.185,-.338,.769),(.268,.185,-.338,.817),
           (.252,.169,-.338,.817),(.218,.134,-.338,.711),
           (.125,.076,-.338,.685)],'metal:909997' if metal else CHINA)
    tube((0,-.338,.685),(0,-.338,.69),.031,REVEAL,10,caps=(False,True))
    tube((0,-.338,.69),(0,-.338,.692),.021,CHARCOAL,10,caps=(False,True))
    # Short insulated waste and a rear chase leave the knees clear.
    tube((0,-.338,.595),(0,-.338,.656),.029,WHITE,8)
    tube((0,-.338,.602),(0,0,.602),.027,WHITE,8)
    box((0,-.019,.886),(w,.038,.102),WHITE)
    for x,h in ((0,.14),(-.187,.098)):
        tube((x,-.099,.835),(x,-.099,.845),.026,STEEL,10)
        tube((x,-.099,.845),(x,-.099,.835+h),.017,EDGE,10)
        beam((x,-.097,.832+h),(x,-.231,.811+h),.036,.032,EDGE)
        tube((x,-.218,.787+h),(x,-.218,.799+h),.013,CHARCOAL,8)
        box((x,-.118,.86),(.017,.008,.011),CHAR)


def _mirror(w):
    # Satin, cool-toned insert with a shallow recessed metal frame.
    box((0,-.016,1.449),(w,.032,1.004),STEEL)
    box((0,-.035,1.449),(w-.025,.008,.981),MIRROR)
    for x in (-w*.5+.036,w*.5-.036):
        box((x,-.041,1.449),(.031,.006,.963),WHITE)
    box((0,-.043,.952),(w+.006,.084,.014),EDGE)


def _vanity():
    _sink()
    _mirror(.934)
    for x in (-.412,.412):
        beam((x,-.035,.509),(x,-.49,.78),.031,.029,STEEL)
        box((x,-.019,.62),(.037,.038,.301),SATIN)


def _dryer():
    # Open hand slot, folded lower return and drip tray.
    rounded(0,-.047,.78,.302,.094,.519,.024,WHITE)
    rounded(0,-.112,1.068,.315,.179,.24,.041,CHINA)
    box((0,-.146,1.064),(.235,.086,.011),CHARCOAL)
    box((0,-.203,1.126),(.069,.007,.011),REVEAL)
    box((.022,-.208,1.127),(.014,.003,.006),GREEN)
    rounded(0,-.122,.768,.315,.221,.067,.029,WHITE)
    box((0,-.142,.835),(.243,.129,.004),SATIN)


def _cubicle():
    """Closed screen door, with a centre joint and stand-off pull."""
    box((0,.019,1.127),(.877,.037,2.106),CHARCOAL)
    for s in (-1,1):
        box((s*.216,-.001,1.128),(.427,.027,2.083),ASH)
    for h in (.345,1.086,1.872):
        tube((-.428,-.017,h),(-.428,-.017,h+.092),.012,SATIN)
    box((.345,-.024,1.081),(.093,.02,.19),STEEL)
    box((.345,-.036,1.13),(.043,.006,.022),RED)
    tube((.345,-.034,1.039),(.345,-.062,1.039),.032,CHARCOAL)
    tube((.305,-.066,1.039),(.39,-.066,1.039),.012,EDGE)
    for h in (.967,1.181):
        tube((.222,-.014,h),(.222,-.078,h),.012,SATIN)
    tube((.222,-.078,.955),(.222,-.078,1.193),.014,STEEL)


def _stalls(a,b):
    # The service side of these shut cubicles is not a through passage.
    step = (b-a)/4
    for i in range(5):
        x = a+step*i
        l,r = max(a,x-step*.5+.44),min(b,x+step*.5-.44)
        part(l,8.29,r,8.368,F+.065,2.115,PAPER,caps=(True,False))
        box(((l+r)*.5,8.335,F+.033),(.047,.048,.066),BASE)
        if i < 4:
            u = x+step*.5
            fixture('wc.door',u,8.31,F,_cubicle)
            block(u+.208,8.214,u+.237,8.29,Z)
            block(u+.291,8.231,u+.403,8.29,Z)
        if 0 < i < 4:
            box((x,9.209,F+1.127),(.044,1.682,2.106),PLASTER)
    box(((a+b)*.5,8.33,F+2.202),(b-a,.092,.044),SATIN)
    # No public walk islands behind closed doors or between the divider
    # panels. The shell's common floor rectangle continues under all stalls.
    block(a,8.281,b,REAR,Z)


def _urinal():
    rounded(0,-.078,.186,.326,.156,1.034,.052,CHINA,.011)
    rounded(0,-.132,.356,.281,.114,.73,.047,'E0E2DD')
    _bowl([(.106,.097,-.182,.207),(.185,.171,-.193,.294),
           (.198,.185,-.199,.444),(.186,.178,-.205,.473),
           (.165,.146,-.21,.459),(.114,.1,-.209,.337),
           (.05,.05,-.205,.309)],CHINA)
    tube((0,-.205,.309),(0,-.205,.313),.034,STEEL,8)
    box((0,-.161,1.142),(.096,.014,.059),STEEL)
    box((0,-.17,1.142),(.055,.006,.027),CHAR)
    for x in (-.145,.145):
        beam((x,-.157,.96),(x,-.229,.423),.034,.07,CHINA)


def _entry_screen(a,b,y,accent):
    """Solid offset screen with a returned plinth, oak facing and inlay."""
    wall(a,y,b,y+.13)
    part(a,y-.018,b,y,F+.094,2.073,ASH)
    part(a,y-.032,b,y,F,.094,BASE)
    part(a,y-.031,b,y,F+2.167,.014,STEEL)
    for i in (1,2):
        x = a+(b-a)*i/3
        box((x,y-.019,F+1.13),(.005,.003,2.071),TRIM)
    box(((a+b)*.5,y-.022,F+1.284),(b-a-.006,.008,.044),accent)
    block(a,y-.032,b,y,Z)


def _washroom(c,side,outside):
    inside = c+side*1.8
    edge = c+side*4.49
    _entry_screen(*sorted((inside,edge)),5.8,'B66665' if side<0 else '548094')
    _stalls(*sorted((inside,outside)))
    # Both wash aisles turn behind the entry screen. The basin fronts
    # face the aisle, keeping the full return clear beside the divider.
    for y in (6.517,7.463):
        fixture('wc.vanity',outside,y,F,_vanity,quarter=-side)
    a,b = sorted((outside,outside-side*.61))
    block(a,6.047,b,7.933,Z)
    fixture('wc.dryer',outside,5.40,F,_dryer,quarter=-side)
    a,b = sorted((outside,outside-side*.234))
    block(a,5.242,b,5.558,Z)
    if side < 0:
        x = c-3.144
        for dx in (-.522,.522):
            fixture('wc.dressing',x+dx,5.93,F,_mirror,1.03,quarter=2)
        box((x,6.132,F+.886),(2.126,.404,.068),WHITE)
        for dx in (-.94,0,.94):
            beam((x+dx,5.93,F+.614),(x+dx,6.25,F+.86),.027,.034,SATIN)
        block(x-1.063,5.93,x+1.063,6.334,Z)
    else:
        for dx in (2.535,3.661):
            x = c+dx
            fixture('wc.urinal',x,5.93,F,_urinal,quarter=2)
            block(x-.20,5.93,x+.20,6.32,Z)
        for dx in (3.098,4.224):
            x = c+dx
            box((x,6.213,F+.934),(.037,.566,1.361),ASH)
            box((x,6.497,F+.934),(.043,.01,1.369),SATIN)
            block(x-.022,5.93,x+.022,6.502,Z)


def _pan():
    """Accessible western-style WC with lid closed and one drop-down arm."""
    _bowl([(.141,.244,-.374,0),(.143,.244,-.374,.061),
           (.121,.215,-.373,.172),(.182,.299,-.408,.297),
           (.185,.306,-.408,.39),(.177,.297,-.408,.407)],CHINA)
    rounded(0,-.181,.016,.291,.291,.352,.065,WHITE)
    rounded(0,-.149,.35,.371,.244,.164,.048,CHINA)
    rounded(0,-.425,.407,.374,.577,.028,.176,'C1C4B9',.006)
    rounded(0,-.425,.435,.387,.599,.038,.187,CHINA,.011)
    tube((-.18,-.235,.484),(.18,-.235,.484),.027,SATIN,10)
    for side in (-1,1):
        u = side*.374
        box((u,-.021,.671),(.124,.042,.307),STEEL)
        for h in (.599,.75):
            tube((u,-.041,h),(u,-.789,h),.021,WHITE,10)
        tube((u,-.789,.599),(u,-.789,1.38 if side>0 else .75),.021,WHITE,10)
        tube((u-.037,-.06,.661),(u+.037,-.06,.661),.052,STEEL,10)
    # Vertical grab alongside the fixed arm.
    for h in (.75,1.354):
        tube((.374,-.789,h),(.717,-.789,h),.018,WHITE,8)
        tube((.695,-.789,h),(.72,-.789,h),.04,STEEL,10)


def _button(x,y,h,col,normal=1):
    """Flush circular push button set in a contrasting backplate."""
    box((x,y-.012*normal,F+h),(.117,.024,.129),WHITE)
    for d,r,shade in ((.024,.046,CHARCOAL),(.031,.037,col)):
        tube((x,y-normal*d,F+h),(x,y-normal*(d+.007),F+h),r,shade,12)


def _access(c):
    # Open slider parked in full on the inside wall, away from the ramped
    # threshold. A second bend shields the seat even with the door open.
    for dx in (-1.8,1.68):
        wall(c+dx,INNER,c+dx+.12,REAR)
    wall(c-1.68,8.87,c+1.68,9.02)
    block(c-1.68,9.02,c+1.68,REAR,Z)
    _entry_screen(c-.40,c+1.68,5.90,'719B8C')
    box((c+.195,4.022,F+2.304),(2.827,.144,.091),STEEL)
    box((c+.845,4.012,F+1.135),(1.363,.062,2.229),REVEAL)
    for dx in (.271,1.419):
        box((c+dx,4.012,F+2.254),(.083,.036,.02),CHARCOAL)
    box((c+.845,4.046,F+1.135),(1.312,.012,2.182),PAPER)
    tube((c+.257,4.108,F+.768),(c+.257,4.108,F+1.273),.016,STEEL)
    for h in (.797,1.244):
        tube((c+.257,4.05,F+h),(c+.257,4.108,F+h),.014,SATIN)
    block(c+.163,INNER,c+1.527,4.052,Z)
    block(c+.24,4.052,c+.273,4.125,Z)
    _button(c-1.332,FRONT,.983,GREEN)
    _button(c-1.332,INNER,.983,GREEN,-1)
    _button(c-1.332,INNER,1.142,CHARCOAL,-1)
    block(c-1.391,FRONT-.038,c-1.273,INNER+.038,Z)
    # Service chase, basin and transfer space on the turn's far side.
    fixture('wc.vanity',c-.95,8.87,F,_vanity)
    block(c-1.42,8.26,c-.48,8.87,Z)
    fixture('wc.pan',c+.96,8.87,F,_pan)
    block(c+.549,8.049,c+1.68,8.87,Z)
    block(c+.524,8.747,c+.549,8.87,Z)  # hinge plate
    block(c+1.655,8.041,c+1.68,8.049,Z)  # round wall flange
    # Intercom high on the wall. Red emergency calls are reachable both
    # from the seat and from the floor, outside the vertical grab.
    for h in (.317,.923):
        box((c+1.667,7.901,F+h),(.026,.13,.142),WHITE)
        tube((c+1.654,7.901,F+h),(c+1.636,7.901,F+h),.047,RED,12)
    box((c+1.663,8.326,F+1.007),(.034,.264,.153),WHITE)
    for j in range(6):
        box((c+1.644,8.372,F+.973+j*.014),(.006,.115,.005),REVEAL)
    tube((c+1.646,8.249,F+1.005),(c+1.633,8.249,F+1.005),.026,GREEN,10)
    # Paper cover with roll and sheet, below the high control.
    tube((c+1.598,8.257,F+.817),(c+1.598,8.396,F+.817),.054,WHITE,12)
    box((c+1.603,8.326,F+.876),(.154,.164,.014),SATIN)
    box((c+1.543,8.326,F+.762),(.004,.116,.11),WHITE)
    block(c+1.634,7.836,c+1.68,7.966,Z)


def _group(c,a,b,name,*,end=None):
    shell(name,a,b)
    entries = ((c-3.1,1.54,'women'),(c-.48,1.32,'access'),(c+3.1,1.54,'men'))
    fascia(a,b,[(x,w) for x,w,key in entries])
    for x,w,key in entries:
        label(x+w*.5,key)
    if end is not None:
        # The end locator occupies the near corner. Continue with a narrow
        # recessed return up to the actual wall, clear of the face rails.
        wall(b,3.809,end,3.972,LINER)
        part(b,3.784,end,3.809,Z,.216,BASE)
        block(b,3.784,end,3.809,Z)
    floor_skin(name,a+.12,INNER,b-.12,REAR,'BCB9B0')
    batch('service.wc.'+name,63)
    _access(c)
    _washroom(c,-1,a+.12)
    _washroom(c,1,b-.12)
    batch('service.ceiling.'+name,76)
    for x in (-5.721,-2.994,0,2.994,5.721):
        for y in (4.854,7.258):
            downlight(c+x,y,TOP)
        if x:
            downlight(c+x,9.124,TOP)
    for x in (-4.32,4.32):
        diffuser(c+x,7.05,TOP)
    diffuser(c,8.32,TOP)


def _cabinet(left,right,count):
    """Kick recess, soft white fronts and inset lock barrels."""
    part(left+.035,-.512,right-.035,-.03,0,.079,REVEAL)
    part(left,-.548,right,-.008,.079,.686,WHITE)
    step = (right-left)/count
    for i in range(count):
        x = left+step*(i+.5)
        box((x,-.566,.419),(step-.005,.036,.679),CHINA)
        u = x+(.5*step-.045)*(-1 if i%2 else 1)
        tube((u,-.584,.683),(u,-.589,.683),.011,STEEL)
        box((u,-.59,.682),(.003,.003,.01),CHAR)


def _boiler():
    # A recessed spout and slotted drip tray, with the small red two-digit
    # display seen in photo 191580. This is a static piece of equipment.
    x = .566
    rounded(x,-.218,.835,.351,.316,.583,.036,WHITE,.019)
    rounded(x,-.356,1.287,.34,.329,.129,.031,CHINA,.019)
    for u in (x-.154,x+.154):
        box((u,-.453,1.079),(.038,.191,.346),CHINA)
    box((x,-.468,.879),(.344,.213,.088),CHINA)
    box((x,-.471,.929),(.259,.186,.012),SATIN)
    for j in range(9):
        box((x+(j-4)*.025,-.47,.936),(.008,.134,.003),REVEAL)
    box((x,-.449,1.269),(.348,.196,.071),WHITE)
    tube((x,-.475,1.204),(x,-.475,1.234),.018,STEEL,10)
    for u,col in ((x-.05,RED),(x+.05,REVEAL)):
        tube((u,-.547,1.268),(u,-.556,1.268),.023,col,12)
        tube((u,-.556,1.268),(u,-.56,1.268),.015,WHITE,12)
    box((x+.08,-.523,1.353),(.077,.008,.056),CHAR)
    # Seven segment strokes resolve to 79 at the labelled temperature.
    for u,enabled in ((x+.066,(0,1,2)),(x+.094,(0,1,2,3,5,6))):
        for j in enabled:
            dx,dz = ((0,1), (1,.5), (1,-.5), (0,-1),
                     (-1,-.5),(-1,.5),(0,0))[j]
            w,h = (.003,.016) if dx else (.018,.003)
            box((u+dx*.009,-.528,1.353+dz*.018),(w,.002,h),'EE5E4A')


def _formula():
    _cabinet(-1.06,.78,4)
    _sink(.70,True)
    part(-1.06,-.61,-.35,0,.765,.07,WHITE)
    part(.35,-.61,.78,0,.765,.07,WHITE)
    _boiler()
    # Short black feet touch the worktop under the oven.
    for x in (-.925,-.5):
        for y in (-.477,-.155):
            tube((x,y,.835),(x,y,.857),.018,CHARCOAL,8)
    rounded(-.71,-.316,.857,.536,.418,.301,.016,CHINA,.01)
    box((-.763,-.533,1.008),(.428,.023,.293),'222224')
    box((-.768,-.546,1.014),(.367,.006,.237),'323537')
    box((-.552,-.563,1.007),(.023,.042,.291),SATIN)
    box((-.486,-.529,1.093),(.070,.011,.029),CHARCOAL)
    for i in range(3):
        for j in range(2):
            box((-.505+j*.036,-.529,1.056-i*.022),(.031,.012,.015),SATIN)
    tube((-.487,-.525,.959),(-.487,-.548,.959),.029,STEEL,12)
    tube((-.487,-.548,.959),(-.487,-.552,.959),.023,WHITE,12)
    for j in range(8):
        box((-.441,-.295+j*.019,1.091),(.004,.006,.078),REVEAL)


def _change_table():
    # The high timber cheeks roll down to the padded front. A strip mesh
    # keeps the curved upper arris and both broad faces continuous.
    honey = 'wall:B4763F'
    cream = 'F2DFC5'
    for side in (-1,1):
        x = side*.412
        contour = [(-.867,.768),(-.862,.804),(-.85,.814),(-.672,.814),
                   (-.614,.821),(-.568,.849),(-.497,.927),(-.452,.967),
                   (-.401,.986),(-.345,.993),(-.012,.993)]
        for (a,h),(b,k) in zip(contour,contour[1:]):
            quad((x-.019,a,h),(x+.019,a,h),(x+.019,b,k),(x-.019,b,k),honey)
            for dx in (-.019,.019):
                u = x+dx
                corners = [(u,a,0),(u,b,0),(u,b,k),(u,a,h)]
                if dx<0:
                    corners.reverse()
                quad(*corners,honey)
        for y,h,s in ((-.867,.768,1),(-.012,.993,-1)):
            quad((x-s*.019,y,0),(x+s*.019,y,0),
                 (x+s*.019,y,h),(x-s*.019,y,h),honey)
        rounded(side*.363,-.249,.748,.086,.456,.23,.042,cream,.022)
    box((0,-.369,.373),(.788,.704,.746),honey)
    rounded(0,-.441,.708,.787,.857,.082,.046,'F3DCC1',.021)
    rounded(0,-.445,.788,.732,.811,.036,.069,cream,.012)
    rounded(0,-.069,.812,.677,.103,.167,.04,cream,.023)


def _disposal():
    rounded(0,-.277,.016,.444,.491,.672,.043,WHITE)
    rounded(0,-.277,0,.427,.469,.047,.038,CHARCOAL)
    rounded(0,-.277,.683,.453,.512,.047,.042,SATIN)
    rounded(0,-.277,.726,.454,.511,.073,.048,CHINA,.021)
    for x in (-.161,.161):
        rounded(x,-.275,.796,.118,.45,.062,.048,CHINA,.021)
    rounded(0,-.272,.798,.17,.232,.007,.059,REVEAL,.001)
    box((0,-.529,.538),(.295,.022,.116),WHITE)
    box((0,-.542,.551),(.254,.014,.04),REVEAL)
    tube((.188,-.52,.606),(.188,-.533,.606),.015,CHARCOAL)


def _settee():
    for x in (-.64,.64):
        for y in (-.498,-.106):
            tube((x,y,0),(x,y,.205),.021,STEEL)
    rounded(0,-.31,.178,1.532,.597,.127,.058,TRIM)
    for x in (-.346,.346):
        rounded(x,-.362,.303,.681,.527,.132,.054,'C9CBAC',.026)
        rounded(x,-.111,.427,.679,.161,.395,.057,'D6D6B5',.027)
    for x in (-.739,.739):
        rounded(x,-.314,.302,.098,.571,.292,.043,'BBB996',.019)


def _mural():
    """Draw a small peach airliner, branches and leaves on the entrance
    screen in the palette of the airport photograph. No emissive decal."""
    peach,ice = 'E8B196','F8E6DA'
    care_wall = False
    def paint(points,color,layer=0):
        d = .003+layer*.0016
        if care_wall:
            verts = [(-122.28+d,y,F+h) for y,h in points]
        else:
            verts = [(x,5.90-d,F+h) for x,h in points]
        area = sum(a*d-c*b for (a,b),(c,d) in zip(points,points[1:]+points[:1]))
        if area<0:
            verts.reverse()
        kit.cur.add(verts,[tuple(range(len(points)))],color)

    def oval(x,h,w,d,angle,color,layer=1):
        u,v = cos(angle),sin(angle)
        paint([(x+u*w*cos(j*pi/5)-v*d*sin(j*pi/5),
                h+v*w*cos(j*pi/5)+u*d*sin(j*pi/5)) for j in range(10)],color,layer)

    def stroke(x,h,u,v,t,d,color,layer=0):
        a,b = v-h,x-u
        n = (a*a+b*b)**-.5
        a,b = a*n,b*n
        paint([(x-a*t,h-b*t),(x+a*t,h+b*t),(u+a*d,v+b*d),(u-a*d,v-b*d)],color,layer)

    # The landing gear sits just above the beaded rail of the wainscot.
    centre = -118.535
    def plane(pts,layer=0,color=peach):
        paint([(centre+x,1.392+h) for x,h in pts],color,layer)
    plane([(-.73,.218),(-.54,.099),(.593,.099),(.69,.119),(.77,.154),
           (.79,.181),(.755,.215),(.655,.264),(.553,.279),(-.474,.279)])
    plane([(-.619,.231),(-.82,.555),(-.712,.555),(-.412,.258)],1)
    plane([(-.8,.286),(-.55,.203),(-.462,.203),(-.687,.286)],2)
    plane([(-.068,.13),(.132,.13),(-.301,.065),(-.421,.065)],1)
    plane([(-.103,.085),(.168,.085),(.168,.135),(-.037,.135)],2)
    plane([(.621,.196),(.739,.196),(.692,.225),(.631,.225)],1,ice)
    for j in range(34):
        if j not in (8,19,30):
            oval(centre-.453+j*.031,1.594,.007,.009,0,ice,2)
    for dx in (-.182,-.108,.6):
        x = centre+dx
        stroke(x,1.5,x,1.438,.008,.008,peach,3)
        oval(x,1.425,.026,.025,0,peach,4)
    for root,direction,care_wall in ((-119.61,1,False),(-115.54,-1,False),
                                     (6.355,1,True),(9.76,-1,True)):
        for j in range(3):
            a = root+direction*j*.097
            t = 1.406
            for i in range(5):
                n = a+direction*(.04+.086*sin(i*1.28+j*.48))
                v = t+.25-.027*j
                stroke(a,t,n,v,.014-.002*i,.012-.002*i,'DFB894',j)
                if i>=2:
                    u = n+direction*(.193+.052*i)
                    h = v+.055+.05*sin(i*2+j)
                    stroke(n,v,u,h,.008,.003,'DCB291',3)
                    for k in (0,1,2):
                        r = (k+1)*.3
                        color = ('B2B97A','D2C06E','A6AF75')[(j+k+i)%3]
                        sx = n+(u-n)*r
                        sy = v+(h-v)*r
                        angle = direction*(1 if (i+k+j)%2 else -1)
                        oval(sx,sy+angle*direction*.039,.053,.022,angle,color,4+k)
                a,t = n,v
            for k in range(6):
                angle = k*pi/3
                oval(a+.047*cos(angle),t+.047*sin(angle),.031,.017,
                     angle,'C9B864',6)
            oval(a,t,.022,.022,0,'DFA784',7)


def _lining(x,y,w,q,*,returns=(False,False)):
    """Vertical maple panels with narrow shadow joints and a beaded cap.
    Local face points away from the supporting wall, towards -Y."""
    u,v = (1,0,-1,0)[q],(0,1,0,-1)[q]
    def strip(a,d,z,width,depth,height,col):
        # Side walls butt against the full through-wall panelling. The
        # projecting cap and the slimmer field have different end cuts.
        if width==w:
            l,r = (depth if turn else 0. for turn in returns)
            a += (l-r)*.5
            width -= l+r
        box((x+u*a+v*d,y+v*a-u*d,F+z),(width,depth,height),col,q*pi/2)
    strip(0,.016,.047,w,.032,.094,BASE)
    strip(0,.012,.72,w,.024,1.252,MAPLE)
    strip(0,.019,1.3525,w,.038,.013,TRIM)
    strip(0,.021,1.369,w,.042,.02,MAPLE)
    count = round(w/.611)
    for i in range(1,count):
        strip(w*(i/count-.5),.025,.72,.004,.003,1.25,TRIM)
    l,r = sorted((x-w*.5*u,x+w*.5*u+v*.042))
    a,b = sorted((y-w*.5*v,y+w*.5*v-u*.042))
    block(l,a,r,b,Z)


def _privacy():
    # The female-only area remains closed. Continuous pleats reach the
    # jambs and a solid header stops long sight lines over the track.
    a,b = -117.74,-117.61
    lo,hi = 7.374,8.672
    wall(a,6.03,b,lo)
    wall(a,hi,b,REAR)
    part(a,lo,b,hi,F+2.143,TOP-F-2.143,PLASTER,caps=(True,False))
    _lining(a,(6.03+lo)*.5,lo-6.03,3,returns=(False,True))
    _lining(a,(hi+REAR)*.5,REAR-hi,3,returns=(True,False))
    for y in (lo,hi):
        box((a+.063,y,F+1.074),(.165,.056,2.148),TRIM)
    box((a+.06,(lo+hi)*.5,F+2.1235),(.113,hi-lo-.056,.039),STEEL)
    box((a-.014,lo-.313,F+1.61),(.028,.384,.42),CHARCOAL)
    sign((a-.031,lo-.313,F+1.61),.36,.396,(-1,0),'service_panel_nursing')
    for i in range(52):
        y = lo+(hi-lo)*i/52
        z = lo+(hi-lo)*(i+1)/52
        u = a+.063+.042*sin(i*pi*.5)
        v = a+.063+.042*sin((i+1)*pi*.5)
        for bottom,top,col in ((.036,.092,'D5AC9F'),(.092,2.116,'E6C8BF')):
            quad((v,z,F+bottom),(u,y,F+bottom),(u,y,F+top),(v,z,F+top),col)
    block(a,lo-.028,b,hi+.028,Z)
    block(b,6.03,-115.32,REAR,Z)


def _nursery():
    a,b = -122.4,-115.2
    shell('family',a,b)
    fascia(a,b,[(-118.8,1.72)])
    label(-117.94,'family')
    floor_skin('veneer.family',a+.12,INNER,b-.12,REAR,'CBB192')
    batch('service.family.care',68)
    wall(-119.73,5.90,b-.12,6.03,PAPER)
    _lining(-117.525,5.90,4.41,0)
    _lining(-118.735,6.03,1.99,2)
    _lining(-122.28,7.0,6.10,1,returns=(True,True))
    _lining(-115.32,4.925,1.95,3,returns=(True,True))
    _lining(-120.01,REAR,4.54,0)
    _lining(-120.97,INNER,2.62,2)
    _lining(-116.63,INNER,2.62,2)
    _mural()
    _privacy()
    fixture('family.formula',-115.344,4.78,F,_formula,quarter=3)
    block(-115.954,4.0,-115.344,5.84,Z)
    for y in (7.123,8.785):
        fixture('family.change',-122.256,y,F,_change_table,quarter=1)
        block(-122.256,y-.431,-121.384,y+.431,Z)
    fixture('family.disposal',-122.256,7.954,F,_disposal,quarter=1)
    block(-122.256,7.727,-121.707,8.181,Z)
    fixture('family.sofa',-118.743,6.074,F,_settee,quarter=2)
    block(-119.531,6.074,-117.955,6.70,Z)
    # Low access hatch, a second handwash with a dry return and steel bin.
    x = -121.62
    box((x,10.018,F+.726),(.739,.017,1.219),REVEAL)
    box((x,10.006,F+.726),(.715,.009,1.201),TRIM)
    block(x-.3695,10.0015,x+.3695,10.026,Z)
    for h,r in ((.718,.033),(.799,.014)):
        tube((x+.298,10.002,F+h),(x+.298,9.969,F+h),r,STEEL,10)
    block(x+.265,9.969,x+.331,10.002,Z)
    fixture('wc.dryer',-120.82,10.026,F,_dryer)
    block(-120.978,9.792,-120.662,10.026,Z)
    fixture('family.wash',-119.954,10.026,F,_sink)
    fixture('family.base',-119.954,10.026,F,_cabinet,-.47,.47,2)
    block(-120.424,9.416,-119.484,10.026,Z)
    rounded(-119.167,9.742,F,.473,.435,.633,.053,STEEL)
    rounded(-119.167,9.742,F+.631,.488,.447,.048,.041,EDGE)
    rounded(-119.167,9.742,F+.679,.391,.33,.009,.032,REVEAL)
    block(-119.411,9.518,-118.923,9.966,Z)
    batch('service.ceiling.family',74)
    for x,ys in ((-121.04,(4.925,6.985,9.014)),
                 (-118.8,(4.925,7.473,9.014)),(-116.55,(4.925,8.023))):
        for y in ys:
            downlight(x,y,TOP)
    diffuser(-120.09,8.12,TOP)


def build():
    _nursery()
    _group(-100.8,-108,-93.6,'north')
    # arcade.end keeps its projecting locator and collision at X=143.61.
    _group(136.8,129.6,143.60,'south',end=143.7735)
    kit.spot('serviceFamily','3F · 北侧育婴室',-118.8,2.15,Z,0,-3)
    kit.spot('serviceSouth','3F · 南侧服务区',132.10,2.15,Z,54,-3)
