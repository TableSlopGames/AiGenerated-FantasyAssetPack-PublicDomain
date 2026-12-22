"""Convex solids, face numbering and shared UV layouts. Uses Blender's NumPy."""
from pathlib import Path
from itertools import product, combinations
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
NAMES = ('d4', 'd6', 'd8', 'd10', 'd12', 'd20', 'd100_percentile', 'd100')
SKINS = ('Emerald', 'Obsidian', 'Bone')
SIZE = 1024

def folder(name):
    return ROOT / name.split('_')[0]

def unit(a):
    return a / np.linalg.norm(a, axis=-1, keepdims=True)

def axes(n, hint):
    x = unit(np.cross(hint, n))
    return np.array([x, np.cross(n, x), n])

def normals(k):
    signs = list(product((-1., 1.), repeat=3))
    if k == 4:
        return unit(np.array([s for s in signs if np.prod(s)>0]))
    if k == 6:
        return np.vstack([np.eye(3), -np.eye(3)])
    if k == 8:
        return unit(np.array(signs))
    if k == 10:
        t = -np.arange(5)*np.pi*.4
        a = unit(np.stack([np.cos(t),np.sin(t),np.full(5,.68)],1))
        return np.vstack([a,-a])
    if k in (12,20):
        phi = (5**.5 + 1)/2
        a = [(0,i if k==12 else i/phi,j*phi) for i,j in product((-1,1),repeat=2)]
        return unit(np.array([np.roll(s,r) for s in a for r in range(3)] + (signs if k==20 else [])))
    # Relax antipodal directions on a sphere. Each pair gives parallel landing planes.
    i = np.arange(50)
    t = i*np.pi*(3-5**.5)
    z = (i+.5)/50
    r = np.sqrt(1-z*z)
    p = np.stack([r*np.cos(t),r*np.sin(t),z],1)
    for step in range(900):
        d = p[:,None,:]-np.vstack([p,-p])
        f = np.sum(d / np.maximum((d*d).sum(2,keepdims=True),.001)**1.5,1)
        p = unit(p+.002*(f-p*(p*f).sum(1,keepdims=True)))
    return np.vstack([p,-p])

def solid(ns):
    pts = {}
    for a,n in enumerate(ns):
        for b,c in combinations(np.argsort(1-ns@n)[1:13],2):
            if min(b,c) < a:
                continue
            m = ns[[a,b,c]]
            if abs(np.linalg.det(m)) < 1e-7:
                continue
            q = np.linalg.solve(m,np.ones(3))
            if max(ns@q) <= 1.0000001:
                pts[tuple(np.rint(q*1e6))] = q
    v = np.array(list(pts.values()))
    faces = []
    for n in ns:
        ids = np.where(v@n > .9999999)[0]
        xy = v[ids]@axes(n,v[ids[0]])[:2].T
        faces.append(ids[np.argsort(np.arctan2(xy[:,1],xy[:,0]))].tolist())
    assert len(v) + len(ns) - sum(map(len,faces))//2 == 2
    return v,faces

def labels(ns,faces):
    k = len(ns)
    if k==4:
        return [0]*4
    opposite = np.argmin(ns@ns.T,axis=1)
    nums = [None]*k
    def mark(i,val):
        assert nums[i] is None
        nums[i] = val
        nums[opposite[i]] = (9 if k==10 else k+1)-val
    def near(i):
        return [j for j in range(k) if len(set(faces[i])&set(faces[j]))==2]
    if k==10:
        for i,val in enumerate([0,8,2,6,4]):
            mark(i,val)
    elif k==20:
        mark(0,20)
        for i,val,pair in zip(near(0),(2,14,8),((12,18),(4,6),(10,16))):
            mark(i,val)
            for j,n in zip(sorted(set(near(i))-{0}),pair):
                mark(j,n)
    elif k==12:
        mark(0,12)
        for i,n in zip(near(0),[9,11,7,10,8]):
            mark(i,n)
    elif k==8:
        mark(0,8)
        for i,n in zip(near(0),[2,3,4]):
            mark(i,n)
    elif k==6:
        for i,n in enumerate([6,2,4]):
            mark(i,n)
    else:
        # Disperse high and low results without a counting sequence.
        seq = np.random.default_rng(416).permutation(50)
        for i,val in enumerate(seq):
            mark(i,int(val)+1 if i%2 else 100-int(val))
    assert sorted(nums)==list(range(0 if k==10 else 1,10 if k==10 else k+1))
    return nums

def design(name):
    k = 10 if '_' in name else int(name[1:])
    ns = normals(k)
    v,faces = solid(ns)
    nums = labels(ns,faces)
    top = np.argmax(nums) if k!=4 else np.argmin(ns@v[3])
    up = -ns[top] if k==4 else ns[top]
    def hint(i,verts,normal):
        points = verts[faces[i]]
        if k==10:
            return points[np.argmax(np.linalg.norm(points,axis=1))]
        if k==6:
            return np.array([0.,1.,0.]) if abs(normal@up)>.99 else up
        if k==100:
            return np.array([0.,1.,0.]) if abs(normal@up)>.97 else up
        return points[np.argmax(points@up)] if normal@up < .99 else points[0]
    rot = axes(up,hint(top,v,ns[top]))
    frames = [axes(n,hint(i,v,n))[:2]@rot.T for i,n in enumerate(ns)]
    v,ns = v@rot.T,ns@rot.T
    radius = {4:.005,6:.008,8:.0075,10:.008,12:.009,20:.010,100:.018}[k]
    rounding = {4:.09,6:.085,8:.065,10:.06,12:.063,20:.059,100:.032}[k]
    grid = int(np.ceil(k**.5))
    pitch = (SIZE-32)//grid
    tiles = []
    for i,(f,n,frame,num) in enumerate(zip(faces,ns,frames,nums)):
        xy = v[f]@frame.T
        scale = (pitch-13)/np.ptp(xy,axis=0).max()
        center = (xy.min(0)+xy.max(0))*.5
        order = i if k==4 else (num if k==10 else num-1)
        offset = np.array([16+(order%grid+.5)*pitch,SIZE-16-(order//grid+.5)*pitch])
        uv = (xy-center)*scale + offset
        label = str(num)+'0' if '_' in name else str(num)
        tiles.append(dict(face=f,normal=n,frame=frame,xy=xy,scale=scale,center=center,
                          offset=offset,uv=uv,label=label,order=order))
    return v,tiles,radius,rounding,pitch
