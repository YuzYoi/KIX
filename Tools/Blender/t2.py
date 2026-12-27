"""Terminal 2 passenger walkthrough, 13 August 2026 JST.

The existing visit clock and T1-only schedule are authoritative. No live
flights or airfield operations are changed here. The original domestic hall
has reopened, including two food tenants. The remaining two open in October.
https://www.kansai-airports.co.jp/news/j-260303-pressrelease-t2open/
https://www.kansai-airports.co.jp/en/news/e-260401-pressrelease-t2open/
https://prtimes.jp/main/html/rd/p/000000418.000045236.html
For international handling use the airline moves (including Spring), not
the older two-airline FAQ. https://www.kansai-airport.or.jp/notices/3054
The local reference frame is the same as T1. At this end of the island,
+X is left on the published passenger plan and +Y points down the plan.
Room and bus offsets are estimates. See the individual sections for source
photos, evidence dates and which dimensions are fitted.
"""
import kit
import t2_arrivals
import t2_domestic
import t2_international
import t2_shell
import t2_curb
import t2_walkway
from t2_geometry import F


def _locations():
    # These poses share one foot position between a standing visitor
    # and the lower avatar eye. Leave room for the top of each stop blade.
    kit.spot('t2Shuttle','T2 · 国内楼前下车',*t2_curb.DROP,162,3)
    kit.spot('t2Domestic','T2 · 国内值机',761.65,-929.861,F,117,1)
    kit.spot('t2Lounge','T2 · 国内候机',822.,-918.,F,203,0)
    kit.spot('t2DomesticBags','T2 · 国内行李提取',835.5,-1021.,F,221,-6)
    kit.spot('t2International','T2 · 国际值机',670.4,-1034.,F,200,0)
    kit.spot('t2DutyFree','T2 · 出境免税区',524.,-1010.,F,240,-4)
    kit.spot('t2Gate','T2 · 步行登机廊',874.7,-941.8,F,130,0)
    kit.spot('t2Border','T2 · 入境检查',538.,-922.,F+5.,-90,-1)
    kit.spot('t2Bags','T2 · 国际行李提取',527.,-936.,F,162,-1)
    kit.spot('t2Arrivals','T2 · 国际到达',583.,-920.,F,-127,1)
    kit.spot('t2ReturnD','T2 · 国际值机楼前回程',*t2_curb.RETURN_D,-85,8)
    kit.spot('t2ReturnE','T2 · 国际到达口前回程',*t2_curb.RETURN_E,42,12)
    kit.world['t2Shuttle']=dict(drop=t2_curb.DROP,checkin=t2_curb.RETURN_D,
                                arrivals=t2_curb.RETURN_E)
    kit.world['t2Gates']=[dict(gate=key,center=[x,y,F]) for key,x,y in t2_walkway.positions()]
    # Same centre + extent convention as control.py. The public-map copy
    # includes the returns. The scale model at the tower retains its outline.
    bounds=[(750,-1059,861,-995),(750,-995,840,-870),(851,-995,861,-870),
            (750,-870,861,-828),(840,-949,851,-943),(592,-1063,735,-1022),
            (588,-1038.5,592,-1029.5),(462,-1063,588,-990),
            (502,-990,588,-910),(438,-1092,882,-1080),(438,-1080,448,-989),
            (872,-1080,882,-824)]
    bounds.extend((x-2.5,-1080,x+2.5,-1059 if x==t2_shell.DOM_BACK else -1063)
                  for x in (*t2_shell.INT_DOORS,t2_shell.DOM_BACK))
    bounds.extend((861,y-2.5,872,y+2.5) for y in t2_shell.DOM_LINKS)
    bounds.extend((448,y-2.5,462,y+2.5) for y in (-1027,-993.5))
    kit.world.setdefault('siteMap',{})['t2']=[[(a+c)*.5,(b+d)*.5,c-a,d-b] for a,b,c,d in bounds]


def build():
    t2_shell.build()
    t2_domestic.build()
    t2_international.build()
    t2_arrivals.build()
    t2_walkway.build()
    t2_curb.build()
    _locations()
