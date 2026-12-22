# Eight seconds at 24 fps. Rest and bind transforms stay unchanged.
scene=bpy.context.scene
scene.render.fps=24;scene.frame_start=0;scene.frame_end=192
# Preserve the two independent idle blinks. The pose is authored in luna_jump.py.
for f,w in [(1,0),(38,0),(40,1),(41,1),(44,0),(123,0),(125,1),(126,1),(130,0),(193,0)]:
    blink.value=w;blink.keyframe_insert('value',frame=f-1)
face.data.shape_keys.animation_data.action.name='Idle_Blink'
scene.frame_set(0)
bpy.context.view_layer.update()

# Build the standing actions and gaits, then export all clips with the same rest skeleton.
motion_file=os.path.join(OUT,'luna_motion.py')
exec(compile(open(motion_file,encoding='utf8').read(),motion_file,'exec'))
