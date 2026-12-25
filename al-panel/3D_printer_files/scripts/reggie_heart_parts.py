"""Reggie's heart door and its insert. Dr. O's design: a metal look heart door on his chest,
with a white translucent PETG heart so the red light on the round board shows through.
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
def heart(W,vc):               # full width W, centre height vc = distance of cleft above local origin
    h=cr(H)*W; h[0,0]=0;h[-1,0]=0
    p=np.vstack([h,(h[1:-1]*[-1,1])[::-1]]); p=p+[0,vc]
    a=np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])
    return CS([p if a>0 else p[::-1]])
off=lambda c,d:c.offset(d,mf.JoinType.Round,2.0,48) if d else c
ex=lambda c,z0,z1:mf.Manifold.extrude(c,z1-z0).translate((0,0,z0))
def cyl(x,y,z0,z1,r,seg=96,r2=None): return mf.Manifold.cylinder(z1-z0,r,r2 if r2 is not None else r,seg).translate((x,y,z0))
WD,VC=92.0,33.5; T=3.6; IT=2.0; LED=2.6; GAP=.35
DOOR=heart(WD,VC); INS=heart(56.0,VC-33.5+22.5)   # insert heart, centred on the light
EARS=CS.square((72,14),True).offset(2,mf.JoinType.Round,2.0,48).translate((0,11))   # sit between the door and the chest
PLATE=off(INS,1.0)+EARS
SCREWS=[(-30.0,28.0),(30.0,28.0),(0.0,-37.0)]
HOLES=[(s*x,y) for s in(-1,1) for x,y in ((26.5,-10.5),(22.3,-15.3),(18.0,-19.9),(13.7,-24.0))]
def door():
    d=ex(off(DOOR,-1.0),-1.0+0,0)          # crisp 1 mm bevel on the face
    steps=8; d=None
    for i in range(steps):
        s=ex(off(DOOR,-1.0+ (i+.5)/steps),-(i+1)/steps,-i/steps); d=s if d is None else d+s
    d=d+ex(DOOR,-T,-1.0)
    d=d-ex(off(INS,-1.5),-T-1,1)-ex(PLATE.offset(.25,mf.JoinType.Round,2.0,48),-T-1,-T+IT+.2)   # window smaller than the insert, which goes in from behind
    d=d-(ex(off(DOOR,-4.2),-.6,1)-ex(off(DOOR,-5.2),-1,2))   # panel line
    for x,y in SCREWS: d=d-cyl(x,y,-T-1,1,1.75,32)
    for x,y in HOLES: d=d-cyl(x,y,-T-1,1,1.1,24)
    for s in(-1,1): d=d+ex(CS.square((6,3.7),True).translate((s*9.0,-26.65)),-T-POST,-T)
    return d
POST=7.0
def insert(): return ex(PLATE,-T,-T+IT)+ex(off(INS,-3)-off(INS,-8),-T-4,-T+.01)   # the rib stiffens it against a push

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
if __name__=="__main__":
    O=sys.argv[1]
    v,t=flat(door(),True);write(os.path.join(O,"8_Reggie_heart_door_metal_color_v2.3mf"),v,t,np.zeros(len(t),int),[("Metal color","#6E737B")],None);print(len(t),np.ptp(v,axis=0))
    v,t=flat(insert(),True);write(os.path.join(O,"9_Reggie_heart_insert_white_PETG_v2.3mf"),v,t,np.zeros(len(t),int),[("White translucent PETG","#F4F4F0")],None);print(len(t),np.ptp(v,axis=0))
