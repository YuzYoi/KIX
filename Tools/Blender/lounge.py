"""KIX airline lounges. Project metres, +X south and +Y toward the apron.

https://www.kansai-airport.or.jp/en/service/business/kixlounge
https://kar.or.jp/review/seminar/関西国際空港t1-リノベーション完成報告/
Slides 30 and 32 give the location on 3F between the two arrivals halls.
The directory at the Gallery is the layout reference *inside* Kansai:
https://happy-ambassador.net/2026/02/02/in-kansai-international-aiport-kix-lounge-kanasai/
https://tabinekotei.com/2025open-kixloungekansai/
Premium has its own entrance and a separate plan:
https://rtwtabizuki.com/airportlounge/33077/

The operator's 2,970 and 800 square metres are gross references. The
printed diagrams are schematic. Partition offsets, thicknesses, soffits,
the 30-degree stair fit, window spacing and seating pitches are estimates.
The overhang of Premium gives a 42.20 by 18.96 m bay without extending
the 2F departure hall or connecting the two passenger flows. All six
airside roof bearings follow the existing 14.4 m structural grid.
"""
from math import ceil, floor
import kit
from kit import batch, block, walk, spot
import lounge_access as access
import lounge_ceiling as ceilings
import lounge_north, lounge_apron, lounge_work, lounge_family, lounge_south
import lounge_buffet, lounge_premium, lounge_domestic, lounge_reception, lounge_service
from lounge_parts import (Z, F2, WHITE, PLASTER, STONE, STEEL, BRONZE, GILT, LAMP,
                          part, panel, flat, film, lamp, cyl, disk_block, instance)

NORTH, SOUTH = -40.8, 39.6
FACE, AIR = 53., 94.46
PREM = 8.,75.50,50.20,AIR
HOLE = -access.HALF,access.LIP,access.HALF,access.HEAD
ANNEX = -13.60,35.,10.40,FACE
CORE = NORTH,FACE,SOUTH,AIR
TIP = SOUTH,73.50,50.40,AIR


def _subtract(rect, opening):
    """Split a finish or slab into disjoint strips with a real hole."""
    a,b,c,d=rect
    l,t,r,u=opening
    l,r=max(l,a),min(r,c)
    t,u=max(t,b),min(u,d)
    if l>=r or t>=u:
        yield rect
        return
    if l>a:yield a,b,l,d
    if r<c:yield r,b,c,d
    if t>b:yield l,b,r,t
    if u<d:yield l,u,r,d


def _slab():
    batch('lounge.envelope.decks',194)
    for area in (CORE,ANNEX,TIP):
        for l,b,r,t in _subtract(area,HOLE):
            # Top face is owned by the floor finish. The underside lies
            # 0.53 m above the highest point of the PLAZA ceiling.
            part((l+r)*.5,(b+t)*.5,-.72,r-l,t-b,.72,'wall:B9B2A6',top=False)
        # Continue the floor under the party walls. The openings cannot
        # acquire an accidental floor from the continuous roof above them.
        l,b,r,t=area
        part((l+r)*.5,(b+t)*.5,3.73,r-l,t-b,.128,'wall:B5B1AA')
    # Roof over the lounge stops at the airside wall. 4F stays behind the
    # security hall glazing. There is no visit surface on the plenum.
    part(4.8,(79.85+AIR)/2,3.858,91.2,AIR-79.85,.942,'wall:CBC6BC',bottom=False)
    for l,b,r,t in (CORE,ANNEX):
        for rect in _subtract((l,b,r,t),HOLE):
            for a,v,c,d in _subtract(rect,PREM):
                # The shower counter is physically closed on four sides.
                # Its staffed rear landing has no public walk polygon.
                for area0 in _subtract((a,v,c,d),lounge_service.STAFF_ONLY):
                    walk(*area0,Z)
    # South service return has no public path. Premium adds its own walk.
    batch('lounge.envelope.liner',136)
    panel(NORTH,FACE,NORTH+.2,AIR,STONE,h=3.73)
    panel(NORTH+.2,FACE,ANNEX[0],FACE+.2,PLASTER,h=3.73)
    panel(ANNEX[2],FACE,SOUTH-.2,FACE+.2,PLASTER,h=3.73)
    panel(SOUTH-.2,FACE,SOUTH,PREM[1],STONE,h=3.73)
    panel(ANNEX[0],ANNEX[1],ANNEX[2],ANNEX[1]+.2,h=3.73)
    for x in (ANNEX[0],ANNEX[2]-.2):
        panel(x,ANNEX[1]+.2,x+.2,FACE,h=3.73)
    panel(PREM[0],75.3,SOUTH-.2,PREM[1],STONE,h=3.73)
    panel(SOUTH,TIP[1],PREM[2],PREM[1],STONE,h=3.73)
    panel(PREM[2],TIP[1],TIP[2],AIR,STONE,h=3.73)
    # The apron window itself belongs to ingress at y=94.50, thickness .08.
    # This interior seal has no second glass surface.
    block(NORTH,AIR-.023,TIP[2],AIR,Z)
    for x in (-36.,-21.6,-7.2,7.2,21.6,36.):
        cyl(x,82.8,0,.58,3.73,'wall:DFD7CB',24,top=False)
        cyl(x,82.8,.003,.589,.075,BRONZE,24,bottom=False)
        disk_block(x,82.8,.59,5)
        part(x,82.8,3.73,1.446,1.304,1.07,'wall:ACA9A4',bottom=False,top=False)


def _pile(x0,y0,x1,y1,u0,v0):
    # Custom CJ tile printing and Roman shades are both documented:
    # https://www.kawashimaselkon.co.jp/case/other-floor-materials/1501/
    # Use a typical half-metre tile and an estimated ten-tile repeat.
    # A 1.7 mm crown at each centre softens the rim as the nap turns over.
    # Each exposed cut edge or doorway is flush with its neighbouring slab.
    xs=[x0]+[i*.25 for i in range(floor(x0*4)+1,ceil(x1*4))]+[x1]
    ys=[y0]+[i*.25 for i in range(floor(y0*4)+1,ceil(y1*4))]+[y1]
    def vertex(x,y):
        crown=.0017 if (x0<x<x1 and y0<y<y1 and
                        round(4*x)%2 and round(4*y)%2) else 0.
        return x,y,Z+crown
    verts=[vertex(x,y) for y in ys for x in xs]
    uv=[((x-u0)/5,(y-v0)/5) for x,y,z in verts]
    n=len(xs)
    faces=[]
    for i in range(len(ys)-1):
        for j in range(n-1):
            k=i*n+j
            f=(k,k+1,k+n+1,k+n)
            kit.cur.uv[len(kit.cur.f)+len(faces)]=[uv[l] for l in f]
            faces.append(f)
    kit.cur.add(verts,faces,'sign:lounge_print_loom',len(faces))


def _field(l,b,r,t):
    for i in range(floor(l/5),ceil(r/5)):
        for j in range(floor(b/5),ceil(t/5)):
            a,v=i*5,j*5
            x,y=max(l,a),max(b,v)
            u,w=min(r,a+5),min(t,v+5)
            if min(u-x,w-y)<1.e-6:continue
            if (x,y,u,w)==(a,v,a+5,v+5):
                instance('floor.carpet.repeat',a,v,0,lambda:_pile(0,0,5,5,0,0),146)
            else:_pile(x,y,u,w,a,v)


def _weave(l,b,r,t):
    # The cut pile stops at fixed shoes. Install a flush backing under the
    # bolted bronze screen, the meeting booth tracks and the stepped glazed
    # banquette. Loose chairs and tables sit directly on the printed weave.
    # Keep the five-metre artwork registration independent of all these cuts.
    tracks=((-28.468,79.439,-19.746,79.6),(-19.719,79.39,-17.495,79.65),
            (-17.213,79.439,-10.429,79.60),
            (-6.285,83.773,-4.102,83.872),(-6.285,85.862,-4.102,86.06),
            (-6.285,88.05,-4.102,88.149),(-4.178,83.773,-4.102,88.149))
    glass=((14.36,58.52,27.6,58.739),(27.381,58.739,27.6,69.72),
           (23.80,69.501,27.381,69.72),(14.357,58.739,14.721,63.189),
           (14.4495,58.774,26.4745,59.470),(26.652,59.687,27.348,68.553),
           (23.8195,68.770,26.4865,69.466))
    rects=[(l,b,r,t)]
    for cut in tracks+glass:
        if cut[2]<=l or cut[0]>=r or cut[3]<=b or cut[1]>=t:continue
        rest=[]
        for rect in rects:
            a,v,c,d=rect
            x,y=max(a,cut[0]),max(v,cut[1])
            u,w=min(c,cut[2]),min(d,cut[3])
            if x<u and y<w:
                flat(x,y,u,w,0,'floor:79716A')
                rest.extend(_subtract(rect,cut))
            else:rest.append(rect)
        rects=rest
    for rect in rects:_field(*rect)


def _floors():
    # Each cut is an insert, never a coplanar decal. In particular, neither
    # the bulk finish nor the stair landing extends over the lift-side well.
    cuts=(
        (HOLE,None),(PREM,None),
        ((-5.557,38.306,3.65,41.18),'slate'),
        ((-2.97,41.18,1.33,54.528),'slate'),
        ((-6.52,46.85,-2.97,50.765),'slate'),
        ((-5.9,65.20,3.77,75.30),'slate'),
        ((-5.9,75.30,7.38,83.76),'slate'),
        ((-29.01,79.45,-.35,93.88),'water'),
        ((-.35,83.76,7.98,93.88),'water'),
        ((-24.50,65.30,-7.05,76.40),'water'),
        ((-26.24,53.2,-12.94,58.32),'water'),
        ((-26.24,58.7,-12.94,62.62),'flax'),
        ((13.96,58.52,27.60,69.72),'water'),
        ((18.411,53.2,39.4,56.239),'water'),
        ((12.70,53.20,39.40,75.30),'umber'),
        ((10.4,53.2,12.7,58.28),'umber'),
    )
    deck=[CORE,ANNEX]
    faces={}
    for hole,kind in cuts:
        other=[]
        for rect in deck:
            lo,b,hi,t=rect
            a,v,c,d=hole
            region=(max(lo,a),max(b,v),min(hi,c),min(t,d))
            if kind and region[0]<region[2] and region[1]<region[3]:
                faces.setdefault(kind,[]).append(region)
            other.extend(_subtract(rect,hole))
        deck=other
    faces['ivory']=deck
    mat={'slate':'floor:474544','ivory':'floor:DED6C7',
         'flax':'floor:AAA193','umber':'floor:5A514B'}
    for name,rects in faces.items():
        prefix='carpet' if name in ('water','flax') else 'stone'
        if name!='water':batch('lounge.floor.'+prefix+'.'+name,147)
        for i,rect in enumerate(rects):
            if name=='water':
                # Keep each room's acoustic bounds off the stone passages.
                batch('lounge.floor.carpet.water.'+str(i),147)
                _weave(*rect)
            else:flat(*rect,0,mat[name])


def _roof():
    batch('lounge.ceiling.shell',140)
    # Nomura's sculpted canopy in the north and the folded expanded-metal
    # ceiling in the south occupy real recesses in the gypsum ceiling.
    roof=[CORE,ANNEX]
    for hole in (PREM,ceilings.NORTH,ceilings.SOUTH):
        roof=[new for rect in roof for new in _subtract(rect,hole)]
    for rect in roof:
        flat(*rect,3.12,WHITE,up=False)
    batch('lounge.lights.rooms',86)
    for i in range(27):
        x=-39.+i*2.95
        for j in range(14):
            y=54.6+2.92*j
            if x>=8 and y>75.28:continue
            if -13<x<10.55 and y<58.10:continue
            if x>12.70 and y<56.36:continue
            if 12.70<x<29.92 and 74.08<y<75.3:continue
            if any(l-.14<x<r+.14 and b-.14<y<t+.14 for l,b,r,t in (ceilings.NORTH,ceilings.SOUTH)):continue
            if abs(y-82.8)<.68 and abs(x%14.4-7.2)<.72:continue
            lamp(x,y,3.12)
    for x in (-2.22,.308):lamp(x,56.811,3.12)


def _international():
    """Called after the two international plaza ceiling layers have been cut."""
    access.plaza()
    _slab()
    _floors()
    _roof()
    ceilings.north()
    ceilings.south()
    lounge_buffet.build()
    lounge_reception.build()
    spot('loungePlaza','2F · 国际贵宾厅入口',-2.726,59.473,F2,17.75,1.8)

    lounge_north.build()
    lounge_apron.build()
    lounge_work.build()
    lounge_family.build()
    lounge_south.build()
    lounge_service.build()
    lounge_premium.build()


def build():
    _international()
    lounge_domestic.build()
