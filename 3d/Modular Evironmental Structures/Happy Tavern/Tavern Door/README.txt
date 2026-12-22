Tavern Door

Contents
- Tavern Door.blend: editable Blender source, saved with 3D Views in Material Preview.
- Tavern Door.glb: Godot-ready doorway with embedded wood, plaster, iron, and brass materials.
- Tavern Door Preview.png: rendered closed-door reference.
- build_tavern_door.py: source builder.

The section measures 1.5448 m wide by 2.8 m tall. It includes 0.1524 m (6 inches) of Tavern Wall on each side of the 1.24 m oak frame. The fitted leaf fills the 1.0 m by 2.18 m opening above the low threshold. The hinge pins and latch keeper stay on the frame.

Swing setup
Rotate `Door Hinge Pivot | rotate to swing` around local Y in Godot. Use 0 degrees for closed and +90 or -90 degrees for open. The pivot moves both `Door Leaf | hinged at left edge` and its collision.

Import
Copy Tavern Door.glb into the Godot project and keep node type suffixes enabled. At unit scale, place the centers of adjacent straight walls at local X = -1.9724 m and +1.9724 m with the same Y and Z as the doorway.

Collision
Fixed collision covers both wall strips, the jambs and the header. The threshold is visual only. The convex leaf collider blocks the closed door. For a swinging AnimatableBody3D under the pivot, disable sync_to_physics on that child and tween the pivot in physics mode. See 07-happy-tavern.md in the integration guides.
