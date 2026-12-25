import numpy as np
from PIL import Image
def render(parts,view,up=(0,0,1),W=700,H=900,ss=2,scale=None,cen=None,bg=(24,26,30)):
    """parts: list of (V,F,color[n,3] or tuple)."""
    f=np.array(view,float); f/=np.linalg.norm(f); r=np.cross(up,f); r/=np.linalg.norm(r); u=np.cross(f,r)
    R=np.stack([r,u,f]); A=np.vstack([p[0] for p in parts])@R.T; lo,hi=A.min(0),A.max(0); c=(lo+hi)/2 if cen is None else np.array(cen)@R.T
    W*=ss;H*=ss; s=min(W/(hi-lo)[0],H/(hi-lo)[1])*.94 if scale is None else scale*ss
    z=np.full((H,W),-1e9); im=np.full((H,W,3),bg,float); L=np.array([-.35,.5,.8]);L/=np.linalg.norm(L)
    for V,F,C in parts:
        q=V@R.T; x=(q[:,0]-c[0])*s+W/2; y=H/2-(q[:,1]-c[1])*s; T=np.stack([x,y,q[:,2]],1)[F]; n=np.cross(q[F[:,1]]-q[F[:,0]],q[F[:,2]]-q[F[:,0]]); l=np.linalg.norm(n,axis=1); ok=np.where((n[:,2]>0)&(l>1e-12))[0]
        C=np.broadcast_to(np.array(C,float),(len(F),3))
        for i in ok:
            t=T[i]; x0,x1=int(max(0,np.floor(t[:,0].min()))),int(min(W-1,np.ceil(t[:,0].max()))); y0,y1=int(max(0,np.floor(t[:,1].min()))),int(min(H-1,np.ceil(t[:,1].max())))
            if x1<x0 or y1<y0: continue
            X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); d=(t[1,1]-t[2,1])*(t[0,0]-t[2,0])+(t[2,0]-t[1,0])*(t[0,1]-t[2,1])
            if abs(d)<1e-9: continue
            a=((t[1,1]-t[2,1])*(X-t[2,0])+(t[2,0]-t[1,0])*(Y-t[2,1]))/d; b=((t[2,1]-t[0,1])*(X-t[2,0])+(t[0,0]-t[2,0])*(Y-t[2,1]))/d; g=1-a-b
            m=(a>=-1e-6)&(b>=-1e-6)&(g>=-1e-6); zz=a*t[0,2]+b*t[1,2]+g*t[2,2]; sub=z[y0:y1+1,x0:x1+1]; m&=zz>sub
            sub[m]=zz[m]; im[y0:y1+1,x0:x1+1][m]=C[i]*(.35+.65*max(0,n[i]@L/l[i]))
    return Image.fromarray(np.clip(im,0,255).astype(np.uint8)).resize((W//ss,H//ss),Image.LANCZOS)
COL=np.array([(45,45,50),(176,126,76),(110,72,50),(235,221,184)])
def mm(M,c): 
    g=M.to_mesh64(); return np.array(g.vert_properties)[:,:3],np.array(g.tri_verts).astype(int),c
