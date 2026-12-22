# d8

Read the upper face, numbered 1 through 8. Opposite faces add to 9.

- `d8.blend` and `d8.glb` contain the `d8` mesh. Use `d8_Emerald.png`, `d8_Obsidian.png` or `d8_Bone.png` with it.

Edit the Blender source in Material Preview. Each die is one mesh with a centered pivot. Its numbers and trim are part of the swappable texture.

For animation, instance `d8.tscn` and call `animation_player.play(&"Roll 8")` on its AnimationPlayer. Keep the matching GLB beside each scene and `roll.gd` one folder above it. See [Play a dice roll](../../For%20the%20Developer%20to%20integrate/06-dice-rolls.md).

For Godot 4.6.1, copy the GLB and any alternate PNGs into your project. Emerald is embedded. Instance the GLB and set a material override on its MeshInstance3D to change one copy. See the [texture swap tutorial](../../For%20the%20Developer%20to%20integrate/05-dice.md).
