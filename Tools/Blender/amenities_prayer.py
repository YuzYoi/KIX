"""T1 prayer room, public 3F, south of the three paid rooms.

https://www.kansai-airport.or.jp/service/other/prayer-room confirms separate
rooms and washing areas. Its photographs show two tiled seats, two taps,
pink liquid soap, towel dispenser, plain carpet, narrow wooden returns and
a strip-lit acoustic ceiling. The female door has a pink kneeling pictogram.
https://fooddiversity.today/en/article_1412.html reproduces the June 2025
map of the current location. The older photo survey below is used only for
the cubby and folded textiles, not for its obsolete north-side position.
https://www.express-highway.or.jp/Portals/0/images/research/document/kaitekiseiiinkaihoukokusyo2022.pdf#page=68
Door axes, assignment of sides, room sizes and the paired returns are fitted
to the 3F gallery. No qibla bearing or exact plan can be read from the photos.
"""
import kit
from kit import batch, block, box, quad, sign, tube
from amenities_shell import (
    Z,H,INNER,REAR,FACING,STEEL,SATIN,CHARCOAL,REVEAL,PLASTER,PAPER,
    OVERLAY,shell,fascia,label,fixture,floor_skin,wall,part,downlight,
    fitting,rounded,
)

C = 93.6
TOP = Z+H
F = Z+OVERLAY
OAK = 'wall:BD9875'
CREAM = 'wall:E9E4DB'
GROUT = '9D988D'
PORCELAIN = 'F6F6F2'
FRONT_ROOM = 5.88


def _door(s):
    """Sliding leaf shown retracted behind the pull. View from the vestibule."""
    x = C+s*1.37
    # Leave both pulls exposed and the identifying graphics visible from
    # the vestibule. The two open leaves need not be retracted equally.
    leaf = C+s*(2.614 if s<0 else 2.563)
    for u in (x-.714,x+.714):
        wall(u-.027,5.702,u+.027,FRONT_ROOM+.018,SATIN,2.26)
    # The lintel fits flush between the curtains above both openings.
    part(x-.741,5.74,x+.741,FRONT_ROOM,Z+2.26,H-2.26,PLASTER,caps=(True,False))
    box((C+s*2.066,5.675,Z+2.262),(2.88,.137,.093),SATIN)
    box((x,5.801,Z+.009),(1.377,.24,.018),STEEL,caps=(False,True))
    part(leaf-.72,5.659,leaf+.72,5.717,Z,2.213,'wall:ECECE8')
    block(leaf-.72,5.656,leaf+.72,5.717,Z)
    u = leaf-s*.627
    for h in (.838,1.286):
        tube((u,5.659,Z+h),(u,5.576,Z+h),.014,STEEL,10)
    tube((u,5.574,Z+.812),(u,5.574,Z+1.312),.017,STEEL,12)
    block(u-.019,5.555,u+.019,5.66,Z)
    key = 'prayer_women' if s<0 else 'prayer_men'
    # The pull arrow belongs just above the grip, printed on the leaf.
    sign((leaf-s*.394,5.656,Z+1.622),.536,.536,FACING,'service_panel_'+key)


def _cubby():
    # Local +Y is the front of the cubby. Vertical grain at the end,
    # open pigeonholes and a recessed plinth instead of a printed grid.
    box((0,.169,.031),(1.158,.282,.062),REVEAL,caps=(False,True))
    box((0,.01,.471),(1.198,.02,.818),CREAM)
    for i in range(5):
        box(((i-2)*.296,.198,.471),(.018,.356,.778),PAPER)
    for i in range(4):
        box((0,.2,.072+i*.266),(1.203,.36,.020),PAPER)
    box((0,.19,.895),(1.239,.38,.030),PORCELAIN)
    for i in range(3):
        x = (i-1)*.045-.43
        box((x,.196,1.019+i*.006),(.042,.148,.217+i*.012),('6E8176','39474D','886F4D')[i])
        for j in (.032,.186):
            box((x,.271,.910+j),(.034,.003,.005),'E9CDA3')
    for x,y,z,col in ((.337,.205,.910,'7B897D'),(.342,.207,.955,'B1AD9D'),
                      (.136,.204,.348,'808799'),(-.146,.193,.082,'927767')):
        rounded(x,y,z,.364 if z>.9 else .236,.25,.045,.017,col,n=2)


def _ablution():
    """Twin wudu station, local origin at the back wall and dry floor level."""
    # Tiled trough and tile joints continue from the wall to the ledge.
    box((0,-.377,.094),(2.22,.754,.188),'wall:DAD6CC',caps=(False,True))
    box((0,-.018,1.514),(2.22,.036,2.652),'wall:E4E0D9')
    for side in (-1,1):
        box((side*1.101,-.481,1.514),(.018,.89,2.652),'wall:E4E0D9')
    for j in range(11):
        x = (j-5)*.185
        box((x,-.0367,1.514),(.003,.0014,2.652),GROUT)
        box((x,-.395,.1885),(.003,.717,.001),GROUT)
        box((x,-.7546,.094),(.003,.0012,.188),GROUT)
    for j in range(1,15):
        z = .188+j*.185
        box((0,-.037,z),(2.184,.002,.003),GROUT)
        for s in (-1,1):
            box((s*1.091,-.481,z),(.002,.89,.003),GROUT)
    for j in range(1,4):
        y = -.036-j*.18
        box((0,y,.1887),(2.184,.003,.0014),GROUT)
    for j in range(1,5):
        for s in (-1,1):
            box((s*1.0914,-.036-j*.18,1.514),(.0012,.003,2.652),GROUT)
    # Perforated stainless drain, inset into the outermost tile.
    tube((-.995,-.138,.188),(-.995,-.138,.195),.066,STEEL,16,caps=(False,True))
    for j in range(-2,3):
        box((-.995+j*.016,-.138,.1957),(.008,.089-.009*abs(j),.0015),CHARCOAL)
    for s in (-1,1):
        x = s*.457
        # Two square white solid-surface tops and tiled risers.
        box((x,-.859,.203),(.441,.558,.406),'wall:D5D0C4',caps=(False,False))
        rounded(x,-.86,.406,.462,.58,.026,.008,PORCELAIN,.003,2)
        box((x,-1.139,.203),(.004,.002,.406),GROUT)
        box((x,-1.139,.203),(.441,.0025,.003),GROUT)
        for side in (-1,1):
            box((x+side*.219,-.86,.203),(.009,.569,.406),SATIN)
        # Wall outlet, escutcheon, short downward spout and control.
        tube((x,-.036,.899),(x,-.05,.899),.048,SATIN,12)
        tube((x,-.05,.899),(x,-.147,.899),.023,STEEL,12)
        tube((x,-.145,.857),(x,-.145,.934),.024,STEEL,12)
        tube((x,-.145,.934),(x,-.145,.97),.032,SATIN,12)
        tube((x,-.145,.857),(x,-.145,.853),.014,CHARCOAL,10,caps=(False,True))
        # Translucent pink soap cylinder on its own chrome bracket.
        p = x-.205
        tube((p,-.036,.905),(p,-.121,.905),.017,STEEL,10,caps=(False,True))
        tube((p,-.121,.879),(p,-.121,.93),.023,SATIN,10)
        tube((p,-.121,.93),(p,-.121,1.033),.043,'ECA6AE',16)
        tube((p,-.121,1.033),(p,-.121,1.053),.042,PORCELAIN,16)
    # Folded tissue projecting from the slot between the two taps.
    box((0,-.09625,1.241),(.343,.1205,.254),STEEL)
    box((0,-.158,1.178),(.295,.005,.026),CHARCOAL)
    quad((-.116,-.1605,1.179),(-.121,-.228,1.124),
         (.13,-.228,1.124),(.118,-.1605,1.179),PORCELAIN)
    quad((-.121,-.228,1.124),(-.118,-.218,1.099),
         (.127,-.218,1.093),(.13,-.228,1.124),'EAE9E4')


def _room(s):
    def at(t):
        return C+s*t
    def segment(a,b):
        return sorted((at(a),at(b)))
    # The unused front chase is solid. The two sections meet only in the
    # common vestibule. Each has its own opening to the washing area.
    for a,b,y1,y2 in ((.0,.629,5.74,FRONT_ROOM),(2.111,7.08,5.74,FRONT_ROOM),
                      (3.55,7.08,INNER,5.74),(4.74,4.86,FRONT_ROOM,6.755),
                      (4.74,4.86,8.282,REAR)):
        l,r = segment(a,b)
        wall(l,y1,r,y2)
    _door(s)
    key = 'women' if s<0 else 'men'
    l,r = segment(.06,4.74)
    floor_skin('carpet.prayer.'+key,l,FRONT_ROOM,r,REAR,'B49F90')
    l,r = segment(4.74,7.08)
    floor_skin('wash.'+key,l,FRONT_ROOM,r,REAR,'C4C1BA')
    batch('service.prayer.'+key,63)
    # Timber uprights form a quiet rear corner, with the same small kick
    # plate and electrical points shown on the published room photograph.
    x = at(3.13)
    box((x,REAR-.028,Z+H/2),(.599,.056,H),OAK)
    box((at(4.712),8.458,Z+H/2),(.056,.351,H),OAK)
    l,r = segment(4.684,4.74)
    block(l,8.2825,r,8.6335,Z)
    l,r = segment(.06,4.74)
    part(l,REAR-.062,r,REAR-.019,Z,.071,CREAM)
    block(l,REAR-.062,r,REAR,Z)
    for y in (6.866,8.852):
        box((at(.069),y,F+.069),(.018,1.947,.127),CREAM)
    # One outlet is on the plaster and the other on the projecting oak.
    for x,y in ((at(.934),REAR),(at(3.347),REAR-.056)):
        box((x,y-.008,F+.269),(.078,.016,.122),REVEAL)
        for z in (.251,.287):
            box((x,y-.0185,F+z),(.049,.005,.025),PAPER)
            for dx in (-.009,.009):
                box((x+dx,y-.022,F+z),(.004,.002,.009),CHARCOAL)
        block(x-.039,y-.023,x+.039,REAR,Z)
    # Wall thermostat, with a recessed dark numeric display.
    x = at(.085)
    rounded(x,7.196,F+1.309,.05,.118,.168,.009,PORCELAIN,n=2)
    box((at(.111),7.196,F+1.427),(.004,.081,.034),'454C48')
    for j in range(3):
        box((at(.111),7.166+j*.03,F+1.357),(.005,.024,.016),STEEL)
    block(x-.032,7.137,x+.032,7.255,Z)
    fixture('prayer.storage',at(3.475),FRONT_ROOM,F,_cubby,far=28)
    block(at(3.475)-.621,FRONT_ROOM,at(3.475)+.621,FRONT_ROOM+.381,Z)
    washing = at(5.97)
    fixture('prayer.wudu',washing,REAR,F,_ablution,far=32)
    block(washing-1.11,REAR-.928,washing+1.11,REAR,Z)
    for u in (-.457,.457):
        block(washing+u-.232,REAR-1.151,washing+u+.232,REAR-.90,Z)
    batch('service.ceiling.prayer.'+key,82)
    # The ceiling turns up in the white corner between the two wood returns
    # in the airport's photo. A short concealed light washes the far wall.
    for x in (at(1.276),at(2.98)):
        for y in (6.91,8.993):
            fitting(x,y,TOP,1.284,.109)
    box((at(4.132),9.424,TOP-.051),(1.096,.057,.102),CREAM,caps=(True,False))
    fitting(at(4.132),9.84,TOP,.997,.066)
    # Match the access hatch and small round detector next to the grille.
    for w,h,mat in ((.486,.009,REVEAL),(.470,.013,'roof:E3E3DC')):
        box((at(2.34),7.476,TOP-h*.5),(w,w,h),mat,caps=(True,False))
    for r,a,b,mat in ((.064,.000,.024,CREAM),(.049,.024,.040,REVEAL),
                      (.043,.040,.049,CREAM)):
        tube((at(2.914),7.656,TOP-b),(at(2.914),7.656,TOP-a),r,mat,12,caps=(True,False))
    for y in (6.814,8.911):
        downlight(washing,y,TOP)
    box((at(2.358),8.476,TOP-.009),(.298,.238,.018),STEEL,caps=(True,False))
    for j in range(11):
        box((at(2.358),8.378+j*.0195,TOP-.020),(.256,.012,.004),CHARCOAL)
    tube((at(2.358),7.894,TOP-.029),(at(2.358),7.894,TOP),.087,SATIN,14,caps=(True,False))
    tube((at(2.358),7.894,TOP-.033),(at(2.358),7.894,TOP-.029),.072,REVEAL,14,caps=(True,False))


def build():
    a,b = C-7.2,C+7.2
    shell('prayer',a,b)
    fascia(a,b,[(C,1.922)])
    label(C+.961,'prayer')
    wall(C-.06,FRONT_ROOM,C+.06,REAR)
    for s in (-1,1):
        # Start in a static, non-prototype batch even after ceiling details.
        batch('service.prayer.partition.'+str(s),68)
        _room(s)
    batch('service.ceiling.prayer.lobby',76)
    for x in (C-2.253,C,C+2.253):
        downlight(x,4.823,TOP)
    kit.spot('servicePrayer','3F · 祈祷室',C,3.086,Z,0,-4)
