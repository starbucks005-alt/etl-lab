import glob
s=open('rend.py').read();exec(s.split("z=zipfile.ZipFile(")[0].replace("P=pickle.load(open('neckset.pkl','rb'));",""));exec(s[s.index("def view("):s.index("up=dict(")])
from base3 import nk,F,V,T,L
from scipy.spatial import cKDTree
Q=pickle.load(open('set13.pkl','rb'));A=pickle.load(open('neckset.pkl','rb'));B=pickle.load(open('chest.pkl','rb'))
Sd=lambda p:np.stack([p[...,0],-p[...,2],p[...,1]],-1);cu=(196,112,66)
tr=cKDTree(V[T].mean(1))
def it(v,t,col,N,fur=False):
    p,n,c=pts(np.asarray(v,float),np.asarray(t,int),np.tile(np.array(col,float),(len(t),1)),N)
    if fur:
        d,i=tr.query(p,workers=-1);c=np.where(((d<2.2)&(((p-nk)@F)[:,2]<-.6))[:,None],PAL[L[i]],PAL[0])
    return Sd(p),Sd(n),c
w=lambda v:np.asarray(v,float)@F.T+nk
D=pickle.load(open('p13b.pkl','rb'))
I=[it(w(D['chest'][0]),D['chest'][1],PAL[0],7000000,True),it(w(A['neck'][0]),A['neck'][1],PAL[0],1500000,True),it(w(D['strap'][0]),D['strap'][1],cu,1500000),it(*Q['shield'],cu,1200000)]
c0=np.array([134.,-115,148])
a=view(I,(.0,-1,.25),3.6,(720,720),c0);b=view(I,(.9,-1,.25),3.6,(720,720),c0+[14,0,0]);c=view(I,(-.9,-1,.25),3.6,(720,720),c0-[14,0,0])
W=Image.new('RGB',(2160,720));W.paste(c,(0,0));W.paste(a,(720,0));W.paste(b,(1440,0));W.save('ends.png')
