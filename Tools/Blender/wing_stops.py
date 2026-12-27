"""Public level 2 in the T1 piers. Metres, +X south, +Y towards the glazing.

The four KIX Duty Free businesses are distinct from the district in the main
building. Merchandise families and side of the shuttle come from the T1
operator directory and individual shop records:
https://www.kixdutyfree.jp/en/kansai_airport_terminal_info.html
https://www.kansai-airport.or.jp/shop/s034  /shop/s138 (north)
https://www.kansai-airport.or.jp/shop/s033  /shop/s037 (south)
The official s033 photo shows a round shop on the south side. The pale
three-bay frontage facing 101–103 is visible at:
https://www.klook.com/en-US/blog/get-osaka-metro-pass/ (ryeqo1jjfs41nym3znjy.jpg)
These set the intermediate stores' accent colours and the sign arrangement. Exact footprints, lighting, stock
and checkouts are fitted to the existing stations. No flight-specific
opening, pricing, exclusive concession or dated stock list is implied.

The June 2025 maps show prayer locations between 15/16 and near gate 19:
https://fooddiversity.today/en/article_1412.html
https://www.kansai-airport.or.jp/service/other/prayer-room
https://www.kansai-airport.or.jp/taxonomy/term/4756 (16 and 19)
The stable wingPrayer15 route ID refers to the 15/16 bay. Its public
name follows the operator's gate 16 designation.
The sex-separated wash areas and cubbies reuse the airport fittings in
amenities_prayer. The airside partitions and number of seats are estimated.
The gate-facing marker is an additional modelling aid. An existing column
hides the header from the gate, so the side uses the T1 prayer pictogram.

Gate 28, airport-supplied photo, Nov 2024 (tips_v101_01.jpg):
https://vacationstyle.hgvc.co.jp/article/travel-tips/vol101/
https://www.kansai-airport.or.jp/spot/childkidscorner/13481
https://aas-dutyfree.blogspot.com/2016/03/blog-post_29.html (earlier layout)
The foam ring, drawers, soft shapes, dark monitor and notice sit beside
the apron window. The exact bay is adjusted to keep both aisles free.
The rear equipment panels are inferred. No second screen or unverified
sign is placed on the back of either the pedestal or the notice board.
"""
from math import sin, cos, pi, radians, ceil, degrees, atan2, hypot
import kit
from kit import batch, box, block, duplicate, prototype, sign, spot, tube
from airside import F
from amenities_shell import rounded, fixture
from amenities_prayer import _ablution, _cubby

BRUSH = 'metal:ABACA9'
ALLOY = 'metal:CECFCA'
GOLD = 'metal:C1A276'
STEEL = 'metal:66696A'
STONE = 'wall:E5E2DB'
CREAM = 'F3F1E9'
INK = '272C34'
OAK = 'B18761'
DARK = '765238'
WHITE = 'light:FFF7EC'
WARM = 'light:FFEBCE'
BASE = F+.009
FACE = (0, 1)

# id, floor centre X, rear Y, width, depth, cabinet groups.
# At the station serving the southern tip the gate 37 queue runs along the
# liner. Here the narrower counter sits in front of the return stair instead.
SHOPS = (
    ('NorthMid', -438.5, 88.79, 13.5, 6.86, 'cwbmctbwm'),
    ('SouthMid', 404.72, 88.79, 13.74, 6.73, 'bmcwbtmwc'),
    ('NorthEnd', -722.96, 88.79, 11.54, 6.40, 'ctmwcmt'),
    ('SouthEnd', 742.21, 93.25, 17.40, 4.23, 'tmbwcjbtwcmt'),
)
# Perimeter cases: cosmetics, whisky, boxed gifts, skincare and tobacco.
COLORS = {
    'c': ('E4C4C6','F2D7C7','312834','D8B593','992D3A','F3ECE6'),
    'w': ('92582B','703B18','6A3920','4F5342','B97634','453531'),
    'b': ('F1E2B7','ABBA8E','768EA6','964736','F6F0DB','D19255'),
    'm': ('7B9893','37505C','FAF5ED','DCCFC4','C0D8EB','E6B197'),
    't': ('EFEFE8','3A576D','E0C6A1','E7E6DB','29394F','247780'),
}
BAY = 1.296


def _base(x, y, width, depth, height, paint, z=BASE, face_pad=0):
    """Solid item with its own floor-level walking boundary."""
    box((x,y,z+height/2),(width,depth,height),paint,caps=(False,True))
    block(x-width*.5,y-depth*.5,x+width*.5,y+depth*.5+face_pad,F)


def _label(x, y, h, width, depth, key, face=FACE):
    sign((x,y,BASE+h),width,depth,face,'wstop_'+key)


def _puck(x,y,z):
    tube((x,y,z-.034),(x,y,z),.080,ALLOY,12,caps=(True,False))
    tube((x,y,z-.038),(x,y,z-.034),.061,WHITE,12,caps=(True,False))


def _turn(x, y, z, width, depth, height, radius, paint, segments=6):
    """Thin extruded rounded plan, with a flat front for the flush letters."""
    rim=[]
    for i,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        r=radius if b>0 else min(radius,.165)
        for j in range(segments+1):
            angle=(i+j/segments)*pi/2
            rim.append((x+a*(width/2-r)+r*cos(angle),
                        y+b*(depth/2-r)+r*sin(angle)))
    n=len(rim)
    edges=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    faces=edges+[tuple(reversed(range(n))),tuple(range(n,2*n))]
    kit.cur.add([(u,v,t) for t in (z,z+height) for u,v in rim],faces,paint)


def _bottle(x,y,z,r,h,paint,band,cap):
    # Broad shoulder and a narrow neck, a wrap label and metal cap. Each
    # band shares a ring with the adjacent one, no coplanar decal.
    n=9
    rings=((0,.93),(.056,1),(.146,1),(.495,1),(.604,1),
           (.694,.47),(.866,.41),(.872,.46),(1,.46))
    pts=[[(x+r*k*cos(i*2*pi/n),y+r*k*sin(i*2*pi/n),z+h*t)
          for i in range(n)] for t,k in rings]
    faces=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    for a,b,m in zip(pts,pts[1:],(paint,paint,band,paint,paint,paint,cap,cap)):
        kit.cur.add(a+b,faces,m,n)
    kit.cur.add(pts[-1],[tuple(range(n))],cap)


def _stock(x,y,z,kind,variant,rows=4,width=BAY-.12):
    """Stock stands directly on the shelves. All coordinates prototype-local."""
    colors=COLORS[kind]
    for row in range(rows):
        h=z+row*.364
        pick=(row*3+variant*2+(row==2))%6
        n={'w':7,'b':4,'m':7,'c':6,'t':5}[kind]+(row+variant)%2
        for j in range(n):
            p=x+(j+.5-n/2)*width/n
            q=y+.011*((variant+j+row)%3)
            s=(pick+j//3)%6
            col=colors[s]
            accent=(CREAM,GOLD,INK,ALLOY)[(s+row)%4]
            hh=.211+.018*((row+variant+j//3)%5)
            if kind=='w' and (row+j+variant)%5!=2:
                _bottle(p,q,h,.056,hh+.043,col,accent,
                        (INK,GOLD,'9E3837')[(row+j)%3])
            elif kind in 'cm' and (row+j//3+variant)%3==1:
                w=.082 if kind=='c' else .077
                box((p,q,h+hh*.335),(w,w,hh*.67),col,caps=(False,True))
                box((p,q,h+hh*.835),(w*.81,w*.81,hh*.33),accent,caps=(False,True))
                box((p,q+w*.5+.001,h+hh*.42),(.057,.002,.039),'F5EEDF')
            else:
                w=width/n*.89
                d=.163 if kind in 'bt' else .105
                if kind=='b':
                    hh=.122+.014*((row+j+variant)%4)
                elif kind=='t':
                    hh=.137
                for a in range(2 if kind in 'bt' else 1):
                    base=h+a*hh
                    box((p,q,base+hh*.5),(w,d,hh),col,caps=(False,True))
                    box((p,q+d*.5+.0014,base+hh*.54),
                        (w*.66,.0028,hh*.33),accent)
                    box((p,q+d*.5+.0034,base+hh*.51),
                        (w*.43,.0012,hh*.066),col)


def _jewels():
    """The southern tip outlet lists jewellery in addition to the shared ranges."""
    for j in range(4):
        z=.414+j*.364
        for i in range(4):
            x=(i-1.5)*.282
            # Slim felt stands and a chain modelled against the fabric.
            felt=('30394A','413430','25474C','816D56')[(i+j)%4]
            metal=GOLD if (j+2*i)%3 else ALLOY
            box((x,.047,z+.011),(.228,.202,.022),felt)
            box((x,.055,z+.153),(.198,.052,.262),felt)
            u=.145+.010*((j+i)%4)
            for t in (-1,1):
                points=[(x+t*dx,y,z+h) for dx,y,h in
                        ((.073,.079,.276),(.061,.086,.210),(.039,.086,u+.018),(0,.086,u))]
                for a,b in zip(points,points[1:]):
                    tube(a,b,.004,metal,5,caps=(False,False))
            tube((x,.082,z+u-.017),(x,.094,z+u-.017),.019,metal,8)
            tube((x,.094,z+u-.017),(x,.097,z+u-.017),.012,
                 ('EAE8D3','61ACB2','AB5364','8EAC72')[(i+j)%4],7)
    box((0,.289,1.148),(1.212,.005,1.421),'glass:ADCAD0')
    for t in (-1,1):
        box((t*.613,.287,1.148),(.014,.010,1.424),ALLOY)
        for h in (.435,1.844):
            box((t*.613,.277,h),(.021,.030,.047),ALLOY)


def _cabinet(kind,variant):
    # A single module at origin. The front faces +Y.
    ash=(OAK,DARK)[variant] if kind not in ('c','m') else ('C9BBB0','9C9188')[variant]
    box((0,-.198,1.315),(BAY-.004,.051,2.63),ash,caps=(False,True))
    box((0,.039,.197),(BAY-.006,.472,.394),ash,caps=(False,True))
    for t in (-1,1):
        box((t*(BAY/2-.019),.035,1.502),(.03,.411,2.216),ash)
        box((t*(BAY/2-.019),.243,1.502),(.03,.005,2.214),GOLD)
        box((t*.316,.279,.225),(.619,.009,.277),'A67D55')
        box((t*.038,.287,.283),(.024,.011,.028),GOLD)
    for j in range(5):
        h=.414+.364*j
        box((0,.05,h-.01),(1.233,.438,.02),'E7D5BB')
        box((0,.272,h-.014),(1.23,.006,.032),GOLD)
        if j:
            box((0,.216,h-.026),(1.188,.031,.012),WARM)
        if j<4:
            for k in range(3):
                box(((k-1)*.356,.278,h-.018),(.074,.006,.032),'F7F0DA')
    # Cabinets extend above the merchandise to a separate category blade.
    box((0,.034,2.233),(BAY-.066,.382,.704),ash)
    box((0,.229,2.244),(1.181,.009,.276),INK)
    sign((0,.234,2.244),1.173,.262,FACE,'wstop_panel_'+kind)
    if kind=='j':
        _jewels()
    else:
        _stock(0,.095,.414,kind,variant)


def _case(x,y,kind,variant):
    key='wstop.case.'+kind+str(variant)
    if key not in kit._meshes:
        old=kit.cur
        prototype(key)
        _cabinet(kind,variant)
        kit.cur=old
    duplicate(key,(x,y,BASE),53)
    block(x-BAY*.5,y-.225,x+BAY*.5,y+.293,F)


def _gondola(x,y,kind,variant):
    """Two-sided low showcase, with merchandise actually turned on the return."""
    key='wstop.island.'+kind+str(variant)
    if key not in kit._meshes:
        old=kit.cur
        prototype(key)
        rounded(0,0,0,1.437,.886,.095,.072,STEEL)
        rounded(0,0,.095,1.527,.964,.26,.044,OAK if variant else DARK)
        box((0,0,.812),(1.414,.128,.914),OAK)
        for t in (1,-1):
            start=len(kit.cur.v)
            for j in range(3):
                h=.382+.364*j
                box((0,.255,h-.013),(1.414,.382,.026),CREAM)
                box((0,.451,h-.018),(1.416,.01,.042),GOLD)
            _stock(0,.299,.382,kind,variant+(t==-1),3,1.37)
            if t<0:
                kit.cur.v[start:]=[(-a,-b,c)for a,b,c in kit.cur.v[start:]]
        box((0,0,1.33875),(1.38,.112,.1395),OAK)
        box((0,0,1.492),(1.49,.214,.167),INK)
        for t in (-1,1):
            box((0,t*.11,1.494),(1.368,.006,.018),GOLD)
        kit.cur=old
    duplicate(key,(x,y,BASE),48)
    block(x-.765,y-.483,x+.765,y+.483,F)


def _till(x,y,hand):
    # Open ends and a side return. The payment device points at the passenger.
    box((x,y,BASE+.058),(1.466,.771,.116),STEEL,caps=(False,True))
    block(x-.744,y-.395,x+.744,y+.405,F)
    rounded(x,y,BASE+.116,1.48,.779,.836,.036,DARK)
    for j in range(18):
        box((x+(j-8.5)*.072,y+.396,BASE+.519),(.053,.014,.69),OAK)
    rounded(x,y,BASE+.952,1.486,.785,.055,.027,CREAM)
    box((x+.34*hand,y,BASE+1.101),(.166,.139,.188),STEEL)
    rounded(x+.34*hand,y,BASE+1.007,.283,.178,.017,.01,INK)
    box((x+.34*hand,y,BASE+1.274),(.381,.069,.251),INK)
    box((x+.34*hand,y+.035,BASE+1.279),(.335,.003,.189),'374C54')
    x-=.282*hand
    rounded(x,y+.153,BASE+1.007,.157,.214,.06,.016,INK)
    box((x,y+.153,BASE+1.068),(.118,.154,.002),'52616B')
    for j in range(4):
        box((x-.046+.031*j,y+.196,BASE+1.069),(.02,.026,.003),STEEL)


# Each layout has a free centre passage from the pier aisle to the back cases.
# Offsets are in metres along the frontage, independent of module repetition.
ISLANDS={
    'NorthMid': ((-4.07,'w'),(-1.59,'b'),(2.13,'c')),
    'SouthMid': ((-2.06,'w'),(1.86,'m'),(4.64,'b')),
    'NorthEnd': ((-3.50,'t'),(1.18,'c')),
    'SouthEnd': ((-5.40,'b'),(-2.16,'w'),(2.16,'m')),
}


def _north_mid(x,front,w):
    """The signed view toward 101–103 shows three bays, smaller blue
    identities and a ribbed upper cornice with the separately lit title."""
    edge='D6D5CA'
    for dx in (-6.49,-2.23,2.23,6.49):
        u=x+dx
        box((u,front-.164,BASE+1.348),(.209,.256,2.696),edge)
        box((u,front-.026,BASE+1.368),(.143,.024,2.634),ALLOY)
        box((u,front-.158,BASE+.065),(.224,.286,.13),BRUSH)
        block(u-.113,front-.302,u+.113,front-.010,F)
    for dx in (-4.36,0,4.36):
        box((x+dx,front-.022,BASE+2.638),(4.018,.086,.118),ALLOY)
        box((x+dx,front+.023,BASE+2.619),(3.992,.006,.041),'light:C7D7FF')
        _label(x+dx,front+.003,2.951,1.366,.306,'panel_blue')
    for t in (-1,1):
        u=x+t*5.928
        # Fixed display returns on both sides of the open shutter.
        box((u,front-.093,BASE+1.286),(.893,.012,2.57),'glass:A9C6D5')
        box((u-t*.45,front-.093,BASE+1.286),(.036,.055,2.57),ALLOY)
        for h in (.042,2.511):
            box((u,front-.093,BASE+h),(.913,.073,.080),BRUSH)
        block(u-.470,front-.131,u+.470,front-.055,F)
    # The upper cornice continues past the three entrance headings.
    box((x,front+.027,BASE+3.297),(w-.132,.061,.372),'C0C6BD')
    for j in range(8):
        box((x,front+.066,BASE+3.142+.045*j),(w-.148,.021,.016),ALLOY)
    for u in (x-4.405,x+4.405):
        box((u,front+.079,BASE+3.234),(4.463,.008,.021),'light:CCF8F5')
    box((x,front+.077,BASE+3.304),(3.726,.033,.372),'C0C6BD')
    _label(x,front+.095,3.304,3.654,.351,'lit_duty')


def _round_display(x,y):
    """Open, decreasing-diameter three-tier liquor stand in the south shop."""
    def disk(z,h,r,paint):
        tube((x,y,BASE+z),(x,y,BASE+z+h),r,paint,28,caps=(False,True))
    disk(0,.086,.392,STEEL)
    disk(.086,.338,.447,OAK)
    for j,n in enumerate((13,10,7)):
        z=.424+j*.372
        radius=.471-j*.078
        if j:
            disk(z-.334,.334,radius-.167,'E8D5B0')
        disk(z,.013,radius-.008,GOLD)
        disk(z+.013,.025,radius,CREAM)
        for i in range(n):
            theta=2*pi*(i+j*.32)/n
            u,v=x+(radius-.084)*cos(theta),y+(radius-.084)*sin(theta)
            _bottle(u,v,BASE+z+.038,.052,.233+.026*((i+j)%4),
                    COLORS['w'][(i//3+j)%6],(CREAM,GOLD)[(i//3)%2],INK)
    block(x-.473,y-.473,x+.473,y+.473,F)


def _shop_view(key,name,x,y,front,shift,index):
    # Three of the 2F lighting columns sit directly on the nominal sight line.
    # Start at a tested diagonal on the corridor side, never in a queue.
    u=x+shift
    v=101.76 if index==0 or index==1 else 100.78
    offset=.61 if index==0 or index==1 else .86
    target=y+(front-y)*offset-v
    pitch=atan2((1.52 if index<2 else 1.72)-1.65,hypot(shift,target))
    spot('wing'+key,name+'免税店',u,v,F,degrees(atan2(-shift,target)),degrees(pitch))

def _shop(index,key,x,y,w,d,plan):
    front=y+d
    r=(.145,3.49,.64,.39)[index]
    fascia=('D6D5CA','E7E4DC','373E40','3D3433')[index]
    back=('D9D5C6','D2C3B4','BBC1C1','BEAD98')[index]
    hand=(-1,1,-1,-1)[index]
    till=x-hand*(w*.5-1.51)
    island_y=y+.549*d
    if index==3:
        island_y=front-1.36
    batch('wstop.shop.'+key,178)
    _turn(x,y+d*.5,F,w,d,.009,r,back)
    # Open front and side entrances. The flattened rear edge is held
    # against the liner by a continuous, straight bulkhead.
    _base(x,y+.061,w-.35,.12,2.705,DARK,F)
    for t in (-1,1):
        a=x+t*(w*.5-.242)
        _base(a,y+.383,.134,.526,2.705,fascia,F)
        if index==0:
            continue
        a=x+t*(w*.5-(1.69 if index==1 else .68))
        p=front-(1.12,.84,1.09,.81)[index]
        box((a,p,BASE+1.348),(.135,.152,2.696),BRUSH)
        block(a-.070,p-.078,a+.070,p+.078,F)
    _turn(x,y+d*.5,BASE+2.696,w-.12,d-.12,.071,r-.08,CREAM)
    _turn(x,y+d*.5,BASE+2.767,w,d,.026,r,GOLD)
    _turn(x,y+d*.5,BASE+2.793,w,d,.591,r,fascia)
    _turn(x,y+d*.5,BASE+3.384,w-.012,d-.012,.023,r-.006,STEEL)
    # Flush signs do not obscure each other on the relatively low ceiling.
    if index==0:
        _north_mid(x,front,w)
    else:
        lx=x+(0,.48,0,1.73)[index]
        box((lx,front+.007,BASE+3.084),(2.392,.014,.556),INK)
        _label(lx,front+.015,3.084,2.275,.520,'lit_store')
    batch('wstop.fittings.'+key,61)
    for i,k in enumerate(plan):
        _case(x+(i+.5-len(plan)/2)*BAY,y+.349,k,(i+i//2+index)%2)
    for j,(a,k) in enumerate(ISLANDS[key]):
        if index==1 and k=='w':
            _round_display(x+a,island_y)
        else:
            _gondola(x+a,island_y,k,(index+j)%2)
    _till(till,front-(1.19 if index==3 else 1.76),hand)
    batch('wstop.lights.'+key,84)
    # Separate cabinet and aisle light circuits.
    n=round(w/2.13)
    for i in range(n):
        p=x+(i+.5-n*.5)*(w-1.43)/n
        for q in (y+1.04,front-.84):
            _puck(p,q,BASE+2.696)
    for a,k in ISLANDS[key]:
        box((x+a,island_y,BASE+2.681),(1.16,.061,.03),WARM)
    name=('北翼中间站','南翼中间站','北翼先端站','南翼先端站')[index]
    _shop_view(key,name,x,y,front,(-4.65,5.33,-3.58,4.75)[index],index)


# floor centre x, back y, front y and half width.
PRAYERS = {
    15: (-356.75,88.82,94.75,7.7),
    19: (-104.70,94.80,98.02,7.6),
}


def _quiet_room(x,back,front,w,t):
    """One half of a paired prayer room, with its own accessible wash bay."""
    inner=back+.14
    last=front-.15
    door=x+t*1.86
    d=last-inner
    def pos(offset):
        return x+t*offset
    def panel(a,b):
        _base(pos((a+b)/2),front-.069,b-a,.134,2.88,STONE)

    panel(.058,1.101)
    panel(2.619,w-.119)
    # Shallow return by the jamb, the parked sliding leaf and tubular pull.
    _base(pos(3.350),last-.039,1.484,.077,2.224,'E3DACA')
    _base(pos(2.644),last-.124,.034,.095,2.224,ALLOY)
    for k in (0.858,1.373):
        tube((pos(2.731),last-.075,BASE+k),(pos(2.731),last-.128,BASE+k),.011,BRUSH)
    tube((pos(2.731),last-.129,BASE+.833),(pos(2.731),last-.129,BASE+1.398),.014,ALLOY)
    block(pos(2.731)-.015,last-.144,pos(2.731)+.015,last-.077,F)
    box((door,front-.079,BASE+2.558),(1.518,.127,.644),STONE)
    box((door,front-.060,BASE+2.250),(1.634,.157,.043),BRUSH)
    # Small occupant plaque on each face, facing the wing and clear of the
    # open passage. A readable visual distinction without a locked door.
    u=pos(.654)
    _base(u,front+.014,.394,.034,.502,BRUSH,BASE+1.284,.002)
    _label(u,front+.032,1.535,.376,.485,'panel_women' if t>0 else 'panel_men')
    for j in range(5 if d>4 else 4):
        _base(pos(w-.412-.114*j),front+.013,.073,.059,2.87,OAK)
    # Warm carpet to the screen, pale tile in the ablution bay.
    wash=w-2.54
    box((pos(wash/2),(last+inner)/2,F+.0045),(wash,d,.009),'A99180')
    box((pos((wash+w)/2),(last+inner)/2,F+.0045),(w-wash,d,.009),'C7C4BA')
    _base(pos(wash),last-.76,.096,1.519,2.85,STONE)
    _base(pos(wash),last-1.544,.107,.049,2.855,OAK)
    u=pos(wash+1.194)
    fixture('prayer.wudu',u,last,BASE,_ablution,far=43)
    block(u-1.111,last-.928,u+1.111,last,F)
    for s in (-.457,.457):
        block(u+s-.232,last-1.151,u+s+.232,last-.926,F)
    _base(u,inner+.007,.591,.020,.217,ALLOY,BASE+1.517,.002)
    _label(u,inner+.018,1.625,.575,.200,'panel_wash')
    a=pos(.91)
    fixture('prayer.storage',a,inner,BASE,_cubby,far=37)
    # Thin felt under the three books on the porcelain cap.
    box((a-.43,inner+.197,BASE+.91025),(.169,.166,.0005),DARK)
    block(a-.621,inner,a+.621,inner+.382,F)
    # A timber reveal and low wall sockets as at the public T1 room.
    u=pos(3.470 if d>4 else 3.228)
    _base(u,inner+.016,.594,.048,2.88,OAK)
    for a in (u-.41,u+.41):
        _base(a,inner+.012,.081,.029,.123,'777875',BASE+.195)
        for h in (.229,.282):
            box((a,inner+.028,BASE+h),(.049,.004,.038),CREAM)
        block(a-.028,inner+.026,a+.028,inner+.031,F)


def _prayer(gate,x,back,front,w):
    key='Prayer'+str(gate)
    mid=(back+front)*.5
    depth=front-back
    batch('wstop.room.'+key,154)
    _base(x,back+.070,2*w,.14,2.89,STONE,F)
    for p in (-w+.06,0,w-.06):
        _base(x+p,mid+.070,.12,depth-.14,2.89,STONE,F)
    box((x,mid,BASE+2.971),(2*w,depth,.18),'E9E7E1')
    box((x,front+.041,BASE+2.587),(5.142,.09,.513),INK)
    _label(x,front+.087,2.587,2.899,.486,'lit_prayer')
    if gate==15:
        # Added marker facing Gate 16 (+X). Keep the glazed face above
        # head height and the rail seated in the short return wall.
        kit.lightbox((x+w+.0325,front-.61,BASE+2.54),.636,.604,
                     (1,0),'wstop_lit_symbol',depth=.073,trim=.015)
    batch('wstop.roomDetails.'+key,59)
    for t in (-1,1):
        _quiet_room(x,back,front,w,t)
    batch('wstop.lights.'+key,81)
    for t in (-1,1):
        for a in (1.38,3.97,6.401):
            for b in ((1.25,depth-1.26) if depth>4 else (depth*.5,)):
                _puck(x+t*a,back+b,BASE+2.881)
    if gate==15:
        spot('wing'+key,'16 号门祈祷室',x,99.70,F,180,2)
    else:
        spot('wing'+key,'19 号门祈祷室',x-3.07,101.31,F,136.98,-1.4)


def _cushion(x,y,start,end,height,holes):
    # Padded arc in radial cross-section, with a low plinth, double-radius
    # crown and an open slot through the seat back for each handhold.
    navy='213F78'
    lower='223E72'
    def sector(a,b,profile,caps=False,mat=navy):
        n=max(1,ceil((b-a)/4))
        rings=[]
        for j in range(n+1):
            u=radians(a+(b-a)*j/n)
            rings.append([(x+r*cos(u),y+r*sin(u),F+h) for r,h in profile])
        size=len(profile)
        faces=[(i,(i+1)%size,size+(i+1)%size,size+i)for i in range(size)]
        for one,two in zip(rings,rings[1:]):
            kit.cur.add(one+two,faces,mat,size)
        if caps:
            kit.cur.add(rings[0]+rings[-1],
                        [tuple(range(size-1,-1,-1)),tuple(range(size,size*2))],mat)
    for j in range(ceil((end-start)/6)):
        rim=[(x+r*cos(radians(t)),y+r*sin(radians(t)))
             for t in (start+j*6,min(end,start+(j+1)*6)) for r in (1.914,2.344)]
        px,py=zip(*rim)
        block(min(px),min(py),max(px),max(py),F)
    # Clockwise profile in (radius, height) so the outward side is visible.
    bottom=[(1.974,0),(1.937,.049),(1.937,.080),(2.318,.080),(2.318,.041),(2.297,0)]
    sector(start,end,bottom,True,lower)
    body=[(1.941,.080),(1.918,.103),(1.918,height-.064),
          (1.934,height-.027),(1.963,height-.006),(1.983,height),
          (2.276,height),(2.310,height-.012),(2.333,height-.040),
          (2.339,height-.067),(2.339,.109),(2.314,.080)]
    prev=start
    for mid in holes:
        a,b=mid-4.0,mid+4.0
        sector(prev,a,body,True)
        u=height-.129
        v=height-.239
        sector(a,b,body[:2]+[(1.918,v-.018),(1.944,v),(2.316,v),(2.339,v-.018)]+body[-2:])
        sector(a,b,[(1.918,u+.015)]+body[2:10]+[(2.339,u+.015),(2.320,u),(1.938,u)])
        prev=b
    sector(prev,end,body,True)


def _pedestal(u,v):
    """Single-sided display. Service joints and grilles face the approach."""
    # Leave the existing front graphics and full walking envelope unchanged.
    box((u+.0245,v,F+1.0335),(.219,1.591,2.067),'DEE0DA',caps=(False,True))
    block(u-.134,v-.7955,u+.134,v+.7955,F)
    box((u-.093,v,F+1.0335),(.016,1.564,2.067),STEEL,caps=(False,True))
    box((u-.115,v,F+.06),(.028,1.561,.12),BRUSH,caps=(False,True))
    for t in (-1,1):
        box((u-.113,v+t*.773,F+1.092),(.024,.043,1.944),ALLOY)
        # Lower service doors, one flush latch each, with the fold at
        # the edge catching the strong light coming from the curtain wall.
        p=v+t*.375
        box((u-.111,p,F+.59),(.020,.736,.914),'BEC2BD')
        box((u-.124,v+t*.061,F+.895),(.006,.049,.108),STEEL)
        box((u-.13,v+t*.062,F+.895),(.006,.014,.077),ALLOY)
    # The back of the screen has a high and a low ventilation slot.
    box((u-.109,v,F+1.563),(.016,1.487,.998),'AEB4B1')
    for h in (1.212,1.888):
        box((u-.119,v,F+h),(.004,.927,.121),'454E50')
        for j in (-2,-1,0,1,2):
            box((u-.126,v,F+h+j*.023),(.011,.932,.010),BRUSH)
    for t in (-1,1):
        for h in (1.11,2.015):
            y=v+t*.694
            tube((u-.121,y,F+h),(u-.117,y,F+h),.011,STEEL,8,caps=(True,False))


def _play():
    x,y=568.65,106.49
    batch('wstop.kids28',92)
    # The white play mat has a stitched cross seam. Keep an opening toward
    # the main aisle as well as one toward the next window bay.
    tube((x,y,F),(x,y,F+.051),2.079,'F2F0E8',80,caps=(False,True))
    for w,d in ((.009,3.84),(3.84,.009)):
        box((x,y,F+.0515),(w,d,.001),'D7D4D0')
    _cushion(x,y,19,63,.292,())
    _cushion(x,y,63.4,154,.592,(79,108,136))
    _cushion(x,y,154.4,222,.301,())
    _cushion(x,y,222.4,248,.301,())
    _cushion(x,y,284,341,.585,(294,312,330))
    # Soft yellow roll on the mat. Tapered external green ramp tucked up
    # against the seat, both with independent, shoulder-width boundaries.
    rounded(x-.243,y+1.321,F+.051,.754,.392,.353,.065,'F7CB22',.043,5)
    block(x-.621,y+1.124,x+.135,y+1.518,F)
    u=x+1.623
    v=y-2.05
    pts=[(u+dx,v+dy,F+h) for dx in (-.379,.379)
         for dy,h in ((-.401,0),(.063,0),(.063,.249),(-.401,.059))]
    # Narrow enough to stay outside the circle at either side of the wedge.
    kit.cur.add(pts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),
                     (3,0,4,7)],'22805D')
    block(u-.380,v-.402,u+.380,v+.064,F)
    # Small yellow two-column, three-tier shoe cubby at the entrance.
    u=x-1.935
    v=y-2.312
    rounded(u,v,F,.447,1.047,.712,.043,'EDB817',.026)
    block(u-.226,v-.527,u+.253,v+.527,F)
    for j in (-1,0,1):
        for a in (-1,1):
            q=v+a*.245
            h=F+.365+j*.192
            box((u+.225,q,h),(.005,.466,.179),'A87725')
            box((u+.232,q,h),(.014,.442,.161),'E5C485')
            box((u+.241,q,h+.024),(.006,.399,.083),'AB9162')
            box((u+.247,q,h+.045),(.006,.128,.025),'F7E1AC')
    # Welcome graphic on the equipment pedestal. The monitor is on standby
    # as in the reference, not a repeated departure or promotional screen.
    u=x-2.71
    v=y+.32
    _pedestal(u,v)
    _label(u+.135,v,.633,1.565,1.09,'print_hello',(1,0))
    _base(u+.161,v,.063,1.667,.958,INK,F+1.196)
    box((u+.194,v,F+1.675),(.007,1.593,.892),'11151E')
    block(u+.131,v-.835,u+.199,v+.835,F)
    # Stand with the actual play-area rules between the TV and the cubby.
    u=x-3.282
    v=y-1.435
    for a in (-1,1):
        box((u,v+a*.307,F+.026),(.504,.046,.052),STEEL)
        box((u,v+a*.307,F+.703),(.03,.03,1.304),ALLOY)
    box((u,v,F+.999),(.048,.614,.901),ALLOY)
    # Folded retaining bars on the unprinted side of the removable board.
    for h in (.657,1.304):
        box((u-.029,v,F+h),(.012,.633,.033),BRUSH)
        for a in (-1,1):
            tube((u-.04,v+a*.288,F+h),(u-.035,v+a*.288,F+h),.0085,
                 STEEL,8,caps=(True,False))
    block(u-.254,v-.332,u+.254,v+.332,F)
    _label(u+.025,v,.99,.583,.863,'print_rules',(1,0))
    spot('wingKids28','28 号门儿童区',572.67,105.25,F,-74,-14)


def build():
    for i,site in enumerate(SHOPS):
        _shop(i,*site)
    for gate,zone in PRAYERS.items():
        _prayer(gate,*zone)
    _play()
