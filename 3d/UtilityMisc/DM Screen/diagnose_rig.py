import bpy

print("=== DIAGNOSIS ===\n")

# Check armature
armature = None
for obj in bpy.context.scene.objects:
    if obj.type == 'ARMATURE':
        armature = obj
        break

if armature:
    print(f"Armature: {armature.name}")
    print("Bones:")
    for bone in armature.data.bones:
        print(f"  - {bone.name}")
else:
    print("NO ARMATURE FOUND!")

print("\n=== PANELS ===\n")

panels = [obj for obj in bpy.context.scene.objects if obj.type == 'MESH']
panels.sort(key=lambda p: p.location.x)

for panel in panels:
    print(f"Panel: {panel.name}")
    print(f"  Parent: {panel.parent.name if panel.parent else 'None'}")
    print(f"  Vertex Groups: {[vg.name for vg in panel.vertex_groups]}")
    
    # Check armature modifiers
    arm_mods = [m for m in panel.modifiers if m.type == 'ARMATURE']
    if arm_mods:
        for mod in arm_mods:
            print(f"  Armature Modifier: {mod.name} -> {mod.object.name if mod.object else 'None'}")
    else:
        print(f"  Armature Modifier: NONE")
    print()

print("=== BONE HIERARCHY ===\n")
if armature:
    for bone in armature.data.bones:
        parent = bone.parent.name if bone.parent else "None"
        print(f"{bone.name} -> parent: {parent}")
