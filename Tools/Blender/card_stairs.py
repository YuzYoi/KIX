"""Fixed steps and their visible and navigable landings. Distances in metres.

The north approach, green paired grips, breaks in the slope, limestone noses,
return at the bottom and stair placard are visible in the 2026 photographs:
https://ci159.com/kansai-airport-202605/  (IMG_1519, earlier stair photos)
https://kumonoue.hateblo.jp/entry/20260517kixnorthlounge
https://averylives.com/kansai-airport-north-lounge-jcb-review/
South switchback, elevator immediately to its right, and upper flight +X:
https://tooaruki.com/ab/27742/  (IMG_5960 and IMG_5963)
https://nicklee.tw/3238/kix-airside-lounge/  (airside-02)
https://b0y0.com/blog/articles/76 (2026 lettering)
Flights, exact riser count, pitch, turn widths and underside construction
are fitted to the 6.90 m storey, existing gate signs and arrivals escalators.
There is no powered step animation or passenger transfer in the walk routes.
"""
from math import ceil
import kit
from kit import batch, box, beam, block, quad, tube, walk, ramp, sign
from card_fit import (F2, F3, NORTH, SOUTH, BLACK, CHROME, CREAM, GLASS, GRIP,
                      SATIN, STEEL, WHITE, deck, panel, patch, screen, stop)

HALF = .955
GRAB = .795
CLEAR = 1.53
N_STEP, N_PAUSE = 4.06, 1.32
N_FOOT = round(NORTH.head+3*N_STEP+2*N_PAUSE,4)
S_TURN, S_LOW, S_EDGE = 117.80, 108.55, 115.65
MID = (F2+F3)*.5
STONE, FACE = 'BFBEB8','AEAEAA'
NOSING = 'metal:B1A896'
SLIP = '8B816F'
TOE = 'metal:818C92'


def paths():
    """The level changes are actual straight segments even on the switchback."""
    n = [(N_FOOT,NORTH.stair_y,F2)]
    for i in range(3):
        x=round(N_FOOT-i*(N_STEP+N_PAUSE)-N_STEP,4)
        z=round(F2+(F3-F2)*(i+1)/3,4)
        n.append((x,NORTH.stair_y,z))
        if i<2:
            n.append((round(x-N_PAUSE,4),NORTH.stair_y,z))
    s = [(SOUTH.head,S_LOW,F2),(S_TURN,S_LOW,MID),(116.65,S_LOW,MID),
         (116.65,SOUTH.stair_y,MID),(S_TURN,SOUTH.stair_y,MID),
         (SOUTH.head,SOUTH.stair_y,F3)]
    return n,s


def tactile(x,y,z,n=4,along_x=True):
    """Yellow warning tiles with actual raised round buttons and panel joints."""
    # One patch per full strip and a single detailed stud mesh shared by each
    # tile. The strips stay visible when their 16 mm ribs have culled.
    w,d=(.30,n*.30) if along_x else (n*.30,.30)
    panel(x-w/2,y-d/2,x+w/2,y+d/2,z,z+.003,'EAC13C',caps=(False,True))
    for i in range(n):
        t=(i-(n-1)/2)*.30
        p,q=(x,y+t) if along_x else (x+t,y)
        kit.duplicate('card.stair.tile',(p,q,z+.003),11)
        if i:
            if along_x:
                patch(p-.15,q-.151,p+.15,q-.149,z+.004,'B48D26')
            else:
                patch(p-.151,q-.15,p-.149,q+.15,z+.004,'B48D26')


def _tile():
    kit.prototype('card.stair.tile')
    for i in range(5):
        for j in range(5):
            x,y=(i-2)*.060,(j-2)*.060
            tube((x,y,0),(x,y,.0045),.011,'F5CF50',7,caps=(False,True))


def _flight(p,q,n):
    x,y,z=p
    u,v,h=q
    assert y==v and h>z and abs(h-z)<=abs(u-x)*.60
    d=1 if u>x else -1
    length=abs(u-x)
    pitch,rise=length/n,(h-z)/n
    grade=(h-z)/length
    ramp(x,y,z,u,v,h,CLEAR)
    def world(t,r,e):
        return x+d*t,y+r,z+e
    def skin(t,a,b,e,m,w=.873):
        vs=(world(t,-w,a),world(b,-w,e),world(b,w,e),world(t,w,a))
        quad(*vs[::d],m)
    # Half-step at each tangent places the true tread within 82.2 mm of
    # the continuous physics plane. On 2F only the host slab occupies z=0.
    for j in range(n+1):
        t=max(0.,(j-.5)*pitch)
        b=min(length,(j+.5)*pitch)
        k=rise*j
        if j:
            skin(t,k-rise,t,k-.015,FACE)
            skin(t,k-.015,t,k,NOSING)
            skin(t,k,t+.019,k,NOSING)
            skin(t+.019,k,t+.037,k,SLIP)
            skin(t+.037,k,t+.051,k,NOSING)
            skin(t+.051,k,t+.057,k,'888479')
            skin(t+.057,k,b,k,STONE)
        elif z!=F2:
            skin(t,k,b,k,STONE)
    # Three faces of the sloping carrier. A closed aluminium stringer
    # overlaps the tread ends but never intrudes on the handhold width.
    skin(length,h-z-.298,0.,-.298,WHITE,HALF)
    for s in (-1,1):
        r=s*HALF
        for a,b,m in ((-.298,-.282,STEEL),(-.282,.16,WHITE),(.16,.189,SATIN)):
            quad(world(0,r,a),world(length,r,h-z+a),world(length,r,h-z+b),
                 world(0,r,b),m)
        ri=s*.873
        quad(world(0,ri,-.096),world(length,ri,h-z-.096),world(length,ri,h-z+.189),
             world(0,ri,.189),SATIN)
        quad(world(0,r,.189),world(length,r,h-z+.189),
             world(length,ri,h-z+.189),world(0,ri,.189),SATIN)
        # Continuous dark glass shoe with a satin lip and slim stanchions.
        r=s*.911
        beam(world(.012,r,.208),world(length-.012,r,h-z+.208),.068,.046,TOE)
        count=ceil(length/1.37)
        for i in range(count):
            a,b=length*i/count+.004,length*(i+1)/count-.004
            quad(world(a,r,grade*a+.212),world(b,r,grade*b+.212),
                 world(b,r,grade*b+1.476),world(a,r,grade*a+1.476),GLASS)
        for i in range(count+1):
            t=.031+(length-.062)*i/count
            g=grade*t
            box(world(t,r,g+.803),(.052,.054,1.19),STEEL)
            box(world(t,r-s*.028,g+.803),(.021,.007,1.145),SATIN)
            for height in (.663,.929):
                tube(world(t,r-s*.018,g+height-.061),
                     world(t,s*GRAB,g+height-.018),.012,CHROME,7)
        for height in (.663,.929):
            tube(world(0,s*GRAB,height),world(length,s*GRAB,h-z+height),
                 .0215,GRIP,10)
        # Block each material edge at a horizontal landing. The first
        # 75 cm include the body radius and the first .24 m of rise.
        for t,k,j in ((0,z,1),(length,h,-1)):
            stop(x+d*t,y+s*(GRAB-.024),x+d*(t+j*.75),y+s*(HALF+.006),k)
    if z==F2:
        # A flush service enclosure under the low part is visible from
        # the public side aisle. At its end the carrier clears a 2 m adult.
        upto=length if h-z<2.7 else 4.69
        for s in (-1,1):
            r=s*(HALF-.012)
            t=.297/grade
            kit.tri(world(t,r,0),world(upto,r,0),world(upto,r,upto*grade-.296),WHITE)
            beam(world(.046,r,.041),world(upto,r,.041),.021,.082,STEEL)
            for j in range(1,5):
                a=j*.92
                b=a*grade-.31
                if b>.09:
                    box(world(a,r+s*.003,(b+.082)*.5),(.008,.006,b-.082),'939693')
        x0=x+d*(upto-.018)
        panel(x0-.018,y-HALF+.012,x0+.018,y+HALF-.012,z,z+upto*grade-.296,WHITE,
              caps=(False,False))
        stop(x+d*.75,y-HALF-.007,x+d*upto,y+HALF+.007,z)


def _return(x,y,z,d,*,short=False):
    """Level return and white contrast collar at the handrail end."""
    length=.36 if short else .495
    for s in (-1,1):
        r=y+s*GRAB
        end=x+length*d
        for k in (.663,.929):
            tube((x,r,z+k),(end,r,z+k),.0215,GRIP,10)
            tube((x+d*.092,r,z+k),(x+d*.158,r,z+k),.0226,CREAM,10,
                 caps=(False,False))
            tube((end,r,z+k+.004),(end,r,z+k-.118),.0215,GRIP,10)
        p=x+d*.172
        box((p,r,z+.451),(.024,.028,.898),STEEL,caps=(False,True))
        box((p,r,z+.013),(.086,.071,.026),SATIN,caps=(False,True))
        stop(x,y+s*(GRAB-.037),end+d*.024,y+s*(HALF+.005),z)


def _north_pause(p,q):
    x,y,z=p
    u,_,_=q
    deck(u,y-HALF,x,y+HALF,z,'floor:BEBEBB',.298)
    for s in (-1,1):
        r=y+s*.911
        box(((u+x)/2,r,z+.0925),(x-u,.080,.185),WHITE,caps=(False,True))
        box(((u+x)/2,r,z+.201),(x-u,.070,.032),TOE)
        quad((x,r,z+.214),(u,r,z+.214),(u,r,z+1.476),(x,r,z+1.476),GLASS)
        for k in (.663,.929):
            tube((x,y+s*GRAB,z+k),(u,y+s*GRAB,z+k),.0215,GRIP,10)
        stop(u,y+s*(GRAB-.024),x,y+s*(HALF+.006),z)


def _south_pause():
    """Switchback with a free turning circle and the photographed glass prow."""
    y=SOUTH.stair_y
    a,b=S_EDGE,S_TURN
    lo,hi=y-HALF,S_LOW+HALF
    deck(a,lo,b,hi,MID,'floor:BEBEBB',.385)
    screen((b-.06,lo+.055),(a+.059,lo+.055),MID,1.475,hand=-1)
    screen((a+.059,lo+.055),(a+.059,hi-.055),MID,1.475,hand=-1,
           post_a=False,post_b=False)
    screen((a+.059,hi-.055),(b-.06,hi-.055),MID,1.475,hand=-1)
    # A real central return protects the space between the two flights.
    screen((b-.06,y+HALF-.038),(b-.06,S_LOW-HALF+.038),MID,1.475,hand=1)
    for v in (lo+.159,hi-.159):
        tube((a+.160,v,MID+.663),(b-.352,v,MID+.663),.0215,GRIP,9)
    tube((a+.160,lo+.159,MID+.663),(a+.160,hi-.159,MID+.663),.0215,GRIP,9)
    for v in (y,S_LOW):
        _return(b,v,MID,-1,short=True)
    # The floor-level pier takes the load at the corner of the cantilever.
    x,v=a+.43,(lo+hi)*.5
    tube((x,v,F2+.070),(x,v,MID-.40),.146,SATIN,12,caps=(False,False))
    box((x,v,F2+.035),(.467,.467,.070),CHROME,caps=(False,True))
    box((x,v,MID-.434),(.457,.457,.098),STEEL,caps=(True,False))
    block(x-.236,v-.236,x+.236,v+.236,F2)


def _north():
    n,_=paths()
    batch('card.stair.north',122)
    for j,(a,b) in enumerate(zip(n,n[1:])):
        if j%2:
            _north_pause(a,b)
        else:
            _flight(a,b,14)
    _return(*n[0],1)
    _return(*n[-1],-1)
    tactile(N_FOOT+.726,NORTH.stair_y,F2)
    tactile(NORTH.head-.735,NORTH.stair_y,F3)
    # The leading pylon sits to the left when approaching gate 19.
    x,y=N_FOOT+.262,NORTH.stair_y-1.269
    _pylon(x,y,(1,0),'n')
    # A red extinguisher stands behind that pylon, beside the metal shoe.
    # https://kumonoue.hateblo.jp/entry/20260517kixnorthlounge
    # https://tatsuyayabuuchi.com/?p=10838
    # Its partly obscured base is fitted as the same tray seen by South.
    from card_lifts import extinguisher
    extinguisher(N_FOOT-.022,NORTH.stair_y-1.080,F2,(0,-1))
    kit.spot('cardNorthAccess','2F · 北侧信用卡贵宾厅入口',
             N_FOOT+4.25,NORTH.stair_y+2.07,F2,-109,6)


def _pylon(x,y,n,tag):
    a,b=n
    w,d=(.178,.527) if a else (.527,.178)
    box((x,y,F2+.040),(w+.105,d+.105,.08),CHROME,caps=(False,True))
    box((x,y,F2+1.226),(w,d,2.292),'231F23',caps=(False,True))
    sign((x+a*.093,y+b*.093,F2+1.302),.501,2.119,n,'card_panel_access_'+tag)
    block(x-w*.5-.054,y-d*.5-.054,x+w*.5+.054,y+d*.5+.054,F2)


def _south():
    _,s=paths()
    batch('card.stair.south',122)
    _flight(*s[:2],21)
    _flight(*s[-2:],21)
    _return(*s[0],1)
    _return(*s[-1],1)
    _south_pause()
    tactile(SOUTH.head+.723,S_LOW,F2)
    tactile(SOUTH.head+.725,SOUTH.stair_y,F3)
    _pylon(123.93,105.00,(0,-1),'s')
    kit.spot('cardSouthAccess','2F · 南侧会员贵宾厅入口',
             123.00,101.22,F2,32,5)


def build():
    _tile()
    _north()
    _south()
