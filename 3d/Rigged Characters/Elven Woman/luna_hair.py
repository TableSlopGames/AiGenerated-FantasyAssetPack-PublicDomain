# Standalone accessories use socket coordinates. The character socket already
# supplies the scene scale. Each style has one mesh and one packed color map.
styles=[]
socket['purpose']='Attach one hairstyle here at its authored local transform.'
hair_dir=os.path.join(OUT,'Hair')
os.makedirs(hair_dir,exist_ok=True)
collection=bpy.data.collections.new('Luna | interchangeable hair')
bpy.context.scene.collection.children.link(collection)
metal=plain_mat('Hair | antique brass',(.63,.318,.076),.32)
metal.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.57
band=plain_mat('Hair | green velvet',(.018,.127,.096),.7)
def make_style(label,tint,variant):
    N=512
    t=(np.arange(N,dtype='f')+.5)/N
    u,v=np.meshgrid(t,t)
    a=2*math.pi*(u+.012*np.sin(7*v+u*12)+.006*np.sin(15*v+u*9))
    shade=(.83+.145*np.cos(8*a)+.076*np.sin(17*a)+.047*np.cos(38*a)+.034*np.sin(83*a)+.025*np.cos(136*a))
    shade*=.72+.38*np.exp(-((v-.47)/.32)**2)+.17*np.exp(-((v-.43+.035*np.cos(a*3))/.09)**2)
    c=np.ones((N,N,4),dtype='f')
    c[:,:,:3]=np.clip(shade[:,:,None]*tint,0,1)
    im=bpy.data.images.new(label+' | painted locks',width=N,height=N,alpha=False)
    im.pixels.foreach_set(c.ravel())
    im.filepath_raw=os.path.join(hair_dir,label+'.png')
    im.file_format='PNG';im.save();im.pack()
    mat=plain_mat(label,tint,.72)
    nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage');tex.image=im
    mat.node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    verts=[];faces=[];maps=[];slots=[]
    def join(rings,repeat=1,slot=0,caps=True):
        m=len(rings[0]);start=len(verts)
        for row in rings:verts.extend(row)
        for j in range(len(rings)-1):
            a=start+m*j
            for i in range(m):
                k=(i+1)%m
                faces.append((a+i,a+k,a+k+m,a+i+m))
                maps.append([(p*repeat/m,q/(len(rings)-1)) for p,q in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))])
                slots.append(slot)
        if caps:
            for first in (True,False):
                ix=start if first else len(verts)-m
                faces.append(tuple(ix+i for i in (reversed(range(m)) if first else range(m))))
                maps.append([(.5,.5)]*m);slots.append(slot)
    # The hairline recedes behind each ear before dropping to the nape.
    def dome(a,f):
        end=1.12+.43*(1-math.cos(a))+.13*math.sin(a)**2+.05*math.cos(4*a)
        angle=f*end
        amp=math.sin(angle)*(1+.014*math.cos(16*a+f*1.7))
        return Vector((.782*amp*math.sin(a),-.328-1.075*amp*math.cos(a),14.532+1.177*math.cos(angle)))
    rings=[[dome(math.tau*i/48,1-j*.0999) for i in range(48)] for j in range(11)]
    # Roll the hairline inward so no flat cap cuts across the forehead.
    rings.insert(0,[Vector((p.x*.895,(p.y+.328)*.893-.328,p.z+.021)) for p in rings[0]])
    join(rings,6,caps=False)
    def lock(path,axis=(1,0,0),ratio=.53,slot=0,steps=3,sides=8):
        points=[Vector(p) for p in path]
        if slot==0 and points[0].z>15.2:
            root=points[0].copy()
            root.xyz=root.xyz.lerp(Vector((0,-.33,15.21)),.56)
            root.w*=.6
            points.insert(0,root)
        smooth=[]
        for j in range(len(points)-1):
            a,b,c,d=points[max(0,j-1)],points[j],points[j+1],points[min(j+2,len(points)-1)]
            for i in range(steps):
                t=i/steps
                smooth.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
        smooth.append(points[-1])
        rows=[];wide=Vector(axis)
        for i,p in enumerate(smooth):
            tangent=(smooth[min(i+1,len(smooth)-1)].xyz-smooth[max(0,i-1)].xyz).normalized()
            thin=tangent.cross(wide).normalized();wide=thin.cross(tangent).normalized()
            rows.append([p.xyz+max(.003,p.w)*(wide*math.cos(math.tau*k/sides)+thin*ratio*math.sin(math.tau*k/sides)) for k in range(sides)])
        join(rows,1,slot)
    # Side locks taper in front of the ear roots.
    for s in (-1,1):
        lock([(.31*s,-.87,15.46,.145),(.574*s,-.929,15.14,.166),(.638*s,-.89,14.75,.115),(.63*s,-.773,14.42,.078),(.591*s,-.805,14.12-.20*(variant==0),.006)],(.55*s,.835,0),.66)
    if variant==0:
        # Swept fringe and graduated bob. The side panels sit behind the ears.
        for i in range(-6,7):
            a=math.pi+i*.294
            pts=[]
            for f,r in [(.155,.064),(.43,.157),(.72,.195),(.94,.211)]:
                p=dome(a+.16*(1-f),f)
                pts.append((p.x*1.006,p.y,p.z,r))
            # Carry each lock smoothly past the lower edge of the scalp.
            if abs(i)<=4:
                pts[-1]=(p.x,p.y+.103,p.z+.065,.223)
            x,y,z,r=pts[-1]
            pts.extend([(x*1.05,y+.115,13.85,.184),(x*1.04,y+.114,13.53+.05*math.sin(i*2),.137),(x*.87,y-.085,13.36+.12*math.cos(i*2.1),.006)])
            lock(pts,(math.cos(a),math.sin(a),0),.58)
        for i in range(4):
            lock([(-.38,-.67,15.45,.115),(-.229,-1.129,15.312+.046*i,.157),(.072,-1.256,15.034+.077*i,.137),(.386,-1.173,14.855+.083*i,.089),(.60,-.962,14.65+.105*i,.005)],(0,-.65,.76),.69)
    elif variant==1:
        # Woven high knot with a brass and velvet wrap.
        lock([(0,.102,15.35,.30),(0,.225,15.57,.385),(0,.276,15.79,.421),(0,.3,15.98,.32),(0,.3,16.07,.045)],ratio=.91,sides=20)
        for i in range(8):
            a=i*math.tau/8
            lock([(r*math.cos(a+z),.267+r*math.sin(a+z),15.514+z,.134 if z<.48 else .054) for z,r in [(0,.24),(.19,.37),(.37,.347),(.5,.15),(.57,.036)]],(-math.sin(a),math.cos(a),0),.79)
        for z,r,h,slot in [(15.585,.477,.086,2),(15.65,.509,.018,1),(15.523,.464,.016,1)]:
            lock([(0,.215,z-h,r-.022),(0,.231,z,r),(0,.247,z+h,r+.013)],ratio=.93,slot=slot,sides=24,steps=1)
        for s in (-1,1):
            lock([(.073*s,-.77,15.563,.125),(.21*s,-1.119,15.295,.152),(.467*s,-1.115,15.059,.124),(.638*s,-.933,14.826,.085),(.66*s,-.857,14.449,.014)],(.79*s,.61,0),.69)
    else:
        # Three alternating sections form a low, bound braid.
        for i in range(3):
            pts=[]
            for j in range(27):
                f=j/26;phi=i*math.tau/3+f*math.tau*3
                pts.append((.17*math.sin(phi)*(1-.51*f),.628+.224*math.sin(math.pi*f)+.265*f**3+.101*math.sin(2*phi)*(1-.52*f),14.57-f*2.28,.186-.091*f))
            lock(pts,(1,0,0),.89,steps=2)
        lock([(0,.889,12.4,.147),(0,.89,12.28,.159),(0,.896,12.05,.186),(0,.94,11.78,.025)],ratio=.73)
        for z,r,h,slot in [(12.348,.185,.079,2),(12.418,.188,.017,1),(12.282,.177,.015,1)]:
            lock([(0,.89,z+h,r),(0,.89,z-h,r)],ratio=.89,slot=slot,sides=12)
        for s in (-1,1):
            for i in range(3):
                lock([(.112*s,-.69,15.57,.126),(.365*s,-.949,15.37-.045*i,.132),(.647*s,-.836,15.17-.089*i,.114),(.739*s,-.342,15.014-.103*i,.092),(.659*s,.267,14.89-.105*i,.103),(.461*s,.58,14.77-.11*i,.114),(.213*s,.716,14.59-.093*i,.098),(.06*s,.598,14.47-.084*i,.022)],(.84*s,0,.55),.64)
    me=bpy.data.meshes.new(label)
    me.from_pydata([Vector(p)-Vector((0,0,15.55)) for p in verts],[],faces);me.update()
    for m in (mat,metal,band):me.materials.append(m)
    uv=me.uv_layers.new(name='UVMap')
    for poly,coords,idx in zip(me.polygons,maps,slots):
        poly.use_smooth=True;poly.material_index=idx
        for li,point in zip(poly.loop_indices,coords):uv.data[li].uv=point
    ob=bpy.data.objects.new(label,me);collection.objects.link(ob)
    active_only(ob)
    bpy.ops.export_scene.gltf(filepath=os.path.join(hair_dir,label+'.glb'),export_format='GLB',use_selection=True,export_animations=False)
    ob.parent=socket;ob.matrix_parent_inverse=Matrix.Identity(4)
    ob.hide_set(True);ob.hide_render=True
    styles.append(ob)
for idx,(name,col) in enumerate([('Copper_Bob',(.39,.114,.046)),('Midnight_Knot',(.052,.035,.067)),('Honey_Braid',(.6,.337,.127))]):
    make_style(name,col,idx)
