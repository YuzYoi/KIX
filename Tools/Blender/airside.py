"""KIX T1 airside: parametric passenger spaces, two wings and AGT.

Dimensions in metres. The 1,672 m overall length and shuttle envelope are
operator dimensions (https://www.kansai-airports.co.jp/business/airports-kix/).
KAN_DW_100 and KAN__173 guide the shell. Storefront spacing, actual lease
boundaries, station positions and specific gates are calibration estimates.
"""
import json
from math import atan2, hypot
from gate_layout import GATES
from pathlib import Path
import kit
from kit import (pi, sin, cos, sqrt, batch, duplicate, walk, block, ramp, spot,
                 box, beam, tube, quad, tri, sign, add, sub, mul, anchor)

F = -11.7                       # airside promenade
U = -4.8                        # shuttle platform
G = -18.75                      # apron
B = 14.4
END = 836.0
STOPS = (158.4, 432.0, 748.8)
# ANA international departures diagram, KIX FAQs 651 and 656. The two
# destination-specific lines share a platform only at the main terminal.
# Length, landing coordinates and the south gate 38 assignment are fitted.
TRACKS = (85.,96.25)
STAIR_Y = sum(TRACKS)/2
REAR = tuple(g.x for g in GATES.values() if g.heading==pi)
CLOUD = 'light:FFF0CE'
SLATE = '232D40'
SILVER = 'metal:A0ACB3'
STEEL = 'metal:CAD1CE'
GLASS = 'glass:B6E3E8'
SKY = 'glass:94C8D6'
OAK = 'DDAD79'
IVORY = 'F6E8D7'
GREEN = '1CA884'
DARK = '172435'
AMBER = 'F3B636'
LIME = 'light:C3EC42'
PINK = 'light:FFCAC4'
JADE = '648856'


def place(name, offsets, draw, far):
    """One true mesh per repeated part; collision is deliberately independent."""
    (x,y,z),*more=offsets
    batch('air_'+name,far)
    draw(x,y,z)
    for pt in more:
        duplicate('air_'+name,sub(pt,(x,y,z)),far)


def board(p,w,h,normal,key,back=None,depth=.1):
    x,y,z=p
    a,b=normal
    if key.startswith('gate') or key in ('north','south','n','s','rail','back','main','np','sp','down','term','mid','tip'):
        kit.lightbox(p,w,h,normal,'air_'+key,'air_'+back if back else None,depth)
        return
    box(p,(depth,w,h) if a else (w,depth,h),SLATE)
    for sense,which in ((1,key),(-1,back)):
        if which:
            sign((x+sense*a*(depth*.5+.006), y+sense*b*(depth*.5+.006),z),
                 w,h,(a*sense,b*sense),'air_'+which)


def disc(x,y,z,r,d,mat,n=20):
    tube((x,y,z),(x,y,z+d),r,mat,n)


def globe(x,y,z,r,material,sy=1,sz=1,n=10):
    # Smooth, pole-safe lathe for the floating cloud and sculptural furniture.
    vertices=[(x,y,z-r*sz)]
    faces=[]
    rings=8
    for j in range(1,rings):
        a=(j/rings-.5)*pi
        vertices.extend((x+r*cos(a)*cos(2*pi*i/n), y+sy*r*cos(a)*sin(2*pi*i/n),
                         z+sz*r*sin(a)) for i in range(n))
        for i in range(n):
            a1=1+(j-1)*n+i
            a2=1+(j-1)*n+(i+1)%n
            faces.append((0,a2,a1) if j==1 else (a1-n,a2-n,a2,a1))
    top=len(vertices)
    vertices.append((x,y,z+r*sz))
    for i in range(n):
        faces.append((top-n+i,top-n+(i+1)%n,top))
    kit.cur.add(vertices,faces,material,len(faces))


def freestand(x,y,z):
    box((x,y,z+.065),(1.12,.62,.13),SLATE)
    box((x,y,z+1.26),(1.05,.16,2.42),'metal:393A3B')
    for s in (-1,1):
        box((x+s*.51,y,z+1.27),(.023,.169,2.39),'metal:888580')
        box((x+s*.468,y,z+1.33),(.016,.191,2.017),'metal:222325')
        box((x,y,z+1.33+s*1.011),(.952,.191,.022),'metal:222325')
        box((x,y+s*.094,z+.209),(.27,.01,.023),'141615')
        for j in range(-4,5):
            box((x+.053*j,y+.082*s,z+2.407),(.028,.006,.04),'17191E')
    sign((x,y-.087,z+1.33),.92,2,(0,-1),'air_board')
    sign((x,y+.087,z+1.33),.92,2,(0,1),'air_board')
    box((x+.099,y-.10,z+.21),(.017,.003,.006),'light:77DCF1')


def shopping():
    """Clocks and departure boards on the apron promenade.

    retail.build() fits the shops and the open passages to the main plaza.
    Keep flight data on the original pair of LCDs in each totem.
    """
    screens=[(x,89.22,F) for x in (-103,-62,-24,-2.8,29.68,50.2,94.8,126.0)]
    place('screens',screens,freestand,65)
    for x,y,z in screens:
        block(x-.56,y-.31,x+.56,y+.31,z)
    batch('air_mallsigns',165)
    # Transverse directory between gates 20 and 21 in pop0_00. Different depth and supports
    # for an illuminated inset, a painted side leaf and the clock housing.
    y=97.64
    h=F+3.69
    kit.lightbox((12.60,y,h),3.68,.948,(0,-1),
                 'air_cross_out','air_cross_in',.134,.016)
    for u in (11.12,12.60,14.08):
        for dy in (-.042,.042):
            tube((u,y+dy,h+.46),(u,y+dy,F+4.709),.012,STEEL,8)
            tube((u,y+dy,F+4.626),(u,y+dy,F+4.705),.027,SILVER,10)
        box((u,y,h+.482),(.092,.136,.023),'metal:746F69')
    kit.lightbox((10.071,y,h),1.35,.932,(0,1),
                 'air_card_lounge','air_route_services',.029,.009)
    for u in (9.53,10.49):
        tube((u,y,h+.458),(u,y,F+4.701),.004,'metal:B9B7AF',6)
    # Couple the two cases through their side rails only. The clamp on
    # the thin lounge panel must stay behind both printed surfaces.
    for u,depth in ((10.752,.016),(14.449,.025)):
        for t in (-.337,.337):
            box((u,y,h+t),(.083,depth,.049),'metal:5A5652')
    u=14.927
    kit.lightbox((u,y,h),.936,.944,(0,1),'air_clock','air_clock',.177,.018)
    for t in (-.302,.302):
        tube((u+t,y,h+.467),(u+t,y,F+4.71),.014,STEEL,8)
    # Stainless round surround, with a separate recessed enamel dial.
    for t in (-1,1):
        for i in range(40):
            def rim(j,dr,dy):
                a=2*pi*j/40
                return u+dr*cos(a),y+t*dy,h+dr*sin(a)
            quad(rim(i,.444,.079),rim(i+1,.444,.079),
                 rim(i+1,.433,.086),rim(i,.433,.086),SILVER)
    for side in (-1,1):
        for x0 in (14.4,41.2,71.3,107.4,129.6):
            x=x0*side
            board((x,91,F+3.68),4.45,.87,(-side,0),'s' if side>0 else 'n','main')
            for dy in (-1.88,1.88):
                tube((x,91+dy,F+4.07),(x,91+dy,F+4.7),.02,STEEL)
    board((4.66,89.8,F+3.64),4.9,.96,(0,-1),'north')
    board((9.74,89.8,F+3.64),4.9,.96,(0,-1),'south')
    for x in (2.5,6.5,7.9,11.9):
        tube((x,89.8,F+4.1),(x,89.8,F+4.7),.021,STEEL)
    spot('shops','国际商业区',0.,48.6,F,0,4)


def seat_row(x,y,z,detailed=False):
    """Five paired moulded shells. 660 mm pitch and 484.5 mm cushion datum
    match the seated travellers. The open cast arms and splayed shoes follow
    the renovated window benches in pop0_01.
    """
    alloy='metal:B5B9B5'
    edge='metal:919A9E'
    for s in (-1,1):
        # One crossmember ties the two banks together. Four outward
        # rake legs carry the bench; each terminates at a rubber shoe.
        dx=x+s*1.095
        box((dx,y,z+.332),(.074,.837,.059),alloy)
        for side in (-1,1):
            a=(dx,y+side*.285,z+.331)
            b=(dx+s*.130,y+side*.68,z+.026)
            beam(a,b,.047,.050,alloy)
            if detailed:
                box((dx,y+side*.306,z+.321),(.109,.162,.078),edge)
                disc(b[0],b[1],z,.051,.022,'21232A',8)
                disc(b[0],b[1],z+.021,.031,.029,edge,8)
            else:
                box((b[0],b[1],z+.015),(.079,.072,.03),'25282F')

    for side in (-1,1):
        def path(sx,sections,material,soft=False):
            # Sweep a closed cross section from front to back. The top faces
            # share normals around the lumbar bend, not across the end caps.
            n=len(sections[0])
            points=[(sx+u,y+side*v,z+w) for ring in sections for u,v,w in ring]
            end=len(points)-n
            faces=[]
            for start in range(0,end,n):
                for j in range(n):
                    a,b=start+j,start+(j+1)%n
                    faces.append((a,a+n,b+n,b))
            faces.extend((tuple(range(n)),tuple(reversed(range(end,end+n)))))
            if side<0:
                faces=[tuple(reversed(f)) for f in faces]
            kit.cur.add(points,faces,material,len(faces)-2 if soft else 0)

        box((x,y+side*.381,z+.371),(3.324,.104,.101),edge)
        for a in range(5):
            sx=x+(a-2)*.66
            cover=('3B4651','394652','3F4B57')[a%3]
            if detailed:
                # Each section describes width, inner and outer skin in Y/Z.
                # The shoulders narrow and the edge turns under at the knee.
                profile=((.272,.767,.462,.769,.444),
                         (.289,.746,.481,.744,.424),
                         (.295,.707,.4845,.706,.417),
                         (.295,.311,.4845,.290,.417),
                         (.294,.271,.497,.232,.436),
                         (.293,.240,.541,.186,.502),
                         (.281,.134,.960,.072,.946),
                         (.271,.123,.99,.067,.979),
                         (.249,.111,1.006,.081,1.003))
            else:
                profile=((.281,.765,.478,.763,.427),
                         (.293,.293,.4845,.280,.417),
                         (.292,.241,.534,.183,.495),
                         (.258,.109,1.006,.074,1.0))
            rings=[]
            for w,v,h,u,g in profile:
                if detailed:
                    # Soft rolled edges keep the diffuse highlight away from
                    # the sharp silhouette without chamfering the entire row.
                    dv,dh=u-v,g-h
                    rings.append([(-w+.022,v,h),(w-.022,v,h),
                                  (w,v+dv*.23,h+dh*.23),(w,u-dv*.25,g-dh*.25),
                                  (w-.014,u,g),(-w+.014,u,g),
                                  (-w,u-dv*.25,g-dh*.25),(-w,v+dv*.23,h+dh*.23)])
                else:
                    rings.append([(-w,v,h),(w,v,h),(w,u,g),(-w,u,g)])
            path(sx,rings,cover,detailed)
            if detailed:
                # The narrow welt follows the bend down the visible edges.
                start=len(kit.cur.f)-2-(len(rings)-1)*8
                for j in range(start,start+8*(len(rings)-1),8):
                    kit.cur.m[j+2]=kit.cur.m[j+6]='metal:778389'
                box((sx,y+side*.472,z+.411),(.384,.406,.025),'202832')
        # The bent strap is open below the leading grip. Its lower ends
        # terminate at the same longitudinal carrier as the moulded shells.
        for a in ((0,2,4,5) if detailed else (0,5)):
            sx=x+(a-2.5)*.66
            route=[(.428,.389,.398,.394),(.648,.674,.609,.645),
                   (.174,.674,.213,.645),(.331,.393,.359,.398)]
            path(sx,[[(-.019,v,h),(.019,v,h),(.019,u,g),(-.019,u,g)]
                     for v,h,u,g in route],alloy)
            if detailed:
                box((sx,y+side*.377,z+.392),(.046,.295,.041),edge)
                box((sx,y+side*.426,z+.676),(.036,.335,.006),'metal:D7D7CD')


def gate_core(x,y,z,trim=False):
    """Recessed portal, two podiums and a service desk inside the existing
    4.32 x 3.79 m gate enclosure. The desk joinery and screens are inferred.
    """
    alu='metal:9DA9AD'
    rubber='232A32'
    trim_steel='metal:CFD1CD'
    black='162536'
    # The fixed jetway volume projects 0.40 m into the facade. Keep the
    # door panels in front of its opaque end and clear of the floor drain.
    pocket=y-.242
    if trim:
        # Small parts have an independent draw distance. No passenger-facing
        # lettering disappears with the keyboard, ports and diffuser trim.
        for s in (-1,1):
            ax=x+s*.74
            tube((ax,y+.075,z+1.11),(ax,y+.075,z+1.42),.021,alu,10)
            box((ax,y+.061,z+1.443),(.155,.092,.114),rubber)
            box((ax,y+.308,z+1.135),(.410,.172,.031),rubber)
            for j in range(4):
                box((ax,y+.258+j*.032,z+1.158),(.372,.022,.014),'3F474F')
            box((ax+.18*s,y-.051,z+1.339),(.018,.007,.006),'395055')
            box((x+s*1.175,y+.08,z+1.208),(.241,.293,.176),alu)
            box((x+s*1.175,y-.071,z+1.203),(.16,.016,.028),black)
            box((x+s*1.175,y+.08,z+1.302),(.222,.263,.027),rubber)
            for a in (-1,1):
                box((x+s*1.96+a*.128,y-.39,z+.741),(.014,.284,.042),trim_steel)
            for j in range(4):
                box((x+s*1.96,y-.572,z+.247+j*.024),(.169,.009,.009),rubber)
            # Recessed sensor wells along the sliding door seam.
            box((x+s*.123,pocket+2.712,z+1.231),(.061,.042,.119),rubber)
            box((x+s*.123,pocket+2.687,z+1.246),(.027,.010,.032),'light:89DEB3')
            for j in range(6):
                box((x+s*(.158+j*.327),pocket+2.747,z+1.454),(.175,.009,.029),'E1EAE9')
            for j in range(8):
                box((x+s*(.796+j*.067),y-.531,z+.537),(.018,.022,.412),
                    'wall:C49565')
        return

    # The face of the worktop rolls around both passenger-side corners.
    outline=[]
    for s in (-1,1):
        for j in range(5):
            t=(j/4-1)*pi/2
            outline.append((x+s*(1.355+.075*cos(t)),y-.51+.075*sin(t)))
    outline=outline[:5][::-1]+outline[5:]+[(x+1.43,y+.585),(x-1.43,y+.585)]
    def ring(h):
        return [(u,v,z+h) for u,v in outline]
    # Top rim, toe space, shadow reveal, oak veneer and recessed fascia.
    n=len(outline)
    top=ring(1.118)
    faces=[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
    kit.cur.add(ring(1.053)+top,faces+[tuple(reversed(range(n))),tuple(range(n,2*n))],
                'EDE8DE',9)
    box((x,y,z+.070),(2.594,.968,.14),rubber)
    box((x,y,z+.145),(2.72,1.073,.052),alu)
    box((x,y,z+.592),(2.65,1.030,.844),'wall:B38157')
    box((x,y,z+1.026),(2.758,1.086,.055),rubber)
    box((x,y-.531,z+.916),(2.658,.064,.088),alu)
    box((x,y-.566,z+.886),(2.602,.012,.029),'light:FFF0CA')
    box((x,y-.535,z+.54),(1.493,.058,.399),trim_steel)
    box((x,y-.567,z+.54),(1.443,.018,.366),black)
    sign((x,y-.579,z+.54),1.40,.34,(0,-1),'air_boarding')
    for s in (-1,1):
        sx=x+s*.74
        box((x+s*1.319,y-.502,z+.567),(.042,.072,.787),trim_steel)
        box((sx,y,z+1.132),(.248,.177,.032),rubber)
        box((sx,y,z+1.226),(.077,.067,.192),alu)
        box((sx,y,z+1.49),(.553,.082,.342),'15212B')
        box((sx,y-.042,z+1.49),(.516,.003,.298),'212425')
        # Satin scanner body with a dark kick plate, status light and inset glass.
        px=x+s*1.96
        box((px,y,z+.087),(.247,1.046,.174),rubber)
        box((px,y,z+.558),(.277,1.135,.835),alu)
        box((px,y,z+1.019),(.303,1.140,.088),rubber)
        box((px,y-.396,z+1.066),(.203,.235,.012),'3A4C59')
        box((px,y-.572,z+1.012),(.189,.012,.031),'4F5351')
        box((px,y-.397,z+1.074),(.154,.146,.007),'142C40')
    # A deep, slightly blue glass pocket behind each leaf retains a readable
    # sill and jambs against the apron. This is the end of the walkable path.
    box((x,pocket+2.933,z+1.503),(4.228,.034,3.006),'324657')
    box((x,pocket+2.813,z+3.010),(4.220,.271,.247),alu)
    box((x,pocket+2.703,z+2.898),(4.145,.047,.056),rubber)
    box((x,pocket+2.68,z+2.897),(4.083,.021,.032),'light:FFF0DC')
    box((x,pocket+2.781,z+.026),(4.216,.333,.052),alu)
    for s in (-1,1):
        box((x+s*2.036,pocket+2.806,z+1.447),(.153,.279,2.894),alu)
        dx=x+s*.987
        box((dx,pocket+2.885,z+1.46),(1.893,.057,2.746),'5A737E')
        # Recessed interlocks and an etched safety band on each leaf.
        box((dx,pocket+2.837,z+.503),(1.89,.036,.609),'65828B')
        box((dx,pocket+2.812,z+.831),(1.89,.032,.045),alu)
        box((dx,pocket+2.819,z+2.739),(1.885,.052,.162),'344454')
        quad((dx-.941,pocket+2.782,z+.182),(dx+.941,pocket+2.782,z+.182),
             (dx+.941,pocket+2.782,z+2.833),(dx-.941,pocket+2.782,z+2.833),GLASS)
        box((dx,pocket+2.769,z+1.36),(1.894,.034,.079),'D0DFD9')
        box((dx,pocket+2.762,z+.128),(1.913,.119,.162),alu)
        box((x+s*.038,pocket+2.765,z+1.441),(.069,.099,2.869),trim_steel)
        box((x+s*1.92,pocket+2.776,z+1.441),(.064,.099,2.869),trim_steel)


def gate_beacon(x,y,z,detailed=False):
    """The pole at gate 20 in pop0_00 and pop0_01 carries two tiers of
    white cylindrical luminaires, one amber wing and a thin circular shelf.
    Heights and pitches are fitted to the earlier 4.82 m envelope.
    """
    paint='metal:D6D7D0'
    pearl='EAE9DF'
    charcoal='384049'
    disc(x,y,z,.095,4.82,STEEL,22 if detailed else 12)
    disc(x,y,z,.123,.024,SILVER,16 if detailed else 8)
    box((x,y,z+.006),(.39,.39,.011),'metal:9F9C8A')
    # Recessed outlet pucks and a two-step undershelf collar.
    if detailed:
        disc(x,y,z+.907,.124,.102,paint,16)
    disc(x,y,z+.966,.298,.041,paint,16 if detailed else 10)
    disc(x,y,z+.993,.550,.053,pearl,36 if detailed else 20)
    if detailed:
        disc(x,y,z+1.045,.132,.012,paint,16)
        for s in (-1,1):
            disc(x+.30*s,y,z+1.044,.053,.006,'metal:7E8385',12)
            box((x+.30*s,y,z+1.051),(.078,.031,.006),charcoal)
            for i in (-1,1):
                box((x+.30*s+.019*i,y,z+1.054),(.022,.010,.003),'A5ABA6')
                disc(x+.152*s,y+.151*i,z+.011,.013,.005,'metal:7A8489',6)
        disc(x,y,z+2.042,.102,.041,charcoal,16)
        box((x,y-.104,z+2.042),(.057,.029,.055),charcoal)
    # pop0_00 looking along +X: the number projects into the aisle, the
    # amber reading lamp over the window seating. Keep the mounting tongue
    # narrower than the face and show its clearance from the pole.
    box((x,y-.115,z+2.913),(.114,.086,.746),'metal:342F31')
    box((x,y-.156,z+2.913),(.135,.018,.772),'metal:514A47')
    for t in (-1,1):
        box((x,y-.136,z+2.913+t*.295),(.125,.05,.044),'metal:3C3A39')
        if detailed:
            tube((x-.065,y-.137,z+2.913+t*.295),(x+.065,y-.137,z+2.913+t*.295),.009,SILVER,8)
    box((x,y+.255,z+3.636),(.193,.432,.115),STEEL)
    box((x,y+.565,z+3.619),(.388,.436,.117),'DE9F1F')
    box((x,y+.592,z+3.554),(.343,.331,.028),charcoal)
    box((x,y+.592,z+3.539),(.310,.297,.019),'light:FFF1CB')
    box((x,y-.378,z+3.643),(.119,.680,.156),paint)

    def head(theta,h,tilt):
        # A hollow chamfered rim leaves a dark louvre around the recessed lamp.
        c,s=cos(theta),sin(theta)
        axis=(c*sin(tilt),s*sin(tilt),-cos(tilt))
        tangent=(-s,c,0)
        bitangent=kit.cross(axis,tangent)
        p=(x+.263*c,y+.263*s,z+h-.015)
        hub=add(p,mul(axis,.089))
        rig=(hub[0],hub[1],z+h+.016) if detailed else p
        beam((x+.067*c,y+.067*s,z+h),rig,.042,.041,SILVER)
        steps=14 if detailed else 8
        circles=[]
        for i in range(steps):
            a=i*2*pi/steps
            circles.append(add(mul(tangent,cos(a)),mul(bitangent,sin(a))))
        def ring(r,length):
            q=add(p,mul(axis,length))
            return [add(q,mul(radial,r)) for radial in circles]
        strip=[(i,(i+1)%steps,(i+1)%steps+steps,i+steps) for i in range(steps)]
        back=ring(.099,.008)
        lip=ring(.119,.245)
        bore=ring(.093,.245)
        lens=ring(.075,.214)
        if detailed:
            # A satin yoke pin visible on the cheeks of the tilted luminaire.
            pin=mul(tangent,.133)
            tube(sub(hub,pin),add(hub,pin),.022,SILVER,8)
            arm=mul(tangent,.120)
            for k in (-1,1):
                end=mul(arm,k)
                beam(add(rig,end),add(hub,end),.019,.024,paint)
            beam(sub(rig,arm),add(rig,arm),.019,.024,paint)
        kit.cur.add(back+lip,strip+[tuple(reversed(range(steps)))],pearl,steps)
        kit.cur.add(lip+bore,strip,paint)
        kit.cur.add(bore+lens,strip,charcoal,steps)
        kit.cur.add(lens,[tuple(range(steps))],'light:FFF1D1')
    for j in range(3):
        head(2*pi*j/3-.73,4.383,.95)
        head(2*pi*j/3+.36,4.73,.46)


def truss_frame(x,y,z):
    # Floor hinges and crossed truss chords. Anchors are below every high window.
    for dx in (0,7.2):
        box((x+dx,111.34,z+.16),(.63,1.01,.32),STEEL)
        tube((x+dx-.28,111.28,z+.42),(x+dx+.28,111.28,z+.42),.32,SILVER,10)
        tube((x+dx-.34,111.28,z+.42),(x+dx+.34,111.28,z+.42),.15,STEEL,10)
        box((x+dx,110.76,z+.063),(.96,.066,.12),'677B86')


def wing_height(x):
    t=max(0,(abs(x)-201.6)/(END-201.6))
    return 10.46 - 3.17*(t*.43+t*t*.57)



def gallery(x,x2,side):
    # The train passes parallel to the service roof. These are the repeating
    # glazed seams, shadow lines, louvres and hinged supports seen from the car.
    m=(x+x2)/2
    length=abs(x2-x)
    z=F+6.16
    h1=F+wing_height(x)*.966
    h2=F+wing_height(x2)*.966
    if abs(x)>143:
        if abs(x-201.6*side)<.02:
            # Terminate the main hall gable into the first independent rib.
            box((x,90.975,U+1.55),(.42,6.79,4.41),'wall:607788')
            box((x,93.76,U+3.91),(.57,12.46,.53),'metal:AFBBC3')
            for i in range(3):
                box((x,88.26+i*2.1,U+1.31),(.56,.11,4.18),STEEL)
        if not any(st-18<abs(x)+length and st+18>abs(x) for st in STOPS):
            box((m,91.48,z+.039),(length,6.41,.077),'roof:697A82')
            box((m,88.29,z+.03),(length-.012,.21,.54),SILVER)
            box((m,88.39,z+.36),(length-.016,.08,.174),'186780')
            box((m,88.39,z+.709),(length-.020,.052,.59),GLASS)
            box((m,88.39,z+1.026),(length-.012,.084,.079),SILVER)
            box((m,91.58,z+.126),(length-.016,.27,.122),'455661')
            for t in (-1,1):
                sx=m+t*length*.25
                box((sx,88.39,z+.625),(.123,.125,.895),STEEL)
                box((sx,92.26,z+.17),(.147,4.95,.208),'4C626F')
                box((sx,89.18,z+.46),(.234,.463,.661),SILVER)
            # Radial ribs follow the taper rather than intersecting the glass.
            edge=max(U+3.12,h1-.058)
            next_edge=max(U+3.12,h2-.058)
            quad((x,92.55,edge),(x2,92.55,next_edge),
                 (x2,98.31,next_edge),(x,98.31,edge),GLASS)
            quad((x,98.31,edge),(x2,98.31,next_edge),(x2,100,h2),(x,100,h1),GLASS)
            beam((x,92.55,edge),(x2,92.55,next_edge),.18,.225,SILVER)
            beam((x,92.55,edge),(x,98.31,edge),.26,.19,STEEL)
            beam((x,98.31,edge),(x,100,h1),.26,.19,STEEL)
            box((x,92.55,(z+edge)/2),(.243,.253,edge-z),'metal:507084')
            beam((x,92.55,edge-1.51),(x+side*2.8,92.55,edge-.075),.13,.13,STEEL)
            # The inbound passage turns just before the first post beyond
            # Stop 2. Raise its inward knee above the passengers' heads.
            seat=.44 if abs(abs(x)-STOPS[1]-2*B)<.001 else 1.51
            beam((x,92.55,edge-seat),(x-side*2.8,92.55,edge-.075),.13,.13,STEEL)
            beam((x,92.55,edge-.44),(x2,92.55,next_edge-.44),.178,.131,'507585')
            beam((x+.35*side,92.55,edge-.257),(x2-.35*side,92.55,next_edge-.257),.063,.069,CLOUD)
            if round(abs(x)/B)%3==0:
                box((m,90.18,z+.421),(2.84,1.38,.698),'B6C3C8')
                for i in range(4):
                    box((m,89.47,z+.237+.115*i),(2.51,.061,.059),'314D56')


def shell():
    """Segment the changing wing profile, sharing longitudinal fittings only."""
    from terminal import ARRIVAL_WINDOW
    import wingin_stairs, busgate
    # Along the floor, then up the swept glazing to the crown and mezzanine.
    profile=[(111.45,0),(112.52,.22),(113.22,.41),(113.54,.57),
             (113.41,.70),(112.52,.807),(111.15,.89),(109.06,.95),
             (106.36,.994),(103.45,1),(100,.966)]
    def pt(x,i,inset=0):
        y,t=profile[i]
        return x,y-inset*(1-t),F+t*(wing_height(x)-inset)
    for side in (-1,1):
        # A 0.8 m buffer closes the end walls at the published overall length.
        for k in range(0,58,4):
            batch('air_shell_%d_%d'%(side,k),510)
            a=side*k*B
            b=side*min(58,k+4)*B
            if k==56: b=side*END
            # Floor and fascias: avoid a coplanar overlay at the land-side seam.
            busgate.deck(a,b)
            busgate.fascia(a,b)
            box(((a+b)*.5,110.43,F+.025),(abs(b-a),.136,.05),SILVER)
            if k>=12:
                for j in range(k,min(58,k+4)):
                    p=(j+.5)*B*side
                    if any(abs(v-p)<.001 for v in REAR):
                        # Two windows either side of the recessed rear bridge.
                        # Full-height returns also conceal the service piers.
                        for u in (-1,1):
                            for dx,w in ((6.9,.6),(2.19,.08)):
                                box((p+u*dx,80.31,F+2.89),(w,.62,5.78),'wall:9CABB7')
                            box((p+u*4.415,80.31,F+.11),(4.37,.62,.22),'wall:9CABB7')
                            box((p+u*4.415,80.31,F+4.775),(4.37,.62,2.01),'wall:9CABB7')
                            for dx in (2.18,6.65):
                                if not wingin_stairs.cut(p,u):
                                    box((p+u*dx,84.33,F+1.885),(.086,7.42,3.77),SILVER)
                        box((p,80.31,F+4.455),(4.30,.62,2.65),'wall:9CABB7')
                    else:
                        box((p,80.31,F+2.89),(B,.62,5.78),'wall:9CABB7')
            for j in range(k,min(58,k+4)):
                x=j*B*side
                x2=(j+1)*B*side if j<57 else side*END
                for i in range(len(profile)-1):
                    quad(pt(x,i),pt(x2,i),pt(x2,i+1),pt(x,i+1),
                         SKY if i<4 or (i<7 and (abs(x)<ARRIVAL_WINDOW or
                             (-11<=min(x,x2)/B< -6 or 8<=min(x,x2)/B<13))) else
                         ('roof:B5B9B5' if i%2 else 'roof:ACB2AF'))
                    beam(pt(x,i,.045),pt(x2,i,.045),.079,.104,STEEL if i<5 else SILVER)
                # Twin offset Warren ribs, closely matching the visible crossings.
                for sx in (x,(x+x2)*.5):
                    tx=sx+(x2-x)/2
                    for i in range(10):
                        beam(pt(sx,i,.166),pt(sx,i+1,.166),.213,.206,STEEL)
                    for i in range(0,10,2):
                        beam(pt(sx,i,.255),pt(tx,i+2,.255),.118,.114,STEEL)
                        beam(pt(tx,i,.244),pt(sx,i+2,.244),.111,.107,STEEL)
                # Curved structure ties down to the upper parapet.
                zz=pt(x,10)[2]
                if abs(x)<144:
                    cap=U if abs(x)<ARRIVAL_WINDOW else zz+.005
                    kit.continuous_x(((x+x2)/2,99.85,(cap+F+4.655)/2),
                        (abs(x2-x),.3,cap-F-4.655),'wall:E7D0AD')
                else:
                    quad((x,100,F+4.7),(x2,100,F+4.7),pt(x2,10),pt(x,10),GLASS)
                    beam((x,100,F),pt(x,10),.30,.29,STEEL)
                    block(x-.15,99.84,x+.15,100.16,F)
                    beam((x,100,F+5.12),(x2,100,F+5.12),.32,.37,STEEL)
                    box(((x+x2)/2,98.81,F+4.98),(abs(x2-x),2.41,.29),'A6B5BE')
                if abs(x)>=B*10:
                    gallery(x,x2,side)
                    # Split the soffit so the AGT deck never crosses the stair.
                    mx=(x+x2)/2
                    length=abs(x2-x)
                    box((mx,94.08,F+5.98),(length,1.34,.35),'wall:B1B9BB')
                    box((mx,97.37,F+5.56),(length,5.24,.19),'wall:B1B9BB')
                    if not any(v-16<abs(x)+B and v-4>abs(x) for v in STOPS):
                        box((mx,90.705,F+5.98),(length,5.41,.35),'wall:B1B9BB')
                    else:
                        box((mx,88.5925,F+5.98),(length,1.185,.35),'wall:B1B9BB')
                        box((mx,92.7375,F+5.98),(length,1.345,.35),'wall:B1B9BB')
        batch('air_end_%d'%side,290)
        x=side*END
        for i in range(10):
            tri((x,100,F),pt(x,i),pt(x,i+1),GLASS)
            beam((x,100,F),pt(x,i+1),.11,.13,STEEL)
        # A side light on the return of each end stand gives a clear
        # oblique view past the high fixed bridge to the flight deck.
        box((x,86.18,F+2.99),(.33,12.36,5.98),'wall:B8C3C4')
        box((x,96.205,F+4.823),(.33,7.69,2.314),'wall:B8C3C4')
        box((x,96.205,F+.248),(.33,7.69,.496),'wall:B8C3C4')
        box((x,99.31,F+2.081),(.33,1.48,3.17),'wall:B8C3C4')
        for yy in (92.40,98.53):
            box((x,yy,F+2.081),(.19,.08,3.17),STEEL)
        for h in (.542,3.62):
            box((x,95.465,F+h),(.19,6.05,.092),SILVER)
        quad((x,92.44,F+.588),(x,98.49,F+.588),
             (x,98.49,F+3.574),(x,92.44,F+3.574),SKY)
        tube((x-side*.07,92.425,F+.91),(x-side*.07,98.50,F+.91),.026,STEEL)
    place('truss',[(j*B,0,F) for j in range(-58,58)],truss_frame,71)
    busgate.promenade()
    # Preserve service separation except at the six inbound bridge portals.
    for side in (-1,1):
        wingin_stairs.service_strip(side,END)


def rear_lining(x,y,z):
    """Glazed rear bays face the apron through the old service strip."""
    box((x,88.29,z+4.91),(B,.52,1.98),'wall:C0C0BC')
    box((x,88.62,z+4.21),(B-.012,.39,.29),SILVER)
    box((x,88.29,z+3.53),(4.3,.52,.78),'wall:B8B9B9')
    for s in (-1,1):
        u=x+s*4.415
        for dx,w in ((6.9,.599),(2.19,.08)):
            box((x+s*dx,88.29,z+1.96),(w,.52,3.92),STEEL)
        for h,d,m in ((.28,.56,'wall:AEAEAA'),(.60,.08,SILVER),(3.845,.15,SILVER)):
            box((u,88.29,z+h),(4.37,.52,d),m)
        quad((u+2.185,88.27,z+.64),(u-2.185,88.27,z+.64),
             (u-2.185,88.27,z+3.77),(u+2.185,88.27,z+3.77),SKY)
        box((u,88.52,z+2.205),(.083,.082,3.13),SILVER)
        tube((u-2.185,88.563,z+.989),(u+2.185,88.563,z+.989),.029,STEEL)
        for dx in (-1.78,1.78):
            box((u+dx,88.419,z+.985),(.074,.292,.046),STEEL)
    strip_lights(x,z)


def strip_lights(x,z,stair=False):
    for dy in ((94.06,) if stair else (90.12,94.06)):
        box((x,dy,z+5.70),(13.52,.115,.16),'505F68')
        box((x,dy,z+5.60),(9,.089,.05),CLOUD)


def wing_lining(x,y,z,stair=False):
    """Continuous composite-panel lining under the elevated shuttle."""
    box((x,88.29,z+2.95),(B-.001,.52,5.90),'wall:C0C0BC')
    box((x,88.62,z+4.21),(B-.012,.39,.29),SILVER)
    box((x,88.575,z+.105),(B-.002,.05,.21),'metal:878C8B')
    box((x,88.558,z+.225),(B-.002,.016,.022),'465356')
    # Recessed joints are one-sided strips. Keep the same module either
    # side of a lining break instead of placing twin posts at every joint.
    def reveal(a,b,h1,h2):
        quad((x+b,88.553,z+h1),(x+a,88.553,z+h1),
             (x+a,88.553,z+h2),(x+b,88.553,z+h2),'686D6E')
    reveal(-7.2,7.2,2.771,2.789)
    for i in range(-5,6):
        reveal(i*1.2-.009,i*1.2+.009,.232,4.065)
    box((x-B*.5+.058,88.58,z+2.92),(.10,.112,5.84),STEEL)
    strip_lights(x,z,stair)


def wing_fittings():
    # A small number of interpreted service doors and low return grilles.
    # Immutable shells are instanced, while frequency and location depend
    # on the concourse segment. All fittings stay within the wall envelope.
    def service(x,y,z,pair):
        width=2.36 if pair else 1.16
        box((x,y+.005,z+1.27),(width,.045,2.54),'metal:5F6563')
        box((x,y+.028,z+1.236),(width-.07,.02,2.472),'252729')
        for s in ((-1,1) if pair else (1,)):
            w=1.119 if pair else 1.068
            u=x+s*.567 if pair else x
            box((u,y+.044,z+1.23),(w,.021,2.43),'wall:9DA4A3')
            box((u,y+.058,z+.15),(w-.009,.008,.24),'metal:858884')
            handle=u-s*(w*.5-.113)
            box((handle,y+.062,z+1.04),(.075,.015,.203),STEEL)
            box((handle+s*.055,y+.095,z+1.055),(.15,.053,.022),'metal:4E5354')
            for h in (.26,1.208,2.23):
                v=u+s*w*.5
                tube((v,y+.063,z+h),(v,y+.063,z+h+.092),.013,SILVER,6)
            if not pair:
                box((u,y+.061,z+1.747),(.23,.02,.66),STEEL)
                box((u,y+.075,z+1.747),(.186,.012,.615),'344546')
            else:
                box((u,y+.061,z+1.08),(.39,.012,.018),'D0C5B7')
        block(x-width*.5,88.595,x+width*.5,88.68,z)
    def grille(x,y,z):
        box((x,y+.013,z+.723),(3.53,.049,.916),'metal:676B6A')
        for t in range(10):
            box((x,y+.047,z+.347+.084*t),(3.443,.026,.041),'metal:A4A6A3')
        for s in (-1,1):
            box((x+s*.584,y+.052,z+.718),(.021,.028,.874),STEEL)
    markers=(194.4,396.,597.6)
    panels={}
    for name,centres,draw,far in (
        ('plant',(-782,-624,-534,-368,-256,-194,210,302,478,526,687,790),
            lambda x,y,z:service(x,y,z,True),87),
        ('staff',(-706,-576,-454,-320,-216,268,388,598,648,810),
            lambda x,y,z:service(x,y,z,False),64),
        ('vent',(-809,-748,-610,-480,-446,-358,-288,-173,189,252,336,359,455,564,661,737,775),
            grille,38)):
        # A prototype's draw callback runs only once. Register the remaining
        # door collision rectangles explicitly for translated instances.
        pair=name=='plant'
        sites=[(round(p/1.2-(name=='staff')*.5)*1.2+(name=='staff')*.6,88.55,F) for p in centres
               if all(abs(p-u)>9.38 for u in REAR)]
        # At signed bays the service hatch fits below the sign. Avoid
        # running the sign through a full-height door, latch or hinge.
        r=1.18 if pair else .58
        if name!='vent':
            for x,_,_ in sites:
                for dist in markers:
                    if abs(abs(x)-dist)<2.385+r:
                        panels[(-1 if x<0 else 1,dist)]=(x,r)
        below={x for x,radius in panels.values()}
        standing=[p for p in sites if p[0] not in below]
        assert standing[0]==sites[0]
        place('liner_'+name,standing,draw,far)
        if name!='vent':
            for x,_,z in sites[1:]:
                block(x-r,88.595,x+r,88.68,z)
    for side,tag in ((-1,'n'),(1,'s')):
        # Ranges decrease toward the end of each wing. Farther arrows
        # refer only to gates still ahead at the plaque's actual x.
        for i,dist in enumerate(markers):
            batch('air_way_'+tag+str(i),103)
            x=side*dist
            if (side,dist) in panels:
                u,r=panels[side,dist]
                box((u,88.577,F+.762),(2*r,.053,1.49),'metal:5F6563')
                for hand in (-1,1):
                    v=u+hand*r*.5
                    box((v,88.608,F+.757),(r-.027,.018,1.432),'wall:9DA4A3')
                    box((v,88.620,F+.147),(r-.036,.007,.189),'metal:858884')
                    box((u+hand*.091,88.636,F+1.222),(.086,.045,.037),STEEL)
            kit.lightbox((x,88.59,F+2.165),4.76,1.048,(0,1),'air_wing_'+tag+str(3-i),depth=.055)
            for u in (x-2.12,x+2.12):
                box((u,88.557,F+2.165),(.104,.028,.898),SILVER)
            # The rib and the sill share the wall grid, not the sign's UVs.
            box((x,88.592,F+1.597),(4.77,.077,.032),STEEL)


def display_frame(x,y,z):
    """VESA rails, separate cable channel and a recessed protective lens."""
    anodized='metal:484749'
    shell='metal:292A2C'
    for s in (-1,1):
        u=x+1.16*s
        tube((u,y+.109,z+1.026),(u,y+.109,z+3.016),.031,SILVER,10)
        disc(u,y+.109,z+1.053,.068,.022,anodized,12)
        for dz in (2.56,2.967):
            disc(u,y+.109,z+dz-.044,.043,.088,anodized,10)
    for dz in (2.56,2.967):
        box((x,y+.109,z+dz),(2.375,.055,.056),anodized)
        for s in (-1,1):
            box((x+s*.482,y+.077,z+dz),(.047,.055,.095),shell)
    box((x,y+.118,z+1.685),(.046,.027,1.306),anodized)
    box((x,y+.016,z+2.812),(2.116,.103,1.037),shell)
    # The glowing surface belongs to the numbered desk, not the reusable casing.
    for side in (-1,1):
        box((x+side*1.052,y-.052,z+2.812),(.021,.045,1.003),anodized)
        box((x,y-.052,z+2.812+.512*side),(2.124,.045,.021),anodized)
        box((x,y-.072,z+2.812+.507*side),(2.107,.006,.007),'metal:696762')
    box((x+.957,y-.076,z+2.297),(.020,.003,.005),'light:8BCDB2')


def gate_pose(gate,dx,dy,target,height):
    """Look at a world point; downstream cameras use clockwise radians."""
    x,y=gate.point(dx,dy)
    a,b=target[0]-x,target[1]-y
    return [x,y,F,atan2(a,b),atan2(height-1.65,hypot(a,b))]


def gate_views(gate):
    # Both sides of the gate-number fin have independently readable lettering.
    # View from the inset aisle, never from the other side's seats or a bridge.
    lamp=gate.point(3.51,-5.955)
    c,s=cos(gate.heading),sin(gate.heading)
    dx=(gate.stand_x-gate.x)*c+(gate.stand_y-gate.y)*s
    side=1 if dx>0 else -1
    # Keep the flight deck between glazing bars, then centre it in the
    # lens using the actual windshield samples for the parked family.
    n=gate.number
    # The south tip branches at two angles. Gate 35 uses the end light;
    # gate 36 is best seen from the next glazed bay along the gallery.
    lens={1:(-3.096,1.108),3:(-2.74,1.542),4:(-2.832,1.408),5:(-5.444,1.278),
          8:(-6.50,1.09),18:(-19.254,-.13),24:(-19.497,.21),32:(-13.644,.89),
          33:(-22.635,1.4),35:(-21.04,-6.44),36:(-39.616,1.046)}
    if n in lens:
        offset=lens[n]
    elif n==34:
        offset=(-4.28,1.09)
    elif n==7:
        offset=(2.92,1.45)
    elif gate.heading==pi:
        offset=(side*4.28,1.15)
    elif n in (11,20,21,23,25):
        offset=(-16.566,1.432)
    elif n==13:
        offset=(-8.909,1.432)
    else:
        offset=(side*4.28,-.64)
    if n in (1,32):aft,h=3.,6.258
    elif n in (3,4,33,35,36):aft,h=2.22,3.988
    elif n in (18,24):aft,h=3.278,6.944
    elif n==13:aft,h=2.882,6.296
    elif n==20:aft,h=2.322,4.586
    else:aft,h=2.534,4.463
    return dict(gate=gate.number,section=gate.section,center=[gate.x,gate.y,F],
                walk=gate.view(0,-4.73,0,.193),
                sign=gate_pose(gate,-.50,-6.24,lamp,2.913),
                signBack=gate_pose(gate,7.49,-6.24,lamp,2.913),
                window=gate_pose(gate,*offset,gate.aircraft(0,aft),G+h-F))


def oriented(name,gates,draw,far,dx=0,dy=0):
    """One rigid template per cardinal direction. UVs turn with the desk."""
    for tag,angle in (('',0.),('_rear',pi),('_north',pi/2),('_south',-pi/2)):
        line=[g for g in gates if g.heading==angle]
        if not line: continue
        g=line[0]
        key='air_'+name+tag
        batch(key,far)
        draw(dx,dy,F)
        g.place(kit.cur)
        for other in line[1:]:
            duplicate(key,(other.x-g.x,other.y-g.y,0),far)


def envelope(g,x1,y1,x2,y2):
    p,q=g.point(x1,y1),g.point(x2,y2)
    block(min(p[0],q[0]),min(p[1],q[1]),max(p[0],q[0]),max(p[1],q[1]),F)


def gates():
    # The same station-side bay cannot contain a window and an opaque liner.
    liner,landing,rear=[],[],[]
    for side in (-1,1):
        for i in range(10,58):
            a=i*B
            x=side*(a+B*.5)
            if any(abs(x-u)<.01 for u in REAR):
                rear.append((x,0,F))
            elif any(stop-16<a+B and stop-4>a for stop in STOPS):
                landing.append((x,0,F))
            else:
                liner.append((x,0,F))
    place('liner',liner,wing_lining,125)
    place('liner_stair',landing,lambda x,y,z:wing_lining(x,y,z,True),125)
    place('liner_rear',rear,rear_lining,125)
    wing_fittings()
    desks=list(GATES.values())
    heads=(3,20,36)
    oriented('boarding',desks,gate_core,188)
    oriented('beacon',[g for g in desks if g.number not in heads],gate_beacon,97,3.51,-5.27)
    oriented('beacon_close',[GATES[i] for i in heads],
             lambda x,y,z:gate_beacon(x,y,z,True),97,3.51,-5.27)
    log=json.loads((Path(__file__).resolve().parents[2]/'Assets/Source/Flights.json').read_text())
    dated={r['gate']:r['flight'] for r in log['departures'] if r['gate'] is not None}
    active={r['gate'] for r in log['departures'] if r['status'] in ('gate','final','delayed') and r['gate'] is not None}
    kit.world['flights']={k:v for k,v in log.items() if k!='sources'}
    kit.world['gateLayout']=[gate_views(g) for g in desks]
    kit.world['gateViews']=[[v['gate'],*v['walk']] for v in kit.world['gateLayout']]
    oriented('gate_display',desks,display_frame,143,0,.24)
    focus=(3,4,19,20,21,35,36)
    oriented('boarding_detail',[GATES[i] for i in focus],
             lambda x,y,z:gate_core(x,y,z,True),23)
    # Group by actual location. Consecutive gate numbers can now wrap a pier
    # or span both sides. Keep each culling region under four gate bays wide.
    ordered=sorted(desks,key=lambda d:d.x)
    for start in range(0,len(ordered),4):
        batch('air_numbers_'+str(start),235)
        for g in ordered[start:start+4]:
            num=g.number
            key='gate'+str(num)
            c,s=round(cos(g.heading)),round(sin(g.heading))
            def pt(x,y,h):return (*g.point(x,y),F+h)
            board(pt(3.51,-5.955,2.913),1.04,.835,(c,s),key,key,.147)
            sign(pt(0,.174,2.812),2.08,1.003,(s,-c),'flight_'+dated.get(num,'idle'))
            if num in active:
                for side,graphic in ((-1,'seat_pass'),(1,'seat_group')):
                    sign(pt(side*.74,-.047,1.49),.516,.298,(s,-c),graphic)
                    box(pt(side*1.96,-.58,1.012),(.172,.006,.022),'light:73CFA5',g.heading)
            envelope(g,-2.16,-.62,2.16,3.17)
            envelope(g,2.95,-5.83,4.07,-4.70)
    # In each short bay the last row ends before the neighbouring half-bay.
    # The end gate gets its own fan-shaped waiting area shared by both sides.
    seats,close=[],[]
    for g in desks:
        if g.heading not in (0,pi):continue
        num=g.number
        for dx in (-15.7,-11.39,-7.08,7.08,11.39,15.7):
            # Shared landings for the G19 arrivals and North Lounge stairs.
            # Do not instantiate benches, lights or collision under the flights.
            if num in (18,19) and dx>0:continue
            x=g.x+dx
            if abs(x)>822.8 or any(h.heading==g.heading and h!=g and
                                   abs(h.x-x)<abs(dx)+.01 for h in desks):
                continue
            for row in (0,1):
                y=g.point(0,-3.54+row*3.4)[1]
                # Only this back row occupies the South Final Station
                # lift shaft. Keep the paired window-side seating at G36.
                if num==36 and dx==-7.08 and row==1:continue
                if y<96 and any(v-19<abs(x)<v-.9 for v in STOPS):
                    continue
                focus_row=((num in heads and not row) or (num in (4,35) and dx==-7.08)
                           or (num==20 and abs(dx)==7.08))
                (close if focus_row else seats).append((x,y,F))
                block(x-1.68,y-.817,x+1.68,y+.817,F)
    place('seats',seats,seat_row,87)
    place('seats_curved',close,lambda x,y,z:seat_row(x,y,z,True),87)
    spot('gate20','20 号登机口',*GATES[20].point(-2.4,-7.9),F,33,8)
    spot('north','北翼候机厅',-718,101.85,F,-76,7)
    spot('south','南翼候机厅',702,101.85,F,75,7)


def people_mover(x,y,z,side):
    """Double conveyor with low balustrades and level, reversible walk lanes."""
    length=77
    box((x,y,z+.014),(length,3.53,.026),'525D61')
    for k in (-1,1):
        sy=y+.877*k
        box((x,sy,z+.032),(length-.016,1.48,.014),'788388')
        for j in (-1,1):
            box((x,sy+j*.698,z+.041),(length-.032,.039,.013),'E6B329')
        # The inner track always carries people toward the wings.
        vel=.7*side*k
        ramp(x-length*.5,sy,z,x+length*.5,sy,z,1.5,vel)
        for u in (-1,1):
            # Two arms, one mitred tip, no overlapping endcaps or paint.
            cx=x+(length/2-1.1)*u
            for i in (-1,1):
                pts=[(cx+side*k*p,sy+i*q,z+.0615)
                     for p,q in ((-.232,.224),(.130,0.),(.290,0.),(-.188,.296))]
                quad(*(pts if i*side*k>0 else pts[::-1]),'F7DD82')
    for dy in (-1.748,0,1.748):
        box((x,y+dy,z+.537),(length-.06,.062,.724),GLASS)
        box((x,y+dy,z+.109),(length-.024,.18,.17),SILVER)
        box((x,y+dy,z+.919),(length,.116,.075),DARK)
        box((x,y+dy,z+.838),(length,.072,.013),CLOUD)
        block(x-length*.5,y+dy-.081,x+length*.5,y+dy+.081,z)
        for j in range(-6,7):
            box((x+j*6.23,y+dy,z+.486),(.046,.089,.78),STEEL)


def stair_geom(x,y,z,s):
    # A broad stairway, reserved for two-way passage even at low walking speed.
    top=x+12*s
    rise=U-F
    n=40
    beam((x,y,z-.24),(top,y,U-.24),3.1,.35,SILVER)
    # Close the low pocket under the 2F soffit. A shoulder at the first
    # legal flat-floor centre otherwise reaches under the sloping plate.
    # Keep the edge below the stringer and the full flight width intact.
    a,b=sorted((x+s*4.035,x+s*4.205))
    box(((a+b)/2,y,z+1.),(b-a,2.566,2.),SILVER)
    block(a,y-1.283,b,y+1.283,z)
    for i in range(n):
        a=x+(i+.5)*12*s/n
        b=z+(i+1)*rise/n
        box((a,y,b-.113),(12/n,2.65,.226),'53646F')
        box((a-.138*s,y,b+.004),(.021,2.65,.008),'EABD47')
    for t in (-1,1):
        sy=y+t*1.416
        beam((x,sy,z+.55),(top,sy,U+.55),.087,1.09,GLASS)
        beam((x,sy,z+.095),(top,sy,U+.095),.269,.34,SILVER)
        beam((x,sy,z+1.106),(top,sy,U+1.106),.164,.119,DARK)
        beam((x,sy,z+1.015),(top,sy,U+1.015),.101,.035,CLOUD)
        for i in range(5):
            tube((x+i*3*s,sy,z+i*rise*.25+.06),
                 (x+i*3*s,sy,z+i*rise*.25+1.04),.037,SILVER)
        a,b=sorted((x-s*.36,top))
        block(a,sy-.133,b,sy+.133,z)
    board((x-s*.18,y,z+3.32),3.69,.75,(-s,0),'rail')
    for t in (-1,1):
        box((x-s*.18,y+1.67*t,z+1.54),(.065,.069,3.08),STEEL)
        block(x-s*.18-.035,y+1.67*t-.036,x-s*.18+.035,y+1.67*t+.036,z)
    ramp(x,y,z,top,y,U,2.61,.45)


# KAN__173 fixes the platform/track relationship. The frame extrusions and
# interior fittings are inferred within the established 9.25 m body envelope.
SEAL = '243038'
ALLOY = 'metal:9EA9AC'
GRIP = '226361'
LINER = 'D9DEDA'


def floor_mark(x,y,z,w,d,mat):
    """Printed lines and resilient floor seams sit flush on the carrier."""
    quad((x-w/2,y-d/2,z),(x+w/2,y-d/2,z),(x+w/2,y+d/2,z),(x-w/2,y+d/2,z),mat)


def window_bay(x,y,h,w,tall,material,depth=0):
    """One two-sided sheet per opening. Only the surrounding reveals have depth."""
    a,b=w*.5,tall*.5
    z=U+h
    quad((x-a,y,z-b),(x+a,y,z-b),(x+a,y,z+b),(x-a,y,z+b),material)
    if not depth:
        return
    # Nested profiles run from one brushed shoulder through a dark EPDM seat
    # and out to the opposite shoulder. Keep the view through the middle clear.
    def ring(inset,radius,d):
        points=[]
        for k,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for j in range(4):
                angle=(k+j/3)*pi/2
                points.append((x+u*(a-inset-radius)+radius*cos(angle),y+d,
                               z+v*(b-inset-radius)+radius*sin(angle)))
        return points
    q=ring(0,.009,-depth)
    for inset,r,d,mat in ((.014,.047,-depth+.004,ALLOY),
                          (.026,.06,-.012,SEAL),
                          (.026,.06,.012,'151D21'),
                          (.014,.047,depth-.004,SEAL),
                          (0,.009,depth,ALLOY)):
        p=ring(inset,r,d)
        kit.cur.add(q+p,[(k,(k+1)%16,16+(k+1)%16,16+k) for k in range(16)],mat)
        q=p


def coach_bay(sx,y,t):
    """Wall return, window-side grab rail, luggage rail and ceiling cassette."""
    def part(dx,dy,z,size,mat):
        box((sx+dx,y+t*dy,U+z),size,mat)
    part(0,1.215,.368,(3.49,.022,.628),LINER)
    part(0,1.206,.075,(3.48,.016,.12),ALLOY)
    part(0,1.236,.689,(3.47,.078,.044),STEEL)
    part(0,1.205,.655,(3.455,.014,.014),SEAL)
    part(0,1.218,2.242,(3.49,.036,.061),LINER)
    for h,dy in ((1.005,1.057),(2.069,.77)):
        tube((sx-1.644,y+t*dy,U+h),(sx+1.644,y+t*dy,U+h),.021,GRIP,10)
        for a in (-1,0,1):
            x=sx+a*1.604
            tube((x-.035,y+t*dy,U+h),(x+.035,y+t*dy,U+h),.028,STEEL,8)
            if h<2:
                if a:
                    continue  # The outer collars meet the transverse or vertical rails.
                tube((x,y+t*dy,U+h),(x,y+t*1.231,U+h),.017,ALLOY)
                part(a*1.604,1.213,h,(.077,.029,.094),SILVER)
            else:
                disc(x,y+t*dy,U+h,.016,.237,ALLOY)
                part(a*1.604,dy,2.29,(.08,.08,.035),SILVER)
        for a in (-1,1):
            part(a*1.642,dy,h,(.018,.05,.05),SEAL)
    # Satin troffer with four diffuser sections. The hangers meet a separate
    # support strip on its outboard edge, outside the light aperture.
    part(0,.65,2.292,(3.47,.28,.059),ALLOY)
    part(0,.641,2.265,(3.42,.211,.021),SEAL)
    for n in range(4):
        part((n-1.5)*.845,.641,2.25,(.829,.18,.018),'light:E1E3DC')
    for i in range(5):
        hx=sx+(i-2)*.62
        cy=y+t*.77
        tube((hx-.033,cy,U+2.069),(hx+.033,cy,U+2.069),.026,SEAL)
        box((hx,cy,U+1.98),(.046,.017,.161),'566368')
        tube((hx-.034,cy,U+1.905),(hx+.034,cy,U+1.905),.018,STEEL)
        for k in (-1,1):
            tube((hx+k*.020,cy,U+1.905),(hx+k*.096,cy,U+1.76),.013,'D5AA4F',6)
        tube((hx-.10,cy,U+1.76),(hx+.10,cy,U+1.76),.017,'E8BF69',8)


def vestibule(cx,y,t,arrival=False):
    """Components on the fixed body stay clear of the sliding door pockets."""
    def part(dx,dy,z,size,mat):
        box((cx+dx,y+t*dy,U+z),size,mat)
    # Aluminium threshold with two recessed tracks and an anti-slip insert.
    # Four 9 mm flutes are integrated over the pixel footprint on the plate.
    # Separate overlapping strips strobed from the opposite platform.
    part(0,1.185,.006,(2.154,.235,.007),'metal:sill:A0ACB3')
    part(0,.998,.008,(2.098,.113,.009),'E0AA44')
    part(0,1.059,2.196,(2.209,.068,.245),ALLOY)
    part(0,1.08,2.072,(2.194,.052,.027),SEAL)
    part(0,1.018,2.088,(2.18,.025,.022),STEEL)
    part(0,1.025,2.178,(1.491,.03,.269),SEAL)
    if arrival:
        # The inbound cars display one destination, independently of the
        # two departure-side route maps on the far end of this same train.
        # Recessed glass must stay in front of the door's lower steel lip.
        kit.lightbox((cx,y+t*1.020,U+2.175),1.434,.272,(0,-t),
                     'wingin_lcd_main',depth=.060,trim=.012)
    else:
        board((cx,y+t*1.04,U+2.175),1.41,.248,(0,-t),
              ('map_n' if cx<0 else 'map_s')+('_tip' if y>STAIR_Y else ''),depth=.075)
    for j in (-1,1):
        part(j*.927,1.018,2.202,(.242,.02,.089),'48555A')
        part(j*.927,1.005,2.202,(.175,.011,.035),'light:93C3B7')
        for k in (-1,1):
            part(j*.927,1.005,2.15+k*.009,(.178,.01,.005),DARK)
        # Vertical stanchions have flush floor sockets, concealed fixings and
        # tapered sleeves. The moving leaf's nearest face is at 1.109 m.
        x=cx+j*1.238
        sy=y+t*1.039
        disc(x,sy,U+.003,.063,.025,ALLOY,12)
        disc(x,sy,U+.024,.042,.102,STEEL,10)
        disc(x,sy,U+.112,.024,2.147,GRIP,10)
        for h in (.12,1.004,2.15):
            disc(x,sy,U+h,.031,.052,STEEL,8)
        disc(x,sy,U+2.20,.043,.10,ALLOY)
        part(j*1.238,1.05,2.293,(.15,.19,.052),LINER)
        tube((x,sy,U+1.023),(x,y+t*1.057,U+1.005),.018,STEEL)


def coach_interior(cx,y,arrival=False):
    # Seamed resilient floor and a suspended central plenum. All panels are
    # children of the same train batch so the detailing follows acceleration.
    box((cx,y,U+.002),(9.01,2.37,.004),'748186')
    for i in (-3,-2,-1,1,2,3):
        floor_mark(cx+i*1.197,y,U+.0055,.008,2.13,'515F64')
    for t in (-1,1):
        floor_mark(cx,y+t*.751,U+.0065,8.996,.009,'526264')
        box((cx,y+t*1.168,U+2.283),(8.99,.168,.081),LINER)
        box((cx,y+t*.446,U+2.307),(9.031,.061,.034),SEAL)
        box((cx,y+t*.446,U+2.29),(8.996,.009,.014),ALLOY)
        for j in range(-3,4):
            box((cx+j*1.245,y+t*.446,U+2.291),(.034,.066,.019),ALLOY)
    for i in range(7):
        box((cx+(i-3)*1.285,y,U+2.307),(1.279,.825,.032),LINER)
    for i in (-2,0,2):
        box((cx+i*1.285,y,U+2.284),(.728,.493,.019),ALLOY)
        box((cx+i*1.285,y,U+2.273),(.684,.453,.013),'617078')
        for j in range(-4,5):
            box((cx+i*1.285,y+j*.049,U+2.265),(.663,.026,.013),LINER)
    for t in (-1,1):
        vestibule(cx,y,t,arrival)
        for j in (-1,1):
            coach_bay(cx+j*2.856,y,t)
        # End bench in a folded shell, with a two-piece pad, toe recess and
        # return elbows for the transverse handrail.
        box((cx+t*4.229,y,U+.209),(.415,1.638,.403),'384B56')
        box((cx+t*4.22,y,U+.403),(.55,1.782,.077),SILVER)
        for j in (-1,1):
            box((cx+t*4.222,y+j*.439,U+.466),(.537,.87,.070),'426573')
            box((cx+t*4.463,y+j*.439,U+.582),(.069,.87,.213),'426573')
            tube((cx+t*4.296,y+j*1.059,U+1.005),(cx+t*4.515,y+j*1.155,U+1.005),.019,STEEL)
        tube((cx+t*4.296,y+1.072,U+1.005),(cx+t*4.296,y-1.072,U+1.005),.023,GRIP,10)


def door_leaf(cx,y,j,axis):
    """All trim travels with the leaf, within its original 1087 × 84 mm shell."""
    sx=cx+j*.546
    sy=y+axis*1.151
    def part(dx,dy,z,w,d,h,mat):
        box((sx+j*dx,sy+dy,U+z),(w,d,h),mat)
    part(0,0,.36,1.087,.075,.694,STEEL)
    part(0,0,.491,1.086,.081,.219,'B74242')
    window_bay(sx,sy,1.368,.953,1.34,GLASS,.038)
    part(0,0,2.105,1.087,.079,.149,STEEL)
    # Meeting stiles have a dark compression seal. Keep pulls and fasteners
    # inset where the two leaves retract between the post and fixed glazing.
    for k in (-1,1):
        part(k*.504,0,1.114,.067,.074,2.192,ALLOY)
    part(-.529,0,1.114,.026,.084,2.191,SEAL)
    for k in (-1,1):
        part(.482,k*.039,1.11,.012,.005,2.16,SEAL)
        part(-.491,k*.0385,1.145,.033,.006,.272,'3E4A50')
        part(-.491,k*.041,1.145,.014,.002,.201,STEEL)
        part(.004,k*.039,.138,.925,.006,.111,ALLOY)
        part(.004,k*.039,.659,.927,.006,.016,SEAL)
        part(.004,k*.041,2.093,.917,.002,.009,ALLOY)
        for h in (.241,.623,2.141):
            for u in (-1,1):
                p=sx+j*u*.426
                tube((p,sy+k*.037,U+h),(p,sy+k*.042,U+h),.009,SILVER,6)


def screen_rail(a,b,z,h=1.05):
    # One optical surface spans between the opaque shoe and the cap.
    quad(add(a,(0,0,z+.14)),add(b,(0,0,z+.14)),
         add(b,(0,0,z+h-.032)),add(a,(0,0,z+h-.032)),GLASS)
    beam(add(a,(0,0,z+h)),add(b,(0,0,z+h)),.089,.074,STEEL)
    beam(add(a,(0,0,z+.08)),add(b,(0,0,z+.08)),.112,.135,SILVER)
    if h>2:
        gap=mul(kit.unit(sub(b,a)),.002)
        for dz in (.157,h-.048):
            beam(add(add(a,gap),(0,0,z+dz)),add(sub(b,gap),(0,0,z+dz)),.054,.023,SEAL)


def platform_sill(x,y,f):
    """Folded aluminium landing plate and replaceable rubber edge.

    The 2.69 m car envelope is from Nomura p.144 (source in wingin.py).
    A 60 mm running gap is fitted here, not a measured station detail.
    Keep the entire plate clear of the sill aboard the moving car.
    """
    box((x,y+f*1.585,U-.017),(2.265,.307,.076),'metal:sill:AFB8BA')
    box((x,y+f*1.41825,U-.016),(2.265,.0265,.065),SEAL)
    for t in (1.466,1.525,1.584,1.643):
        floor_mark(x,y+f*t,U+.0225,2.254,.011,SEAL)


def platform_detail(x):
    # All eight boarding edges share this module. Draw once as a short-range
    # instance rather than attaching hundreds of pieces to each station.
    def part(dx,y,h,w,d,b,m):
        box((x+dx,y,U+h),(w,d,b),m)
    part(0,86.655,2.373,2.318,.187,.152,ALLOY)
    part(0,86.709,2.299,2.282,.079,.024,SEAL)
    part(0,86.708,2.279,1.542,.042,.018,'light:D3DBD6')
    platform_sill(x,TRACKS[0],1)
    # Boarding guides flank the uninterrupted clear path.
    for s in (-1,1):
        part(s*1.25,86.737,1.231,.149,.009,2.408,ALLOY)
        part(s*1.25,86.744,1.927,.118,.013,.824,SEAL)
        part(s*1.25,86.755,1.947,.063,.01,.716,'light:64B2A9')
        part(s*1.25,86.743,1.158,.118,.013,.443,'283639')
        part(s*1.25,86.754,1.268,.087,.012,.062,'D4AB54')
        for h in (1.07,1.092,1.114):
            part(s*1.25,86.754,h,.073,.012,.009,SILVER)
        for r,m in ((.037,SILVER),(.026,SEAL),(.018,'B6372E')):
            tube((x+s*1.25,86.747,U+1.191),(x+s*1.25,86.754+(.037-r)*.32,U+1.191),r,m,10)
        part(s*1.25,86.745,.123,.177,.026,.229,SILVER)
        floor_mark(x+s*1.217,87.569,U+.005,.044,1.076,'D3A349')
        floor_mark(x+s*1.443,88.09,U+.005,.408,.045,'D3A349')
        part(s*3.5,86.675,1.224,.04,.014,2.126,ALLOY)
    # Black hairlines and textured nosing over the existing yellow curb.
    for j in range(-15,16):
        floor_mark(x+j*.545,86.877,U+.034,.011,.255,'9E783C')
    for y in (86.809,86.877,86.945):
        floor_mark(x,y,U+.032,16.6,.017,'D4A332')


def platform_edge(x,side,i,tip):
    """Keep the old destinations and departure door. Inbound bays join at -4 m."""
    f=1-2*tip
    y=TRACKS[tip]
    sy=y+1.58*f
    tag='n' if side<0 else 's'
    def pos(off,h,dx=0): return (x+dx,sy+off*f,U+h)
    for k in (-1,1):
        end=17.83 if k==side else 4.
        screen_rail((x+k*1.2,sy,0),(x+k*end,sy,0),U,2.31)
        a,b=sorted((x+k*1.11,x+k*end))
        block(a,sy-.197,b,sy+.197,U)
        for j in range(1,5 if k==side else 2):
            box(pos(.02,1.25,k*3.5*j),(.08,.135,2.5),STEEL)
        box(pos(.05,1.245,k*1.25),(.208,.21,2.49),'2E404C')
        # One diagram per line at the interchange, two at the distant stops.
        if i or k==f:
            kit.lightbox(pos(.14,2.62,k*8.56),3.94,.763,(0,f),
                         'air_map_'+tag+str(i),depth=.069)
        else:
            board(pos(.14,2.62,k*8.56),3.94,.763,(0,f),tag+'p')
    box(pos(.297,.015),(35.72,.27,.03),'EDB935')
    box(pos(0,2.44),(35.76,.14,.24),'394C5C')
    board(pos(.182,2.636),4.08,.782,(0,f),'term' if i else ('mid','tip')[tip])


def station(side,i,stop):
    x=side*stop
    if side<0 and not i:
        # One platform-edge prototype per hand. A 180-degree rotation keeps
        # normals, trim and winding consistent across the two opposing doors.
        place('station_finish',[(s*v,0,0) for s in (-1,1) for v in STOPS[:2]],
              lambda px,py,pz:platform_detail(px),58)
        def mirror(px,py,pz):
            platform_detail(px)
            kit.cur.v[:]=[(2*px-u,2*STAIR_Y-v,h) for u,v,h in kit.cur.v]
        place('station_finish_tip',[(s*v,0,0) for s in (-1,1) for v in STOPS[::2]],mirror,58)
    batch('air_station_'+str(int(x)),155)
    # At both ends of the central notch, the flight of stairs is separate
    # from the two side platforms. Nothing bridges the passenger headroom.
    def slab(lo,hi,a,b):
        box((x+side*(lo+hi)*.5,(a+b)*.5,U-.315),(hi-lo,b-a,.63),'floor:B5C2C7')
        p,q=sorted((x+side*lo,x+side*hi))
        walk(p,a,q,b,U)
    low,high=STAIR_Y-1.42,STAIR_Y+1.42
    slab(-17.83,17.83,86.50,low)
    slab(-17.83,17.83,high,94.75)
    slab(-4.,17.83,low,high)
    slab(-17.83,-16.,low,high)
    stair_geom(x-side*16,STAIR_Y,F,side)
    u=x-16*side
    screen_rail((u,low,0),(u,high,0),U)
    for y in (low,high):
        screen_rail((u,y,0),(x-side*4,y,0),U)
    # The inner end now continues to the second arrivals car. End guards
    # and the return around each guideway are resolved in wingin.build().
    for tip in range(2):
        if not i or i==tip+1:
            platform_edge(x,side,i,tip)
        else:
            sy=TRACKS[tip]+(1-2*tip)*1.58
            # The tip-bound line passes Midway behind a continuous wall.
            screen_rail((x-17.83,sy,0),(x+17.83,sy,0),U,2.54)
            block(x-17.83,sy-.071,x+17.83,sy+.071,U)
            for j in range(-4,5):
                box((x+j*3.92,sy,U+1.52),(.078,.13,3.04),STEEL)
    box((x,STAIR_Y,U+3.23),(37,15.68,.32),'roof:AAB6BA')
    for j in range(-3,4):
        # The centre cross rail runs across both station name boxes.
        # Its shallow section bridges over the tops with 8 mm to spare.
        depth=.035 if not j else .081
        box((x+j*5.3,STAIR_Y,U+3.07-depth*.5),(.084,14.95,depth),STEEL,
            caps=(True,False))
    for k in (-1,1):
        edge=STAIR_Y+k*7.74
        box((x,edge,U+2.997),(36.79,.34,.26),SILVER)
        box((x,edge,U+2.823),(36.79,.22,.068),CLOUD)
        for j in (-1,1):
            if k!=side or (i and j==3-2*i):
                continue  # No post across a door or the screened access aisle.
            sx=x+k*17.37
            sy=STAIR_Y+3.52*j
            disc(sx,sy,U,.177,3.08,SILVER,8)
            block(sx-.18,sy-.18,sx+.18,sy+.18,U)
        sy=STAIR_Y+k*2.12
        box((x,sy,U+3.027),(34.023,.258,.079),ALLOY)
        box((x,sy,U+2.963),(34,.178,.056),CLOUD)
        for j in range(-5,6):
            box((x+j*3.08,sy,U+2.936),(.038,.196,.018),ALLOY)
    # Fit the double-sided sign between the two new return-screen mullions.
    # Retain the artwork aspect inside the mitred 16 mm frame.
    board((x-side*3.84,STAIR_Y,U+2.578),2.744,.5294,(side,0),
          'down',('term','mid','tip')[i])
    for k in (-1,1):
        tube((x-side*3.84,STAIR_Y+k*1.206,U+2.841),
             (x-side*3.84,STAIR_Y+k*1.206,U+3.09),.018,STEEL)


def train(side,tip):
    """Three 9.25 m bodies with two 0.2 m gangways, total 28.15 m.
    Body + bogies fit a 2.69 m × 3.38 m section. Doors travel ±1.10 m.
    """
    from wingin import ARRIVAL_OFFSETS
    name=('train_n' if side<0 else 'train_s')+('_tip' if tip else '')
    x=side*STOPS[0]
    y=TRACKS[tip]
    red='B74242'
    batch(name,230)
    # Retain the original departure-door reference for the renderer.
    # Put both arrivals cars on the terminal side, on the same transform.
    for car,offset in zip((side,0,-side),(0,*ARRIVAL_OFFSETS)):
        cx=x+offset*side
        box((cx,y,U-.25),(9.25,2.69,.5),'A5AFB0')
        box((cx,y,U-.025),(9.08,2.47,.052),'8999A3')
        box((cx,y,U+2.46),(9.272,2.62,.27),'metal:DFE0DA')
        box((cx,y,U+2.64),(8.88,2.17,.14),'9BA8AF')
        for dx in (-3.07,3.07):
            box((cx+dx,y,U-.571),(1.61,2.17,.198),DARK)
        for t in (-1,1):
            sy=y+t*1.28
            box((cx,sy,U+2.28),(9.25,.126,.235),SLATE)
            box((cx,sy,U+2.36),(9.246,.130,.091),red)
            for j in (-1,1):
                sx=cx+j*2.856
                box((sx,sy,U+.347),(3.534,.128,.702),STEEL)
                box((sx,sy,U+.485),(3.531,.13,.215),red)
                for k in (-1,1):
                    window_bay(sx+k*.837,sy,1.429,1.556,1.477,SKY,.058)
                for k in (-1,0,1):
                    box((sx+k*1.674,sy,U+1.436),(.131,.13,1.663),SLATE)
                    box((sx+k*1.674,y+t*1.21,U+1.454),(.099,.013,1.483),ALLOY)
                    box((sx+k*1.674,y+t*1.202,U+1.456),(.017,.006,1.471),SILVER)
            if t!=(1-2*tip):
                box((cx,sy,U+.35),(2.18,.11,.702),STEEL)
                box((cx,sy,U+.488),(2.177,.123,.219),red)
                for k in (-1,1):
                    window_bay(cx+k*.55,sy,1.43,1.046,1.47,GLASS,.05)
                box((cx,sy,U+1.12),(.068,.13,2.20),SLATE)
            sx=cx+t*4.565
            box((sx,y,U+.385),(.119,2.57,.77),SILVER)
            box((sx,y,U+.53),(.12,2.59,.25),red)
            quad((sx,y-1.138,U+.766),(sx,y+1.138,U+.766),
                 (sx,y+1.138,U+2.329),(sx,y-1.138,U+2.329),SKY)
            box((sx,y,U+.766),(.118,2.392,.064),SEAL)
            for j in (-1,1):
                box((sx,y+j*1.196,U+1.482),(.110,.134,1.64),SLATE)
                if car==t:
                    box((sx+t*.044,y+j*.92,U+.40),(.028,.429,.122),CLOUD)
        if car:
            box((cx-car*4.725,y,U+.328),(.26,1.95,.84),'394453')
    # The full exterior travels the line. Cull the fine interior separately
    # after the station has receded; the same train transform drives both.
    batch(name+'_fittings',54)
    coach_interior(x,y)
    batch(name+'_arrivals',54)
    coach_interior(x+side*ARRIVAL_OFFSETS[0],y,True)
    duplicate(name+'_arrivals',(side*(ARRIVAL_OFFSETS[1]-ARRIVAL_OFFSETS[0]),0,0),54)
    for j in (-1,1):
        batch(name+('_left' if j<0 else '_right'),230)
        for offset in (0,*ARRIVAL_OFFSETS):
            door_leaf(x+side*offset,y,j,1-2*tip)


def railways():
    # Orders: stops [main, midway, end], all track pairs [midway, end].
    # Values are also the authoritative input for World and offscreen tests.
    kit.world['shuttle']=dict(stops=STOPS,trainY=TRACKS,platformY=[88.8,92.45],
                              approachY=[87.08,94.17],triggerY=[[86.45,90.60],[90.65,94.80]],
                              triggerHalfX=2.60,stairY=STAIR_Y,z=U)
    anchor('wing_north',-END,100,F)
    anchor('wing_south',END,100,F)
    for side in (-1,1):
        for i,s in enumerate(STOPS):
            station(side,i,s)
        for tip in range(2):
            train(side,tip)
        batch('air_belt_'+str(side),126)
        people_mover(side*88,91.7,F,side)
        for j in range(6):
            batch('air_track_%d_%d'%(side,j),326)
            x=(188+j*108)*side
            for tip,y in enumerate(TRACKS):
                # Provide a 23 m run-out beyond the centre door on each line.
                lo,hi=abs(x)-54,min(abs(x)+54,STOPS[tip+1]+23)
                if hi<=lo: continue
                mid=(lo+hi)*.5*side
                box((mid,y,U-.98),(hi-lo,3.65,.48),'78858B')
                for k in (-1,1):
                    # Keep the running face at U−.67. The rail bears on
                    # the slab at U−.74, including its exposed end cuts.
                    box((mid,y+k*.89,U-.705),(hi-lo,.315,.070),STEEL,caps=(False,True))
                    box((mid,y+k*1.603,U-.584),(hi-lo,.123,.29),SILVER)
                if hi<abs(x)+54:
                    box((side*(hi-.32),y,U-.46),(.31,3.06,.47),'384B56')
                    for k in (-1,1):
                        box((side*(hi-.32),y+k*.89,U-.203),(.32,.197,.093),'EDBF4A')
                if tip:
                    # A cantilever from the existing row of posts at Y=100.
                    for n in range(8):
                        px=side*(lo+n*14.4)
                        if abs(px)>=hi or abs(px)<144: continue
                        box((px,97.37,F+5.258),(.167,4.96,.258),STEEL)
            for i in range(6):
                px=x+(i-2.5)*18
                if abs(px)<STOPS[1]+23:
                    box((px,85,F+2.84),(.69,1.97,5.68),'6C8187')
                    if abs(px)<144:
                        block(px-.35,84,px+.35,86,F)
                    box((px,82.3,U+.61),(.18,.18,3.52),SILVER)
                    box((px,82.3,U+2.53),(.792,.343,.358),AMBER)
                    box((px,82.3,U+2.36),(.68,.356,.085),CLOUD)
            # The service guard ends with the inner guideway, before the
            # walk-around to the arrival platform and rear gate escalators.
            lo,hi=abs(x)-54,min(abs(x)+54,STOPS[1]+23)
            if hi>lo:
                mid=side*(lo+hi)/2
                box((mid,82.3,U+.127),(hi-lo,.136,.81),SILVER)
                box((mid,82.3,U+.73),(hi-lo,.084,.089),STEEL)
    spot('shuttle','北翼列车站',-STOPS[0],90.35,U,180,0)


def apron():
    batch('air_ramp_ground',1550)
    box((0,216,G-.039),(1760,208,.078),'AEB4B3')
    for dy in (115,122,237,243,307):
        box((0,dy,G+.013),(1760,.166,.026),'E9E9D5')
    for j in range(-28,29):
        box((j*30,240,G+.011),(13,.27,.022),'E9EAD7')
        box((j*30,253,G+.012),(.032,133,.024),'7C8687')
    for j in range(15):
        box((0,130+j*11.5,G+.009),(1760,.045,.018),'808987')
    for dy in (205,270,310):
        box((0,dy,G+.023),(1760,.32,.046),'DAA633')


def build():
    shell()
    shopping()
    gates()
    railways()
    apron()
