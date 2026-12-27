import sys;sys.path.insert(0,"/tmp/claude-0/s/628702859433/scratchpad")
import pickle,numpy as np,re,zipfile,os,time
exec(open('parts13.py').read().split('# ---- strap')[0].split("exec(")[0]);t0=time.time()
from base3 import V as BV,T as BT,L as BL
from scipy.spatial import cKDTree
import trimesh
D=pickle.load(open('set15.pkl','rb'));c=ld(D['chest'])
rg=np.load('/home/user/etl-lab/al-panel/3D_printer_files/scripts/reggie_front_legs_v2/in/ring.npz')
from base3 import V as BV_,T as BT_
v11=ld((BV_,BT_))
for hh in(6,7.5):
    r_=[];ms=[]
    for side in('left','right'):
        k=CS([rg[side+'_core1']])+CS([rg[side+'_core6']]);m=MA.extrude(k,hh+.6).transform(np.array([[1,0,0,0],[0,0,1,12.5],[0,-1,0,0]],float));m=m.translate((84.18,0,204.69)) if side=='left' else m.mirror((1,0,0)).translate((270-84.30,0,204.69));ms.append(m);r_.append((round((m^c).volume(),1),round((m^v11).volume(),1)))
    print('leg ring reaching',hh,'mm up: touches new chest, old front v11',r_)
# thickening must not take any of the leg rings' room that front v11 left open
c=c-(MA.batch_boolean([(m^c)-v11 for m in ms],mf.OpType.Add));print('leg ring room now same as v11',[round((m^c).volume()-(m^v11).volume(),1) for m in ms])
def drop(m):      # fill closed pockets, drop crumbs
    m=MA(mf.Mesh(vert_properties=np.asarray(m.to_mesh().vert_properties)[:,:3],tri_verts=np.asarray(m.to_mesh().tri_verts)));g=m.to_mesh();v=np.asarray(g.vert_properties,float)[:,:3];f=np.asarray(g.tri_verts,int)
    import scipy.sparse as sp_,scipy.sparse.csgraph as gr_
    mm=np.arange(len(v));mm[np.asarray(g.merge_from_vert,int)]=np.asarray(g.merge_to_vert,int);h=mm[f];_,l=gr_.connected_components(sp_.coo_matrix((np.ones(2*len(h)),(np.r_[h[:,0],h[:,1]],np.r_[h[:,1],h[:,2]])),(len(v),len(v))),False)
    P=v[f];vol=np.bincount(l[h[:,0]],np.einsum('ij,ij->i',P[:,0],np.cross(P[:,1],P[:,2]))/6);k=vol[l[h[:,0]]]>1
    print('closed pockets filled',[round(-x,1) for x in vol if x<-.05]);o=ld((v,h[k]));return max(o.decompose(),key=lambda q:q.volume())
c=drop(max(c.decompose(),key=lambda k:k.volume()));v,f=gm(c);v=v.astype(float);P=v[f];n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);A=np.linalg.norm(n,axis=1)/2;un=n/(2*A[:,None]+1e-12);ce=P.mean(1)
OP=BV[BT];on=np.cross(OP[:,1]-OP[:,0],OP[:,2]-OP[:,0]);on/=np.linalg.norm(on,axis=1)[:,None]+1e-12
d,i=cKDTree(np.hstack([OP.mean(1),on*2])).query(np.hstack([ce,un*2]),workers=-1)
seam=((ce-nk)@F)[:,2]
q=np.where((d<2.4)&(seam<-38.2),BL[i],0);q[q==3]=1;q[(ce[:,0]>95)&(ce[:,0]<173)&(ce[:,1]>55)&(ce[:,1]<152)&(ce[:,2]>108)&(un[:,2]>.05)&(d<9e9)&(q==0)&(np.abs(((ce-TF[:,3])@TF[:,:3])[:,2])<9)]=1;lq=(ce-TF[:,3])@TF[:,:3];q[(np.abs(lq[:,0])<36)&(lq[:,1]<-14)&(lq[:,1]>-56)&(np.abs(lq[:,2])<9)&(un[:,2]>.05)]=1;code=np.array(['4','8','0C'])[q];print('colors',{k:round(100*A[code==k].sum()/A.sum()) for k in('4','8','0C')},len(f))
D['chest']=(v,f);D['code']=code;pickle.dump(D,open('set16.pkl','wb'))
def write(fn,v,f,code,names,hx):
    p1={'4':0,'8':1,'0C':2}
    x='<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources><basematerials id="1">'+''.join(f'<base name="{a}" displaycolor="{b}"/>' for a,b in zip(names,hx))+'</basematerials><object id="2" type="model" pid="1" pindex="0"><mesh><vertices>'+''.join('<vertex x="%.4f" y="%.4f" z="%.4f"/>'%tuple(p) for p in v)+'</vertices><triangles>'+(''.join('<triangle v1="%d" v2="%d" v3="%d" pid="1" p1="%d" paint_color="%s"/>'%(*t,p1[k],k) for t,k in zip(f,code)) if code is not None else ''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(t) for t in f))+'</triangles></mesh></object></resources><build><item objectid="2"/></build></model>'
    s=zipfile.ZipFile('out/2_Reggie_neck_piece_v1.3mf')
    with zipfile.ZipFile(fn,'w',zipfile.ZIP_DEFLATED) as z:
        for k in('[Content_Types].xml','_rels/.rels'): z.writestr(k,s.read(k))
        z.writestr('3D/3dmodel.model',x)
    m=ld((np.round(v,4),f));print(fn,m.status(),'cm3 %.1f'%(m.volume()/1000),'pieces',len(m.decompose()),'size',np.ptp(v,axis=0).round(1),os.path.getsize(fn)//1024,'KB')
ctr=lambda v:v-[*((v.min(0)+v.max(0))/2)[:2],v[:,2].min()]+[135,135,0]
write('send/4_Reggie_chest_strap_and_arms_v13.3mf',ctr(v),f,code,('Black','Oak','Brown'),('#202022FF','#B07E4CFF','#603C28FF'))
# copper plate: strap upside down on its flat neck side, arms lying on their backs inside it
S=ld(D['strap']).transform(to).rotate((180,0,0));b=S.bounding_box();S=S.translate((-(b[0]+b[3])/2,-(b[1]+b[4])/2,-b[2]))
o=[S]
for k,(nm,s) in enumerate((('armL',1),('armR',-1))):
    m=ld(D[nm]);m=m.rotate((0,-90 if s>0 else 90,0));b=m.bounding_box();m=m.translate((-(b[0]+b[3])/2,-(b[1]+b[4])/2,-b[2]))
    if m.slice(m.bounding_box()[5]-.3).area()<1: pass
    m=m.translate(((-1)**k*-24,0,0));o.append(m)
al=MA.batch_boolean(o,mf.OpType.Add);print('copper pieces overlap',[round((o[i]^o[j]).volume(),2) for i in range(3) for j in range(i)],'box',np.round(al.bounding_box(),1),'closest arm to strap ok');v2,f2=gm(al);write('send/16_Reggie_copper_strap_and_arms_v1.3mf',v2.astype(float)+[135,135,0],f2,None,('Copper',),('#B87333FF',))
for m,nm in zip(o,('strap','armL','armR')): print(nm,'first layer mm2',[round(m.slice(z).area()) for z in(.1,.3,.6,1.)])
print(round(time.time()-t0))
