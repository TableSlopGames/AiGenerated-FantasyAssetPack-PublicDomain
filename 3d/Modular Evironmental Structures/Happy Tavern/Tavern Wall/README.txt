Tavern Wall

Contents
- Tavern Wall.blend: editable Blender source, saved with the textured scene ready to view.
- Tavern Wall.glb: Godot-ready wall module with embedded textures.
- Tavern Wall Preview.png: rendered reference image.
- Tavern_Wood_1K.png and Tavern_Plaster_1K.png: editable 1K tileable color textures, also packed into the GLB.
- build_tavern_wall.py: source builder.

Dimensions and layout
The module is 2.4 m wide, 2.8 m tall, and 0.18 m deep. The height gives a 1.67 m woman model comfortable headroom and allows for somewhat taller men. The front has warm oak framing, cream plaster, and a tidy lower wainscot. It has no window, door, corner decoration, or other edge-cut feature.

Tiling
Repeat along the X axis at 2.4 m intervals. The two side framing posts meet at the module boundaries to make a regular full post when repeated. Top, middle, and bottom rails meet at the same boundaries. Keep the front facing the same direction across the run.

Godot
Copy Tavern Wall.glb into the project and let Godot import it. The wall is a static modular mesh and has no rig or animation.

Collision
The GLB includes a hidden collision-only box node named Tavern Wall Collision-colonly. Godot imports it as static wall collision when node type suffixes are enabled. The visual mesh remains separate.
