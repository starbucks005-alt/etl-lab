# Dr. O: most of the cocoa brown at the top, less as it gets lower. Color only, shape untouched.
import sys,re,zipfile,numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0,sys.argv[1]); from an import load
from PIL import Image,ImageDraw
N=sys.argv[2]; OUT=sys.argv[3]
J=[('06_Reggie_front_left_leg_Bl-Oa-Br-Co_v4','06_Reggie_front_left_leg_Bl-Oa-Br-Co_v6',1),('07_Reggie_front_right_leg_Bl-Oa-Br-Co_v4','07_Reggie_front_right_leg_Bl-Oa-Br-Co_v6',1),
('08_Reggie_front_left_paw_Bl-Oa-Br_v1','08_Reggie_front_left_paw_Bl-Oa-Br_v3',0),('09_Reggie_front_right_paw_Bl-Oa-Br_v2','09_Reggie_front_right_paw_Bl-Oa-Br_v4',0)]
COL={'4':(40,40,43),'8':(182,132,82),'0C':(92,56,36),'1C':(205,115,72)}
def geo(V,T):
    a=V[T[:,1]]-V[T[:,0]];b=V[T[:,2]]-V[T[:,0]];n=np.cross(a,b);A=np.linalg.norm(n,axis=1)/2;return V[T].mean(1),A,n/np.maximum(2*A,1e-12)[:,None]
def samp(V,T,A,rng,d=30):
    k=rng.poisson(A*d)+1;i=np.repeat(np.arange(len(T)),k);u=rng.random((len(i),2));f=u.sum(1)>1;u[f]=1-u[f];P=V[T[i]];return P[:,0]+u[:,:1]*(P[:,1]-P[:,0])+u[:,1:]*(P[:,2]-P[:,0]),i
def view(az,el):
    a,e=np.radians([az,el]);d=np.array([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)]);r=np.array([-np.sin(a),np.cos(a),0]);return d,r,np.cross(d,r)
def visible(P,i,nt,cell=.6):
    vis=np.zeros(nt,bool)
    for az in range(0,360,20):
        for el in(-10,20,50):
            d,r,u=view(az,el);x=(P@r/cell).astype(int);y=(P@u/cell).astype(int);x-=x.min();y-=y.min();z=P@d;D=np.full((y.max()+1,x.max()+1),-1e9);np.maximum.at(D,(y,x),z);vis[i[z>D[y,x]-1.0]]=True
    return vis
def render(P,i,nor,C,az,s=4.2,WH=(330,560)):
    d,r,u=view(az,8);c=(P.max(0)+P.min(0))/2;x=((P-c)@r*s+WH[0]/2).astype(int);y=(WH[1]/2-(P-c)@u*s).astype(int);z=P@d;ok=(x>=0)&(x<WH[0])&(y>=0)&(y<WH[1]);o=np.argsort(z[ok]);im=np.full((WH[1],WH[0],3),245,np.uint8)
    sh=.55+.45*np.clip(np.abs(nor[i]@view(az+25,40)[0]),0,1);rgb=(np.array([COL[c] for c in C])[i]*sh[:,None]).astype(np.uint8);im[y[ok][o],x[ok][o]]=rgb[ok][o];return Image.fromarray(im)
def noise(p,rng):
    f=0
    for _ in range(14):
        k=rng.normal(size=3);k/=np.linalg.norm(k);k*=2*np.pi/rng.uniform(6,16);k[2]*=.45;f=f+np.sin(p@k+rng.uniform(0,6.28))
    return f/np.sqrt(7)
for a,b,leg in [J[int(sys.argv[4])]]:
    G={'06':3.2,'07':1.2}.get(a[:2],0)
    rng=np.random.default_rng(7);src=f'{N}/{a}.3mf';V,T,C=load(src);cen,A,nor=geo(V,T);H=V[:,2].max();P,i=samp(V,T,A,rng)
    if leg: F=np.array([1,-1,-1]);P=P*F;V2=V*F;nor=nor*F
    vis=visible(P,i,len(T));br=C=='0C';t=cKDTree(cen[~br]);dep=np.zeros(len(T));dep[br]=t.query(cen[br])[0]
    z=cen[:,2];h=(1-z/H) if leg else z/H     # 1 = top of the piece in life
    # threshold in mm of patch depth: 0 keeps the patch whole, large leaves only its middle
    if leg: th=np.interp(h,[0,.22,.35,.55,.75,1],[99,4.6,3.2,2.0,.4,0])
    else: th=np.interp(h,[0,.5,.7,1],[99,99,2.0,1.0])
    nz=noise(cen,rng);keep=br&vis&(dep+.6*nz*(th>0)>th)
    blk=np.zeros(len(T),bool)
    if not leg:
        # old brown patches: black middles low down, a thin brown edge, brown alone near the top, oak round them
        n2=noise(cen,rng);out=np.interp(h,[0,.4,.7,1],[1.3,.9,.4,0]);rim=np.interp(h,[0,.35,.6,.75],[.5,.9,2.2,99])
        e=dep+.5*nz;keep=br&vis&(e>out);blk=keep&(e+.5*n2>out+rim)&(h>.02);keep&=~blk;keep&=(h>.05)
    # grow the patches near the top into the oak beside them, fur only, never black or copper
    if leg:
        ok=(C=='8')&vis;db=np.full(len(T),99.);db[ok]=cKDTree(cen[keep]).query(cen[ok])[0]
        g=np.interp(h,[.5,.68,1],[0,G,G]);keep|=ok&(h>.5)&(db<g*(1+.8*nz))
    if leg: blk=br&vis&~keep&(dep+.6*nz>np.interp(h,[0,.3,.6,1],[.9,.6,.5,.5]))   # old brown lower down turns black, with oak edges
    # drop specks: islands smaller than 0.25 cm2 waste time and tool changes
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    q=np.unique(np.round(V,3),axis=0,return_inverse=True)[1].ravel();E=np.sort(q[T][:,[0,1,1,2,2,0]].reshape(-1,2),1);tri=np.repeat(np.arange(len(T)),3);o=np.lexsort((E[:,1],E[:,0]));E=E[o];tri=tri[o];m=(E[1:]==E[:-1]).all(1);p1,p2=tri[1:][m],tri[:-1][m]
    def isl(mask):
        g=mask[p1]&mask[p2];return connected_components(coo_matrix((np.ones(g.sum()),(p1[g],p2[g])),shape=(len(T),)*2),directed=False)[1]
    L=isl(blk);ar=np.bincount(L,A*blk);sm=blk&(ar[L]<12);blk&=~sm;keep|=sm
    m0=25 if leg else 8;L=isl(keep);ar=np.bincount(L,A*keep);keep&=ar[L]>=m0
    new=C.copy();new[br&~keep]='8';new[keep]='0C';new[blk]='4'
    z0=zipfile.ZipFile(src);s=z0.read('3D/3dmodel.model').decode();it=iter(new)
    s2=re.sub(r'(paint_color=")[^"]*(")',lambda m:m[1]+next(it)+m[2],s);assert next(it,None) is None
    with zipfile.ZipFile(f'{OUT}/{b}.3mf','w',zipfile.ZIP_DEFLATED) as zo:
        for n in z0.namelist(): zo.writestr(n,s2 if n=='3D/3dmodel.model' else z0.read(n))
    V3,T3,C3=load(f'{OUT}/{b}.3mf');assert np.array_equal(V,V3) and np.array_equal(T,T3) and np.array_equal(C3,new);o=(C=='4')|(C=='1C');assert (C3[o]==C[o]).all()
    B=lambda c:(np.histogram(h[c=='0C'],bins=np.linspace(0,1,7),weights=A[c=='0C'])[0][::-1]/100).round(1)
    k=C3=='0C';print(b,'\n  brown cm2 top to bottom, before',B(C),'after',B(C3),'total',round(A[br].sum()/100,1),'->',round(A[k].sum()/100,1),'| brown layers',len(np.unique((cen[br,2]/.2).astype(int))),'->',len(np.unique((cen[k,2]/.2).astype(int))),'print z of brown',(cen[k,2].min().round(1),cen[k,2].max().round(1)) if k.any() else None,'hidden brown removed',round(A[br&~vis].sum()/100,1),flush=True)
    print('  black cm2',round(A[C=='4'].sum()/100,1),'->',round(A[C3=='4'].sum()/100,1));im=Image.new('RGB',(330*4,1150),'white');dr=ImageDraw.Draw(im)
    for r,c in enumerate((C,C3)):
        for j,az in enumerate((0,90,180,270)): im.paste(render(P,i,nor,c,az),(330*j,20+r*570))
        dr.text((8,4+r*570),('before  ' if r==0 else 'after  ')+b,fill='black')
    im.save(f'{OUT}/{b}.png')
