"""Original wedge-serif figures. Coordinates run upward from the baseline."""
import numpy as np

def path(start,*segments):
    p = [start]
    for s in segments:
        if len(s)==2:
            p.append(s)
        else:
            a,b,c,d = map(np.array,[p[-1],s[:2],s[2:4],s[4:]])
            for t in np.arange(1,15)/14:
                p.append((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t*t*c + t**3*d)
    return np.array(p,dtype=float)

def oval(x,y,w,h):
    t = np.arange(64)*np.pi/32
    return np.stack([x+w*np.cos(t),y+h*np.sin(t)],1)

GLYPHS = {
'0':[oval(32,50,32,50), oval(32,50,15,41)],
'1':[path((2,0),(2,5),(17,10),(17,78),(1,76),(0,81),(30,100),(34,100),(34,10),(48,5),(48,0))],
'2':[path((0,0),(0,6),(17,32,45,53,44,73),(44,93,24,98,12,80),(6,68),(1,68),(4,92),(23,105,61,104,62,76),(63,54,34,37,18,16),(49,16),(61,28),(65,27),(60,0))],
'3':[path((2,6),(0,29),(5,29),(14,2,45,2,45,27),(45,42,34,49,16,48),(16,54),(48,63,50,91,29,91),(18,91,12,85,7,74),(2,75),(5,94),(31,107,59,99,59,80),(59,69,50,60,37,55),(77,51,72,0,28,0),(16,0,9,3,2,6))],
'4':[path((27,0),(27,5),(37,9),(37,26),(0,26),(0,34),(48,100),(54,100),(54,39),(65,39),(65,26),(54,26),(54,9),(64,5),(64,0)),path((12,39),(37,39),(37,75))],
'5':[path((2,7),(0,30),(5,30),(15,2,45,1,45,29),(45,48,28,54,5,52),(9,98),(50,98),(60,101),(55,82),(18,82),(16,65),(45,66,63,56,63,34),(63,1,28,-7,2,7))],
'6':[path((58,100),(60,94),(38,88,23,73,19,55),(40,72,65,58,65,33),(65,14,51,0,32,0),(11,0,0,17,0,39),(0,66,21,93,58,100)),path((18,44),(34,62,48,50,48,30),(48,1,13,-3,18,44))],
'7':[path((0,71),(4,100),(14,98),(65,98),(65,92),(45,57,35,26,32,0),(13,0),(19,30,34,59,50,82),(14,82),(5,70))],
'8':[path((18,50),(-9,64,0,100,33,100),(63,100,73,70,48,54),(81,36,66,0,32,0),(-3,0,-12,34,18,50)),path((39,59),(13,71,13,92,32,92),(50,92,52,69,39,59)),path((25,45),(56,32,54,8,33,8),(12,8,11,34,25,45))]
}
GLYPHS['9'] = [np.array([65,100])-p for p in GLYPHS['6']]

def paint(mask,p,fill=1):
    # Even-odd scan conversion in supersampled pixel coordinates.
    a = np.asarray(p)
    b = np.roll(a,1,axis=0)
    y0 = max(0,int(np.ceil(a[:,1].min()-.5)))
    y1 = min(len(mask),int(np.ceil(a[:,1].max()-.5)))
    if y0>=y1:
        return
    y = np.arange(y0,y1)[:,None]+.5
    row,edge = np.nonzero((a[:,1]>y)!=(b[:,1]>y))
    delta = b[edge]-a[edge]
    x = a[edge,0]+(row+y0+.5-a[edge,1])*delta[:,0]/delta[:,1]
    x = np.clip(np.ceil(x-.5).astype(int),0,len(mask))
    key = np.lexsort((x,row))
    for start,end in key.reshape(-1,2):
        mask[row[start]+y0,x[start]:x[end]]=fill

def glyphs(mask,label,center,h,up=(0.,1.),width=.93,underline=False):
    up = np.asarray(up)
    side = np.array([up[1],-up[0]])
    def coords(xy):
        return center+(xy/100)@np.array([h*width*side,h*up])
    widths = [48 if c=='1' else 65 for c in label]
    total = sum(widths)+10*(len(label)-1)
    cursor = -total*.5
    for c,w in zip(label,widths):
        for index,p in enumerate(GLYPHS[c]):
            paint(mask,coords(p+[cursor,-50]),int(index==0))
        cursor += w+10
    if underline:
        paint(mask,coords(np.array([[-28,-64],[-17,-59],[17,-59],[28,-64],[17,-69],[-17,-69]])))
