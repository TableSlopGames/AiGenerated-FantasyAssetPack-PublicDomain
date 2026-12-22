# Right lead hurdle at 24 fps. Frame, lean, shoulder yaw, left arm pump,
# left ankle xyz/pitch/toe, right ankle xyz/pitch/toe, trail knee flare.
RJ='Running Jump'
hurdle=[
 (1,13,5,.4, .55,.43,-.14,5,0, 1,1.54,4.86,61,61,0),
 (2,16,1,-.2, .51,2.9,.19,25,3, 1,-1.1,4.6,39,39,0),
 (3,18,-5,-.69, .56,4.45,.86,53,38, 1,-3.1,5.1,19,19,0),
 (5,21,-12,-1, .82,5.45,2.55,68,68, 1,-5.7,6.35,3,3,.09),
 (8,30,-15,-1, 1.75,4.25,5.65,76,76, 1,-8.05,8.73,-9,-9,.66),
 (10,32,-10,-.82, 2.95,3.1,7.5,74,74, 1,-8.25,8.23,-7,-7,1.35),
 (12,24,0,-.32, 3.85,2.15,7.5,69,69, .9,-6.5,5.15,0,0,1.05),
 (14,15,8,.38, 3.4,.68,5.95,53,53, .71,-4.35,1.68,1,1,.57),
 (15,11,10,.79, 2.48,-.39,5.06,39,39, .63,-2.4,-.123,6,0,.28),
 (16,12,7,.48, 1.72,-1.58,4.01,26,26, .52,.43,-.14,5,0,.13),
 (17,12,2,.12, 1.33,-2.46,3.78,24,24, .59,3.06,.157,24,0,.05),
 (18,11,-4,-.58,1.12,-2.81,3.19,19,19,.91,5.24,.69,55,43,0)]
def running_jump():
    act=new_action(arm,RJ)
    for pb in arm.pose.bones:pb.matrix_basis=I
    for f in range(22):
        stride(f if f<=3 else f-9,True,f if 1<=f<=17 else None,key=f)
    act.use_frame_range=True
    act.frame_start=0
    act.frame_end=21
    new_action(keys,RJ+'_Eyes')
    blink=keys.key_blocks['Blink']
    for f in [0,21]:
        blink.value=0
        blink.keyframe_insert('value',frame=f)
    assign(slot,bpy.data.actions['Idle_Slot'])
    scene.frame_set(0)
    rest=slot.matrix_basis.copy()
    new_action(slot,RJ+'_Slot')
    for f in range(22):
        angle=7-3.3*math.cos(math.tau*(f if f<4 else f-9)/12+.26)
        if 4<=f<15:angle=8+4*math.sin(math.pi*(f-4)/11)
        slot.matrix_basis=rest@turn('Y',-angle)
        slot.keyframe_insert('rotation_quaternion',frame=f)
    for ob,name in ((arm,'Idle'),(slot,'Idle_Slot'),(keys,'Idle_Blink')):
        assign(ob,bpy.data.actions[name])
    scene.frame_set(0)
running_jump()
