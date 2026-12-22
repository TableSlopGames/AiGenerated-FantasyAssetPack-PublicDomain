import bpy, math, os, random
from mathutils import Matrix, Vector

OUT = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(os.path.dirname(OUT), 'woman.glb')

# Clear the default file and use the supplied rigged woman as the skinning template.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.gltf(filepath=TEMPLATE)
arm = bpy.data.objects['woman']
body = bpy.data.objects['womanBody']
eyes = bpy.data.objects['woman_HighPolyEyes']

# Keep only the skinned body, eyes, and template skeleton. Discard template rig widgets.
for obj in list(bpy.data.objects):
    if obj not in (arm, body, eyes):
        bpy.data.objects.remove(obj, do_unlink=True)
arm.name = 'Elven Woman Rig'
arm.data.name = 'Elven Woman Skeleton | template compatible'
body.name = 'Elf Body | skinned'
body.data.name = 'Elf Body Mesh'
eyes.name = 'Elf Eyes | skinned'

def image_pixels(name, path, rgb_fn, size=1024):
    img=bpy.data.images.new(name,width=size,height=size,alpha=False)
    px=[0.0]*(size*size*4)
    for y in range(size):
        v=y/(size-1)
        for x in range(size):
            u=x/(size-1)
            r,g,b=rgb_fn(u,v,x,y)
            i=(y*size+x)*4
            px[i:i+4]=[r,g,b,1.0]
    img.pixels[:]=px
    img.filepath_raw=os.path.join(OUT,path)
    img.file_format='PNG'; img.save(); img.pack()
    return img

rng=random.Random(811)
def skin_color(u,v,x,y):
    shade=.96+rng.uniform(-.014,.014)+.012*math.sin(u*math.tau*12+math.sin(v*8))
    # Warm, lightly olive complexion with restrained tonal variation.
    return (.63*shade,.405*shade,.285*shade)
skin_img=image_pixels('Elf Skin | subtle natural variation','Elf_Skin_BaseColor.png',skin_color)

# Two repeats around each garment. Wavy channels of shadow beneath the
# stitching suggest gathered fibers without modeling individual threads.
import numpy as np
def woven_linen():
    t=(np.arange(1024,dtype='f')+.5)/1024
    u,v=np.meshgrid(t,t)
    a=math.tau*u
    edge=np.minimum(v,1-v)
    d=edge+.003*np.sin(a*13+v*4)+.003*np.sin(a*29+v*6)
    phase=a*28+1.3*np.sin(7*a)+.51*np.cos(13*a)+v*1.3+.55*np.sin(4*a+17*v)
    fold=np.sin(phase)+.37*np.cos(phase*2+1.1)+.23*np.sin(41*a+v*13)
    grain=np.random.default_rng(38).normal(0,.018,u.shape)
    weave=.016*np.cos(a*172+np.sin(v*22))+.013*np.sin(402*v+np.cos(a*9))
    gather=np.exp(-(edge/.196)**2)
    value=.92+weave+grain+(.142*gather+.019)*fold+.046*np.sin(9*a+v*3+np.sin(5*a+v*7))
    value+=.032*np.sin(14*a-v*4+np.sin(8*v+2*a))
    for level in (.048,.135):
        offset=d-level
        value-=.23*np.exp(-(offset/.009)**2)+.092*np.exp(-(offset/.024)**2)
        value+=.117*np.exp(-((offset+.014)/.009)**2)
        value+=.28*np.exp(-(offset/.004)**2)*np.clip(2*np.cos(a*84)+.85,0,1)
    value-=.12*np.exp(-((d-.17)/.022)**2)
    # Tone-on-tone herringbone stitches along the casing.
    value-=.15*np.exp(-((d-.092-.016*(2/np.pi)*np.arcsin(np.sin(42*a)))/.005)**2)
    rgba=np.ones((1024,1024,4),dtype='f')
    rgba[:,:,:3]=np.clip(value[:,:,None]*[.77,.686,.551],0,1)
    img=bpy.data.images.new('Linen | gathered flax',width=1024,height=1024,alpha=False)
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw=os.path.join(OUT,'Linen_Weave.png')
    img.file_format='PNG'; img.save(); img.pack()
    return img
linen_img=woven_linen()

def textured_material(name,img,roughness):
    mat=bpy.data.materials.new(name); mat.use_nodes=True
    mat.diffuse_color=(.65,.55,.43,1)
    nodes=mat.node_tree.nodes; nodes.clear()
    out=nodes.new('ShaderNodeOutputMaterial')
    bs=nodes.new('ShaderNodeBsdfPrincipled')
    bs.inputs['Roughness'].default_value=roughness
    tex=nodes.new('ShaderNodeTexImage'); tex.image=img; tex.interpolation='Linear'
    mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    mat.node_tree.links.new(bs.outputs['BSDF'],out.inputs['Surface'])
    return mat

skin_mat=textured_material('Skin | warm elven complexion',skin_img,.72)
linen_mat=textured_material('Linen | natural undyed cloth',linen_img,.94)
linen_trim=bpy.data.materials.new('Linen | gathered hem binding'); linen_trim.use_nodes=True
lt=linen_trim.node_tree.nodes.get('Principled BSDF')
lt.inputs['Base Color'].default_value=(.62,.56,.45,1); lt.inputs['Roughness'].default_value=.98
string_mat=bpy.data.materials.new('Linen cord | undyed drawstring'); string_mat.use_nodes=True
st=string_mat.node_tree.nodes.get('Principled BSDF')
st.inputs['Base Color'].default_value=(.382,.304,.204,1); st.inputs['Roughness'].default_value=.94
ear_inner_mat=bpy.data.materials.new('Ear | recessed warm inner skin'); ear_inner_mat.use_nodes=True
ei=ear_inner_mat.node_tree.nodes.get('Principled BSDF')
ei.inputs['Base Color'].default_value=(.310,.124,.082,1); ei.inputs['Roughness'].default_value=.9
ear_ridge_mat=bpy.data.materials.new('Ear | raised inner ridge'); ear_ridge_mat.use_nodes=True
er=ear_ridge_mat.node_tree.nodes.get('Principled BSDF')
er.inputs['Base Color'].default_value=(.402,.194,.124,1); er.inputs['Roughness'].default_value=.84
body.data.materials.clear(); body.data.materials.append(skin_mat)
for poly in body.data.polygons: poly.material_index=0

# Paint a frontal face map in rest space. The border fades into the body skin.
def canvas(n,base):
    global rgb
    rgb=np.full((n,n,3),base,dtype='f')
    t=(np.arange(n,dtype='f')+.5)/n
    return np.meshgrid(t,t)
def paint(col,a):
    rgb[:]+=(np.asarray(col)-rgb)*np.clip(a,0,1)[...,None]
def ramp(a,b,t):
    f=np.clip((t-a)/(b-a),0,1)
    return f*f*(3-2*f)
def spot(cx,cz,w,h):
    return np.exp(-((x-cx)/w)**2-((z-cz)/h)**2)
def finish(name,path,roughness):
    n=len(rgb)
    img=bpy.data.images.new(name,width=n,height=n,alpha=False)
    rgba=np.ones((n,n,4),dtype='f')
    rgba[:,:,:3]=np.clip(rgb,0,1)
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw=os.path.join(OUT,path); img.file_format='PNG'; img.save(); img.pack()
    return textured_material(name,img,roughness)

u,v=canvas(1024,(.605,.389,.274))
x=abs(u-.5)*1.6
z=13.3+v*2.4
paint((.81,.565,.40),.43*spot(0,14.98,.39,.26)+.5*spot(.34,14.325,.19,.095)+.37*spot(0,13.63,.16,.08))
paint((.49,.17,.12),.33*spot(.405,14.22,.15,.115)+.2*spot(.03,14.19,.10,.062))
paint((.32,.12,.09),.29*spot(.43,14.04,.1,.18)+.24*spot(.095,14.36,.05,.19)+.34*spot(0,13.77,.16,.04))
paint((.87,.625,.445),.46*spot(0,14.36,.037,.20)+.58*spot(0,14.206,.046,.021))
paint((.22,.068,.045),.47*spot(.076,14.123,.048,.024))
# A softly shaded socket, tapering brow and swept upper lash line.
paint((.24,.092,.08),.54*spot(.29,14.56,.203,.12)+.28*spot(.423,14.597,.085,.067))
paint((.8,.555,.389),.60*spot(.342,14.68,.153,.038))
t=np.clip((x-.103)/.408,0,1)
brow=14.706+.071*np.sin(t*2.58)+.008*t-.05*ramp(.68,1,t)
width=(.015+.006*np.sin(t*4.5))*(1-ramp(.55,1.03,t))
paint((.068,.027,.016),ramp(.09,.15,x)*ramp(.52,.48,x)*ramp(width+.009,width-.003,abs(z-brow))*(.87+.1*np.sin(375*x-465*z)))
t=(x-.133)/.286
arch=np.maximum(0,4*t*(1-t))
up=14.501+.059*t+.076*arch**.8
low=14.501+.059*t-.045*arch
paint((.175,.068,.046),.55*np.exp(-((z-up-.036)/.009)**2)*arch)
paint((.065,.024,.019),.57*np.exp(-((z-low)/.009)**2)*ramp(.15,.33,x)*ramp(.44,.39,x))
wing=np.where(x>.39,14.58+.37*(x-.39),up)
paint((.029,.013,.012),ramp(.12,.215,x)*ramp(.493,.446,x)*ramp(.008+.016*t,.001,abs(z-wing))*ramp(14.49,14.52,z))
# Rose lip glaze and a darker line at the mouth opening.
t=np.clip(x/.233,0,1)
line=13.901+.011*np.exp(-((x-.093)/.046)**2)-.004*t**3
top=line+(.065+.023*np.exp(-((x-.057)/.04)**2))*(1-t**1.7)
bottom=line-.098*(1-t*t)
mask=ramp(.24,.20,x)*ramp(bottom-.012,bottom+.014,z)*ramp(top+.012,top-.012,z)
paint((.418,.134,.109),mask)
paint((.581,.222,.182),mask*ramp(line,line-.043,z))
paint((.91,.511,.346),.48*spot(.045,13.844,.091,.012))
paint((.142,.035,.023),.9*np.exp(-((z-line)/.012)**2)*ramp(.248,.18,x))
paint((.605,.389,.274),ramp(.48,.596,x))
rgb[:]+=np.random.default_rng(93).normal(0,.005,(*x.shape,1))
face_mat=finish('Face | rose and umber','Elf_Face.png',.69)

u,v=canvas(256,(.81,.769,.648))
x=(u-.5)*.4; z=(v-.5)*.4
r=np.hypot(x,z)/.060
angle=np.arctan2(z,x)
paint((.37,.19,.14),.69*ramp(.073,.16,abs(x)))
paint((.009,.029,.023),ramp(1.04,.955,r))
paint((.084,.464,.272),ramp(.94,.73,r)*(.76-.3*np.sin(angle)+.08*np.sin(angle*43)+.07*np.cos(angle*71)))
paint((.72,.51,.14),.79*np.exp(-((r-.46)/.13)**2))
paint((.004,.011,.01),ramp(.455,.365,r))
paint((.034,.023,.031),.66*ramp(.005,.056,z))
paint((1,1,.955),ramp(.013,.007,np.hypot(x+.021,z-.018))+.7*spot(.027,-.022,.006,.006))
eye_mat=finish('Eyes | jade and amber','Elf_Eyes.png',.36)
eyes.data.materials.clear(); eyes.data.materials.append(eye_mat)
uv=eyes.data.uv_layers.active or eyes.data.uv_layers.new()
for loop in eyes.data.loops:
    x,y,z=eyes.data.vertices[loop.vertex_index].co
    uv.data[loop.index].uv=(.5+(x-math.copysign(.276,x))/.4,.5+(z-14.544)/.4)

def smoothstep(a,b,x):
    t=max(0.0,min(1.0,(x-a)/(b-a)))
    return t*t*(3.0-2.0*t)
# Only tuck the pinnae. Keep the natural width through the temples and cheeks.
for vert in body.data.vertices:
    x,y,z=vert.co
    amount=smoothstep(13.855,13.978,z)*smoothstep(14.715,14.60,z)*smoothstep(-.57,-.40,y)*smoothstep(.21,.08,y)
    if abs(x)>.609:
        vert.co.x=x-math.copysign((abs(x)-.609)*amount,x)
    if 13.35<z<14.36 and y<-.24:
        vert.co.x*=1-.092*math.exp(-((z-13.74)/.36)**2)*smoothstep(.14,.405,abs(x))
    if z>13.4 and y<-.6:
        # Open the lid contour slightly, lifting the outer corner.
        fade=smoothstep(.08,.19,abs(x))*smoothstep(.52,.391,abs(x))*smoothstep(.18,.067,abs(z-14.54))
        vert.co.z+=fade*((z-14.54)*.32+.13*(abs(x)-.275))
        vert.co.z+=smoothstep(.04,.234,abs(x))*smoothstep(.41,.26,abs(x))*smoothstep(.195,.055,abs(z-13.89))*.033
body.data.update()

# Reduce the template's exceptionally dense body mesh to a compact, early-2000s game character while
# retaining its UVs and vertex groups for the existing skeleton.
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True); bpy.context.view_layer.objects.active=body
decimate=body.modifiers.new('Early 2000s game mesh','DECIMATE'); decimate.ratio=.255
while body.modifiers.find(decimate.name)>0:
    bpy.ops.object.modifier_move_up(modifier=decimate.name)
bpy.ops.object.modifier_apply(modifier=decimate.name)

body.data.materials.append(face_mat)
for poly in body.data.polygons:
    poly.use_smooth=True
    if poly.center.y<-.716 and poly.center.z>13.405:
        poly.material_index=1
        for li in poly.loop_indices:
            x,y,z=body.data.vertices[body.data.loops[li].vertex_index].co
            body.data.uv_layers.active.data[li].uv=(.5+x/1.6,(z-13.3)/2.4)
print('Body count',len(body.data.vertices),sum(p.material_index for p in body.data.polygons))

# Transfer the template skin's vertex-group weights and UVs to separate clothing shells.
source=body.data
source_uv=source.uv_layers.active.data if source.uv_layers.active else None
source_weights=[]
for vert in source.vertices:
    source_weights.append([(a.group,a.weight) for a in vert.groups if a.weight>.001])

def make_clothing_patch(name,zmin,zmax,x_limit=None,x_profile=None):
    print('Building clothing shell:',name,flush=True)
    clipped_faces=[]; source_weights_dict=[dict(w) for w in source_weights]
    max_x=max((p[1] for p in x_profile),default=x_limit or 0) if x_profile else (x_limit or 0)
    def x_at(z):
        if not x_profile: return x_limit
        for (z0,x0),(z1,x1) in zip(x_profile,x_profile[1:]):
            if z<=z1:
                t=max(0.0,min(1.0,(z-z0)/(z1-z0)))
                return x0+(x1-x0)*t
        return x_profile[-1][1]
    def blend(a,b,t):
        co=a['co'].lerp(b['co'],t)
        uv=(a['uv'][0]+(b['uv'][0]-a['uv'][0])*t,a['uv'][1]+(b['uv'][1]-a['uv'][1])*t)
        keys=set(a['weights'])|set(b['weights'])
        weights={k:a['weights'].get(k,0)*(1-t)+b['weights'].get(k,0)*t for k in keys}
        return {'co':co,'uv':uv,'weights':weights}
    def top_at(x):
        return zmax-.235*smoothstep(1.06,1.35,abs(x)) if zmin>10 else zmax
    def clip(poly,margin):
        if not poly: return []
        out=[]
        for i,a in enumerate(poly):
            b=poly[(i+1)%len(poly)]; fa=margin(a); fb=margin(b)
            ain=fa>=0; bin=fb>=0
            if ain and bin: out.append(b)
            elif ain and not bin:
                lo,hi=0.0,1.0
                for _ in range(18):
                    t=(lo+hi)*.5
                    if margin(blend(a,b,t))>=0: lo=t
                    else: hi=t
                out.append(blend(a,b,(lo+hi)*.5))
            elif not ain and bin:
                lo,hi=0.0,1.0
                for _ in range(18):
                    t=(lo+hi)*.5
                    if margin(blend(a,b,t))>=0: hi=t
                    else: lo=t
                out.append(blend(a,b,(lo+hi)*.5)); out.append(b)
        return out
    for poly in source.polygons:
        coords=[source.vertices[i].co for i in poly.vertices]
        if max(v.z for v in coords)<zmin or min(v.z for v in coords)>zmax: continue
        if max_x and (max(v.x for v in coords)<-max_x or min(v.x for v in coords)>max_x): continue
        states=[]
        for loop_index,vertex_id in zip(poly.loop_indices,poly.vertices):
            uv=tuple(source_uv[loop_index].uv) if source_uv else (0.0,0.0)
            states.append({'co':source.vertices[vertex_id].co.copy(),'uv':uv,'weights':source_weights_dict[vertex_id]})
        clipped=clip(states,lambda s:s['co'].z-zmin)
        clipped=clip(clipped,lambda s:top_at(s['co'].x)-s['co'].z)
        if x_profile:
            clipped=clip(clipped,lambda s:x_at(s['co'].z)-abs(s['co'].x))
        elif x_limit is not None:
            clipped=clip(clipped,lambda s:x_limit-s['co'].x)
            clipped=clip(clipped,lambda s:x_limit+s['co'].x)
        if len(clipped)>=3: clipped_faces.append(clipped)
    print('  clipped faces:',len(clipped_faces),flush=True)
    if not clipped_faces:
        print('No clothing faces selected for',name); return None
    cut=set(); out_positions=[]; out_weights=[]; out_faces=[]; out_uvs=[]; out_materials=[]; vertex_index={}
    def edge_distance(co):
        d=min(co.z-zmin,top_at(co.x)-co.z)
        if x_profile: d=min(d,x_at(co.z)-abs(co.x))
        elif x_limit is not None: d=min(d,x_limit-abs(co.x))
        return max(0.0,d)
    def get_vertex_index(state):
        raw=state['co'].copy()
        if abs(raw.x)<.025:
            raw.x=0
            raw.z=round(raw.z,3)
            raw.y=round(raw.y,3)
        if zmin<10 and raw.y>0 and abs(raw.x)<.55:
            raw.y=max(raw.y, .713-.095*abs(raw.x)-.70*max(0,raw.z-8.64))
        theta=math.atan2(raw.y+.15,raw.x)
        edge=math.exp(-edge_distance(raw)*8.0)
        wave=math.sin(theta*16.0+raw.z*2.8)
        radial=Vector((raw.x,raw.y+.15,0.0))
        if radial.length<1e-6: radial=Vector((0,-1,0))
        radial.normalize()
        broad=math.sin(theta*3.2+raw.z*2.1+math.sin(raw.z*3.0))
        co=raw+radial*(.086+.021*wave*edge+.023*broad); co.z+=.010*wave*edge
        key=tuple(round(float(v),2) for v in co)
        if co.x==0:
            for existing,idx in vertex_index.items():
                if existing[0]==0 and (co-Vector(out_positions[idx])).length<.014:
                    key=existing
                    break
        if key not in vertex_index:
            vertex_index[key]=len(out_positions)
            out_positions.append(tuple(co)); out_weights.append(state['weights'])
        if abs(raw.z-zmin)<.0001: cut.add(vertex_index[key])
        return vertex_index[key]
    for poly in clipped_faces:
        for i in range(1,len(poly)-1):
            tri=[poly[0],poly[i],poly[i+1]]; xyz=[v['co'] for v in tri]
            if (xyz[1]-xyz[0]).cross(xyz[2]-xyz[0]).length<1e-7: continue
            face=[get_vertex_index(v) for v in tri]
            if len(set(face))<3: continue
            out_faces.append(face)
            angles=[math.atan2(p.x,-p.y-.42)/math.pi for p in xyz]
            if max(angles)-min(angles)>1: angles=[a+2 if a<0 else a for a in angles]
            out_uvs.append([(a,(p.z-zmin)/(top_at(p.x)-zmin) if zmin>10 else 1-(zmax-p.z)/3.15) for a,p in zip(angles,xyz)])
            center=sum((v['co'] for v in tri),Vector())/3.0
            out_materials.append(0)
    # Coincident faces on opposite sides of a welded seam cancel out.
    from collections import Counter
    counts=Counter(tuple(sorted(f)) for f in out_faces)
    keep=[i for i,f in enumerate(out_faces) if counts[tuple(sorted(f))]==1]
    out_faces=[out_faces[i] for i in keep]
    out_uvs=[out_uvs[i] for i in keep]
    out_materials=[0]*len(keep)
    if zmin<10:
        for i in cut:
            x,y,z=out_positions[i]
            out_positions[i]=(x, .804-.071*x*x if y>-.35 else -1.14-.16*x*x,7.96)
        # Join the front and back panels with a continuous, shaped gusset.
        # All hem vertices at the cut are shared, including the UV seam.
        from mathutils.bvhtree import BVHTree
        from mathutils.interpolate import poly_3d_calc
        tree=BVHTree.FromPolygons([v.co for v in source.vertices],[p.vertices[:] for p in source.polygons])
        def weights_at(co):
            hit,_,idx,_=tree.find_nearest(co)
            ids=source.polygons[idx].vertices[:]
            factors=poly_3d_calc([source.vertices[i].co for i in ids],hit)
            weights={}
            for vi,f in zip(ids,factors):
                for gi,w in source_weights[vi]:
                    weights[gi]=weights.get(gi,0)+w*f
            return weights
        for back in [False,True]:
            prev=sorted([i for i in cut if (out_positions[i][1]>-.35)==back],key=lambda i:out_positions[i][0])
            assert len(prev)>2
            rows=[(7.82,.589,-1.12,.68),(7.69,.443,-1.06,.545),(7.55,.326,-.994,.35),
                  (7.455,.241,-.877,.126),(7.402,.185,-.71,-.066),(7.389,.153,-.555,-.205),(7.384,.141,-.38,-.38)]
            for j,(z,w,front_y,back_y) in enumerate(rows):
                if j==len(rows)-1 and back:
                    row=shared
                else:
                    row=[]
                    for k in range(11):
                        u=k/5-1
                        y=(back_y if back else front_y)+(.033 if back else -.063)*u*u*max(0,1-j/5)
                        pt=Vector((u*w,y,z+.022*u*u))
                        row.append(len(out_positions)); out_positions.append(tuple(pt)); out_weights.append(weights_at(pt))
                    if j==len(rows)-1: shared=row
                # Stitch rings of different vertex counts in order.
                a=b=0
                def progress(ids,i):
                    x0=out_positions[ids[0]][0]; x1=out_positions[ids[-1]][0]
                    return (out_positions[ids[i]][0]-x0)/(x1-x0)
                while a+1<len(prev) or b+1<len(row):
                    if b+1==len(row) or (a+1<len(prev) and progress(prev,a+1)<progress(row,b+1)):
                        f=[prev[a],row[b],prev[a+1]]; a+=1
                    else:
                        f=[prev[a],row[b],row[b+1]]; b+=1
                    if back: f.reverse()
                    out_faces.append(f); out_materials.append(0)
                    out_uvs.append([(.5+out_positions[i][0]*.24,.24+(out_positions[i][2]-7.38)*.25) for i in f])
                prev=row
    me=bpy.data.meshes.new(name+' mesh'); me.from_pydata(out_positions,[],out_faces)
    me.materials.append(linen_mat); me.materials.append(linen_trim); me.update()
    cloth=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(cloth)
    cloth.parent=arm; cloth.matrix_parent_inverse=Matrix.Identity(4)
    cloth.location=(0,0,0); cloth.rotation_euler=(0,0,0); cloth.scale=(1,1,1)
    uv=me.uv_layers.new(name='UVMap')
    for poly,coords,mi in zip(me.polygons,out_uvs,out_materials):
        poly.material_index=mi; poly.use_smooth=True
        for li,coord in zip(poly.loop_indices,coords): uv.data[li].uv=coord
    present=set()
    for weights in out_weights:
        for gi,weight in weights.items():
            if weight>.001: present.add(gi)
    group_map={gi:cloth.vertex_groups.new(name=body.vertex_groups[gi].name) for gi in sorted(present)}
    batches={}
    for new,weights in enumerate(out_weights):
        for gi,weight in weights.items():
            if gi in group_map and weight>.001: batches.setdefault((gi,round(weight,4)),[]).append(new)
    for (gi,weight),indices in batches.items(): group_map[gi].add(indices,weight,'REPLACE')
    print('  mesh vertices:',len(out_positions),'weighted groups:',len(group_map),flush=True)
    mod=cloth.modifiers.new('Template armature skinning','ARMATURE'); mod.object=arm
    solid=cloth.modifiers.new('Linen cloth thickness','SOLIDIFY')
    solid.thickness=.034; solid.offset=1.0; solid.use_rim=True
    if hasattr(solid,'material_offset_rim'): solid.material_offset_rim=1
    elif hasattr(solid,'rim_material_offset'): solid.rim_material_offset=1

    # Trace the actual clipped garment boundaries so cords follow the skinned shape.
    edge_uses={}
    for face in out_faces:
        for a,b in zip(face,face[1:]+face[:1]):
            key=(min(a,b),max(a,b)); edge_uses[key]=edge_uses.get(key,0)+1
    boundary={edge for edge,count in edge_uses.items() if count==1}
    adjacency={}
    for a,b in boundary:
        adjacency.setdefault(a,[]).append(b); adjacency.setdefault(b,[]).append(a)
    loops=[]
    while boundary:
        first=next(iter(boundary)); start,current=first
        boundary.remove(first); chain=[start,current]
        while current!=start:
            options=[n for n in adjacency.get(current,[]) if (min(current,n),max(current,n)) in boundary]
            if not options: break
            nxt=options[0]; boundary.remove((min(current,nxt),max(current,nxt)))
            if nxt==start: break
            chain.append(nxt); current=nxt
        if len(chain)>=4: loops.append(chain)
    print('Hem sizes', [len(chain) for chain in loops])
    if loops:
        cord_data=bpy.data.curves.new(name+' | drawstring paths','CURVE')
        cord_data.dimensions='3D'; cord_data.resolution_u=1
        cord_data.bevel_depth=.021; cord_data.bevel_resolution=0
        for chain in loops:
            spline=cord_data.splines.new('POLY'); spline.points.add(len(chain)-1)
            for point,vi in zip(spline.points,chain):
                co=Vector(out_positions[vi]); radial=Vector((co.x,co.y+.15,0.0))
                if co.z<8.1:
                    co+=me.vertices[vi].normal*.032
                    co.x-=math.copysign(.022,co.x)
                elif radial.length>1e-6: co+=radial.normalized()*.033
                point.co=(*co,1)
            spline.use_cyclic_u=True
        # A small tied bow makes the cord closure legible instead of reading as elastic piping.
        is_bandeau='bandeau' in name
        z_tie=11.90 if is_bandeau else 9.42
        front_candidates=[co for co in out_positions if abs(co[0])<.30 and abs(co[2]-z_tie)<.08]
        if front_candidates:
            bow_y=min(co[1] for co in front_candidates)-.066
            bow_height=.056 if is_bandeau else .068
            bow_paths=[]
            for side in (-1,1):
                loop=[]
                for j in range(17):
                    a=math.tau*j/16
                    f=(1-math.cos(a))*.5
                    loop.append((side*.237*f,bow_y-.026*math.sin(a),z_tie+bow_height*math.sin(a)*(.53+f)-.024*f))
                bow_paths.append(loop)
                bow_paths.append([(0,bow_y-.025,z_tie),(.044*side,bow_y-.052,z_tie-.08),(.063*side,bow_y-.068,z_tie-.168),(.103*side,bow_y-.065,z_tie-.236+.03*side)])
            for coords in bow_paths:
                spline=cord_data.splines.new('POLY'); spline.points.add(len(coords)-1)
                for point,co in zip(spline.points,coords): point.co=(*co,1)
                spline.use_cyclic_u=False
        cord=bpy.data.objects.new(name+' | tied linen cords',cord_data); bpy.context.collection.objects.link(cord)
        bpy.ops.object.select_all(action='DESELECT'); cord.select_set(True); bpy.context.view_layer.objects.active=cord
        bpy.ops.object.convert(target='MESH')
        cord=bpy.context.object; cord.name=name+' | tied linen cords'
        cord.data.materials.clear(); cord.data.materials.append(string_mat)
        for face in cord.data.polygons: face.material_index=0
        cord.parent=arm; cord.matrix_parent_inverse=Matrix.Identity(4)
        present_groups={gi for weights in out_weights for gi,w in weights.items() if w>.001}
        cord_groups={gi:cord.vertex_groups.new(name=body.vertex_groups[gi].name) for gi in sorted(present_groups)}
        tree=__import__('mathutils').kdtree.KDTree(len(out_positions))
        for i,co in enumerate(out_positions): tree.insert(Vector(co),i)
        tree.balance(); weight_batches={}
        for vi,vert in enumerate(cord.data.vertices):
            _,nearest,_=tree.find(vert.co)
            for gi,w in out_weights[nearest].items():
                if gi in cord_groups and w>.001: weight_batches.setdefault((gi,round(w,4)),[]).append(vi)
        for (gi,w),indices in weight_batches.items(): cord_groups[gi].add(indices,w,'REPLACE')
        cord_arm=cord.modifiers.new('Drawstring armature skinning','ARMATURE'); cord_arm.object=arm
    return cloth

# Separate objects make the simple underclothes independently replaceable.
shirt=make_clothing_patch('Linen undergarment | gathered bandeau',10.55,11.95,x_profile=[
    (10.55,1.48),(10.85,1.55),(11.25,1.58),(11.62,1.50),(11.95,1.32)
])
briefs=make_clothing_patch('Linen undergarment | high-cut briefs',7.96,9.55,x_profile=[
    (7.30,.18),(7.52,.30),(7.78,.52),(8.02,.82),(8.28,1.12),(8.58,1.40),(8.88,1.58),(9.20,1.68),(9.55,1.65)
])

# Layered pinna with a rolled helix, inset bowl and relief above the lobe.
head_bone='DEF-head'
def make_ear(sign):
    outline=[(.635,14.05),(.708,14.065),(.765,14.14),(.817,14.26),
             (.891,14.426),(.952,14.657),(.992,14.90),(1.042,15.225),
             (.90,15.023),(.773,14.863),(.673,14.735),(.584,14.61),
             (.527,14.465),(.52,14.31),(.544,14.157),(.583,14.081)]
    n=len(outline)
    verts=[]; faces=[]; slots=[]
    # Scale toward the canal; positive depth comes forward.
    for scale,depth in [(.06,-.13),(.59,-.112),(.91,-.068),(1,0),(.967,.047),
                        (.87,.083),(.757,.061),(.701,.011),(.59,.004),
                        (.48,.028),(.385,.034),(.30,.002),(.19,-.03),(.08,-.04)]:
        for j,(a,b) in enumerate(outline):
            x=.704+(a-.704)*scale
            z=14.343+(b-14.343)*scale
            # Curve the inner fold toward the back of the helix.
            if .3<=scale<=.59:
                x+=.012*math.sin(math.pi*j/n)*math.sin((.64-scale)*8)
            y=-.265+.76*(x-.69)+.115*(z-14.4)-depth*(.46 if j==7 else 1)
            verts.append((sign*x,y,z))
    for i in range(len(verts)//n-1):
        for j in range(n):
            a=i*n+j; b=i*n+(j+1)%n
            faces.append((a,b,b+n,a+n))
            slots.append(0 if i<6 or j in (0,13,14,15) else 2 if i in (8,9) else 1)
    faces.extend([list(reversed(range(n))),list(range(len(verts)-n,len(verts)))])
    slots.extend([0,1])
    if sign<0: faces=[tuple(reversed(f)) for f in faces]
    name=('Right' if sign>0 else 'Left')+' pointed elf ear'
    me=bpy.data.meshes.new(name+' mesh')
    me.from_pydata(verts,[],faces)
    for mat in (skin_mat,ear_inner_mat,ear_ridge_mat): me.materials.append(mat)
    me.update()
    for p,slot in zip(me.polygons,slots): p.material_index=slot
    ear_uv=me.uv_layers.new(name='UVMap')
    for loop in me.loops:
        x,y,z=verts[loop.vertex_index]
        ear_uv.data[loop.index].uv=(abs(x)-.4,(z-14)/1.3)

    ear=bpy.data.objects.new(('Right' if sign>0 else 'Left')+' pointed elf ear',me); bpy.context.collection.objects.link(ear)
    ear.parent=arm; ear.matrix_parent_inverse=Matrix.Identity(4)
    vg=ear.vertex_groups.new(name=head_bone); vg.add(list(range(len(verts))),1.0,'REPLACE')
    mod=ear.modifiers.new('Head bone attachment','ARMATURE'); mod.object=arm
    for p in me.polygons: p.use_smooth=True

    return ear
make_ear(-1); make_ear(1)

# Empty bone-parented socket marks where interchangeable hair meshes should attach.
socket=bpy.data.objects.new('HairSocket | attach swappable hair here',None)
bpy.context.collection.objects.link(socket); socket.empty_display_type='SPHERE'; socket.empty_display_size=.14
socket.parent=arm; socket.parent_type='BONE'; socket.parent_bone=head_bone
socket.matrix_world=Matrix.Translation((0,0,15.55))
socket['attachment_bone']=head_bone
socket['purpose']='Swap hair meshes here; this template intentionally has no hair.'

# A group scale gives Godot a conventional ~1.67 m character without changing bone spacing.
root=bpy.data.objects.new('Elven Woman | 1.67 m root',None); bpy.context.collection.objects.link(root)
root.empty_display_type='PLAIN_AXES'; root.empty_display_size=.3; root.scale=(.1,.1,.1)
arm.parent=root; arm.matrix_parent_inverse=Matrix.Identity(4)

# Preserve clean naming and confirm the skeleton stays available to Godot.
arm.show_in_front=False
arm['template_source']='woman.glb'; arm['bone_count']=len(arm.data.bones)
bpy.context.scene.unit_settings.system='METRIC'; bpy.context.scene.unit_settings.scale_length=1.0
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.overlay.show_overlays=False
            area.spaces.active.region_3d.view_rotation=__import__('mathutils').Euler((math.pi/2,0,0)).to_quaternion()
            area.spaces.active.shading.type='MATERIAL'
            area.spaces.active.region_3d.view_location=(0,0,.85)
            area.spaces.active.region_3d.view_distance=2.8


# Finish the skin, create the accessories, then export the animated character.
for stage in ('luna_parts.py','luna_hair.py','luna_equipment.py','luna_idle.py'):
    script=os.path.join(OUT,stage)
    exec(compile(open(script,encoding='utf8').read(),script,'exec'))
