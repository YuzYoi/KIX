"""Audit installed graphics in KIX.glb before cooking. Run with --all for the full inventory.

Coordinates in diagnostics use the Blender frame (metres). A plate has two
triangles, a wrap can have dozens. Aircraft paint is reported as one texture
assignment per mesh instance, never as signs or texture-atlas allocations.
"""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
import json
from pathlib import Path
import re
import struct
import sys

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'Tools/Cook'),str(ROOT/'Tools/Blender')]
import finishes
# Source schedules are pure data. Do not call Blender or generate any assets.
from counters import SERVICES, passenger_lcd, validate_sources
from flightboards import DEPS
from gate_layout import GATES as LAYOUT
from retail import TENANTS

ROLES={getattr(finishes,k):k for k in
       'GATE STAND WAY LETTERS LCD MEDIA WASHI MONITOR TOUCH SLEEP PAPER LAMINATE ENAMEL PAINT'.split()}
BRANDS=('air_gift','air_duty','air_market','air_books','air_parfum','air_tea')
GATES=range(1,39)
PLAZA_MEDIA={'shop_media_sumi':(0,59.1),'shop_media_ume':(-9.1,68.2),
             'shop_media_maple':(9.1,68.2),'shop_media_bamboo':(0,77.3)}


@dataclass(frozen=True)
class Graphic:
    key: str
    mesh: str
    role: str
    shape: str
    x: float
    y: float
    z: float
    width: float
    height: float
    direction: tuple
    upright: bool
    triangles: int
    uv: tuple

    def location(self):
        return f'{self.key} on {self.mesh} ({self.x:.2f},{self.y:.2f},{self.z:.2f})'

    def faces(self,dx,dy,dz=0.,*,tile=False):
        return (self.shape=='flat' and self.upright and (tile or self.uv==(0.,0.,1.,1.))
                and self.direction[0]*dx+self.direction[1]*dy+self.direction[2]*dz>.995)

    def area(self):
        if self.role=='STAND':return 'Apron'
        if self.role=='PAINT':return 'Aircraft'
        if self.mesh.startswith(('station.','Entry and bridge')):return 'Station'
        if self.mesh.startswith(('air_station_','train_')):return 'Shuttle'
        if self.mesh.startswith(('dep.','Zone ','Queue belts')):return '4F'
        if self.mesh.startswith('arr.'):return 'Arrivals'
        if self.mesh.startswith(('air_shop_','retail.','air_garden_','air_kiosk')):return 'Shops'
        if self.mesh.startswith(('air_','transfer.')):
            return 'North' if self.x<-144 else 'South' if self.x>144 else 'Airside'
        return 'Canyon'


def patches(vertices,indices,uv,wrap):
    """Join shared triangle edges, including splits made by flat normals.

    The UV boundary separates neighbouring cartons on a stock sheet. On
    cylindrical media use the physical seam instead, even where U restarts.
    One shared point alone is never enough to merge two different signs.
    """
    coords=vertices if wrap else np.hstack((vertices,uv))
    ids={}
    vid=[ids.setdefault(row,len(ids)) for row in map(tuple,coords.round(5))]
    parent=list(range(len(indices)))
    def root(i):
        while i!=parent[i]:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    edges={}
    for i,(a,b,c) in enumerate(indices):
        for u,v in ((a,b),(b,c),(c,a)):
            u,v=vid[u],vid[v]
            e=(u,v) if u<v else (v,u)
            other=edges.setdefault(e,i)
            if other!=i:parent[root(i)]=root(other)
    groups=defaultdict(list)
    for i in range(len(indices)):groups[root(i)].append(i)
    return groups.values()


def placements(path):
    """Read the translation-only scene contract used by Tools/Cook/cook.py."""
    raw=path.read_bytes()
    magic,version,size,n,chunk=struct.unpack_from('<4s4I',raw)
    if (magic,version,size,chunk)!=(b'glTF',2,len(raw),0x4e4f534a):
        raise ValueError(f'Invalid GLB header in {path}')
    gl=json.loads(raw[20:20+n])
    length,tag=struct.unpack_from('<I4s',raw,20+n)
    data=memoryview(raw)[28+n:]
    if tag!=b'BIN\0' or len(data)!=length:raise ValueError('Missing or truncated GLB buffer')
    def array(i):
        a=gl['accessors'][i]
        view=gl['bufferViews'][a['bufferView']]
        t=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        width={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
        offset=view.get('byteOffset',0)+a.get('byteOffset',0)
        stride=view.get('byteStride',width*t.itemsize)
        if view.get('buffer',0) or 'sparse' in a:raise ValueError(f'Unsupported accessor {i}')
        return np.ndarray((a['count'],width),t,data,offset,(stride,t.itemsize))

    world=None
    places=defaultdict(list)
    for node in gl['nodes']:
        if node.get('name')=='KIX':world=json.loads(node['extras']['world'])
        if 'mesh' not in node:continue
        if {'matrix','scale','rotation'}.intersection(node):
            raise ValueError('Expected only translation on '+node['name'])
        x,z,ny=node.get('translation',(0,0,0))
        places[node['mesh']].append((x,-ny,z))
    if not world:raise ValueError('Missing KIX scene tables')
    entries=[]
    islands=[]
    for mid,offsets in places.items():
        mesh=gl['meshes'][mid]
        name=mesh['name']
        if name=='Check-in island':islands.extend(t[0] for t in offsets)
        for prim in mesh['primitives']:
            material=gl['materials'][prim['material']]['name']
            if not material.startswith('sign:'):continue
            key=material[5:]
            try:role=ROLES[finishes.sign_finish(key,name)]
            except (ValueError,KeyError):role='UNKNOWN'
            if prim.get('mode',4)!=4:raise ValueError('Expected triangles on '+name)
            attr=prim['attributes']
            vertices=array(attr['POSITION'])[:,[0,2,1]].astype(float)*[1,-1,1]
            uv=array(attr['TEXCOORD_0']).astype(float)
            idx=array(prim['indices']).reshape(-1,3)
            if not np.isfinite(vertices).all() or not np.isfinite(uv).all():
                raise ValueError('Invalid graphic coordinates on '+name)
            paint=key.startswith('paint_')
            groups=[range(len(idx))] if paint else patches(vertices,idx,uv,key=='shop_wrap' or key in PLAZA_MEDIA)
            for group in groups:
                used=idx[group,:]
                pts=np.unique(used)
                p=vertices[pts]
                lo,hi=p.min(0),p.max(0)
                center=(lo+hi)*.5
                w,d,h=hi-lo
                flat=len(group)==2 and len(pts)==4
                shape='paint' if paint else 'flat' if flat else 'wrap'
                normal=(0.,0.,0.)
                upright=False
                tex=uv[pts]
                u0,v0=tex.min(0)
                u1,v1=tex.max(0)
                if flat:
                    a,b,c=vertices[used[0]]
                    n=np.cross(b-a,c-a)
                    normal=tuple(n/max(np.linalg.norm(n),1e-12))
                    # A readable upright legend has its image top above its
                    # bottom, and its U axis points right to a facing viewer.
                    if u0<u1 and v0<v1 and set(map(tuple,tex))=={(u0,v0),(u1,v0),(u0,v1),(u1,v1)}:
                        tl,tr,bl,br=p[np.lexsort((tex[:,0],tex[:,1]))]
                        upright=(min(tl[2],tr[2])>max(bl[2],br[2])
                                 and np.dot(np.cross(br-bl,tl-bl),n)>0)
                elif key in PLAZA_MEDIA:
                    # Validate every outward-facing strip. The seam is
                    # duplicated in UV space but continuous in world space.
                    up=np.abs((p[:,2]-lo[2])-h*(1-tex[:,1]))<.001
                    a,b,c=np.moveaxis(vertices[used],1,0)
                    norm=np.cross(b-a,c-a)
                    radial=(a+b+c)/3-center
                    outward=np.sum(norm[:,:2]*radial[:,:2],axis=1)>0
                    theta=np.arctan2(p[:,1]-center[1],p[:,0]-center[0])
                    phase=np.unwrap(theta-2*np.pi*tex[:,0])
                    upright=up.all() and outward.all() and np.ptp(phase)<.001
                g=Graphic(key,name,role,shape,*center,float(np.hypot(w,d)),h,
                          normal,upright,len(group),tuple(round(float(q),5) for q in (u0,v0,u1,v1)))
                for x,y,z in offsets:
                    entries.append(replace(g,x=g.x+x,y=g.y+y,z=g.z+z))
    return entries,world,sorted(islands)


class Audit:
    def __init__(self,entries):
        self.entries=entries
        self.by_key=defaultdict(list)
        self.errors=defaultdict(list)
        for g in entries:
            self.by_key[g.key].append(g)
        for key,rows in self.by_key.items():
            if any(g.triangles<2 and g.shape!='paint' for g in rows):
                self.fail(rows[0].area(),f'{key}: unpaired triangle')
            unknown={g.mesh for g in rows if g.role=='UNKNOWN'}
            if unknown:self.fail(rows[0].area(),f'{key}: unassigned finish on {sorted(unknown)}')

    def fail(self,area,error):
        self.errors[area].append(error)

    def expected(self,area,key,role,count=1):
        rows=self.by_key[key]
        got=Counter(g.role for g in rows)
        if got!=Counter({role:count}):
            self.fail(area,f'{key}: expected {count} {role}, found {dict(got)}')
        return rows

    def desks(self,world):
        rows=json.loads((ROOT/'Assets/Source/Flights.json').read_text())['departures']
        dated={r['gate']:r for r in rows if r['gate'] is not None}
        active={i:r for i,r in dated.items() if r['status'] in ('gate','final','delayed')}
        if (world['flights']['departures']!=rows or len(dated)!=17 or len(active)!=16
                or set(dated)-set(active)!={18} or dated[18]['flight']!='CI153'):
            self.fail('Flights','Expected 17 assigned desks, with CI153 closed at gate 18')
        # Door and stand origins are independent: the back of each wing
        # has a longer fixed link, the two end doors turn ninety degrees.
        layouts=world.get('gateLayout',[])
        views=world.get('gateViews',[])
        if ([v[0] for v in views]!=list(GATES)
                or [g['gate'] for g in layouts]!=list(GATES)):
            self.fail('Flights','Missing or reordered gate cameras')
        else:
            for p,v in zip(layouts,views):
                gate=LAYOUT[p['gate']]
                if (p['section']!=gate.section
                        or not np.allclose(p['center'],[gate.x,gate.y,-11.7],rtol=0,atol=.002)
                        or not np.allclose(v[1:],p['walk'],rtol=0,atol=.0001)
                        or not np.allclose(p['walk'],gate.view(0,-4.73,0,.193),rtol=0,atol=.002)):
                    self.fail('Flights',f'Wrong wing, origin or walking direction at gate {gate.number}')
        remaining=[g for g in self.entries if g.key.startswith(('flight_','seat_'))
                   or re.fullmatch(r'air_gate\d+',g.key)]
        physical=remaining.copy()
        for gate in GATES:
            door=LAYOUT[gate]
            area='North gates' if door.x<-144 else 'South gates' if door.x>144 else 'Central gates'
            ident='air_gate'+str(gate)
            # Verify the two armature faces and each LCD in the local
            # boarding frame. The aircraft stop is a separate frame.
            c,s=round(np.cos(door.heading)),round(np.sin(door.heading))
            def expect(key,role,point,z,w,h,dx,dy):
                a,b=point
                ok=[g for g in remaining if g.key==key and g.role==role
                    and max(abs(g.x-a),abs(g.y-b),abs(g.z-z))<.006
                    and abs(g.width-w)<.004 and abs(g.height-h)<.004 and g.faces(dx,dy)]
                if len(ok)==1:remaining.remove(ok[0])
                else:self.fail(area,f'{gate}: expected one {role} {key} at ({a:.2f},{b:.2f}), got {len(ok)}')
            # Derive the bridge axis independently of the mesh generator,
            # with vertical end cuts and a root at apron level + 5.41 m.
            # The skewed branches have a short square throat at the facade.
            # Number boards sit on the oblique span after the turn.
            lead=1.92 if gate in (6,7,9,32,33,36) else 0.
            start=door.point(0,(11.04 if c==-1 else 5.02)+lead)
            root=door.aircraft(9.05,123.66-door.template_y)
            axis=np.subtract(root,start)
            length=np.linalg.norm(axis)
            u,v=axis/length
            z=-11.904+(-13.34+11.904)*3.79/length+.287
            for side in (-1,1):
                expect(ident,'GATE',door.point(3.51+side*.0625,-5.955),
                       -8.787,1.008,.803,side*c,side*s)
                point=(start[0]+3.79*u+side*1.312*v,start[1]+3.79*v-side*1.312*u)
                expect(ident,'STAND',point,z,.318,.255,side*v,-side*u)
            flight=dated[gate]['flight'] if gate in dated else 'idle'
            expect('flight_'+flight,'LCD',door.point(0,.174),-8.888,2.08,1.003,s,-c)
            if gate in active:
                expect('flight_desk_'+flight,'LCD',door.point(-.74,-.047),-10.21,.516,.298,s,-c)
                expect('flight_desk_status_'+active[gate]['status'],'LCD',door.point(.74,-.047),
                       -10.21,.516,.298,s,-c)
        for g in remaining:self.fail('Gates','Extra or misplaced '+g.location())
        # Both kinds use the distance-field shader. Its stand branch uses
        # the green code to select an unlit physical stencil on a painted plate.
        for finish,stand in ((finishes.GATE,False),(finishes.STAND,True)):
            kind,code=finish
            r,g,_=bytes.fromhex(code)
            if kind!='lightbox' or r/255>=.30 or (g/255>.46)!=stand:
                self.fail('Apron',f'Wrong gate/stand shader selector {finish}')
        roles=Counter(g.role for g in physical)
        keys=Counter(g.key for g in physical)
        small=sum(n for k,n in keys.items() if k.startswith('flight_desk_'))
        print(f'Gates: {roles["GATE"]} main faces, {roles["STAND"]} stand plates, '
              f'{keys["flight_idle"]} idle, {small} desk LCDs, {keys["seat_pass"]+keys["seat_group"]} obsolete LCDs')

    def wings(self):
        # The two direct lines share the main station only. At the remote
        # stations both maps are mounted on the same boarding face.
        valid={'air_gallery_bay','air_gallery_roof'}
        def verify(key,role,targets,w,h):
            valid.add(key)
            rows=list(self.expected('Wings',key,role,len(targets)))
            for mesh,x,y,z,dx,dy in targets:
                matches=[g for g in rows if g.mesh==mesh and g.faces(dx,dy)
                         and max(abs(g.x-x),abs(g.y-y),abs(g.z-z),abs(g.width-w),abs(g.height-h))<.007]
                if len(matches)==1:rows.remove(matches[0])
                else:self.fail('Wings',f'{key}: missing or reversed on {mesh} at ({x:.2f},{y:.2f})')
        stops=('term','mid','tip')
        for tag,s in (('n',-1),('s',1)):
            for i,at in enumerate((158.4,432.,748.8)):
                x=at*s
                mesh='air_station_'+str(int(x))
                targets=[]
                for side in (-1,1):
                    f=(1 if i==1 else -1) if i else side
                    targets.append((mesh,x+side*8.56,90.625-f*3.8788,-2.18,0,f))
                verify(f'air_map_{tag}{i}','LAMINATE',targets,3.908,.731)
                # Downstairs names point inward and track signs name only
                # their actual destination. Count every shared title below.
                labels=[(stops[i],x-s*3.879,90.625,-2.222,-s,0)]
                for f in ((1,-1) if not i else (1,) if i==1 else (-1,)):
                    target='term' if i else ('mid' if f==1 else 'tip')
                    labels.append((target,x,90.625-f*3.824,-2.164,0,f))
                for label,u,v,z,dx,dy in labels:
                    n=sum(g.mesh==mesh and g.role=='WAY' and g.faces(dx,dy)
                          and max(abs(g.x-u),abs(g.y-v),abs(g.z-z))<.007 for g in self.by_key['air_'+label])
                    if n!=1:self.fail('Shuttle',f'{mesh}: missing or reversed {label} at ({u:.2f},{v:.2f})')
            for tip,y in (('',85.),('_tip',96.25)):
                targets=[(f'train_{tag}{tip}_fittings',s*158.4,y-f*.9965,-2.625,0,f) for f in (-1,1)]
                verify('air_map_'+tag+tip,'LAMINATE',targets,1.410,.248)
            for i,x in enumerate((194.4,396.,597.6)):
                verify(f'air_wing_{tag}{3-i}','ENAMEL',
                       [(f'air_way_{tag}{i}',s*x,88.611,-9.535,0,1)],4.728,1.016)
        for name,count in (('mid',4),('tip',4),('term',6)):
            self.expected('Shuttle','air_'+name,'WAY',count)
        if self.by_key.get('shop_lit_promenade'):
            for k,side in (('bay',-1),('roof',1)):
                verify('air_gallery_'+k,'PAPER',[('air_gallery',side*14.246,82.45,-9.78,-side,0)],1.754,3.112)
        else:
            for k,x in (('bay',2.),('roof',12.4)):
                for g in self.expected('Airside','air_gallery_'+k,'PAPER'):
                    if abs(g.x-x)>.1 or abs(g.y-84.862)>.1 or not g.faces(0,1):
                        self.fail('Airside','Misplaced gallery print '+g.location())
        for key,rows in self.by_key.items():
            if key.startswith(('air_map_','air_wing_','air_gallery_')) and key not in valid:
                self.fail('Wings','Unexpected graphic '+key)
            if key.startswith('air_print') and rows:
                self.fail('Airside',f'{key}: {len(rows)} obsolete prints on {dict(Counter(g.area() for g in rows))}')

    def departure(self,islands):
        # Inspect the actual exported faces. Independent dimensions catch
        # paired but reversed number plates, mirrored screens and stale rows.
        validate_sources(DEPS)
        letters=[g for g in self.entries if g.key.startswith('k_letter')]
        towers=[g for g in self.entries if g.key.startswith(('dep_tower_','dep_beacon_'))]
        links=[g for g in self.entries if g.key.startswith('dep_link_')]
        plaques=[g for g in self.entries if g.key.startswith('dep_num')]
        prefixes=[g for g in plaques if re.fullmatch(r'dep_num[A-H]',g.key)]
        numbers=[g for g in plaques if re.fullmatch(r'dep_num\d{2}',g.key)]
        displays=[g for g in self.entries if g.key.startswith('dep_lcd_desk_')
                  or (g.key=='dep_lcd_off' and g.z>2.)]
        surplus=set(self.by_key)&{'dep_priority','dep_general','dep_drop','dep_closed',
                                  'dep_lcd_assist','dep_header','dep_self'}
        if surplus:self.fail('4F',f'Retired hardware or generic screens: {sorted(surplus)}')
        counts=tuple(map(len,(islands,letters,towers,links,plaques,prefixes,numbers,displays)))
        print('4F: %d islands, %d rear letters, %d tower faces, %d service boards, '
              '%d inserts (%d letters, %d numbers), %d TVs'%counts)
        if counts!=(8,24,48,12,448,224,224,224):
            self.fail('4F','Expected eight islands with two towers and 28 fitted positions each')
        if len(islands)!=8 or len(set(islands))!=8:
            self.fail('4F',f'Island centres: {islands}')
            return
        white=self.expected('4F','dep_kiosk','TOUCH',21)
        # The A pair is a different cabinet with a 5:4 tilted screen, not
        # a 13-airline texture on a 7:5 white machine. Width and height in
        # Graphic describe the projected bounds of the full quad.
        k=1/5**.5
        for suffix,role,u,v,z,w,h,tilt in (
                ('blue','TOUCH',0,16.300,1.180,.400,.320,True),
                ('label','LAMINATE',0,16.300+.194*k,1.180+.403*k,.196,.045,True),
                ('crest','LAMINATE',-.014,15.997,.428,.352,.080,False)):
            pairs=self.expected('4F','dep_kiosk_'+suffix,role,2)
            for dx in (-.4,.4):
                a,b=((w*w+(h*k)**2)**.5,2*h*k) if tilt else (w,h)
                normal=(0,-2*k,k) if tilt else (0,-1,0)
                if sum(g.faces(*normal) and abs(g.direction[2]-normal[2])<.001
                       and max(abs(g.x-islands[0]-dx-u),abs(g.y-v),abs(g.z-z),
                               abs(g.width-a),abs(g.height-b))<.002 for g in pairs)!=1:
                    self.fail('4F','Incorrect A kiosk '+suffix+' at '+str(dx))
        readers=self.expected('4F','dep_kiosk_reader','LAMINATE',2)
        if any(g.direction[2]<.999 or abs(g.z-.9555)>.001 for g in readers):
            self.fail('4F','Scanner instructions should lie flat on the console')
        spines=self.expected('4F','dep_kiosk_spine','LAMINATE',2)
        for s in (-1,1):
            if sum(g.faces(s*.6,-.8) and abs(g.z-1.195)<.002
                   and abs(g.width-.124)<.002 and abs(g.height-.840)<.002
                   and abs(g.x-islands[0]-s*.0526)<.002 and abs(g.y-15.9652)<.002 for g in spines)!=1:
                self.fail('4F','Backlit or misaligned A kiosk spine')
        if not any(g.faces(0,-1) and abs(g.z-2.205)<.002 and abs(g.x-islands[0])<.002
                   for g in self.by_key.get('dep_lcd_A',())):
            self.fail('4F','A directory too low for the new kiosk column')
        if any(abs(g.x-islands[0])<2 or not g.upright for g in white):
            self.fail('4F','Wrong white kiosk type or screen orientation')
        for token in ('BX_notice','BX_intl_notice'):
            self.expected('4F','dep_lcd_desk_'+token,'MONITOR')
        # Four segments per span, printed on both sides of a single strap.
        # Compare opposite faces at the neutral axis, in millimetres.
        web=self.expected('4F','dep_web','PAPER',8*4*6*4*2)
        sides=Counter()
        for g in web:
            dx=1 if g.direction[0]>0 else -1
            if (g.mesh!='Queue belts' or not g.faces(dx,0) or
                    abs(g.width-.853)>.001 or not .051<=g.height<=.062):
                self.fail('4F','Invalid queue strap: '+g.location())
            axis=round(1000*g.x-1.5*dx)
            sides[axis,round(100*g.y),round(1000*g.z),dx]+=1
        if any(n!=1 or sides[x,y,z,-s]!=1 for (x,y,z,s),n in sides.items()):
            self.fail('4F','Unpaired, displaced or doubled webbing face')
        machines=self.expected('4F','dep_bagui','TOUCH',32)
        # Independent anchors from the photo series. Changing the schedule
        # and the matching texture together must not pass as a correct pair.
        for seat,token in {'B2':'BX_notice','B3':'BX_intl_notice','B5':'BX_bag',
                           'D07':'JL_club','D11':'NH_diamond','D12':'NH_business',
                           'D13':'NH','D14':'NH','D19':'SBD_D','D21':'SBD_D',
                           'E18':'CX_first','E19':'CX_business',
                           'F15':'CA_welcome','F20':'CA_route','F21':'CA_route',
                           'G10':'HO_economy','G11':'HO_business','G12':'HO_route'}.items():
            letter=seat[0]
            n=int(seat[1:])
            side,i=divmod(n-1,14)
            if passenger_lcd(letter,n,SERVICES[letter][side][i])!='dep_lcd_desk_'+token:
                self.fail('4F',f'{seat} lost the reference layout {token}')
        for i,x in enumerate(islands):
            letter=chr(65+i)
            area='4F '+letter
            group=[g for g in letters if abs(g.x-x)<1 and g.y>40]
            if len(group)!=3 or any(g.key!='k_letter'+letter or g.role!='WAY' for g in group):
                self.fail(area,f'Mismatched overhead letters: {[g.key for g in group]}')
            for dx,dy in ((-1,0),(1,0),(0,1)):
                if not any(g.faces(dx,dy) for g in group):
                    self.fail(area,f'Missing overhead letter on face ({dx},{dy})')
            def verify(key,role,cx,cy,z,w,h,dx,dy):
                matches=[g for g in self.by_key.get(key,[]) if g.role==role and g.faces(dx,dy)
                         and max(abs(g.x-cx),abs(g.y-cy),abs(g.z-z),
                                 abs(g.width-w),abs(g.height-h))<.002]
                if len(matches)!=1:
                    self.fail(area,f'{key} at ({cx:.3f},{cy:.3f},{z:.3f}): found {len(matches)}')
            if letter in 'CDE':
                for j,u in enumerate((-1.429,-.589,.589,1.429),1):
                    verify('dep_link_'+letter+str(j),'MONITOR',x+u,17.37808,2.502,.776,.4365,0,-1)
            for side in (-1,1):
                for key,role,z,w,h in (('dep_beacon_'+letter,'WAY',5.087,.78,.78),
                        ('dep_tower_'+letter+('_R' if side>0 else ''),'MONITOR',3.952,.88,1.35),
                        ('dep_tower_rows_'+letter,'MONITOR',1.802,.88,1.55)):
                    verify(key,role,x+side*2.36876,17.36544,z,w,h,side*.7660444,-.6427876)
                states=SERVICES[letter][side>0]
                for j,state in enumerate(states):
                    n=j+1 if side<0 else j+15
                    y=18.+(j+.5)*24./14.
                    flip=1 if j%2==0 else -1
                    b=y+flip*.604
                    d=y-flip*.193
                    key=passenger_lcd(letter,n,state)
                    verify(key,'SLEEP' if state=='-' else 'MONITOR',
                           x+side*2.3705,d,2.309,.923,.508,side,0)
                    verify('dep_num'+letter,'WAY',x+side*2.354,b-side*.1025,2.465,.119,.2,side,0)
                    verify(f'dep_num{n:02d}','WAY',x+side*2.354,b+side*.060,2.465,.204,.2,side,0)
                    # The inclined touchscreen occupies the same bay as the
                    # overhead bag-drop image, never a neighbour's desk.
                    have=[g for g in machines if abs(g.x-x-side*2.654)<.04 and abs(g.y-y)<.60
                          and g.upright and g.direction[0]*side>.9]
                    if len(have)!=(state=='D'):
                        self.fail(area,f'{n}: {key} with {len(have)} local bag drops')

    def bus_lettering(self):
        # Distinguish an intentionally repeated print from arbitrary duplicates
        # on this shared sheet. A sign belongs to one bus (or one stop), has
        # two outward faces, and must show exactly the correct full row.
        checked=set()
        for row,mesh,offset,mid,gap,z,w,h in (
                (5,'station.road.coaches',-1.425,-45.17,1.269,-17.105,2.938,.326),
                (7,'station.road.shelter',0,-43.07,.059,-15.708,2.623,.433)):
            uv=(6/303,(62*row+6)/743,297/303,(62*row+55)/743)
            signs=[g for g in self.by_key['st_slot'] if int(12*((g.uv[1]+g.uv[3])/2))==row]
            if len(signs)!=4:
                self.fail('Station',f'{mesh}: expected four installed faces, found {len(signs)}')
            for x in (-28,28):
                for s in (-1,1):
                    cx,cy=x+offset,mid+s*gap
                    good=[g for g in signs if g.mesh==mesh and g.role=='ENAMEL'
                          and g.faces(0,s,tile=True) and np.allclose(g.uv,uv,atol=.00001)
                          and max(abs(g.x-cx),abs(g.y-cy),abs(g.z-z),
                                  abs(g.width-w),abs(g.height-h))<.002]
                    if len(good)==1:
                        checked.add(good[0])
                    else:
                        self.fail('Station',f'{mesh} at {cx:.2f},{cy:.2f}: found {len(good)}')
        print(f'Station: {len(checked)} verified two-sided coach and stop prints')
        return checked

    def shops(self,world):
        if 'retail' in world or self.by_key.get('shop_lit_promenade'):
            self.plaza(world)
        else:
            self.legacy_shops()

    def plaza(self,world):
        # One continuous camera route and three transverse links. A blank
        # slot in the old fascia sheet must not fill a public passage.
        from shops_plan import WALL, WALL_EDGES, ISLANDS, INNER_EDGES, PROMENADE
        if 'retail' not in world:self.fail('Shops','Missing retail routes')
        if len({t[0] for t in WALL+ISLANDS+PROMENADE})!=49:
            self.fail('Shops','Duplicate or missing merchant')
        bays=[i for i,t in enumerate(TENANTS) if t is not None]
        if set(range(20))-set(bays)!={4,9,10,15}:
            self.fail('Shops','Keep both single passages and the paired middle passage clear')
        outer=[(a,b) for a,b in zip(WALL_EDGES,WALL_EDGES[1:]) if b<=-14.4 or a>=14.4]
        inner=[(a,b) for row in INNER_EDGES for a,b in zip(row,row[1:])]
        # A position alone cannot distinguish adjacent crops on a shared
        # storefront texture. Check each UV inset, side and physical slot.
        for key,cols,rows,dx,dy,normal,slots in (
                ('promenade',4,4,.013,.063,1,[(14.4*(i-9.5),84.96,-7.844) for i in bays]),
                ('wall',3,5,.014,.073,1,[((a+b)*.5,59.894,-7.376) for a,b in outer]),
                ('islands',3,6,.012,.056,-1,
                 [((a+b)*.5+min(1.6,(b-a-.123)*.094)*np.sin(i*1.74),
                   69.173 if ISLANDS[i][3] in ('health','tea') else 70.83+.18*np.sin(i*2.1),-7.713)
                  for i,(a,b) in enumerate(inner)])):
            if len(slots)!=cols*rows:self.fail('Shops','Wrong bay count for '+key)
            tiles=[]
            for g in self.expected('Shops','shop_lit_'+key,'LETTERS',cols*rows):
                u,v,p,q=g.uv
                c,r=int((u+p)*.5*cols),int((v+q)*.5*rows)
                i=c+r*cols
                if not (0<=c<cols and 0<=r<rows and i<len(slots)):
                    self.fail('Shops','Invalid tile '+g.location())
                    continue
                tiles.append(i)
                uv=((c+dx)/cols,(r+dy)/rows,(c+1-dx)/cols,(r+1-dy)/rows)
                x,y,z=slots[i]
                mesh=('air_shop_fascias' if key=='promenade' else
                      ('retail.arcade.store' if key=='islands' else 'retail.arcade.wall')+str(i))
                if not (g.mesh==mesh and g.faces(0,normal,tile=True)
                        and max(abs(x-g.x),abs(y-g.y),abs(z-g.z))<.005
                        and np.allclose(g.uv,uv,rtol=0,atol=.00001)
                        and g.width>3.4 and g.height>.63 and .18<g.height/g.width<.202):
                    self.fail('Shops','Wrong tenant, crop or direction '+g.location())
            if sorted(tiles)!=list(range(rows*cols)):
                self.fail('Shops',f'{key}: wrong or duplicated crops {sorted(tiles)}')
        for key,(x,y) in PLAZA_MEDIA.items():
            for g in self.expected('Shops',key,'MEDIA'):
                if not (g.shape=='wrap' and g.mesh=='retail.plaza.lanterns' and g.triangles==96
                        and max(abs(g.x-x),abs(g.y-y),abs(g.z+9.102),abs(g.height-4.10),
                                abs(g.width-2*1.258*np.sqrt(2)))<.005
                        and g.uv==(0.,0.,1.,1.) and g.upright):
                    self.fail('Shops','Damaged or misplaced LED column '+g.location())
        for i in range(12):
            for g in self.expected('Shops',f'shop_media_info{i}','MEDIA'):
                if not (g.mesh=='retail.arcade.information' and g.faces(1 if i%2 else -1,0)
                        and 1.33<g.width<1.35 and 2.35<g.height<2.38):
                    self.fail('Shops','Misplaced information screen '+g.location())
        for g in self.expected('Shops','shop_lit_entry','LETTERS'):
            if not (g.faces(-1,0) and abs(g.y-38.8)<.005 and abs(g.x+59.421)<.004
                    and g.z-g.height*.5>=-11.7+3.885 and g.z+g.height*.5<=-11.7+4.30):
                self.fail('Shops','Entry artwork outside the clear lintel '+g.location())
        for side,name in ((-1,'north'),(1,'south')):
            for g in self.expected('Shops','shop_print_entrance_'+name,'PAPER'):
                offset=side*(g.y-38.8)
                if not (g.faces(-1,0) and offset-.5*g.width>3.6 and offset+.5*g.width<5.64):
                    self.fail('Shops','Entry poster outside the passage '+g.location())
            for key,direction in ((name,-side),('cross_'+name[0],-side),('cross_gate_'+name[0],side)):
                for g in self.expected('Shops','shop_way_'+key,'WAY'):
                    if not (g.x*side>0 and g.faces(direction,0) and 64.9<g.y<65.2):
                        self.fail('Shops','Wrong approach direction '+g.location())
        for key in (*BRANDS,'shop_wrap','shop_slat'):
            if self.by_key.get(key):self.fail('Shops','Obsolete graphic '+key)
        print('Retail: 49 distinct storefronts, four cylindrical displays, 12 advertising faces')

    def legacy_shops(self):
        wraps=self.expected('Shops','shop_wrap','MEDIA')
        for g in wraps:
            if not (g.shape=='wrap' and g.triangles>=16 and 1.7<g.width<1.95
                    and 2.5<g.height<2.8 and abs(g.x-40.2)<.1
                    and abs(g.y-96.1)<.1 and g.uv==(0.,0.,1.,1.)):
                self.fail('Shops','Media outside the one column '+g.location())
        signs=[]
        for key in BRANDS:
            role='LETTERS' if key in ('air_gift','air_market') else 'ENAMEL'
            for g in self.expected('Shops',key,role):
                if not (g.mesh=='air_shop_fascias' and g.width>3.5 and g.height>.65 and g.faces(0,1)):
                    self.fail('Shops','Brand outside its primary fascia '+g.location())
                signs.append(g)
        # Thirteen distinct inscriptions occupy insets in a 2-by-7 atlas.
        # Counting the shared material as thirteen copies would hide a bad UV.
        tiles=[]
        for g in self.expected('Shops','shop_slat','PAPER',13):
            u0,v0,u1,v1=g.uv
            col,row=int(u0*2),int(v0*7)
            if not (g.faces(0,1,tile=True) and 0<=col<2 and 0<=row<7
                    and col<u0*2<u1*2<col+1 and row<v0*7<v1*7<row+1
                    and u1-u0>.45 and v1-v0>.12):
                self.fail('Shops','Invalid fascia crop '+g.location())
            tiles.append(col+2*row)
            signs.append(g)
        if sorted(tiles)!=list(range(13)):
            self.fail('Shops',f'Expected one each of tiles 0..12, found {sorted(tiles)}')
        bays=Counter()
        for g in signs:
            bay=round(g.x/14.4+9.5)
            if abs(g.x-(bay-9.5)*14.4)<2.1 and abs(g.y-84.96)<.08 and -8.2<g.z<-7.6:
                bays[bay]+=1
                if 0<=bay<len(TENANTS) and TENANTS[bay]:
                    brand,tile=TENANTS[bay]
                    actual=int(g.uv[0]*2)+2*int(g.uv[1]*7) if g.key=='shop_slat' else None
                    if tile!=actual or (tile is None and g.key!='air_'+brand):
                        self.fail('Shops',f'Incorrect tenant or crop in bay {bay}: {g.location()}')
        if bays!=Counter(i for i in range(20) if i!=10):
            self.fail('Shops',f'Expected one fascia per bay except the central opening, found {dict(bays)}')
        print('Retail: media %d, branded surfaces %d, category inserts %d' %
              (len(wraps),len(signs)-len(tiles),len(tiles)))

    def report(self,all_keys):
        inventory=defaultdict(list)
        for g in self.entries:inventory[g.area()].append(g)
        print('Area            Flat   Wrap  Paint   Keys   Installed finishes')
        for area,items in sorted(inventory.items()):
            shape=Counter(g.shape for g in items)
            roles=Counter(g.role for g in items)
            counts=Counter((g.key,g.role,g.shape) for g in items)
            labels=' '.join(f'{k}={v}' for k,v in sorted(roles.items()))
            print(f'{area:14} {shape["flat"]:5} {shape["wrap"]:6} {shape["paint"]:6} '
                  f'{len({g.key for g in items}):6}   {labels}')
            if all_keys:
                for (key,role,shape),n in sorted(counts.items()):
                    print(f'    {key:30} {role:10} {shape:7} x {n}')
        # Repeated directional blades, desk instruments, generic exit signs
        # and packaged goods are expected. Flag large repeated prints and
        # commercial headers for review, without treating repetition as proof.
        warnings=[]
        paired=self.bus_lettering()
        # These use standardized content by design. Keep them in the
        # inventory, but do not flag a normal installation as poster reuse.
        standard=('air_map_', 'arr_door', 'arr_lit_curb_', 'can_directory', 'st_fare_')
        for key,rows in sorted(self.by_key.items()):
            if key.startswith(standard):continue
            candidates=[g for g in rows if g.role in ('PAPER','MEDIA','ENAMEL','LETTERS','LAMINATE')
                        and g.width*g.height>=.65 and g not in paired]
            same=Counter(g.uv for g in candidates)
            for crop,n in same.most_common():
                if n<4:break
                areas=Counter(g.area() for g in candidates if g.uv==crop)
                label='' if crop==(0.,0.,1.,1.) else f' crop {crop}'
                warnings.append(f'{key}{label} x{n}, {dict(areas)}')
        for message in warnings:print('Review:',message)
        for area,errors in sorted(self.errors.items()):
            limit=len(errors) if all_keys else 4
            print(f'ERROR {area} ({len(errors)}): '+' | '.join(errors[:limit]))
        if self.errors:
            print(f'Artwork failed: {sum(map(len,self.errors.values()))} discrepancies. Use --all for details.')
            return 1
        print(f'Artwork passed: {len(self.entries)} installed graphics, {len(warnings)} advisory groups.')
        return 0


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path',nargs='?',type=Path,default=ROOT/'Assets/GLB/KIX.glb')
    parser.add_argument('--all',action='store_true',help='Print every region/key and all discrepancies')
    args=parser.parse_args()
    items,world,islands=placements(args.path)
    audit=Audit(items)
    audit.desks(world)
    audit.wings()
    audit.departure(islands)
    audit.shops(world)
    return audit.report(args.all)


if __name__=='__main__':
    sys.exit(main())
