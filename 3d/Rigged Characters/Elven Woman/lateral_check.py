import bpy
a=bpy.data.objects['Elven Woman Rig']
for direction,side in [(1,'Left'),(-1,'Right')]:
 a.animation_data.action=bpy.data.actions['Sideways '+side]
 for i in range(16):
  bpy.context.scene.frame_set(i)
  if i%8<=5:
   name='DEF-foot.'+('L' if (i<8)==(direction==1) else 'R')
   v=a.pose.bones[name].head
   print(side,i,round(v.x*direction+.65*(i%8),3),round(v.z,3))
