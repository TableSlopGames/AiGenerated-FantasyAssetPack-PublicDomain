"""Run with blender -b --factory-startup --python build.py"""
import bpy, math, random, os, numpy as np
from mathutils import Vector
OUT=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(317)
rng=np.random.default_rng(412)
# Shared UV sheet. Seven pieces of sawn timber and a row of cut ends.
y,x=np.mgrid[:128,:1024]
def noise(w,h,X=x,Y=y):
 a=rng.normal(size=(h+1,w+1))
 u,v=X*w/1024,Y*h/128
 i,j=np.floor(u).astype(int)%w,np.floor(v).astype(int)%h
 s,t=u%1,v%1
 return ((1-s)*a[j,i]+s*a[j,i+1])*(1-t)+((1-s)*a[j+1,i]+s*a[j+1,i+1])*t
exp=np.exp
rows=[]
for k in range(8):
 Y=y+5*noise(5,2)+1.4*noise(16,4)+.45*noise(60,9)
 defects=0
 for i in range(4):
  U=x-rng.uniform(60,960)
  V=y-rng.uniform(5,123)
  r=rng.uniform(3,10)
  D=np.hypot(U*.62,V+.05*U)/r
  Y-=V*.85*exp(-((U/(r*6))**2+(V/(r*2.2))**2))
  defects+=(-77+24*np.sin(D*13)+16*noise(250,80))*exp(-D**4)-33*exp(-((D-1.32)*7)**2)+18*exp(-((D-1.6)*5)**2)
 for i in range(28):
  U=(x-rng.uniform(0,1024))/rng.uniform(12,115)
  V=Y-rng.uniform(0,128)
  defects-=rng.uniform(10,65)*exp(-(U**2+(V/.78)**2))
 if k==7:
  Y=np.hypot(x%128-35,y+12)+1.3*noise(48,7)+.45*noise(160,25)
  defects=-14
 phase=Y*.52+noise(7,6,x,Y)*1.6+noise(39,12,x,Y)*.35
 grain=(.5+.5*np.cos(phase))**7
 tone=defects+7*noise(8,4)+9*noise(13,65,x,Y)+7*noise(65,108,x,Y)+5*noise(210,120)+rng.normal(0,4,x.shape)-23*grain+6*np.sin(phase)
 tone+= [0,12,-9,5,-4,8,-14,0][k]
 tone-=31*exp(-np.minimum(y,127-y)/6)+20*exp(-np.minimum(x,1023-x)/24)
 rows.append(np.clip(([215,172,113]+tone[:,:,None]*[1,1.09,.94]+noise(7,4)[:,:,None]*[1,3,6])/255,0,1))
im=bpy.data.images.new('Sawn pine',1024,1024,alpha=False)
im.pixels.foreach_set(np.dstack((np.vstack(rows),np.ones((1024,1024)))).astype('f').ravel())
im.update()
im.filepath_raw=os.path.join(OUT,'Sawn_Pine.png')
im.file_format='PNG'
im.save()
im=bpy.data.images.load(im.filepath_raw)
im.pack()
wood=bpy.data.materials.new('Honey pine | sawn boards')
wood.use_nodes=True
nodes=wood.node_tree.nodes
tex=nodes.new('ShaderNodeTexImage')
tex.image=im
tex.location=(-440,320)
bs=nodes.get('Principled BSDF')
bs.inputs['Roughness'].default_value=.81
wood.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
metal=bpy.data.materials.new('Forged iron | dark nails')
metal.diffuse_color=(.059,.041,.029,1)
metal.roughness=.55
metal.metallic=.42
metal.use_nodes=True
iron=metal.node_tree.nodes.get('Principled BSDF')
iron.inputs['Base Color'].default_value=(.036,.027,.019,1)
iron.inputs['Metallic'].default_value=.52
iron.inputs['Roughness'].default_value=.65
scene=bpy.context.scene
def make_crate(label,w,d,h,boards,offset):
 col=bpy.data.collections.new(label)
 scene.collection.children.link(col)
 def add(o,part,mat):
  for c in list(o.users_collection):c.objects.unlink(o)
  col.objects.link(o)
  o.name=label+' | '+part
  o.data.name=o.name
  o.data.materials.append(mat)
  return o
 def board(part,loc,dims,rot=(0,0,0),bevel=.005):
  bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
  o=add(bpy.context.object,part,wood)
  o.dimensions=dims
  bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  o.rotation_euler=rot
  mesh=o.data
  axis=max(range(3),key=lambda a:dims[a])
  for p in mesh.polygons:
   n=max(range(3),key=lambda a:abs(p.normal[a]))
   a,b=sorted([i for i in range(3) if i!=n],key=lambda i:-dims[i])
   end=n==axis
   row=7 if end else random.randrange(7)
   length=118 if end else min(1012,max(290,dims[a]*760))
   start=random.randrange(8)*128+5 if end else random.uniform(5,1019-length)
   flip=random.choice([-1,1])
   for j in p.loop_indices:
    v=mesh.vertices[mesh.loops[j].vertex_index].co
    mesh.uv_layers.active.data[j].uv=((start+length*(.5+flip*v[a]/dims[a]))/1024,(row*128+64+120*v[b]/dims[b])/1024)
  mod=o.modifiers.new('Worn edges','BEVEL')
  mod.width=bevel
  mod.segments=1
  mod.harden_normals=True
  return o
 def nail(loc,normal):
  bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=4,radius=1,location=loc)
  o=add(bpy.context.object,'Iron nail',metal)
  o.scale=(t*.092,t*.092,.003)
  o.rotation_euler=Vector(normal).to_track_quat('Z','Y').to_euler()
 small=w<1
 t=.105 if w>1.4 else (.065 if small else .086)
 z=h/2
 for sx in [-1,1]:
  for sy in [-1,1]:
   board('Corner post',(sx*(w-t)/2,sy*(d-t)/2,z),(t,t,h-2*t))
 # Face coordinate system with local X across and local Y up.
 def panel(center,u,v,W,H,part,split=False):
  C,U,V=map(Vector,(center,u,v))
  N=U.cross(V)
  def pos(a,b,c):return C+U*a+V*b+N*c
  def strip(a,b,width,name):
   A,B=pos(*a,-.016),pos(*b,-.016)
   X=(B-A).normalized()
   from mathutils import Matrix
   rot=Matrix((X,N.cross(X),N)).transposed().to_euler()
   stick=board(part+' '+name,(A+B)/2,((B-A).length,width,.032),rot,.0035)
   if name=='cross brace':
    # Cut the inner end parallel to the continuous brace.
    normal=U*(-(H/2-m*.42))+V*((W-t)/4-m*.42 if split else W/2-m*.42)
    slope=-normal.dot(N.cross(X))/normal.dot(X)
    for vertex in stick.data.vertices:
     if vertex.co.x<0:vertex.co.x+=slope*vertex.co.y
   for P in [A+X*width*.52,B-X*width*.52]:nail(P+N*.016,N)
  m=t*.77
  half=W/2
  if split:strip((0,-H/2),(0,H/2),t,'center stile')
  for sign in ([-1,1] if split else [0]):
   mid=sign*(W+t)/4
   a=((W-t)/4 if split else half)-m*.42
   b=H/2-m*.42
   strip((mid-a,-b),(mid+a,b),m,'diagonal')
   if not small:
    gap=m*.52*(a*a+b*b)/(2*a*b)
    L=math.hypot(a,b)
    for s in [-1,1]:strip((mid+s*a,-s*b),(mid+s*a*gap/L,-s*b*gap/L),m,'cross brace')
 for sy in [-1,1]:
  for level in [t/2,h-t/2]:
   board('Face rail',(0,sy*(d-t)/2,level),(w,t,t))
   for side in [-1,1]:
    nail((side*(w-t)/2,sy*d/2,level),(0,sy,0))
    if level>z:nail((side*(w-t)/2,sy*(d-t)/2,h),(0,0,1))
   board('End rail',(sy*(w-t)/2,0,level),(t,d-2*t,t))
   for side in [-1,1]:nail((sy*w/2,side*(d-3*t)/2,level),(sy,0,0))
  for end,span,depth in [(False,w,d),(True,d,w)]:
   n=round((span-2*t)/.147) if not small else boards
   unit=(h-2*t if small else span-2*t)/n
   for i in range(n):
    p=unit*(i+.5-n/2)
    loc=[0 if small else p,sy*(depth/2-.052),z+p if small else z]
    dims=[span-2*t if small else unit-.003,.04,unit-.003 if small else h-2*t]
    if end:loc[:2]=loc[1::-1];dims[:2]=dims[1::-1]
    board(('End' if end else 'Face')+' board %02d'%(i+1),loc,dims,bevel=.0028)
   panel((sy*w/2,0,z) if end else (0,sy*d/2,z),(0,sy,0) if end else (-sy,0,0),(0,0,1),span-2*t,h-2*t,'End' if end else 'Face',not end and w>1.4)
 n=round((w-2*t)/.145)
 bw=(w-2*t)/n
 for i in range(n):
  for top in [False,True]:
   board(('Lid' if top else 'Base')+' plank %02d'%(i+1),(bw*(i+.5-n/2),0,h-.052 if top else .02),(bw-.003,d-2*t,.04),bevel=.003)
 if not small:panel((0,0,h),(1,0,0),(0,1,0),w-2*t,d-2*t,'Lid',w>1.4)
 bpy.ops.object.select_all(action='DESELECT')
 for o in col.objects:o.select_set(True)
 bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,label.replace(' ','_')+'.glb'),export_format='GLB',use_selection=True,export_apply=True)
 for o in col.objects:o.location+=Vector(offset)
make_crate('Crate',1.25,.92,1.05,4,(0,-.55,0))
make_crate('Small Crate',.82,.66,.66,3,(-1.53,-.08,0))
make_crate('Large Crate',1.62,1.18,1.38,5,(.79,1.02,0))
bpy.ops.object.select_all(action='DESELECT')
target=Vector((0,.23,.70))
eye=Vector((4,-8,4.3))
direction=(-eye).to_track_quat('-Z','Y')
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   space=area.spaces.active
   space.shading.type='MATERIAL'
   space.overlay.show_overlays=False
   view=space.region_3d
   view.view_rotation=direction
   view.view_location=target
   view.view_distance=5.7
scene.view_settings.view_transform='Standard'
bpy.context.preferences.filepaths.save_version=0
# Skip the disk thumbnail cache during this save. Material Preview is independent.
previous_preview = bpy.context.preferences.filepaths.file_preview_type
try:
    bpy.context.preferences.filepaths.file_preview_type = 'NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'Crates.blend'))
finally:
    bpy.context.preferences.filepaths.file_preview_type = previous_preview
# Preview studio only
bpy.ops.object.camera_add(location=target+eye,rotation=direction.to_euler())
scene.camera=bpy.context.object
scene.camera.data.type='ORTHO'
scene.camera.data.ortho_scale=4.55
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.001))
floor=bpy.data.materials.new('Studio')
floor.diffuse_color=(.14,.155,.17,1)
bpy.context.object.data.materials.append(floor)
scene.world=bpy.data.worlds.new('Studio')
scene.world.color=(.47,.49,.55)
for point,power in [((-3,-4,6),550),((3,3,5),340)]:
 bpy.ops.object.light_add(type='AREA',location=point,rotation=(target-Vector(point)).to_track_quat('-Z','Y').to_euler())
 bpy.context.object.data.energy=power
 bpy.context.object.data.size=4
scene.render.engine='CYCLES'
scene.cycles.samples=5
scene.cycles.use_denoising=True
scene.render.resolution_x=1200
scene.render.resolution_y=760
scene.render.resolution_percentage=100
scene.render.filepath=os.path.join(OUT,'Preview.png')
bpy.ops.render.render(write_still=True)
