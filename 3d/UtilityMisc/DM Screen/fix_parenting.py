import bpy

# Find objects
panels = []
armature = None

for obj in bpy.context.scene.objects:
    if obj.type == 'MESH' and obj.name in ['W_L', 'C_L', 'C_R', 'W_R']:
        panels.append(obj)
        print(f"Found panel: {obj.name}")
    elif obj.type == 'ARMATURE':
        armature = obj
        print(f"Found armature: {obj.name}")

# Sort panels left to right
panels.sort(key=lambda p: p.location.x)

if not armature:
    print("ERROR: No armature found!")
else:
    print(f"\nPanels order: {[p.name for p in panels]}")
    print(f"Armature bones: {[b.name for b in armature.data.bones]}")
    
    # Clear any existing parenting
    for panel in panels:
        panel.parent = None
        # Remove armature modifiers
        for mod in panel.modifiers:
            if mod.type == 'ARMATURE':
                panel.modifiers.remove(mod)
    
    # Parent each panel to the armature
    for i, panel in enumerate(panels):
        # Select panel and armature
        bpy.ops.object.select_all(action='DESELECT')
        panel.select_set(True)
        armature.select_set(True)
        bpy.context.view_layer.objects.active = armature
        
        # Parent with empty groups (we'll assign manually)
        bpy.ops.object.parent_set(type='ARMATURE_NAME')
        
        print(f"Parented {panel.name} to armature")
    
    # Now assign vertex groups to correct bones
    for i, panel in enumerate(panels):
        # Clear existing vertex groups
        panel.vertex_groups.clear()
        
        # Get bone name (Hinge_0, Hinge_1, etc.)
        bone_name = f"Hinge_{i}"
        
        # Check if bone exists
        if bone_name not in armature.data.bones:
            print(f"WARNING: Bone {bone_name} not found!")
            continue
        
        # Create vertex group
        vgroup = panel.vertex_groups.new(name=bone_name)
        
        # Assign ALL vertices to this group
        verts = list(range(len(panel.data.vertices)))
        vgroup.add(verts, 1.0, 'REPLACE')
        
        print(f"Assigned {panel.name} to bone {bone_name}")
    
    print("\nDone! Now in Pose Mode, rotate individual bones to fold panels")
