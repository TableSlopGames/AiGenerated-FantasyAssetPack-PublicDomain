# d4

The result is the number nearest the upper tip. All three faces meeting at that tip agree. Each of 1, 2, 3 and 4 appears three times.

- `d4.blend` and `d4.glb` contain the `d4` mesh. Use `d4_Emerald.png`, `d4_Obsidian.png` or `d4_Bone.png` with it.

Edit the Blender source in Material Preview. Each die is one mesh with a centered pivot. Its numbers and trim are part of the swappable texture.

For animation, instance `d4.tscn` and call `animation_player.play(&"Roll 4")` on its AnimationPlayer. Keep the matching GLB beside each scene and `roll.gd` one folder above it. See [Play a dice roll](../../For%20the%20Developer%20to%20integrate/06-dice-rolls.md).

For Godot 4.6.1, copy the GLB and any alternate PNGs into your project. Emerald is embedded. Instance the GLB and set a material override on its MeshInstance3D to change one copy. See the [texture swap tutorial](../../For%20the%20Developer%20to%20integrate/05-dice.md).
