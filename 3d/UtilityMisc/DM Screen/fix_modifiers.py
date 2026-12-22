import bpy

for obj in bpy.context.scene.objects:
    if obj.type == 'MESH':
        # Find and remove broken armature modifiers
        for mod in obj.modifiers:
            if mod.type == 'ARMATURE' and mod.object is None:
                print(f"Removing broken modifier from {obj.name}: {mod.name}")
                obj.modifiers.remove(mod)
            elif mod.type == 'ARMATURE':
                print(f"Keeping {obj.name}: {mod.name} -> {mod.object.name}")

print("\nDone! Try Pose Mode now.")
