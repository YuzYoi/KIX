"""Validate the exported meters/axes/cameras and flatten the KIX GLB to GPU-ready buffers."""
import json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image
from signs import signs
from finishes import sign_finish
from finish import make_surface
from daylight import make_sky
from materials import make_materials
from edges import finish_edges
from panels import map_panels
from lights import make_lights
import occlusion

ASSETS=Path(__file__).resolve().parents[2]/'Assets'
OUT=ASSETS/'Cooked'
KINDS=['base','metal','light','glass','floor','leaf','wall','roof','sign','silk','up','down','veil','print','paper','lightbox']

# Artwork uses the upper nibble for the page. Pages 14/15 carry liveries.
# For untextured geometry bit 7 tags airframes, bits 4..6 select a finish.
# A mask derived from painted characters would turn navy logos into windows.
def aircraft_surface(name,kind,col,material):
    if kind=='sign':
        window=material=='sign:paint_cz_cabin' or (
            material=='sign:paint_fleet_trim' and name.endswith('.windows'))
        if window: return 'FA11FA',0
        # Dynamic cabins use the solid glass swatches below. Their body
        # borrows two trim charts only for the fan disks, never for panes.
        if material=='sign:paint_fleet_trim':
            if name.startswith('traffic.') and name.endswith('.body'): return 'FA83FA',0
            return 'FA52FA',0
        return col,0
    if col in {'172C3B','254459','182C3C','162935','1A3341','233948','2C4351','375366'}:
        return col,1  # laminated cockpit glass
    if col in {'202B32','22282D','2D3336','111F27','101E29'}:
        return col,2  # tires and rubber seals
    if kind=='metal':
        return col,3 if col in {'AAB6BD','B0B9BA','92A7B3','BFC8CA'} else 4
    if col in {'A2ADB2','8B939A','ABB6BB','8C9DAB','A1AFBC','697D8B'}:
        return col,5
    return col,0

def lathe_indices(grid,idx,points):
    """Every other meridian and hoop. Same edge points, normals and lighting.
    The extra index view is never a collidable or shadow-duplicating object.
    """
    coords=np.rint(grid).astype(np.int32)
    assert np.allclose(coords,grid,atol=.0001,rtol=0)
    order=np.lexsort((coords[:,0],coords[:,1]))
    n=1+coords[:,0].max()
    assert n%2==0 and len(order)%n==0
    rings=order.reshape(-1,n)
    assert np.all(coords[rings,0]==np.arange(n)) and np.all(np.ptp(coords[rings,1],axis=1)==0)
    # A run can be discontinuous: two papers of different colours have
    # separate material primitives. Count rings per shade from its faces.
    count=len(rings)-len(idx)//(6*n)
    assert count>0 and len(rings)%count==0
    full=rings.reshape(count,-1,n)
    assert full.shape[1]%2==1 and np.all(np.diff(coords[full[:,:,0],1],axis=1)==1)
    coarse=full[:,::2,::2]
    a,b=coarse[:,:-1],coarse[:,1:]
    tri=np.stack((a,np.roll(a,-1,axis=2),b,b,np.roll(a,-1,axis=2),np.roll(b,-1,axis=2)),axis=-1)
    # Err on the side of retaining detail if the designer changes the profile.
    assert np.all(np.diff(points[full[:,:,0],1],axis=1)>0)
    interp=(points[full[:,:-2:2]]+points[full[:,2::2]])*.5
    assert np.linalg.norm(interp-points[full[:,1::2]],axis=3).max()<.005
    return tri.astype('<u4').reshape(-1,1)


def sign_edges(points,uv,indices):
    # glTF UVs run from the top left to the bottom right. Use each triangle
    # separately so a batch of signs with the same artwork can mix sizes.
    tri=indices.reshape(-1,3)
    span=np.ptp(points[tri],axis=1)
    wh=np.column_stack((np.hypot(span[:,0],span[:,2]),span[:,1]))
    size=np.zeros_like(uv)
    size[tri]=wh[:,None,:]
    return np.hstack((uv*size,(1.-uv)*size)).astype('<f2')


def pane_optics(name):
    """Approximate coating reflectance and optical depth for one whole pane.

    The material palette identifies glazing types. No measured spectra are
    available. Display covers are AR coated. Shafts retain a cooler laminate.
    The overhead daylight film is handled separately in the renderer.
    """
    if name.startswith(('station.road.car','station.road.pickup.','station.road.taxis','cars.car.')):
        return .080,.25
    if name.startswith(('station.road.coaches','cars.coach.','busgate.coach.')):
        return .095,.38
    if name.startswith(('dep.schedules','station.gates.','arr.counter')):
        return .013,.004
    if name.startswith(('Canyon ochre','Canyon red','can.lift','lift.','can.redshafts','can.shafts')):
        return .036,.047
    if name.startswith(('air_shell_', 'air_end_', 'Canyon grid','Hall ends','Main truss','station.shell')):
        return .032,.018
    if name.startswith(('train_','air_station_')):
        return .021,.013
    if name.startswith(('retail.','air_shop_','arrc.', 'can.arcade','can.shopfront','station.service')):
        return .019,.008
    return .024,.009


BANKS=16

def sign_page(key):
    # The coarse banks stay resident. Keep route arrows and gate numbers
    # permanently sharp, even during a jump to the opposite wing.
    if key.startswith('st_'):return 1
    if key.startswith(('arr_','arc_','can_')):return 2
    if key.startswith(('dep_lcd_desk_','dep_tower_','dep_link_','dep_kiosk','dep_bagui')):return 12
    if key.startswith(('dep_','k_letter')):return 3
    if key.startswith(('shop_','air_packs','food_')) or key in (
            'air_tea','air_books','air_duty','air_market','air_gift','air_parfum'):return 4
    if key.startswith(('seat_','flight_','air_map_','air_wing_','air_gallery_')) or key in ('air_board','air_cart_card'):return 5
    if key.startswith(('dom_','domestic_')):return 6
    if key.startswith('reclaim_'):return 7
    if key.startswith('ingress_'):return 8
    if key.startswith(('wingin_','busgate_','wstop_')):return 9
    if key.startswith('t2_'):return 10
    if key.startswith(('service_','amenities_','lounge_','card_')):return 11
    if key.startswith(('cars_','roadstock_','aero_','curb_')):return 13
    if key.startswith('paint_cz_'):return 14
    if key.startswith('paint_'):return 15
    return 0


def checkin_sheet(images, views):
    # Match the finder's first-use order, not the page packer's size order.
    # Off screens have no sprite. Reuse the actual 3D artwork before padding.
    keys=list(dict.fromkeys(key for _,key,*_ in views if key.startswith('dep_lcd_desk_')))
    if not keys:
        raise ValueError('Missing active check-in screens')
    w,h=224,124
    sheet=Image.new('RGB',(8*w,((len(keys)+7)//8)*h),'white')
    for i,key in enumerate(keys):
        card=images[key].convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
        sheet.paste(card,(i%8*w,i//8*h))
    sheet.save(OUT/'Desks.png',optimize=True)


def make_atlas(materials,desks=None):
    data=signs()
    images={m[5:]:data[m[5:]] for m in materials if m.startswith('sign:')}
    if desks is not None:checkin_sheet(images,desks)
    coords={}
    pad=10
    for page in range(BANKS):
        bank={k:i for k,i in images.items() if sign_page(k)==page}
        order=sorted(bank.items(),key=lambda e:(-e[1].height,-e[1].width,e[0]))
        def layout(width):
            xy={}
            rows=[]
            extent=0
            for key,im in order:
                w,h=im.width+2*pad,im.height+2*pad
                row=max((r for r in rows if r[0]+w<=width and r[2]>=h),
                        key=lambda r:r[0],default=None)
                if row is None:
                    row=[0,extent,h]
                    rows.append(row)
                    extent+=h
                xy[key]=(row[0]+pad,row[1]+pad)
                row[0]+=w
            height=max(64,(extent+63)//64*64)
            return width*height,max(width,height),width,height,xy
        minWidth=max((im.width+2*pad for im in bank.values()),default=64)
        layouts=[layout(w) for w in range((minWidth+63)//64*64,4097,64)]
        if not layouts:raise ValueError(f'Sign tile wider than 4096 in bank {page}')
        _,_,width,height,xy=min((r for r in layouts if r[3]<=8192),key=lambda r:r[:2])
        full=Image.new('RGB',(width,height))
        for key,(x,y) in xy.items():
            im=images[key]
            buf=np.pad(np.asarray(im.convert('RGB')),((pad,pad),(pad,pad),(0,0)),mode='edge')
            full.paste(Image.fromarray(buf),(x-pad,y-pad))
            coords[key]=(page,(x+.5)/width,(y+.5)/height,(im.width-1)/width,(im.height-1)/height)
        # Retain PNGs in the cook directory for independent colour/readback
        # tests. Runtime tiles have the same channel order as MTKTextureLoader.
        for suffix,image in (('',full),('.small',full.resize((width//4,height//4),Image.Resampling.BOX))):
            stem=f'Signs{page}{suffix}'
            image.save(OUT/(stem+'.png'))
            if page==0 and suffix:continue
            with (OUT/(stem+'.bin')).open('wb') as f:
                f.write(struct.pack('<II',*image.size))
                for y in range(0,image.height,256):
                    strip=image.crop((0,y,image.width,min(y+256,image.height)))
                    f.write(strip.convert('RGBA').tobytes('raw','BGRA'))
        print('Sign bank',page,len(xy),width,height)
    return coords


def pack_materials():
    # Normal XY, albedo detail and roughness use all four independent channels.
    # Bypass image-loader premultiplication and gamma conversion on the GPU.
    make_materials(OUT)
    with open(OUT/'Materials.bin','wb') as buf:
        for index in range(6):
            with Image.open(OUT/f'P{index}.png') as p:
                assert p.mode=='RGBA' and p.size==(1024,1024)
                buf.write(p.tobytes())


def cook(path):
    OUT.mkdir(exist_ok=True)
    raw=path.read_bytes()
    magic,version,size,n,kind=struct.unpack_from('<4s4I',raw)
    assert magic==b'glTF' and version==2 and size==len(raw) and kind==0x4e4f534a
    gl=json.loads(raw[20:20+n])
    data=memoryview(raw)[28+n:]
    nodes={a['name']:a for a in gl['nodes']}
    world=json.loads(nodes['KIX']['extras']['world'])
    def pos(name):
        return nodes[name].get('translation',[0,0,0])
    for name,target in dict(origin=[0,0,0],south=[14.4,0,0],airside=[0,0,-82.8],up=[0,1,0],crest=[7.2,19,-57.6]).items():
        assert np.linalg.norm(np.subtract(pos('axis_'+name),target))<.001, name
    for name,title,x,y,z,yaw,pitch in world['spots']:
        assert np.linalg.norm(np.subtract(pos('view_'+name),[x,z+1.65,-y]))<.001
        camera=gl['cameras'][nodes['view_'+name]['camera']]['perspective']
        assert abs(np.tan(camera['yfov']*.5)-.67)<.0001, name
        assert abs(camera['aspectRatio']-1.6)<.0001, name
        q=nodes['view_'+name].get('rotation',[0,0,0,1])
        a,b,c,w=q
        f=[-2*(a*c+w*b),-2*(b*c-w*a),2*(a*a+b*b)-1]
        u,v=np.radians([yaw,pitch])
        assert np.linalg.norm(np.subtract(f,[np.sin(u)*np.cos(v),np.sin(v),-np.cos(u)*np.cos(v)]))<.001,name
    mats=[a['name'] for a in gl['materials']]
    atlas=make_atlas(mats,world['counterViews'])
    make_surface(OUT/"Finish.png")
    make_sky(OUT/"Sky.png")
    pack_materials()
    def arr(i):
        a=gl['accessors'][i]
        view=gl['bufferViews'][a['bufferView']]
        cols={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
        dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
        assert 'byteStride' not in view
        return np.frombuffer(data,dtype=dt,count=a['count']*cols,offset=view.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,cols)
    vertex=np.dtype([('p','<f4',3),('n','i1',3),('kind','u1'),('rgba','u1',4),('uv','<f2',2)])
    assert vertex.itemsize==24
    edges=[]
    buffers=[]
    indices=[]
    surfaces=[]
    nv=ni=0
    for mi,mesh in enumerate(gl['meshes']):
        placements=[]
        for node in gl['nodes']:
            if node.get('mesh')==mi:
                assert not any(k in node for k in ('matrix','rotation','scale','children'))
                placements.append([*pos(node['name']),node['extras']['far']])
        assert placements
        for glass in [False,True]:
            first=ni
            distant=[]
            tiles={}
            moving=[]
            low=np.full(3,np.inf)
            high=-low
            for prim in mesh['primitives']:
                mat=mats[prim['material']]
                if mat.startswith('glass:')!=glass:
                    continue
                kind,col=mat.split(':',1) if ':' in mat else ('base',mat)
                attr=prim['attributes']
                pt=arr(attr['POSITION'])
                assert np.isfinite(pt).all()
                low=np.minimum(low,pt.min(0))
                high=np.maximum(high,pt.max(0))
                v=np.zeros(len(pt),dtype=vertex)
                v['p']=pt
                v['n']=np.round(arr(attr['NORMAL'])*127)
                v['kind']=KINDS.index(kind)
                if kind in ('up','down'):
                    # Reuse the two texture coordinates for signed distance from
                    # the bottom comb (Q11) and travel axis + tread pitch (Q15).
                    # No scene-coordinate thresholds in the vertex stage.
                    axis,origin,pitch=world['steps'][mesh['name']]
                    run=(-pt[:,2] if axis<2 else pt[:,0])-origin
                    if axis&1:run=-run
                    # Enclose each 2 m section over a complete moving-step
                    # cycle, including triangles straddling the interval.
                    faces=arr(prim['indices']).reshape(-1,3)
                    # Both components in Terminal.metal are monotone in
                    # travel. Use the decoded end positions to cover the
                    # turn under the comb without crossing the mirror clip.
                    u=np.rint((run+.25)*2048)/2048.-.25
                    step=round(pitch*32768)/32768.
                    ends=[]
                    for travel in (-step*.5,step*.5):
                        moved=pt.copy()
                        moved[:,1]+=travel*.57735027
                        offset=np.maximum(u+travel,.010+.22*(.54*step+u+travel))-u
                        moved[:,2 if axis<2 else 0]+=offset*(-1 if axis in (0,3) else 1)
                        ends.append(moved)
                    swept=np.stack(ends,axis=1)
                    # At the upper landing a 2 m box can poke above the
                    # floor even when every moving step is hidden. Refine
                    # just that end, retaining each triangle's full sweep.
                    mid=run[faces].mean(1)
                    bands=np.floor(mid*.5)
                    top=mid>run.max()-2.5
                    bands[top]=bands.max()+1+np.floor(mid[top]/step)
                    for band in np.unique(bands):
                        pts=swept[faces[bands==band]].reshape(-1,3)
                        moving.append([(pts.min(0)-.0004).tolist(),(pts.max(0)+.0004).tolist()])
                    q=np.rint((run+.25)*2048)
                    assert q.min()>=0 and q.max()<=65535 and 0<pitch<.5, mesh['name']
                    coords=v['uv'].view('<u2')
                    coords[:,0]=q.astype('<u2')
                    coords[:,1]=(axis<<14)|round(pitch*32768)
                elif kind=='glass':
                    reflectance,depth=pane_optics(mesh['name'])
                    if mesh['name'].startswith('cars.car.'):
                        depth={'425f6a':.68,'4b6871':.44}.get(col.lower(),depth)
                    if col.startswith('mesh:'):
                        col=col[5:]
                        reflectance,depth=-1.,1.
                    elif col.startswith('solid:'):
                        col=col[6:]
                        depth=-depth
                    # Glass has no texture lookup. Keep the 24-byte format
                    # and store the signed optical depth in the spare UV.
                    v['uv']=(reflectance,depth)
                elif kind=='sign':
                    bank,x,y,w,h=atlas[col]
                    if bank and not mesh['name'].startswith('traffic.'):
                        # Fit artwork bounds only. A row of counters can share
                        # a large shell whose extents cross multiple levels.
                        lo,hi=tiles.get(bank,(np.inf,-np.inf))
                        tiles[bank]=(np.minimum(lo,pt.min(0)),np.maximum(hi,pt.max(0)))
                    uv=arr(attr['TEXCOORD_0'])
                    # Preserve subpixel registration across a tall atlas:
                    # UNORM16 has a 1/8 texel step at 8192 px, half has 4 px.
                    uv16=np.rint((uv*[w,h]+[x,y])*65535.)
                    assert uv16.min()>=0 and uv16.max()<=65535, col
                    v['uv'].view('<u2')[:]=uv16.astype('<u2')
                    layer,col=sign_finish(col,mesh['name'])
                    v['kind']=KINDS.index(layer)|(bank<<4)
                elif kind=='metal' and col.startswith('sill:'):
                    col=col[5:]
                    v['kind']|=16
                elif kind=='floor':
                    if '.floor.veneer' in mesh['name']:v['kind']|=16
                    elif '.floor.carpet' in mesh['name']:v['kind']|=32
                elif kind=='light' and mesh['name'].startswith(('retail.clouds','air_cloud')) and col in {
                        'B1A6A3','A1AEBD','BEB1A2','BAB3AE','A79D8E','9CA9B7','B5B1A0'}:
                    v['kind']=KINDS.index('paper')
                elif mesh['name'].startswith('people.') and 'TEXCOORD_0' in attr:
                    v['kind']+=16
                    v['uv']=arr(attr['TEXCOORD_0'])
                if mesh['name'].startswith(('fleet.','traffic.','island.apron.jet20','island.apron.cabin20')):
                    if kind=='sign':assert bank>=14 and layer=='print',mat
                    col,finish=aircraft_surface(mesh['name'],kind,col,mat)
                    v['kind']|=128|(finish<<4)
                v['rgba'][:]=[*bytes.fromhex(col),255]
                idx=arr(prim['indices']).astype(np.uint32)
                assert len(idx)%3==0 and idx.max()<len(v)
                if kind=='sign' and layer!='print':
                    edges.append(sign_edges(pt,uv,idx))
                elif kind in ('leaf','light','silk','floor','up','down','sign') or mesh['name'].startswith('people.'):
                    edges.append(np.zeros((len(v),4),dtype='<f2'))
                else:
                    edges.append(finish_edges(v,idx))
                buffers.append(v)
                if mesh['name'].startswith('station.chochin.'):
                    reduced=lathe_indices(arr(attr['TEXCOORD_0']),idx,pt) if kind=='paper' else idx
                    distant.append(reduced+nv)
                indices.append(idx+nv)
                ni+=len(idx)
                nv+=len(v)
            if ni!=first:
                surfaces.append(dict(name=mesh['name'],first=first,count=ni-first,glass=glass,
                                     lo=low.tolist(),hi=high.tolist(),instances=placements))
                if moving:surfaces[-1]['treads']=moving
                if tiles:
                    surfaces[-1]['art']=[[b,l.tolist(),h.tolist()] for b,(l,h) in sorted(tiles.items())]
                if distant:
                    alt=np.concatenate(distant)
                    assert len(alt)<ni-first and alt.max()<nv and len(alt)%3==0
                    surfaces[-1].update(farFirst=ni,farCount=len(alt),chord=.006)
                    indices.append(alt)
                    ni+=len(alt)
    print('Unique vertices',nv,'triangles',ni//3,'groups',len(surfaces),
          'instanced triangles',sum(g['count']*len(g['instances']) for g in surfaces)//3)
    world['occlusion']=occlusion.panels(dict(surfaces=surfaces),np.concatenate([v['p'] for v in buffers]),
                                         np.concatenate(indices),np.concatenate([v['kind'] for v in buffers]))
    with open(OUT/'Edges.bin','wb') as f:
        for a in edges:
            f.write(a.tobytes())
    world.update(surfaces=surfaces,vertices=nv,indices=ni,version=1,signBanks=BANKS)
    with open(OUT/'KIX.mesh','wb') as f:
        for a in buffers+indices:
            f.write(a.tobytes())
    (OUT/'KIX.json').write_text(json.dumps(world,separators=(',',':'),ensure_ascii=False))
    map_panels(OUT)
    make_lights(OUT)


if __name__=='__main__':
    cook(ASSETS/'GLB/KIX.glb')
