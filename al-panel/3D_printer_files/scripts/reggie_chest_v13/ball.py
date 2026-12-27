import sys;sys.path.insert(0,"/tmp/claude-0/s/628702859433/scratchpad")
import pickle,numpy as np,sys
exec(open('parts13.py').read().split('# ---- strap')[0].split("exec(")[0])
from scipy.ndimage import distance_transform_edt as edt,label,find_objects
from PIL import Image,ImageDraw
F_,key,z0,z1=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]);h=.35;pad=2.1;t=1.0
m=ld(pickle.load(open(F_,'rb'))[key]);b=np.array(m.bounding_box());lo=np.array([b[0]-2,b[1]-2]);n=np.ceil((b[3:5]-b[:2]+4)/h).astype(int)
zs=np.arange(z0-pad+h/2,z1+pad,h);g=np.zeros((len(zs),n[1],n[0]),bool);K=4
for i,z in enumerate(zs):
    if z<b[2]: g[i]=g[i];continue
    im=Image.new('1',(int(n[0]),int(n[1])));d=ImageDraw.Draw(im)
    acc=np.zeros((n[1],n[0]),bool)
    for p in m.slice(float(z)).to_polygons():
        im=Image.new('1',(int(n[0]),int(n[1])));ImageDraw.Draw(im).polygon([tuple(q) for q in ((p-lo)/h-.5)],fill=1);acc^=np.asarray(im)
    g[i]=acc
if z0<=b[2]+.01: g[zs<b[2]]=g[np.argmax(zs>=b[2])]      # the plate side is not an edge
d=edt(g).astype(np.float32)*h;core=d>=t/2+h*.35;op=edt(~core).astype(np.float32)*h<=t/2+h*1.3;thin=g&~op;del d,core,op
l,k=label(thin,np.ones((3,3,3)));sz=np.bincount(l.ravel())*h**3;sz[0]=0;F=find_objects(l);out=[]
for i in np.argsort(-sz):
    if sz[i]<.8: break
    s=F[i-1];a=[zs[s[0].start],lo[1]+s[1].start*h,lo[0]+s[2].start*h];e=[zs[s[0].stop-1],lo[1]+s[1].stop*h,lo[0]+s[2].stop*h]
    if a[0]>z1 or e[0]<z0: continue
    out.append((round(sz[i],1),[round(a[2]),round(e[2])],[round(a[1]),round(e[1])],[round(a[0]),round(e[0])]))
print(key,z0,z1,'cannot hold a 1 mm ball: spots',len(out),'mm3',round(sum(o[0] for o in out)));print('\n'.join('  %s x%s y%s z%s'%o for o in out[:16]))

rows=[]
keep_=np.isin(l,[i for i in range(1,len(sz)) if sz[i]>=.3])
for i in range(len(zs)):
    if not(z0<=zs[i]<z1): continue
    for j in np.where(keep_[i].any(1))[0]:
        r=np.flatnonzero(np.diff(np.concatenate([[0],keep_[i,j].astype(np.int8),[0]])))
        for a_,e_ in r.reshape(-1,2): rows.append((lo[0]+a_*h,lo[0]+e_*h,lo[1]+j*h,lo[1]+(j+1)*h,zs[i]-h/2,zs[i]+h/2))
np.save(f'c13/runs_{int(z0)}.npy',np.array(rows).reshape(-1,6))
