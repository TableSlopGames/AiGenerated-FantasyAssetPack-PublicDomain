import bpy, math, os
from mathutils import Vector, Matrix

ROOT = r'D:\AiGenerated-FantasyAssetPack-PublicDomain\2d\Assets\Blender'
scene = bpy.context.scene
if bpy.context.object and bpy.context.object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')
arm = bpy.data.objects['DM_Screen_Armature']
arm.animation_data_clear()
arm.matrix_world = Matrix.Identity(4)
arm.data = arm.data.copy()
bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
for b in arm.data.edit_bones:
    b.parent = None
for name,x in [('Hinge_0',-.28),('Hinge_1',0),('Hinge_2',0),('Hinge_3',.28)]:
    b = arm.data.edit_bones[name]
    b.head = (x,-.0065 if name in ['Hinge_0','Hinge_3'] else 0,0)
    b.tail = (x,b.head.y,.22)
    b.roll = 0
for name in ['Hinge_0','Hinge_2','Hinge_3']:
    arm.data.edit_bones[name].parent = arm.data.edit_bones['Hinge_1']
bpy.ops.object.mode_set(mode='OBJECT')
for b in arm.pose.bones:
    b.matrix_basis = Matrix.Identity(4)
    b.rotation_mode = 'XYZ'
arm.show_in_front = True
arm['Instructions'] = 'Frames 1/25 open; 85/115 closed; 175/200 open. Wings rotate around bone local Y. Closed center seam = 1.5 mm.'

def material(name,color,rough):
    m=bpy.data.materials.new(name); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=rough
    m.diffuse_color=(*color,1)
    return m,p
leather,p=material('DM_Leather_Grained',(.045,.018,.008),.48)
n=leather.node_tree.nodes; l=leather.node_tree.links
noise=n.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=850
noise.inputs['Detail'].default_value=2
bump=n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.22; bump.inputs['Distance'].default_value=.00022
l.new(noise.outputs['Fac'],bump.inputs['Height']); l.new(bump.outputs['Normal'],p.inputs['Normal'])
art=leather.copy(); art.name='DM_Leather_Embossed_Artwork'
n=art.node_tree.nodes; l=art.node_tree.links; p=n.get('Principled BSDF')
tex=n.new('ShaderNodeTexImage'); tex.image=bpy.data.images.load(os.path.join(ROOT,'dm_screen_leather_v2.png'),check_existing=True)
tex.image.pack(); l.new(tex.outputs['Color'],p.inputs['Base Color'])
emb=n.new('ShaderNodeBump'); emb.inputs['Strength'].default_value=.2; emb.inputs['Distance'].default_value=.00045
l.new(tex.outputs['Color'],emb.inputs['Height']); l.new(n.get('Bump').outputs['Normal'],emb.inputs['Normal']); l.new(emb.outputs['Normal'],p.inputs['Normal'])
cloth,p=material('DM_Lining_Flat_Beige_Linen',(.57,.43,.28),.91)
p.inputs['Sheen Weight'].default_value=.18
n=cloth.node_tree.nodes; l=cloth.node_tree.links
noise=n.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=1400; noise.inputs['Detail'].default_value=1
bump=n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.12; bump.inputs['Distance'].default_value=.00008
l.new(noise.outputs['Fac'],bump.inputs['Height']); l.new(bump.outputs['Normal'],p.inputs['Normal'])
thread,p=material('DM_Stitch_Waxed_Tan',(.31,.18,.075),.7)

def rig(o,bone):
    o.parent=arm; o.matrix_parent_inverse=Matrix.Identity(4)
    o.matrix_basis=Matrix.Identity(4)
    o.vertex_groups.clear(); g=o.vertex_groups.new(name=bone)
    g.add(list(range(len(o.data.vertices))),1,'REPLACE')
    for m in list(o.modifiers): o.modifiers.remove(m)
    m=o.modifiers.new('Rigid panel hinge','ARMATURE'); m.object=arm

def cube_mesh(name,x0,x1,y0,y1,z0,z1):
    verts=[(x,y,z) for x in (x0,x1) for y in (y0,y1) for z in (z0,z1)]
    faces=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update(); return me

panels=[('W_L',-.55925,-.28,'Hinge_0'),('C_L',-.28,0,'Hinge_1'),('C_R',0,.28,'Hinge_2'),('W_R',.28,.55925,'Hinge_3')]
detail=bpy.data.collections.new('DM Screen - lining and stitching'); scene.collection.children.link(detail)
for name,x0,x1,bone in panels:
    o=bpy.data.objects[name]
    o.data=cube_mesh(name+'_LeatherBody',x0,x1,-.005,.005,0,.22)
    rig(o,bone)
    o.data.materials.append(leather); o.data.materials.append(art)
    uv=o.data.uv_layers.new(name='Closed_Cover_Artwork')
    for poly in o.data.polygons:
        poly.material_index=1 if poly.normal.y>.9 else 0
        for li in poly.loop_indices:
            co=o.data.vertices[o.data.loops[li].vertex_index].co
            if name=='W_L': u=(-.56-co.x+.28)/.56
            elif name=='W_R': u=(.56-co.x+.28)/.56
            else: u=(.28-co.x)/.56
            uv.data[li].uv=(u,co.z/.22)
    bevel=o.modifiers.new('Soft leather edges','BEVEL'); bevel.width=.0008; bevel.segments=3
    bevel=o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
    # Flat inset cloth with a narrow leather welt all around.
    inset=.006
    lining=bpy.data.objects.new(name+'_Beige_Lining',cube_mesh(name+'_LiningMesh',x0+inset,x1-inset,-.00545,-.00505,.006,.214))
    detail.objects.link(lining); rig(lining,bone); lining.data.materials.append(cloth)
    bevel=lining.modifiers.new('Soft fabric edge','BEVEL'); bevel.width=.00045; bevel.segments=2
    # Short raised thread segments around the cloth, joined into one skinned mesh.
    verts=[]; faces=[]
    def stitch(a,b):
        d=Vector(b)-Vector(a); cross=Vector((-d.z,0,d.x)).normalized()*.00014
        i=len(verts); a=Vector(a); b=Vector(b)
        verts.extend([a-cross,a+cross,b+cross,b-cross]); faces.append((i,i+1,i+2,i+3))
    for z in [.0035,.2165]:
        x=x0+.005
        while x<x1-.006:
            stitch((x,-.0055,z),(min(x+.0016,x1-.004),-.0055,z)); x+=.0032
    for x in [x0+.0035,x1-.0035]:
        z=.005
        while z<.214:
            stitch((x,-.0055,z),(x,-.0055,z+.0016)); z+=.0032
    me=bpy.data.meshes.new(name+'_StitchMesh'); me.from_pydata(verts,[],faces); me.update()
    st=bpy.data.objects.new(name+'_Saddle_Stitches',me); detail.objects.link(st); rig(st,bone); st.data.materials.append(thread)

# A continuous leather spine hides the join between the two stationary center panels.
spine=bpy.data.objects.new('Center_Leather_Spine',cube_mesh('Center_SpineMesh',-.002,.002,-.005,.0051,.001,.219))
detail.objects.link(spine); rig(spine,'Hinge_1'); spine.data.materials.append(leather)
spine.hide_render=True; spine.hide_set(True)

for frame,angle in [(1,.6),(25,.6),(85,math.pi),(115,math.pi),(175,.6),(200,.6)]:
    for name,sign in [('Hinge_0',1),('Hinge_3',-1)]:
        b=arm.pose.bones[name]; b.rotation_euler=(0,sign*angle,0)
        b.keyframe_insert(data_path='rotation_euler',frame=frame,group=name)
arm.animation_data.action.name='DM_Screen_Open_Close_Loop'
scene.frame_start=1; scene.frame_end=200; scene.render.fps=30
for name,f in [('OPEN',1),('CLOSING',25),('CLOSED',85),('OPENING',115),('OPEN AGAIN',175)]:
    scene.timeline_markers.new(name,frame=f)

# Separate presentation collection keeps cameras and lights out of the asset hierarchy.
studio=bpy.data.collections.new('DM Screen - presentation'); scene.collection.children.link(studio)
sun=bpy.data.objects.get('Sun')
if sun: sun.hide_render=True; sun.hide_set(True)
def aim(o,point): o.rotation_euler=(Vector(point)-o.location).to_track_quat('-Z','Y').to_euler()
def camera(name,loc,target,scale):
    data=bpy.data.cameras.new(name); ob=bpy.data.objects.new(name,data); studio.objects.link(ob)
    ob.location=loc; aim(ob,target); data.type='ORTHO'; data.ortho_scale=scale; data.lens=50; return ob
front=camera('DM_Camera_Closed',(.0,-1.5,.42),(0,-.01,.11),.68)
inside=camera('DM_Camera_Interior',(.7,-1.5,.82),(0,-.06,.11),1.18)
outer=camera('DM_Camera_Exterior',(.6,1.5,.65),(0,-.04,.11),1.18)
for name,loc,power,size in [('Key',(-.5,-.8,1.1),40,1),('Fill',(.6,-.3,.5),15,.8),('Rim',(0,.7,.8),35,.8)]:
    d=bpy.data.lights.new('DM_'+name,'AREA'); d.energy=power; d.shape='DISK'; d.size=size
    ob=bpy.data.objects.new('DM_'+name,d); studio.objects.link(ob); ob.location=loc; aim(ob,(0,0,.1))
scene.world=bpy.data.worlds.new('DM_Studio_World'); scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.08,.09,.11,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.35
scene.render.engine='CYCLES'; scene.cycles.samples=32
scene.cycles.use_denoising=True
scene.render.resolution_x=1400; scene.render.resolution_y=720; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'; scene.render.film_transparent=False
scene.view_settings.view_transform='AgX'
scene.camera=inside; scene.frame_set(1)
bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); bpy.context.view_layer.objects.active=arm
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space=area.spaces.active; space.shading.type='MATERIAL'; space.overlay.show_overlays=False
        space.region_3d.view_distance=1.15; space.region_3d.view_location=(0,-.04,.11)
        space.region_3d.view_rotation=inside.rotation_euler.to_quaternion()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'DmScreen.blend'))
result={'saved':bpy.data.filepath,'animation':arm.animation_data.action.name,'frames':[1,85,175]}
