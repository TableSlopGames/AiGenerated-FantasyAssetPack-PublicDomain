import bpy
s=bpy.context.scene
print("BEFORE",s,s.objects.keys())
print("ops", [a.identifier for a in bpy.ops.scene.new.get_rna_type().properties['type'].enum_items])
print("export", [p.identifier for p in bpy.ops.export_scene.gltf.get_rna_type().properties if 'scene' in p.identifier])
bpy.ops.scene.new(type='LINK_COPY')
ss=bpy.context.scene
print("AFTER",ss,[(o.name,o in list(s.objects),o.data.name,[t.target.name for t in o.constraints if hasattr(t,'target')],o.parent.name if o.parent else None) for o in ss.objects])
print("actions",bpy.data.actions.keys(),list(ss.timeline_markers.keys()))
print("settings",s.camera.data.lens,s.render.resolution_x,s.render.resolution_y, list(s.camera.location))
