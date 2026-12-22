# Dice source tools

These scripts use Blender 5.1 and its bundled NumPy. The finished assets work independently. Run the following commands from the Dnd Dice folder in a working copy. Rebuilding overwrites the matching images, models and preview.

```powershell
blender -b --factory-startup --python-expr "import sys,runpy,os; sys.path.insert(0,os.path.abspath('Tools')); sys.argv=['paint.py']; runpy.run_path('Tools/paint.py',run_name='__main__')"
blender -b --factory-startup --python-exit-code 1 -P Tools/build.py
blender -b --factory-startup --python-exit-code 1 -P Tools/verify.py
blender -b --factory-startup --python-exit-code 1 --python-expr "import sys,runpy,os; sys.path.insert(0,os.path.abspath('Tools')); runpy.run_path('Tools/rolls.py',run_name='__main__')"
blender -b --factory-startup --python-exit-code 1 -P Tools/preview.py
```

- `shape.py` sets the face planes, labels, dimensions and texture coordinates.
- `lettering.py` defines the digit outlines directly. No font files are required.
- `paint.py` draws the markings and stone patterns. Edit the color ramps in `palette` to change a finish.
- `build.py` rounds the edges, packs Emerald and exports each mesh. Add `-- d20` at the end of its command to rebuild just that model.
- `verify.py` reopens the Blender files, checks the geometry and compares face coordinates and embedded images with the GLBs.
- `rolls.py` writes the eight Godot scenes with 170 named clips. Rebuild these scenes alongside the models if you change the geometry, face numbering or UV orientation. Keep the shared `roll.gd` in the parent folder of the die folders.
- `preview.py` renders the exported models together on a temporary studio floor.

The [integration tutorial](../../For%20the%20Developer%20to%20integrate/05-dice.md) covers individual changes without rebuilding the set.
