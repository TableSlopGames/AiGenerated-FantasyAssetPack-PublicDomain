"""Export Mattilda's selections for Elven Woman. Only the derived catalog is written."""
from pathlib import Path
import bpy, bmesh, math, json, struct, sys
from mathutils import Vector as V
from math import pi, sin, cos, tau
ROOT=Path(__file__).resolve().parent
DONOR=ROOT.parent/'Elf Druid - Mattilda Riversong'/'Elf Druid - Mattilda Riversong.blend'
OUT=ROOT/'Wardrobe'
OUT.mkdir(exist_ok=True)
if not bpy.app.background:
    raise RuntimeError('Run in a separate background Blender process.')
bpy.ops.wm.open_mainfile(filepath=str(DONOR))
scene=bpy.context.scene
rig=bpy.data.objects['Elven Woman Rig']
body=bpy.data.objects['Elf Body | skinned']
body.modifiers.remove(body.modifiers['Conceal covered skin'])
for name in ('Druid | Chestnut crown','Druid | Braided tress L','Druid | Braided tress R','Luna_Fingernails','Luna_Toenails','Footstep Marker','equipment slot','HairSocket | attach swappable hair here'):
    bpy.data.objects.remove(bpy.data.objects[name],do_unlink=True)
# Copy the original head boundary from the player mesh, never the current pose.
with bpy.data.libraries.load(str(ROOT/'Elven_Woman.blend'),link=False) as (src,dst):
    dst.objects=['Elf Body | skinned']
original=dst.objects[0]
assert [g.name for g in original.vertex_groups]==[g.name for g in body.vertex_groups][:len(original.vertex_groups)]
assert len(original.data.vertices)==len(body.data.vertices)
def duplicate(ob,name):
    new=ob.copy()
    new.data=ob.data.copy()
    new.name=name
    new.data.name=name+' mesh'
    scene.collection.objects.link(new)
    return new

def keep_faces(ob,keep):
    m=ob.data
    original_normals={tuple(round(x,5) for x in v.co):v.normal.copy() for v in m.vertices}
    bm=bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.delete(bm,geom=[p for p in bm.faces if p.index not in keep],context='FACES')
    bm.to_mesh(m)
    bm.free()
    m.update()
    assert m.polygons
    if ob.name.startswith('Coverage'):
        m.normals_split_custom_set_from_vertices([original_normals[tuple(round(x,5) for x in v.co)] for v in m.vertices])
# Use the same cut positions for every combination. Edges stay inside the
# overlaps between the two garments even when one of them is removed.
def zone(p):
    x,y,z=p
    if z>12.91 and abs(x)<1.15:return 'Head'
    if abs(x)>2.69 and z<11.4:
        t=((abs(x)-3.01)*1.15+(-y-.01)*1.52+(10.55-z)*1.02)/4.6733
        if t>.949:return 'Hands'
        if t>.313:return 'Forearms'
    if z>9.785:return 'Torso'
    if z>9.01:return 'Waist'
    if z>3.49:return 'Legs'
    return 'Feet'
# Make narrow cut rings where the player's original polygons span a cuff.
bm=bmesh.new()
bm.from_mesh(body.data)
for h in (3.49,9.01,9.785):
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.00001,plane_co=(0,0,h),plane_no=(0,0,1))
bm.to_mesh(body.data)
bm.free()
body.data.update()
groups={k:set() for k in ('Head','Hands','Torso','Waist','Forearms','Legs','Feet')}
for p in body.data.polygons:groups[zone(p.center)].add(p.index)
coverage={}
for key,ids in groups.items():
    o=duplicate(body,'Coverage '+key)
    keep_faces(o,ids)
    coverage[key]=o
# Restore the original head when the player equips clothing without changing face.
player_head=duplicate(original,'Coverage Player Head')
player_head.parent=rig
for mod in player_head.modifiers:
    if mod.type=='ARMATURE':mod.object=rig
keep_faces(player_head,{p.index for p in original.data.polygons if zone(p.center)=='Head'})
bpy.data.objects.remove(body,do_unlink=True)
bpy.data.objects.remove(original,do_unlink=True)
# The pendant and V chain share the leaf mantle on the NPC. Extract the
# brass and amber islands and complete the missing chain behind the neck.
chest=bpy.data.objects['Druid | Layered leaf mantle']
metal=chest.data.materials[2]
assert 'brass' in metal.name
jewels={p.index for p in chest.data.polygons if p.material_index in (2,3)}
neck=duplicate(chest,'Mattilda Pendant')
keep_faces(neck,jewels)
keep_faces(chest,set(range(len(chest.data.polygons)))-jewels)
# Finish the chest higher when worn above the high-waisted linen.
short=[]
for part in ['Sage tunic','Stitched leather bodice']:
    o=duplicate(bpy.data.objects['Druid | '+part],'Druid | '+part+' Linen')
    for v in o.data.vertices:
        z=v.co.z
        if z<9.97:
            q=(9.97-z)/1.25
            v.co.z=9.97-.32*q
            v.co.x*=1-.251*q
            v.co.y=-.49+(v.co.y+.49)*(1-.254*q)-.127*q
    short.append(o)
# An alternate fit rests on the linen and bare collarbone.
light=duplicate(neck,'Mattilda Pendant Linen')
def offset(z):
    pts=[(10.8,.243),(11.5,.347),(11.795,.325),(12.04,.227),(12.47,.202),(12.94,.103),(13.26,.019)]
    for (a,b),(c,d) in zip(pts,pts[1:]):
        if z<=c:return b+(d-b)*(z-a)/(c-a)
    return pts[-1][1]
for v in light.data.vertices:v.co.y+=offset(v.co.z)
def chain(name,thin):
    verts=[];faces=[]
    def link(points,r):
        start=len(verts)
        u=V((1,0,0))
        for j,p in enumerate(points):
            t=(points[min(len(points)-1,j+1)]-points[max(0,j-1)]).normalized()
            if abs(t.dot(u))>.98:u=t.orthogonal()
            v=t.cross(u).normalized();u=v.cross(t).normalized()
            for k in range(6):
                verts.append(p+r*(cos(tau*k/6)*u+sin(tau*k/6)*v))
                if j:
                    a=start+(j-1)*6+k;b=start+(j-1)*6+(k+1)%6
                    faces.append((a,b,b+6,a+6))
    # Coordinate pairs match the end rings of the original necklace.
    path=[]
    for i in range(21):
        a=.62+(tau-1.24)*i/20
        inset=(cos(.62)-cos(a))*(.071 if thin else .012)
        path.append(V(((.66-inset)*sin(a),-.131-(.611-inset)*cos(a)+(.019 if thin else 0),13.26+.035*(cos(.62)-cos(a)))))
    link(path,.031)
    link([V((0,y+(offset(z) if thin else 0),z)) for y,z in [(-1.542,12.051),(-1.689,11.925),(-1.858,11.807),(-1.936,11.72)]],.032)
    m=bpy.data.meshes.new(name+' mesh');m.from_pydata(verts,[],faces);m.update();m.materials.append(metal)
    ob=bpy.data.objects.new(name,m);scene.collection.objects.link(ob);ob.parent=rig
    ob.vertex_groups.new(name='DEF-chest-1').add(list(range(len(verts))),1,'REPLACE')
    ob.modifiers.new('Elven Woman Rig','ARMATURE').object=rig
    return ob
normal_chain=chain('Mattilda Chain',False)
light_chain=chain('Mattilda Chain Linen',True)
# Pull the belt and its two bags inward when no skirt is underneath.
bags=['Druid | Crossed belt and buckle','Druid | Acorn satchel','Druid | Herb purse']
slim=[]
for name in bags:
    obj=duplicate(bpy.data.objects[name],name+' Linen')
    for v in obj.data.vertices:
        v.co.x*=.937
        v.co.y=-.36+.949*(v.co.y+.36)
    slim.append(obj)
# Give the chest its own joining clasp when the gemstone is unequipped.
clasp=duplicate(neck,'Mattilda Cord Clasp')
def bead():
    data=bpy.data.meshes.new('Cord fastening mesh')
    bm=bmesh.new()
    bmesh.ops.create_uvsphere(bm,u_segments=10,v_segments=6,radius=1)
    bm.to_mesh(data);bm.free()
    for v in data.vertices:
        x,y,z=v.co;v.co=(.14*x,-1.921+.073*y,11.54+.149*z)
    data.materials.append(metal)
    clasp.data=data
    clasp.vertex_groups.clear()
    clasp.vertex_groups.new(name='DEF-chest-1').add(list(range(len(data.vertices))),1,'REPLACE')
bead()
# Rolled edging fills the transition to the bare calf without a boot cuff.
def make_hems():
    m=bpy.data.meshes.new('Trouser bindings mesh')
    points=[];faces=[];uvs=[]
    for s in (-1,1):
        first=len(points)
        for j,(z,r) in enumerate([(3.191,.6),(3.22,.661),(3.245,.674),(3.39,.667),(3.43,.633),(3.45,.581)]):
            for k in range(20):
                a=tau*k/20+pi
                points.append((s*(1.503-(z-3.19)*.14)+r*sin(a),-.241-1.056*r*cos(a),z))
                if j:
                    i=first+(j-1)*20+k
                    h=first+(j-1)*20+(k+1)%20
                    faces.append((i,h,h+20,i+20))
                    uvs.extend([(k/20,(j-1)/5),((k+1)/20,(j-1)/5),((k+1)/20,j/5),(k/20,j/5)])
    m.from_pydata(points,[],faces);m.update()
    m.materials.append(bpy.data.materials['Druid | Chestnut saddle leather'])
    layer=m.uv_layers.new(name='UVMap')
    for i,uv in enumerate(uvs):layer.data[i].uv=uv
    for p in m.polygons:p.use_smooth=True
    obj=bpy.data.objects.new('Mattilda Trouser Bindings',m)
    scene.collection.objects.link(obj);obj.parent=rig
    for i,side in enumerate(['R','L']):
        obj.vertex_groups.new(name='DEF-shin.01.'+side).add(list(range(i*120,i*120+120)),1,'REPLACE')
    obj.modifiers.new('Elven Woman Rig','ARMATURE').object=rig
    return obj
hems=make_hems()
bpy.context.view_layer.update()
# Preserve the editable fitting scene with only the complete look visible.
hidden=short+slim+[hems,clasp,light,light_chain,player_head]+[coverage[k] for k in ('Torso','Waist','Forearms','Legs','Feet')]
for ob in hidden:
    ob.hide_render=True;ob.hide_set(True)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.shading.type='MATERIAL'
            area.spaces.active.overlay.show_overlays=False
prefs=bpy.context.preferences.filepaths
prior=prefs.file_preview_type
versions=prefs.save_version
try:
    prefs.file_preview_type='NONE';prefs.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Mattilda Wardrobe.blend'))
finally:
    prefs.file_preview_type=prior;prefs.save_version=versions
for ob in hidden:
    ob.hide_render=False;ob.hide_set(False)
bpy.context.view_layer.update()
path=OUT/'Mattilda.glb'
bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_animations=False,export_skins=True,export_morph=True,export_apply=False,export_cameras=False,export_lights=False)
def read(p):
    b=p.read_bytes()
    return json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
g=read(path)
base=read(ROOT/'Elven_Woman.glb')
def bones(spec):
    return [spec['nodes'][i]['name'] for i in spec['skins'][0]['joints']]
assert bones(g)==bones(base) and len(bones(g))==263
assert all('skin' in n for n in g['nodes'] if 'mesh' in n)
assert all('bufferView' in im for im in g['images'])
assert not g.get('animations')
print('Parts',len(g['meshes']),'images',len(g['images']))

