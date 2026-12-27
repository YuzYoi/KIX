"""Smoke test Lights.bin against the shader's falloff, without occluders.

Run python3 -B Tests/Lights.py [Assets/Cooked | --fixture]. These are relative direct-light
estimates. The baker adds visibility, penumbra and indirect light separately.
"""
from collections import Counter
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'Tools'/'Cook'))
import lights

# Runtime layout in Tools/Bake/Lighting.metal, independent of the cooker.
NX, NY, NZ = 216, 5, 38
SLICE = NX*NZ
MAIN = SLICE*NY
TOTAL = MAIN+60*5*40
EXTENDED = TOTAL+24*5*14
GRIDS = ((0, np.array((-864.,-20.,-128.)), (NX,NY,NZ)),
         (MAIN, np.array((416.,-20.,800.)), (60,5,40)),
         (TOTAL, np.array((-64.,-20.,176.)), (24,5,14)))


def cell(i):
    start, origin, dims = GRIDS[2 if i>=TOTAL else int(i>=MAIN)]
    x, _, z = dims
    q = i-start
    return origin, dims, np.array([q%x,q//(x*z),q//x%z])


def check_grid():
    # A fixture exactly on a vertex of four adjacent horizontal cells must
    # light all four below it. The next vertical cell must remain empty.
    source = np.array([[0.,-4.,0.,1.,1.,.9,.78,.2]],dtype='<f4')
    assert tuple(lights.CELLS)==(NX,NY,NZ)
    for z0 in (16,34):  # T1 and the extension over the railway station
        source[0,2]=8*z0-128
        grid,ids=lights._bins(source)
        assert len(grid)==MAIN
        for x in (107,108):
            for z in (z0-1,z0):
                i=x+NX*(z+NZ)
                assert grid[i,1]==1 and ids[grid[i,0]]==0 and grid[i+SLICE,1]==0
    source[0,2]=0.
    # T2 starts after the entire T1 table. Exercise both the first and
    # last T2 cells, a corner, and non-consecutive global lamp IDs.
    mixed = np.repeat(source,4,axis=0)
    mixed[0,:3] = (416.,-16.,800.)
    mixed[2,:3] = (895.9,19.9,1119.9)
    mixed[3,:3] = (800.,-4.,960.)
    grid,ids = lights._bins(mixed)
    assert len(grid)==TOTAL and grid[MAIN,1]==1 and grid[-1,1]==1
    assert ids[grid[MAIN,0]]==0 and ids[grid[-1,0]]==2
    assert (ids[:grid[MAIN,0]]==1).all() and (ids[grid[MAIN,0]:]!=1).all()
    for x in (47,48):
        for z in (19,20):
            i=MAIN+x+60*(z+40)
            assert grid[i,1]==1 and ids[grid[i,0]]==3 and grid[i+60*40,1]==0
    # The connection to Aeroplaza has a light on each side of Z=176.
    # Both physical light IDs must be present on both sides of the join.
    bridge = np.repeat(source,4,axis=0)
    bridge[:,:3] = [(0,-4,174.2),(0,-4,177.8),(-64,-16,176),(127.9,19.9,287.9)]
    grid,ids = lights._bins(bridge)
    assert len(grid)==EXTENDED and grid[TOTAL,1]==1 and grid[-1,1]==1
    assert not grid[MAIN:TOTAL,1].any()
    assert ids[grid[TOTAL,0]]==2 and ids[grid[-1,0]]==3
    for x in (0,1):
        for i in (107+x+NX*(37+NZ), TOTAL+7+x+24*14):
            a,b = grid[i]
            assert set(ids[a:a+b])=={0,1}
    # Adding the extension may not disturb any T2 table entries.
    whole = np.concatenate((mixed,bridge))
    grid,ids = lights._bins(whole)
    assert len(grid)==EXTENDED and ids[grid[MAIN,0]]==0 and ids[grid[TOTAL-1,0]]==2
    # Strongest lamps survive saturation, even when authored last.
    limit = 256
    crowded = np.repeat(source,limit+3,axis=0)
    crowded[:,3] = np.arange(1,len(crowded)+1)
    grid,ids = lights._bins(crowded)
    first,count = grid[108+NX*(16+NZ)]
    assert count==limit and np.array_equal(ids[first:first+count],np.arange(len(crowded)-1,2,-1))
    # If all extra lamps together contribute below the cutoff, stay at 128.
    crowded = crowded[:131]
    crowded[-3:,3] = .000024
    grid,_ = lights._bins(crowded)
    assert grid[108+NX*(16+NZ),1]==128
    source[:,3] = 1.e-10
    assert not lights._bins(source)[1].size
    # Check the maximum in the shader's 8..11 m transition independently.
    rng = np.random.default_rng(558)
    a = rng.uniform(0.,111.,1024)
    b = rng.uniform(.04,.5,len(a))**2
    low = rng.uniform(.015,3.,len(a))**2
    high = (np.sqrt(low)+8.)**2
    q = np.linspace(low,high,201)
    t = np.clip((np.sqrt(a+q)-8.)/3.,0.,1.)
    values = (q/(a+q))**1.25 * (1.-t*t*(3.-2.*t))/(a+q+b)
    assert np.all(lights._peak(a,b,low,high)+.000001 >= values.max(axis=0))


def read(folder):
    path = folder/'Lights.bin'
    with path.open('rb') as f:
        n,c,k,pad = (int(v) for v in np.fromfile(f,'<u4',4))
        assert n>0 and c in (MAIN,TOTAL,EXTENDED) and k>0 and pad==0
        lamps = np.fromfile(f,'<f4',n*8).reshape(n,8)
        bins = np.fromfile(f,'<u4',c*2).reshape(c,2)
        ids = np.fromfile(f,'<u4',k)
        assert len(ids)==k and not f.read(1)
    assert np.isfinite(lamps).all()
    t2 = lamps[:,2]>=800.
    aero = (lamps[:,2]>=176.) & ~t2
    assert c==(EXTENDED if aero.any() else TOTAL if t2.any() else MAIN)
    for mask,(_,origin,dims) in zip((~(t2|aero),t2,aero),GRIDS):
        assert np.all(lamps[mask,:3]>=origin) and np.all(lamps[mask,:3]<origin+8*np.array(dims))
    assert np.all(lamps[:,3:]>0) and np.allclose(lamps[:,4:7].max(axis=1),1)
    assert np.all((lamps[:,7]>=.04)&(lamps[:,7]<=.5))
    assert not bins[0,0] and bins[:,1].max()<=256
    assert np.all(bins[:,0]+bins[:,1]==np.r_[bins[1:,0], k]) and ids.max()<n
    assert np.unique(ids).size==n, 'unreferenced fixture'
    assert len(np.unique(lamps,axis=0))==n
    by_cell = []
    for i,(a,b) in enumerate(bins):
        chosen = ids[a:a+b]
        assert len(set(chosen))==b
        if b:
            origin,_,base = cell(i)
            low = origin+base*8.
            offset = lamps[chosen,:3]-low
            d = np.maximum(0., np.abs(offset-4.)-4.)
            assert np.all(np.sum(d*d,axis=1)<121.0001) and np.all(offset[:,1]>0)
        by_cell.append(chosen)
    return lamps.astype(float),by_cell


def potential(points, lamps, facing=False):
    delta = lamps[None,:,:3]-points[:,None,:]
    r2 = np.sum(delta*delta,axis=-1)
    r = np.sqrt(np.maximum(r2,1e-14))
    t = np.clip((r-8.)/3.,0.,1.)
    axis = np.maximum(0.,delta[:,:,1])/r
    energy = lamps[:,3]*axis**(2.5 if facing else 3.5)*(1.-t*t*(3.-2.*t))/(r2+lamps[:,7]**2)
    energy[(energy<.00029)|(delta[:,:,1]<.015)]=0.
    return np.minimum(3.2,energy).sum(axis=1)


def check_faces(lamps,bins):
    # Include all cells at or above the original 64-source budget.
    # At each point allow every missing lamp to face its own optimal surface,
    # with no occlusion. This overestimates the loss on real geometry.
    steps = np.linspace(0.,8.,17)
    offsets = np.stack(np.meshgrid(steps,steps),axis=2).reshape(-1,2)
    worst = 0.
    probes = 0
    for i,chosen in enumerate(bins):
        if len(chosen)<64:
            continue
        origin,dims,base = cell(i)
        for axis,stride in enumerate((1,dims[0]*dims[2],dims[0])):
            for step in (-1,1):
                if not 0<=base[axis]+step<dims[axis]:
                    continue
                missing = np.setdiff1d(bins[i+step*stride],chosen,assume_unique=True)
                if not len(missing):
                    continue
                points = np.tile(origin+base*8.,(len(offsets),1))
                if step>0:
                    points[:,axis] += 8.
                points[:,np.arange(3)!=axis] += offsets
                power = potential(points,lamps[missing],facing=True)
                worst = max(worst,float(power.max()))
                probes += len(points)
    print(f'Dense cell faces {probes} probes, worst missed potential {worst:.5f}')
    assert worst<.025


def indexed(points, lamps, bins):
    keys = np.full(len(points),-1,dtype=int)
    for start,origin,dims in GRIDS:
        if start>=len(bins):
            continue
        coords = np.floor((points-origin)/8.).astype(int)
        valid = ((coords>=0)&(coords<dims)).all(axis=1)
        x,y,z = coords[valid].T
        keys[valid] = start+x+dims[0]*(z+dims[2]*y)
    energy = np.zeros(len(points))
    for k in np.unique(keys[keys>=0]):
        match = keys==k
        energy[match] = potential(points[match],lamps[bins[k]])
    return energy


def zone(name, x1, x2, y, z1, z2, lamps, bins):
    x = np.arange(x1, x2, .47)
    z = np.arange(z1, z2, .47)
    xx,zz = np.meshgrid(x,z)
    p = np.stack((xx,np.full_like(xx,y),zz),axis=2).reshape(-1,3)
    local = lamps[((lamps[:,0]>=x1-11)&(lamps[:,0]<=x2+11)&
                   (lamps[:,2]>=z1-11)&(lamps[:,2]<=z2+11)&
                   (lamps[:,1]>y)&(lamps[:,1]<=y+11))]
    before = potential(p,local)
    after = indexed(p,lamps,bins)
    observed = np.percentile(after,[5,50,95,100])
    loss = np.max(np.abs(before-after))
    seam = 0.
    for axis,lo,hi,coords in [(0,x1,x2,z),(2,z1,z2,x)]:
        for plane in range(int(np.ceil(lo/8)*8),int(np.ceil(hi)),8):
            left = np.full((len(coords),3),float(y))
            left[:,2-axis] = coords
            left[:,axis] = plane-.00001
            right = left.copy()
            right[:,axis] += .00002
            change = abs(indexed(right,lamps,bins)-indexed(left,lamps,bins))
            seam = max(seam,float(change.max()))
    print(f'{name:15} mean {after.mean():.4f}  P05/50/95/max {observed.round(3)}'
          f'  max loss {loss:.5f}  max seam {seam:.5f}')
    return after.mean(),loss,seam


def fixture(folder):
    """Small cooked mesh exercising actual lamp names, paint and winding."""
    scene = dict(version=1, vertices=0, indices=0, surfaces=[])
    vertices, indices, expected = [], [], []

    def add(name, x, y, z, power, *, rgb='FFF8E9', width=.22, length=.22,
            angle=0., pitch=0., copies=1, up=False, glass=False, kind=2):
        v = np.zeros(4,lights.VERTEX)
        u = np.array([np.cos(angle)*np.cos(pitch),np.sin(pitch),np.sin(angle)*np.cos(pitch)])
        w = np.array([-np.sin(angle),0.,np.cos(angle)])
        v['p'] = [u*length*a/2+w*width*b/2 for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
        v['kind'],v['rgb'] = kind,list(bytes.fromhex(rgb))
        tri = np.array([0,1,2,0,2,3],dtype='<u4')
        poses = [(x+3.6*j,y,z,100.) for j in range(copies)]
        scene['surfaces'].append(dict(name=name, glass=glass, first=scene['indices'],
                                      count=len(tri), instances=poses))
        indices.append((tri[::-1] if up else tri)+scene['vertices'])
        vertices.append(v)
        scene['vertices'] += len(v)
        scene['indices'] += len(tri)
        if power:
            n = int(np.ceil(length/1.8))
            for a,b,c,_ in poses:
                for j in range(n):
                    p = (a,b-.007,c)+u*length*((j+.5)/n-.5)
                    expected.append((*p,power/n))

    add('dom.lights.market',345,-6.9,-52,.94)
    add('dom.retail.lights.bar',355,-6.9,-49,2.3*.30,width=.060,length=2.3)
    add('dom.claim.ceiling.north',143,-13.8,-42,.92)
    add('t2.lights.dom.cloud',818,-13.957,940,2.917*.38,width=.054,length=2.917,angle=.827)
    add('reclaim.ceiling.single',-139,-13.8,-33,1.18,copies=4)
    add('service.ceiling.stairs',-23,-2.1,-7,.78)
    add('service.shell.waiting',55,-2.1,-8,.85,width=.6,length=.6,rgb='FFF7EC')
    add('ingress.ceiling.hall',36,-1.6,-78,.92)
    add('ingress.mast.north',-72,-1.6,-65,.71)
    add('ingress.shop.strip',-33,-1.6,-68,.16*4.9,width=.12,length=4.9,angle=np.pi/2)
    add('wingin.lights.return.n',-740,-1.75,-87,2.91*.26,width=.166,length=2.91)
    add('lounge.lights.seats',335,-1.8,-26,.76)
    add('card.lights.north',-121,-1.8,-105,.76)
    add('busgate.lights.103',-416,-15.0,-96,.77)
    add('food.lights.street',40,-8.3,-22,.20*2.5,width=.065,length=2.5)
    add('wstop.lights.SouthEnd',743,-9.,-95,.72,rgb='FFF7EC')
    add('wstop.lights.NorthMid',-440,-9.,-92,.22*1.16,width=.061,length=1.16,rgb='FFEBCE')
    add('curb.lights.canopy',3.6,-13.34,34.817,.92,width=.247,length=.277,rgb='FFF2D8')
    add('curb.lights.strip',-17.,-13.34,29.36,.30*2.4,width=.087,length=2.4)
    add('curb.4f.lobby',-17.,2.33,28.,0.,rgb='FFECCD')
    add('wstop.fittings.NorthMid',-440,-10.,-92,0.)
    add('t2.ceiling.border',516,-9.4,940,1.35)
    add('t2.curb.arrival',743,-14.9,895,.90)
    # Identical high-bay meshes either side of the enclosed domestic hall.
    add('t2.ceiling.highbay.7.17',803,-12.68,1021,3.45,width=.331,length=.348)
    add('t2.ceiling.highbay.7.17',788,-12.68,1021,1.35,width=.331,length=.348)
    add('t2.ceiling.highbay.7.17',803,-12.68,996,1.35,width=.331,length=.348)
    add('dom.checkin.lights.gk',110,-8.65,-13,.30*2.25,width=.093,length=2.25)
    add('service.stair.enclosure',-34,-6.8,-7,.55,width=.14,length=.14)
    add('ingress.shop.shell.0',66,-1.4,-57,.16,width=.10,length=.10)
    add('aero.lights.bridge',0,-8.4,174.2,.96)
    add('aero.ceiling.bridge',0,-8.4,177.8,.96)
    add('aero.curb.bus',94,-14.4,218.,.24*3.2,width=.083,length=3.2)
    add('wingin.lights.bridge.35',845,-11.28,-44,.26*2.72,
        width=.114,length=2.72,angle=.617,pitch=.052)
    add('service.screen',50,-2,-7,0.,rgb='FFFFFF')
    add('t2.ceiling.back',701,-13,1010,0.,up=True)
    add('t2.ceiling.blue',702,-13,1010,0.,rgb='1250FF')
    add('t2.ceiling.glass',703,-13,1010,0.,glass=True)
    add('t2.ceiling.label',704,-13,1010,0.,kind=15)
    add('wingin.lining',-739,-1.75,-88,0.)
    (folder/'KIX.json').write_text(json.dumps(scene))
    (folder/'KIX.mesh').write_bytes(np.concatenate(vertices).tobytes()+np.concatenate(indices).tobytes())
    lights.make_lights(folder)
    lamps,bins = read(folder)
    np.testing.assert_allclose(lamps[:,:4],expected,atol=.0001,rtol=0.)
    np.testing.assert_allclose(lamps[-2:,7],.114*np.sqrt(3.)*.5,atol=.0001)
    check_sources(folder,lamps,bins)
    # Direct samples beneath the fixtures on both islands. The channel and
    # the cells just outside T2 are not allowed to wrap into either grid.
    points = lamps[:,:3]-(0.,3.,0.)
    np.testing.assert_allclose(indexed(points,lamps,bins),potential(points,lamps))
    void = np.array([(550.,-18.6,z) for z in (176.,495.,799.99,1120.)])
    assert not indexed(void,lamps,bins).any()
    mean,loss,seam = zone('T2 cloud',816.,820.,-18.6,938.,942.,lamps,bins)
    assert .01<mean<.1 and loss<.0001 and seam<.0001
    mean,loss,seam = zone('Aero link',-2.,2.,-11.7,172.,180.,lamps,bins)
    assert .03<mean<.2 and loss<.0001 and seam<.0001
    scene['surfaces'][3]['instances'][0] = (818,-14.,100.,90)
    (folder/'KIX.json').write_text(json.dumps(scene))
    try:
        list(lights._emitters(folder))
    except ValueError as err:
        assert 't2.lights.dom.cloud' in str(err)
    else:
        raise AssertionError('out-of-grid T2 lamp was silently dropped')


def check_sources(folder, lamps, bins):
    """Catch a stale lamp table or a room with no downward-facing lamps.

    Probe the grid under actual fixtures in every new area. Use mesh order
    to sample across floors without relying on a fixed set of camera poses.
    """
    scene = json.loads((folder/'KIX.json').read_text())
    groups = {g['name'].split('.')[0] for g in scene['surfaces']
              if g['name'].startswith(lights.NEW_ROOMS) and
              ('.ceiling' in g['name'] or '.lights' in g['name'])}
    counts = Counter()
    samples = {key:[] for key in groups}
    for i,(name,v) in enumerate(lights._emitters(folder)):
        if i>=len(lamps) or not np.array_equal(lamps[i],np.asarray(v,'<f4')):
            raise AssertionError(f'Lamp {i} differs from mesh {name}')
        key = name.split('.')[0]
        counts[key] += 1
        if key in groups:
            samples[key].append(i)
    assert sum(counts.values())==len(lamps)
    assert groups<=counts.keys(), f'No downlights extracted in {groups-counts.keys()}'
    for name in sorted(groups):
        indices = samples[name]
        selected = np.linspace(0,len(indices)-1,min(len(indices),24),dtype=int)
        points = lamps[np.array(indices)[selected],:3].copy()
        points[:,1] = np.maximum(points[:,1]-2.5,-19.95)
        full = potential(points,lamps)
        after = indexed(points,lamps,bins)
        loss = abs(after-full).max()
        print(f'{name:12} {len(indices)} lamps, {len(points)} probes, max loss {loss:.5f}')
        assert (after>0.).all() and loss<.015, name


def check(folder):
    lamps,bins = read(folder)
    check_sources(folder,lamps,bins)
    print(f'{len(lamps)} lights, {sum(bool(len(a)) for a in bins)} occupied cells')
    results = [zone(*sample,lamps,bins) for sample in (
        ('Station',-7.,7.,-11.7,96.,158.),
        ('Station link',4.3,10.9,-11.7,37.,83.7),
        ('Canyon deck',-10.,-4.5,0.,4.,26.),
        ('Arrivals bridge',4.7,11.7,-18.6,3.,22.),
        ('Arrivals side',-10.,-4.5,-18.6,3.,25.),
        ('Arrivals shops',-38.,38.,-18.6,-3.,.7),
        ('2F gallery',-40.,40.,-11.7,-3.,.7),
        ('3F gallery',-40.,40.,-5.,-3.,.7),
        ('4F counter',-18.9,-17.,0.,-41.,-19.),
        ('3F control',-67.,-60.,-4.8,-54.,-38.),
        ('Concourse',-38.,38.,-11.7,-99.,-85.),
        ('Shopfronts',-38.,38.,-11.7,-86.5,-83.6),
        ('Gate lounge',-50.4,-38.4,-11.7,-108.,-100.),
        ('Wing',680.,721.,-11.7,-98.,-89.),
        ('Shuttle',142.,175.,-4.8,-94.,-87.),
    )]
    values = np.array(results)
    assert values[:,0].min()>.005 and values[:,0].max()<.55
    assert values[:,1:].max()<.015, 'direct irradiance changes abruptly at a grid plane'
    check_faces(lamps,bins)


if __name__=='__main__':
    check_grid()
    with TemporaryDirectory() as temp:
        fixture(Path(temp))
    if sys.argv[1:]!=['--fixture']:
        check(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'Assets'/'Cooked')
