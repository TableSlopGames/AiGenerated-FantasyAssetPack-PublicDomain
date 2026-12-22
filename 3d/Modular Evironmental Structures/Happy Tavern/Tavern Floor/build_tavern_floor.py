import bpy, os, math
from mathutils import Vector
OUT=os.path.dirname(os.path.abspath(__file__))
BASE=os.path.join(os.path.dirname(OUT),'Tavern Wall','Tavern Wall.blend')
# Darken the existing tileable tavern oak slightly for a richer, floor-worn finish.
import struct,zlib
src=os.path.join(os.path.dirname(OUT),'Tavern Wall','Tavern_Wood_1K.png')
dst=os.path.join(OUT,'Tavern_Floor_Oak_1K.png')
data=open(src,'rb').read(); pos=8; chunks=[]; width=height=0
while pos<len(data):
    length=struct.unpack('>I',data[pos:pos+4])[0]; tag=data[pos+4:pos+8]; payload=data[pos+8:pos+8+length]; pos+=12+length
    if tag==b'IHDR': width,height=struct.unpack('>II',payload[:8])
    if tag==b'IDAT': chunks.append(payload)
raw=zlib.decompress(b''.join(chunks)); stride=width*3; out=bytearray()
for y in range(height):
    row=bytearray(raw[y*(stride+1):(y+1)*(stride+1)])
    if row[0]!=0: raise ValueError('Expected filter-zero tileable wood PNG')
    for i in range(1,len(row),3):
        row[i]=int(row[i]*.78); row[i+1]=int(row[i+1]*.70); row[i+2]=int(row[i+2]*.68)
    out.extend(row)
def chunk(tag,payload): return struct.pack('>I',len(payload))+tag+payload+struct.pack('>I',zlib.crc32(tag+payload)&0xffffffff)
with open(dst,'wb') as f: f.write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',width,height,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(bytes(out),6))+chunk(b'IEND',b''))
image=bpy.data.images.load(dst,check_existing=True); image.pack()
wood=bpy.data.materials.new('Tavern floor | dark oak planks'); wood.diffuse_color=(.22,.09,.035,1); wood.use_nodes=True
bs=wood.node_tree.nodes.get('Principled BSDF'); bs.inputs['Roughness'].default_value=.82
tex=wood.node_tree.nodes.new('ShaderNodeTexImage'); tex.image=image; wood.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
# Clear the background startup scene.
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
# Square 2.4 m tile. Boards run along X, repeat cleanly across X and Y, and have tiny seams.
W=2.4; rows=12; pitch=W/rows; gap=.002; thickness=.045
verts=[]; faces=[]; face_uvs=[]
for row in range(rows):
    y0=-W/2+row*pitch+gap/2; y1=-W/2+(row+1)*pitch-gap/2
    z0=-thickness; z1=0.0; base=len(verts)
    verts.extend([(-W/2,y0,z0),(W/2,y0,z0),(W/2,y1,z0),(-W/2,y1,z0),(-W/2,y0,z1),(W/2,y0,z1),(W/2,y1,z1),(-W/2,y1,z1)])
    quads=[(base,base+3,base+2,base+1),(base+4,base+5,base+6,base+7),(base,base+1,base+5,base+4),(base+1,base+2,base+6,base+5),(base+2,base+3,base+7,base+6),(base+3,base,base+4,base+7)]
    faces.extend(quads)
    # The top face maps across the whole tile, so the grain and color continue at every edge.
    face_uvs.append([((y0+W/2)/W,0.0),((y0+W/2)/W,1.0),((y1+W/2)/W,1.0),((y1+W/2)/W,0.0)])
    for _ in range(5): face_uvs.append([(0,0),(1,0),(1,1),(0,1)])
mesh=bpy.data.meshes.new('Tavern floor plank mesh'); mesh.from_pydata(verts,[],faces); mesh.update(); uv=mesh.uv_layers.new(name='UVMap')
# Set UV coordinates per face. Top v spans the tile length along each plank.
loop_index=0
for face_index,poly in enumerate(mesh.polygons):
    uvs_for_face=face_uvs[face_index]
    if face_index%6==1:
        row=face_index//6; y0=-W/2+row*pitch+gap/2; y1=-W/2+(row+1)*pitch-gap/2
        uvs_for_face=[(0,( -W/2+0)/W),(1,(-W/2+W)/W),(1,(-W/2+W)/W),(0,(-W/2+0)/W)]
        # Top face verts are x-low/x-high paired with the full board length, and y-low/y-high.
        uvs_for_face=[(0,0),(1,0),(1,1),(0,1)]
        # Rotate the tileable wood map so the grain follows the plank length.
        yvals=[y0,y0,y1,y1]; xvals=[-W/2,W/2,W/2,-W/2]
        for li,x,y in zip(poly.loop_indices,xvals,[y0,y0,y1,y1]): uv.data[li].uv=((y+W/2)/W,(x+W/2)/W)
    else:
        for li,coord in zip(poly.loop_indices,uvs_for_face): uv.data[li].uv=coord
floor=bpy.data.objects.new('Tavern Floor | oak plank tile',mesh); bpy.context.collection.objects.link(floor); floor.data.materials.append(wood)

# A simple box collider sits flush under the planks. Godot recognizes the node suffix on GLB import.
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,-thickness-.05)); col=bpy.context.object; col.name='Tavern Floor Collision-colonly'; col.data.name='Tavern Floor Collision Mesh'; col.dimensions=(W,W,.10)
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); col.display_type='WIRE'; col.color=(.15,.8,.3,1); col.hide_render=True

scene=bpy.context.scene; scene.unit_settings.system='METRIC'; scene.unit_settings.scale_length=1.0
scene.render.engine='BLENDER_EEVEE'; scene.render.resolution_x=1000; scene.render.resolution_y=1000; scene.render.resolution_percentage=100; scene.world.color=(.12,.12,.12)
bpy.ops.object.camera_add(location=(3.4,-3.8,4.0)); cam=bpy.context.object; cam.name='Floor Preview Camera'; cam.data.type='ORTHO'; cam.data.ortho_scale=3.7; cam.rotation_euler=(Vector((0,0,-.035))-cam.location).to_track_quat('-Z','Y').to_euler(); scene.camera=cam
for name,loc,power,size in [('Key',(1.0,-2.0,3.0),440,2.4),('Fill',(-2.2,-.8,2.1),220,2.2),('Rim',(.2,1.6,2.8),300,1.8)]:
    bpy.ops.object.light_add(type='AREA',location=loc); light=bpy.context.object; light.name='Floor Preview Light | '+name; light.data.energy=power; light.data.shape='DISK'; light.data.size=size; light.rotation_euler=(Vector((0,0,-.03))-light.location).to_track_quat('-Z','Y').to_euler()
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D': area.spaces.active.shading.type='MATERIAL'
old=bpy.context.preferences.filepaths.file_preview_type
try:
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'Tavern Floor.blend'))
finally: bpy.context.preferences.filepaths.file_preview_type=old
scene.render.filepath=os.path.join(OUT,'Tavern Floor Preview.png'); bpy.ops.render.render(write_still=True)
bpy.ops.object.select_all(action='DESELECT'); floor.select_set(True); col.select_set(True); bpy.context.view_layer.objects.active=floor
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'Tavern Floor.glb'),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
