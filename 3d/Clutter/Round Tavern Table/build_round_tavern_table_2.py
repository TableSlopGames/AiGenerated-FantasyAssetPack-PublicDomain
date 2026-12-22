import bpy, math, os
from mathutils import Vector

OUT=os.path.dirname(os.path.abspath(__file__))
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for collection in (bpy.data.materials,bpy.data.meshes,bpy.data.images,bpy.data.curves):
    for block in list(collection):
        if block.users==0: collection.remove(block)

woods={}
stains={'Oak':(.14,.12,.10),'Maple':(.24,.19,.14),'Cherry':(.17,.095,.075)}
for name in ('Oak','Maple','Cherry'):
    image=bpy.data.images.load(os.path.join(OUT,name+'_Albedo.png'),check_existing=True); image.pack()
    mat=bpy.data.materials.new(name); mat.diffuse_color=(.33,.12,.035,1); mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF'); bs.inputs['Roughness'].default_value=.88
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage'); tex.image=image; tex.label=name+' painted grain'
    coord=mat.node_tree.nodes.new('ShaderNodeTexCoord')
    mat.node_tree.links.new(coord.outputs['Generated'],tex.inputs['Vector'])
    stain=mat.node_tree.nodes.new('ShaderNodeMixRGB'); stain.blend_type='MULTIPLY'; stain.inputs[0].default_value=1; stain.inputs[2].default_value=(*stains[name],1); stain.label='Dark tavern stain'
    mat.node_tree.links.new(tex.outputs['Color'],stain.inputs[1]); mat.node_tree.links.new(stain.outputs['Color'],bs.inputs['Base Color'])
    woods[name]=mat
iron=bpy.data.materials.new('Dark iron nails'); iron.diffuse_color=(.045,.05,.055,1); iron.use_nodes=True
ibs=iron.node_tree.nodes.get('Principled BSDF'); ibs.inputs['Base Color'].default_value=(.035,.04,.045,1); ibs.inputs['Metallic'].default_value=.65; ibs.inputs['Roughness'].default_value=.48

def wood_slots(obj):
    for mat in woods.values(): obj.data.materials.append(mat)
    for face in obj.data.polygons: face.material_index=0

def beam(name,loc,scale,bevel=.012):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); ob=bpy.context.object; ob.name=name; ob.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); wood_slots(ob)
    mod=ob.modifiers.new('Soft carved edges','BEVEL'); mod.width=bevel; mod.segments=3
    ob.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
    return ob

# Thick round plank top with a softened, dark-stained rim.
R=.60; top=.78; thickness=.095; strips=12; strip=2*R/strips
for row in range(strips):
    y0=-R+row*strip+.0005; y1=-R+(row+1)*strip-.0005
    ys=[y0+(y1-y0)*i/5 for i in range(6)]
    outline=[(math.sqrt(max(0,R*R-y*y)),y) for y in ys]+[(-math.sqrt(max(0,R*R-y*y)),y) for y in reversed(ys)]
    n=len(outline); verts=[(x,y,z) for z in (top-thickness,top) for x,y in outline]
    faces=[tuple(range(n,2*n)),tuple(reversed(range(n)))]
    for i in range(n): faces.append((i,(i+1)%n,(i+1)%n+n,i+n))
    me=bpy.data.meshes.new('Top board %02d mesh'%(row+1)); me.from_pydata(verts,[],faces); me.update()
    uv=me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        for li in poly.loop_indices:
            x,y=outline[me.loops[li].vertex_index%n]; uv.data[li].uv=((x/R+1)/2,(y/R+1)/2)
    ob=bpy.data.objects.new('Round top | board %02d'%(row+1),me); bpy.context.collection.objects.link(ob); wood_slots(ob)
    bevel=ob.modifiers.new('Worn tabletop edge','BEVEL'); bevel.width=.004; bevel.segments=2
    ob.modifiers.new('Weighted top normals','WEIGHTED_NORMAL')

# A broad, turned pedestal with a collar beneath the tabletop.
profile=[(.08,.105),(.12,.14),(.18,.17),(.23,.15),(.28,.105),(.34,.09),(.59,.09),(.63,.12),(.66,.16),(.69,.14)]
segments=40; verts=[]; faces=[]
for z,r in profile:
    for j in range(segments):
        a=math.tau*j/segments; verts.append((r*math.cos(a),r*math.sin(a),z))
for k in range(len(profile)-1):
    for j in range(segments): faces.append((k*segments+j,k*segments+(j+1)%segments,(k+1)*segments+(j+1)%segments,(k+1)*segments+j))
faces.append(tuple(range(segments-1,-1,-1)))
faces.append(tuple((len(profile)-1)*segments+j for j in range(segments)))
me=bpy.data.meshes.new('Turned pedestal mesh'); me.from_pydata(verts,[],faces); me.update()
post=bpy.data.objects.new('Pedestal | turned center post',me); bpy.context.collection.objects.link(post); wood_slots(post)
for face in me.polygons: face.use_smooth=True

# Three sweeping tripod feet, shaped from the post outward with a gradual rise at the toes.
def bezier(a,b,c,d,t):
    u=1-t; return u**3*a+3*u*u*t*b+3*u*t*t*c+t**3*d
for leg in range(3):
    ang=math.tau*leg/3; radial=Vector((math.cos(ang),math.sin(ang),0)); side=Vector((-math.sin(ang),math.cos(ang),0))
    p0=radial*.105+Vector((0,0,.190))
    p1=radial*.23+Vector((0,0,.125))
    p2=radial*.42+Vector((0,0,.065))
    p3=radial*.47+Vector((0,0,0.0))
    count=12; sides=10; vs=[]; fs=[]
    for i in range(count+1):
        t=i/count; center=bezier(p0,p1,p2,p3,t)
        tangent=(bezier(p0,p1,p2,p3,min(1,t+.01))-bezier(p0,p1,p2,p3,max(0,t-.01))).normalized()
        axis_b=tangent.cross(side).normalized(); radius=.072*(1-.32*t)+.012*math.sin(math.pi*t)
        for j in range(sides):
            q=center+radius*(side*math.cos(math.tau*j/sides)+axis_b*math.sin(math.tau*j/sides)); vs.append(tuple(q))
    for i in range(count):
        for j in range(sides): fs.append((i*sides+j,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,(i+1)*sides+j))
    me=bpy.data.meshes.new('Curved tripod foot %02d mesh'%(leg+1)); me.from_pydata(vs,[],fs); me.update()
    ob=bpy.data.objects.new('Pedestal | curved foot %02d'%(leg+1),me); bpy.context.collection.objects.link(ob); wood_slots(ob)
    for face in me.polygons: face.use_smooth=True
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=.048,location=tuple(p3))
    toe=bpy.context.object; toe.name='Pedestal | rounded toe %02d'%(leg+1); toe.scale=(1,1,.82); wood_slots(toe)

# Small dark hand-forged nail heads around the perimeter.
for a in [math.tau*j/24 for j in range(24)]:
    x=.555*math.cos(a); y=.555*math.sin(a)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=.008,location=(x,y,top-.004))
    nail=bpy.context.object; nail.name='Tabletop | dark iron nail'; nail.scale=(1,1,.5); nail.data.materials.append(iron)

# Studio preview.
bpy.ops.object.camera_add(location=(2.0,-2.8,2.0)); camera=bpy.context.object; camera.name='Preview Camera'; camera.data.lens=52
camera.rotation_euler=(Vector((0,0,.40))-camera.location).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=camera
for name,loc,power,size in [('Key Light',(1.4,-1.8,2.5),420,2.4),('Fill Light',(-1.8,-.5,1.5),250,2.0),('Rim Light',(.4,1.6,2.1),390,1.8)]:
    bpy.ops.object.light_add(type='AREA',location=loc); light=bpy.context.object; light.name=name; light.data.energy=power; light.data.shape='DISK'; light.data.size=size
    light.rotation_euler=(Vector((0,0,.4))-light.location).to_track_quat('-Z','Y').to_euler()
bpy.context.scene.unit_settings.system='METRIC'; bpy.context.scene.unit_settings.scale_length=1
bpy.context.scene.render.engine='BLENDER_EEVEE'; bpy.context.scene.render.resolution_x=900; bpy.context.scene.render.resolution_y=900; bpy.context.scene.render.resolution_percentage=100
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D': area.spaces.active.shading.type='MATERIAL'

all_meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
wood_meshes=[o for o in all_meshes if not o.name.startswith('Tabletop | dark iron nail')]
for wood_name,mat in woods.items():
    for ob in wood_meshes: ob.data.materials[0]=mat
    bpy.ops.object.select_all(action='DESELECT')
    for ob in all_meshes: ob.select_set(True)
    if wood_name=='Oak':
        active=next(o for o in wood_meshes if o.name.startswith('Round top |'))
        bpy.context.view_layer.objects.active=active
        old=bpy.context.preferences.filepaths.file_preview_type
        try:
            bpy.context.preferences.filepaths.file_preview_type='NONE'
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'Round Tavern Table 2.blend'))
        finally: bpy.context.preferences.filepaths.file_preview_type=old
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'Round Tavern Table 2 '+wood_name+'.glb'),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
    bpy.context.scene.render.filepath=os.path.join(OUT,'Round Tavern Table 2 '+wood_name+' Preview.png')
    bpy.ops.render.render(write_still=True)
for ob in wood_meshes: ob.data.materials[0]=woods['Oak']
bpy.context.scene.render.filepath=os.path.join(OUT,'Round Tavern Table 2 Preview.png')
bpy.ops.render.render(write_still=True)
