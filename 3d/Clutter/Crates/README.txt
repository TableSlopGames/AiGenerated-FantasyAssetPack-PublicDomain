Pine crates for Godot 4.6.1

Crates.blend contains one collection per size. The display arrangement is
only for Blender. Each GLB has its own origin at the bottom center.

Approximate width x depth x height in meters
Small_Crate.glb    0.82 x 0.66 x 0.66
Crate.glb          1.25 x 0.92 x 1.05
Large_Crate.glb    1.62 x 1.18 x 1.38

The freestanding crates have fixed lids and no pallets. Each plank, rail,
post, brace and iron nail is separately editable. Search for "Lid" in the
Outliner for the top boards and braces. Nails are separate objects.

Sawn_Pine.png is the shared 1024 x 1024 color texture. It is packed into
the Blender file and embedded in each GLB. The last UV row holds end grain.
Preview.png shows the three sizes together.

Copy the desired GLB into your project and let Godot import it. Instance
it at scale 1 in a wrapper scene. For solid scenery, add a StaticBody3D
and a CollisionShape3D with a BoxShape3D matching the dimensions above.
Center the shape at half the height along Y.

For a procedural rebuild, run the following from this folder with Blender
5.1. The first command overwrites the source, texture, exports and preview.
The second checks the saved scene and all three GLBs.

blender -b --factory-startup --python build.py
blender -b Crates.blend --python-exit-code 1 --python check.py
