# Render via Blender's video sequencer after motion_preview.py.
import bpy,os
base=os.path.dirname(os.path.abspath(__file__))
s=bpy.context.scene
s.frame_start=1;s.frame_end=144
s.render.fps=24;s.render.resolution_percentage=100
s.render.resolution_x=836;s.render.resolution_y=528
s.view_settings.view_transform='Standard'
e=s.sequence_editor_create()
bg=e.strips.new_effect('Graphite',type='COLOR',channel=1,frame_start=1,length=144)
bg.color=(.085,.092,.112)
for k,(name,count) in enumerate([('Running',18),('Sprinting',12)]):
    for frame in range(1,145,count):
        path=os.path.join(base,'frames',name+'0000.png')
        strip=e.strips.new_image(name,path,channel=2+k,frame_start=frame)
        for i in range(1,count):strip.elements.append(name+str(i).zfill(4)+'.png')
        strip.frame_final_duration=count
        strip.transform.offset_x=420*k-210
        strip.transform.offset_y=-32
        strip.blend_type='ALPHA_OVER'
    text=e.strips.new_effect(name,type='TEXT',channel=4+k,frame_start=1,length=144)
    text.text=name; text.font_size=29
    text.anchor_x='CENTER';text.anchor_y='CENTER'
    text.location=(.25+.50*k,.94)
    text.color=(.98,.90,.74,1)
    text.blend_type='ALPHA_OVER'
s.render.filepath=os.path.join(base,'Comparison.png')
s.frame_set(6)
bpy.ops.render.render(write_still=True)
s.render.image_settings.media_type='VIDEO';s.render.image_settings.file_format='FFMPEG'
s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264'
s.render.ffmpeg.constant_rate_factor='HIGH'
s.render.filepath=os.path.join(base,'Luna_Motion.mp4')
bpy.ops.render.render(animation=True)
