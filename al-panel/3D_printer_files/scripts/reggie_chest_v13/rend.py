import sys;sys.path.insert(0,"/tmp/claude-0/s/628702859433/scratchpad")
import glob
s=open('rend.py').read();exec(s.split("z=zipfile.ZipFile(")[0].replace("P=pickle.load(open('neckset.pkl','rb'));",""));exec(s[s.index("def view("):s.index("up=dict(")])
from base3 import nk,F,V,T,L
from scipy.spatial import cKDTree
Q=pickle.load(open('set16.pkl','rb'));A=pickle.load(open('neckset.pkl','rb'));B=pickle.load(open('chest.pkl','rb'))
Sd=lambda p:np.stack([p[...,0],-p[...,2],p[...,1]],-1);cu=(196,112,66)
tr=cKDTree(V[T].mean(1))
def it(v,t,col,N,fur=False):
    p,n,c=pts(np.asarray(v,float),np.asarray(t,int),np.tile(np.array(col,float),(len(t),1)),N)
    if fur:
        d,i=tr.query(p,workers=-1);c=np.where(((d<2.2)&(((p-nk)@F)[:,2]<-.6))[:,None],PAL[L[i]],PAL[0])
    return Sd(p),Sd(n),c
w=lambda v:np.asarray(v,float)@F.T+nk
PAL[3]=PAL[1]
itc=lambda Q:(lambda p,n,c:(Sd(p),Sd(n),c))(*pts(np.asarray(Q['chest'][0],float),np.asarray(Q['chest'][1],int),np.array([PAL[{'4':0,'8':1,'0C':2}[k]] for k in Q['code']],float),7000000))
I=[itc(Q),it(w(A['neck'][0]),A['neck'][1],PAL[0],2000000,True),it(*Q['strap'],cu,1500000),it(*Q['armL'],cu,500000),it(*Q['armR'],cu,500000),it(*Q['shield'],cu,900000),it(w(B['switch'][0]),B['switch'][1],(25,25,28),100000)]
import sys
c0=np.array([134.,-85,113]);k=int(sys.argv[1]);d_,z_=[((.75,-1,.25),3.4),((1,-.12,.15),3.7),((-.75,-1,.25),3.4),((-1,-.12,.15),3.7)][k]
view(I,d_,z_,(900,980),c0).save(f'c13/v{k}.png')
