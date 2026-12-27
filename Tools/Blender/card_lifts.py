"""Two pairs of closed passenger lifts, T1 international departures.

The two lower headers, steps, glazed frame, dark panels, small call lights,
side sign for gates and yellow tactile pads are taken from these views:
https://averylives.com/kansai-airport-north-lounge-jcb-review/  (4, 5)
https://blog.ruikorea.com/kixlounge/
https://tooaruki.com/ab/27742/  (IMG_5963)
https://rtwtabizuki.com/airportlounge/39645/  (IMG_8772-13)
https://b0y0.com/blog/articles/76  (April 2026, new name)
The through opening at north and same-side doors at south fit the two
upper lobbies. No current dimensioned shaft plans or machinery drawings
were found. Dark door vision inserts are opaque. No car or ride is drawn.
"""
import kit
from kit import batch, block, box, duplicate, prototype, quad, sign, tube
from card_fit import (F2, F3, SIDES, NORTH, SOUTH, STEEL, CHROME, SATIN, WHITE,
                      GRIP, GLASS, DARK, panel)
from card_stairs import tactile

LOWER_HEAD=2.505
UPPER_HEAD=2.290
CASE='metal:B4B8B6'
DUSK='metal:646767'
SLOT='29282D'
SHADOW='metal:27262B'
RAIL='metal:848B8D'
RED='A92D29'


def _portal(n):
    """One recessed door set. Positive local depth points towards the hall."""
    prototype('card.lift.portal.'+str(n))
    def part(x,d,h,w,b,t,m,caps=(True,True)):
        box((x,n*d,h),(w,b,t),m,caps=caps)
    # Offset trim, line of the door gap and a full metal threshold.
    part(0,-.12,1.047,1.032,.112,2.094,SHADOW,(False,True))
    for i in (-1,1):
        x=i*.252
        part(x,-.047,1.034,.499,.034,2.052,CASE)
        part(x,-.026,1.147,.218,.011,1.286,DUSK)
        part(x,-.018,1.147,.197,.006,1.261,SLOT)
        part(x-i*.081,-.014,1.146,.004,.003,1.246,'625C56')
        u=x+i*.159
        part(u,-.026,1.204,.081,.011,.117,'F4EEE6')
        sign((u,-n*.017,1.204),.079,.115,(0,n),'card_film_smoke')
        part(i*.544,-.066,1.045,.078,.178,2.09,STEEL,(False,True))
        part(i*.512,.023,1.049,.009,.007,2.072,SATIN)
        part(i*.581,-.074,1.055,.012,.174,2.11,RAIL)
    part(0,-.066,2.090,1.021,.178,.048,STEEL)
    part(0,-.053,.005,1.009,.152,.010,CHROME,(False,True))
    for j in range(3):
        part(0,-.010-j*.012,.010,.990,.004,.002,DUSK)
    # Small backlit floor indicator and two call levels on the same jamb.
    p=-n*.622
    part(p,-.049,1.072,.126,.169,2.144,SATIN,(False,True))
    part(p,.039,1.497,.101,.011,.152,SHADOW)
    part(p,.043,.239,.114,.015,.186,CHROME)
    part(p,.052,.239,.026,.011,.042,RAIL)
    part(p,.043,1.103,.056,.014,.056,'27518C')
    sign((p,n*.054,1.103),.054,.054,(0,n),'card_film_wheel')
    for z in (1.316,1.008):
        for d,e,r,m in ((.034,.053,.021,SHADOW),(.053,.058,.017,CHROME),(.058,.061,.011,'DDD6C2')):
            tube((p,n*d,z),(p,n*e,z),r,m,10,caps=(False,True))
        for j in range(3):
            part(p-.008+j*.008,.040,z-.038,.003,.006,.004,WHITE)
    part(0,-.066,2.170,1.169,.178,.112,STEEL)


def _doors(s):
    """Register both ends outside the jamb with independent call radii."""
    a,b,c,d=s.shaft
    mid=(a+c)/2
    half=1.585 if s is NORTH else 1.28
    centers=mid-half,mid+half
    y3,n3=(d,1) if s is NORTH else (b,-1)
    bank='card'+s.name+'Lift'
    name='北侧信用卡贵宾厅' if s is NORTH else '南侧会员贵宾厅'
    for j,x in enumerate(centers):
        key=bank+('B' if j else '')
        loc2=[round(x,4),round(b-.765,4),F2,180,-2]
        loc3=[round(x,4),round(y3+n3*.765,4),F3,0 if n3>0 else 180,-2]
        kit.world.setdefault('elevators',[]).append([key,name+'专梯',loc2,loc3])
    batch('card.lift.landings.'+s.key,81)
    for y,z,n,floor in ((b,F2,-1,2),(y3,F3,n3,3)):
        for x in centers:
            duplicate('card.lift.portal.'+str(n),(x,y,z),81)
            sign((x-n*.622,y+n*.049,z+1.497),.090,.139,(0,n),
                 'card_lcd_digit_'+str(floor))
            if floor==2:
                box((x,y-n*.054,z+2.308),(1.18,.174,.389),'30292D')
                sign((x,y+n*.037,z+2.308),1.148,.385,(0,n),'card_panel_header_'+s.key)
            tactile(x-n*.546,y+n*.422,z,2,along_x=False)
        # Rail ends return into the posts. A central black infill carries the
        # lower two-language heading and lift pictogram above the handrail.
        if floor==2:
            box((mid,y-n*.003,z+1.252),(.468,.073,2.504),'221F22',caps=(False,True))
            sign((mid,y+n*.039,z+1.747),.464,1.493,(0,n),'card_panel_lift_'+s.key)
        joins=[a+.106,centers[0]-.754,centers[0]+.754,centers[1]-.754,
               centers[1]+.754,c-.106]
        for i,p in enumerate(joins):
            h=LOWER_HEAD if floor==2 else UPPER_HEAD
            box((p,y+n*.025,z+.903),(.046,.052,1.795),CHROME)
            box((p,y+n*.051,z+.895),(.033,.011,1.765),SATIN)
            box((p,y+n*.034,z+.018),(.099,.113,.036),CHROME,caps=(False,True))
            tube((p,y+n*.051,z+.922),(p,y+n*.093,z+.922),.015,CHROME,8)
            # Glass guards between the steel uprights, including the
            # returns from each landing post to the narrow call mullion.
            if i%2==0:
                q=joins[i+1]
                quad((p,y,z+.053),(q,y,z+.053),(q,y,z+h-.021),(p,y,z+h-.021),GLASS)
                box(((p+q)/2,y,z+.029),(q-p,.075,.058),SATIN,caps=(False,True))
                tube((p,y+n*.098,z+.922),(q,y+n*.098,z+.922),.021,GRIP,10)
    # Side return and the indigo gate panel in the South approach photos.
    for x,n in ((a,-1),(c,1)):
        for y in (b+.129,(b+d)*.5,d-.118):
            box((x+n*.025,y,F2+.916),(.054,.052,1.832),STEEL,caps=(False,True))
            box((x+n*.034,y,F2+.021),(.111,.116,.042),CHROME,caps=(False,True))
            tube((x+n*.041,y,F2+.922),(x+n*.101,y,F2+.922),.014,CHROME,7)
        tube((x+n*.098,b+.129,F2+.922),(x+n*.098,d-.109,F2+.922),.021,GRIP,10)
    if s is SOUTH:
        y=b+.90
        box((a-.061,y,F2+1.563),(.076,1.232,.942),'28293A')
        sign((a-.104,y,F2+1.563),1.210,.913,(-1,0),'card_panel_gates_s')
        for v in (y-.637,y+.637):
            box((a-.075,v,F2+1.548),(.062,.043,1.282),STEEL)
            for k in (1.140,1.989):
                tube((a-.044,v,F2+k),(a+.049,v,F2+k),.019,CHROME,8)
        extinguisher(a+.368,b-.165,F2,(0,-1))
    return centers


def extinguisher(x,y,z,normal,*,tray=True):
    """Red cylinder with a slotted satin tray, release lever and black hose."""
    nx,ny=normal
    w=.246 if ny else .206
    d=.206 if ny else .246
    if tray:
        box((x,y,z+.025),(w,d,.05),CHROME,caps=(False,True))
        for i in (-1,1):
            box((x-ny*.116*i,y+nx*.116*i,z+.137),
                (.206 if nx else .014,.206 if ny else .014,.227),STEEL)
        box((x+.097*nx,y+.097*ny,z+.125),(.014 if nx else w,d if nx else .014,.249),
            SATIN,caps=(False,True))
        sign((x+.109*nx,y+.109*ny,z+.201),.136,.049,normal,'card_panel_fire')
        block(x-w/2-.009,y-d/2-.009,x+w/2+.009,y+d/2+.009,z)
    else:
        tube((x,y,z),(x,y,z+.05),.090,'AC2723',14,caps=(False,True))
    for a,b,r,m in ((.05,.316,.070,RED),(.316,.344,.061,RED),(.344,.369,.027,CHROME)):
        tube((x,y,z+a),(x,y,z+b),r,m,12,caps=(False,True))
    p=x+.031*nx,y+.031*ny
    kit.beam((p[0]-.019*ny,p[1]+.019*nx,z+.367),
             (x+.093*ny,y-.093*nx,z+.400),.026,.015,'B92E29')
    kit.beam((x,y,z+.358),(x+.098*ny,y-.098*nx,z+.362),.025,.012,CHROME)
    v=x-.096*ny,y+.096*nx
    tube((x,y,z+.354),(*v,z+.329),.014,SHADOW)
    tube((*v,z+.329),(*v,z+.105),.013,SHADOW)


def _shaft(s):
    """Continuous corner uprights, mechanical guides and perforated screens."""
    a,b,c,d=s.shaft
    l,r=_doors(s)
    batch('card.lift.frame.'+s.key,167)
    top=F3+UPPER_HEAD
    center=(a+c)/2
    mid=(d+b)/2
    block(a-.121,b-.121,c+.121,d+.041,F2)
    block(a-.087,b-.124,c+.087,d+.124,F3)
    for x in (a+.079,center,c-.079):
        for y in (b+.088,d-.088):
            panel(x-.066,y-.065,x+.066,y+.065,F2,top,STEEL,caps=(False,False))
            panel(x-.070,y-.070,x+.070,y+.070,F2,F2+.073,CHROME,caps=(False,True))
            panel(x-.054,y-.071,x+.054,y-.065,F2+.079,top-.005,SATIN)
    for z,h in ((F2+LOWER_HEAD,.151),(F3-.358,.346),(top-.064,.064)):
        for x in (a+.08,c-.08):
            panel(x-.071,b+.16,x+.071,d-.16,z,z+h,RAIL)
        for y in (b+.080,d-.080):
            panel(a+.012,y-.073,c-.012,y+.073,z,z+h,CHROME)
            panel(a+.028,y-.078,c-.028,y+.078,z+h-.018,z+h+.003,SATIN)
    panel(a,b,c,d,top,top+.038,STEEL)
    # The ground reception floor is a finished host slab. On the upper
    # floor the shaft plate itself runs all the way up to the door sills.
    panel(a,b,c,d,F3-.432,F3,'wall:B6BBB9')
    # Full height side panes are individual sheets so the rear vanes,
    # drive guides and the dark perforated front screen show through.
    levels=(F2,F2+LOWER_HEAD+.064,F3-.107,top-.03)
    for z,h in zip(levels,levels[1:]):
        for x in (a+.038,c-.038):
            quad((x,b+.120,z),(x,d-.120,z),(x,d-.120,h),(x,b+.120,h),GLASS)
        for y in (b+.124,d-.124):
            if z==F2 and y<mid:
                continue
            if z>=F3-.11 and (y>mid)==(s is NORTH):
                continue
            quad((a+.105,y,z),(c-.105,y,z),(c-.105,y,h),(a+.105,y,h),GLASS)
    for x in (l,r):
        for off in (-.784,.784):
            p=x+off
            panel(p-.041,mid-.115,p+.041,mid+.115,F2,top,DUSK,caps=(False,False))
            panel(p-.056,mid-.108,p+.056,mid-.086,F2,top,SATIN,caps=(False,False))
            for j in range(10):
                z=F2+j*.850+.603
                panel(p-.065,mid-.154,p+.065,mid+.151,z,z+.036,CHROME)
            tube((p,mid+.147,F2+.238),(p,mid+.147,top),.014,SHADOW,7)
            for z in (.245,.783):
                box((p,mid,F2+z),(.162,.337,.053),'BC9927')
        # Sheet is behind the lintel and the outer glass, with an edge
        # frame. A small repeated printed grille saves thousands of holes.
        z=F2+LOWER_HEAD+.164
        h=F3-.468-z
        for y,n in ((b+.211,-1),(d-.211,1)):
            box((x,y,z+h*.5),(1.200,.049,h),RAIL)
            sign((x,y+.030*n,z+h*.5),1.170,h-.048,(0,n),'card_panel_mesh')
            for i in (-1,1):
                box((x+i*.627,y,z+h*.5),(.054,.101,h+.097),STEEL)
    # Side rails, kick strip and the narrow service deck at the back wall.
    for x in (a+.076,c-.076):
        box((x,mid,F2+.040),(.09,d-b-.28,.080),SATIN,caps=(False,True))
    box((center,d-.062,F2+.039),(c-a-.22,.088,.078),SATIN,caps=(False,True))


def build():
    for n in (-1,1):
        _portal(n)
    for s in SIDES:
        _shaft(s)
