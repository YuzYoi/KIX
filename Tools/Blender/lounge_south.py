"""South Side sitting room, facing the second buffet in KIX Lounge Kansai.

https://www.nomurakougei.co.jp/en/achievements/page/kansai-international-airport-kix-lounge-kansai/
https://www.kawashimaselkon.co.jp/case/other-floor-materials/1501/
https://happy-ambassador.net/2026/02/02/in-kansai-international-aiport-kix-lounge-kanasai/
https://rtwtabizuki.com/airportlounge/33167/
Seen from three angles: the translucent return, double cushions on a long
navy settee, two illuminated cases and a low table. Wall displays face
the room next to the entrance. Photographs cannot determine exact artwork,
turns of furniture, decorative finishes, joins or repeated seat counts.
"""
from math import pi,cos,sin
from random import Random
import kit
from kit import quad, tube, beam, batch, block
from retail import slab, turned
from lounge_parts import (Z,STEEL,GILT,BRONZE,BLACK,WHITE,STONE,PLASTER,COVE,
                          part,cyl,flat,film,plate,lamp,barrier,panel,instance,
                          disk_block)
from lounge_furniture import (at,footprint,round_table,square_table,chair,sofa,
                              strip,kit_at,ASH,BEECH,OAK,MINT,IVORY,TAUPE,
                              CORAL,BLUE,NAVY,DUNE,MARBLE,TEAK,OLIVE,MOSS,
                              pillow,LEGS,BISCUIT,GOLD)
from lounge_reception import flowers,gate_board
from lounge_work import armchair,booth
from lounge_work import _task as task
from lounge_work import _plants as planting

INK='191E3C'
NAVAL='202944'
DUST='C5B7AB'
SHELL='CFC2A7'
LINEN='E2D6BD'
COPPER='metal:A57550'
SLATE='wall:635446'
SEAL='metal:655345'
MALT='wall:BD905E'
BRUSHED='metal:A88B5F'
LEAF='wall:545238'
DARK='wall:342D29'
SOFT='paper:FFE1A7'
HALF=pi/2
E=(1,0)
W=(-1,0)
S=(0,-1)
N=(0,1)


def _course(x,y,n,length,h=.742,*,d=.219,start=0,end=0):
    """Illuminated recess. Front datum at the outside of a profiled glaze."""
    a,b=n
    def p(u,v,z=0):return x-a*u-b*v,y-b*u+a*v,Z+z
    def box(u,h0,w,l,t,c,**kw):
        X,Y,_=p(u,(start-end)/2)
        part(X,Y,h0,w if a else l,l if a else w,t,c,**kw)
    m=length-start-end
    box(d/2+.009,0,d-.018,m-.044,h-.028,SLATE,top=False)
    box(d/2,.004,d,m,.054,SEAL,bottom=False)
    box(d/2,h-.034,d,m,.036,COPPER)
    X,Y,_=p(d/2,(start-end)/2)
    barrier(X,Y,d if a else m,m if a else d)
    # Eleven exposed courses behind the polished front. UV repeat spacing
    # follows the height of the unit. Keep all longitudinal cuts registered.
    ntiles=max(1,round(length/((h-.098)*1.939)))
    bottom,top=.063,h-.039
    for i in range(ntiles):
        q=(length-.045)/ntiles
        l=-length/2+.0225+i*q
        r=l+q
        film((p(.014,l,bottom),p(.014,r,bottom),
              p(.014,r,top),p(.014,l,top)),'lounge_way_glassblock')
    for k in range(11):
        z=bottom+(top-bottom)*k/11
        t=z+(top-bottom)/11
        for u,v,g,l in ((.009,.001,z,z+.004),(.001,.001,z+.004,t-.004),
                          (.001,.009,t-.004,t)):
            r=length/2-.022
            quad(p(u,-r,g),p(u,r,g),p(v,r,l),p(v,-r,l),'glass:B4DCEF')
    # The top returns over the luminous layer, not in front of the print.
    for k in (-1,1):
        x0,y0,_=p(.011,k*(length/2-.011))
        part(x0,y0,.057,.02 if a else .0219,.0219 if a else .02,h-.089,
             SEAL,top=False)
        barrier(x0,y0,.021 if a else .022,.022 if a else .021)


def _border():
    batch('lounge.south.crystal',69)
    # Return panels share the thickness at their corners, without doubling
    # the metallic horizontal caps. Behind them the blue seat rises above
    # the fascia, its loose pale pillows paired against darker woven backs.
    _course(27.60,64.12,E,11.20)
    _course(20.98,58.52,S,13.24,end=.219)
    _course(25.70,69.72,N,3.8,start=.219)
    for x,y,a,n,w in ((26.986,64.12,pi,11,.806),
                      (20.462,59.136,HALF,13,.925),
                      (25.153,69.104,-HALF,3,.889)):
        sofa(x,y,a,n,w,INK,'81777A',True)
        for j in range(n):
            u,v=at(x,y,a,.031,(j-(n-1)/2)*w+.027)
            pillow(u,v,a,'DAD1BA' if j%3 else 'B2A898')
    for y in (59.19,69.05):
        round_table(26.955,y,.337,.659,ASH)
    # The low table has the same luminous brick under a single gold-edged
    # top. It is freestanding with a clear approach to either short end.
    batch('lounge.south.table',63)
    x,y=20.187,67.562
    for s in (-1,1):
        _course(x+s*1.532,y,(s,0),1.115,.479,d=.088)
        _course(x,y+s*.5575,(0,s),3.064,.479,d=.088,start=.088,end=.088)
    part(x,y,.481,3.665,1.548,.026,BRUSHED)
    part(x,y,.507,3.662,1.547,.028,MARBLE,bottom=False)
    barrier(x,y,3.666,1.549)
    flowers(x-.129,y+.029,.535)
    for s in (-1,1):
        armchair(x+s*.848,y+1.311,-HALF,'94796B')
    sofa(x,y-1.338,HALF,3,.831,TAUPE)
    slab(x,y-1.734,Z+.244,2.52,.104,.628,.043,'metal:A58D6A',2)
    barrier(x,y-1.734,2.525,.105)


def _small():
    batch('lounge.south.groups',62)
    for i,(x,y) in enumerate(((19.051,62.789),(23.597,62.789),(24.401,66.514))):
        if i==1:
            square_table(x,y,0,.721,.721,.537,MARBLE)
        else:round_table(x,y,.407,.567,ASH)
        for k in range(4):
            a=k*HALF
            chair(*at(x,y,a,.895,0),a+pi,
                  (TAUPE,BISCUIT,NAVAL,IVORY)[(k+i)%4],'club')


def _offices():
    """South-side phone rooms and four-place workstations.

    The field guide shows opposing green telephone cubicles, a timber desk
    with two blue swivel chairs on each side of the work bay, pale dividers
    and the recessed low seats beyond. Door hand, widths and repetitions
    fitted to the map, not measured. The dark floor continues into the
    telephone rooms. The other two rooms have the yellow-blue carpet.
    """
    batch('lounge.south.work',65)
    part(26.05,56.199,2.684,26.698,.174,.466,STONE,top=False)
    panel(12.70,53.20,12.774,56.162,SLATE,h=2.51)
    panel(18.298,53.20,18.411,56.162,SLATE,h=2.51)
    for x,n in ((14.186,E),(16.886,W)):
        for i in range(2):
            booth(x,53.896+1.392*i,n,closed=(i==0),green=True)
        a,b=(12.774,14.186) if x<15 else (16.886,18.298)
        panel(a,55.984,b,56.162,LEAF,h=2.51)
    part(15.556,54.681,2.495,5.711,2.962,.054,'wall:8B784E')
    instance('lights.study.iris',15.537,54.849,2.495,lambda:lamp(0,0,0,.053),58)
    # A freestanding jamb, finished in the same plaster as the recesses.
    for x in (13.076,17.974):
        panel(x-.303,56.162,x+.303,56.283,STONE,h=2.647)
    for x in (14.019,17.053):
        panel(x-.17,56.162,x+.17,56.282,TEAK,h=2.477)
    part(15.556,56.222,2.464,5.71,.124,.296,STONE)
    for i in range(2):
        x=20.70825+4.5945*i
        for s in (-1,1):
            a=x+2.23*s
            panel(a-.066,53.20,a+.066,56.232,'wall:75703C',h=2.51)
            u=x+s*1.837
            part(u,54.714,0,.58,2.946,.694,SLATE,top=False)
            part(u,54.714,.694,.655,2.946,.052,BEECH)
            barrier(u,54.714,.656,2.95)
            part(u+s*.256,54.714,.748,.078,2.937,.015,'5F462F')
            # Narrow rounded shoulder at the front of the divider.
            part(u,54.663,.746,.61,.034,.438,'D5CBB6')
            part(u-s*.31,54.663,.746,.043,.035,.401,'D5CBB6')
            barrier(u,54.663,.669,.036)
            for y in (53.985,55.446):
                task(x+s*1.147,y,pi if s<0 else 0.,'2F5865')
                instance('lights.study.iris',x+s*1.297,y,2.495,lambda:lamp(0,0,0,.053),58)
        panel(x-2.164,53.20,x+2.164,53.284,'wall:706955',h=2.513)
        part(x,54.717,2.495,4.594,3.034,.045,'wall:AB976B')
        part(x,53.577,2.484,1.42,.036,.018,'2F2C29')
        part(x,56.23,2.457,4.594,.168,.293,STONE)
    # Framed work entries. The black screen in the installer photograph
    # is not assigned invented content. An information monitor is located
    # at the far end above the passage parallel to the buffet.
    panel(22.298,56.161,23.706,56.313,STONE,h=2.547)
    part(23.002,56.359,1.525,1.283,.094,.742,'metal:343533')
    part(23.002,56.410,1.546,1.234,.014,.702,'151C24')
    barrier(23.002,56.369,1.289,.113)
    for x in (19.048,26.96):
        panel(x-.64,56.16,x+.64,56.313,'wall:77614C',h=2.471)
    plate(18.731,56.338,1.442,.346,.227,N,'lounge_panel_work')
    barrier(18.731,56.325,.354,.037)


def _reclining():
    """Row of deep box seats with a folded walnut writing shelf.

    https://rtwtabizuki.com/airportlounge/33167/ shows the green sound
    lining, chaise, dark cushion and a recess that returns on three sides.
    Repeats share their local coordinates, including the narrow door reveal.
    """
    def module():
        for s in (-1,1):
            part(1.13*s,1.51,0,.096,3.02,2.512,LEAF,top=False)
            part(1.067*s,1.51,1.451,.035,2.886,.027,TEAK)
            part(.916*s,3,0,.529,.165,2.478,STONE,top=False)
            part(.677*s,2.955,0,.063,.224,2.293,TEAK,top=False)
        part(0,.046,0,2.16,.092,2.512,'wall:58513B',top=False)
        part(0,.116,1.451,2.154,.046,.026,TEAK)
        part(0,1.511,2.495,2.357,3.022,.062,'wall:817257')
        part(0,3.,2.292,2.358,.165,.417,STONE)
        part(0,2.976,2.235,1.418,.185,.07,TEAK)

        # Side shelf stands on a single round post.
        for s in (-1,1):
            part(s*.933,1.167,.636,.297,2.15,.039,TEAK)
        part(0,.24,.636,1.58,.299,.039,TEAK)
        cyl(.829,2.164,0,.037,.636,BEECH,8,top=False)
        part(-.179,.973,0,1.223,.853,.163,'metal:6A533D',top=False)
        part(-.179,.973,.162,1.387,1.001,.039,SOFT,top=False)
        slab(-.179,.973,Z+.199,1.448,1.037,.168,.072,OLIVE)
        slab(-.179,.973,Z+.367,1.449,1.033,.081,.072,MINT)
        slab(-.179,.458,Z+.262,1.448,.157,.437,.039,'8D978C')
        slab(-.797,.951,Z+.439,.161,.874,.188,.048,'96A292')
        pillow(-.611,.98,0.,NAVY)
    batch('lounge.south.pods',60)
    for i in range(5):
        x=28.78+2.36*i
        instance('south.chaise',x,53.2,0,module,53)
        instance('lights.study.iris',x+.386,54.893,2.495,lambda:lamp(0,0,0,.053),58)
        for s in (-1,1):
            barrier(x+s*1.113,54.71,.137,3.02)
            barrier(x+s*.933,54.37,.302,2.16)
            barrier(x+s*.913,56.166,.539,.253)
        barrier(x,53.423,2.193,.45)
        barrier(x-.179,54.14,1.45,1.117)
        if i:
            _sconce(x-1.18,56.282,1.911,N)


def _sconce(x,y,h,n):
    a,b=n
    part(x+.02*a,y+.02*b,h-.043,.121 if b else .05,.121 if a else .05,.086,
         COPPER)
    cyl(x+.079*a,y+.079*b,h-.026,.051,.073,SOFT,8)
    cyl(x+.079*a,y+.079*b,h+.046,.063,.014,BRUSHED,8)


def _ceramic(kind):
    """Two presentation objects, inferred from the white/gold and dark
    silhouettes in the display boxes. No specific artist or pattern implied.
    """
    if kind:
        turned(0,0,Z,((.087,0),(.093,.027),(.122,.03),(.165,.12),
              (.193,.231),(.149,.242),(.124,.259),(.075,.308),
              (.055,.362),(.058,.383),(.048,.385)), 'metal:36343B',14)
        for r,h in ((.175,.153),(.161,.117),(.119,.259),(.06,.38)):
            cyl(0,0,h,r+.006,.007,BRUSHED,14,bottom=False)
        return
    # Standing plate carried in a little brass and dark wood easel.
    part(0,0,0,.238,.319,.025,TEAK)
    for s in (-1,1):
        beam((-.019,s*.092,Z+.024),(-.071,s*.106,Z+.265),.014,.014,BRUSHED)
        part(.036,s*.102,.023,.017,.016,.079,BRUSHED)
    def point(a,r,u):return (u-.031*cos(a)*r/.22,r*sin(a),Z+.246+r*cos(a))
    n=28
    for i in range(n):
        a=i*2*pi/n
        b=(i+1)*2*pi/n
        for m,r,u,s,v in ((LINEN,.058,-.026,.158,-.015),
                          (BRUSHED,.158,-.015,.166,-.013),
                          (('F4DF91','E7BE78')[i%2],.166,-.013,.209,.013),
                          (BRUSHED,.209,.013,.22,.015),
                          (SHELL,.22,.015,.216,-.009)):
            quad(point(a,r,u),point(a,s,v),point(b,s,v),point(b,r,u),m)
        kit.tri(point(0.,0.,-.034),point(a,.058,-.026),point(b,.058,-.026),GILT)
        kit.tri(point(0.,0.,-.048),point(a,.216,-.009),point(b,.216,-.009),LINEN)


def _case(x,y,kind):
    # Five sides of optical glass. The brass bottom profile is continuous
    # under the glass. The four invisible return faces are not doubled.
    part(x,y,.992,.661,.73,.046,BRUSHED)
    part(x,y,1.038,.639,.708,.026,LINEN)
    with kit_at(x,y):
        i=len(kit.cur.v)
        _ceramic(kind)
        kit.cur.v[i:]=[(u,v,h+1.064) for u,v,h in kit.cur.v[i:]]
    base=[(x+.321*s,y+.355*t,Z+1.045) for s,t in ((-1,-1),(1,-1),(1,1),(-1,1))]
    cap=[(u,v,Z+1.633) for u,v,z in base]
    for i in range(4):
        quad(base[i-1],base[i],cap[i],cap[i-1],'glass:CAD9D7')
        beam(cap[i-1],cap[i],.007,.006,STEEL)
    quad(*cap,'glass:CAD9D7')


def _bead(c):
    turned(0,0,Z,((.024,0),(.071,.022),(.103,.073),(.104,.118),
           (.076,.171),(.019,.205)),c,10)
    for z,r in ((.071,.104),(.135,.098)):
        cyl(0,0,z,r,.006,'metal:DBB36E',10,bottom=False)


def _gallery():
    """The slatted opening is visible from the cross passage opposite a
    return of the amber/mint panels. Retain a view into the sitting room
    as well as the way around the end of the screen to both buffets.
    """
    batch('lounge.south.craft',69)
    x,y=14.539,60.965
    panel(14.357,58.741,14.721,63.189,'wall:A3937E',h=.753,caps=(False,True))
    part(x,y,.753,.391,4.454,.046,TEAK)
    part(x,y,1.727,.389,4.451,.039,TEAK)
    part(x,y,1.766,.364,4.448,1.832,'wall:B9AB96',top=False)
    for i in range(46):
        part(x,58.763+i*.0979,.798,.035,.014,.931,BRONZE)
    for s in (-1,1):
        part(x,y+s*2.156,.798,.358,.137,.932,STONE)
        part(x+.142*s,y,1.697,.019,4.171,.028,SOFT)
    barrier(x,y,.394,4.458)
    # A low built-in display with several individually mounted ceramic
    # objects. Faceted globes are an interpretation at this photo scale.
    y=67.009
    panel(12.70,63.937,13.324,70.081,STONE,h=.809,caps=(False,True))
    part(13.019,y,.809,.635,6.146,.039,TEAK)
    part(13.013,y,1.758,.632,6.142,1.864,'wall:B2A48F',top=False)
    part(13.017,y,1.719,.64,6.149,.039,BRUSHED)
    part(12.765,y,.847,.138,6.133,.873,'paper:DEBF98')
    barrier(13.021,y,.645,6.152)
    for i in range(3):
        v=64.961+2.046*i
        for j in range(5):
            u=v+(j-2)*.343
            h=(.06,.187,.272,.134,.095)[(j+2*i)%5]
            cyl(13.098,u,.848,.073,h,BRUSHED,7,bottom=False,top=False)
            c=('D1B980','954129','264762','C9BFAF','636541')[(j+i)%5]
            instance('south.bead.'+c,13.098,u,.848+h,lambda:_bead(c),28)
        for j in range(16):
            part(12.861,v+(j-7.5)*.126,.848,.038,.015,.872,BRUSHED)
        part(13.187,v,1.708,.028,1.932,.012,SOFT)
        quad((13.291,v-1.009,Z+.85),(13.291,v+1.009,Z+.85),
             (13.291,v+1.009,Z+1.718),(13.291,v-1.009,Z+1.718),'glass:D2E9E4')
    for i in range(4):
        part(13.019,63.954+i*2.037,.848,.623,.029,.871,COPPER)
    # The island is a thin white span resting on two dark block piers.
    x,y=16.276,65.373
    for s in (-1,1):
        panel(x-.443,y+s*1.157-.481,x+.443,y+s*1.157+.481,TEAK,h=.909)
        part(x,y+s*1.157,.909,.901,.971,.025,GOLD)
    part(x,y,.934,1.136,4.297,.058,MARBLE)
    barrier(x,y,1.141,4.3)
    _case(x,y-.959,1)
    _case(x,y+.959,0)


def _shelf():
    """Long magazine rack. The reverse of the ledge is visible behind
    pale back-to-back settees in https://tabinekotei.com/2025open-kixloungekansai/.
    """
    from retail import art
    batch('lounge.south.library',57)
    x,y=20.145,71.418
    panel(14.641,71.147,25.649,71.689,'wall:704C37',h=.829)
    part(x,y+.071,.829,11.008,.396,.501,'wall:82543C')
    part(x,y-.06,1.330,11.06,.685,.042,TEAK)
    part(x,y-.168,.826,11.021,.287,.034,OAK)
    part(x,y-.289,.859,11.004,.027,.055,BRONZE)
    part(x,y-.292,1.309,10.959,.023,.022,SOFT)
    barrier(x,y-.06,11.064,.693)
    for i in range(11):
        part(15.144+i,y-.274,.086,.992,.012,.738,'wall:835A40')
    for i in range(3):
        for j in range(8):
            u=15.627+i*3.545+j*.268
            h=.314 if (i+j)%3 else .299
            part(u,y-.147,.860,.227,.041,h,LINEN)
            art(u,y-.171,Z+.866+h*.5,.224,h-.019,'lounge_print_booklets',
                (j+i*3)%6,3,2,S,inset=(.02,.016))
    for u in (15.14,19.024,22.343,25.149):
        instance('south.foliage',u,y-.055,1.372,planting,36)


def _fin():
    # Rounded upper corner on the milk-white privacy wing. It is a solid
    # slim sheet right down to the upholstery, not a floating rectangle.
    edge=[(-.347,.421),(.378,.421),(.378,1.27),(-.208,1.27)]
    edge.extend([(-.208-.139*sin(i*pi/8),1.131+.139*cos(i*pi/8)) for i in range(1,5)])
    n=len(edge)
    sides=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    kit.cur.add([(a,y,Z+h) for a in (-.009,.009) for y,h in edge],
                sides+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))],'E3D8C2')


def _quiet():
    # Installer's image of the south wall confirms dark olive paired
    # armrests, cream dividers, light mint cushions and low pedestal trays.
    # The width and seat count of each span are fits to the corridor.
    batch('lounge.south.coves',73)
    part(21.25,74.699,2.326,17.09,1.198,.804,STONE,top=False)
    for a,b in ((12.7,13.059),(18.286,18.96),(23.439,24.117),(29.359,29.81)):
        panel(a,74.1,b,75.30,STONE,h=2.326)
        if b-a>.4:_sconce((a+b)*.5,74.10,1.97,S)
        # No ground block under the sconce at 1.97 m.
    for l,r,n in ((13.059,18.286,5),(18.96,23.439,4),(24.117,29.359,5)):
        x=(l+r)*.5
        p=(r-l)/n
        panel(l,75.034,r,75.30,'wall:555132',h=2.327)
        part(x,74.71,2.295,r-l,.902,.033,'wall:968F51',top=False)
        part(x,74.269,2.271,r-l,.042,.026,BRUSHED)
        part(x,75.022,.893,r-l,.032,.043,SOFT)
        sofa(x,74.63,-HALF,n,p,MOSS,MINT)
        # The headboard is raised to meet the concealed uplight.
        part(x,75.01,.244,r-l,.057,.653,MOSS)
        barrier(x,75.021,r-l,.09)
        for j in range(n):
            a=l+(j+.5)*p
            for t in (-1,1):
                slab(a+t*(p*.5-.068),74.625,Z+.431,.082,.55,.133,.029,
                     '394237',2,base=False)
            if j:
                instance('south.privacy',a-p*.5,74.638,0,_fin,45)
            tray=a-.258
            cyl(tray,74.431,.429,.024,.213,COPPER,8,top=False)
            cyl(tray,74.431,.642,.137,.033,BEECH,16)
            instance('lights.study.iris',a,74.611,2.295,lambda:lamp(0,0,0,.053),46)
    # Two return arrangements appear on the reverse of the display rack.
    # Their backs and low round plates are visible looking along the aisle.
    for x in (16.238,24.038):
        for s in (-1,1):
            sofa(x+s*1.126,72.511,pi if s>0 else 0.,2,.766,'BEAD99')
            for y in (72.046,72.98):
                round_table(x+s*.478,y,.166,.562,TEAK,SEAL)
    sofa(20.143,72.109,HALF,4,.888,'434138',MINT,True)


def _dining():
    """The last seating run behind the hot counter. Dimensions on the
    apron side are uncertain. Preserve a clear path across the counter.
    """
    batch('lounge.south.dining',63)
    panel(29.8,72.145,30.155,75.3,PLASTER)
    gate_board(29.715,73.068,W)
    barrier(29.747,73.068,.115,1.548)
    part(34.797,75.192,0,9.284,.208,1.113,'wall:715442')
    part(34.795,75.218,1.101,9.28,.164,.039,SOFT)
    barrier(34.784,75.19,9.246,.208)
    sofa(34.788,74.675,-HALF,11,.805,'49503E')
    for j in range(11):
        x=34.788+(j-5)*.805
        square_table(x,73.841,HALF,.673,.679,.712,MARBLE)
        chair(x,73.163,HALF,'554A42','timber')
        if j in (1,5,9):_sconce(x,75.3,1.944,S)


def build():
    _border()
    _small()
    _offices()
    _reclining()
    _gallery()
    _shelf()
    _quiet()
    _dining()
