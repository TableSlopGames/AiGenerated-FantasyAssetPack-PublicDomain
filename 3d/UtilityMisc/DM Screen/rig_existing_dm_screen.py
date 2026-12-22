import bpy
import os

# Find the 4 panel objects (assumes they're named something like Panel_1, Panel_2, etc.)
# or select them by type/location
panels = []
for obj in bpy.context.scene.objects:
    if obj.type == 'MESH':
        panels.append(obj)
        print(f"Found mesh: {obj.name}")

# Sort panels by X location so they're ordered left-to-right
panels.sort(key=lambda p: p.location.x)

if len(panels) < 4:
    print(f"Warning: Found {len(panels)} meshes, expected 4")

# Load texture
texture_path = os.path.join(os.path.dirname(__file__), "dm_screen_texture.png")

# Create material
mat_name = "DM_Screen_Texture"
if mat_name in bpy.data.materials:
    mat = bpy.data.materials[mat_name]
else:
    mat = bpy.data.materials.new(name=mat_name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    links = mat.node_tree.links
    nodes.clear()
    
    output = nodes.new('ShaderNodeOutputMaterial')
    output.location = (300, 0)
    
    bsdf = nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.location = (0, 0)
    
    image_tex = nodes.new('ShaderNodeTexImage')
    image_tex.location = (-300, 0)
    
    if os.path.exists(texture_path):
        image = bpy.data.images.load(texture_path)
        image_tex.image = image
        print(f"LOADED TEXTURE: {texture_path}")
        print(f"Image size: {image.size[0]}x{image.size[1]}")
    else:
        print(f"ERROR: Texture NOT FOUND at {texture_path}")
    
    links.new(image_tex.outputs['Color'], bsdf.inputs['Base Color'])
    links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])

# Calculate total width
num_panels = len(panels)
if num_panels > 0:
    # Get panel dimensions from first panel
    first_panel = panels[0]
    panel_width = first_panel.dimensions.x
    
    # Apply material and UV unwrap each panel
    for i, panel in enumerate(panels):
        # Clear existing materials
        panel.data.materials.clear()
        panel.data.materials.append(mat)
        
        # Apply scale first
        bpy.context.view_layer.objects.active = panel
        bpy.ops.object.transform_apply(scale=True)
        
        # Create UV layer and calculate UVs from vertex positions directly
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        
        # Get mesh bounds for projection
        mesh = panel.data
        bpy.ops.object.mode_set(mode='OBJECT')
        
        # Calculate bounds
        verts = [v.co for v in mesh.vertices]
        min_x = min(v.x for v in verts)
        max_x = max(v.x for v in verts)
        min_z = min(v.z for v in verts)
        max_z = max(v.z for v in verts)
        
        x_range = max_x - min_x if max_x != min_x else 1
        z_range = max_z - min_z if max_z != min_z else 1
        
        # Create UV layer
        if mesh.uv_layers:
            uv_layer = mesh.uv_layers.active
        else:
            uv_layer = mesh.uv_layers.new()
        
        # Calculate UV target range for this panel
        panel_u_start = i / num_panels
        panel_u_width = 1.0 / num_panels
        print(f"Panel {panel.name}: UV mapping to U={panel_u_start:.2f} - {panel_u_start + panel_u_width:.2f}")
        
        # Set UVs based on vertex position (planar projection)
        for poly in mesh.polygons:
            for loop_idx in range(poly.loop_start, poly.loop_start + poly.loop_total):
                loop = mesh.loops[loop_idx]
                vert = mesh.vertices[loop.vertex_index]
                uv = uv_layer.data[loop_idx].uv
                
                # Normalize vertex position to 0-1
                local_u = (vert.co.x - min_x) / x_range
                local_v = (vert.co.z - min_z) / z_range
                
                # Map to panel's portion of texture
                uv[0] = panel_u_start + (local_u * panel_u_width)
                uv[1] = local_v

print(f"Applied continuous texture across {num_panels} panels")

# Check if armature already exists
armature_name = "DM_Screen_Armature"
existing_armature = bpy.data.objects.get(armature_name)

if existing_armature:
    print("Armature already exists, skipping rig creation")
else:
    # Create armature for folding
    bpy.ops.object.armature_add(location=(0, 0, 0))
    armature = bpy.context.active_object
    armature.name = armature_name
    
    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.mode_set(mode='EDIT')
    
    # Clear default bone
    armature.data.edit_bones.remove(armature.data.edit_bones[0])
    
    # Get panel positions for bone placement
    panel_centers = [(p.location.x, p.location.y, p.location.z) for p in panels]
    panel_heights = [p.dimensions.z for p in panels]
    avg_height = sum(panel_heights) / len(panel_heights) if panel_heights else 2.5
    
    # Create bones at hinge points
    prev_bone = None
    for i in range(num_panels):
        x_pos = panel_centers[i][0] - (panel_width / 2)  # Left edge of panel
        
        bone = armature.data.edit_bones.new(f"Hinge_{i}")
        bone.head = (x_pos, panel_centers[i][1], panel_centers[i][2] - (avg_height/2))
        bone.tail = (x_pos, panel_centers[i][1], panel_centers[i][2] + (avg_height/2))
        
        if prev_bone:
            bone.parent = prev_bone
            bone.use_connect = False
        prev_bone = bone
    
    bpy.ops.object.mode_set(mode='OBJECT')
    
    # Parent panels to armature
    for i, panel in enumerate(panels):
        # Clear any existing parent
        if panel.parent:
            panel.parent = None
        
        # Add armature modifier
        mod = panel.modifiers.new(name="Armature", type='ARMATURE')
        mod.object = armature
        
        # Assign vertex groups for this panel
        # All vertices belong to the hinge at the left edge of this panel
        vgroup_name = f"Hinge_{i}"
        if vgroup_name not in panel.vertex_groups:
            vgroup = panel.vertex_groups.new(name=vgroup_name)
        else:
            vgroup = panel.vertex_groups[vgroup_name]
        
        # Assign all vertices to this hinge group
        verts = list(range(len(panel.data.vertices)))
        vgroup.add(verts, 1.0, 'REPLACE')
    
    print("Armature created with folding rig")

print("Done! Use Pose Mode on armature to animate folding")

# Debug: Show what materials panels have
for p in panels:
    mats = [m.name if m else "None" for m in p.data.materials]
    print(f"Panel '{p.name}' materials: {mats}")

# Add a sun light if scene is dark
has_light = any(obj.type == 'LIGHT' for obj in bpy.context.scene.objects)
if not has_light:
    bpy.ops.object.light_add(type='SUN', location=(0, -5, 5))
    light = bpy.context.active_object
    light.data.energy = 5
    print("Added Sun light to scene")

# Force viewport to Material Preview to show textures
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        for space in area.spaces:
            if space.type == 'VIEW_3D':
                space.shading.type = 'MATERIAL'
                space.shading.use_scene_world = True
                print("Viewport set to Material Preview mode - texture should be visible now")
