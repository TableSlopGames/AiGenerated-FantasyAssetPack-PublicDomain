Tavern Floor

Contents
- Tavern Floor.blend: editable 2.4 m square oak plank tile.
- Tavern Floor.glb: Godot-ready tile with embedded 1K floor wood texture and collision import node.
- Tavern Floor Preview.png: rendered tile preview.
- Tavern_Floor_Oak_1K.png: standalone tileable floor texture.
- build_tavern_floor.py: builder.

The twelve boards run along the tile's X direction. Texture UVs continue across the full tile, and every edge meets the same plank and texture layout when repeated. The tile is 2.4 m by 2.4 m and 0.045 m thick.

Collision
The GLB includes the separate node `Tavern Floor Collision-colonly`, shaped as a simple box under the boards. Godot 4.6 imports it as a StaticBody3D collision and removes the collider mesh when node type suffixes are enabled. Keep the default `nodes/use_node_type_suffixes` import option enabled. The visual plank mesh is separate from the collider.

Import
Copy Tavern Floor.glb into the Godot project and let the editor reimport it. Repeat tile instances every 2.4 m along Godot X and Z.
