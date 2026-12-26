# Reggie's middle torso, Dr. O's colors: black and cocoa brown at both ends, more oak in the middle. The shape is not touched.
import sys
sys.argv=['x','0'];src=open('trend2.py').read();exec(src[:src.index("views=[")])
from tbase import *
from PIL import Image
from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc,median_filter
V,T,C=load3(FM);tri=V[T];n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);A=np.linalg.norm(n,axis=1)/2;c=tri.mean(1);n/=2*A[:,None]+1e-12
r=c[:,:2]-135;R0=np.linalg.norm(r,axis=1);out=(n[:,:2]*r).sum(1)/R0>.12
# unrolled map: columns round the body (1 mm), rows along it (1 mm)
NT,NZ=640,168;th=np.arctan2(r[:,0],-r[:,1]);ti=(th/(2*np.pi)*NT)%NT
rm=np.zeros((NT,NZ));w=np.zeros_like(rm)
for f_ in(0,1,2,None):
    p=c if f_ is None else tri[:,f_];q=p[:,:2]-135;t=((np.arctan2(q[:,0],-q[:,1])/(2*np.pi)*NT)%NT).astype(int)%NT;z=np.clip(p[:,2],0,NZ-1).astype(int)
    np.add.at(rm,(t[out],z[out]),np.linalg.norm(q,axis=1)[out]);np.add.at(w,(t[out],z[out]),1)
G=lambda a,s:gf(a,s,mode=('wrap','nearest'));hm=G(rm,.8)/(G(w,.8)+1e-9);hm=np.where(G(w,.8)>1e-4,hm,0);hp=hm-G(hm,5)
gt=np.gradient(hp,axis=0);gz=np.gradient(hp,axis=1);cl=lambda a:np.clip(a,-.3,.3);gt,gz=cl(gt),cl(gz)
a,b,d=G(gt*gt,9),G(gt*gz,9),G(gz*gz,9);ph=.5*np.arctan2(2*b,a-d)+np.pi/2     # direction along the fur
ux,uz=np.cos(ph),np.sin(ph)
rng=np.random.default_rng(7);ns=G(rng.normal(size=(NT,NZ)),2.3)
I,K=np.meshgrid(np.arange(NT),np.arange(NZ),indexing='ij');acc=np.zeros_like(ns)
for s in(-1,1):
    x,z=I.astype(float),K.astype(float);px,pz=s*ux,s*uz
    for k in range(15):
        acc+=mc(ns,[x%NT,z.clip(0,NZ-1)],order=1,mode='nearest')*np.exp(-(k/11)**2)
        i_,j_=(np.round(x).astype(int))%NT,np.round(z).astype(int).clip(0,NZ-1);vx,vz=ux[i_,j_],uz[i_,j_];sg=np.sign(vx*px+vz*pz);sg[sg==0]=1;px,pz=vx*sg,vz*sg;x+=px;z+=pz
acc=acc/acc.std()+.45*G(rng.normal(size=(NT,NZ)),9)/G(rng.normal(size=(NT,NZ)),9).std()
u=acc.ravel().argsort().argsort().reshape(acc.shape)/acc.size
s_=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1));zz=np.arange(NZ);fade=s_((zz-12)/38)*s_((155-zz)/38)
OAK,BR=float(__import__('os').environ.get('OAK','.6')),.2
uf=mc(u,[ti,c[:,2].clip(0,NZ-1)],order=1,mode='grid-wrap');ff=np.interp(c[:,2],zz,fade)
new=np.where(uf>1-OAK*ff,2,np.where(uf>1-OAK*ff-BR*np.sqrt(ff),1,0))
old=np.select([C=='4',C=='0C'],[0,1],2)
belly=np.cos(th)>.55
old=np.where(out&(c[:,2]>157)&~belly&(old==2),1,old)                    # the tan line round the end of his back becomes brown
fin=np.where(out,np.maximum(old,new),old);fin=np.where((C=='1C'),2,fin);code=np.array(['4','0C','8'])[fin]
if __name__=='__main__':
    for a,b in((0,15),(15,40),(40,125),(125,150),(150,167)):
        k=out&(c[:,2]>=a)&(c[:,2]<b);print('height',a,b,{x:round(100*A[k&(code==x)].sum()/A[k].sum()) for x in('4','0C','8')})
    print('all outside',{x:round(100*A[out&(code==x)].sum()/A[out].sum()) for x in('4','0C','8')},'faces that changed on the inside',int(((code!=C)&~out&(C!='1C')).sum()))
    np.save('mid_code_%s.npy'%OAK,code)
    p=it(V,T,col(code),4000000);W=Image.new('RGB',(1600,620))
    Sm=lambda I:(np.stack([I[0][:,0]-135,I[0][:,2]-83,I[0][:,1]-135],-1)*[1,1,1],np.stack([I[1][:,0],I[1][:,2],I[1][:,1]],-1),I[2])
    for i,d in enumerate(((1,0,.25),(-1,0,.25),(0.01,0,1),(0.01,0,-1))): W.paste(view([Sm(p)],d,2.2 if i<2 else 2.,(400,620),np.array([0,0,0.])),(i*400,0))
    W.save('mid_new.png')
