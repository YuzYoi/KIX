"""The long apron window, arrivals promenade and hinge line.

Compare the roof ribbons, paired braces, green rail, column shoes and sign
masts in frames 0220, 0226, 0362, 0369 at
https://www.aviationwire.jp/archives/318504
and the open transfer hall at https://locally.matcha-jp.com/en/27026 .
The main building's 14.4 m pitch and 82.8 m support line come from the AIJ
section used by terminal.py. The new underside curve, mullion spacings,
pillar bases, openings and fixture heights are photographic fits. The four
escalator symbols on https://www.mlit.go.jp/koku/content/001982331.pdf#page=7
are represented by the glass-enclosed branches in ingress_central.
"""
from math import sqrt, ceil, hypot
from kit import (batch, prototype, duplicate, box, tube, quad, beam,
                 block, sign, continuous_x)
from terminal import roof, solid_intervals
from ingress_central import CENTRES, JOIN, SIDE
from ingress_fit import (F3, SIDES, SILVER, GREEN, PEARL, TRIM, METAL,
                         GLASS, ASH, deck, segment, board, panel)

END, EDGE, Y0 = 129.6, 94.50, 85.6
LINER = 'wall:D9DAD6'
STILE = 'metal:949D9E'
LEAF = 'metal:C8C9C5'
LIGHT = 'light:FFF8E9'
STATIONS = (Y0,88.5,91.1,93.64,95.6,97.28,98.46,99.24,JOIN)


def canopy(y):
    return F3 + 4.68 + 4.03*sqrt(1-((y-Y0)/14.25)**2)


def underside(y):
    # Sign rods meet the faceted surface at *each rod*, including mounts
    # on opposite sides of the bend. Avoid a gap under the high end.
    for a,b in zip(STATIONS,STATIONS[1:]):
        if a<=y<=b:
            return canopy(a)+(canopy(b)-canopy(a))*(y-a)/(b-a)
    raise ValueError('sign suspension outside vault')


def _rib(x,drop,width,depth,mat):
    """One continuous folded rail with mitred ends at the panel joints."""
    normals=[]
    for a,b in zip(STATIONS,STATIONS[1:]):
        dy,dz=b-a,canopy(b)-canopy(a)
        length=hypot(dy,dz)
        normals.append((-dz/length,dy/length))
    rings=[]
    for i,y in enumerate(STATIONS):
        a,b=normals[max(i-1,0)],normals[min(i,len(normals)-1)]
        # Point on both offset lines, not a rounded chamfer between them.
        t=depth*.5/(1+a[0]*b[0]+a[1]*b[1])
        u,v=(a[0]+b[0])*t,(a[1]+b[1])*t
        z=canopy(y)-drop
        rings.append([(x+sx*width*.5,y+side*u,z+side*v)
                      for sx,side in ((-1,1),(1,1),(1,-1),(-1,-1))])
    for p,q in zip(rings,rings[1:]):
        for j in range(4):
            quad(p[j-1],p[j],q[j],q[j-1],mat)
    quad(*reversed(rings[0]),mat)
    quad(*rings[-1],mat)


def _vault():
    """Rolled inner lining under the older long-span truss.

    Each 7.20 m unit has blind acoustic strips and four open diagonal bays.
    Bracing stays above the top of the doorway sleeve.
    """
    name='ingress.gallery.ribs'
    prototype(name)
    _rib(0,.085,.142,.153,PEARL)
    _rib(3.6,.080,.081,.090,LEAF)
    # More curvature at the glass end. No lateral cap or seam face where
    # one folded bay meets the next.
    for i,(a,b) in enumerate(zip(STATIONS,STATIONS[1:])):
        za,zb=canopy(a),canopy(b)
        quad((0,a,za),(0,b,zb),(7.2,b,zb),(7.2,a,za),
             (LINER,'wall:DEE0DE','wall:DCDDDB')[i%3])
        continuous_x((3.6,a,za-.137),(7.2,.078,.089),PEARL)
        for j in (0,1):
            u,v=(0,3.6) if (i+j)%2 else (3.6,0)
            beam((u+3.6*j,a,za-.13),(v+3.6*j,b,zb-.13),.094,.085,PEARL)
    h=canopy(JOIN)
    continuous_x((3.6,JOIN-.052,h-.121),(7.2,.104,.26),PEARL)
    # A dark edge channel under the acoustical ribbon returns to a closed
    # soffit. The existing 4F roof remains visible on the hall side.
    a=canopy(Y0)
    continuous_x((3.6,Y0-.036,a-.047),(7.2,.107,.207),PEARL)
    for i in range(-18,18):
        duplicate(name,(i*7.2,0,0),193)


def _window():
    cuts=[(x-SIDE,x+SIDE) for x in CENTRES]
    top=canopy(JOIN)-.235
    y=JOIN-.025
    batch('ingress.gallery.header',265)
    # Return the glazing into the existing roof; no solid screen across
    # the line of sight from 3F to the apron through airside.shell.
    segment(-END,JOIN,END,JOIN,top,roof(JOIN),'wall:CCD4D2')
    for i,(l,r) in enumerate(solid_intervals(-END+.054,END-.054,cuts)):
        batch('ingress.gallery.window.'+str(i),211)
        count=ceil((r-l)/2.43)
        pitch=(r-l)/count
        block(l,JOIN-.241,r,JOIN,F3)
        for m in range(count):
            x=l+m*pitch
            segment(x,y,x+pitch,y,F3+.128,top,GLASS)
        for m in range(1,count):
            x=l+m*pitch
            box((x,y-.023,(F3+top)/2),(.052,.084,top-F3),STILE,caps=(False,False))
        for x in (l+.047,r-.047):
            box((x,y-.028,(F3+top)/2),(.094,.092,top-F3),SILVER,caps=(False,False))
        for z,t,d,mat in ((.079,.158,.114,SILVER),(.977,.044,.086,STILE),
                          (2.68,.047,.086,STILE),(4.02,.027,.086,LEAF)):
            box(((l+r)/2,JOIN-.073,F3+z),(r-l-.148,d,t),mat,caps=(z>.1,True))
        box(((l+r)/2,JOIN-.091,top-.024),(r-l-.148,.164,.068),LEAF)
        # The rubbed stainless rail is on the passenger face of the screen.
        tube((l,JOIN-.203,F3+1.059),(r,JOIN-.203,F3+1.059),.032,SILVER,8)
        for m in range(count):
            x=l+(m+.5)*pitch
            box((x,JOIN-.15,F3+1.006),(.028,.107,.064),STILE)
        for n in range(0,count-1,3):
            a,b=l+pitch*n+.05,min(r,l+pitch*(n+3))-.05
            # The diagonals pass each other in different planes between
            # the glazing and the continuous handrail.
            for u,v,depth in ((a,b,.071),(b,a,.127)):
                beam((u,JOIN-depth,F3+.136),(v,JOIN-depth,top-.051),.050,.093,LEAF)
    batch('ingress.gallery.portal',180)
    for a,b in cuts:
        segment(a,y,b,y,F3+2.68,top,GLASS)
        for z in (F3+2.717,F3+4.02):
            box(((a+b)/2,y-.032,z),(b-a-.144,.103,.074),SILVER)
        for x in (a+.037,b-.037):
            box((x,y-.029,(F3+2.68+top)/2),(.074,.084,top-F3-2.68),
                SILVER,caps=(False,False))


def partition(l,r):
    """Free-standing laminated barrier with a green band on each side."""
    count=max(1,round((r-l)/1.8))
    for i in range(count):
        a,b=l+(r-l)*i/count,l+(r-l)*(i+1)/count
        segment(a+.007,EDGE,b-.007,EDGE,F3+.083,F3+2.69,GLASS)
    for i in range(count+1):
        x=l+(r-l)*i/count
        box((x,EDGE,F3+.594),(.073,.122,1.188),SILVER,caps=(False,True))
        box((x,EDGE,F3+1.934),(.027,.044,1.515),STILE)
        box((x,EDGE,F3+.091),(.115,.161,.181),METAL,caps=(False,True))
        for dy in (-.083,.083):
            box((x,EDGE+dy,F3+1.025),(.064,.065,.061),SILVER)
    for dy in (-.107,.107):
        tube((l,EDGE+dy,F3+1.074),(r,EDGE+dy,F3+1.074),.029,GREEN,8)
    box(((l+r)/2,EDGE,F3+.058),(r-l,.091,.116),LEAF,caps=(False,True))
    block(l-.043,EDGE-.137,r+.043,EDGE+.137,F3)


def _lounge():
    # Shared with the airside lounge. The roller blinds and interior lining
    # are on their side of the 80 mm glazed barrier. No connecting door.
    batch('ingress.gallery.lounge',200)
    l,r=-40.8,50.4
    y=EDGE
    block(l,y-.04,r,y+.046,F3)
    a,b=F3+.95,F3+2.68
    panel(l,y-.04,r,y+.04,F3,a,ASH,(False,True))
    segment(l,y,r,y,a,b,GLASS)
    panel(l,y-.04,r,y+.04,b,canopy(y),'wall:D3D4CE',(True,False))
    for i in range(39):
        x=l+i*2.4
        if i in (0,38): x+=.034 if i==0 else -.034
        box((x,y,(a+b)/2),(.067,.079,b-a),SILVER,caps=(False,False))
        box((x,y+.043,F3+.473),(.01,.009,.938),'A18465',caps=(False,False))
        if i%3==0:
            box((x,y+.046,F3+3.78),(.014,.016,2.182),'9F9D95')
    for z in (a+.013,b-.013):
        box(((l+r)/2,y,z),(r-l,.08,.026),SILVER)
    box(((l+r)/2,y+.04,F3+.064),(r-l-.012,.024,.128),METAL,caps=(False,True))


def _ends():
    for s in SIDES:
        batch('ingress.gallery.end.'+str(s),198)
        x=s*(END-.061)
        for a,b in ((79.85,86.75),(EDGE,JOIN)):
            panel(x-.061,a,x+.061,b,F3,F3+2.90,LINER)
            block(x-.061,a,x+.061,b,F3)
        for a,b in zip((79.85,82.8,86.4,90.,94.5,97.5),(82.8,86.4,90.,94.5,97.5,JOIN)):
            quad((x,a,F3+2.90),(x,b,F3+2.90),(x,b,roof(b)),(x,a,roof(a)),LINER)
        # Approach panels face the inbound Wing Shuttle passengers.
        v=s*128.365
        z=F3+3.229
        board(v,90.615,z,5.783,.662,(s,0),'way_split',underside)
        board(s*123.85,93.404,F3+2.996,2.187,.53,(s,0),
              'way_branch_'+('left' if s<0 else 'right'),underside)
        board(s*117.12,90.023,F3+2.995,4.405,.628,(s,0),'way_incoming',underside)
        # Glazing separates the full-length corridor from travellers who
        # have already passed the health desk or the electronic readers.
        l,r=sorted((s*50.46,s*118.8))
        partition(l,r)
        l,r=sorted((s*126.50,s*129.475))
        partition(l,r)
        # A vertical arrival marker at the turn. Its direction is opposite
        # the outbound transfer plate on the other face of the junction.
        n=-s
        x=s*126.851
        box((x,95.16,F3+1.481),(.371,.965,2.962),TRIM,caps=(False,True))
        sign((x+n*.189,95.16,F3+1.823),.839,1.925,(n,0),
             'ingress_panel_bag_'+('left' if s<0 else 'right'))
        block(x-.192,94.677,x+.192,95.643,F3)


def _columns():
    prototype('ingress.support.hinge')
    # Flared sole below the articulated cast foot. The 4F arm and its
    # 1.43 x 1.29 m base plate are already present in bearings.build().
    box((0,0,.032),(1.117,.998,.064),PEARL,caps=(False,False))
    def ring(w,d,h):return [(a*w,b*d,h) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    a,b=ring(.559,.499,.064),ring(.381,.309,.227)
    for j in range(4):
        quad(a[j-1],a[j],b[j],b[j-1],PEARL)
    quad(*b,PEARL)
    box((0,0,.318),(.673,.439,.242),PEARL,caps=(False,True))
    tube((0,-.371,.538),(0,.371,.538),.356,PEARL,16)
    for s in SIDES:
        tube((0,.371*s,.538),(0,.414*s,.538),.25,LEAF,16,caps=(False,True))
        tube((0,.415*s,.538),(0,.433*s,.538),.215,PEARL,16,caps=(False,True))
    tube((0,0,.538),(0,0,4.484),.343,PEARL,18,caps=(False,False))
    tube((0,0,4.449),(0,0,4.662),.392,PEARL,16)
    box((0,0,4.727),(1.431,1.29,.146),LEAF,caps=(True,False))
    batch('ingress.support.return',147)
    for s in SIDES:
        # At both shared party walls the roof bearing sits in a wrapped
        # pier. An exposed hinge there would be cut by the other room.
        x=s*50.4
        box((x,82.8,F3+.069),(1.124,1.012,.138),SILVER,caps=(False,True))
        box((x,82.8,F3+2.396),(1.108,1.003,4.516),LINER,caps=(False,False))
        box((x,82.8,F3+4.727),(1.431,1.29,.146),LEAF,caps=(True,False))
        block(x-.565,82.291,x+.565,83.309,F3)
        for j in range(4,9):
            x=s*round((j+.5)*14.4,3)
            duplicate('ingress.support.hinge',(x,82.8,F3),199)
            block(x-.557,82.301,x+.557,83.299,F3)


def _masts():
    # The mast is next to the centreline of the glass rail. Light patches
    # are discrete downward faces so they also supply the direct light grid.
    name='ingress.mast.lantern'
    prototype(name)
    box((0,0,.078),(.244,.266,.156),METAL,caps=(False,True))
    tube((0,0,.152),(0,0,4.441),.075,SILVER,10,caps=(False,False))
    box((0,0,4.412),(.203,.268,.176),TRIM)
    for k in SIDES:
        box((0,k*.464,4.454),(.114,.885,.102),SILVER)
        for d in SIDES:
            box((d*.214,k*.629,4.372),(.332,.56,.173),PEARL)
            box((d*.214,k*.629,4.27),(.316,.541,.031),LIGHT,caps=(True,False))
            box((d*.214,k*.915,4.357),(.325,.02,.11),'DEB834')
    for i in range(-16,17):
        x=7.2*i
        if -54<x<-39: continue
        y=EDGE+.324
        duplicate(name,(x,y,F3),133)
        block(x-.121,y-.134,x+.121,y+.134,F3)


def _directions():
    # The operator's transfer guide, frame 262171, shows black portrait
    # blades carried on the same round masts as the four-head lanterns.
    # Their spacing and the opposite face are fitted to this gallery.
    for side in SIDES:
        key='ingress.gallery.marker.'+str(side)
        prototype(key)
        box((0,.374,2.764),(.094,.544,1.181),TRIM)
        for h in (2.307,3.221):
            box((0,.077,h),(.066,.117,.049),SILVER)
        sign((side*.049,.374,2.764),.506,1.146,(side,0),'ingress_panel_transfer_up')
        sign((-side*.049,.374,2.764),.506,1.146,(-side,0),'ingress_panel_bag_up')
        for i in range(-16,17,2):
            x=7.2*i
            if i==-6 or (x<-45.6)!=(side<0): continue
            duplicate(key,(x,EDGE+.324,F3),107)
    batch('ingress.gallery.directions',192)
    # For passengers facing -Y at the end of each bridge approach, right
    # is north (-X). Mark the two ways BEFORE the glass railing, instead
    # of pointing at the immigration counters on its other side.
    for x in CENTRES:
        s=-1 if x<0 else 1
        for d in SIDES:
            box((x,EDGE+.009,F3+1.953+d*.496),(.96,.029,.048),SILVER)
        box((x,EDGE+.049,F3+1.953),(1.113,.062,1.204),TRIM)
        for d in SIDES:
            u=x+d*.274
            kind='bag' if s==d else 'transfer'
            key='ingress_panel_'+kind+('_left' if d>0 else '_right')
            sign((u,EDGE+.082,F3+1.953),.499,1.151,(0,1),key)
    # The international transfer branch is north of the middle and
    # reached before quarantine. Overhead boards mark the two ends.
    for s in SIDES:
        board(108*s,97.013,F3+2.972,2.279,.565,(-s,0),'way_arrive',
              underside,'way_connect')
    for x,s in ((-51.68,-1),(-39.38,1)):
        board(x,97.014,F3+2.972,2.432,.591,(s,0),
              'way_branch_'+('left' if s>0 else 'right'),underside,'way_arrive')


def build():
    for i in range(-3,3):
        batch('ingress.gallery.tiles.'+str(i),207)
        deck(i*43.2,EDGE,(i+1)*43.2,JOIN)
    _vault()
    _window()
    _lounge()
    _ends()
    _columns()
    _masts()
    _directions()
