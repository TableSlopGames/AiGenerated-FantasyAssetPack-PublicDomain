import bpy,os
from mathutils import Vector
s=bpy.context.scene
print('SCENE',s.name,flush=True)
folder=os.path.dirname(bpy.data.filepath)
def render(name):
    bpy.ops.render.render()
    bpy.data.images['Render Result'].save_render(os.path.join(folder,name+'.png'),scene=s)
s.cycles.samples=14
render('Gold Full')
s.frame_set(73)
cam=s.camera
target=s.objects['Balance beam'].matrix_world@Vector((-.0565,0,0))
cam.location=target+Vector((-.055,.157,.045))
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.resolution_x=830
s.render.resolution_y=536
render('Rear')

