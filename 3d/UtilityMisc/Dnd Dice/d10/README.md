# d10

Read the upper face, numbered 0 through 9. Opposite faces add to 9. Read 0 as 10 on a single roll or as zero units with d100_percentile.

- `d10.blend` and `d10.glb` contain the `d10` mesh. Use `d10_Emerald.png`, `d10_Obsidian.png` or `d10_Bone.png` with it.

Edit the Blender source in Material Preview. Each die is one mesh with a centered pivot. Its numbers and trim are part of the swappable texture.

For animation, instance `d10.tscn` and call `animation_player.play(&"Roll 10")` on its AnimationPlayer. The printed 0 represents 10. Keep the matching GLB beside each scene and `roll.gd` one folder above it. See [Play a dice roll](../../For%20the%20Developer%20to%20integrate/06-dice-rolls.md).

For Godot 4.6.1, copy the GLB and any alternate PNGs into your project. Emerald is embedded. Instance the GLB and set a material override on its MeshInstance3D to change one copy. See the [texture swap tutorial](../../For%20the%20Developer%20to%20integrate/05-dice.md).
