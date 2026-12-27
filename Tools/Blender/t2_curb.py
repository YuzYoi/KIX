"""T2 sheltered approaches, bus islands and P5 walking lane.

https://www.kansai-airport.or.jp/access/t2
https://www.kansai-airport.or.jp/faq/10556
https://www.nankaibus.jp/airport/kanku_02/
https://www.nankaibus.jp/assets/images/airport/kanku_02/terminal2_rosenzu.png
https://kaigai-note.com/kansai-airport-terminal2/
https://www.kate.co.jp/kix_busstop/
https://www.kate.co.jp/kix_busstop/img/new_img_kix04.gif
The loop has a drop outside domestic and separate boarding at international
check-in and arrivals. KATE 1–4, 5–7 and 8–10 have ticket points A, B and C.
The numbered poles are for the paid coaches, never the free airport bus.
Steel curbs, tactile lines, drainpipes and low covered walk through P5
follow photographs 02–03 and 09–10 in
https://travel.watch.impress.co.jp/docs/news/2097942.html
https://travel.watch.impress.co.jp/docs/news/1039976.html .
Metric offsets, loading lengths and crossing tables are estimates tied to
the existing island car park grid. No live timetable or fare is implied.
"""
from math import ceil
import kit
import t2_forecourt
from kit import box,quad,beam,tube,sign
from t2_geometry import (F,G,W,E,N,S,SILVER,FRAME,EDGE,STEEL,AMBER,
                         batch,instance,b,top,floor,obstacle,line,face,hanging)
from t2_walkway import _module

DROP=(744.4,-969.,F)
RETURN_D=(705.,-1016.4,F)
RETURN_E=(598.6,-934.,F)
STOPS=(-903.6,-881.6,-859.6,-839.6,-969.,-950.,-931.,-908.,-889.,-870.)
Z=-.15
WHITE='E0E1DA'
ROAD='626B70'
WALK='floor:C8C7BD'
P5='5D6268'
RAIL='metal:D2D5D2'
H=4.35


def _pavement():
    batch('curb.ground',514)
    # Flight-side portals C and E share these threshold coordinates. Keep
    # the short return by the service entrance distinct from the taxi lane.
    dark='floor:858789'
    for x1,y1,x2,y2,surface in (
            (743,-1022,747.16,-835,WALK),(747.16,-1022,750,-835,dark),
            (735,-1039,750,-1022,dark),
            (588,-1022,743,-1018.23,dark),(588,-1018.23,743,-1015,WALK),
            (588,-1015,593,-895,dark),(593,-1015,600,-895,WALK),
            (731,-981,736,-864,WALK)):
        floor(x1,y1,x2,y2,surface)
    # The P5 walk is dark asphalt with white sidelines, unlike the
    # transverse zebra tables across each carriageway.
    for a,c in ((600,610),(610,725),(725,731),(736,743)):
        floor(a,-921.24,c,-916.76,P5 if a==610 else ROAD)
        if a!=610:
            n=round((c-a)/.831)
            for i in range(n):
                x=a+(i+.5)*(c-a)/n
                top(x-.211,-921.,x+.211,-917.,.004,'E2E3DF')
            for y,s in ((-921.24,-1),(-916.76,1)):
                q=((a,y,F),(c,y,F),(c,y+1.86*s,F+Z),(a,y+1.86*s,F+Z))
                quad(*(q if s>0 else q[::-1]),ROAD)
        else:
            for v in (-921.135,-920.691,-917.309,-916.865):
                top(a,v-.054,c,v+.054,.003,'D8DCD9')
            for v in (-921.218,-916.782):
                line('y',v,a,c,-.214,-.001,.043,'A5A6A1')
    for at,lo,hi in ((743,-1015,-921.24),(743,-916.76,-835),
                     (736,-981,-921.24),(736,-916.76,-864),
                     (731,-981,-921.24),(731,-916.76,-864),
                     (600,-1015,-921.24),(600,-916.76,-895)):
        line('x',at,lo,hi,-.19,-.001,.107,'B8BABC')
    for at,lo,hi in ((-1015,600,743),(-835,743,750),(-981,731,736),
                    (-864,731,736),(-895,588,600),(-1039,735,750)):
        line('y',at,lo,hi,-.19,-.001,.101,'B8BABC')
    # The tyre plane is 15 cm below the walk. Vehicle placement and all
    # vehicle modelling belong to roadstock, shared with Aeroplaza.
    for x1,y1,x2,y2 in ((600,-1015,743,-1005),(600,-1005,610,-892),
                       (736,-1005,743,-827),(725,-1005,731,-860),
                       (731,-1005,736,-981),(731,-864,736,-827)):
        top(x1,y1,x2,y2,Z,ROAD)
    for y1,y2 in ((-1000,-924),(-914,-835)):
        for y in range(y1,y2-2,6):top(737.266,y,737.39,y+2.42,Z+.006,WHITE)
    for x in range(614,733,6):top(x,-1007.61,x+3,-1007.48,Z+.006,WHITE)
    for x,y,length in ((741.4,-969,20.8),(741,-897,14.8),(741,-875,14.8),
                       (741,-853,14.8),(601.6,-935.972,20.8)):
        s=1 if x<610 else -1
        a,c=y-length/2,y+length/2
        u=x+s*1.807
        top(u-.049,a,u+.049,c,Z+.008,WHITE)
        for v in (a,c):
            p,q=sorted((u,x-s*1.46))
            top(p,v-.055,q,v+.055,Z+.007,WHITE)
    for x,length in ((705.,21.),(667.,14.6)):
        top(x-length/2,-1011.288,x+length/2,-1011.158,Z+.009,WHITE)
        for s in (-1,1):
            u=x+s*length/2
            top(u-.054,-1014.9,u+.054,-1011.2,Z+.006,WHITE)


def _post(height,drain):
    # Painted rolled section with exposed base and a pair of flange plates.
    box((0,0,.028),(.386,.411,.056),STEEL,caps=(False,True))
    box((0,0,height*.5),(.041,.196,height),RAIL,caps=(False,True))
    for v in (-.098,.098):
        box((0,v,height*.5),(.208,.026,height),FRAME,caps=(False,True))
    box((0,0,height-.064),(.355,.367,.119),STEEL)
    if drain:
        tube((.216,0,.04),(.216,0,height-.373),.074,RAIL,8)
        tube((.216,0,height-.374),(.31,0,height-.212),.073,RAIL,8)
        tube((.31,0,height-.215),(1.306,0,height-.215),.073,RAIL,8)
        tube((1.306,0,height-.215),(1.306,0,height+.287),.074,RAIL,8)
        for h in (.104,1.227,2.929,height-.376):
            tube((.216,0,h),(.216,0,h+.09),.083,FRAME,8)
            box((.13,0,h+.043),(.211,.044,.041),STEEL)


def _roof(key,x1,y1,x2,y2,h):
    batch('curb.shelter.'+key,1111)
    w,d=x2-x1,y2-y1
    x,y=(x1+x2)*.5,(y1+y2)*.5
    b(x,y,h+.112,w,d,.224,'roof:C9CFCE')
    kit.cur.m[-6]='roof:C9C9BC'
    across=w<d
    axis='x' if across else 'y'
    end='y' if across else 'x'
    lo,hi=(y1,y2) if across else (x1,x2)
    a,c=(x1,x2) if across else (y1,y2)
    n=max(2,round((c-a)/1.73))
    for j in range(n+1):
        line(axis,a+(c-a)*j/n,lo+.009,hi-.009,h-.132,h+.004,.088,STEEL)
    for v in (a+.121,c-.121):
        line(axis,v,lo+.004,hi-.004,h-.054,h+.293,.163,FRAME)
    count=round((hi-lo)/2.34)
    for j in range(count):
        u=lo+(j+.5)*(hi-lo)/count
        line(end,u,a,c,h-.214,h-.121,.107,RAIL)
    batch('curb.lights.'+key,115)
    count=round((hi-lo)/6.85)
    for i in range(count):
        u=lo+(i+.5)*(hi-lo)/count
        # Keep both signs legible along the centreline under the low roof.
        if key=='p5' and i in (0,count-1):u+=1.36 if i==0 else -1.36
        v=(a+c)/2
        for j in ((-.216,.216) if h>4 else (0,)):
            off=v+j
            line(axis,off,u-1.464,u+1.464,h-.348,h-.213,.139,FRAME)
            line(axis,off,u-1.438,u+1.438,h-.375,h-.348,.085,'light:F4F7F1')


def _col(x,y,n,h,piped):
    a,d=n
    # Rotate the pipe toward the street while leaving a clear walking lane.
    instance('curb.column.%d.%d.%s.%d'%(a,d,h,piped),(x,y,F),145,_module,n,_post,h,piped)
    obstacle(x+d*.061*piped,y-a*.061*piped,.493 if d and piped else .364,
             .493 if a and piped else .364)


def _canopies():
    _roof('dom',742.36,-1022,749.795,-835,H)
    _roof('int',588.16,-1021.84,742.36,-1014.77,H)
    _roof('arr',588.16,-1014.77,600.62,-895,H)
    _roof('link',735.168,-1038.7,749.795,-1022,H)
    _roof('island',730.72,-980.66,736.18,-864.24,3.553)
    _roof('p5',610.,-921.32,725.,-916.68,3.18)
    batch('curb.beams',217)
    for u,a,c in ((744.82,-1021.85,-835.1),(597.21,-1014.76,-895.13),
                  (733.51,-980.49,-864.39)):
        h=3.553 if 600<u<735 else H
        line('x',u,a,c,h-.296,h-.148,.194,STEEL)
    for y in (-1018,-1009,-1000,-992,-980,-974,-967,-960,-952,-944,-936,
              -929,-923,-915,-907,-899,-891,-883,-875,-867,-859,-851,-843,-836):
        _col(744.82,y,N,H-.18,y not in (-980,-974,-967,-960))
        line('y',y,742.39,749.77,H-.286,H-.109,.204,FRAME)
    for y in (-1012,-1004,-996,-988,-980,-972,-964,-956,-948,-942,-930,
              -923,-915,-907,-899):
        for x in (591.1,597.21):
            _col(x,y,S,H-.18,x>596.)
        line('y',y,588.22,600.58,H-.288,H-.119,.187,FRAME)
    for x in (593,601,609,617,625,633,641,649,657,665,673,681,693,700,710,718,726,734,741):
        _col(x,-1016.92,W,H-.18,True)
        line('x',x,-1021.76,-1014.83,H-.313,H-.122,.218,FRAME)
    for x in (738.14,745.63):
        for y in (-1036.6,-1027.8):_col(x,y,S,H-.14,False)
        line('x',x,-1038.36,-1022.1,H-.278,H-.123,.183,FRAME)
    for y in range(-978,-864,8):
        _col(733.51,y,S,3.37,False)
        line('y',y,730.81,736.11,3.274,3.467,.146,FRAME)
    for j in range(22):
        x=610.67+j*(113.63/21.)
        for y in (-921.002,-916.998):
            _col(x,y,S,3.05,False)
            top(x-.257,y-.208,x+.257,y+.208,.005,'CCD1D0')


def _tactile(axis,at,a,c):
    # Three ridges on each continuous warning strip. Straight runs end
    # before the contrasting attention tiles at each change of direction.
    if c-a<.01:return
    for i in (-1,0,1):
        u=at+i*.086
        if axis=='x':top(u-.028,a,u+.028,c,.009,AMBER)
        else:top(a,u-.028,c,u+.028,.009,AMBER)


def _button():
    box((0,0,.0065),(.401,.401,.009),'C19B38')
    for i in (-.149,-.074,0,.074,.149):
        for j in (-.149,-.074,0,.074,.149):
            tube((i,j,.011),(i,j,.016),.016,'ECC562',6,caps=(False,True))


def _trace(axis,at,start,stop,crossings):
    prev=start
    for t in crossings:
        _tactile(axis,at,prev,t-.201)
        x,y=(at,t) if axis=='x' else (t,at)
        instance('curb.warning',(x,y,F),32,_button)
        prev=t+.201
    _tactile(axis,at,prev,stop)


def _paving():
    batch('curb.tactile',125)
    _trace('x',747.82,-1018.98,-839.6,(-1014.,-986.,-969.,-925.,-919.,-903.6,-881.6,-859.6,-839.6))
    _trace('x',594.3,-1018.98,-900.,(-934.,-925.,-919.))
    _trace('y',-1018.98,594.3,747.82,(594.3,667.,688.,705.,741.67,747.82))
    _trace('y',-919.,594.5,747.62,(599.58,610.28,724.69,731.29,735.64,743.46))
    for y in (-1014,-986,-925):_tactile('y',y,748.024,749.973)
    for y in (-969.,*STOPS[:4]):_tactile('y',y,743.54,747.619)
    for y in STOPS[4:]:_tactile('y',y,731.48,733.17)
    _tactile('x',688,-1021.96,-1019.19)
    _tactile('x',705,-1018.77,-1015.36)
    _tactile('x',667,-1018.77,-1015.36)
    _tactile('y',-925,587.862,594.093)
    _tactile('y',-934,594.51,599.62)
    _tactile('x',741.67,-1032.,-1019.21)
    _tactile('y',-1032.,735.02,741.67)


def _pole(x,y,n,key):
    # Two-sided fixed destination plate with printed operating instructions.
    a,d=n
    b(x,y,.042,.408,.409,.084,EDGE)
    tube((x,y,F+.082),(x,y,F+2.312),.069,STEEL,8)
    face(x,y,2.286,.772,.912,n,'panel_stop'+key,back='panel_stop'+key,depth=.176)
    face(x+a*.129,y+d*.129,1.238,.511,.729,n,'print_busguide',depth=.119)
    obstacle(x,y,.482 if a else .779,.779 if a else .482)


def _drop_marker(x,y):
    # July 2026, narrow freestanding column at the *outgoing* doors.
    # https://kaigai-note.com/kansai-airport-terminal2/
    b(x,y,.057,.436,.31,.114,FRAME)
    b(x,y,1.226,.404,.214,2.268,'E4E4E0')
    for s in (-1,1):
        sign((x,y+s*.111,F+1.357),.376,1.948,(0,s),'t2_panel_drop')
    obstacle(x,y,.439,.317)


def _return_marker(x,y,n,code):
    # Blade and wide unlit board face the queue. The reverse has room for
    # a printed operator sheet. Neither the free ride nor this marker has
    # a KATE bay number. Dimensions from the person and post in photo 17.
    a,d=n
    def body(u,v,z,w,t,h,mat):
        b(x+d*u+a*v,y-a*u+d*v,z,w if d else t,t if d else w,h,mat)
    body(0,0,.047,.966,.349,.094,EDGE)
    body(0,0,1.431,.951,.182,2.706,'17294A')
    body(-.018,0,1.396,.892,.187,2.671,'E4E4E1')
    sign((x-d*.018+a*.098,y+a*.018+d*.098,F+2.128),.886,1.158,n,'t2_panel_return')
    sign((x-d*.018-a*.098,y+a*.018-d*.098,F+2.289),.886,.836,(-a,-d),
         't2_panel_return_back')
    sign((x-a*.10,y-d*.10,F+1.386),.534,.765,(-a,-d),'t2_print_return'+code)
    body(-.689,0,2.571,.494,.105,.431,'17294A')
    for s in (-1,1):
        sign((x-d*.721+a*.056*s,y+a*.721+d*.056*s,F+2.57),
             .418,.42,(s*a,s*d),'t2_panel_t1')
    obstacle(x,y,.351 if a else .971,.971 if a else .351)


def _queue_post():
    tube((0,0,0),(0,0,.061),.158,'2F3237',10,caps=(False,True))
    tube((0,0,.06),(0,0,.108),.128,EDGE,10)
    tube((0,0,.101),(0,0,.806),.027,'EEECE1',8)
    tube((0,0,.777),(0,0,.85),.04,'F6F4EB',8)


def _chain(x,y,n,count):
    # Low posts and two swags of plastic chain on the waiting side only.
    # Keep the mid and rear door radii and the guidance tiles clear.
    a,d=n
    pitch=1.49
    for j in range(count):
        u,v=x+j*pitch*a,y+j*pitch*d
        instance('curb.queuePost',(u,v,F),54,_queue_post)
        if not j:continue
        for z in (.431,.771):
            for i in range(4):
                def point(t):
                    return (u+(t-1)*pitch*a,v+(t-1)*pitch*d,F+z-.54*t*(1-t))
                tube(point(i*.25),point((i+1)*.25),.008,'DDBA48',5,caps=(False,False))
    offset=(count-1)*pitch*.5
    obstacle(x+a*offset,y+d*offset,.32+2*offset*abs(a),.32+2*offset*abs(d))


def _seller():
    box((0,0,.061),(.905,.657,.122),EDGE,caps=(False,True))
    box((0,0,.987),(.967,.751,1.852),'E4E5E2')
    box((0,.385,1.164),(.824,.032,.893),'354456')
    sign((-.116,.406,1.278),.499,.381,S,'t2_lcd_ticket')
    for i in range(3):
        box((.277,.417,1.423-.146*i),(.165,.071,.068),STEEL)
        box((.277,.457,1.423-.146*i),(.136,.017,.021),'243040')
    box((-.136,.401,.791),(.491,.108,.176),EDGE)
    box((-.136,.459,.781),(.411,.017,.052),'171919')
    box((-.136,.409,.713),(.513,.177,.041),SILVER)
    box((.272,.412,.831),(.198,.127,.196),'5D6367')
    tube((.272,.47,.831),(.272,.497,.831),.087,'5A96BF',10)
    box((0,.412,1.755),(.845,.083,.204),'143C75')
    sign((0,.458,1.755),.822,.181,S,'t2_panel_ticket')
    for side in (-1,1):box((side*.461,.409,1.282),(.029,.089,1.123),STEEL)


def _tickets(x,y,n,group):
    a,d=n
    for s in (-1,1):
        u,v=x+s*d*.559,y-s*a*.559
        instance('curb.machine.%d.%d'%n,(u,v,F),89,_module,n,_seller)
        obstacle(u+a*.069,v+d*.069,.929 if a else .965,.965 if a else .929)
    for s in (-1,1):
        u,v=x+d*s*1.19-a*.387,y-a*s*1.19-d*.387
        b(u,v,1.279,.117,.117,2.558,STEEL)
        obstacle(u,v,.122,.122)
    b(x-a*.387,y-d*.387,1.043,.123 if a else 2.37,2.37 if a else .123,2.086,'BFC6CA')
    obstacle(x-a*.387,y-d*.387,.127 if a else 2.453,2.453 if a else .127)
    face(x-a*.387,y-d*.387,2.343,2.537,.583,n,'lit_tickets'+group,
         back=None if group=='A' else 'lit_tickets'+group,depth=.166)


def _rail(axis,at,a,c):
    def p(u,z):return (at,u,F+z) if axis=='x' else (u,at,F+z)
    for h in (.462,.939):tube(p(a,h),p(c,h),.036,SILVER,8)
    steps=ceil((c-a)/1.89)
    for j in range(steps+1):
        u=a+(c-a)*j/steps
        tube(p(u,0),p(u,.944),.036,STEEL,8,caps=(False,True))
        tube(p(u,.004),p(u,.049),.079,SILVER,8)
    if axis=='x':obstacle(at,(a+c)*.5,.133,c-a+.132)
    else:obstacle((a+c)*.5,at,c-a+.132,.133)


def _stops():
    batch('curb.stops',186)
    for i,v in enumerate(STOPS):
        x=743.475 if i<4 else 731.463
        _pole(x,v-1.,E,str(i+1))
    _drop_marker(743.48,-972.69)
    _return_marker(599.37,-931.13,N,'E')
    _return_marker(702.27,-1015.67,E,'D')
    batch('curb.queue',55)
    _chain(598.63,-930.91,S,4)
    _chain(702.19,-1016.46,W,4)
    batch('curb.tickets',186)
    _pole(664.92,-1015.48,N,'coach')
    _tickets(749.412,-872.74,W,'A')
    _tickets(735.34,-943.72,W,'B')
    _tickets(735.34,-895.28,W,'C')
    for a,c in ((-1007,-991),(-958,-949),(-941,-932),(-913,-910),(-867,-863)):
        _rail('x',743.26,a,c)
    for a,c in ((-1004,-984),(-975,-965),(-956,-949),(-929,-926),(-909,-900)):
        _rail('x',599.63,a,c)
    for x,c in ((615,643),(677,682),(689,694),(717,728)):_rail('y',-1015.31,x,c)
    for a,c in ((-974,-953),(-939,-924),(-913,-898),(-889,-874)):
        _rail('x',735.79,a,c)
    # The free bus is separate from the high-floor coaches, in both
    # directions. The actual shuttle sight line at E crosses the tactile path.
    for x,y,n,key,back,h,w in (
            (747.1,-973.95,S,'intAhead','domAhead',H,4.26),
            (747.1,-955.55,N,'domAhead','intAhead',H,4.26),
            (747.1,-1016.09,S,'checkRight','domAhead',H,4.26),
            (747.1,-927.,N,'domRight','intAhead',H,4.24),
            (740.31,-1018.54,E,'intAhead','domAhead',H,3.71),
            (710.6,-1018.55,E,'returnRight','domAhead',H,3.71),
            (692.71,-1018.55,E,'fork','domAhead',H,3.71),
            (684.42,-1018.55,E,'arrAhead','checkRight',H,3.71),
            (601.25,-1018.55,E,'arrRight','domAhead',H,3.71),
            (595.45,-931.45,S,'returnLeft','arrAhead',H,3.64),
            (595.45,-955.71,N,'arrAhead','intAhead',H,3.64),
            (723.59,-919,E,'arrAhead','domAhead',3.18,3.36),
            (611.41,-919,W,'domAhead','arrAhead',3.18,3.36)):
        hanging(x,y,2.654 if h<4 else 2.987,w,.61,n,'way_curb_'+key,h,
                'way_curb_'+back)
    for x,y,n in ((749.48,-938.12,W),(588.39,-913.68,E),(735.46,-1024.25,E)):
        for v in (-.698,.698):
            b(x,y+v,1.279,.086,.066,2.558,STEEL)
        face(x,y,1.496,1.64,1.837,n,'panel_map',depth=.141)
        obstacle(x,y,.153,1.643)


def build():
    _pavement()
    t2_forecourt.build(Z)
    _canopies()
    _paving()
    _stops()
