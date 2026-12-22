"""Reopen each source and compare its numbered faces to the GLB."""
import sys,json,struct
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy,bmesh
from shape import *

def check(name):
    base = folder(name)/name
    v,tiles,r,b,pitch = design(name)
    bpy.ops.wm.open_mainfile(filepath=str(base.with_suffix('.blend')))
    views = [s for sc in bpy.data.screens for a in sc.areas for s in a.spaces if s.type=='VIEW_3D']
    assert views and all(s.shading.type=='MATERIAL' and s.region_3d.view_distance>.01 for s in views)
    obj = bpy.data.objects[name]
    assert len(bpy.data.objects)==1 and obj.data.name==name and len(obj.data.materials)==1
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert all(p.normal.dot(p.center)>0 for p in me.polygons)
    assert bm.calc_volume(signed=True)>0
    bm.free()
    uv = me.uv_layers.active.data
    png = (base.parent/(name+'_Emerald.png')).read_bytes()
    packed = next(n.image for n in obj.active_material.node_tree.nodes if n.type=='TEX_IMAGE')
    assert packed.packed_file.data==png
    raw = base.with_suffix('.glb').read_bytes()
    assert raw[:4]==b'glTF' and struct.unpack_from('<II',raw,4)==(2,len(raw))
    length = struct.unpack_from('<I',raw,12)[0]
    gl = json.loads(raw[20:20+length])
    data = raw[28+length:]
    def view(i):
        item = gl['bufferViews'][i]
        off = item.get('byteOffset',0)
        return data[off:off+item['byteLength']]
    assert len(gl['images'])==1 and view(gl['images'][0]['bufferView'])==png
    assert len(gl['meshes'])==1 and gl['meshes'][0]['name']==name and gl['nodes'][0]['name']==name
    prim, = gl['meshes'][0]['primitives']
    def attr(key,n):
        acc = gl['accessors'][prim['attributes'][key]]
        return np.frombuffer(view(acc['bufferView']),'<f4').reshape(-1,n)
    pos = attr('POSITION',3)[:,[0,2,1]]*[1,-1,1]
    tex = attr('TEXCOORD_0',2)*[1,-1]+[0,1]
    nums,ns = [],[]
    count = [0]*4
    for i,t in enumerate(tiles):
        face = me.polygons[i]
        n = np.array(face.normal)
        assert np.dot(n,t['normal'])>.99999
        ns.append(n)
        coords = np.array([uv[j].uv[:] for j in face.loop_indices])
        assert np.max(abs(coords*SIZE-t['uv']))<.001
        for idx,coord in zip(face.vertices,coords):
            point = np.array(me.vertices[idx].co)
            near = np.linalg.norm(pos-point,axis=1)<1e-7
            assert np.min(np.linalg.norm(tex[near]-coord,axis=1))<1e-6
            if name=='d4':
                vertex = np.argmin(np.linalg.norm(v-(point/r-b*n)/(1-b),axis=1))
                assert vertex==t['face'][list(face.vertices).index(idx)]
                count[vertex]+=1
        grid = int(np.ceil(len(tiles)**.5))
        col,row = np.floor((coords.mean(0)*[SIZE,-SIZE]+[-16,SIZE-16])/pitch).astype(int)
        nums.append(row*grid+col+(len(tiles)!=10))
    assert len(set(nums))==len(tiles)
    if name=='d4':
        assert count==[3]*4
    else:
        dots = np.array(ns)@np.array(ns).T
        assert max(dots.min(1))<-.99999
        for i,j in enumerate(dots.argmin(1)):
            assert nums[i]+nums[j]==(9 if len(nums)==10 else len(nums)+1)
    print('Verified',name,len(tiles),'numbered faces',len(views),'views',flush=True)

for name in NAMES:
    check(name)
