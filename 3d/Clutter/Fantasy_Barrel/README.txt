Fantasy Barrel — Godot 4.6.1 test asset

Files
- Fantasy_Barrel.glb: ready-to-import glTF binary with the wood albedo image embedded.
- Fantasy_Barrel.blend: editable Blender source scene.
- Barrel_Wood_Albedo.png: standalone copy of the oak texture used by the source scene.
- Barrel_Wood_Normal.png: standalone fine-grain normal map used for raised wood fibers.
- Barrel_Lid_Endgrain.png and Barrel_Lid_Endgrain_Normal.png: the lid's separate cut-tree rings and surface relief.

Import into Godot
1. Copy Fantasy_Barrel.glb into your Godot project (or place this folder inside res://).
2. Let Godot import it, then instance the imported scene or use its generated Mesh resource.
3. The barrel is upright, approximately 1.68 m tall, with its origin at the base.

The barrel is static and has no rig. Its body is about 1.68 m tall and uses 16 individually
modeled oak staves with dark color-defined joints and slightly crowned faces; irregular vertical
wood grain; and a fine-grain normal map. Two thin, tight sheet-iron bands follow the barrel profile,
with slight dark folded edges and small flattened brass rivets. The top is a separate object named
“SLIDING LID | end-grain oak (move this object)”. It has
concentric cut-tree grain, one dark perimeter outline, and an inset fitting lip, ready to translate as one
piece for a later slide-off animation. The GLB embeds all wood images. Blender opens in Material
Preview so the texture maps are visible immediately.
