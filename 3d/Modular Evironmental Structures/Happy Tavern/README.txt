Happy Tavern

This folder contains the repeatable tavern wall module, its matching 90 degree corner, and a hinged doorway.

- Tavern Wall: 2.4 m straight section with timber framing, clean plaster, lower wainscot, source, GLB, textures, and preview.
- Tavern Wall Small: solid 1.5448 m section for the wall opposite a doorway, with matching oak, plaster, and full-width collision.
- Tavern Wall Corner: two matching wall runs joined at a right angle, source, GLB, and preview.
- Tavern Door: a 1.5448 m wide, 2.8 m high section with a 1 m opening and 0.1524 m of matching wall beyond each jamb. Includes source, GLB, and preview.
- Tavern Floor: a repeatable 2.4 m square oak plank tile with a GLB collision node, source, GLB, texture, and preview.

Copy the desired GLB into a Godot 4.6.1 project and let the editor reimport it. Place straight wall centers 1.9724 m to either side of the doorway center. Rotate Door Hinge Pivot | rotate to swing around its local Y axis so the leaf and its collision move together.

The wall, corner, floor, and door GLBs include collision-only nodes for Godot. See For the Developer to integrate/07-happy-tavern.md for import suffixes, collision setup, and door swing details.
