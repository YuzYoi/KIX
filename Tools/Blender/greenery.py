"""1F Canyon, insert after arrivals.build().

DAAS 01 shows irregular lower crowns beside tall, open leaders. Kan_008
(Piano photo p.39) documents Japanese trees along this edge of the hall.
These are historical views. Species, dimensions, planting pattern, liners
and drainage details below are visual estimates, not a 2026 planting plan.
No new containers, footprints or station furniture are introduced.
"""
from math import cos, sin, pi
from random import Random

import kit
from kit import add, mul, sub, unit, box, batch, duplicate
from grove import GOLDEN, _ray, _along, _leaf, _bough, _place, _turn_in
from terminal import F1

# Cool older leaves in the shade. The youngest pair at the end of a shoot
# opens upright in a lighter yellow-green, with some variation between stems.
EVERGREEN = ('leaf:1D392A','leaf:21462D','leaf:295233','leaf:355D33',
             'leaf:40693C','leaf:517638','leaf:6A8A45','leaf:8C9F53')
SWORD = ('leaf:24482F','leaf:285138','leaf:306040','leaf:3D7043',
         'leaf:517947','leaf:628A4A','leaf:76954E')


def _blade(p, angle, reach, rise, arch, width, roll, color):
    """Two curved flanks with a shared midrib, a lifted shoulder and a free tip."""
    lateral = _ray(angle+pi*.5,1.)
    vertices = [p]
    for s,w in ((.33,.81),(.69,1.)):
        bend = 4*s*(1.-s)
        r = reach*s*(.48+.52*s)
        z = rise*s+arch*bend
        along = add(p,_ray(angle,r,z))
        centre = add(along,mul(lateral,width*roll*bend))
        # Rotate the fold with the changing slope right through the curl.
        normal = unit(_ray(angle,-(rise+4.*arch*(1.-2.*s)),reach*(.48+1.04*s)))
        vertices.append(add(sub(centre,mul(lateral,width*w)),mul(normal,width*(.26-roll))))
        vertices.append(centre)
        vertices.append(add(add(centre,mul(lateral,width*w)),mul(normal,width*(.26+roll))))
    vertices.append(add(p,_ray(angle,reach,rise)))
    kit.cur.add(vertices, ((0,1,2),(0,2,3),(1,4,5,2),(2,5,6,3),(4,7,5),(5,7,6)),color,6)


def _tuft(p, facing, scale, count, rng, narrow=False):
    """Ribbon blades follow a circular arc with a gradual twist to the tip."""
    base = rng.randrange(1,4) if narrow else rng.randrange(3)
    for j in range(count):
        f = j/count
        a = facing+j*GOLDEN+rng.uniform(-.25,.25)
        lean = rng.uniform(.05,.32)
        sweep = (.46+1.98*(1.-f))*rng.uniform(.81,1.02)
        radius = scale*rng.uniform(.79,1.17)/sweep
        width = scale*(rng.uniform(.035,.062) if narrow else rng.uniform(.087,.142))
        roll = rng.uniform(-.9,.9)
        def at(t):
            b = lean+t*sweep
            r = radius*(cos(lean)-cos(b))
            z = radius*(sin(b)-sin(lean))
            return add(p,_ray(a,r,z))
        v = [p]
        for t,w in ((.19,.54),(.42,.96),(.64,1.),(.84,.68)):
            b = lean+t*sweep
            normal = _ray(a,-cos(b),sin(b))
            across = add(_ray(a+pi*.5,cos(t*roll)),mul(normal,sin(t*roll)))
            edge = mul(across,w*width)
            v.extend((sub(at(t),edge),add(at(t),edge)))
        v.append(at(1.))
        shade = min(6,base+rng.randrange(3)+int(2.4*f))
        kit.cur.add(v,((0,1,2),(1,3,4,2),(3,5,6,4),(5,7,8,6),(7,9,8)),SWORD[shade],5)


def _sprig(p, angle, size, lift, count, shade, rng):
    """Short alternate pairs open at right angles to the previous pair."""
    mid = add(p,_ray(angle-.21,.45*size,lift*.56))
    tip = add(p,_ray(angle,size,lift))
    _bough((p,mid,tip),(.008,.005,.0016),3,'566237',rng)
    for j in range(count):
        f = (j+.67)/count
        q = _along(p,mid,2*f) if f<.5 else _along(mid,tip,2*f-1)
        direction = angle+pi*.47*(j%2*2-1)+pi*.46*(j//2%2)+rng.uniform(-.28,.28)
        length = rng.uniform(.184,.296)*(1.04-.21*f)
        width = length*rng.uniform(.194,.262)
        color = EVERGREEN[min(7,shade+rng.randrange(3)+int(f**2*3.25))]
        roll = rng.uniform(-.41,.41)
        if j%2==1:
            _leaf(q,direction,length,width,rng.uniform(.22,.83),roll,color,.37)
        else:
            _blade(q,direction,length*(1.-.32*f),length*(f*.88+rng.uniform(-.49,-.12)),
                   length*.196,width,roll,color)


def _shrub(x,y,height,spread,stems,rng):
    phase = rng.uniform(0.,2*pi)
    for i in range(stems):
        a = phase+i*GOLDEN
        root = add((x,y,.582),_ray(a,rng.uniform(.032,.14)))
        h = height*(1.-.49*i/stems)*rng.uniform(.87,1.06)
        r = spread*(.43+i/stems*.78)
        collar = add(root,_ray(a-.29,r*.42,h*.43))
        bend = add(root,_ray(a+.12,r*.81,h*.78))
        top = add(root,_ray(a,r,h))
        _bough((root,collar,bend,top),(.022,.016,.011,.007),5,
               rng.choice(('5C5134','6A5E41','635939')),rng)
        for j,q in enumerate((_along(collar,bend,.23),bend,top)):
            direction = a+(j-1)*1.64+rng.uniform(-.39,.39)
            _sprig(q,direction,rng.uniform(.23,.46),rng.uniform(.13,.31),
                   9,1+int(j==2),rng)


def _middle(sites, key, seed):
    rng = Random(seed)
    batch('can.grove.shrubs.'+key,67)
    # Leave an opening across the base of the leaders. Clusters of different
    # ages alternate along the line of trees. All originate in the soil.
    if key=='a':
        _shrub(-.84,-.31,1.76,.59,5,rng)
        _shrub(.81,.38,1.04,.51,4,rng)
        _shrub(-.49,.76,.69,.23,2,rng)
    else:
        _shrub(.82,-.36,1.54,.53,5,rng)
        _shrub(-.90,.21,1.12,.42,4,rng)
        _shrub(.12,.81,.57,.26,2,rng)
    kit.cur.v[:] = [(_turn_in(x,0.,1.861),_turn_in(y,0.,1.558),z)
                     for x,y,z in kit.cur.v]
    _place(sites,67)


def _remove_leaves(name):
    """Refit a planted insert, preserving soil, glass, trims and all UVs."""
    mesh = kit._meshes.get(name)
    if not mesh:
        return
    keep = [i for i,m in enumerate(mesh.m) if not m.startswith('leaf:')]
    if len(keep)==len(mesh.f):
        return
    used = sorted({p for i in keep for p in mesh.f[i]})
    remap = {p:i for i,p in enumerate(used)}
    mesh.v[:] = [mesh.v[p] for p in used]
    mesh.f[:] = [tuple(remap[p] for p in mesh.f[i]) for i in keep]
    mesh.uv = {j:mesh.uv[i] for j,i in enumerate(keep) if i in mesh.uv}
    mesh.m[:] = [mesh.m[i] for i in keep]
    mesh.smooth[:] = [mesh.smooth[i] for i in keep]
    return mesh


def _skirt():
    # Use the same instance list and distance as the mulch. Replacing the
    # straight ribbons here avoids leaving a second layer of hidden blades.
    mesh = _remove_leaves('can.grove.understory')
    if not mesh:
        return
    kit.cur = mesh
    start = len(mesh.v)
    rng = Random(6026)
    for i in range(42):
        a = i*GOLDEN
        r = .28+.76*(i/42)**.5
        x = 1.45*r*cos(a)
        y = 1.19*r*sin(a)
        _tuft((x,y,.583),a,rng.uniform(.405,.734),8,rng)
    for side in (-1.,1.):
        for j in range(11):
            x = -1.56+j*.312+rng.uniform(-.085,.085)
            y = side*rng.uniform(1.17,1.393)
            _tuft((x,y,.583),j*1.17,rng.uniform(.321,.592),8,rng,True)
        for j in range(7):
            x = side*rng.uniform(1.44,1.636)
            y = -1.042+j*.348+rng.uniform(-.079,.079)
            _tuft((x,y,.583),j*1.91,rng.uniform(.312,.548),8,rng,True)
    mesh.v[start:] = [(_turn_in(x,0.,1.929,.814),_turn_in(y,0.,1.615,.817),z)
                      for x,y,z in mesh.v[start:]]
    # A narrow stainless brow at each existing plinth vent.
    for side in (-1.,1.):
        for f in (-.75,-.25,.25,.75):
            box((f*1.7975,side*1.63,.131),(.189,.013,.008),'metal:7B817D')
            box((side*1.93,f*1.505,.131),(.013,.189,.008),'metal:7B817D')
    mesh.v[start:] = [add(p,(-3.,-15.55,F1)) for p in mesh.v[start:]]


def _end_troughs():
    # The original upright quads extend through the centre pane.
    if not _remove_leaves('arr.ends'):
        return

    # Two narrow ranks, one on either side of the glass. Put the tall,
    # woody shoots at the back and curve the short blades towards the lip.
    rng = Random(8243)
    batch('arr.garden.returns',45)
    for side in (-1.,1.):
        first = len(kit.cur.v)
        for i,h in enumerate((.437,.716,.318,.539)):
            a = rng.uniform(-.88,.88)+(pi if side<0 else 0.)
            v = -.851+i*.559+rng.uniform(-.12,.12)
            root = (side*.315,v,.774)
            bend = add(root,_ray(a-.36,.049,h*.51))
            top = add(root,_ray(a,.094,h))
            _bough((root,bend,top),(.016,.011,.006),4,'596239',rng)
            _sprig(top,a,.184,.196,6,1+i%2,rng)
        for j in range(7):
            v = -.978+j*.326+rng.uniform(-.06,.06)
            _tuft((side*rng.uniform(.30,.53),v,.775),j*1.64,rng.uniform(.48,.799),5,rng)
        kit.cur.v[first:] = [(_turn_in(x,side*.419,.318),_turn_in(y,0.,1.222,.70),z)
                             for x,y,z in kit.cur.v[first:]]
    for side in (-1.,1.):
        box((side*.754,0,.784),(.021,2.494,.042),'metal:727873')
        for s in (-1.,1.):
            box((side*.414,s*1.237,.784),(.659,.02,.042),'metal:727873')
    sites = [(x,-26.71+2.56*i+1.28,F1) for x in (-159.,159.) for i in (1,4,7,10)]
    kit.cur.v[:] = [add(v,sites[0]) for v in kit.cur.v]
    for site in sites[1:]:
        duplicate(kit.cur.name,sub(site,sites[0]),45)


def build():
    _middle((0,-4,4),'a',233)
    _middle((2,-2,5),'b',591)
    _skirt()
    _end_troughs()
