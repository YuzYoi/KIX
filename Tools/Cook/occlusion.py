"""Find complete opaque rectangles in the actual GLB triangle stream.

Each half must contain the diagonal and a unique opposite corner. No holes
are filled, and no screen-space guesses are needed. Keep the source group's
visibility range and group ID so an absent instance cannot hide another.
"""
import numpy as np


def panels(world, points, indices, kinds=None):
    # Work on one mesh at a time. Expanding every triangle, including remote
    # aircraft and traffic, previously took several scene-sized temporaries.
    indices=indices.reshape(-1)
    result=[]
    for i,g in enumerate(world['surfaces']):
        if (g['glass'] or g['count']<6 or g['name'].startswith((
                'traffic.','fleet.','jetway.','people.','train_','lift.','island.',
                'station.site','air_aircraft','air_stand','cars.','roadstock.'))):
            continue
        if kinds is None and g.get('treads'):
            continue
        tri=indices[g['first']:g['first']+g['count']].reshape(-1,3)
        p=points[tri]
        lo,hi=p.min(1),p.max(1)
        span=hi-lo
        ordered=np.sort(span,axis=1)
        rows=np.flatnonzero((ordered[:,0]==0) & (ordered[:,1]>1.4) &
                            (ordered[:,1]*ordered[:,2]>13.))
        if not len(rows):
            continue
        # Select only full static quads. In particular, moving treads can
        # share a draw with the concrete walls around an open stairwell.
        corners=(p[rows]==lo[rows,None,:]) | (p[rows]==hi[rows,None,:])
        rows=rows[corners.all(axis=(1,2))]
        if kinds is not None:
            rows=rows[~np.isin(kinds[tri[rows]]&15,(3,10,11)).any(axis=1)]
        candidates={}
        for idx in rows:
            axis=int(np.argmin(span[idx]))
            u,v=(axis+1)%3,(axis+2)%3
            # These four integer keys correspond to the four physical corners.
            corners=((p[idx,:,u]==hi[idx,u]).astype('i')
                     + 2*(p[idx,:,v]==hi[idx,v]))
            if len(set(corners))!=3:continue
            missing=6-int(sum(corners))
            key=(axis,float(lo[idx,axis]),float(lo[idx,u]),float(lo[idx,v]),
                 float(hi[idx,u]),float(hi[idx,v]))
            seen=candidates.setdefault(key,set())
            seen.add(missing)
            if (3-missing) not in seen:continue
            seen.clear()
            for j,inst in enumerate(g['instances']):
                result.append([i,j,axis,key[1]+inst[axis],key[2]+inst[u],key[3]+inst[v],
                               key[4]+inst[u],key[5]+inst[v]])
    # Remove opposite duplicates, but never join nearly coplanar panels.
    result=sorted(set(map(tuple,result)))
    print('Opaque rectangles',len(result))
    return result
