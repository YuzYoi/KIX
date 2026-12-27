"""Check local sign visibility before cooking, in Blender metres.

python3 -B Tests/SignClearance.py [Assets/GLB/KIX.glb] [--all]

Probe the outward face of each fixed graphic. Allow up to 5% coverage
in the first 80 mm for clock rims and LCD dividers. Full-size panels also
need 80% clear within 350 mm. Geometry cutting through the interior fails
even when viewed edge-on. TRK merchandise in front of its own decorative
backing is reported separately beyond 80 mm. Local mounting checks only.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import struct
import sys

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'Tools/Cook'),str(ROOT/'Tools/Blender')]
import finishes
from t2_international import _CARTONS, WHITE

CLOSE,APPROACH=.08,.35
EPS=.00008  # Include coincident sheets, allowing for float32 at the wing tips.


class Labels(list):
    """(mesh, material) pairs with mount origins for paired TRK displays."""
    def __init__(self):
        super().__init__()
        self.origins={}


def stock_roles(labels):
    """Match only the stock and printed inner rail of the SAME display.

    t2_international._display instantiates the near-field goods at exactly
    the cabinet translation, with the same orientation and style modulo 4.
    Without this evidence the ordinary clearance rules always apply.
    """
    roles=np.zeros(len(labels),'i4')
    fixtures={}
    for oid,xyz in getattr(labels,'origins',{}).items():
        mesh,mat=labels[oid]
        m=re.fullmatch(r't2\.int\.trk\.(island[0-5]|product[0-3])\.(0\.-?1|-?1\.0)',mesh)
        if not m:continue
        style=int(m[1][-1])%4
        backing=m[1].startswith('island')
        if backing:
            if mat!=f'sign:t2_print_int_pack{style}':continue
        else:
            # Only cartons, their white labels and the two bottle caps.
            # The light hood, shelf rail and any other graphics still count.
            cap=('metal:D9B776','DFDBD2',None,None)[style]
            if mat not in (*_CARTONS[style],WHITE,cap):continue
        fixture=fixtures.setdefault((xyz,m[2],style),len(fixtures)+1)
        roles[oid]=fixture if backing else -fixture
    return roles


def panels(tri,owners,uv=None):
    """Group a flat print by shared, oppositely wound edges.

    Split vertices can carry the same position and UV. A shared corner, a
    reset in the artwork coordinates, a second copy, or the next facet of
    a cylindrical wrap must not pool two independent tests.
    """
    a,b,c=tri.astype(float,copy=False).transpose(1,0,2)
    n=np.cross(b-a,c-a)
    size=np.linalg.norm(n,axis=1)
    if not (size>1e-8).all():raise ValueError('Degenerate sign')
    n/=size[:,None]
    coords=tri if uv is None else np.concatenate((tri,uv),axis=2)
    parent=list(range(len(tri)))
    def root(i):
        while i!=parent[i]:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    edges={}
    # For cutting geometry, only the outside border is a mounting seam.
    # Barycentric coordinates are ordered (weight of b, c, a).
    margin=np.full((len(tri),3),.01)
    mate=np.full(len(tri),-1)
    if uv is None:
        _,ids,sizes=np.unique(owners,return_inverse=True,return_counts=True)
        pair=sizes[ids]==2
    else:
        # Preserve separate rectangular cells, including bent relief tiles,
        # even where their UV coordinates continue across tile borders.
        axes=(uv==np.roll(uv,-1,axis=1)).sum(2)
        rect=(axes==1).sum(1)==2
    for i,face in enumerate(coords):
        u,v,w=map(tuple,face)
        for k,(p,q) in enumerate(((u,v),(v,w),(w,u))):
            adjacent=edges.pop((owners[i],q,p),None)
            if adjacent is not None:
                j,l=adjacent
                dot=n[i]@n[j]
                diagonal=pair[i] if uv is None else rect[i] and rect[j] and axes[i,k]==0
                if dot>.999999 or (diagonal and dot>0):
                    if diagonal:mate[i]=mate[j]=min(i,j)
                    parent[root(i)]=root(j)
                    margin[i,(k+1)%3]=margin[j,(l+1)%3]=-1e-8
            else:edges[owners[i],p,q]=(i,k)
    groups=np.array([root(i) for i in range(len(parent))])
    if uv is not None:
        # A general polygon can contain a rectangular subset. Split only
        # components that break down completely into UV rectangles.
        tiled=np.ones(len(tri),bool)
        tiled[groups[mate<0]]=False
        groups=np.where(tiled[groups],mate,groups)
    return np.unique(groups,return_inverse=True)[1],margin


def scene(path):
    """Read indexed, translation-only GLB meshes as in Artwork.py."""
    raw=np.memmap(path,dtype='u1',mode='r')
    magic,version,size,n,chunk=struct.unpack_from('<4s4I',raw)
    if (magic,version,size,chunk)!=(b'glTF',2,len(raw),0x4e4f534a):
        raise ValueError(f'Invalid GLB header in {path}')
    gl=json.loads(raw[20:20+n].tobytes())
    length,tag=struct.unpack_from('<I4s',raw,20+n)
    data=memoryview(raw)[28+n:]
    if tag!=b'BIN\0' or length!=len(data):raise ValueError('Invalid GLB buffer')
    def array(i):
        a=gl['accessors'][i]
        b=gl['bufferViews'][a['bufferView']]
        t=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        if b.get('buffer',0) or 'sparse' in a:raise ValueError(f'Unsupported accessor {i}')
        w={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
        offset=b.get('byteOffset',0)+a.get('byteOffset',0)
        return np.ndarray((a['count'],w),t,data,offset,(b.get('byteStride',w*t.itemsize),t.itemsize))

    instances=defaultdict(list)
    for node in gl['nodes']:
        if 'mesh' not in node:continue
        if {'matrix','scale','rotation','children'}.intersection(node):
            raise ValueError('Expected only translation on '+node['name'])
        x,z,ny=node.get('translation',(0,0,0))
        instances[node['mesh']].append((x,-ny,z))
    # Allocate the instance-expanded scene just once. A large scene has
    # millions of opaque triangles, only a small subset carry artwork.
    jobs=[]
    total=0
    for mid,places in instances.items():
        mesh=gl['meshes'][mid]
        name=mesh['name']
        if name.startswith('traffic.'):continue  # Animated in aircraft-local space.
        offsets=np.asarray(places,'f4')[:,None,None,:]
        for p in mesh['primitives']:
            mat=gl['materials'][p['material']]['name']
            if mat.startswith('glass:'):continue
            if p.get('mode',4)!=4:raise ValueError('Expected triangles on '+name)
            count=gl['accessors'][p['indices']]['count']//3*len(places)
            jobs.append((p,name,mat,offsets,total,total+count))
            total+=count
    triangles=np.empty((total,3,3),'f4')
    owner=np.empty(total,'i4')
    labels,targets=Labels(),[]
    for p,name,mat,offsets,start,end in jobs:
        v=array(p['attributes']['POSITION'])[:,[0,2,1]]
        v[:,1]*=-1
        if not np.isfinite(v).all():raise ValueError('Non-finite geometry on '+name)
        ix=array(p['indices']).reshape(-1,3)
        tri=v[ix]
        world=triangles[start:end]
        np.add(tri,offsets,out=world.reshape(len(offsets),-1,3,3))
        if mat.startswith('sign:') and not mat.startswith('sign:paint_'):
            if 'TEXCOORD_0' not in p['attributes']:raise ValueError(f'Missing UV for {mat} on {name}')
            uv=array(p['attributes']['TEXCOORD_0'])[ix]
            if not np.isfinite(uv).all():raise ValueError(f'Invalid UV for {mat} on {name}')
            group,_=panels(tri,np.zeros(len(tri),int),uv)
            count=group.max()+1
            # An owner is unique to the print and its physical instance.
            ids=group+np.arange(len(offsets))[:,None]*count
            owner[start:end]=len(labels)+ids.ravel()
            labels.extend([(name,mat)]*(count*len(offsets)))
            idx=np.arange(start,end)
            if finishes.sign_finish(mat[5:],name)==finishes.PAPER:
                # Small packaging remains an obstacle. Use the whole area
                # of a printed face, independent of its tessellation.
                a,b,c=world.transpose(1,0,2)
                area=np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
                idx=idx[np.bincount(ids.ravel(),area)[ids.ravel()]>=.10]
            targets.append(idx)
        elif name.startswith('t2.int.trk.product'):
            # Identical products on neighbouring islands are not interchangeable.
            owner[start:end].reshape(len(offsets),-1)[:]=len(labels)+np.arange(len(offsets))[:,None]
            labels.extend([(name,mat)]*len(offsets))
        else:
            owner[start:end]=len(labels)
            labels.append((name,mat))
        if name.startswith('t2.int.trk.product') or (
                name.startswith('t2.int.trk.island') and mat.startswith('sign:t2_print_int_pack')):
            for xyz,rows in zip(offsets[:,0,0],owner[start:end].reshape(len(offsets),-1)):
                for oid in np.unique(rows):labels.origins[oid]=tuple(xyz)
    if not any(map(len,targets)):raise ValueError('No installed signs')
    return triangles,owner,labels,np.concatenate(targets)


def candidates(lo,hi,triangles):
    """Split the sign boxes at their median and prune opaque triangles by bounds."""
    def visit(ids,obs):
        a=lo[ids].min(0)
        b=hi[ids].max(0)
        for k in range(3):
            obs=obs[(low[k,obs]<=b[k])&(high[k,obs]>=a[k])]
            if not len(obs):return
        if len(ids)<=24:
            mask=np.ones((len(ids),len(obs)),bool)
            for k in range(3):
                mask&=(low[k,obs]<=hi[ids,k,None])&(high[k,obs]>=lo[ids,k,None])
            i,j=mask.nonzero()
            yield ids[i],obs[j]
        else:
            axis=np.argmax(b-a)
            half=len(ids)//2
            order=ids[np.argpartition(lo[ids,axis]+hi[ids,axis],half)]
            yield from visit(order[:half],obs)
            yield from visit(order[half:],obs)
    # Bound scratch space for the six float32 box coordinates (~55 MiB).
    pairs=[]
    batch=2_400_000
    for base in range(0,len(triangles),batch):
        chunk=triangles[base:base+batch]
        a,b,c=chunk.transpose(1,0,2)
        low=np.empty((3,len(chunk)),chunk.dtype)
        high=np.empty_like(low)
        for k in range(3):
            np.minimum(a[:,k],b[:,k],out=low[k])
            np.minimum(low[k],c[:,k],out=low[k])
            np.maximum(a[:,k],b[:,k],out=high[k])
            np.maximum(high[k],c[:,k],out=high[k])
        for i,j in visit(np.arange(len(lo),dtype='i4'),np.arange(len(chunk),dtype='i4')):
            pairs.append(np.stack((i,base+j)))
        del low,high
    return np.concatenate(pairs,axis=1) if pairs else np.empty((2,0),'i4')


def crossings(q,margin,targets):
    """Test even edge-on dividers that cast no measurable shadow.

    Intersect each straddling triangle with the print plane. Clip that segment
    against the sign triangle, allowing a 1% margin for mounting seams.
    """
    z=q[:,:,2]
    ids=np.flatnonzero((z.min(1)<-EPS)&(z.max(1)>EPS))
    edge=q[ids]
    other=np.roll(edge,1,axis=1)
    cut=(edge[:,:,2]>0)!=(other[:,:,2]>0)
    p=edge[cut]
    d=other[cut]-p
    xy=p[:,:2]-d[:,:2]*(p[:,2:]/d[:,2:])
    a,b=np.column_stack((xy,1-xy.sum(1))).reshape(-1,2,3).transpose(1,0,2)
    limit=margin[targets[ids]]
    t=np.divide(limit-a,b-a,out=np.zeros_like(a),where=a!=b)
    entry=np.where(b>a,t,0.).max(1)
    leave=np.where(b<a,t,1.).min(1)
    return ids[(entry<leave)&(np.maximum(a,b)>limit).all(1)]


def audit(triangles,owner,labels,signs,verbose=False):
    owner=np.asarray(owner)
    signs=np.asarray(signs)
    plates=triangles[signs].astype(float)
    origin,b,c=plates.transpose(1,0,2)
    u,v=b-origin,c-origin
    n=np.cross(u,v)
    scale=np.linalg.norm(n,axis=1)[:,None]
    if not (scale>1e-8).all():raise ValueError('Degenerate sign')
    n/=scale
    # Use minimum triangle altitude to distinguish a broad surface from
    # a narrow facet on a wrap. All facets still get the close test.
    altitude=scale[:,0]/np.linalg.norm(plates-np.roll(plates,1,axis=1),axis=2).max(1)
    group,margin=panels(plates,owner[signs])
    counts=np.bincount(group)
    area=np.bincount(group,scale[:,0])
    height=np.full(len(counts),np.inf)
    np.minimum.at(height,group,altitude)
    # A triangulated disc can have tiny wedges. For a general planar
    # polygon, area / diameter equals a rectangle's diagonal altitude.
    for k in np.flatnonzero(counts>2):
        vertices=np.unique(plates[group==k].reshape(-1,3),axis=0)
        diameter=max(np.linalg.norm(vertices-p,axis=1).max() for p in vertices)
        height[k]=area[k]/(2*diameter)
    large=height>=.20
    length=np.where(large[group],APPROACH,CLOSE)
    shift=n*length[:,None]
    i,j=candidates(plates.min(1)+np.minimum(shift,0)-EPS,
                   plates.max(1)+np.maximum(shift,0)+EPS,triangles)
    keep=j!=signs[i]
    i,j=i[keep],j[keep]
    # Sign-local coordinates are barycentric u,v and signed distance in metres.
    inv=np.stack((np.cross(v,n)/scale,np.cross(n,u)/scale,n),axis=1)
    q=np.einsum('ijk,ilk->ijl',triangles[j]-origin[i,None],inv[i])
    x,y,z=q.transpose(2,0,1)
    keep=(x.max(1)>0)&(y.max(1)>0)&((x+y).min(1)<1)&(z.max(1)>=-EPS)&(z.min(1)<=length[i])
    # A divider exactly on an internal diagonal may cast no shadow on
    # either half. Test the cuts before pruning by projected area.
    cut=np.zeros(len(q),bool)
    cut[crossings(q,margin,i)]=True
    keep|=cut
    cuts=np.flatnonzero(cut[keep])
    i,j,q=i[keep],j[keep],q[keep]
    del x,y,z,keep,cut

    # Fibonacci sampling avoids locking onto the pitch of LCD mullions.
    # Count each probe once, with priority 3 close > 2 approach > 1 stock
    # on its own printed backing > 0 clear. A foreign obstruction behind
    # authorised stock still counts. Cuts are always unconditional.
    roles=stock_roles(labels)
    lining=roles[owner[signs[i]]]
    stock=(lining>0)&(roles[owner[j]]==-lining)
    count=987
    k=np.arange(count)+.5
    r=np.sqrt(k/count)
    probes=np.column_stack((1-r,r*((k*.61803398875)%1)))
    depth=np.zeros((len(signs),count),'u1')
    score=np.zeros(len(q),int)
    p=q[:,0]
    u=q[:,1]-p
    v=q[:,2]-p
    det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
    ids=np.flatnonzero(abs(det)>1e-10)
    for start in range(0,len(ids),384):
        s=ids[start:start+384]
        x,y=(probes-p[s,None,:2]).transpose(2,0,1)
        a=(x*v[s,1,None]-y*v[s,0,None])/det[s,None]
        b=(y*u[s,0,None]-x*u[s,1,None])/det[s,None]
        d=p[s,2,None]+a*u[s,2,None]+b*v[s,2,None]
        hit=(a>=0)&(b>=0)&(a+b<=1)&(d>=-EPS)&(d<=length[i[s],None])
        rows,cols=hit.nonzero()
        level=np.where(d[rows,cols]<=CLOSE,3,np.where(stock[s[rows]],1,2))
        np.maximum.at(depth,(i[s[rows]],cols),level)
        # Prefer an actual obstruction in the diagnostic, even if most
        # rays also hit the intended products in front of the backing.
        score[s]=hit.sum(1)
        actual=~stock[s]&(score[s]>0)
        goods=stock[s]
        if goods.any():actual[goods]=(hit[goods]&(d[goods]<=CLOSE)).any(1)
        score[s]+=count*actual
    score[cuts]=2*count+1
    dominant=np.full(len(counts),-1)
    order=np.argsort(-score,kind='stable')
    faces,first=np.unique(group[i[order]],return_index=True)
    dominant[faces]=j[order[first]]
    crossed=np.zeros(len(counts),bool)
    crossed[group[i[cuts]]]=True
    def coverage(mask):
        return np.bincount(group,mask.mean(1)*scale[:,0])/area
    near=coverage(depth==3)
    front=coverage(depth>=2)
    goods=coverage(depth==1)
    fail=crossed|(near>.05)|(large&(front>.20))
    for idx in np.flatnonzero(fail|(verbose&((front+goods)>0))):
        selected=np.flatnonzero(group==idx)
        name,key=labels[owner[signs[selected[0]]]]
        pos=np.average(plates[selected].mean(1),axis=0,weights=scale[selected,0])
        obstacle=labels[owner[dominant[idx]]]
        info=f'near {near[idx]:.2%} facing {front[idx]:.2%}'
        if goods[idx]:info+=f' own stock {goods[idx]:.2%}'
        print('ERROR' if fail[idx] else 'Review',key,'on',name,'at',pos.round(3),
              info,'crossed by' if crossed[idx] else 'behind',*obstacle)
    print(f'Sign clearance: {len(large)} panels/strips, {large.sum()} large, '
          f'{depth.size} rays, {np.count_nonzero(goods)} stocked backings, '
          f'{crossed.sum()} cuts, {fail.sum()} failures.')
    return int(fail.any())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path',nargs='?',type=Path,default=ROOT/'Assets/GLB/KIX.glb')
    parser.add_argument('--all',action='store_true',help='Also list acceptable occlusions')
    args=parser.parse_args()
    sys.exit(audit(*scene(args.path),args.all))
