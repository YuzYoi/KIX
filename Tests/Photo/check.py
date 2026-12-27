"""Offline checks of identifiable features against local reference photos.

Uses the packaged mesh coordinates. Hall and north views assume vertical
correction and a shifted principal point. JATA's wide-angle bridge view uses
two measured vanishing points. All assume square pixels and eye height 1.65 m.
No focal EXIF and no independent survey are available. A small image residual is
only a local consistency check. Do not use it to imply as-built dimensional accuracy.
Run from any directory. Add --overlay for a local, unbundled visual comparison.
--require-hall checks the L/R lower chord and Y bearings only. The three
diffuser ends were used to tune the model and are shown as regressions.
--require-north separately guards the four north-view support regressions.
For staggered Canyon decks, verify the two sets of modeled crossings directly.
Keep the old stacked-deck readings visible without fitting a fictitious camera.
"""
from itertools import product
from pathlib import Path
from typing import NamedTuple
import argparse
import html
import json
import os
from urllib.parse import quote
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
WIDTH = {'nkh_6': 960, 'daas01': 768, 'jata': 600, 'nkh_3':1200}
HEIGHT = {'nkh_6': 640, 'daas01': 1024, 'jata': 400, 'nkh_3':600}
EYE = 1.65
LIMIT = .03
SILK = 'diffuser regression'
SUPPORT = 'north support regression'
CAMERA_ONLY = 'camera-only check'
HALL_HOLDOUTS = {f'{s}{i}' for s in 'LR' for i in range(2,11,2)} | {f'Y{i}' for i in range(1,5)}
ROLES = {'control':'相机配准','held out':'结构留出',SILK:'膜端回归',
         SUPPORT:'北向支承回归',CAMERA_ONLY:'相机留出，几何待验',
         'uncertain bridge identity':'远桥编号待核','screen design reference':'玻璃屏估高',
         'same-source fascia':'站厅色带同源诊断',
         'S1 web sequence (diagnostic)':'第一排腹杆回归','S2 web sequence (diagnostic)':'第二排腹杆回归'}
# Read manually from the original 960x640 image, in pixels from the top left.
# The centers of V joints are estimated to within several pixels. The first
# visible V is associated with y=16.2 m. Only even indices fit the camera.
LEFT = [(61,198),(156,252),(213,284),(257,304),(285,320),
        (309,335),(328,346),(343,355),(355,366),(366,378)]
RIGHT = [(911,192),(811,246),(754,281),(712,307),(682,321),
         (658,337),(638,351),(621,360),(608,372),(597,383)]

# daas01, 768x1024. Starting at the first complete splayed support visible
# over the glazed shafts, count every lower-chord collar towards the north.
# The foreground truss with no visible leg is excluded. Centers ±3–5 px.
# S1/S3 fit the camera, S2/S4/S5/S6 never enter the fit. The absolute truss
# number is unknown, so evaluate both phases of the alternating supports.
NORTH = [(617,307),(522,343),(476,358),(450,369),(432,376),(421,382)]
NORTH_VP = (345.,408.)  # same estimate as in the historical bridge test
BRIDGE_MARKS = {'4F':(171,441),'2F':(171,675),'B4':(171,464),'B2':(171,698),
                'G4':(171,395),'G2':(171,630),'D1?':(270,602),'D2?':(288,504)}
# Count visible V centers strictly left of S1 and S2. The first row also
# supplies an interval in candidate_axes. Do not count it as a blind test.
WEB = [[(512,314),(406,319),(300,325),(193,329),(87,330)],
       [(451,348),(384,351),(315,353),(249,356),(180,357),(113,356)]]

# JATA_2021 p.19, right photo at original embedded resolution, not slide
# pixels. Two floor/glass seams, two green rails and four upright posts.
RAILS = [(145,399,271,292),(470,399,332,292),(0,372,230,298),(599,365,360,292)]
POSTS = [(81,399,130,231),(540,399,482,225),(182,369,201,248),(427,366,408,245)]
FRONT = [(302,225),(116,226),(514,221),(302,250)]  # center, left, right, far


class Mesh:
    def __init__(self, folder):
        self.manifest = json.loads((folder / 'KIX.json').read_text())
        with (folder / 'KIX.mesh').open('rb') as f:
            self.vertices = np.fromfile(f, dtype='3f,4i1,4u1,2f2',
                                        count=self.manifest['vertices'])
            self.indices = np.fromfile(f, dtype='<u4')

    def group(self, name, glass=False):
        matches = [g for g in self.manifest['surfaces'] if g['name']==name and g['glass']==glass]
        if len(matches)!=1 or not matches[0]['instances']:
            raise ValueError(f'Expected one populated {name} surface (glass={glass}), got {len(matches)}')
        return matches[0]

    def part(self, name, offset=0, kind=None, *, glass=False):
        group = self.group(name,glass)
        pos = np.array(group['instances'])[:, :3]
        delta = pos[np.argmin(np.abs(pos[:,0]-offset))]
        if abs(delta[0]-offset)>.01:
            raise ValueError(f'Missing instance of {name} at {offset}')
        indices = self.indices[group['first']:group['first']+group['count']]
        data = self.vertices[np.unique(indices)]
        if kind is not None:
            # The upper bits encode an artwork bank or a finish, even
            # for a single material. Match the same four bits as the shader.
            data = data[(data['f1'][:,3] & 15) == kind]
        return (data['f0']+delta)[:,[0,2,1]]*[1,-1,1]


def ring(points, x, y, radius):
    """Center of a ring of symmetrical tube vertices at a truss node."""
    pick = points[(abs(points[:,0]-x)<radius) & (abs(points[:,1]-y)<radius)]
    if not len(pick):
        raise ValueError(f'Missing truss ring near ({x}, {y})')
    # Cross-purlins also pass through the same plan coordinates at the bearings.
    # Keep the lower, independent ring and exclude all upper purlin vertices.
    pick = pick[pick[:,2] <= pick[:,2].min()+2*radius]
    return (pick.max(axis=0)+pick.min(axis=0))*.5


def hall_fit(mesh):
    """One source of truth for the photo check and the real Metal rephotograph."""
    controls, checks, regressions = [], [], []
    for side, readings, name in [(0,LEFT,'L'), (14.4,RIGHT,'R')]:
        p = mesh.part('Main truss',side,1)
        for i,uv in enumerate(readings):
            node = ring(p,side,16.2+3.6*i,.10)
            (controls if i%2==0 else checks).append((name+str(i+1),node,uv))

    # Two pairs of splayed bearings separate from the camera V joints.
    for i, uv in enumerate([(260,469),(400,469),(560,469),(700,468)]):
        x = (i-1)*14.4
        p = mesh.part('Main truss',x,1)
        checks.append(('Y'+str(i+1),ring(p,x,75.6,.36),uv))
    # Day7 adjusted the diffuser width and drop from the same photograph.
    # Preserve S1–S3 for regression, including when auditing earlier meshes.
    silk = mesh.part('Silk diffusers',0,9)
    last = silk[np.abs(silk[:,1]-silk[:,1].max())<.001]
    last = last[last[:,0].argsort()]
    for i, (point, uv) in enumerate(zip([last[0],last[len(last)//2],last[-1]],
                                       [(448,481),(481,476),(509,481)])):
        regressions.append(('S'+str(i+1),point,uv))

    # At a fixed camera y, jointly solve focal length, f*cameraX and the
    # principal point by linear least squares. Refine y on a bounded grid.
    xyz = np.array([pt for _,pt,_ in controls])
    observed = np.array([uv for _,_,uv in controls]).flatten()
    x,y,z = xyz.T
    def fit(cy):
        d = y-cy
        model = np.zeros((len(observed),4))
        model[::2,0], model[1::2,0] = x/d, (EYE-z)/d
        model[::2,1], model[::2,2], model[1::2,3] = -1/d, 1., 1.
        params = np.linalg.lstsq(model,observed,rcond=None)[0]
        return np.linalg.norm(model@params-observed), cy, params
    lo,hi = 0.,10.
    for _ in range(3):
        _,cy,(f,fx,u,v) = min(fit(t) for t in np.linspace(lo,hi,101))
        step = (hi-lo)/100
        lo,hi = cy-step,cy+step
    return controls,checks,regressions,(fx/f,cy,EYE,f,u,v)


def hall(mesh):
    controls,checks,regressions,(cx,cy,cz,f,u,v) = hall_fit(mesh)
    def project(pt):
        x,y,z = pt
        return np.array([u+f*(x-cx)/(y-cy), v+f*(cz-z)/(y-cy)])
    print(f'nkh_6    +Y  eye ({cx:.3f}, {cy:.3f}, {cz})   f {f:.1f} px   center ({u:.1f}, {v:.1f})')
    return evaluate(controls,checks,project,'nkh_6',[(SILK,regressions)])


class Crossing(NamedTuple):
    floor: str
    x: float
    start: float
    end: float
    z: float
    width: float
    depth: float
    clear: float
    height: float

    @property
    def photo_ratio(self):
        v = BRIDGE_MARKS[self.floor][1]
        return (v-BRIDGE_MARKS['G'+self.floor[0]][1])/(BRIDGE_MARKS['B'+self.floor[0]][1]-v)


# Independent model regression in metres. These dimensions describe the approved
# scene layout, not measurements inferred from the historical photographs.
DECKS = {
    '2F': ((-122.4,-79.2,-64.8,-7.2,7.2,64.8,79.2,122.4), -20.01,-.8,-11.7,1.131),
    '4F': ((-129.6,-72.,-14.4,14.4,72.,129.6), -17.1,-3.33500555,0.,2.28),
}


def crossings(mesh):
    """Verify all instances, not just the closest bridge or its bounding box."""
    split = {'Canyon links '+floor for floor in DECKS}
    names = {g['name'] for g in mesh.manifest['surfaces']} & (split | {'Canyon links'})
    if names=={'Canyon links'}:
        return ()  # Older snapshots share one prototype across the two levels.
    if names!=split:
        raise ValueError(f'Incomplete or mixed Canyon links layout: {sorted(names)}')
    walks = np.asarray(mesh.manifest['walk'])
    measured = []
    for floor,(axes,y0,y1,z,cap) in DECKS.items():
        name = 'Canyon links '+floor
        offsets = sorted(i[0] for i in mesh.group(name)['instances'])
        panes = sorted(i[0] for i in mesh.group(name,True)['instances'])
        if len(offsets)!=len(axes) or len(panes)!=len(axes):
            raise ValueError(f'{name}: expected {len(axes)} opaque and glass instances')
        for x,dx,gx in zip(axes,offsets,panes):
            # Locate every corner within 2 mm, including the inner edges of
            # both metal caps. A missing end cannot pass via the other side.
            def corners(label,points,xs,ys,zs):
                want = np.array(list(product(xs,ys,zs)))
                got = np.unique(points,axis=0)
                if got.shape!=want.shape or not np.allclose(got,want,atol=.002,rtol=0):
                    raise ValueError(f'{name} at X={x}: unexpected {label} corners')
                return got.min(axis=0),got.max(axis=0)
            edges = (x-2.30,x+2.30)
            lo,hi = corners('tile',mesh.part(name,dx,4),edges,(y0,y1),(z-.046,z))
            base,_ = corners('fascia',mesh.part(name,dx,6),edges,(y0,y1),(z-1.126,z-.046))
            sides = (x-2.20,x+2.20)
            a,b = corners('glass',mesh.part(name,gx,3,glass=True),sides,
                          (y0+.047,y1-.047),(z+.164,z+cap-.023))
            metal = mesh.part(name,dx,1)
            _,top = corners('cap',metal[abs(metal[:,2]-z-cap)<.002],
                            [s+d for s in sides for d in (-.026,.026)],(y0,y1),(z+cap,))
            walk = [a[0],lo[1],b[0],hi[1],hi[2]]
            if np.count_nonzero(np.all(np.abs(walks-walk)<.002,axis=1))!=1:
                raise ValueError(f'{name} at X={x}: walk does not match tile and glass')
            measured.append(Crossing(floor,(lo[0]+hi[0])/2,lo[1],hi[1],hi[2],
                                     hi[0]-lo[0],hi[2]-base[2],b[0]-a[0],top[2]-hi[2]))
    return tuple(measured)


def bridge_stagger(layout):
    return min((abs(a.x-b.x),abs(a.start-b.start)) for a in layout for b in layout if a.floor!=b.floor)


def crossing_summary(layout):
    dx,dy = bridge_stagger(layout)
    print(f'daas01   stacked-deck camera inapplicable: min ΔX {dx:.3f} m, ΔY {dy:.3f} m. '
          'Historical D1? residual 74.51 px (9.70%). Current mesh and walk checked independently.')
    print('North and JATA eyes are relative to a truss. Their projections do not establish walkability.')
    for floor in DECKS:
        decks = [d for d in layout if d.floor==floor]
        d = decks[0]
        axes = ', '.join(f'{deck.x:.1f}' for deck in decks)
        print(f'{floor} × {len(decks)}  X [{axes}]  Y {d.start:.3f} … {d.end:.3f}  '
              f'Z {d.z:.3f} m  deck {d.width:.3f} × {d.end-d.start:.3f} × {d.depth:.3f} m  '
              f'screen span {d.clear:.3f} m, top +{d.height:.3f} m  '
              f'height/depth {d.height/d.depth:.2f} (photo pixels {d.photo_ratio:.2f})')


def canyon(mesh,layout=None):
    if layout is None:
        layout = crossings(mesh)
    if layout:
        crossing_summary(layout)
        return []  # Do not manufacture projections for the historical deck pair.
    # Historical northward view. The nearest pair of bridges is identified,
    # but assignment of the receding 2F bridges is uncertain. Keep their
    # residuals visible as diagnostics. Never treat this as 2026 acceptance.
    def corner(offset, level, bottom=False):
        # Locate the outermost tile edge, even when the deck is recentered
        # on a truss or changes width. Use the actual fascia for its soffit.
        tile = mesh.part('Canyon links',offset,4)
        top = tile[abs(tile[:,2]-level)<.005]
        mouth = top[top[:,1]<=top[:,1].min()+.005]
        lip = mouth[mouth[:,0].argmax()]
        if not bottom:
            return lip
        vertices = mesh.part('Canyon links',offset)
        pts = vertices[(abs(vertices[:,0]-lip[0])<.012) &
                       (abs(vertices[:,1]-lip[1])<.012) &
                       (abs(vertices[:,2]-level)<2)]
        return pts[pts[:,2].argmin()]
    def guard(level):
        # The top of the landside end of the glass screen is visible ~46 px
        # above both decks. Its height was inferred from these readings, so
        # keep it distinct from the independent slab-depth comparisons.
        verts = mesh.part('Canyon links',-28.8)
        lip = corner(-28.8,level)
        pts = verts[(abs(verts[:,0]-lip[0])<.21) & (abs(verts[:,1]-lip[1])<.08) &
                    (verts[:,2]>level+.20) & (verts[:,2]<level+3.)]
        top = pts[pts[:,2] >= pts[:,2].max()-.001]
        return (top.min(axis=0)+top.max(axis=0))*.5
    near4, near2 = corner(-28.8,0), corner(-28.8,-11.7)
    controls = [('4F',near4,BRIDGE_MARKS['4F']),('2F',near2,BRIDGE_MARKS['2F'])]
    checks = [('B4',corner(-28.8,0,True),BRIDGE_MARKS['B4']),
              ('B2',corner(-28.8,-11.7,True),BRIDGE_MARKS['B2'])]
    screens = [('G4',guard(0),BRIDGE_MARKS['G4']),('G2',guard(-11.7),BRIDGE_MARKS['G2'])]
    distant = [('D1?',corner(-57.6,-11.7),BRIDGE_MARKS['D1?']),
               ('D2?',corner(-86.4,-11.7),BRIDGE_MARKS['D2?'])]
    # Preserve the legacy 23.35 m depth, even when the side bridges shift.
    # This fit and the independent roof camera below are different hypotheses.
    cx,u = near4[0]+23.35,NORTH_VP[0]
    scale = (675-441)/(near4[2]-near2[2])
    f = (cx-near4[0])*scale
    cy,v = near4[1]+(u-171)/scale, 441-(EYE-near4[2])*scale
    def project(pt):
        x,y,z = pt
        return np.array([u+f*(y-cy)/(cx-x), v+f*(EYE-z)/(cx-x)])
    print(f'daas01   -X  eye ({cx:.3f}, {cy:.3f}, {EYE})   f {f:.1f} px   center ({u:.1f}, {v:.1f})')
    return evaluate(controls, [], project, 'daas01',
                    [(CAMERA_ONLY,checks),('screen design reference',screens), ('uncertain bridge identity',distant)])


def station_part(mesh,name,kind):
    instances = mesh.group(name)['instances']
    if len(instances)!=1:
        raise ValueError(f'Ambiguous gate-side instance of {name}')
    return mesh.part(name,instances[0][0],kind)


def jr_fascia(mesh):
    # This is now a fixed fascia with backlit lettering (kind 15). LCD
    # vertices belong to fare gates and the small timetable behind the line.
    signs = station_part(mesh,'station.gates.jr',15)
    if not len(signs):
        raise ValueError('Missing JR fascia in station.gates.jr')
    face = signs[signs[:,0] > signs[:,0].max()-.001]
    if len(face) != 4 or np.ptp(face[:,1]) < 12 or not .35 < np.ptp(face[:,2]) < 1:
        raise ValueError('Expected four corners of a full-width JR fascia')
    return face[np.lexsort((-face[:,2],face[:,1]))]


def station_columns(mesh):
    """Recover the columns from their concentric foot rings, not the fascia."""
    # Gate hardware is a coarse search window only. Read both column centers
    # and their heights from station.interior, so the gate line can move.
    gate = station_part(mesh,'station.gates.jr',1)
    if not len(gate):
        raise ValueError('Missing JR gate hardware')
    p = station_part(mesh,'station.interior',1)
    feet = p[(abs(p[:,0]-gate[:,0].max())<2) & (abs(p[:,2]-gate[:,2].min())<.001)]
    columns = []
    for y,window in [(gate[:,1].min(),3.),(gate[:,1].max(),1.)]:
        foot = np.unique(feet[abs(feet[:,1]-y)<window],axis=0)
        if not len(foot):
            raise ValueError(f'Missing station column near Y={y:.2f}')
        center = (foot.min(axis=0)+foot.max(axis=0))*.5
        radii = np.linalg.norm(foot[:,:2]-center[:2],axis=1)
        if any(np.count_nonzero(abs(radii-r)<.002)<12 for r in (.440,.454)):
            raise ValueError(f'Missing station column foot rings near Y={y:.2f}')
        part = p[(abs(p[:,0]-center[0])<.52) & (abs(p[:,1]-center[1])<.52)]
        lo,hi = part.min(axis=0),part.max(axis=0)
        if hi[2]-lo[2]<4 or np.max(abs((hi[:2]+lo[:2])*.5-center[:2]))>.002:
            raise ValueError(f'Incomplete station column near Y={y:.2f}')
        columns.append((*center[:2],lo[2],hi[2]))
    return columns


def station(mesh):
    """Same-source oblique station diagnostic, never an independent pass.

    Pair the end and split columns on the gate side. Their spacing is an
    assumption in station.py, so a residual alone cannot locate the error.
    """
    controls = []
    readings = [((42,384),(44,188)),((273,414),(284,84))]
    for i,((x,y,lo,hi),(base,top)) in enumerate(zip(station_columns(mesh),readings)):
        controls += [(f'P{i+1}b',(x,y,lo),base),(f'P{i+1}t',(x,y,hi),top)]
    # Upright camera, principal X at mid-frame. Derive the two depths from
    # the apparent column heights. Solve yaw from the receding gate line.
    xyz = np.array([pt for _,pt,_ in controls])
    uv = np.array([pt for _,_,pt in controls])
    s1,s2 = (uv[::2,1]-uv[1::2,1])/(xyz[1::2,2]-xyz[::2,2])
    u1,u2 = (uv[::2,0]+uv[1::2,0])*.5
    vanishing_x = (u1*s2-u2*s1)/(s2-s1)
    u = WIDTH['nkh_3']*.5
    ratio = (1/s1-1/s2)/(xyz[2,1]-xyz[0,1])
    cosine = (u-vanishing_x)*ratio
    if not 0<cosine<1:
        raise ValueError('Station columns inconsistent with an upright view')
    sine = np.sqrt(1-cosine*cosine)
    f = sine/ratio
    cx = xyz[2,0]+(u2-vanishing_x)*sine/s2
    cy = xyz[2,1]+(f/s2-cosine*(cx-xyz[2,0]))/sine
    cz = xyz[2,2]+EYE
    v = np.mean(uv[::2,1]-EYE*np.array([s1,s2]))
    def project(pt):
        x,y,z = pt
        d = cosine*(cx-x)+sine*(cy-y)
        return np.array([u+f*(sine*(cx-x)-cosine*(cy-y))/d,v+f*(cz-z)/d])
    ordered = jr_fascia(mesh)
    corners = [(f'R{i+1}',pt,uv) for i,(pt,uv) in enumerate(zip(
        ordered,[(13,270),(14,294),(240,226),(245,262)]))]
    print(f'nkh_3    station conditional eye ({cx:.2f}, {cy:.2f}, {cz:.2f})   '
          f'f {f:.1f} px   center ({u:.1f}, {v:.1f})')
    return evaluate(controls,[],project,'nkh_3',[('same-source fascia',corners)])


def collar(mesh, i):
    """Actual center of both 272 mm collar end rings on the landside arm.

    Locate the ferrule by its section and bay, without specifying a Y value.
    Therefore changes to the lift bypass are visible to the checks below.
    """
    x = 14.4*i
    for group in mesh.manifest['surfaces']:
        if group['glass'] or not group['name'].startswith('Bearing body 0'):
            continue
        for dx,*_ in group['instances']:
            if not -1 < x-dx < 30:
                continue
            p = mesh.part(group['name'],dx)
            band = p[(np.abs(abs(p[:,0]-x)-.272)<.0002) &
                     (p[:,1]<4.) & (p[:,2]>3.)]
            if len(band)>=8 and np.ptp(band[:,1])>.70 and np.ptp(band[:,0])>.54:
                return (band.min(axis=0)+band.max(axis=0))*.5
    raise ValueError(f'Missing landside bearing collars near X={x:.2f}')


def north_pose(chain, vp=NORTH_VP):
    """Axis-aligned north camera from two same-phase supports only.

    v_i = vp_y + s_i*(eye_z-z_i) and 1/s_i = (eye_x-x_i)/f.
    Solve these two depths, then minimize the two horizontal residuals.
    No bridge pitch, near-bridge distance or intervening support is used.
    """
    u,v = vp
    points = np.asarray(chain)[[0,2]]
    fixed = np.asarray(NORTH)[[0,2]]
    scale = (v-fixed[:,1])/(points[:,2]-EYE)
    if not scale[0]>scale[1]>0:
        raise ValueError('North support depths must increase')
    f = (points[0,0]-points[1,0])/(1/scale[1]-1/scale[0])
    cx = points[0,0]+f/scale[0]
    cy = scale@(scale*points[:,1]+u-fixed[:,0])/(scale@scale)
    def project(pt):
        x,y,z = pt
        if x>=cx:
            raise ValueError('North landmark behind camera')
        return np.array([u+f*(y-cy)/(cx-x), v+f*(EYE-z)/(cx-x)])
    return project, f, np.array([cx,cy,EYE])


def north(chain):
    project,f,eye = north_pose(chain)
    controls,checks = [],[]
    for i,(pt,uv) in enumerate(zip(chain,NORTH)):
        (controls if i in (0,2) else checks).append((f'S{i+1}',pt,uv))
    print(f'daas01   -X  collar Y={chain[:,1].round(2)}   '
          f'relative eye {eye.round(2)}   f {f:.1f} px')
    return evaluate(controls,[],project,'daas01',[(SUPPORT,checks)])


def web_nodes(mesh, x):
    """Find narrow diagonal tube rings, allowing their phase to change.

    The lower chord itself is much thicker. Its vertices near the center
    plane occur at large Z offsets. The 69.9 mm web rings have a wider Y
    footprint and come in groups of four at a joint.
    """
    truss = mesh.part('Main truss',x,1)
    p = np.unique(truss[(abs(truss[:,0]-x)<.071) & (truss[:,2]<6.5) &
                        (truss[:,1]>-30) & (truss[:,1]<2.5)],axis=0)
    p = p[p[:,1].argsort()]
    centers = []
    for group in np.split(p,np.flatnonzero(np.diff(p[:,1])>.3)+1):
        if len(group)<12 or np.ptp(group[:,1])<.075:
            continue
        thin = group[np.abs(group[:,2]-np.median(group[:,2]))<.095]
        if len(thin)>=12:
            centers.append(thin.mean(axis=0))
    if len(centers)<6:
        raise ValueError(f'Cannot distinguish Canyon diagonal joints at X={x}')
    return np.array(centers)


def webs(mesh,chain):
    """A separate ordinal diagnostic. Do not silently choose the closest V."""
    project,_,_ = north_pose(chain)
    controls = [(f'S{i+1}',chain[i],NORTH[i]) for i in (0,2)]
    groups = []
    for k,readings in enumerate(WEB):
        nodes = web_nodes(mesh,chain[k,0])
        # The collar and a V can coincide. Count only distinct centers
        # towards the landside, not the intersection at the collar itself.
        nodes = nodes[nodes[:,1]<chain[k,1]-.25][::-1]
        if len(nodes)<len(readings):
            raise ValueError('Not enough V joints to test the photo sequence')
        marks = [(f'V{k+1}.{i+1}',nodes[i],uv) for i,uv in enumerate(readings)]
        groups.append((f'S{k+1} web sequence (diagnostic)',marks))
    return evaluate(controls,[],project,'daas01',groups)


def vanishing(lines):
    """Least squares intersection of image lines in pixel distance."""
    p = np.asarray(lines,dtype=float)
    a,b = p[:,:2],p[:,2:]
    normal = np.column_stack([a[:,1]-b[:,1],b[:,0]-a[:,0]])
    normal /= np.linalg.norm(normal,axis=1)[:,None]
    vp,_,rank,_ = np.linalg.lstsq(normal,np.sum(normal*a,axis=1),rcond=None)
    if rank!=2:
        raise ValueError('Parallel vanishing-line controls')
    return vp


def bridge_pose(center):
    """Pitched camera looking into the hall from a historical upper bridge.

    Orthogonal world Y and Z give f² = -(vp_y-c) dot (vp_z-c), assuming
    uncropped, square pixels with the optical center at the image center.
    Backproject only the middle landside connection at known eye height.
    Neither handrail height nor modeled bridge width enters the camera fit.
    """
    c = np.array([WIDTH['jata'],HEIGHT['jata']])*.5
    vy,vz = vanishing(RAILS)-c,vanishing(POSTS)-c
    f2 = -vy@vz
    if not f2>0:
        raise ValueError('Invalid orthogonal vanishing points')
    f = np.sqrt(f2)
    def unit(a):
        return a/np.linalg.norm(a)
    y,z = unit(np.r_[vy,f]),unit(np.r_[vz,f])
    axes = np.array([np.cross(y,z),y,z])
    def ray(uv):
        return axes@np.r_[np.asarray(uv)-c,f]
    r = ray(FRONT[0])
    eye = center-r*((center[2]-EYE)/r[2])
    def project(pt):
        d = (pt-eye)@axes
        if d[2]<=0:
            raise ValueError('Bridge landmark behind camera')
        return c+f*d[:2]/d[2]
    # Observed ground intersections, independent of the actual mesh edges.
    # Only a conditional estimate, since the camera elevation is assumed.
    edges = []
    for line in RAILS[:2]:
        d = ray(line[:2])
        edges.append(eye[0]-EYE*d[0]/d[2])
    return project, f, eye, np.array(edges)


def bridge(chain, far):
    project,f,eye,edges = bridge_pose(chain[1])
    print(f'JATA p19 +Y  collar Y={chain[:,1].round(2)}   '
          f'relative eye {eye.round(2)}   f {f:.1f} px   '
          f'floor-edge X relative to center truss {(edges-chain[1,0]).round(2)} m')
    controls = [('C',chain[1],FRONT[0])]
    checks = [('A',chain[0],FRONT[1]),('B',chain[2],FRONT[2]),('F',far,FRONT[3])]
    return evaluate(controls,[],project,'jata',[(CAMERA_ONLY,checks)])


def candidate_axes(mesh):
    """Two counterfactual layouts evaluated separately from mesh acceptance.

    The support-only fit cannot discriminate a common Y translation. Check
    V spacing on its own, and the projected spread in the other photograph.
    """
    truss = mesh.part('Main truss',0,1)
    pitch = np.median(np.diff(web_nodes(mesh,0)[:,1]))
    observed = (WEB[0][0][0]-WEB[0][-1][0])/(len(WEB[0])-1)
    print(f'Common-axis hypotheses only. S1 row V interval {observed:.2f} px, '
          f'mesh interval {pitch:.3f} m. JATA VP {vanishing(RAILS).round(1)}, '
          f'{vanishing(POSTS).round(1)}.')
    values = []
    for y,radius in [(-3.6,.36),(1.8,.10)]:
        node = ring(truss,0,y,radius)
        chain = node-np.arange(6)[:,None]*np.array([14.4,0.,0.])
        project,f,eye = north_pose(chain)
        errors = [np.linalg.norm(project(chain[i])-NORTH[i]) for i in (1,3,4,5)]
        predicted = f*pitch/(eye[0]-node[0])
        # Sensitivity to a ±6 px shift of the assumed north horizon. This
        # is a scenario sweep, not a confidence interval or measured error.
        spread = [predicted*(NORTH_VP[1]+dv-NORTH[0][1])/
                  (NORTH_VP[1]-NORTH[0][1]) for dv in (-6,6)]
        front,_,_,_ = bridge_pose(node)
        side = [np.linalg.norm(front(node+[dx,0,0])-uv)
                for dx,uv in zip((-14.4,14.4),FRONT[1:3])]
        # S1 is the local origin along X. The same deck pair as the original
        # bridge test establishes scale, not the number of intermediate bays.
        scale = (675-441)/11.7
        lip_x = eye[0]-f/scale
        lip_y = eye[1]+(171-NORTH_VP[0])/scale
        print(f'  hypothetical Y={y:+.1f}  north max {max(errors):.2f} px   '
              f'V interval {predicted:.2f} px [{spread[0]:.2f}, {spread[1]:.2f}]   '
              f'JATA L/R {side[0]:.2f}/{side[1]:.2f} px   '
              f'conditional deck lip relative to S1 ({lip_x:+.2f}, {lip_y-y:+.2f}) m')
        values.append((y,max(errors),predicted,side))
    return values


def bridge_section(mesh,layout=None):
    """Check glass center and width from the upper edge of the two caps."""
    if layout is None:
        layout = crossings(mesh)
    if layout:
        # The earlier upper-bridge section was centered at X=-14.4.
        crossing = min((d for d in layout if d.floor=='4F'),key=lambda d:abs(d.x+14.4))
        center,span = crossing.x,crossing.clear
    else:
        p = mesh.part('Canyon links',0,1)
        top = p[abs(p[:,2]-2.28)<.002]
        center = (top[:,0].max()+top[:,0].min())*.5
        halves = (top[top[:,0]<center,0],top[top[:,0]>center,0])
        left,right = [(a.min()+a.max())*.5 for a in halves]
        span = right-left
    nearest = min(abs(center-collar(mesh,i)[0]) for i in (-2,-1,0,1))
    print(f'Upper bridge X {center:.3f} m, screen span {span:.3f} m, '
          f'nearest truss offset {nearest:.3f} m (historical design diagnostic)')
    return center,span,nearest


def structure_checks(mesh,layout=None):
    # The photographs do not identify a numbered bay. Test both starts
    # instead of choosing the prettier one, and do not add their counts.
    supports = {i:collar(mesh,i) for i in range(-5,3)}
    starts = (0,) if np.ptp(np.array(list(supports.values()))[:,1:],axis=0).max()<.001 else (0,1)
    phase_note = ('实测两种起点的支承同轴，只列一次。' if len(starts)==1 else
                  '支承所在跨号未知，两个起点是同一组照片读数，不累加。')
    phase_note += '相机位置相对于假定的桁架编号，仅用于几何投影，不能直接作为漫游落点。'
    sections = []
    for start in starts:
        chain = np.array([supports[start-i] for i in range(6)])
        sections.append(('daas01',f'北向屋架 · 起点 {start+1}',
            '从电梯井上方第一处完整支承向北计数。S1 和 S3 配准，S2、S4、S5、S6 参与同轴修正，仅作回归。'
            +phase_note,north(chain)))
        sections.append(('daas01',f'北向腹杆 · 起点 {start+1}',
            '沿用支承相机，分别从 S1、S2 向左数可见 V 形腹杆下端。排除与支承重合的节点。'
            '已用于调整腹杆。遮挡和节间编号可能影响对应关系，单列诊断。',webs(mesh,chain)))
    _,span,offset = bridge_section(mesh,layout)
    for start in starts:
        x = start*14.4
        chain = np.array([supports[start+i] for i in (-1,0,1)])
        far = ring(mesh.part('Main truss',x,1),x,75.6,.36)
        sections.append(('jata',f'JATA 第 19 页 · 桥上朝向值机厅 · 起点 {start+1}',
            '以玻璃根部、绿扶手和四根立柱估两灭点，以中央接点 C 解位置。'
            '左右接点 A、B 和远端接点 F 未参与配准。原图未注明桥号和日期，主桁架、斜撑与下层餐厅'
            '标识支持 4F 判断。该照片不能替代 2F 入楼照。'
            f'实际网格两侧玻璃间距 {span:.2f} m，桥中线与最近桁架相距 {offset:.2f} m。'
            +phase_note,bridge(chain,far)))
    return sections


def evaluate(controls, checks, project, key, diagnostic_groups=()):
    rows = []
    for category,group in [('control',controls),('held out',checks),*diagnostic_groups]:
        if not group:
            continue
        distances = []
        for label,pt,uv in group:
            pred = project(pt)
            err = np.linalg.norm(pred-uv)
            if not np.isfinite(err):
                raise ValueError(f'Nonfinite projection for {key} {label}')
            distances.append(err)
            rows.append((label,pred,uv,category,err))
        peak = max(distances)
        print(f'  {category} n={len(group)}   '
              f'max={peak:.2f} px / {100*peak/WIDTH[key]:.2f}% width   '
              f'RMS={np.sqrt(np.mean(np.square(distances))):.2f} px')
        if category=='held out':
            print('  '+hall_breakdown(rows))
    for label,pred,uv,category,d in rows:
        if category!='control':
            print(f'  {label:4s} {uv!s:12s} → ({pred[0]:5.1f}, {pred[1]:5.1f})   {d:5.2f} px')
    return rows


def hall_breakdown(rows):
    spans = []
    for prefix in 'LRY':
        errors = [d for name,_,_,cat,d in rows if cat=='held out' and name.startswith(prefix)]
        if errors:
            spans.append(f'{prefix} × {len(errors)}  max {max(errors):.2f} px')
    return '  ·  '.join(spans)


def require_hall(rows):
    marks = [(name,err) for name,_,_,cat,err in rows if cat=='held out' and name in HALL_HOLDOUTS]
    errors = [err for _,err in marks]
    if len({name for name,_ in marks})<3 or not np.isfinite(errors).all() or max(errors)>LIMIT*WIDTH['nkh_6']:
        raise SystemExit('4F verification failed: need ≥3 independent landmarks, each ≤3% width')


def require_north(sections):
    """Check every phase, never substitute a diagnostic for a missing point."""
    groups = [[(label,err) for label,_,_,cat,err in rows if cat==SUPPORT]
              for key,_,_,rows in sections if key=='daas01' and
              any(label=='S1' and cat=='control' for label,_,_,cat,_ in rows) and
              not any(label.startswith('V') for label,*_ in rows)]
    if not groups or any(sorted(k for k,_ in g)!=['S2','S4','S5','S6'] or
                        any(not np.isfinite(e) or e>LIMIT*WIDTH['daas01'] for _,e in g)
                        for g in groups):
        raise SystemExit('North support regression requires four points within 3% width')


def jata_preview(pdf, out):
    """Read the embedded photo by page and dimensions, never by a PDF xref."""
    import fitz  # PyMuPDF, used by Tools/Archive. Only needed for --overlay.
    with fitz.open(pdf) as doc:
        matches = {info[0] for info in doc[18].get_images()
                   if tuple(info[2:4])==(WIDTH['jata'],HEIGHT['jata'])}
        if len(matches)!=1:
            raise ValueError('Expected one 600×400 photo in JATA p.19')
        image = doc.extract_image(matches.pop())
    path = out/('jata-p19.'+image['ext'])
    path.write_bytes(image['image'])
    return path


def station_crop(refs):
    """Recheck the fitted crop transform before treating the banner as a duplicate."""
    from PIL import Image
    with Image.open(refs['nankai00']) as banner, Image.open(refs['nkh_3']) as full:
        a = banner.convert('L')
        b = full.convert('L').transform(a.size,Image.Transform.AFFINE,
            (1.09093,0,9.80,0,1.09089,134.64),Image.Resampling.BILINEAR)
        return np.corrcoef(np.asarray(a).ravel(),np.asarray(b).ravel())[0,1]


def overlay(results, sections=(), axes=(), out=ROOT/'build/photo',layout=()):
    """Local HTML overlay, with relative links back to the original files."""
    out.mkdir(parents=True,exist_ok=True)
    catalog = json.loads((ROOT/'References/catalog.json').read_text())
    refs = {r['id']:ROOT/'References'/r['path'] for r in catalog['files']}
    correlation = station_crop(refs)
    duplicate = '为同一画面' if correlation>.95 else '需重新确认是否同源'
    def relative(path):
        return html.escape(quote(os.path.relpath(path,out)))
    def link(key,title,page=0):
        target = relative(refs[key])+(f'#page={page}' if page else '')
        return f'<a href="{target}">{title}</a>'
    contents = ['<!doctype html><html lang="zh-CN"><meta charset=utf-8><title>KIX · 结构点复核</title>',
        '<style>body{background:#15191d;color:#eef2f6;font:16px/1.6 system-ui;margin:2em auto;padding:0 1em;max-width:960px}'
        'svg{display:block;max-width:100%;margin:auto}a{color:#81d6ff}h2{margin-top:2.2em}'
        '.marks{pointer-events:none}svg:hover .marks{visibility:hidden}td,th{text-align:left;padding:.25em .65em}'
        'table{font-variant-numeric:tabular-nums;border-collapse:collapse}tr{border-bottom:1px solid #333c44}'
        'details{margin-top:1em}summary{cursor:pointer}.bad{color:#ff897c}</style>',
        '<h1>KIX · 结构点复核</h1>',
        '<p>白圈为照片读数，青点用于相机配准，黄点为结构留出，橙点为调参回归，紫点为辅助读数。'
        '红色表示偏差超过图宽 3%。悬停隐藏标记。</p>',
        '<p>视高假设 1.65 m。正厅与北向照按竖线校正处理，桥上广角照单独估计俯仰。'
        '正厅 L、R 的交替节点和 Y 支座参与独立结构复核。膜端、北向支承及桥面照已用于排查模型，单列回归和辅助检查。'
        '旧照片不能确认 2026 年现状，也不能证明实物尺寸精确。</p>',
        f'<p>几何参照为 {link("structure","AIJ 1996 图 6",3)} 的 14.4 m 排距、82.8 m 跨度，'
        f'{link("drawing782","KAN_DW_086")} 和 {link("drawing790","KAN_E_141")} 为设计资料。</p>',
        f'<p>待验 · 车站的 {link("nankai00","南海横幅")} 与 {link("nkh_3","检票口全图")} '
        f'裁剪配准后灰度相关系数为 {correlation:.4f}，{duplicate}。两图均已用于建模。'
        '缺另一张可确定相对距离的照片。'
        f'{link("nkh_9","连廊外观")} 朝 Aeroplaza，{link("image822","Kan_008")} 只确认北向，拍摄楼层未确证。'
        f'{link("jata","JATA 第 3 页",3)} 可见 1F 通往 2F 的扶梯，但不能确认对应哪座桥。'
        '未找到足以标定 2F 朝 T1 桥头和 2F 北向中庭的实拍。</p>']
    if axes:
        contents += ['<h2>同轴方案比较</h2><p>这是候选方案推演。单靠一列支承无法确定绝对 Y，'
            '另取首排五处连续 V 节点的四段平均间距 106.25 像素，对照网格节距。'
            '桥上左右接点用另一张实拍和独立相机计算。</p>',
            '<table><tr><th>假设 Y</th><th>北向回归最大</th><th>预测 V 间距</th><th>桥上左 / 右误差</th></tr>']
        for y,peak,pitch,(left,right) in axes:
            contents.append(f'<tr><td>{y:+.1f} m</td><td>{peak:.2f} px</td>'
                            f'<td>{pitch:.2f} px</td><td>{left:.2f} / {right:.2f} px</td></tr>')
        contents.append('</table>')
    original = [
        ('nkh_6','4F 正厅 · 下弦 L / R、斜撑 Y、膜顶 S',
         'L、R 的奇数编号用于配准，偶数编号与四个 Y 支座用于复核。'
         'S1–S3 已用于调整中央膜宽度和下垂，不计入结构留出。',results['nkh_6'])]
    if layout:
        dx,dy = bridge_stagger(layout)
        original.append(('daas01','北向中庭 · 历史桥口标注',
            f'旧相机假设近处桥口上下对齐。当前两层桥轴至少相差 {dx:.2f} m，陆侧端点沿 Y 相差 {dy:.2f} m。'
            '保留八处原始读数，不将错位桥口用于配准。B 为桥底，G 为栏顶。远桥编号存疑，'
            '旧版 D1? 偏差 74.51 px（9.70%）。下方屋架回归独立配准。',[]))
    else:
        original.append(('daas01','北向中庭 · 原近桥配准',
            '保留原 23.35 m 近桥深度假设。B 为近桥底，G 参与估高。D1 和 D2 的远桥编号存疑，'
            '历史最大误差为 74.51 px（9.70%）。与下方的独立屋架相机分开计算。',results['daas01']))
    preview = None
    for key,title,note,rows in [*original,*sections]:
        if key=='jata' and preview is None:
            preview = jata_preview(refs[key],out)
        src = relative(preview if key=='jata' else refs[key])
        w,h = WIDTH[key],HEIGHT[key]
        contents += [f'<h2>{title}</h2><p>{link(key,key,19 if key=="jata" else 0)} · {w} × {h} px · {note}</p>']
        for group in dict.fromkeys(row[3] for row in rows):
            errors = [err for _,_,_,cat,err in rows if cat==group]
            peak=max(errors)
            css='bad' if peak>LIMIT*w else ''
            detail=f' · {hall_breakdown(rows)}' if group=='held out' else ''
            role=ROLES.get(group,group)
            contents.append(f'<p class="{css}">{role} · {len(errors)} 点 · 最大偏差 '
                            f'{peak:.2f} px，占图宽 {peak/w:.2%}{detail}</p>')
        contents += [f'<svg width="{w}" viewBox="0 0 {w} {h}">',
                     f'<image href="{src}" width="{w}" height="{h}"/><g class="marks">']
        table = []
        if layout and key=='daas01' and not rows:
            for label,(u,v) in BRIDGE_MARKS.items():
                contents += [f'<circle cx="{u}" cy="{v}" r="5" stroke="black" stroke-width="3" fill="none"/>',
                             f'<circle cx="{u}" cy="{v}" r="5" stroke="white" fill="none"/>',
                             f'<text x="{u+7}" y="{v+4}" style="fill:white;paint-order:stroke;stroke:black;stroke-width:2;font:12px system-ui">{label}</text>']
                table.append(f'<tr><td>{label}</td><td>历史标注</td><td>{u}, {v}</td><td colspan="3">不适用</td></tr>')
            contents += ['</g></svg><p>分层桥按实际网格核对桥口、玻璃、顶盖及步行范围。尺寸均为模型值。'
                         '末列比较栏高与桥厚的比例，旧照取同一竖线的像素差，仅作诊断。</p>',
                         '<table><tr><th>楼层</th><th>桥轴 X（米）</th><th>Y 范围（米）</th><th>桥面 Z（米）</th><th>桥宽 / 栏间距（米）</th>'
                         '<th>栏高 / 桥厚（米）</th><th>比例（模型 / 旧照）</th></tr>']
            for floor in DECKS:
                decks = [d for d in layout if d.floor==floor]
                d = decks[0]
                centers = '、'.join(f'{deck.x:.1f}' for deck in decks)
                contents.append(f'<tr><td>{floor}</td><td>{centers}</td><td>{d.start:.3f} 至 {d.end:.3f}</td>'
                                f'<td>{d.z:.3f}</td><td>{d.width:.3f} / {d.clear:.3f}</td>'
                                f'<td>{d.height:.3f} / {d.depth:.3f}</td>'
                                f'<td>{d.height/d.depth:.2f} / {d.photo_ratio:.2f}</td></tr>')
            contents += ['</table><details><summary>逐点读数</summary><table><tr><th>点</th><th>用途</th>'
                         '<th>照片</th><th colspan="3">模型投影</th></tr>',*table,'</table></details>']
            continue
        if key=='jata':
            for x1,y1,x2,y2 in RAILS+POSTS:
                contents.append(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="#0ef" stroke-width="1" stroke-dasharray="5 4"/>')
        for label,(a,b),(u,v),category,d in rows:
            color = ('#ff4337' if d>LIMIT*w else '#0ef' if category=='control' else
                     '#ffdf22' if category=='held out' else '#ff9836' if category in (SILK,SUPPORT) else '#e094ff')
            contents += [f'<path d="M{u} {v}L{a} {b}" stroke="{color}" stroke-width="2"/>',
                         f'<circle cx="{u}" cy="{v}" r="5" fill="none" stroke="black" stroke-width="3"/>',
                         f'<circle cx="{u}" cy="{v}" r="5" fill="none" stroke="white"/>',
                         f'<circle cx="{a}" cy="{b}" r="3" fill="{color}" stroke="#101010"/>',
                         f'<text x="{a+4}" y="{b-5}" style="fill:{color};paint-order:stroke;stroke:black;stroke-width:2;font:11px system-ui">{label}</text>']
            role = ROLES.get(category,'辅助')
            css = 'bad' if d>LIMIT*w else ''
            table.append(f'<tr class="{css}"><td>{label}</td><td>{role}</td><td>{u}, {v}</td>'
                         f'<td>{a:.1f}, {b:.1f}</td><td>{d:.2f} px</td><td>{d/w:.2%}</td></tr>')
        contents += ['</g></svg><details><summary>逐点读数</summary><table><tr><th>点</th><th>用途</th>'
                     '<th>照片</th><th>模型投影</th><th>偏差</th><th>占图宽</th></tr>',
                     *table,'</table></details>']
    (out/'overlay.html').write_text('\n'.join(contents+['</html>']))
    print(out/'overlay.html')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--resources',type=Path,default=ROOT/'Assets/Cooked')
    parser.add_argument('--overlay',action='store_true')
    parser.add_argument('--out',type=Path,default=ROOT/'build/photo',help='Local overlay directory')
    parser.add_argument('--require-hall',action='store_true')
    parser.add_argument('--require-north',action='store_true',help='Check north supports only, no bridge assumption')
    args = parser.parse_args()
    mesh = Mesh(args.resources)
    layout = crossings(mesh)
    results = {'nkh_6':hall(mesh),'daas01':canyon(mesh,layout)}
    sections = structure_checks(mesh,layout)
    sections.append(('nkh_3','铁路站厅 · 检票口斜视',
                     '假定左端柱和分界柱对应模型同排两根柱，以柱脚和柱头配准。'
                     'R 为 JR 色带四角。柱距和色带均为建模估计，无法单凭图像偏差区分两者。',station(mesh)))
    axes = candidate_axes(mesh)
    print('Station: pending. nankai00 is a crop of nkh_3, used for modeling.')
    print('2F bridge toward T1 and northward 2F Canyon: pending. nkh_9 faces Aeroplaza. '
          'Kan_008 lacks a confirmed floor. JATA p19 shows an upper crossing.')
    print('Only L/R and Y enter the 4F gate. Diffuser and north support readings informed model changes.')
    if args.overlay:
        overlay(results,sections,axes,args.out,layout)
    if args.require_hall:
        require_hall(results['nkh_6'])
    if args.require_north:
        require_north(sections)
