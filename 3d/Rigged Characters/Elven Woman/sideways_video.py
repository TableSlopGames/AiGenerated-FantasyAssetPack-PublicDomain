import os,bpy
base=os.path.dirname(os.path.abspath(__file__))
scene=bpy.context.scene
scene.render.resolution_percentage=100
scene.render.resolution_x=300; scene.render.resolution_y=380
scene.render.fps=24
scene.frame_start=1; scene.frame_end=128
scene.view_settings.view_transform='Standard'
editor=scene.sequence_editor_create()
for i,side in enumerate(('Left','Right')):
    start=1+64*i
    names=[side+'%04d.png'%(f%16) for f in range(64)]
    strip=editor.strips.new_image(side,os.path.join(base,'sideways_frames',names[0]),channel=1,frame_start=start)
    for name in names[1:]:strip.elements.append(name)
    strip.frame_final_duration=64
    title=editor.strips.new_effect(name=side,type='TEXT',channel=2,frame_start=start,length=64)
    title.text='Sideways '+side
    title.font_size=17
    title.location=(.5,.95)
    title.use_shadow=True
scene.render.image_settings.media_type='VIDEO'
scene.render.image_settings.file_format='FFMPEG'
scene.render.ffmpeg.format='MPEG4'
scene.render.ffmpeg.codec='H264'
scene.render.ffmpeg.constant_rate_factor='HIGH'
scene.render.filepath=os.path.join(base,'Sideways.mp4')
bpy.ops.render.render(animation=True)

