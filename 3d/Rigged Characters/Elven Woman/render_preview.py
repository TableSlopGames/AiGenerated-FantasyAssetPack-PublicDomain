import bpy
from mathutils import Vector
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=5
scene.cycles.use_denoising=True
scene.render.resolution_x=600
scene.render.resolution_y=620
scene.render.resolution_percentage=100
scene.world.color=(.065,.082,.105)
cam_data=bpy.data.cameras.new('Preview Camera')
cam=bpy.data.objects.new('Preview Camera',cam_data); scene.collection.objects.link(cam)
cam.data.type='ORTHO'; scene.camera=cam
for name,loc,power,size in [('Key',(-2.2,-3.0,3.7),225,2.5),('Fill',(2.5,-2.0,1.5),95,2),('Rim',(0.5,1.8,2.2),250,1.6)]:
    d=bpy.data.lights.new(name,'AREA'); d.energy=power; d.shape='DISK'; d.size=size
    o=bpy.data.objects.new(name,d); scene.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector((0,0,1.28))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
def shot(name,position,scale,direction):
    target=Vector(position)
    cam.location=target+Vector(direction)
    cam.rotation_euler=(-Vector(direction)).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale
    scene.render.filepath=bpy.path.abspath('//'+name+'.png')
    bpy.ops.render.render(write_still=True)

def style(name=None):
    for obj in bpy.data.collections['Luna | interchangeable hair'].objects:
        obj.hide_render=obj.name!=name
        obj.hide_set(obj.hide_render)

scene.frame_set(0)
sword=bpy.data.objects.get('Test sword | Blender preview only')
if sword:
    style('Honey_Braid')
    scene.render.resolution_x=720
    scene.render.resolution_y=1000
    shot('Equipment',(0,0,.762),1.87,(.52,3,.05))
    sword.hide_render=True
style()
scene.render.resolution_x=900
scene.render.resolution_y=1100
shot('Preview',(0,-.03,.74),1.835,(0,-3,.04))
scene.render.resolution_x=600
scene.render.resolution_y=620
shot('Cloth',(0,0,.97),.56,(0,-3,0))
shot('Back',(0,0,.97),.56,(1.5,3,.1))
shot('Face',(0,-.03,1.437),.274,(0,-3,0))
shot('Angle',(0,-.03,1.437),.274,(2.65,-1.75,.15))
shot('Hands',(.185,-.079,.695),.244,(2,-2,.15))
shot('Feet',(.20,-.155,-.075),.156,(0,-2,2))
scene.frame_set(39)
shot('Blink',(0,-.03,1.44),.272,(0,-3,0))
scene.frame_set(0)
for name in ['Copper_Bob','Midnight_Knot','Honey_Braid']:
    style(name)
    shot(name,(0,-.03,1.435),.371,(1.15,-3,.22))
    shot(name+'_Back',(0,-.03,1.387),.506,(2.2,3,.43))
style()
