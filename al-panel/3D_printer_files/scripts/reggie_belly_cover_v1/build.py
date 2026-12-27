import numpy as np,manifold3d as mf,pickle,trimesh
from scipy import ndimage as nd
MA=mf.Manifold;CS=mf.CrossSection
X,Z,h=pickle.load(open('hatch/h.pkl','rb'));_m=trimesh.load('hatch/mid.ply',process=False);_P=trimesh.sample.sample_surface(_m,5000000,seed=5)[0];_P=_P[(_P[:,1]<75)&(_P[:,0]>76.2)&(_P[:,0]<192.8)&(_P[:,2]>26.2)&(_P[:,2]<160.8)]
for dx in(-.25,.25):
    for dz in(-.25,.25): np.minimum.at(h,(np.clip(np.round((_P[:,2]+dz-26)*2).astype(int),0,len(Z)-1),np.clip(np.round((_P[:,0]+dx-76)*2).astype(int),0,len(X)-1)),_P[:,1])
GX,GZ=np.meshgrid(X,Z);CX,CZ=134.4,94.6
ax,az=abs(GX-CX),abs(GZ-CZ);opn=(ax<39.9)&(az<48.9);rec=(ax<46.1)&(az<55.);skin=(ax>47)|(az>56);skin&=(ax<57)&(az<66)&(h<78)
A=lambda x,z:(lambda p,q:np.stack([p**i*q**j for i in range(5) for j in range(5) if i+j<=4],-1))((np.asarray(x)-CX)/60,(np.asarray(z)-CZ)/60)
c=np.linalg.lstsq(A(GX[skin],GZ[skin]),h[skin],rcond=None)[0];F=lambda x,z:A(x,z)@c
r=h[skin]-F(GX[skin],GZ[skin]);print('fur above/below the smooth fit',r.min().round(2),r.max().round(2),'rms',r.std().round(2))
sm=F(GX,GZ)
FL=4.5  # how far the plate laps over the fur past the recess
def rr(a,b,r): return CS([[(-a+r,-b+r),(a-r,-b+r),(a-r,b-r),(-a+r,b-r)]]).offset(r,mf.JoinType.Round,2,48).translate((CX,CZ))
def hf(y0,y1,step=1):  # solid between two height maps, axes (x,z,y) then turned back
    nz,nx=y0.shape;P=np.vstack([np.c_[GX.ravel(),GZ.ravel(),y0.ravel()],np.c_[GX.ravel(),GZ.ravel(),y1.ravel()]]).astype(np.float32);N=nz*nx
    i=np.arange(N).reshape(nz,nx);a,b,cc,d=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel()
    f=[np.c_[a,cc,b],np.c_[a,d,cc],np.c_[a,b,cc]+N,np.c_[a,cc,d]+N]
    for e in(i[0],i[:,-1],i[-1][::-1],i[:,0][::-1]): f+=[np.c_[e[:-1],e[1:],e[1:]+N],np.c_[e[:-1],e[1:]+N,e[:-1]+N]]
    M=MA(mf.Mesh(P,np.vstack(f).astype(np.uint32)));assert M.status()==mf.Error.NoError,M.status();return M
ex=lambda cs:MA.extrude(cs,140).translate((0,0,-20))
mn=lambda q,n:nd.minimum_filter(q,size=n)
fur=np.where(has:=(h<78),h,1e3)
out=sm-2.9                                   # smooth outer face, proud of the fur
furmin=nd.gaussian_filter(mn(np.where(rec,1e3,fur),5).clip(max=99),1);furmin=np.where((ax<44)|(az<53),sm,furmin)
flat=np.minimum(sm,np.where(rec,1e3,mn(np.where(rec,1e3,fur),7)))-.3       # back of the lap: clears every fur ridge
flange=hf(out,np.maximum(flat,out+.4))^ex(rr(46.1+FL,55+FL,8))
seat=np.where(rec&(h<78)&(ax<45.4)&(az<54.3)&(nd.maximum_filter(fur,5)<78),fur,np.nan);idx=nd.distance_transform_edt(np.isnan(seat),return_distances=False,return_indices=True);seat=seat[tuple(idx)]
sb=mn(seat,3)-.3;opi=nd.binary_erosion((h>78)&(ax<41)&(az<50),iterations=2);sb=np.where(opi,np.maximum(nd.gaussian_filter(sm,2)+2.3,sb*0+sm+2.3),sb)
plug=hf(out+.3,sb)^ex(rr(45.5,54.4,8.5))
thick=(flat-out)[(ax<50)&(az<59)&~rec];print('lap thickness',thick.min().round(2),np.median(thick).round(2),' rim thickness',(sb-out)[rec&~opn].min().round(2),np.median((sb-out)[rec&~opn]).round(2))
# a smooth skin under the copper so nothing on the lap is thinner than 2 mm: move the outer face out where ridges are high
need=nd.gaussian_filter(nd.maximum_filter(np.clip(2.0-(flat-out),0,None)*((ax<51)&(az<60)),9),5)
print('extra lift needed max',need.max().round(2))
out2=out-need*1.6;flange=hf(out2,np.maximum(flat,out2+.4))^ex(rr(46.1+FL,55+FL,8));base=np.maximum(flat,out2+2.0)
for j in range(1,len(Z)):   # prints standing on its low edge: the back only gets thicker upward at about 31 degrees, so no supports
    lim=(sb[j-1] if Z[j]>40.6 else base[j-1])+.3;sb[j]=np.minimum(sb[j],np.maximum(lim,base[j]*0+out2[j]+1.9))
plug=hf(out2+.3,sb)^ex(rr(45.5,54.4,8.5))
print('lap thickness now',(flat-out2)[(ax<50.6)&(az<59.5)&~rec].min().round(2))
body=flange+plug;Yo=lambda x,z:float(out2[np.searchsorted(Z,z),np.searchsorted(X,x)])
def nrm(x,z):
    d=.5;g=np.array([(F(x+d,z)-F(x-d,z))/(2*d),(F(x,z+d)-F(x,z-d))/(2*d)]);n=np.array([g[0],g[1],-1.]);return n/np.linalg.norm(n)
def along(M,x,z,n=None):  # put a shape made on +z (outward) at the face
    n=nrm(x,z) if n is None else n;R=trimesh.geometry.align_vectors([0,0,1],n)[:3,:3];return M.transform(np.c_[R,[x,z,Yo(x,z)]])
cyl=lambda hh,r1,r2=None,n=40:MA.cylinder(hh,r1,r2 or r1,n)
holes=[(91.4,64.6),(91.4,124.6),(177.4,64.6),(177.4,124.6),(134.4,42.6),(134.4,146.6)]
# raised panel edge like the heart shield's rivets: domes between the screws
riv=[];
def ringpts():
    a,b=43.,52.;P=[]
    for sx in(-1,1):
        for z in(-45,-15,0,15,45): P.append((CX+sx*a,CZ+z))
    for sz in(-1,1):
        for x in(-36,-24,-12,12,24,36): P.append((CX+x,CZ+sz*b))
    return P
for x,z in ringpts():
    if min(np.hypot(x-p,z-q) for p,q in holes)<8.: continue
    s=MA.sphere(3.,40).scale((1,1,.62));riv.append(along(s,x,z))
print('rivets',len(riv));body=body+MA.batch_boolean(riv,mf.OpType.Add)
line=ex(rr(37.7,46.7,5)-rr(36.1,45.1,4));g=hf(out2-3,out2+.7);body=body-(line^g)      # one groove inside the rivets, 0.7 deep, for the dark paint
v=[(CX+u,94.6+w) for u in(0,) for w in(-7,0,7)]
for x,z in v: body=body-(ex(CS([[(-9,-1),(9,-1),(9,1),(-9,1)]]).translate((x,z)))^g)
UP=np.array([0,0,-1.])
for x,z in holes: body=body-MA.cylinder(40,1.7,1.7,40).translate((x,z,20+Yo(x,z)-30))-cyl(12,3.4).transform(np.c_[np.diag([1,1,-1.])@np.eye(3),[x,z,Yo(x,z)+1.2]] if 0 else np.array([[1,0,0,x],[0,1,0,z],[0,0,1,Yo(x,z)+1.0-12]],float))
# tray frame: flat plane parallel to the belly
q=np.linalg.lstsq(np.c_[np.ones(opn.sum()),(GX[opn]-CX),(GZ[opn]-CZ)],sb[opn],rcond=None)[0];sl=q[2];th=np.arctan(sl)
R=np.array([[1,0,0],[0,np.cos(th),-np.sin(th)],[0,np.sin(th),np.cos(th)]])
IR=R.T;pts=np.c_[(GX[opn]-CX),(GZ[opn]-CZ),sb[opn]-F(CX,CZ)]@IR.T;sel=(abs(pts[:,0])<38)&(abs(pts[:,1])<46)
top=pts[sel][:,2].max()+.6;print('belly tilt deg',np.degrees(th).round(1),'inside face low/high',pts[sel][:,2].min().round(2),pts[sel][:,2].max().round(2),'tray sits at',top.round(2))
put=lambda M:M.transform(np.c_[R,[CX,CZ-2.5,F(CX,CZ)+2.5*np.tan(-th)]])
B=[(sx*30,sz*38) for sx in(-1,1) for sz in(-1,1)]
bl=MA()
for x,y in B: bl+=MA.hull(cyl(top+2.4,5.2).translate((x,y,-2.4))+MA.cube((10.4,1,.1),True).translate((x,y-14 if y-14>-47 else y-9.5,1.)))
inside=hf(out2+.6,sm*0+90)^ex(rr(39.2,48.2,5));bl=put(bl)^inside;body=body+bl
for x,y in B: body=body-put(cyl(8.,1.2).translate((x,y,top-7.6)))
# the tray, flat, prints on its smooth back
W,L=76.,92.;t=rr(W/2,L/2,5).translate((-CX,-CZ));tray=MA.extrude(t,7)-MA.extrude(rr(W/2-2.6,L/2-2.6,3).translate((-CX,-CZ)),7).translate((0,0,3.))
for x,y in B: tray=tray-cyl(9,1.7).translate((x,y,-1))-cyl(9,3.4).translate((x,y,1.8))
for sy in(-1,1):
    for sx in(-1,1): tray=tray-MA.cube((3.2,22.4,20),True).translate((sx*(W/2-6.2-.5),sy*17.5,0))
for sx in(-1,1): tray=tray-MA.cube((12,16,20),True).translate((0,sx*L/2,13.))   # way out for the wires
trayP=put(tray.translate((0,0,top)))
pc=lambda M:sorted([round(k.volume(),1) for k in M.decompose()],reverse=True)
print('cover',body.status(),pc(body)[:6],'tray',tray.status(),pc(tray)[:3],'cover/tray overlap',round((body^trayP).volume(),2))
for k in sorted(body.decompose(),key=lambda k:-k.volume())[1:5]: print('loose bit',[round(x,1) for x in k.bounding_box()])
body=max(body.decompose(),key=lambda k:k.volume())
ms=trimesh.load('hatch/mid.ply',process=True);ms.merge_vertices()
g=lambda M:(np.array(M.to_mesh().vert_properties)[:,:3],np.array(M.to_mesh().tri_verts))
pickle.dump(dict(cover=g(body),tray=g(tray),trayP=g(trayP),R=R,top=top),open('hatch/set.pkl','wb'))
