"""Does each part fit in the hollow? Every box is tried in place and nudged about; the number is how far its nearest corner or side stays inside the hollow (4 mm wall already taken off)."""
import pickle; from plan import *; from scipy.ndimage import map_coordinates
P=pickle.load(open('pieces.pkl','rb')); D=P['_D']-WALL
def clear(c,s,R=np.eye(3)):
    g=[np.linspace(-.5,.5,max(2,int(q/4)+1))*q for q in s]; p=np.stack(np.meshgrid(*g,indexing='ij'),-1).reshape(-1,3)@R.T+c; i=((p-LO)/H-.5).T; return float(map_coordinates(D,i,order=1,cval=-99).min())
t=np.radians(42); N=np.array([0,-np.sin(t),np.cos(t)]); XV=np.array([1.,0,0]); RN=np.stack([XV,np.cross(N,XV),N],1)
cc=None
S=above(below(MM(mf.Mesh64(P['_trunk'][0],P['_trunk'][1].astype(np.uint64))),(COL_HI[0],COL_HI[1])),(COL_HI[0],COL_HI[1]-1)); v=arr(S)[0]; cc=(v.min(0)+v.max(0))/2; print('collar centre',cc.round(1),'size across',np.ptp(v[:,0]).round(1),'along',np.ptp(v@RN[:,1]).round(1))
def best(nm,c,s,R=np.eye(3),rng=((-14,15,4),(-24,25,4),(-24,25,4))):
    b=max((clear(np.array(c)+R@np.array([a,b_,d]),s,R),a,b_,d) for a in np.arange(*rng[0]) for b_ in np.arange(*rng[1]) for d in np.arange(*rng[2])); print('%-46s size %s  room to spare all round %.1f mm  at %s'%(nm,s,b[0],(np.array(c)+R@np.array(b[1:])).round().tolist())); return b
T0=np.radians(0)
best('neck turning ring (76 round, 13 tall)',cc-N*20,(76,76,13),RN,((-6,7,3),(-9,10,3),(-9,1,3)))
best('head servo MG996R, 54 x 20 x 48',cc-N*62,(20,54,48),RN,((-6,7,3),(-9,10,3),(-9,10,3)))
print('chest front at the shield, y by height',[(z,round(float(LO[1]+H*np.argmax(A[int((-6-LO[0])/H),:,int((z-LO[2])/H)])),0)) for z in(222,235,250,265,280,288)])
best('round board standing behind the heart, 62 x 60 x 50',(-6,-170,254),(62,60,50),np.eye(3),((-6,7,3),(-9,30,3),(-9,10,3)))
best('4 AA holder with switch, allowed 75 x 70 x 25',(-8,20,200),(75,70,25))
best('second battery or servo board, 70 x 60 x 25',(-8,20,240),(70,60,25))
best('tail servo, 54 x 20 x 48',(-5,205,325),(20,54,48))
best('two sided toggle, 30 x 35 x 40',(-5,85,250),(30,35,40))
