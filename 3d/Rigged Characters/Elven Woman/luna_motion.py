# Build Luna's in-place actions. Also used by build_elf.py.
import bpy, math, os
FOOTSTEP_BASELINE=None
from mathutils import Matrix, Vector
OUT=os.path.dirname(os.path.abspath(__file__))
scene=bpy.context.scene
arm=bpy.data.objects['Elven Woman Rig']
slot=bpy.data.objects['equipment slot']
keys=bpy.data.objects['Luna_Face'].data.shape_keys
bones=arm.data.bones
I=Matrix.Identity(4)
def tr(p): return Matrix.Translation(p)
def turn(axis,a): return Matrix.Rotation(math.radians(a),4,axis)
def around(p,r): return tr(p)@r@tr(-p)
def align(a,b): return a.rotation_difference(b).to_matrix().to_4x4()
def start(name):return bones[name].head_local.copy()

# Samples in template units at 24 fps. Each row gives ankle depth and height,
# shoe pitch and toe pitch. The forefoot rolls about the ball at push-off.
run=[
 (-2.65,-.254,-5,-5),(-1.32,-.23,0,0),(.01,-.23,0,0),
 (1.32,-.10,7,0),(2.52,.192,25,4),(3.57,.55,50,25),
 (4.39,1.06,65,55),(4.64,1.78,74,74),(4.28,2.60,75,75),
 (3.55,3.12,71,71),(2.54,3.20,64,64),(1.36,2.95,54,54),
 (.03,2.53,42,42),(-1.35,2.09,28,28),(-2.66,1.67,13,13),
 (-3.61,1.17,0,0),(-4.01,.58,-9,-9),(-3.65,.04,-10,-10)]
sprint=[
 (-2.4,-.123,6,0),(.43,-.14,5,0),(3.06,.157,24,0),
 (5.24,.69,55,43),(6.08,1.85,70,70),(5.41,3.55,81,81),
 (3.64,4.60,74,74),(1.54,4.86,61,61),(-.65,4.25,42,42),
 (-2.81,3.19,19,19),(-4.55,1.88,1,1),(-4.46,.56,-7,-7)]
def stride(frame,fast,jump=None,key=None,lateral=0):
    track=sprint if fast else run
    n=len(track);f=frame%n
    phase=math.tau*f/n
    swing=math.cos(phase+.68)
    # Compress on landing, then extend through the flight phase.
    spring=math.cos(phase*2-(1.04 if fast else 1.50))
    shift=(.09 if fast else .125)*math.cos(phase-.48)
    rise=(-.33-.35*spring) if fast else (-.55-.407*spring)
    if jump:
        lean_jump,yaw_jump,pump_jump,*targets=sample_beats(jump,hurdle)
        swing=pump_jump
        shift=.08*swing
        if 3<=jump<=15:
            t=(jump-3)/12
            rise=.12-.63*t+12.2625*t*(1-t)
        elif jump<3:rise=[0,-.93,-.69][jump]
        elif jump==16:rise=-.94
    if lateral:
        n=16
        f=frame%n
        phase=math.tau*f/n
        swing=lateral*(.38+.24*math.sin(phase))
        shift=lateral*.23*math.cos(phase-.48)
        rise=-.94-.28*math.cos(2*phase-1.21)
    hip=Vector((0,-.38,8.55))
    lift=tr((shift,0,rise))
    pelvis=lift@around(hip,turn('Z',-(9 if fast else 6)*swing)@turn('Y',-2*math.cos(phase-.55)))
    lean=(11 if fast else 6)+1.15*math.sin(2*phase)
    yaw=(10 if fast else 7)*math.cos(phase+.48)
    if jump:lean,yaw=lean_jump,yaw_jump
    chest=lift@around(hip,turn('X',lean)@turn('Y',1.3*math.cos(phase-.28))@turn('Z',yaw))
    spine=lift@around(hip,turn('X',lean*.58)@turn('Z',yaw*.24))
    head=chest@around(start('DEF-neck'),turn('Z',-yaw*.8)@turn('X',-lean*.78)@turn('Y',-math.cos(phase)))
    if lateral:
        lean=8+1.1*math.cos(2*phase-.7)
        yaw=lateral*(3.5*math.sin(phase-.4)-2)
        bank=lateral*(3+2.3*math.cos(phase+.28))
        chest=lift@around(hip,turn('Y',bank)@turn('X',lean)@turn('Z',yaw))
        spine=lift@around(hip,turn('Y',bank*.5)@turn('X',lean*.56))
        head=chest@around(start('DEF-neck'),turn('Z',-yaw*.8)@turn('X',-lean*.8)@turn('Y',-bank*.77))
    goals={'hips':pelvis,'DEF-hips':pelvis,'spine':spine,'DEF-spine':spine,
           'chest':chest,'DEF-chest':chest,'chest-1':chest,'DEF-chest-1':chest,
           'neck':head,'DEF-neck':head,'head':head,'DEF-head':head}
    for side,s in [('.L',1),('.R',-1)]:
        def base(key):return start(key+side)
        def drive(delta,*names):
            for name in names:goals[name+side]=delta
        h,k,a=base('DEF-thigh'),base('DEF-shin.01'),base('DEF-foot')
        j=(f+(0 if s==1 else n//2))%n
        y,z,pitch,toe=track[j]
        H=pelvis@h
        A=Vector((s*(.46+.35*(1-math.cos(math.tau*j/n-1.1))),y,z))
        if jump:
            x,y,z,pitch,toe=targets[:5] if s==1 else targets[5:10]
            A=Vector((s*x,y,z))
        if lateral:
            A,pitch=lateral_foot(f,s,lateral)
            toe=pitch
        d=A-H; length=d.length; d.normalize()
        # Solve the knee in its own sagittal plane, preserving both bone lengths.
        l1=(k-h).length;l2=(a-k).length
        length=min(length,l1+l2-.016)
        A=H+d*length
        pole=Vector((s*.055+(targets[-1] if jump and s==1 else 0),-1,0))
        if lateral:pole.x=s*.22+lateral*.055
        pole=(pole-d*pole.dot(d)).normalized()
        along=(l1*l1-l2*l2+length*length)/(2*length)
        K=H+along*d+math.sqrt(max(0,l1*l1-along*along))*pole
        thigh=tr(H)@align(k-h,K-H)@tr(-h)
        shin=tr(K)@align(a-k,A-K)@tr(-k)
        foot=tr(A)@turn('X',pitch)@tr(-a)
        toes=foot@around(base('DEF-toe'),turn('X',toe-pitch))
        drive(thigh,'thigh','DEF-thigh')
        drive(shin,'shin','DEF-shin.01')
        drive(foot,'foot','DEF-foot')
        drive(toes,'toe','DEF-toe')
        # Pump the opposite arm. Unfold the elbow on the return swing.
        sh,e,w=base('DEF-upper_arm'),base('DEF-forearm.01'),base('DEF-hand')
        pump=s*math.cos(phase+.63)
        if jump:pump=s*pump_jump
        angle=(14+51*pump if fast else 12+30*pump)-lean
        fore=( -74+70*pump if fast else -78+39*pump )-lean
        spread=0
        if jump:
            power=math.sin(math.pi*(jump-1)/16)**2
            spread=power*(16 if s==1 else 32)
            angle-=power*(37 if s==1 else 9)
            fore+=power*(36 if s==1 else 7)
        if lateral:
            pump=s*lateral*math.cos(phase-.54)
            angle=2+17*pump-lean
            fore=-62+21*pump-lean
            spread=10+5*math.sin(phase+.36)+s*lateral*3
        R=turn('X',angle)@turn('Y',s*(27-spread))
        upper=chest@tr((.17*s,0,0))@around(sh,R)
        axis=(turn('X',fore)@Vector((s*(-.215+.21*pump),0,-1))).normalized()
        L=align(R.to_3x3()@(w-e),axis)@R
        lower=tr(upper@e)@chest.to_3x3().to_4x4()@L@tr(-e)
        palm=base('DEF-f_middle.01')-w
        hand=lower@around(w,align(palm,(w-e).normalized()+Vector((-.07*s,0,0))))
        drive(upper,'upper_arm','DEF-upper_arm')
        drive(lower,'forearm','DEF-forearm.01')
        drive(hand,'hand','DEF-hand')
        drive(chest@around(Vector((0,0,9.55)),turn('Y',-s*5)),'DEF-lat_dorsi')
        drive(chest@around(sh,turn('X',angle*.38)@turn('Y',s*14)),'DEF-deltoid')
        for b in bones:
            if not b.name.endswith(side): continue
            if b.name.startswith(('DEF-palm','DEF-thumb')):goals[b.name]=hand
            if b.name.startswith('DEF-f_'):
                digit=b.name.split('.')[0]
                delta=hand
                for m in range(1,int(b.name.split('.')[1])+1):
                    delta=delta@around(base(digit+'.0'+str(m)),turn('Y',s*(31 if m==1 else 29)))
                goals[b.name]=delta
    key_pose(goals,frame if key is None else key)

def key_pose(goals,frame):
    done={}
    for b in bones:
        parent=done.get(b.parent.name if b.parent else '',I)
        done[b.name]=goals.get(b.name,parent)
        if b.name not in goals:continue
        pb=arm.pose.bones[b.name]
        old=pb.rotation_quaternion.copy()
        pb.matrix_basis=b.matrix_local.inverted()@parent.inverted()@done[b.name]@b.matrix_local
        if old.dot(pb.rotation_quaternion)<0:pb.rotation_quaternion.negate()
        for prop in ['rotation_quaternion','location']:
            pb.keyframe_insert(prop,frame=frame,group=b.name)

def assign(obj,action):
    obj.animation_data.action=action
    if action:obj.animation_data.action_slot=action.slots[0]

def make_actions():
    slot.animation_data_create()
    original=slot.matrix_basis.copy()
    arm.animation_data_create()
    scene.frame_set(0)
    slot.rotation_mode='QUATERNION'
    for name,count in [('Idle',192),('Running',18),('Sprinting',12)]:
        for f in range(count+1):
            angle=0 if name=='Idle' else 7.0-3.3*math.cos(math.tau*f/count+.26)
            slot.matrix_basis=original@turn('Y',-angle)
            if f in (0,count) or name!='Idle':
                slot.keyframe_insert('rotation_quaternion',frame=f)
        slot.animation_data.action.name=name+'_Slot'
        slot.animation_data.action.use_fake_user=True
        assign(slot,None)
    slot.matrix_basis=original
    assign(slot,bpy.data.actions['Idle_Slot'])
    for name,count in [('Running',18),('Sprinting',12)]:
        assign(keys,None)
        for f in [0,count]:
            keys.key_blocks['Blink'].value=0
            keys.key_blocks['Blink'].keyframe_insert('value',frame=f)
        keys.animation_data.action.name=name+'_Eyes'
        keys.animation_data.action.use_fake_user=True
    assign(keys,bpy.data.actions['Idle_Blink'])
    assign(arm,None)
    for name,track in [('Running',run),('Sprinting',sprint)]:
        old=bpy.data.actions.get(name)
        if old:bpy.data.actions.remove(old)
        for pb in arm.pose.bones:pb.matrix_basis=I
        for f in range(len(track)+1): stride(f,track is sprint)
        act=arm.animation_data.action
        act.name=name;act.use_fake_user=True
        act.use_cyclic=True
        act.use_frame_range=True;act.frame_start=0;act.frame_end=len(track)
        assign(arm,None)
    for pb in arm.pose.bones:pb.matrix_basis=I
    scene.frame_set(0)

def export_clips():
    global FOOTSTEP_BASELINE
    # Matching NLA track names merge Idle and its facial channel.
    items=[(arm,'Idle','Idle'),(keys,'Idle_Blink','Idle'),(arm,'Running','Running'),(arm,'Sprinting','Sprinting')]
    items.extend((slot,label+'_Slot',label) for label in ['Idle','Running','Sprinting'])
    items.extend((keys,label+'_Eyes',label) for label in ['Running','Sprinting'])
    items.extend([(arm,JUMP,JUMP),(keys,JUMP+'_Eyes',JUMP),(slot,JUMP+'_Slot',JUMP)])
    items.extend([(arm,RJ,RJ),(keys,RJ+'_Eyes',RJ),(slot,RJ+'_Slot',RJ)])
    for label in (*SIDEWAYS,WALK):
        items.extend([(arm,label,label),(keys,label+'_Eyes',label),(slot,label+'_Slot',label)])
    items.extend((marker,label+'_Footstep Marker',label) for label in FOOTSTEP_CLIPS)
    tracks=[]
    for obj in (keys,arm,slot,marker):
        assign(obj,None)
    for pb in arm.pose.bones:pb.matrix_basis=I
    keys.key_blocks['Blink'].value=0
    for ob,name,label in items:
        track=ob.animation_data.nla_tracks.new();track.name=label
        strip=track.strips.new(name,0,bpy.data.actions[name])
        tracks.append((ob,track))
    bpy.ops.object.select_all(action='DESELECT')
    for ob in scene.objects:
        if ob==arm or ob.parent==arm or ob==arm.parent or ob==marker:ob.select_set(True)
    bpy.context.view_layer.objects.active=arm
    path=os.path.join(OUT,'Elven_Woman.glb')
    FOOTSTEP_BASELINE=open(path,'rb').read() if os.path.isfile(path) else None
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,export_apply=False,export_yup=True,export_animations=True,export_animation_mode='NLA_TRACKS',export_optimize_animation_keep_anim_object=True,export_morph=True,export_force_sampling=True,export_frame_range=True)
    for ob,track in tracks:ob.animation_data.nla_tracks.remove(track)
    assign(slot,bpy.data.actions['Idle_Slot']);assign(arm,bpy.data.actions['Idle']);assign(keys,bpy.data.actions['Idle_Blink'])
    assign(marker,None);marker.location=(0,0,0)
    scene.frame_set(0)
    bpy.ops.object.select_all(action='DESELECT')
    import json,struct
    data=open(path,'rb').read()
    gltf=json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
    clips={a['name']:a for a in gltf['animations']}
    print('EXPORT',[(name,len(a['channels']),max(gltf['accessors'][s['input']]['max'][0] for s in a['samplers'])) for name,a in clips.items()])
    assert set(clips)=={'Idle','Running','Sprinting',JUMP,RJ,*SIDEWAYS,WALK}
    assert any(c['target']['path']=='weights' for c in clips['Idle']['channels'])
    assert len(gltf['meshes'])==11 and len(gltf['skins'][0]['joints'])==263

if not all(bpy.data.actions.get(n) for n in ['Running','Sprinting']):
    make_actions()
jump_file=os.path.join(OUT,'luna_jump.py')
exec(compile(open(jump_file,encoding='utf8').read(),jump_file,'exec'))
running_file=os.path.join(OUT,'luna_running_jump.py')
exec(compile(open(running_file,encoding='utf8').read(),running_file,'exec'))
side_file=os.path.join(OUT,'luna_sideways.py')
exec(compile(open(side_file,encoding='utf8').read(),side_file,'exec'))
walk_file=os.path.join(OUT,'luna_walk.py')
exec(compile(open(walk_file,encoding='utf8').read(),walk_file,'exec'))
footsteps_file=os.path.join(OUT,'luna_footsteps.py')
exec(compile(open(footsteps_file,encoding='utf8').read(),footsteps_file,'exec'))
if not globals().get('PREVIEW_ONLY',False):
    export_clips()
    timing_file=os.path.join(OUT,'jump_timing.py')
    exec(compile(open(timing_file,encoding='utf8').read(),timing_file,'exec'))
    apply_jump_timing(os.path.join(OUT,'Elven_Woman.glb'))
    set_footstep_marker_step_interpolation(os.path.join(OUT,'Elven_Woman.glb'),FOOTSTEP_BASELINE)
    if 'preview_equipment' in globals():preview_equipment()
    bpy.context.view_layer.objects.active=bpy.data.objects['Elf Body | skinned']
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.shading.type='MATERIAL'
    # Skip the disk thumbnail cache during this save. Material Preview is independent.
    previous_preview = bpy.context.preferences.filepaths.file_preview_type
    try:
        bpy.context.preferences.filepaths.file_preview_type = 'NONE'
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'Elven_Woman.blend'))
    finally:
        bpy.context.preferences.filepaths.file_preview_type = previous_preview
