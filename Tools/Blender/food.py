"""T1 landside dining, 2F. Operating reference 2026-08-13.

https://assets.kansai-airports.co.jp/8bac804b-t1newshops.pdf#page=3
Same file p.5: common food court behind ANA, two mouths off the check-in
hall and the independent restaurant terraces in the public gallery. The
terraces are not an extra row of shops inside the airside plaza.
https://www.kansai-airport.or.jp/t1renovation/assets/img/phase3.pdf#page=2
https://www.kansai-airport.or.jp/t1renovation/new_shop.html
https://www.ana.co.jp/ja/jp/guide/prepare/airport-guide/domestic/kix/
References/04_Station/ANA_Domestic/01_ana_8.jpg; the two portals are
fitted to the existing ANA bank, not to an international-side shop plan.
Photos of the second entrance and warm railway-side seating band:
https://kaigai-note.com/kansai-airport-terminal1-map/ (first posted Aug 12)
https://saitoshika-west.com/blog-entry-8334.html IMG_7660 through IMG_7669.
https://www.favy.jp/topics/34734 shows the later 551 corner and south return.

The airport dining records d074–078, d091, d094 and d108 in food_brands
and the following August 2026 visits support the eight public food units.
No daily opening log is inferred for those exact hours.
https://tabelog.com/osaka/A2705/A270503/27132425/dtlrvwlst/B532949380/
https://tabelog.com/osaka/A2705/A270503/27132291/dtlrvwlst/B534523830/
https://tabelog.com/osaka/A2705/A270503/27009864/dtlrvwlst/B537812540/
https://tabelog.com/osaka/A2705/A270503/27015673/dtlrvwlst/B534985587/
https://tabelog.com/osaka/A2705/A270503/27132109/dtlrvwlst/B533093422/
https://tabelog.com/osaka/A2705/A270503/27140275/dtlrvwlst/B534070714/
https://tabelog.com/osaka/A2705/A270503/27141533/dtlrvwlst/B532949569/
https://tabelog.com/osaka/A2705/A270503/27148048/dtlrvwlst/B537812022/

The north passage (food_north.py) opens through ten half-bays of the
2F Canyon. The public clinic lobby is separate from the dining hall.
Fitted limits: both y=18 thresholds continue the domestic deck. The first
room stops at y=29.68 to clear the ingress shaft x=39.60…46.80 y>=29.89769.
The dimensioned structural grid and floor levels are inherited. Shell
depths, ceiling heights, seat counts, colours and kit are estimates.
"""
from kit import spot
from terminal import F2
import food_shell
import food_stores
import food_seating
import food_north


def build():
    food_shell.build()
    food_stores.build()
    food_seating.build()
    spot('foodStreet','2F · 美食街',38.62,24.93,F2,77,-1)
    spot('foodDining','2F · 共享用餐区',57.83,27.27,F2,2,1)
    spot('foodSouth','2F · 美食街南口',79.51,19.71,F2,20,.5)
    food_north.build()
