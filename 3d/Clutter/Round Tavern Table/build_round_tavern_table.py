import bpy, math, os, random
from mathutils import Vector

OUT=os.path.dirname(os.path.abspath(__file__))
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for collection in (bpy.data.materials,bpy.data.meshes,bpy.data.images,bpy.data.curves):
    for block in list(collection):
        if block.users==0: collection.remove(block)

def wood_texture(name, base, seed):
    size=512; rng=random.Random(seed)
    img=bpy.data.images.new(name+' | painted albedo',width=size,height=size,alpha=False)
    plank_tones=[rng.uniform(.88,1.08) for _ in range(18)]
    pixels=[0.0]*(size*size*4)
    for y in range(size):
        v=y/size
        for x in range(size):
            u=x/size; band=(v*18)%1
            fiber=.55*math.sin(v*math.tau*47+math.sin(u*math.tau*2)*1.7)+.28*math.sin(v*math.tau*91-u*8)+.17*math.sin(v*math.tau*153+u*11)
            grain=.055*math.sin(v*math.tau*12+u*7)+.03*math.sin(v*math.tau*23-u*13)
            knots=.04*math.sin((u*4+v*2)*math.tau)*math.exp(-((band-.48)/.20)**2)
            tone=plank_tones[min(17,int(v*18))]
            shade=max(.34,min(1.2,tone+.09*fiber+grain+knots))
            i=(y*size+x)*4; pixels[i:i+4]=[min(1,base[0]*shade),min(1,base[1]*shade),min(1,base[2]*shade),1]
    img.pixels[:]=pixels; img.filepath_raw=os.path.join(OUT,name+'_Albedo.png'); img.file_format='PNG'; img.save(); img.pack()
    mat=bpy.data.materials.new(name); mat.diffuse_color=(*base,1); mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF'); bs.inputs['Roughness'].default_value=.84
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage'); tex.image=img; tex.label=name+' painted grain'
    mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    return mat

woods={
    'Oak':wood_texture('Oak',(.42,.19,.055),610),
    'Maple':wood_texture('Maple',(.62,.40,.20),611),
    'Cherry':wood_texture('Cherry',(.34,.075,.035),612),
}
iron=bpy.data.materials.new('Dark forged iron pins'); iron.diffuse_color=(.07,.085,.09,1); iron.use_nodes=True
ibs=iron.node_tree.nodes.get('Principled BSDF'); ibs.inputs['Base Color'].default_value=(.055,.07,.075,1); ibs.inputs['Metallic'].default_value=.72; ibs.inputs['Roughness'].default_value=.42

def assign_wood(obj):
    for m in woods.values(): obj.data.materials.append(m)
    for p in obj.data.polygons: p.material_index=0

def beam(name, loc, scale, material='Oak', bevel=.018):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); ob=bpy.context.object; ob.name=name
    ob.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    assign_wood(ob); mod=ob.modifiers.new('Soft worn edges','BEVEL'); mod.width=bevel; mod.segments=2
    ob.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
    return ob

# Round plank top, 1.2 m across and 75 cm high. Boards run parallel across the top.
R=.60; top=.75; thick=.065; strips=12; step=2*R/strips
for row in range(strips):
    y0=-R+row*step+.0025; y1=-R+(row+1)*step-.0025
    # Sample the round outer edge at several points so each board follows the circle.
    ys=[y0+(y1-y0)*i/4 for i in range(5)]
    right=[(math.sqrt(max(0,R*R-y*y)),y) for y in ys]
    left=[(-math.sqrt(max(0,R*R-y*y)),y) for y in reversed(ys)]
    outline=right+left; n=len(outline); verts=[]; uvs=[]
    for z in (top-thick,top):
        for x,y in outline:
            verts.append((x,y,z)); uvs.append(((x/R+1)/2,(y/R+1)/2))
    faces=[]
    faces.append(tuple(range(n,2*n)))
    faces.append(tuple(reversed(range(n))))
    for i in range(n): faces.append((i,(i+1)%n,(i+1)%n+n,i+n))
    me=bpy.data.meshes.new('Tabletop plank %02d mesh'%(row+1)); me.from_pydata(verts,[],faces); me.update()
    uv=me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        for li in poly.loop_indices: uv.data[li].uv=uvs[me.loops[li].vertex_index]
    ob=bpy.data.objects.new('Tabletop | plank %02d'%(row+1),me); bpy.context.collection.objects.link(ob); assign_wood(ob)
    bevel=ob.modifiers.new('Rounded plank edges','BEVEL'); bevel.width=.003; bevel.segments=2
    ob.modifiers.new('Weighted plank normals','WEIGHTED_NORMAL')

# Stout square legs with a gentle taper toward the floor.
leg_xy=[(-.43,-.43),(.43,-.43),(.43,.43),(-.43,.43)]
for i,(x,y) in enumerate(leg_xy,1):
    verts=[(x-.052,y-.052,.02),(x+.052,y-.052,.02),(x+.052,y+.052,.02),(x-.052,y+.052,.02),
           (x-.063,y-.063,.66),(x+.063,y-.063,.66),(x+.063,y+.063,.66),(x-.063,y+.063,.66)]
    faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    me=bpy.data.meshes.new('Table leg %02d mesh'%i); me.from_pydata(verts,[],faces); me.update()
    ob=bpy.data.objects.new('Table | tapered leg %02d'%i,me); bpy.context.collection.objects.link(ob); assign_wood(ob)
    bevel=ob.modifiers.new('Worn leg edges','BEVEL'); bevel.width=.012; bevel.segments=2
    ob.modifiers.new('Weighted leg normals','WEIGHTED_NORMAL')

# Four deep apron rails directly under the round top.
beam('Table apron | front rail',(0,-.405,.645),(.78,.075,.16),bevel=.012)
beam('Table apron | back rail',(0,.405,.645),(.78,.075,.16),bevel=.012)
beam('Table apron | left rail',(-.405,0,.645),(.075,.78,.16),bevel=.012)
beam('Table apron | right rail',(.405,0,.645),(.075,.78,.16),bevel=.012)

# Dark iron nail heads along the tabletop perimeter.
for a in [math.tau*j/24 for j in range(24)]:
    x=.555*math.cos(a); y=.555*math.sin(a)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=.009,location=(x,y,top-.004))
    nail=bpy.context.object; nail.name='Tabletop | iron nail'; nail.scale=(1,1,.5); nail.data.materials.append(iron)

# Product-style preview camera and soft lights.
bpy.ops.object.camera_add(location=(2.0,-2.8,2.0)); cam=bpy.context.object; cam.name='Preview Camera'; cam.data.lens=52
cam.rotation_euler=(Vector((0,0,.38))-cam.location).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=cam
for name,loc,power,size in [('Key Light',(1.4,-1.8,2.5),420,2.4),('Fill Light',(-1.8,-.5,1.5),250,2.0),('Rim Light',(.4,1.6,2.1),390,1.8)]:
    bpy.ops.object.light_add(type='AREA',location=loc); light=bpy.context.object; light.name=name; light.data.energy=power; light.data.shape='DISK'; light.data.size=size
    light.rotation_euler=(Vector((0,0,.38))-light.location).to_track_quat('-Z','Y').to_euler()

bpy.context.scene.unit_settings.system='METRIC'; bpy.context.scene.unit_settings.scale_length=1.0
bpy.context.scene.render.engine='BLENDER_EEVEE'; bpy.context.scene.render.resolution_x=900; bpy.context.scene.render.resolution_y=900; bpy.context.scene.render.resolution_percentage=100
bpy.context.scene.render.filepath=os.path.join(OUT,'Round Tavern Table Preview.png')
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D': area.spaces.active.shading.type='MATERIAL'

# Keep the editable source set to Oak, with all three named material slots available.
asset_meshes=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name not in ('Preview Camera',)]
wood_meshes=[o for o in asset_meshes if not o.name.startswith('Tabletop | iron nail')]
for wood_name,wood_mat in woods.items():
    for ob in wood_meshes:
        ob.data.materials[0]=wood_mat
    if wood_name=='Oak':
        bpy.ops.object.select_all(action='DESELECT')
        for ob in asset_meshes: ob.select_set(True)
        bpy.context.view_layer.objects.active=asset_meshes[0]
        previous_preview=bpy.context.preferences.filepaths.file_preview_type
        try:
            bpy.context.preferences.filepaths.file_preview_type='NONE'
            bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'Round Tavern Table.blend'))
        finally:
            bpy.context.preferences.filepaths.file_preview_type=previous_preview
    bpy.ops.object.select_all(action='DESELECT')
    for ob in asset_meshes: ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'Round Tavern Table '+wood_name+'.glb'),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
    bpy.context.scene.render.filepath=os.path.join(OUT,'Round Tavern Table '+wood_name+' Preview.png')
    bpy.ops.render.render(write_still=True)

# Restore Oak in the open Blender scene and render the preview.
for ob in wood_meshes: ob.data.materials[0]=woods['Oak']
bpy.context.scene.render.filepath=os.path.join(OUT,'Round Tavern Table Preview.png')
bpy.ops.render.render(write_still=True)
