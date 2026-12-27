# Reggie chest v13: v12 plus a seat for a copper shoulder strap (held down by the neck) and mounts for the two shoulder arms
import sys,pickle,time,numpy as np,manifold3d as mf
sys.path.insert(0,'/home/user/etl-lab/al-panel/3D_printer_files/scripts')
import reggie_heart_hatch as HS
from base3 import nk,F
t0=time.time();J=mf.JoinType.Round;CS=mf.CrossSection;MA=mf.Manifold;H=-38.
ld=lambda p:MA(mf.Mesh(vert_properties=np.asarray(p[0]).astype(np.float32),tri_verts=np.asarray(p[1]).astype(np.uint32)))
gm=lambda m:(np.asarray(m.to_mesh().vert_properties)[:,:3],np.asarray(m.to_mesh().tri_verts))
Q=pickle.load(open('chest.pkl','rb'));C=ld(Q['chest']);RG=ld(Q['ring']);N=ld(pickle.load(open('neckset.pkl','rb'))['neck']);SW=ld(Q['switch'])
to=np.column_stack([F.T,-(F.T@nk)]);bk=np.column_stack([F,nk])
A=np.radians(12.);c_,s_=np.cos(A),np.sin(A);TF=np.array([[1,0,0,134.07],[0,c_,-s_,113.],[0,s_,c_,138.4]])
S=HS.shield().transform(TF).transform(to)
ar=lambda q:.5*(np.dot(q[:,0],np.roll(q[:,1],-1))-np.dot(q[:,1],np.roll(q[:,0],-1)))
def skin(z,r=12):
    q=C.slice(float(z)).offset(r,J).offset(-r,J).to_polygons();return CS([max(q,key=ar)])
cyl=lambda r,a,b:MA.cylinder(b-a,r,r,180).translate((0,0,a))
# ---- strap
ZT,ZB,TH=-38.3,-49.0,2.8;ST=.4
o=[]
zs=np.arange(ZB,ZT-1e-6,ST)
sk={round(z,2):skin(min(z+ST/2,H-.1)) for z in zs}
for z in zs:
    k=min(z-ZB,ZT-ST-z);e=TH-max(0,.8-k)*.7;o.append(MA.extrude(sk[round(z,2)].offset(e,J).simplify(.03),ST+.01).translate((0,0,z)))
outer=MA.batch_boolean(o,mf.OpType.Add).trim_by_plane((0,0,-1),-ZT)
lipz=-40.1
swp=outer-MA.batch_boolean([MA.extrude(sk[round(z,2)].offset(-.05,J),ST+.01).translate((0,0,z)) for z in zs],mf.OpType.Add)
top=sk[round(zs[-1],2)]
lip=MA.extrude(top.offset(.5,J)-CS.circle(68.6,180),ZT-lipz).translate((0,0,lipz))
strap=swp+lip
# open at the front: end just outside the shield
co=np.array([43.3,29.4]);cr=(np.array([co[0],co[1],0.])@TF[:,:3].T+TF[:,3]-nk)@F
al=np.degrees(np.arctan2(cr[1],cr[0]));print('shield corner in the neck frame',cr.round(1),'angle',round(al,1))
aL,aR=al,np.degrees(np.arctan2(((np.array([-co[0],co[1],0.])@TF[:,:3].T+TF[:,3]-nk)@F)[1],((np.array([-co[0],co[1],0.])@TF[:,:3].T+TF[:,3]-nk)@F)[0]))
an=np.radians(np.linspace(aR,aL,24));wedge=MA.extrude(CS([np.vstack([[0,0],np.column_stack([170*np.cos(an),170*np.sin(an)])])]),40).translate((0,0,-70))
strap=strap-wedge-HS.ex(HS.off(HS.SH,.8),-12,14).transform(TF).transform(to)
strap=max(strap.decompose(),key=lambda k:k.volume())
seat=MA.extrude(top.offset(9,J)-CS.circle(68.3,180),6).translate((0,0,lipz-.15))-wedge
key=[MA.cube((5,30,3)).translate((-2.5,66,lipz-3)).rotate((0,0,a)) for a in(0,)]
strap=strap+(MA.cube((8,30,2.2)).translate((-4,69.5,lipz-2.0))^MA.extrude(top.offset(-1.5,J),20).translate((0,0,-55)))
seat=seat+MA.cube((8.6,30,2.6)).translate((-4.3,69.2,lipz-2.3))
chest=C-seat-MA.batch_boolean([MA.extrude(sk[round(z,2)].offset(9,J)-sk[round(z,2)].offset(-.0,J),ST+.01).translate((0,0,z)) for z in zs],mf.OpType.Add).__sub__(wedge)
# rivets
hm=[]
for a in np.arange(aL+7,aR+360-3,15.):
    q=sk[round(zs[len(zs)//2],2)].offset(TH,J).to_polygons()[0];d=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]);n2=np.array([-d[1],d[0]]);w=np.roll(q,-1,0);x,y=q@n2,w@n2;k=(x*y<=0)&(x!=y);t=x[k]/(x[k]-y[k]);r=((q[k]+(w[k]-q[k])*t[:,None])@d).max()
    dome=MA.sphere(2.9,40).scale((1,1,.55)).translate((0,0,-.3)).rotate((0,90,0)).rotate((0,0,a)).translate((*(d*r),-43.9));hm.append(dome)
print('rivets',len(hm));strap=strap+MA.batch_boolean(hm,mf.OpType.Add)^(cyl(200,ZB,ZT))
strap=strap-C.trim_by_plane((0,0,-1),42.)*1 if False else strap
print('strap',strap.status(),'cm3 %.1f'%(strap.volume()/1000),'pieces',[round(k.volume(),1) for k in strap.decompose()][:5],'box',np.round(strap.bounding_box(),1))
for nm,m in(('neck',N),('chest',chest),('shield',S),('ring',RG),('switch',SW)): print('strap touches',nm,round((strap^m).volume(),1))
print('chest pieces',[round(k.volume(),1) for k in chest.decompose()][:5],'removed cm3',round((C.volume()-chest.volume())/1000,1),'time',round(time.time()-t0,1))
print('strap goes on from the neck side, touch at lift',[(u,round((strap.translate((0,0,u))^chest).volume(),1)) for u in(1,3,6,10)])
pickle.dump(dict(strap=gm(strap),chest=gm(chest),shield=gm(S)),open('p13.pkl','wb'))
