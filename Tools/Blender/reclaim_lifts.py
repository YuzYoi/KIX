"""Lower ends of the T1 arrival passenger lifts.

JAL's arrival diagram caption lists lifts, escalators and stairs from
post-immigration 3F to 1F. KIX confirms low-level controls at its lifts.
https://www.jal.co.jp/jp/en/inter/airport/kix/info/
https://www.kansai-airport.or.jp/taxonomy/term/4756
https://www.customs.go.jp/osaka/kanku_t1_tetsuzuki.pdf#page=6
The Customs sheet locates the two stair banks. Neither it nor the older
References/04_Station/ANA_International/02_jalt_27.png measures a lift
lobby. Two landings, their handing, returns and dimensions are fitted to
ingress_stairs._lift. That module declares the actual 1F/3F interaction.
There is no public intermediate stop or modelled travelling cab here.
"""
import kit
from kit import batch, block, quad, tube, walk
from reclaim_layout import (
    F1, BACK, WELLS, SILVER, SATIN, GRAPHITE, PEWTER, LINER, COAL,
    piece, face, decal,
)

Y = 58.50
END = 60.05
TURN = 57.10
H = 3.18
LINTEL = 2.79
LEFT, RIGHT = -3.65, 3.15    # local X, positive into the lift lobby
NEAR, FAR = -3.40, -.32      # opening through the reclaim rear wall
THROAT = BACK+.222
CONCRETE = 'wall:DADBD6'


def _doors():
    for x,s in zip(WELLS,(-1,1)):
        yield x-s*3.486,s


def openings():
    return [tuple(sorted((x+s*NEAR,x+s*FAR))) for x,s in _doors()]


def _landing(x,s,luminaire,tile):
    name = 'north' if s<0 else 'south'
    batch('reclaim.lift.'+name,104)
    def u(d):
        return x+s*d
    def part(d,y,z,w,b,h,mat):
        piece(u(d),y,z,w,b,h,mat,caps=(z>h/2+.0001,z+h/2<H-.0001))
    def interval(a,b):
        return sorted((u(a),u(b)))
    def obstacle(a,y,b,v):
        lo,hi=interval(a,b)
        block(lo,y,hi,v,F1)
    def patch(a,b,c,d,z,mat,down=False):
        l,r=interval(a,c)
        v=F1+z
        q=((l,b,v),(r,b,v),(r,d,v),(l,d,v))
        quad(*(q[::-1] if down else q),mat)
    # The existing 1F tile finish projects 250 mm beyond the front face
    # of the wall. Continue that top surface once. No overlapping floor.
    lo,hi=interval(LEFT,RIGHT)
    walk(lo,BACK,hi,END,F1)
    patch(LEFT,BACK+.25,RIGHT,END,0,tile)
    patch(LEFT,THROAT,RIGHT,TURN,H,'wall:EBEAE4',True)
    patch(0,TURN,RIGHT,END,H,'wall:EBEAE4',True)
    obstacle(LEFT-.03,BACK-.024,NEAR+.027,THROAT+.025)
    obstacle(FAR-.027,BACK-.024,RIGHT+.03,THROAT+.025)
    for a,b in ((LEFT,NEAR),(FAR,RIGHT)):
        part((a+b)/2,THROAT+.012,.089,b-a,.024,.178,PEWTER)
    for d in (NEAR,FAR):
        part(d,(BACK+THROAT)/2,1.395,.052,.268,2.79,SILVER)
        part(d,THROAT+.013,1.38,.034,.013,2.76,SATIN)
    # Returned room behind the stair lining. The rectangular closed core
    # is entirely blocked, including the gap between door and landing edge.
    part(LEFT-.077,(THROAT+TURN)/2,H/2,.154,TURN-THROAT,H,CONCRETE)
    part(RIGHT+.077,(THROAT+END)/2,H/2,.154,END-THROAT,H,CONCRETE)
    part(RIGHT/2,END+.077,H/2,RIGHT,.154,H,CONCRETE)
    part(LEFT/2,(TURN+END)/2,H/2,-LEFT,END-TURN,H,LINER)
    obstacle(LEFT-.07,THROAT,LEFT+.025,TURN)
    obstacle(RIGHT-.025,THROAT,RIGHT+.07,END)
    obstacle(0,END-.025,RIGHT,END+.07)
    obstacle(LEFT,TURN-.027,.025,END)
    for d,v in ((LEFT+.012,TURN),(RIGHT-.012,END)):
        part(d,(THROAT+v)/2,.089,.024,v-THROAT,.178,PEWTER)
        for z in (1.128,2.259):
            part(d,(THROAT+v)/2,z,.025,v-THROAT,.008,'9B9E9B')
    part(RIGHT/2,END-.012,.089,RIGHT,.024,.178,PEWTER)
    part(LEFT/2,TURN-.013,.089,-LEFT,.026,.178,PEWTER)
    for z in (1.128,2.259):
        part(RIGHT/2,END-.005,z,RIGHT,.01,.008,'969A9D')
        part(LEFT/2,TURN-.005,z,-LEFT,.01,.008,'969A9D')
    for d in (-2.44,-1.22):
        part(d,TURN-.005,1.66,.009,.01,2.94,'969A9D')
    # Lower and upper landings use the same pair of stainless doors and
    # the same call panel offset. Closed leaves are the passenger-lift API.
    part(.025,Y,1.239,.05,2.018,2.478,GRAPHITE)
    for t in (-1,1):
        part(.063,Y+t*.447,1.12,.029,.887,2.22,'metal:A0A7AA')
        part(.083,Y+t*.955,1.165,.118,.105,2.33,SILVER)
        part(.081,Y+t*.826,1.122,.012,.006,2.222,'686F6D')
        part(.139,Y+t*.94,1.146,.014,.015,2.292,SATIN)
    part(.089,Y,2.397,.104,2.042,.146,SILVER)
    part(.135,Y,2.39,.028,.364,.126,COAL)
    face(u(.152),Y,2.39,.186,.096,'lcd_lift',(s,0))
    part(.061,Y+1.183,1.094,.122,.168,.552,PEWTER)
    part(.123,Y+1.183,1.094,.008,.156,.537,SATIN)
    for a,b,r,mat in ((.126,.131,.046,GRAPHITE),(.131,.137,.036,'light:83D6CE')):
        tube((u(a),Y+1.183,F1+1.098),(u(b),Y+1.183,F1+1.098),r,mat,12)
    face(u(.13),Y+1.183,1.251,.111,.111,'film_wheel',(s,0))
    for i in (-1,0,1):
        part(.128,Y+1.183+i*.011,1.024,.006,.005,.005,GRAPHITE)
    decal(u(.56),Y+1.183,.005,.617,.135,'film_lift_stop')
    part(.102,Y,.009,.186,1.808,.018,SATIN)
    for d in (.103,.152):
        part(d,Y,.019,.009,1.791,.003,GRAPHITE)
    obstacle(0,Y-1.023,.154,Y+1.266)
    part(.028,Y,2.692,.056,1.312,.311,GRAPHITE)
    face(u(.059),Y,2.692,1.29,.293,'way_lift',(s,0))
    # Elevator from the claim side, and directional baggage pictograms
    # at eye level for travellers stepping out of a car facing +/-X.
    mid = u((NEAR+FAR)/2)
    kit.lightbox((mid,BACK-.073,F1+3.108),2.322,.526,(0,-1),
                 'reclaim_way_lift',depth=.14,trim=.021)
    # A second indicator is visible from either entrance before the
    # passenger has a sightline to the recessed doors.
    part((NEAR+FAR)/2,TURN-.014,1.69,1.32,.028,.363,GRAPHITE)
    face(mid,TURN-.031,1.69,1.29,.34,'way_lift_n' if s<0 else 'way_lift_s')
    obstacle(NEAR,TURN-.032,FAR,TURN)
    part(RIGHT-.012,Y,1.679,.028,1.333,.356,GRAPHITE)
    turn = 'way_lift_left' if s<0 else 'way_lift_right'
    face(u(RIGHT-.029),Y,1.679,1.31,.334,turn,(-s,0))
    obstacle(RIGHT-.03,Y-.67,RIGHT, Y+.67)
    part(1.49,THROAT+.014,2.322,1.382,.028,.359,GRAPHITE)
    face(u(1.49),THROAT+.032,2.322,1.36,.338,turn,(0,1))
    # Pick up the existing black-and-yellow route once past the turn.
    part((NEAR+FAR)/2,THROAT+.028,2.974,1.192,.056,.301,GRAPHITE)
    face(mid,THROAT+.059,2.974,1.166,.276,'way_lift_ahead',(0,1))
    batch('reclaim.ceiling.lift.'+name,89)
    for d,y in ((-1.87,56.04),(1.55,56.04),(1.55,58.69)):
        luminaire(u(d),y,H)


def build(luminaire,tile):
    for x,s in _doors():
        _landing(x,s,luminaire,tile)
