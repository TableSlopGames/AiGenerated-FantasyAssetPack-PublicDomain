Coin Balance Scale

A tabletop coin scale in aged brass. The beam rests level and both shallow pans are empty. Three strands of linked brass chain suspend each pan.

The scale measures about 327 mm wide, 109 mm deep and 256 mm tall. The base rests at the origin. Four meshes share one material and total 11,980 triangles.

Files
- Coin Balance Scale.blend contains the editable model, packed textures and leveling constraints.
- Coin Balance Scale.glb contains the three poses, original pivots and embedded textures.
- export_coin_scale.py exports the poses with matching pan rotations.
- Coin Balance Scale Preview.png shows the assembled model.
- Coin Scale Brass 1K.png supplies the color. Coin Scale Brass MR 1K.png stores roughness in green and metallic in blue.
- LICENSE.txt contains the CC0 license.

Posing in Blender
Press Space to preview the motion. The timeline starts level and returns to center between tilts. The named actions hold each pose. The NLA strips blend them together.

- Center is the original level pose at frames 1, 49 and 97.
- Left lowers the left pan at frame 25.
- Right lowers the right pan at frame 73.

Left and right refer to the front view. The beam tilts 12 degrees each way. The two Copy Rotation constraints keep the pans level. Minimum clearance above the bottom of the base is 33.3 mm.

To rebuild the GLB after editing the saved Blender file, run this command from the asset folder. The exporter supplies the inverse pan rotation for each beam sample because glTF does not store Blender constraints.

blender -b "Coin Balance Scale.blend" --python-exit-code 1 -P export_coin_scale.py

Godot 4.6.1
Import Coin Balance Scale.glb and place its root at unit scale. The imported beam has two child meshes, Left empty pan and chains and Right empty pan and chains. Each child pivots where its hanger meets the beam.

The imported AnimationPlayer has three one-second pose clips. Play one with a blend time to move from the current position to the target. Use the following calls individually in a script on the imported scene root. Adjust the AnimationPlayer path if using a wrapper.

$AnimationPlayer.play("Left", 0.35)
$AnimationPlayer.play("Center", 0.35)
$AnimationPlayer.play("Right", 0.35)

The clips control the beam and both pan assemblies together. Gameplay decides which pose to play. The scale does not calculate weight.

Merchant Coin Balance

The merchant stand has a flared foot and a long tapered neck. Engraved leaves and scrolls wrap around the rounded bulb between them. The pierced brass beam carries a fan crest, scrollwork, diamond openings and an engraved rosette on both faces. The crest moves with the beam. The original empty pans, chains and motion are unchanged. The assembled model measures about 327 mm wide, 109 mm deep and 329 mm tall at Center. Its four meshes use two materials and total 19,176 triangles.

- Merchant Coin Balance.blend is the editable source. Press Space to preview the poses.
- Merchant Coin Balance.glb includes Center, Left and Right. Use the same Godot setup and animation calls as above.
- Merchant Coin Balance Preview.png shows the scale at Center.
- Merchant Chased Brass 1K.png and Merchant Chased Brass Normal 1K.png add the engraved details. All four 1K maps are embedded in the GLB.

To export the merchant variant from this folder, run the following command.

blender -b "Merchant Coin Balance.blend" --python-exit-code 1 -P export_merchant_balance.py
