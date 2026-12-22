import os,bpy
base=os.path.dirname(os.path.abspath(__file__))
scene=bpy.context.scene
scene.render.resolution_percentage=100
scene.render.resolution_x=424; scene.render.resolution_y=488
scene.render.fps=60
duration=round(39*60/(24*0.58))
scene.frame_start=1; scene.frame_end=duration*2
scene.view_settings.view_transform='Standard'
editor=scene.sequence_editor_create()
for i in range(2):
    first=os.path.join(base,'jump_frames','Jump0000.png')
    strip=editor.strips.new_image('Standing Jump',first,channel=1,frame_start=1+i*duration)
    for j in range(1,duration):
        strip.elements.append('Jump%04d.png'%round(j*24*0.58/60))
    strip.frame_final_duration=duration
scene.render.image_settings.media_type='VIDEO'
scene.render.image_settings.file_format='FFMPEG'
scene.render.ffmpeg.format='MPEG4'
scene.render.ffmpeg.codec='H264'
scene.render.ffmpeg.constant_rate_factor='HIGH'
scene.render.filepath=os.path.join(base,'Standing_Jump.mp4')
bpy.ops.render.render(animation=True)
