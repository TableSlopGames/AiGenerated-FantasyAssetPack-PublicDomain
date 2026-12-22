"""Render three synchronized views from Elven_Woman.blend without saving the set."""
from pathlib import Path
from mathutils import Matrix, Vector
import bpy, math

base=Path(__file__).resolve().parent
exec((base/'render_preview.py').read_text().split('scene.frame_set(0)')[0])
style('Midnight_Knot')
bpy.data.objects['Test sword | Blender preview only'].hide_render=True
for obj,suffix in [(bpy.data.objects['Elven Woman Rig'],''),
                   (bpy.data.objects['equipment slot'],'_Slot'),
                   (bpy.data.objects['Luna_Face'].data.shape_keys,'_Eyes')]:
    obj.animation_data.action=bpy.data.actions['Walk'+suffix]
sources=[o for o in scene.objects if o.type=='MESH' and not o.hide_render]
for o in sources:o.hide_render=True
scene.render.resolution_x=1080
scene.render.resolution_y=640
scene.cycles.samples=5
scene.cycles.max_bounces=2
scene.render.use_persistent_data=True
cam.location=(0,-6,1.23)
cam.rotation_euler=(Vector((0,0,.77))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=3.28
# A curved slate backdrop and short floor marks tracking the side view.
def material(name,color):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    shader=mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(*color,1)
    shader.inputs['Roughness'].default_value=.95
    return mat

slate=material('Slate',(.047,.071,.105))
mark=material('Floor marks',(.21,.27,.32))
curve=[(-5,-.0946)]+[(.8+math.sin(i*math.pi/32),.9054-math.cos(i*math.pi/32)) for i in range(17)]+[(1.8,5)]
mesh=bpy.data.meshes.new('Backdrop')
mesh.from_pydata([(x,y,z) for y,z in curve for x in (-6,6)],[],
                 [(i,i+1,i+3,i+2) for i in range(0,2*len(curve)-2,2)])
for p in mesh.polygons:p.use_smooth=True
mesh.materials.append(slate)
scene.collection.objects.link(bpy.data.objects.new('Backdrop',mesh))
ticks=[]
for i in range(7):
    bpy.ops.mesh.primitive_cube_add(size=1)
    tick=bpy.context.object
    tick.dimensions=(.008,.17,.001)
    tick.data.materials.append(mark)
    ticks.append(tick)

for f in range(26):
    scene.frame_set(f)
    for i,tick in enumerate(ticks):
        tick.location=(-1.61+.1755*i+(-.054*f)%.1755,0,-.0946)
    graph=bpy.context.evaluated_depsgraph_get()
    snapshots=[]
    for src in sources:
        evaluated=src.evaluated_get(graph)
        data=bpy.data.meshes.new_from_object(evaluated,depsgraph=graph)
        for x,angle in [(-1.04,90),(.02,0),(1,152)]:
            ob=bpy.data.objects.new('View',data)
            scene.collection.objects.link(ob)
            ob.matrix_world=Matrix.Translation((x,0,0))@Matrix.Rotation(math.radians(angle),4,'Z')@evaluated.matrix_world
            snapshots.append(ob)
    scene.render.filepath=str(base/'walk_frames'/('Walk%04d.png'%f))
    bpy.ops.render.render(write_still=True)
    for ob in snapshots:
        data=ob.data
        bpy.data.objects.remove(ob,do_unlink=True)
        if not data.users:bpy.data.meshes.remove(data)

