import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Matrix
s=bpy.context.scene
assert s.name=='Gold' and s.frame_current==1
assert all(a.spaces.active.shading.type=='MATERIAL' for sc in bpy.data.screens for a in sc.areas if a.type=='VIEW_3D')
b=s.objects['Balance beam']
g=s.objects['Hex-cut ruby inlays']
assert g.parent==b
def tree(o):
    return BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
hits=tree(b).overlap(tree(g))
print("contacts",len(hits))
assert {g.data.polygons[j].center.x>0 for i,j in hits}=={True,False}
for sc in bpy.data.scenes:
    bpy.context.window.scene=sc
    pr='Brass | ' if sc.name=='Brass' else ''
    beam=sc.objects[pr+'Balance beam']
    for obj in sc.objects:
        if obj.type=='MESH' and obj!=g:
            assert obj.data==s.objects[obj.name.removeprefix(pr)].data
    print(sc.name, [sl.material.name for sl in beam.material_slots])
    for f in (1,25,49,73,97):
        sc.frame_set(f)
        bpy.context.view_layer.update()
        print(f,round(beam.matrix_world.to_euler().y*57.29578,2))
        for pan in beam.children:
            if pan!=g:
                assert pan.matrix_world.to_3x3()==Matrix.Identity(3)
    print('PASS',sc.name)
