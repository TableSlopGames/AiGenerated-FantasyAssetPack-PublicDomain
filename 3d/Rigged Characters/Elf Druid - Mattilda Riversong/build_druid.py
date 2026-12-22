"""Mattilda Riversong. Run in Blender 5.1 in background mode."""
import bpy, math, sys, random, zlib, struct
from pathlib import Path
from mathutils import Vector as V
from mathutils.kdtree import KDTree
from math import sin,cos,sqrt,tau,pi
import numpy as np
OUT=Path(__file__).resolve().parent
NAME='Elf Druid - Mattilda Riversong'
draft='draft' in sys.argv
bpy.ops.wm.open_mainfile(filepath=str(OUT.parent/'Elven Woman'/'Elven_Woman.blend'))
scene=bpy.context.scene
arm=bpy.data.objects['Elven Woman Rig']
body=bpy.data.objects['Elf Body | skinned']
for obj in list(scene.objects):
    if obj.name.startswith(('Linen undergarment','Test sword','Honey_Braid','Copper_Bob','Midnight_Knot')):
        bpy.data.objects.remove(obj,do_unlink=True)
for item in [arm,bpy.data.objects['equipment slot'],bpy.data.objects['Luna_Face'].data.shape_keys,bpy.data.objects.get('Footstep Marker')]:
    if item and item.animation_data:
        if item.animation_data.action: item.animation_data.action.use_fake_user=True
        item.animation_data_clear()
for pb in arm.pose.bones:pb.matrix_basis.identity()
for key in bpy.data.objects['Luna_Face'].data.shape_keys.key_blocks:key.value=0
scene.frame_set(1)
# Keep the full underlying body editable. Only exposed skin goes to the GLB.
visible=body.vertex_groups.new(name='Visible skin with traveling clothes')
def keep(p):
    x,y,z=p
    return z>12.82 and abs(x)<1.12 or (abs(x)>3.56 and y<-1.26 and z<9.86)
visible.add([v.index for v in body.data.vertices if keep(v.co)],1,'REPLACE')
mask=body.modifiers.new('Conceal covered skin','MASK')
mask.vertex_group=visible.name
toes=bpy.data.objects['Luna_Toenails']
toes.hide_render=True
toes.hide_set(True)
kd=KDTree(len(body.data.vertices))
for v in body.data.vertices:kd.insert(v.co,v.index)
kd.balance()
def near(p):
    out={}
    for _,idx,d in kd.find_n(V(p),6):
        for g in body.data.vertices[idx].groups:
            k=body.vertex_groups[g.group].name
            out[k]=out.get(k,0)+g.weight/(d+.045)**2
    return out
def blend(z,levels):
    if z<=levels[0][0]:return {levels[0][1]:1}
    for (a,k),(b,j) in zip(levels,levels[1:]):
        if z<=b:
            f=(z-a)/(b-a)
            return {k:1-f,j:f}
    return {levels[-1][1]:1}
hip='DEF-hips'
head='DEF-head'
chest='DEF-chest-1'
def core(p):
    return blend(p[2],[(9.28,hip),(9.72,'DEF-spine'),(10.05,'DEF-spine-1'),(10.68,'DEF-chest'),(11.75,chest)])
# sRGB maps with broad painted values and hand-placed trim in UV space.
def paint(kind,base):
    u,v=np.meshgrid(np.linspace(0,1,1024,dtype='f'),np.linspace(1,0,1024,dtype='f'))
    def G(x,w):return np.exp(-(x/w)**2)
    E=np.minimum(v,1-v)
    f=1+np.random.default_rng(77).normal(0,.03,u.shape).astype('f')+.043*np.sin(28*u+4*np.sin(12*v))*np.cos(21*v+13*u)+.025*np.sin(96*v+17*u)*np.cos(56*u-7*v)
    if kind=='Leather':
        f+=.045*np.cos(u*112+np.sin(v*17)*2)*np.sin(v*75+u*28)
        f+=.09*np.sin(pi*v)-.24*G(E,.064)+.23*G(E-.034,.011)
        f+=.35*G(E-.078,.007)*(np.sin(tau*u*55)>.1)
        f+=.12*G(np.minimum(u,1-u)-.014,.003)-.12*G(np.minimum(u,1-u),.036)
    elif kind=='Cloth':
        f+=.035*(np.sin(u*1333)+np.sin(v*1703))+.045*np.cos(77*u+2*np.sin(12*v))
        f+=.11*np.sin(36*u+np.sin(v*8))*G(E,.23)-.28*G(E,.105)+.14*G(E-.045,.012)
    elif kind=='Leaves':
        x=abs(u-.5)*2
        y=(v+.31*x+.08*x*x)%.187
        f+=.19*np.sin(pi*v)-.24*x**4-.28*G(v-1,.23)+.17*G(x-.938,.025)
        f+=.26*G(x,.03)-.14*G(x-.043,.018)+.16*G(y-.02,.012)-.13*G(y-.038,.014)
        f+=.045*np.cos(y*33)+.065*np.sin(x*21+v*14)
    else:
        a=tau*(u+.013*np.sin(6*v+u*12))
        f+=.12*np.cos(6*a)+.09*np.sin(13*a)+.05*np.sin(24*a)+.037*np.cos(42*a)
        f+=.19*G(v-.52+.035*np.cos(3*a),.16)-.25*G(E,.18)
    rgb=f[:,:,None]*np.array(base,dtype='f')
    if kind=='Leaves':
        rgb+=(1-v[:,:,None])**2*np.array([52,24,5])
        rgb+=G(x,.022)[:,:,None]*np.array([37,19,4])
    rgb=np.uint8(np.clip(rgb,1,251))
    def chunk(k,b):return struct.pack('>I',len(b))+k+b+struct.pack('>I',zlib.crc32(k+b))
    path=OUT/('Druid_'+kind+'_1K.png')
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1024,1024,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+row.tobytes() for row in rgb),5))+chunk(b'IEND',b''))
    im=bpy.data.images.load(str(path));im.pack()
    return im
def material(name,color,rough=.76,metal=0):
    mat=bpy.data.materials.new('Druid | '+name)
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    p=nodes.get('Principled BSDF')
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    if isinstance(color,tuple):p.inputs['Base Color'].default_value=(*color,1)
    else:
        t=nodes.new('ShaderNodeTexImage');t.image=color;t.location=(-330,200)
        mat.node_tree.links.new(t.outputs['Color'],p.inputs['Base Color'])
    return mat
cloth=material('Sage woven linen',paint('Cloth',(126,116,85)),.92)
leather=material('Chestnut saddle leather',paint('Leather',(94,54,37)),.73)
leaf=material('Rowan leaves',paint('Leaves',(55,86,39)),.83)
hair=material('Auburn braids',paint('Hair',(80,43,25)),.69)
gold=material('Antique brass',(.54,.28,.065),.45,.58)
edge=material('Burnished edges',(.27,.115,.042))
dark=material('Waxed cord and soles',(.046,.019,.012))
green=material('Deep moss',(.052,.102,.032))
tan=material('Flax stitching',(.52,.322,.127))
gem=material('Green amber',(.027,.243,.121),.24,.23)
parts={}
class Part:
    def __init__(self,name,weight=near):
        parts[name]=self
        self.name=name;self.weight=weight
        self.verts=[];self.polys=[];self.uv=[];self.slots=[];self.mats=[]
    def face(self,f,uv,mat):
        if mat not in self.mats:self.mats.append(mat)
        self.slots.append(self.mats.index(mat))
        self.polys.append(f);self.uv.extend(uv)
    def strip(self,rows,mat,loop=True,caps=False,reverse=False):
        off=len(self.verts);n=len(rows[0]);m=len(rows)
        for row in rows:self.verts.extend(tuple(p) for p in row)
        for j in range(m-1):
            for k in range(n if loop else n-1):
                i=off+j*n+k;h=off+j*n+(k+1)%n
                f=(i,h,h+n,i+n)
                uv=[(.002+.996*x/(n if loop else n-1),.002+.996*y/(m-1)) for x,y in ((k,j),(k+1,j),(k+1,j+1),(k,j+1))]
                self.face(f[::-1] if reverse else f,uv[::-1] if reverse else uv,mat)
        if caps:
            for j in (0,m-1):
                f=list(range(off+j*n,off+(j+1)*n))
                if (j==0)!=reverse:f.reverse()
                self.face(f,[(.5,.51)]*n,mat)
    def finish(self):
        me=bpy.data.meshes.new(self.name+' mesh')
        me.from_pydata(self.verts,[],self.polys);me.update()
        for m in self.mats:me.materials.append(m)
        uv=me.uv_layers.new(name='UVMap')
        uv.data.foreach_set('uv',np.array(self.uv,dtype='f').ravel())
        for p,s in zip(me.polygons,self.slots):
            p.use_smooth=len(p.vertices)<=4;p.material_index=s
        ob=bpy.data.objects.new('Druid | '+self.name,me)
        wardrobe.objects.link(ob);ob.parent=arm
        groups={}
        for i,co in enumerate(self.verts):
            w=self.weight(co) if callable(self.weight) else {self.weight:1}
            w=sorted(w.items(),key=lambda v:-v[1])[:4]
            total=sum(x[1] for x in w)
            for key,val in w:
                if val<=0:continue
                if key not in groups:groups[key]=ob.vertex_groups.new(name=key)
                groups[key].add([i],val/total,'REPLACE')
        ob.modifiers.new('Elven Woman Rig','ARMATURE').object=arm
        return ob
wardrobe=bpy.data.collections.new('Mattilda | Traveling clothes and hair')
scene.collection.children.link(wardrobe)
def loft(obj,rows,mat,n=16,detail=None,caps=True):
    grid=[]
    for j,(z,x,y,w,d) in enumerate(rows):
        row=[]
        for i in range(n):
            a=tau*i/n+pi
            p=V((x+w*sin(a),y-d*cos(a),z))
            row.append(detail(p,a,j) if detail else p)
        grid.append(row)
    obj.strip(grid,mat,caps=caps)
def tube(obj,path,r,mat,n=6,ratio=1,wide=(1,0,0),caps=True):
    pts=[V(p) for p in path];U=V(wide);rows=[]
    for i,p in enumerate(pts):
        T=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        if abs(T.dot(U))>.997:U=T.orthogonal()
        B=T.cross(U).normalized();U=B.cross(T).normalized()
        R=r[i] if isinstance(r,(list,tuple)) else r
        rows.append([p+R*(U*cos(tau*k/n)+ratio*B*sin(tau*k/n)) for k in range(n)])
    obj.strip(rows,mat,caps=caps)
def oval(obj,p,r,mat,n=10,m=6):
    x,y,z=p;w,d,h=r
    loft(obj,[(z+h*sin(t),x,y,w*cos(t),d*cos(t)) for t in np.linspace(-1.51,1.51,m)],mat,n)
def smooth(pts,k=3):
    pts=list(map(V,pts));res=[]
    for i in range(len(pts)-1):
        a,b,c,d=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(len(pts)-1,i+2)]
        for j in range(k):
            t=j/k;res.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return res+[pts[-1]]
def sample(profile,z):
    return [float(np.interp(z,[r[0] for r in profile],[r[i] for r in profile])) for i in range(1,len(profile[0]))]
def point(prof,z,a,extra=0):
    x,y,w,d=sample(prof,z)
    return V((x+(w+extra)*sin(a),y-(d+extra)*cos(a),z))
def outline(obj,profile,z,r,mat,offset=.01,n=24):
    tube(obj,[point(profile,z,tau*i/n,offset) for i in range(n+1)],r,mat,5,wide=(0,0,1),caps=False)


# Fitted cuirass and tunic. Front is negative Y in the rig's local space.
torso=[(8.72,0,-.30,1.52,1.14),(9.12,0,-.43,1.36,1),(9.55,0,-.48,1.15,.86),(9.97,0,-.49,1.056,.81),(10.36,0,-.48,1.105,.88),(10.73,0,-.48,1.21,.97),(11.14,0,-.51,1.365,1.15),(11.47,0,-.46,1.41,1.13),(11.93,0,-.25,1.48,1.01),(12.34,0,-.09,1.55,.9),(12.65,0,-.036,1.53,.782),(12.92,0,-.04,1.28,.65),(13.14,0,-.09,.71,.548),(13.31,0,-.138,.55,.51)]
top=Part('Sage tunic',core)
loft(top,torso,green,28)
vest=Part('Stitched leather bodice',core)
loft(vest,[(z,x,y,w+.034,d+.034) for z,x,y,w,d in torso[:8]],leather,28)
for s in [-1,1]:
    for a in [.62,1.57,2.55]:
        tube(vest,[point(torso,z,s*a,.061) for z,*_ in torso[:7]],.023,edge,5)
        for z in np.arange(9.6,10.76,.15):
            tube(vest,[point(torso,z,s*a-.046,.065),point(torso,z+.028,s*a+.046,.065)],.012,tan,4)
collar=[(12.89,0,-.09,.84,.68),(13.15,0,-.12,.66,.57),(13.31,0,-.14,.612,.542)]
loft(top,collar,leather,24,caps=False)
outline(top,collar,13.31,.023,edge)

# Split overskirt. The side panels follow the nearer thigh during a stride.
def skirt_skin(p):
    x,y,z=p
    front=min(1,max(0,(-y-.22)/.95))
    f=min(1,max(0,(8.85-z)/(2.54-1.14*front)))*(.79+.205*front)
    L=min(1,max(0,.5+x*23))
    return {hip:1-f,'DEF-thigh.L':f*L,'DEF-thigh.R':f*(1-L)}
skirt=[(4.85,0,-.47,2.35,1.61),(5.6,0,-.43,2.29,1.56),(6.25,0,-.412,2.21,1.51),(7,0,-.37,2.075,1.423),(7.8,0,-.283,1.93,1.313),(8.41,0,-.265,1.731,1.21),(8.95,0,-.35,1.517,1.11),(9.35,0,-.44,1.278,.934)]
under=Part('Split linen overskirt',skirt_skin)
def fold(a,z):
    return .055*sin(a*16+.5*z)+.027*cos(31*a-z)
for i in range(8):
    rows=[]
    for t in [0,.045,.23,.47,.74,1]:
        row=[]
        for j in range(11):
            u=j/5-1;a=(i+.5)*pi/4+u*.407
            bottom=5.39+.25*cos(a)+.55*abs(u)-.34*(1-abs(u))+.21*abs(sin(a))+.099*sin(j*4+i)+.07*cos(j*9)
            z=bottom+(9.11-bottom)*t
            row.append(point(skirt,z,a,fold(a,z)+.028*(i%2)))
        rows.append(row)
    under.strip(rows,cloth,False)
    # Split panel edges remain on their own side when the leading leg changes.
    for vi in range(len(under.verts)-66,len(under.verts)):
        x,y,z=under.verts[vi]
        if abs(x)<.13:under.verts[vi]=(.025*(1 if i<4 else -1),y,z)
# Pointed layers with a raised midrib, serrated edges and dedicated vein UVs.
def blade(obj,prof,angle,top_z,length,width,offset,slant=0,mat=None):
    rows=[]
    for t,w in [(0,.018),(.19,.56),(.32,.82),(.34,.7),(.53,1),(.69,.93),(.88,.65),(1,.23)]:
        z=top_z-length*(1-t)
        row=[]
        for u in [-1,-.54,0,.54,1]:
            a=angle+slant*(1-t)+u*w*width
            row.append(point(prof,z,a,offset*(1-.86*t**4 if prof is skirt else 1)+.092*(1-abs(u))+.055*(1-t)**2))
        rows.append(row)
    if prof is skirt:
        # Overlapping leaves move as units without pulling across the other leg.
        for row in rows:
            for v in row:
                if abs(v.x)<.034 or v.x*sin(angle)<0:
                    v.x=math.copysign(.033,sin(angle))
    obj.strip(rows,mat or leaf,False)
apron=Part('Rowan skirt panels',skirt_skin)
for i in range(12):
    a=(i+.5)*tau/12
    blade(apron,skirt,a,8.947,2.16+.39*(i%2==0)+.24*cos(3*a),.347,.091+.035*(i%2==0),.055*sin(2*a))
for i in range(12):
    blade(apron,skirt,(i+.5)*tau/12,8.916,1.121+.25*sin(i*3),.36,.139,.04,leather if i%3==1 else leaf)
bib=Part('Layered leaf mantle',core)
for back in [0,pi]:
    for s in [-1,1]:
        blade(bib,torso,back+s*.69,12.93,1.83,.48,.066,s*.263)
        blade(bib,torso,back+s*.39,12.95,2.28,.37,.11,s*.06)
    blade(bib,torso,back,12.44,2.43,.39,.152)
    for s in [-1,1]:
        blade(bib,torso,back+s*.65,13.09,1.31,.396,.162,s*.05)
        blade(bib,torso,back+s*.35,13.06,1.59,.34,.207,-s*.152)
    blade(bib,torso,back,12.64,1.49,.29,.245)
for s in [-1,1]:
    path=[point(torso,z,s*a,r) for z,a,r in [(10.32,1.47,.073),(10.56,1.13,.11),(10.9,.72,.261),(11.33,.296,.37),(11.55,0,.37),(11.98,-.36,.395),(12.37,-.51,.338),(12.96,-.76,.265)]]
    tube(bib,path,.057,leather,7,.89,wide=(0,0,1))
    tube(bib,[point(torso,z,s*a,r) for z,a,r in [(12.03,0,.355),(12.47,.25,.33),(12.94,.49,.301),(13.26,.62,.08)]],.03,gold,6)
oval(bib,(0,-1.938,11.54),(.214,.092,.275),gold)
oval(bib,(0,-2.013,11.54),(.136,.056,.19),gem)
tube(bib,[(0,-1.978,11.33),(0,-1.958,11.18),(0,-1.918,10.96)],[.028,.102,.008],gold,6)

# Both inseams are welded to one front-to-back gusset and a single seat.
def trouser_weights(p):
    x,y,z=p
    leg='L' if x>0 else 'R'
    if z<4.55:
        return blend(z,[(3.55,'DEF-shin.01.'+leg),(4.55,'DEF-thigh.'+leg)])
    f=max(0,min(1,(8.64-z)/1.63))
    L=max(0,min(1,.5+x*.98))
    return {hip:1-f,'DEF-thigh.L':f*L,'DEF-thigh.R':f*(1-L)}
pants=Part('Continuous travel trousers',trouser_weights)
def waist_ring(a):
    return V((1.747*sin(a),-.338-1.018*cos(a),7.906-.056*cos(a)))
for s,side in [(-1,'R'),(1,'L')]:
    # Loose breeches gathered above the boots.

    rows=[(3.24,1.5,-.24,.54,.55),(3.69,1.43,-.32,.598,.64),(3.78,1.42,-.33,.68,.712),(3.94,1.4,-.35,.708,.732),(4.07,1.37,-.39,.626,.68),(4.25,1.34,-.42,.66,.69),(4.39,1.31,-.44,.612,.65),(4.7,1.24,-.49,.654,.69),(5,1.19,-.54,.688,.76),(5.24,1.15,-.54,.734,.792),(5.4,1.14,-.54,.714,.779),(6.18,1.05,-.525,.811,.91),(6.92,.982,-.485,.882,.958),(7.26,.924,-.443,.87,.977)]
    def crease(p,a,j):
        p.z+=.086*sin(2*a+j*.85)
        p.x+=.021*sin(8*a+j*.617)
        return p
    rings=[]
    for j,(z,x,y,w,d) in enumerate(rows):
        ring=[]
        for i in range(16):
            a=tau*(i-2)/16
            p=V((s*(x+w*sin(a)),y-d*cos(a),z))
            ring.append(crease(p,a,j))
        rings.append(ring)
    ring=[waist_ring(s*i*pi/12) for i in range(13)]
    ring.extend([V((0,.192,7.584)),V((0,-.379,7.46)),V((0,-.931,7.532))])
    rings.append(ring)
    # The first twelve segments form one half of the shared waist.
    start=len(pants.verts)
    pants.strip(rings,cloth,reverse=s<0)
    ids=list(range(start,start+16))
    pants.face(ids[::-1] if s>0 else ids,[(.5,.1)]*16,cloth)
    def leg(p,k=side):
        return blend(p[2],[(-.25,'DEF-foot.'+k),(.6,'DEF-shin.03.'+k),(1.92,'DEF-shin.02.'+k),(3.53,'DEF-shin.01.'+k)])
    boot=Part('Laced boot '+side,leg)
    shaft=[(z,x*s,y,w,d) for z,x,y,w,d in [(-.32,1.93,-.382,.33,.36),(-.12,1.926,-.315,.39,.43),(.16,1.904,-.236,.384,.448),(.33,1.91,-.232,.438,.448),(.55,1.884,-.215,.392,.431),(1.18,1.818,-.206,.427,.493),(2.12,1.673,-.166,.54,.591),(2.74,1.579,-.162,.652,.681),(3.39,1.479,-.198,.689,.709),(3.63,1.448,-.245,.666,.7)]]
    loft(boot,shaft,leather,18)
    ankle=[(-.034,1.918*s,-.298,.425,.496),(.036,1.918*s,-.286,.445,.492),(.172,1.904*s,-.24,.418,.465),(.226,1.901*s,-.23,.398,.456)]
    loft(boot,ankle,leather,18)
    outline(boot,ankle,.044,.021,dark)
    outline(boot,ankle,.183,.012,edge)
    cuff=[(z,x*s,y,w,d) for z,x,y,w,d in [(2.92,1.55,-.167,.722,.743),(3.02,1.543,-.169,.763,.794),(3.47,1.478,-.209,.751,.79),(3.663,1.439,-.25,.724,.76),(3.71,1.43,-.26,.681,.729)]]
    loft(boot,cuff,leather,18)
    outline(boot,cuff,3.032,.025,edge)
    outline(boot,cuff,3.64,.031,dark)
    for k in [-1,1]:
        tube(boot,[point(shaft,z,k*.378,.012) for z in np.linspace(.11,2.98,9)],.029,dark,5)
        for i in range(7):
            z=.285+i*.373
            tube(boot,[point(shaft,z+t*.345,k*.34*(1-2*t),.048) for t in [0,.5,1]],.021,edge,5)
    # Rounded toe box, welt and heel. Toe flex stays on the original foot bones.
    def foot_weights(p,k=side):
        f=min(1,max(0,(-p[1]-1.14)/.58))
        return {'DEF-foot.'+k:1-f,'DEF-toe.'+k:f}
    shoe=Part('Boot sole and toe '+side,foot_weights)
    def toe(p,a,j):
        p.x+=s*(-p.y-.4)*.052
        return p
    for material_,data in [(dark,[(-1.015,-1.067,.502,1.326),(-.958,-1.067,.558,1.36),(-.842,-1.068,.566,1.35)]),(edge,[(-.866,-1.067,.578,1.367),(-.805,-1.067,.576,1.376)]),(leather,[(-.817,-1.067,.556,1.351),(-.65,-1.06,.551,1.33),(-.492,-1.028,.527,1.247),(-.393,-.861,.477,1.045),(-.21,-.531,.443,.742),(.02,-.292,.403,.467)])]:
        loft(shoe,[(z,s*1.939,y,w,d) for z,y,w,d in data],material_,20,toe)
    loft(shoe,[(-1.067,1.922*s,-.284,.437,.52),(-.942,1.922*s,-.284,.459,.55)],dark,14)


    sleeve=Part('Gathered sleeve '+side)
    path=[(1.19,-.06,12.49),(1.59,-.08,12.29),(1.91,-.064,11.975),(2.28,-.06,11.486),(2.47,-.06,11.267),(2.6,-.054,11.09),(2.72,-.05,10.988),(2.84,-.043,10.777),(3,-.071,10.549),(3.128,-.238,10.441),(3.26,-.409,10.311),(3.451,-.56,10.146)]
    tube(sleeve,[(x*s,y,z) for x,y,z in path],[.592,.652,.598,.469,.44,.524,.479,.537,.481,.537,.516,.417],cloth,14,wide=(0,1,0))
    def fore(t):
        return V((s*(3.01+1.15*t),-.01-1.52*t,10.55-1.02*t))
    cuff=Part('Archery bracer '+side)
    tube(cuff,[fore(t) for t in [.205,.23,.394,.665,.876,1,1.08]],[.476,.53,.506,.404,.337,.325,.274],leather,14,wide=(0,1,0))
    for t,r in [(.26,.536),(.89,.351),(.986,.333)]:
        tube(cuff,[fore(t-.025),fore(t+.025)],r,dark,14,wide=(0,1,0))
    # Raised bracer lacing follows the outer ridge.
    U=V((s*.665,-.01,.75)).normalized()
    axis=(fore(1)-fore(0)).normalized()
    U=(U-axis.dot(U)*axis).normalized()
    W=axis.cross(U)
    for j in range(4):
        for sign in [-1,1]:
            pts=[]
            for t in np.linspace(0,1,5):
                u=.302+.136*(j+t)
                r=np.interp(u,[.23,.394,.665,.876],[.53,.506,.404,.337])+.009
                a=sign*(2*t-1)*.69
                pts.append(fore(u)+float(r)*(U*cos(a)+W*sin(a)))
            tube(cuff,pts,.021,edge,5)
    tube(sleeve,[(s*2.19,-.059,11.601),(s*2.32,-.06,11.43)],[.505,.49],leather,14,wide=(0,1,0))
    # Shingled pauldrons wrap from the front over the shoulder to the back.
    mantle=Part('Oak scale pauldron '+side,lambda p,k=side:blend(abs(p[0]),[(1.1,chest),(2.12,'DEF-upper_arm.'+k)]))
    for i in range(3):
        rows=[]
        for t in [0,.075,.42,.9,1]:
            row=[]
            for j in range(15):
                a=pi*(j/14-.5)
                lobe=.067*cos(a*6)*(1-t)
                x=.656+i*.388+(1-t)*(.993+lobe)+.29*cos(a)
                z=12.44-i*.267+.72*cos(a)+.165*t+.061*(1-t)**5+.033*cos(a*6)*(1-t)
                y=-.078+(.965-.065*i)*sin(a)
                row.append(V((s*x,y,z)))
            rows.append(row)
        mantle.strip(rows,leather,False,reverse=s<0)
        tube(mantle,rows[0],.033,edge,5)
        if i==0:
            # Embossed oak sprig on the forward lip.
            def stamp(t,u):
                return V((s*(1.197+t*.329+.038*u),-1.051+.003*t,12.51+.076*t+.079*u))
            tube(mantle,[stamp(0,-.32),stamp(.5,0),stamp(1,.36)],.014,gold,5)
            for f in [.29,.55]:
                for sign in [-1,1]:
                    tube(mantle,[stamp(f,0),stamp(f+.067,.39*sign),stamp(f+.15,.79*sign)],[.006,.037,.004],gold,5)
        tube(mantle,rows[1],.018,dark,5)
        for j in [2,7,12]:oval(mantle,rows[1][j],(.052,.046,.047),gold,7,4)
    # Small leaf tips beyond the outer rim.
    for j in [-1,1]:
        base=V((s*1.91,j*.383,12.009))
        tube(mantle,[base,base+V((s*.42,j*.124,.212)),base+V((s*.872,j*.101,.276))],[.044,.221,.007],leaf,6,.24,(0,1,0))

waist=[[waist_ring(i*tau/24) for i in range(24)]]
for z,y,w,d in [(8.18,-.294,1.693,1.099),(8.54,-.284,1.597,1.113),(8.877,-.342,1.462,1.021),(9.223,-.417,1.275,.924)]:
    waist.append([(w*sin(i*tau/24),y-d*cos(i*tau/24),z) for i in range(24)])
pants.strip(waist,cloth)
pants.face(list(range(len(pants.verts)-24,len(pants.verts))),[(.5,.9)]*24,cloth)
unique={};mapped=[]
for v in pants.verts:
    k=tuple(round(x,5) for x in v)
    mapped.append(unique.setdefault(k,len(unique)))
pants.verts=list(unique)
pants.polys=[tuple(mapped[i] for i in face) for face in pants.polys]
belt=Part('Crossed belt and buckle',hip)
for slant in [-1,1]:
    rows=[]
    for v in [-1,-.84,.82,1]:
        row=[]
        for a in np.linspace(-pi,pi,41):
            z=9.043+.162*slant*sin(a+.59)+v*(.188 if slant==1 else .135)
            row.append(point(skirt,z,a,.164+slant*.039))
        rows.append(row)
    belt.strip(rows,leather,False)
    tube(belt,rows[0],.019,edge,5)
    tube(belt,rows[-1],.019,edge,5)
for a in [-2.49,-1.29,.76,1.38,2.48]:
    tube(belt,[point(skirt,z,a,.218) for z in [8.68,8.853,9.147,9.394]],.099,leather,7,.471,(cos(a),sin(a),0))
    oval(belt,point(skirt,9.252,a,.267),(.047,.037,.047),gold,7,4)
path=[(-.72,-1.641,8.955),(-.724,-1.642,9.272),(-.286,-1.714,9.326),(-.283,-1.73,8.973),(-.72,-1.641,8.955)]
tube(belt,path,.045,gold,7)
tube(belt,[(-.54,-1.726,9.132),(-.245,-1.75,9.14)],.027,gold)
tube(belt,[(-.55,-1.641,9.001),(-.565,-1.824,8.34),(-.602,-1.964,7.652),(-.68,-2.03,7.075),(-.67,-2.017,6.892)],[.144,.139,.119,.119,.007],leather,6,.286)
for s in [-1,1]:
    pouch=Part('Acorn satchel' if s<0 else 'Herb purse',hip)
    x=s*1.727
    oval(pouch,(x,-.861,8.187),(.405,.383,.525),leather if s<0 else cloth,12,8)
    tube(pouch,[(1.498*s,-.84,9.272),(1.65*s,-.885,8.847),(x,-.836,8.448)],.16,leather,8,.39)
    if s<0:
        tube(pouch,[(x,-.97,8.629),(x,-1.204,8.475),(x,-1.257,8.216),(x,-1.257,8.094)],[.323,.379,.338,.076],leather,8,.254)
        oval(pouch,(x,-1.294,8.19),(.075,.047,.075),gold)
    else:
        tube(pouch,[(x,-.861,8.452),(x,-.861,8.636),(x,-.856,8.864)],[.311,.185,.283],cloth,12)
        tube(pouch,[(x,-.861,8.606),(x,-.861,8.7)],.232,dark,12)
    for i in [0,1]:
        x=s*(1.029+.261*i);y=-1.674+.106*i
        z=8.307-.221*i
        tube(pouch,[(s*1.01,-1.35,9.15),(x,y,z+.088)],.026,dark,5)
        oval(pouch,(x,y,z),(.127,.131,.194),edge,8,6)
        oval(pouch,(x,y,z+.103),(.152,.151,.106),gold,8,5)
# Center-parted cap, swept locks, braided lengths and leaf pins.
cap=Part('Chestnut crown',head)
def dome(a,f):
    e=1.085+.512*(1-cos(a))+.164*sin(a)**2+.107*cos(4*a)
    t=f*e
    return V((.824*sin(t)*sin(a),-.328-1.119*sin(t)*cos(a),14.532+1.269*cos(t)))
cap.strip([[dome(tau*i/40,1-j*.0999) for i in range(40)] for j in range(11)],hair)
for s in [-1,1]:
    for j in range(5):
        points=smooth([(s*.005,-1.295+j*.224,15.167+.34*sqrt(j)),(s*.278,-1.206+j*.225,15.239+.246*sqrt(j)),(s*.587,-.958+j*.187,15.124+.084*j),(s*.739,-.586+j*.16,14.946+.073*j),(s*.655,.087+j*.083,14.406+.071*j)],3)
        tube(cap,points,[.046+.126*sin(pi*i/(len(points)-1))**.55 for i in range(len(points))],hair,8,.68,(0,1,0))
    tube(cap,smooth([(s*.47,-1.009,15.21),(s*.611,-.963,14.86),(s*.639,-.882,14.409),(s*.549,-.874,13.978)]),[.089,.122,.132,.122,.118,.111,.093,.064,.041,.005],hair,7,.61)
    braid=Part('Braided tress '+('L' if s>0 else 'R'),head)
    path=smooth([(s*.633,-.329,14.596),(s*.72,-.457,14.12),(s*.735,-.509,13.621),(s*.796,-.769,13.136),(s*.826,-1.082,12.593),(s*.908,-1.355,11.962)],7)
    for k in range(3):
        rows=[];rs=[]
        for i,p in enumerate(path):
            t=i/(len(path)-1)
            q=t*5*pi+tau*k/3
            rows.append(p+V((.12*cos(q),.077*sin(q*2),.013*sin(q)))*(1-.38*t))
            rs.append(.119-.049*t)
        tube(braid,rows,rs,hair,6)
    p=path[-1]
    tube(braid,[p+V((0,0,.096)),p+V((0,0,-.052))],[.154,.131],gold,10)
    tube(braid,[p,p+V((s*.023,-.071,-.223)),p+V((s*.069,-.105,-.464))],[.09,.147,.004],hair,8)
    for k in range(3):
        p=V((s*.697,-.685,14.962))
        d=V((s*(.147+.153*k),.068,.493-.22*k))
        tube(cap,[p,p+d*.492,p+d],[.021,.127,.004],leaf,6,.276,(1,0,0))
    oval(cap,(s*.71,-.746,14.983),(.082,.064,.086),gold)
# Sweep strands from the central part over the nape.
for j in range(-5,6):
    a=j*.255
    pts=smooth([(.113*sin(a),-.309+.074*cos(a),15.753),(.488*sin(a),-.332+.741*cos(a),15.513),(.716*sin(a),-.328+1.039*cos(a),15.067),(.783*sin(a),-.301+1.109*cos(a),14.543),(.764*sin(a),-.097+.973*cos(a),13.985),(.746*sin(a),.157+.745*cos(a),13.446+.123*sin(3*j))],2)
    tube(cap,pts,[.018,.068,.127,.137,.149,.145,.146,.141,.121,.083,.008],hair,7,.61,(cos(a),-sin(a),0))
for i in range(-4,5):
    a=i*.309
    p=V((.586*sin(a),-.23+.707*cos(a),15.255))
    path=smooth([p,p+V((.077*sin(a),.083,-.63)),(.748*sin(a),.121+.692*cos(a),13.66),(.921*sin(a),.414+.531*cos(a),12.973),(.958*sin(a),.553+.51*cos(a),12.37-.207*cos(i)),(.889*sin(a),.577+.59*cos(a),11.71+.399*sin(i*1.68))],2)
    tube(cap,path,[.086,.174,.207,.207,.214,.205,.203,.185,.144,.104,.009],hair,7,.66,(cos(a),-sin(a),0))
# Sculpt the same spatial transform into the face, its blink, and neighboring skin.
def sculpt(p):
    x,y,z=p
    if z<13.23 or abs(x)>1.13:return p
    a=abs(x)
    def g(t,w):return math.exp(-(t/w)**2)
    def spot(u,h,w,d):return g(a-u,w)*g(z-h,d)
    front=min(1,max(0,(-y-.35)/.49))
    cheek=spot(.394,14.294,.216,.212)
    eye=spot(.278,14.551,.183,.107)
    jaw=g(z-13.719,.291)
    # Broaden the mandibular angle without widening the corners of the mouth.
    q=x*(1+.082*jaw*g(a-.415,.234)*g(y+.598,.796)-.066*g(z-13.56,.163)+.019*cheek+.033*spot(.15,13.906,.117,.134))
    q-=x*.102*spot(.082,14.195,.102,.137)*front
    q+=math.copysign(.035*spot(.281,14.55,.274,.223)*front+.104*(a-.274)*spot(.281,14.55,.24,.18)*front,x)
    depth=y+front*(.047*spot(0,14.206,.146,.204)+.009*cheek-.013*spot(.354,13.982,.189,.173)-.012*spot(.093,13.899,.133,.097)-.027*spot(0,13.572,.261,.148)-.026*spot(.277,14.751,.232,.132)+.02*spot(.323,14.54,.216,.097))
    height=z+.012*g(z-13.5,.204)*front+.017*spot(0,14.181,.139,.112)*front
    height+=front*(.017*spot(.422,14.33,.2,.16)+eye*(-.012+(z-14.544)*.078-(a-.266)*.132)-.018*spot(.093,13.9,.126,.116))
    if a>.71:
        q=math.copysign(.71+(a-.71)*.812,x)
        height-=max(0,a-.71)*.58
    return (q,depth,height)
face=bpy.data.objects['Luna_Face']
for obj in [face,body,bpy.data.objects['Elf Eyes | skinned'],bpy.data.objects['Left pointed elf ear'],bpy.data.objects['Right pointed elf ear']]:
    if obj.data.shape_keys:
        for key in obj.data.shape_keys.key_blocks:
            for v in key.data:v.co=sculpt(v.co)
        for v,pt in zip(obj.data.vertices,obj.data.shape_keys.key_blocks[0].data):v.co=pt.co
    else:
        for v in obj.data.vertices:v.co=sculpt(v.co)
    obj.data.update()
# Join split shading at the face border without welding the swappable mesh.
def smooth_jaw():
    def key(v):return tuple(round(q,4) for q in v.co)
    shared=set(key(v) for v in face.data.vertices if abs(v.co.x)>.242 and 13.37<v.co.z<14.52 and v.co.y<-.466)
    shared.intersection_update(key(v) for v in body.data.vertices)
    averages={k:V((0,0,0)) for k in shared}
    for me in (body.data,face.data):
        for i,l in enumerate(me.loops):
            p=key(me.vertices[l.vertex_index])
            if p in shared:averages[p]+=me.corner_normals[i].vector
    for me in (body.data,face.data):
        normals=[v.vector.copy() for v in me.corner_normals]
        for i,l in enumerate(me.loops):
            p=key(me.vertices[l.vertex_index])
            if p in shared:normals[i]=averages[p].normalized()
        me.normals_split_custom_set(normals)
        me.update()
smooth_jaw()
# A new portrait palette in the inherited face UVs.
def image_for(obj,name,pix):
    n=len(pix)
    rgba=np.ones((n,n,4),dtype='f')
    rgba[:,:,:3]=np.clip(pix,0,1)
    im=bpy.data.images.new(name,width=n,height=n,alpha=False)
    im.pixels.foreach_set(rgba.ravel())
    im.filepath_raw=str(OUT/(name+'.png'));im.file_format='PNG';im.save();im.pack()
    mat=obj.data.materials[0]
    mat.name='Mattilda | '+name.split('_')[1]
    next(node for node in mat.node_tree.nodes if node.type=='TEX_IMAGE').image=im
def portrait():
    skin=np.array([.768,.552,.433],dtype='f')
    rng=np.random.default_rng(306)
    u,v=np.meshgrid(np.arange(1024,dtype='f')/1024,np.arange(1024,dtype='f')/1024)
    variation=.008*np.sin(u*69+np.sin(v*12))+.005*rng.normal(size=u.shape)
    image_for(body,'Druid_Skin_1K',skin+variation[:,:,None])
    bpy.data.materials['Ear | recessed warm inner skin'].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.42,.16,.106,1)
    bpy.data.materials['Ear | raised inner ridge'].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.636,.307,.173,1)
    x=abs(u-.5)*1.6;z=13.3+2.4*v
    def ramp(a,b,t):
        f=np.clip((t-a)/(b-a),0,1);return f*f*(3-2*f)
    def G(t,w):return np.exp(-(t/w)**2)
    def dot(a,b,w,h):return G(x-a,w)*G(z-b,h)
    def wash(col,f):
        rgb[:]+=(np.array(col)-rgb)*np.clip(f,0,1)[:,:,None]
    rgb=np.full((*x.shape,3),skin,dtype='f')
    wash((.971,.811,.678),.41*dot(0,14.92,.399,.32)+.42*dot(.256,14.369,.222,.112)+.49*dot(0,13.684,.18,.071))
    wash((.691,.282,.249),.38*dot(.401,14.239,.145,.115)+.23*dot(.103,14.182,.084,.059))
    wash((.457,.253,.197),.295*dot(.103,14.347,.047,.192)+.312*dot(.447,14.005,.084,.206)+.44*dot(0,13.779,.133,.043))
    wash((.977,.799,.678),.693*dot(0,14.372,.036,.207)+.53*dot(0,14.199,.061,.026))
    wash((.292,.135,.115),.71*dot(.084,14.139,.033,.017))
    wash((.391,.216,.169),.71*dot(.289,14.545,.186,.116)+.20*dot(.146,14.6,.071,.087))
    wash((.939,.757,.633),.64*dot(.346,14.676,.166,.029))
    t=np.clip((x-.108)/.397,0,1)
    line=14.678+.053*np.sin(t*2.741)+.008*t-.036*t**5
    w=(.026+.005*np.sin(t*5.11))*(1-.78*t*t)
    wash((.248,.143,.097),(.84+.131*np.sin(402*x-226*z))*ramp(.092,.163,x)*ramp(.51,.447,x)*ramp(w+.011,w-.007,abs(z-line)))
    t=(x-.149)/.254
    arc=np.maximum(0,4*t*(1-t))
    up=14.507+.062*t+.063*arc
    low=14.507+.062*t-.039*arc
    wash((.286,.135,.111),.487*G(z-up-.029,.011)*arc+.37*G(z-low,.008)*arc)
    wash((.157,.087,.071),ramp(.131,.21,x)*ramp(.431,.391,x)*G(z-up,.02))
    t=np.clip(x/.219,0,1)
    line=13.902+.008*G(x-.091,.058)+.009*t**3
    top=line+(.067+.021*G(x-.054,.034))*(1-t**1.77)
    bottom=line-.097*(1-t*t)
    mask=ramp(.236,.192,x)*ramp(bottom-.013,bottom+.021,z)*ramp(top+.016,top-.016,z)
    wash((.576,.246,.226),mask)
    wash((.732,.371,.327),mask*ramp(line,line-.035,z))
    wash((.903,.575,.476),.44*dot(.043,13.853,.096,.012))
    wash((.265,.094,.071),.74*G(z-line,.009)*ramp(.222,.139,x))
    wash(skin,ramp(.467,.578,x))
    rgb+=rng.normal(0,.004,(*x.shape,1))
    for k in range(66):
        a=rng.uniform(.165,.464)*rng.choice([-1,1]);b=rng.uniform(14.214,14.341)
        i=int((a/1.6+.5)*1024);j=int((b-13.3)/2.4*1024)
        ix=np.s_[j-10:j+11,i-10:i+11]
        rgb[ix]*=1-.107*np.exp(-((x[ix]-abs(a))**2+(z[ix]-b)**2)/rng.uniform(.000024,.000091))[:,:,None]
    # Map the supplied face landmarks into the original mesh UVs. Keep the
    # eyelid opening clear of photographed iris pixels so the blink still works.
    ref=bpy.data.images.load(str(OUT.parent/'Photo Examples'/(NAME+'.jpeg')))
    photo=np.empty(864*1152*4,dtype='f')
    ref.pixels.foreach_get(photo)
    photo=photo.reshape(1152,864,4)[::-1,:,:3]
    bpy.data.images.remove(ref)
    xpix=431.5+(u-.5)*1.6*(65.7+2.7*G(z-14.53,.15))
    ypix=np.interp(z,[13.3,13.46,13.9,14.14,14.55,14.71,15.17,15.7],[266,257,234,219.1,195.3,184.7,154,124])
    i=xpix.astype(int);j=ypix.astype(int)
    sample=np.zeros_like(rgb)
    for di in [0,1]:
        for dj in [0,1]:
            sample+=photo[j+dj,i+di]*((1-abs(xpix-i-di))*(1-abs(ypix-j-dj)))[:,:,None]
    # Reduce directional lighting in the source and feather into the skin border.
    sample=.78*sample+.22*sample[:,::-1]
    sample+=np.array([.014,-.009,-.015])
    blendmask=ramp(.552,.413,x)*ramp(13.51,13.742,z)*ramp(15.135,14.91,z)
    eyes=G(x-.285,.139)*G(z-14.54,.049)
    wash(sample,blendmask*(.28+.255*G(z-14.698,.164)+.248*G(z-13.928,.112))*(1-ramp(.01,.104,eyes)))
    wash((.223,.128,.088),.64*ramp(.089,.159,x)*ramp(.523,.456,x)*G(z-(14.685+.052*np.sin((x-.108)*6.94)-.043*np.clip((x-.108)/.397,0,1)**5),.021))
    wash((.322,.171,.139),.55*G(z-low,.019)*ramp(.13,.226,x)*ramp(.438,.395,x))
    wash((.103,.051,.042),ramp(.116,.21,x)*ramp(.447,.384,x)*G(z-up,.018)*.87)
    wash(skin,ramp(.27,.395,x)*ramp(14.32,13.88,z))
    image_for(face,'Druid_Face_1K',rgb)
    u,v=np.meshgrid(np.arange(256,dtype='f')/256,np.arange(256,dtype='f')/256)
    x=(u-.5)*.4;z=(v-.5)*.4
    rgb=np.full((*x.shape,3),(.747,.681,.621),dtype='f')
    r=np.hypot(x,z)/.063
    wash((.392,.189,.151),.74*ramp(.076,.163,abs(x)))
    wash((.061,.067,.064),ramp(1.04,.908,r))
    theta=np.arctan2(z,x)
    wash((.355,.463,.453),ramp(.905,.713,r)*(.737-.331*np.sin(theta)+.081*np.sin(theta*46)+.122*np.cos(theta*77)))
    wash((.516,.321,.155),.63*G(r-.519,.147))
    wash((.022,.023,.022),ramp(.506,.397,r))
    wash((.056,.04,.033),.63*ramp(.006,.068,z))
    wash((1,1,.97),ramp(.014,.007,np.hypot(x+.021,z-.017))+.62*dot(.026,-.022,.006,.006))
    image_for(bpy.data.objects['Elf Eyes | skinned'],'Druid_Eyes_256',rgb)
portrait()

for part in parts.values():part.finish()
import bmesh
bm=bmesh.new()
bm.from_mesh(bpy.data.objects['Druid | Continuous travel trousers'].data)
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
assert len(bm.verts)-len(bm.edges)+len(bm.faces)==2
print('Closed trousers verified',len(bm.verts),'vertices',len(bm.edges),'edges',len(bm.faces),'faces')
bm.free()
bpy.context.view_layer.update()

def shoot():
    scene.render.engine='CYCLES'
    scene.cycles.samples=3 if draft else 9
    scene.cycles.max_bounces=3
    scene.cycles.use_denoising=True
    scene.render.resolution_percentage=100
    scene.world=bpy.data.worlds.new('Gallery')
    scene.world.color=(.149,.158,.159)
    cam=bpy.data.objects.new('Preview camera',bpy.data.cameras.new('Preview'))
    scene.collection.objects.link(cam);cam.data.type='ORTHO';scene.camera=cam
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    for label,p,w,size,color in [('Sun',(-2,-3,3.7),255,2.36,(1,.901,.772)),('Sky',(2,-2,1.8),110,2,(.81,.9,1)),('Rim',(.9,1.9,2.86),310,1.83,(1,.854,.633))]:
        light=bpy.data.lights.new(label,'AREA')
        light.energy=w;light.size=size;light.color=color
        ob=bpy.data.objects.new(label,light);scene.collection.objects.link(ob)
        ob.location=p;ob.rotation_euler=(V((0,0,1))-V(p)).to_track_quat('-Z','Y').to_euler()
    def shot(name,a,z,scale,w,h):
        cam.data.ortho_scale=scale
        vec=V((sin(a),-cos(a),-1.32 if name=='Review/Under' else .027))
        cam.location=V((0,-.036,z))+vec*5
        cam.rotation_euler=(-vec).to_track_quat('-Z','Y').to_euler()
        scene.render.resolution_x=w;scene.render.resolution_y=h
        scene.render.filepath=str(OUT/(name+'.png'))
        scene.render.image_settings.file_format='PNG'
        bpy.ops.render.render(write_still=True)
    if 'check' in sys.argv:
        shot('Review/Front',0,.74,1.883,492,708)
        for action,frame,angle in [('Running Jump',12,-1.18),('Sprinting',3,.89),('Sideways Right',11,3.23)]:
            ad=arm.animation_data_create();ad.action=bpy.data.actions[action];ad.action_slot=ad.action.slots[0]
            scene.frame_set(frame)
            shot('Review/Check '+action,angle,1.065 if action=='Running Jump' else .78,2.23,530,600)
    elif 'actions' in sys.argv:
        scene.cycles.samples=2
        for action,frame,angle in [('Idle',12,.1),('Sprinting',3,.89),('Running Jump',12,-1.18),('Sideways Left',7,0),('Sideways Right',11,3.23),('Standing Jump',16,.56),('Running',12,-.75),('Walk',6,3.54)]:
            ad=arm.animation_data_create();ad.action=bpy.data.actions[action];ad.action_slot=ad.action.slots[0]
            scene.frame_set(frame)
            shot('Review/Test '+action,angle,1.022 if action in ('Running Jump','Standing Jump') else .804,2.251,444,544)
    elif 'portrait' in sys.argv:
        shot('Review/Head',0,1.433,.41,544,566)
        shot('Review/Angle',.577,1.433,.432,512,536)
        face.data.shape_keys.key_blocks['Blink'].value=1
        shot('Review/Blink',.152,1.433,.432,430,444)
    elif 'coverage' in sys.argv:
        for ob in wardrobe.objects:
            if any(s in ob.name for s in ['skirt','belt','purse','satchel']):ob.hide_render=True
        shot('Review/Seat',3.14,.752,.742,430,520)
        shot('Review/Waist',0,.752,.742,430,520)
        for action,frame,angle in [('Walk',0,-.31),('Running',4,.5)]:
            ad=arm.animation_data_create();ad.action=bpy.data.actions[action];ad.action_slot=ad.action.slots[0]
            scene.frame_set(frame)
            shot('Review/Fit '+action,angle,.729,.864,470,528)
        ad.action=None
        for pb in arm.pose.bones:pb.matrix_basis=__import__('mathutils').Matrix.Identity(4)
        scene.frame_set(1)
        shot('Review/Under',0,.743,.709,446,480)
        shot('Review/Hair',.23,1.39,.558,468,494)
    elif draft:
        shot('Review/Front',0,.739,1.84,536,846)
        shot('Review/Side',1.25,.739,1.84,436,800)
        shot('Review/Rear',3.39,.739,1.84,520,800)
        shot('Review/Portrait',.22,1.217,.915,754,854)
        for action,frame,angle in [('Walk',0,.65),('Running',4,1.02),('Standing Jump',5,-.52)]:
            ad=arm.animation_data_create()
            ad.action=bpy.data.actions[action]
            ad.action_slot=ad.action.slots[0]
            scene.frame_set(frame)
            shot('Review/'+action,angle,.739,1.95,405,596)
    else:
        shot('Preview',0,.739,1.84,940,1440)
        shot('Portrait',.245,1.215,.918,1024,1230)
        shot('Back',3.49,.739,1.84,940,1440)
if draft:shoot()


def attach_clips(path):
    """Use the exact tested sample times, including fractional jump frames."""
    import json
    def read(file):
        b=file.read_bytes()
        n=struct.unpack_from('<I',b,12)[0]
        return json.loads(b[20:20+n]),bytearray(b[n+28:])
    original,data=read(OUT.parent/'Elven Woman'/'Elven_Woman.glb')
    target,buf=read(path)
    nodes={node['name']:i for i,node in enumerate(target['nodes'])}
    def remap(i):return nodes[original['nodes'][i]['name']]
    assert [remap(i) for i in original['skins'][0]['joints']]==target['skins'][0]['joints']
    for i in original['skins'][0]['joints']:
        for key in ('translation','rotation','scale'):
            assert original['nodes'][i].get(key)==target['nodes'][remap(i)].get(key)
    copied={};views={}
    def transfer(i):
        if i not in copied:
            ac=original['accessors'][i].copy()
            assert 'sparse' not in ac
            j=ac['bufferView']
            if j not in views:
                view=original['bufferViews'][j].copy()
                off=view.get('byteOffset',0)
                buf.extend(bytes(-len(buf)%4))
                view['byteOffset']=len(buf)
                buf.extend(data[off:off+view['byteLength']])
                views[j]=len(target['bufferViews'])
                target['bufferViews'].append(view)
            ac['bufferView']=views[j]
            copied[i]=len(target['accessors'])
            target['accessors'].append(ac)
        return copied[i]
    target['animations']=original['animations']
    for clip in target['animations']:
        for c in clip['channels']:
            t=c['target']
            t['node']=remap(t['node'])
        for sampler in clip['samplers']:
            for k in ('input','output'):sampler[k]=transfer(sampler[k])
    target['buffers'][0]['byteLength']=len(buf)
    buf.extend(bytes(-len(buf)%4))
    js=json.dumps(target,separators=(',',':')).encode('utf8')
    js+=b' '*(-len(js)%4)
    raw=struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON')+js+struct.pack('<I4s',len(buf),b'BIN\0')+buf
    path.write_bytes(raw)

def deliver():
    import json
    if len(arm.data.bones)!=263:raise RuntimeError('Template skeleton has changed')
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=arm
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            space=area.spaces.active
            space.shading.type='MATERIAL'
            space.overlay.show_overlays=False
            space.region_3d.view_rotation=V((-.18,1,-.035)).to_track_quat('-Z','Y')
            space.region_3d.view_distance=2.54
            space.region_3d.view_location=(0,-.035,.746)
            space.region_3d.view_perspective='ORTHO'
    used={n.image for o in scene.objects if o.type=='MESH' for m in o.data.materials if m and m.node_tree for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image}
    for im in list(bpy.data.images):
        if im not in used and im.type=='IMAGE':bpy.data.images.remove(im)
    for im in used:
        assert im.packed_file and Path(im.filepath).is_file(), im.name
    pref=bpy.context.preferences.filepaths
    original=pref.file_preview_type
    versions=pref.save_version
    try:
        pref.file_preview_type='NONE'
        pref.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(NAME+'.blend')))
    finally:
        pref.file_preview_type=original
        pref.save_version=versions
    # Apply only the coverage mask in the temporary export scene.
    bpy.context.view_layer.objects.active=body
    bpy.ops.object.modifier_move_to_index(modifier=mask.name,index=0)
    bpy.ops.object.modifier_apply(modifier=mask.name)
    bpy.data.objects.remove(toes,do_unlink=True)
    scene.frame_set(1)
    path=OUT/(NAME+'.glb')
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_skins=True,export_animations=False,export_morph=True,export_cameras=False,export_lights=False,export_apply=False)
    attach_clips(path)
    raw=path.read_bytes()
    data=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
    assert len(data['skins'][0]['joints'])==263
    assert len(data['animations'])==8
    assert len(data['images'])>=7 and all('bufferView' in im for im in data['images'])
    assert all('skin' in n for n in data['nodes'] if 'mesh' in n)
    print('GLB',len(data['meshes']),'meshes',sum(data['accessors'][p['indices']]['count']//3 for m in data['meshes'] for p in m['primitives']),'triangles',len(data['images']),'images')
    if 'model_only' not in sys.argv:shoot()
if not draft:deliver()

