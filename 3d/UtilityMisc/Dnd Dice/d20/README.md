# d20

Read the upper face, numbered 1 through 20. Opposite faces add to 21. The faces sharing edges with 20 are 2, 8 and 14.

- `d20.blend` and `d20.glb` contain the `d20` mesh. Use `d20_Emerald.png`, `d20_Obsidian.png` or `d20_Bone.png` with it.

Edit the Blender source in Material Preview. Each die is one mesh with a centered pivot. Its numbers and trim are part of the swappable texture.

For animation, instance `d20.tscn` and call `animation_player.play(&"Roll 20")` on its AnimationPlayer. Keep the matching GLB beside each scene and `roll.gd` one folder above it. See [Play a dice roll](../../For%20the%20Developer%20to%20integrate/06-dice-rolls.md).

For Godot 4.6.1, copy the GLB and any alternate PNGs into your project. Emerald is embedded. Instance the GLB and set a material override on its MeshInstance3D to change one copy. See the [texture swap tutorial](../../For%20the%20Developer%20to%20integrate/05-dice.md).
