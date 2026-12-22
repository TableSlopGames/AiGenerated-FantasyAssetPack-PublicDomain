import bpy
import os

# Clean slate - remove existing mesh objects and materials
bpy.ops.object.select_all(action='DESELECT')
bpy.ops.object.select_by_type(type='MESH')
bpy.ops.object.delete()

# Remove old materials with "DM_Screen" in name
for mat in bpy.data.materials:
    if "DM_Screen" in mat.name:
        bpy.data.materials.remove(mat)

# Config
panel_width = 2.0
panel_height = 2.5
panel_depth = 0.05
num_panels = 4
texture_path = os.path.join(os.path.dirname(__file__), "dm_screen_texture.png")

panels = []

# Create 4 panels as boxes (so they have thickness like real DM screen)
for i in range(num_panels):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(i * panel_width, 0, panel_height / 2))
    panel = bpy.context.active_object
    panel.name = f"Panel_{i+1}"
    
    # Scale to panel dimensions (make it thin for depth)
    panel.scale = (panel_width, panel_depth, panel_height)
    
    # Apply scale
    bpy.ops.object.transform_apply(scale=True)
    
    panels.append(panel)

# UV unwrap for continuous texture across all panels
# Each panel gets UV coordinates that map to a portion of the texture
for i, panel in enumerate(panels):
    bpy.context.view_layer.objects.active = panel
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    
    # Mark front face seam and unwrap
    bpy.ops.mesh.mark_seam(clear=True)
    bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0.001)
    
    bpy.ops.object.mode_set(mode='OBJECT')
    
    # Get UV layer
    uv_layer = panel.data.uv_layers.active
    
    # Calculate UV offsets for each panel (0 to 1 across all 4 panels)
    u_start = i / num_panels
    u_end = (i + 1) / num_panels
    
    # Front face is face index 5 (bottom face is 0, top is 1, sides 2-5)
    # For a cube: 0=bottom, 1=top, 2=right, 3=left, 4=front, 5=back
    # Actually depends on orientation - let's map all faces
    
    for poly in panel.data.polygons:
        for loop_index in range(poly.loop_start, poly.loop_start + poly.loop_total):
            uv = uv_layer.data[loop_index].uv
            # Map U coordinate to the panel's portion of texture
            # Scale existing UV to fit in panel's section
            uv[0] = u_start + (uv[0] / num_panels)

# Create material with texture
mat = bpy.data.materials.new(name="DM_Screen_Material")
mat.use_nodes = True
nodes = mat.node_tree.nodes
links = mat.node_tree.links

# Clear default nodes
nodes.clear()

# Add nodes
output = nodes.new('ShaderNodeOutputMaterial')
output.location = (300, 0)

bsdf = nodes.new('ShaderNodeBsdfPrincipled')
bsdf.location = (0, 0)

image_tex = nodes.new('ShaderNodeTexImage')
image_tex.location = (-300, 0)

# Load image
if os.path.exists(texture_path):
    image = bpy.data.images.load(texture_path)
    image_tex.image = image

# Link nodes
links.new(image_tex.outputs['Color'], bsdf.inputs['Base Color'])
links.new(bsdf.outputs['BSDF'], output.inputs['Surface'])

# Apply material to all panels
for panel in panels:
    if panel.data.materials:
        panel.data.materials[0] = mat
    else:
        panel.data.materials.append(mat)

# Create armature for folding animation
bpy.ops.object.armature_add(location=(0, 0, 0))
armature = bpy.context.active_object
armature.name = "DM_Screen_Armature"

# Enter edit mode to add bones
bpy.context.view_layer.objects.active = armature
bpy.ops.object.mode_set(mode='EDIT')

# Remove default bone
armature.data.edit_bones.remove(armature.data.edit_bones[0])

# Create hinge bones between panels
# Bone 1: Panel 1 (static base)
bone1 = armature.data.edit_bones.new("Panel1_Base")
bone1.head = (0, 0, 0)
bone1.tail = (0, 0, panel_height)

# Bone 2: Hinge between Panel 1 and 2
bone2 = armature.data.edit_bones.new("Hinge_1_2")
bone2.head = (panel_width, 0, 0)
bone2.tail = (panel_width, 0, panel_height)
bone2.parent = bone1
bone2.use_connect = False

# Bone 3: Hinge between Panel 2 and 3
bone3 = armature.data.edit_bones.new("Hinge_2_3")
bone3.head = (panel_width * 2, 0, 0)
bone3.tail = (panel_width * 2, 0, panel_height)
bone3.parent = bone2
bone3.use_connect = False

# Bone 4: Hinge between Panel 3 and 4
bone4 = armature.data.edit_bones.new("Hinge_3_4")
bone4.head = (panel_width * 3, 0, 0)
bone4.tail = (panel_width * 3, 0, panel_height)
bone4.parent = bone3
bone4.use_connect = False

bpy.ops.object.mode_set(mode='OBJECT')

# Parent panels to armature with automatic weights
for i, panel in enumerate(panels):
    panel.select_set(True)

armature.select_set(True)
bpy.context.view_layer.objects.active = armature
bpy.ops.object.parent_set(type='ARMATURE_AUTO')

# Set up initial pose - folded slightly
bpy.ops.object.mode_set(mode='POSE')

# Fold hinges (rotate around Z axis for accordion fold)
for i, bone in enumerate(armature.pose.bones):
    if i > 0:  # Skip base panel
        bone.rotation_mode = 'YXZ'
        # Slight fold for demo
        bone.rotation_euler = (0, 0, 0.3)  # 17 degree fold

print("DM Screen created with folding rig!")
print(f"Texture: {texture_path}")
print("Use Pose Mode on armature to animate folding")
