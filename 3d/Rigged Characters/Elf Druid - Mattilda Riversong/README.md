# Elf Druid - Mattilda Riversong

Open `Elf Druid - Mattilda Riversong.blend` for editing in Material Preview. Use `Elf Druid - Mattilda Riversong.glb` in Godot 4.6.1. The GLB has 28 skinned meshes, 39,217 triangles, six embedded 1024 x 1024 color maps and a 256 x 256 eye map. The loose PNGs are editable copies.

- `Preview.png`, `Portrait.png` and `Back.png` show the finished costume.
- `Motion.png` compares poses from all eight actions.
- `Review/Head.png`, `Review/Angle.png` and `Review/Blink.png` show the face and eyelids.
- `Review/Seat.png`, `Review/Under.png`, `Review/Fit Walk.png` and `Review/Fit Running.png` show the joined trousers with the skirt and belt hidden during fitting.

## Editing

The original 263-bone `Elven Woman Rig` retains its rest pose, bone names and sockets. The collection `Mattilda | Traveling clothes and hair` holds 22 skinned objects. Edit the shoulder scales, bracers, bodice, belt, pouches, split skirt, boots and hair independently. The crown and both braids follow the head. `Luna_Face` retains its original name for animation compatibility and has Mattilda's sculpt, portrait map and `Blink` shape key.

`Druid | Continuous travel trousers` is one closed mesh from the waist to both cuffs. The editable body retains its original weights. The `Conceal covered skin` mask hides the areas beneath the outfit. Adjust that mask when swapping clothes. The GLB omits covered body geometry and hidden toenails.

To preview motion in Blender, select the rig in the Outliner, choose an action in the Action Editor and play at 24 fps. The resting A-pose follows the supplied rig. The reference photo shows wider arms. The skirt panels are weighted to the hips and thighs and separate during high steps. They have no cloth simulation. Check close contact between the hands, pouches and skirt when adding new poses.

## Godot 4.6.1

Copy the GLB into the project and use an inherited scene or wrapper at scale 1. Keep the imported skeleton and mesh bindings together. The clips use the same timing as the supplied Luna export. Gameplay supplies travel.

| Playback | Exact clip strings |
| --- | --- |
| Loop | `Idle`, `Walk`, `Running`, `Sprinting`, `Sideways Left`, `Sideways Right` |
| Play once at 1.0 | `Standing Jump`, `Running Jump` |

Set the six repeating clips to linear loop mode in the advanced import settings. These names are animation strings for the imported AnimationPlayer. Its path depends on the wrapper scene.

## Validation and rebuild

Blender and GLB checks verify the closed trouser mesh, skin weights and embedded images. A 386-frame Blender check sampled garment motion. Godot 4.6.1 imported all eight clips and all 28 mesh bindings in an isolated test scene. Visual review used selected poses, including both jumps.

Run the following from this folder to verify the saved files.

```powershell
blender -b "Elf Druid - Mattilda Riversong.blend" --python-exit-code 1 -P check_druid.py
```

To regenerate the model, run `blender -b --factory-startup --python-exit-code 1 -P build_druid.py`. This overwrites the source, GLB, texture maps and three main renders. The builder reads the compatible blend and GLB in `../Elven Woman/` and the portrait reference in `../Photo Examples/Elf Druid - Mattilda Riversong.jpeg`. It transfers the tested clip samples after verifying the joint layout.
