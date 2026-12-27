"""T1 international departures, public passenger spaces on 2F.

The operator's completion review (16 October 2026), slides 19–24 and 34:
https://kar.or.jp/review/seminar/関西国際空港t1-リノベーション完成報告/
The 2023 operator release includes the winding shop path and the diagonal roof:
https://prtimes.jp/main/html/rd/p/000000224.000045236.html
Photos and plan, including the terrazzo edge, curved soffit and cylindrical LEDs:
https://travel.watch.impress.co.jp/docs/news/1551897.html
https://chihonne.com/kix-duty-free-review/
The apron gates 18–24 and 14.4 m structural grid set the scale. The shop is
72 by 35 m gross. The curves, tenant boundaries and fittings are estimates.
Positive X is south, toward gate 21. Positive Y points toward the apron.
"""
from math import pi, cos, sin, hypot, atan2, sqrt
import kit
from kit import batch, box, tube, beam, quad, tri, block, walk, duplicate, sign
from airside import F, B, disc
from retail import slab, turned, annulus, art

BRASS='metal:B79565'
NICKEL='metal:948E84'
COVE='light:FFF3D1'
MILK='wall:F5F2EB'
INK='23212A'
SHADE='51413B'
BIRCH='wall:DDB077'
WHITE='EBE8DE'
OPAL='light:DFDDCD'
EDGE=-59.4
END=12.6
FAR=54.
HALL=68.2
ENTRY=38.8
# Positions at adult walking height are provided to the app in world metres.
# Move through the S bend, see the near column, then take the south shoulder.
PATH=((EDGE,ENTRY),(-53.,ENTRY),(-47.,41.28),(-41.,41.16),
      (-37.,38.),(-33.,33.),(-28.,30.5),(-20.,29.6),(-11.,29.6),
      (-5.5,31.2),(-1.4,35.6),(0.,41.5),(0.,49.),(0.,FAR))
PLAZA=((0.,FAR),(4.5,58.2),(4.5,63.5),(4.5,73.2),(4.5,78.5),(7.2,82.6),(7.2,87.81))
# The high sign surfaces, floor and deck never occupy overlapping planes.


def rect(x,y,z,w,d,h,m,a=0.,*,base=True,top=True):
    box((x,y,F+z+.5*h),(w,d,h),m,a,caps=(base,top))


def panel(x,y,h,w,d,n,key):
    sign((x,y,F+h),w,d,n,'shop_'+key)


def point(x,y,u,v,n):
    a,b=n
    return x-b*u+a*v,y+a*u+b*v


def front(x,y,z,w,d,h,n,m):
    rect(x,y,z,w,d,h,m,atan2(n[0],-n[1]))


def repeat(name,centres,draw,far):
    x,y=centres[0]
    batch('retail.'+name,far)
    draw(x,y)
    for u,v in centres[1:]:
        duplicate('retail.'+name,(u-x,v-y,0),far)


def lamp(x,y,h,r=.072):
    # A downward-facing iris for the baked light extractor.
    pts=[(x+r*cos(a*pi/5),y+r*sin(a*pi/5),F+h) for a in range(10)]
    kit.cur.add(pts,[tuple(reversed(range(10)))],'light:FFF8E3')


def flat(points,z,m,top=True):
    area=sum(x*v-y*u for (x,y),(u,v) in zip(points,points[1:]+points[:1]))
    order=tuple(range(len(points)))
    if (area<0)==top:order=order[::-1]
    kit.cur.add([(x,y,F+z) for x,y in points],[order],m)


def banner(x,y,z,key,n,w=3.94,h=.82,ceiling=4.68,back=None):
    a,b=n
    kit.lightbox((x,y,F+z),w,h,n,'shop_way_'+key,'shop_way_'+back if back else None,.119,.014)
    for t in (-.393*w,.393*w):
        u,v=x-b*t,y+a*t
        tube((u,v,F+z+.49*h),(u,v,F+ceiling),.017,NICKEL,8)
        disc(u,v,F+ceiling-.046,.055,.046,NICKEL,12)


def curve(path,interval=8):
    points=[]
    a,b=path[:2]
    c,d=path[-2:]
    padding=[(2*a[0]-b[0],2*a[1]-b[1]),*path,(2*d[0]-c[0],2*d[1]-c[1])]
    for j in range(len(path)-1):
        for k in range(interval):
            t=k/interval
            p=[]
            for a,b,c,d in zip(*padding[j:j+4]):
                p.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t*t*t))
            points.append(tuple(p))
    points.append(path[-1])
    out=[]
    for j,(x,y) in enumerate(points):
        ax,ay=points[max(0,j-1)]
        bx,by=points[min(len(points)-1,j+1)]
        dx,dy=(bx-ax,by-ay)
        if j==0:dy=0.
        if j==len(points)-1:dx=0.
        d=hypot(dx,dy)
        out.append((x,y,-dy/d,dx/d))
    return out


def edge(spine,offset):
    return [(x+a*offset,y+b*offset) for x,y,a,b in spine]


def stripe(a,b,za,zb,m,up=True):
    for (x,y),(u,v),(i,j),(k,l) in zip(a,a[1:],b,b[1:]):
        p=((x,y,F+za),(u,v,F+za),(k,l,F+zb),(i,j,F+zb))
        quad(*(p if up else p[::-1]),m)


def chips(spine,sign):
    # Inlaid, not overlaid. Cut an irregular pale or gold stone from
    # each quad along the outer band, shared edges in the same floor.
    materials=('floor:F1EAD5','floor:90867B','floor:CCB89A','floor:AD8E79',
               'floor:C6C3B1','floor:DED9C2','floor:E9E8E1','floor:C5B49A')
    for row in range(3):
        a=edge(spine,sign*(2.99+row*.19))
        b=edge(spine,sign*(3.18+row*.19))
        for j,(aa,bb,dd,cc) in enumerate(zip(a,a[1:],b,b[1:])):
            u=j*93+sign*37+row*71
            def pos(t,r):
                return tuple((1-r)*((1-t)*l+t*q)+r*((1-t)*s+t*p)
                             for l,q,s,p in zip(aa,bb,dd,cc))
            t=.5+.24*sin(3*u)
            x=pos(t-.062,.18+.12*cos(u))
            y=pos(t+.064+.047*cos(u*19),.28+.235*sin(3*u))
            z=pos(t+.042*cos(5*u),.67+.21*cos(7*u))
            flat([aa,bb,y,x],0,'floor:DCD6C9')
            flat([bb,cc,z,y],0,'floor:DCD6C9')
            flat([cc,dd,z],0,'floor:DCD6C9')
            flat([dd,aa,x,z],0,'floor:DCD6C9')
            flat([x,y,z],0,materials[int(abs(u*.647))%len(materials)])


def shop_deck():
    walk(EDGE,19.,END,FAR,F)
    path=curve(PATH)
    batch('retail.dfs.floor',142)
    stripe(edge(path,-2.99),edge(path,2.99),0.,0.,'floor:DCD6C9')
    for s in (-1,1):
        chips(path,s)
        stripe(edge(path,3.56*s),edge(path,3.59*s),0.,0.,'floor:B19C81',s>0)
    for h,width,inside,outside in ((0.,3.59,None,'floor:EEEAE4'),
                                  (4.71,3.54,'wall:E0BF8E','wall:F0EFED')):
        up=h==0.
        left,right=edge(path,width),edge(path,-width)
        if inside:
            stripe(right,left,h,h,inside,False)
        flat(left+[(EDGE,FAR)],h,outside,up)
        flat(right+[(END,FAR),(END,19.),(EDGE,19.)],h,outside,up)
    # Edge return of the recessed wood ceiling. A slender frosted strip
    # changes shape continuously instead of overlapping lamp segments.
    batch('retail.dfs.cove',98)
    for s in (-1,1):
        last=edge(path,s*3.54)
        z=4.71
        for r,h,m in ((3.55,4.657,BRASS),(3.59,4.634,COVE),
                      (3.68,4.634,COVE),(3.72,4.655,'wall:E6DDC5'),(3.74,4.715,MILK)):
            current=edge(path,s*r)
            stripe(last,current,z,h,m,s<0)
            last,z=current,h
    for x,y in ((-45.6,40.7),(-26.5,30.5),(-7.15,30.9),(0.,45.8)):
        # Thin luminous rings let the veneer between them read in parallax.
        for j,r in enumerate((1.14,1.87,2.44)):
            annulus(x+(.14*j),y-j*.18,F+4.696,r,r+.036,0.,'light:FFF8E4',56)
    batch('retail.spots.dfs',102)
    for i in range(16):
        for j in range(8):
            x,y=EDGE+2.25+4.5*i,21.6+j*4.16
            if min(hypot(x-u,y-v) for u,v,_,__ in path) < 3.9:
                continue
            rect(x,y,4.648,.198,.541,.069,'wall:E7E5DF',top=False)
            for dy in (-.128,.128):
                disc(x,y+dy,F+4.629,.086,.021,'302F2F',10)
                lamp(x,y+dy,4.623,.056)
    for x,y,a,b in path[3:-1:5]:
        for side in (-1,1):
            u,v=x+a*side*2.82,y+b*side*2.82
            disc(u,v,F+4.674,.123,.04,'metal:998464',10)
            lamp(u,v,4.667,.085)
    # Vertical sides for the end walls. Inside faces of the opening lie
    # at 35.2 and 42.4. No horizontal clipping plane across the passage.
    batch('retail.dfs.shell',122)
    for x1,y1,x2,y2 in ((EDGE,19.,EDGE+.22,35.2),(EDGE,42.4,EDGE+.22,FAR),
                        (EDGE+.22,19.,END-.22,19.23),(END-.22,19.,END,FAR),
                        (EDGE+.22,53.76,-4.86,FAR),(4.86,53.76,END-.22,FAR)):
        rect(.5*(x1+x2),.5*(y1+y2),0,x2-x1,y2-y1,4.71,MILK,base=False,top=False)
        block(x1,y1,x2,y2,F)
    rect(EDGE+.11,ENTRY,3.885,.22,7.2,.825,'wall:E9DED0',top=False)
    # The upstream soffit is 4.30 m; fit all lettering in the 415 mm
    # transom above the 3.885 m clear passage. Wraps end before y=44.44.
    # Keep the sill flush with the letter plane. A projecting lower lip
    # occludes the lettering when looking up from the transfer corridor.
    rect(EDGE-.00825,ENTRY,3.902,.0165,3.206,.366,'6D665F',base=False,top=False)
    panel(EDGE-.021,ENTRY,4.086,3.121,.361,(-1,0),'lit_entry')
    rect(EDGE-.0105,ENTRY,3.885,.021,7.173,.009,BRASS)
    rect(EDGE-.0105,ENTRY,3.894,.021,7.163,.008,COVE,base=False)
    rect(EDGE-.0345,ENTRY,4.268,.069,7.144,.018,NICKEL)
    for offset in (-1,1):
        y=ENTRY+offset*3.614
        rect(EDGE+.082,y,0,.206,.024,3.90,BRASS,base=False)
        rect(EDGE+.108,y+offset*.049,.04,.219,.031,3.86,COVE)
        y=ENTRY+offset*4.651
        rect(EDGE+.034,y,.242,.086,1.852,3.125,'metal:CBAC77')
        panel(EDGE-.013,y,1.804,1.77,3.035,(-1,0),'print_entrance_'+('north' if offset<0 else 'south'))
    for x,y,z,key,n in ((-50.1,39.98,3.61,'ahead',(-.946,-.324)),
                        (-34.85,35.1,3.65,'sweep',(-.625,.781)),
                        (-14.66,29.65,3.61,'bend',(-1.,0.)),
                        (0.,47.3,3.58,'exit',(0,-1))):
        banner(x,y,z,key,n,w=3.23,h=.789,ceiling=4.71)


# Merchandising. Counter carcasses survive beyond the range of small stock.
from shops_plan import CASES
PALETTES=(
    ('F0ECE4','DACBB9','ECE8DF','C4D3D8','F1E2CA'),
    ('BE2133','AC0B27','EABEAC','F4DECE','AE0730'),
    ('3D3431','F2E9DB','D3AA74','E4D4B9','332B2C'),
    ('987048','282937','D5B78B','382C2B','D79070'),
    ('F8E5C1','BC6037','EEE0C7','374D77','9CB69C'),
    ('77452B','464E2F','4C2D23','9E6935','392D26'),
    ('D8D3C2','363E41','B9AC8B','27455B','F0EADB'),
)


def label(x,y,z,w,h,index,n):
    art(x,y,F+z,w,h,'shop_lit_cases',index,4,8,n,(.016,.063))


def stock_row(x,y,z,index,n,w,qty,seed):
    """One short shelf, tint and neck calibrated for each product group."""
    profile=CASES[index][3]
    colours=PALETTES[profile]
    for i in range(qty):
        j=i+seed
        u=(i-(qty-1)*.5)*w/qty
        cx,cy=point(x,y,u,.014*(j%3),n)
        colour=colours[(j//2+seed)%len(colours)]
        if profile==5:
            h=.24+.016*(j%4)
            r=.047+.006*(j%3)
            turned(cx,cy,F+z,((r,0),(r,h-.078),(.022,h-.038),(.021,h+.026)),colour,7)
            disc(cx,cy,F+z+h+.026,.022,.028,BRASS if j%3 else INK,7)
            xx,yy=point(cx,cy,0,r,n)
            front(xx,yy,z+.055,r*1.29,.009,.094,n,'F2DEC8' if j%2 else '2D2621')
        elif profile in (4,6) or (i+seed)%4==0:
            h=(.144 if profile!=6 else .173)+.014*(j%4)
            d=min(w/qty*.87,.18 if profile==4 else .127)
            front(cx,cy,z,d,.111,h,n,colour)
            xx,yy=point(cx,cy,0,.058,n)
            front(xx,yy,z+h*.34,d*.68,.01,h*.25,n,'EFE5D7' if j%3 else 'B38452')
        elif profile==0 and j%2:
            disc(cx,cy,F+z,.072,.085,colour,8)
            disc(cx,cy,F+z+.085,.076,.027,'metal:E5D6B7',8)
        else:
            h=.105+.025*(j%5)
            r=.051+.006*((j//2)%3)
            front(cx,cy,z,r*1.94,r*1.37,h,n,colour)
            cap='metal:CAAB70' if j%2 else '252429'
            disc(cx,cy,F+z+h,r*.71,.057,cap,7)


def rack(x,y,n,key,width=4.1):
    """A wall bay: a backlit header, two recessed niches and real shelves."""
    ink=CASES[key][1]
    trim=BRASS if key%3 else NICKEL
    body=('252427' if key%4==1 else 'D7C3A5') if key<20 else '75513C'
    front(x,y,0,width,.71,.64,n,body)
    p=point(x,y,0,-.222,n)
    front(*p,.64,width,.273,1.96,n,body)
    p=point(x,y,0,.024,n)
    front(*p,2.6,width,.815,.524,n,ink)
    label(*point(x,y,0,.436,n),2.862,min(width-.065,3.32),.479,key,n)
    for i in (-1,0,1):
        p=point(x,y,(width/2-.043)*i,.026,n)
        front(*p,.656,.079,.722,1.971,n,trim)
        p=point(x,y,(width/2-.043)*i,.39,n)
        front(*p,.74,.022,.022,1.772,n,OPAL)
    for side in (-1,1):
        a=side*width*.247
        front(*point(x,y,a,-.081,n),.64,width*.5-.142,.017,1.96,n,'light:B8ACA0')
        for j in range(5):
            h=.64+.447*j
            front(*point(x,y,a,.165,n),h,width*.5-.135,.471,.044,n,WHITE)
            front(*point(x,y,a,.398,n),h+.008,width*.5-.179,.014,.017,n,COVE)
            if j==4:continue
            if (key+side+j)%3:
                # Group packages rather than repeating labels over the fascia.
                for i in range(6):
                    u=a+(i-2.5)*.139*width*.5
                    p=point(x,y,u,.168,n)
                    body=PALETTES[CASES[key][3]][(i//2+j+side)%5]
                    front(*p,h+.044,.11*width*.5,.174,.226+.041*((key+i+j)%3),n,body)
                    front(*point(x,y,u,.256,n),h+.164,.068*width*.5,.012,.04,n,'D2BD98')
            else:
                stock_row(*point(x,y,a,.194,n),h+.044,key,n,width*.5-.21,7,key+j+side)
    a,b=n
    r=.5*width
    block(x-abs(a)*.442-abs(b)*r,y-abs(b)*.442-abs(a)*r,
          x+abs(a)*.442+abs(b)*r,y+abs(b)*.442+abs(a)*r,F)


def counter(x,y,key,style):
    """Four-sided pedestal, stepped try-out island or tall end cap."""
    ink=CASES[key][1]
    dark='212125' if key%3 else '766050'
    w=(3.12,2.74,2.45,3.68)[style]
    d=(1.66,1.48,1.78,1.18)[style]
    trim=BRASS if key%3 else 'metal:ABACA6'
    r=.31 if style in (0,2) else .092
    slab(x,y,F,w-.16,d-.15,.105,r,trim,3,base=False)
    slab(x,y,F+.105,w-.054,d-.054,.672,r,ink,3,base=False)
    slab(x,y,F+.777,w,d,.062,r,'E9E2D4',3,base=False)
    for s in (-1,1):
        rect(x,y+s*(d*.5-.021),.694,w-2*r,.022,.024,COVE)
        label(x,y+s*(d*.5-.022),.447,min(w-.72,1.806),.284,key,(0,s))
    if style==3:
        rect(x,y,.839,w-.21,.341,1.28,dark,base=False)
        for side in (-1,1):
            label(x,y+side*.174,1.935,2.23,.306,key,(0,side))
            for j in range(3):
                z=.839+j*.332
                rect(x,y+side*.34625,z,w-.224,.3515,.03,WHITE)
                stock_row(x,y+side*.356,z+.03,key,(0,side),w-.4,12,2*j+key)
    else:
        rect(x,y,.839,w-.492,d*.493,.169,'D4C0A5',base=False)
        if style==0:
            # The tallest bottle rises 342 mm above the upper shelf.
            # Leave a clear strip above each row for the two brand faces.
            h=1.52 if CASES[key][3]==5 else 1.45
            rect(x,y,1.008,w-.813,.19,h+.184-1.008,ink,base=False)
            for s in (-1,1):
                label(x,y+s*.098,h,2.02,.305,key,(0,s))
        elif style==2:
            rect(x,y,1.008,.228,.237,1.029,trim)
            rect(x,y,1.89,2.25,.25,.411,ink)
            for s in (-1,1):
                label(x,y+s*.128,2.094,2.18,.333,key,(0,s))
        for s in (-1,1):
            stock_row(x,y+s*d*.363,.839,key,(0,s),w-2*r-.061,9,key+s)
            stock_row(x,y+s*d*.144,1.008,key,(0,s),w-.721,7,key+s+1)
    block(x-w*.5,y-d*.5,x+w*.5,y+d*.5,F)


def circular(x,y,key):
    ink=CASES[key][1]
    disc(x,y,F,1.06,.109,BRASS,32)
    disc(x,y,F+.109,1.18,.608,ink,40)
    disc(x,y,F+.717,1.19,.023,COVE,40)
    disc(x,y,F+.740,1.227,.084,'EBE6D9',40)
    disc(x,y,F+.824,.741,.208,BRASS,28)
    disc(x,y,F+1.032,.772,.035,WHITE,28)
    disc(x,y,F+1.067,.275,.365,ink,18)
    for j in range(19):
        a=2*pi*j/19
        n=cos(a),sin(a)
        stock_row(x+.942*n[0],y+.942*n[1],.824,key,n,.18,1,j+key)
    for j in range(9):
        a=2*pi*j/9
        n=cos(a),sin(a)
        stock_row(x+.506*n[0],y+.506*n[1],1.067,key,n,.18,1,7+j+key)
    block(x-1.23,y-1.23,x+1.23,y+1.23,F)


def point_of_sale(x,y,n,qty,order=False):
    w=qty*(.79 if order else 1.46)
    d=.92
    front(x,y,0,w-.14,d-.14,.106,n,NICKEL)
    front(x,y,.106,w-.041,d-.064,.83,n,'A37B59' if not order else 'E4D8C4')
    front(x,y,.936,w,d,.072,n,'F0EBE3')
    for j in range(qty):
        p=(j-(qty-1)/2)*w/qty
        def pos(u,v):return point(x,y,u+p,v,n)
        front(*pos(0,.04),1.008,.314,.263,.036,n,INK)
        front(*pos(0,.02),1.043,.069,.094,.26,n,'metal:585762')
        if order:
            front(*pos(0,.122),1.088,.309,.067,.53,n,INK)
            panel(*pos(0,.159),1.352,.273,.475,n,'touch_order'+str(j%3))
            front(*pos(.232,.284),1.008,.108,.157,.071,n,INK)
            front(*pos(.232,.281),1.079,.084,.119,.006,n,'light:91D3C9')
        else:
            front(*pos(0,.073),1.219,.461,.081,.27,n,INK)
            panel(*pos(0,.118),1.354,.434,.239,n,'touch_pay')
            front(*pos(.411,-.07),1.008,.222,.382,.294,n,'323236')
            front(*pos(.411,.12),1.216,.173,.008,.029,n,INK)
            front(*pos(-.32,.198),1.008,.168,.224,.134,n,INK)
            front(*pos(-.32,.312),1.067,.094,.008,.031,n,'light:75B09F')
    a,b=n
    u,v=abs(a)*d*.5+abs(b)*w*.5,abs(b)*d*.5+abs(a)*w*.5
    block(x-u,y-v,x+u,y+v,F)


def lettering(x,y,h,w,d,n,key,bg=MILK):
    front(x,y,h-d*.5,w+.12,.132,d+.095,n,bg)
    panel(*point(x,y,0,.069,n),h,w,d,n,'lit_'+key)


def duty_free():
    """Follow the white cosmetics gallery through liquor to Japan Selection."""
    shop_deck()
    # Left-right differences follow the passenger route. Mirrored fixture
    # families use the corresponding outward normal, never mirrored type.
    for i in range(4):
        batch('retail.dfs.perfume'+str(i),58)
        for j in range(4):
            k=i*4+j
            if k==0:
                # Close the isolated corner between the end bay and west
                # gable. Keep the right jamb on the common 4.286 m pitch.
                rack(-56.635,19.65,(0,1),k,4.27)
                rect(-58.965,19.681,0,.374,.756,3.12,'wall:D7C3A5',base=False)
                rect(-58.976,20.055,.091,.031,.018,2.939,BRASS)
                block(-59.18,19.23,-58.77,20.081,F)
            else:
                rack(-56.55+k*4.286,19.65,(0,1),k)
    batch('retail.dfs.scent',56)
    for j,key in enumerate((16,17,18)):
        rack(-58.735,22.24+j*4.42,(1,0),key)
    batch('retail.dfs.pantry',63)
    for j,key in enumerate((19,24,25,27,26,30,22)):
        rack(11.923,22.3+j*4.407,(-1,0),key)
    batch('retail.dfs.sweets',68)
    for j,key in enumerate((3,1,18,7,10,28,29,20,21,23)):
        rack(-56.84+4.41*j,53.33,(0,-1),key)
    # Freestanding tester islands, candy displays, duty-free collection.
    islands=(
        ((-53.3,24.1,16,1),(-47.8,24.1,6,2),(-42.2,24.1,9,1),(-36.84,24.1,3,0),
         (-30.91,23.92,4,1),(-25.79,23.83,5,2),(-20.64,24.31,7,0)),
        ((-54.,29.24,0,1),(-48.36,29.24,1,0),(-43.77,29.24,14,1),(-38.6,29.24,15,2),
         (-53.88,34.,17,1),(-44.56,34.63,10,0)),
        ((-54.3,47.86,11,1),(-49.7,47.86,12,0),(-43.69,48.76,14,2),
         (-37.04,47.59,28,1),(-32.38,45.36,29,0),(-25.26,45.38,20,3),
         (-20.08,45.38,21,2)),
        ((-27.73,37.19,18,1),(-21.56,36.58,13,2),(-15.94,36.58,12,1),
         (-11.08,37.32,27,0),(-14.86,46.23,23,1),(-9.88,46.23,22,0)),
        ((5.923,24.85,8,2),(-1.57,24.99,10,0),(5.88,29.54,24,1),
         (6.52,34.44,26,0),(6.52,43.28,25,2),(6.52,48.78,30,0)))
    for j,positions in enumerate(islands):
        batch('retail.dfs.counter'+str(j),54)
        for loc in positions:counter(*loc)
    batch('retail.dfs.displays',58)
    for u,v,key in ((-49.22,34.18,1),(-39.92,33.15,7),(-33.63,40.9,17),
                    (-21.71,40.8,28),(-11.47,41.6,24),(6.77,39.15,27)):
        circular(u,v,key)
    batch('retail.dfs.purchase',79)
    point_of_sale(-5.28,44.54,(1,0),4)
    point_of_sale(-5.28,50.28,(1,0),2)
    point_of_sale(-14.69,52.18,(0,-1),4)
    point_of_sale(-23.13,49.45,(0,-1),6,True)
    point_of_sale(-15.41,40.91,(0,-1),4,True)
    # Layered rose-tinted frieze, overhead lighting and lettering set off
    # a pale curved shopfront. Sloping cauls run between each fixing.
    batch('retail.dfs.perimeter',112)
    for x1,x2,y,n in ((-58.96,11.75,19.58,(0,1)),(-58.96,-5.27,53.38,(0,-1))):
        N=round((x2-x1)*1.6)
        def contour(i,h,dy=0):
            x=x1+(x2-x1)*i/N
            return x,y+n[1]*(.486+.28*sin(x*.213)+dy),F+h+.174*sin(x*.35+.66)
        for i in range(N):
            for a,b,c in ((3.29,3.57,'wall:EEE8DD'),(3.57,3.714,'wall:EBDDD2'),
                          (3.714,3.86,'wall:EBCFC9'),(3.86,4.02,'wall:E7BEB4'),
                          (4.02,4.084,'light:FFE6D6'),(4.084,4.62,'wall:F0E6DA')):
                q=[contour(i,a),contour(i+1,a),contour(i+1,b),contour(i,b)]
                if n[1]>0:q.reverse()
                quad(*q,c)
    for x,y,h,w,n,key in ((-42.5,20.492,3.593,7.24,(0,1),'perfume'),
                          (-5.68,44.25,3.441,4.04,(1,0),'cashier'),
                          (-13.66,52.64,3.491,6.22,(0,-1),'pickup'),
                          (-22.93,52.56,3.614,5.61,(0,-1),'sweets'),
                          (11.25,39.64,3.47,4.12,(-1,0),'liquor'),
                          (-33.08,52.48,3.552,3.71,(0,-1),'tobacco')):
        lettering(x,y,h,w,.631,n,key,'wall:C6AC90')
        for s in (-1,1):
            u,v=point(x,y,.43*s*w,0,n)
            tube((u,v,F+h+.336),(u,v,F+4.72),.014,NICKEL,8)


def carpet():
    # Partition the floor, including the carpet edge. No second overlapping
    # floor under it, or film over the deck at glancing incidence.
    rectangle=[(-14.4,FAR),(14.4,FAR),(14.4,80),(-14.4,80)]
    edge=[]
    for (x,y),(u,v) in zip(rectangle,rectangle[1:]+rectangle[:1]):
        for i in range(22):
            edge.append((x+(u-x)*i/22,y+(v-y)*i/22))
    def arc(r):
        return [(x*r/hypot(x,y-HALL),HALL+(y-HALL)*r/hypot(x,y-HALL)) for x,y in edge]
    def inset(a,b,m):
        stripe(a+a[:1],b+b[:1],0,0,m,False)
    batch('retail.floor.carpet',171)
    flat(arc(4.05),0,'floor:555658')
    outer=arc(4.05)
    for r,colour in ((5.24,'646363'),(5.76,'646B5F'),(7.38,'717E61'),
                     (9.84,'889879'),(11.18,'86A076')):
        inner,outer=outer,arc(r)
        inset(inner,outer,'floor:'+colour)
    batch('retail.plaza.inlay',171)
    inset(outer,arc(11.214),'metal:927858')
    batch('retail.floor.veneer',171)
    inset(arc(11.214),edge,'floor:E6CFAE')


def media_column(x,y,key,angle):
    # A curved panel, brushed metal kick and a narrow dark service spine.
    # The luminous image wraps 4.10 m vertically (completion review p.23).
    r=1.258
    n=48
    for h,d,t,mat in ((0,.078,1.27,INK),(.078,.408,1.267,'metal:AEA398'),
                         (.486,.062,1.274,'metal:393435'),(4.648,.084,1.268,'metal:3D383A'),
                         (4.732,.065,1.251,INK)):
        disc(x,y,F+h,t,d,mat,n)
    def point_at(j,h):
        a=angle+j*2*pi/n
        return x+r*cos(a),y+r*sin(a),F+h
    for j in range(n):
        kit.cur.uv[len(kit.cur.f)]=[(j/n,0),((j+1)/n,0),((j+1)/n,1),(j/n,1)]
        quad(point_at(j,.548),point_at(j+1,.548),point_at(j+1,4.648),
             point_at(j,4.648),'sign:shop_media_'+key)
        if not j%4:
            a=angle+2*pi*j/n
            rect(x+r*cos(a),y+r*sin(a),.086,.026,.014,.388,SHADE,a)
    # Slightly wider at the front, as in the 2023 and 2026 photos.
    a,b=cos(angle),sin(angle)
    # Attach the service cover to the kick and crown, leaving the entire
    # cylindrical display in its own plane. Its front stays at r=1.411.
    rect(x+1.385*a,y+1.385*b,0,.052,.812 if key=='sumi' else .364,
         4.766,'wall:3A3031',angle,base=False)
    for h in (.162,4.659):
        rect(x+1.302*a,y+1.302*b,h,.122,.244,.062,NICKEL,angle)
    rect(x+1.4195*a,y+1.4195*b,.918,.017,.086,.148,NICKEL,angle)
    e=1.431
    block(x-(e if a<-.5 else 1.28),y-(e if b<-.5 else 1.28),
          x+(e if a>.5 else 1.28),y+(e if b>.5 else 1.28),F)


def pavilion():
    batch('retail.plaza.lanterns',125)
    for x,y,key,a in ((0,-9.1,'sumi',-pi*.5),(-9.1,0,'ume',pi),
                      (9.1,0,'maple',0.),(0,9.1,'bamboo',pi*.5)):
        media_column(x,HALL+y,key,a)
    batch('retail.plaza.eaves',128)
    # Curved grain edge of a diamond-plan copper soffit. The middle bay
    # leaves a true opening over the stair. Folded boards have no doubled
    # end caps along their 82 shared edges.
    from lounge_access import LIP, HEAD
    R=11.56
    xx=[(-42+i)*R/42 for i in range(85)]
    xx[34],xx[50]=-2.13,2.13
    for i,(a,b) in enumerate(zip(xx,xx[1:])):
        def section(x,h):
            dy=R-abs(x)
            return (x,HALL-dy,F+h),(x,HALL+dy,F+h)
        m=(a+b)*.5
        for c,d,h,k,colour in ((a,m,4.827,4.734,'wall:B68157'),
                               (m,b,4.734,4.827,'wall:9D623C')):
            l,r=section(c,h)
            u,v=section(d,k)
            if -2.13<m<2.13:
                quad(l,(c,LIP,F+h),(d,LIP,F+k),u,colour)
                quad((c,HEAD,F+h),r,v,(d,HEAD,F+k),colour)
            elif c==-R:
                tri(l,v,u,colour)
            elif d==R:
                tri(l,r,u,colour)
            else:
                quad(l,r,v,u,colour)
    def square(r,h):
        return [(r*cos(i*pi*.5),HALL+r*sin(i*pi*.5),F+h) for i in range(4)]
    ring=square(R,4.735)
    for r,h,mat in ((R+.002,4.828,'wall:BF8754'),(R+.076,4.856,BRASS),
                    (R+.115,4.92,INK),(R+.151,5.04,BRASS),
                    (R+.186,5.10,COVE),(R+.102,5.285,'wall:E9DDBF'),
                    (R-.36,5.483,'light:F3D7AC'),(R-.54,5.678,'wall:F3E7C8')):
        nxt=square(r,h)
        for j in range(4):
            quad(ring[j],ring[(j+1)%4],nxt[(j+1)%4],nxt[j],mat)
        ring=nxt
    for x in (-2.13,2.13):
        rect(x,(LIP+HEAD)*.5,4.73,.086,HEAD-LIP,1.12,'wall:33313A')
    for y in (LIP,HEAD):
        rect(0,y,4.73,4.174,.074,1.12,'wall:393239')
    batch('retail.spots.plaza',112)
    for i in range(4):
        a=i*.5*pi
        for j in range(7):
            x,y=9.87*(1-(j+.5)/7),9.87*(j+.5)/7
            u,v=cos(a)*x-sin(a)*y,HALL+cos(a)*y+sin(a)*x
            if abs(u)<2.3 and v>HALL:continue
            disc(u,v,F+4.698,.091,.135,'metal:57483B',12)
            lamp(u,v,4.693,.065)
    # Freestanding, island-shaped benches with low powersockets, simple
    # linen shades and warm steel foot rails. Keep both flanks clear.
    batch('retail.plaza.benches',56)
    for j,(x,y) in enumerate(((-6.84,62.7),(6.84,62.7),(-6.84,73.7),(6.84,73.7))):
        width=(3.03,2.881,2.95,3.18)[j]
        slab(x,y,F,width-.162,2.11,.233,.84,'metal:433C34',5,base=False)
        slab(x,y,F+.233,width,2.32,.249,.985,('A49984','96816B','958574','ACA18D')[j],5,base=False)
        slab(x,y,F+.482,1.23,1.12,.38,.48,'DFD6C3',5,base=False)
        for side in (-1,1):
            rect(x,y+side*.561,.54,.183,.03,.084,'metal:AD9C7C')
            for dx in (-.039,.039):rect(x+dx,y+side*.58,.565,.038,.014,.027,INK)
        disc(x,y,F+.862,.305,.035,BRASS,18)
        for h0,r0,h1,r1,m in ((.897,.265,1.43,.53,'light:FFF1CC'),(1.43,.53,1.49,.544,BRASS),
                              (1.49,.544,1.514,.51,'light:EBDAB0'),(1.514,.51,1.563,.31,WHITE)):
            annulus(x,y,F+h0,r0,r1,h1-h0,m,20)
        disc(x,y,F+1.552,.309,.019,COVE,20)
        for k in range(12):
            a=k*pi/6
            tube((x+.268*cos(a),y+.268*sin(a),F+.898),
                 (x+.531*cos(a),y+.531*sin(a),F+1.43),.009,'AD835E',5)
        block(x-.5*width,y-1.16,x+.5*width,y+1.16,F)


def lounge_stair():
    """The two moving runs connect through both ceiling layers to 3F."""
    from lounge_access import plaza
    plaza()


def plaza_ceiling():
    # The ceiling and the folded canopy share the landing's full opening.
    from lounge_access import LIP, HEAD
    carpet()
    batch('retail.plaza.deck',174)
    for x1,y1,x2,y2 in ((-14.4,FAR,-2.09,80),(2.09,FAR,14.4,80),(-2.09,FAR,2.09,LIP),
                         (-2.09,HEAD,2.09,80)):
        flat([(x1,y1),(x2,y1),(x2,y2),(x1,y2)],5.65,'wall:E9CFAB',False)
    # Transition to the shallower gate ceiling beyond the PLAZA.
    rect(0,79.963,4.7,28.8,.071,.958,'wall:CC9E69')
    rect(0,54.067,4.711,28.8,.133,.956,'wall:D8BC97')
    for a,b in ((-14.4,-4.86),(4.86,14.4)):
        rect((a+b)*.5,54.071,0,b-a,.141,4.711,'wall:D8C6B4',base=False)
        block(a,54,b,54.15,F)
    for s in (-1,1):
        for i in range(5):
            x=s*(13.42-1.74*i)
            for y in (56.05,77.32):
                if abs(x)+abs(y-HALL)<12.18:continue
                rect(x,y,5.599,.109,4.02,.073,'332B2A')
                for j in range(3):
                    disc(x,y+(j-1)*1.57,F+5.575,.046,.034,COVE,8)
    batch('retail.plaza.gates',113)
    # Separate hanging clock and signs, sighted from the duty-free exit.
    kit.lightbox((-1.225,56.47,F+3.916),3.86,.92,(0,-1),'air_cross_out','air_cross_in',.12)
    kit.lightbox((1.202,56.47,F+3.918),.896,.91,(0,-1),'air_clock','air_clock',.177,.018)
    kit.lightbox((2.382,56.47,F+3.918),1.343,.919,(0,-1),'air_route_services','air_card_lounge',.064,.009)
    for u in (-2.92,-1.25,.44,.938,1.48,1.938,2.811):
        tube((u,56.47,F+4.355),(u,56.47,F+5.67),.014,NICKEL,8)
    for s in (-1,1):
        banner(s*12.51,65.,3.97,'south' if s>0 else 'north',(-s,0),4.14,.912,5.67,'plaza')
    pavilion()
    lounge_stair()


# 4 MOOD. The April 2026 photographs are the reference for the two
# seating areas and the different shopfronts on either side of each aisle.
# https://www.kansai-airport.or.jp/t1renovation/Intl_area.html
from airside import globe
from shops_plan import WALL, WALL_EDGES, ISLANDS, INNER_EDGES


def arcade_deck(s):
    walk(14.4*s if s>0 else -144,FAR,144 if s>0 else -14.4,80,F)
    c=s*82.67
    d=74.56
    def tile(a,b,p,q,z,m,up=True):
        flat([(s*a,p),(s*b,p),(s*b,q),(s*a,q)],z,m,up)
    # Replace a rectangle by a ring of tapered panels surrounding the
    # carpet. These faces share edges exactly, even at grazing angles.
    for z,wood,inside in ((0.,'floor:E6CFAE','floor:A2B98F' if s>0 else 'floor:EFF1DF'),
                          (5.65,'wall:E5C5A3','wall:F6F2DD')):
        batch(('retail.arcade.soffit' if z else 'retail.floor.veneer')+str(s),184)
        for a,b,p,q in ((14.4,78.98,FAR,80),(86.36,144,FAR,80),
                        (78.98,86.36,FAR,d-5.34),(78.98,86.36,d+5.34,80)):
            tile(a,b,p,q,z,wood,z==0)
        hoop=[]
        outline=[]
        for i in range(64):
            t=(i+8)*pi/32
            a,b=cos(t),sin(t)
            m=max(abs(a),abs(b))
            if z==0 and s<0:
                r=.94+.034*sin(t*5)+.022*cos(t*8)
            else:r=.951
            hoop.append((c+s*3.69*r*a,d+5.34*r*b))
            outline.append((c+s*3.69*a/m,d+5.34*b/m))
        for i in range(len(hoop)):
            flat([hoop[i-1],hoop[i],outline[i],outline[i-1]],z,wood,z==0)
            if z:
                def p(j,k):
                    u,v=hoop[j]
                    return c+(u-c)*k,d+(v-d)*k,F+5.629
                quad(p(i-1,.985),p(i-1,1.),p(i,1.),p(i,.985),COVE)
        if not z:batch('retail.floor.carpet'+str(s),174)
        flat(hoop,z,inside,z==0)
    batch('retail.arcade.deck'+str(s),175)
    for x in (33.4,63.4,74.65,103.5,134.91):
        rect(s*x,67.,5.631,.017,26,.029,'wall:91775A',top=False)
    # Browse open behind the display cases, without entering a dead end
    # in the modelled wall of the adjacent tenant.
    # The gallery soffit meets this return at y=80. Its 360 mm
    # section covers the edge of the wall only between F+4.70 and F+5.06.
    # Retain the wall's full plan and finish its two exposed end strips.
    lo,hi=sorted((s*143.73,s*144.))
    wall='wall:B9AC9A'
    for x,y,v in ((lo,80.,54.),(hi,54.,80.)):
        quad((x,y,F),(x,v,F),(x,v,F+5.65),(x,y,F+5.65),wall)
    quad((lo,54.,F),(hi,54.,F),(hi,54.,F+5.65),(lo,54.,F+5.65),wall)
    for z,z1 in ((F,F+4.70),(F+5.06,F+5.65)):
        quad((hi,80.,z),(lo,80.,z),(lo,80.,z1),(hi,80.,z1),wall)
    block(143.72 if s>0 else -144,54,144 if s>0 else -143.72,80,F)
    rect(79.2*s,79.951,4.683,129.599,.094,.99,'wall:CDA276')
    rect(79.2*s,59.25,5.276,129.581,.198,.391,'wall:DFCEB8')
    rect(79.2*s,59.292,5.257,129.578,.19,.022,COVE)
    # Paired black lighting tracks. Physical spacing matches phase4_2 and 5.
    batch('retail.spots.arcade'+str(s),116)
    for j in range(32):
        x=s*(16.52+j*4.)
        y=70.88 if not (72<abs(x)<86.4) else (69.32 if abs(x)>78.5 else 79.91)
        rect(x,(y+59.42)*.5,5.562,.127,y-59.42,.091,'312E2A',top=False)
        for k in range(4 if y<75. else 7):
            u=60.23+k*2.911
            if u>y-.19:continue
            for v in (u,u+.233):
                disc(x,v,F+5.544,.064,.023,NICKEL,8)
                lamp(x,v,5.539,.053)
        if j%3==0:
            rect(x+s*.55,68.248,5.599,.54,.28,.058,NICKEL)
            for k in range(6):
                rect(x+s*.55,68.139+k*.042,5.587,.498,.02,.012,INK)
    # Continuous sidelight at the apron-side passage, kept below the door
    # head. Curved LED exits are in the existing corridor beyond y=80.
    for i,u in enumerate((72.,86.4)):
        x=s*(u+(-1,1)[i]*.039)
        rect(x,75.421,0,.106,9.159,5.636,'wall:DCCBB0',base=False)
        a=x+s*(1,-1)[i]*.059
        for z in (.081,4.017):
            rect(a,75.459,z,.014,8.942,.087,NICKEL)
        block(x-.064,70.84,x+.064,80,F)
    for i,u in enumerate((72.014,86.386)):
        # Keep the adjacent gallery signs in their original batch.
        batch('retail.arcade.corner'+str(2*(s>0)+i),81)
        end_display(s*u,s*(1-2*i),2*(s>0)+i)
    batch('retail.spots.arcade.showcases'+str(s),115)
    # Narrow drop-light slots illuminate the storefronts, including the
    # back sections beyond the wall. One fixture per display position.
    for j in range(30):
        x=s*(16.456+j*4.29)
        for y,h in ((57.731,3.277),(72.286,3.007),(76.491,3.099)):
            if y>69 and 71.2<abs(x)<86.9:continue
            disc(x,y,F+h,.097,.084,NICKEL,11)
            tube((x,y,F+h+.083),(x,y,F+5.646),.016,SHADE,7)
            lamp(x,y,h-.006,.089)
    # Projects on the same side as the route shown in the official
    # passenger-view photos; the reverse side points back to the PLAZA.
    banner(74.56*s,65.126,4.04,'cross_s' if s>0 else 'cross_n',(-s,0),
           4.085,1.04,5.657,'cross_gate_s' if s>0 else 'cross_gate_n')
    for i,t in enumerate((48.65,103.64)):
        banner(s*t,65.35,4.23,'wing_s' if s>0 else 'wing_n',(-s,0),
               3.253,.713,5.662,'center_s' if s>0 else 'center_n')


def end_display(x,normal,index):
    """The short sides facing the two sitting areas. Recessed warm food
    cabinets on the central islands, lighter modular retail beyond the cut.
    Products and display choices are inferred from the tenant categories.
    """
    n=(normal,0)
    def at(u,v):
        return point(x,75.441,u,v,n)
    def part(u,v,h,w,d,t,mat):
        front(*at(u,v),h,w,d,t,n,mat)
    from retail import label_face
    coffee,fun,kitchen,care=(index==j for j in range(4))
    trim=('9F7149','659ABF','715139','8CA152')[index]
    base=('584539','F1E9D8','333439','DFDDD2')[index]
    ink=('B78F67','ACC4CA','9B775C','EBE9D5')[index]
    positions=((-2.13,2.01),(-2.71,-.42,2.32),(-2.425,.78,2.61),(-2.29,.08,2.51))[index]
    widths=((3.41,3.119),(1.982,2.279,2.91),(2.97,2.08,1.38),(2.073,2.415,2.038))[index]
    # Corners and the free shadow lines do not cover the side stripe.
    part(0.,.038,.189,8.784,.099,3.79,'wall:'+base)
    part(.016,.115,3.791,8.744,.077,.087,trim)
    if kitchen or coffee:
        for i in range(55 if kitchen else 31):
            t=8.59*((i+.5)/(55 if kitchen else 31)-.5)
            part(t,.106,.204,.045,.067,3.465,ink)
    if fun:
        for j in range(17):
            part((j-8)*.504,.106,3.027+.096*sin(j),.476,.073,.431,
                 ('91BED4','DCE5E4','E7B7CC','CDC6DB')[j%4])
    for j,u in enumerate(positions):
        w=widths[j]
        # Edge trims get their own wall reveal, behind the products.
        part(u,.168,.327,w,.119,2.796,'wall:'+ink)
        part(u,.239,.543,w-.167,.044,2.416,'wall:'+('EAE3D5' if fun or care else '48352E'))
        part(u,.295,.301,w+.025,.408,.426,trim)
        part(u,.36,.727,w+.051,.334,.041,WHITE)
        part(u,.316,2.912,w+.043,.351,.162,trim)
        part(u,.342,2.889,w-.061,.261,.026,'light:FFE9C2')
        for a in (-1,1):
            part(u+a*(w*.5-.042),.342,.765,.074,.272,2.157,BRASS if coffee else WHITE)
        if kitchen:
            for i in range(1+int(w/.122)):
                # Parallel split noren and a restrained brass leading edge.
                m=1+int(w/.122)
                v=u+(w-.245)*((i+.5)/m-.5)
                h=2.35+.046*cos(i*.52+j)
                part(v,.409,h,(w-.245)/m-.004,.016,2.898-h,'572D37' if j!=1 else '3C4959')
                part(v,.424,h+.088,(w-.245)/m-.009,.017,.021,'D5B57C')
        for t in range(3 if kitchen else 5):
            v=1.141+t*(.549 if kitchen else .353)
            part(u,.377,v,w-.151,.285,.043,'metal:B9AAA2')
            part(u,.516,v+.006,w-.246,.018,.017,COVE if t%2 else WHITE)
        a,b=at(u,.327)
        block(a-.211,b-w*.5-.033,a+.211,b+w*.5+.033,F)
    for i in (-1,1):
        # A low baseboard reaches the blind corners after the last display.
        part(i*4.313,.108,.281,.076,.129,3.484,BRASS)
    a,b=at(0,.119)
    block(a-.123,b-4.405,a+.123,b+4.405,F)
    batch('retail.arcade.return'+str(index),31)
    for j,u in enumerate(positions):
        w=widths[j]
        if kitchen:
            for t,h in enumerate((.768,1.184,1.733)):
                for k in range(int(w/.391)):
                    a,b=at(u+(w-.227)*((k+.5)/int(w/.391)-.5),.397)
                    turned(a,b,F+h,((.067,0),(.071,.028),(.115,.109),(.121,.142)),
                           ('C4AE85','423B31','F3EBD2')[(k+j+t)%3],8,False)
                    disc(a,b,F+h+.135,.117,.007,'865E40' if t==1 else 'DBC18E',8)
            continue
        kind='tea' if coffee else 'gift' if fun else 'parfum'
        for t in range(5):
            h=.768 if not t else 1.184+(t-1)*.353
            m=max(4,int((w-.214)/(.24 if coffee else .184)))
            for k in range(m):
                v=u+(w-.226)*((k+.5)/m-.5)
                z=.162+.031*((k//3+t+j)%4)
                ww=min(z*.764,(w-.226)/m-.01)
                if coffee and t%2:
                    a,b=at(v,.381)
                    turned(a,b,F+h,((.055,0),(.076,.151),(.071,.158)),
                           ('F0D9A8','FAEEE2','F8EADB')[j+t//3],8)
                    continue
                dy=.416+.011*(k%3)
                part(v,dy-.066,h,ww,.127,z,('DED4B7','DDC2A2','B7BBB5')[(t+k+j)%3])
                label_face(at(v-ww*.48,dy),at(v+ww*.48,dy),F+h+z*.5,z*.981,k//3+t+j,kind)


def handbag(x,y,z,k):
    color=('784337','594235','D29D5D','73503C','962F37','392D2F','303441','D4C4A2')[k%8]
    w=.295+.048*(k%3)
    h=.184+.014*(k%4)
    slab(x,y,F+z,w,.139,h,.029,color,2,base=False)
    rect(x,y+.063,z+h*.437,w*.975,.028,h*.504,'6F5548' if k%3 else color)
    rect(x,y+.085,z+h*.424,.033,.014,.04,BRASS)
    for dy in (-.029,.029):
        for i in range(5):
            def p(j):
                a=pi*j/5
                return x+.082*cos(a),y+dy,F+z+h+.103*sin(a)
            tube(p(i),p(i+1),.009,SHADE,5)


def jewel(x,y,z,k,watch=False):
    body='F0E9DC' if k%2 else '343137'
    rect(x,y,z,.21,.168,.04,body,base=False)
    if watch:
        turned(x,y,F+z+.04,((.065,0),(.075,.041),(.059,.068)),body,8)
        rect(x,y+.056,z+.029,.037,.043,.087,SHADE)
        tube((x,y+.064,F+z+.071),(x,y+.091,F+z+.071),.036,BRASS,14)
        tube((x,y+.091,F+z+.071),(x,y+.093,F+z+.071),.029,INK,14)
    else:
        # The lathe uses (radius, height) and shoulders that rest on
        # the plinth. Keep the draped chain just outside the bust.
        turned(x,y,F+z+.04,((.054,0),(.082,.102),(.087,.144),(.045,.193),(.042,.222)),body,10)
        for i in range(7):
            def p(j):
                a=(.13+.74*j/7)*pi
                return x+.091*cos(a),y+.089*sin(a),F+z+.24-.104*sin(a)
            tube(p(i),p(i+1),.0048,BRASS,5)
        disc(x,y+.087,F+z+.115,.012,.023,'metal:E4D4B2',7)


def boutique(a,b,i):
    title,pigment,_,kind=WALL[i]
    w=b-a-.025
    x=(a+b)*.5
    n=(0,1)
    # A deep recess with its own illuminated counter, not an emissive
    # storefront texture. Details are culled inside the display first.
    dark=kind=='bags' and i in (0,1,7,11,14)
    base='463F39' if dark else 'CBB599'
    plinth='BC9463' if dark else 'D8CCB8'
    batch('retail.arcade.wall'+str(i),115)
    rect(x,54.224,0,w,.405,5.627,'wall:'+base,base=False)
    rect(x,59.691,3.616,w,.393,1.668,'wall:'+pigment)
    for z,size,mat in ((3.568,.056,BRASS),(5.273,.024,COVE)):
        rect(x,59.753,z,w-.025,.315,size,mat)
    width=min(w*.721,max(3.43,len(title)*.397))
    art(x,59.894,F+4.324,width,width*.197,'shop_lit_wall',i,3,5,n,(.014,.073))
    for s in (-1,1):
        u=x+s*(w*.5-.151)
        rect(u,56.992,0,.296,5.761,3.624,'wall:'+pigment,base=False)
        rect(u+s*.072,59.886,.049,.047,.05,3.571,BRASS)
        rect(u-s*.062,59.895,.118,.038,.041,3.481,COVE)
    # Cases are backed, fully enclosed and slightly inset from brass edges.
    for side in (-1,1):
        c=x+side*(w*.25+.733)
        span=w*.5-2.151
        # Only the 11 mm pane's two optical interfaces are exposed.
        # Rails and sill own its perimeter, even through transparent glass.
        for y,sgn in ((59.4845,1),(59.4955,-1)):
            u,v=c-sgn*(span/2-.021),c+sgn*(span/2-.021)
            quad((u,y,F+.118),(v,y,F+.118),(v,y,F+3.567),(u,y,F+3.567),'glass:solid:DADBC8')
        rect(c,59.505,.015,span+.015,.067,.103,NICKEL)
        for u in (c-span*.5,c+span*.5):
            rect(u,59.506,.118,.042,.057,3.45,BRASS)
        count=max(1,int(span/1.53))
        for j in range(count):
            u=c+span*((j+.5)/count-.5)
            v=58.027+.27*sin(1.61*j+i)
            h=.587+((j+side+i)%3)*.159
            rect(u,v,0,.755,.647,h,'wall:'+plinth,base=False)
            rect(u,v,h-.042,.813,.689,.069,'metal:AA8958')
            rect(u,v,h+.027,.808,.683,.046,WHITE)
        # Letterbox wells over the window and rear shelves.
        for start in (55.61,58.632):
            rect(c,start,3.38,span,.21,.176,base)
            rect(c,start,3.366,span-.036,.145,.015,OPAL)
        for k in range(4):
            v=.59+k*.517
            rect(c,54.72,v,span,.645,.071,'wall:'+plinth)
            rect(c,55.044,v+.017,span-.054,.011,.022,BRASS)
    for t in (-1,1):
        rect(x+t*1.591,58.36,.07,.018,2.291,3.472,'glass:D8CCB8')
    # A shallow entrance vestibule and a broader counter close the rear.
    rect(x,57.045,0,3.22,.831,1.007,'wall:'+base,base=False)
    rect(x,57.045,1.007,3.268,.886,.082,'metal:B79465')
    for k in range(3):
        rect(x+(k-1)*.984,57.05,1.083,.83,.151,.137,'E4D8CA')
    block(a,54,x-1.54,59.926,F)
    block(x+1.54,54,b,59.926,F)
    block(x-1.54,54,x+1.54,57.496,F)
    batch('retail.arcade.mode'+str(i),27)
    for side in (-1,1):
        c=x+side*(w*.25+.733)
        span=w*.5-2.151
        count=max(1,int(span/1.53))
        for j in range(count):
            u=c+span*((j+.5)/count-.5)
            v=58.027+.27*sin(1.61*j+i)
            h=.66+((j+side+i)%3)*.159
            if kind=='bags':handbag(u,v,h,11*i+2*j+side)
            else:
                for t in (-1,0,1):
                    jewel(u+.233*t,v+.078*sin(j+t),h,3*i+2*j+t,kind=='watch')
        # In the reflected second row the shape and spacing follow the
        # category without replicating the detailed foreground merchandise.
        for k in range(4):
            for j in range(1+int(span/1.4)):
                u=c+span*((j+.5)/(1+int(span/1.4))-.5)
                dy=(j+2*i+k)%4
                rect(u,54.89,.661+k*.517,.22+.034*dy,.201,.12+dy*.042,
                     ('AB7148','343336','E8D2B0','914239')[dy],base=False)


def wood_screens(a,b,index):
    # The green canopy is a continuous ripple. A light oak-backed green
    # strip and the pendant fins have separate lower silhouettes.
    n=round((b-a)/.282)
    def line(i,z=0.):
        x=a+i*(b-a)/n
        y=70.169+.39*sin(.475*x)-.189*sin(x*.512+.55)
        return x,y,F+3.609+.218*cos(x*.301)+z
    greens=('94B23F','657C38','5B8C42','B1C457','88A042','63883D','336345')
    for j in range(n):
        p,q=line(j),line(j+1)
        u=(*q[:2],F+5.589)
        v=(*p[:2],F+5.589)
        c=greens[(j//4+j//7+index)%7]
        quad(p,q,u,v,c)
        x,y,h=line(j+.54)
        d=5.62-h+F
        drop=.17*(2+cos(3.13*j)+.817*sin(j*1.23))
        rect(x,y-.053,h-F+.523-drop,.048,.114,d-.523+drop,greens[(j*11)%7],top=False)
        if j%3==1:
            rect(x+.113,y-.088,h-F+.818-drop,.027,.032,d-.818+drop,'DADF7F',top=False)


def retailers(a,b,i):
    title,colour,_,mode=ISLANDS[i]
    w=b-a-.123
    x=.5*(a+b)
    n=(0,-1)
    greens=mode in ('health','tea')
    timber=mode in ('ramen','bar','tea')
    cuisine=timber and i not in (15,17)
    frontY=71.09+.18*sin(i*2.1)
    shade='CBC2AE' if i in (1,3,9,14) else ('625649' if timber else '998575')
    group='retail.arcade.store'+str(i)
    batch(group,124)
    rect(x,79.843,0,w,.287,5.638,'wall:'+shade,base=False)
    for k in (-1,1):
        rect(x+k*(w*.5-.068),(frontY+79.85)*.5,0,.138,79.85-frontY,5.631,
             'wall:'+shade,base=False)
    z=3.423
    rect(x,frontY,z,w,.468,1.961,'wall:'+colour)
    rect(x,frontY+.129,5.379,w-.018,.489,.278,'wall:'+shade,top=False)
    rect(x,frontY-.03,3.39,w-.218,.198,.038,'light:F8DEBB')
    if greens:wood_screens(a+.047,b-.047,i)
    u=x+min(1.6,w*.094)*sin(i*1.74)
    height=3.987
    t=min(w*.82,max(3.47,.43*len(title)))
    t=min(t,6.04)
    ty=69.18 if greens else frontY-.253
    rect(u,ty+.042,height-.098*t,t+.064,.084,.197*t,'wall:'+colour)
    art(u,ty-.007,F+height,t,t*.186,'shop_lit_islands',i,3,6,n,(.012,.056))
    if greens:
        for s in (-1,1):
            tube((u+s*t*.41,ty+.04,F+height+.066*t),
                 (u+s*t*.41,ty+.04,F+5.667),.017,NICKEL,7)
    if timber:
        # The stepped ceiling over the food counters changes direction
        # twice. It is modelled in depth and shaded by the soffit.
        for j in range(int(w/.38)):
            r=x-w*.5+.181+.38*j
            h=3.107+.16*sin(j*.525+i)
            beam((r,frontY+.316,F+h),(r,frontY+2.84,F+h+.552),.067,.123,'AA7954')
            beam((r,frontY+2.835,F+h+.553),(r,frontY+4.871,F+3.094),.068,.111,'C18D6A')
    # The far counter, alcoves and separate low merchandise islands
    # leave an open vestibule in front of the distinct tenant windows.
    rect(x,77.129,0,w-.321,1.312,1.,'wall:'+shade,base=False)
    rect(x,77.108,.97,w-.306,1.442,.115,BRASS if mode=='fashion' else 'DFD6C1')
    for j in range(4):
        rect(x,79.49,.512+j*.622,w-.422,.622,.054,'wall:ADA088')
        rect(x,79.173,.526+j*.622,w-.448,.016,.024,OPAL)
    start=frontY-.421
    for side in (-1,1):
        span=w*.5-1.517
        v=x+side*(w*.25+.497)
        if cuisine:
            rect(v,start+.414,0,span,.893,.965,'wall:956344',base=False)
            rect(v,start+.411,.965,span+.032,.936,.109,'wall:413735')
            for j in range(max(1,int(span/.228))):
                rect(v-span*.5+.088+j*.228,start-.047,.129,.164,.036,.711,'B6895C')
        else:
            color=('5D9EB9','E9D5C3','C68092','8D76B6')[i%4] if mode=='fun' else shade
            slab(v,start+.512,F,span,.966,.747,.113,color,3,base=False)
            slab(v,start+.512,F+.747,span+.014,.971,.085,.132,'E4DACC',3,base=False)
            for j in range(2):
                rect(v,start+.611,1.211+j*.467,span-.265,.558,.041,'E4DED0')
            for k in (-1,1):
                rect(v+k*(span*.5-.19),start+.86,.811,.061,.056,.857,BRASS)
            if mode=='fashion':
                rect(v,start-.283,.028,span+.123,.017,3.314,'glass:D6D8DC')
                for k in (-1,1):
                    rect(v+k*(span*.5+.07),start-.295,.009,.033,.052,3.381,BRASS)
        o=start-.335 if mode=='fashion' else start-.073
        block(v-.5*span-.121,o,v+.5*span+.121,76.400,F)
    block(a,76.359,b,80.,F)
    for k in (-1,1):
        u=x+k*(w*.5-.064)
        block(u-.106,frontY-.025,u+.106,77.,F)
    batch(group+'.stock',32)
    for j in range(3):
        q=int(w/.591)
        for p in range(q):
            u=x+(p-(q-1)*.5)*(w-.831)/q
            height=.152+.037*((p+3*j)%4)
            if cuisine:
                turned(u,79.34,F+.566+j*.622,((.048,0),(.061,.117),(.029,.156),(.026,.209)),
                       ('EFE9E4','83533C','753D3C')[(i+p)%3],7)
            else:
                rect(u,79.39,.566+j*.622,.281,.204,height,
                     PALETTES[(i+j)%7][(3*p+j//2+i//3)%5],base=False)
    for side in (-1,1):
        span=w*.5-1.517
        v=x+side*(w*.25+.497)
        if cuisine:
            # Tea bowls on lacquer trays with chopsticks.
            q=max(1,int(span/1.061))
            for k in range(q):
                u=v+(k-(q-1)*.5)*span/q
                rect(u,start+.41,1.074,.42,.314,.017,'55312B',base=False)
                turned(u,start+.446,F+1.091,((.046,0),(.049,.019),(.086,.042),(.116,.113)),
                       '392419' if k%3 else 'DDD8C8',9,False)
                disc(u,start+.446,F+1.194,.113,.009,'B77732' if mode=='ramen' else '55964E',9)
                for o in (-.012,.012):
                    rect(u,start+.302+o,1.091,.236,.01,.008,'D7BA8D')
                if k%2:disc(u+.158,start+.42,F+1.091,.036,.086,'E7DABE',8)
        else:
            for j in range(3):
                top=(.832,1.252,1.719)[j]
                q=int((span-.306)/(.522 if mode=='fashion' else .288))
                for k in range(q):
                    u=v+(k-(q-1)*.5)*(span-.402)/q
                    if mode=='fashion':
                        rect(u,start+.501,top,.29,.124,.186,'D3996A' if (k+j)%2 else '695046',base=False)
                        annulus(u,start+.501,F+top+.184,.035,.082,.071,BRASS,8)
                    else:
                        dy=.041*cos(k*.5)
                        h=.147+.031*((k//4+j+i)%3)
                        color=PALETTES[(i+2*j)%7][(k//3+side*2+3*j)%5]
                        rect(u,start+.471+dy,top,.151,.16,h,color,base=False)
                        rect(u,start+.387+dy,top+h*.23,.103,.012,.033,'E4CD9A')


def tea_parasol(x,y):
    # Lacquered Japanese parasol, with slender red ribs and a dark
    # underside. The eave is above the head clearance.
    disc(x,y,F,.549,2.775,'wall:2F2C34',32)
    disc(x,y,F+2.762,.641,.181,NICKEL,32)
    for j in range(32):
        def p(k,r,h):
            a=pi*k/16
            return x+r*cos(a),y+r*sin(a),F+h
        for r,t,lo,hi in ((.112,1.59,4.195,3.616),(1.59,2.873,3.616,3.191)):
            shade='481C21' if j%2 else '9B2F2C'
            quad(p(j,r,lo),p(j+1,r,lo),p(j+1,t,hi),p(j,t,hi),shade)
            beam(p(j,r,lo-.018),p(j,t,hi-.018),.054,.079,'B42A27' if j%4 else INK)
        tube(p(j,.536,2.931),p(j,1.91,3.495),.023,'7E3E39',6)
        tube(p(j,2.87,3.18),p(j+1,2.87,3.18),.029,INK,7)
    disc(x,y,F+2.931,.163,1.435,'5D2121',16)
    tube((x,y,F+4.366),(x,y,F+5.685),.045,NICKEL,8)
    block(x-.596,y-.596,x+.596,y+.596,F)


def fan_seats(x,y,k):
    """Modular bent-front benches below the timber capitals, phase4_4.

    Radial seat seams stop at the foot rail. The sill hides the cut edge of
    each sector. Only the exposed finish is drawn at each material change.
    """
    palette=('8CAED3','B1D6DA','DEE9EA','90C8BF','A4D476','D9E8E9','B8D8CF')
    turned(x,y,F,((1.544,0),(1.556,.039),(1.556,.149),(1.621,.198)),
           '42536B',48)
    turned(x,y,F+.198,((.971,0),(.973,.307),(.956,.364),(.895,.376)),
           'DCE6DE',48)
    for j in range(16):
        base=pi*(j+.13*k)/8
        a,b=base+.007,base+pi/8-.007
        def sector(lo,hi,inner,outer,bevel,mat):
            # The four rings form one convex-edged sector. Segment the
            # upper annulus as well so a top cap cannot bridge the inner arc.
            stations=(a,a+(b-a)/3,b-(b-a)/3,b)
            profile=((inner,lo),(outer,lo),(outer,hi-bevel),(outer-bevel,hi),(inner,hi))
            points=[(x+r*cos(t),y+r*sin(t),F+h) for r,h in profile for t in stations]
            faces=[(i,i+1,i+5,i+4) for i in range(16) if i%4<3]
            faces.extend(((16+i,17+i,1+i,i) for i in range(3)))
            faces.extend([(0,4,8,12,16),(19,15,11,7,3)])
            kit.cur.add(points,faces,mat)
        sector(.198,.352,.982,1.668,.012,palette[(j*2+1+k)%7])
        sector(.352,.464,.984,1.652,.028,palette[(j+3+k*2)%7])
        # The return of the upper cushion into the backrest is a dark slot.
        if (j+3*k)%4==0:
            u=base+pi/16
            for t in (-.043,.043):
                rect(x+.979*cos(u)-t*sin(u),y+.979*sin(u)+t*cos(u),
                     .479,.019,.061,.041,'353B41',u)
    for j in range(10):
        lo,hi=(j-5)/3.,(j-4)/3.
        r=sqrt(1.671**2-min(abs(lo),abs(hi))**2)
        block(x-r,y+lo,x+r,y+hi,F)


def rest_area(s):
    # Curved pale aquarium-blue seats to the north, sage-green puffs
    # and a ribbed parasol to the south. See phase4_4, phase4_5.
    x=82.67*s
    y=74.642
    batch('retail.arcade.pause'+str(s),93)
    if s==1:
        tea_parasol(x,y+1.672)
        for j,(u,v,r) in enumerate(((-.92,-3.296,.641),(1.14,-2.814,.73),(-.414,-1.319,.47),
                                    (1.532,-.621,.671),(-1.329,.381,.49),(1.543,1.631,.722),
                                    (1.24,3.223,.583),(-1.124,3.171,.608),(1.826,-4.501,.413))):
            a,b=x+u,y+v
            if j in (4,5,6,7):
                slab(a,b,F,r*1.68,r*1.48,.312,.093,'wall:575553',4,base=False)
                slab(a,b,F+.312,r*1.85,r*1.63,.157,.115,'E9E6D7',4,base=False)
                block(a-r*.925,b-r*.815,a+r*.925,b+r*.815,F)
            else:
                disc(a,b,F,r*.57,.191,'metal:414044',15)
                turned(a,b,F+.191,((r*.62,0),(r*.96,.066),(r,.15),(r*.905,.235),(r*.62,.296)),
                       ('7D984E','5D7A3B','A4B56F')[j%3],18)
                block(a-r,b-r,a+r,b+r,F)
        # Dark satin column and narrow stainless foot seen ahead of the
        # parasol. Leave the camera-side face plain as in phase4_5.
        b=y-4.43
        slab(x,b,F,1.014,.581,.213,.123,NICKEL,4,base=False)
        slab(x,b,F+.213,1.011,.578,5.451,.117,'wall:24242A',5,base=False)
        for z in (2.024,3.862):
            slab(x,b,F+z,1.016,.584,.011,.121,'383841',5)
        for side in (-1,1):
            rect(x+side*.173,b-.288,.222,.006,.006,5.431,'181A1F')
        block(x-.509,b-.294,x+.509,b+.294,F)
    else:
        # Fan-shaped maple capitals under the cove and two upholstered
        # rings have no shared top faces.
        for k,t in enumerate((-1.863,1.972)):
            cy=y+t
            disc(x,cy,F,.492,5.712,'wall:E0B984',29)
            for j in range(29):
                a=j*2*pi/29
                def p(r,h):return x+r*cos(a),cy+r*sin(a),F+h
                rect(x+.5*cos(a),cy+.5*sin(a),.574,.045,.024,3.112,'C79559',a)
                for r,u,h,h2 in ((.491,.591,3.587,4.686),(.591,.956,4.686,5.109),
                                 (.956,1.643,5.109,5.514),(1.643,1.766,5.514,5.629)):
                    beam(p(r,h),p(u,h2),.054,.088,'C3935D')
            fan_seats(x,cy,k)
        # White suspended cloud of light over the animated merchandise.
        batch('retail.arcade.clouds',89)
        for j in range(7):
            u=-93.-7.32*j
            for h in range(11):
                a=h*2.399+j*3.3
                r=sqrt(h)*.443
                size=.449+.169*sin(h+j*.98)
                globe(u+.926*r*cos(a),69.+r*sin(a),F+5.016+.058*h,
                      size,('light:D3E4EA','light:F2E9D9','F1E8DC','light:DFEBE9')[(h+j)%4],
                      1.04,.791,10)


def information():
    batch('retail.arcade.information',120)
    for i,(x,y) in enumerate(((-126,67.7),(-91.64,67.32),(-39.841,67.578),
                               (34.54,67.521),(91.33,67.732),(118.61,67.39))):
        slab(x,y,F,.766,1.621,.141,.097,'metal:39393C',3,base=False)
        rect(x,y,.14,.433,1.506,2.833,'272629')
        for side in (-1,1):
            panel(x+side*.221,y,1.655,1.339,2.362,(side,0),'media_info'+str(i*2+(side>0)))
        for z in (.192,2.884):rect(x,y,z,.441,1.467,.011,NICKEL)
        block(x-.389,y-.819,x+.389,y+.819,F)


CROSS=((-79.2,87.81),(-79.2,65.),(-4.5,65.),(-4.5,61.5),
       (4.5,61.5),(4.5,65.),(79.2,65.),(79.2,87.81))


def build():
    duty_free()
    # Leave the carpet visible, but remove the flat walk plane beneath
    # both escalator trusses, starting at the first moving step.
    from lounge_access import plaza_walk
    plaza_walk(-14.4,FAR,14.4,80)
    plaza_ceiling()
    for side in (-1,1):
        arcade_deck(side)
        rest_area(side)
    for i,(a,b) in enumerate((a,b) for a,b in zip(WALL_EDGES,WALL_EDGES[1:]) if b<=-14.4 or a>=14.4):
        boutique(a,b,i)
    for i,(a,b) in enumerate((a,b) for row in INNER_EDGES for a,b in zip(row,row[1:])):
        retailers(a,b,i)
    information()
    kit.world['retail']=dict(route=PATH+PLAZA[1:],cross=CROSS)
