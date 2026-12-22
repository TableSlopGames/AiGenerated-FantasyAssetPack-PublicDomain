import bpy, struct, json
from mathutils import Matrix,Vector,Quaternion
from pathlib import Path
base=Path(__file__).parent
raw=(base/'Elven_Woman.glb').read_bytes()
n=struct.unpack_from('<I',raw,12)[0]
g=json.loads(raw[20:20+n])
clips={a['name']:a for a in g['animations']}
assert len(g['images'])>=4 and all('bufferView' in im for im in g['images'])
assert len(g['skins'][0]['joints'])==263 and len(g['meshes'])==11
assert set(clips)=={'Standing Jump','Running Jump','Idle','Walk','Running','Sprinting','Sideways Left','Sideways Right'}
assert all(a.spaces.active.shading.type=='MATERIAL' for s in bpy.data.screens for a in s.areas if a.type=='VIEW_3D')
nodes=g['nodes']
parents={child:i for i,node in enumerate(nodes) for child in node.get('children',[])}
def samples(i):
    a=g['accessors'][i]
    v=g['bufferViews'][a['bufferView']]
    pos=n+28+v.get('byteOffset',0)+a.get('byteOffset',0)
    dim={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]
    stride=v.get('byteStride',4*dim)
    return [struct.unpack_from('<%df'%dim,raw,pos+j*stride) for j in range(a['count'])]
def verify_clip(label,count,rate=1):
    clip=clips[label]
    tracks={(c['target']['node'],c['target']['path']):samples(clip['samplers'][c['sampler']]['output']) for c in clip['channels'] if c['target']['path']!='weights'}
    def world(i,f):
        def read(prop,default):
            if (i,prop) in tracks:
                data=tracks[i,prop]
                return data[f] if len(data)==count else data[0]
            return nodes[i].get(prop,default)
        x,y,z,w=read('rotation',(0,0,0,1))
        local=Matrix.LocRotScale(Vector(read('translation',(0,0,0))),Quaternion((w,x,y,z)),Vector(read('scale',(1,1,1))))
        return world(parents[i],f)@local if i in parents else local
    arm=bpy.data.objects['Elven Woman Rig']
    arm.animation_data.action=bpy.data.actions[label]
    names=['DEF-foot.L','DEF-foot.R','DEF-hips','DEF-hand.L','DEF-hand.R']
    if label=='Walk':
        names+=['DEF-toe.L','DEF-toe.R','DEF-neck','DEF-head','DEF-chest-1',
                'DEF-shin.01.L','DEF-shin.01.R','DEF-upper_arm.L','DEF-upper_arm.R',
                'DEF-forearm.01.L','DEF-forearm.01.R','master','root']
        assert any(c['target']['path']=='weights' for c in clip['channels'])
        assert any(nodes[i]['name']=='equipment slot' for i,path in tracks)
        for (i,path),data in tracks.items():
            if nodes[i]['name']!='Footstep Marker':
                assert max(abs(x-y) for x,y in zip(data[0],data[-1]))<1e-4,(i,path)
            if nodes[i]['name'] in ('master','root'):
                assert all(v==data[0] for v in data)
        assert abs(max(g['accessors'][s['input']]['max'][0] for s in clip['samplers'])-26/24)<1e-6
        plants={}
    for f in range(count):
        bpy.context.scene.frame_set(int(f/rate),subframe=f/rate-int(f/rate))
        heights=[]
        for name in names:
            i=next(i for i,b in enumerate(nodes) if b.get('name')==name)
            pos=world(i,f).translation
            p=arm.matrix_world@arm.pose.bones[name].head
            assert (Vector((p.x,p.z,-p.y))-pos).length<.001,(f,name,p,pos)
            if label=='Walk' and name.startswith('DEF-foot'):
                step=(f+(13 if name.endswith('.R') else 0))%26
                if 3<=step<=10:
                    anchor=pos-Vector((0,0,-.054*step))
                    assert (anchor-plants.setdefault(name,anchor)).length<.0001
            heights.append(round(pos.y,3))
        print(f,heights)
    print('Verified',label,count,'samples')
verify_clip('Standing Jump',40,.58)
verify_clip('Running Jump',22,.70)
verify_clip('Walk',27)
marker=next(i for i,n in enumerate(nodes) if n.get('name')=='Footstep Marker')
assert marker in parents
for label,half,end in [('Walk',13,26),('Running',9,18),('Sprinting',6,12)]:
    clip=clips[label]
    match=[c for c in clip['channels'] if c['target']['node']==marker and c['target']['path']=='translation']
    assert len(match)==1,(label,match)
    sampler=clip['samplers'][match[0]['sampler']]
    assert sampler.get('interpolation')=='LINEAR',(label,sampler.get('interpolation'))
    times=[v[0] for v in samples(sampler['input'])]
    values=[v[0] for v in samples(sampler['output'])]
    assert abs(times[0])<1e-7 and abs(times[-1]-end/24)<1e-6
    at_left=min(range(len(times)),key=lambda i:abs(times[i]))
    assert abs(values[at_left]-.1)<1e-5,(label,values[at_left])
    crossings=[]
    for i in range(1,len(times)):
        if values[i-1]>=0 and values[i]<0:
            frac=values[i-1]/(values[i-1]-values[i])
            crossings.append(times[i-1]+frac*(times[i]-times[i-1]))
    assert len(crossings)==1 and abs(crossings[0]-half/24)<1e-6,(label,crossings)
    assert all(c['target']['node']!=marker or c['target']['path']=='translation'
               for c in clip['channels'])
    print('Marker crossing',label,'left at loop 0.000 s','right %.6f s'%crossings[0],'loop %.3f s'%(end/24))
