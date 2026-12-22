import bpy, math, os, random
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials, bpy.data.meshes, bpy.data.images, bpy.data.curves):
    for block in list(datablocks):
        if block.users == 0:
            datablocks.remove(block)

def mat(name, color, metallic=0.0, roughness=.75):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Metallic'].default_value=metallic; bs.inputs['Roughness'].default_value=roughness
    return m

# A hand-painted 512 px oak map with broad, readable grain and irregular stave shading.
wood_img=bpy.data.images.new('Oak Staves | hand-painted albedo',width=512,height=512,alpha=False)
rng=random.Random(4207); pixels=[0.0]*(512*512*4)
tones=[rng.uniform(.72,1.0) for _ in range(16)]
for y in range(512):
    v=y/512
    for x in range(512):
        u=x/512; si=min(15,int(u*16)); local=(u*16)%1
        wave=.5*math.sin(v*22+local*7)+.28*math.sin(v*51-local*13)+.22*math.sin(v*97+local*17)
        grain=.10*math.sin(local*math.tau*19+v*8)+.045*math.sin(local*math.tau*43-v*12)
        seam=-.23*math.exp(-min(local,1-local)**2*900)
        knot=.07*math.sin(v*math.tau*3+si*1.8)*math.exp(-((local-(.25 if si%2 else .7))/.12)**2)
        s=max(.30,min(1.12,tones[si]+wave*.08+grain+seam+knot))
        i=(y*512+x)*4; pixels[i:i+4]=[min(1,.42*s),min(1,.19*s),min(1,.065*s),1]
wood_img.pixels[:]=pixels; wood_img.filepath_raw=os.path.join(OUT,'Oak_Staves_Albedo.png'); wood_img.file_format='PNG'; wood_img.save(); wood_img.pack()
wood=mat('Warm oak | hand-painted grain',(.38,.16,.045),0,.88)
tex=wood.node_tree.nodes.new('ShaderNodeTexImage'); tex.image=wood_img; tex.label='512 px painted oak grain'
wood.node_tree.links.new(tex.outputs['Color'],wood.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
iron=mat('Forged iron hoops',(.075,.095,.105),.72,.42)
brass=mat('Aged brass tap',(.43,.24,.055),.78,.29)
steel=mat('Polished steel faucet',(.48,.53,.57),.88,.27)
dark=mat('Tap recess and seams',(.018,.012,.006),.05,.9)
end_img=bpy.data.images.new('Oak End | bisected tree rings',width=512,height=512,alpha=False)
epix=[0.0]*(512*512*4); rng_end=random.Random(77)
for y in range(512):
    py=(y/511-.5)*2
    for x in range(512):
        px=(x/511-.5)*2; r=math.sqrt(px*px+py*py); a=math.atan2(py,px)
        warp=.014*math.sin(a*3+r*9)+.006*math.sin(a*7-r*14)
        ring=.5+.5*math.sin((r+warp)*math.tau*11+.12*math.sin(a*2))
        fine=.5+.5*math.sin((r+warp)*math.tau*34+.1*math.sin(a*5))
        radial=.5+.5*math.sin(a*17+r*110)
        shade=max(.28,min(1.08,.73+.22*ring+.045*(fine-.5)-.09*(radial>.97)))
        i=(y*512+x)*4; epix[i:i+4]=[min(1,.40*shade),min(1,.16*shade),min(1,.045*shade),1]
end_img.pixels[:]=epix; end_img.filepath_raw=os.path.join(OUT,'Oak_Endgrain_Albedo.png'); end_img.file_format='PNG'; end_img.save(); end_img.pack()
wood_end=mat('Oak end grain | bisected tree rings',(.30,.105,.025),0,.9)
end_tex=wood_end.node_tree.nodes.new('ShaderNodeTexImage'); end_tex.image=end_img; end_tex.label='Cut tree rings and radial grain'
wood_end.node_tree.links.new(end_tex.outputs['Color'],wood_end.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])

def mesh_obj(name, verts, faces, material, uv=None):
    me=bpy.data.meshes.new(name+' mesh'); me.from_pydata(verts,[],faces); me.materials.append(material); me.update()
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
    if uv:
        layer=me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            for li in poly.loop_indices: layer.data[li].uv=uv[me.loops[li].vertex_index]
    return ob

def cylinder(name, radius, depth, loc, material, axis='Z', vertices=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=radius,depth=depth,location=loc)
    ob=bpy.context.object; ob.name=name; ob.data.materials.append(material)
    if axis=='Y': ob.rotation_euler[0]=math.pi/2
    elif axis=='X': ob.rotation_euler[1]=math.pi/2
    for p in ob.data.polygons: p.use_smooth=(len(p.vertices)==4)
    return ob

# Barrel is 0.88 m wide by 1.08 m high, scaled as a tavern counter keg.
N=16; profile=[(.06,.37),(.14,.42),(.38,.47),(.70,.49),(.92,.46),(1.04,.40),(1.08,.37)]
def radius(z):
    for (z0,r0),(z1,r1) in zip(profile,profile[1:]):
        if z<=z1:
            t=(z-z0)/(z1-z0); return r0+(r1-r0)*t
    return profile[-1][1]

# Dark inset core visible through the stave seams.
verts=[]; faces=[]
for z,r in profile:
    for j in range(N):
        a=math.tau*j/N; verts.append((.96*r*math.cos(a),.96*r*math.sin(a),z))
for k in range(len(profile)-1):
    for j in range(N): faces.append((k*N+j,k*N+(j+1)%N,(k+1)*N+(j+1)%N,(k+1)*N+j))
mesh_obj('Barrel | shadowed inner core',verts,faces,dark)

# Individual slightly crowned staves; their separate object names support later edits.
for j in range(N):
    verts=[]; faces=[]; uv=[]; rows=12; cols=4
    a0=math.tau*j/N+.012; a1=math.tau*(j+1)/N-.012
    for side in range(2):
        for iz in range(rows+1):
            z=.065+1.01*iz/rows; r=radius(z)
            for ix in range(cols+1):
                t=ix/cols; a=a0+(a1-a0)*t
                crown=.008*math.sin(math.pi*t) if side==0 else 0
                rr=r+crown if side==0 else r-.035
                verts.append((rr*math.cos(a),rr*math.sin(a),z))
                uv.append((j/N+t/N,iz/rows))
    layer=(rows+1)*(cols+1)
    for iz in range(rows):
        for ix in range(cols):
            q=iz*(cols+1)+ix; faces.append((q,q+1,q+cols+2,q+cols+1))
            a=layer+q; faces.append((a,a+cols+1,a+cols+2,a+1))
    for ix in (0,cols):
        for iz in range(rows):
            q=iz*(cols+1)+ix; faces.append((q,layer+q,layer+q+cols+1,q+cols+1))
    for ix in range(cols):
        q=ix; faces.append((q,q+1,layer+q+1,layer+q))
        q=rows*(cols+1)+ix; faces.append((q,layer+q,layer+q+1,q+1))
    ob=mesh_obj('Oak stave %02d'%(j+1),verts,faces,wood,uv)
    for p in ob.data.polygons: p.use_smooth=True

# Top and bottom end boards, broad and readable.
for z in (.075,1.075):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.37,depth=.035,location=(0,0,z))
    ob=bpy.context.object; ob.name='Oak end cap'; ob.data.materials.append(wood_end)

# Two broad forged hoops following the barrel contour.
def hoop(name,z,width=.065):
    seg=64; verts=[]; faces=[]
    for dz in (-width/2,width/2):
        r=radius(z+dz)+.012
        for j in range(seg):
            a=math.tau*j/seg; verts.append((r*math.cos(a),r*math.sin(a),z+dz))
    for j in range(seg): faces.append((j,(j+1)%seg,seg+(j+1)%seg,seg+j))
    ob=mesh_obj(name,verts,faces,iron)
    sol=ob.modifiers.new('Hoop thickness','SOLIDIFY'); sol.thickness=.012
    bev=ob.modifiers.new('Soft forged edges','BEVEL'); bev.width=.006; bev.segments=2
hoop('Upper forged iron hoop',.82); hoop('Lower forged iron hoop',.28)

# Shallow rivet seats and flat-backed heads follow the band normals all the way around.
# Each head overlaps the band slightly, so it reads as driven through the metal.
for z in (.82,.28):
    for j in range(16):
        a=math.tau*j/16
        normal=Vector((math.cos(a),math.sin(a),0))
        band_outer=radius(z)+.012
        seat_r=band_outer+.002
        bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.017,depth=.004,location=(seat_r*normal.x,seat_r*normal.y,z))
        seat=bpy.context.object; seat.name='Hoop rivet | punched seat'; seat.rotation_mode='QUATERNION'; seat.rotation_quaternion=normal.to_track_quat('Z','Y'); seat.data.materials.append(iron)
        bevel=seat.modifiers.new('Soft punched rim','BEVEL'); bevel.width=.0015; bevel.segments=2
        head_r=band_outer+.004
        bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.013,depth=.012,location=(head_r*normal.x,head_r*normal.y,z))
        head=bpy.context.object; head.name='Hoop rivet | driven flat head'; head.rotation_mode='QUATERNION'; head.rotation_quaternion=normal.to_track_quat('Z','Y'); head.data.materials.append(brass)
        bevel=head.modifiers.new('Rounded rivet edge','BEVEL'); bevel.width=.003; bevel.segments=3

# Lay the cask on its side. The barrel axis becomes horizontal and the original
# +Y side becomes the upward-facing crown where a gravity-fed tap belongs.
root=bpy.data.objects.new('Tapped Beer Barrel | horizontal root',None); bpy.context.collection.objects.link(root)
root.empty_display_type='PLAIN_AXES'; root.empty_display_size=.18
for ob in list(bpy.context.scene.objects):
    if ob is not root and ob.type in {'MESH','EMPTY'}:
        ob.parent=root; ob.matrix_parent_inverse=root.matrix_world.inverted()
root.rotation_euler[0]=math.pi/2
bpy.context.view_layer.update()

# Garden-style steel faucet mounted into the circular front end. It sits low on
# the face, just inside the transition to the curved staves. The backplate has a
# small stand-off; the outlet bends down about 70 degrees from the outward axis.
end_y=-1.075
tap_z=-.26
cylinder('Tap | end-face mounting flange',.085,.025,(0,end_y-.03,tap_z),steel,'Y',32)
cylinder('Tap | valve body',.042,.12,(0,end_y-.09,tap_z),steel,'Y',24)
cylinder('Tap | spindle collar',.041,.035,(0,end_y-.09,tap_z+.058),steel,'Z',24)

# Short eased steel outlet: it stays nearly level at first, then turns faster
# toward a 70-degree finish. Integrating the angle keeps it compact instead of
# sending the nozzle straight down.
path=[Vector((0,end_y-.14,tap_z))]
pipe_len=.20; samples=24; ds=pipe_len/samples
for i in range(samples):
    t=(i+.5)/samples
    angle=math.radians(70)*t*t
    prev=path[-1]
    path.append(Vector((0,prev.y-ds*math.cos(angle),prev.z-ds*math.sin(angle))))
direction=Vector((0,-math.cos(math.radians(70)),-math.sin(math.radians(70))))
pipe_vs=[]; pipe_fs=[]; sides=16; rad=.027
for i,pt in enumerate(path):
    tangent=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
    axis_u=Vector((1,0,0)); axis_v=tangent.cross(axis_u).normalized()
    for j in range(sides):
        a=math.tau*j/sides; q=pt+rad*(axis_u*math.cos(a)+axis_v*math.sin(a)); pipe_vs.append(tuple(q))
for i in range(len(path)-1):
    for j in range(sides):
        a=i*sides+j; b=i*sides+(j+1)%sides; pipe_fs.append((a,b,b+sides,a+sides))
pipe=mesh_obj('Tap | bent outlet pipe 70 degree drop',pipe_vs,pipe_fs,steel)
for face in pipe.data.polygons: face.use_smooth=True
nozzle=cylinder('Tap | downward nozzle lip',.034,.025,tuple(path[-1]),steel,'Z',24)
nozzle.rotation_mode='QUATERNION'; nozzle.rotation_quaternion=direction.to_track_quat('Z','Y')
# Handle pivot spins about the vertical spindle axis on the end face.
pivot=bpy.data.objects.new('Tap Handle Pivot | spin this',None); bpy.context.collection.objects.link(pivot)
pivot.location=(0,end_y-.09,tap_z+.108); pivot.empty_display_type='CIRCLE'; pivot.empty_display_size=.07
cylinder('Tap handle | stem',.014,.06,(0,end_y-.09,tap_z+.068),steel,'Z',16)
cylinder('Tap handle | cross grip',.018,.18,(0,end_y-.09,tap_z+.108),steel,'X',16)
for x in (-.09,.09):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.022,location=(x,end_y-.09,tap_z+.108))
    ob=bpy.context.object; ob.name='Tap handle | rounded end'; ob.data.materials.append(steel)
for ob in list(bpy.context.scene.objects):
    if ob.name.startswith('Tap handle |'):
        ob.parent=pivot; ob.matrix_parent_inverse=pivot.matrix_world.inverted()

# Apply a worn painted wood feel while keeping clean readable facets.
bpy.context.scene.unit_settings.system='METRIC'; bpy.context.scene.unit_settings.scale_length=1.0
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D': area.spaces.active.shading.type='MATERIAL'
bpy.context.scene.render.engine='BLENDER_EEVEE'
bpy.context.scene.render.resolution_x=900; bpy.context.scene.render.resolution_y=900; bpy.context.scene.render.resolution_percentage=100
bpy.context.scene.render.image_settings.file_format='PNG'

# Studio preview camera and soft lighting.
bpy.ops.object.camera_add(location=(2.15,-3.45,2.15))
camera=bpy.context.object; camera.name='Preview Camera'; camera.rotation_euler=(Vector((0,-.85,.08))-camera.location).to_track_quat('-Z','Y').to_euler(); camera.data.lens=52
bpy.context.scene.camera=camera
for name,loc,power,size in [('Key Light',(1.5,-2.2,3.0),450,3.0),('Fill Light',(-2.0,-1.0,1.6),260,2.5),('Rim Light',(0.4,1.8,2.4),500,2.0)]:
    bpy.ops.object.light_add(type='AREA',location=loc); light=bpy.context.object; light.name=name; light.data.energy=power; light.data.shape='DISK'; light.data.size=size
    light.rotation_euler=(Vector((0,-.85,.08))-light.location).to_track_quat('-Z','Y').to_euler()
bpy.context.scene.render.filepath=os.path.join(OUT,'Tapped_Beer_Barrel_Preview.png')

# Select whole asset and save source/export. Preserve preview preference around save.
bpy.ops.object.select_all(action='SELECT')
prev=bpy.context.preferences.filepaths.file_preview_type
try:
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'Tapped_Beer_Barrel.blend'))
finally:
    bpy.context.preferences.filepaths.file_preview_type=prev
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'Tapped_Beer_Barrel.glb'),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
