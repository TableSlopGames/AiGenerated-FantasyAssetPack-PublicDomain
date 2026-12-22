"""Export the default Gold scene. Pass -- --brass for the original Brass scene."""
import sys
import bpy
import json
import struct
from pathlib import Path
from tempfile import TemporaryDirectory

folder = Path(__file__).resolve().parent
assert Path(bpy.data.filepath).resolve() == folder / 'Merchant Coin Balance.blend'
assert bpy.app.background, 'Run this exporter in background Blender.'
brass = '--' in sys.argv and '--brass' in sys.argv[sys.argv.index('--') + 1:]
scene = bpy.data.scenes['Brass' if brass else 'Gold']
bpy.context.window.scene = scene
if brass:
    # Restore the same node paths in both exports. This background session
    # never saves its temporary renaming back to the Blender project.
    for obj in scene.objects:
        if obj.type != 'MESH':
            continue
        name = obj.name.removeprefix('Brass | ')
        bpy.data.objects[name].name = 'Gold source | ' + name
        obj.name = name
output = 'Merchant Coin Balance (Brass).glb' if brass else 'Merchant Coin Balance.glb'
scene.frame_set(1)
bpy.ops.object.select_all(action='DESELECT')
for obj in scene.objects:
    if obj.type == 'MESH':
        obj.select_set(True)

with TemporaryDirectory(dir=folder) as temp:
    path = Path(temp) / 'scale.glb'
    bpy.ops.export_scene.gltf(
        filepath=str(path), export_format='GLB', use_selection=True, use_active_scene=True,
        export_animations=True, export_animation_mode='ACTIONS',
        export_bake_animation=True, export_merge_animation='NLA_TRACK',
        export_force_sampling=True, export_optimize_animation_size=False,
        export_anim_slide_to_zero=True)
    data = path.read_bytes()

# The beam turns around the axis perpendicular to the scale. glTF omits
# Blender's world-space Copy Rotation constraint. Give each hanging assembly
# the inverse local rotation at every sample, retaining the original pivots.
size = struct.unpack_from('<I', data, 12)[0]
doc = json.loads(data[20:20 + size])
binary = bytearray(data[28 + size:])
clips = doc['animations']
assert len(clips) == 3 and {a['name'] for a in clips} == {'Center', 'Left', 'Right'}
for clip in clips:
    assert len(clip['channels']) == 1
    channel = clip['channels'][0]
    target = channel['target']
    beam = doc['nodes'][target['node']]
    assert target['path'] == 'rotation' and beam['name'] == 'Balance beam'
    # The rubies rotate with the beam. Only the pan hangers stay level.
    pans = [i for i in beam['children'] if doc['nodes'][i]['name'] in
            {'Left empty pan and chains', 'Right empty pan and chains'}]
    assert len(pans) == 2
    sampler = clip['samplers'][channel['sampler']].copy()
    acc = doc['accessors'][sampler['output']].copy()
    view = doc['bufferViews'][acc['bufferView']]
    assert acc['type'] == 'VEC4' and acc['componentType'] == 5126
    start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    offset = len(binary)
    for i in range(acc['count']):
        q = struct.unpack_from('<4f', binary, start + i * view.get('byteStride', 16))
        binary.extend(struct.pack('<4f', -q[0], -q[1], -q[2], q[3]))
    doc['bufferViews'].append(dict(buffer=0, byteOffset=offset, byteLength=len(binary) - offset))
    sampler['output'] = len(doc['accessors'])
    doc['accessors'].append(dict(bufferView=len(doc['bufferViews']) - 1,
                                 componentType=5126, count=acc['count'], type='VEC4'))
    clip['samplers'].append(sampler)
    for pan in pans:
        clip['channels'].append(dict(sampler=len(clip['samplers']) - 1,
                                     target=dict(node=pan, path='rotation')))

doc['buffers'][0]['byteLength'] = len(binary)
meta = json.dumps(doc, separators=(',', ':')).encode()
meta += b' ' * (-len(meta) % 4)
head = struct.pack('<4sIII4s', b'glTF', 2, 28 + len(meta) + len(binary), len(meta), b'JSON')
chunk = struct.pack('<I4s', len(binary), b'BIN\x00')
(folder / output).write_bytes(head + meta + chunk + binary)
