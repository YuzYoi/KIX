"""Domestic hall's original paired vinyl benches and transverse gate desks.

Photographic contact sheets and close-ups:
https://saitoshika-west.com/blog-entry-8334.html (36, 39, 45, 47–49)
https://note.com/yadoxu0121/n/na0a119a94f75 (gate 38, May 2025)
https://tabicoffret.com/article/80853/
Approximate 595 mm seat pitch, pair depth, counter widths, face colours
and equipment layout. No departures or airline allocations are simulated.
"""
from math import cos, pi, sin
import kit
from kit import batch, beam, block, box, quad, sign, tube
from terminal import F2
from domestic_fit import (SILVER, TRIM, STEEL, FRAME, SEAL, WHITE, COOL,
                          GLASS, repeat, pedestal)

COLOURS={'green':('59A467','397953'), 'lime':('D3B755','9A7228'),
         'orange':('DF7358','B84F36'), 'blue':('90ACBE','617C95'),
         'lilac':('AB8DA9','735C77'), 'red':('CA5651','963735')}
PITCH=.595


def _bench(x,y,z,n,along,colour):
    light,dark=COLOURS[colour]
    width=PITCH*n
    # Local u is the length of a bench, v is the direction of sitting.
    def p(u,v,h):
        return (x+u,y+v,z+h) if along else (x-v,y+u,z+h)
    def part(u,v,h,w,d,t,m):
        box(p(u,v,h),(w,d,t) if along else (d,w,t),m)
    part(0,0,.293,width-.088,.115,.097,FRAME)
    for s in (-1,1):
        u=s*(width*.355)
        part(u,0,.312,.071,.981,.054,SILVER)
        for t in (-1,1):
            foot=p(u+s*.096,t*.472,.025)
            beam(p(u,t*.248,.306),foot,.047,.049,SILVER)
            pedestal(*p(u+s*.096,t*.472,0),.039,.028,TRIM,8)
    # A moulded shell with a rounded front nose and lumbar roll. Side
    # vertices stay separate from the ruled seat surface at the seams.
    path=((.634,.361),(.678,.387),(.679,.428),(.651,.451),(.516,.457),
          (.269,.439),(.235,.449),(.228,.485),(.25,.524),(.243,.595),
          (.171,.796),(.143,.817),(.148,.842),(.111,.985),(.082,1.023),
          (.041,1.032),(.028,1.008),(.137,.394),(.163,.349),(.494,.354))
    for side in (-1,1):
        # The exposed triangular spine is dark veneer on the old units.
        beam(p(-width/2,side*.113,.69),p(width/2,side*.113,.69),
             .036,.01,'73412D')
        a=(-width/2+.006,width/2-.006)
        for face in (1,-1):
            v0=.167+.014*face
            v1=.026+.014*face
            pts=(p(a[0],side*v0,.312),p(a[1],side*v0,.312),
                 p(a[1],side*v1,1.031),p(a[0],side*v1,1.031))
            quad(*pts[::side*face],'884933')
        for i in range(n):
            q=(i-(n-1)/2)*PITCH
            N=len(path)
            vertices=[]
            for du,dr in ((-.291,-.016),(-.265,.0),(.265,.0),(.291,-.016)):
                for j,(v,h) in enumerate(path):
                    vertices.append(p(q+du,side*(v+(dr if j<=3 or 7<=j<=14 else 0)),
                                      h+(dr if 3<=j<=6 or 14<=j<=16 else -dr if j in (0,18,19) else 0)))
            faces=[]
            for a in range(3):
                for j in range(N):
                    i0,j0=a*N+j,a*N+(j+1)%N
                    faces.append((i0,i0+N,j0+N,j0)[::-side])
            kit.cur.add(vertices,faces,light,len(faces))
            # Split at the seat/back seam to triangulate the end caps
            # without a concave fan across the inside of the seat.
            for u,t in ((q-.291,-1),(q+.291,1)):
                ring=vertices[:N] if t<0 else vertices[-N:]
                kit.cur.add(ring,[(0,1,2,3,4,5,6,17,18,19)[::t*side],
                                  (6,7,8,9,10,11,12,13,14,15,16,17)[::t*side]],dark)


def seats(key,centers,n=4,along=False,colour='green',far=84):
    repeat('furn.'+key,centers,lambda x,y,z:_bench(x,y,z,n,along,colour),far)
    w,d=(PITCH*n/2,.683) if along else (.683,PITCH*n/2)
    for x,y,z in centers:
        block(x-w,y-d,x+w,y+d,z)


def desk(name,centers,norm,depth=3.53,end=4.20):
    """Reversible scanner pair, solid closed leaves and a recessed counter."""
    a,b=norm
    def template(x,y,z):
        def p(u,v,h):
            return x-b*u+a*v,y+a*u+b*v,z+h
        def part(u,v,h,w,d,t,m,base=True):
            box(p(u,v,h),(d,w,t) if a else (w,d,t),m,caps=(base,True))
        # White laminate over a brushed kick plate, toe recess and USB
        # service slot. Hinge and cable chase are on the staff side.
        part(0,0,.068,1.41,.694,.136,TRIM,False)
        part(0,0,.601,1.475,.736,.937,'E4E4E0')
        part(0,0,1.078,1.507,.764,.04,TRIM)
        part(0,0,1.119,1.51,.778,.042,WHITE)
        part(0,.372,.903,1.456,.012,.017,'B3B6B4')
        part(-.448,.383,.446,.378,.022,.475,'A3A5A0')
        part(-.448,.398,.446,.365,.012,.462,'DBDAD6')
        part(-.314,.414,.496,.025,.021,.084,SILVER)
        for s in (-1,1):
            part(s*.722,0,.605,.033,.758,.948,SILVER)
            part(s*.348,-.351,1.168,.241,.18,.062,FRAME)
            part(s*.348,-.351,1.315,.058,.063,.26,SEAL)
            part(s*.348,-.319,1.459,.466,.061,.294,FRAME)
            part(s*.348,-.353,1.459,.439,.009,.266,'202934')
            part(s*.348,-.282,1.437,.333,.015,.179,'42464A')
            for i in range(5):
                part(s*.348+(i-2)*.038,-.273,1.47,.018,.004,.071,'2F353A')
            # A pair of opposed gate cabinets with inset barriers.
            for j in (.859,1.758):
                u=s*j
                part(u,0,.431,.167,1.289,.862,SILVER,False)
                part(u,0,.88,.187,1.322,.079,FRAME)
                part(u,.182,.929,.153,.531,.024,SEAL)
                part(u,.289,.948,.112,.158,.014,'182B3A')
                part(u,.649,.779,.139,.021,.153,'20222A')
                tube(p(u,.664,.789),p(u,.677,.789),.046,'light:E02A39',12)
                part(u,.68,.789,.064,.008,.014,WHITE)
                part(u,.592,.919,.118,.023,.013,'light:BF3B43')
                part(u,-.65,.391,.117,.015,.655,TRIM)
            part(s*1.306,.087,.595,.728,.073,.194,'292E36')
        # The lightbox is a separate black numeral between two LCDs.
        part(0,-.41,2.63,3.29,.211,.688,TRIM)
        # Returning passengers see the metal service panel behind each
        # screen, the cable trough and bent edges of the access plates.
        # No second flight status is implied on that side of the counter.
        part(0,-.524,2.63,3.24,.022,.642,FRAME)
        part(0,-.539,2.632,.676,.017,.601,'metal:686D6C')
        for i in (-1,1):
            part(i*1.38,-.539,2.639,.028,.017,.565,SILVER)
            part(i*.862,-.54,2.611,.893,.019,.493,'metal:434746')
            for j in range(5):
                part(i*.873,-.551,2.705+j*.026,.676,.004,.012,'252B31')
            part(i*1.254,-.553,2.466,.027,.011,.033,TRIM)
            part(i*.336,-.546,2.508,.021,.025,.122,SILVER)
            part(i*.411,-.372,.591,.597,.01,.814,'A4A8A8')
            part(i*.411,-.382,.593,.582,.011,.779,'metal:B5BCBC')
            part(i*.408,-.391,.942,.211,.012,.024,TRIM)
        for s in (-1,1):
            u=s*.992
            part(u,-.287,2.63,1.186,.049,.66,SEAL)
            sign(p(u,-.259,2.63),1.142,.624,norm,
                 'dom_lcd_idle' if s>0 else 'dom_lcd_domestic')
            tube(p(s*1.371,-.409,2.974),p(s*1.371,-.409,depth),.026,TRIM,8,caps=(False,False))
        # A physical boarding-group holder (matte paper). Kept beyond
        # the operating leaves. The stainless return hides the sign back.
        part(2.14,.207,.038,.494,.44,.076,TRIM,False)
        part(2.14,.207,.573,.081,.071,1.007,SILVER)
        part(2.14,.217,1.346,.426,.047,.777,SILVER)
        sign(p(2.14,.244,1.346),.401,.739,norm,'dom_print_groups')
        for s in (-1,1):
            for j in (0,1):
                u=s*(end if j else 1.96)
                pedestal(*p(u,-.606,0),.132,.042,TRIM,10)
                pedestal(*p(u,-.606,.042),.029,.875,STEEL,8)
                pedestal(*p(u,-.606,.917),.048,.089,FRAME,8)
            part(s*(1.96+end)/2,-.606,.927,end-2.02,.016,.072,'34346C')
    repeat('desk.'+name,[item[1:] for item in centers],template,119)
    batch('dom.desk.number.'+name,173)
    for gate,x,y,z in centers:
        kit.lightbox((x-a*.27,y-b*.27,z+2.63),.737,.674,norm,
                     'dom_lit_num_'+str(gate),depth=.083,trim=.012)
        for lo,hi,v,w in ((-1.852,1.852,-.67,.69),(1.889,2.401,-.03,.443),
                          (-end-.14,end+.14,-.744,-.468)):
            xx,yy=x-b*lo+a*v,y+a*lo+b*v
            uu,vv=x-b*hi+a*w,y+a*hi+b*w
            block(min(xx,uu),min(yy,vv),max(xx,uu),max(yy,vv),z)


def worktop(x,y,z):
    # Four seats on each side as photographed at the 38/39 end. A
    # cylindrical foot ring and a dimpled, double-curved stool shell.
    for s in (-1,1):
        box((x+s*.916,y,z+.926),(1.82,1.082,.059),'E1E1DE')
        box((x+s*.916,y,z+1.036),(1.815,.246,.161),'D8D8D6')
        for t in (-1,1):
            u=x+s*.912+t*.437
            box((u,y+s*.132,z+1.03),(.111,.016,.106),WHITE)
            box((u,y-s*.132,z+1.03),(.111,.016,.106),WHITE)
            for m in (-1,1):
                v=y+m*.813
                for off in (-.017,.017):
                    box((u+off,y+m*.143,z+1.044),(.011,.006,.035),FRAME)
                box((u,y+m*.143,z+1.006),(.045,.006,.015),SEAL)
                pedestal(u,v,z,.179,.028,TRIM)
                pedestal(u,v,z+.028,.035,.628,SILVER)
                beam((u,v,z+.334),(u-m*.12,v-m*.154,z+.262),.024,.024,TRIM)
                tube((u-.138,v-m*.154,z+.262),(u+.138,v-m*.154,z+.262),.013,SILVER)
                def point(i,j):
                    return (u+(i-2)*.105,v+m*(j-1.5)*.112,
                            z+.664+.009*(i-2)**2+.014*(j-1)**2)
                for i in range(4):
                    for j in range(3):
                        quad(*((point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1))[::m]),'303236')
                pedestal(u,v,z+.647,.115,.024,FRAME)
    for u in (x-1.798,x,x+1.798):
        box((u,y,z+.448),(.052,1.074,.896),'E2E2DF',caps=(False,True))
    box((x,y,z+1.129),(3.678,.304,.038),WHITE)
    box((x,y,z+1.322),(3.631,.056,.348),'D2D6D6')
