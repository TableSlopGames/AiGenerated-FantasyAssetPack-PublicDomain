# Slot axes match the standing character. Unlike the template hair socket,
# this socket accepts equipment in meters with the pivot at the guard.
bpy.context.view_layer.update()
slot=bpy.data.objects.new('equipment slot',None)
bpy.context.scene.collection.objects.link(slot)
slot.empty_display_type='ARROWS';slot.empty_display_size=.09
slot.parent=arm;slot.parent_type='BONE';slot.parent_bone='DEF-chest-1'
slot.matrix_world=Matrix.Translation((.09,.116,1.265))
slot['purpose']='Replaceable back equipment. Mount at guard, hilt up.'
bpy.context.view_layer.update()

def preview_equipment():
    # Import only after exporting the character so no weapon is baked into it.
    path=os.path.join(os.path.dirname(OUT),'2 Handed Sword.glb')
    if not os.path.isfile(path):return
    before=set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new=set(bpy.context.scene.objects)-before
    bpy.context.view_layer.update()
    sword=next(o for o in new if o.type=='MESH')
    # Convert the supplied horizontal sword to a 1.39 m vertical accessory.
    fit=Matrix(((0,.15,0,-.0011814),(0,0,.15,-.2158188),(.15,0,0,-.345496),(0,0,0,1)))
    mat=fit@sword.matrix_world
    sword.parent=slot;sword.matrix_parent_inverse=Matrix.Identity(4)
    sword.matrix_basis=mat
    sword.name='Test sword | Blender preview only'
    sword['external_file']='2 Handed Sword.glb'
    for ob in new-{sword}:bpy.data.objects.remove(ob,do_unlink=True)
    for im in bpy.data.images:
        if im.source=='FILE' and im.users and not im.packed_file:im.pack()
    bpy.context.view_layer.update()
