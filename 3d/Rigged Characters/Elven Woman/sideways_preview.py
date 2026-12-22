# Render the side steps in place. Run sideways_video.py to encode the frames.
import bpy,os
from mathutils import Vector
root=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(root,'render_preview.py')).read().split('scene.frame_set(0)')[0])
style('Midnight_Knot')
bpy.data.objects['Test sword | Blender preview only'].hide_render=True
scene.render.resolution_x=300
scene.render.resolution_y=380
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


frame_from((0,-4,.38),.73,1.99)
scene.frame_start=0
scene.frame_end=15
for side in ('Left','Right'):
    for ob,suffix in [(bpy.data.objects['Elven Woman Rig'],''),(bpy.data.objects['equipment slot'],'_Slot'),(bpy.data.objects['Luna_Face'].data.shape_keys,'_Eyes')]:
        ob.animation_data.action=bpy.data.actions['Sideways '+side+suffix]
    scene.render.filepath=os.path.join(root,'sideways_frames',side)
    bpy.ops.render.render(animation=True)
