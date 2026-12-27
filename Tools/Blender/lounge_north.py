"""The North Side of the main international KIX Lounge Kansai.

Set out from the central photograph and the traveller directory:
https://www.nomurakougei.co.jp/en/achievements/page/kansai-international-airport-kix-lounge-kansai/
https://happy-ambassador.net/2026/02/02/in-kansai-international-aiport-kix-lounge-kanasai/
The rose banquette faces the buffet. A second blue banquette turns back
on the other side of the brass rail. The fabric partitions, window run,
armchairs and pale stone returns are visible down the left of that view.
The published seat capacity covers the whole lounge. Ranges and pitches
below are estimated from the photographs, including the repeated bays.
"""
from math import pi, cos, sin, ceil
from random import Random
import kit
from kit import batch, block, spot, tube, quad, beam
from retail import slab, turned, art
from lounge_ceiling import CX,CY
from lounge_parts import (Z,STEEL,GILT,BRONZE,BLACK,WHITE,STONE,LAMP,COVE,
                          part,cyl,panel,flat,plate,barrier,disk_block,
                          arc_box,instance,lamp)
from lounge_furniture import (ASH, BEECH, MARBLE, BISCUIT, OAK, DUNE, TEAK, IVORY,
                              CORAL, PEACH, MUSTARD, BLUE, OCEAN, NAVY, LAKE,
                              MINT, OLIVE, MOSS, TAUPE, GOLD, chair, round_table,
                              square_table, at, footprint, pillow, sofa, strip, kit_at)
from lounge_reception import flowers, gate_board

WASH='paper:FFE6AC'
TILE='wall:D9CAB3'
SILK='wall:D3C9BC'
TRIM='metal:C3AC83'
R=4.096
PLUM='A87F87'
BLOSSOM='C39897'
SEA='254488'
SCARLET='9F443D'


def _sweep(x,y,a,b,profile,m,n=3):
    """Loft a section in radius and height. Start along the bottom edge."""
    w=len(profile)
    pts=[]
    for i in range(n+1):
        t=a+(b-a)*i/n
        pts.extend((x+r*cos(t),y+r*sin(t),Z+h) for r,h in profile)
    sides=[]
    for j in range(w):
        for i in range(n):
            l=i*w+j
            r=i*w+(j+1)%w
            sides.append((l,l+w,r+w,r))
    caps=[tuple(range(w)),tuple(reversed(range(n*w,(n+1)*w)))]
    kit.cur.add(pts,sides+caps,m,len(sides))


def _arc_footprint(x,y,r0,r1,a,b):
    n=ceil((b-a)*r1/.357)
    for i in range(n):
        pts=[(x+r*cos(a+(b-a)*j/n),y+r*sin(a+(b-a)*j/n))
             for j in (i,i+.5,i+1) for r in (r0,r1)]
        u,v=zip(*pts)
        block(min(u),min(v),max(u),max(v),Z)


def _arc_rail(x,y,r,a,b,h,n):
    for i in range(n+1):
        t=a+(b-a)*i/n
        u,v=at(x,y,t,r,0)
        cyl(u,v,h-.115,.013,.115,GOLD,6,bottom=False,top=False)
        if i:
            q=a+(b-a)*(i-1)/n
            tube((*at(x,y,q,r,0),Z+h),(u,v,Z+h),.012,GOLD,6,caps=(False,False))


def _crescent():
    batch('lounge.north.crescent',63)
    x,y=CX,CY
    # A narrow bronze cap turns with the continuous divider between the
    # two seat backs. Only the fittings on the outer face have sockets.
    start,end=pi/2,3*pi/2
    for a,b,h,t,m in ((3.47,4.866,0,.133,GOLD),
                      (3.465,4.867,.133,.041,WASH),
                      (3.998,4.209,.171,.763,'B7996D'),
                      (3.931,4.237,.923,.034,OAK)):
        arc_box(x,y,h,a,b,start,end,t,m,42,bottom=False,top=h>.9)
    _arc_rail(x,y,R,start,end,1.064,31)
    # The outside fan has one pale sleeve table per joint.
    n=19
    for j in range(n):
        a=start+j*pi/n
        b=a+pi/n
        _sweep(x,y,a+.0007,b-.0007,
               ((4.152,.173),(4.891,.173),(4.944,.237),(4.944,.374),
                (4.891,.43),(4.158,.43)),BLOSSOM if j%3 else 'BE9696')
        _sweep(x,y,a+.0007,b-.0007,
               ((4.171,.409),(4.43,.409),(4.375,.846),(4.328,.906),
                (4.198,.906),(4.171,.864)),PLUM)
        if j:
            u,v=at(x,y,a,4.669,0)
            part(u,v,.427,.433,.052,.199,BEECH,a,bottom=False,top=False)
            part(*at(x,y,a,4.888,0),.483,.01,.053,.105,'332F31',a)
            part(u,v,.626,.523,.218,.034,MARBLE,a)
    # Sixteen narrower indigo seat panels and eight two-person tables
    # physically share the same curved back as the outward-facing set.
    n=16
    for j in range(n):
        a=start+j*pi/n
        b=a+pi/n
        _sweep(x,y,a+.0007,b-.0007,
               ((3.27,.172),(4.025,.172),(4.025,.426),(3.271,.426),
                (3.222,.392),(3.223,.226)),BLUE)
        _sweep(x,y,a+.0007,b-.0007,
               ((3.724,.418),(4.051,.418),(4.028,.923),(3.842,.923),
                (3.794,.879)),SEA if j%3 else BLUE)
        if not j%2:
            t=a+pi/n
            u,v=at(x,y,t,2.876,0)
            square_table(u,v,t,.688,.54,.707,MARBLE,free=True)
            chair(*at(x,y,t,2.201,0),t,IVORY,free=True)
            p=a+.91*pi/n
            pillow(*at(x,y,p,3.687,0),p+pi,'BABBBD' if j%4 else 'F0DEC9')
    _arc_footprint(x,y,3.216,4.946,start,end)
    for s in (-1,1):
        # Travertine end supports carry a brass up/down light.
        u,v=CX-1.39,CY+s*5.997
        cyl(u,v,0,.527,2.608,TILE,26,top=False)
        cyl(u,v,.005,.532,.051,BRONZE,26,bottom=False)
        disk_block(u,v,.536,6)
        for h in (.88,1.733,2.575):
            cyl(u,v,h,.528,.009,'BAA78E',26,bottom=False,top=False)
        part(u-.529,v,1.792,.095,.159,.321,BRONZE)
        barrier(u-.529,v,.095,.159)
        for z in (1.78,2.117):
            part(u-.536,v,z,.072,.159,.013,WASH)
        # Tables and service-height joint between the arc and each row.
        part(CX+.038,CY+s*4.05,0,.076,1.582,.92,TILE,top=False)
        part(CX+.038,CY+s*4.046,.92,.092,1.590,.039,TRIM)
        barrier(CX+.038,CY+s*4.048,.094,1.594)


def _end_wall():
    # Six high backs in front of the green fluted recess, seen beyond the
    # hammered ceiling. The fluting is individual vertically folded stock.
    batch('lounge.north.niche',77)
    panel(-6.58,CY-4.067,-5.893,CY+4.067,'wall:58593D')
    for j in range(58):
        y=CY-3.83+.134*j
        part(-6.594,y,.13,.042,.121,2.41,'wall:606345',.041)
    for s in (-1,1):
        part(-6.714,CY+s*3.98,0,.33,.15,2.581,TILE)
    part(-6.688,CY,2.581,.379,8.117,.54,TILE,top=False)
    part(-6.771,CY,2.563,.066,7.911,.027,WASH)
    barrier(-6.731,CY,.343,8.126)
    for j in range(6):
        y=CY+(j-2.5)*1.174
        col=(CORAL,MARBLE,PEACH,IVORY,CORAL,MARBLE)[j]
        chair(-7.434,y,pi,col,'wing')
        if j<5:round_table(-7.67,y+.586,.205,.483)
    # Brass-edged, upholstered settee in the quieter centre bay.
    x=-18.43
    for s in (-1,1):
        y=CY+s*4.676
        panel(x-3.33,y-.095,x+3.33,y+.095,TILE,h=.984,caps=(False,True))
        part(x,y,.982,6.699,.211,.044,TRIM)
        barrier(x,y,6.699,.211)
        sofa(x,y-s*.486,-s*pi/2,8,.82,IVORY)
        for t in (-2.416,-.805,.805,2.416):
            round_table(x+t,y-s*1.218,.407,.721,MARBLE)
            chair(x+t,y-s*1.982,s*pi/2,SCARLET if s==1 else BLUE)
        for k in (-1,1):
            u=x+k*3.28
            part(u,y-.535*s,0,.109,.91,.989,TILE)
            part(u,y-.535*s,.989,.121,.923,.039,GOLD)
            barrier(u,y-.535*s,.121,.932)
        strip(-11.896,CY+s*4.511,-s*pi/2,5.348,6,True)
        # Shallow bronze frame carries service sockets at each set of two.
        part(-11.896,CY+s*4.858,0,5.397,.123,1.167,TILE)
        part(-11.896,CY+s*4.858,1.167,5.404,.128,.028,GILT)
        barrier(-11.896,CY+s*4.858,5.408,.132)
        for j in range(3):
            part(-13.673+1.778*j,CY+s*4.788,1.102,.115,.019,.052,BLACK)


def _loop():
    # The short return of the pale banquette and a turn towards the single
    # chair are visible behind the outer blue seats. Radius and lift inferred.
    # https://rtwtabizuki.com/airportlounge/33167/
    x,y=-20.409,CY
    a,b=1.318,4.887
    arc_box(x,y,0,.738,1.321,a,b,.211,BRONZE,25,bottom=False,top=False)
    for j in range(5):
        p=a+j*(b-a)/5+.001
        q=p+(b-a)/5-.002
        _sweep(x,y,p,q,((.693,.193),(1.36,.193),(1.36,.419),(.735,.454),
                        (.665,.432),(.648,.394),(.648,.237)),'C2BBB1',5)
        _sweep(x,y,p,q,((1.126,.416),(1.367,.396),(1.385,.772),(1.365,.81),
                        (1.316,.836),(1.201,.836),(1.16,.785)),'AFA89F',5)
    _arc_footprint(x,y,.646,1.387,a,b)
    round_table(x+.053,y,.411,.709)
    chair(x+1.026,y,pi,'A38678','club')
    for t in (a+.17,b-.19):
        p,q=at(x,y,t,.872,0)
        cyl(p,q,.426,.048,.196,GOLD,9,bottom=False,top=False)
        cyl(p,q,.622,.209,.027,ASH,16)


def _centre():
    batch('lounge.north.commons',61)
    _loop()
    for i in range(2):
        x=-16.891+i*2.762
        round_table(x,CY,.493,.591)
        for j,a in enumerate((0,pi/2,pi,3*pi/2)):
            u,v=at(x,CY,a,.895,0)
            chair(u,v,a+pi,('BEC4B9','9DABA8')[(i+j)%2],'bucket')
    # The plant at the end of the communal row is in an inset bronze pot.
    x=-11.415
    cyl(x,CY,0,.424,.349,BRONZE,16,top=False)
    turned(x,CY,Z+.349,((.424,0),(.428,.029),(.425,.039),(.395,.039),
                         (.391,.034),(.391,.004)),GOLD,16,False)
    cyl(x,CY,.349,.395,.013,'816338',16,bottom=False)
    # Dry mulch catches the rim light around the foot of the trunk.
    rng=Random(51)
    for i in range(73):
        a=i*2.39996
        r=.343*((i+1)/73)**.5
        u,v=at(x,CY,a,r,0)
        h=Z+.362
        pts=[(*at(u,v,a,k*.035,l*.021),h+rng.uniform(.001,.007))
             for k,l in ((-1,-.7),(.83,-1),(.99,.82),(-.61,1))]
        pts.append((u,v,h+rng.uniform(.011,.021)))
        kit.cur.add(pts,[(j,(j+1)%4,4) for j in range(4)],
                    rng.choice(('997243','AD8444','99703C','6A5435')))
    disk_block(x,CY,.532,6)
    _ficus(x,CY,.362)
    for s in (-1,1):
        chair(x,CY+s*1.063,-s*pi/2,'9DABA8','bucket')
        round_table(x+.783,CY+s*.879,.275,.537)


def _ficus(x,y,h):
    """Single bent trunk with a loose crown, as in the north close-up.
    https://quirrow.wordpress.com/2026/12/19/kix-lounge-kansai/
    """
    def make():
        rng=Random(61)
        m=[(.01,0,Z-.025),(-.096,.016,Z+.313),(-.117,-.037,Z+.567),
           (.048,-.094,Z+.799),(.155,-.019,Z+.962),(.101,.046,Z+1.195),
           (-.081,.076,Z+1.481),(-.098,.038,Z+1.715),(-.014,-.034,Z+1.941)]
        for j,(p,q) in enumerate(zip(m,m[1:])):
            tube(p,q,.036-j*.0026,'73583C',7)
        for i in (2,3,5,6,6,7,7,8):
            a=rng.uniform(-pi,pi)
            p=m[i]
            u=p[0]+.211*cos(a)
            v=p[1]+.211*sin(a)
            z=p[2]+rng.uniform(.082,.153)
            tube(p,(u,v,z),.012,'816342',6)
            for j in (-1,0,1):
                t=a+1.073*j
                q=(u+.102*cos(t),v+.102*sin(t),z+.116+.072*j)
                tube((u,v,z),q,.006,'74633F',4,caps=(False,False))
                for k in range(4):
                    b=a+k*pi/2+rng.uniform(-.39,.39)
                    dx,dy=cos(b)*.175,sin(b)*.175
                    r=(q[0]+dx*.5,q[1]+dy*.5,q[2]+.062)
                    t=(q[0]+dx,q[1]+dy,q[2]+rng.uniform(-.042,.067))
                    for s in (-1,1):
                        l=(r[0]+dy*.31*s,r[1]-dx*.31*s,r[2]-.035)
                        quad(*(q,r,t,l) if s<0 else (q,l,t,r),
                             rng.choice(('627E46','3E6334','859245','667A39')))
    instance('north.ficus',x,y,h,make,40)


def build():
    _crescent()
    _end_wall()
    _centre()
    spot('loungeKansai','3F · KIX Lounge Kansai',-30.908,CY,Z,90.,-.82)
