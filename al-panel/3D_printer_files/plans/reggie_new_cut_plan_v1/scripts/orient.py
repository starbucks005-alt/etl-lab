import pickle,numpy as np; from scipy.spatial import ConvexHull; from plan import *
P=pickle.load(open('pieces.pkl','rb'))
DOWN={'head':COL_HI,'collar ring':COL_LO,'front body':BAND_F,'middle body':BAND_R,'rear body':BAND_R,'tail':TAIL}
def rot(d):               # turn direction d to point straight down
    d=np.array(d,float); d/=np.linalg.norm(d); x=np.array([1.,0,0]); x=x-d*(x@d); x=x/np.linalg.norm(x) if np.linalg.norm(x)>.1 else np.array([0,1.,0])-d*d[1]; x/=np.linalg.norm(x); return np.stack([x,np.cross(-d,x),-d])
def down(k):
    if k in DOWN:
        n=np.array(DOWN[k][0]); return -n if k in('head','collar ring','front body') else (n if k in('tail','rear body') else -n)
    if 'foot' in k: return (0,0,-1)
    return (-1,0,0) if 'left' in k else (1,0,0)
def place(k,V):
    W=V@rot(down(k)).T; hp=W[ConvexHull(W[:,:2]).vertices][:,:2]; best=None
    for a in np.radians(np.arange(0,180,1)):
        q=hp@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]); e=np.ptp(q,axis=0); s=max(e)
        if best is None or s<best[0]: best=(s,a,e)
    c,s=np.cos(best[1]),np.sin(best[1]); W=np.c_[W[:,0]*c-W[:,1]*s,W[:,0]*s+W[:,1]*c,W[:,2]]; lo,hi=W.min(0),W.max(0); W=W-[(lo[0]+hi[0])/2-135,(lo[1]+hi[1])/2-135,lo[2]]; return W,np.degrees(best[1])
if __name__=='__main__':
    for k in P:
        if k.startswith('_') or k=='name tag': continue
        W,a=place(k,P[k][0]); print('%-18s'%k,'on the bed',np.ptp(W,axis=0).round(1),'turned',a)
