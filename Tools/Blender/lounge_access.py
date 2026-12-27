"""International PLAZA escalators, well and lift landings.

The operator's Aug 3 map shows the core in the middle of the circle.
https://prtimes.jp/main/html/rd/p/000000406.000045236.html
The belt direction, silver combs, crossbars, warning tiles and dark
bronze entrance are visible in the view from the duty free exit:
https://rtwtabizuki.com/airportlounge/33167/
https://happy-ambassador.net/2026/02/02/in-kansai-international-aiport-kix-lounge-kanasai/
The exact transverse offset and plenum depth are fits to the existing
PLAZA and 30° flight. The separate lift is modelled at the closed landings.
"""
from math import sqrt, pi, sin, cos
import kit
from kit import block, box, tube, quad, beam, sign, batch
from terminal import escalators
from lounge_parts import (Z, F2, GILT, BRONZE, STEEL, LAMP, BLACK, COVE, WHITE,
                          part, panel, cyl, flat, plate, barrier, lamp, film, instance)

FOOT=64.31
HEAD=FOOT+(Z-F2)*sqrt(3)
HALF=2.09
LIP=68.03
PLINTH='metal:625956'
CLAD='metal:57483F'
FLOOR=F2-Z


def _flight():
    """Mirror the local terminal pair so its visible direction and velocity agree."""
    start=len(kit.world['ramp'])
    k='lounge.plaza.steps'
    escalators(k,0.,FOOT,F2,HEAD,Z,handrail='222126',tread=1.27)
    # Symmetric collision strips stay at the same physical edges. Reverse the
    # motor, up/down strips, and both pairs of newel arrows at the same time.
    mesh=kit.cur
    mesh.v=[(-x,y,z) for x,y,z in mesh.v]
    mesh.f=[f[::-1] for f in mesh.f]
    for r in kit.world['ramp'][start:]:
        r[0],r[3]=-r[0],-r[3]
    # The cast comb plates are flush with the deck. Do not emit their bases
    # against the 2F carpet or the 3F slate.
    for i,m in enumerate(mesh.m):
        if m.startswith(('up:','down:')):
            mesh.m[i]=m.replace('69747A','515258').replace('48525B','34383F')
    skip={i for i,f in enumerate(mesh.f) if mesh.m[i]=='metal:919A9F' and
          any(all(abs(mesh.v[j][2]-z)<1.e-6 for j in f) for z in (F2,Z))}
    for attr in ('f','m','smooth'):
        setattr(mesh,attr,[v for i,v in enumerate(getattr(mesh,attr)) if i not in skip])


def _tactile():
    # A warning tile has raised studs. The bars used for direction strips
    # are not present here. Size and pitch inferred from the handrail.
    for j in range(5):
        x=(j-2)*.268
        part(x,0,.003,.265,.284,.008,'D5AD39',bottom=False)
        for i in range(4):
            for k in range(4):
                cyl(x+(i-1.5)*.061,(k-1.5)*.066,.011,.013,.006,'F1CD56',6,
                    bottom=False)


def _posts():
    """Two capped stainless posts, warning sleeves and an extra line of
    tactile paving at the UP end as seen in the 2F approach photograph.
    Preserve the T1 cross aisle and full usable centre of the landing.
    """
    instance('plaza.tactile',.95,61.809,FLOOR,_tactile,28.)
    for x in (.49,1.41):
        y=62.176
        cyl(x,y,FLOOR+.003,.067,.019,STEEL,10,bottom=False)
        cyl(x,y,FLOOR+.022,.047,.869,'metal:C2BFAC',12,bottom=False)
        cyl(x,y,FLOOR+.261,.052,.67,'E2E0CF',14)
        for z in (.238,.919):
            cyl(x,y,FLOOR+z,.065,.031,'metal:4E5156',12)
        # A turned cap with a small specular shoulder.
        from retail import turned
        turned(x,y,F2+.95,((.053,0),(.051,.023),(.039,.041),(.018,.052)),STEEL,12)
        def p(i,h):
            a=(i-4)*.307
            return (x+.056*sin(a),y-.056*cos(a),F2+h)
        for i in range(8):
            a,b=i/8,(i+1)/8
            film((p(i,.36),p(i+1,.36),p(i+1,.83),p(i,.83)),
                 'lounge_panel_rail',((a,0),(b,0),(b,1),(a,1)))
        barrier(x,y,.14,.14,F2)
    # Fully printed grip plate on the existing 12 mm landing deck.
    film([(x,y,F2+.014) for x,y in ((.366,63.236),(1.534,63.236),
          (1.534,63.915),(.366,63.915))],'lounge_panel_escalator')


def _landing():
    batch('lounge.plaza.entry',78)
    # The central and outer stainless guards turn past the two newels but
    # allow a continuous walk between the original two benches on 2F.
    for x in (-1.995,0.,1.995):
        for y in (62.63,63.31,63.99):
            cyl(x,y,FLOOR,.084,.028,STEEL,10,bottom=False)
            cyl(x,y,FLOOR+.028,.021,.874,STEEL,8,bottom=False)
        for h in (.124,.902):
            tube((x,62.63,F2+h),(x,63.99,F2+h),.024,STEEL)
        for j in range(1,12):
            if j!=6:
                y=62.63+j*1.36/12
                tube((x,y,F2+.124),(x,y,F2+.90),.011,STEEL,5,caps=(False,False))
        block(x-.086,62.54,x+.086,64.09,F2)
    for z,y,v in ((F2,FOOT,-1),(Z,HEAD,1)):
        for s in (-1,1):
            x=s*.95
            b=y+v*1.791
            instance('plaza.tactile',x,b,z-Z,_tactile,28.)
            if s==v:
                c=y+v*2.324
                cyl(x,c,z-Z+.002,.306,.004,'E9E5DE',24,bottom=False)
                cyl(x,c,z-Z+.006,.259,.003,'B63037',24,bottom=False)
                part(x,c,z-Z+.009,.359,.076,.003,'FCF4EC',bottom=False)
    _posts()
    # Keep the 2F graphic used by the original plaza artwork and the same
    # landing axis. The black glass spandrel has returned chrome edges.
    part(0,64.838,FLOOR+3.85,4.253,.156,.861,'metal:393436')
    for x in (-1.628,1.628):
        part(x,64.838,FLOOR+4.711,.046,.068,.037,STEEL,top=False)
    for h in (3.854,4.694):
        part(0,64.751,FLOOR+h,4.254,.028,.014,STEEL)
    sign((0,64.753,F2+4.272),3.86,.748,(0,-1),'shop_lit_lounges')
    batch('lounge.lights.plaza',94)
    for x in (-1.119,1.119):
        for y in (65.55,67.13):
            lamp(x,y,FLOOR+4.717,.081,seat=FLOOR+4.828)
    # The chevron soffit above the door varies from 4.734 to 4.827 m.
    # Seat the entire bezel in that fold and distribute warm light over
    # the satin doors and the freestanding card-members' notice.
    for x in (-5.386,-4.328,-3.202):
        lamp(x,65.419,FLOOR+4.698,.079,seat=FLOOR+4.828)


def _shaft():
    # Center of the service core is shared by both lift openings. The 3F
    # opening faces the common passage, on the reverse side of the car.
    batch('lounge.plaza.lift',90)
    x=-3.64
    # Passenger opening on opposite faces at the two levels. The passenger
    # exits looking away from the closed doors, into the connecting hall.
    kit.world.setdefault('elevators',[]).append(
        ['loungeInternationalLift','国际线贵宾厅',
         [x,65.154,F2,180.,-3.],[x,70.32,Z,0.,-3.]])
    for y,z,n,h in ((66.23,F2,-1,4.737),(69.26,Z,1,3.18)):
        t=z-Z
        for s in (-1,1):
            u=x+s*.954
            part(u,y-n*.145,t,.792,.29,h,CLAD,bottom=False)
            part(u,y+n*.012,t,.789,.024,.094,PLINTH,bottom=False)
            part(x+s*.582,y+n*.016,t,.058,.082,2.246,STEEL,bottom=False)
            # Two satin door leaves separated by a recessed black gasket.
            part(x+s*.273,y-n*.029,t+.018,.538,.035,2.158,'metal:756D64')
            part(x+s*.272,y-n*.006,t+2.159,.539,.018,.018,PLINTH)
        part(x,y-n*.092,t,1.118,.045,2.214,'1B1817',bottom=False)
        part(x,y-n*.128,t+2.213,1.118,.256,h-2.213,CLAD)
        part(x,y+n*.017,t+2.18,1.12,.094,.053,STEEL)
        part(x,y+n*.075,t+.003,1.16,.238,.012,STEEL,bottom=False)
        u=x-.84*n
        part(u,y+n*.031,t+.725,.148,.055,.63,STEEL)
        part(u,y+n*.037,t+1.57,.163,.071,.226,BLACK)
        plate(u,y+n*.085,t+1.684,.147,.186,(0,n),'lounge_lcd_lift'+str(2 if n<0 else 3),BLACK,.015)
        tube((u,y+n*.058,z+1.025),(u,y+n*.069,z+1.025),.036,BLACK,12)
        tube((u,y+n*.069,z+1.025),(u,y+n*.073,z+1.025),.026,STEEL,12)
        for s in (-1,1):
            part(x+s*1.313,67.745,t,.074,2.45,h,CLAD,bottom=False)
        part(x,67.745,t,2.581,2.45,h,CLAD,bottom=False)
        # Close the blind end completely without putting a second face in
        # the doorway. Side cheeks cover the short returns beside the door.
        part(x,67.745-n*1.37,t,2.70,.29,h,CLAD,bottom=False)
        block(-4.99,66.21,-2.29,69.28,z)
        block(x-.928, y-.106,x+.928,y+.106,z)
    # External direction plate, elevator pictogram and small freestanding
    # paper notice. Its base stays behind the original y=65 cross-aisle.
    part(-5.46,66.42,FLOOR,.94,.39,4.73,CLAD,bottom=False)
    plate(-5.46,66.216,FLOOR+1.789,.9,.622,(0,-1),'lounge_panel_plaza',BRONZE,.025)
    for i in (-1,1):
        u=-5.46+i*.367
        part(u,65.872,FLOOR,.051,.518,.034,STEEL,bottom=False)
        part(u,65.86,FLOOR+.034,.027,.027,.752,STEEL,bottom=False)
    plate(-5.46,65.81,FLOOR+.971,.785,.442,(0,-1),'lounge_print_notice',STEEL,.042)
    block(-5.937,65.589,-4.988,66.632,F2)


def _well():
    batch('lounge.plaza.cheeks',97)
    # A solid area only below the run, ending clear of the landing. At the
    # first +Y edge the player's feet on the ramp are already 0.43 m above
    # the 2F floor, outside the world's 24 cm height band for ground solids.
    low=FOOT+.77
    high=75.78
    block(-2.066,low,2.066,high,F2)
    for s in (-1,1):
        x=s*2.007
        block(x-.079,63.98,x+.079,low+.02,F2)
        # Two tapered bronze side liners. The upper strip follows the lower
        # moving edge. A full wall here would cut off the view into PLAZA.
        a=FOOT+.063
        b=HEAD
        def top(y):return F2+(y-FOOT)/sqrt(3)-.028
        u,v=x-.039*s,x+.039*s
        for w in (u,v):
            q=[(w,a,F2),(w,b,F2),(w,b,top(b)),(w,a,top(a))]
            quad(*(q if (w==v)==(s>0) else q[::-1]),CLAD)
        for y in (a,b):
            quad((u,y,F2),(v,y,F2),(v,y,top(y)),(u,y,top(y)),CLAD)
        beam((x,a,top(a)),(x,b,top(b)),.086,.031,STEEL)
        # The dark vertical return stops before the rear media cylinder.
        part(x,(a+high)/2,FLOOR+.027,.098,high-a,.093,PLINTH)
        for j in range(27):
            y=65.25+.386*j
            h=min(4.45,top(y)-F2-.136)
            if h>.06:
                part(x+s*.05,y,FLOOR+.128,.018,.032,h,BRONZE)
        # Line the full depth of the ceiling void, from the folded wooden
        # canopy to the top of the landing. The rail continues to the lip.
        part(s*(HALF+.04),(LIP+HEAD)*.5,FLOOR+5.828,.08,HEAD-LIP,1.072,CLAD)
        part(s*(HALF+.046),(LIP+HEAD)*.5,0,.092,HEAD-LIP,.141,BRONZE)
        quad((s*2.13,LIP,Z+.141),(s*2.13,HEAD,Z+.141),
             (s*2.13,HEAD,Z+1.103),(s*2.13,LIP,Z+1.103),'glass:A9B9BB')
        beam((s*2.13,LIP,Z+1.112),(s*2.13,HEAD,Z+1.112),.088,.045,BRONZE)
        for j in range(6):
            part(s*2.13,LIP+.027+(HEAD-LIP-.054)*j/5,.08,.042,.054,1.015,STEEL)
        block(s*2.13-.059,LIP-.05,s*2.13+.059,HEAD+.045,Z)
    part(0,(high+HEAD)/2,FLOOR+4.96,3.944,HEAD-high,1.312,CLAD)
    # The rear LED wraps its own round pier at y=77.3 below the landing.
    # A short dark back, set in front of the pier, closes just the low void.
    part(0,high-.067,FLOOR,3.943,.134,5.083,CLAD,bottom=False)
    block(-2.05,high,2.05,HEAD+.033,F2)
    part(0,LIP-.039,FLOOR+5.818,2*HALF,.078,1.082,CLAD)
    panel(-2.19,LIP-.183,2.19,LIP,'wall:65574E',h=1.111,caps=(False,True))
    part(0,LIP-.091,1.111,4.387,.19,.047,BRONZE,bottom=False)
    barrier(0,LIP-.091,4.387,.19)


def plaza_walk(l,b,r,t):
    """Walkable PLAZA excluding the footprint of the escalator carrier."""
    kit.walk(l,b,r,FOOT,F2)
    kit.walk(l,FOOT,-2.053,HEAD,F2)
    kit.walk(2.053,FOOT,r,HEAD,F2)
    kit.walk(l,HEAD,r,t,F2)


def plaza():
    # The PLAZA module also has an independent geometry fixture.
    if 'lounge.plaza.steps' in kit.world.get('steps',{}):
        return
    _flight()
    _landing()
    _shaft()
    _well()
