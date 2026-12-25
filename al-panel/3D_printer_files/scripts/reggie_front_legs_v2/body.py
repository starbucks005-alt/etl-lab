"""Reggie's front body v10, rebuilt from outlines read every 4 mm, in the left leg's own coordinates. For pictures and for how the arm lies on it."""
import pickle,numpy as np; from skimage.draw import polygon2mask; from skimage.measure import marching_cubes; from scipy.ndimage import distance_transform_edt as edt,gaussian_filter
OFF=np.array([-84.18,204.69]); Z0=160.05-13.1
def load_body(h=1.2,smooth=True):
    P=pickle.load(open('more.pkl','rb'))['picture']; b=np.array([10,-180.]); n=(210,160); SD=[]; Z=[]
    for z,ps in P:
        g=np.zeros(n,bool)
        for p in ps: g|=polygon2mask(n,(p-b)/h-.5)
        SD.append(np.where(g,edt(g)-.5,-(edt(~g)-.5))); Z.append(z)
    zz=np.arange(Z[0]-1.2,Z[-1]+1.3,h); Z=np.array(Z); A=np.stack([(lambda i,t:SD[i]*(1-t)+SD[i+1]*t)(*(lambda i:(i,np.clip((z-Z[i])/(Z[i+1]-Z[i]),0,1)))(int(np.clip(np.searchsorted(Z,z)-1,0,len(Z)-2)))) for z in zz],-1).clip(-6,6)
    A=gaussian_filter(A,.9)+np.clip((zz-22)/15,0,1)*1.1 if smooth else A
    A[:,:,0]=-3;A[:,:,-1]=-3
    v,f,_,_=marching_cubes(A,0); v=v*h+[b[0]+h/2,b[1]+h/2,zz[0]]; v[:,2]=np.maximum(v[:,2],13.1)
    v=v+[OFF[0],OFF[1],Z0]; return v,f
if __name__=='__main__':
    v,f=load_body(); print(len(v),len(f),v.min(0),v.max(0)); a=v[f]; print('signed',np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2])).sum()/6000); np.savez('body.npz',v=v,f=f)
    from base import ray
    V=v; 
    for z in range(160,250,8): print(z,[round(200-float(ray(v,f,(200,y,z),(-1,0,0))[0]),1) if len(ray(v,f,(200,y,z),(-1,0,0))) else None for y in(130,140,150,160,170,180)])
