"""Fittings for T2's apron walk.

* https://www.iitxs.com/travel/59561 (May 2025, DSC04258, 261, 263 and
  266). 94: a glazed inner pair, white blade, covered equipment and power
  risers. 91 and 90: covered Peach scanners, low kerb, bare steel,
  stanchions, duct throats and a blue arrow above the next passage.
* https://shushu172.com/kix-2nd-departure/ (Chunqiu006-008) gives the
  contrasting blue international portal, zinc roof deck, roll-down
  shutter box and metal return grilles.
* https://travel.watch.impress.co.jp/docs/news/1039976.html (91) shows
  the curtain glazing, corrugated metal and outboard canopy of door 81.
The outer door and inner doors are separate. Location, section, width,
the distribution of details at other gates and unused bays are estimated.
No aircraft positions or real-time gate allocations are implied.
"""
from math import cos, sin, pi
import kit
from kit import box,beam,tube,quad,sign
from t2_geometry import S,FRAME,SILVER,STEEL,EDGE,GLASS

PANEL='wall:E5E5E0'
RISER='metal:777C7F'


def vestibule(blue):
    tone='234887' if blue else 'E3E3DF'
    # A small inner reveal. Leave the wall of windows at the outside,
    # with centre doors seen in the passenger pictures from the corridor.
    for s in (-1,1):
        box((s*1.108,.754,1.315),(.135,1.251,2.63),PANEL,caps=(False,True))
        box((s*2.528,1.376,1.389),(2.956,.156,2.778),PANEL,caps=(False,True))
        box((s*2.525,1.47,.082),(2.964,.036,.164),STEEL,caps=(False,True))
        box((s*1.106,1.476,1.233),(.12,.054,2.466),tone,caps=(False,True))
        x=s*.515
        for u in (-.47,.47):
            box((x+u,1.36,1.209),(.083,.105,2.418),FRAME,caps=(False,True))
        for z,h in ((.122,.244),(2.321,.192)):
            box((x,1.36,z),(.857,.094,h),FRAME)
        quad((x+.431,1.36,.241),(x-.431,1.36,.241),
             (x-.431,1.36,2.242),(x+.431,1.36,2.242),GLASS)
        box((s*.136,1.445,1.104),(.062,.059,.261),EDGE)
        tube((s*.136,1.49,1.021),(s*.136,1.49,1.203),.02,SILVER,7)
        # An earthed run and an access reader beside each return.
        x=s*1.643
        box((x,1.476,1.201),(.127,.079,.198),STEEL)
        box((x,1.522,1.208),(.104,.023,.156),'353C42')
        for j in range(4):
            box((x,1.538,1.169+j*.026),(.075,.01,.011),'A6AFAC')
        for j in range(3):
            u=x+s*(.048*j)
            v=s*(2.671-.068*j)
            z=2.635+.116*j
            tube((u,1.481,1.291),(u,1.481,z),.014,RISER,6,caps=(False,False))
            tube((u,1.481,z),(v,1.481,z),.014,RISER,6,caps=(False,False))
            tube((v,1.481,z),(v,1.481,3.418),.014,RISER,6,caps=(False,False))
        for z in (1.557,2.199,2.472):
            box((x+s*.05,1.486,z),(.184,.049,.028),STEEL)
        # Visible guide rails on the concrete plinth.
        box((s*3.663,1.482,1.734),(.116,.139,3.468),FRAME,caps=(False,True))
    box((1.301,1.49,2.485),(.559,.083,.439),tone)
    box((0,1.368,2.478),(2.138,.255,.124),tone)
    box((0,.757,2.659),(2.157,1.216,.236),PANEL)
    box((0,1.426,2.663),(2.168,.053,.248),PANEL)
    # Continue the reveal to the steel head. A projecting closed roller
    # cassette above the door is not a passenger information screen.
    box((0,1.374,3.11),(8.021,.134,.676),PANEL)
    box((0,.697,3.421),(8.002,1.397,.124),FRAME)
    for s in (-1,1):
        box((s*3.955,.704,1.713),(.118,1.372,3.426),PANEL,caps=(False,True))
    box((0,1.462,2.68),(.432,.109,.211),EDGE)
    sign((0,1.522,2.68),.404,.168,S,'t2_lit_escape')
    box((0,1.517,3.403),(3.524,.408,.254),FRAME)
    box((0,1.721,3.324),(3.449,.039,.039),EDGE)


def shroud(warm):
    # A gathered cover over a card reader on a wheeled pink trolley.
    for x in (-.212,.212):
        for y in (-.183,.183):
            tube((x-.033,y,.055),(x+.033,y,.055),.055,EDGE,7)
    box((0,0,.239),(.536,.445,.288),'A33476')
    box((0,0,.127),(.462,.408,.067),'872F65')
    n=24
    v=[]
    for j,(z,w,d,k) in enumerate(((.279,.34,.291,1.),(.469,.339,.283,.86),
            (.908,.327,.245,.73),(1.331,.293,.228,.51),(1.395,.262,.207,.36))):
        for i in range(n):
            t=2*pi*i/n
            def square(a):return (1 if a>=0 else -1)*abs(a)**.39
            r=1+.074*k*cos(8*t+j*.69)+.058*k*cos(5*t-j*.47)
            v.append((w*r*square(cos(t)),d*r*square(sin(t)),z+.044*k*sin(3*t-j*.84)))
    faces=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
           for j in range(4) for i in range(n)]
    faces.append(tuple(range(n*4,n*5)))
    kit.cur.add(v,faces,'BA8C6C' if warm else 'B4B8BE',4*n)


def ac():
    # Suspended blower, brace, discharge pipes and ribbed return cassette.
    box((0,0,3.487),(1.67,.762,.427),'D0D0C8')
    box((0,.386,3.475),(1.534,.024,.229),'5C6366')
    for j in range(4):
        box((0,.412,3.394+.054*j),(1.487,.064,.023),FRAME)
    for s in (-1,1):
        x=.661*s
        box((x,0,3.812),(.048,.057,.674),STEEL)
        beam((x,.344,3.664),(x,-.377,4.117),.044,.042,STEEL)
        p=(s*.482,.329,3.362)
        q=(s*.591,.694,3.126)
        t=(s*.773,1.413,2.538)
        u=(s*.782,1.456,2.503)
        tube(p,q,.093,SILVER,9)
        tube(q,t,.091,FRAME,9,caps=(False,True))
        tube(t,u,.094,'42474B',9)
        tube((s*.528,.488,3.246),(s*.54,.534,3.216),.101,STEEL,9)


def section(length,span):
    """Short-range repetitions independent of the long-distance fixtures."""
    a=length*.5
    # Folded steel ribs underside, main round duct and slotted cable tray.
    for j in range(3):
        u=-a+(j+.5)*length/3
        box((0,u,4.247),(span-.34,.069,.114),'metal:B4B9B9',caps=(True,False))
    x=1.956
    tube((x,-a,3.727),(x,a,3.727),.143,'metal:ACB4B6',9,caps=(False,False))
    tube((x,.041,3.727),(x,.079,3.727),.151,STEEL,9)
    for side in (-1,1):
        box((x+side*.161,.06,3.907),(.017,.039,.573),STEEL)
    box((x,.06,3.569),(.37,.053,.031),STEEL)
    for u in (-2.333,-2.791):
        box((u,0,3.755),(.032,length,.113),RISER)
    for j in range(6):
        box((-2.563,-a+.337+j*length/6,3.709),(.435,.054,.029),STEEL)


def edge():
    # White steel H section over the continuous cast kerb. Run the web
    # and flange up to the roof deck between the low exposed ribs.
    box((0,.239,2.396),(.058,.242,3.828),PROFILE)
    box((0,.361,2.398),(.177,.036,3.824),FRAME)
    box((0,.211,.245),(.266,.339,.49),STEEL,caps=(False,True))
    box((0,.396,.491),(.295,.13,.084),SILVER)


PROFILE='metal:C4C9CA'
