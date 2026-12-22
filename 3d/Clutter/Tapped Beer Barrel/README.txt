Tapped Beer Barrel

Files
- Tapped_Beer_Barrel.blend: editable Blender source.
- Tapped_Beer_Barrel.glb: Godot-ready glTF binary with the oak albedo texture embedded.
- Oak_Staves_Albedo.png and Oak_Endgrain_Albedo.png: standalone painted wood textures.
- Tapped_Beer_Barrel_Preview.png: rendered asset preview.
- build_tapped_barrel.py: procedural build and export script.

Model
The barrel lies horizontally on its side. It is approximately 1.08 m long and 0.98 m in diameter. It has 16 separate oak stave objects, two forged iron hoops, brass rivets with dark punched seats around both bands, and circular end caps textured with bisected tree rings. The silver steel faucet is mounted low on the end face near the transition to the curved staves. Its backplate seats against the wood, the handle sits close above the valve body, and the compact outlet eases smoothly from level into a 70-degree downward finish.

Tap handle
The faucet inlet is mounted on the ring-textured end face. Its outlet pipe curves down about 70 degrees from the outward direction. The tap body and spout are fixed. The cross handle is separate and parented to the empty named `Tap Handle Pivot | spin this`. Rotate that pivot around its local vertical Z axis to turn the valve. In Godot, the exported pivot is a Node3D; rotate it from the parent controller as needed.

Godot import
Copy Tapped_Beer_Barrel.glb into the Godot project and allow the editor to import it. Instance the imported scene or wrap it in a custom scene. The asset has no rig or authored animation. The handle pivot is provided for simple scripted rotation.
