from tbase import *;import pickle
J=mf.JoinType.Round;ar=lambda q:.5*(np.dot(q[:,0],np.roll(q[:,1],-1))-np.dot(q[:,1],np.roll(q[:,0],-1)))
v,f,cc,Ra,Rb=pickle.load(open('mid3.pkl','rb'));N=mk(v,f);print(N.status(),round(N.volume()/1000,1),len(N.decompose()))
Q=pickle.load(open('ringJ1.pkl','rb'));P=max(Q[9.5],key=lambda q:abs(ar(q)));p=((P-135)*[1,-1]+135+[.25,-.25])[::-1]
for z in(.1,1,2,3,4,5,6,7,7.7,8.2,9.5,152,155,157,158.5,158.9,159.1,159.3,159.5,161,163,165,166.7):
    s=N.slice(float(z));t=lambda w:[k for k in (s-s.offset(-w/2,J).offset(w/2+.02,J)).decompose() if k.area()>.3]
    print(z,'area',round(s.area()),'pieces',len(s.decompose()),'thin area under .84/1.2/1.6:',[round(sum(k.area() for k in t(w)),1) for w in(.84,1.2,1.6)],'ring touching wall' if z>159.25 else '',round((s^CS([p])).area(),1) if z>159.25 else '')

import trimesh
V0,T0,_=load3(FM);M=mk(V0,T0)
for nm,m in(('v4',M),('new',N)):
    g=m.to_mesh();t=trimesh.Trimesh(np.asarray(g.vert_properties)[:,:3],np.asarray(g.tri_verts),process=False);sh=t.split(only_watertight=False);print(nm,'shells',len(sh),'sealed pockets mm3',sorted([round(-q.volume,1) for q in sh if q.volume<-.05])[-5:])
R=mf.CrossSection([p]);from scipy.spatial import cKDTree
dn=lambda q:np.vstack([np.linspace(a,b,max(2,int(np.linalg.norm(b-a)/.2))) for a,b in zip(q,np.roll(q,-1,0))])
for z in(159.2,161,163,165,166.7):
    q=min(N.slice(z).to_polygons(),key=ar);print('smallest gap round the ring at',z,cKDTree(dn(q)).query(dn(p))[0].min().round(2))
pr=lambda m,z:mf.CrossSection.batch_boolean([mf.CrossSection([q]) for q in m.slice(z).to_polygons() if ar(q)>0]+([m.slice(z).hull()^mf.CrossSection([np.array([[66,20],[204,20],[204,75],[66,75]],float)])] if z<149 else []),mf.OpType.Add)
def rise(z):
    a,b=pr(M,z),pr(N,z)
    for g in np.arange(0,6,.1):
        if (b-a.offset(g,J)).area()<.05: return round(float(g),1)
print('outside stands out from the old skin by (mm)',{z:rise(z) for z in(127,129.5,131,133,135,138,142,146,150,154,158,160,163,166)});print('change in the middle mm2',[round((N.slice(z)-M.slice(z)).area()+(M.slice(z)-N.slice(z)).area(),2) for z in(12,30,60,90,120,130)])
