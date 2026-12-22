"""Add GLB-compatible foot-contact markers to Luna's forward gaits."""
import json
import math
import os
import struct
import copy
import bpy
from mathutils import Matrix

FOOTSTEP_CLIPS=('Walk','Running','Sprinting')
marker=bpy.data.objects.get('Footstep Marker')
if marker is None:
    marker=bpy.data.objects.new('Footstep Marker',None)
    bpy.context.scene.collection.objects.link(marker)
marker.parent=arm.parent
marker.matrix_parent_inverse=Matrix.Identity(4)
marker.empty_display_type='PLAIN_AXES'
marker.empty_display_size=.12
marker.animation_data_create()
marker['purpose']='Foot-contact signal. Local X is +0.1 for left and -0.1 for right.'

for label,half,end in [('Walk',13,26),('Running',9,18),('Sprinting',6,12)]:
    action_name=label+'_Footstep Marker'
    act=new_action(marker,action_name)
    for frame,value in [(0,.1),(half,-.1),(end,.1)]:
        marker.location.x=value
        marker.keyframe_insert('location',index=0,frame=frame,group='Footstep Marker')
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for point in curve.keyframe_points:
                        point.interpolation='CONSTANT'
    act.use_cyclic=True
    act.use_frame_range=True
    act.frame_start=0
    act.frame_end=end
    print('FOOTSTEP_ACTION',action_name,end,'left',0,'right',half)

assign(marker,None)
marker.location=(0,0,0)

def _split_glb(raw):
    assert raw[:4]==b'glTF' and struct.unpack_from('<I',raw,4)[0]==2
    json_length=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+json_length])
    offset=20+json_length
    bin_length=struct.unpack_from('<I',raw,offset)[0]
    assert raw[offset+4:offset+8]==b'BIN\0'
    return doc,bytearray(raw[offset+8:offset+8+bin_length])

def _append_accessor(source_doc,source_bin,index,dest_doc,dest_bin,cache):
    if index in cache:return cache[index]
    source=source_doc['accessors'][index]
    view=source_doc['bufferViews'][source['bufferView']]
    dim={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[source['type']]
    size={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4}[source['componentType']]
    element=dim*size
    start=view.get('byteOffset',0)+source.get('byteOffset',0)
    stride=view.get('byteStride',element)
    block=bytearray()
    for i in range(source['count']):
        pos=start+i*stride
        block.extend(source_bin[pos:pos+element])
    dest_bin.extend(b'\0'*(-len(dest_bin)%4))
    view_index=len(dest_doc['bufferViews'])
    dest_doc['bufferViews'].append({'buffer':0,'byteOffset':len(dest_bin),'byteLength':len(block)})
    dest_bin.extend(block)
    accessor=copy.deepcopy(source)
    accessor['bufferView']=view_index
    accessor['byteOffset']=0
    accessor_index=len(dest_doc['accessors'])
    dest_doc['accessors'].append(accessor)
    cache[index]=accessor_index
    return accessor_index

def _append_float_accessor(doc,bin_data,values,kind,name):
    dim=1 if kind=='SCALAR' else 3
    flat=[v for row in values for v in (row if isinstance(row,tuple) else (row,))]
    block=struct.pack('<%df'%len(flat),*flat)
    bin_data.extend(b'\0'*(-len(bin_data)%4))
    view=len(doc['bufferViews'])
    doc['bufferViews'].append({'buffer':0,'byteOffset':len(bin_data),'byteLength':len(block)})
    bin_data.extend(block)
    columns=list(zip(*values)) if dim==3 else [tuple(values)]
    accessor={'name':name,'bufferView':view,'componentType':5126,'count':len(values),'type':kind,
              'min':[min(columns[i]) for i in range(dim)],
              'max':[max(columns[i]) for i in range(dim)]}
    index=len(doc['accessors'])
    doc['accessors'].append(accessor)
    return index

def set_footstep_marker_step_interpolation(path,baseline=None):
    """Add only marker channels while keeping pre-existing GLB animation data."""
    path=os.path.abspath(path)
    raw=open(path,'rb').read()
    doc,bin_data=_split_glb(raw)
    baseline_doc=baseline_bin=None
    if baseline:
        baseline_doc,baseline_bin=_split_glb(baseline)
    current_nodes=doc['nodes']
    marker_index=next(i for i,n in enumerate(current_nodes) if n.get('name')=='Footstep Marker')
    current_nodes[marker_index]['translation']=[0,0,0]
    node_map={}
    if baseline_doc:
        current_by_name={}
        for i,node in enumerate(current_nodes):
            current_by_name.setdefault(node.get('name'),[]).append(i)
        for i,node in enumerate(baseline_doc['nodes']):
            candidates=current_by_name.get(node.get('name'),[])
            if len(candidates)==1:node_map[i]=candidates[0]
            elif i<len(current_nodes) and current_nodes[i].get('name')==node.get('name'):node_map[i]=i
        old_animations={a['name']:a for a in baseline_doc.get('animations',[])}
        accessor_cache={}
        for index,current in enumerate(doc['animations']):
            old=old_animations.get(current['name'])
            if old is None:continue
            marker_channels=[c for c in current['channels']
                             if c['target']['node']==marker_index and c['target']['path']=='translation']
            merged=copy.deepcopy(old)
            for sampler in merged['samplers']:
                for prop in ('input','output'):
                    sampler[prop]=_append_accessor(baseline_doc,baseline_bin,sampler[prop],
                                                   doc,bin_data,accessor_cache)
            for channel in merged['channels']:
                old_node=channel['target']['node']
                assert old_node in node_map,(current['name'],old_node)
                channel['target']['node']=node_map[old_node]
            old_marker=next((i for i,n in enumerate(baseline_doc['nodes'])
                             if n.get('name')=='Footstep Marker'),None)
            already_marked=old_marker is not None and any(
                c['target']['node']==old_marker and c['target']['path']=='translation'
                for c in old['channels'])
            if marker_channels and not already_marked:
                source_channel=marker_channels[0]
                source_sampler=current['samplers'][source_channel['sampler']]
                sampler_index=len(merged['samplers'])
                merged['samplers'].append(copy.deepcopy(source_sampler))
                channel=copy.deepcopy(source_channel)
                channel['sampler']=sampler_index
                channel['target']['node']=marker_index
                merged['channels'].append(channel)
            doc['animations'][index]=merged
    marker_nodes={i for i,n in enumerate(doc['nodes']) if n.get('name')=='Footstep Marker'}
    changed=[]
    for clip in doc['animations']:
        if clip['name'] not in FOOTSTEP_CLIPS:
            continue
        matches=[c for c in clip['channels']
                 if c['target']['node'] in marker_nodes and c['target']['path']=='translation']
        assert len(matches)==1,(clip['name'],matches)
        sampler=clip['samplers'][matches[0]['sampler']]
        end={'Walk':26,'Running':18,'Sprinting':12}[clip['name']]
        half=end//2
        duration=end/24
        times=[i/30 for i in range(math.floor(duration*30)+1)]
        if abs(times[-1]-duration)>1e-7:
            times.append(duration)
        contact=half/24
        later=next(i for i,t in enumerate(times) if t>contact)
        earlier=later-1
        fraction=(contact-times[earlier])/(times[later]-times[earlier])
        values=[.1 if t<contact else -.1 for t in times]
        values[earlier]=.1
        values[later]=-.1*(1-fraction)/fraction
        if later+1<len(values):values[later+1]=-.1
        values[-1]=-.1
        sampler['input']=_append_float_accessor(doc,bin_data,times,'SCALAR',
                                                clip['name']+' Footstep Marker times')
        sampler['output']=_append_float_accessor(doc,bin_data,[(v,0.0,0.0) for v in values],'VEC3',
                                                 clip['name']+' Footstep Marker values')
        sampler['interpolation']='LINEAR'
        clip['channels']=[c for c in clip['channels']
                          if c['target']['node'] not in marker_nodes or c['target']['path']=='translation']
        changed.append(clip['name'])
    assert set(changed)==set(FOOTSTEP_CLIPS),changed
    if bin_data:
        doc['buffers'][0]['byteLength']=len(bin_data)
    meta=json.dumps(doc,separators=(',',':'),ensure_ascii=True).encode('ascii')
    meta+=b' '*(-len(meta)%4)
    bin_data.extend(b'\0'*(-len(bin_data)%4))
    output=(b'glTF'+struct.pack('<II',2,12+8+len(meta)+8+len(bin_data))
            +struct.pack('<I4s',len(meta),b'JSON')+meta
            +struct.pack('<I4s',len(bin_data),b'BIN\0')+bin_data)
    temp=path+'.marker.tmp'
    with open(temp,'wb') as f:f.write(output)
    os.replace(temp,path)
    print('FOOTSTEP_MARKER_STEP',changed,'baseline channels preserved',bool(baseline_doc))
