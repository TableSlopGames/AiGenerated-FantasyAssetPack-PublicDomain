import bpy, os, math
from mathutils import Vector
OUT=os.path.dirname(os.path.abspath(__file__))
BASE=os.path.join(os.path.dirname(OUT),'Tavern Wall','Tavern Wall.blend')
# Start clean and bring across the exact wall wood and plaster materials.
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
with bpy.data.libraries.load(BASE,link=False) as (source_data,target_data):
    wanted={'Warm oak | tavern timber','Warm lime plaster | clean'}
    target_data.materials=[name for name in source_data.materials if name in wanted]
wood=next(m for m in target_data.materials if m and m.name.startswith('Warm oak'))
plaster=next(m for m in target_data.materials if m and m.name.startswith('Warm lime plaster'))

iron=bpy.data.materials.new('Dark forged iron | door hardware'); iron.use_nodes=True
ibs=iron.node_tree.nodes.get('Principled BSDF'); ibs.inputs['Base Color'].default_value=(.045,.055,.06,1); ibs.inputs['Metallic'].default_value=.72; ibs.inputs['Roughness'].default_value=.42
brass=bpy.data.materials.new('Aged brass | door handle'); brass.use_nodes=True
bbs=brass.node_tree.nodes.get('Principled BSDF'); bbs.inputs['Base Color'].default_value=(.40,.22,.065,1); bbs.inputs['Metallic'].default_value=.68; bbs.inputs['Roughness'].default_value=.38

def box(name,loc,dims,mat,bevel=.008,doorpart=False):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=name; o.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(mat)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.cube_project(cube_size=1.0,correct_aspect=True); bpy.ops.object.mode_set(mode='OBJECT')
    if bevel:
        m=o.modifiers.new('Soft finished edges','BEVEL'); m.width=bevel; m.segments=2
        o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
        if doorpart:
            bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.modifier_apply(modifier=m.name)
            for mod in list(o.modifiers):
                if mod.type=='WEIGHTED_NORMAL': bpy.ops.object.modifier_apply(modifier=mod.name)
    return o

def cylinder(name,loc,radius,depth,mat,vertices=16,doorpart=False):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=radius,depth=depth,location=loc); o=bpy.context.object; o.name=name; o.data.materials.append(mat
    )
    if doorpart: o.select_set(True)
    return o

def sphere(name,loc,radius,mat,doorpart=False):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=radius,location=loc); o=bpy.context.object; o.name=name; o.data.materials.append(mat
    );
    for f in o.data.polygons: f.use_smooth=True
    if doorpart: o.select_set(True)
    return o

# All measurements are in meters. The wall front is -Y, as in Tavern Wall.
opening = 1.0
jamb = .12
frame_half = opening/2 + jamb
return_width = .1524
edge = frame_half + return_width
wall_top = 2.8
frame_top = 2.36
sill = .06
head = frame_top - .12
center_y = -.0425
depth = .265
face = -.115
half_thickness = .035
hinge_radius = .045
hinge_x = -opening/2 + hinge_radius
reach = opening/2 - hinge_x
leaf_height = head - sill
mid = (head + sill)/2

def collision(name, loc, dims):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.data.name = name.split('-')[0] + ' Mesh'
    obj.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.display_type = 'WIRE'
    obj.color = (.1, .8, .25, 1)
    obj.hide_render = True
    return obj

# Keep the timber shoulders square through the depth of each joint.
# Ease only the front and rear borders so the joints cannot leak light.
def frame_piece(label, x, z, width, height):
    obj = box('Door Frame | ' + label, (x, center_y, z), (width, depth, height), wood, .009)
    weights = obj.data.attributes.new('bevel_weight_edge', 'FLOAT', 'EDGE')
    for e in obj.data.edges:
        a, b = (obj.data.vertices[i].co for i in e.vertices)
        weights.data[e.index].value = float(abs(a.y - b.y) < .001)
    obj.modifiers[0].limit_method = 'WEIGHT'

for side, label in [(-1, 'Left'), (1, 'Right')]:
    frame_piece(label + ' jamb', side*(frame_half - jamb/2), head/2, jamb, head)
    x = side*(frame_half + return_width/2)
    box('Doorway | ' + label.lower() + ' plaster return', (x, 0, frame_top/2),
        (return_width, .18, frame_top), plaster, 0)
    # Match the six rails and one full wainscot board at the straight wall's elevations.
    for z, rail, height in [(.08, 'bottom sill', .08), (.20, 'lower rail', .08),
                             (1.02, 'wainscot cap', .10), (1.12, 'mid rail', .10)]:
        box('Doorway | ' + label + ' ' + rail, (x, face, z), (return_width, .12, height), wood, .012)
    box('Doorway | ' + label + ' wainscot', (x, -.115, .62), (.138, .051, .72), wood, .006)
    collision('Door ' + label + ' Wall Collision-colonly',
              (side*(edge + opening/2)/2, center_y, wall_top/2),
              (jamb + return_width, depth, wall_top))

frame_piece('square lintel', 0, (head + frame_top)/2, 2*frame_half, frame_top-head)
frame_piece('low threshold', 0, sill/2, opening, sill)
box('Doorway | plaster above lintel', (0, 0, (frame_top + wall_top)/2),
    (2*edge, .18, wall_top-frame_top), plaster, 0)
for z, rail in [(2.66, 'upper rail'), (2.74, 'top plate')]:
    box('Doorway | ' + rail, (0, face, z), (2*edge, .12, .08), wood, .012)
collision('Door Header Collision-colonly', (0, center_y, (wall_top + head)/2),
          (opening, depth, wall_top-head))

# Extrude the closed cross section. The hinge end stays within its barrel
# and the latch end follows the swing radius. Both touch the jambs at rest.
# Shallow V grooves define the planks without slots through the leaf.
profile = [(hinge_x, -half_thickness)]
for x in (-.25, 0, .25):
    profile.extend([(x-.004, -half_thickness), (x, -.030), (x+.004, -half_thickness)])
for i in range(-3, 4):
    y = half_thickness * i/3
    profile.append((hinge_x + math.sqrt(reach**2 - y**2), y))
for x in (.25, 0, -.25):
    profile.extend([(x+.004, half_thickness), (x, .030), (x-.004, half_thickness)])
for i in range(16):
    angle = i*math.pi/16
    profile.append((hinge_x - hinge_radius*math.sin(angle), half_thickness*math.cos(angle)))
n = len(profile)
verts = [(x, y, z) for z in (-leaf_height/2, leaf_height/2) for x, y in profile]
faces = [tuple(reversed(range(n))), tuple(range(n, 2*n))]
for i in range(n):
    j = (i+1) % n
    faces.append((i, j, j+n, i+n))
mesh = bpy.data.meshes.new('Fitted oak door and hardware')
mesh.from_pydata(verts, [], faces)
mesh.update()
leaf = bpy.data.objects.new('Door Leaf | hinged at left edge', mesh)
bpy.context.collection.objects.link(leaf)
leaf.location = (0, center_y, mid)
mesh.materials.append(wood)
bpy.ops.object.select_all(action='DESELECT')
leaf.select_set(True)
bpy.context.view_layer.objects.active = leaf
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.cube_project(cube_size=1, correct_aspect=True)
bpy.ops.object.mode_set(mode='OBJECT')
leaf_parts = [leaf]
for z, label in [(sill+.12, 'lower'), (mid, 'middle'), (head-.12, 'upper')]:
    leaf_parts.append(box('Door Leaf | ' + label + ' cross rail', (0, center_y+.039, z),
                          (.84, .010, .09), wood, .003, True))
for z, label in [(sill+.36, 'lower'), (head-.42, 'upper')]:
    cylinder('Door Frame | ' + label + ' iron hinge pin', (hinge_x, center_y, z),
             hinge_radius, .13, iron, 32)
    leaf_parts.append(box('Door Leaf | iron ' + label + ' strap', (hinge_x+.17, center_y-.039, z),
                          (.34, .010, .045), iron, .003, True))
    for dx in (.065, .29):
        stud = cylinder('Strap rivet', (hinge_x+dx, center_y-.044, z), .008, .002, iron, 12)
        stud.rotation_euler.x = math.pi/2
        leaf_parts.append(stud)
knob_x = .37
knob_z = mid - .11
for side in (-1, 1):
    rose = cylinder('Door Leaf | latch rose', (knob_x, center_y+side*.041, knob_z), .043, .014, brass, 20)
    rose.rotation_euler.x = math.pi/2
    leaf_parts.append(rose)
    leaf_parts.append(sphere('Door Leaf | round brass knob', (knob_x, center_y+side*.071, knob_z), .031, brass))
box('Door Frame | latch keeper', (opening/2+.010, -.176, knob_z), (.02, .008, .085), iron, .002)

bpy.ops.object.select_all(action='DESELECT')
for obj in leaf_parts:
    obj.select_set(True)
bpy.context.view_layer.objects.active = leaf
bpy.ops.object.join()
bpy.context.scene.cursor.location = (hinge_x, center_y, 0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(hinge_x, center_y, 0))
pivot = bpy.context.object
pivot.name = 'Door Hinge Pivot | rotate to swing'
pivot.empty_display_size = .15
leaf.parent = pivot
leaf.location = (0, 0, 0)
# Inscribe the box in the swept outline. Neither corner can cross a jamb.
length = math.sqrt(reach**2 - half_thickness**2)
leaf_col = collision('Door Leaf Collision-convcolonly', (length/2, 0, mid),
                     (length, 2*half_thickness, leaf_height))
leaf_col.parent = pivot
bpy.context.scene.cursor.location = (0, 0, 0)

# Preview and export.
scene=bpy.context.scene; scene.unit_settings.system='METRIC'; scene.unit_settings.scale_length=1.0
scene.render.engine='BLENDER_EEVEE'; scene.render.resolution_x=1000; scene.render.resolution_y=900; scene.render.resolution_percentage=100
scene.render.filepath = '//Tavern Door Preview.png'
scene.eevee.taa_render_samples = 24
scene.world.color=(.12,.12,.12)
bpy.ops.object.camera_add(location=(2.2,-5.35,2.02)); cam=bpy.context.object; cam.name='Door Preview Camera'; cam.data.lens=52; cam.rotation_euler=(Vector((0,0,1.40))-cam.location).to_track_quat('-Z','Y').to_euler(); scene.camera=cam
for name,loc,power,size in [('Key',(1.4,-2.2,3.4),480,2.5),('Fill',(-2.0,-1.0,2.2),240,2.0),('Rim',(.4,1.3,3.0),320,1.8)]:
    bpy.ops.object.light_add(type='AREA',location=loc); light=bpy.context.object; light.name='Door Preview Light | '+name; light.data.energy=power; light.data.shape='DISK'; light.data.size=size; light.rotation_euler=(Vector((0,0,1.15))-light.location).to_track_quat('-Z','Y').to_euler()
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            view = area.spaces.active
            view.shading.type = 'MATERIAL'
            view.region_3d.view_location = (0, 0, 1.4)
            view.region_3d.view_distance = 4.6
            view.region_3d.view_rotation = cam.rotation_euler.to_quaternion()
            view.overlay.show_overlays = False
bpy.ops.object.select_all(action='DESELECT')
pivot.select_set(True)
bpy.context.view_layer.objects.active = pivot
old=bpy.context.preferences.filepaths.file_preview_type
try:
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'Tavern Door.blend'))
finally: bpy.context.preferences.filepaths.file_preview_type=old
meshes=[o for o in scene.objects if o.type=='MESH']; bpy.ops.object.select_all(action='DESELECT')
for o in meshes: o.select_set(True)
pivot.select_set(True)
bpy.context.view_layer.objects.active=leaf
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'Tavern Door.glb'),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
# Save directly so braces in the workspace path stay literal.
bpy.ops.render.render()
bpy.data.images['Render Result'].save_render(os.path.join(OUT, 'Tavern Door Preview.png'), scene=scene)
