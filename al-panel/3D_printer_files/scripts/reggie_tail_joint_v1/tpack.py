# lay the pieces out the way they print, write one copper print file and check it
from tbase import *
import pickle,sys
D=pickle.load(open('tf.pkl','rb'));m={k:mk(*D[k]) for k in('sock','ball','up','dn','keep','hold')}
r={'sock':(0,0,0),'ball':(180,0,0),'up':(0,0,0),'dn':(90,0,0),'keep':(-90,0,0),'hold':(0,0,0)}
def put(k,x,y):
    q=m[k].rotate(r[k]);b=q.bounding_box();return q.translate((x-(b[0]+b[3])/2,y-(b[1]+b[4])/2,-b[2]))
L=dict(plate=put('sock',80,75),ball=put('ball',190,60),clamp_top=put('up',190,135),clamp_bottom=put('dn',80,160),guide=put('keep',145,190),h1=put('hold',200,185),h2=put('hold',225,185),h3=put('hold',200,210),h4=put('hold',225,210))
if __name__=='__main__':
    import scipy.sparse as sp,scipy.sparse.csgraph as gr
    J_=mf.JoinType.Round;k=sys.argv[1];q=L[k];b=q.bounding_box();v,f=gm(q);v=v.astype(float)
    _,ix=np.unique(v,axis=0,return_inverse=True);g=ix.ravel()[f];N=ix.max()+1;n,l=gr.connected_components(sp.coo_matrix((np.ones(2*len(g)),(np.r_[g[:,0],g[:,1]],np.r_[g[:,1],g[:,2]])),(N,N)),False)
    w=np.bincount(l[g[:,0]],np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]]))/6,n)
    out=[f'{k}: size {np.round(np.array(b[3:])-b[:3],1)} cm3 {q.volume()/1000:.1f} pieces {(w>0).sum()} sealed pockets {np.round(-w[w<0],2)} on bed mm2 {q.slice(.1).area():.0f}']
    for t in(1.2,1.6,2.):
        R=[]
        for z in np.arange(b[2]+.1,b[5],.5):
            c=q.slice(float(z));a=[p for p in (c-c.offset(-t/2,J_).offset(t/2+.03,J_)).decompose() if p.area()>.6]
            if a: M=max(a,key=lambda p:p.area());R.append((round(sum(p.area() for p in a),1),round(float(z-b[2]),1),[round(x-y,1) for x,y in zip(M.bounds(),[b[0],b[1]]*2)]))
        out.append(f'  under {t}: {len(R)} layers, worst {sorted(R,key=lambda e:-e[0])[:4]}')
    print('\n'.join(out))
