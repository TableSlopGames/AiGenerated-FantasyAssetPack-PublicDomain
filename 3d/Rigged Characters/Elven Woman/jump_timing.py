"""Apply Gavin's tested playback rates once, after exporting the 24 fps poses."""
from pathlib import Path
import json,struct
import bpy

JUMP_TIMING={'Standing Jump':(39,.58),'Running Jump':(21,.70)}

def scale_keys(action,factor):
    action.use_frame_range=False
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for k in curve.keyframe_points:
                        x,l,r=k.co.x,k.handle_left.x,k.handle_right.x
                        k.co.x=x*factor
                        k.handle_left.x=l*factor
                        k.handle_right.x=r*factor
                    curve.update()

def apply_jump_timing(path):
    # Scale sampler input time only. Keep the original pose samples and interpolation.
    path=Path(path)
    raw=path.read_bytes()
    n=struct.unpack_from('<I',raw,12)[0]
    g=json.loads(raw[20:20+n])
    payload=bytearray(raw[n+28:])
    for name,(end,rate) in JUMP_TIMING.items():
        clip=next(a for a in g['animations'] if a['name']==name)
        ids={s['input'] for s in clip['samplers']}
        assert not any(s['input'] in ids for a in g['animations'] if a!=clip for s in a['samplers'])
        for i in ids:
            a=g['accessors'][i]
            assert abs(a['max'][0]-end/24)<1e-6 and a['componentType']==5126 and a['type']=='SCALAR'
            assert sum(b.get('bufferView')==a['bufferView'] for b in g['accessors'])==1
            v=g['bufferViews'][a['bufferView']]
            off=v.get('byteOffset',0)+a.get('byteOffset',0)
            for j in range(a['count']):
                pos=off+j*v.get('byteStride',4)
                struct.pack_into('<f',payload,pos,struct.unpack_from('<f',payload,pos)[0]/rate)
            a['max']=[struct.unpack_from('<f',payload,pos)[0]]
        for suffix in ('','_Slot','_Eyes'):
            action=bpy.data.actions[name+suffix]
            assert abs(action.frame_range[1]-end)<.001
            scale_keys(action,1/rate)
            assert abs(action.frame_range[1]-end/rate)<.001
    meta=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode('utf8')
    meta+=b' '*(-len(meta)%4)
    result=raw[:8]+struct.pack('<II',28+len(meta)+len(payload),len(meta))+b'JSON'+meta+raw[n+20:n+28]+payload
    temp=path.with_suffix('.timed.glb')
    temp.write_bytes(result)
    temp.replace(path)
    bpy.context.scene.frame_set(0)
