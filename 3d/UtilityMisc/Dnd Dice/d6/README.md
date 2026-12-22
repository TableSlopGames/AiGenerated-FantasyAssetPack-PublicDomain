# d6

Read the upper face. Opposite pairs are 1 and 6, 2 and 5, and 3 and 4.

- `d6.blend` and `d6.glb` contain the `d6` mesh. Use `d6_Emerald.png`, `d6_Obsidian.png` or `d6_Bone.png` with it.

Edit the Blender source in Material Preview. Each die is one mesh with a centered pivot. Its numbers and trim are part of the swappable texture.

For animation, instance `d6.tscn` and call `animation_player.play(&"Roll 6")` on its AnimationPlayer. Keep the matching GLB beside each scene and `roll.gd` one folder above it. See [Play a dice roll](../../For%20the%20Developer%20to%20integrate/06-dice-rolls.md).

For Godot 4.6.1, copy the GLB and any alternate PNGs into your project. Emerald is embedded. Instance the GLB and set a material override on its MeshInstance3D to change one copy. See the [texture swap tutorial](../../For%20the%20Developer%20to%20integrate/05-dice.md).
