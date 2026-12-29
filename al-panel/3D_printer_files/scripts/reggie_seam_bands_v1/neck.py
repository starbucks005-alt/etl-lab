import sys as _s;_k=_s.argv[1]
exec(open('band/check.py').read().split("print('INSIDE")[0])
from PIL import Image,ImageDraw
k=_k
m=O[k];b=m.bounding_box();r=[]
for z in np.linspace(b[2]+.5,b[5]-.5,14):
    s=m.slice(float(z));base=len([p for p in s.decompose() if p.area()>.5]);w=0
    for t in(1.,1.4,1.8,2.2,2.5,2.8):
        n=len([p for p in s.offset(-t/2,J).decompose() if p.area()>.02])
        if n>base: break
        w=t
    r.append((round(float(z),1),base,w))
print(k,'height, parts in the slice, wall at least (mm):',r)
