"""Metric geometry shared by all parts of the terminal. Pure Python until export."""
import math, json
from functools import lru_cache
from pathlib import Path
from math import sin, cos, pi, sqrt

_meshes = {}
_instances = []
cur = None
world = dict(walk=[], block=[], ramp=[], spots=[], anchors={})


@lru_cache(maxsize=1)
def clock_hands():
    """Hour and minute hand, clockwise from twelve, at the flight-board snapshot."""
    data = Path(__file__).resolve().parents[2]/'Assets/Source/Flights.json'
    hour, minute = map(int, json.loads(data.read_text())['asOf'].split(':'))
    return ((hour%12 + minute/60)*pi/6, minute*pi/30)


class Mesh:
    def __init__(self, name):
        self.name = name
        self.v, self.f, self.m, self.smooth, self.uv = [], [], [], [], {}

    def add(self, points, faces, mat, smooth=0):
        base = len(self.v)
        self.v.extend(points)
        for i, face in enumerate(faces):
            self.f.append(tuple(base+j for j in face))
            self.m.append(mat)
            self.smooth.append(i<smooth)


def batch(name, far=1000):
    prototype(name)
    duplicate(name, (0,0,0), far)


def prototype(name):
    global cur
    assert name not in _meshes, name
    cur = _meshes[name] = Mesh(name)


def duplicate(name, offset_xyz, far=1000):
    assert name in _meshes
    _instances.append((name, offset_xyz, far))


def add(a,b):
    return tuple(i+j for i,j in zip(a,b))


def sub(a,b):
    return tuple(i-j for i,j in zip(a,b))


def mul(a,k):
    return tuple(i*k for i in a)


def unit(v):
    return mul(v, 1/sqrt(sum(i*i for i in v)))


def cross(a,b):
    x,y,z=a
    i,j,k=b
    return (y*k-z*j,z*i-x*k,x*j-y*i)


def quad(a,b,c,d,mat):
    cur.add((a,b,c,d), ((0,1,2,3),), mat)


def tri(a,b,c,mat):
    cur.add((a,b,c), ((0,1,2),), mat)


def _prism(a,b,r,u,mat,caps=(True,True)):
    dr,dl=add(r,u),sub(r,u)
    # A closed window presents two interfaces to the renderer. Keep the
    # optical path of one pane, including beam- and box-shaped balustrades.
    if mat.startswith('glass:'):
        mat='glass:solid:'+mat[6:]
    # A cap fully backed by another solid would be a second, coincident
    # emitter/reflector. Keep the exposed face and omit the hidden cap.
    ends=[face for visible,face in zip(caps,((3,2,1,0),(4,5,6,7))) if visible]
    cur.add((sub(a,dr),add(a,dl),add(a,dr),sub(a,dl),
             sub(b,dr),add(b,dl),add(b,dr),sub(b,dl)),
            ends+[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)


def box(center_xyz, size_xyz, mat, angle=0, *, caps=(True,True)):
    """Enable bottom, top faces independently for flush-mounted solids."""
    x,y,z = center_xyz
    w,d,h = size_xyz
    assert w>0 and d>0 and h>0, (center_xyz,size_xyz)
    c,s=cos(angle)*.5,sin(angle)*.5
    _prism((x,y,z-h/2),(x,y,z+h/2),(c*w,s*w,0),(-s*d,c*d,0),mat,caps)


def continuous_x(center, size, mat):
    """A through extrusion for adjoining bays. No internal faces at the joins."""
    x,y,z=center
    w,d,h=size
    _prism((x-w/2,y,z),(x+w/2,y,z),(0,d/2,0),(0,0,h/2),mat,(False,False))


def beam(a,b,width,height,mat):
    axis=unit(sub(b,a))
    r = unit((axis[1],-axis[0],0)) if axis[0] or axis[1] else (1,0,0)
    _prism(a,b,mul(r,width/2),mul(cross(axis,r),height/2),mat)


def tube(a,b,r,mat,n=8,*,caps=(True,True)):
    """Caps at a and b, respectively. The cylindrical wall is always smooth."""
    axis=unit(sub(b,a))
    u=unit(cross(axis,(0,0,1) if abs(axis[2])<.9 else (0,1,0)))
    v=cross(axis,u)
    ring=[add(mul(u,r*cos(i*2*pi/n)),mul(v,r*sin(i*2*pi/n))) for i in range(n)]
    faces=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    if caps[0]:faces.append(tuple(reversed(range(n))))
    if caps[1]:faces.append(tuple(range(n,n*2)))
    cur.add([add(p,t) for p in (a,b) for t in ring],faces,mat,n)


def sign(center_xyz,width,height,normal_xy,key):
    # Bottom-left through top-left; local UV exported by Blender to glTF's top-left.
    x,y=unit(normal_xy)
    r=(-y*width/2,x*width/2,0)
    a=sub(center_xyz,(0,0,height/2))
    b=add(center_xyz,(0,0,height/2))
    cur.uv[len(cur.f)]=[(0,0),(1,0),(1,1),(0,1)]
    quad(sub(a,r),add(a,r),add(b,r),sub(b,r),'sign:'+key)


def lightbox(center,w,h,normal,front,back=None,depth=.134,trim=.016):
    """Folded channel, dark reveal and inset diffuser, in metres.

    The face sits inside a separate folded rail. The narrow mitred edges
    catch highlights even when the camera sees the panel almost in profile.
    """
    x,y,z=center
    a,b=unit(normal)
    inset=min(trim,h*.06)
    lip=min(.011,.12*depth)
    d=depth*.5
    def point(u,v,t):
        return x-b*u+a*t,y+a*u+b*t,z+v
    def ring(r,t):
        return [point(u*(w*.5-r),v*(h*.5-r),t)
                for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    def between(r,s,mat):
        for i in range(4):
            j=(i+1)%4
            quad(r[i],r[j],s[j],s[i],mat)
    between(ring(0,-d+.003),ring(0,d-.003),'metal:454246')
    for side,key in ((1,front),(-1,back)):
        if not key:
            quad(*reversed(ring(0,-d+.003)),'metal:444347')
            continue
        # From the outer bend to the lip, then down the return to the
        # gasket. No second box or coplanar image behind the diffuser.
        p=ring(0,side*(d-.003))
        for r,t,mat in ((.003,d,'metal:746F69'),(inset-.004,d,'metal:322D31'),
                        (inset,d-.004,'metal:514D4C'),(inset,d-lip,'292629')):
            q=ring(r,t*side)
            if side==1:between(p,q,mat)
            else:between(q,p,mat)
            p=q
        sign(point(0,0,side*(d-lip)),w-2*inset,h-2*inset,(a*side,b*side),key)


def walk(x1,y1,x2,y2,z):
    assert x1<x2 and y1<y2
    world['walk'].append([x1,y1,x2,y2,z])


def block(x1,y1,x2,y2,z):
    assert x1<x2 and y1<y2
    world['block'].append([x1,y1,x2,y2,z])


def ramp(x1,y1,z1,x2,y2,z2,width,speed=0):
    assert all(map(math.isfinite,(x1,y1,z1,x2,y2,z2,width,speed)))
    assert width>.5 and (x1!=x2 or y1!=y2) and (not speed or x1==x2 or y1==y2)
    world['ramp'].append([x1,y1,z1,x2,y2,z2,width,speed])


def spot(key,cnname,x,y,z,yaw,pitch=0):
    assert key not in [s[0] for s in world['spots']]
    world['spots'].append([key,cnname,x,y,z,yaw,pitch])


def anchor(name,x,y,z):
    world['anchors'][name]=(x,y,z)


def export(folder):
    import bpy
    from fast_refs import fast_refs
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC'
    scene.unit_settings.scale_length=1
    mats={}
    meshes={}
    for name,src in _meshes.items():
        if not src.f:
            continue
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(src.v,[],src.f)
        keys=dict.fromkeys(src.m)
        for key in keys:
            if key not in mats:
                m=bpy.data.materials.new(key)
                color='FFFFFF' if key.startswith('sign:') else key.split(':')[-1]
                assert len(color)==6, key
                m.diffuse_color=(*tuple((v/255)**2.2 for v in bytes.fromhex(color)),1.)
                mats[key]=m
            keys[key]=len(mesh.materials)
            mesh.materials.append(mats[key])
        mesh.polygons.foreach_set('material_index',[keys[m] for m in src.m])
        mesh.polygons.foreach_set('use_smooth',src.smooth)
        # Split the rims so round steel stays smooth without blending into the end cap.
        if src.uv:
            layer=mesh.uv_layers.new()
            for i,uv in src.uv.items():
                for j,p in zip(mesh.polygons[i].loop_indices,uv):
                    layer.data[j].uv=p
        mesh.update()
        meshes[name]=mesh
    def obj(label,data,pos):
        ob=bpy.data.objects.new(label,data)
        scene.collection.objects.link(ob)
        ob.location=pos
        return ob
    for name,pos,far in _instances:
        if name not in meshes:
            continue
        ob=obj(name,meshes[name],pos)
        ob['far']=float(far)
        ob['piece']=name
    for key,pos in world['anchors'].items():
        obj('axis_'+key,None,pos).empty_display_type='ARROWS'
    for key,label,x,y,z,yaw,pitch in world['spots']:
        a,b=math.radians(yaw),math.radians(pitch)
        cam=obj('view_'+key,bpy.data.cameras.new(label),(x,y,z+1.65))
        cam.rotation_euler=Vector((sin(a)*cos(b),cos(a)*cos(b),sin(b))).to_track_quat('-Z','Y').to_euler()
        cam.data.sensor_fit='VERTICAL'
        cam.data.angle_y=2*math.atan(.67)
        if key=='canyon':
            scene.camera=cam
    obj('KIX',None,(0,0,0))['world']=json.dumps(world,ensure_ascii=False,separators=(',',':'))
    scene.render.resolution_x=1920
    scene.render.resolution_y=1200
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/'Source/KIX.blend'),compress=True)
    with fast_refs():
        result=bpy.ops.export_scene.gltf(filepath=str(folder/'GLB/KIX.glb'),export_format='GLB',
            export_yup=True,export_extras=True,export_cameras=True,export_texcoords=True,
            export_materials='EXPORT',export_animations=False,export_normals=True)
    if 'FINISHED' not in result:
        raise RuntimeError('GLB export failed')
