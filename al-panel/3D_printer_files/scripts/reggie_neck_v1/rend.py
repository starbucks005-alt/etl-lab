import pickle,numpy as np,re,zipfile
from PIL import Image,ImageDraw,ImageFilter,ImageFont
P=pickle.load(open('neckset.pkl','rb'));PAL=np.array([[56,56,62],[176,126,76],[110,70,48],[235,221,184]],float)
def pts(v,t,col,N):
    a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]];n=np.cross(b-a,c-a);A=np.linalg.norm(n,axis=1);n/=A[:,None]+1e-12;g=np.random.default_rng(1);k=g.choice(len(t),N,p=A/A.sum());u=g.random((N,2));s=u.sum(1)>1;u[s]=1-u[s]
    return a[k]+u[:,:1]*(b-a)[k]+u[:,1:]*(c-a)[k],n[k],col[k]
z=zipfile.ZipFile('out/10_Reggie_neck_piece_v1.3mf').read('3D/3dmodel.model').decode();pc=np.array([int(q) for q in re.findall(r'p1="(\d)" paint',z)])
C=dict(neck=PAL[pc],testring=(200,120,70),deck=(90,130,175),plate=(120,165,120),disc=(185,150,205),bearing=(190,190,195),servo=(45,45,50),spinner=(225,185,80))
def view(S_,cam,S,wh,ctr):
    cam=np.array(cam,float);cam/=np.linalg.norm(cam);rx=np.cross([0,0,1.],cam);rx/=np.linalg.norm(rx);ry=np.cross(cam,rx);w,h=wh;im=np.full((h,w,3),244.);ls=cam+.8*ry-.5*rx;ls/=np.linalg.norm(ls)
    p,n,c=(np.concatenate([s[i] for s in S_]) for i in range(3));q=p-ctr;X=(w/2+q@rx*S).astype(int);Y=(h/2-q@ry*S).astype(int);k=(X>=0)&(X<w)&(Y>=0)&(Y<h)&(n@cam>0);o=np.argsort((q@cam)[k]);im[Y[k][o],X[k][o]]=(c*(.45+.65*np.clip(n@ls,0,1))[:,None])[k][o];return Image.fromarray(im.clip(0,255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))
up=dict(disc=125,bearing=95,deck=55,neck=0,spinner=-42,servo=-62,plate=-75,testring=-150)
L=[]
for k,d in up.items():
    v,t=P[k];col=C[k];col=col if isinstance(col,np.ndarray) else np.tile(np.array(col,float),(len(t),1));p,n,c=pts(v.astype(float),t.astype(int),col,1800000 if k=='neck' else 900000);L.append((p+[0,0,d],n,c))
im=view(L,(.35,-1,.45),3.6,(1000,1500),np.array([0,0,-30.]));im2=view([(p-[0,0,d],n,c) for (p,n,c),d in zip(L,up.values())][:-1],(.35,-1,-.75),4.6,(900,900),np.array([0,0,-30.]))
W=Image.new('RGB',(1950,1500),(244,244,244));W.paste(im,(0,0));W.paste(im2,(1040,330));W.save('exp_raw.png')
