"""Apron-side window displays and departures concourse in Blender metres.

The 14.4 m structural bays frame three transverse passages to the new
central plaza. The small selling counters and packages are illustrative.
For the duty-free route, PLAZA and 4 MOOD sources see plaza.py.
"""
from math import floor, pi, sin, cos
import kit
from kit import batch, duplicate, box, quad, sign, tube, beam
from airside import B, F, globe, disc
from shops_plan import PROMENADE

MILK = 'F1EADD'
LIGHT = 'light:EBDDC9'
PEARL = 'light:9A978F'
BRASS = 'metal:BCA47F'
BLACK = '242630'
# Row order shared with retail_signs.STOCK and retail_signs.MARKS.
SHOPS = {
    'gift':   ('794642','C17865','D1AC82','667E8B'),
    'duty':   ('394044','AE8D62','67807C','794F45'),
    'market': ('8B6242','72815D','814D50','BC975D'),
    'books':  ('364651','874C49','65858C','C9AB7D'),
    'parfum': ('815D66','CCAA9B','A98C92','B39062'),
    'tea':    ('344B3B','84915E','B89468','506E69'),
}


# Windows along the apron. Four clear bays open onto three cross aisles:
# the paired central bays and a single bay either side near the food courts.
BAYS=(0,1,2,3,5,6,7,8,11,12,13,14,16,17,18,19)
_slots={bay:(row[3],i) for i,(bay,row) in enumerate(zip(BAYS,PROMENADE))}
TENANTS=tuple(_slots.get(i) for i in range(20))


def art(x,y,z,w,h,key,tile,cols,rows,normal=(0,1),inset=(.018,.04)):
    """Project a single inset tile with the same upright basis as kit.sign."""
    a,b=normal
    u,v=tile%cols,tile//cols
    assert 0<=tile<cols*rows
    def uv(s,t):
        return ((u+s)/cols,1-(v+t)/rows)
    dx,dy=inset[:2]
    bottom=inset[2] if len(inset)==3 else dy
    kit.cur.uv[len(kit.cur.f)]=[uv(dx,1-bottom),uv(1-dx,1-bottom),uv(1-dx,dy),uv(dx,dy)]
    def at(i,j):
        return x-b*w*i,y+a*w*i,z+h*j
    quad(at(-.5,-.5),at(.5,-.5),at(.5,.5),at(-.5,.5),'sign:'+key)


def rebate(x,y,z,w,h,d,r,trim,body):
    """A folded metal section around an empty opening against a solid backing.

    y is the printed surface. The lip is in front, the shadow gap behind it.
    There is no opaque front hidden immediately beneath the text.
    """
    def edge(t,offset):
        return [(x+s*(w*.5+t),y+offset,z+q*(h*.5+t))
                for s,q in ((1,-1),(-1,-1),(-1,1),(1,1))]
    p=edge(r,-d)
    for ext,depth,mat in ((r,.35*d,body),(.83*r,.48*d,trim),
                          (0,.48*d,trim),(0,-.16*d,body)):
        ring=edge(ext,depth)
        for j in range(4):
            quad(p[j],p[(j+1)%4],ring[(j+1)%4],ring[j],mat)
        p=ring


def main_fascias(shops):
    """The fascia UV and the shop fittings share a single logical tenant."""
    batch('air_shop_fascias',104)
    for x,key,i in shops:
        name,tint,_,store=PROMENADE[i]
        if store!=key:
            raise ValueError('Mismatched facade at '+name)
        w=5.346 if len(name)>17 or key in ('wolf','jade','onigiri') else 4.36
        h=w*.196
        z=F+3.856
        # Match the surrounding flush panel, without a standard gold frame.
        rebate(x,84.96,z,w,h,.018,.012,tint,tint)
        art(x,84.96,z,w,h,'shop_lit_promenade',i,4,4,inset=(.013,.063))


def printed_panels(kiosks):
    # A single clip frame per selling face, alternated at the two arch ends.
    for j,x in enumerate(kiosks):
        if not j%2:
            batch('retail.kiosk.prints'+str(j//2),23)
        # The two facing types repeat, but the suspended collections do not.
        slots=((-1.03,-.53,0,.5,1),(-.92,-.32,.36,.90),
               (-1.04,-.58,.06,.52,1.04),(-.71,-.04,.63))[j]
        for i,dx in enumerate(slots):
            drawstring(x+dx,89.79,i,j)
        for s in (-1,1):
            u=x+(1.648-.072)*s*(1 if j in (0,3) else -1)
            box((u,89.79+s*.49,F+1.86),(.371,.015,.609),BRASS)
            if j%2==0 and s>0:
                sign((u,89.79+s*.5,F+1.86),.35,.566,(0,s),'shop_season')
            else:
                # Small matched campaign cards are confined to the arches.
                picture=13+(s>0) if j%2 else 15
                art(u,89.79+s*.5,F+1.86,.346,.58,'shop_folio',picture,4,4,(0,s))


def package_uv(key,i,u0,u1,v0=0,v1=1,margin=.024):
    """Inset all four edges to keep neighbouring packs out of the mip chain."""
    row=tuple(SHOPS).index(key)
    def uv(u,v):
        return ((i%6+.034+.932*u)/6,1-(row+1-margin-(1-2*margin)*v)/6)
    kit.cur.uv[len(kit.cur.f)]=[uv(u0,v0),uv(u1,v0),uv(u1,v1),uv(u0,v1)]


def label_face(p,q,z,h,i,key,u0=0,u1=1):
    """One panel from the 6 x 6 package sheet (bottom-left UVs)."""
    package_uv(key,i,u0,u1)
    quad((*p,z-h*.5),(*q,z-h*.5),(*q,z+h*.5),(*p,z+h*.5),
         'sign:shop_paper')


def label(x,y,z,w,h,i,side,key):
    label_face((x+side*w*.5,y),(x-side*w*.5,y),z,h,i,key)


def wrap(x,y,z,r,h,n,i,side,key):
    """A continuous paper band folded along the actual jar facets."""
    # Vertical profiles start on the X axis. The front is a vertex on an
    # eight-sided bottle and the middle of a facet on a ten-sided caddy.
    phase=(n/4)%1
    arc=(-.73,0,.73) if n==8 else (-1.31,-.5,.5,1.31)
    def point(t):
        k=floor(t-phase)+phase
        a=k*2*pi/n
        b=(k+1)*2*pi/n
        def f(fn):
            return (r+.0018)*side*((k+1-t)*fn(a)+(t-k)*fn(b))
        return (x-f(sin),y+f(cos))
    for l,u in zip(arc,arc[1:]):
        label_face(point(l),point(u),z,h,i,key,.5+l/(2*arc[-1]),.5+u/(2*arc[-1]))


def pin_lights(x,y):
    # A ring of small spotlights inset in the ceiling plate.
    for i in range(12):
        a=pi*i/6
        u,v=x+2.48*cos(a),y+2.48*sin(a)
        disc(u,v,F+4.462,.091,.027,'metal:98948A',8)
        disc(u,v,F+4.456,.06,.008,'light:FFF7DF',8)


def annulus(x,y,z,r0,r1,dz,mat,n=32):
    """A conical or planar return with a separate diffusing edge."""
    def pos(i,r,h):
        a=2*pi*i/n
        return x+r*cos(a),y+r*sin(a),z+h
    for i in range(n):
        quad(pos(i,r0,0),pos(i+1,r0,0),pos(i+1,r1,dz),pos(i,r1,dz),mat)


def ceiling(x,y):
    # The phase4_2 and phase4_5 soffits have dark recessed tracks with small
    # circular lamps. The veneer is a diffuse reflector. Its colour is also
    # used by the irradiance bake, so the track slots stay neutral.
    # Meet the curved roof behind the track with a recessed edge.
    kit.continuous_x((x,y-.147,F+4.88),(B,19.706,.36),'wall:EFB27C')
    for j in range(5):
        u=x+(j-2)*2.88
        box((u,y-.151,F+4.682),(.15,19.528,.05),'21272A')
        for i in range(4):
            v=83.92+i*4.46
            # Only the exposed face needs a light emitter.
            points=[(u+.052*cos(a*pi/4),v+.052*sin(a*pi/4),F+4.652) for a in range(8)]
            kit.cur.add(points,[tuple(reversed(range(8)))],'light:FFF9E8')
    for v,w in ((99.59,.16),(84.93,.088)):
        kit.continuous_x((x,v,F+4.616),(B,w,.107),'light:DBCAB1')
    for i in range(5):
        box((x,82+i*4,F+4.692),(B-.014,.015,.018),'938575')
    box((x+B*.5-.009,89.85,F+4.693),(.015,19.68,.018),'938575')


def seat_bank(x,y,angle,seat):
    """One bank of five upholstered seats. Keep within the 2.29 m radius."""
    def sweep(profile,steps,mat,smooth=False):
        n=len(profile)
        points=[(x+r*cos(t),y+r*sin(t),F+z) for t in steps for r,z in profile]
        faces=[(j,j+n,j+n+1,j+1) for j in range((len(steps)-1)*n) if j%n!=n-1]
        count=len(faces) if smooth else 0
        last=len(points)-n
        faces.extend([tuple(range(n)),tuple(reversed(range(last,len(points))))])
        kit.cur.add(points,faces,mat,count)
    # Shadow gap below the cushion. One continuous plinth supports five seats.
    steps=[angle+pi/12*(i*.5-.45) for i in range(11)]
    sweep(((1.57,.026),(2.10,.026),(2.10,.075),(2.14,.094),(2.14,.30),(1.57,.30)),
          steps,'metal:3D5054')
    cushion=((1.438,.289),(2.22,.289),(2.267,.309),(2.282,.419),
             (2.268,.465),(2.235,.488),(1.468,.488),(1.438,.45))
    for i in range(5):
        a=angle+i*pi/12
        arc=(a-.127,a,a+.127)
        sweep(cushion,arc,seat[i%4])
        # Each backrest leans toward the column and is narrower than its seat.
        sweep(((1.39,.466),(1.573,.466),(1.545,.724),(1.512,.752),
               (1.402,.752),(1.378,.711)),(a-.124,a,a+.124),'A4B39B',True)



def garden(x,y,parasol):
    """Openwork parasol, recessed halo and curved segmented banquettes."""
    disc(x,y,F+.005,4.02,.012,'859967' if parasol else '997556',48)
    disc(x,y,F, .57,4.7,'metal:353B42' if parasol else 'wall:CAAD85',28)
    # A wash around a pale ceiling inset, instead of an emissive solid disc.
    disc(x,y,F+4.486,3.55,.159,'light:AAA298',56)
    pin_lights(x,y)
    annulus(x,y,F+4.486,3.42,3.57,-.061,'light:EFE1C9',56)
    annulus(x,y,F+4.425,3.57,3.65,.027,'metal:AFA797',56)
    annulus(x,y,F+4.452,3.65,3.65,.25,'wall:D6C0A4',56)
    if parasol:
        # Narrow alternating lacquered splines with a genuine gap between
        # them, suspended from the canopy as in the phase4_5 opening photo.
        disc(x,y,F+4.035,.68,.11,'metal:232C38',32)
        for i in range(32):
            a=i*pi/16
            def point(r,h,turn=0):
                return x+r*cos(a+turn),y+r*sin(a+turn),F+h
            beam(point(.63,4.09),point(3.18,3.042),.045,.049,'metal:25303B')
            if not i%2:
                tube(point(3.04,3.10),point(3.04,4.489),.011,'metal:495462',6)
            edge=pi/32*.644
            quad(point(.63,4.131,-edge),point(.63,4.131,edge),
                 point(3.145,3.105,edge),point(3.145,3.105,-edge),
                 ('C43F34','E44F40','D33737','E8594D')[i%4])
        annulus(x,y,F+3.09,3.00,3.04,.046,'metal:902936',48)
        disc(x,y,F+2.53,.594,.038,'light:BDBEB5',32)
        for h in (.094,.78,1.49,2.49,2.58,3.29):
            disc(x,y,F+h,.577,.019,'metal:788086',28)
    else:
        for i in range(32):
            a=i*pi/16
            beam((x+.582*cos(a),y+.582*sin(a),F+3.63),
                 (x+2.89*cos(a),y+2.89*sin(a),F+4.395),.073,.156,'wall:C6A372')
        for h in (.59,3.31):
            disc(x,y,F+h,.65,.068,'metal:968B7A',32)
        # Veneer joints on the smaller apron-side columns.
        for i in range(0,28,4):
            a=i*pi/14
            box((x+.568*cos(a),y+.568*sin(a),F+1.984),
                (.007,.012,2.652),'wall:916F51',a)
    # Rounded upholstery edges over a recessed metal plinth. The vertical
    # breaks between groups of five keep the four original gaps.
    seat=('9FB480','CAE0A5','ADBF9E','849D68') if parasol else ('7C9EB1','CBDCCA','9FC5B3','E4DDB8')
    for i in range(4):
        seat_bank(x,y,i*pi*.5,seat)


def pearls(x,y):
    # Warm opal globes, with cool-lit reveals above. Keep the light
    # source separated from the pearl skin, as in pop0_02 and pop0_25.
    for i,(u,v,r) in enumerate(((-1.62,-.16,1.49),(.34,.26,1.43),(1.84,-.25,1.17))):
        disc(x+u,y+v,F+4.51,r,.055,'light:A2B9D1',24)
        annulus(x+u,y+v,F+4.509,r*.88,r+.038,-.054,'light:C8E2FC',28)
    for j in range(3):
        for i in range(5):
            a=sin(i*12.19+j*43.3+2.21)
            u=x+(i-2)*1.057+.24*(j%2)
            v=y+(j-1)*1.04+.16*a
            h=F+4.124+.212*sin(i*27.4-j*1.2)
            globe(u,v,h,.674+.138*a,('light:B1A6A3','light:A1AEBD','light:BEB1A2','light:BAB3AE')[(i+j*3)%4],
                  .94,1.04,16)


def halo(x,y):
    for u,v,r in ((0,0,1.87),(-.58,.49,1.39),(.69,-.32,1.14)):
        h=F+4.34+v*.164
        annulus(x+u,y+v,h,r-.024,r+.024,0,'light:C3B29B',40)
        annulus(x+u,y+v,h,r+.024,r+.024,.064,BRASS,40)
        annulus(x+u,y+v,h+.064,r-.024,r-.024,-.064,BRASS,40)
        annulus(x+u,y+v,h+.064,r+.024,r-.024,0,BRASS,40)
        for j in range(3):
            a=j*pi*2/3
            box((x+u+r*cos(a),y+v+r*sin(a),h+(F+4.72-h)*.5),
                (.012,.012,F+4.68-h),'metal:8A8176',caps=(False,False))


def fixtures(x):
    """Common recessed track lamps, ceiling reveals and vents."""
    box((x,84.99,F+4.625),(B,.21,.065),LIGHT)
    box((x,84.968,F+4.52),(B,.081,.09),BRASS)
    box((x,84.19,F+3.204),(13.8,.102,.088),BLACK)
    box((x,84.812,F+.017),(4.196,.048,.007),BRASS)
    for side in (-1,1):
        def u(dx):
            return x+dx*side
        for j in range(4):
            dx=1.14+j*1.54
            p=(u(dx),84.19,F+3.165)
            q=(u(dx-.08),84.087,F+2.982)
            tube(p,q,.083,BLACK,8)
            tube(q,(u(dx-.088),84.077,F+2.964),.064,LIGHT,8)
        # The lit edge recedes into the entrance, well above the walking route.
        box((u(1.98),82.32,F+3.212),(.046,3.50,.057),LIGHT)
        for j in range(3):
            box((u(4.80),81.16+j*.84,F+3.147),(3.61,.03,.035),BRASS)
        box((u(3.46),86.85,F+4.672),(.68,1.02,.043),'metal:C8BDAE')
        for i in range(5):
            box((u(3.46),86.85+(i-2)*.151,F+4.644),(.58,.061,.015),'484747')


def slab(x,y,z,w,d,h,r,mat,n=2,*,base=True):
    """Extrude a rounded plan. Omit the base only when fully supported."""
    assert 0 < r < min(w,d)*.5
    edge=[]
    for j,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for k in range(n+1):
            a=.5*pi*(j+k/n)
            edge.append((x+sx*(w*.5-r)+r*cos(a),y+sy*(d*.5-r)+r*sin(a)))
    count=len(edge)
    sides=[(i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)]
    caps=[tuple(range(count,2*count))]
    if base:
        caps.append(tuple(reversed(range(count))))
    kit.cur.add([(u,v,t) for t in (z,z+h) for u,v in edge],sides+caps,mat,count)


def turned(x,y,z,profile,mat,n=10,cap=True):
    """A spun profile on a supporting surface. A narrow shoulder keeps normals off large faces."""
    vertices=[(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n),z+t)
              for r,t in profile for i in range(n)]
    sides=[(k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i)
           for k in range(0,len(vertices)-n,n) for i in range(n)]
    # The foot is flush on its support. Omit the hidden bottom and the
    # neck under a separate cap to avoid coplanar surfaces.
    faces=sides+[tuple(range(len(vertices)-n,len(vertices)))] if cap else sides
    kit.cur.add(vertices,faces,mat,len(sides))


def packet(x,y,z,side,key,i,h=.227,w=.158):
    """A stand-up gusset bag with a full foot and pinched, heat-sealed top."""
    tint=SHOPS[key][i%4]
    # Keep the art on the sloping surface itself, including the shoulder.
    rings=[(w*.44,.041,0),(w*.50,.045,h*.35),(w*.49,.008,h-.019),(w*.49,.006,h)]
    def corner(s,t,ring):
        a,b,c=ring
        return x+s*side*a,y+t*side*b,z+c
    for j,(lo,hi) in enumerate(zip(rings,rings[1:])):
        for s in (-1,1):
            quad(corner(s,-s,lo),corner(s,s,lo),corner(s,s,hi),corner(s,-s,hi),tint)
        quad(corner(-1,-1,lo),corner(1,-1,lo),corner(1,-1,hi),corner(-1,-1,hi),tint)
        if j<2:
            v0=lo[2]/(h-.019)
            v1=hi[2]/(h-.019)
            package_uv(key,i,0,1,v0,v1)
        quad(corner(1,1,lo),corner(-1,1,lo),corner(-1,1,hi),corner(1,1,hi),
             'sign:shop_paper' if j<2 else ('D8C39C' if i%2 else tint))
    quad(*(corner(s,t,rings[-1]) for s,t in ((1,1),(-1,1),(-1,-1),(1,-1))),tint)


def flat_stack(x,y,z,key,i,side,count=3,w=.245,d=.18,h=.051,end=False):
    """Folded gift sleeves. Only the crown of the stack needs a printed top."""
    for j in range(count):
        u=x+.004*(j%2)
        v=y-.006*side*(j%2)
        a,b=(d,w) if end else (w,d)
        def corner(dx,dy,t=0):
            dx,dy=dx*a*side,dy*b*side
            return (u+dy,v-dx,z+t) if end else (u+dx,v+dy,z+t)
        tint=SHOPS[key][i%4] if j%2==0 else 'D8BC93'
        for s in (-.5,.5):
            quad(corner(s,s),corner(-s,s),corner(-s,s,h),corner(s,s,h),tint)
            quad(corner(s,-s),corner(s,s),corner(s,s,h),corner(s,-s,h),tint)
        if key=='books':
            p,q=corner(-.45,.51),corner(.41,.51)
            quad(q,p,kit.add(p,(0,0,h*.83)),kit.add(q,(0,0,h*.83)),'EADAC1')
        else:
            # The paper obi turns over the narrow edge of the carton. Only
            # the shelf carries a ticket; a gift has no price on its sleeve.
            off=(-.19,.11,.0)[i%3]
            p,q=corner(off-.122,.51),corner(off+.122,.51)
            quad(q,p,kit.add(p,(0,0,h)),kit.add(q,(0,0,h)),MILK if i%2 else 'D6BD93')
        if j+1==count:
            package_uv(key,i,0,1)
            if a>b:
                # Turn the print with the lid, retaining its winding.
                uv=kit.cur.uv[len(kit.cur.f)]
                uv[:]=uv[-1:]+uv[:-1]
            quad(corner(.5,.5,h),corner(-.5,.5,h),corner(-.5,-.5,h),
                 corner(.5,-.5,h),'sign:shop_paper')
        z+=h


def product(x,y,z,key,i,side=1):
    """Items share a support datum. Keep the retail footprint under 22 cm."""
    color=SHOPS[key][i%4]
    if key=='tea':
        h=(.181,.223,.153,.213)[i%4]
        r=.077 if i%3 else .085
        turned(x,y,z,((r,0),(r,h)),color,10,False)
        turned(x,y,z+h,((r+.003,0),(r+.003,.026)),BRASS if i%3 else 'metal:9C8359')
        wrap(x,y,z+h*.5,r,h*.86,10,i,side,key)
    elif key in ('duty','parfum'):
        h=(.169,.204,.151,.195)[i%4] if key=='duty' else (.112,.131,.141)[i%3]
        r=.068 if key=='duty' else .076
        neck=.028 if key=='duty' else .036
        turned(x,y,z,((r,0),(r,h),(neck,h+.043),(neck,h+.066)),color,8,False)
        lid=neck+.006 if key=='duty' else .048
        turned(x,y,z+h+.066,((lid,0),(lid,.042)),BRASS if i%3 else 'metal:50464D',8)
        wrap(x,y,z+h*.49,r,h*.72,8,i,side,key)
    elif key=='books':
        # A warm page block, printed jacket, and a cloth binding.
        box((x,y,z+.145),(.196,.041,.29),'E8DDC5')
        box((x+.095*side,y,z+.145),(.014,.045,.288),color)
        label(x,y+.024*side,z+.145,.193,.29,i,side,key)
    elif key=='market' or i%3==0:
        packet(x,y,z,side,key,i,.209+.018*(i%3))
    else:
        h=.178+.029*(i%3)
        box((x,y,z+(h-.018)*.5),(.177,.134,h-.018),color,caps=(True,False))
        box((x,y,z+h-.009),(.182,.14,.018),'DCC298')
        label(x,y+.068*side,z+h*.46,.145,.81*h,i,side,key)


# The apron-facing rectangles retain the existing collision envelope, so
# the precise return depths, stocks and seating counts are illustrative.
# Public location plan (April 2026), north & south extensions on page 8:
# https://assets.kansai-airports.co.jp/65592d9b-j_260407_pressrelease_phase4open.pdf
# Tour, July 2026 (UNIQLO, Wolfgang Puck and Crystal Jade):
# https://ameblo.jp/donadonadafudafu/entry-12972566952.html
# Operator photos (Japan Tech, MIKI HOUSE, いっぴんさん。): https://www.aas.co.jp/shop/
# https://www.lmaga.jp/news/2026/06/1060712/ (和食 and TASTE OF JAPAN)
# https://www.onigiriburger.com/blog/p2268/ and https://starsoup.jp/shop/
# https://www.gourmet-kineya-hd.co.jp/contents/pdf/20231205wasakura.pdf
# https://www.vogue.co.jp/article/2024-06-04-dior
# Wall, counter or joinery, wearing surface, ceiling.
FINISH={
    'fresh':  ('155644','135344','DDD2B7','F2EBDC'),
    'king':   ('9B3C22','wall:B38252','AF835A','553D32'),
    'washoku':('362F2C','wall:BB895B','63574A','211F1F'),
    'uniqlo': ('F7F6F3','F4F3EF','D1A474','F4F3F2'),
    'miki':   ('F4EDE3','E8663B','DFDAD1','FFF6EF'),
    'onigiri':('EED3B4','F6F1E9','C2A580','EBE0D1'),
    'kansai': ('8B6945','wall:CFAA79','D7C5AD','EBD8B9'),
    'sakura': ('513A34','wall:7E503A','88654D','2B2524'),
    'dior':   ('E1DACF','EFECE4','CCAF8F','F5F1EB'),
    'tech':   ('363235','262428','81776D','252426'),
    'soup':   ('DFC8A9','wall:DCB683','CAAF91','F3E6CA'),
    'ippin':  ('6F4730','wall:D3A567','D0BEA1','AF7954'),
    'japan':  ('C29258','BA352D','D2CCBB','E7D5BA'),
    'wolf':   ('AC332B','F6F3ED','B58250','E8E3D9'),
    'jade':   ('C0A17A','613D2A','BAA183','4D3625'),
    'tully':  ('5A392C','wall:83492D','997453','472E27'),
}
FABRIC=('F9F6EE','ECDDCE','A8B5C0','415777','2A3646','28272D',
        '735648','B1453E','D7AE70','A3AD8A','4C6669','B2C7D9')
CHILD=('C53734','FED85E','F8EBE0','E87F62','6795BD','3D477B','B5D6DA','E2574C')
STRIPES=('F25E89','EBE9DE','CDDD30','FED036','F7FAED')
LINE='metal:9A9C9B'


def surface(x,y,z,w,d,h,mat):
    """Flush-supported box, with z measured at its foot above the mall floor."""
    box((x,y,F+z+h*.5),(w,d,h),mat,caps=(False,True))


def picture(x,y,z,w,h,index):
    art(x,y,F+z,w,h,'shop_print_items',index,4,5)


def table(x,y,w,d,h,mat,top,*,base=.016,r=.042):
    """Recessed toe kick, rounded joinery, projecting top. h is the stock datum."""
    slab(x,y,F+base,w-.15,d-.12,.086,r,'metal:59514A',base=False)
    slab(x,y,F+base+.086,w-.055,d-.041,h-base-.141,r,mat,base=False)
    slab(x,y,F+h-.055,w,d,.055,r+.006,top)


def till(x,y,z):
    # Just the common greeting field. The old retail department headings
    # (books, wines, etc.) do not apply to these sixteen businesses.
    surface(x,y,z,.30,.245,.03,BLACK)
    surface(x,y-.028,z+.03,.063,.061,.144,'metal:767575')
    box((x,y,F+z+.267),(.423,.054,.186),BLACK)
    art(x,y+.030,F+z+.267,.386,.172,'shop_register',0,3,2,inset=(.014,.229,.034))
    surface(x-.343,y+.081,z,.158,.169,.079,'metal:4F514E')
    surface(x-.343,y+.081,z+.079,.132,.10,.007,'192633')
    box((x-.343,y+.167,F+z+.055),(.088,.005,.008),'light:61A293')


def service(x,key,trim,i,stock):
    """Use merchandise or a low return where the collision hull closes."""
    top='E2D1AE' if key in ('ippin','soup','kansai') else 'EEECE6'
    if key=='uniqlo':
        # Frontmost rail on the stock island, as seen from the apron walkway.
        table(x,82.448,3.475,.828,.163,trim,'EEECE6')
        for s in (-1,1):
            surface(x+s*1.575,82.448,.163,.036,.038,1.649,LINE)
        tube((x-1.602,82.448,F+1.806),(x+1.602,82.448,F+1.806),.018,LINE)
        hanging(x,82.448,1.806,1.153,False,28)
        return
    if key in ('fresh','miki'):
        w=1.932 if key=='fresh' else 2.89
        table(x,82.448,w,.828,.683,LINE if key=='fresh' else trim,top)
        for r in range(2):
            v=82.631-.372*r
            if key=='fresh':
                surface(x,v,.683,w-.07,.315,.036+.278*r,'CCC9C1')
                for j in range(12):
                    stock.append((bowl,x+.143*(j-5.5),v,.719+.278*r,key,1+r+j//3))
            else:
                for j in range(8):
                    stock.append((shoes,x+.345*(j-3.5),v,.683,CHILD[(j//2+2*r)%8]))
        return
    if key in ('jade','dior','washoku'):
        for s in (-1,1):
            u=x+(.957 if key=='dior' else .914)*s
            if key=='dior':
                turned(u,82.162,F+.016,((.261,0),(.121,.046),(.069,.719)),trim)
                turned(u,82.162,F+.735,((.537,0),(.537,.054)),'F6F3E9',18)
                stock.append((bowl,u,82.162,.789,'dior',0))
            else:
                table(u,82.297,1.499,.965,.783,trim,top)
                if key=='jade':
                    stock.append((bowl,u+.232,82.346,.783,key,3))
                    stock.append((bowl,u-.265,82.146,.783,key,2))
        return
    w={'wolf':2.96,'tech':2.467,'sakura':3.834,'ippin':2.18,'soup':3.878,
       'kansai':2.965,'japan':2.894,'king':3.648,'tully':3.127,'onigiri':3.944}[key]
    u=x+(.31 if key in ('tech','kansai','wolf') else 0)
    height=.983 if key in ('tech','ippin','japan','kansai') else 1.077
    table(u,82.445,w,.817,height,trim,top,r=.117 if key=='japan' else .038)
    box((u,82.835,F+height-.096),(w-.155,.018,.022),'light:C9BCA1')
    offset=(-.223 if i%3 else .258)*w
    till(u+offset,82.476,height)
    if key in ('sakura','soup','tully'):
        verticals(u,82.843,w-.224,.131,height-.27,31,FINISH[key][0])
    if key=='soup':
        for j in range(4):
            stock.append((bowl,u-.025+j*.367,82.571,height,key,j))
    if key in ('king','onigiri'):
        seq=('BC4027','E5AC59','6D8240') if key=='king' else STRIPES
        for n in range(15):
            box((u+(n-7)*(w-.16)/15,82.846,F+.479),((w-.18)/15,.026,.728),seq[n%len(seq)])
    if key in ('tech','japan','kansai','ippin'):
        for j in range(3):
            p=u-offset+.213*(j-1)
            v=82.451+.033*j
            surface(p,v,height,.167,.081,.18+j*.045,'DBC698')
            for t in (-1,1):
                surface(p+t*.037,v,height+.18+j*.045,.008,.009,.053,'705C45')
            box((p,v,F+height+.233+j*.045),(.082,.009,.008),'705C45')


def lightbox(x,y,z,w,index):
    h=w*.56
    box((x,y,F+z),(w+.041,.068,h+.041),BLACK)
    art(x,y+.037,F+z,w,h,'shop_media_dishes',index,4,2)


def verticals(x,y,w,z,h,n,mat):
    for j in range(n):
        box((x+w*((j+.5)/n-.5),y,F+z+.5*h),(.037,.045,h),mat)


def rack(x,y,w,n,mat,base=.387,pitch=.457):
    """Open merchandising bay with an underlit cornice."""
    surface(x,y,.016,w,.53,base-.067,mat)
    for s in (-1,1):
        box((x+s*(w-.035)/2,y,F+base+n*pitch*.5),(.035,.48,n*pitch+.11),mat)
    for j in range(n+1):
        z=base+j*pitch
        surface(x,y,z-.051,w-.042,.51,.051,mat)
    box((x,y+.231,F+base+n*pitch-.069),(w-.088,.028,.03),'light:F3E4CB')


def shirt(x,y,z,size,col,i):
    """Draped top on a hanger. z is the rail height, not the hem."""
    tube((x,y,F+z-.081*size),(x,y,F+z),.009,LINE,5)
    def point(u,v,depth):
        return x+size*u,y+size*depth,F+z-size*v
    # Separate torso and sleeve quads so the arm opening has a real profile.
    outline=((-.177,.13),(-.064,.048),(.064,.048),(.177,.13),
             (.33,.232),(.253,.362),(.192,.32),(.204,.723),
             (-.204,.723),(-.192,.32),(-.253,.362),(-.33,.232))
    for s in (-1,1):
        p=[point(u,v,s*.036) for u,v in outline]
        faces=((0,1,2,3),(0,3,6,9),(6,7,8,9),(3,4,5,6),(9,10,11,0))
        kit.cur.add(p,faces if s==1 else [q[::-1] for q in faces],col)
    for a,b in zip(outline,outline[1:]+outline[:1]):
        quad(point(*a,.036),point(*a,-.036),point(*b,-.036),point(*b,.036),col)
    # An inset crew neckline reads as a curved rib, even at aisle distance.
    def neck(j,r):
        a=pi*j/8
        return point(r*cos(a),.053+.752*r*sin(a),.0378)
    for j in range(8):
        quad(neck(j,.049),neck(j+1,.049),neck(j+1,.063),neck(j,.063),'978B81')
    if i is not None:
        picture(x,y+.039*size,z-.354*size,.249*size,.187*size,i)


def rail(x,y,z,n,kids,phase):
    size=.68 if kids else 1
    pitch=.706*size
    w=n*pitch+.108
    for s in (-1,1):
        u=x+s*w*.5
        surface(u,y,.016,.068,.486,.038,LINE)
        surface(u,y,.054,.032,.032,z-.054,LINE)
    tube((x-w*.5-.027,y,F+z),(x+w*.5+.027,y,F+z),.021,LINE)
    for i in range(n):
        colors=CHILD if kids else FABRIC
        pattern=(i+phase)%2+2*kids if (i+phase)%3!=2 else None
        shirt(x+(i-(n-1)*.5)*pitch,y,z,size,colors[(i+phase)%len(colors)],pattern)


def hanging(x,y,z,length,kids,count):
    # Side-on profile. The raised shoulder sits directly under each hook.
    for j in range(count):
        u=x+.101*(j-(count-1)*.5)
        c=(CHILD if kids else FABRIC)[j//4]
        d=.164 if kids else .221
        hem=z-length+.021*(j%3)
        tube((u,y,F+z-.092),(u,y,F+z),.007,LINE,5)
        for off in (-.043,.043):
            profile=[(u+off,y+v,F+q) for v,q in
                     ((-d,hem),(d,hem),(d,z-.184),(.037,z-.083),
                      (-.037,z-.083),(-d,z-.184))]
            if off<0:
                kit.cur.add(profile,[(5,4,3,2,1,0)],c)
                left=profile
            else:
                kit.cur.add(profile,[(0,1,2,3,4,5)],c)
                for i in range(6):
                    quad(left[i-1],left[i],profile[i],profile[i-1],c)


def tee_print(x,y,z,index):
    # Ink faces straight up on the folded top. The row looks from +Y.
    u,v=(index%4)*.25,1-(index//4)*.2
    kit.cur.uv[len(kit.cur.f)]=[(u+s,v-t*.8) for s,t in
                              ((.005,.24),(.245,.24),(.245,.01),(.005,.01))]
    quad(*[(x+s*.101,y+.025+t*.076,F+z+.0015) for s,t in
           ((1,1),(-1,1),(-1,-1),(1,-1))],'sign:shop_print_items')
    def collar(k,r):
        a=k*pi/8
        return x+r*cos(a),y-.131+.98*r*sin(a),F+z+.001
    for j in range(8):
        quad(collar(j,.038),collar(j,.051),collar(j+1,.051),collar(j+1,.038),'9A938C')


def folded(x,y,z,i,n,colors):
    # One solid stack, with the folds carried by the front profile. No
    # duplicate fabric faces between layers on the rear wall.
    col=colors[i%len(colors)]
    w=.337+.004*(i%3)
    top=z+.053*n
    a,b=x-w/2,x+w/2
    v=y+.139
    for j in range(n):
        z0=F+z+.053*j
        for p,q,t in ((0,.048,col),(.048,.053,'5E5857')):
            quad((b,v,z0+p),(a,v,z0+p),(a,v,z0+q),(b,v,z0+q),t)
    for p,q in (((a,v),(a,y-.14)),((a,y-.14),(b,y-.14)),((b,y-.14),(b,v))):
        quad((*p,F+z),(*q,F+z),(*q,F+top),(*p,F+top),col)
    quad((b,v,F+top),(a,v,F+top),(a,y-.14,F+top),(b,y-.14,F+top),col)


def shoes(x,y,z,col):
    for s in (-1,1):
        u=x+.052*s
        slab(u,y,F+z,.09,.18,.021,.032,'F4EEE9',base=False)
        slab(u,y,F+z+.021,.083,.165,.048,.023,col,1,base=False)
        surface(u,y-.032,z+.069,.079,.087,.035,col)
        surface(u,y+.032,z+.069,.065,.017,.007,MILK)


def apparel(x,key,stock):
    kids=key=='miki'
    joinery='FCF8F0' if kids else 'E7E6E0'
    trim='DD3B25' if kids else 'B2AC9E'
    # Bright portals at MIKI HOUSE. UNIQLO has uninterrupted white cubbies,
    # with the colours graded across the rails and fold tables.
    for s in (-1,1):
        u=x+4.318*s
        rack(u,80.626,4.68,5,joinery)
        for j in range(-2,3):
            if j in (-2,2) or not kids:
                box((u+j*.925,80.612,F+1.52),(.027,.45,2.238),trim)
        for j in range(10):
            for r in range(5):
                if kids and r==2 and j%2:
                    stock.append((shoes,u+.463*(j-4.5),80.67,.387+r*.457,CHILD[j%8]))
                else:
                    folded(u+.463*(j-4.5),80.67,.387+r*.457,j+r+2*(s>0),4+(j*7+r)%4,CHILD if kids else FABRIC)
    for s in (-1,1):
        box((x+1.78*s,80.545,F+1.545),(.131,.298,3.045),trim)
    box((x,80.545,F+3.053),(3.675,.299,.133),trim)
    rail(x,80.978,2.67,5 if kids else 4,kids,3)
    # Low rail in the central portal, with different colours from the top tier.
    tube((x-1.776,80.978,F+1.523),(x+1.776,80.978,F+1.523),.021,LINE)
    hanging(x,80.978,1.523,.637 if kids else .912,kids,32)
    rail(x-4.432,83.706,1.64 if kids else 2.05,7 if kids else 6,kids,0)
    rail(x+4.408,82.313,1.86,6 if kids else 5,kids,6)
    table(x+4.326,84.008,3.811,1.032,.86,joinery,'E9DBC5')
    table(x+3.94,85.93,2.775,1.097,.749,'F3EBDD' if kids else 'wall:AC805D',joinery,base=0.)
    for u,v,z,n in ((x+4.326,84.008,.86,9),(x+3.94,85.93,.749,7)):
        for j in range(n):
            for r in (-1,1):
                p=u+(j-(n-1)*.5)*.375
                if kids and r==1:
                    stock.append((shoes,p,v+.235,z,CHILD[j%8]))
                else:
                    layers=3+(j+r)%4
                    folded(p,v+r*.196,z,j+2*r,layers,CHILD if kids else FABRIC)
                    if j%3!=1:
                        stock.append((tee_print,p,v+r*.196,z+.053*layers,(j+r)%2+2*kids))
    if kids:
        # Two vermilion portals, each carried down to the plinth.
        for s in (-1,1):
            u=x+4.286*s
            for t in (-1,1):
                surface(u+t*1.919,80.985,.016,.106,.142,2.981,trim)
            surface(u,80.985,2.891,3.731,.139,.106,trim)
        for i in range(10):
            box((x,84.952,F+3.342+i*.119),(13.591,.007,.009),'CBC7C5')
    else:
        for j in (-1,0,1):
            for t in (-1,1):
                for v in (81.21,82.479,83.993):
                    disc(x+t*4.321+j*1.359,v,F+3.167,.139,.023,LINE,12)
                    disc(x+t*4.321+j*1.359,v,F+3.157,.095,.011,'light:FFFDF7',12)


def display(x,y,z,w,d,h,trim):
    """Four slim posts and a low, glazed display cabinet."""
    for s in (-1,1):
        box((x+s*(w-.025)*.5,y,F+z+h*.5),(.012,d-.046,h),'glass:DAE9EF',caps=(False,False))
        for t in (-1,1):
            box((x+s*(w-.024)*.5,y+t*(d-.022)*.5,F+z+h*.5),(.023,.026,h),trim,
                caps=(False,False))
    box((x,y+(d-.025)*.5,F+z+(h-.031)*.5),(w-.05,.012,h-.033),'glass:C9E7ED',caps=(False,False))
    box((x,y,F+z+h+.009),(w,d,.02),'glass:DCEEF2')
    box((x,y+(d-.027)*.5,F+z+h-.017),(w-.04,.025,.035),trim,caps=(True,False))


def carton_row(x,y,z,n,start):
    for j in range(n):
        i=(j//2+start)%4
        u=x+(j-(n-1)*.5)*.307
        h=(.188,.151,.195,.219)[i]
        surface(u,y,z,.282,.15,h,('CEE1E4','22242B','444D5D','D5CFC7')[i])
        picture(u,y+.0768,z+.5*h,min(.274,h*1.27),.945*h,4+i)


def watch(x,y,z,tint):
    slab(x,y,F+z,.159,.126,.017,.01,BLACK,1,base=False)
    box((x,y,F+z+.088),(.048,.051,.142),tint)
    axis=F+z+.096
    tube((x,y+.023,axis),(x,y+.039,axis),.043,LINE,10)
    tube((x,y+.039,axis),(x,y+.042,axis),.034,'1E2B35',10,caps=(False,True))
    for side in (-1,1):
        beam((x,y+.044,F+z+.096),(x+side*.02,y+.044,F+z+.096+.013),.003,.003,MILK)


def electronics(x,stock):
    for k in range(3):
        u=x+(k-1)*4.29
        rack(u,80.628,4.16,4,'C1BBB0',.648,.494)
        for r in range(4):
            carton_row(u,80.687,.648+.494*r,12,3*k+r)
    # Raised lit watch counters on one side. The dark opposite end is for
    # electronics with a full-height product image behind the low plinth.
    for u,v,w,h in ((x-4.55,83.997,3.981,.709),(x+3.94,85.93,2.789,.826)):
        table(u,v,w,1.072,h,'302B28','EEE8DE',base=0 if v>85 else .016)
        display(u,v,h,w-.092,.925,.474,LINE)
        for r in range(2):
            for j in range(int(w*3)):
                p=u+(j-(int(w*3)-1)*.5)*.291
                surface(p,v+.17-r*.365,h,.228,.203,.084+r*.177,'E9E4DB')
                stock.append((watch,p,v+.17-r*.365,h+.084+r*.177,(BLACK,BRASS,LINE)[(j+r)%3]))
    # AAS's portrait case at the aisle edge. Place it behind the watch row.
    u=x+3.94
    for t in (-1,1):
        surface(u+.615*t,85.434,.826,.046,.041,1.414,LINE)
    surface(u,85.434,1.322,1.189,.051,.928,'252327')
    picture(u,85.463,1.774,1.095,.826,7)
    table(x+4.537,83.43,4.26,1.127,.754,'423A35','B4A99D')
    carton_row(x+4.537,83.772,.754,13,2)
    for i in range(3):
        u=x+4.537+(i-1)*1.368
        surface(u,83.113,.754,1.302,.103,1.335,'2A2525')
        picture(u,83.168,1.494,1.258,.944,4+i)


def souvenir(x,y,z,i,r):
    # The inverted Mount Fuji porcelain cups and pale wooden boxes are
    # visible in the operator's photographs of いっぴんさん。
    # Colour and glaze share the same wavy edge. A decal lifted above a
    # round section would pass through the facets between vertices.
    n=12
    def ring(h):
        out=[]
        for j in range(n):
            a=2*pi*j/n
            z1=h if h is not None else (.119 if j%2 else .076+.012*((j+i+r)%3))
            p=.097-.356*z1
            out.append((x+p*cos(a),y+p*sin(a),F+z+z1))
        return out
    base,line,rim=ring(0),ring(None),ring(.155)
    for j in range(n):
        quad(base[j-1],base[j],line[j],line[j-1],('354D88','CD542E')[i%2])
        quad(line[j-1],line[j],rim[j],rim[j-1],'F8F0E0')
    kit.cur.add(rim,[tuple(range(n))],'F8F0E0')


def treats(x,y,z,n,start,japan):
    # Show an upright carton above each stack. Different paper sleeves for
    # the nationwide counter and the regional Kansai confectionery shop.
    for j in range(n):
        i=2*japan+(start+j//3)%2
        u=x+.315*(j-(n-1)*.5)
        total=1+(j+start)%3
        h=.043*total
        surface(u,y+.021,z,.292,.165,h,('B43831','82A277','284675','E3B965')[i])
        for k in range(total):
            v=y+.105
            t=F+z+.043*k
            quad((u+.146,v,t+.035),(u-.146,v,t+.035),(u-.146,v,t+.043),(u+.146,v,t+.043),
                 ('EEE3CB','B4B385','F4D89B','F4DFC4')[i])
        surface(u,y-.099,z,.291,.048,h+.185,'DAC8B1')
        picture(u,y-.073,z+h+.0925,.245,.18,8+i)


def souvenirs(x,key,stock):
    japan=key=='japan'
    craft=key=='ippin'
    wood=FINISH[key][1]
    trim='292629' if japan else 'C49A67'
    for k in range(4):
        u=x+(k-1.5)*3.29
        rack(u,80.643,3.226,4,wood,.493,.491)
        for r in range(4):
            z=.493+.491*r
            if craft:
                for j in range(8):
                    v=u+.377*(j-3.5)
                    if (k+r)%3==0:
                        stock.append((souvenir,v,80.788,z,j,r))
                    else:
                        surface(v,80.753,z,.273,.188,.242,'E7CD99')
                        box((v,80.85,F+z+.113),(.044,.009,.211),'8E5240')
            else:
                treats(u,80.749,z,9,k+r,japan)
    for s in (-1,1):
        u=x+s*(4.52 if japan else 4.4)
        if craft:
            # Central diagonal lattice clear of the lightbox.
            for i in range(9):
                a=u-1.81+.403*i
                beam((a-.25,84.984,F+3.342),(a+.25,84.984,F+4.376),.026,.024,wood)
                beam((a+.25,85.012,F+3.342),(a-.25,85.012,F+4.376),.026,.024,wood)
        if japan and s<0:
            for r in range(2):
                p=u+.061*r
                table(p,82.002+1.661*r,3.09,1.192,.717+.103*r,trim,'C9A373',r=.386)
                treats(p,82.173+1.661*r,.717+.103*r,8,r,japan)
            continue
        table(u,83.75,4.061,1.234,.64,wood,trim)
        if craft:
            for i in range(3):
                v=u+(i-1)*1.299
                surface(v,83.49,.64,1.191,.603,.497+.116*(i%2),wood)
                for j in range(4):
                    p=v+(j-1.5)*.272
                    stock.append((souvenir,p,83.621,1.137+.116*(i%2),j,i))
                    surface(p,84.086,.64,.214,.191,.219,'E8CC9E')
        else:
            display(u,83.75,.64,3.975,1.111,.642,BRASS)
            for r in range(2):
                v=83.942-r*.422
                surface(u,v,.64,3.827,.395,.039+r*.251,'D1B78F')
                treats(u,v,.679+r*.251,11,r+(s>0),japan)
    # Keep the freestanding fixture on its original blocker, but give the
    # two regional souvenir stores different ends and merchandise.
    u=x+3.94
    table(u,85.93,2.781,1.171,.716,wood,trim,base=0,r=.442 if japan else .051)
    if japan:
        # The black column standing on a red gondola is cropped to the
        # existing free-standing case instead of closing the aisle.
        surface(u,85.673,.716,1.152,.303,1.658,'262632')
        picture(u,85.829,1.937,1.019,.744,18)
        for j in (-1,1):
            surface(u+.289*j,85.883,.716,.519,.114,.792,'B93426')
            for k in range(3):
                picture(u+.289*j,85.942,.854+.245*k,.358,.222,10+(j>0))
        treats(u,86.322,.716,7,0,True)
        return
    if craft:
        for j in range(7):
            v=u+.348*(j-3)
            for r in range(2):
                surface(v,85.808,.716+.20*r,.311,.338,.20,'ECD4AF' if r==0 else 'E5BD8A')
            stock.append((souvenir,v,85.808,1.116,j,0))
            stock.append((souvenir,v,86.229,.716,j+1,1))
    else:
        for r in range(2):
            v=86.322-.441*r
            if r:
                surface(u,v,.716,2.27,.41,.197,wood)
            treats(u,v,.716+.197*r,7,r,japan)


def chair(x,y,tone,dark,kind):
    if kind=='stool':
        foot=.016 if y<85 else 0.  # The concourse outside has no shop floor inlay.
        turned(x,y,F+foot,((.225,0),(.198,.039),(.046,.054),(.041,.668-foot)),dark,10)
        turned(x,y,F+.668,((.195,0),(.215,.032),(.212,.083)),tone,12)
        return
    for side in (-1,1):
        for t in (-1,1):
            surface(x+.177*side,y+.174*t,.016,.034,.034,.411,dark)
    slab(x,y,F+.427,.479,.461,.08,.083,tone)
    if kind=='wood':
        for s in (-1,1):
            surface(x+s*.193,y+.204,.507,.034,.038,.345,dark)
        box((x,y+.204,F+.801),(.47,.047,.112),tone)
    else:
        slab(x,y+.194,F+.507,.463,.096,.319,.042,tone,3)
        if kind=='cafe':
            for s in (-1,1):
                slab(x+.212*s,y,F+.507,.069,.363,.149,.031,tone)


def bowl(x,y,z,key,i):
    """Display food silhouettes at table scale. No simulated price cards."""
    white='FFF3E3'
    if key in ('jade','soup','washoku'):
        if key=='jade' and i%2:
            turned(x,y,F+z,((.111,0),(.111,.082),(.094,.086),(.094,.049)), 'DAB584')
            for j in range(4):
                a=j*pi*.5
                turned(x+.053*cos(a),y+.053*sin(a),F+z+.049,
                       ((.032,0),(.039,.029),(.014,.058)),white,6)
        else:
            turned(x,y,F+z,((.063,0),(.071,.024),(.132,.117),(.131,.129)),
                   white if i%2 else '3E3130',12)
            turned(x,y,F+z+.129,((.116,0),(.115,.002)),('DB9335','93512D','D99657')[i%3],10)
            for j in range(3):
                turned(x-.047+j*.047,y+.023*sin(j*5),F+z+.131,
                       ((.021,0),(.018,.014)),('75A240','F1C78D','A85239')[j],6)
        return
    if key=='fresh':
        alpha=('DC7228','C5B444','A0B652','AD4843')[i%4]
        turned(x,y,F+z,((.042,0),(.044,.148),(.028,.183),(.021,.198)),alpha,8)
        turned(x,y,F+z+.198,((.024,0),(.024,.023)),white,8)
        return
    if key=='tully' and i%2:
        # Green takeaway cup and Japanese matcha drink.
        turned(x,y,F+z,((.046,0),(.048,.018),(.059,.138),(.066,.157)),white,10)
        turned(x,y,F+z+.018,((.051,0),(.064,.129)),'204C30' if i%3 else '8DAD5D',10,False)
        turned(x,y,F+z+.157,((.055,0),(.051,.019),(.02,.038)),white,8)
        tube((x+.024,y,F+z+.164),(x+.06,y,F+z+.268),.005,'1B604D',6)
        return
    if key in ('dior','tully'):
        turned(x,y,F+z,((.099,0),(.113,.009),(.11,.017)),white,8)
        if i%3==0:
            turned(x,y,F+z+.017,((.048,0),(.062,.086)),white)
            turned(x,y,F+z+.103,((.053,0),(.052,.002)),'563328')
            tube((x+.052,y,F+z+.047),(x+.078,y,F+z+.083),.014,white)
        else:
            turned(x,y,F+z+.017,((.069,0),(.068,.06),(.059,.075)),
                   ('F1C378','824830','BC5363','E4D5C0')[i%4])
            turned(x,y,F+z+.092,((.015,0),(.022,.018),(.012,.028)),'E6D6C1',6)
        return
    if key=='sakura':
        turned(x,y,F+z,((.046,0),(.044,.214),(.017,.267),(.016,.334)),
               ('60352E','33392B','785135','325445')[i%4],8,False)
        turned(x,y,F+z+.334,((.018,0),(.018,.033)),BRASS,8)
        box((x,y+.045,F+z+.137),(.063,.004,.109),white)
        return
    if key=='wolf' and i%2==0:
        # Grilled skewers pictured on the KIX menu in July.
        slab(x,y,F+z,.397,.229,.026,.034,'F4E8D4',base=False)
        for s in (-1,1):
            tube((x-.167,y+s*.044,F+z+.055),(x+.175,y+s*.044,F+z+.055),.007,'CAB28E',6)
            for k in range(4):
                surface(x-.113+.061*k,y+s*.044,z+.026,.055,.058,.055,
                        ('72402D','975732','AA6638')[(i+k)%3])
        return
    if key=='wolf':
        surface(x,y,z,.411,.271,.029,'885A39')
        slab(x,y,F+z+.029,.362,.173,.035,.073,'DFA55B',base=False)
        for j in range(4):
            turned(x+.076*(j-1.5),y,F+z+.064,((.037,0),(.036,.014)),'BE3C27',7)
        return
    surface(x,y,z,.231,.217,.019,'8E633B')
    rice=key=='onigiri'
    bun='FCF2DE' if rice else 'DF9546'
    turned(x,y,F+z+.019,((.08,0),(.087,.036)),bun)
    for j,c in enumerate(('6C8736','734024','EAAC40')):
        turned(x,y,F+z+.055+j*.019,((.086,0),(.093,.019)),c,8)
    turned(x,y,F+z+.112,((.086,0),(.088,.019),(.052,.048)),bun)
    if rice:
        box((x,y+.088,F+z+.09),(.087,.016,.129),'302D26')


def chairs(x,key,s,stock):
    """Low counter stools, lounge seating and wood dining sets."""
    dark='382F28'
    kind,tone={
        'dior':('cafe','D9D7CF'),'washoku':('wood','3C3027'),
        'jade':('padded','D9C2A7'),'wolf':('stool','2F2D2B'),
        'tully':('cafe','6A4536'),'sakura':('stool','704737'),
        'soup':('stool','DCC39D'),'king':('wood','A86339'),
        'fresh':('stool','605637'),'onigiri':('stool','B89159'),
    }[key]
    top=FINISH[key][1]
    if kind=='stool':
        count=3 if key=='wolf' else 5
        table(x,83.39,2.53 if key=='wolf' else 4.29,.63,.971,top,'E9DDC9')
        for j in range(count):
            chair(x+.796*(j-(count-1)*.5),84.106,tone,dark,kind)
    else:
        for i in range(2):
            u=x+(i-.5)*(1.859 if key=='jade' else 2.201)
            if kind=='cafe':
                turned(u,83.463,F+.016,((.277,0),(.102,.06),(.076,.705)),tone)
                turned(u,83.463,F+.721,((.593,0),(.593,.055)),top,20)
            else:
                table(u,83.463,1.682,.936,.776,dark,top)
            for j in (-1,1):
                chair(u+.379*j,84.251,tone,dark,kind)
            if key=='dior':
                stock.append((bowl,u,83.461,.776,key,i+s+2))


def espresso(x,y,z,mat):
    """Counter-mounted espresso machine with group heads and a drip tray."""
    surface(x,y,z,1.05,.537,.076,'metal:7E7873')
    surface(x,y-.128,z+.076,1.01,.248,.457,mat)
    box((x,y,F+z+.478),(1.081,.55,.207),'metal:777573')
    box((x,y+.276,F+z+.478),(1.02,.016,.124),'393733')
    for j in range(3):
        p=x+.327*(j-1)
        turned(p,y+.144,F+z+.283,((.055,0),(.064,.082),(.086,.099)),LINE,8)
        box((p,y+.283,F+z+.486),(.111,.016,.062),'light:ADD3CA')
        tube((p,y+.192,F+z+.323),(p+.076,y+.333,F+z+.33),.017,BLACK,6)
    for j in range(14):
        box((x+.068*(j-6.5),y+.145,F+z+.077),(.021,.208,.005),BLACK)


def rear_counter(x,key,trim,stock):
    menu=('fresh','king','washoku','onigiri','soup','wolf','jade','tully')
    table(x,80.863,12.858,.917,.919,trim,'DCD5CA')
    if key in ('sakura','tully','dior','fresh'):
        for s in (-1,1):
            u=x+4.302*s
            for r in range(2):
                z=1.459+.473*r
                box((u,80.535,F+z-.027),(3.768,.469,.054),trim)
                box((u,80.75,F+z-.062),(3.731,.025,.015),'light:E9D7B3')
                for j in range(5 if key!='sakura' else 10):
                    step=.315 if key=='sakura' else .672
                    stock.append((bowl,u+(j-(4.5 if key=='sakura' else 2))*step,80.589,z,key,j+r))
            if key!='sakura':
                espresso(x+1.82*s,81.011,.919,trim)
            else:
                for j in range(8):
                    stock.append((bowl,u+.237*(j-3.5),81.118,.919,key,j))
        if key=='dior':
            verticals(x,80.319,2.988,1.047,1.925,33,'625D61')
        if key=='sakura':
            verticals(x,80.318,3.412,.961,2.134,43,'9E7253')
    else:
        for s in (-1,1):
            u=x+4.304*s
            if key=='washoku':
                # Framed woodblock subjects, as on the inside dining wall.
                box((u,80.374,F+1.936),(4.626,.127,2.016),'362F2B')
                picture(u,80.441,1.936,4.539,1.942,12+(s==1))
            elif key=='soup':
                verticals(u,80.318,3.368,.975,2.122,18,'BDA078')
                box((u,80.377,F+2.927),(3.981,.162,.087),'light:E1C8A1')
            else:
                surface(u,80.61,.919,3.481,.468,.652,'metal:86837E')
                box((u,80.854,F+1.273),(3.322,.043,.381),'443E3D')
                box((u,80.688,F+2.191),(3.72,.755,.142),'metal:BBB8B0')
                for j in range(10):
                    t=u+.312*(j-4.5)
                    box((t,80.88,F+1.477),(.049,.024,.018),'metal:B2AB98')
                    box((t,80.95,F+2.115),(.126,.216,.011),'393D3E')
    if key in menu:
        lightbox(x,80.343,2.289,2.676,menu.index(key))
    if key in ('wolf','jade','king','onigiri'):
        for j in range(5):
            u=x+(j-2)*.469
            box((u,80.908,F+1.123),(.357,.292,.407),'metal:6C7073')
            box((u,81.065,F+1.248),(.273,.031,.076),'282A2B')


def takeaway(x,key,trim,stock):
    """Use the same walking footprint for different cabinets and seating."""
    u=x+3.94
    if key in ('wolf','sakura','soup'):
        table(u,85.689,2.76,.67,.964,trim,'F4EADE',base=0)
        for j in range(3):
            chair(u+.784*(j-1),86.256,'352E27' if key!='soup' else 'D3B38C','362D26','stool')
        if key=='sakura':
            for j in range(4):
                stock.append((bowl,u+.265*(j-1.5),85.73,.964,key,j))
        elif key=='wolf':
            # Illustrated counter card, without copying the pictured prices.
            p=u+.602
            surface(p,85.734,.964,.262,.146,.012,LINE)
            surface(p,85.734,.976,.224,.014,.31,'DFD5BD')
            picture(p,85.744,1.131,.206,.286,19)
        return
    height=.582 if key=='washoku' else .829 if key=='dior' else .743
    table(u,85.93,2.784,1.157,height,trim,'E8E0D6',base=0,r=.108 if key=='dior' else .044)
    if key=='fresh':
        for j in range(11):
            p=u+.23*(j-5)
            for k in range(3):
                stock.append((bowl,p,85.93+(k-1)*.198,height,key,j//4+k))
        return
    display(u,85.93,height,2.654,1.072,.551,BRASS if key=='dior' else LINE)
    if key=='king':
        for j in range(4):
            p=u+.605*(j-1.5)
            surface(p,85.93,height,.513,.687,.067+(j%2)*.104,'7F512F')
            stock.append((bowl,p,86.022,height+.067+(j%2)*.104,key,j))
        return
    for r in range(2):
        v=86.151-.437*r
        step=.383 if key in ('jade','washoku') else .43
        surface(u,v,height,2.497,.337,.043+.223*r,'6B5241' if key=='washoku' else 'D4CAB7')
        n=6 if key in ('washoku','tully','jade') else 5
        for i in range(n):
            stock.append((bowl,u+step*(i-(n-1)*.5),v,height+.043+.223*r,key,i+2*r))


def washoku_case(x):
    """Lmaga, June 2026. Armour case, sloped food samples, white curtains.
    https://assets.funliday.com/posts/wp-content/uploads/2026/06/02121600/kansaiaprnrl_17.jpg
    """
    u,v=x-2.658,84.104
    table(u,v,.997,1.074,.209,'C4A782','B9996F')
    display(u,v,.209,.981,1.039,2.389,'A29D89')
    # A display stand under the black segmented armour.
    dark='1F1D21'
    gold='metal:BA9550'
    surface(u,v,.209,.77,.628,.059,dark)
    surface(u,v-.083,.268,.073,.082,1.613,BLACK)
    for s in (-1,1):
        p=u+s*.144
        slab(p,v+.08,F+.268,.16,.32,.093,.063,dark,base=False)
        for j in range(5):
            surface(p,v+.106,.361+j*.076,.123+.009*j,.154,.076,dark)
            box((p,v+.187,F+.421+j*.076),(.113+.009*j,.009,.011),gold)
        # Arm guards and plates hanging from the shoulders.
        for j in range(5):
            a=u+s*(.288+j*.013)
            h=1.428-.074*j
            surface(a,v,h,.154,.307,.068,dark)
            box((a,v+.157,F+h+.014),(.15,.009,.012),gold)
        tube((u+.326*s,v,F+1.212),(u+.278*s,v+.078,F+.878),.056,dark,8)
    for j in range(7):
        w=.717-j*.041
        h=.71+.055*j
        surface(u,v,h,w,.362-.013*j,.055,dark)
        box((u,v+.184-.0065*j,F+h+.013),(w-.013,.009,.009),'7E6543')
    slab(u,v,F+1.095,.491,.343,.414,.123,dark,3,base=False)
    for h in (1.172,1.392,1.464):
        box((u,v+.175,F+h),(.318,.014,.013),'65503B')
    tube((u,v+.145,F+1.282),(u,v+.188,F+1.282),.089,gold,14)
    tube((u,v+.188,F+1.282),(u,v+.192,F+1.282),.069,'735730',12,caps=(False,True))
    turned(u,v,F+1.509,((.146,0),(.111,.234)),dark,12)
    turned(u,v,F+1.669,((.228,0),(.192,.112),(.15,.206),(.086,.227)),dark,14)
    # Gilded crest. One tapered continuous ribbon with outward horns.
    for s in (-1,1):
        edge=[(u+s*a,v+.182,F+h) for a,h in
              ((0,1.856),(.109,1.881),(.183,1.964),(.241,2.179),
               (.146,2.012),(.081,1.965),(0,1.951))]
        kit.cur.add(edge,[(0,1,5,6),(1,2,4,5),(2,3,4)] if s<0 else
                    [(6,5,1,0),(5,4,2,1),(4,3,2)],gold)
    for s in (-1,1):
        disc(u+s*.34,v+.35,F+.209,.059,.043,'light:EEDDBB',10)

    u=x-4.965
    table(u,84.14,3.441,1.336,.432,'382E26','D5B171')
    display(u,84.14,.432,3.413,1.308,1.073,'C3B290')
    for r in range(2):
        y=84.402-r*.548
        z=.704+.458*r
        surface(u,y-.087,.432,3.143,.128,z-.442,'5D4631')
        for j in range(7):
            a=u+(j-3)*.455
            # Raised rim, rice, fried cutlet and garnish on a black tray.
            # Rotate as a single object so every dish rests on its support.
            start=len(kit.cur.v)
            slab(a,y,F+z-.036,.436,.452,.036,.035,'272323')
            turned(a+.096,y,F+z,((.079,0),(.098,.036),(.089,.047)),'EFE5CA',10)
            turned(a+.096,y,F+z+.047,((.072,0),(.059,.028)),'FCF0D3',10)
            if (r+j)%3:
                turned(a-.099,y,F+z,((.082,0),(.091,.032)),MILK,10)
                for k in (-1,0,1):
                    colour=('AE5520','CD8437','904515')[(r+j+k)%3]
                    surface(a-.099+k*.043,y,z+.032,.039,.122-.022*abs(k),.023,colour)
            else:
                turned(a-.099,y,F+z,((.061,0),(.102,.071)),BLACK,10)
                turned(a-.099,y,F+z+.071,((.089,0),(.088,.003)),'B57D3D',10)
                for k in (-1,0,1):
                    turned(a-.099+k*.038,y+.018*k,F+z+.074,((.016,0),(.015,.012)),
                           ('E4B96B','6C9343','9E4A25')[k],7)
            for n in range(start,len(kit.cur.v)):
                px,py,pz=kit.cur.v[n]
                t,q=py-y,pz-(F+z)
                kit.cur.v[n]=(px,y+t*.6+q*.8,F+z+q*.6-t*.8)
    for j in range(4):
        p=x-6.317+j*.898
        box((p,84.608,F+2.441),(.799,.018,1.623),'F1ECE1')
        picture(p,84.619,2.132,.626,.626,16+j%2)


def lit_stall(x,key,stock):
    """Keep characteristic fixtures in the mid-distance model. Only move
    small food, bottles and appliance details to the near batch."""
    trim=FINISH[key][1]
    for s in (-1,1):
        u=x+4.538*s
        # Two structural columns at (±143,85) carry the live AGT guideway.
        # Return the end tenants' counter and chairs around the inner edges.
        if key=='tully' and s>0:
            u-=.514
        if key=='washoku' and s==-1:
            washoku_case(x)
        elif key=='fresh' and s==-1:
            u=x-3.943
            table(u,83.967,3.613,1.193,1.083,trim,'BFC2BA')
            till(u+.967,84.033,1.083)
            espresso(u-.717,83.887,1.083,BLACK)
        elif key not in ('jade','washoku','dior','soup','fresh') and s==-1:
            h=.878 if key in ('tully','sakura') else .804
            table(u,83.731,4.309,1.302,h,trim,'DDD3C0')
            if key in ('tully','sakura','onigiri'):
                display(u,83.731,h,4.106,1.23,.514,BRASS if key=='sakura' else LINE)
            n=9 if key=='sakura' else 6
            for j in range(n):
                stock.append((bowl,u+3.66*((j+.5)/n-.5),83.978,h,key,j+1))
        else:
            shift=.336 if key=='jade' and s<0 else -1.172 if key=='wolf' else 0.
            chairs(u+shift,key,s,stock)
        if key in ('washoku','sakura','wolf','tully','soup'):
            for i in range(3):
                q=u+(i-1)*1.387
                z=2.507+.13*((i+s)%2)
                tube((q,82.988,F+z),(q,82.988,F+3.25),.012,BLACK,5)
                if key in ('washoku','sakura'):
                    globe(q,82.988,F+z,.206,'light:E1D7C1',1,1.13,10)
                else:
                    turned(q,82.988,F+z,((.181,0),(.16,.04),(.038,.199)),trim)
                    disc(q,82.988,F+z-.015,.167,.016,'light:F2E1C2',12)
    rear_counter(x,key,trim,stock)
    takeaway(x,key,trim,stock)
    if key in ('jade','wolf'):
        # The red column belongs to the shared edge of these two restaurants.
        p=x+(5.844 if key=='wolf' else -6.371)
        w=1.589 if key=='wolf' else .759
        box((p,84.32,F+1.636),(w,.958,3.262),'AA3028')
        if key=='wolf':
            box((p,84.818,F+1.877),(1.456,.068,.871),BLACK)
            picture(p,84.856,1.877,1.393,.805,14)
        if key=='jade':
            # Small brass lattice screen on the navy pier facing the gates.
            a=x+6.326
            box((a,84.712,F+1.635),(.911,.274,3.265),'1B2741')
            for u in (-.381,-.189,.189,.381):
                box((a+u,84.852,F+1.628),(.017,.015,3.24),BRASS)
            for j in range(10):
                box((a,84.869,F+.208+j*.317),(.88,.017,.015),BRASS)
            box((a,84.897,F+1.974),(.706,.043,.953),'192235')
            picture(a,84.922,1.974,.645,.891,15)
            for k in range(9):
                box((x+1.557*(k-4),82.321,F+3.151),(.106,3.538,.169),'392D25')
            for k in range(3):
                box((x,81.103+k*1.112,F+3.091),(13.61,.124,.097),'59483B')
    if key=='onigiri':
        for i in range(29):
            box((x+.468*(i-14),84.955,F+3.267),(.467,.049,.122),STRIPES[i%5])
        for s in (-1,1):
            for j in range(5):
                box((x+s*(5.971+.19*j),84.826,F+1.615),(.188,.106,3.219),STRIPES[(j+s)%5])
    elif key=='dior':
        # Pale cannage is concentrated on the end window. Keep the more
        # transparent side clear for the existing passenger view through it.
        for i in range(6):
            u=x-6.227+.731*i
            for j in range(4):
                h=F+.522+j*.742
                p=((u,84.818,h-.371),(u+.365,84.818,h),(u,84.818,h+.371),(u-.365,84.818,h))
                for k in range(4):
                    beam(p[k-1],p[k],.016,.017,'D5C7AF')
        for s in (-1,1):
            box((x+s*4.396,84.796,F+1.613),(4.493,.024,3.159),'glass:C8E6ED')
            for t in (2.140,6.65):
                box((x+s*t,84.798,F+1.627),(.039,.078,3.233),'D4C5AD')
            for h in (.074,3.184):
                box((x+s*4.396,84.8,F+h),(4.456,.072,.092),'D4C5AD')
            u=x+4.856*s
            for j in range(6):
                a=u+.546*(j-2.5)
                beam((a-.488,84.954,F+3.336),(a+.488,84.954,F+4.476),.015,.016,'D4C5AD')
                beam((a+.488,84.968,F+3.336),(a-.488,84.968,F+4.476),.015,.016,'D4C5AD')
    elif key=='soup':
        verticals(x,84.959,13.266,4.346,.182,64,'7B8E51')
    elif key=='sakura':
        # A dark bamboo return and a backlit service ledge (Kineya opening photo).
        box((x-6.046,84.806,F+1.643),(1.513,.133,3.267),'483B31')
        verticals(x-6.046,84.882,1.485,.067,3.137,22,'604435')
        box((x-6.046,84.911,F+2.84),(1.353,.038,.033),'light:D8BE90')
    elif key=='fresh':
        box((x+6.227,84.77,F+1.63),(1.218,.336,3.25),trim)
        box((x-5.791,84.77,F+1.63),(.115,.336,3.25),trim)
        box((x-6.667,84.77,F+1.63),(.197,.336,3.25),trim)
        for s in (-1,1):
            u=x-4.421+1.21*s
            tube((u,83.767,F+2.708),(u,83.767,F+3.246),.016,BLACK,5)
            box((u,83.767,F+2.663),(.047,.382,.163),'B18330')
        for v in (83.614,83.92):
            box((x-4.421,v,F+2.63),(2.789,.035,.042),BLACK)
        for i in range(3):
            u=x-4.421+.817*(i-1)
            disc(u,83.759,F+2.253,.126,.09,'light:F3C749',10)
            tube((u,83.759,F+2.343),(u,83.759,F+2.648),.014,BLACK,5)
        box((x-4.421,83.761,F+2.635),(2.38,.271,.027),'metal:423F38')


def shopfront(x,key,i):
    """One envelope per shop. Close-up stock can go away before its supports."""
    wall,trim,floor,ceil=FINISH[key]
    tint=PROMENADE[i][1]
    batch('air_shop_'+key,112)
    box((x,80.238,F+1.625),(14.361,.152,3.25),wall,caps=(False,False))
    box((x,82.536,F+3.931),(14.361,4.731,1.362),ceil)
    box((x,84.918,F+3.897),(14.366,.059,1.314),tint)
    for s in (-1,1):
        box((x+7.075*s,82.55,F+1.636),(.221,4.708,3.272),wall)
        box((x+6.904*s,84.787,F+1.638),(.119,.277,3.276),trim,caps=(False,False))
        box((x+4.1*s,82.012,F+3.225),(4.045,3.019,.071),
            'light:C1BCB8' if key in ('uniqlo','miki','tech') else ceil)
    # A separate inset finish keeps the common aisle, blockers and 3 passages intact.
    box((x,82.567,F+.008),(13.94,4.48,.016),floor,caps=(False,True))
    stock=[]
    service(x,key,trim,i,stock)
    batch('retail.'+key+'.display',51)
    if key in ('uniqlo','miki'):
        apparel(x,key,stock)
    elif key=='tech':
        electronics(x,stock)
    elif key in ('kansai','japan','ippin'):
        souvenirs(x,key,stock)
    else:
        lit_stall(x,key,stock)
    if stock:
        batch('retail.'+key+'.stock',24)
        for draw,*args in stock:
            draw(*args)


def casework(x,y,z=F):
    """Reeded doors, bronze kick and painted nosings as in phase4_2."""
    slab(x,y,z,2.635,1.012,.129,.132,'metal:655849',base=False)
    slab(x,y,z+.097,2.741,1.089,.483,.139,'597F9E')
    slab(x,y,z+.097,2.75,1.096,.022,.14,BRASS)
    for j in range(3):
        h=z+.564+j*.245
        slab(x,y,h,2.795,1.138,.052,.132,'E8E1D1')
        slab(x,y,h+.004,2.798,1.144,.022,.132,'7FAAC0')
    box((x,y,z+.974),(2.55,.142,.84),'CABFA9')
    # Fixed backing stock keeps depth in the low shelves at corridor distance.
    for j in range(2):
        for k in range(6):
            box((x+.428*(k-2.5),y,z+.699+j*.245),(.416,.456,.166),
                ('888670','718375','C0AB83','937163','B6B6AE','AA7859')[(k+2*j)%6])
    slab(x,y,z+1.314,2.64,.256,.084,.083,'wall:B59873')


def hardware(x,y,z):
    # Only the nearby batch needs the two shallow-fluted door fronts.
    for s in (-1,1):
        v=y+s*.546
        for j in range(2):
            u=x+(.614 if j else -.614)
            box((u,v,z+.343),(1.218,.012,.422),'70A0B9')
            for k in range(16):
                q=u+(k-7.5)*.074
                # A folded flute has just two visible faces.
                for dx in (-.014,.014):
                    a,b=(q+dx,v+s*.006),(q,v+s*.013)
                    if dx>0:
                        a,b=b,a
                    if s<0:
                        a,b=b,a
                    quad((*a,z+.141),(*a,z+.543),(*b,z+.543),(*b,z+.141),'7CABC3')
            h=z+.509
            q=u+(.263 if not j else -.263)
            box((q,v+s*.025,h),(.223,.022,.023),BRASS)
            for dx in (-.093,.093):
                box((q+dx,v+s*.014,h),(.018,.028,.019),BRASS)
        for j in range(3):
            h=z+.655+j*.245
            box((x,y+.496*s,h),(2.578,.011,.012),BRASS)
            for dx in (-1.28,1.28):
                box((x+dx,y+.496*s,h-.021),(.012,.015,.051),BRASS)


def cartons(u,y,z,side,key,row,spacing=.65):
    """Grouped facings, folded sleeves and stacks with a shadow gap between runs."""
    seed=tuple(SHOPS).index(key)+2*row+(side<0)
    for j in range(4):
        idx=(j+seed)%6
        x=u+(j-1.5)*spacing
        # The lower two shelves have 193 mm of clear height.
        if j==(seed%4) and key not in ('parfum','duty'):
            for s in (-1,1):
                flat_stack(x+.15*s,y+.348*side,z,key,idx,side,3,.282,.204)
        elif idx%3==1 and key in ('tea','market','gift'):
            for k in range(3):
                packet(x+(k-1)*.188,y+side*.384,z,side,key,idx,.166,.162)
        else:
            n=4 if (idx+row)%2 else 3
            pitch=.586/n
            w=pitch-.008
            for k in range(n):
                a=x+(k-(n-1)*.5)*pitch
                edge=y+side*(.46-.011*((k+seed)%3))
                h=.18-.015*(idx%3)
                l,r=a-side*w*.5,a+side*w*.5
                rear=edge-side*.19
                # The shelf and the second row conceal the underside and back.
                tint=SHOPS[key][idx%4]
                quad((l,rear,z+h),(r,rear,z+h),(r,edge,z+h),(l,edge,z+h),tint)
                quad((l,edge,z),(l,rear,z),(l,rear,z+h),(l,edge,z+h),tint)
                quad((r,edge,z),(r,edge,z+h),(r,rear,z+h),(r,rear,z),tint)
                label(a,edge,z+h/2,w,h,idx,side,key)
        # Each facing group carries one ticket for its own SKU.
        tile=6*tuple(SHOPS).index(key)+idx
        art(x,y+side*.574,z-.026,.095,.035,'shop_tags',tile,6,6,(0,side))


def niche(u,y,side):
    """Shelved arched recess below the opal canopy in pop0_02 and pop0_25."""
    def point(depth,r,t):
        return u+side*depth,y+r*cos(t),F+2.436+r*sin(t)
    # A single extruded arch avoids an intersecting box and cylinder at the spring.
    radius=.483
    profile=[(radius,1.054)]
    for j in range(17):
        t=j*pi/16
        profile.append((radius*cos(t),2.436+radius*sin(t)))
    profile.append((-radius,1.054))
    n=len(profile)
    vertices=[(u+side*d,y+b,F+h) for d in (-.31,.145) for b,h in profile]
    faces=[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)]
    faces.extend((tuple(reversed(range(n))),tuple(range(n,2*n))))
    kit.cur.add(vertices,faces,'EEE4D4')
    # Soft blush and lavender linings, with a warm return rather than a lit face.
    tint='D6C9E0' if side>0 else 'E5B5A8'
    box((u+side*.151,y,F+1.748),(.016,.834,1.377),tint)
    for j in range(16):
        a=j*pi/16
        b=(j+1)*pi/16
        if side>0:
            a,b=b,a
        kit.tri(point(.159,0,0),point(.159,.417,b),point(.159,.417,a),tint)
        for r0,r1,d0,d1,color in ((.417,.417,.145,.392,MILK),(.417,.486,.392,.392,MILK),
                                  (.486,.486,.392,.145,'E3D5C3'),(.402,.417,.18,.18,'light:CFC4D7' if side>0 else 'light:E5BAB1')):
            quad(point(d0,r0,a),point(d0,r0,b),point(d1,r1,b),point(d1,r1,a),color)
    for s in (-1,1):
        box((u+side*.268,y+s*.4515,F+1.748),(.248,.069,1.377),MILK)
        box((u+side*.184,y+s*.411,F+1.748),(.017,.016,1.377),'light:C8BED1' if side>0 else 'light:DAAE9C')
    for j in range(4):
        z=F+1.127+j*.368
        slab(u+side*.281,y,z,.282,.838,.037,.04,MILK,2)
        box((u+side*.424,y,z+.014),(.009,.76,.012),BRASS)
    # The medallion sits above the top cartons and clears the arch spring.
    tube((u+side*.157,y,F+2.636),(u+side*.173,y,F+2.636),.139,'C49569',20)
    tube((u+side*.173,y,F+2.636),(u+side*.18,y,F+2.636),.128,'F1E3CA',20)
    for j in range(5):
        a=j*2*pi/5
        p=y+.063*cos(a)
        h=F+2.636+.063*sin(a)
        tube((u+side*.18,p,h),(u+side*.188,p,h),.042,'B97469',8)


def drawstring(x,y,j,style):
    """Soft souvenir pouches on a crossbar, visible from both directions."""
    base=F+1.829+.033*((j+style)%3)
    tone=(('894E46','495963','B79970','9D6764','6B786B'),
          ('747B5D','9F8160','536C5F','AD8675'),
          ('52626F','AD675C','9C7962','475552','C7A578'),
          ('A48568','555D42','77734B'))[style][j]
    height=F+2.184-base
    # Broad stitched foot, full sides and a gathered, rolled collar.
    profile=((.116,.059,0),(.192,.096,.078),(.165,.081,height*.68),
             (.089,.047,height-.018),(.119,.061,height))
    def point(a,row):
        w,d,h=profile[row]
        return x+w*cos(a*pi/4),y+d*sin(a*pi/4),base+h
    for k in range(8):
        for row in range(4):
            # Lighter woven bases alternate with contrast-colour drawcord cuffs.
            mat=tone
            if row==3 or (row==0 and (j+style)%2):
                mat='D5C4A3'
            elif row==1 and style in (0,3) and j%2==1:
                mat='BBB098' if k%2 else '967B5D'
            quad(point(k,row),point(k+1,row),point(k+1,row+1),point(k,row+1),mat)
    kit.cur.add([point(k,4) for k in range(8)],[tuple(range(8))],tone)
    kit.cur.add([point(k,0) for k in range(8)],[tuple(reversed(range(8)))],tone)
    for side in (-1,1):
        tube((x+.056*side,y,F+2.173),(x,y,F+2.309),.009,'BC9668',5)


def kiosk_base(x,y):
    # Three lobes of inlaid carpet below the original four kiosk footprints.
    for i,(dx,dy,r) in enumerate(((-1.63,.43,1.17),(1.36,.21,1.48),(-.34,-.55,1.32))):
        disc(x+dx,y+dy,F+.002+i*.0025,r,.005,'DDD4C5',32)
    casework(x,y,F+.012)
    tube((x-1.356,y,F+2.312),(x+1.356,y,F+2.312),.021,BRASS,8)
    for s in (-1,1):
        u=x+1.648*s
        disc(u,y,F+.005,.513,1.055,'wall:E5DAD0',28)
        disc(u,y,F+1.017,.518,.032,BRASS,28)
        slab(u+s*.091,y,F+1.045,.871,1.041,.061,.116,'E6DAC9',3)
        niche(u,y,s)


def kiosk(x,style):
    y=89.79
    key='tea' if style else 'gift'
    hardware(x,y,F+.012)
    for side in (-1,1):
        u=x+1.648*side
        for dz in (.087,.999):
            disc(u,y,F+dz,.524,.018,BRASS,28)
        for j in range(13):
            a=side*(j-6)*pi/16
            p=u+side*.515*cos(a)
            q=y+.515*sin(a)
            box((p,q,F+.548),(.022,.024,.867),'D6C6B5',a)
        for row,first in enumerate((0,2,4,1)):
            z=F+1.164+row*.368
            # The labels follow the outward face. Stacked sleeves alternate
            # with cartons and small gold-capped tins on the deeper shelves.
            for dx in (-.193,.193):
                idx=(first+(dx>0)+(side<0)+style)%6
                art(u+side*.4295,y+dx,z-.018,.074,.027,'shop_tags',
                    6*tuple(SHOPS).index(key)+idx,6,6,(side,0))
            for j in range(4):
                v=y+(j-1.5)*.193
                i=(first+j//2+(side<0)+style)%6
                color=SHOPS[key][i%4]
                p=u+side*.291
                if row==1 and j<2:
                    flat_stack(p,v,z,key,i,side,3,.189,.153,end=True)
                    continue
                if row==2:
                    disc(p,v,z,.071,.185,color,10)
                    disc(p,v,z+.185,.074,.022,BRASS,10)
                    edge=p+side*.072
                    w=.093
                    h=.185
                else:
                    h=(.157,.193,.217)[(j//2+row)%3]
                    box((p,v,z+h*.5),(.151,.155,h),color)
                    box((p,v,z+h-.009),(.159,.163,.021),'E3C699')
                    edge=p+side*.077
                    w=.128
                label_face((edge,v-side*w*.5),(edge,v+side*w*.5),z+h*.455,h*.78,i,key)
        # Both rows are supported by the 256 mm centre shelf.
        for j in range(10):
            packet(x+(j-4.5)*.246,y+.064*side,F+1.410,side,key,j//2+style,
                   .233+.055*((j//2)%3),.201)
        for j in range(2):
            cartons(x,y,F+.628+j*.245,side,key,j+1,spacing=.59)
        for j in range(8):
            product(x+(j-3.5)*.298,y+side*.336,F+1.118,key,j+1+style,side)


def clouds(x,y):
    # A finer set of cool diffusers under the central pearl clusters.
    for j,(u,v,h,r) in enumerate((
        (-2.84,.08,4.07,.51),(-2.63,-.64,4.24,.55),(-2.34,1.35,3.81,.31),
        (-1.45,-1.42,3.98,.46),(-.57,-1.12,3.54,.39),(.28,-.38,3.43,.385),
        (.85,1.36,3.85,.49),(1.91,-1.23,3.78,.41),(2.69,-.63,4.13,.59),
        (2.82,.41,4.08,.53))):
        globe(x+u,y+v,F+h,r,('light:A79D8E','light:9CA9B7','light:B5B1A0')[j%3],.98,1.01,12)


def instances(name,centres,draw,far):
    name='retail.'+name
    x=centres[0]
    batch(name,far)
    draw(x)
    for u in centres[1:]:
        duplicate(name,(u-x,0,0),far)


OUTER_CLOUD_Y=91.10  # Keep both rows of pearls out of the fascia sightlines.


def promenade(shops,kiosks):
    from airside import place
    from kit import block
    place('slats',[((i-9.5)*B,90,0) for i in range(20)],
          lambda x,y,z:ceiling(x,y),125)
    # Finish the returns of the four transverse passages. The C-channel
    # receives a non-luminous panel as on the existing gallery display.
    batch('air_gallery',112)
    for x in (-86.4,-72.,-14.4,14.4,72.,86.4):
        s=1 if x in (-86.4,-14.4,72.) else -1
        box((x+s*.041,82.43,F+2.34),(.09,4.86,4.68),'wall:C8B9AA',caps=(False,False))
        if abs(x)==14.4:
            box((x+s*.109,82.45,F+1.92),(.052,1.807,3.157),'metal:8C8072')
            box((x+s*.141,82.45,F+1.92),(.018,1.773,3.135),'4C4842')
            sign((x+s*.154,82.45,F+1.92),1.754,3.112,(s,0),'air_gallery_'+('bay' if x<0 else 'roof'))
        block(x-.16,80,x+.16,84.88,F)
    for x,_,__ in shops:
        block(x-7.2,80,x-2.07,84.94,F)
        block(x+2.07,80,x+7.2,84.94,F)
        block(x-2.07,80,x+2.07,82.89,F)
    for s,lo,hi in ((1,14.4,72.),(1,86.4,144.),(-1,14.4,72.),(-1,86.4,144.)):
        m=(lo+hi)*.5*s
        # This spine is hidden behind the back-to-back tenant rows.
        box((m,80.09,F+2.33),(hi-lo-.04,.134,4.66),'846F60')
    def row(name,points,draw,far):
        place(name,[(x,y,0) for x,y in points],lambda x,y,z:draw(x,y),far)
    for kind,locations in enumerate(((-119,-88,-28,-5,40.2,76.8,132),(-57,18.8,108))):
        row('garden_'+str(kind),[(x,96.1) for x in locations],lambda x,y:garden(x,y,bool(kind)),106)
        for x in locations:
            block(x-2.29,93.81,x+2.29,98.39,F)
    row('kiosk',[(x,89.79) for x in kiosks],kiosk_base,79)
    row('cloud',[(x,89.79) for x in kiosks]+[(x,OUTER_CLOUD_Y) for x in (83.8,-91.4)],pearls,75)
    row('halo',[(x,87.23) for x in (-108,-61,-17,26,54,119)],halo,52)
    for x in kiosks:
        block(x-2.19,89.19,x+2.19,90.39,F)
    for x,_,__ in shops:
        block(x+2.53,85.32,x+5.35,86.53,F)
    for x,key,i in shops:
        shopfront(x,key,i)


def build():
    import plaza
    if [i for i,t in enumerate(TENANTS) if t is None]!=[4,9,10,15]:
        raise ValueError('Keep all three cross-aisles clear')
    shops=[((i-9.5)*B,*shop) for i,shop in enumerate(TENANTS) if shop]
    if len(shops)!=len(PROMENADE) or {key for _,key,_ in shops}!=set(FINISH):
        raise ValueError('Each occupied bay must have one distinct storefront')
    kiosks=[-31.4,-8.64,20.24,34.9]
    promenade(shops,kiosks)
    plaza.build()
    instances('tracks',[x for x,_,_ in shops],fixtures,68)
    main_fascias(shops)
    printed_panels(kiosks)
    instances('kiosk',kiosks[::2],lambda x:kiosk(x,0),24)
    instances('kiosk.tea',kiosks[1::2],lambda x:kiosk(x,1),24)
    for i,(y,xs) in enumerate(((89.79,kiosks),(OUTER_CLOUD_Y,[83.8,-91.4]))):
        instances('clouds'+str(i),xs,lambda x:clouds(x,y),55)
