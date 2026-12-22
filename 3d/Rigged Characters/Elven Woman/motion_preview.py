# Render a loop for each clip without changing the saved asset.
import bpy,os
from mathutils import Vector
root=os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(root,'render_preview.py')).read().split('scene.frame_set(0)')[0])
style('Midnight_Knot')
bpy.data.objects['Test sword | Blender preview only'].hide_render=True
scene.render.resolution_x=416
scene.render.resolution_y=464
scene.render.use_persistent_data=True
scene.cycles.samples=4
scene.cycles.max_bounces=2
scene.cycles.use_denoising=True
scene.render.image_settings.file_format='PNG'
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,-.0946))
floor=bpy.context.object
mat=bpy.data.materials.new('Slate')
mat.diffuse_color=(.073,.099,.127,1)
floor.data.materials.append(mat)
target=Vector((0,-.025,.749))
cam.location=target+Vector((3,-.79,.37))
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=1.951
for name,n in [('Running',18),('Sprinting',12)]:
    for o,label in [(bpy.data.objects['Elven Woman Rig'],name),(bpy.data.objects['equipment slot'],name+'_Slot'),(bpy.data.objects['Luna_Face'].data.shape_keys,name+'_Eyes')]:
        o.animation_data.action=bpy.data.actions[label]
    scene.frame_start=0;scene.frame_end=n-1
    scene.render.filepath=os.path.join(root,'frames',name)
    bpy.ops.render.render(animation=True)
