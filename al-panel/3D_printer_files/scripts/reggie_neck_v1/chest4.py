# Reggie chest (front v12) with a separate lock ring that bolts in one way only
s=open('neck3.py').read();exec(s.split('# ---- neck piece')[0]);import time;t0=time.time()
sg=lambda q:.5*(np.dot(q[:,0],np.roll(q[:,1],-1))-np.dot(q[:,1],np.roll(q[:,0],-1)))
a=s.index('import scipy.sparse as sp');exec(s[a:s.index('fill_solid=')])
nv,nt=pickle.load(open('neckset.pkl','rb'))['neck'];neck=MA(mf.Mesh(vert_properties=nv.astype(np.float32),tri_verts=nt.astype(np.uint32)))
low=M.trim_by_plane((0,0,-1),-H)
YF=-57.                                            # flat side of the ring, toward his chest: it can only go in one way
half=lambda y0:MA.cube((300,300,300)).translate((-150,y0,-200))
def fil(z0,z1):
    o=[]
    for z in np.arange(z0,z1-1e-6,.5):
        g=raw(z+.02,0)^raw(z+.48,0);o.append(MA.extrude(g.offset(-.9,J).simplify(.03),.52).translate((0,0,z)))
    return MA.batch_boolean(o,mf.OpType.Add)
up=fil(-44,H).trim_by_plane((0,0,-1),-H);floor=fil(-50,-44)^half(YF+.5)
chest=low+up+floor-cyl(51,-60,-20)-(cyl(65.8,-44,-30)^half(YF-.3))
SC=[(np.cos(np.radians(k))*60.3,np.sin(np.radians(k))*60.3) for k in(15,75,165,215,325)]
hx=lambda p:MA.cylinder(8,5.75/3**.5,5.75/3**.5,6).translate((p[0],p[1],-54.4))
chest=chest-MA.batch_boolean([cyl(1.7,-60,-30).translate((*p,0)) for p in SC]+[hx(p) for p in SC],mf.OpType.Add)
ring=(cyl(65.5,-44,H)^half(YF))+cyl(55,-44,-26.5)-cyl(51,-60,-20)
for q,w in LUG: ring+=arc(54,58,q-w,q+w,-30.8,-26.5)
ring=ring-(arc(49,56,BUMP-3,BUMP+42,-37.7,-36.5)+arc(49,56,BUMP-3,BUMP+42,-32.2,-31)+arc(49,56,BUMP-4.2,BUMP-3,-37.7,-31)+arc(49,52.6,BUMP-3,BUMP+38,-37.7,-31))
b=[(54,BUMP-2.6),(57,BUMP-2.2),(57,BUMP+1),(54.6,BUMP+11),(54,BUMP+11)]
b=np.array([(r*np.cos(np.radians(q)),r*np.sin(np.radians(q))) for r,q in b]);ring+=MA.extrude(CS([b]),4.0).translate((0,0,-36.4))
ring=ring-MA.batch_boolean([cyl(1.7,-60,-30).translate((*p,0)) for p in SC]+[cyl(3.15,-41.3,-37).translate((*p,0)) for p in SC],mf.OpType.Add)
big=lambda m,nm:(lambda d:(print(nm,'pieces',[round(k.volume(),1) for k in d[:6]]),d)[1])(sorted(m.decompose(),key=lambda k:-k.volume()))
big(low,'cut-off old chest');dc=big(chest,'chest');dr=big(ring,'ring')
print('time',round(time.time()-t0),'ring/chest overlap',round((ring^chest).volume(),1),'ring/neck locked',round((ring^neck).volume(),1),'chest/neck',round((chest^neck).volume(),1))
print('ring turned round the wrong way hits chest, mm3',[(k,round((ring.rotate((0,0,k))^chest).volume())) for k in(90,120,180,270)])
for d in(8,16,24,32): print(' twist',d,round((neck^ring.rotate((0,0,-d))).volume(),1),'neck on chest',round((neck.rotate((0,0,d))^chest).volume(),1))
B=mf.Manifold.cube((59,57,77)).translate((104.6,89,60));Bn=B.transform(np.column_stack([F.T,-(F.T@nk)]))
print('board room: old',round((Bn^low).volume()),'new',round((Bn^chest).volume()),'ring',round((Bn^ring).volume()))
P=pickle.load(open('neckset.pkl','rb'))
for k in('servo','plate','deck'): m=MA(mf.Mesh(vert_properties=P[k][0].astype(np.float32),tri_verts=P[k][1].astype(np.uint32)));print(k,'against chest',round((m^chest).volume(),1),'ring',round((m^ring).volume(),1),'board',round((m^Bn).volume(),1))
print('old pockets',[round(-v[0],2) for v in voids(low) if v[0]<-.3],'new',[(round(-v[0],2),v[1].round(),v[2].round()) for v in voids(chest) if v[0]<-.3])

# nap button on the shoulder blade
def surf(ang,h):   # outermost skin along one direction
    a=np.radians(ang);d=np.array([np.cos(a),np.sin(a)]);n2=np.array([-d[1],d[0]]);r=[]
    for q in low.slice(h).to_polygons():
        p=q;w=np.roll(q,-1,0);sp_=p@n2;sw=w@n2;k=(sp_*sw<=0)&(sp_!=sw);t=sp_[k]/(sp_[k]-sw[k]);r+=list(((p[k]+(w[k]-p[k])*t[:,None])@d))
    return np.array([*(d*max(r+[0])),h])
best=[];ALL=chest+ring+neck;SV=MA.batch_boolean([MA(mf.Mesh(vert_properties=P[k][0].astype(np.float32),tri_verts=P[k][1].astype(np.uint32))) for k in('servo','plate','deck')]+[Bn],mf.OpType.Add)
lv=np.asarray(low.to_mesh().vert_properties,float)[:,:3]
for BA in(22,28,34,40,46,134,140,146,152,158):
  for BH in(-60,-63,-66,-70):
    c0=surf(BA,BH);t1=surf(BA+9,BH)-surf(BA-9,BH);t2=surf(BA,BH+7)-surf(BA,BH-7);nn=np.cross(t1,t2);nn/=np.linalg.norm(nn);nn*=np.sign(nn[:2]@c0[:2]);u=np.cross(nn,[0,0,1.]);u/=np.linalg.norm(u);R=np.column_stack([u,np.cross(nn,u),nn])
    if min(np.hypot(*c0[:2]),np.linalg.norm(t1),np.linalg.norm(t2))<10 or np.isnan(R).any(): continue
    q=(lv-c0)@R;q=q[(np.hypot(q[:,0],q[:,1])<9)&(np.abs(q[:,2])<9)];o_=q[q[:,2]>q[:,2].max()-3.2]
    if len(o_)<20: continue
    hi=o_[:,2].max();seat=np.percentile(o_[:,2],12)
    tl=lambda m,o,c0=c0,R=R,nn=nn,s_=seat:m.transform(np.column_stack([R,c0+nn*(s_+o)]))
    body=tl(MA.cylinder(26,8,8,60),-29);hit=(body^ALL).volume();hs=(body^SV).volume();pc=c0@F.T+nk
    best.append((round(hit+hs,1),round(hi-seat,1),BA,BH,pc.round(0).tolist(),(nn@F.T).round(2).tolist(),tl))
for q in best: print(' spot',q[2],q[3],'print coords',q[4],'faces',q[5],'fur height over seat',q[1],'body hits',q[0],flush=True)
ok=[q for q in best if q[0]<.05 and 23<=q[4][2]<=45 and q[1]<1.6];q=min(ok,key=lambda q:q[1]+abs(q[4][2]-28)*.06);tl=q[6];print('picked',q[2:6],'fur over seat',q[1],'hits',q[0],flush=True)
PAN=2.0
chest=chest+tl(MA.cylinder(5,12.5,12.5,90),-5.0)
chest=chest-MA.batch_boolean([tl(MA.cylinder(40,7.6,7.6,90),-30),tl(MA.cylinder(12,8.7,8.7,90),0),tl(MA.cylinder(12,10.4,10.4,90),-12-PAN)],mf.OpType.Add)
print('panel left round the hole, mm3 %.0f of %.0f'%((tl(MA.cylinder(PAN,10.4,10.4,90)-MA.cylinder(PAN,7.6,7.6,90),-PAN)^chest).volume(),np.pi*(10.4**2-7.6**2)*PAN))
SW=tl(MA.cylinder(13,7.5,7.5,60),-13)+tl(MA.cylinder(2,8,8,60),0)
# to print position, then thicken anything too thin to print, layer by layer
A=np.column_stack([F,nk]);pr=chest.transform(A);DOOR=(75,195,70,170)
for ps in range(2):
    add=[];skipped=[]
    for z in np.arange(0,157,.4):
        s_=pr.slice(float(z+.2))
        if s_.area()<1: continue
        for c in (s_-s_.offset(-.45,J).offset(.48,J)).decompose():
            if c.area()<=.3: continue
            bb=c.bounds();x_,y_=(bb[0]+bb[2])/2,(bb[1]+bb[3])/2;w3=np.array([x_,y_,z+.2]);loc=(w3-nk)@F
            if np.hypot(*loc[:2])<67 and loc[2]>-56: continue
            if 78<x_<192 and 60<y_<185 and z>40: skipped.append((round(c.area(),1),round(float(z)),round(x_),round(y_)));continue
            p=c.offset(.45,J)
            add.append(MA.extrude(p,.42).translate((0,0,float(z))))
    print('thin spots thickened',len(add),round(time.time()-t0),flush=True)
    if add: pr=pr+MA.batch_boolean(add,mf.OpType.Add).trim_by_plane((0,0,1),0)
    if ps==0: pr=max(pr.decompose(),key=lambda k:k.volume())
below=MA.cube((400,400,300)).translate((-200,-200,-300+H)).transform(A);pr=pr^(below+(chest.transform(A)));pr=max(pr.decompose(),key=lambda k:k.volume());print('left as drawn round the heart door',len(skipped),'largest',sorted(skipped)[::-1][:6])
gm=lambda m:(np.asarray(m.to_mesh().vert_properties)[:,:3],np.asarray(m.to_mesh().tri_verts))
pickle.dump(dict(chest=gm(pr.transform(np.column_stack([F.T,-(F.T@nk)]))),ring=gm(ring),switch=gm(SW)),open('chest.pkl','wb'))

near=[(n_,round((pr.transform(np.column_stack([F.T,-(F.T@nk)]))^m).volume(),1)) for n_,m in(('neck',neck),('ring',ring))];print('after thickening, touching',near,'board room',round((pr^B).volume()))
bot=lambda m:round((m^MA.cube((400,400,8)).translate((-60,-60,0))).volume()-(M.transform(A)^m^MA.cube((400,400,8)).translate((-60,-60,0))).volume(),1);print('joining edge changed by mm3',bot(pr))
rows=[]
for z in np.arange(.1,160,.8):
    c=pr.slice(float(z));
    if c.area()<1: continue
    rows.append((round(sum(k.area() for k in (c-c.offset(-.42,J).offset(.45,J)).decompose() if k.area()>.25),1),round(float(z),1)))
Q0=M.transform(A);SL=MA.cube((400,400,8)).translate((-60,-60,0));print('edge: old',round((Q0^SL).volume(),1),'new',round((pr^SL).volume(),1),'added',round(((pr^SL)-Q0).volume(),1),'removed',round(((Q0^SL)-pr).volume(),1))
for zz in [r[1] for r in sorted(rows)[::-1][:4]]:
    c=pr.slice(zz);print(' thin at',zz,[(round(k.area(),1),[round(v) for v in k.bounds()]) for k in sorted((c-c.offset(-.42,J).offset(.45,J)).decompose(),key=lambda k:-k.area())[:4]])
print('layers looked at',len(rows),'worst thin mm2',sorted(rows)[::-1][:8]);print('pieces',[round(k.volume(),2) for k in pr.decompose()],'pockets',[round(-v[0],2) for v in voids(pr)][:9],'box',np.round(pr.bounding_box(),1))
r0=neck3save=None
src=open('neck3.py').read();a=src.index("import zipfile\nPC=");e=src.index("import os;os.makedirs");exec(src[a:e].replace("[135,135,0]","[135,135,0]"))
import os;save(pr,'out/3a.3mf',colour=True);tile=(MA.cube((60,28,5))-cyl(7.6,-1,9).translate((30,14,0))-cyl(10.4,PAN,9).translate((30,14,0))).translate((-30,-110,-44));ring2=ring+tile;save(ring2,'send/4_Reggie_chest_lock_ring_and_switch_test_v1.3mf')
os.system("python3 nopocket.py out/3a.3mf send/3_Reggie_chest_v12.3mf && python3 last.py send/3_Reggie_chest_v12.3mf; python3 last.py send/4_Reggie_chest_lock_ring_and_switch_test_v1.3mf")
