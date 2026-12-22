import bpy, math, os, random
from mathutils import Vector

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Fantasy_Barrel')
os.makedirs(OUT, exist_ok=True)

# Start clean.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials, bpy.data.meshes, bpy.data.curves, bpy.data.images):
    for block in list(datablocks):
        if block.users == 0:
            datablocks.remove(block)

def make_wood_image():
    w, h = 512, 512
    img = bpy.data.images.new('Barrel_Wood_Albedo', width=w, height=h, alpha=False)
    rng = random.Random(173)
    stave_tones = [rng.uniform(.67, 1.0) for _ in range(16)]
    stave_knots = [(rng.uniform(.1,.9), rng.uniform(.2,.8)) for _ in range(16)]
    # Strong, irregular vertical grain, with a different base tone and knot per stave.
    pixels = [0.0] * (w*h*4)
    for y in range(h):
        v = y / h
        for x in range(w):
            u = x / w
            stave = min(15, int(u*16))
            local_u = (u*16) % 1.0
            ku, kv = stave_knots[stave]
            warp = .035*math.sin(v*29 + local_u*8) + .018*math.sin(v*71-local_u*11)
            fibers = .5*math.sin(local_u*math.tau*9 + warp*35) + .28*math.sin(local_u*math.tau*21-warp*47) + .16*math.sin(local_u*math.tau*39+warp*65)
            knot_dist = math.sqrt(((local_u-ku)*7.0)**2 + ((v-kv)*2.0)**2)
            knot = max(0,1-knot_dist)*math.sin(knot_dist*25)*.36
            grain = math.sin(local_u*math.tau*88 + warp*115)*.09 + math.sin(local_u*math.tau*151-warp*180)*.045
            stave_edge = min(local_u,1-local_u)
            seam = -0.48*math.exp(-stave_edge*stave_edge*1600)
            shade = stave_tones[stave] + fibers*.16 + grain + knot + seam + .045*math.sin(v*math.tau*4)
            i=(y*w+x)*4
            shade=max(.22,min(1.08,shade))
            pixels[i:i+4] = [min(1,.34*shade), min(1,.145*shade), min(1,.046*shade), 1.0]
    img.pixels[:] = pixels
    img.filepath_raw = os.path.join(OUT, 'Barrel_Wood_Albedo.png')
    img.file_format = 'PNG'
    img.save()
    img.pack()
    return img

def make_wood_normal_image():
    w,h=512,512
    img=bpy.data.images.new('Barrel_Wood_Grain_Normal',width=w,height=h,alpha=False)
    heights=[0.0]*(w*h)
    for y in range(h):
        v=y/h
        for x in range(w):
            u=x/w; local=(u*16)%1.0
            warp=.03*math.sin(v*29+local*8)+.015*math.sin(v*71-local*11)
            n=.5 + .22*math.sin(local*math.tau*28+warp*90)+.13*math.sin(local*math.tau*61-warp*150)+.08*math.sin(local*math.tau*113+warp*240)
            heights[y*w+x]=n
    pixels=[0.0]*(w*h*4)
    for y in range(h):
        for x in range(w):
            dx=(heights[y*w+(x+1)%w]-heights[y*w+(x-1)%w])*2.5
            dy=(heights[((y+1)%h)*w+x]-heights[((y-1)%h)*w+x])*2.5
            nx,ny,nz=-dx,-dy,1.0
            norm=math.sqrt(nx*nx+ny*ny+nz*nz); nx/=norm; ny/=norm; nz/=norm
            i=(y*w+x)*4; pixels[i:i+4]=[nx*.5+.5,ny*.5+.5,nz*.5+.5,1.0]
    img.pixels[:]=pixels
    img.filepath_raw=os.path.join(OUT,'Barrel_Wood_Normal.png'); img.file_format='PNG'; img.save(); img.pack()
    return img

def make_endgrain_images():
    w=h=512
    color=bpy.data.images.new('Barrel_Lid_Endgrain',width=w,height=h,alpha=False)
    heights=[0.0]*(w*h)
    colors=[0.0]*(w*h*4)
    for y in range(h):
        py=(y/(h-1)-.5)*2
        for x in range(w):
            px=(x/(w-1)-.5)*2
            r=math.sqrt(px*px+py*py); a=math.atan2(py,px)
            warp=.007*math.sin(a*3+r*7)+.0035*math.sin(a*7-r*13)
            rings=r+warp
            growth=.5+.5*math.sin(rings*math.tau*14 + .10*math.sin(a*2))
            hair=.5+.5*math.sin(rings*math.tau*48 + .13*math.sin(a*5+r*9))
            knots=math.exp(-((r-.10)/.025)**2)*.06
            shade=max(.3,min(1.05,.78+.18*growth+.05*(hair-.5)-knots))
            heights[y*w+x]=.5+.13*growth+.04*hair
            i=(y*w+x)*4
            colors[i:i+4]=[min(1,.37*shade),min(1,.165*shade),min(1,.052*shade),1.0]
    color.pixels[:]=colors
    color.filepath_raw=os.path.join(OUT,'Barrel_Lid_Endgrain.png'); color.file_format='PNG'; color.save(); color.pack()
    normal=bpy.data.images.new('Barrel_Lid_Endgrain_Normal',width=w,height=h,alpha=False)
    npixels=[0.0]*(w*h*4)
    for y in range(h):
        for x in range(w):
            dx=(heights[y*w+(x+1)%w]-heights[y*w+(x-1)%w])*2.8
            dy=(heights[((y+1)%h)*w+x]-heights[((y-1)%h)*w+x])*2.8
            nx,ny,nz=-dx,-dy,1.0; length=math.sqrt(nx*nx+ny*ny+nz*nz)
            i=(y*w+x)*4; npixels[i:i+4]=[nx/length*.5+.5,ny/length*.5+.5,nz/length*.5+.5,1.0]
    normal.pixels[:]=npixels
    normal.filepath_raw=os.path.join(OUT,'Barrel_Lid_Endgrain_Normal.png'); normal.file_format='PNG'; normal.save(); normal.pack()
    return color,normal

wood_img = make_wood_image()
wood_normal_img = make_wood_normal_image()
lid_img,lid_normal_img=make_endgrain_images()
wood = bpy.data.materials.new('Oak | warm weathered wood')
wood.diffuse_color = (.38,.18,.065,1)
wood.use_nodes = True
bs = wood.node_tree.nodes.get('Principled BSDF')
tex = wood.node_tree.nodes.new('ShaderNodeTexImage'); tex.image = wood_img
wood.node_tree.links.new(tex.outputs['Color'], bs.inputs['Base Color'])
tex.interpolation='Linear'; tex.label='Oak color and grain'
normal_tex=wood.node_tree.nodes.new('ShaderNodeTexImage'); normal_tex.image=wood_normal_img; normal_tex.label='Fine raised wood fibers'
normal_tex.image.colorspace_settings.name='Non-Color'
normal=wood.node_tree.nodes.new('ShaderNodeNormalMap'); normal.inputs['Strength'].default_value=.8
wood.node_tree.links.new(normal_tex.outputs['Color'],normal.inputs['Color']); wood.node_tree.links.new(normal.outputs['Normal'],bs.inputs['Normal'])
bs.inputs['Roughness'].default_value = .9

endgrain=bpy.data.materials.new('Oak end grain | sliding lid')
endgrain.diffuse_color=(.36,.16,.05,1); endgrain.use_nodes=True
lbs=endgrain.node_tree.nodes.get('Principled BSDF'); lbs.inputs['Roughness'].default_value=.9
lid_tex=endgrain.node_tree.nodes.new('ShaderNodeTexImage'); lid_tex.image=lid_img; lid_tex.label='Concentric tree rings and radial checks'
endgrain.node_tree.links.new(lid_tex.outputs['Color'],lbs.inputs['Base Color'])
lid_nt=endgrain.node_tree.nodes.new('ShaderNodeTexImage'); lid_nt.image=lid_normal_img; lid_nt.label='Raised end-grain rings'; lid_nt.image.colorspace_settings.name='Non-Color'
lid_nm=endgrain.node_tree.nodes.new('ShaderNodeNormalMap'); lid_nm.inputs['Strength'].default_value=.8
endgrain.node_tree.links.new(lid_nt.outputs['Color'],lid_nm.inputs['Color']); endgrain.node_tree.links.new(lid_nm.outputs['Normal'],lbs.inputs['Normal'])

iron = bpy.data.materials.new('Forged iron | dark steel')
iron.diffuse_color = (.105,.13,.15,1); iron.use_nodes = True
ibs=iron.node_tree.nodes.get('Principled BSDF'); ibs.inputs['Base Color'].default_value=(.085,.105,.12,1); ibs.inputs['Metallic'].default_value=.78; ibs.inputs['Roughness'].default_value=.36
gold = bpy.data.materials.new('Brass rivets')
gold.diffuse_color=(.48,.28,.07,1); gold.use_nodes=True
gbs=gold.node_tree.nodes.get('Principled BSDF'); gbs.inputs['Base Color'].default_value=(.48,.27,.065,1); gbs.inputs['Metallic'].default_value=.72; gbs.inputs['Roughness'].default_value=.3

# Dark core shows in the narrow gaps between individually modeled oak staves.
n=16
HEIGHT_SCALE=.92
profile=[(z*HEIGHT_SCALE,r) for z,r in [(0.08,.50),(.16,.56),(.42,.625),(.78,.66),(1.10,.66),(1.46,.625),(1.74,.56),(1.82,.50)]]
core=bpy.data.materials.new('Black shadow | interior and seams'); core.diffuse_color=(.004,.003,.002,1); core.use_nodes=True
cbs=core.node_tree.nodes.get('Principled BSDF'); cbs.inputs['Base Color'].default_value=(.002,.0015,.001,1); cbs.inputs['Roughness'].default_value=1.0
verts=[]; faces=[]
for z,r in profile:
    for j in range(n):
        a=2*math.pi*j/n
        verts.append(((r-.025)*math.cos(a),(r-.025)*math.sin(a),z))
for k in range(len(profile)-1):
    for j in range(n):
        a=k*n+j; b=k*n+(j+1)%n
        faces.append((a,b,b+n,a+n))
mesh=bpy.data.meshes.new('Dark core mesh'); mesh.from_pydata(verts,[],faces); mesh.materials.append(core); mesh.update()
body=bpy.data.objects.new('Barrel | dark core between staves',mesh); bpy.context.collection.objects.link(body)
for p in mesh.polygons: p.use_smooth=False

# A near-black floor at the bottom makes the hollow read as a deep void when uncovered.
void_sides=64; void_z=.14*HEIGHT_SCALE; void_radius=.43
void_verts=[(0,0,void_z)]+[(void_radius*math.cos(math.tau*j/void_sides),void_radius*math.sin(math.tau*j/void_sides),void_z) for j in range(void_sides)]
void_faces=[(0,j+1,(j+1)%void_sides+1) for j in range(void_sides)]
void_mesh=bpy.data.meshes.new('Black interior void floor mesh'); void_mesh.from_pydata(void_verts,[],void_faces); void_mesh.materials.append(core); void_mesh.update()
void_obj=bpy.data.objects.new('Interior | black void floor',void_mesh); bpy.context.collection.objects.link(void_obj)

# Separate thick stave boards. Recessed edges create long dark joints and each board
# has a softly crowned face so the grain catches light instead of reading as a flat cylinder.
rows=14; across=5; gap=.038
def radius_at(z):
    for q in range(len(profile)-1):
        z0,r0=profile[q]; z1,r1=profile[q+1]
        if z<=z1:
            t=(z-z0)/(z1-z0)
            return r0+(r1-r0)*t
    return profile[-1][1]
for j in range(n):
    angle0=2*math.pi*j/n+gap/2
    angle1=2*math.pi*(j+1)/n-gap/2
    vs=[]; fs=[]; uvcoords=[]
    zmin,zmax=.085*HEIGHT_SCALE,1.815*HEIGHT_SCALE
    for side in (0,1):
        for row in range(rows+1):
            z=zmin+(zmax-zmin)*row/rows
            base=radius_at(z)
            seed=math.sin((j+1)*19.73)
            for col in range(across+1):
                t=col/across
                a=angle0+(angle1-angle0)*t
                edge=math.exp(-min(t,1-t)*45)
                crown=.012*math.sin(math.pi*t)-.013*edge
                undulation=.0045*math.sin(z*13.5+seed*2.8)*math.sin(math.pi*t)
                r=base+crown+undulation-(.035 if side else 0)
                vs.append((r*math.cos(a),r*math.sin(a),z))
                if side==0: uvcoords.append((j/n+t/n,(z-.08*HEIGHT_SCALE)/(1.74*HEIGHT_SCALE)))
    layer=(rows+1)*(across+1)
    # Front faces face outward; the inward faces use the almost-black void material.
    exterior_faces=set()
    for row in range(rows):
        for col in range(across):
            a=row*(across+1)+col; b=a+1
            exterior_faces.add(len(fs))
            fs.append((a,b,b+across+1,a+across+1))
            ia=layer+a; ib=layer+b
            fs.append((ia,ia+across+1,ib+across+1,ib))
    for col in (0,across):
        for row in range(rows):
            a=row*(across+1)+col; b=a+across+1
            fs.append((a,layer+a,layer+b,b))
    for row in (0,rows):
        for col in range(across):
            a=row*(across+1)+col; b=a+1
            fs.append((a,b,layer+b,layer+a))
    me=bpy.data.meshes.new('Oak stave %02d mesh'%(j+1)); me.from_pydata(vs,[],fs); me.materials.append(wood); me.materials.append(core); me.update()
    stave=bpy.data.objects.new('Oak stave %02d'%(j+1),me); bpy.context.collection.objects.link(stave)
    layer_uv=me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        poly.material_index=0 if poly.index in exterior_faces else 1
        for li in poly.loop_indices:
            vi=me.loops[li].vertex_index
            layer_uv.data[li].uv=uvcoords[vi] if vi<layer else (0,0)
    for poly in me.polygons: poly.use_smooth=True

# Dark, slightly raised iron hoops.
def torus(name, z, major, minor, material):
    bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=8, location=(0,0,z), major_radius=major, minor_radius=minor)
    ob=bpy.context.object; ob.name=name; ob.data.materials.append(material)
    for p in ob.data.polygons: p.use_smooth=True
    return ob

# Broad sheet-metal hoops with a shallow bevel, instead of round cable-like rings.
edge_iron=bpy.data.materials.new('Iron band edge outline')
edge_iron.diffuse_color=(.035,.048,.055,1); edge_iron.use_nodes=True
ebs=edge_iron.node_tree.nodes.get('Principled BSDF'); ebs.inputs['Base Color'].default_value=(.035,.048,.055,1); ebs.inputs['Metallic'].default_value=.68; ebs.inputs['Roughness'].default_value=.42
def flat_hoop(name,z):
    segments=64
    # A narrow sheet follows the changing barrel profile. The outer face stands only
    # 4 mm proud of the stave crown; dark bevel faces give a fine outline without rails.
    section=[(-.033,.008),(-.029,.016),(.029,.016),(.033,.008),(.033,.006),(-.033,.006)]
    vs=[]; fs=[]
    for dz,dr in section:
        for j in range(segments):
            a=math.tau*j/segments
            r=radius_at(z+dz)+dr
            vs.append((r*math.cos(a),r*math.sin(a),z+dz))
    for k in range(len(section)):
        kn=(k+1)%len(section)
        for j in range(segments):
            jn=(j+1)%segments
            fs.append((k*segments+j,k*segments+jn,kn*segments+jn,kn*segments+j))
    me=bpy.data.meshes.new(name+' mesh'); me.from_pydata(vs,[],fs); me.materials.append(iron); me.update()
    me.materials.append(edge_iron)
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
    for poly in me.polygons:
        poly.use_smooth=True
        if poly.index//segments in (0,2): poly.material_index=1
    return ob
band_zs=(1.43*HEIGHT_SCALE,.39*HEIGHT_SCALE)
band_outer_radii=[]
for index,z in enumerate(band_zs):
    flat_hoop(('Upper' if index==0 else 'Lower')+' thin sheet iron band',z)
    band_outer_radii.append(radius_at(z)+.016)

# One rigid lid object: radial end-grain planks over a backing disk, plus a locating lip.
lid_z=1.824*HEIGHT_SCALE
lid_vs=[]; lid_fs=[]; lid_mats=[]; lid_uvs=[]
def lid_face(indices,material_index):
    lid_fs.append(tuple(indices)); lid_mats.append(material_index)
def add_lid_vertex(co):
    lid_vs.append(co); lid_uvs.append((.5+co[0]/.99,.5+co[1]/.99))

# Solid top disk with uninterrupted end grain.
segments=96; lid_radius=.495; center=len(lid_vs); add_lid_vertex((0,0,.006))
rim=[]
for j in range(segments):
    a=math.tau*j/segments; rim.append(len(lid_vs)); add_lid_vertex((lid_radius*math.cos(a),lid_radius*math.sin(a),.006))
for j in range(segments): lid_face((center,rim[j],rim[(j+1)%segments]),0)

# One black perimeter outline, like the drawn log-end reference; no spokes or wedge cuts.
outer_edge=[]; inner_edge=[]
for j in range(segments):
    a=math.tau*j/segments
    outer_edge.append(len(lid_vs)); add_lid_vertex((.495*math.cos(a),.495*math.sin(a),.007))
    inner_edge.append(len(lid_vs)); add_lid_vertex((.483*math.cos(a),.483*math.sin(a),.007))
for j in range(segments):
    k=(j+1)%segments
    lid_face((outer_edge[j],outer_edge[k],inner_edge[k],inner_edge[j]),1)

# A sealed underside prevents the exterior view from showing through the lid.
center=len(lid_vs); add_lid_vertex((0,0,-.03))
bottom_rim=[]
for j in range(segments):
    a=math.tau*j/segments; bottom_rim.append(len(lid_vs)); add_lid_vertex((lid_radius*math.cos(a),lid_radius*math.sin(a),-.03))
for j in range(segments):
    k=(j+1)%segments; lid_face((center,bottom_rim[k],bottom_rim[j]),1)
    lid_face((rim[j],rim[k],bottom_rim[k],bottom_rim[j]),1)
bottom_center=len(lid_vs); add_lid_vertex((0,0,-.03)); bottom_rim=[]
for j in range(segments):
    a=math.tau*j/segments; bottom_rim.append(len(lid_vs)); add_lid_vertex((.495*math.cos(a),.495*math.sin(a),-.03))
for j in range(segments):
    k=(j+1)%segments; lid_face((bottom_center,bottom_rim[k],bottom_rim[j]),1)
    lid_face((rim[j],rim[k],bottom_rim[k],bottom_rim[j]),1)

# A short inset locating lip lets the cover sit in the barrel and travel as one piece.
lip_rings=[]
for r,z in ((.467,-.018),(.445,-.018),(.467,-.078),(.445,-.078)):
    ring=[]
    for j in range(segments):
        a=math.tau*j/segments; ring.append(len(lid_vs)); add_lid_vertex((r*math.cos(a),r*math.sin(a),z))
    lip_rings.append(ring)
for j in range(segments):
    k=(j+1)%segments
    lid_face((lip_rings[2][j],lip_rings[2][k],lip_rings[0][k],lip_rings[0][j]),1)
    lid_face((lip_rings[3][k],lip_rings[3][j],lip_rings[1][j],lip_rings[1][k]),1)
    lid_face((lip_rings[0][k],lip_rings[1][k],lip_rings[1][j],lip_rings[0][j]),1)
    lid_face((lip_rings[3][j],lip_rings[2][j],lip_rings[2][k],lip_rings[3][k]),1)

lid_mesh=bpy.data.meshes.new('Single-piece sliding lid mesh')
lid_mesh.from_pydata(lid_vs,[],lid_fs); lid_mesh.materials.append(endgrain); lid_mesh.materials.append(core); lid_mesh.update()
lid_uv=lid_mesh.uv_layers.new(name='UVMap')
for poly,mi in zip(lid_mesh.polygons,lid_mats):
    poly.material_index=mi
    for li in poly.loop_indices: lid_uv.data[li].uv=lid_uvs[lid_mesh.loops[li].vertex_index][:2]
    poly.use_smooth=(mi==1)
lid=bpy.data.objects.new('SLIDING LID | end-grain oak (move this object)',lid_mesh)
bpy.context.collection.objects.link(lid); lid.location=(0,0,lid_z)

# Brass rivets on each hoop, evenly spaced and slightly proud of the metal.
for z,outer_radius in zip(band_zs,band_outer_radii):
    rad=outer_radius+.002
    for j in range(16):
        a=2*math.pi*j/16
        direction=Vector((math.cos(a),math.sin(a),0))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=.018, location=(rad*math.cos(a),rad*math.sin(a),z))
        ob=bpy.context.object; ob.name='Hoop rivet | flattened head'
        ob.rotation_mode='QUATERNION'; ob.rotation_quaternion=direction.to_track_quat('Z','Y')
        ob.scale=(1,1,.5); ob.data.materials.append(gold)
        for p in ob.data.polygons: p.use_smooth=True

# Set barrel upright, origin at base for convenient Godot placement; apply transforms.
bpy.ops.object.select_all(action='SELECT')
for ob in bpy.context.selected_objects:
    if ob.type=='MESH':
        bpy.context.view_layer.objects.active=ob
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

# Useful scene framing and clean naming.
bpy.context.scene.unit_settings.system='METRIC'
bpy.context.scene.unit_settings.scale_length=1.0
# Show the actual image and normal maps when the file opens in Blender.
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.shading.type='MATERIAL'
# Skip the disk thumbnail cache during this save. Material Preview is independent.
previous_preview = bpy.context.preferences.filepaths.file_preview_type
try:
    bpy.context.preferences.filepaths.file_preview_type = 'NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'Fantasy_Barrel.blend'))
finally:
    bpy.context.preferences.filepaths.file_preview_type = previous_preview

# Export visible meshes, embed the wood image, use glTF metallic-roughness materials.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'Fantasy_Barrel.glb'), export_format='GLB', use_selection=True, export_apply=True, export_yup=True)
print('Created Fantasy_Barrel.blend and Fantasy_Barrel.glb')
