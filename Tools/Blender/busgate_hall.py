"""International bus lounge fabric and curb, not the landside limousine bus.

Historic KIX rooms are the closest documented equivalents for the 1F fit.
Former 111, photo 8: light taupe terrazzo, rectangular white piers with
silver kick plates, recessed fluorescent runs, narrow black air slots.
Former 201/202: cooler grey floor, orange seating and a louvred transom.
https://kix-base.hatenablog.com/entry/2019/04/28/210041
https://trip.anakama.com/ana-flying-honu-charterflight2/
https://www.rail-miler.site/entry/2021/04/20/120718
https://cdn-ak.f.st-hatena.com/images/fotolife/r/rail-miler/20210420/20210420103046.jpg

These are construction and material analogues only. No old gate numbers,
old services, 2021 distancing notices or archived flight assignments appear.
Exact curb side, ceiling height, bay sizes and installed quantity of seats
are estimates. The 2F deck and apron road are retained at their model levels.
"""
from math import ceil, pi
import kit
from kit import batch, block, box, quad, tube, walk
from terminal import F1, F2
from busgate import WING, MAIN, remainder
from busgate_access import LID, SILVER, GREY, BRIGHT, BASE, WALL, LAMP, DARK, GLASS
from busgate_seats import seating

BACK, FRONT = 84.6, 109.2
TOP = F1+LID
CURB = 110.62
ROAD = -18.730
RISE = F2-F1-.68
TILE = 'floor:AEA89B'
LENS = 'glass:A1BBC2'


def _plane(box2,z,material,down=False):
    a,b,c,d=box2
    points=((a,b,z),(c,b,z),(c,d,z),(a,d,z))
    quad(*(points[::-1] if down else points),material)


def _floor(h):
    a,b=h.left,h.right
    batch('busgate.floor.'+h.name,148)
    # No second floating skin. The standard 1.2 m shader joints, roughness
    # and indirect floor contact remain continuous across all walking seams.
    colour=TILE if h is WING else 'floor:AFB0AC'
    _plane((a,BACK,b,FRONT),F1,colour)
    x,y,u,v=h.opening
    for rect in remainder((a,BACK,b,FRONT),[(x,y,u,FRONT if h is MAIN else v)]):
        walk(*rect,F1)
    _plane((a,BACK,b,FRONT),F1-.16,'81878A',True)
    for i in (-1,1):
        end=a if i<0 else b
        x=end+i*.092
        box((x,(BACK+FRONT)/2,F1+RISE/2),(.184,FRONT-BACK,RISE),WALL,caps=(False,False))
        box((end-i*.012,(BACK+FRONT-.075)/2,F1+.071),(.024,FRONT-BACK-.075,.142),SILVER,caps=(False,True))
        block(end-.032,BACK,end+.032,FRONT,F1)
        for j in range(1,21):
            box((end-i*.003,BACK+j*1.2,F1+LID/2),(.007,.009,LID),'A4A4A0',caps=(False,False))
    # Jointed service wall. A recessed pair of sealed leaves remains
    # visible without suggesting another public entrance on the apron.
    box(((a+b)/2,BACK-.087,F1+RISE/2),(b-a,.174,RISE),WALL,caps=(False,False))
    box(((a+b)/2,BACK+.011,F1+.072),(b-a-.052,.022,.144),SILVER,caps=(False,True))
    for j in range(1,round((b-a)/1.2)):
        box((a+1.2*j,BACK+.004,F1+LID/2),(.008,.01,LID),'ACACA7',caps=(False,False))
    for p in (a+3.60,b-3.6):
        box((p,BACK+.039,F1+1.234),(2.412,.084,2.468),GREY,caps=(False,True))
        for s in (-1,1):
            x=p+s*.584
            box((x,BACK+.092,F1+1.198),(1.155,.033,2.396),'wall:C1C3BF',caps=(False,True))
            box((x,BACK+.113,F1+.124),(1.141,.019,.226),SILVER)
            box((p+s*.156,BACK+.135,F1+1.019),(.185,.061,.027),BASE)
            box((p+s*.069,BACK+.112,F1+1.019),(.032,.061,.134),GREY)
        block(p-1.22,BACK,p+1.22,BACK+.168,F1)
    block(a,BACK,b,BACK+.026,F1)
    # The lower end of the main stair backs onto an opaque utility bay;
    # there is no passenger strip between the carrier and the transom.
    if h is MAIN:
        x,y,u,v=h.opening
        box(((x+u)/2,(v+FRONT)/2,F1+LID/2),(u-x-.012,FRONT-v,LID),WALL,caps=(False,False))
        block(x,v,u,FRONT,F1)


def _ceiling(h):
    a,b=h.left,h.right
    batch('busgate.ceiling.'+h.name,117)
    for x,y,u,v in remainder((a,BACK,b,FRONT),[h.opening]):
        _plane((x,y,u,v),TOP,'roof:D8D5CA' if h is WING else 'roof:D7D7D2',True)
        # Fine low-contrast reveals over the service aisle. Tight culling
        # and one-sided strips keep the linework from becoming distant noise.
        for j in range(1,round((b-a)/2.4)):
            p=a+j*2.4
            if x+.02<p<u-.02:
                _plane((p-.005,y,p+.005,v),TOP-.003,'AEAFA9',True)
    # Each lamp has one downward emitting surface. The lighting pass can
    # sample the diffuser without also counting the edge of its housing.
    batch('busgate.lights.'+h.name,84)
    for j in range(7):
        # Drop the front line slightly ahead of the suspended LCD frames.
        y=103.61 if j==5 else 86.38+j*3.55
        for i in range(round((b-a)/3.6)):
            c=a+1.8+3.6*i
            x,q,u,v=h.opening
            if q-.45<y<v+.45 and x-1.82<c<u+1.82:continue
            if abs(c-h.lift[0])<3.13 and abs(y-h.axis)<1.56:continue
            box((c,y,TOP-.022),(3.564,.324,.044),SILVER,caps=(True,False))
            for s in (-1,1):
                p=c+s*.837
                _plane((p-.813,y-.133,p+.813,y+.133),TOP-.047,LAMP,True)
            if (i+j)%3==1:
                tube((c+1.727,y,TOP-.049),(c+1.727,y,TOP-.043),.041,GREY,8,caps=(True,False))
    batch('busgate.vents.'+h.name,45)
    for j in range(6):
        y=88.1+j*3.55
        for i in range(round((b-a)/3.6)):
            c=a+1.8+3.6*i
            x,q,u,v=h.opening
            if q-.3<y<v+.3 and x-1.3<c<u+1.3:continue
            if (i+2*j)%5==1:
                tube((c,y,TOP-.025),(c,y,TOP),.116,SILVER,12,caps=(True,False))
                tube((c,y,TOP-.029),(c,y,TOP-.024),.089,'A7A69E',12,caps=(True,False))
            else:
                _plane((c-1.03,y-.059,c+1.03,y+.059),TOP-.006,'43484C',True)
                _plane((c-1.03,y-.011,c+1.03,y+.011),TOP-.009,SILVER,True)


def _window(a,b,blind):
    if b-a<.02:return
    n=ceil((b-a)/1.85)
    for j in range(n):
        p,q=a+(b-a)*j/n,a+(b-a)*(j+1)/n
        for k,z in ((.436,2.275),(2.374,LID-.078)):
            quad((p,FRONT,F1+k),(q,FRONT,F1+k),(q,FRONT,F1+z),(p,FRONT,F1+z),LENS)
        box((p,FRONT,F1+LID/2),(.075,.123,LID),SILVER,caps=(False,False))
    for k,z,mat in ((0,.401,'wall:C2C5C3'),(.401,.451,BRIGHT),(2.265,2.388,SILVER),
                    (LID-.087,LID,SILVER)):
        # Keep the outside rain face straight. A shallow reveal inside the
        # mullions gives the sill a projecting silver lip over the kick panel
        # and clears the running toe at the window. Reveal depths are fitted.
        inset=.026 if k==0 else .017 if k<.45 else 0.
        box(((a+b)/2,FRONT+inset/2,F1+(k+z)/2),
            (b-a,.132-inset,z-k),mat,caps=(False,True))
    _plane((a,FRONT-.049,b,FRONT-.040),F1+.401,BRIGHT,True)
    if blind:
        for j in range(6):
            kit.continuous_x(((a+b)/2,FRONT-.106,F1+2.445+j*.149),
                             (b-a,.082,.024),'metal:8D9696')


def _front(h):
    batch('busgate.front.'+h.name,165)
    a,b=h.left,h.right
    def infill(p,q):
        # Opaque service bay at the back of the main stair. Avoid rendering
        # both its blind wall and a full height optical sheet on the same face.
        x,_,u,_=h.opening
        if h is MAIN and p<x<u<q:
            _window(p,x,True)
            box(((x+u)/2,FRONT+.008,F1+LID/2),(u-x,.148,LID),'87939A',caps=(False,False))
            for i in range(1,12):
                box((x+1.2*i,FRONT+.084,F1+LID/2),(.014,.011,LID),BASE,caps=(False,False))
            _window(u,q,True)
        else:
            _window(p,q,h is MAIN)
    # Closed, paired sliding leaves. The jambs butt against the adjacent
    # glazing. No glass sheet runs through the entire opening a second time.
    begin=a+.173
    for end in (a+.146,b-.146):
        box((end,FRONT,F1+LID/2),(.081,.154,LID),SILVER,caps=(False,False))
    for _,x in h.gates:
        infill(begin,x-1.632)
        begin=x+1.632
        box((x,FRONT,F1+2.434),(3.264,.361,.301),BASE)
        box((x,FRONT-.187,F1+2.495),(3.219,.031,.137),SILVER)
        box((x,FRONT-.222,F1+2.45),(.203,.079,.086),DARK)
        box((x,FRONT,F1+2.97225),(3.264,.169,.7755),'metal:AAB2B3',caps=(False,False))
        for s in (-1,1):
            p=x+s*.756
            box((x+s*1.574,FRONT,F1+1.14175),(.116,.252,2.2835),SILVER,caps=(False,False))
            quad((p-.756,FRONT-.021,F1+.106),(p+.756,FRONT-.021,F1+.106),
                 (p+.756,FRONT-.021,F1+2.211),(p-.756,FRONT-.021,F1+2.211),GLASS)
            for u in (p-.729,p+.729):
                box((u,FRONT-.021,F1+1.138),(.053,.082,2.276),BRIGHT,caps=(False,True))
            for z,k in ((.056,.112),(2.241,.076)):
                box((p,FRONT-.021,F1+z),(1.485,.097,k),GREY,caps=(z>1,True))
            box((p,FRONT-.021,F1+.978),(1.45,.019,.053),'9DABAC')
            for i in range(8):
                box((p-.591+i*.17,FRONT-.023,F1+1.096),(.111,.006,.032),'E2E2DA')
        for j in (-1,1):
            box((x,FRONT-.117+j*.032,F1+.007),(3.244,.023,.014),GREY,caps=(False,True))
        block(x-1.633,FRONT-.127,x+1.633,FRONT,F1)
    infill(begin,b-.173)
    box(((a+b)/2,FRONT,F1+(RISE+LID)*.5),(b-a-.132,.198,RISE-LID),'87939A',caps=(False,False))
    block(a,FRONT-.077,b,FRONT,F1)


def _seats(h):
    if h is WING:
        rows=[(p+i*5.25,y,F1) for _,p in h.gates for i in (-1,1) for y in (97.37,100.05)]
        # Clear spine to the landing, preserving both comb approaches and
        # a 2.5 m cross aisle at the front of each row.
        rows.extend((x,y,F1) for x in (-413.25,-408.88,-379.15,-374.81,-367.92,-363.60)
                    for y in (87.18,91.44))
        rows.extend((x,87.18,F1) for x in (-398.98,-394.64,-388.60,-384.26))
    else:
        rows=[(x,y,F1) for x in (-182.85,-178.51,-171.94,-167.60,-159.39,
                                 -155.05,-145.30,-140.96) for y in (88.7,91.8,94.9,98.0)]
    seating(rows,h.name)


def _rail(a,b):
    # Short lengths break at every door, matching the low painted apron's
    # double railing visible in the former domestic bus-lounge photographs.
    if b-a<1.:return
    y=110.422
    for z in (.515,.973):
        tube((a,y,F1+z),(b,y,F1+z),.024,'metal:E2E1D7',8)
    n=ceil((b-a)/2.04)
    for j in range(n+1):
        x=a+(b-a)*j/n
        tube((x,y,F1+.021),(x,y,F1+.973),.031,'metal:D4D5CB',8,caps=(False,False))
        box((x,y,F1+.014),(.138,.13,.028),GREY,caps=(False,True))


def _curb(h):
    a,b=h.left,h.right
    # Only the old solid spandrel is opened. End cheeks return to its outside
    # face y=111.42. The overhang still terminates at the original slab edge.
    batch('busgate.canopy.'+h.name,169)
    for i in (-1,1):
        p=a+.082 if i<0 else b-.082
        box((p,110.271,F1+(RISE+LID)/2),(.164,2.298,RISE-LID),'87939A',
            caps=(False,False))
        box((p,110.274,F1+LID/2),(.164,2.292,LID),SILVER,caps=(False,False))
    box(((a+b)/2,111.18,F1+(RISE+LID)/2),(b-a-.328,.48,RISE-LID),
        '87939A',caps=(False,False))
    _plane((a,FRONT,b,111.42),TOP,'metal:979E9F',True)
    box(((a+b)/2,111.394,TOP-.047),(b-a-.024,.087,.094),SILVER,caps=(True,False))
    for j in range(round((b-a)/3.60)):
        x=a+1.8+j*3.6
        box((x,110.435,TOP-.038),(.884,.182,.077),GREY,caps=(True,False))
        _plane((x-.388,110.364,x+.388,110.506),TOP-.082,LAMP,True)
    # The two strips are on the apron side of the closed passenger doors.
    # No walkable area extends into either the lane or the stationary bus.
    batch('busgate.layby.'+h.name,114)
    _plane((a,FRONT,b,CURB-.224),F1,'9D9D93')
    box(((a+b)/2,CURB-.112,(F1+ROAD)/2),(b-a,.224,F1-ROAD),'BEBDB2',caps=(False,True))
    box(((a+b)/2,CURB-.24,(F1+ROAD)/2-.007),(b-a-.032,.035,F1-ROAD-.014),BASE,
        caps=(False,True))
    # Asphalt overlays the two existing ground planes with 20/120 mm cover.
    # The white edge of island.apron.service remains entirely outside this bay.
    _plane((a,CURB,b,114.90),ROAD,'66696B')
    _plane((a,CURB,b,CURB+.211),ROAD+.001,'777B7C')
    _plane((a,CURB+.216,b,CURB+.295),ROAD+.002,'DCD9CC')
    _plane((a,114.524,b,114.594),ROAD+.002,'D9D6C9')
    for j in range(1,round((b-a)/1.2)):
        x=a+1.2*j
        _plane((x-.006,FRONT,x+.006,CURB),F1+.002,'686F6E')
        if j%6==1:
            box((x,CURB+.12,ROAD+.002),(.534,.192,.004),BASE,caps=(False,True))
            for i in range(11):
                p=x+(i-5)*.045
                _plane((p-.011,CURB+.056,p+.011,CURB+.181),ROAD+.005,'2F3334')
    for j in range(round((b-a)/7.2)):
        x=a+3.60+j*7.2
        _plane((x-1.2,114.089,x+1.2,114.159),ROAD+.002,'D2D1C6')
    start=a+.47
    for n,x in h.gates:
        # Allow front and centre doors to open at the parked ERGA EV.
        _rail(start,x-(5.37 if n==102 else 1.92))
        start=x+1.92
        for i in (-1,1):
            p=x+i*1.724
            _plane((p-.038,FRONT+.18,p+.038,CURB-.28),F1+.002,'EEE8D3')
            _plane((p-.038,CURB-.28,p+.038,CURB-.022),F1+.003,'D5AB4E')
    _rail(start,b-.47)
    for x in (a+2.22,b-2.22):
        _plane((x-.372,112.574,x+.941,112.774),ROAD+.003,'DDDCD0')
        kit.tri((x-1.2,112.674,ROAD+.003),(x-.372,112.248,ROAD+.003),
                (x-.372,113.10,ROAD+.003),'DDDCD0')
    if h is WING:
        from busgate_coach import coach
        coach(-388.70,112.38,ROAD,pi)


def build(h):
    from busgate_gate import gates
    _floor(h)
    _ceiling(h)
    _front(h)
    _curb(h)
    _seats(h)
    gates(h)
