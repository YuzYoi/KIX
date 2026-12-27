"""T1 international reclaim. Local fixture heights above the 1F finish.

Osaka Customs, 16 Mar 2026, PDF pp.6–7, north to south:
https://www.customs.go.jp/osaka/kanku_t1_tetsuzuki.pdf#page=6
Five board symbols opposite 3…7. The stairs, two declaration areas,
central paper line, accessible toilets and belt order follow this sheet.
MAFF's counter plan faces the OTHER way (south on the left):
https://www.maff.go.jp/pps/j/map/kobe/03_08.html/img/kansaikokusaiT1.gif
The first belt has a shorter outer leg in that diagram. See also the T
returns and photos on the 2020 sheet. Its earlier stair layout is obsolete:
https://www.maff.go.jp/aqs/topix/attach/pdf/mizugiwa-39.pdf#page=1

Grid references: References/01_Piano/Drawings/02_Plans/p061_KAN_DW_122.pdf
and References/02_Engineering/01_AIJ_1996.pdf fig.6. Only the structural
bay is dimensioned here. X is south, Y to apron, measurements in metres.
The published diagrams do not share a scale. Interior coordinates, fixture
counts other than the eight belts and five board positions, millwork and
finish colours are estimates. The 3F south route doglegs to pass the two
existing departure wells and leave room for #8 and domestic arrivals.
"""
from kit import box, block, quad, tube, sign, lightbox
from terminal import F1

LEFT, RIGHT = -143.6, 71.8
FRONT, BACK = 5.04, 54.8
CEILING = 4.8
WELLS = (-79.2, 43.2)
WELL_HALF = 3.6
LOWER, UPPER = 29.89769885554949, 53.8
BELTS = (-133.2, -115.2, -97.2, -57.6, -28.8, -3.6, 21.6, 59.4)
EXITS = (-79.2, 7.2)  # paired gates in arrivals.GATES
CENTRE = (BELTS[3]+BELTS[4])/2
SILVER = 'metal:BBC2C4'
SATIN = 'metal:D4D7D6'
PEWTER = 'metal:737E85'
GRAPHITE = 'metal:3F4851'
COAL = '1C2228'
SHELL = 'wall:D9D8D2'
LINER = 'wall:B7BABB'
WHITE = 'F4F3ED'
GLASS = 'glass:93B9C2'
GREEN = 'light:66E4AE'


def piece(x, y, z, w, d, h, mat, *, caps=(True, True)):
    box((x, y, F1+z), (w, d, h), mat, caps=caps)


def footprint(x, y, w, d):
    block(x-w/2, y-d/2, x+w/2, y+d/2, F1)


def pole(x, y, lo, hi, r, mat, sides=8):
    tube((x, y, F1+lo), (x, y, F1+hi), r, mat, sides,
         caps=(lo > .0001, hi < CEILING-.0001))


def face(x, y, z, w, h, key, normal=(0,-1)):
    sign((x,y,F1+z), w, h, normal, 'reclaim_'+key)


def stripe(x, y, z, w, d, mat):
    a, b, c, e = x-w/2, y-d/2, x+w/2, y+d/2
    quad((a,b,F1+z), (c,b,F1+z), (c,e,F1+z), (a,e,F1+z), mat)


def pendant(x, y, z, w, h, key, back=None, normal=(0,1), depth=.129):
    """Black folded-edge casing suspended on two threaded rods."""
    lightbox((x,y,F1+z), w, h, normal, 'reclaim_'+key,
             'reclaim_'+back if back else None, depth=depth, trim=.021)
    a,b = normal
    for s in (-1,1):
        u,v = x-s*b*w*.34, y+s*a*w*.34
        pole(u,v,z+h/2-.005,CEILING,.014,GRAPHITE)
        pole(u,v,CEILING-.034,CEILING,.046,PEWTER)


def decal(x, y, z, w, d, key, quarter_turns=0):
    """Up-facing print. The top points towards +Y before rotation."""
    import kit
    a,b = ((1,0),(0,1),(-1,0),(0,-1))[quarter_turns%4]
    def p(u,v):
        return x+(a*u*w-b*v*d)/2, y+(a*v*d+b*u*w)/2, F1+z
    kit.cur.uv[len(kit.cur.f)] = [(0,0),(1,0),(1,1),(0,1)]
    quad(p(-1,-1),p(1,-1),p(1,1),p(-1,1),'sign:reclaim_'+key)
