"""Passenger buildings at T2, metres in the island reference frame.

The long edges and light courts follow the GSI photo and building tiles
57385/26083 and 57386/26082–83, registered to the existing apron control.
https://maps.gsi.go.jp/#18/34.438308/135.233411/&ls=seamlessphoto
https://maps.gsi.go.jp/development/vt.html
References/05_Site/01_Osaka_KIX_FY2024.pdf p.5 identifies the site as 21.
The 2026 terminal advertising plan describes the room adjacencies
https://rs.kansai-airports.co.jp/business/advertising/kaa_ad_map_kix.pdf#page=12
and the steel work, skylights, columns, spun shades and planted light court
are based on https://travel.watch.impress.co.jp/docs/news/1039976.html
(21–23) and https://travel.watch.impress.co.jp/docs/news/2097942.html
(03–04, 20–34). Bay pitch, colours, section depths, roof levels and
internal partitions are reconstructed, not a survey or an as-built drawing.
"""
from math import ceil
from random import Random
import kit
import streetside
import t2_lettering
from kit import box, beam, tube, quad
from t2_geometry import (F,G,SILVER,STEEL,FRAME,EDGE,WHITE,GLASS,LAMP,TILE,
                         STONE,CARPET,E,W,N,S,batch,instance,b,top,floor,
                         obstacle,line,wall,glazing,facade)

# Centreline holes shared with the apron galleries and the outdoor court.
INT_DOORS = (519,583)
DOM_BRIDGE = -946
DOM_RETURN = -1027
DOM_LINKS = (-1024,-907)
DOM_BACK = 781
DOORS = ((750,-925),(750,-986),(735,-1032),(688,-1022),(588,-925))


def _floor():
    batch('floor.domestic',218)
    floor(750,-1039,790,-870)
    floor(790,-1008,797,-995)
    floor(797,-1039,851,-1008,'939397')
    floor(797,-1008,805,-995,'939397')
    floor(805,-1008,851,-1006.1,'939397')
    floor(790,-995,840,-921,STONE)
    floor(816,-921,840,-900,STONE)
    floor(790,-900,840,-870,STONE)
    batch('floor.carpet.domestic',127)
    floor(790,-921,816,-900,CARPET)
    batch('floor.international',216)
    floor(592,-1056,735,-1022)
    floor(588,-1038.5,592,-1029.5)
    floor(482,-1037,527,-997)
    floor(574,-1038.5,588,-974)
    floor(502,-974,588,-910)
    batch('floor.carpet.international',165)
    floor(462,-1063,588,-1038.5,CARPET)
    floor(462,-1038.5,574,-1037,CARPET)
    floor(462,-1037,482,-997,CARPET)
    floor(527,-1037,574,-992.5,CARPET)


# NILIM, 2012, slide 28: the original low-cost hall max. was 7.8 m.
# https://www.nilim.go.jp/lab/bbg/kouenkai/kouenkai2012/pdf/121204_8.pdf#page=28
# Reserve 250 mm plinth + 280 mm deck + 100 mm upstand. The later PV
# arrays sit above the original structure. This datum does not apply to the
# international extension: https://www.kumagaigumi.co.jp/works/002371.html
HD,HC,HI,HA = 7.17,8.30,7.66,9.50
DECK=.28
SKIN='roof:CDD2CE'
SOFFIT='roof:E1E2DD'
GIRDER='metal:D8DAD6'
PROFILE='metal:C7CBC8'


def roof_fittings(hall,solar,plant):
    """Horizon uses slab top, in its G datum. Only over solid roof fields.

    Placement is a visual estimate. Arrays on the domestic hall came into
    service in 2020, those on international/check-in in December 2025.
    https://www.kansai-airports.co.jp/sustainability/environment/renewable-hydrogen/
    """
    if hall==805:
        h=HD+DECK+F-G
        for x,y,w,d,n,m in ((798,-847.5,78,33,6,4),(765,-1022,23,24,3,4),
                            (822,-1024,48,24,5,4),(802,-942,24,135,3,14),
                            (753.6,-930,5.3,117,1,13)):
            solar(x,y,w,d,h,n,m)
    elif hall==668:
        h=HC+DECK+F-G
        solar(662,-1055,127,9,h,9,2)
        solar(664,-1025.3,129,4.7,h,10,1)
        for u in (600.,626.,667.,707.,728.):plant(u,-1040,5.9,2.1,h,1.14)
    elif hall==515:
        h=HI+DECK+F-G
        solar(522,-1031,102,47,h,9,6)
        solar(549,-986,57,15,h,5,2)
        for u in (474.,529.,553.,582.):plant(u,-1059,7.3,3.9,h,1.63)
    elif hall==545:
        h=HA+DECK+F-G
        solar(538,-943,57,52,h,5,6)
        for u in (519.,544.,562.):plant(u,-913.4,7.3,2.6,h,1.64)


def _slab(x1,y1,x2,y2,h):
    if x2<=x1 or y2<=y1:return
    b((x1+x2)/2,(y1+y2)/2,h+DECK/2,x2-x1,y2-y1,DECK,SKIN)
    kit.cur.m[-6]=SOFFIT


def _deck(key,x1,y1,x2,y2,h,lights=(),runs=()):
    """Folded insulated deck with framed gaps for the translucent strips."""
    batch('shell.deck.'+key,2900)
    start=y1
    for y in lights:
        a,c=y-.91,y+.91
        _slab(x1,start,x2,a,h)
        u=x1
        for lo,hi in runs:
            _slab(u,a,lo,c,h)
            # Daylight through diffuse polycarbonate. Not an electric emitter
            # in lights.py, so the narrow roof lights never spawn point lamps.
            b((lo+hi)*.5,y,h+.189,hi-lo,1.82,.036,'light:D1DFE7')
            for v in (a,c):
                line('y',v,lo,hi,h-.032,h+DECK+.044,.098,STEEL)
            count=round((hi-lo)/1.64)
            for j in range(count+1):
                line('x',lo+j*(hi-lo)/count,a+.016,c-.016,h+.045,h+DECK+.039,.063,FRAME)
            u=hi
        _slab(u,a,x2,c,h)
        start=c
    _slab(x1,start,x2,y2,h)
    for a in (x1+.063,x2-.063):line('x',a,y1,y2,h+DECK,h+DECK+.10,.126,STEEL)
    for a in (y1+.063,y2-.063):line('y',a,x1+.126,x2-.126,h+DECK,h+DECK+.10,.126,STEEL)


def _column(height):
    # A painted square steel tube, welded to a plate with four anchor heads.
    box((0,0,.024),(.54,.54,.048),STEEL,caps=(False,True))
    box((0,0,.134),(.378,.378,.172),EDGE)
    box((0,0,(height-.32+.22)/2),(.342,.342,height-.54),GIRDER)
    for z in (.208,2.794,height-.501):
        box((0,0,z),(.379,.379,.041),PROFILE)
    for s in (-1,1):
        for t in (-1,1):
            tube((s*.218,t*.218,.048),(s*.218,t*.218,.081),.029,EDGE,6,caps=(False,True))
    box((0,0,height-.35),(.495,.49,.061),FRAME)
    for s in (-1,1):
        beam((s*.134,0,height-.878),(s*.861,0,height-.283),.126,.096,GIRDER)


def _shade(rise):
    # Suspended high bay lights here are small spun-aluminium domes, each
    # with a recessed luminous disc. Local z = 0 at the frosted face.
    from math import sin,cos,pi
    n=10
    profile=((.176,.002),(.178,.040),(.116,.134),(.082,.152),(.082,.241))
    v=[(r*cos(2*pi*i/n),r*sin(2*pi*i/n),z) for r,z in profile for i in range(n)]
    kit.cur.add(v,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
                   for j in range(len(profile)-1) for i in range(n)]+[tuple(range(4*n,5*n))],
                'metal:CFD2CD',4*n)
    tube((0,0,0),(0,0,.012),.174,LAMP,10,caps=(True,False))
    box((0,0,(rise+.24)/2),(.018,.018,rise-.24),STEEL)


def _steel(key,x1,y1,x2,y2,h,beam_rows,pillars,ducts,bright):
    batch('shell.steel.'+key,196)
    for x,y in pillars:
        instance('shell.pier.'+str(h),(x,y,F),151,_column,h)
        obstacle(x,y,.488,.488)
    for y in beam_rows:
        line('y',y,x1+.022,x2-.022,h-.302,h-.035,.062,GIRDER)
        line('y',y,x1+.022,x2-.022,h-.034,h,.229,GIRDER)
        line('y',y,x1+.022,x2-.022,h-.332,h-.302,.261,GIRDER)
    # Return joists under the roof, with lighter edge purlins at mid-bay.
    n=ceil((x2-x1)/4.36)
    for j in range(n):
        x=x1+(x2-x1)*(j+.5)/n
        line('x',x,y1+.022,y2-.022,h-.159,h,.061,GIRDER)
        line('x',x,y1+.022,y2-.022,h-.182,h-.159,.135,PROFILE)
    for x1d,y1d,x2d,y2d in ducts:
        length=abs(x2d-x1d+y2d-y1d)
        u,v=(x2d-x1d)/length,(y2d-y1d)/length
        z=F+h-.736
        def pipe(d,w=0):return x1d+d*u+v*w,y1d+d*v-u*w,z
        tube(pipe(0),pipe(length),.319,'metal:CED2D0',12)
        tube(pipe(0,.418),pipe(length,.418),.049,STEEL,6)
        for j in range(round(length/4.56)):
            a=(j+.5)*length/round(length/4.56)
            tube(pipe(a-.026),pipe(a+.026),.337,PROFILE,10)
            x,y,_=pipe(a)
            b(x,y,h-.199,.035,.041,.398,STEEL)
            if j%2:
                b(x,y,h-1.046,.46,.43,.06,STEEL)
                b(x,y,h-1.082,.403,.369,.016,'737D80')
    # The luminaires are repeated instances, so the exported mesh includes
    # the small curved shade only once at a given suspension length.
    high=5.92 if h==HD else 6.27 if h==HC else 6.4
    for x,y in bright:
        instance('ceiling.highbay.'+str(h),(x,y,F+high),133,_shade,h-high)


def _roof():
    _deck('domestic',750,-1039,840,-870,HD,range(-988,-875,16),((757,785),(817,836)))
    _deck('reclaim',840,-1039,851,-995,HD)
    _deck('service',750,-870,861,-828,HD)
    _deck('domesticBack',750,-1059,851,-1039,HD)
    _deck('domesticReturn',851,-1059,861,-870,HD)
    _deck('checkin',592,-1063,735,-1022,HC,(-1046,-1030),((601,727),))
    _deck('airside',462,-1063,588,-997,HI)
    _deck('inspection',516,-997,588,-974,HI)
    _deck('arrival',502,-974,588,-910,HA)
    # The two domestic camera corridors and the cafe duct bank remain clear.
    pillars=[(u,v) for u in (759,782,805,828) for v in range(-976,-879,16)
             if (u,v) not in ((782,-944),(782,-928),(805,-912))]
    pillars.extend([(u,v) for u in (759,782) for v in (-1024,-1008)])
    def lit(x,y):
        if y<-995:return not (790<x<797 or (y>-1007 and x>=805))
        if x<758 and (-974<y<-947 or -903<y<-877):return False
        if 790<x<816 and not -921<y<-900:return False
        if x>836 or (816<x<836 and -942<y<-918):return False
        return True
    _steel('domestic',750,-1039,840,-870,HD,range(-1032,-871,8),pillars,
           [(x,-1038.7,x,-870.3) for x in (760.3,779.4,813.1,834.91)],
           [(x,y) for x in range(753,851,5) for y in range(-1036,-870,5) if lit(x,y)])
    _steel('checkin',592,-1056,735,-1022,HC,range(-1054,-1021,8),
           [(x,-1038) for x in (618,650,682,714)],
           [(592.21,y,734.78,y) for y in (-1051.21,-1039.86,-1025.33)],
           [(x,y) for x in range(595,735,5) for y in range(-1053,-1022,5)])
    _steel('arrivals',572,-974,588,-910,HA,range(-970,-909,8),[],
           [(574.2,-973.75,574.2,-910.36)],[(x,y) for x in (575.7,581.,585.6)
             for y in range(-971,-910,5)])


def _court():
    # Opening photograph 34 shows an open light court beyond the massage
    # chairs. The white pebbles and squares of ground cover are visible
    # between glazed lounge and the blank metal side of the return passage.
    batch('shell.garden',173)
    wall('x',840,-995,-870,HD,((-972,46,4.28),(-946,6,3.16),(-906.5,73,4.28)),
         thick=.165,trim=False)
    for a,c in ((-995,-949),(-943,-870)):
        glazing('x',840,a,c,.013,4.28,1.92)
        n=round((c-a)/7.42)
        for j in range(n):
            y=a+(c-a)*(j+.5)/n
            b(840.237,y,2.22,.144,.152,4.74,FRAME)
            if j%3==1:
                for s in (-1,1):
                    tube((840.3,y+s*1.69,F+.046),(840.3,y-s*1.69,F+4.29),
                         .014,PROFILE,5)
        top(840.06,a,850.93,c,-.111,'D7D6C9')
        for j in range(int((c-a)/1.98)):
            for i in range(5):
                if (i+j*2)%5 in (0,1,4) and (j+i*3)%7:
                    x,y=840.86+1.985*i,a+1.774*j+.71
                    top(x,y,x+1.89,y+1.68,-.099,('76944E','7C9655','839755')[(i+2*j)%3])
        for k in range(round((c-a)/5.68)):
            y=a+2.6+k*(c-a)/round((c-a)/5.68)
            x=847.1+(k%3)*.89
            instance('garden.tree.'+str(k%3),(x,y,F-.11),103,streetside.crown,
                     (0,0,2.54),31+k%3,0)
            for j in (-1,1):
                instance('garden.topiary.'+str((k+j)%3),(x+.55*j,y+1.32*j,F-.104),
                         65,streetside.bed,0,0,0,1.43,1.35,.86,143+(k+j)%3)
        for k in range(round((c-a)/10.)):
            y=a+(k+.5)*(c-a)/round((c-a)/10.)
            b(850.75,y,HD/2-.065,.197,.205,HD+.13,FRAME)
            tube((850.555,y,F-.10),(850.555,y,F+HD),.094,'E1E1DD',8)
            for z in (.342,2.40,4.51,6.5):
                b(850.638,y,z,.39,.225,.066,PROFILE)
    line('y',-870.12,840,851,0,HD,.24,'C7C9C6')
    line('x',850.975,-994.989,-870.011,3.84,3.99,.192,STEEL)


def _domestic():
    batch('shell.domestic',2900)
    facade('x',750,-1039,-870,W,((-1014,'',10.,6.),(-986,'B',13.,5.),(-925,'A',15.,5.)),HD)
    wall('y',-1039,750,790,HD)
    # Non-public service bays under the southern and western roof plates.
    for axis,at,a,c,h in (('x',750,-870,-828,HD),('y',-828,750,861,HD),
                          ('x',861,-870,-828,HD),('x',750,-1059,-1039,HD)):
        wall(axis,at,a,c,h,mat='BFC6C6',trim=False)
    for x in range(755,859,8):
        b(x,-827.854,2.27,7.61,.112,4.54,'A2ACB1')
        b(x,-827.78,4.48,7.65,.14,.194,STEEL)
    # The grey core continues behind the white return gallery. There is
    # no walk plane behind the enclosure.
    wall('y',-1059,750,861,HD,((DOM_BACK,5,3.12),))
    wall('y',-1049,750,851,HD)
    wall('x',774,-1059,-1049,HD)
    wall('x',850.9,-1049,-1039,HD,thick=.20)
    wall('x',861,-1059,-870,HD,tuple((v,5,3.12) for v in DOM_LINKS))
    wall('x',851,-995,-870,HD,((DOM_BRIDGE,6,3.16),))
    wall('y',-870,851,861,HD)
    # A step between the court and the service fascia is visible beyond
    # the window from an eye at x≈837, including at the reveal of the door.
    line('y',-995.085,840,851,-.164,0,.17,STEEL)
    _court()


def _international():
    batch('shell.checkin',2900)
    facade('x',735,-1063,-1022,E,((-1032,'C',14.,5.),),HC)
    facade('y',-1022,592,735,S,((688,'D',17.,5.),),HC,
           ((624.4,12.38),(646.6,12.38),(674.48,9.76)))
    batch('shell.checkin.letters',123)
    t2_lettering.international(721.47,-1021.878,F+1.846)
    batch('shell.checkin.rear',2900)
    wall('x',592,-1063,-1022,HC,((-1034,9.,3.073),))
    wall('y',-1063,592,735,HC)
    wall('x',588,-1063,-974,HI,((-1034,9.,3.073),))
    for v in (-1038.5,-1029.5):
        wall('y',v,588.09,591.91,4.28)
    _slab(588,-1038.6,592,-1029.4,4.28)
    batch('ceiling.int.link',117)
    b(590,-1034,4.24,.126,3.24,.08,LAMP)
    batch('shell.int',2900)
    wall('y',-1063,462,588,HI,tuple((x,5.,3.12) for x in INT_DOORS))
    wall('x',462,-1063,-997,HI,((-1027,5.,3.12),))
    wall('y',-997,462,516,HI)
    wall('x',516,-997,-974,HI)
    # International arrival inlet is a separate path from the apron.
    wall('x',462,-997,-990,4.28,((-993.5,5.,3.12),))
    wall('y',-990,462,502,4.28)
    wall('x',502.175,-990,-974,4.28,thick=.35)
    _slab(461.992,-997,502,-990,4.28)
    _slab(502,-997,516,-974,4.28)
    batch('shell.arrival',2900)
    wall('x',502.175,-974,-910,HA,thick=.35)
    wall('y',-910.175,502.35,572,HA,thick=.35)
    wall('y',-910.175,572,587.65,HA,((580.,12.,4.43),),thick=.35)
    glazing('y',-910.175,574,586,.005,4.43,1.5)
    facade('x',587.825,-974,-910,E,((-925,'E',13.16,5.),),HA)
    # The 2F foot disc must also stop at its perimeter. The 1F blocker
    # attached to the tall exterior walls is evaluated at floor datum only.
    kit.block(502,-974,502.35,-910,F+5)
    kit.block(502.35,-910.35,572,-910,F+5)
    kit.block(571.8,-974,572,-910.35,F+5)


def build():
    _floor()
    _domestic()
    _international()
    _roof()
