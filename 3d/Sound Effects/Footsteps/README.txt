Luna Footstep Samples

All samples are original synthesized, single-footfall effects. They are mono
48 kHz, 16-bit PCM WAV files. No clip contains a repeating walk or a pitch
variation. Apply playback variation in the game script.

The Running folder contains one lighter sample per surface. Use it for the
Walk and Running animations. The Sprinting folder contains a heavier sample
for the same surface list. Each folder also has a neutral Default.wav sample.
Choose a surface-specific file when terrain is known and the matching default
when the controller has no terrain selection.

The Blender source and exported GLB contain a child node named Footstep Marker.
Its animated local X coordinate is positive for a left contact and negative
for a right contact. A linear marker curve crosses zero at the exact right-foot
contact time. At each loop, the marker changes from negative back to positive
at the left-foot contact. Godot cannot play a WAV directly from a GLB
animation. Have your script observe this node's X sign and play the matching
file from the bank. The GLB marker supplies timing and the contacting side.

Contact timing at 24 fps

Walk
  Left 0.000 s, right 0.542 s, loop 1.083 s
  Uses Sound Effects/Footsteps/Running

Running
  Left 0.000 s, right 0.375 s, loop 0.750 s
  Uses Sound Effects/Footsteps/Running

Sprinting
  Left 0.000 s, right 0.250 s, loop 0.500 s
  Uses Sound Effects/Footsteps/Sprinting

There are 40 distinct surfaces in each bank. The same surface names appear
in both banks. WAV names use lowercase ASCII with underscores.
Run generate_footsteps.py to recreate the files deterministically.

Surface files

asphalt, brick, carpet, ceramic_tile, clay, cobblestone, compacted_dirt,
concrete, crushed_stone, dirt, dry_leaves, fine_gravel, grass, ice, linoleum,
loose_gravel, marble_floor, metal_grate, metal_plate, moss, mud,
packed_snow, pebbles, pine_needles, plank_wood, rocks, rubber_mat, sand,
shell_beach, shallow_water, slush, snow, stone_slab, tall_grass, twigs,
wet_grass, wet_leaves, wet_sand, wood_floor, wooden_deck.
