"""Canyon planting at the six existing arrivals-level tree wells.

DAAS 01 and Kan_008 show fine, irregular fans of broadleaves on tall leaders
and several shorter plants below. Heights and species habit are visual fits.
All coordinates up to _place() are in metres from the centre of a well.
"""
from math import cos, sin, pi
from random import Random

import kit
from kit import add, sub, unit, mul, cross, batch, duplicate, box

GOLDEN = 2.3999632297
SITES = (0, -4, -2, 2, 4, 5)
# New growth is slightly lighter. Keep a cool, deep green in the interior.
LEAVES = ('leaf:284932', 'leaf:345739', 'leaf:3B6339', 'leaf:476D40',
          'leaf:557B41', 'leaf:668947', 'leaf:78994C', 'leaf:91A956')
BARK = ('514538', '5B4D3F', '675744', '75634F', '82705A')


def _place(sites, far):
    from terminal import B, F1
    mesh = kit.cur
    delta = (-3+B*sites[0], -15.55, F1)
    mesh.v[:] = [add(v, delta) for v in mesh.v]
    for i in sites[1:]:
        duplicate(mesh.name, ((i-sites[0])*B, 0, 0), far)


def _ray(angle, radius, rise=0.):
    return cos(angle)*radius, sin(angle)*radius, rise


def _along(a, b, t):
    return add(a, mul(sub(b, a), t))


def _bough(path, radii, sides, color, rng):
    """Taper through each fork. Parallel transport prevents a twisted trunk."""
    points, faces = [], []
    tangent = unit(sub(path[1], path[0]))
    lateral = (1., 0., 0.) if abs(tangent[0]) < .8 else (0., 1., 0.)
    phase = rng.uniform(0, 2*pi)
    flutes = [rng.uniform(.88, 1.12) for _ in range(sides)]
    for i, (p, r) in enumerate(zip(path, radii)):
        axis = unit(sub(path[min(i+1,len(path)-1)], path[max(i-1,0)]))
        normal = unit(cross(axis, lateral))
        lateral = cross(normal, axis)
        for j in range(sides):
            angle = phase + 2*pi*j/sides
            v = add(mul(lateral, cos(angle)), mul(normal, sin(angle)))
            points.append(add(p, mul(v, r*flutes[j])))
            if i:
                u, w = i*sides+j, i*sides+(j+1)%sides
                faces.append((u-sides, w-sides, w, u))
    kit.cur.add(points, faces, color, len(faces))
    if len(path)>6:
        # Colour follows the flutes through the base. Keep the normals shared.
        for j,k in enumerate(flutes):
            drift = .87+.14*(k-.88)/.24
            key = bytes(int(c*drift) for c in bytes.fromhex(color)).hex().upper()
            for section in range(len(path)-1):
                kit.cur.m[-len(faces)+section*sides+j] = key



def _leaf(p, a, length, width, slope, twist, color, curl=.16):
    """Fold along a real midrib, with an offset point and a drooping tip."""
    chord = unit(_ray(a, 1., slope))
    across = _ray(a+pi*.5, 1.)
    normal = cross(chord, across)
    def rim(t, u, h):
        return add(add(p,mul(chord,t*length)),add(mul(across,width*u),
            mul(normal,width*(h+twist*u))))
    tip = add(add(p,mul(chord,length)),mul(normal,-curl*length))
    # Asymmetric, near-elliptical blade. Two midrib folds make the silhouette
    # soft in profile without alpha tests, shadow noise or axis-facing cards.
    outline = (p, rim(.27,-.85,.40), rim(.67,-.83,.19), tip,
               rim(.63,.87,.26), rim(.24,.82,.38))
    if length<.225:
        # Omit the interior ridge of smaller leaves. Keep their outline.
        kit.cur.add(outline, ((0,1,5),(5,1,2),(5,2,4),(4,2,3)), color, 4)
    else:
        kit.cur.add((*outline, rim(.47,0,.025)),
                    ((0,1,6),(1,2,6),(2,3,6),(3,4,6),(4,5,6),(5,0,6)), color, 6)


def _coping(width, depth, lower, upper, trim):
    # Continuous lip with a small bevel; no side panels project past the block.
    rings = []
    for inset, height in ((.008,lower), (0,lower+.009), (0,upper-.013), (.013,upper)):
        w, d = width*.5-inset, depth*.5-inset
        rings.extend([(w-.049,-d,height), (w,-d+.049,height),
                      (w,d-.049,height), (w-.049,d,height),
                      (-w+.049,d,height), (-w,d-.049,height),
                      (-w,-d+.049,height), (-w+.049,-d,height)])
    faces = []
    for j in range(3):
        for i in range(8):
            a, b = i+8*j, (i+1)%8+8*j
            faces.append((a,b,b+8,a+8))
    faces.extend([tuple(range(7,-1,-1)),tuple(range(24,32))])
    kit.cur.add(rings, faces, trim)


def _well():
    # Respect the 3.90 x 3.30 m collision footprint in arrivals.existing().
    batch('Canyon grove', 150)
    box((0,0,.051),(3.68,3.08,.102),'metal:4A4E4E')
    _coping(3.848, 3.248, .073, .473, 'wall:827F74')
    _coping(3.77, 3.17, .469, .512, 'metal:3D4541')
    _coping(3.9, 3.3, .494, .568, 'wall:B5B4AB')
    # The rim is proud of the bark mulch. A recessed, dark stainless edge
    # separates irrigation soil from the dressed stone.
    for axis in (0,1):
        width, depth = (3.595, 3.01) if axis==0 else (3.01, 3.595)
        def ledge(x,y,z,w,d,h,mat):
            box((x,y,z) if axis==0 else (y,x,z),
                (w,d,h) if axis==0 else (d,w,h),mat)
        for side in (-1,1):
            ledge(0,side*(depth*.5-.016),.593,width-(.064 if axis==0 else 0),
                  .032,.057,'metal:757976')
            for t in (-.75,-.25,.25,.75):
                # Position the vents on the plinth, independent of liner width.
                ledge(width*.5*t,side*(1.624 if axis==0 else 1.924),.119,
                      .176,.007,.016,'3F423B')
    box((0,0,.576),(3.528,2.943,.027),'362F29')
    _place(SITES, 150)


def _understory():
    batch('can.grove.understory', 48)
    rng = Random(7067)
    # Warm, irregular granules break up the flat earth at eye level.
    soil = ('645044','725A49','533E31','48372B','483B30','5F4837')
    for _ in range(250):
        p = rng.uniform(-1.694,1.694),rng.uniform(-1.401,1.401),.588
        if max(abs(p[0])/1.694, abs(p[1])/1.401)<.68:
            continue
        a = rng.uniform(0,2*pi)
        r = rng.uniform(.013,.061)
        u, v = _ray(a,r), _ray(a+pi*.5,r*.57)
        mid = add(p,_ray(a+.27,r*.24,rng.uniform(.011,.036)))
        kit.cur.add((sub(p,v),add(p,u),add(p,v),sub(p,u),mid),
                    ((0,1,4),(1,2,4),(2,3,4),(3,0,4)),rng.choice(soil),4)
    # Glossy broad leaves near the stems and arched grass around the rim.
    for i in range(110):
        x, y = i%11, i//11
        u = (x-5)*.305 + rng.uniform(-.09,.09)
        v = (y-4.5)*.279 + rng.uniform(-.071,.071)
        if u*u+v*v<.20:
            continue
        grass = (x in (0,10) or y in (0,9)) or rng.random()<.27
        p = (u,v,.583)
        phase = rng.uniform(0,2*pi)
        for j in range(rng.randint(6,9)):
            a = phase + GOLDEN*j
            if grass:
                length = rng.uniform(.21,.52)
                w = _ray(a+pi*.5, rng.uniform(.012,.026))
                tip = add(p, _ray(a, length*.68, length*rng.uniform(.12,.93)))
                b = add(p, _ray(a-.17, length*.101, length*.55))
                c = add(p, _ray(a-.09, length*.357, length*.756))
                kit.cur.add((p,sub(b,w),sub(c,mul(w,.74)),tip,
                             add(c,mul(w,.74)),add(b,w)),
                            ((0,1,5),(5,1,2,4),(2,3,4)),rng.choice(LEAVES[1:]),3)
            else:
                _leaf(p, a, rng.uniform(.29,.48), rng.uniform(.066,.119),
                      rng.uniform(.39,2.47), rng.uniform(-.64,.64),
                      rng.choice(LEAVES[:6]), .22)
    # Curve only the tallest blades at the outer edge. Keep granular detail
    # across the entire insert, including the outermost 10 cm.
    kit.cur.v[:] = [(_turn_in(x,0,1.92,.84), _turn_in(y,0,1.63,.84), z)
                     for x,y,z in kit.cur.v]
    _place(SITES, 48)


def _turn_in(value, centre, halfwidth, start=.68):
    # Curve tips into the light well, avoiding the bridge and glazed shaft.
    s = (value-centre)/halfwidth
    if abs(s)<=start:
        return value
    t = abs(s)-start
    return centre+(value-centre)*(start+t/(1+t/(1-start)))/abs(s)


def _shape_crown():
    kit.cur.v[:] = [(_turn_in(x,.69,1.79), _turn_in(y,.265,2.20), z)
                     for x,y,z in kit.cur.v]


def _spray(p, heading, age, rng, fine):
    """A curved terminal shoot with alternate leaves rooted along the twig."""
    radius = rng.uniform(.28,.60)
    mid = add(p,_ray(heading,radius*.49, rng.uniform(.13,.32)))
    end = add(mid,_ray(heading+rng.uniform(-.33,.33),radius*.51,rng.uniform(-.11,.22)))
    _bough((p,mid,end), (.009,.006,.0018), 3, '5D633A', rng)
    n = rng.randint(10,16)
    side = rng.choice((-1,1))
    shade = min(4,max(1,age+rng.randint(-1,1)))
    for i in range(n):
        f = (i+.8)/n
        at = _along(p, mid, 2*f) if f<.5 else _along(mid, end, 2*f-1)
        side = -side
        a = heading+side*(1.62-f*.86+rng.uniform(-.30,.32))
        length = rng.uniform(.171,.266)*(1-.11*f)
        depth = shade+rng.randint(-1,1)+(1 if f>.6 else 0)
        _leaf(at,a,length,rng.uniform(.198,.271)*length,
              rng.uniform(-.44,.74)-.28*f,rng.uniform(-.82,.82),LEAVES[depth])
    # Finer terminal leaflets are a separate short-range batch.
    fine.append((mid,end,heading,shade))


def _leaders(sites, name, seed):
    rng = Random(seed)
    batch('can.grove.crown.'+name, 120)
    fine = []
    # A tall central stem and three offset, shorter leaders break up the
    # silhouette. Below 2 m the entire trunk stays within the soil insert.
    for i,(length, top, count) in enumerate(((9.62, (.64,.17),8),
                                             (8.22, (1.37,-.65),6),
                                             (7.47, (.20,1.30),5),
                                             (5.51, (-.32,-.59),4))):
        angle = i*GOLDEN+seed*.51
        a = _ray(angle,.25)
        height = length + rng.uniform(-.42,.42)
        top = (top[0]+rng.uniform(-.24,.24),top[1]+rng.uniform(-.23,.23),height)
        root = add((.08,.07,.578),a)
        bend = rng.random()*pi*2
        path = []
        for j in range(11):
            t = j*.1
            p = _along(root,top,t)
            dev = (.106*sin(2*pi*t)+.096*sin(3*pi*t)) + .08*t
            path.append(add(p,_ray(bend+.25*j,dev)))
        r = (.123,.095,.079,.075)[i]
        _bough(path,[r*k for k in (1.55,1,.93,.80,.72,.63,.51,.42,.31,.22,.10)],
               9 if i==0 else 7,BARK[i+1],rng)
        for j in range(4):
            a = angle+j*1.57+rng.uniform(-.26,.26)
            p = _along(path[0],path[1],.36)
            _bough((p,add(root,_ray(a,.2,.119)),add(root,_ray(a,.54,.02))),
                   (.057,.076,.022),6,BARK[i+1],rng)
        rotation = rng.random()*pi*2
        for j in range(count):
            f = (j+.35)/count
            limb = 3.4+5.9*f
            index = int(limb)
            start = _along(path[index],path[index+1],limb-index)
            a = rotation+j*GOLDEN+rng.uniform(-.25,.25)
            r = rng.uniform(.86,1.35)*(1-.56*f*f)
            collar = add(start, _ray(a,r*.31,rng.uniform(.20,.49)))
            knot = add(collar, _ray(a+rng.uniform(-.23,.23),r*.56,rng.uniform(.36,.85)))
            tip = add(knot, _ray(a+rng.uniform(-.51,.51),r*.13,rng.uniform(.16,.51)))
            _bough((start,collar,knot,tip), (.046-.021*f,.033-.014*f,.021,.009),
                   5,BARK[rng.randint(0,3)],rng)
            age = 2+int(f>.44)+int(i==0 and f>.73)
            for k in range(3):
                u = _along(collar, knot, .43+k*.24)
                theta = a+(k-1)*1.72+rng.uniform(-.33,.33)
                end = add(u,_ray(theta,rng.uniform(.20,.44),rng.uniform(.04,.36)))
                _bough((u,end),(.017,.006),4,BARK[1],rng)
                _spray(end,theta+.85,age,rng,fine)
                _spray(end,theta-.76,age,rng,fine)
            _spray(tip,a,age+1,rng,fine)
        for j in range(4):
            root = _along(path[-2], path[-1], (j+1)*.25)
            _spray(root,angle+j*1.53,4,rng,fine)
    _shape_crown()
    _place(sites,120)
    batch('can.grove.tips.'+name, 29)
    for mid,end,heading,shade in fine:
        for j in range(2):
            at = _along(mid,end,.76+j*.24)
            _leaf(at,heading+1.88*j,rng.uniform(.088,.162),rng.uniform(.017,.03),
                  rng.uniform(.29,1.15),rng.uniform(-.64,.64),LEAVES[shade+rng.randint(0,3)])
    _shape_crown()
    _place(sites,29)


def tree():
    _well()
    _understory()
    _leaders((0,-4,4),'a',20508)
    _leaders((2,-2,5),'b',4106)
