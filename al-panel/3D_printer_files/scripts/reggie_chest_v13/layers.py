import sys;sys.path.insert(0,"/tmp/claude-0/s/628702859433/scratchpad")
import zipfile,re,numpy as np,manifold3d as mf,sys
J=mf.JoinType.Round
def L(p):
    t=zipfile.ZipFile(p).read('3D/3dmodel.model').decode();V=np.array(re.findall(r'<vertex x="([-\d.e]+)" y="([-\d.e]+)" z="([-\d.e]+)"',t),float);T=np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',t),int)
    return mf.Manifold(mf.Mesh(vert_properties=V.astype(np.float32),tri_verts=T.astype(np.uint32)))
import glob
for nm,p in[(q,q) for q in sys.argv[1:]]:
    m=L(p);H=m.bounding_box()[5];pr=None;isl=[];ov=[];thin=[]
    for z in np.arange(.1,H,.4):
        s=m.slice(float(z)).simplify(.02)
        if pr is not None:
            grow=pr.offset(.3,J)
            for k in s.decompose():
                if k.area()>.3 and (k^pr).area()<.02: isl.append((round(float(z),1),round(k.area(),1),[round(v) for v in k.bounds()]))
            a=(s-pr.offset(.8,J)).area()
            if a>3: ov.append((round(float(z),1),round(a)))
        t=(s-s.offset(-.21,J).offset(.24,J)).area()
        if t>1: thin.append((round(float(z),1),round(t,1)))
        pr=s
    f=m.slice(.1);print(nm,'first layer mm2',round(f.area()),'pieces',len(f.decompose()),'| starts in mid-air',len(isl),sorted(isl,key=lambda q:-q[1])[:6],'\n  steep overhangs',ov[:20],'\n  thinner than one line',len(thin),sorted(thin,key=lambda q:-q[1])[:5])
