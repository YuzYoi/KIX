"""The eight shared-seat kitchens and their public counters, T1 2F.

Shop order/side and opening dates: see food.py. As-built details:
https://sanmarco.tonkatu-kyk.co.jp/shop/ (red tiles, shallow arch, ORDER)
https://www.favy.jp/topics/34734 (Mugimaru, lettering and pale sushi case)
https://takomasa.co.jp/restaurant.html (five lanterns, striped ticket rail)
https://kamukura.co.jp/shop/5022/ (six screens, warm cream bar, steel lining)
https://pattayalife.net/archives/72220 (Kanku, Hannosuke, Nishiya, Genki)
https://tabelog.com/osaka/A2705/A270503/27148048/dtlphotolst/4/
images 292993623, 326056703, 381548000 show two faces of one corner unit.
Equipment behind the pass, counter heights and joinery are reconstructed.
Only public customer surfaces and the view through the pass are modelled.
"""
import kit
from food_fit import (F2, INK, IRON, STEEL, BRONZE, EDGE, MAPLE, WALNUT,
                      CREAM, MILK, WARM, WHITE, GLASS, FRONT, BACK, LEFT,
                      batch, bar, rect, stop, housing, Front, dot)
from food_shell import B, D, END, WELL, REAR, LEVEL, LOWER, HIGH, LIGHT, CORNER

PASS = 33.90
SINK = 'metal:899192'
MATT = 'wall:362F29'
BLACK = '171619'
TILE = 'wall:F2E8D6'
GOLD = 'metal:D0A46A'
BIRCH = 'E5C799'

# Measured aspect of each redraw, height chosen separately for the lightbox.
ASPECT = dict(udon=5,tako=496/96,kanku=4.5,ramen=4.5,tendon=5,
              sushi=400/96,beef=5,curry=4)
RUNS = (
    ('udon',WELL,54.64,2,'332821','wall:493D34'),
    ('tako',54.64,61.39,5,'684537','wall:A46A3A'),
    ('kanku',61.39,68.93,2,'8D593F','wall:CBA16E'),
    ('ramen',68.93,CORNER,6,'D5B38E','wall:BE9B75'),
)


def _screens(s,key,count,span,level,v,offset=0,isolated=False):
    """Separate panels on one thin cross-rail; full graphics, no crop."""
    w=min(span/count,.921 if level>2.2 else .731)
    h=(w-.022)*9/16+.022
    s.bar(offset,v-.067,level,count*w,.052,.052,IRON)
    sequence={'curry':'abc','tako':'cabed','ramen':'abefcd'}.get(key,'ab')
    for i in range(count):
        u=offset+w*(i-(count-1)/2)
        s.bar(u,v,level-h/2,w-.007,.082,h,INK)
        variant=sequence[(i+isolated)%len(sequence)]
        s.face(u,v+.045,level,w-.029,h-.022,
               'lcd_'+key+('' if variant=='a' else '_'+variant))
    # Clamp each group to its own sign beam or ceiling, including the
    # isolated left-order screen whose top is lower than the menu row.
    top={'curry':LOWER,'udon':2.748,'tako':2.748,'kanku':3.47,
         'ramen':2.748,'tendon':2.588,'sushi':2.703,'beef':2.385}[key]
    for t in (-1,1):
        s.bar(offset+count*w*.386*t,v-.066,level+.052,.022,.031,top-level-.052,IRON)


def _poster(s,key,u,v,z,h=.68):
    w=h*.62
    s.bar(u,v,z-h*.5-.016,w+.032,.028,h+.032,BRONZE)
    s.face(u,v+.017,z,w,h,'print_'+key)


def _brand(s,key,u,v,z,width):
    if key not in ('sushi','beef'):
        s.bar(u,v*.5-.022,z-.045,width*.8,v+.021,.09,IRON)
    s.panel(u,v,z,width,width/ASPECT[key],'lit_'+key,.093)


def _register(s,u,v=-.345,h=.978):
    """Compact customer display, terminal, thermal printer and menu holder."""
    s.bar(u,v,h,.357,.225,.058,'555554')
    s.bar(u,v-.045,h+.058,.054,.059,.153,IRON)
    s.bar(u,v,h+.15,.287,.041,.172,'212427')
    s.face(u,v+.024,h+.235,.258,.142,'monitor_till')
    s.bar(u+.286,v,h,.153,.214,.128,'DBDAD0')
    s.bar(u+.286,v+.068,h+.128,.129,.015,.016,INK)
    s.bar(u+.286,v+.062,h+.144,.093,.004,.041,'F7F4EA')
    s.bar(u-.25,v+.073,h,.112,.176,.049,INK)
    s.bar(u-.25,v+.086,h+.049,.086,.078,.004,'365C73')


def _kitchen(s,w,h,mat):
    """Stainless return and service ledges visible above the counter."""
    s.bar(0,-1.939,0,w-.16,.092,h,mat,caps=(False,False))
    s.bar(0,-1.841,0,w-.49,.07,2.306,SINK)
    s.bar(0,-1.581,.022,w-.584,.483,.829,'metal:96948D')
    s.bar(0,-1.559,.851,w-.529,.534,.049,STEEL)
    s.bar(0,-1.676,1.587,w-.638,.261,.028,STEEL)
    s.bar(0,-1.597,1.558,w-.808,.052,.029,WARM)
    # Joint in the metal backing and shadow line above the plinth.
    for i in range(1,5):
        s.bar((w-.58)*(i/5-.5),-1.797,.905,.009,.018,1.234,'676A67')
    s.bar(0,-1.639,2.018,w-.422,.681,.265,'metal:ABABA5')
    s.bar(0,-1.29,2.015,w-.433,.041,.043,STEEL)
    for i in range(3):
        u=(i-1)*(w-.87)*.28
        s.bar(u,-1.567,.9,.415,.386,.287,'metal:5B605D')
        s.bar(u,-1.57,1.187,.413,.359,.038,STEEL)
        for t in (-1,1):
            s.bar(u+.118*t,-1.361,1.038,.056,.031,.036,INK)
        s.bar(u,-1.552,1.615,.262,.111,.123,CREAM)


def _bowls(s,u,v,z,count,ceramic=CREAM):
    """Stacked rice bowls, flaring rims and a dark top centre."""
    s.post(u,v,z,.052,.071,ceramic,10)
    for i in range(count):
        t=z+.052+i*.023
        s.post(u,v,t,.017,.095,ceramic,12)
        if i+1<count:
            s.post(u,v,t+.017,.006,.086,'B9AD99',10)
    s.post(u,v,t+.017,.001,.081,'D7CCAF',12)


def _condiments(s,u,v,z):
    s.bar(u,v,z,.396,.162,.021,WALNUT)
    for i,col in enumerate(('5F3722','E6DFCC','AE4D28','E4C9A2')):
        a=u+(i-1.5)*.092
        s.post(a,v,z+.021,.119,.037,col)
        s.post(a,v,z+.14,.019,.032,'C03B23' if i in (0,2) else CREAM)
        s.post(a,v,z+.159,.032,.011,CREAM,6)


def _straight(key,l,r,num,face,top):
    batch('stall.'+key,72)
    w=r-l
    s=Front((l+r)/2,PASS)
    _kitchen(s,w,LEVEL,'wall:DDCDB2')
    # Full-depth end cheeks. Vertical mullions stop at each counter lip.
    for t in (-1,1):
        s.bar(t*(w/2-.083),-1.081,0,.163,2.154,LEVEL,top,caps=(False,False))
        s.bar(t*(w/2-.176),-.146,0,.147,.25,LEVEL,top,caps=(False,False))
    s.bar(0,-.36,0,w-.08,.548,.12,IRON)
    s.bar(0,-.369,.12,w-.179,.631,.798,face)
    s.bar(0,-.351,.918,w-.178,.699,.06,BIRCH if key!='tako' else WALNUT)
    s.bar(0,-.062,.894,w-.249,.026,.024,WARM,caps=(True,False))
    s.stop(0,-1.138,w,2.284)
    s.bar(0,-.436,2.748,w-.014,.876,.801,top,caps=(True,False))
    s.bar(0,.014,2.745,w-.06,.048,.051,BRONZE)
    s.bar(0,-.101,2.727,w-.222,.064,.021,WARM)
    if key=='udon':
        _brand(s,key,0,.065,3.139,3.317)
        s.bar(-.982,-.308,2.704,4.35,.056,.044,IRON)
        for i,menu in enumerate(('set_b','w','set_n','v','set_e','set_k')):
            u=-2.799+i*.727
            s.bar(u,-.308,1.823,.705,.087,.881,INK)
            s.face(u,-.26,2.259,.577,.835,'lcd_udon_'+menu)
        _screens(s,key,num,1.829,2.167,-.273,2.387)
        for i in range(33):
            s.bar(-3.395+i*.212,-.0445,.128,.202,.018,.753,'42352E' if i%2 else '392F27')
        s.bar(-1.327,-.216,.978,3.213,.331,.18,STEEL)
        for u in (-2.809,-1.36,.163):
            s.bar(u,-.058,1.158,.03,.026,.324,STEEL)
        s.bar(-1.322,-.057,1.178,2.896,.008,.287,GLASS)
        s.bar(-1.322,-.194,1.469,3.065,.35,.046,STEEL)
    elif key=='tako':
        s.bar(0,.028,2.796,w-.337,.054,.638,'F7EBD3')
        s.bar(0,.056,2.767,w-.3,.087,.065,'A3271C')
        _brand(s,key,0,.098,3.121,2.894)
        _screens(s,key,num,4.135,2.436,-.191,.36)
        _screens(s,key,1,.94,2.231,-.226,-2.562,True)
        for i in range(63):
            s.bar((i-31)*.096,-.038,.151,.047,.037,.714,'956138')
        s.bar(-.539,-.281,2.144,2.009,.026,.034,EDGE)
        for x in (-1.396,.318):
            s.bar(x,-.288,2.178,.014,.014,.57,IRON)
        for i in range(10):
            x=-1.443+.201*i
            s.bar(x,-.28,1.719,.149,.017,.425,'D9A163')
            s.face(x,-.2685,1.93,.134,.395,'print_tag'+str(i))
        # Five ribbed red lanterns, suspended from the lintel in the photograph.
        for i in range(5):
            u=.681+i*.382
            s.post(u,-.214,2.024,.178,.007,IRON)
            s.post(u,-.214,1.705,.332,.081,INK,10)
            for j in range(5):
                radius=(.10,.132,.145,.132,.10)[j]
                s.post(u,-.214,1.718+j*.058,.058,radius,'CE2820',12)
            s.face(u,-.065,1.868,.089,.166,'film_lantern')
    elif key=='kanku':
        _brand(s,key,0,.07,3.13,2.482)
        for t in (-1,1):
            u=t*2.406
            _screens(s,key,num,1.945,3.148,.058,u,t>0)
        # Ecru noren with separately hemmed legs, shallow scalloped lights
        # behind them and an illuminated three-tier ready-made foods case.
        s.bar(0,-.194,2.704,6.87,.033,.044,EDGE)
        for i in range(12):
            u=(i-5.5)*.571
            z=2.182+.014*(i%3)
            s.bar(u,-.194,z,.562,.018,2.704-z,'E6D9BB' if i%3 else 'EEE2C4')
            s.bar(u,-.179,z+.016,.56,.012,.015,'CCB894')
            s.face(u,-.18,z+.229,.113,.113,'film_kanku')
        for i in range(8):
            u=(i-3.5)*.797
            s.post(u,-.47,1.987,.761,.007,IRON)
            s.post(u,-.47,1.946,.056,.069,BRONZE)
            s.post(u,-.47,1.911,.043,.099,('B63928','DAB485','F2DFB3')[i%3],10)
            s.post(u,-.47,1.871,.04,.062,'light:FFE4BD',10)
        _display(s,-1.351,3.613,.978,False)
    else:
        _brand(s,key,.414,.06,3.14,2.948)
        _screens(s,key,num,5.998,2.375,-.207,-.028)
        for j in range(5):
            for i in range(7):
                s.bar((i-3)*1.195,-.045,.15+.145*j,1.188,.023 if (i*5+j)%3 else .046,
                      .139,('DCC2A1','DEC3A2','D6B99B')[(j+2*i)%3])
        s.bar(3.184,-.217,1.722,.782,.051,.221,CREAM)
        for u in (2.883,3.485):
            s.bar(u,-.217,1.943,.016,.02,.805,IRON)
        s.face(3.184,-.185,1.833,.653,.19,'panel_return')
    batch('stall.'+key+'.near',19)
    _register(s,w*.31)
    _condiments(s,w*.211,-.156,.978)
    if key in ('ramen','udon'):
        for i in range(5):
            x=-w*.327+.253*i
            _bowls(s,x,-.571,.978,7+(i*3)%7)
    if key=='tako':
        for i in range(4):
            s.bar(i*.43-.82,-.302,.978,.397,.434,.049,INK)
            for j in range(4):
                for v in (-.36,-.232):
                    s.post(i*.43-1.004+.117*j,v,1.027,.018,.041,'D79547',7)
    _poster(s,key,-w*.427,-.026,1.319,.595)
    s.bar(-w*.427,-.084,.978,.407,.147,.028,BRONZE,caps=(False,True))


def _display(s,u,w,z,cold):
    """Individual shelves, uprights and nested trays behind a clear face."""
    trim=STEEL if cold else BRONZE
    s.bar(u,-.323,z,w,.582,.087,trim)
    for t in (-1,1):
        s.bar(u+t*(w/2-.017),-.068,z+.087,.031,.033,.577,trim,caps=(False,False))
        s.bar(u+t*(w/2-.019),-.313,z+.09,.019,.43,.574,GLASS)
    s.bar(u,-.074,z+.094,w-.06,.008,.564,GLASS)
    for j in range(3):
        base=z+.087+j*.187
        s.bar(u,-.31,base,w-.052,.46,.016,STEEL)
        s.bar(u,-.078,base+.009,w-.045,.023,.024,WHITE if cold else WARM)
        n=max(2,round(w/.311))
        for i in range(n):
            x=u+(i-(n-1)/2)*(w-.142)/n
            s.bar(x,-.291,base+.016,(w-.19)/n-.021,.251,.036,INK)
            s.bar(x,-.299,base+.052,(w-.19)/n-.05,.203,.036,RICE)
            for k in (-1,1):
                s.bar(x+k*.048,-.294,base+.088,.082,.175,.026,
                      ('C76741','DA9A48','BE593D','6B873E','9C5634')[(i+2*j+k)%5])
            s.bar(x,-.149,base+.016,.079,.031,.046,CREAM)
    s.bar(u,-.321,z+.664,w,.576,.045,trim)


RICE = 'F2E4BE'


def _curry():
    """Porcelain mosaic corners with a cream arch and black service return."""
    batch('stall.curry',69)
    s=Front(B+.067,20.762,LEFT)
    # From the entrance the customer sees the order counter and the poster
    # on the tiled corner. From the street the glazed return is visible.
    stop(B,18.17,44.85,22.98)
    stop(B-.064,18.19,B+.31,18.64)
    stop(B-.015,22.403,B+.232,23.001)
    rect(B+.003,18.17,44.85,18.456,0,LOWER,MILK,caps=(False,False))
    rect(44.706,18.456,44.85,22.94,0,LOWER,MILK,caps=(False,False))
    _kitchen(s,4.39,LOWER,TILE)
    rect(B+.237,22.70,44.706,22.916,0,LOWER,MILK,caps=(False,False))
    rect(B+.368,22.888,44.696,22.921,0,.681,'302628')
    for i,x in enumerate((40.99,43.48)):
        bar(x,22.925,1.031,1.617,.036,1.207,IRON)
        bar(x,22.948,1.074,1.52,.021,1.123,'E2CFAB')
        for j in range(19):
            bar(x+(j-9)*.078,22.961,1.082,.014,.012,1.108,'C6AC8A')
        bar(x,22.9705,1.085,1.497,.007,1.105,GLASS)
    _poster(Front(42.23,22.89,BACK),'curry',0,.039,1.547,1.087)
    s.bar(0,-.323,0,4.187,.566,.701,'32292A')
    s.bar(0,-.352,.701,4.187,.662,.263,CREAM)
    s.bar(0,-.341,.964,4.192,.682,.064,'F8ECD3')
    s.bar(0,-.146,2.518,4.336,.297,.491,MILK)
    # The order opening has a shallow curved plaster head.
    for i in range(12):
        a=(i-6)*.315
        b=a+.315
        p=2.504-.057*a*a
        q=2.504-.057*b*b
        kit.quad((*s.pos(a,.015),F2+p),(*s.pos(b,.015),F2+q),
                 (*s.pos(b,.015),F2+2.535),(*s.pos(a,.015),F2+2.535),CREAM)
    for u in (-1.953,1.953):
        s.bar(u,-.095,0,.104,.253,2.62,MILK)
    for x,y,w in ((B+.128,18.415,.444),(B+.216,22.677,.587)):
        bar(x,y,0,.356,w,LOWER,'wall:932923')
        for i in range(1,26):
            bar(x-.181,y,i*.115,.011,w-.005,.006,'C49078')
        for i in (-1.5,-.5,.5,1.5):
            bar(x-.187,y+i*.094,0,.009,.006,LOWER,'B06A51')
    for i in range(4):
        bar(B+.075+i*.096,22.972,.115,.005,.005,2.876,'AC5946')
    # The large corner menu is recessed into the coloured pier.
    _poster(s,'curry',-1.944,.0565,1.521,.896)
    _brand(s,'curry',-.051,.135,2.693,1.593)
    for t in (-1,1):
        s.bar(t*1.212,.093,2.55,.024,.027,.46,INK)
    s.bar(0,.091,2.552,2.43,.028,.027,INK)
    _screens(s,'curry',3,2.106,2.189,-.452,-.077)
    s.bar(1.378,-.336,1.907,.766,.061,.237,'722A20')
    for u in (1.128,1.628):
        s.bar(u,-.336,2.144,.014,.014,LOWER-2.144,IRON)
    s.face(1.378,-.301,2.028,.731,.204,'lit_order')
    s.bar(-1.565,-.509,1.028,.483,.59,.754,IRON)
    for i in range(5):
        s.bar(-1.564,-.187,1.056+.133*i,.496,.062,.029,STEEL)
    s.bar(-1.356,-.193,1.782,.486,.083,.214,INK)
    s.face(-1.356,-.146,1.886,.453,.134,'panel_return_dark')
    _register(s,1.153,-.346,1.028)
    _condiments(s,.324,-.219,1.028)
    for i in range(6):
        s.face(-1.144+.294*i,-.037,.388,.234,.377,'print_curry'+str(i%3))


def _tendon():
    """The southern corner is a single stall with two different openings."""
    batch('stall.tendon',67)
    l,b=CORNER,29.82
    stop(l-.009,b-.009,D,REAR)
    stop(l-.027,33.39,l+.14,33.906)
    rect(l+.009,REAR-.35,D,REAR,0,LEVEL,'wall:B58556')
    rect(l+.012,33.565,l+.174,REAR-.36,0,LEVEL,MILK)
    # Two real front faces. The thick corner pier is shared rather than
    # creating two complete overlapping kitchen modules.
    rect(l+.01,b+.01,l+.851,b+.85,0,3.357,'wall:E0C39B')
    rect(l+.864,b+.02,D-.015,b+.136,0,.995,EDGE)
    rect(l+.019,b+.852,l+.136,33.565,0,.995,EDGE)
    rect(l+.944,b+1.066,D-.12,b+1.21,0,2.824,SINK)
    rect(l+1.521,b+1.21,l+1.664,33.964,0,3.18,STEEL)
    rect(l+1.132,b+1.28,l+1.518,33.914,0,.842,SINK)
    rect(l+1.16,b+.857,D-.12,b+1.024,0,.842,'ADA492')
    # A low return under the canopy conceals the otherwise visible roof void.
    rect(l,b,D,33.6,3.302,HIGH-3.302,LIGHT,caps=(True,False))
    for x in (l+.34,l+1.73,l+3.227):
        dot(x,b+.331,3.302)
    for y in (b+1.52,b+2.818):
        dot(l+.343,y,3.302)
    for primary in (True,False):
        s=Front(l,31.925,LEFT) if primary else Front(80.63,b)
        w=2.296 if primary else 2.965
        offset=-.26 if primary else .148
        s.bar(offset,-.36,.927,w,.716,.066,CREAM)
        for i in range(3):
            u=offset+(i-1)*w/3
            # Chamfered lacquer panels let the brass rails show through.
            a=w/6-.055
            s.bar(u,-.03,.08,a*2+.025,.042,.813,GOLD)
            poly=((-a,.188),(-a+.084,.105),(a-.084,.105),(a,.188),
                  (a,.793),(a-.084,.874),(-a+.084,.874),(-a,.793))
            relief=[(*s.pos(u+v,offset_v),F2+z)
                    for offset_v in (-.004,-.009) for v,z in poly]
            rims=[(j+8,(j+1)%8+8,(j+1)%8,j) for j in range(8)]
            kit.cur.add(relief,[tuple(range(8)),*rims],BLACK)
        s.bar(offset,-.329,2.588,w+.35,.641,.717,'wall:3B302D')
        s.bar(offset,-.044,2.566,w+.346,.081,.042,BRONZE)
        s.bar(offset,-.046,2.617,w+.222,.082,.597,BLACK)
        s.bar(offset,0,2.861,1.979,.032,.139,IRON)
        s.panel(offset,.042,2.932,2.052,.661,'lit_tendon_gold')
        _screens(s,'tendon',3 if primary else 2,w-.08,2.211,-.209,offset)
        if primary:
            _register(s,.071,-.312,.993)
            _condiments(s,-1.132,-.207,.993)
            s.bar(-1.715,-.066,0,.539,.104,2.582,MILK)
            _poster(s,'tendon',-1.703,0,1.5,.671)
            s.bar(-1.432,-.239,0,.092,.477,3.30,'CAAD86')
        else:
            s.bar(2.016,-.185,0,.868,.351,3.302,MILK)
            s.bar(.974,-.296,1.683,.963,.107,.176,CREAM)
            s.face(.974,-.239,1.769,.531,.153,'panel_return')
            for u in (.485,1.417):
                s.bar(u,-.303,.993,.031,.038,.69,STEEL)
            for z in (1.082,1.27,1.47):
                s.bar(.952,-.481,z,.985,.791,.028,STEEL)
            s.bar(-.943,-.302,.993,.283,.126,.409,INK)
            s.face(-.943,-.236,1.196,.247,.377,'print_tendon')
    for face,key in ((Front(l,b+.427,LEFT),'film_beauty_tendon'),
                     (Front(l+.426,b),'film_beauty_tempura')):
        face.bar(0,-.005,.621,.826,.013,1.809,INK)
        face.face(0,.005,1.525,.798,1.752,key)


def _annex():
    batch('stall.nishiya',65)
    stop(D,22.89,END,25.39)
    s=Front(D+.129,24.152,LEFT)
    s.bar(0,-2.19,0,2.415,.174,LOWER,'wall:D3B995',caps=(False,False))
    s.bar(-1.136,-1.088,0,.128,2.123,LOWER,INK,caps=(False,False))
    s.bar(1.176,-1.064,0,.171,2.09,LOWER,INK,caps=(False,False))
    s.bar(0,-.127,2.703,2.382,.275,.307,MILK,caps=(True,False))
    s.bar(-.671,-.39,0,.903,.592,.965,'wall:C6AE8C')
    s.bar(-.671,-.34,.965,.949,.631,.048,BIRCH)
    s.bar(-.669,-.369,1.013,.829,.391,.268,GLASS)
    s.bar(-.669,-.374,1.281,.855,.404,.029,STEEL)
    for i in range(5):
        s.bar(-.948+i*.14,-.295,1.017,.116,.193,.046,RICE)
        s.bar(-.948+i*.14,-.295,1.063,.132,.204,.026,'D3664B' if i%2 else 'DE9E51')
    s.bar(.462,-.339,0,1.271,.641,.352,MAPLE)
    cold=Front(D+.056,23.692,LEFT)
    _display(cold,0,1.261,.352,True)
    s.bar(0,-1.905,0,2.164,.393,.916,IRON)
    s.bar(0,-1.597,2.224,1.852,.095,LOWER-2.224,BIRCH)
    for x in (-.793,-.501,-.209,.083,.375,.667):
        s.bar(x,-1.567,1.298,.284,.014,.947,'DDD3BD')
    _brand(s,'sushi',-.239,.224,2.54,1.992)
    _screens(s,'sushi',3,1.854,2.035,-.138,-.063)
    for u in (-1.084,.64):
        s.bar(u,.198,2.775,.023,.024,LEVEL-.021-2.775,INK)
    _poster(s,'sushi',-.422,-.491,1.573,.454)
    s.bar(-.422,-.477,1.31,.32,.137,.02,STEEL)
    # The patterned boundary column separates the two adjacent counters.
    s.bar(1.071,-.033,0,.295,.238,2.842,MAPLE)
    s.face(1.071,.092,1.409,.249,2.523,'panel_braid')
    stop(D+.022,22.916,D+.289,23.241)

    batch('stall.genki',65)
    s=Front(88.526,20.602,LEFT)
    stop(88.48,18.232,END,22.96)
    rect(83.25,22.914,88.469,22.995,0,LOWER,MATT,caps=(False,False))
    stop(83.25,22.913,88.469,22.996)
    # The right return continues the bronze soffit at the entrance to this bay.
    rect(84.31,18.232,87.91,18.332,.176,2.51,MATT)
    stop(84.31,18.232,87.91,18.332)
    s.bar(0,-1.801,0,4.589,.092,LOWER,SINK,caps=(False,False))
    s.bar(0,-1.465,0,4.536,.472,.938,'metal:96948D')
    s.bar(0,-1.447,1.638,4.432,.401,.045,STEEL)
    for a in (-1,1):
        s.bar(a*2.124,-.943,0,.361,1.782,LOWER,'wall:544739',caps=(False,False))
    s.bar(0,-.385,0,4.20,.62,.127,IRON)
    s.bar(0,-.332,.127,4.11,.646,.789,INK)
    s.bar(0,-.353,.916,4.167,.696,.062,'DACDB2')
    s.bar(0,-.226,2.385,4.394,.443,.623,INK)
    s.bar(0,-.372,2.984,4.381,.621,.025,INK)
    s.face(0,-.004,.522,4.04,.732,'panel_beef')
    _screens(s,'beef',2,1.688,2.056,-.23,0)
    _brand(s,'beef',0,.083,2.521,2.33)
    for t in (-1,1):
        s.bar(1.043*t,.063,2.754,.034,.041,.256,INK)
    _poster(s,'beef',-1.511,-.145,1.654,.66)
    s.bar(-1.511,-.176,.978,.433,.158,.026,IRON)
    s.bar(-1.511,-.164,1.004,.038,.04,.305,IRON)
    _register(s,1.27)
    _condiments(s,-.349,-.145,.978)


def _hanging():
    # Seen from the main walk, each frame is centred on an approach.
    batch('rack.letters',73)
    for x,key,width in ((49.182,'udon',3.064),(57.662,'tako',3.401),
                        (66.407,'kanku',2.838),(73.711,'ramen',2.991),
                        (80.133,'tendon',3.204)):
        h=width/ASPECT[key]
        housing(x,26.563,2.972,width,h,FRONT,'lit_'+key,depth=.084)
        for s in (-1,1):
            bar(x+s*.35*width,26.60,2.97+h*.5,.028,.036,
                3.491-(2.97+h*.5),IRON)


def build():
    for args in RUNS:
        _straight(*args)
    _curry()
    _tendon()
    _annex()
    _hanging()
