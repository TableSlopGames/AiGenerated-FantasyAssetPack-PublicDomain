import bpy, os, math
from mathutils import Vector
from math import pi,cos,sin,tau
s=bpy.context.scene
assert os.path.basename(bpy.data.filepath)=='Merchant Coin Balance.blend'
assert len(bpy.data.scenes)==1 and s.objects.get('Balance beam')
beam=s.objects['Balance beam']
assert len(beam.children)==2
folder=os.path.dirname(bpy.data.filepath)

import numpy as np
# Retain the chased and worn pattern with cleaner high points on the gold finish.
def bake_gold(src,name,rough=False):
    im=bpy.data.images.new(name,width=1024,height=1024,alpha=False,float_buffer=False)
    im.colorspace_settings.name=src.colorspace_settings.name
    raw=np.empty((1024,1024,4),np.float32)
    src.pixels.foreach_get(raw.ravel())
    if rough:
        raw[:,:,1]=np.clip(.70*raw[:,:,1]+.008,.165,.48)
        raw[:,:,2]=np.clip(.75+.234*raw[:,:,2],.82,.988)
    else:
        light=raw[:,:,0]*255
        # Retain the deep incisions and softly burnish the polished surfaces.
        for k,stops in enumerate([[26,61,132,190,226,247,255],[10,27,66,117,163,194,225],[3,6,15,31,56,92,150]]):
            raw[:,:,k]=np.interp(light,[0,42,77,105,132,175,224],stops)/255.
    im.pixels.foreach_set(raw.ravel())
    im.update()
    im.filepath_raw=os.path.join(folder,name+'.png')
    im.file_format='PNG'
    im.save()
    im.pack()
    im.filepath='//'+name+'.png'
    return im
gold=[]
for i,src in enumerate(beam.data.materials):
    m=src.copy()
    m.name=['Rich polished gold','Gold | carved details'][i]
    m.diffuse_color=(.77,.4,.065,1)
    nodes=m.node_tree.nodes
    p=nodes.get('Principled BSDF')
    p.inputs['Metallic'].default_value=.935
    p.inputs['Roughness'].default_value=.273
    for n in nodes:
        if n.type=='TEX_IMAGE' and n.image:
            name=n.image.name
            if name=='Coin Scale Brass 1K':
                n.image=bake_gold(n.image,'Merchant Gold 1K')
            elif name=='Coin Scale Brass MR 1K':
                n.image=bake_gold(n.image,'Merchant Gold MR 1K',True)
            elif name=='Merchant Chased Brass 1K':
                n.image=bake_gold(n.image,'Merchant Chased Gold 1K')
    gold.append(m)
def plain(name,col,metal,rough):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    m.diffuse_color=(*col,1)
    p.inputs['Base Color'].default_value=(*col,1)
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough
    return m,p
bezel,_=plain('Gold | polished bezel',(.84,.445,.07),.96,.228)
recess,_=plain('Gold | bezel recess',(.25,.082,.009),.91,.38)
ruby,p=plain('Ruby | hexagonal cut',(.52,.004,.016),.24,.145)
p.inputs['IOR'].default_value=1.66
p.inputs['Specular IOR Level'].default_value=.38
p.inputs['Coat Weight'].default_value=.32
p.inputs['Coat Roughness'].default_value=.105
color=ruby.node_tree.nodes.new('ShaderNodeVertexColor')
color.layer_name='Ruby facets'
color.location=(-525,120)
ruby.node_tree.links.new(color.outputs['Color'],p.inputs['Base Color'])

# A recessed, double-faced hex setting spans the clear space between the arm rails.
# Coordinates are local to the beam pivot.
v=[];f=[];mid=[];tints=[]
def point(cx,cz,angle,r,y):
    v.append(((cx+r*cos(angle))*.001,y*.001,(cz+r*sin(angle))*.001))
    return len(v)-1
def add(ids,index,col=None):
    f.append(ids)
    mid.append(index)
    tints.extend(col if col else [(1.,1.,1.,1.)]*len(ids))
def circle(cx,r,y,offset=0,count=6):
    return [point(cx,0,tau*i/count+offset,r,y) for i in range(count)]
def run(row,nxt,m):
    for i in range(6):
        k=(i+1)%6
        add([row[i],row[k],nxt[k],nxt[i]],m)
def jewel(value):
    return (value,.0014+value**2*.009,.007+value*.036,1.)
for side in (-1,1):
    cx=side*56.5
    # Outer bearing, shadow line, narrow raised burnished lip and the internal ledge.
    section=[(8.82,0,0),(8.82,3.33,0),(8.62,3.78,0),(8.3,4.04,0),
        (8.09,4.06,1),(7.96,3.945,1),(7.83,4.12,0),(7.62,4.30,0),
        (7.29,4.31,0),(7.10,4.13,1),(7.10,3.8,1),(7.41,3.44,1)]
    cross=section+[(r,-y,section[i-1][2]) for i,(r,y,m) in list(enumerate(section))[1:][::-1]]
    rows=[circle(cx,r,y) for r,y,m in cross]
    for i,row in enumerate(rows):
        run(row,rows[(i+1)%len(rows)],cross[i][2])
    # Six corner breaks on the crown meet a smaller, broad flat table.
    rims=[circle(cx,7.36,3.68*d) for d in (-1,1)]
    for i in range(6):
        j=(i+1)%6
        add([rims[0][i],rims[0][j],rims[1][j],rims[1][i]],2,[jewel(.125)]*4)
    for d,rim in zip((-1,1),rims):
        table=circle(cx,4.78,6.2*d)
        crown=circle(cx,5.55,5.52*d,pi/6)
        center=point(cx,0,0,0,6.2*d)
        hue=[.36,.57,.235,.46,.29,.685]
        for i in range(6):
            j=(i+1)%6
            k=(i-1)%6
            value=hue[(i+int(side==1))%6]
            A=[.08,.45,.38,.115,.8,.18][i]
            B=[.66,.18,.9,.35,.105,.45][i]
            C=[.23,.77,.1,.83,.42,.188][i]
            add([rim[i],rim[j],crown[i]],2,[jewel(t) for t in (A*.83,A*.6,A)])
            add([rim[i],crown[i],table[i]],2,[jewel(t) for t in (B*.95,B,B*.64)])
            add([rim[i],table[i],crown[k]],2,[jewel(t) for t in (C*.66,C,C*.94)])
            add([crown[i],table[j],table[i]],2,[jewel(t) for t in (C*.9,C,C*.69)])
            add([table[i],table[j],center],2,[jewel(t) for t in (value,.70*value,.39)])
import bmesh
mesh=bpy.data.meshes.new('Inlaid rubies and hexagonal gold bezels')
mesh.from_pydata(v,[],f)
mesh.update()
for m in (bezel,recess,ruby):mesh.materials.append(m)
for poly,material in zip(mesh.polygons,mid):poly.material_index=material
layer=mesh.color_attributes.new(name='Ruby facets',domain='CORNER',type='FLOAT_COLOR')
layer.data.foreach_set('color',np.asarray(tints,dtype=np.float32).ravel())
bm=bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
bm.to_mesh(mesh)
bm.free()
mesh.update()

# The two scenes share the balance meshes and animation actions.
# Only the gold scene overrides the metal at object level and has settings.
originals=[obj for obj in s.objects if obj.type=='MESH']
assert len(originals)==4
brass=s.copy()
brass.name='Brass'
brass.use_fake_user=True
s.use_fake_user=True
s.name='Gold'
for c in list(brass.collection.children):brass.collection.children.unlink(c)
for obj in list(brass.collection.objects):brass.collection.objects.unlink(obj)
copies={}
for obj in list(s.objects):
    if obj.type=='MESH':
        other=obj.copy()
        other.name='Brass | '+obj.name
        copies[obj]=other
        brass.collection.objects.link(other)
    else:
        brass.collection.objects.link(obj)
for obj,copy in copies.items():
    if obj.parent in copies:copy.parent=copies[obj.parent]
    for con in copy.constraints:
        if hasattr(con,'target') and con.target in copies:con.target=copies[con.target]
brass.camera=s.camera
brass.frame_set(1)
for obj in originals:
    for i,sl in enumerate(obj.material_slots):
        sl.link='OBJECT'
        sl.material=gold[i]
stones=bpy.data.objects.new('Hex-cut ruby inlays',mesh)
s.collection.objects.link(stones)
stones.parent=beam
stones.location=(0,0,0)
s.frame_set(1)
bpy.context.view_layer.update()
assert bpy.context.scene==s and len(copies[beam].children)==2
assert all(obj.data==copies[obj].data for obj in originals)
assert all(slot.link=='DATA' for obj in copies.values() for slot in obj.material_slots)

prefs=bpy.context.preferences.filepaths
prior=prefs.file_preview_type,prefs.save_version
try:
    prefs.file_preview_type='NONE'
    prefs.save_version=0
    saved=bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
finally:
    prefs.file_preview_type,prefs.save_version=prior

print([(sc.name,sc.users,sc.use_fake_user,len(sc.objects)) for sc in bpy.data.scenes])
