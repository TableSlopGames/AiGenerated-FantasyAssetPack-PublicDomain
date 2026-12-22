# Render the running jump in place. Run running_video.py to encode the frames.
import bpy,os
from mathutils import Vector
root=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(root,'render_preview.py')).read().split('scene.frame_set(0)')[0])
style('Midnight_Knot')
bpy.data.objects['Test sword | Blender preview only'].hide_render=True
scene.render.resolution_x=424
scene.render.resolution_y=488
scene.render.use_persistent_data=True
scene.cycles.samples=2
scene.cycles.max_bounces=2
scene.cycles.use_denoising=True
scene.render.image_settings.file_format='PNG'
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,-.0946))
floor=bpy.context.object
mat=bpy.data.materials.new('Slate')
mat.diffuse_color=(.073,.099,.127,1)
floor.data.materials.append(mat)

def frame_from(direction,height,scale):
    target=Vector((0,-.025,height))
    cam.location=target+Vector(direction)
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale

# Render each original pose once. The encoder handles the playback interval.
exec(open(os.path.join(root,'jump_timing.py')).read())
for suffix in ('','_Eyes','_Slot'):
    scale_keys(bpy.data.actions['Running Jump'+suffix],0.7)
scene.frame_set(0)
for ob,action in [(bpy.data.objects['Elven Woman Rig'],'Running Jump'),(bpy.data.objects['equipment slot'],'Running Jump_Slot'),(bpy.data.objects['Luna_Face'].data.shape_keys,'Running Jump_Eyes')]:
    ob.animation_data.action=bpy.data.actions[action]
frame_from((-3,-1.72,.41),.91,2.30)
scene.frame_start=0;scene.frame_end=21
scene.render.filepath=os.path.join(root,'running_frames','Jump')
bpy.ops.render.render(animation=True)
