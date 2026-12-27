"""The visible 2F transfer portion of Aeroplaza's main atrium.

https://www.nankai.co.jp/community/station/kansaiairport.html and
References/04_Station/Approach/03_nkh_9.jpg locate the glazed drum, roof
ribs, stone returns and terrace above the kerb. The GSI #27 plan fixes the
outer arc: apex near −210.2, shoulders at ±18, −215.3. The locker orientation
is from https://www.jre-sl.co.jp/media/images/news/20260304_ho01/img_09.png
and https://www.jre-sl.co.jp/news/20260304_ho01/ . The curved white portal,
freestanding lights, floor bands and gold-grey automatic doors are based on
https://kaigai-note.com/kansai-airport-terminal2/ and the open doors at
https://scroll-map-japan.com/kix_terminal2_direction/ . Physical dimensions,
module count, ceiling heights, colour and glass tint are visual estimates.
Only the portions of the upper gallery visible from this route are lined.
"""
from math import cos, pi, sin, sqrt

from kit import batch, beam, block, box, lightbox, quad, sign, tri, tube
from aeroplaza_fit import (F, G, BRIDGE, FRONT, ARCH, AL, SATIN, SKIN,
                           PLASTER, GLASS, YP, YM, XM, XP, part, wall,
                           panel, post, downlight, slide, guide, cornice,
                           arc_face, warning)
CY = -222.53
RX, RY = 22.33, 12.405
SPRING = G+17.17
ENTRY = -210.40
BRONZE = 'metal:847C6D'
RIM = 'metal:D4D6D2'


def _dome():
    batch('island.aero.atrium.crown',1650)
    n=48
    def p(i,j):
        t=2*pi*i/n
        r=1-j/6.
        return (RX*cos(t)*r,CY+RY*sin(t)*r,SPRING+4.249*(1-r*r))
    # Individual glazing cassettes inside a ribbed elliptical cap. Keep
    # the oculus clear of converging, degenerate fan triangles.
    for i in range(n):
        for j in range(5):
            a,b,c,d=p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)
            quad(a,b,c,d,'glass:7796A6' if j!=4 else 'glass:90A5AA')
            beam(a,b,.136 if not j else .068,.31 if not j else .091,RIM)
            if i%2==0 or j<3:
                beam(a,d,.095,.142,AL)
        beam(p(i,5),p(i+1,5),.197,.296,AL)
        tri(p(i,5),p(i+1,5),p(i,6),'7093A5')
    tube((0,CY,SPRING+4.152),(0,CY,SPRING+4.477),2.015,RIM,32)
    tube((0,CY,SPRING+4.457),(0,CY,SPRING+4.791),1.852,'6D8388',32)
    tube((0,CY,SPRING+4.78),(0,CY,SPRING+4.858),2.097,RIM,32)
    # The shoulder closes against the outside of the glazed ellipse. The
    # central roof opening is genuine, including its underside.
    for i in range(n):
        a,b=p(i,0),p(i+1,0)
        y=FRONT if i<n//2 else -235.
        if i<n//2 and min(a[1],b[1])>=FRONT:
            continue
        if i<n//2 and max(a[1],b[1])>FRONT:
            # Trim the straddling segment at the precise chord. Leaving a
            # triangular wedge below the glass reads as a skylight leak.
            m=a[0]+(b[0]-a[0])*(FRONT-a[1])/(b[1]-a[1])
            if a[1]>FRONT:a=(m,FRONT,SPRING)
            else:b=(m,FRONT,SPRING)
        def edge(t):return t[0],min(y,t[1]) if i>=n//2 else max(y,t[1]),SPRING
        c,d=edge(b),edge(a)
        if b!=c:tri(a,b,c,'roof:CBD2CF')
        if a!=d:tri(a,c,d,'roof:CBD2CF')
    part(RX,-235.,69.5,FRONT,SPRING-.30,.30,'roof:C6CCC8')
    # Conceal only the interstitial volume behind the upper balustrades.
    part(19.45,-234.99,68.60,FRONT-.018,F+4.47,SPRING-F-4.755,'wall:A6AEAF')
    # Weather seal and shallow headrail around the entire glass drum.
    for i in range(n):
        a,b=p(i,0),p(i+1,0)
        for dz,w,h,mat in ((-.279,.306,.479,'wall:E3E0D6'),
                           (-.553,.374,.084,SATIN)):
            beam((a[0],a[1],SPRING+dz),(b[0],b[1],SPRING+dz),w,h,mat)
        if i<n//2 and min(a[1],b[1])>FRONT:continue
        panel(*a[:2],*b[:2],F+7.19,SPRING-F-7.64,PLASTER)
        beam((*a[:2],F+7.19),(*b[:2],F+7.19),.231,.154,'metal:C4BBAE')


def _drum():
    batch('aero.hall.drum',560)
    # Above the entry the curtain wall continues across the chord.
    ys=lambda x:CY+RY*sqrt(1-(x/RX)**2)
    nodes=[-18.15,-16.54,-14.76,-12.93,-10.97,-8.92,-6.8,-4.6,-2.30,
           0.,2.30,4.60,6.8,8.92,10.97,12.93,14.76,16.54,18.15]
    for i,(a,c) in enumerate(zip(nodes,nodes[1:])):
        b,d=ys(a),ys(c)
        central=abs((a+c)/2)<4.60
        foot=F+(3.46 if central else 0)
        panel(a,b,c,d,foot,SPRING-foot,'glass:91B5C3')
        for h in (.165,1.808,3.48,5.13,6.805,8.43,9.786):
            if F+h>=foot:beam((a,b,F+h),(c,d,F+h),.115,.083,RIM)
        if not central:
            # Tight staircase of short blockers around the convex glass;
            # long bounding boxes would cut too far into the terrace.
            for j in range(4):
                t=a+(c-a)*j/4
                u=a+(c-a)*(j+1)/4
                low,high=sorted((b+(d-b)*j/4,b+(d-b)*(j+1)/4))
                block(t-.034,low-.079,u+.034,high+.079,F)
            beam((a,b,F+.119),(c,d,F+.119),.18,.238,BRONZE)
    for x in nodes:
        bottom=3.46 if abs(x)<4.6 else 0.
        box((x,ys(x),F+(10.02+bottom)*.5),(.086,.154,10.02-bottom),RIM)
    # Sparse steel behind the weather seal. A brown granite socket is
    # visible below the silver yoke on the entry side of each pair.
    for x in (-14.76,-6.8,6.8,14.76):
        y=ys(x)-.52
        post(x,y,F,1.74,.455,'78614B',12)
        post(x,y,F+1.74,8.41,.345,'metal:B3B8B8',12)
        post(x,y,F+1.716,.097,.471,BRONZE,12)
        for a in (-1,1):
            box((x+a*.31,y-.019,F+5.685),(.092,.578,7.81),RIM)
        block(x-.475,y-.478,x+.475,y+.478,F)
    for s in (-1,1):
        a,c=sorted((s*18.15,s*22.33))
        part(a,-215.5,c,-215.234,F,SPRING-F,SKIN)
        block(a,-215.56,c,-215.22,F)


def _entrance():
    batch('aero.hall.door',236)
    # Sight line from either belt landing, clear under the bridge skylight.
    for d in (-1,1):
        a,c=sorted((d*.63,d*5.29))
        part(a,ENTRY,c,BRIDGE,F+3.5,.249,'metal:DADBD7')
        for y in (-206.72,-208.81):
            box((d*2.96,y,F+3.492),(4.63,.014,.016),SATIN)
        box((d*.636,(ENTRY+BRIDGE)*.5,F+3.732),(.082,BRIDGE-ENTRY,.421),AL)
        quad((0,BRIDGE,F+4.06),(0,ENTRY,F+4.06),(d*.63,ENTRY,F+3.79),
             (d*.63,BRIDGE,F+3.79),'glass:BAD1D0')
        for y in (-206.90,-208.43,-209.96):
            beam((0,y,F+4.06),(d*.63,y,F+3.795),.082,.098,RIM)
    slide(0,ENTRY,F,YP,3.65,1.905,2.414)
    for s in (-1,1):
        a,c=sorted((s*3.73,s*4.606))
        part(a,ENTRY-.118,c,ENTRY+.117,F,3.50,'wall:888780')
        block(a,ENTRY-.16,c,ENTRY+.15,F)
    box((0,ENTRY,F+3.023),(7.511,.344,.978),'metal:757B7D')
    sign((0,ENTRY+.177,F+2.913),7.31,.523,YP,'aero_panel_entry')
    lightbox((0,ENTRY-.21,F+2.895),6.217,.621,YM,'aero_way_straight')
    # A stone threshold across the circular plan, flush with the paving.
    part(-4.56,ENTRY-1.488,4.56,ENTRY-.12,F+.002,.005,'685F56',caps=(False,True))
    guide(1.19,BRIDGE,1.19,-207.522,F)
    warning(1.19,-207.81,F)
    guide(1.478,-207.81,2.182,-207.81,F)
    warning(2.47,-207.81,F)
    guide(2.47,-208.098,2.47,-209.06,F)
    warning(2.47,-209.35,F)
    guide(1.48,-209.35,2.18,-209.35,F)
    warning(1.19,-209.35,F)
    guide(1.19,-209.64,1.19,-210.26,F)
    lightbox((0,-219.695,F+2.763),6.77,.531,YP,'aero_way_atrium')
    for x in (-2.787,2.787):post(x,-219.695,F+3.02,.24,.021,SATIN)
    batch('aero.lights.entry',154)
    for x in (-3.36,-1.32,1.32,3.36):
        for y in (-206.28,-207.80,-209.48):
            downlight(x,y,F+3.5,.073)


def _portal():
    # The white opal surround is concentric with the projecting balcony,
    # not a flat bus sign suspended from the ceiling.
    batch('aero.hall.portal',195)
    cx,cy=23.05,ARCH
    r,a=9.71,.414
    cornice(cx,cy,F+3.283,r,pi-a,pi+a,1.141,.495,'metal:C3C5C1')
    arc_face(cx,cy,F+3.314,r+.006,pi-a+.004,pi+a-.004,1.093,'aero_lit_portal')
    for s,name in ((1,'rent'),(-1,'shops')):
        u,v=cx-r*cos(a)+.26,cy+s*(r*sin(a)+.462)
        box((u,v,F+2.213),(.441,.944,4.426),'metal:BFC1BD')
        sign((u-.225,v,F+2.338),.822,4.111,XM,'aero_lit_'+name)
        block(u-.23,v-.482,u+.23,v+.482,F)
    # Automatic doors behind the atrium arch. The arrow on each retracted
    # pane leads to the corresponding rental counter. The lower escalator
    # is immediately to the left of this pair.
    for d in (-1,1):
        y=ARCH+d*2.165
        slide(19.,y,F,XM,1.908,1.036,2.278,
              decals=('aero_film_carleft','aero_film_carup'))
    for a,b in ((-235.,ARCH-4.141),(ARCH-.18,ARCH+.18),(ARCH+4.141,FRONT)):
        wall(18.856,a,19.135,b,F,3.20,'wall:D1C3AD')
    part(18.84,ARCH-4.193,19.146,ARCH+4.193,F+2.478,.722,'metal:797165')
    lightbox((19.193,ARCH,F+2.76),5.39,.542,XP,'aero_way_straight')
    # The underside and edge of the balcony use the same chord stations,
    # cut back from both light-box jambs. Nothing crosses either printed face.
    points=[(cx-9.12*cos(t),cy-9.12*sin(t))
            for t in (-.61+.061*i for i in range(21))]
    for i,((x,y),(u,v)) in enumerate(zip(points,points[1:])):
        quad((x,y,F+3.126),(19.461,y,F+3.126),(19.461,v,F+3.126),
             (u,v,F+3.126),PLASTER)
        quad((x,y,F+4.429),(u,v,F+4.429),(19.461,v,F+4.429),
             (19.461,y,F+4.429),'floor:CCC2AE')
        panel(x,y,u,v,F+3.126,1.303,'wall:DED7C9')
        panel(x,y,u,v,F+4.429,1.266,GLASS)
        tube((x,y,F+5.695),(u,v,F+5.695),.045,BRONZE,8,caps=(False,False))
        if i%4==0:post(x,y,F+4.429,1.265,.034,AL,8)
    post(*points[-1],F+4.429,1.265,.034,AL,8)
    # The 2026 view through the glass just above the opal lettering shows
    # an inset arc with three square light trims and louvred returns. End
    # the shallow reveal at the sealed backing of the transfer gallery.
    part(19.37,ARCH-5.57,19.46,ARCH+5.57,F+4.42,2.57,'wall:C9BDAC')
    cornice(cx,cy,F+6.89,7.45,pi-.747,pi+.747,.363,4.32,PLASTER)
    cornice(cx,cy,F+6.957,7.473,pi-.741,pi+.741,.042,.064,BRONZE)
    for d in (-1,1):
        y=ARCH+5.038*d
        box((19.34,y,F+5.572),(.107,.977,2.213),BRONZE)
        for j in range(24):
            panel(19.28,y+.435,19.28,y-.435,F+4.53+.087*j,.047,'53504D')
        for t in (.795,2.734):
            tube((16.91,ARCH+t*d,F+6.875),(16.91,ARCH+t*d,F+6.895),
                 .078,'575752',8,caps=(True,False))
    for h,radius,depth,m in ((3.121,9.17,.048,BRONZE),
                             (3.209,9.15,.109,'metal:CCC4B6'),
                             (4.402,9.21,.061,SATIN)):
        cornice(cx,cy,F+h,radius,pi-.61,pi+.61,depth,.116,m,n=20)
    cornice(cx,cy,F+2.913,7.654,pi-.588,pi+.588,.214,.642,'metal:786F62')
    cornice(cx,cy,F+2.894,7.591,pi-.588,pi+.588,.033,.099,'metal:B3A995')
    for y in (ARCH-4.89,ARCH+4.89):
        part(14.693,y-.458,19.445,y+.458,F+3.1175,1.301,'wall:D2C8B7')
        box((15.47,y,F+.854),(.865,.869,1.708),'785E4B')
        box((15.47,y,F+5.462),(.773,.817,7.52),'metal:BBB9B0')
        for dx in (-.383,.383):
            box((15.47+dx,y,F+5.791),(.048,.867,8.138),AL)
        block(14.99,y-.459,15.931,y+.459,F)
    # Projection of the corrugated parapet on each side.
        tube((15.47,y,F+9.53),(15.47,y,SPRING),.611,'metal:ACACA9',12)
    for a,b in ((FRONT-4.23,FRONT),(-235.,ARCH-4.49)):
        part(14.829,a,19.59,b,F+3.124,1.284,'wall:D5D2C8')
        part(14.768,a,19.45,b,F+3.205,.058,SATIN)
        panel(14.874,a,14.874,b,F+4.408,1.226,GLASS)
        tube((14.874,a,F+5.63),(14.874,b,F+5.63),.046,BRONZE)
        # Carry the short end of the handrail into the portal pier. From
        # the floor the return and support pins silhouette against the glass.
        count=round((b-a)/2.)
        for j in range(count+1):
            post(14.874,a+(b-a)*j/count,F+4.404,1.226,.033,AL,8)
        y=a if a>ARCH else b
        tube((14.874,y,F+5.63),(15.21,y,F+5.63),.046,BRONZE,8,caps=(False,False))
        panel(14.874,y,15.204,y,F+4.408,1.226,GLASS)
        for j in range(int((b-a)*8)):
            box((14.813,a+.1+j/8,F+3.86),(.038,.045,1.036),SKIN,
                caps=(False,False))
    batch('aero.lights.portal',118)
    for y in (ARCH-.441,ARCH,ARCH+.441):
        box((16.314,y,F+6.881),(.336,.328,.023),AL)
        downlight(16.314,y,F+6.869,.113)
    for y in (ARCH-3.632,ARCH-3.04,ARCH-2.21,ARCH-1.63,
              ARCH+1.63,ARCH+2.21,ARCH+3.04,ARCH+3.632):
        downlight(18.397,y,F+3.126,.081)
    for y in (ARCH-2.7,ARCH,ARCH+2.7):downlight(15.843,y,F+3.126,.084)


def build():
    import aeroplaza_atrium
    _dome()
    _drum()
    _entrance()
    _portal()
    aeroplaza_atrium.build()
