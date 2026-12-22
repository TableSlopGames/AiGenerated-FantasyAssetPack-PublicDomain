import bpy, glob,json,struct
views=[a.spaces.active.shading.type for s in bpy.data.screens for a in s.areas if a.type=='VIEW_3D']
print(views)
assert set(views)=={'MATERIAL'}
assert any(i.packed_file and i.size[0]==1024 for i in bpy.data.images)
for f in glob.glob('*.glb'):
 b=open(f,'rb').read()
 n=struct.unpack_from('<I',b,12)[0]
 g=json.loads(b[20:20+n])
 img=g['images'][0]
 off=g['bufferViews'][img['bufferView']].get('byteOffset',0)+28+n
 assert b[off:off+4]==b'\x89PNG'
 assert struct.unpack_from('>II',b,off+16)==(1024,1024)
 assert any('baseColorTexture' in m['pbrMetallicRoughness'] for m in g['materials'])
 assert all('TEXCOORD_0' in m['primitives'][0]['attributes'] for m in g['meshes'])
 assert any('Iron nail' in m['name'] for m in g['meshes'])
 assert len(g['meshes'])==len(bpy.data.collections[f[:-4].replace('_',' ')].objects)
 print(f,len(g['meshes']),'verified')
