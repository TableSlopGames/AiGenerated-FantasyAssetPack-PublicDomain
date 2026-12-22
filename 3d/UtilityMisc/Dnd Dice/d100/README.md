# d100 and d100_percentile

The d100 mesh has 100 faces numbered 1 through 100. Opposite faces add to 101. The faces vary in shape. For uniform odds, select the outcome in game logic.

The d100_percentile mesh has ten faces marked 00 through 90. Opposite values add to 90. Pair it with the d10 as the units die. A roll of 70 and 4 gives 74. A roll of 00 and 0 gives 100.

- `d100.blend` and `d100.glb` contain the `d100` mesh. Use `d100_Emerald.png`, `d100_Obsidian.png` or `d100_Bone.png` with it.
- `d100_percentile.blend` and `d100_percentile.glb` contain the `d100_percentile` mesh. Use `d100_percentile_Emerald.png`, `d100_percentile_Obsidian.png` or `d100_percentile_Bone.png` with it.

Edit the Blender source in Material Preview. Each die is one mesh with a centered pivot. Its numbers and trim are part of the swappable texture.

For animation, instance `d100.tscn` and call `animation_player.play(&"Roll 78")` on its AnimationPlayer. For the tens die, use `d100_percentile.tscn` with `Roll 00` through `Roll 90` by tens. Keep the matching GLB beside each scene and `roll.gd` one folder above it. See [Play a dice roll](../../For%20the%20Developer%20to%20integrate/06-dice-rolls.md).

For Godot 4.6.1, copy the GLB and any alternate PNGs into your project. Emerald is embedded. Instance the GLB and set a material override on its MeshInstance3D to change one copy. See the [texture swap tutorial](../../For%20the%20Developer%20to%20integrate/05-dice.md).
