"""Work area, call booths, library tables and window-side massage corner.

https://www.kansai-airport.or.jp/en/service/business/kixlounge
The operator lists 8 telephone booths, 2 meeting booths and 2 recliners.
https://rtwtabizuki.com/airportlounge/33167/
https://quirrow.wordpress.com/2026/12/19/kix-lounge-kansai/
See the bronze leaf, compact laptop desk, printer at the end of the work
counter, long marble slab and two ivory massage chairs facing a service
ledge. Positions within each room and the split of phones between the
two ends are estimates. No private office equipment has been invented.
"""
from math import pi,sin,cos
from random import Random
import kit
from kit import batch, box, block, quad, tube, beam
from retail import slab, turned, art
from lounge_parts import (Z, GILT, BRONZE, STEEL, BLACK, WHITE, PLASTER, STONE,
                          COVE, part, cyl, lamp, panel, plate, barrier, instance,
                          badge, disk_block, film)
from lounge_furniture import (ASH,OAK,BEECH,TAUPE,IVORY,BLUE,GOLD,PEACH,OLIVE,
                              BISCUIT,chair,at,footprint,kit_at)
from lounge_reception import gate_board

WARM='wall:D8CCB8'
GRAIN='wall:E9E1D4'
MARBLE='F2EDE4'
PALE='E6DCCF'
COCOA='7F695F'
TEAL='255159'
LEAF='4A7641'
IRON='metal:413C39'
DOOR='metal:B3915A'
PEWTER='metal:74695E'
WOOD='wall:B99066'
HALF_PI=pi/2


def _armchair(a,c):
    # Boxy arms on black stock and a loose, lightly bevelled cushion. Sets
    # at the long work desk and the window have a shared section.
    for i in (-1,1):
        for j in (-1,1):
            part(*at(0,0,a,i*.25,j*.266),0,.026,.026,.298,IRON,a,top=False)
        part(*at(0,0,a,-.019,i*.304),.272,.647,.062,.408,c,a,top=False)
        part(*at(0,0,a,-.019,i*.304),.680,.645,.059,.017,c,a,bottom=False)
    part(*at(0,0,a,-.297,0),.284,.093,.558,.461,c,a)
    part(0,0,.289,.611,.554,.065,c,a)
    # Rounded corners retain a seam above the yielding under-pad.
    u,v=at(0,0,a,.036,0)
    w,d=(.539,.574) if abs(sin(a))>.71 else (.574,.539)
    slab(u,v,Z+.354,w,d,.104,.082,c,2,base=False)


def armchair(x,y,a,c):
    key='work.club.'+c+'.'+str(round((a%(2*pi))*100))
    instance(key,x,y,0,lambda:_armchair(a,c),52)
    footprint(*at(x,y,a,-.008,0),a,.679,.672)


def _task(x,y,a,c):
    def make():
        for j in range(5):
            t=j*pi*.4
            u,v=.317*cos(t),.317*sin(t)
            cyl(u,v,0,.027,.056,IRON,6,top=False)
            beam((u,v,Z+.056),(0,0,Z+.123),.034,.036,BLACK)
        cyl(0,0,.094,.043,.245,BLACK,8,bottom=False,top=False)
        cyl(0,0,.339,.029,.069,STEEL,8,bottom=False,top=False)
        slab(0,0,Z+.399,.516,.537,.077,.118,c,2)
        for s in (-1,1):
            part(*at(0,0,a,-.191,s*.166),.465,.044,.026,.085,BLACK,a)
            part(*at(0,0,a,-.096,s*.259),.448,.035,.022,.174,IRON,a,top=False)
            part(*at(0,0,a,-.015,s*.259),.622,.201,.038,.027,c,a,bottom=False)
        part(*at(0,0,a,-.205,0),.528,.052,.493,.318,c,a)
    instance('work.task.'+str(round(a*100))+'.'+c,x,y,0,make,42)
    disk_block(x,y,.36)


def booth(x,y,n,*,video=False,closed=False,green=False):
    """Centre of the door sill and unit direction out of the room.

    The phone side opens towards the lounge. A parked leaf is fixed flush
    with the inner jamb. On the closed bays the opening stays visible
    through the tinted insert, but walking into it is disabled.
    """
    a,b=n
    w,d=(2.188,2.183) if video else (1.392,1.412)
    offset=.249 if video else 0.
    def p(u,v):return x-a*u-b*v,y-b*u+a*v
    def rect(u,v,h,l,r,z,c,hit=False,**kw):
        ww,dd=(l,r) if a else (r,l)
        X,Y=p(u,v)
        part(X,Y,h,ww,dd,z,c,**kw)
        if hit:barrier(X,Y,ww,dd)
    height=2.495 if green else 3.12
    head='wall:756A4E' if green else WARM
    side='wall:656238' if green else WARM
    jamb='wall:77503B' if green else PLASTER
    edge='metal:59483F' if green else DOOR
    rect(d-.038,0,0,.076,w,height+.006,head,True,top=False)
    for s in (-1,1):
        rect(d/2,s*(w/2-.043),0,d,.086,height+.006,side,True,top=False)
        r=(w-.963)*.5-s*offset
        rect(.083,s*(w/2-r/2),0,.166,r,2.286,jamb,True)
        rect(.077,offset+s*.469,0,.156,.041,2.287,edge,True)
        rect(d/2,s*(w/2-.09),0,d-.081,.017,.052,PEWTER,True)
    rect(.083,0,2.285,.166,w-.172,height-2.272,head,top=False)
    rect(.073,offset,2.251,.172,.944,.034,edge)
    # Socket and open laptop shelf, checked at desk and standing heights.
    h=.757 if video or green else .994
    depth=.531 if video else .372
    rect(d-.079-depth*.5,0,h-.058,depth,w-.172,.058,WOOD,True)
    rect(d-.08-depth*.5,0,h-.012,depth+.005,w-.178,.015,MARBLE,True)
    rect(d-.087,0,h+.072,.041,.207,.085,BLACK,True)
    for s in (-1,1):
        rect(d-.064,s*.046,h+.099,.011,.025,.03,PEWTER,True)
    instance('lights.study.iris',*p(d-.678,0),height,lambda:lamp(0,0,0,.053),58)
    if green and closed:
        chair(*p(.639,.253),pi if a>0 else 0.,'9F806C','timber',free=True)
    if video:
        _task(*p(d-.872,.263),0,TEAL)
    if closed:
        # Two-way hinged telephone leaf with a small identifying plaque.
        barrier(*p(d*.5,0),*( (d,w) if a else (w,d) ))
        for s in (-1,1):
            rect(.088,s*.411,0,.049,.075,2.246,edge)
        rect(.088,0,0,.049,.749,.119,edge)
        rect(.088,0,2.132,.049,.749,.114,edge)
        quad((*p(.082,.375),Z+.119),(*p(.082,-.375),Z+.119),
             (*p(.082,-.375),Z+2.132),(*p(.082,.375),Z+2.132),'glass:A1AA9E')
        for j in range(16):
            rect(.077,0,.604+j*.071,.004,.747,.013,'D2C7B6')
        for t in (.028,.152):
            rect(t,-.364,.928,.058,.028,.127,IRON,True)
        rect(-.004,-.316,.988,.034,.152,.026,IRON,True)
        badge(*p(.06,0),1.639,n,0,.186)
    else:
        v=offset+.424 if video else -.424
        hinge=.165
        cyl(*p(hinge,v),0,.021,2.23,PEWTER,6,top=False)
        rect(.593,v,0,.89,.044,.104,edge,True)
        rect(.593,v,2.143,.89,.044,.104,edge,True)
        for s in (-1,1):
            rect(.593+s*.415,v,0,.061,.041,2.247,edge,True)
        quad((*p(.208,v),Z+.102),(*p(.978,v),Z+.102),
             (*p(.978,v),Z+2.143),(*p(.208,v),Z+2.143),'glass:C3C9C2')
        rect(.895,v-(.061 if video else -.061),.792,.026,.023,.556,IRON,True)
        for h0 in (.819,1.313):rect(.895,v-(.032 if video else -.032),h0,.027,.068,.027,IRON,True)
    if video:
        # The broad jamb carries the sign outside a work booth.
        plate(*p(-.017,-.687),1.456,.288,.184,n,'lounge_panel_work',BRONZE,.018)
        barrier(*p(-.009,-.687),*((.026,.29) if a else (.29,.026)))
    elif not closed:
        badge(*p(-.018,.595),1.514,n,0,.167)


def _printer(x,y):
    """Office printer under the return. Seen next to the bar-height desks."""
    part(x,y,0,.667,.649,.08,IRON,top=False)
    part(x,y,.078,.736,.733,.611,'DFDDD7',bottom=False)
    for i in range(3):
        part(x,y+.376,.174+i*.153,.658,.017,.141,'F5F2EB')
        part(x,y+.393,.265+i*.153,.213,.019,.021,'93948D')
    part(x,y,.687,.719,.707,.267,BLACK)
    part(x-.212,y+.365,.728,.243,.051,.119,'metal:9F9F96')
    part(x-.212,y+.393,.743,.187,.013,.081,'42656A')
    part(x+.254,y+.353,.719,.174,.062,.217,WHITE)
    part(x-.11,y+.115,.914,.401,.48,.019,'444047')
    slab(x,y,Z+.954,.739,.714,.071,.065,WHITE)
    slab(x+.04,y-.024,Z+1.025,.557,.576,.116,.072,IRON,base=False)
    part(x+.04,y,.997,.486,.428,.018,'C3C4BF')
    barrier(x,y+.022,.744,.786)


def _desks():
    batch('lounge.north.study',66)
    for j in range(4):
        booth(-7.302,75.635+j*1.392,(-1,0),closed=j!=1)
    for j in range(2):
        booth(-6.285,84.867+j*2.188,(-1,0),video=True)
    _printer(-3.458,84.193)
    part(-.643,84.073,0,4.739,.598,.704,'wall:969388',top=False)
    part(-.643,84.077,.705,4.762,.628,.046,MARBLE)
    part(-.643,84.385,.705,4.722,.023,.023,BRONZE)
    barrier(-.643,84.077,4.766,.64)
    for j in range(4):
        _task(-2.376+j*1.151,84.772,-HALF_PI,COCOA if j%2 else TEAL)
    # A vertical wall return holds a departure LCD, printed times below it.
    panel(1.842,83.76,3.809,84.219,WARM)
    gate_board(2.84,84.31,(0,1))
    barrier(2.84,84.266,1.541,.1)
    for x in (-2.911,.311,3.296):
        part(x,86.73,3.101,2.282,.039,.023,'756D68',top=False)
    # Five chairs on each long side. The unoccupied nearest end is the
    # approach from the lounge and remains open to wheelchairs.
    x,y=-.055,87.444
    for s in (-1,1):
        part(x+s*1.819,y,0,.199,1.049,.711,'A39F96',top=False)
        for j in range(5):
            armchair(x+(j-2)*1.067,y+s*1.109,-s*HALF_PI,
                     (TEAL,COCOA)[(j+(s>0))%2])
    part(x,y,.707,5.543,1.512,.041,OAK)
    part(x,y,.748,5.542,1.51,.017,MARBLE,bottom=False,top=False)
    film([(x+i*2.771,y+j*.755,Z+.765) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],
         'lounge_film_carrara')
    barrier(x,y,5.548,1.512)


def _capsule():
    # Model through the arm and foot profiles; these do not share the
    # generic club-chair parts. Backing, upholstered shell and ankle wells.
    inset='3E3835'
    linen='E9DCD0'
    band='A99481'
    slab(-.034,0,Z,.98,.786,.149,.116,IRON,2,base=False)
    slab(-.084,0,Z+.149,1.29,.929,.204,.149,band,3,base=False)
    # Continuous moulding. Every section returns from arm to seat to
    # the other arm, so the concave headrest has no open back or seam.
    # x, belly, shoulder, outside half-width, inside cushion height.
    blocks=((-1.004,.702,.85,.121,.931),(-.961,.509,1.07,.296,1.21),
            (-.825,.327,1.264,.419,1.388),(-.673,.245,1.338,.492,1.438),
            (-.534,.2,1.329,.514,1.365),(-.436,.177,1.278,.532,1.152),
            (-.35,.169,1.190,.546,.938),(-.264,.162,1.084,.549,.636),
            (-.119,.154,.939,.542,.484),(.047,.154,.834,.523,.471),
            (.225,.173,.791,.494,.483),(.405,.201,.816,.472,.486),
            (.521,.254,.812,.448,.455),(.601,.326,.765,.432,.411),
            (.639,.394,.681,.407,.428))
    stations=[]
    for j in range(len(blocks)-1):
        a,b,c,d=(blocks[max(0,min(k,len(blocks)-1))] for k in (j-1,j,j+1,j+2))
        stations.extend([b,tuple((9*(u+v)-l-r)/16 for l,u,v,r in zip(a,b,c,d))])
    stations.append(blocks[-1])
    pts=[]
    for x,h,t,w,c in stations:
        z=t-h
        ridge=max(c-.026,t-.011)
        cap=t+.45*max(0,c-t)
        cross=((0,h),(.649*w,h+z*.042),(.881*w,h+z*.141),(.981*w,h+z*.309),
               (w,h+z*.601),(.996*w,h+z*.688),(.979*w,h+z*.795),
               (.927*w,h+z*.912),(.863*w,cap-.027),(.789*w,cap),
               (.739*w,ridge),(.698*w,ridge*.841+c*.159),(.672*w,ridge*.21+c*.79),
               (.565*w,.055*ridge+.945*c),(.398*w,c+.001),(0,c))
        pts.extend((x,v,Z+a) for v,a in cross)
        pts.extend((x,-v,Z+a) for v,a in cross[-2:0:-1])
    n=30
    faces=[]
    for j in range(len(stations)-1):
        for k in range(n):
            i=j*n+k
            t=j*n+(k+1)%n
            faces.append((i,t,t+n,i+n))
    ends=(tuple(range(n-1,-1,-1)),tuple(range(len(pts)-n,len(pts))))
    start=len(kit.cur.m)
    kit.cur.add(pts,faces+list(ends),linen,len(faces))
    for j,(x,*_) in enumerate(stations[:-1]):
        if -.943<x<.596:
            for k in (4,25):kit.cur.m[start+j*n+k]=band
        if x>-.496:
            for k in range(11,19):kit.cur.m[start+j*n+k]=inset
    for side in (-1,1):
        y=side*.171
        slab(.657,y,Z+.138,.47,.323,.253,.112,linen)
        slab(.606,y,Z+.389,.387,.253,.195,.12,inset,2,base=False)
        slab(.646,y,Z+.538,.368,.166,.063,.073,'776761',2,base=False)
    # Gooseneck remote, screen and brass cable raceway. Controls face the user.
    tube((.406,-.447,Z+.754),(.392,-.47,Z+1.126),.016,PEWTER,8)
    part(.394,-.469,1.091,.034,.109,.192,IRON)
    part(.375,-.469,1.126,.006,.096,.134,'47555A')
    lead=[(.392,-.47,1.13),(.413,-.492,.923),(.468,-.496,.717),(.492,-.501,.347),
          (.474,-.496,.067),(.551,-.489,.014)]
    for a,b in zip(lead,lead[1:]):
        tube((a[0],a[1],Z+a[2]),(b[0],b[1],Z+b[2]),.008,BLACK,6,caps=(False,False))
    part(.887,-.489,.001,.916,.072,.013,'9F734B',top=True)
    tube((1.258,-.489,Z+.012),(1.37,-.489,Z+.196),.009,BLACK,6)


def _plants():
    slab(0,0,Z,.341,.612,.163,.069,'C69F6D',3,base=False)
    slab(0,0,Z+.161,.313,.572,.019,.081,'534432',2,base=False)
    rng=Random(71)
    for i in range(49):
        t=i*2.399
        y=rng.uniform(-.211,.211)
        z=Z+.181
        r=rng.uniform(.104,.25)
        u,v=.08*cos(t),.084*sin(t)
        x,y0=u*.485,y+.631*v
        mid=u,y+v,z+r*.63
        tip=2*u,y+v*2,z+r*.849
        edge1=u+v*.548,y+v-u*.544,z+r*.485
        edge2=u-v*.548,y+v+u*.544,z+r*.485
        c=rng.choice(('3C5735','597642','789046','5A893B','60751E'))
        quad((x,y0,z),edge1,tip,mid,c)
        quad((x,y0,z),mid,tip,edge2,c)


def _massage():
    batch('lounge.north.rest',54)
    for y in (91.238,93.199):
        x=-4.013
        instance('work.recliner',x,y,0,_capsule,49)
        barrier(x-.054,y,1.906,1.124)
        part(x+1.374,y-.489,.153,.042,.124,.109,IRON)
        barrier(x+1.374,y-.489,.042,.124)
    part(-2.268,92.197,0,.716,3.882,.697,STONE,top=False)
    part(-2.268,92.197,.697,.739,3.882,.028,ASH)
    barrier(-2.268,92.197,.741,3.885)
    # The plaque and control identifier occupy the end of the small wall.
    badge(-2.269,90.237,.529,(0,-1),3,.231)
    for u in (1.82,5.824):
        part(u,92.212,0,.699,3.756,.711,STONE,top=False)
        part(u,92.212,.709,.722,3.76,.041,ASH)
        barrier(u,92.212,.724,3.76)
        instance('work.sprig',u,92.212,.750,_plants,32)
        for sign in (-1,1):
            for j in range(3):
                y=90.947+j*1.225
                armchair(u+sign*.759,y,0 if sign>0 else pi,
                         ('8B817B','7F959B','B4B1A6')[j])
                part(u+sign*.751,y+.489,0,.766,.286,.657,ASH,top=False)
                part(u+sign*.751,y+.489,.657,.774,.296,.023,MARBLE)
                barrier(u+sign*.751,y+.489,.777,.298)
    # On the far side of the departures panel the same wall bar continues.
    part(5.89,84.071,0,4.132,.616,.711,'wall:A8A49B',top=False)
    part(5.89,84.072,.711,4.137,.624,.034,MARBLE)
    barrier(5.89,84.072,4.138,.626)
    for j in range(3):_task(4.65+1.211*j,84.762,-HALF_PI,(TEAL,COCOA,TEAL)[j])


def build():
    _desks()
    _massage()
