import sys;sys.path.insert(0,'.');sys.argv=['x']
exec(open('band/asm.py').read().split("if __name__=='__main__':")[0].replace("open('band/build.py').read().split(\"if __name__\")","open('band/build.py').read().split(\"if __name__\")"))
import zipfile
z=4.2
flip=lambda m:m.rotate((180,0,0))
def sit(m): b=m.bounding_box();return m.translate((-(b[0]+b[3])/2,-(b[1]+b[4])/2,-b[2]))
def notch(m,n):                       # little nicks in the inside top edge: 1 = left leg, 2 = right leg
    s=m.slice(m.bounding_box()[5]-1);b=s.bounds();c=np.array([(b[0]+b[2])/2,(b[1]+b[3])/2]);H=min(s.to_polygons(),key=ar)[::-1];top=m.bounding_box()[5]
    for i in range(n):
        q,_=ray(CS([H]),c,np.radians(90+(i-(n-1)/2)*9));m=m-cyl(1.,top-4,top+1,24).translate((q[0],q[1],0))
    return m
R_={'J1':sit(O['J1']),'J2':sit(flip(O['J2']))}
for k,n in(('FL',1),('FR',2),('RL',1),('RR',2)): R_[k]=sit(notch(O['ring_'+k],n))
C_={'B1':sit(O['B1']),'B2':sit(O['B2']),'BRL':sit(O['B_RL']),'BRR':sit(O['B_RR'])}
fp=lambda m:CS([p for p in m.project().to_polygons() if ar(p)>0]);foot=lambda m:m.project()
def steep(m):                          # how far any layer reaches out past the one below it (0.28 layers)
    h=m.bounding_box()[5];w=0;zz=0
    for t in np.arange(.3,h-.3,.28):
        d=m.slice(t+.28)-m.slice(t)
        for e in(.15,.28,.45,.7,1.,1.5,2,3):
            if (m.slice(t+.28)-m.slice(t).offset(e,J)).area()>1.: 
                if e>w:w=e;zz=t
            else: break
    return w,round(zz,1)
def lay(M,pos):
    out={k:M[k].rotate((0,0,p[2])).translate((p[0],p[1],0)) for k,p in pos.items()};K=list(out)
    for i,a in enumerate(K):
        b=np.array(out[a].bounding_box());assert b[0]>5 and b[1]>5 and b[3]<265 and b[4]<265,(a,b.round(1))
        for c in K[i+1:]:
            g=(foot(out[a]).offset(1.6,J)^foot(out[c]).offset(1.6,J)).area();print(a,c,'closer than 3.2 mm' if g>0 else 'ok',end=' | ')
    print();return out
def save(out,names,path):
    X=['<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>'];it=[]
    for i,(k,m) in enumerate(out.items(),1):
        v,t=gm(m);X.append('<object id="%d" type="model" name="%s"><mesh><vertices>'%(i,names[k])+''.join('<vertex x="%.4f" y="%.4f" z="%.4f"/>'%tuple(p) for p in v)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(p) for p in t)+'</triangles></mesh></object>');it.append('<item objectid="%d"/>'%i)
    X.append('</resources><build>'+''.join(it)+'</build></model>')
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as Z:
        Z.writestr('[Content_Types].xml','<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        Z.writestr('_rels/.rels','<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="r0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        Z.writestr('3D/3dmodel.model',''.join(X))
if __name__=='__main__':
    for k,m in {**R_,**C_}.items(): b=np.array(m.bounding_box());print(k,(b[3:]-b[:3]).round(1),'first layer mm2',round(m.slice(.15).area()),'reaches out',steep(m))
    st=W['strap'];low=st^MA.cube((500,500,12)).translate((-100,-100,166.8))
    for q in low.decompose(): b=q.bounding_box();print('strap end at',np.round(b,0).tolist(),'angle',round(float(np.degrees(np.arctan2((b[1]+b[4])/2-135,(b[0]+b[3])/2-135)))%360))
    L_={}
    for nm,M,pos in(('14_Reggie_front_inside_rings_ANY_v7',R_,dict(J1=(135,135,0),FL=(105,135,0),FR=(165,135,0))),('15_Reggie_rear_inside_rings_ANY_v7',R_,dict(J2=(135,135,0),RL=(104,135,0),RR=(166,135,0))),
                    ('18_Reggie_front_and_back_leg_bands_Co_v1',C_,dict(B1=(135,135,0),BRL=(94,138,0),BRR=(174,138,0))),('19_Reggie_rear_seam_band_Co_v1',C_,dict(B2=(135,135,0)))):
        L_[nm]=lay(M,pos)
    pickle.dump({n:{k:gm(m) for k,m in o.items()} for n,o in L_.items()},open('band/plates.pkl','wb'))
