"""Reggie's flat bronze heart panel (v3) and the white PETG heart sheet behind it.
Shape follows Dr. O's flat rectangular test print. Local axes: x across, y toward the neck, z out of the chest, 0 = panel face.
Run: python reggie_heart_parts.py OUTPUT_FOLDER   (never writes over a file that is there)"""
import os,sys,zipfile
import numpy as np, manifold3d as mf
from manifold3d import CrossSection as CS
# half outline traced from her test heart photo: x, y from the cleft, scaled so full width is 1
H=np.array([(0,0),(3.2,3.6),(7.2,6.4),(11.9,7.4),(16.6,6.5),(20.9,3.6),(24.6,-1.2),(27.2,-7),(28.5,-13),(27.6,-20),(24.2,-26.5),(18.6,-33.2),(12.4,-39.4),(6.8,-44.6),(2.6,-48.2),(0,-49.4)])/57.0
def cr(P,n=8):
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);Q[-1]=[-P[-2][0],P[-2][1]]
    o=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for t in np.linspace(0,1,n,endpoint=False):
            o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    o.append(P[-1]);return np.array(o)
def heart(W,vc):               # full width W, vc = height of the cleft above the local origin
    h=cr(H)*W; h[0,0]=0;h[-1,0]=0
    p=np.vstack([h,(h[1:-1]*[-1,1])[::-1]]); p=p+[0,vc]
    a=np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])
    return CS([p if a>0 else p[::-1]])
RD=mf.JoinType.Round
off=lambda c,d:c.offset(d,RD,2.0,48) if d else c
ex=lambda c,z0,z1:mf.Manifold.extrude(c,z1-z0).translate((0,0,z0))
rr=lambda w,h,r:CS.square((w-2*r,h-2*r),True).offset(r,RD,2.0,64)
def cyl(x,y,z0,z1,r,seg=96,r2=None): return mf.Manifold.cylinder(z1-z0,r,r2 if r2 is not None else r,seg).translate((x,y,z0))
PW,PH,PR=72.0,84.0,4.5        # panel: same proportions as the test print
T=3.0; IT=3.0; GAP=.35        # panel thickness, heart sheet thickness, gap round the panel
HW=46.0                       # heart opening width
DOOR=rr(PW,PH,PR); INS=heart(HW,.3685*HW); PLATE=rr(PW-6,PH-6,3.0)
SCREWS=[(sx*29.0,sy*35.0) for sx in(-1,1) for sy in(-1,1)]     # M3 x 12
HOLES=[(s*x,y) for s in(-1,1) for x,y in ((24.0,-15.0),(21.4,-18.6),(18.2,-21.7),(14.6,-24.3),(10.6,-26.2))]
POST=(5.0,-26.6)              # board stop pads on the sheet
PADL=2.0
def door():
    d=ex(DOOR,-T,-.8)
    for i in range(4): d=d+ex(off(DOOR,-.8+(i+.5)*.2),-(i+1)*.2,-i*.2)
    o=ex(INS,-T-1,1)
    for i in range(4): o=o+ex(off(INS,.6-(i+.5)*.15),-(i+1)*.15,-i*.15+(1 if i==0 else 0))
    d=d-o
    for x,y in SCREWS: d=d-cyl(x,y,-T-1,1,1.7,48)
    for x,y in HOLES: d=d-cyl(x,y,-T-1,1,1.0,24)
    return d
def insert(pad=PADL):
    m=ex(PLATE,-T-IT,-T)
    for x,y in SCREWS: m=m-cyl(x,y,-T-IT-1,1,1.7,48)
    for x,y in HOLES: m=m-cyl(x,y,-T-IT-1,1,1.0,24)
    for s in(-1,1): m=m+cyl(s*POST[0],POST[1],-T-IT-pad,-T-IT+.01,2.0,32)   # keep the round board from sliding forward
    return m
def ring(): return cyl(0,0,0,1.2,3.5,48)-cyl(0,0,-1,2,1.3,32)   # twists onto each screw behind the sheet, so panel, sheet and screws stay together
CT='<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>'
RL='<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'
def write(p,V,T,L,bases,paint):
    R=np.round(V,3);U,inv=np.unique(R,axis=0,return_inverse=True);T=inv.reshape(-1)[T]
    k=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2]);T=T[k];L=L[k]
    m="".join('<base name="%s" displaycolor="%sFF"/>'%q for q in bases)
    vs="".join('<vertex x="%.3f" y="%.3f" z="%.3f"/>'%tuple(q) for q in U)
    ts="".join('<triangle v1="%d" v2="%d" v3="%d" pid="1" p1="%d"%s/>'%(*q,l,(' paint_color="%s"'%paint[l]) if paint else "") for q,l in zip(T.tolist(),L.tolist()))
    s='<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources><basematerials id="1">'+m+'</basematerials><object id="2" type="model" pid="1" pindex="0"><mesh><vertices>'+vs+'</vertices><triangles>'+ts+'</triangles></mesh></object></resources><build><item objectid="2"/></build></model>'
    with zipfile.ZipFile(p,"x",zipfile.ZIP_DEFLATED) as f:
        f.writestr("[Content_Types].xml",CT);f.writestr("_rels/.rels",RL);f.writestr("3D/3dmodel.model",s)
def flat(m,flip):
    if flip: m=m.rotate((180,0,0))
    b=m.bounding_box();m=m.translate((135-(b[0]+b[3])/2,135-(b[1]+b[4])/2,-b[2]));g=m.to_mesh()
    return np.asarray(g.vert_properties,float)[:,:3],np.asarray(g.tri_verts,np.int64)
if __name__=="__main__":     # both print face down
    O=sys.argv[1]
    v,t=flat(door(),True);write(os.path.join(O,"8_Reggie_heart_door_bronze_v3.3mf"),v,t,np.zeros(len(t),int),[("Bronze","#8C6239")],None);print(len(t),np.ptp(v,axis=0))
    m=insert().rotate((180,0,0)); b=m.bounding_box()
    for k in range(4): m=m+ring().translate((-15+k*10.0,b[1]-7,b[2]))
    v,t=flat(m,False);write(os.path.join(O,"9_Reggie_heart_insert_white_PETG_and_4_screw_rings_v3.3mf"),v,t,np.zeros(len(t),int),[("White translucent PETG","#F4F4F0")],None);print(len(t),np.ptp(v,axis=0))
