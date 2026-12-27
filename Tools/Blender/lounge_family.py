"""Nursing and family corner on the landside end of North Side.

The physical placard shows two diagonal privacy compartments, the sink,
hot water and the microwave. The reverse photo shows a pale blue S seat,
a high chair, two blue perimeter benches and the wall flight display.
https://quirrow.wordpress.com/2026/12/19/kix-lounge-kansai/
Three private rooms of ten are separately listed by the airport:
https://www.kansai-airport.or.jp/en/service/business/kixlounge
Their external location is fitted to the three recesses on the guest map:
https://happy-ambassador.net/2026/02/02/in-kansai-international-aiport-kix-lounge-kanasai/
No interior view of these three is available. Keep the doors closed. The
10-person table photographed beside a printer belongs in the work bay.
"""
from math import pi,cos,sin
import kit
from kit import batch, block, quad, beam, tube
from retail import slab, turned
from lounge_parts import (Z,PLASTER,STEEL,BLACK,WHITE,GILT,BRONZE,STONE,
                          part,barrier,polygon_block,panel,plate,cyl,arc_box,
                          disk_block,lamp,instance)
from lounge_furniture import (at,chair,round_table,square_table,sofa,footprint,
                              BLUE,ASH,IVORY,PEACH,TAUPE,CORAL,MARBLE,OAK)
from lounge_north import _sweep, _arc_footprint
from lounge_reception import gate_board

BASE='wall:D8C9B9'
UPPER='wall:B7A89A'
LOW='wall:C3AE94'
CUT='metal:876E53'
GOLD='metal:DBAB65'
RED='A63927'
CLOTH='E2D4C3'
MIST='7497A8'
RIM='paper:FFE0AD'
ALMOND='E5D3BA'
SAND='A58266'
DOOR='wall:B18F6B'
NORTH=-35.04
RIGHT=-31.17
PARTY=-26.24


def _gather(x,y,a,length,base,top,tone,folds=11,depth=.029,*,hit=True):
    """Folds gathered at one jamb, with open floor in front of the gap."""
    def pt(i,z):
        u=depth*sin(i*pi/2)*(.95 if z==top else 1.)
        v=length*(i/(folds*4)-.5)
        return *at(x,y,a,u,v),Z+z
    for j in range(4*folds):
        quad(pt(j,base),pt(j+1,base),pt(j+1,top),pt(j,top),tone)
    if hit:footprint(x,y,a,depth*2+.006,length)


def _privacy():
    # Two folding leaves on a shared track. Split the stops up to the
    # thickness of the divider to keep both approaches accessible.
    x,y=-33.96,56.524
    a=-pi/4
    def point(u,v):return at(x,y,a,u,v)
    w,d=1.247,1.623
    l,r=point(-.054,-w),point(-.054,w)
    part(x,y,0,.108,w*2+.083,3.128,BASE,a,top=False)
    for k in (-1,0,1):
        u,v=point(d*.5,k*w)
        part(u,v,0,d,.073,3.127,'wall:987F65',a,top=False)
        part(u,v,0,d+.002,.082,.056,CUT,a)
        polygon_block([point(p,k*w+t) for p,t in ((0,-.042),(d,-.042),(d,.042),(0,.042))],.063)
    # Close only the area behind the back and outside jamb, where the
    # fitted installation meets the existing buffet enclosure.
    polygon_block([point(.055,-w),point(.055,w),point(d,w-.037),
                   (RIGHT,point(d,w-.037)[1]),(RIGHT,57.694),(NORTH,57.694),
                   (NORTH,55.42),l],.071)
    panel(NORTH,57.529,RIGHT-.15,57.694,PLASTER)
    q=point(d-.041,w)
    panel(q[0]-.005,q[1]-.062,RIGHT-.15,57.529,BASE)
    for s in (-1,1):
        lane=w*.5*s
        chair(*point(.472,lane+.057),a,RED)
        round_table(*point(1.013,lane+.295*s),.192,.539,ASH)
        u,v=point(d,lane)
        part(u,v,2.147,.035,w,.037,CLOTH,a)
        cyl(u,v,2.184,.011,.94,STEEL,6,top=False)
        u,v=point(d,s*(w-.164))
        _gather(u,v,a,.251,.035,2.145,'F3E6DA',10,.036)
        u,v=point(d,s*(w-.29))
        part(u,v,.028,.058,.035,2.117,CLOTH,a)
        for h in (.895,1.077):
            part(*point(d+.044,s*(w-.29)),h,.086,.021,.021,CLOTH,a)
        u,v=point(d+.081,s*(w-.29))
        part(u,v,.895,.019,.019,.203,WHITE,a)
        footprint(u,v,a,.135,.08)
        instance('lights.study.iris',*point(.684,lane),3.12,lambda:lamp(0,0,0,.053),58)


def _counter():
    # Warm white L-shaped millwork. The front returns clip to the inner wall.
    panel(NORTH,53.2,-34.373,55.082,'wall:E6DED2',h=.821)
    panel(-34.373,53.2,-31.372,53.858,'wall:E6DED2',h=.821)
    part(-34.701,54.143,.821,.678,1.889,.044,WHITE)
    part(-32.855,53.53,.821,2.998,.685,.044,WHITE)
    block(NORTH,53.2,-34.348,55.094,Z)
    block(-34.37,53.20,-31.335,53.874,Z)
    for j in range(5):
        x=-34.103+j*.578
        part(x,53.865,.091,.573,.016,.708,'EFE7D9')
        part(x+.208,53.879,.698,.024,.017,.023,CUT)
    block(-34.39,53.868,-31.372,53.89,Z)
    for j in range(3):
        y=54.073+j*.402
        part(-34.361,y,.091,.023,.398,.708,'EFE7D9')
    part(-34.036,53.227,.865,1.786,.054,.101,WHITE)
    part(-34.937,54.154,.865,.053,1.876,.101,WHITE)
    # Small inset sink with stainless lip and gooseneck.
    slab(-34.631,54.367,Z+.865,.341,.398,.012,.069,STEEL,3,base=False)
    slab(-34.631,54.367,Z+.877,.284,.355,.005,.056,'60564E',3,base=False)
    cyl(-34.812,54.369,.866,.022,.187,STEEL,8,bottom=False)
    tube((-34.812,54.369,Z+1.045),(-34.688,54.369,Z+1.044),.014,STEEL,8)
    cyl(-34.688,54.369,1.009,.014,.039,STEEL,8)
    # Hot-water unit and microwave.
    slab(-34.667,54.851,Z+.865,.389,.261,.521,.028,'DDD7CC',2,base=False)
    part(-34.462,54.848,.966,.033,.233,.256,STEEL)
    part(-34.463,54.877,1.274,.026,.143,.06,'382A2A')
    for j in range(4):
        part(-34.448,54.806+j*.035,1.24,.012,.022,.019,('906354','6C7887')[j%2])
    part(-34.21,53.538,.865,.501,.349,.266,WHITE)
    part(-34.263,53.722,.911,.338,.019,.168,'3B3434')
    for j in range(3):part(-34.026,53.719,.935+.051*j,.044,.018,.02,STEEL)
    # A recessed changing station and step on the short return.
    slab(-32.18,53.626,Z+.865,.754,.537,.075,.109,'CBB39A')
    for s in (-1,1):
        part(-32.18+.38*s,53.623,.864,.027,.582,.169,WHITE)
    slab(-32.18,53.908,Z,.616,.365,.078,.133,'C9B7A4',4,base=False)
    barrier(-32.18,53.919,.612,.345)


def _seat(x,y,a,n,pitch):
    # Two-tone fixed settee. Pale upholstered back and seat are distinct
    # from the brighter metal plinth.
    w=n*pitch
    part(x,y,0,.708,w,.119,GOLD,a,top=False)
    part(x,y,.119,.724,w,.027,RIM,a,top=False)
    part(*at(x,y,a,-.295,0),.137,.173,w,.65,ALMOND,a)
    part(*at(x,y,a,-.295,0),.787,.192,w,.022,ASH,a)
    for j in range(n):
        v=(j-(n-1)*.5)*pitch
        part(*at(x,y,a,.065,v),.146,.627,pitch-.006,.249,'173654',a)
        part(*at(x,y,a,-.201,v),.395,.175,pitch-.007,.372,'C7B6A4',a)
        part(*at(x,y,a,.382,v),.167,.008,.117,.054,BLACK,a)
    footprint(x,y,a,.783,w)


def _highchair(x,y):
    for s in (-1,1):
        for t in (-1,1):
            beam((x+s*.232,y+t*.205,Z),(x+s*.179,y+t*.148,Z+.633),.035,.036,OAK)
        part(x+s*.222,y,.031,.036,.544,.032,ASH)
        part(x,y+s*.188,.614,.376,.04,.043,ASH)
    part(x,y,.479,.362,.344,.036,ASH)
    slab(x,y,Z+.515,.354,.34,.025,.038,'352820')
    part(x-.185,y,.537,.04,.38,.303,OAK)
    part(x+.126,y,.249,.202,.384,.025,OAK)
    part(x+.196,y,.538,.033,.027,.149,BLACK)
    slab(x+.209,y,Z+.664,.315,.462,.028,.091,ASH)
    barrier(x+.077,y,.586,.55)


def _family():
    batch('lounge.north.family',46)
    # The bank against the kitchen forms the non-public back-of-house
    # boundary of the concave buffet counter and the nursery.
    panel(-40.60,53.2,NORTH,55.33,BASE)
    panel(NORTH,55.33,-34.977,57.529,BASE)
    panel(-34.992,55.082,-34.687,55.41,BASE)
    panel(RIGHT-.15,53.2,RIGHT,53.913,LOW)
    panel(RIGHT-.15,55.826,RIGHT,59.261,LOW)
    part(RIGHT-.075,54.869,2.225,.151,1.913,.91,LOW,top=False)
    part(RIGHT-.079,54.869,2.214,.153,1.913,.025,CUT)
    for y in (53.928,55.814):
        part(RIGHT-.079,y,0,.153,.034,2.224,CUT)
        barrier(RIGHT-.079,y,.154,.034)
    _gather(RIGHT-.08,54.269,0,.659,.063,2.216,'BDAB96',14,.042)
    panel(RIGHT,53.2,PARTY,53.239,LOW)
    panel(PARTY-.178,53.239,PARTY,59.261,LOW)
    part(PARTY-.194,56.204,1.774,.039,5.93,1.361,UPPER,top=False)
    part(RIGHT+.016,57.539,1.774,.039,3.423,1.361,UPPER,top=False)
    barrier(PARTY-.194,56.204,.039,5.93)
    barrier(RIGHT+.016,57.539,.039,3.423)
    plate(RIGHT+.018,56.139,1.511,.354,.339,(1,0),'lounge_panel_nursing',BRONZE,.023)
    part(RIGHT+.02,56.139,1.102,.041,.115,.218,STEEL)
    barrier(RIGHT+.016,56.139,.053,.358)
    _highchair(RIGHT+.344,56.297)
    # A central, shallow S-piece formed from two opposed half rounds.
    for j in range(2):
        x,y=-28.759,56.101+1.439*j
        a=-pi/2+pi*j
        b=a+pi
        arc_box(x,y,0,.051,.678,a,b,.153,GOLD,18,bottom=False,top=False)
        arc_box(x,y,.153,.052,.681,a,b,.042,RIM,18,bottom=False,top=False)
        _sweep(x,y,a,b,((.04,.195),(.686,.195),(.719,.232),(.719,.379),
                        (.677,.426),(.04,.426)),MIST,18)
        _sweep(x,y,a+.106,b-.106,((.012,.414),(.187,.414),(.175,.615),
                                  (.123,.677),(.015,.68)),ALMOND,18)
        _arc_footprint(x,y,0,.721,a,b)
        for t in (a+.59,b-.59):
            u,v=at(x,y,t,.473,0)
            cyl(u,v,.426,.048,.203,CUT,8,bottom=False,top=False)
            cyl(u,v,.629,.173,.023,ASH,14)
    _seat(-28.294,53.654,pi/2,4,.907)
    _seat(-26.837,56.744,pi,5,.974)
    _seat(-30.748,57.952,0,3,.843)
    plate(PARTY-.317,56.818,2.081,1.561,.881,(-1,0),
          'lounge_lcd_prem_dep',BLACK,.111)
    _privacy()
    _counter()


def _rooms():
    batch('lounge.north.group',53)
    # Recessed meeting-room frontages from the illustrated diagram.
    # Nominal 10-person rooms. Stop at the leaf, leave interiors unassigned.
    right=-12.94
    span=(right-PARTY)/3
    panel(PARTY,53.20,right,57.826,BASE)
    for j in range(3):
        x=PARTY+span*(j+.5)
        panel(x-span/2,57.826,x-.659,58.317,PLASTER)
        panel(x+.659,57.826,x+span/2,58.317,PLASTER)
        part(x,58.071,2.217,1.322,.486,.91,PLASTER,top=False)
        part(x,57.871,0,1.318,.092,2.221,CUT)
        part(x,57.927,.009,1.265,.039,2.172,DOOR)
        part(x+.508,57.978,.886,.033,.092,.503,CUT)
        part(x+.508,58.016,.886,.033,.049,.503,CUT)
        barrier(x,57.924,1.32,.251)
        plate(x-.974,58.339,1.483,.344,.132,(0,1),
              'lounge_panel_reserved',BRONZE,.025)
        barrier(x-.974,58.326,.349,.04)
        for k in (-1,1):
            part(x+k*.669,58.061,0,.039,.501,2.219,CUT)
            barrier(x+k*.669,58.061,.039,.503)
        instance('lights.study.iris',x,58.725,3.12,lambda:lamp(0,0,0,.053),58)
    # Shared seats outside the room fronts leave a through route in front
    # of all three thresholds. Short tables are taken from the open areas.
    for i in range(5):
        x=PARTY+1.292+i*2.608
        y=60.941
        square_table(x,y,0,1.337,.716,.722,MARBLE)
        for s in (-1,1):
            for k in (-1,1):
                chair(x+s*.726,y+k*.364,0 if s<0 else pi,
                      (TAUPE,IVORY,PEACH)[(i+(s>0))%3],'timber')


def build():
    _family()
    _rooms()
