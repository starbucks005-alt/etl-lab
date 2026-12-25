import pickle,re; from plan import *; from skimage.draw import polygon2mask
from scipy.spatial import ConvexHull
P=pickle.load(open('pieces.pkl','rb')); i=np.argwhere(C>=0); p=LO+(i+.5)*H; k=C[C>=0]
def who(p):
    w=np.full(len(p),'',object); dot=lambda n,o:p@np.array(n)-o
    hd=dot(*COL_HI)>0; cr=~hd&(dot(*COL_LO)>0); fb=~hd&~cr&(dot(*BAND_F)>0); mb=~hd&~cr&~fb&(dot(*BAND_R)>0); tl=~(hd|cr|fb|mb)&(dot(*TAIL)<0)&(p[:,2]>331)
    w[:]='rear body'; w[hd]='head'; w[cr]='collar ring'; w[fb]='front body'; w[mb]='middle body'; w[tl]='tail'
    for a,(x,q) in LEG.items():
        m=((p[:,0]>x) if x>0 else (p[:,0]<x)); g=polygon2mask((760,660),np.array(q)-[-376,-10]); y=np.clip((p[:,1]+376).astype(int),0,759); z=np.clip((p[:,2]+10).astype(int),0,659); m&=g[y,z]; cut=ANK_F if 'front' in a else ANK_R
        w[m&(p[:,2]>=cut)]=a+' leg'; w[m&(p[:,2]<cut)]=a+' foot'
    return w
if __name__=='__main__':
    w=who(p)
    for n in sorted(set(w)): b=np.bincount(k[w==n],minlength=4); print('%-18s'%n,'black %d%% tan %d%% brown %d%% copper %d%%'%tuple((100*b/b.sum()).round()))
    # solid sections of each leg
    y=LO[1]+(np.arange(A.shape[1])+.5)*H; x=LO[0]+(np.arange(A.shape[0])+.5)*H
    for a,(xp,q) in LEG.items():
        r=[]
        for z in range(int(56 if 'rear' in a else 78),236,6):
            s=A[:,:,int((z-LO[2])/H)].copy(); s&=((x>xp) if xp>0 else (x<xp))[:,None]&polygon2mask(A.shape[1:],(np.array(q)-LO[1:])/H-.5)[:,int((z-LO[2])/H)][None]; e=np.argwhere(s)*H; I=((e-e.mean(0))**2).sum(0)*H*H+len(e)*H*H*H*H/12; c=np.abs(e-e.mean(0)).max(0)+1
            r.append((z,int(len(e)*H*H),round(30*z/(I[0]/c[0]),2),round(60*70/(I[1]/c[1]),2)))
        m=min(r,key=lambda q:q[1]); s=max(r,key=lambda q:q[2]); print(a,'smallest solid section %d mm2 at %d mm up | 30 N sideways at the sole: worst %.2f MPa at %d mm up | at the elbow/knee (z 182)'%(m[1],m[0],s[2],s[0]),[q for q in r if abs(q[0]-182)<4])
    # tipping
    g={}
    for l in open('slc.log'):
        m=re.match(r'(.*) \| ([\d.]+) g',l); 
        if m: g[m.group(1)]=float(m.group(2))
    ce=lambda n:arr(MM(mf.Mesh64(P[n][0],P[n][1].astype(np.uint64))))
    M=0;S=np.zeros(3)
    for n,v in g.items():
        V,F=P[n]; a=V[F]; ar=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1); c=(a.mean(1)*ar[:,None]).sum(0)/ar.sum(); M+=v;S+=v*c
    for v,c in((120,(-6,-150,254)),(60,(-4,-135,366)),(60,(-3,189,309)),(150,(-10,0,200)),(90,(-6,-214,254)),(60,(-4,-150,384))): M+=v;S+=v*np.array(c)
    c=S/M; print('printed',round(sum(g.values())),'g in',len(g),'pieces, with parts',round(M),'g; balance point',c.round(1))
    f=p[(p[:,2]<8)]; hull=f[ConvexHull(f[:,:2]).vertices][:,:2]; hp=ConvexHull(hull); d=-(hp.equations[:,:2]@c[:2]+hp.equations[:,2]); 
    for e,q in zip(hp.equations,d): print('  toward (x %.2f, y %.2f): %d mm to the edge, tips past %.0f degrees, push at the top of the head %.1f N'%(e[0],e[1],q,np.degrees(np.arctan2(q,c[2])),M*.00981*q/600)) if q<200 else None
