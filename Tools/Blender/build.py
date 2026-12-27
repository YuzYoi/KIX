"""blender -b -t 6 --factory-startup --python-exit-code 1 -P Tools/Blender/build.py"""
import sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import fleet, jetways, exterior
import kit, station, terminal, canyon_details, departures, immigration, airside
import retail, wing_details, island, horizon, meeting, arrivals, arcade, lift, greenery, clearance
import curb, wing_stops, food, busgate
import domestic, wingin, ingress, reclaim, amenities, lounge, card, roadstock, t2, aeroplaza, transfers
# Architectural walkthrough. Keep the passenger studies in their source file.
# Excluding them before export also removes their collision boxes, mirrored
# silhouettes, occlusion, and indirect shadows from the generated scene.
for section in (station, terminal, canyon_details, departures, immigration, airside,
                retail, wing_details, island, exterior, fleet, jetways, horizon, meeting, arrivals,
                arcade, lift, greenery, domestic, wingin, ingress, reclaim, amenities, lounge, card,
                roadstock, aeroplaza, t2, curb, wing_stops, food, busgate, clearance, transfers):
    floors,ramps=len(kit.world['walk']),len(kit.world['ramp'])
    section.build()
    # Bill the floor, not its enclosing rectangle, to its owning concourse.
    # Stacked arrivals, departures and street levels can share the same XY.
    end,top=len(kit.world['walk']),len(kit.world['ramp'])
    if end>floors or top>ramps:
        kit.world.setdefault('districts',[]).append([section.__name__,floors,end,ramps,top])
kit.world['fleet']={**fleet.stands(),20:island.stand()}
kit.world['traffic']=fleet.traffic_specs()
# The dated board assigns a subset of gates. Empty gates get a folded bridge.
board={row['gate']:row['flight'] for row in kit.world['flights']['departures'] if row['gate']}
if board!={g:aircraft['flight'] for g,aircraft in kit.world['fleet'].items()}:
    raise ValueError("Apron and historical gate assignments disagree")
# Existing keyboard shortcuts, saved camera IDs and photo scripts are stable.
first="station bridge canyon hall overlook security shops gate20 north south shuttle arrivals arcade tower".split()
order={key:i for i,key in enumerate(first)}
kit.world["spots"].sort(key=lambda spot:order.get(spot[0],len(first)))
assert [s[0] for s in kit.world["spots"][:len(first)]]==first
import forecourt
forecourt.lettering()
kit.export(here.parents[1]/'Assets')
