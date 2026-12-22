Tavern Wall Corner

Contents
- Tavern Wall Corner.blend: editable corner source, saved for Material Preview.
- Tavern Wall Corner.glb: Godot-ready corner module with embedded wood and plaster textures.
- Tavern Wall Corner Preview.png: rendered view of both sides of the 90 degree corner.
- build_tavern_wall_corner.py: builder that uses the matching Tavern Wall project.

The module joins two 2.4 m wall runs at a right angle. Each run is 2.8 m tall and 0.18 m thick. The corner turn is at local position (-1.2 m, 0 m, 0 m); one arm extends along +X and the other along -Y. Use this corner in place of wall sections at the turn. The boundary posts and rails match the straight Tavern Wall module.

Import Tavern Wall Corner.glb into Godot 4.6.1 by copying it into the project and letting the editor reimport it. The asset is static and has no rig or animation.

Collision
The GLB includes two collision-only boxes, one per wall run, named with the -colonly suffix. Godot imports both as static collision when node type suffixes are enabled.
