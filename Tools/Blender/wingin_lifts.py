"""Two-level passenger lifts on the departure side of the six AGT stops.

Nomura, Airport Review 90, p.145 §5 (link in wingin.py) explicitly gives
escalators and lifts at each station. The 2025 T1 passenger plan confirms
both main stations and the North Wing. The 2024 passenger map shows
South Midway opposite G28 and South Final between G36 and G37. Older
images corroborate the lift symbols, not the former gate numbering.
https://fooddiversity.today/wp-content/uploads/2015/12/Screenshot-2025-06-02-at-12.06.55.png
https://fooddiversity.today/wp-content/uploads/2015/12/Screenshot-2025-06-02-at-12.07.05.png
https://note.com/ku_ji_/n/nbd6355841180
https://assets.st-note.com/img/1723427628979-7QHMTQjzNk.png
https://torihikolife.com/wp-content/uploads/2020/03/B28040DD-E8E3-46F5-936D-C3B3ED3BD48A.jpg
https://rtwtabizuki.com/airportlounge/39679/
https://www.fujitec.co.jp/project/634
References/02_Engineering/07_Fujitec_T1.pdf p.2, upper left: typical
original glazed KIX wing lift, red liner, pale centre doors, exposed
head, call panel on the right. Individual shafts, dimensions, handing,
and local finishes are fitted, not a survey. The simulation puts most
lifts at the free end of each platform to keep the stair, arrival
partitions, guideways and existing passenger routes clear.
"""
import kit
from kit import block, box, quad, sign, tube
from airside import F, U, STAIR_Y, STOPS
from wingin import STEEL, ALLOY, SEAL, MIST, GLASS

R = 1.15
PANEL = 'metal:C9CDD1'
RED = 'metal:9B343A'
SHADOW = '27343C'


def _front(nx,ny):
    """One closed landing with a recessed sill, rubbed steel and a call strip."""
    def p(w,d,z):
        return nx*(R+d)-ny*w,ny*(R+d)+nx*w,z
    def part(w,d,z,a,b,h,mat):
        box(p(w,d,z),(b,a,h) if nx else (a,b,h),mat)
    # The two leaves meet at a compression strip within a folded reveal.
    part(0,-.075,1.142,1.18,.044,2.284,SHADOW)
    for s in (-1,1):
        part(s*.271,-.038,1.064,.533,.036,2.094,PANEL)
        part(s*.551,-.018,1.068,.019,.068,2.127,SEAL)
        part(s*.589,.003,1.155,.061,.092,2.31,STEEL)
        part(s*.601,.045,1.155,.016,.013,2.31,ALLOY)
    part(0,.004,2.21,1.13,.088,.20,STEEL)
    part(0,.019,.009,1.117,.19,.018,ALLOY)
    for d in (-.014,.022,.058):
        part(0,d,.019,1.096,.009,.003,SEAL)
    # Header/canopy and a pair of armoured luminaires facing the sill.
    part(0,-.015,2.353,2.244,.211,.087,ALLOY)
    for s in (-1,1):
        part(s*.81,.056,2.305,.281,.054,.011,'light:F7F5E2')
        part(s*.846,-.086,1.153,.446,.036,2.306,RED)
        pts=(p(s*.622,-.004,.041),p(s*1.068,-.004,.041),
             p(s*1.068,-.004,2.305),p(s*.622,-.004,2.305))
        quad(*pts[::s],GLASS)
        part(s*.845,.002,.058,.448,.061,.116,ALLOY)
    # Same four-language, enamel passenger-lift symbol as the terminal.
    part(-.831,.014,1.545,.294,.027,.322,SHADOW)
    sign(p(-.831,.029,1.545),.28,.308,(nx,ny),'service_panel_lift')
    part(.746,.019,1.338,.135,.054,.89,STEEL)
    part(.746,.05,1.342,.104,.012,.835,SHADOW)
    for z in (1.064,1.511):
        tube(p(.746,.054,z),p(.746,.064,z),.037,PANEL,12)
        tube(p(.746,.064,z),p(.746,.068,z),.026,'light:92CFAD',10)
    for i in range(3):
        part(.746,.058,1.647+.018*i,.057,.008,.007,ALLOY)


def _case(nx,ny,top):
    """Clear side panels, a red car skirt and a steel hoist head."""
    for s in (-1,1):
        for t in (-1,1):
            box((s*(R-.04),t*(R-.04),top/2),(.08,.08,top),ALLOY)
    for a,b in ((1,0),(-1,0),(0,1),(0,-1)):
        def p(w,d,z):
            return a*(R+d)-b*w,b*(R+d)+a*w,z
        def band(d,z,h,m):
            box(p(0,d,z),(.092,2.14,h) if a else (2.14,.092,h),m)
        front=(a,b)==(nx,ny)
        if not front:
            band(-.032,.057,.114,ALLOY)
            band(-.105,1.176,2.179,RED if (a,b)!=(-nx,-ny) else MIST)
            band(-.032,2.307,.084,STEEL)
            for w in (-.741,.741):
                box(p(w,-.049,1.184),(.044,.044,2.144),SEAL)
        start=2.397 if front else .109
        quad(p(-1.07,-.009,start),p(1.07,-.009,start),
             p(1.07,-.009,top-.087),p(-1.07,-.009,top-.087),GLASS)
        band(-.037,top-.045,.09,STEEL)
        if top>4:
            band(-.037,3.873,.054,STEEL)
    box((0,0,2.31),(2.038,2.038,.139),ALLOY)
    for s in (-1,1):
        box((s*.68,0,2.438),(.093,1.922,.115),STEEL)
        box((s*.73,-.823,top-.282),(.09,.135,.41),SEAL)
        tube((s*.66,-.789,top-.256),(s*.803,-.789,top-.256),.139,ALLOY,12)
        for w in (-.92,-.65):
            tube((s*.73,w,2.38),(s*.73,w,top-.246),.013,SEAL,5,caps=(False,False))
    box((0,-.789,top-.12),(1.77,.207,.082),ALLOY)
    box((0,0,top-.05),(2.14,2.14,.10),SHADOW)
    _front(nx,ny)


def _station(side,i,drawn):
    # Two occupied islands of seating at each tip leave different openings.
    south_tip = side>0 and i==2
    offset=16.45 if i!=2 else 15.90 if south_tip else 10.92
    x=side*(STOPS[i]+offset)
    tag=('N' if side<0 else 'S')+str(i)
    name=('北' if side<0 else '南')+'翼'+('本馆站','中间站','先端站')[i]
    ends=[]
    for z,dx,dy in ((F,1,0) if south_tip else (F,0,1),(U,-side,0)):
        k='wingin.lift.'+('base' if z==F else 'top')+str(dx)
        if k not in drawn:
            kit.prototype(k)
            _case(dx,dy,5.55 if z==F else 2.986)
            drawn.add(k)
        kit.duplicate(k,(x,STAIR_Y,z),112)
        # The lower and upper lintels skirt existing ceiling strips.
        kit.batch('wingin.lift.cap.'+tag+('.2' if z==F else '.3'),68)
        if z==F:
            for a,b in ((STAIR_Y-R,90.052),(90.188,STAIR_Y+R)):
                box((x,(a+b)/2,F+5.6775),(2*R,b-a,.255),ALLOY,caps=(False,False))
        else:
            head=side*(STOPS[i]+15.9)
            for a,b in ((x-R,min(x+R,head-.046)),(max(x-R,head+.046),x+R)):
                if a<b:
                    box(((a+b)/2,STAIR_Y,U+3.028),(b-a,2*R,.084),ALLOY,caps=(False,False))
        block(x-R+min(dx*.102,0),STAIR_Y-R+min(dy*.102,0),
              x+R+max(dx*.102,0),STAIR_Y+R+max(dy*.102,0),z)
        ends.append([x+dx*(R+1),STAIR_Y+dy*(R+1),z,90*dx,-3])
    kit.world.setdefault('elevators',[]).append(['winginLift'+tag,name,*ends])


def build():
    drawn=set()
    for side in (-1,1):
        for i in range(3):
            _station(side,i,drawn)
