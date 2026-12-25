"""Writes the print files and the STLs. Run: python export.py OUTPUT_FOLDER   (never writes over a file that is there)"""
import sys,os,zipfile,json; from build import *
CT='<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>'
RL='<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'
FUR=[("Black","#202022"),("Tan","#B07E4C"),("Brown","#603C28"),("Cream","#EBDDB8")]; PC=['4','8','0C','1C']
def write(p,V,T,L=None):
    paint=L is not None; L=L if paint else np.zeros(len(T),int); bases=FUR if paint else [("Bronze","#8C6239")]
    R=np.round(V,4);U,inv=np.unique(R,axis=0,return_inverse=True);T=inv.reshape(-1)[T];k=(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2]);T=T[k];L=L[k]
    m="".join('<base name="%s" displaycolor="%sFF"/>'%q for q in bases); vs="".join('<vertex x="%.4f" y="%.4f" z="%.4f"/>'%tuple(q) for q in U)
    ts="".join('<triangle v1="%d" v2="%d" v3="%d" pid="1" p1="%d"%s/>'%(*q,l,' paint_color="%s"'%PC[l] if paint else '') for q,l in zip(T.tolist(),L.tolist()))
    s='<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources><basematerials id="1">'+m+'</basematerials><object id="2" type="model" pid="1" pindex="0"><mesh><vertices>'+vs+'</vertices><triangles>'+ts+'</triangles></mesh></object></resources><build><item objectid="2"/></build></model>'
    with zipfile.ZipFile(p,"x",zipfile.ZIP_DEFLATED) as f: f.writestr("[Content_Types].xml",CT);f.writestr("_rels/.rels",RL);f.writestr("3D/3dmodel.model",s)
    c=MM(mf.Mesh64(U,T.astype(np.uint64))); return c.status(),round(c.volume()/1000,2)
def stl(p,V,T):
    a=np.zeros(len(T),np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')])); a['v']=V[T]
    open(p,'xb').write(b'\0'*80+np.uint32(len(T)).tobytes()+a.tobytes())
def arr(m): g=m.to_mesh64(); return np.array(g.vert_properties)[:,:3],np.array(g.tri_verts).astype(int)
def bed(V): b=V.min(0);t=V.max(0); return V+[135-(b[0]+t[0])/2,135-(b[1]+t[1])/2,-b[2]]
back=lambda V,T:(V*[-1,1,1]+[270,0,0],T[:,::-1])
def screws(o):
    s=cyl(1.5,-9.95,2.1,24)+cyl(2.8,2.0,4.0,24)-hexa(2.5,2.8,9); P=[]
    for x in(0,o['info']['arm'][0]): P.append(s.translate((x,0,.6)).transform(o['fa']))
    for n,D in(('knee',9.0),('ankle',6.8)): P.append(s.translate((0,0,min(D-2.4,5.4)-2)).transform(o['f_'+n]))
    for f in o['fj']: P.append(dn(s.translate((0,0,-.6)).transform(f)))
    return MM.batch_boolean(P,mf.OpType.Add)
if __name__=='__main__':
    O=sys.argv[1]; S=os.path.join(O,'stl'); os.makedirs(S,exist_ok=True); log={}
    L=make('left',True);R=make('right',False)
    fl=np.array([[1,0,0],[0,-1,0],[0,0,-1.]])
    for o,sd in((L,'left'),(R,'right')):
        r=sd=='right'
        for nm,fn in(('leg','%d_Reggie_front_%s_leg_v3.3mf'%(1+r,sd)),('foot','4_Reggie_front_right_foot_v1.3mf' if r else '3_DO_NOT_PRINT_YET_Reggie_front_left_reader_foot_v1.3mf')):
            V,T,K=colors(o,o[nm]); 
            if r: V,T=back(V,T)
            stl(f'{S}/{nm}_{sd}.stl',V,T); W=V@fl.T if nm=='leg' else V; log[fn]=(write(os.path.join(O,fn),bed(W),T,K),np.ptp(V,axis=0).round(1).tolist())
        for nm in('arm','knee','ankle','screws')+(() if r else('bezel','reader_dummy')):
            m=screws(o) if nm=='screws' else o[nm].transform(o['fa' if nm=='arm' else 'fr' if nm in('bezel','reader_dummy') else 'f_'+nm]); V,T=arr(m)
            if r: V,T=back(V,T)
            stl(f'{S}/{nm}_{sd}.stl',V,T)
            if nm!='screws' and not r: log[nm]=(round(m.volume()/1000,2),np.ptp(arr(o[nm])[0],axis=0).round(1).tolist())
    P=[]
    for i,o in enumerate((L,R)):
        P+=[o['arm'].translate((-26,-34+i*32,0)),o['knee'].translate((-18+i*36,30,0)),o['ankle'].translate((-18+i*36,48,0))]
    fn='5_Reggie_front_leg_metal_pieces_bronze_v1.3mf'; V,T=arr(MM.batch_boolean(P,mf.OpType.Add)); log[fn]=(write(os.path.join(O,fn),bed(V),T),np.ptp(V,axis=0).round(1).tolist())
    fn='6_DO_NOT_PRINT_YET_Reggie_reader_bezel_bronze_v1.3mf'; V,T=arr(L['bezel']); log[fn]=(write(os.path.join(O,fn),bed(V),T),np.ptp(V,axis=0).round(1).tolist())
    # hole test: three holes; notches in the edge count which one it is
    t=ex(off(CS.square((74,30),True),3),0,RD_WALL)
    for i,d in enumerate((25.3,25.6,26.0)):
        x=-26+i*26.0; x=(-28,0,28)[i]; t=t+cyl(16,0,RD_WALL,96).translate((x,0,0))-cyl(d/2,-1,9,96).translate((x,0,0))
        for k in range(i+1): t=t-cyl(1.2,-1,9,24).translate((x+(k-i/2)*4,-18,0))
    fn='7_Reggie_reader_hole_test_v1.3mf'; V,T=arr(t); log[fn]=(write(os.path.join(O,fn),bed(V),T),np.ptp(V,axis=0).round(1).tolist()); stl(f'{S}/hole_test.stl',V,T)
    for k,v in log.items(): print(k,v)
