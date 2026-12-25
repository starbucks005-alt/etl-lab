import pickle; from plan import *; from facts import who; from PIL import Image,ImageDraw,ImageFont; import scipy.sparse as sp
P=pickle.load(open('pieces.pkl','rb')); RG=RGB.astype(float); W_=np.array((240,240,236.)); HID=np.array((168,168,172.))
i=np.argwhere(C>=0); p=LO+(i+.5)*H; k=C[C>=0].astype(int)
hd=np.array(COL_HI[0])@p.T-COL_HI[1]>0
_,q=T.query(p,k=9); k2=np.array([np.bincount(r,minlength=4).argmax() for r in k[q]]); 
sh=(p[:,1]<-185)&(p[:,2]>218)&(p[:,2]<289)&(np.abs(p[:,0]+5)<48)&(k==3)
from scipy.spatial import ConvexHull
def hull(pts,g): h=pts[ConvexHull(pts).vertices]; c=h.mean(0); return mf.CrossSection([h]).offset(g,mf.JoinType.Round)
hs=sh&(p[:,2]>226); S2=mf.CrossSection([p[hs][:,[0,2]][ConvexHull(p[hs][:,[0,2]]).vertices]]); heart=p[(p[:,1]<-190)&(k==1)&(np.abs(p[:,0]+5)<20)&(p[:,2]>236)&(p[:,2]<272)][:,[0,2]]
S2=S2.offset(-6,mf.JoinType.Round).offset(11,mf.JoinType.Round)      # the hatch: 5 mm bigger all round than the drawn shield, so the round board passes
_t=np.linspace(0,2*np.pi,90,endpoint=False); HEART=mf.CrossSection([np.c_[-(16*np.sin(_t)**3)-3,(13*np.cos(_t)-5*np.cos(2*_t)-2*np.cos(3*_t)-np.cos(4*_t))+260][::1]]); HEART=HEART if HEART.area()>0 else mf.CrossSection([np.c_[(16*np.sin(_t)**3)-3,(13*np.cos(_t)-5*np.cos(2*_t)-2*np.cos(3*_t)-np.cos(4*_t))+260]])
def tube(cs,y0,y1): m=MM.extrude(cs,y1-y0); return m.transform(np.array([[1,0,0,0],[0,0,-1,y1],[0,1,0,0]],float))
def fcol(V,F):
    c=V[F].mean(1); d,j=T.query(c); X=RG[k2[j]]; X[d>1.9]=HID; return X
def nrm(V,F):
    a=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); a/=np.linalg.norm(a,axis=1)[:,None]+1e-12; A_=sp.csr_matrix((np.ones(F.size),(F.ravel(),np.repeat(np.arange(len(F)),3))),(len(V),len(F))); v=A_@a; f=v[F].mean(1); f/=np.linalg.norm(f,axis=1)[:,None]+1e-12; v=A_@f; g=v[F].mean(1); g/=np.linalg.norm(g,axis=1)[:,None]+1e-12
    o=(a*g).sum(1)>.55; a[o]=g[o]; return a
def draw(parts,view,W,HH,ss=2,mar=.95,bg=(236,234,230)):
    f=np.array(view,float); f/=np.linalg.norm(f); r=np.cross((0,0,1),f); r/=np.linalg.norm(r); u=np.cross(f,r); R=np.stack([r,u,f]); A_=np.vstack([q[0] for q in parts])@R.T; lo,hi=A_.min(0),A_.max(0); c=(lo+hi)/2; w,h=W*ss,HH*ss; s=min(w/(hi-lo)[0],h/(hi-lo)[1])*mar
    z=np.full((h,w),-1e9); im=np.full((h,w,3),bg,float); L=np.array([-.45,.55,.7]);L/=np.linalg.norm(L); L2=np.array([.7,.1,.6]);L2/=np.linalg.norm(L2)
    for V,F,Cc in parts:
        Q=V@R.T; t=np.stack([(Q[:,0]-c[0])*s+w/2,h/2-(Q[:,1]-c[1])*s,Q[:,2]],1)[F]; n=nrm(V,F)@R.T; g=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,2]; ok=np.where(g<0)[0]; li=.42+.5*np.clip(n@L,0,1)+.16*np.clip(n@L2,0,1)
        for i_ in ok:
            q=t[i_]; x0,x1=int(max(0,np.ceil(q[:,0].min()-.5))),int(min(w-1,q[:,0].max()+.5)); y0,y1=int(max(0,np.ceil(q[:,1].min()-.5))),int(min(h-1,q[:,1].max()+.5))
            if x1<x0 or y1<y0: continue
            X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
            if abs(d)<1e-9: continue
            a=((q[1,1]-q[2,1])*(X-q[2,0])+(q[2,0]-q[1,0])*(Y-q[2,1]))/d; b=((q[2,1]-q[0,1])*(X-q[2,0])+(q[0,0]-q[2,0])*(Y-q[2,1]))/d; e=1-a-b; m=(a>=-.02)&(b>=-.02)&(e>=-.02); zz=a*q[0,2]+b*q[1,2]+e*q[2,2]; sub=z[y0:y1+1,x0:x1+1]; m&=zz>sub; sub[m]=zz[m]; im[y0:y1+1,x0:x1+1][m]=Cc[i_]*li[i_]
    pj=lambda P3:(((np.asarray(P3)@R.T)[0]-c[0])*s/ss+W/2,HH/2-((np.asarray(P3)@R.T)[1]-c[1])*s/ss)
    return Image.fromarray(np.clip(im,0,255).astype(np.uint8)).resize((W,HH),Image.LANCZOS),pj
def parts():
    o={}; g=lambda n:MM(mf.Mesh64(P[n][0],P[n][1].astype(np.uint64)))
    for n in P:
        if n.startswith('_'): continue
        m=g(n)
        if n=='front body':
            sl=tube(S2,-260,-165)^m; s=sl; m=m-tube(S2.offset(.6,mf.JoinType.Round),-260,-165); s=big(s); hh=tube(HEART,-262,-160); m1=s-hh; m2=s^hh; pv=[]
            for q,cc in((m1,RG[3]),(m2,W_)): V,F=arr(q); X=np.tile(cc,(len(F),1)); c=V[F].mean(1); X[T.query(c)[0]>1.9]=HID*.9; pv.append((V,F,X))
            o['shield and heart']=(np.vstack([pv[0][0],pv[1][0]]),np.vstack([pv[0][1],pv[1][1]+len(pv[0][0])]),np.vstack([pv[0][2],pv[1][2]])); m=big(m)
        V,F=arr(m); o[n]=(V,F,fcol(V,F))
    return o
OFF={'head':(0,-120,130),'collar ring':(0,-70,75),'name tag':(0,-190,-15),'shield and heart':(0,-150,-15),'front body':(0,-55,0),'middle body':(0,50,0),'rear body':(0,150,0),'tail':(0,240,45),'front_left leg':(125,-70,-45),'front_left foot':(125,-70,-105),'front_right leg':(-140,-90,-45),'front_right foot':(-140,-90,-105),'rear_left leg':(125,165,-45),'rear_left foot':(125,165,-105),'rear_right leg':(-140,165,-45),'rear_right foot':(-140,165,-105)}
if __name__=='__main__':
    o=parts(); pickle.dump(o,open('colored.pkl','wb')); print({k:len(v[1]) for k,v in o.items()})
    im,_=draw(list(o.values()),(.78,-.6,.2),1100,1000,1); im.save('asm.png')
    im,_=draw([(v[0]+np.array(OFF[n],float),v[1],v[2]) for n,v in o.items()],(.78,-.6,.2),1300,1000,1); im.save('exp.png')
