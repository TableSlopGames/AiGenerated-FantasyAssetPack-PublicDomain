"""Generate portable Godot wrappers from the same geometry as build.py."""
import sys
sys.dont_write_bytecode = True
from shape import NAMES, axes, design, folder, unit
import numpy as np

def y_up(a):
    return a[..., [0,2,1]] * [1,1,-1]

def floats(a):
    return ', '.join(format(x,'.10g') if abs(x)>1e-12 else '0' for x in np.ravel(a))

def targets(name,verts,tiles):
    if name=='d4':
        for i,point in enumerate(verts):
            # Rotate the selected tip upward and one of its three faces toward +Z.
            front = next(t['normal'] for t in tiles if i in t['face'])
            n = unit(point)
            right,up = axes(n,-front)[:2]
            yield str(i+1),y_up(np.stack((right,n,-up)))
    else:
        for t in sorted(tiles,key=lambda t:t['order']):
            right,up = t['frame']
            label = t['label']
            if name=='d10' and label=='0':
                label='10'
            # The top of the printed number points toward the back of the table.
            yield label,y_up(np.stack((right,t['normal'],-up)))

def generate(name):
    verts,tiles,radius,bevel,_ = design(name)
    data = ['[gd_scene format=3]', '',
            f'[ext_resource type="PackedScene" path="{name}.glb" id="1_die"]',
            '[ext_resource type="Script" path="../roll.gd" id="2_driver"]','']
    refs = []
    for label,basis in targets(name,verts,tiles):
        assert np.isclose(np.linalg.det(basis),1)
        key = 'Roll '+label
        res = 'Animation_'+label
        refs.append(f'&"{key}": SubResource("{res}")')
        data.extend([f'[sub_resource type="Animation" id="{res}"]',
                     f'resource_name = "{key}"',
                     'length = 1.15',
                     'tracks/0/type = "value"',
                     'tracks/0/path = NodePath("AnimationPlayer:_phase")',
                     'tracks/0/interp = 1',
                     'tracks/0/loop_wrap = false',
                     'tracks/0/keys = {',
                     '"times": PackedFloat32Array(0, 1.15),',
                     '"transitions": PackedFloat32Array(1, 1),',
                     '"update": 0,',
                     '"values": [0.0, 1.0]',
                     '}',
                     f'metadata/_landing = Basis({floats(basis)})',''])
    assert len(set(refs))==len(tiles)
    data.extend(['[sub_resource type="AnimationLibrary" id="AnimationLibrary_rolls"]',
                 '_data = {',',\n'.join(refs),'}','',
                 f'[node name="{name}" type="Node3D"]','',
                 f'[node name="{name}" parent="." instance=ExtResource("1_die")]',
                 f'position = Vector3(0, {radius}, 0)','',
                 '[node name="AnimationPlayer" type="AnimationPlayer" parent="."]',
                 'libraries = {&"": SubResource("AnimationLibrary_rolls")}',
                 'script = ExtResource("2_driver")',
                 f'_display_path = NodePath("../{name}")',
                 f'_radius = {radius}',
                 f'_edge_radius = {bevel*radius:.10g}',
                 f'_corners = PackedVector3Array({floats(y_up(verts)*radius*(1-bevel))})',''])
    (folder(name)/(name+'.tscn')).write_text('\n'.join(data),encoding='ascii')
    print(name,len(refs),'clips')

if __name__=='__main__':
    for die in NAMES:
        generate(die)
