"""Run headlessly against the saved blend. Does not save or change the source."""
import bpy, bmesh, json, struct, collections
import numpy as np
from pathlib import Path
base=Path(__file__).resolve().parent
rig=bpy.data.objects['Elven Woman Rig']
parts=list(bpy.data.collections['Mattilda | Traveling clothes and hair'].objects)
assert len(rig.data.bones)==263 and len(parts)==22
assert all(a.spaces.active.shading.type=='MATERIAL' for s in bpy.data.screens for a in s.areas if a.type=='VIEW_3D')
assert all(i.packed_file and all(i.size) for i in bpy.data.images if i.type=='IMAGE' and i.users)
trousers=bpy.data.objects['Druid | Continuous travel trousers']
bm=bmesh.new()
bm.from_mesh(trousers.data)
assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
assert len(bm.verts)-len(bm.edges)+len(bm.faces)==2
bm.free()
def verts(mesh):
    a=np.empty(len(mesh.vertices)*3,dtype='f')
    mesh.vertices.foreach_get('co',a)
    return a.reshape(-1,3)
for o in parts:
    assert o.find_armature()==rig
    assert all(abs(sum(g.weight for g in v.groups)-1)<.00001 for v in o.data.vertices)
raw=Path(bpy.data.filepath).with_suffix('.glb').read_bytes()
n=struct.unpack_from('<I',raw,12)[0]
g=json.loads(raw[20:20+n])
assert len(g['images'])==7 and all('bufferView' in i for i in g['images'])
assert all('skin' in n for n in g['nodes'] if 'mesh' in n)
def unpack(i,d):
    a=g['accessors'][i]
    v=g['bufferViews'][a['bufferView']]
    offset=n+28+v.get('byteOffset',0)+a.get('byteOffset',0)
    return np.frombuffer(raw,dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=a['count']*d,offset=offset).reshape(-1,d)
node=next(k for k in g['nodes'] if k['name']==trousers.name)
p=g['meshes'][node['mesh']]['primitives'][0]
attr=p['attributes']
pos=unpack(attr['POSITION'],3)
weights=unpack(attr['WEIGHTS_0'],4)
joints=unpack(attr['JOINTS_0'],4)
# Collapse UV splits only when the skin weights and positions match.
unique,inv=np.unique(np.hstack((pos,weights,joints)),axis=0,return_inverse=True)
idx=inv.reshape(-1)[unpack(p['indices'],1).ravel()].reshape(-1,3)
counts=collections.Counter(tuple(sorted((tri[i],tri[(i+1)%3]))) for tri in idx for i in range(3))
assert set(counts.values())=={2} and len(unique)-len(counts)+len(idx)==2
print('Closed trouser surface verified in Blender and GLB')
clips={c['name']:c for c in g['animations']}
assert len(clips)==8
ad=rig.animation_data_create()
frames=0
for name,clip in clips.items():
    act=bpy.data.actions[name];ad.action=act;ad.action_slot=act.slots[0]
    starts={};moved=set()
    for f in range(int(np.ceil(act.frame_range[1]))+1):
        bpy.context.scene.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        frames+=1
        for obj in parts:
            xyz=verts(obj.evaluated_get(dg).data)
            assert np.isfinite(xyz).all() and np.abs(xyz).max()<28,(name,f,obj.name)
            if f==0:starts[obj.name]=xyz.copy()
            elif np.max(abs(xyz-starts[obj.name]))>.0001:moved.add(obj.name)
    print(name,len(moved),'moving wardrobe pieces',sorted(set(starts)-moved))
    if name!='Idle':assert len(moved)==len(parts)
print('Checked',frames,'frames')


