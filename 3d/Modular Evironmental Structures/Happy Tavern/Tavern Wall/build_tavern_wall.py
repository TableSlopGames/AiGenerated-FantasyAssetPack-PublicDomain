import bpy, math, os, random, struct, zlib
from mathutils import Vector
OUT=os.path.dirname(os.path.abspath(__file__))
# Fresh, self-contained wall scene.
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for coll in (bpy.data.meshes,bpy.data.materials,bpy.data.images,bpy.data.cameras,bpy.data.lights):
    for block in list(coll):
        if block.users==0: coll.remove(block)

# Tileable 1K painted textures with restrained grain and plaster mottling.
def png(path, kind):
    w=h=1024; rows=[]
    for y in range(h):
        row=bytearray([0])
        for x in range(w):
            if kind=='wood':
                wave=5*math.sin(2*math.pi*(7*y/1024) + 1.4*math.sin(2*math.pi*3*x/1024)) + 2.5*math.sin(2*math.pi*(23*y/1024) + 2*math.sin(2*math.pi*11*x/1024))
                nick=1.8*math.sin(2*math.pi*(5*x+3*y)/1024)
                v=wave+nick
                rgb=(int(max(0,min(255,91+v))),int(max(0,min(255,48+v*.76))),int(max(0,min(255,26+v*.55))))
            else:
                # Continuous periodic plaster mottling, so opposite texture edges match.
                wave=2.2*math.sin(2*math.pi*5*x/1024)*math.sin(2*math.pi*7*y/1024)+1.3*math.sin(2*math.pi*13*(x+y)/1024)
                v=wave
                rgb=(int(190+v),int(173+v),int(143+v))
            row.extend(rgb)
        rows.append(bytes(row))
    def chunk(tag,data): return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
    raw=b''.join(rows)
    with open(path,'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b''))

png(os.path.join(OUT,'Tavern_Wood_1K.png'),'wood'); png(os.path.join(OUT,'Tavern_Plaster_1K.png'),'plaster')
def mat_img(name,filename,rough):
    im=bpy.data.images.load(os.path.join(OUT,filename),check_existing=True); im.pack()
    m=bpy.data.materials.new(name); m.diffuse_color=(.4,.25,.12,1); m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Roughness'].default_value=rough
    tex=m.node_tree.nodes.new('ShaderNodeTexImage'); tex.image=im; tex.interpolation='Linear'
    m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    return m
wood=mat_img('Warm oak | tavern timber','Tavern_Wood_1K.png',.78)
plaster=mat_img('Warm lime plaster | clean','Tavern_Plaster_1K.png',.92)

# Rectangular structural parts, cube-unwrapped for glTF.
def box(name, loc, dims, material, bevel=.012):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=name; o.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(material)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=1.0,correct_aspect=True); bpy.ops.object.mode_set(mode='OBJECT')
    if bevel:
        b=o.modifiers.new('Small worn edge','BEVEL'); b.width=bevel; b.segments=2
        o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return o

W=2.4; H=2.8; depth=.18; face=-.115
# Continuous plaster core; exact side width supports edge-to-edge repetition.
box('Wall core | plaster infill',(0,0,H/2),(W,depth,H),plaster,.006)
# Timber framing. Side posts are positioned so neighboring tiles butt into one full post.
beam=.12
for x,label in [(-W/2+beam/2,'Left tile edge half'),(W/2-beam/2,'Right tile edge half'),(0,'Center stud')]:
    box('Timber frame | '+label,(x,face,H/2),(beam,.12,H),wood,.014)
# Framing rails span the full module and meet cleanly at tile boundaries.
for z,label in [(0.08,'Bottom sill'),(0.20,'Lower rail'),(1.02,'Wainscot cap'),(1.12,'Mid rail'),(2.66,'Upper rail'),(2.74,'Top plate')]:
    box('Timber frame | '+label,(0,face,z),(W,.12,.08 if z not in (1.02,1.12) else .10),wood,.012)
# Neat lower wainscot: four narrow boards per bay, with small consistent shadow gaps.
for bay in (-.6,.6):
    for j in range(7):
        x=bay+(j-3)*.15
        box('Wainscot | vertical oak board',(x,face-.008,.62),(.138,.035,.72),wood,.006)
# Light, tidy upper plaster is divided by modest studs; no openings or edge-cut ornament.
# Add simple narrow inner trim at two regular intervals, aligned to the repeat rhythm.
for x in (-.4,.4):
    box('Timber frame | upper panel batten',(x,face-.012,1.90),(.045,.055,1.42),wood,.008)

# Godot collision-only box: node suffix is retained in the GLB; no visible collider mesh is imported.
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-.0425,1.4)); wall_col=bpy.context.object
wall_col.name='Tavern Wall Collision-colonly'; wall_col.data.name='Tavern Wall Collision Mesh'; wall_col.dimensions=(2.4,.265,2.8)
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); wall_col.display_type='WIRE'; wall_col.color=(.1,.8,.25,1); wall_col.hide_render=True# Scene, camera, preview. Scale follows the 1.67 m elf; a 2.8 m wall leaves headroom for taller men.
bpy.context.scene.unit_settings.system='METRIC'; bpy.context.scene.unit_settings.scale_length=1.0
bpy.context.scene.render.engine='BLENDER_EEVEE'; bpy.context.scene.render.resolution_x=1000; bpy.context.scene.render.resolution_y=900; bpy.context.scene.render.resolution_percentage=100
bpy.context.scene.world.color=(.12,.12,.12)
bpy.ops.object.camera_add(location=(3.0,-4.5,2.35)); cam=bpy.context.object; cam.name='Preview Camera'; cam.data.lens=55; cam.rotation_euler=(Vector((0,0,1.35))-cam.location).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=cam
for name,loc,power,size in [('Key',(1.1,-2.7,4.1),500,3.0),('Fill',(-2.2,-1.5,2.6),260,2.5),('Rim',(0.8,1.0,3.5),350,2.0)]:
    bpy.ops.object.light_add(type='AREA',location=loc); l=bpy.context.object; l.name='Preview Light | '+name; l.data.energy=power; l.data.shape='DISK'; l.data.size=size; l.rotation_euler=(Vector((0,0,1.35))-l.location).to_track_quat('-Z','Y').to_euler()
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D': area.spaces.active.shading.type='MATERIAL'
# Save with thumbnail generation disabled, then export the tile as a texture-packed GLB.
old=bpy.context.preferences.filepaths.file_preview_type
try:
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'Tavern Wall.blend'))
finally: bpy.context.preferences.filepaths.file_preview_type=old
bpy.context.scene.render.filepath=os.path.join(OUT,'Tavern Wall Preview.png'); bpy.ops.render.render(write_still=True)
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in meshes: o.select_set(True)
bpy.context.view_layer.objects.active=meshes[0]
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'Tavern Wall.glb'),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
