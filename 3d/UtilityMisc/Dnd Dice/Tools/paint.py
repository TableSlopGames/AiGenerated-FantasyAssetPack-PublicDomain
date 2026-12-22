"""Bake all three numbered palettes using only Blender's bundled Python and NumPy."""
import sys, zlib, struct
sys.dont_write_bytecode = True
from shape import *
from lettering import paint, glyphs

def save_png(path,index,palette):
    def chunk(tag,data):
        return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
    header = struct.pack('>2I5B',SIZE,SIZE,8,3,0,0,0)
    data = b''.join(b'\x00'+row.tobytes() for row in index[::-1])
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+chunk(b'PLTE',palette.tobytes())+
                     chunk(b'IDAT',zlib.compress(data,9))+chunk(b'IEND',b''))

def colors(keys,steps):
    return np.stack([np.interp(np.linspace(0,1,steps),np.linspace(0,1,len(c)),c) for c in zip(*keys)],1)

def palette(s):
    bases = [[(2,12,16),(4,35,36),(6,67,57),(19,106,82),(52,152,117),(142,211,157)],
             [(6,6,13),(18,16,29),(30,29,49),(53,53,83),(88,94,128),(171,162,191)],
             [(70,40,23),(141,94,53),(185,143,92),(222,193,145),(242,220,180),(255,247,222)]]
    inks = [[(91,42,12),(186,109,33),(240,182,76),(255,224,141),(255,249,199)],
            [(108,80,65),(190,166,129),(236,219,179),(255,249,223),(255,255,253)],
            [(12,6,7),(26,12,9),(52,26,17),(77,36,19),(136,70,32)]]
    body,ink = colors(bases[s],48),colors(inks[s],32)
    aa = [a*(1-t)+b*t for a in body[[6,16,26,36]] for b in ink[[5,13,21,29]] for t in np.arange(1,12)/12]
    return np.rint(np.vstack([body,ink,aa])).astype(np.uint8)

grid = np.random.default_rng(592).uniform(-1,1,(64,64,64)).astype('f')
def noise(x,y,z,f):
    def mix(a,b,t):
        return a+(b-a)*t
    def prepare(u):
        u = u*f
        i = np.floor(u)
        t = u-i
        i = i.astype(int)
        return i%64,(i+1)%64,t*t*(3-2*t)
    i,j,a = prepare(x)
    k,l,b = prepare(y)
    m,n,c = prepare(z)
    def layer(h):
        return mix(mix(grid[i,k,h],grid[j,k,h],a),mix(grid[i,l,h],grid[j,l,h],a),b)
    return mix(layer(m),layer(n),c)

def mask_for(name,t,pitch):
    k = 10 if '_' in name else int(name[1:])
    ss = 4
    w = pitch*ss
    mask = np.zeros((w,w),np.uint8)
    f = t['scale']*ss
    o = w*.5-t['center']*f
    points = t['xy']*f+o
    edge = np.roll(points,-1,axis=0)-points
    norm = unit(np.stack([-edge[:,1],edge[:,0]],1))
    center = points.mean(axis=0)
    r = np.min(((center-points)*norm).sum(1))
    if k==100:
        center = o
        r = np.min(((center-points)*norm).sum(1))
    def inset(d):
        prev = np.roll(norm,1,axis=0)
        return points+d*r*(norm+prev)/(1+(norm*prev).sum(1,keepdims=True))
    for d,value in [(.104,1),(.104+(.044 if k==100 else .028),0)]:
        paint(mask,inset(d),value)
    def diamond(p,a,b):
        paint(mask,[p-a,p+b,p+a,p-b])
    if k!=100:
        for P,Q in zip(inset(.115),np.roll(inset(.115),-1,axis=0)):
            up = unit(center-P)
            side = np.array([up[1],-up[0]])
            def jewel(x,y,h,b):
                diamond(P+r*(up*x+side*y),up*r*h,side*r*b)
            jewel(.087,0,.176,.061)
            jewel(.089,0,.071,.023)
            jewel(.31,0,.036,.027)
            along = unit(Q-P)
            inner = np.array([-along[1],along[0]])
            mid = (P+Q)*.5
            diamond(mid,along*.108*r,inner*.05*r)
            diamond(mid,along*.049*r,inner*.023*r)
            for sign in [-1,1]:
                diamond(mid+along*sign*.155*r,along*.022*r,inner*.022*r)
                start = mid+along*sign*.16*r+inner*.044*r
                end = mid+along*sign*min(.55*r,np.linalg.norm(Q-P)*.36)+inner*.044*r
                paint(mask,[start,(start+end)/2+.012*r*inner,end,(start+end)/2-.012*r*inner])
    if k==4:
        for i,p in zip(t['face'],points):
            glyphs(mask,str(i+1),center+(p-center)*.421,.635*r,unit(p-center))
        for p in points:
            u = unit(p-center)
            diamond(center+u*r*.102,u*r*.205,np.array([u[1],-u[0]])*.059*r)
        return mask.reshape(pitch,ss,pitch,ss).mean((1,3))
    label = t['label']
    single = len(label)==1
    width = .95 if single else .82
    h = r*{6:1.15,8:1.22,10:1.3 if single else 1.03,12:1.18 if single else 1.01,
           20:1.22 if single else 1.01,100:1.21 if single else .99}[k]
    if k in (8,20):
        center[1]-=.075*r if single else .17*r
    if k==10:
        center = o+np.array([0,-.122])*f
        width = .86 if single else .78
    if k==100:
        width = .88 if single else .8
        if len(label)==3:
            h = .78*r
            width = .72
    underline = ('6' in label or '9' in label) and all(c in '0698' for c in label)
    if underline:
        if k in (8,20):
            h = r*1.06
        center[1]+=.067*h
    glyphs(mask,label,center,h,width=width,underline=underline)
    return mask.reshape(pitch,ss,pitch,ss).mean((1,3))

def bake(name):
    v,tiles,radius,rounding,pitch = design(name)
    output = folder(name)
    output.mkdir(exist_ok=True)
    atlases = [np.full((SIZE,SIZE),12 if i!=2 else 35,np.uint8) for i in range(3)]
    rng = np.random.default_rng(401)
    # Reserve the bottom eight pixels for the polished edge material.
    for s,atlas in enumerate(atlases):
        atlas[:10] = np.clip(48 + (18 if s!=2 else 11)+rng.normal(0,1.8,(10,SIZE)),48,79)
    for t in tiles:
        x0,y0 = np.rint(t['offset']-pitch/2).astype(int)
        a = mask_for(name,t,pitch)
        u = (np.arange(pitch,dtype='f')+.5-pitch/2)/t['scale']
        m,b = t['frame'].astype('f')
        c = (t['normal']+t['center']@t['frame']).astype('f')
        x,y,z = [c[i]+u[None,:]*m[i]+u[:,None]*b[i] for i in range(3)]
        x,y,z = [q*min(t['scale']/115,2.4) for q in (x,y,z)]
        clouds = noise(x,y,z,2.8)
        medium = noise(x,y,z,7.5)
        grain = noise(x,y,z,18)
        dust = noise(x,y,z,42)
        fine = rng.normal(0,1,x.shape)
        vein = x*2.65+y*1.3-z*.43+1.1*clouds+.43*medium+.14*grain+.054*dust
        bands = np.abs(np.sin(vein*3.55))
        line = np.maximum(1-bands*6,0)**2
        marble = .4+.22*clouds+.10*medium+.047*grain+.04*dust+.015*fine+.07*np.sin(vein*10)+.25*line
        crack = np.abs(noise(x+grain*.033,y+dust*.009,z,3.9))
        stone = .3+.16*clouds+.046*medium+.013*fine+.18*np.exp(-crack*17)+.26*np.exp(-crack*130)
        bone = .788+.101*clouds+.046*medium+.032*grain+.02*fine-.06*bands-.245*np.maximum(dust-.44,0)*2
        # A dark recess and a thin directional highlight around the inlay.
        surround = np.maximum.reduce([np.roll(a,p,(0,1)) for p in [(1,0),(-1,0),(0,1),(0,-1)]])
        shade = np.roll(a,1,0)-np.roll(a,-1,0)
        for s,body in enumerate([marble,stone,bone]):
            base = np.clip(body*47 - surround*(13 if s!=2 else 5),0,47).astype(int)
            ink = np.clip((22,24,7)[s]+3.8*clouds+1.8*grain+.8*fine+shade*7,0,31).astype(int)
            blend = np.rint(12*a).astype(int)
            aa = 80 + (np.clip((base-1)//10,0,3)*4+ink//8)*11+blend-1
            result = np.where(blend==0,base,np.where(blend==12,48+ink,aa))
            atlases[s][y0:y0+pitch,x0:x0+pitch] = result
    for s,skin in enumerate(SKINS):
        save_png(output/(name+'_'+skin+'.png'),atlases[s],palette(s))
    print('Painted',name,flush=True)

if __name__=='__main__':
    for name in sys.argv[1:] or NAMES:
        bake(name)
