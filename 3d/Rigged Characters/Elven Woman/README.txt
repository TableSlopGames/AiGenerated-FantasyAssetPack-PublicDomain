Elven Woman | Player model for Godot 4.6.1

Elven_Woman.glb keeps its original face and linen at startup. The
Wardrobe folder supplies Mattilda's face and six optional clothing
selections. See ../For the Developer to integrate/08-elven-woman-wardrobe.md
and Elven_Woman_Wardrobe.zip for the standalone pack. Luna.tscn is an
optional AI-generated example. Mattilda Riversong is a separate NPC.

Mattilda Wardrobe.blend is the editable fitting scene. Its hidden meshes
provide the other fits and skin sections. Run export_wardrobe.py in a
background Blender process to rebuild this derived scene and the parts
library from both existing characters. The rebuild overwrites the fitting
scene. Keep any manual edits in a separate copy.

Open Elven_Woman.blend in Blender 5.1. Press Space over the timeline to
play the eight-second idle. All 3D views use Material Preview with
overlays off. The Elven Woman Rig still has all 263 template bones.
To see the bones, enable overlays and select the rig in the Outliner.
The rest pose is unchanged. Idle has a narrower stance and a more upright
torso, with breathing and blinks.

Walk loops in place at 24 fps. Select Walk on Elven Woman Rig,
Walk_Slot on equipment slot and Walk_Eyes on the face shape keys.
Preview frames 0 through 25. Frame 26 repeats the first pose.
The left heel lands at frame 0 and the right at frame 13. At normal
playback the cycle takes 1.083 s, about 111 steps per minute. Move the
controller at 1.296 m/s to match the planted feet. Walk.mp4 shows
the side, front and rear three-quarter views at normal speed.
To regenerate the video, run walk_preview.py in the saved scene and
walk_video.py in a fresh Blender session. Close without saving.

Walk, Running and Sprinting include a matching Footstep Marker track.
Its local X sign identifies the contacting foot. It crosses zero at the
right-foot contact and changes back to positive at the next left contact.
See ../../Sound Effects/Footsteps/README.txt for contact times and the
Running and Sprinting sound banks. The GLB supplies contact markers;
the game script chooses and plays a WAV.

Play both jump clips once at 1.0 speed. Their tested playback rates are
already baked in. Both roots stay fixed. Gameplay supplies forward travel.
See 04-luna.md for companion actions and timing.

Standing Jump lasts 2.802 s. Toe-off is at 0.359 s, the peak at 0.790 s
and ground contact at 1.221 s. Preview frames 0 through 68 at 24 fps.
The final key is at frame 67.24. Standing_Jump.mp4 shows two passes.

Running Jump lasts 1.250 s. Preview frames 0 through 30 at 24 fps.
Elven Woman pushes off the left foot, leads with the right and resumes sprint form.
Running_Jump.mp4 shows three passes at normal speed.
Use running_preview.py in the saved scene and running_video.py in a fresh
Blender session to regenerate this preview.

Sideways Left and Sideways Right loop in place at 24 fps. Preview frames
0 through 15. Frame 16 repeats the start. Both use the player's own left and
right. Sideways.mp4 shows four cycles of each from the front.
Use sideways_preview.py in the blend and sideways_video.py in a fresh
Blender session to regenerate the video.

Running and Sprinting loop in place at 24 fps. Use frames 0 through 17
for Running and 0 through 11 for Sprinting in the Blender timeline.
The final key in each action repeats the first pose. See 04-luna.md for
the companion slot and face actions and for playback code. Luna_Motion.mp4
compares both gaits. The equipment slot swings outward during each stride.

Luna_Face is a separate skinned mesh. Preserve its border and Blink shape
key when making variants. The eyes, ears, fingernails and toenails are
separate skinned objects. The fitted linen bandeau and high-cut briefs
each have a matching tied linen cords object. Swap each pair together.

Expand Luna | interchangeable hair in the Outliner to show one style at a
time. Enable its camera icon for renders. Copper_Bob, Midnight_Knot and
Honey_Braid are rigid children of HairSocket on DEF-head. The Hair folder
holds the standalone GLBs with embedded color maps.

The equipment slot follows DEF-chest-1. Test sword | Blender preview only
shows how the supplied sword sits on the back. Hide that mesh with its
Outliner eye. The character GLB exports the empty slot so Godot can load
the original 2 Handed Sword.glb independently. Keep the preview sword and
hairstyles out of manual character exports.

Godot handoff
For the optional demo, use ../For the Developer to integrate/Luna_Godot.zip and 04-luna.md for
the tested scene, script, file layout and example calls. Luna.tscn equips
the test sword and starts Idle. The raw Elven_Woman.glb has 11 skinned
meshes, four embedded color maps, the attachment nodes and eight clips.
Use the imported scale. Activate Idle to see breathing and blinking.

Previews
Preview.png shows the standing pose. Equipment.png shows the sword with
the braid. Face.png, Angle.png and Blink.png show the face and ears.
Cloth.png and Back.png show the outfit. Hands.png and Feet.png show the
nails. Each hairstyle has front and rear views in this folder.

Source
The 1K skin, face and linen maps and 256-pixel eye map are packed in the
Blender file. The hair maps are 512 pixels square. Run build_elf.py only
to regenerate the asset from ../woman.glb. It runs luna_parts.py,
luna_hair.py, luna_equipment.py, luna_idle.py, luna_motion.py,
luna_jump.py, luna_running_jump.py, luna_sideways.py, luna_walk.py,
luna_footsteps.py and jump_timing.py.
It overwrites the generated textures, scene and GLBs. It reads the
original ../2 Handed Sword.glb for the preview.
../../Sound Effects/Footsteps/generate_footsteps.py rebuilds the independent WAV
sample banks.
Run render_preview.py in the saved file to refresh the
images, then close without saving the preview camera and lights.
Run jump_preview.py and then jump_video.py in Blender to regenerate
the standing jump video. Close preview sessions without saving.
