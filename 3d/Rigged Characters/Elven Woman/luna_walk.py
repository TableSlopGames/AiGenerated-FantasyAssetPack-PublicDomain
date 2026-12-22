# Walk from Slowed Walk Cycle.mp4, steady steps around 11.5 to 15.8 s.
# One left and one right step. Distances in the rig's local decimeters.
WALK='Walk'
WALK_FRAMES=26
WALK_TRAVEL=.54

def walk_foot(j,s,a,ball):
    # Track the moving floor. Roll over the heel, sole, ball and toes in turn.
    flat=Vector((s*.47,-3.77+WALK_TRAVEL*j,a.z))
    if j<3:
        pitch=(-16,-9,-2)[j]
        heel=flat+Vector((0,.31,-.677))
        A=around(heel,turn('X',pitch))@flat
        # Correct for the curved heel on the skinned sole.
        A.z-=(.037,.045,.043)[j]
        toe=pitch
    elif j<=15:
        pitch=(0,0,0,0,0,0,0,0,1,4,12,27,48)[j-3]
        toe=max(0,pitch-30)
        ball_center=flat+ball-a
        pivot=flat+Vector((0,-1.41,-.713))
        A=around(pivot,turn('X',toe))@around(ball_center,turn('X',pitch-toe))@flat
        if j==15:A.z+=.015
    else:
        # Swing ankle depth, height and the two absolute foot angles.
        y,z,pitch,toe=[
            (3.37, .86,60,44),(2.84,1.13,62,58),
            (1.96,1.12,55,55),(.83,.88,42,42),
            (-.29,.56,28,28),(-1.43,.26,15,15),
            (-2.50,.04,3,3),(-3.26,-.02,-7,-7),
            (-3.68,-.04,-14,-14),(-3.75,-.10,-18,-18)
        ][j-16]
        A=Vector((s*(.47+.24*math.sin(math.pi*(j-15)/11)**2),y,z))
    return A,pitch,toe

def walk_pose(f):
    t=math.tau*(f%WALK_FRAMES)/WALK_FRAMES
    shift=.38*math.sin(t+.08)
    roll=4.6*math.sin(t+.62)
    # Lowest just after loading, highest as the free foot passes.
    rise=[-.535,-.575,-.54,-.43,-.30,-.18,-.105,-.074,-.085,-.14,-.235,-.35,-.455][f%13]
    hip=Vector((0,-.385,8.5464))
    lift=tr((shift,.035*math.sin(2*t-.45),rise))
    twist=math.cos(t+.15)
    pelvis=lift@around(hip,turn('Z',-7.2*twist)@turn('Y',-roll))
    # Ease the lateral shift up the spine while the shoulder line counters the hips.
    yaw=5.8*math.cos(t-.08)
    bank=2.35*math.sin(t+.37)
    lean=1.7+.65*math.sin(2*t-.7)
    spine=tr((-.13*shift,0,0))@lift@around(hip,turn('Y',-roll*.45)@turn('Z',-2.4*twist))
    ribs=tr((-.19*shift,0,0))@spine@around(start('DEF-spine-1'),turn('Y',roll*.45)@turn('Z',2.4*twist+yaw*.38)@turn('X',lean))
    chest=tr((-.20*shift,0,0))@ribs@around(start('DEF-chest'),turn('Y',bank)@turn('Z',yaw*.62))
    neck=chest@around(start('DEF-neck'),turn('Z',-yaw*.54)@turn('Y',-bank*.86)@turn('X',-lean*.55))
    head=neck@around(start('DEF-head'),turn('Z',-yaw*.36)@turn('Y',-bank*.32)@turn('X',-lean*.45+.48*math.sin(2*t-.9)))
    goals={}
    def pair(name,delta):
        goals[name]=goals['DEF-'+name]=delta
    for name,delta in [('hips',pelvis),('spine',spine),('spine-1',ribs),
                       ('chest',chest),('chest-1',chest),('neck',neck),('head',head)]:
        pair(name,delta)
    for side,s in [('.L',1),('.R',-1)]:
        def base(name):return start('DEF-'+name+side)
        h,k,a,ball=map(base,('thigh','shin.01','foot','toe'))
        H=pelvis@h
        j=(f+(0 if s==1 else 13))%WALK_FRAMES
        A,pitch,toe=walk_foot(j,s,a,ball)
        direction=(A-H).normalized()
        distance=(A-H).length
        l1,l2=(k-h).length,(a-k).length
        assert distance<l1+l2,(f,side,distance)
        pole=Vector((s*.09,-1,0))
        pole=(pole-direction*direction.dot(pole)).normalized()
        along=(l1*l1-l2*l2+distance*distance)/(2*distance)
        K=H+direction*along+pole*math.sqrt(max(0,l1*l1-along*along))
        pair('thigh'+side,tr(H)@align(k-h,K-H)@tr(-h))
        shin=tr(K)@align(a-k,A-K)@tr(-k)
        goals['shin'+side]=goals['DEF-shin.01'+side]=shin
        foot=tr(A)@turn('X',pitch)@tr(-a)
        pair('foot'+side,foot)
        pair('toe'+side,foot@around(ball,turn('X',toe-pitch)))
        # Relaxed pendulum. The elbow opens behind the hip and leads the wrist forward.
        sh,e,w=map(base,('upper_arm','forearm.01','hand'))
        swing=s*math.cos(t+.04)
        lag=s*math.cos(t-.19)
        angle=-2+23*swing
        fore=-17+32*lag
        clearance=math.sin(t-.08)**2
        R=turn('X',angle)@turn('Y',s*(26.5+1.2*swing-4*clearance))
        upper=tr(chest@sh+Vector((s*.165,0,0)))@R@tr(-sh)
        axis=(turn('X',fore)@Vector((-s*(.11-.045*lag-.103*clearance),0,-1))).normalized()
        lower=tr(upper@e)@align(R.to_3x3()@(w-e),axis)@R@tr(-e)
        palm=base('f_middle.01')-w
        hand=tr(lower@w)@turn('X',8-10*lag)@lower.to_3x3().to_4x4()@align(palm,(w-e).normalized()+Vector((-.045*s,0,0)))@tr(-w)
        pair('upper_arm'+side,upper)
        goals['forearm'+side]=goals['DEF-forearm.01'+side]=lower
        pair('hand'+side,hand)
        goals['DEF-lat_dorsi'+side]=chest@around(Vector((0,0,9.55)),turn('Y',-s*5))
        goals['DEF-deltoid'+side]=chest@around(sh,turn('X',(angle-lean)*.38)@turn('Y',s*14))
        for bone in bones:
            n=bone.name
            if not n.endswith(side):continue
            if n.startswith(('DEF-palm','DEF-thumb')):goals[n]=hand
            if n.startswith('DEF-f_'):
                digit=n.split('.')[0][4:]
                gather={'f_index':10,'f_middle':1,'f_ring':-6,'f_pinky':-14}[digit]
                delta=hand@around(base(digit+'.01'),turn('X',gather))
                for m in range(1,int(n.split('.')[1])+1):
                    delta=delta@around(base(digit+'.0'+str(m)),turn('Y',s*(11,16,10)[m-1]))
                goals[n]=delta
    key_pose(goals,f)

def walk_actions():
    assign(slot,bpy.data.actions['Idle_Slot'])
    scene.frame_set(0)
    rest=slot.matrix_basis.copy()
    act=new_action(arm,WALK)
    for pb in arm.pose.bones:pb.matrix_basis=I
    for f in range(WALK_FRAMES+1):walk_pose(f)
    eyes=new_action(keys,WALK+'_Eyes')
    blink=keys.key_blocks['Blink']
    for f in (0,WALK_FRAMES):
        blink.value=0
        blink.keyframe_insert('value',frame=f)
    equip=new_action(slot,WALK+'_Slot')
    for f in range(WALK_FRAMES+1):
        phase=math.tau*(f%WALK_FRAMES)/WALK_FRAMES
        slot.matrix_basis=rest@turn('Y',-4.5+1.6*math.cos(phase-.24))
        slot.keyframe_insert('rotation_quaternion',frame=f)
    for action in (act,eyes,equip):
        action.use_cyclic=True
        action.use_frame_range=True
        action.frame_start=0
        action.frame_end=WALK_FRAMES
    for ob,name in ((arm,'Idle'),(slot,'Idle_Slot'),(keys,'Idle_Blink')):
        assign(ob,bpy.data.actions[name])
    scene.frame_set(0)
walk_actions()
