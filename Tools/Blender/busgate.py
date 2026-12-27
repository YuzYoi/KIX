"""T1 international bus lounges, fixed to the project's 13 Aug 2026 snapshot.

The airport and ANA place 101–103 by G15, in the landside half of the wing
between G15/G16.  ANA draws the lift on 2F but labels it "3F⇒1F".  Follow
the airport's gate-side approach, without linking the sterile 3F arrivals.
https://www.kansai-airport.or.jp/faq/661
https://www.ana.co.jp/ja/jp/guide/prepare/airport-guide/international/kix/
References/04_Station/ANA_International/01_jalt_47.png

Look north from G19 in the first photograph. The 104,105 down arrow, blue
1F board and red glazed core are on the apron side before G18. The distant
sign continues to 101–103. The temporary construction hoarding is excluded.
The second photo set still shows 101–105 on 2F in spring 2026. Use the third
source for the approximate scale relative to bridge roots 18 and 19 only.
https://winningtravel.co.jp/archives/1700
https://winningtravel.co.jp/wts/wp-content/uploads/2024/01/IMG_7526.jpg
https://kumonoue.hateblo.jp/entry/20260517kixnorthlounge
https://prtimes.jp/main/html/rd/p/000000406.000045236.html
https://fooddiversity.today/wp-content/uploads/2015/12/Screenshot-2025-06-02-at-12.06.55.png
The 2025 map's single escalator icon at u~293 falls at x~−168.47
between G18/G19 bridge pivots (u=265/601); the August 2026 map gives
~−169.7. This places the escalator run, not a precise landing survey.

The airport facilities survey lists two 1F bus lounges independently.
The 28 March 2026 historical entry for GK51 lists KIX departure gate 104.
No flight at 105 was verified independently. Listings for arrivals at a
different airport's gate 105 are not evidence for a KIX departure.
https://johokotu.seesaa.net/article/149720940.html
https://www.flightera.net/en/flight/Jetstar+Japan-Osaka-Taipei/GK51

Both entrances are permanent wayfinding destinations in this reconstruction.
No bus departure is assigned in Assets/Source/Flights.json at 14:22 JST.
The architecture below the two openings is inferred: footprints on the
14.4 m grid, queue and gate order, glazing, furniture and lay-by positions
are not as-built measurements. 1990 KAN_DW_122/123 show the original wing
structure only. Coordinates are metres, +X south, +Y out to the front apron.
"""
from dataclasses import dataclass
import kit
from terminal import F1, F2


@dataclass(frozen=True)
class Lounge:
    name: str
    left: float
    right: float
    top: float               # x at the upper comb
    axis: float              # y centre of the paired stair / escalator well
    gates: tuple             # (number, x) on the 1F frontage
    face: int                # lift opens along this sign of Y

    @property
    def bottom(self):
        return round(self.top-14.4, 4)

    @property
    def opening(self):
        return (self.bottom, self.axis-2.20, self.top, self.axis+2.20)

    @property
    def lift(self):
        return self.top+4.55, self.axis

    @property
    def tag(self):
        return str(self.gates[0][0])


WING = Lounge('wing', -417.60, -360., -388.8, 92.60,
              ((101, -408.), (102, -388.8), (103, -369.6)), 1)
MAIN = Lounge('main', -187.20, -136.8, -162.504, 106.43,
              ((104, -182.4), (105, -145.2)), -1)
HALLS = (WING, MAIN)


def remainder(bounds, holes):
    """Disjoint open slab rectangles. Shared by the collision and the mesh."""
    spans = [bounds]
    for l, b, r, t in holes:
        out = []
        for x, y, u, v in spans:
            p, q, i, j = max(l, x), max(b, y), min(r, u), min(t, v)
            if i-p < 1.e-6 or j-q < 1.e-6:
                out.append((x, y, u, v))
                continue
            if p-x > 1.e-6: out.append((x, y, p, v))
            if u-i > 1.e-6: out.append((i, y, u, v))
            if q-y > 1.e-6: out.append((p, y, i, q))
            if v-j > 1.e-6: out.append((p, j, i, v))
        spans = out
    return spans


def deck(a, b):
    """Called in airside.shell, retaining its existing material and batch."""
    left, right = sorted((a, b))
    for x, y, u, v in remainder((left,80.,right,111.5), (h.opening for h in HALLS)):
        kit.box(((x+u)/2,(y+v)/2,F2-.34), (u-x,v-y,.68), 'floor:E4C8A0')


def fascia(a, b):
    """Only the solid lower spandrel is replaced at the two glazed bays."""
    left, right = sorted((a, b))
    for x, _, u, _ in remainder((left,0.,right,1.), ((h.left,0.,h.right,1.) for h in HALLS)):
        kit.continuous_x(((x+u)/2,111.18,F2-3.785), (u-x,.48,6.21), '87939A')


def promenade():
    for rect in remainder((-835.6,80.,835.6,110.43), (h.opening for h in HALLS)):
        kit.walk(*rect, F2)


def build():
    import busgate_hall
    import busgate_access
    for hall in HALLS:
        busgate_hall.build(hall)
        busgate_access.build(hall)
    for args in (
            ('busgateEntry','15号口旁 · 下至101–103',-379.3,99.45,F2,-120,-3),
            ('busgateHall','国际线巴士候机厅',-405.8,95.76,F1,65,-2),
            ('busgate103','巴士登机口 103',-370.2,97.6,F1,5,0),
            ('busgateMain','18号口旁 · 下至104、105',-151.7,101.85,F2,-68,-2),
            ('busgate105','巴士登机口 105',-150.0,96.15,F1,29,0),
            ('busgateCoach','102号口 · 南海摆渡车',-395.57,108.79,F1,46,-2)):
        kit.spot(*args)
