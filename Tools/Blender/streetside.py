"""Exterior planting in metres. Geometry only, in the existing leaf finish.

The open trunks and rounded, clipped foliage are visual fits. Reuse the
Canyon's tapered stems and folded blades at street scale. Dense interiors
stay visible beyond the smaller shoots and keep a continuous silhouette.
"""
from math import pi, sin, cos, ceil
from random import Random

import kit
from kit import add, duplicate, prototype
from grove import GOLDEN, _along, _ray, _bough, _leaf


SHADOW=('leaf:203E2C','leaf:274A31','leaf:304F32','leaf:395536')
MIDDLE=('leaf:2E5030','leaf:355A36','leaf:426535','leaf:49693B','leaf:547443')
FRESH=('leaf:416339','leaf:52733F','leaf:608042','leaf:6A874A','leaf:729149')
BARK=('4D473E','5A5143','665843','57483B')


def fan(p,a,length,w,rise,roll,tint):
    """The two sides of a tiny folded blade share their bent leading edge."""
    dx,dy=cos(a)*length,sin(a)*length
    edge=_ray(a+pi/2,w,roll)
    mid=add(p,(dx*.43,dy*.43,rise*.56+length*.118))
    kit.cur.add((p,kit.sub(mid,edge),add(p,(dx,dy,rise)),
                 add(mid,edge)),((0,1,3),(3,1,2)),tint,2)


def crown(root,seed,layer,street=None):
    """Trunk above the root collar, leaning leaders and lateral sprays.

    Generate the same branch skeleton for all distances. Secondary leaves
    are additional geometry and never replace an entire crown at once.
    """
    rng=Random(431+seed*79)
    foliage=Random(5151+seed*71)
    tips=Random(65+seed*622)
    turn=rng.uniform(0,2*pi)
    trunk=[add(root,p) for p in ((0,0,-2.54),(0,0,-2.19),
              _ray(turn+.32,.077,-1.61),_ray(turn,.145,-.75),
              _ray(turn-.35,.191,.078),_ray(turn+.27,.21,.908),
              _ray(turn-.23,.241,1.43))]
    if not layer:
        radii=(.121,.12,.104,.076,.055,.031,.011)
        if street:
            base,lean=street
            trunk=[(0,0,base),(0,0,base+.33),(lean,-.063,base+1.15)]+trunk
            radii=(.241,.214,.169)+radii
        _bough(trunk,radii,8,BARK[seed%4],foliage)
        trunk=trunk[-7:]
    branches=11 if street else 8
    for j in range(branches):
        a=turn+j*GOLDEN+rng.uniform(-.32,.32)
        tier=j/(branches-1)
        step=round(tier*10)
        start=_along(trunk[2+step//4],trunk[3+step//4],(step%4+.18)/4)
        spread=rng.uniform(1.12,1.77)*(1.-.42*tier**3)
        h=-.79+1.93*tier+rng.uniform(-.275,.218)
        knee=add(start,_ray(a-.17,.31*spread,.414))
        heart=add(root,_ray(a+.17,.77*spread,h-.37))
        point=add(root,_ray(a,spread,h))
        if not layer:
            _bough((start,knee,heart,point),(.062-.027*tier,.044,.028,.011),4,
                   BARK[(seed+j)%4],foliage)
        for k in range(3):
            side=(k-1)*1.57
            b=a+side+rng.uniform(-.34,.34)
            reach=rng.uniform(.34,.62)
            branch=_along(heart,point,rng.uniform(.39,.82))
            end=add(point,_ray(b,reach,rng.uniform(-.19,.35)))
            radius=rng.uniform(.44,.79)
            if not layer:
                _bough((branch,end),(.023,.005),3,'625740',foliage)
                hue=foliage.choice(SHADOW if j<4 else MIDDLE[:4])
                for m in range(9):
                    t=b+m*GOLDEN
                    w=radius*foliage.uniform(.278,.556)
                    fan(end,t,w,w*.32,radius*foliage.uniform(-.33,.43),
                        w*foliage.uniform(-.14,.15),foliage.choice((hue,SHADOW[2],MIDDLE[0])))
            for i in range(5 if street else 4):
                t=b+i*GOLDEN+rng.uniform(-.38,.38)
                radius_i=radius*rng.uniform(.28,.79)
                origin=add(end,_ray(t,radius_i,radius*rng.uniform(-.45,.56)))
                if i%2==0 and not layer:
                    _bough((end,origin),(.013,.004),3,'56623A',foliage)
                    # Keep one permanent spray at every other fork.
                    fan(origin,t,.323,.101,foliage.uniform(-.18,.32),.048,foliage.choice(MIDDLE))
                if layer==1:
                    if i%2:
                        _bough((end,origin),(.011,.003),3,'55613F',tips)
                    for m in range(4 if street else 3):
                        heading=t+GOLDEN*m+tips.uniform(-.21,.21)
                        size=tips.uniform(.295,.472) if street else tips.uniform(.218,.411)
                        tint=tips.choice(FRESH if i>1 and j>=3 else MIDDLE)
                        if m==2 and street:
                            _leaf(origin,heading,size,size*tips.uniform(.19,.29),
                                  tips.uniform(-.66,.79),tips.uniform(-.72,.58),tint)
                        else:
                            fan(origin,heading,size,size*tips.uniform(.215,.322),
                                size*tips.uniform(-.66,.71),size*tips.uniform(-.19,.21),tint)
    # Short central sprays fill the open apex without tapering to one point.
    for k in range(4):
        t=turn+GOLDEN*k
        p=add(trunk[-1],_ray(t,.372,rng.uniform(-.16,.117)))
        if not layer:
            _bough((trunk[-1],p),(.02,.007),3,BARK[0],foliage)
            for j in range(11):
                fan(p,t+GOLDEN*j,.261,.092,foliage.uniform(-.134,.32),
                    foliage.uniform(-.056,.059),foliage.choice(MIDDLE))
        else:
            for j in range(7):
                _leaf(p,t+j*GOLDEN,.218,.063,tips.uniform(-.55,.88),
                      tips.uniform(-.56,.6),tips.choice(FRESH))


def hedge(a,b,y,z,r,height,seed):
    """A rounded clipped interior. Soil and masonry belong to the site."""
    rng=Random(seed)
    count=max(3,round((b-a)/.794))
    points,faces=[],[]
    for j in range(count+1):
        x=a+(b-a)*j/count
        h=height*rng.uniform(.912,1.067)
        if j in (0,count):h*=.863
        for k,(v,w) in enumerate(((-.66,0),(-.947,.39),(-.815,.82),
                                    (-.232,.969),(.587,.935),(.956,.619),(.76,0))):
            dx=rng.uniform(-.087,.088) if 0<j<count else 0.
            points.append((x+dx,y+r*(v+rng.uniform(-.039,.039)),
                           z+h*w+(rng.uniform(-.027,.025) if w else 0.)))
            if j and k:
                i=len(points)-1
                faces.append((i-8,i-1,i,i-7))
    n=len(faces)
    for j in range(1,6):
        t=7*count
        faces.extend(((0,j,j+1),(t,t+j+1,t+j)))
    kit.cur.add(points,faces,SHADOW[1],n)
    for k in range(n):
        i=k%6
        kit.cur.m[-len(faces)+k]=rng.choice(SHADOW[1:3] if i in (0,5) else
                                            MIDDLE[:2] if i in (1,4) else MIDDLE[1:4])


def growth(name,beds,side,far):
    """Instanced side shoots and fine leaves just above the rounded hedge.

    A strip covers about ten metres. Each placement stays inside one
    planting run and starts away from a tree well or the end of the kerb.
    """
    if not beds:return
    r,height=beds[0][4:]
    assert all(b[4:]==(r,height) for b in beds)
    pitch=10.16
    half=.5*pitch+.076
    variants=2 if side==0 else 1
    for variant in range(variants):
        rng=Random(4472+variant+100*side+len(name))
        places=[]
        for a,b,y,z,_,_ in beds:
            if b-a<=pitch+.19:continue
            count=max(2,ceil((b-a-.19)/pitch))
            stride=(b-a-2*half)/(count-1)
            for j in range(count):
                if (j+int(abs(a)))%variants!=variant:continue
                places.append((a+half+j*stride,y,z))
        if not places:continue
        tag=name+'.'+str(variant)
        prototype(tag)
        for k in range(94):
            x=(k-46.5)*.104+rng.uniform(-.04,.04)
            face=side if side else (1 if k%8<4 else -1)
            if k%4==1:
                v=rng.uniform(-.354,.388)
                h=rng.uniform(.87,.943)
            elif k%4==3:
                v=rng.uniform(.86,.924)*face
                h=rng.uniform(.414,.648)
            else:
                v=rng.uniform(.49,.797)*face
                h=rng.uniform(.716,.838)
            start=(x,v*r,height*h)
            t=face*(pi*.5+rng.uniform(-.62,.62))
            for j in range(4):
                a=t+rng.uniform(-.24,.24)+(j-1.5)*1.38
                size=rng.uniform(.171,.236)
                shade=rng.choice(FRESH if h>.66 and j else MIDDLE)
                fan(start,a,size,size*rng.uniform(.208,.318),
                    rng.uniform(.036,.154) if h>.66 else rng.uniform(-.097,.081),
                    rng.uniform(-.053,.053),shade)
        for offset in places:
            duplicate(tag,offset,far)


def bed(x,y,z,w,d,h,seed,remote=False):
    """Rounded edging in the parking courts with an uneven crest."""
    rng=Random(seed)
    horizontal=w>d
    length,width=(w,d) if horizontal else (d,w)
    radius=width*.489
    count=max(4,round(length/(3.75 if remote else .734)))
    verts,faces=[],[]
    for i in range(count+1):
        a=length*(i/count-.5)
        height=h*rng.uniform(.86,1.05)*(.74 if i==0 or i==count else 1.)
        section=((-1.,0),(-.78,.79),(rng.uniform(-.31,.32),1.),(.83,.76),(1.,0))
        for j,(k,t) in enumerate(section):
            u=a+rng.uniform(-.146,.146) if 0<i<count else a
            v=k*radius*rng.uniform(.91,1.01)
            px,py=(u,v) if horizontal else (-v,u)
            verts.append((x+px,y+py,z+t*height))
            if i and j:
                n=len(verts)-1
                faces.append((n-6,n-1,n,n-5))
    last=count*5
    kit.cur.add(verts,faces+[(0,1,2),(0,2,4),(2,3,4),
                              (last,last+2,last+1),(last,last+4,last+2),(last+2,last+4,last+3)],
                'leaf:47643D',len(faces))
    if remote:return
    for j in range(round(w*d*1.88)):
        a=rng.uniform(-.445,.445)
        b=rng.uniform(-.461,.461)
        p=(x+w*a,y+d*b,z+h*(.84-.82*a*a))
        heading=2*pi*rng.random()
        for k in range(4):
            fan(p,heading+GOLDEN*k,rng.uniform(.246,.486),.123,
                rng.uniform(.122,.302),rng.uniform(-.068,.08),rng.choice(MIDDLE))


def spray(p,r,h,t,tint):
    """Folded subcrowns beneath the tower, seen mainly from above."""
    x,y,z=p
    rng=Random(round(x*1129+y*83+z*107))
    for i in range(5):
        a=t+GOLDEN*i
        end=add(p,_ray(a,r*rng.uniform(.26,.58),h*(i-2)*.103))
        _bough((p,end),(.036,.008),3,BARK[2],rng)
        for j in range(8):
            span=r*rng.uniform(.364,.692)
            fan(end,a+GOLDEN*j,span,span*.329,h*rng.uniform(-.202,.324),
                span*rng.uniform(-.204,.209),tint if j%4 else rng.choice(MIDDLE))


def small_tree(root,seed):
    """Aerial view of a crown beside the control tower."""
    rng=Random(seed)
    angle=rng.uniform(-pi,pi)
    scale=rng.uniform(.93,1.04)
    axis=[add(root,d) for d in ((0,0,0),_ray(angle,0.,1.31),_ray(angle,.146,2.72),
                                 _ray(angle+.31,.186,3.41),_ray(angle+.51,.25,4.93))]
    _bough(axis,(.138,.121,.103,.073,.038),6,BARK[1],rng)
    for j in range(12):
        t=angle+GOLDEN*j
        length=scale*rng.uniform(.976,1.39)*(1.-.33*(j/11)**2)
        a=axis[2+j//4]
        p=add(root,_ray(t,length,scale*(3.81+j*.214+rng.uniform(-.241,.246))))
        q=add(_along(a,p,.48),_ray(t+.78,.28,.022))
        _bough((a,q,p),(.052,.03,.012),3,BARK[2],rng)
        for k in (0,1):
            theta=t+1.46*k
            end=add(p,_ray(theta,.372*k,-.089*k))
            if k:_bough((p,end),(.02,.006),3,BARK[1],rng)
            for m in range(13):
                b=theta+GOLDEN*m
                dist=rng.uniform(.419,.901)
                fan(end,b,dist,.169,rng.uniform(-.417,.526),rng.uniform(-.121,.137),
                    rng.choice(MIDDLE if j<6 else FRESH[:3]))
