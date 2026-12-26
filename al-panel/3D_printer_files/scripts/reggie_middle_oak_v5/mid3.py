# Reggie's middle torso v5: the edges filled and brought up to a printable thickness, Dr. O's oak choice C, no cream. Shape otherwise as v4.
import os;os.environ['OAK']='.6'
from tbase import *
import pickle,re,json
from scipy.spatial import cKDTree
from scipy.optimize import minimize
J=mf.JoinType.Round;ar=lambda q:.5*(np.dot(q[:,0],np.roll(q[:,1],-1))-np.dot(q[:,1],np.roll(q[:,0],-1)))
V,T,C=load3(FM);code=np.load('mid_code_0.6.npy');M=mf.Manifold(mf.Mesh(vert_properties=V.astype(np.float32),tri_verts=T.astype(np.uint32),face_id=np.arange(len(T),dtype=np.uint32))).as_original();OID=M.original_id()
H=M.bounding_box()[5]
def solid(c): return CS.batch_boolean([CS([q]) for q in c.to_polygons() if ar(q)>0],mf.OpType.Add)
def room_of(s):
    cl=s.offset(.45,J).offset(-.45,J);r=[k for k in (solid(cl)-cl).decompose() if k.area()>5000];return max(r,key=lambda k:k.area()) if r else None
ST=.2;add=[];info=[]
def clean(r): return r.offset(-3,J).offset(3,J)^r
hole=lambda z:CS([min(M.slice(z).to_polygons(),key=ar)[::-1]])
Ra=hole(4.)+hole(5.)+hole(6.)+hole(7.)+hole(7.6);Ra=max(Ra.decompose(),key=lambda k:k.area())
Q=pickle.load(open('ringJ1.pkl','rb'));P=max(Q[9.5],key=len);P=((P-135)*[1,-1]+135+[.25,-.25]);P=P if ar(P)>0 else P[::-1]
hole=lambda z:CS([min(M.slice(z).to_polygons(),key=ar)[::-1]])
RING=CS([P]);Rb=solid((hole(166.3)+hole(166.7)+RING.offset(.2,J)).offset(1.5,J).offset(-1.5,J));Rb=max(Rb.decompose(),key=lambda k:k.area())
lo,hi=158.4,159.6
while hi-lo>.01:
    m_=(lo+hi)/2;lo,hi=(m_,hi) if M.slice(m_).area()>1700 else (lo,m_)
SH=hi;print('ledge the ring rests on, height',round(SH,2),'opening',round(Rb.area()),'pieces',len(Rb.decompose()),'ring outside the old opening mm2',round((RING-hole(166.3)).area(),1))
HB=CS([np.array([[66,20],[204,20],[204,75],[66,75]],float)])
want=lambda z:1.25 if z<7.8 else 1.25-(z-7.8)*.6 if z<20 else 1.6 if z>=SH-.05 else 1.6-(SH-z)*.12-.0075*(SH-z)**2      # least wall outside the ring; fades away from the edge
for R0,z0,z1 in((Ra,0.,10.),(Rb,SH-30.,H)):
    n=int(np.ceil((z1-z0)/ST-1e-6))
    for i in range(n):
        z=z0+i*ST;h_=min(ST,z1-z);s=M.slice(z+h_/2);edge=z<7.8 or z>=SH-.05
        cl=s.offset(.45,J).offset(-.45,J)+s;ring=R0.offset(want(z),J) if want(z)>0 else R0.offset(want(z),J)
        if edge: keep=(solid(cl+(ring-R0)))-R0
        else:
            keep=s
            if z<20: keep=solid(s+(R0.offset(want(z),J)-R0.offset(-1.5,J)))-R0.offset(-1.5,J)+s
            else:
                full=solid(s)
                if min(ar(q) for q in s.to_polygons())>-5000: full=solid(s+(s.hull()^HB))        # the belly opening is open at this height
                keep=s+((R0.offset(want(z),J)-full.offset(-.3,J))-(HB if z<148 else CS()))        # the outside rises gently toward the edge
                if z>=SH-4: keep=keep+(solid(keep)-R0.offset(-1.5+max(0,SH-1.2-z)*1.25,J))
        p=keep-s;p=CS.batch_boolean([k for k in p.decompose() if k.area()>.02] or [CS()],mf.OpType.Add);info.append((round(z,1),round(p.area(),1),round((ring-solid(cl)).area(),1)))
        if p.area()>0: add.append(MA.extrude(p.offset(.12,J)^keep,h_+(.02 if i<n-1 else 0)).translate((0,0,z)))
N=M+MA.batch_boolean(add,mf.OpType.Add)
N=N-MA.extrude(Rb,H).translate((0,0,SH))          # the loose flakes inside the ring's room go
for z in np.arange(0,7.9,.2):
    for k in N.slice(float(z)+.1).decompose():
        if k.area()<20: N=N-MA.extrude(k.offset(.3,J),.24).translate((0,0,float(z)-.02));last=(round(float(z),1),np.round(k.bounds(),1).tolist())
print('loose sliver out, last at',last)
assert N.volume()<310000
ps=sorted(N.decompose(),key=lambda q:-q.volume());print('new',N.status(),[round(p.volume(),1) for p in ps[:5]],'added cm3',round((ps[0]-M).volume()/1000,2),'lost',round((M-ps[0]).volume(),2),'box',np.round(ps[0].bounding_box(),2),'was',np.round(M.bounding_box(),2));N=ps[0]
print('z, area added, of it outside the old fur:',info[::8])
g=N.to_mesh();v=np.asarray(g.vert_properties,float)[:,:3];f=np.asarray(g.tri_verts,int)
nn=lambda P_:np.cross(P_[:,1]-P_[:,0],P_[:,2]-P_[:,0]);un=lambda q:q/(np.linalg.norm(q,axis=1)[:,None]+1e-12)
O_=V[T];tr=cKDTree(np.hstack([O_.mean(1),un(nn(O_))*2]));F_=v[f];d_,i_=tr.query(np.hstack([F_.mean(1),un(nn(F_))*2]));cc=code[i_];fc=F_.mean(1);fn=un(nn(F_));lo_=(fc[:,2]>SH-30.5)&(d_>.05);ou=lo_&((fn[:,:2]*(fc[:,:2]-135)).sum(1)>0)
OV=O_.mean(1);on=un(nn(O_));ok_=((on[:,:2]*(OV[:,:2]-135)).sum(1)>0)&(np.linalg.norm(OV[:,:2]-135,axis=1)>60)
an=lambda q:np.arctan2(q[:,1]-135,q[:,0]-135);key=lambda q,z_:np.column_stack([np.cos(an(q))*105,np.sin(an(q))*105,z_])
kt=cKDTree(key(OV[ok_],OV[ok_][:,2]));cc[ou]=code[ok_][kt.query(key(fc[ou],np.minimum(fc[ou][:,2],152+(fc[ou][:,2]-152)*.25)))[1]]
cc[lo_&~ou]='4';room_=(np.linalg.norm(fc[:,:2]-135,axis=1)>60)&((fn[:,:2]*(fc[:,:2]-135)).sum(1)<0)&(fc[:,2]>SH-.3);cc[room_]='4';cc[(fc[:,2]>H-.05)]='4'
print('faces',len(f),'was',len(T),'matched exactly',int((d_<.01).sum()))
N2=mf.Manifold(mf.Mesh(vert_properties=v.astype(np.float32),tri_verts=f.astype(np.uint32)));print('mesh again',N2.status(),len(N2.decompose()))
for z in(4.1,5.5,7.,7.7): print('back opening filled in at',z,round((hole(z)-CS([min(N.slice(z).to_polygons(),key=ar)[::-1]])).area(),2),'mm2')
pickle.dump((v,f,cc,Ra.to_polygons(),Rb.to_polygons()),open('mid3.pkl','wb'))
