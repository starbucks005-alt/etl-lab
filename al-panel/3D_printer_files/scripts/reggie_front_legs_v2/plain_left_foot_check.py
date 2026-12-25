from plain_left_foot import *; from export import screws,write,bed; from scipy.spatial import cKDTree
vol=lambda m:round(m.volume(),2)
a,b=pair(); leg,foot=a['leg'],a['foot']; n=np.array([0,sa,ca]); s=screws(a)
print('clash leg/foot',vol(leg^foot),'screws/foot',vol(s^foot),'screws/leg',vol(s^leg)); print('slide on',[(d,vol(leg^foot.translate(tuple(-n*d)))) for d in(1,3,6,9,12,15,20)])
# space the reader cut leaves behind: is it closed off by the foot? thinnest foot wall in front of it
gap=(b['leg']-a['leg']); W=np.array(gap.to_mesh64().vert_properties)[:,:3]; V,F,K=a['src']
print('empty space is under his skin by at least',round(min(cKDTree(np.array(foot.to_mesh64().vert_properties)[:,:3]).query(W)[0]),2), 'gap box',[round(x,1) for x in gap.bounding_box()])
for z in(40,45,50,54,57): 
    t=ray(*[np.array(q) for q in(a['foot'].to_mesh64().vert_properties,)][0:1],np.array(a['foot'].to_mesh64().tri_verts).astype(int),(133,0,z),(0,1,0)) if 0 else None
m=a['foot'].to_mesh64(); W=np.array(m.vert_properties)[:,:3]; G=np.array(m.tri_verts).astype(int)
for z in(38,44,48,52,55): print(' foot front wall at z',z,[round(float(x),1) for x in ray(W,G,(133,0,z),(0,1,0))[:4]])
c=W[G].mean(1); nr=np.cross(W[G[:,1]]-W[G[:,0]],W[G[:,2]]-W[G[:,0]]); ar=np.linalg.norm(nr,axis=1); ok=ar>.2; c,nr=c[ok],nr[ok]/ar[ok][:,None]; rng=np.random.default_rng(1); out=[]
for i in rng.choice(len(c),4000,False):
    t=ray(W,G,c[i]-nr[i]*.01,-nr[i]); t=t[t>0]
    if len(t): out.append((round(float(t[0]),2),*c[i].round().tolist()))
out.sort(); print('thinnest',out[:14],'under 1.2:',sum(x[0]<1.2 for x in out),'of',len(out))
import os; os.makedirs('outp',exist_ok=True); p='outp/5_Reggie_front_left_foot_plain_v1.3mf'
if not os.path.exists(p): V,T,L=colors(a,1); print(write(p,bed(V),T,L),np.ptp(V,axis=0).round(1).tolist(),np.bincount(L,minlength=4))
from export import stl
if not os.path.exists('outp/foot.stl'): stl('outp/foot.stl',*colors(a,1)[:2])
