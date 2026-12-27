"""T1 international departure lounges above gates 19 and 22/23, August 2026.

NORTH LOUNGE opened on 1 April 2026. Its operator specifies 318 m² and
105 seats, a work area and a relaxation area. The airport's card lounge
guide and issuer put the 2F approach just *before* gate 19. The dedicated
inauguration map supersedes the general floor guide for this doorway.
https://assets.kansai-airports.co.jp/7cee9654-e_260304_pressrelease_northlounge.pdf
https://prtimes.jp/main/html/rd/p/000000369.000045236.html
https://www.kansai-airport.or.jp/service/lounge/credit-card
https://www.cr.mufg.jp/member/lounge/kansai/index.html
https://www.cr.mufg.jp/member/service/leisure/travel/lounge/kansai.html

SOUTH LOUNGE is the renamed airside membership lounge. The service is
distinct from North's credit-card product and the KIX airline lounges.
The old Rokko / Kongo / Annex-Rokko names are absent here.
https://www.kansai-airport.or.jp/service/lounge/gbc-membership
https://www.kansai-airport.or.jp/spot/17241
https://en.dragonpass.com.cn/lounge/417213

True metric reference is the host's apron-side structure, the 6.9 m
difference in finished floors, and the existing gate_layout positions.
Upper-level north footprint is constrained by published area. South's
outline and 130 seats use pre-rename material checked against new photos.
None of the internal dimensions, landing offsets, sight lines or stair
riser counts is a survey. See the associated modules for photo sources.
The decks lie outside the secure international arrivals corridor. Both
entrances remain reachable on foot without any simulated lift movement.
"""
from card_fit import NORTH, SOUTH, LAND, F3
import card_stairs
import card_shell
import card_lifts
import card_entry
import card_north
import card_south


def build():
    card_stairs.build()
    card_shell.build()
    card_lifts.build()
    card_entry.build()
    card_north.build(NORTH.span[0],LAND,F3)
    card_south.build(SOUTH.span[0],LAND,F3)
