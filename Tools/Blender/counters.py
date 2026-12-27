"""Passenger-facing check-in displays. Shared by Blender, Cook and QA.

Each row is seen from the curb towards security, not in camera left-to-right
order. The airline/island assignments come from the dated KIX departure log.
These particular desks and service mixes are a reconstruction, not a second
source of gate, route, opening time or seat-availability data.

The ANA international desks are at D or E, the JAL service at C/D/E:
https://www.ana.co.jp/ja/jp/guide/prepare/airport-guide/international/kix/
https://www.jal.co.jp/jp/ja/inter/airport/kix/info/
These service identities do not imply an extra flight on the dated FIDS.
CX at E18/19 and the adjacent, separate luminous number plates:
https://ameblo.jp/m-tockychan/entry-12951390698.html
C25–28: https://cebu-oh.com/blg/local/2024/10/photo/IMG_0674.jpg
F15: https://ameblo.jp/ryocolatesundae/entry-12874496930.html
F20–21: https://4travel.jp/travelogue/11949961#photo_84621500
The second photograph supplies the layout only. The two flights in
these sources are not simultaneous; F16–19 have no confirmed panel.
F25–28: https://joecoolhawaii.blog.jp/archives/1082685006.html
"""

# Current installation count (224 since August 2025):
# https://www.kansai-airports.co.jp/en/business/airlinepartners/
# Fixed counts and airline panels are separate. This is the signage
# allocation per side; logos at a common-use island outlive check-in.
TOWER={
    'A':(('UO','TW'),('TW',)),
    'B':(('BX',),('VJ','PR')),
    'C':(('GK',),('MU',)),
    'D':(('CI','NH','JL'),('JL','NH')),
    'E':(('JX','JL'),('CX','CZ')),
    'F':(('SC','ZH'),('CA','HX')),
    'G':(('HO','WE'),('TR',)),
    'H':(('LJ',),('ZE','LJ')),
}

# Adjacent positions at one carrier can share a branded image, as in the
# photos. No synthetic counter numbers, route, date or ticket data on the TVs.
# '-' is a powered-down TV. The self-service row has separate user terminals.
_ROWS={
    'A':(
        'TW TW_route TW_route TW - - - - - - - - - -',
        '- - TW TW_route TW_route TW - - - - - - - -'),
    'B':(
        'BX_timetable BX_notice BX_intl_notice BX BX_bag - - - - - - - - -',
        'VJ_sky VJ VJ VJ - - - - - - - - - -'),
    'C':(
        'GK GK GK_route - - - - - - - - - - -',
        'SBD_insert SBD_C SBD_C SBD_scan - - - - - - - - - -'),
    'D':(
        '- - - - - - JL_club JL - - NH_diamond NH_business NH NH',
        'SBD_scan SBD_D SBD_scan SBD_insert SBD_D SBD_scan SBD_D SBD_kix SBD_scan SBD_D SBD_scan SBD_insert SBD_D SBD_kix'),
    'E':(
        'SBD_insert SBD_E SBD_return SBD_insert SBD_E SBD_insert SBD_E SBD_return SBD_kix SBD_E SBD_insert SBD_kix SBD_E SBD_return',
        '- CX_assist CX_first CX_first CX_business CX_economy CX_economy CX - CZ_business CZ_business CZ CZ CZ'),
    'F':(
        'SC_business SC SC SC - - - - - - - - - -',
        'CA_welcome - - - - CA_route CA_route - - - - - - -'),
    'G':(
        '- - - - - - HO HO HO HO_economy HO_business HO_route HO_route HO_route',
        '- - - - - - - TR TR TR TR_route - - -'),
    'H':(
        '- LJ LJ LJ LJ_route - - - - - - - - -',
        'ZE ZE ZE_route ZE - - - - - LJ LJ LJ - -'),
}

# Index only carriers actually visible on the small TV. A common-use
# terminal elsewhere in the row does not establish a desk assignment.
BAG_CARRIERS={'SBD_D':('CI','NH','OZ','SQ'),'SBD_E':('GK','JL')}

def screen_carriers(label):
    if label=='dep_lcd_off':return ()
    key=label.removeprefix('dep_lcd_desk_')
    if key.startswith('SBD_'):return BAG_CARRIERS.get(key,())
    return (key.split('_')[0],)


CARDS={letter:tuple(tuple(line.split()) for line in lines) for letter,lines in _ROWS.items()}

def service(key):
    if key=='-':return '-'
    if key.startswith('SBD_'):return 'D'
    if key.endswith('_assist'):return 'A'
    if key.endswith(('_business','_first','_sky','_club','_diamond')):return 'P'
    return 'G'

SERVICES={letter:tuple(''.join(map(service,line)) for line in rows)
          for letter,rows in CARDS.items()}

def passenger_lcd(letter,n,state):
    if not 1<=n<=28:raise ValueError((letter,n))
    side,i=divmod(n-1,14)
    token=CARDS[letter][side][i]
    if service(token)!=state:
        raise ValueError(f'Inconsistent service at {letter}{n}: {token} vs {state}')
    return 'dep_lcd_off' if token=='-' else 'dep_lcd_desk_'+token

def validate_sources(rows):
    # Brand groupings are allowed to repeat. Only display operations at an
    # island supported by a flight record or the station-specific guides.
    support={('D','NH'),('D','JL'),('E','JL')}
    dated={(r['counter'],r['flight'][:2]) for r in rows}
    towers={(k,c) for k,sides in TOWER.items() for side in sides for c in side}
    if towers!=dated|support:
        raise ValueError(('Counter carrier mismatch',towers^(dated|support)))
    for letter,sides in CARDS.items():
        for i,side in enumerate(sides):
            for key in side:
                if key=='-' or key.startswith('SBD_'):continue
                code=key.split('_')[0]
                if code not in TOWER[letter][i]:
                    raise ValueError((letter,i,key,'Missing on side directory'))
                services=[r for r in rows if r['counter']==letter and r['flight'].startswith(code)]
                if (letter,code) not in support and not any(r['status'] not in {'closed','final'} for r in services):
                    raise ValueError((letter,key,'No current service'))

def validate():
    if set(SERVICES)!=set('ABCDEFGH'):
        raise ValueError('Expected islands A through H')
    # Kansai Airports, T1 completion review (16 Oct 2026), slides 45 & 51:
    # 192 attended + 32 self bag drops. D and E are complete facing rows.
    # https://osaka-sirokichi.seesaa.net/article/505193845.html
    # https://www.tamazo-diary.net/article/2025/08/30/113725
    # The four C positions are reconstructed around the C17/18 photographs.
    # https://plaza.rakuten.co.jp/koji64/diary/202407140001/
    # https://kar.or.jp/review/seminar/関西国際空港t1-リノベーション完成報告/
    positions={'C':((),range(15,19)),'D':((),range(15,29)),'E':(range(1,15),())}
    for letter,rows in SERVICES.items():
        for i,states in enumerate(rows):
            actual=[j+1+i*14 for j,k in enumerate(states) if k=='D']
            if len(states)!=14 or actual!=list(positions.get(letter,((),()))[i]):
                raise ValueError(f'Desk hardware mismatch: {letter} {states}')

validate()
