"""Render the exported meshes with a mix of the three finishes."""
import sys,math
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shape import *
import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 12
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4
scene.render.resolution_x = 1680
scene.render.resolution_y = 920
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'Khronos PBR Neutral'
scene.world = bpy.data.worlds.new('Studio')
scene.world.color = (.26,.29,.35)
bpy.ops.object.camera_add(location=(0,-12,19))
cam = bpy.context.object
cam.rotation_euler = (-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 12
scene.camera = cam
bpy.ops.mesh.primitive_plane_add(size=80,location=(0,0,-.93))
mat = bpy.data.materials.new('Midnight felt')
mat.use_nodes = True
nt = mat.node_tree
bs = nt.nodes.get('Principled BSDF')
bs.inputs['Roughness'].default_value = .92
noise = nt.nodes.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value = 3400
noise.inputs['Detail'].default_value = 2
ramp = nt.nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color = (.006,.008,.017,1)
ramp.color_ramp.elements[1].color = (.055,.077,.104,1)
nt.links.new(noise.outputs['Fac'],ramp.inputs[0])
nt.links.new(ramp.outputs[0],bs.inputs['Base Color'])
bpy.context.object.data.materials.append(mat)
for pos,size,power,color in [((-5,-4,8),5,960,(1,.89,.72)),((-2,8,3.5),4,720,(.69,.86,1)),((6,-3,3),5,330,(1,.93,.86))]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    light = bpy.context.object
    light.data.shape = 'DISK'
    light.data.energy = power
    light.data.size = size
    light.data.color = color
    light.rotation_euler = (-light.location).to_track_quat('-Z','Y').to_euler()
names = ['d4','d6','d8','d12','d10','d100_percentile','d20','d100']
for i,name in enumerate(names):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(folder(name)/(name+'.glb')),merge_vertices=False)
    obj = next(ob for ob in bpy.context.selected_objects if ob.type=='MESH')
    img = next(n for n in obj.active_material.node_tree.nodes if n.type=='TEX_IMAGE')
    skin = ['Emerald','Obsidian','Bone','Emerald','Obsidian','Obsidian','Emerald','Bone'][i]
    if skin!='Emerald':
        img.image = bpy.data.images.load(str(folder(name)/(name+'_'+skin+'.png')))
    obj.rotation_mode = 'XYZ'
    obj.rotation_euler[2] = [.49,-.45,.56,-.17,-.25,.21,.13,-.12][i]
    obj.scale *= [98,112,92,109,103,103,101,67][i]
    obj.location.x = (i%4-1.5)*2.9
    obj.location.y = [1.75,1.62,1.72,1.57,-1.82,-1.82,-1.94,-2.07][i]
    obj.location.z = -.93-min(v.co.z for v in obj.data.vertices)*obj.scale.z
scene.render.image_settings.file_format = 'JPEG'
scene.render.image_settings.quality = 94
scene.render.filepath = str(ROOT/'Dice Preview.jpg')
bpy.ops.render.render(write_still=True)
