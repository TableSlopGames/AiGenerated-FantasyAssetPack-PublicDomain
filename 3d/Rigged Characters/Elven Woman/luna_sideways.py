# In-place lateral shuffle, Blender +X is Luna's left. One sample per frame.
SIDEWAYS=('Sideways Left','Sideways Right')
# Planted ankles travel 6.5 cm per frame against the controller's movement.
# During recovery the lead foot opens and the trailing foot gathers underneath.
lead_x=[4.15,3.50,2.85,2.20,1.55,.90,.56,.57,.73,1.08,1.65,2.42,3.28,4.07,4.57,4.56]
trail_x=[4.23,3.77,3.16,2.44,1.72,1.08,.69,.58,.90,1.55,2.20,2.85,3.50,4.15,4.54,4.51]
lead_z=[0,0,0,0,0,0,.23,.51,.74,.93,1.07,1.14,1.05,.79,.48,.19]
trail_z=[.90,1.00,.91,.76,.60,.42,.25,.10,0,0,0,0,0,0,.25,.63]
def lateral_foot(f,s,direction):
    opening=s==direction
    x=(lead_x if opening else trail_x)[f]
    height=(lead_z if opening else trail_z)[f]
    pitch=height*(11 if opening else 15)
    return Vector((s*x,(-.63 if opening else .06)+height*.35,-.23236+height)),pitch

def sideways_actions():
    assign(slot,bpy.data.actions['Idle_Slot'])
    scene.frame_set(0)
    rest=slot.matrix_basis.copy()
    for label,direction in zip(SIDEWAYS,(1,-1)):
        act=new_action(arm,label)
        for pb in arm.pose.bones:pb.matrix_basis=I
        for f in range(17):stride(f,False,lateral=direction)
        eyes=new_action(keys,label+'_Eyes')
        blink=keys.key_blocks['Blink']
        for f in (0,16):
            blink.value=0
            blink.keyframe_insert('value',frame=f)
        equip=new_action(slot,label+'_Slot')
        for f in range(17):
            phase=math.tau*(f%16)/16
            slot.matrix_basis=rest@turn('Y',-6+direction*2.4*math.cos(phase-.45))
            slot.keyframe_insert('rotation_quaternion',frame=f)
        for action in (act,eyes,equip):
            action.use_cyclic=True
            action.use_frame_range=True
            action.frame_start=0
            action.frame_end=16
    for ob,name in ((arm,'Idle'),(slot,'Idle_Slot'),(keys,'Idle_Blink')):
        assign(ob,bpy.data.actions[name])
    scene.frame_set(0)
sideways_actions()
