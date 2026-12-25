"""Takes Dr. O's Reggie_robot_v1 model, stands him straight and flat, and marks every bit of skin black, tan, brown or copper with clean curved edges.
Writes skin.npz: V, F, L (0 black, 1 tan, 2 brown, 3 copper). All ideas and decisions are Dr. O's."""
import numpy as np, manifold3d as mf; from scipy.spatial import cKDTree
d=np.load('newq.npz'); P=d['q']*.08; F=d['F']; c=np.load('newcol.npz'); a=np.radians(23.55); R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
SOLE=.55; H=203.; k=H/(P[:,2].max()-SOLE); YS=9.5
def place(P): return (P@R.T+[17.8,YS,-SOLE])*k
V=place(P); C=place(c['C'])
m=mf.Manifold(mf.Mesh64(V,F.astype(np.uint64))); m=m.trim_by_plane((0,0,1),0); m=max(m.decompose(),key=lambda q:q.volume()); g=m.to_mesh64(); V=np.array(g.vert_properties)[:,:3]; F=np.array(g.tri_verts).astype(int)
T=cKDTree(C); met=c['met'].astype(float); lum=c['lum'].astype(float); pk=c['pink'].astype(float)
tongue=(C[:,1]<-76.5)&(C[:,2]<140)
IND=np.stack([(lum<6.2),(lum>=8.6),(lum>=6.2)&(lum<8.6)],1).astype(float)
def fields(X):
    d_,j=T.query(X,k=40); w=np.exp(-(d_/1.0)**2); ws=w/w.sum(1,keepdims=True); d2=np.exp(-(d_/.8)**2); d2/=d2.sum(1,keepdims=True)
    cu=((np.maximum(met[j]-2.0,-2.0)/5.0)*d2).sum(1); tg=((pk[j]*tongue[j])*d2).sum(1)-.45; cu=np.maximum(cu,tg)
    s=(IND[j]*ws[:,:,None]).sum(1); return np.c_[cu,s[:,2]-np.maximum(s[:,0],s[:,1])-.04,s[:,0]-s[:,1]]
def lab(G): return np.where(G[:,0]>0,3,np.where(G[:,1]>0,2,np.where(G[:,2]>0,0,1)))
def split(V,F,G,mark):
    "splits the marked edges in the middle and keeps the skin closed"
    n=len(V); E={}; new=[]
    def mid(a,b):
        q=(min(a,b),max(a,b))
        if q not in mark: return None
        if q not in E: E[q]=n+len(new); new.append(q)
        return E[q]
    O=[]; L2=lambda a,b:((V[a]-V[b])**2).sum() if a<n and b<n else 0
    for f in F.tolist():
        m_=[mid(f[i],f[(i+1)%3]) for i in range(3)]; c_=sum(x is not None for x in m_)
        if c_==0: O.append(f); continue
        if c_==3: O+=[[f[0],m_[0],m_[2]],[f[1],m_[1],m_[0]],[f[2],m_[2],m_[1]],m_]; continue
        i=next(i for i in range(3) if m_[i] is not None and (c_==1 or m_[(i+1)%3] is not None)); p,q,r=f[i],f[(i+1)%3],f[(i+2)%3]; x=m_[i]
        if c_==1: O+=[[p,x,r],[x,q,r]]
        else: y=m_[(i+1)%3]; O+=[[x,q,y],[p,x,y],[p,y,r]]
    q=np.array(new); X=(V[q[:,0]]+V[q[:,1]])/2; return np.vstack([V,X]),np.array(O),np.vstack([G,fields(X)])
def edges(F): e=np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); return np.unique(e,axis=0)
G=fields(V)
for it in range(9):
    e=edges(F); l=np.linalg.norm(V[e[:,0]]-V[e[:,1]],axis=1); L=lab(G); M=(V[e[:,0]]+V[e[:,1]])/2; cand=l>.75; Lm=np.full(len(e),-1); Lm[cand]=lab(fields(M[cand])); hot=cand&((L[e[:,0]]!=L[e[:,1]])|(Lm!=L[e[:,0]])); hot|=l>6; print(it,len(F),hot.sum(),flush=True)
    if hot.sum()<50: break
    V,F,G=split(V,F,G,set(map(tuple,e[hot].tolist())))
def cut(V,F,G,i):
    "moves the border onto the zero line of field i, by snapping near corners and splitting the rest"
    g=G[:,i].copy(); e=edges(F); s=g[e[:,0]]*g[e[:,1]]<0; e=e[s]; t=g[e[:,0]]/(g[e[:,0]]-g[e[:,1]]); near=np.where(t<.12,e[:,0],np.where(t>.88,e[:,1],-1)); g[near[near>=0]]=0
    s=g[e[:,0]]*g[e[:,1]]<0; e=e[s]; t=(g[e[:,0]]/(g[e[:,0]]-g[e[:,1]]))[:,None]; n=len(V); I={tuple(q):n+k for k,q in enumerate(e.tolist())}
    V=np.vstack([V,V[e[:,0]]*(1-t)+V[e[:,1]]*t]); G=np.vstack([G,G[e[:,0]]*(1-t)+G[e[:,1]]*t]); g=np.r_[g,np.zeros(len(e))]; O=[]
    for f in F.tolist():
        m_=[I.get((min(f[j],f[(j+1)%3]),max(f[j],f[(j+1)%3]))) for j in range(3)]; c_=sum(x is not None for x in m_)
        if c_==0: O.append(f); continue
        j=next(j for j in range(3) if m_[j] is not None and (c_==1 or m_[(j+1)%3] is not None)); p,q,r=f[j],f[(j+1)%3],f[(j+2)%3]; x=m_[j]
        if c_==1: O+=[[p,x,r],[x,q,r]]
        else: y=m_[(j+1)%3]; O+=[[x,q,y],[p,x,y],[p,y,r]]
    G[:,i]=g; return V,np.array(O),G
cl={}
S=[]
for i in range(3): 
    V,F,G=cut(V,F,G,i); 
sg=np.stack([np.where(np.abs(G[F,i]).max(1)>0,np.take_along_axis(G[F,i],np.abs(G[F,i]).argmax(1)[:,None],1)[:,0],-1) for i in range(3)],1); L=lab(sg)
# islands too small to print go to the color around them
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
A=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)/2
E={}
for i,f in enumerate(F.tolist()):
    for j in range(3): E[(f[j],f[(j+1)%3])]=i
nb=np.array([[E[(f[(j+1)%3],f[j])] for j in range(3)] for f in F.tolist()]); I=np.repeat(np.arange(len(F)),3); J=nb.reshape(-1)
for r in range(4):
    s=L[I]==L[J]; n,g=connected_components(coo_matrix((np.ones(s.sum()),(I[s],J[s])),(len(F),)*2),False); ar=np.bincount(g,A,n); lim=np.array([1.6,1.6,2.5,1.0])[L[np.unique(g,return_index=True)[1]]]; small=ar<lim
    if not small.any(): break
    ln=np.linalg.norm(V[F]-V[np.roll(F,-1,1)],axis=2).reshape(-1); W=np.zeros((n,4)); h=~s; np.add.at(W,(g[I[h]],L[J[h]]),ln[h]); L=np.where(small[g],W.argmax(1)[g],L); print('small islands',small.sum())
m=mf.Manifold(mf.Mesh64(V,F.astype(np.uint64))); print(m.status(),len(V),len(F),V.min(0).round(2),V.max(0).round(2),'cm3',m.volume()/1000,'area share',np.bincount(L,A)/A.sum())
np.savez_compressed('skin.npz',V=V,F=F,L=L)
s=V[(V[:,2]<3)]; print([(sx,sy,s[(np.sign(s[:,0])==sx)&(np.sign(s[:,1])==sy)].min(0).round(1),s[(np.sign(s[:,0])==sx)&(np.sign(s[:,1])==sy)].max(0).round(1)) for sx in(-1,1) for sy in(-1,1)])
