"""Encode six uninterrupted loops in a fresh Blender session."""
from pathlib import Path
import bpy

base=Path(__file__).resolve().parent
scene=bpy.context.scene
scene.render.resolution_percentage=100
scene.render.resolution_x=1080
scene.render.resolution_y=640
scene.render.fps=24
scene.frame_start=1
scene.frame_end=26*6
scene.view_settings.view_transform='Standard'
editor=scene.sequence_editor_create()
names=['Walk%04d.png'%(f%26) for f in range(scene.frame_end)]
strip=editor.strips.new_image('Walk',str(base/'walk_frames'/names[0]),channel=1,frame_start=1)
for name in names[1:]:strip.elements.append(name)
strip.frame_final_duration=len(names)
scene.render.image_settings.media_type='VIDEO'
scene.render.image_settings.file_format='FFMPEG'
scene.render.ffmpeg.format='MPEG4'
scene.render.ffmpeg.codec='H264'
scene.render.ffmpeg.constant_rate_factor='HIGH'
scene.render.filepath=str(base/'Walk.mp4')
bpy.ops.render.render(animation=True)

