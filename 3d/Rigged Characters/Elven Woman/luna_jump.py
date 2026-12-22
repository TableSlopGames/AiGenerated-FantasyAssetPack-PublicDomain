# Standing poses use the original skeleton and the helpers in luna_motion.py.
# All distances are in the template's decimetres. The master and root stay fixed.
JUMP='Standing Jump'
TAKEOFF=5
LANDING=TAKEOFF+12
END=LANDING+22
# Frame, hip setback, hip lift, torso inclination, upper arm angle, elbow bend,
# support foot pitch, knee turnout. Angles are in degrees from the vertical.
beats=[
 (0,  0,0,0, -3,11,0,0),
 (1, .21,-.30,8, 5,14,0,.04),
 (2, .48,-.71,18, 10,18,0,.08),
 (3, .35,-.65,19,-17,22,0,.08),
 (4,-.03,-.15,15,-62,17,10,.05),
 # Preserve the original outgoing interpolation by sampling the flight
 # and recovery separately with the original pre-takeoff tangent.
 (5,-.37,.64,9,-101,10,32,.03)]
flight=[
 (21,-.14,-.26,18,-65,14,15,.05),
 (22,-.37,.64,9,-101,10,32,.03),
 (24,-.25,.64,3,-118,8,39,.02),
 (28,.00,.64,1,-100,8,24,.03),
 (31,.18,.64,4,-88,10,13,.04),
 (33,.20,.64,7,-84,10,19,.06),
 (34,.15,.64,9,-86,10,31,.08),
 (35,.25,-.38,13,-91,9,13,.10),
 (37,.89,-1.69,24,-99,8,0,.15),
 (39,1.30,-2.02,29,-94,8,0,.16),
 (42,1.14,-1.84,26,-87,9,0,.14),
 (45, .94,-1.53,22,-78,12,0,.13),
 (49, .41,-.60,11,-45,16,0,.08),
 (53, .045,-.08,1,0,12,0,.01),
 (56,0,0,0,-3,11,0,0)]
def sample_beats(f,beats=beats):
    for i,(a,b) in enumerate(zip(beats,beats[1:])):
        if f>b[0]:continue
        t=(f-a[0])/(b[0]-a[0])
        def slope(j,k):
            if j==0 or j==len(beats)-1:return 0
            p,q,r=beats[j-1:j+2]
            left=(q[k]-p[k])/(q[0]-p[0]);right=(r[k]-q[k])/(r[0]-q[0])
            return 0 if left*right<=0 else 2*left*right/(left+right)
        return [a[k]+(b[k]-a[k])*t*t*(3-2*t)+(b[0]-a[0])*t*(1-t)*((1-t)*slope(i,k)-t*slope(i+1,k)) for k in range(1,len(a))]

def stand_pose(f,jumping):
    pose=sample_beats(f-TAKEOFF+22,flight) if jumping and f>=TAKEOFF else sample_beats(f if jumping else 0)
    depth,rise,bend,swing,flex,pitch,open_knee=pose
    phase=0 if jumping else math.tau*f/192
    breath=.5-.5*math.cos(phase*2)
    airborne=TAKEOFF<f<LANDING and jumping
    if airborne:
        seconds=(f-TAKEOFF)/24
        rise+=.5*98.1*seconds*(.5-seconds)
    hip=Vector((0,-.385,8.5464))
    lift=tr((0,depth,.046+rise))
    pelvis=lift@around(hip,turn('X',-bend*.30))
    spine=lift@around(hip,turn('X',bend*.30))
    lean=bend-1.65+.38*breath
    chest=tr((.012*math.sin(phase),-.016*breath,.045*breath))@lift@around(hip,turn('X',bend*.78))@around(start('DEF-chest'),turn('X',lean-bend*.78))
    neck=chest@around(start('DEF-neck'),turn('X',-.47*bend+.68))
    head=neck@around(start('DEF-head'),turn('Z',1.2*math.sin(phase))@turn('X',-.23*bend+.97+.38*math.sin(2*phase)))
    goals={'hips':pelvis,'DEF-hips':pelvis,'spine':spine,'DEF-spine':spine,
           'chest':chest,'DEF-chest':chest,'chest-1':chest,'DEF-chest-1':chest,
           'DEF-spine-1':lift@around(hip,turn('X',bend*.78)), 'spine-1':lift@around(hip,turn('X',bend*.78)), 'neck':neck,'DEF-neck':neck,'head':head,'DEF-head':head}
    for side,s in [('.L',1),('.R',-1)]:
        def base(n):return start(n+side)
        def drive(delta,*names):
            for name in names:goals[name+side]=delta
        h,k,a=base('DEF-thigh'),base('DEF-shin.01'),base('DEF-foot')
        H=lift@h
        foot_center=Vector((s*1.065,a.y,a.z))
        toe_pivot=Vector((s*1.065,-1.91,-.945))
        A=around(toe_pivot,turn('X',pitch))@foot_center
        A.z-=.051*min(1,pitch/16)
        if airborne:
            # Rotate off both toes, soften the knees at the apex, then reach down.
            t=(f-TAKEOFF)/12
            lift_off=around(toe_pivot,turn('X',32))@foot_center
            touchdown=around(toe_pivot,turn('X',31))@foot_center
            A=lift_off.lerp(touchdown,t)
            arc=4*t*(1-t)
            A.y+=1.02*arc
            A.z+=3.066*arc-.051+.42*arc*arc
        L1=(k-h).length;L2=(a-k).length
        direction=(A-H).normalized()
        length=min((A-H).length,L1+L2-.008)
        A=H+direction*length
        pole=Vector((s*(.025+open_knee),-1,0))
        pole=(pole-direction*pole.dot(direction)).normalized()
        along=(L1*L1-L2*L2+length*length)/(2*length)
        K=H+direction*along+math.sqrt(max(0,L1*L1-along*along))*pole
        thigh=tr(H)@align(k-h,K-H)@tr(-h)
        shin=tr(K)@align(a-k,A-K)@tr(-k)
        foot=tr(A)@turn('X',pitch)@tr(-a)
        drive(thigh,'thigh','DEF-thigh')
        drive(shin,'shin','DEF-shin.01')
        drive(foot,'foot','DEF-foot','toe','DEF-toe')
        sh,e,w=base('DEF-upper_arm'),base('DEF-forearm.01'),base('DEF-hand')
        # Control the arm in world space so that the hands pass behind the hips
        # and stay level in front during the landing, independent of trunk lean.
        power=min(1,abs(swing+3)/75)
        angle=swing+.45*math.sin(phase*2)
        R=turn('X',angle)@turn('Y',s*(26-2*power))
        shoulder=chest@sh+Vector((s*.166,0,.13*power))
        upper=tr(shoulder)@R@tr(-sh)
        axis=(turn('X',angle-flex)@Vector((-s*(.115-.045*power),0,-1))).normalized()
        L=align(R.to_3x3()@(w-e),axis)@R
        lower=tr(upper@e)@L@tr(-e)
        palm=base('DEF-f_middle.01')-w
        hand=lower@around(w,align(palm,(w-e).normalized()+Vector((-.045*s,0,0))))
        drive(upper,'upper_arm','DEF-upper_arm')
        drive(lower,'forearm','DEF-forearm.01')
        drive(hand,'hand','DEF-hand')
        drive(chest@around(Vector((0,0,9.55)),turn('Y',-s*5)),'DEF-lat_dorsi')
        drive(chest@around(sh,turn('X',(angle-lean)*.38)@turn('Y',s*14)),'DEF-deltoid')
        for bone in bones:
            n=bone.name
            if not n.endswith(side):continue
            if n.startswith(('DEF-palm','DEF-thumb')):goals[n]=hand
            if n.startswith('DEF-f_'):
                knuckle=base(n.split('.')[0]+'.01')
                goals[n]=hand@around(knuckle,turn('Y',s*(12-9*power)))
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
            pb.keyframe_insert(prop,frame=f,group=b.name)

def new_action(owner,name):
    assign(owner,None)
    old=bpy.data.actions.get(name)
    if old:bpy.data.actions.remove(old)
    act=bpy.data.actions.new(name)
    act.use_fake_user=True
    owner.animation_data.action=act
    return act

def standing_actions():
    actions=[(JUMP,END,1)]
    if not bpy.data.actions.get('Idle'):actions.insert(0,('Idle',192,6))
    for name,n,step in actions:
        act=new_action(arm,name)
        for pb in arm.pose.bones:pb.matrix_basis=I
        for f in range(0,n+1,step):stand_pose(f,name==JUMP)
        act.use_cyclic=name=='Idle'
        act.use_frame_range=True;act.frame_start=0;act.frame_end=n
    new_action(keys,JUMP+'_Eyes')
    for f,w in [(0,0),(LANDING,0),(LANDING+2,.8),(LANDING+3,1),(LANDING+6,0),(END,0)]:
        blink=keys.key_blocks['Blink'];blink.value=w;blink.keyframe_insert('value',frame=f)
    scene.frame_set(0)
    original=slot.matrix_basis.copy()
    new_action(slot,JUMP+'_Slot')
    for f in (0,END):
        slot.matrix_basis=original
        slot.keyframe_insert('rotation_quaternion',frame=f)
    assign(arm,bpy.data.actions['Idle'])
    assign(slot,bpy.data.actions['Idle_Slot'])
    assign(keys,bpy.data.actions['Idle_Blink'])
    scene.frame_set(0)
if (not all(bpy.data.actions.get(n) for n in [JUMP,JUMP+'_Eyes',JUMP+'_Slot'])
        or bpy.data.actions[JUMP].frame_range[1]!=END):
    standing_actions()
