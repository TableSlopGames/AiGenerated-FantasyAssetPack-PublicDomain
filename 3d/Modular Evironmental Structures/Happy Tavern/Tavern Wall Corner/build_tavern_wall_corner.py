import bpy, os, math
from mathutils import Vector, Matrix
OUT=os.path.dirname(os.path.abspath(__file__))
BASE=os.path.join(os.path.dirname(OUT),'Tavern Wall','Tavern Wall.blend')
# Start from the clean new Blender project and append the existing wall meshes and materials.
for obj in list(bpy.context.scene.objects): bpy.data.objects.remove(obj,do_unlink=True)
with bpy.data.libraries.load(BASE,link=False) as (source_data,target_data):
    target_data.objects=list(source_data.objects)
for obj in target_data.objects:
    if obj is not None and obj.type=='MESH' and not obj.name.endswith('-colonly'): bpy.context.collection.objects.link(obj)
bpy.context.view_layer.update()
# The straight run is retained; a rotated copy creates the matching perpendicular return.
wall_meshes=[o for o in bpy.context.scene.objects if o.type=='MESH' and not o.name.endswith('-colonly')]
for o in wall_meshes: o.name='Straight run | '+o.name
pivot=Vector((-1.2,0,0)); rot=Matrix.Rotation(-math.pi/2,4,'Z')
transform=Matrix.Translation(pivot) @ rot @ Matrix.Translation(-pivot)
for source in wall_meshes:
    o=source.copy(); o.data=source.data.copy(); o.name='Corner return | '+source.name.replace('Straight run | ','')
    bpy.context.collection.objects.link(o); o.matrix_world=transform @ source.matrix_world
# A single robust oak upright cleans the timber junction and marks the 90 degree turn.
wood=next(m for m in bpy.data.materials if m.name.startswith('Warm oak'))
bpy.ops.mesh.primitive_cube_add(size=1,location=(-1.17,-.03,1.4)); post=bpy.context.object
post.name='Corner joint | reinforced oak upright'; post.dimensions=(.16,.16,2.8); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); post.data.materials.append(wood)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=1.0,correct_aspect=True); bpy.ops.object.mode_set(mode='OBJECT')
b=post.modifiers.new('Softly eased corner edge','BEVEL'); b.width=.018; b.segments=3; post.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
# Two simple Godot collision-only boxes cover the perpendicular solid wall runs.
def add_wall_collision(name,loc,dims):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); c=bpy.context.object; c.name=name; c.data.name=name+' Mesh'; c.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); c.display_type='WIRE'; c.color=(.1,.8,.25,1); c.hide_render=True
add_wall_collision('Tavern Corner Run A Collision-colonly',(0,-.0425,1.4),(2.4,.265,2.8))
add_wall_collision('Tavern Corner Run B Collision-colonly',(-1.2425,-1.2,1.4),(.265,2.4,2.8))
# Replace inherited preview setup with a view of the inside of the corner.
for o in list(bpy.context.scene.objects):
    if o.type in {'CAMERA','LIGHT'}: bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.object.camera_add(location=(-4.8,-4.8,3.4)); cam=bpy.context.object; cam.name='Corner Preview Camera'; cam.data.type='ORTHO'; cam.data.ortho_scale=5.8; cam.rotation_euler=(Vector((-1.2,-1.2,1.4))-cam.location).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=cam
for name,loc,power,size in [('Key',(-1.2,-2.4,4.0),520,3.0),('Fill',(2.0,-1.5,2.8),300,2.5),('Rim',(-.4,1.2,3.5),360,2.0)]:
    bpy.ops.object.light_add(type='AREA',location=loc); l=bpy.context.object; l.name='Corner Preview Light | '+name; l.data.energy=power; l.data.shape='DISK'; l.data.size=size; l.rotation_euler=(Vector((-1.2,-1.2,1.4))-l.location).to_track_quat('-Z','Y').to_euler()
scene=bpy.context.scene; scene.unit_settings.system='METRIC'; scene.unit_settings.scale_length=1.0
scene.render.engine='BLENDER_EEVEE'; scene.render.resolution_x=1100; scene.render.resolution_y=950; scene.render.resolution_percentage=100
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D': area.spaces.active.shading.type='MATERIAL'
old=bpy.context.preferences.filepaths.file_preview_type
try:
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'Tavern Wall Corner.blend'))
finally: bpy.context.preferences.filepaths.file_preview_type=old
scene.render.filepath=os.path.join(OUT,'Tavern Wall Corner Preview.png'); bpy.ops.render.render(write_still=True)
meshes=[o for o in scene.objects if o.type=='MESH']; bpy.ops.object.select_all(action='DESELECT')
for o in meshes: o.select_set(True)
bpy.context.view_layer.objects.active=meshes[0]
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'Tavern Wall Corner.glb'),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
