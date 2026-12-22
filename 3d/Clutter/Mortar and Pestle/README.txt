Mortar and Pestle

Two separate pieces carved from dark charcoal marble with pale mineral
flecks. The footed mortar measures 17.9 cm across and 10.2 cm high. The
pestle is 19.5 cm long. The mortar origin is at the center of its base.
The pestle pivots near the center of its rounded grinding head.

Blender playback

Mortar and Pestle.blend opens at frame 1 with the pestle resting against
the rim. Press Space over the viewport to play the Idle animation and its
synchronized stone grinding sound. Return to frame 1 for the resting pose.

The cycle lasts 10.5 seconds at 24 fps. The pestle rises from the rim,
makes three slow circles while tilted 5 degrees from vertical, and settles
back onto the rim. Frames 1 through 252 play. Frame 253 repeats frame 1.

    0.0 to 1.5 seconds    Rise from the resting pose.
    1.5 to 9.0 seconds    Grind three circles against the bowl.
    9.0 to 10.5 seconds   Return to the rim and come to rest.

Files

Mortar and Pestle.glb contains the Mortar and Pestle meshes and the Idle
clip. Both pieces share one material with embedded 1024 x 1024 maps.
Mottled Marble 1K.png is the base color map.
Mottled Marble 1K Normal.png is the tangent-space normal map.
../../Sound Effects/Misc/Mortar Grind.wav is the matching 10.5-second,
48 kHz mono PCM sound. A packed copy plays in the Blender timeline.
The grind uses the first three drag strokes from the supplied CC0 recording
"dragging Stone - sound effect.mp3" in the project's Audio Examples folder.
LICENSE.txt contains the project's CC0 license.

Godot 4.6.1

Import the GLB and WAV into your project. Instantiate the GLB at unit
scale on a work surface. Leave autoplay off for the resting pose.

Set Idle to Linear loop mode in the GLB advanced import settings. On the
WAV, enable forward looping over the entire file for repeated grinding.
Reimport each asset after changing its settings. Assign the WAV to an
AudioStreamPlayer3D at the mortar. Start the clip and sound together at
normal speed. With player referring to the imported AnimationPlayer and
audio referring to your AudioStreamPlayer3D, use these calls.

    player.play(&"Idle")
    audio.play()

To stop grinding and return to the rim pose, use these calls while Idle
is active.

    audio.stop()
    player.seek(0.0, true)
    player.pause()
