"""Run with Blender in background mode. Only build in a fresh process."""
import sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shape import *
import bpy
from mathutils import Vector

def model(name):
    v,tiles,r,b,pitch = design(name)
    points,polys,uvs = [],[],[]
    borders = {}
    corners = [[] for p in v]
    def vertex(p):
        points.append(tuple(p*r))
        return len(points)-1
    for i,t in enumerate(tiles):
        n = t['normal']
        face = t['face']
        ids = [vertex((1-b)*v[j]+b*n) for j in face]
        polys.append(ids)
        uvs.append(t['uv']/SIZE)
        for a,c,x,y in zip(face,face[1:]+face[:1],ids,ids[1:]+ids[:1]):
            borders[a,c] = (i,x,y)
            corners[a].append(x)
    def trim(face):
        polys.append(face)
        # UV strip in the bottom margin, clear of the numbered islands.
        u = 20+(len(polys)*31)%800
        if len(face)==4:
            uv = [(u,3),(u+120,3),(u+120,7),(u,7)]
        else:
            uv = [(u,3),(u+8,3),(u+4,7)]
        uvs.append(np.array(uv)/SIZE)
    steps = 2 if name=='d100' else 4
    for (a,c),(i,x,y) in borders.items():
        if a>c:
            continue
        j,end_y,end_x = borders[c,a]
        for s in range(1,steps+1):
            if s==steps:
                X,Y = end_x,end_y
            else:
                n = unit((steps-s)*tiles[i]['normal']+s*tiles[j]['normal'])
                X,Y = (vertex((1-b)*v[l]+b*n) for l in (a,c))
                corners[a].append(X)
                corners[c].append(Y)
            trim([y,x,X,Y])
            x,y = X,Y
    for p,ring in zip(v,corners):
        # Keep the fan center inside the normal cone even at asymmetric d100 corners.
        n = unit(np.mean([points[i] for i in ring],axis=0)/r-(1-b)*p)
        center = vertex((1-b)*p+b*n)
        basis = axes(n,np.array(points[ring[0]])-points[center])
        xy = (np.array(points)[ring]-points[center])@basis.T
        ids = np.array(ring)[np.argsort(np.arctan2(xy[:,1],xy[:,0]))].tolist()
        for a,c in zip(ids,ids[1:]+ids[:1]):
            trim([center,a,c])
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points,[],polys)
    mesh.update()
    assert not mesh.validate()
    uv = mesh.uv_layers.new(name='UVMap')
    uv.data.foreach_set('uv',np.concatenate(uvs).astype('f').ravel())
    for poly in list(mesh.polygons)[len(tiles):]:
        poly.use_smooth = True
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    mat = bpy.data.materials.new(name+' Emerald')
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value = .32
    img = tree.nodes.new('ShaderNodeTexImage')
    img.location = (-540,320)
    img.label = 'Numbered finish'
    img.image = bpy.data.images.load(str(folder(name)/(name+'_Emerald.png')))
    img.image.pack()
    tree.links.new(img.outputs['Color'],shader.inputs['Base Color'])
    mesh.materials.append(mat)
    return obj,r

def build(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obj,r = model(name)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.length_unit = 'MILLIMETERS'
    scene.view_settings.view_transform = 'Khronos PBR Neutral'
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':
                continue
            for space in area.spaces:
                if space.type!='VIEW_3D':
                    continue
                space.shading.type = 'MATERIAL'
                space.shading.studio_light = 'studio.exr'
                space.overlay.show_overlays = False
                space.clip_start = .0001
                region = space.region_3d
                region.view_distance = max(obj.dimensions)*2.25
                region.view_location = (0,0,.004 if name=='d4' else 0)
                region.view_rotation = Vector((-.25,1,-.85)).to_track_quat('-Z','Y')
                region.view_perspective = 'ORTHO'
    dest = folder(name)
    prefs = bpy.context.preferences.filepaths
    old = prefs.file_preview_type,prefs.save_version
    try:
        prefs.file_preview_type = 'NONE'
        prefs.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(dest/(name+'.blend')),compress=True)
    finally:
        prefs.file_preview_type,prefs.save_version = old
    bpy.ops.export_scene.gltf(filepath=str(dest/(name+'.glb')),export_format='GLB',
        use_selection=True,export_animations=False,export_cameras=False,export_lights=False,
        export_image_format='AUTO',export_yup=True,export_materials='EXPORT')
    print('Built',name,len(obj.data.polygons),'polygons',list(obj.dimensions))

if __name__=='__main__':
    assert bpy.app.background
    for die in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else NAMES):
        assert die in NAMES
        build(die)
