"""NASA's articulated chibi sleeves and hands, in bind-space metres.

The supplied seven-view model sheet and close-up define the thick
knit, rounded fist and pocket gesture. Assets/Source/Character/NASA.webp
(rows 0–3) supplies the motion references. Hidden surfaces are sculpted.
Modelled folds and finger gaps let occlusion and highlights follow the pose.
"""

from math import cos, exp, sin, tau

from mesh import add, cross, dot, lerp, mul, sub, unit


def _ease(a, b, x):
    t = max(0.0, min(1.0, (x-a)/(b-a)))
    return t*t*(3-2*t)


def _soft(d, width):
    return exp(-(d/width)**2)


# Rest pivots shared with Rig.hpp. Work on the right arm, then reflect
# both the positions and triangle winding for the left arm.
_SHOULDER = (.119, .000, .629)
_ELBOW = (.153, .000, .489)
_WRIST = (.149, .040, .363)
_KNUCKLE = (.151, .063, .285)
_TOP = unit(sub(_ELBOW, _SHOULDER))
_LOWER = unit(sub(_WRIST, _ELBOW))
_ELBOW_AT = dot(sub(_ELBOW, _SHOULDER), _TOP)


def _reflect(p, sign):
    return (sign*p[0], p[1], p[2])


def _arm_frame(s):
    # Integrate the changing tangent through an elbow fillet. A naive
    # sweep with a kink would intersect itself inside the bend.
    d = .049
    q = s-_ELBOW_AT
    if q < -d:
        pos = add(_SHOULDER, mul(_TOP, s))
        direction = _TOP
    elif q > d:
        pos = add(_ELBOW, mul(_LOWER, q))
        direction = _LOWER
    else:
        a = (q+d)/(2*d)
        pos = add(add(_SHOULDER, mul(_TOP, s)), mul(sub(_LOWER, _TOP), d*a*a))
        direction = unit(lerp(_TOP, _LOWER, a))
    front = unit(cross((1., 0., 0.), direction))
    outward = cross(direction, front)
    return pos, outward, front


# Fleece pattern in millimetres before fitting to the short arm.
# Length, crosswise radius and front-to-back radius. The last rows
# wrap around the cuff and turn into the inside of the sleeve.
_SLEEVE = (
    (-18, 0, 0), (-17, 19, 22), (-15, 31, 39),
    (-10, 41, 50), (-3, 48, 56), (6, 52, 59),
    (18, 54, 61), (34, 55, 61), (51, 55, 60),
    (73, 55, 60), (94, 55, 59), (115, 54, 58),
    (135, 54, 57), (155, 53, 56), (176, 53, 56),
    (196, 52, 55), (219, 52, 55), (233, 52, 55),
    (247, 52, 55), (260, 52, 54), (271, 51, 54),
    (283, 51, 53), (295, 51, 53), (310, 50, 52),
    (332, 50, 52), (357, 49, 51), (383, 48, 50),
    (401, 47, 49), (416, 46, 48), (428, 47, 49),
    (436, 48, 50), (445, 47, 49), (453, 44, 46),
    (458, 41, 43), (461, 38, 40), (462, 37, 39),
    (463, 37, 39), (465, 37, 39), (469, 37, 39),
    (496, 36, 38), (503, 36, 38), (507, 35, 37),
    (509, 34, 36), (510, 30, 33), (508, 27, 30),
    (504, 27, 30), (480, 27, 30), (475, 0, 0),
)


def _sleeve(m, sign, upper):
    count = 48
    rows, weights = [], []
    for dist, width, depth in _SLEEVE:
        s, rx, ry = dist*.001, width*.000817, depth*.00086
        centre, outer, front = _arm_frame(.546*s + .001*_ease(.447, .51, s))
        row, skin = [], []
        for j in range(count):
            a = j*tau/count
            u, v = cos(a), sin(a)
            inner = (1-u)*.5
            # A triangular pinch beneath the shoulder. Two smaller
            # diagonal folds fan out of the elbow on the compression side.
            pinch = _soft(u+.18+2.1*(s-.045), .115)*_soft(s-.117,.065)*max(0.,v)
            bend = max(0., -.35*u+.80*v+.26)
            fold = bend*_soft(s-.265-.022*u, .013)
            fold += .65*bend*_soft(s-.230+.027*u, .014)
            # Loose fleece gathers at the wrist and turns over the
            # ribbed cuff. Keep the underarm narrow against the torso.
            rear = max(0., -v)*_soft(u, .63)
            fold += .42*rear*_soft(s-.221-.022*u, .019)
            fold += .33*rear*_soft(s-.433-.016*u, .012)
            pleat = _soft(s-.430-.009*v, .026)*_ease(.461, .446, s)
            wave = .0016*sin(7*a + sign*.4 + 15*s) + .0009*sin(4*a - 9*s)
            rib = .00035*(.5+.5*cos(a*24)) if dist in (469,496,503) else 0.
            seam = .0007*_soft(s-.462, .0019)
            d = pleat*wave + rib - .0025*pinch - seam
            fullness = .002*_ease(.0, .12, s) + .010*_ease(.155, .365, s)
            fullness *= 1.-.22*_ease(.450, .47, s)
            if sign < 0:
                # The relaxed side gathers extra fleece above the pocket.
                fullness += .0026*_soft(s-.331, .134)*_ease(.466, .425, s)*_ease(-.2, .7, u)
            # The outer roll rounds over a thick inner facing.
            # Roll the facing onto the wrist. Only the rounded lip
            # should show between the sleeve surface and the skin.
            if dist == 510:
                fullness -= 0.0030
            elif dist == 508:
                fullness = 0.0025
            elif dist in (504, 480):
                fullness = 0.
            underarm = _ease(.55, -.84, u)*_ease(.15, .35, s)
            allowance = fullness*(1.-.76*_ease(.472,.424,s)*underarm)
            # A flattened contact patch faces the broad welt at the hip.
            bevel = .0072*_soft(s-.454,.080)*_soft(v+.18,.72)*_ease(-.28,-.83,u)
            bevel *= 1. if sign>0 else .3+.7*_ease(.485,.441,s)
            allowance -= bevel
            allowance += 0.0036*_ease(.004,.112,s)*_ease(.262,.138,s)
            allowance += 0.0026*_ease(.106,.252,s)*_ease(.357,.262,s)*_ease(-.85,.37,.48*u-.92*v)
            p = add(centre, mul(outer, u*(rx + allowance + d - .0026*fold)))
            p = add(p, mul(front, v*(ry + allowance + d - .0048*fold)))
            # The cap slopes away from the hood, with a smaller radius
            # at its crown than around the armhole.
            p = p if rx else centre
            drop = (.005 + .51*(p[0]-.117))*_ease(.167, .002, s)
            row.append(_reflect((p[0], p[1], p[2]-drop), sign))

            # Widen the blend on the inside of the crook. The same blend
            # all round the elbow would fold the inside through itself.
            # Ease the back of the cap into the chest over a longer
            # length so the seam will not buckle on a full backswing.
            chest = .70*_ease(.200, -.017, s)*(1-.27*(1-inner)*_ease(-.017, .048, s))
            q = max(0., min(1., (s-.057)/.415))
            crease = 1.36*q - .36*q*q*(3-2*q)
            forearm = _ease(.125, .406, s)
            forearm += (crease-forearm)*_ease(-.90, .45, v-.27*u)
            hand = (.23 if sign > 0 else .41)*_ease(.438,.505,s)
            skin.append({2: chest, upper: 1-chest-forearm,
                         upper+1: forearm-hand, upper+2: hand})
        rows.append(row)
        weights.append(skin)
    m.grid(rows, '#f6f3fa', lambda i,j,p: weights[i][j],
           wrap=True, flip=sign > 0, rough=.86)


def _smooth_hand(points, faces):
    """One Catmull–Clark step, including joint weights and creases."""
    def blend(tuples):
        n = len(tuples)
        return tuple(sum(a)/n for a in zip(*tuples))

    edge_faces = {}
    vertex_faces = [[] for _ in points]
    neighbours = [[] for _ in points]
    centres = [blend([points[k] for k in face]) for face in faces]
    for i, face in enumerate(faces):
        for a, b in zip(face, face[1:]+face[:1]):
            vertex_faces[a].append(i)
            neighbours[a].append(b)
            edge_faces.setdefault((min(a,b), max(a,b)), []).append(i)
    refined = []
    for p, rings, adj in zip(points, vertex_faces, neighbours):
        n = len(rings)
        around = blend([centres[k] for k in rings])
        one_ring = blend([points[k] for k in adj])
        refined.append(tuple(((n-2)*x + f + q)/n for x,f,q in zip(p, around, one_ring)))
    offset = len(refined)
    refined.extend(centres)
    mids = {}
    for (a,b), (i,j) in edge_faces.items():
        mids[a,b] = mids[b,a] = len(refined)
        refined.append(blend([points[a], points[b], centres[i], centres[j]]))
    quads = []
    for i, face in enumerate(faces):
        for j, a in enumerate(face):
            quads.append((a, mids[a,face[(j+1)%len(face)]], offset+i, mids[a,face[j-1]]))
    return refined, quads


def _hand(m, sign, joint):
    # The four fingers share the movement of the knuckles, then
    # fan into separate fingertips. The thumb grows out of the palm
    # saddle and bends over the index and middle fingers.
    # The control cage uses millimetres along dorsal, radial and distal
    # axes. world() then fits it to the narrower wrist and palm.
    points, faces = [], []
    def vertex(x,y,z,fingers=0.,thumb=0.):
        points.append((x,y,z,fingers,thumb))
        return len(points)-1

    def bridge(first, second, skip=()):
        for j in range(len(first)):
            if j not in skip:
                k=(j+1)%len(first)
                faces.append((first[j], first[k], second[k], second[j]))

    limits = (-52,-31,-5,24,51)
    levels = (0.,.128,.295,.5,.705,.872)
    samples = [a+(b-a)*k for a,b in zip(limits,limits[1:]) for k in levels]
    samples.append(limits[-1])
    last = len(samples)-1
    edge = ([(1,v) for v in range(last+1)] + [(0,last)] +
            [(-1,v) for v in range(last,-1,-1)] + [(0,0)])
    palm = []
    for z, rx, ry, bias in (
            (-29, 32, 36, 0), (-14, 39, 44, 0),
            (0, 39, 45, 0), (10, 39, 46, 0),
            (26, 40, 49, 1), (43, 39, 51, 3)):
        ring = {}
        for u,v in edge:
            if z == 26 and u == 0 and v == last:
                continue
            y = samples[v]
            t = y/52
            x = bias + u*rx*(1-.25*t*t-.24*t**4)
            x += .9*_ease(5,43,z)*cos((v-3)*tau/6)
            h = z - (7*max(0.,-t)**2 + max(0.,t)**2)*_ease(10,43,z)
            ring[u,v] = vertex(x,t*ry*(1-.065*abs(t)**5*abs(u)),h,
                                .08*_ease(23,43,z))
        if palm:
            prev = [palm[-1].get(k) for k in edge]
            bridge(prev, [ring.get(k) for k in edge], (last,last+1) if z in (26,43) else ())
        else:
            faces.append(tuple(reversed(list(ring.values()))))
        palm.append(ring)

    # Trace the dorsal plane over the first row of knuckles to the PIP
    # bends and return the distal pads into the heel of the palm.
    ridge = (
        # dorsal position, height, depth of groove, curl influence
        (43, 53, .7, .14), (42, 64, 1.3, .28), (39, 74, 2.3, .49),
        (34, 81, 3.2, .66), (26, 87, 3.8, .77), (17, 91, 4.6, .83),
        (8, 93, 5.3, .90), (0, 94, 5.5, .95), (-8, 94, 5.6, .99),
        (-17, 93, 5.5, 1.), (-25, 89, 5.1, 1.), (-33, 83, 4.8, 1.),
        (-38, 75, 4.8, .96), (-40, 67, 4.6, .90), (-40, 59, 3.7, .77),
        (-37, 52, 2.5, .55), (-32, 48, 1.9, .31),
    )
    rows = [[palm[-1][1,j] for j in range(last+1)]]
    for i,(x,z,depth,bend) in enumerate(ridge):
        row = []
        for j,y in enumerate(samples):
            # Pinky tucked in, middle knuckle forward. The ring and
            # index pads meet the thumb at slightly different heights.
            t = y/52
            sep = (1.,.19,.03,0.,.03,.19)[j%6] if 0<j<last else 0.
            swell = (1.-cos(tau*j/6))*.5
            crest = _ease(37,71,z)
            pitch = 2.5 - 11.5*max(0.,-t)**1.5 - 5*max(0.,t)**2
            pinch = .68*sep*depth
            dorsal = x*(1-.22*t*t-.12*t**6)
            dorsal += (1.2*swell-pinch)*max(-1.,min(1.,x/25))
            # Curl the little finger into the palm just ahead of
            # the ring finger, exposing both tips in the rear view.
            tuck = _ease(.24, 1., -t)
            dorsal -= 8.5*tuck*crest
            # Retain some curl when the palm relaxes. From the front
            # the fingertips still need to read as individual round pads.
            flex = bend*(.75 - .08*tuck)
            height = z + pitch*(.36+.64*crest)
            height += crest*(2.2*swell-pinch - 7*abs(t)**6)
            radial = y*(1-.07*t**6 + .064*_ease(3,9,9-abs(i-8))) - 2.2*crest
            row.append(vertex(dorsal,radial,height,flex))
        rows.append(row)
    rows.append([palm[-1][-1,j] for j in range(last+1)])
    # Open three tapering clefts between the fingers. Each returns
    # onto the palm at the web and has two rounded inner surfaces.
    right = [list(row) for row in rows]
    for j in (6,12,18):
        for i in range(4,15):
            a = rows[i][j]
            x,y,z,bend,thumb = points[a]
            gap = _ease(6,0,abs(i-9))
            pad = .47+1.91*gap
            for side in (-1,1):
                sample = (x, y+side*pad, z, bend, thumb)
                if side < 0:
                    points[a] = sample
                else:
                    right[i][j] = vertex(*sample)
        web = None
        for side, strip in ((-1,rows),(1,right)):
            for k in range(3,9):
                a,b = strip[k][j],strip[18-k][j]
                if k == 3 and web is not None:
                    prev = web
                    continue
                def inner(t):
                    x,y,z,bend,_ = [u+(v-u)*t for u,v in zip(points[a],points[b])]
                    gap = _ease(3,8,k)
                    return vertex(x,y-side*.58*gap,z-1.5,bend)
                path = [a,inner(.25),inner(.5),inner(.75),b]
                if k == 3:
                    web = path
                else:
                    for u,v,c,d in zip(prev,prev[1:],path,path[1:]):
                        faces.append((u,v,d,c) if side<0 else (c,d,v,u))
                prev = path
            tip = strip[9][j]
            for u,v in zip(prev,prev[1:]):
                faces.append((u,v,tip) if side<0 else (v,u,tip))
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        for j in range(last):
            faces.append((right[i][j],a[j+1],b[j+1],right[i+1][j]))
    for j in (0,last):
        def cap(face):
            faces.append(face if j==0 else face[::-1])
        centre = palm[-1][0,j]
        outward = 1 if j==last else -1
        for k in range(1,9):
            a,b = rows[k][j],rows[-k-1][j]
            x,y,z,bend,_ = [(u+v)*.5 for u,v in zip(points[a],points[b])]
            thru = vertex(x,y+outward*(2.4+1.2*sin(k*tau/16)),z-.3,bend)
            cap((rows[k-1][j],a,thru,centre))
            cap((centre,thru,b,rows[-k][j]))
            centre=thru
        cap((rows[8][j],rows[9][j],rows[10][j],centre))

    # Voluminous thenar pad, flexed thumb and rounded end across the
    # index and middle proximal phalanges.
    ring = [palm[3][1,last], palm[3][0,last], palm[3][-1,last], palm[4][-1,last],
            palm[5][-1,last], palm[5][0,last], palm[5][1,last], palm[4][1,last]]
    outline = ((1,-1),(0,-1),(-1,-1),(-1,0),(-1,1),(0,1),(1,1),(1,0))
    for x,y,z,angle,rx,rz,bend in (
            (-1,53,27,0,19,19,.07), (-9,57,30,24,23,21,.20),
            (-23,56,36,63,25,23,.38), (-36,54,48,94,23,22,.55),
            (-45,48,57,116,21,21,.72), (-49,38,64,141,17,17,.87),
            (-54,25,69,165,16,16,.96), (-56,12,72,180,19,19,1.),
            (-56,0,71,193,17,17,1.), (-55,-9,69,201,10,10,1.)):
        new = []
        for u,v in outline:
            norm = .75 if u and v else 1.
            r = rx*u*norm*(.79 if u<0 else 1.)
            new.append(vertex(x+r*cos(tau*angle/360), y+r*sin(tau*angle/360),
                              z+rz*v*norm, 0., bend))
        bridge(ring,new)
        ring = new
    faces.append(tuple(ring))

    points, faces = _smooth_hand(points,faces)
    down = unit(sub(_KNUCKLE, _WRIST))
    front = unit(cross((1., 0., 0.), down))
    back = cross(down, front)
    def world(p):
        # A broad wrist narrows into the knuckles, and each pad
        # turns in slightly near the end of the fingers.
        tip = _ease(43., 96., p[2])
        width = 1. - .22*_ease(-14., 43., p[2]) + .09*tip
        x = .68*p[0]*width - 2.4*tip*tip
        # About half a millimetre of compression where the ribbing
        # sits on the wrist keeps the skin behind the rolled outer lip.
        cuff = 1. - .026*_soft(p[2]-4., 15.)
        growth = _ease(2., 43., p[2])
        radial = add(mul(back, (.98+.240*growth)*x), mul(front, (.555+.112*growth)*p[1]))
        offset = add(mul(radial, cuff), mul(down, .888*p[2] - 5.9*tip))
        # Round out the raised fist around the base of its palm. The
        # compression inside the cuff and pocket-side hand stay unchanged.
        if sign > 0:
            mass = .073*_ease(5., 34., p[2])
            offset = add(offset, mul(sub(offset, mul(down, 24.)), mass))
        return _reflect(add(_WRIST,mul(offset,.001)),sign)
    verts = [world(p) for p in points]
    normals = [(0.,0.,0.)]*len(points)
    triangles = []
    for a,b,c,d in faces:
        for f in ((a,b,c),(a,c,d)):
            i,j,k = f[::-1] if sign>0 else f
            n = cross(sub(verts[j],verts[i]),sub(verts[k],verts[i]))
            for u in f:
                normals[u] = add(normals[u],n)
            triangles.append((i,j,k))
    refs = []
    fingers = 44 if sign>0 else 45
    for p,n,local in zip(verts,normals,points):
        f,t = local[3:5]
        # Ease the palm into the forearm under the cuff, leaving the
        # knuckle and thumb pivots independent of the sleeve.
        base = .75*_ease(52., 0., local[2])*(1-f-t)
        weights = {joint-1:base, joint:1-f-t-base, fingers:f, fingers+2:t}
        refs.append(m.vertex(p,n,'#f8dcc8',weights,1,rough=.72))
    for i,j,k in triangles:
        m.tri(refs[i],refs[j],refs[k])


def build(m):
    for sign, upper in ((1, 13), (-1, 16)):
        _sleeve(m, sign, upper)
        _hand(m, sign, upper+2)
