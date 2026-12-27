import sys;sys.path.insert(0,"/tmp/claude-0/s/628702859433/scratchpad")
import pickle,numpy as np,time
exec(open('parts13.py').read().split('# ---- strap')[0].split("exec(")[0]);t0=time.time()
D=pickle.load(open('set14.pkl','rb'));C_=ld(D['chest']);R=np.vstack([np.load(f'c13/runs_{k}.npy') for k in(0,38,76,114)]);print('runs',len(R))
cube=lambda r,g:MA.cube((r[1]-r[0]+2*g,r[3]-r[2]+2*g,r[5]-r[4]+2*g)).translate((r[0]-g,r[2]-g,r[4]-g))
hi=R[R[:,4]>94];md=R[(R[:,4]>80)&(R[:,4]<=94)&(R[:,3]>150)];lo_=R[(R[:,4]<=94)&~((R[:,4]>80)&(R[:,3]>150))]
trim=MA.batch_boolean([cube(r,.06) for r in np.vstack([hi,md])],mf.OpType.Add);grow=MA.batch_boolean([cube(r,.45) for r in lo_],mf.OpType.Add).trim_by_plane((0,0,1),0)
# room that has to stay open: everything that goes in or on, the joining ring's opening, the leg rings
kp=[ld(D[k]) for k in('strap','armL','armR','shield')]+[RG.transform(bk),N.transform(bk),SW.transform(bk),MA.cube((59,57,77)).translate((104.6,89,60))]
import reggie_heart_hatch as HS_
kp+=[HS_.sheet().transform(TF)]
rm=[]
for z in np.arange(0,9,.4):
    s=C_.slice(float(z+.2));ho=[CS([q[::-1]]) for q in s.to_polygons() if ar(q)<-3000]
    if ho: rm.append(MA.extrude(CS.batch_boolean(ho,mf.OpType.Add).offset(-3,J).offset(3,J),.42).translate((0,0,float(z))))
rg=np.load('/home/user/etl-lab/al-panel/3D_printer_files/scripts/reggie_front_legs_v2/in/ring.npz')
for side in('left','right'):
    c=CS([rg[side+'_core1']])+CS([rg[side+'_core6']]);m=MA.extrude(c.offset(.3,J),18).transform(np.array([[1,0,0,0],[0,0,1,12.5],[0,-1,0,0]],float))    # (x, z', y)
    m=m.translate((84.18,0,204.69)) if side=='left' else m.mirror((1,0,0)).translate((270-84.30,0,204.69));print(side,'leg ring space',np.round(m.bounding_box(),1),'against chest now',round((m^C_).volume(),1));rm.append(m)
g=grow-MA.batch_boolean(kp+rm,mf.OpType.Add)
n=(C_-trim)+g;ps=sorted(n.decompose(),key=lambda k:-k.volume());print('pieces',[round(k.volume(),2) for k in ps[:5]],'trimmed',round((C_-n).volume(),1),'added',round((n-C_).volume(),1));n=ps[0]
print('touching: ',[(nm,round((n^k).volume(),1),round((C_^k).volume(),1)) for nm,k in zip(('strap','armL','armR','shield','lock ring','neck','switch','board','heart'),kp)],round(time.time()-t0))
D['chest']=gm(n);pickle.dump(D,open('set15.pkl','wb'))
