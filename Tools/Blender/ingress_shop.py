"""KIX DUTY FREE Arrival Shop North and South, T1 international arrivals, 3F.

The two shops are just beyond immigration, on the wing side of each down
escalator. See the operator's floor plan (slide 30) and the opening notice.
https://kar.or.jp/review/seminar/関西国際空港t1-リノベーション完成報告/
https://www.mlit.go.jp/koku/content/001982331.pdf#page=7
https://rs.kansai-airports.co.jp/notices/2025/02/post-38.html
North's open curved edge, charcoal fascia with blue letters, concentric tile
inlay, wood stock wall, cashier pier, low cases and portrait screen follow
the April 2025 photographs and the operator's arrival photograph.
https://pattayalife.net/archives/73027
https://www.kixdutyfree.jp/en/kansai_airport_terminal_info.html#index_id17
https://www.kansai-airport.or.jp/shop/s170
https://www.kansai-airport.or.jp/shop/s113
The lease lines, fittings, product mix and 12 m modules are estimates.
The opposite hand uses a half-turn of the same fit-out. Prices and dated
advertising are omitted. Signs and packages are redrawn offline.

Local metres. U points right when facing the store from the corridor,
V points into the store from the forward tangent and Z is above 3F.
The host supplies a 12 x 12 m recess ending 46 mm below finished floor,
the full walk surface, and a continuous ceiling.
"""
from math import cos, pi, sin

import kit
from kit import box, duplicate, prototype, quad, sign, tri, tube

F3 = -4.8
STONE = 'floor:AEA9A1'
PORCELAIN = 'floor:EAE6DC'
BAND = 'floor:F3F0E8'
ALLOY = 'metal:B4AFA5'
NICKEL = 'metal:8A8171'
PALE = 'wall:E4E0D7'
OAK = 'wall:996843'
LACQUER = 'E9E4D8'
SMOKE = '2C2A29'
TRIM = 'metal:655849'
WHITE = 'light:FFF7EA'
LED = 'light:FFEAC6'
ASSET = 'ingress.shop.'

# Header, carton and product colours also drive the Cook artwork. Ordered
# by display section. The turquoise end stand appears in both photographs.
STOCK = (
    ('Hennessy',         '332929', '492D22', 'E3BD7A'),
    ('MARTELL',          '302D33', '283453', 'D9BB84'),
    ('CHIVAS REGAL',     '40332D', '783632', 'EDCB90'),
    ('Ballantine’s',     '2B2D33', '28335D', 'EAD8B2'),
    ('JOHNNIE WALKER',   '2A2527', '2B2928', 'DBAA60'),
    ('BRUICHLADDICH',    '2C9BA9', '51C5D1', '163D46'),
    ('WHISKY',           '4B392C', 'C5853F', 'F6D897'),
    ('CHAMPAGNE',        '413931', '484A2D', 'E2CD98'),
    ('TEREA',            '343334', '386B7D', 'FFFFFF'),
    ('MEVIUS',           '2E435F', 'F6F5EA', '305688'),
    ('TOBACCO',          '413B33', 'EAEBE9', '852F31'),
    ('WINE',             '513736', '74333F', 'E9C783'),
    ('Lindt',            '583B31', 'B64035', 'F9DB88'),
    ('GODIVA',           '452D27', 'DEB165', '40261E'),
    ('TOBLERONE',        '5D332B', 'E8C053', '9F242B'),
    ('FERRERO',          '532E22', 'BA8D44', 'F8EED6'),
)


def _box(x,y,z,w,d,h,colour,*,bottom=False,top=True,join=''):
    """Hide bearing faces. F, R, B, L are seen from the shop entrance."""
    if not join:
        box((x,y,z+h*.5),(w,d,h),colour,caps=(bottom,top))
        return
    pts = [(x+a*w/2,y+b*d/2,c) for c in (z,z+h)
           for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    sides = [(i,(i+1)%4,(i+1)%4+4,i+4)
             for i,key in enumerate('FRBL') if key not in join]
    if bottom:
        sides.append((3,2,1,0))
    if top:
        sides.append((4,5,6,7))
    kit.cur.add(pts,sides,colour)


def _art(x,y,z,w,h,normal,key,cell=None):
    sign((x,y,z),w,h,normal,'ingress_'+key)
    if cell is not None:
        # A two-pixel bleed margin on each cell's opaque background.
        i,j = cell%4,cell//4
        a,b = (.013,.053) if key=='lit_shop_headers' else (.03,.023)
        kit.cur.uv[len(kit.cur.f)-1] = [
            ((i+u)/4,1-(j+v)/4) for u,v in
            ((a,1-b),(1-a,1-b),(1-a,b),(a,b))]


def _rot(k,x,y):
    return ((x,y),(-y,x),(-x,-y),(y,-x))[k%4]


def _place(name,locations,draw,far,blocks=()):
    """Use rigid quarter turns, retaining text winding and shared meshes."""
    for k in sorted({t for x,y,t in locations}):
        key = ASSET+name+'.'+str(k)
        prototype(key)
        draw()
        if k:
            kit.cur.v[:] = [(*_rot(k,u,v),z) for u,v,z in kit.cur.v]
        for x,y,t in locations:
            if k!=t:
                continue
            duplicate(key,(x,y,F3),far)
            for a,b,c,d in blocks:
                p,q = _rot(k,a,b)
                r,s = _rot(k,c,d)
                kit.block(x+min(p,r),y+min(q,s),x+max(p,r),y+max(q,s),F3)


def _merchandise(cases,fill):
    """Batch the varied contents per room. Bare cabinets stay instanced."""
    for x,y,k,*args in cases:
        start = len(kit.cur.v)
        fill(*args)
        for i in range(start,len(kit.cur.v)):
            a,b,z = kit.cur.v[i]
            u,v = _rot(k,a,b)
            kit.cur.v[i] = (x+u,y+v,z)


def _flat(a,b,c,d,z,mat,up=True):
    p = ((a,b,z),(c,b,z),(c,d,z),(a,d,z))
    quad(*(p if up else p[::-1]),mat)


# The curved fascia and the tile boundary use the same points. No decal
# overlaps the public hall floor at the acute returns of the white border.
ARC = 5.84
R = 5.68
POOLS = 20
FACETS = 4


def _arc(i,r=R):
    a = pi*(i/(POOLS*FACETS)-.5)
    return r*sin(a),ARC-r*cos(a)


def _floor():
    for i in range(POOLS*FACETS):
        p,q = _arc(i),_arc(i+1)
        quad((p[0],0,0),(q[0],0,0),(*q,0),(*p,0),STONE)
        for r,m in ((R-.87,BAND),(R-.883,NICKEL),(R-1.09,BAND)):
            a,b = _arc(i,r),_arc(i+1,r)
            quad((*p,0),(*q,0),(*b,0),(*a,0),m)
            p,q = a,b
        tri((*p,0),(*q,0),(0,ARC,0),PORCELAIN)
    for s in (-1,1):
        a,b = sorted((s*R,s*6))
        _flat(a,0,b,12,0,STONE)
        for lo,hi,m in ((0,.87,BAND),(.87,.883,NICKEL),(.883,1.09,BAND)):
            a,b = sorted((s*(R-hi),s*(R-lo)))
            _flat(a,ARC,b,12,0,m)
    _flat(1.09-R,ARC,R-1.09,12,0,PORCELAIN)


def _downlight(x,y,z,r=.086):
    tube((x,y,z),(x,y,z-.011),r,'metal:A19A8F',10,caps=(False,True))
    tube((x,y,z-.011),(x,y,z-.022),r*.68,WHITE,10,caps=(False,True))


def _shell(height):
    _floor()
    # Solid returns stop at the host boundary. Leave the whole frontage open.
    for s in (-1,1):
        edge = 'R' if s>0 else 'L'
        _box(s*5.94,5.94,0,.12,11.88,height,'wall:BAB6AF',top=False,join='B')
        _box(s*5.865,2.4,0,.03,4.8,.119,TRIM,join=edge+'B')
        for j in range(1,5):
            _box(s*5.876,j*1.15,.119,.008,.009,height-.119,'8E8A83',top=False,join=edge)
    _box(0,11.94,0,12,.12,height,'wall:A9A59C',top=False)

    h = height-.688
    _flat(-R,ARC,R,11.88,h,PALE,False)
    for s in (-1,1):
        a,b = sorted((s*R,s*5.88))
        _flat(a,ARC,b,11.88,h,PALE,False)
        quad((a,ARC,h),(b,ARC,h),(b,ARC,height),(a,ARC,height),'wall:96918B')
    for i in range(POOLS*FACETS):
        p,q = _arc(i),_arc(i+1)
        tri((0,ARC,h),(*q,h),(*p,h),PALE)
        for a,b,m in ((h,h+.018,ALLOY),(height-.084,height-.048,TRIM),
                      (height-.048,height,SMOKE)):
            quad((*p,a),(*q,a),(*q,b),(*p,b),m)
        # Each pool of light has a continuous image round the bend. The
        # logo is part of the surface. There is no opaque plane behind it.
        if i<2*FACETS or i>=(POOLS-2)*FACETS:
            # The unlit returns face the wall, not the approach lane.
            quad((*p,h+.018),(*q,h+.018),(*q,height-.084),(*p,height-.084),
                 'wall:595754')
            continue
        has_logo = 7*FACETS<=i<10*FACETS
        span = FACETS*(3 if has_logo else 1)
        u = (i-7*FACETS if has_logo else i%FACETS)/span
        v = u+1/span
        kit.cur.uv[len(kit.cur.f)] = [(u,0),(v,0),(v,1),(u,1)]
        m = 'lit_shop_logo' if has_logo else 'panel_shop_wash'
        quad((*p,h+.018),(*q,h+.018),(*q,height-.084),(*p,height-.084),
             'sign:ingress_'+m)
    # Recessed lamps, square air inlets and trim rings inside the cornice.
    for j in range(2,POOLS-2):
        x,y = _arc((j+.5)*FACETS,R+.09)
        _downlight(x,y,height,.068)
    for y,n in ((1.32,3),(3.2,5),(5.1,5),(7.1,5),(9.1,5),(10.93,5)):
        for i in range(n):
            _downlight((i-(n-1)/2)*2.14,y,h)
    for x in (-3.23,3.23):
        for y in (4.12,8.04):
            _box(x,y,h-.014,.382,.382,.014,'metal:A6A09A',bottom=True,top=False)
            _box(x,y,h-.018,.348,.348,.004,'786F67',bottom=True,top=False)
            for i in range(7):
                _box(x,y+(i-3)*.045,h-.022,.328,.014,.004,ALLOY,bottom=True,top=False)


def _veneer(height):
    # Framed timber along all three stock walls with the cashier at centre.
    h = height-.688
    _box(0,11.739,0,11.76,.282,h,OAK,top=False,join='BLR')
    for s in (-1,1):
        end = 'BR' if s>0 else 'BL'
        _box(5.744*s,8.199,0,.272,6.798,h,OAK,top=False,join=end)
        _box(5.267*s,11.301,0,.682,.594,h,'wall:805538',top=False,join=end)
        # Only the shelf outside the curved soffit needs a top. Scribe it
        # to the actual chords, including the last partial chord.
        x,y = R,ARC
        for i in range(1,POOLS*FACETS//2):
            a,b = _arc(i)
            u = max(5.608,-a)
            v = y+(b-y)*(x-u)/(x+a)
            p = ((s*x,y,h),(s*u,v,h),(s*5.88,v,h),(s*5.88,y,h))
            quad(*(p if s>0 else p[::-1]),OAK)
            x,y = u,v
            if x==5.608:
                break
        a,b = sorted((5.608*s,5.88*s))
        _flat(a,4.8,b,y,h,OAK)
    for i in range(27):
        x = (i-13)*.425
        if .9<abs(x)<4.91:
            _box(x,11.594,2.355,.008,.008,h-2.355,'75472B',top=False,join='B')
    _box(0,11.372,0,1.744,.452,h,'wall:845235',top=False,join='B')
    for j in range(17):
        _box((j-8)*.098,11.141,.128,.012,.01,h-.582,'6A452C',join='B')
    _box(0,11.1125,h-.447,1.643,.067,.428,'805335',bottom=True,join='B')
    _art(0,11.075,h-.233,1.56,.39,(0,-1),'lit_shop_cashier')
    _box(0,11.125,0,1.742,.042,.128,TRIM,join='B')


def _bay(w):
    """One back wall fixture. The reference plane is its front edge."""
    _box(0,.304,0,w-.038,.55,.093,NICKEL,top=False)
    _box(0,.298,.093,w,.566,.269,'815734',bottom=True)
    for s in (-1,1):
        x=s*(w/2-.02)
        _box(x,.292,.362,.04,.581,1.762,TRIM,top=False)
        _box(x,-.006,.403,.014,.015,1.695,ALLOY,join='B')
    _box(0,.555,.362,w-.08,.048,1.762,'634839',top=False,join='LR')
    for j in range(5):
        z = .362+j*.35
        _box(0,.26475,z,w-.08,.5325,.033,LACQUER,bottom=j!=0,join='BLR')
        _box(0,-.007,z+.008,w-.097,.011,.016,ALLOY,bottom=True,join='B')
        if j:
            _box(0,.032,z-.009,w-.143,.024,.009,LED,bottom=True,top=False)
    _box(0,.287,2.124,w,.585,.312,SMOKE,bottom=True)
    _box(0,.261,2.436,w+.005,.639,.031,NICKEL)
    _box(0,.022,2.112,w-.096,.038,.012,LED,bottom=True,top=False)


def _gondola():
    """Low double-sided shelving with an illuminated narrow end."""
    _box(0,0,0,.934,2.014,.091,NICKEL,top=False)
    _box(0,0,.091,1.004,2.076,.067,LACQUER,bottom=True)
    _box(0,0,.158,.09,1.96,1.174,'8C785F',top=False,join='FB')
    for y in (-1.007,1.007):
        _box(0,y,.158,1.004,.054,1.174,'96785A',top=False)
    for s in (-1,1):
        for z in (.518,.91):
            _box(s*.27,0,z,.45,1.952,.036,LACQUER,bottom=True,join='L' if s>0 else 'R')
            _box(s*.489,0,z-.012,.012,1.947,.012,LED,bottom=True,top=False)
        _box(s*.495,0,.158,.016,1.968,.016,TRIM)
    _box(0,0,1.332,1.004,2.076,.187,'594838',bottom=True,top=False)
    _box(0,0,1.519,1.023,2.084,.033,ALLOY,bottom=True)


def _portrait(height):
    # Portrait panel recessed in the right pier, with an underside vent.
    _box(0,0,0,1.156,.626,.121,SMOKE)
    _box(0,0,.121,1.165,.632,height-.809,'wall:9D9B97',top=False)
    _box(0,-.34,.697,.846,.048,1.584,'metal:494643',bottom=True,join='B')
    _box(0,-.371,.717,.818,.014,1.536,'16181A',bottom=True,join='B')
    _art(0,-.38,1.531,.771,1.369,(0,-1),'lcd_shop_portrait')
    _box(0,-.389,.774,.69,.022,.061,'323435',bottom=True,join='B')
    for i in range(9):
        _box((i-4)*.068,-.402,.775,.047,.004,.019,'121318',bottom=True,join='B')


def _cashdesk():
    _box(0,0,0,2.768,.823,.108,NICKEL,top=False)
    _box(0,0,.108,2.86,.866,.819,'wall:B48A68',bottom=True,top=False)
    _box(0,0,.927,2.947,.948,.074,'F3EBDD',bottom=True)
    for x in (-.716,.716):
        _box(x,0,1.001,.336,.231,.031,SMOKE)
        _box(x,.039,1.032,.092,.075,.243,TRIM)
        _box(x,-.008,1.193,.432,.086,.262,SMOKE,bottom=True)
        _art(x,-.054,1.324,.403,.228,(0,-1),'lcd_shop_pos')
        _box(x-.335,-.154,1.001,.139,.211,.099,'32353A')
        _box(x-.335,-.158,1.1,.113,.131,.009,'1A2738')
        _box(x-.335,-.222,1.109,.075,.008,.004,'light:75BBA6')
        _box(x+.354,.047,1.001,.211,.261,.184,'343335')
        _box(x+.354,-.087,1.126,.16,.007,.016,'111313',bottom=True,join='B')
        _box(x+.354,-.103,1.13,.111,.027,.003,'F1EEE0',bottom=True)
    for j in range(17):
        _box((j-8)*.162,-.44,.132,.026,.014,.746,'8B6747',bottom=True,top=False,join='B')
    _box(0,-.442,.878,2.721,.018,.018,LED,bottom=True,join='B')


def _carton(x,y,z,k,w,d,h,index):
    # The printed board IS the front, even on the smallest packs. No hidden
    # panel or duplicate artwork to compete with it when the aisle recedes.
    a,b = _rot(k,0,-1)
    u,v = _rot(k,1,0)
    p = [(x+u*i+a*j,y+v*i+b*j,z+t) for t in (0,h)
         for i,j in ((-w/2,d/2),(w/2,d/2),(w/2,-d/2),(-w/2,-d/2))]
    kit.cur.add(p,[(4,5,6,7),(1,2,6,5),(2,3,7,6),(3,0,4,7)],STOCK[index][2])
    _art(x+a*d/2,y+b*d/2,z+h/2,w,h,(a,b),'print_shop_cartons',index)


def _bottle(x,y,z,k,index,variation):
    # Replace two mid-body facets by the wrap. There is no flat, floating
    # label in front of the glass when looking across the bottles edge-on.
    n = 8
    r = .043+.004*(variation%3)
    h = .277+.012*(variation%3)
    profile = ((r,0),(r,h-.111),(.022,h-.073),(.018,h-.036),(.018,h))
    directions = [(sin(2*pi*i/n+k*pi/2),-cos(2*pi*i/n+k*pi/2)) for i in range(n)]
    pts = [(x+dx*radius,y+dy*radius,z+offset)
           for radius,offset in profile for dx,dy in directions]
    def side(j,i):
        return j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i
    faces = [side(j,i) for j in range(3) for i in range(n) if j or i not in (0,n-1)]
    colour = ('743F1F','57391F','443128','493027')[variation%4]
    if index in (5,7,11):
        colour = ('2B3631','2B2F28','2A3338')[variation%3]
    caps = [side(3,i) for i in range(n)]+[tuple(range(4*n,5*n))]
    kit.cur.add(pts,faces+caps,colour,len(faces)+n)
    kit.cur.m[-len(caps):] = [ALLOY if variation%3 else TRIM]*len(caps)
    for i,u0,u1 in ((n-1,.03,.5),(0,.5,.97)):
        a,b,c,d = [pts[j] for j in side(0,i)]
        p,q = (*a[:2],z+.046),(*b[:2],z+.046)
        t,u = (*a[:2],z+.151),(*b[:2],z+.151)
        quad(a,b,q,p,colour)
        quad(t,u,c,d,colour)
        kit.cur.uv[len(kit.cur.f)] = [
            ((index%4+du)/4,1-(index//4+dv)/4)
            for du,dv in ((u0,.977),(u1,.977),(u1,.023),(u0,.023))]
        quad(p,q,u,t,'sign:ingress_print_shop_cartons')


def _stock(x,y,z,k,width,count,index,bottles=False):
    pitch = width/count
    for i in range(count):
        u,v = _rot(k,pitch*(i-(count-1)/2),.008*((i//2)%2))
        if bottles:
            _bottle(x+u,y+v,z,k,index,i//3+index)
        else:
            h = (.218 if 8<=index<=10 else .238)+.021*((index+i//3)%3)
            _carton(x+u,y+v,z,k,min(.20,pitch*.937),.142,h,index)


def _bay_stock(index,w):
    _art(0,-.009,2.28,w-.066,.295,(0,-1),'lit_shop_headers',index)
    for j in range(5):
        bottles = j==2 and (index<8 or index==11)
        _stock(0,.142,.395+j*.35,0,w-.15,round(w/.19)+bottles,index,bottles)


def _case_stock(index,poster):
    for s in (-1,1):
        _art(s*.506,0,1.424,1.716,.164,(s,0),'lit_shop_headers',index)
        for j,z in enumerate((.158,.554,.946)):
            _stock(s*.329,0,z,s,1.89,12,index,j==2 and index in (3,4,6))
    for k in (-1,1):
        if k==1 or index not in (6,3):
            _art(0,k*1.036,.746,.9,1.117,(0,k),'print_shop_end')
            a,b = poster%2,poster//2
            kit.cur.uv[len(kit.cur.f)-1] = [
                ((a+u)/2,1-(b+v)/2) for u,v in
                ((.019,.98),(.981,.98),(.981,.02),(.019,.02))]
        _art(0,k*1.042,1.424,.918,.164,(0,k),'lit_shop_headers',index)


def _endcap(index):
    # The two freestanding oak units have short projecting end shelves.
    # A single small screen is embedded in the higher shelf of the inner one.
    _box(0,-1.157,0,.929,.231,.094,NICKEL,top=False)
    for j in range(3):
        z = .094+j*.385
        back = -1.034 if j else -1.038
        _box(0,(back-1.3025)/2,z,.968,1.3025+back,.034,'C19C77',bottom=True,join='B')
        _box(0,-1.287,z+.034,.931,.017,.013,TRIM)
        if j<2 or index==6:
            _stock(0,-1.189,z+.034,0,.876,5,index,index==6 and j==1)
    if index==3:
        _box(0,-1.113,.898,.847,.138,.42,SMOKE)
        _art(0,-1.185,1.108,.786,.373,(0,-1),'lcd_shop_malt')


def _hero():
    # Turquoise three-tier whisky feature with chrome returns and a low
    # black plinth. Its silhouette is distinct from both wooden gondolas.
    _box(0,0,0,1.221,.836,.099,NICKEL,top=False)
    _box(0,0,.099,1.294,.883,.067,'2C2F2F',bottom=True)
    _box(0,0,.166,1.205,.168,1.278,'3DA8B5',top=False,join='LR')
    for s in (-1,1):
        _box(s*.625,0,.166,.045,.879,1.278,'metal:76B8BD',top=False)
    for z in (.54,.956):
        for s in (-1,1):
            _box(0,s*.25875,z,1.205,.3495,.048,'4EB9BE',bottom=True,join='LR'+('F' if s>0 else 'B'))
            _box(0,s*.44,z+.012,1.191,.013,.025,'C53932',bottom=True,join='F' if s>0 else 'B')
            _box(0,s*.413,z-.012,1.182,.022,.012,LED,bottom=True,top=False)
    _box(0,0,1.444,1.297,.889,.208,'305355',bottom=True,top=False)
    _box(0,0,1.652,1.312,.903,.022,ALLOY,bottom=True)
    for s in (-1,1):
        _art(0,s*.448,1.548,1.246,.178,(0,s),'lit_shop_headers',5)
        _art(s*.652,0,1.548,.821,.178,(s,0),'lit_shop_headers',5)
        _box(s*.653,0,.368,.011,.639,.879,TRIM,bottom=True,join='L' if s>0 else 'R')
        _art(s*.66,0,.808,.605,.845,(s,0),'print_shop_cartons',5)


def _hero_stock():
    for k,s in ((0,-1),(2,1)):
        for j,z in enumerate((.166,.588,1.004)):
            _stock(0,s*.299,z,k,1.129,7,5,j!=2)


def _low():
    # The low outer gift case visible on the right.
    _box(0,0,0,1.38,.776,.092,NICKEL,top=False)
    _box(0,0,.092,1.491,.845,.062,SMOKE,bottom=True)
    _box(0,0,.154,1.345,.092,.934,'282727',top=False,join='LR')
    for s in (-1,1):
        _box(s*.709,0,.154,.073,.845,.934,'4B3731',top=False)
        _box(0,s*.2305,.586,1.345,.369,.041,NICKEL,bottom=True,join='LR'+('F' if s>0 else 'B'))
        for z in (.586,1.088):
            _box(0,s*.383,z-.011,1.313,.034,.011,LED,bottom=True,top=False)
    _box(0,0,1.088,1.5,.86,.076,SMOKE,bottom=True)
    _box(0,0,1.164,1.451,.827,.012,NICKEL)


def _low_stock():
    for k,s in ((0,-1),(2,1)):
        for i in range(4):
            x = (i-1.5)*.318
            _stock(x,s*.253,.154,k,.3,2,(1,5,3,13)[i])
            _stock(x,s*.253,.627,k,.3,2,(5,3,12,15)[i])


def build(north_x,south_x,center_y,ceiling=3.58):
    """Place both complete shops. X is the aisle boundary, not the centre."""
    assert 3.37<=ceiling<=4.
    def pair(u=0,v=0,k=0):
        return [(north_x-v,center_y+u,(1+k)%4),
                (south_x+v,center_y-u,(3+k)%4)]

    _place('shell',pair(),lambda:_shell(ceiling),123,
           ((-6,0,-5.85,11.88),(5.85,0,6,11.88),(-6,11.88,6,12)))
    _place('veneer',pair(),lambda:_veneer(ceiling),84,
           ((-5.85,11.598,5.85,11.88),(-5.85,4.8,-5.608,11.598),
            (5.608,4.8,5.85,11.598),(-.872,11.104,.872,11.598),
            (-5.608,11.004,-4.926,11.598),(4.926,11.004,5.608,11.598)))
    _place('portrait',pair(4.77,4.32),lambda:_portrait(ceiling),69,
           ((-.583,-.405,.583,.316),))
    _place('pos',pair(0,9.53),_cashdesk,56,((-1.474,-.474,1.474,.474),))

    # No obstacle on the shared centre line (V 0..9). The cross aisle at
    # V=5.25 continues past the open end of every forward display.
    # The two outside rear headers and the end returns of the side bays
    # have a 55 mm reveal at the corners so the lettering stays uncovered.
    rear,side = [],[]
    for u,index in zip((-4.246,-2.911,-1.576,1.576,2.911,4.246),(0,1,2,10,9,8)):
        rear.append((u,11.013,0,index,1.325))
    for s,series in ((-1,(6,4,3,11)),(1,(15,12,13,14))):
        for i,index in enumerate(series):
            side.append((s*5.023,5.624+1.536*i,-s,index,1.526))
    for bays in (rear,side):
        w = bays[0][-1]
        _place('bay',[p for u,v,k,_,_ in bays for p in pair(u,v,k)],lambda:_bay(w),68,
               ((-w/2-.004,-.061,w/2+.004,.585),))
    _place('stock',pair(),lambda:_merchandise(rear+side,_bay_stock),31)

    islands = ((-3.665,3.48,0,6,0),(-1.44,2.93,0,3,0),
               (-3.665,7.0,0,7,1),(-1.44,7.0,0,4,0),(1.44,7.0,0,10,2),(3.665,7.0,0,9,3))
    _place('case',[p for u,v,k,_,_ in islands for p in pair(u,v,k)],_gondola,61,
           ((-.512,-1.043,.512,1.043),))
    _place('caseGoods',pair(),lambda:_merchandise(islands,_case_stock),32)
    for u,v,k,index,_ in islands[:2]:
        _place('end.'+str(index),pair(u,v,k),lambda:_endcap(index),43,
               ((-.484,-1.303,.484,-1.043),))
    _place('turquoise',pair(1.495,2.125),_hero,60,((-.66,-.452,.66,.452),))
    _place('whisky',pair(1.495,2.125),_hero_stock,28)
    _place('gifts',pair(3.62,2.932),_low,55,((-.75,-.43,.75,.43),))
    _place('giftPacks',pair(3.62,2.932),_low_stock,28)
