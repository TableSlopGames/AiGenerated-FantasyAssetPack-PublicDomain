# Runs after build_elf.py has built the skinned body.
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
from mathutils import Quaternion
def active_only(o):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active=o

def plain_mat(name,color,rough=.58):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    p=mat.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=rough
    return mat

# Bake only cloth thickness so the GLB can retain facial morph targets.
for part in list(bpy.context.scene.objects):
    if 'gathered bandeau' in part.name:
        # Tuck just the underarm binding, leaving the front edge level.
        for v in part.data.vertices:
            x,y,z=v.co
            if x < -1.28 and z>11.42:
                v.co.x+=.043*min(1,(-x-1.28)/.12)*min(1,(z-11.42)/.2)*min(1,max(0,(.54-abs(y+.1))/.26))
            if 'cords' in part.name and z>11.45:
                v.co.x-=math.copysign(.029*min(1,max(0,(abs(x)-1.22)/.11))*min(1,max(0,(.56-abs(y+.04))/.26)),x)
            v.co.z-=.095*min(1,max(0,(abs(x)-1.18)/.16))*min(1,max(0,(z-11.4)/.27))*min(1,max(0,(.66-abs(y+.04))/.26))
    for mod in list(part.modifiers):
        if mod.type=='SOLIDIFY':
            active_only(part)
            bpy.ops.object.modifier_move_up(modifier=mod.name)
            bpy.ops.object.modifier_apply(modifier=mod.name)

# Fit each nail to the actual fingertip or toe and interpolate the underlying
# skin weights. A narrow pale edge follows the outer curve of the plate.
tree=BVHTree.FromObject(body,bpy.context.evaluated_depsgraph_get())
nail_bed=plain_mat('Nails | rose shell',(.617,.312,.239),.31)
nail_tip=plain_mat('Nails | pale crescent',(.81,.621,.459),.38)
for foot in (False,True):
    vs=[];fs=[];mi=[];weights=[]
    def plate(center,axis,normal,length,width):
        d=axis.normalized()
        n=(normal-d*normal.dot(d)).normalized()
        across=d.cross(n).normalized()
        start=len(vs)
        for j,t in enumerate([-.5,-.40,-.18,.09,.32,.405,.5]):
            for k in range(7):
                q=(k-3)/3
                pos=center+d*length*(t-.105*q*q*2*t)+across*width*q*(.50-.25*t*t)
                hit,_,idx,_=tree.ray_cast(pos+.099*n,-n,.21)
                if hit is None: hit,_,idx,_=tree.find_nearest(pos)
                ids=body.data.polygons[idx].vertices[:]
                co=[body.data.vertices[i].co for i in ids]
                w={}
                for i,factor in zip(ids,poly_3d_calc(co,hit)):
                    for g in body.data.vertices[i].groups:
                        name=body.vertex_groups[g.group].name
                        w[name]=w.get(name,0)+max(0,factor)*g.weight
                weights.append(w)
                vs.append(tuple(hit+n*(.009+.004*(1-q*q)*(1-4*t*t))))
                if j and k:
                    i=len(vs)-1
                    fs.append((i-8,i-7,i,i-1)); mi.append(int(j==6))
        assert len(vs)==start+49
        rim=list(range(7))+list(range(13,49,7))+list(range(47,41,-1))+list(range(35,0,-7))
        base=len(vs)
        for i in rim:
            vs.append(tuple(Vector(vs[start+i])-n*.012))
            weights.append(weights[start+i])
        for j,k in enumerate(rim):
            h=(j+1)%len(rim)
            fs.append((start+k,base+j,base+h,start+rim[h]));mi.append(int(42<=k<=48))
    for sign,side in [(1,'.L'),(-1,'.R')]:
        if foot:
            for x,y,l,w in [(1.824,-1.835,.153,.168),(2.011,-1.883,.096,.107),(2.132,-1.78,.077,.079),(2.254,-1.663,.068,.067),(2.358,-1.482,.055,.058)]:
                plate(Vector((sign*x,y,-.766)),Vector((.13*sign,-1,0)),Vector((0,0,1)),l,w)
        else:
            for name in ['f_index','f_middle','f_ring','f_pinky','thumb']:
                b=arm.data.bones['DEF-'+name+'.03'+side]
                axis=b.tail_local-b.head_local
                if name=='thumb':
                    plate(Vector((sign*3.816,-2.508,9.126)),Vector((-.15*sign,-1,-.5)),Vector((.28*sign,-.5,1)),.116,.092)
                else:
                    plate(b.head_local.lerp(b.tail_local,.61),axis,Vector((sign,-.3,.41)),min(.119,.59*axis.length),.061 if name=='f_pinky' else .076)
    name='Luna_Toenails' if foot else 'Luna_Fingernails'
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs); me.update()
    for mat in (nail_bed,nail_tip):me.materials.append(mat)
    for poly,i in zip(me.polygons,mi):poly.use_smooth=True;poly.material_index=i
    obj=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(obj);obj.parent=arm
    for i,w in enumerate(weights):
        for key,value in w.items():
            if value>.0001:
                g=obj.vertex_groups.get(key) or obj.vertex_groups.new(name=key)
                g.add([i],value/sum(w.values()),'REPLACE')
    obj.modifiers.new('Follow digits','ARMATURE').object=arm

# Separate the painted face. Preserve border normals and source weights.
active_only(body)
normals={tuple(v.co):tuple(v.normal) for v in body.data.vertices}
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='DESELECT')
bpy.ops.mesh.select_mode(type='FACE')
body.active_material_index=1
bpy.ops.object.material_slot_select()
bpy.ops.mesh.separate(type='SELECTED')
bpy.ops.object.mode_set(mode='OBJECT')
face=next(o for o in bpy.context.selected_objects if o!=body)
face.name='Luna_Face';face.data.name='Luna_Face'
for o in (face,body):
    active_only(o)
    bpy.ops.object.material_slot_remove_unused()
    o.data.normals_split_custom_set_from_vertices([normals[tuple(v.co)] for v in o.data.vertices])
face.shape_key_add(name='Basis')
blink=face.shape_key_add(name='Blink')
def ease(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)))
    return t*t*(3-2*t)
for v in blink.data:
    x,y,z=v.co
    u=abs(x); line=14.521+.16*(u-.276)
    w=ease(.102,.163,u)*ease(.463,.39,u)*ease(-.965,-1.066,y)
    if not w or abs(z-line)>.20:continue
    strength=w*ease(.147,.090,abs(z-line))
    v.co.z+=(line-z)*strength
    v.co.y-=.038*strength
