# Dnd Dice

[View the eight dice](Dice%20Preview.jpg) | [Swap a finish in Blender or Godot 4.6.1](../For%20the%20Developer%20to%20integrate/05-dice.md)

## Roll the dice

[Watch the preview](Roll%20Preview.mp4) | [Set up the Godot player](../For%20the%20Developer%20to%20integrate/06-dice-rolls.md)

Copy `roll.gd` once. Keep each die's `.tscn` and `.glb` together in its own subfolder immediately below the script. Instance the TSCN and place its root on the table. Its AnimationPlayer accepts named one-shots such as `animation_player.play(&"Roll 78")` on the d100. Wait for `animation_player.animation_finished` to read the settled result. The dice use scripted movement and do not collide with one another.

## Models and finishes

Each die has a centered origin, rounded edges, one mesh and one material. The Blender source and GLB include Emerald marble with gold lettering. The three 1024 x 1024 PNGs per die share a UV layout. Obsidian has ivory lettering and Bone has dark ink. The numbers and edge trim are part of the image. All lettering and surface patterns were drawn procedurally for this set.

| Folder and mesh | Read the result | Opposite sum | Height as saved |
| --- | --- | --- | --- |
| [d4](d4/) | Read the top tip on any visible face | Three matching marks per tip | 19.1 mm |
| [d6](d6/) | 1 to 6 | 7 | 16 mm |
| [d8](d8/) | 1 to 8 | 9 | 15 mm |
| [d10](d10/) | 0 to 9 | 9 | 16 mm |
| [d12](d12/) | 1 to 12 | 13 | 18 mm |
| [d20](d20/) | 1 to 20 | 21 | 20 mm |
| [d100](d100/) | 1 to 100 on 100 faces | 101 | 36 mm |
| [d100_percentile](d100/) | 00 through 90 by tens | 90 | 16 mm |

Read the upper face except on the d4. A line below a figure identifies its baseline where rotation could confuse 6 and 9. For a single d10, read 0 as 10. When rolling percentiles, add the tens and units, treating 00 plus 0 as 100. For example, 40 plus 7 gives 47 and 00 plus 7 gives 7.

The preview enlarges each model for readability. The assets use metric tabletop dimensions. The GLBs contain visual meshes only. The true d100 has differently shaped faces. For uniform odds, choose the outcome in game logic and use the mesh to show it.

The [Tools](Tools/) folder contains the generators and checks. You can use the finished models without running them.
