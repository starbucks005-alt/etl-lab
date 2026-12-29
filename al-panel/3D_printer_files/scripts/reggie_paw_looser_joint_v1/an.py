import sys,re,zipfile,numpy as np
from lxml import etree
def load(f):
    z=zipfile.ZipFile(f); s=z.read('3D/3dmodel.model'); r=etree.fromstring(s,etree.XMLParser(huge_tree=True)); V=[];T=[];C=[]
    for e in r.iter():
        t=etree.QName(e).localname if isinstance(e.tag,str) else ''
        if t=='vertex':V.append((float(e.get('x')),float(e.get('y')),float(e.get('z'))))
        elif t=='triangle':T.append((int(e.get('v1')),int(e.get('v2')),int(e.get('v3'))));C.append(next((v for k,v in e.attrib.items() if 'paint_color' in k),''))
    return np.array(V),np.array(T),np.array(C)
if __name__=='__main__':
    for f in sys.argv[1:]:
        V,T,C=load(f); a=V[T[:,1]]-V[T[:,0]];b=V[T[:,2]]-V[T[:,0]];A=np.linalg.norm(np.cross(a,b),axis=1)/2;zc=V[T].mean(1)[:,2]
        vol=np.einsum('ij,ij->i',V[T[:,0]],np.cross(V[T[:,1]],V[T[:,2]])).sum()/6000
        print('==',f.split('/')[-1],'size',np.ptp(V,0).round(1),'min',V.min(0).round(1),'vol cm3',round(vol,1))
        u=sorted(set(C)); print('codes',[x[:12] for x in u[:8]],len(u))
        for c in u[:6]: print('  ',c[:10],'cm2',round(A[C==c].sum()/100,1),'by height',(np.histogram(zc[C==c],bins=np.linspace(V[:,2].min(),V[:,2].max(),9),weights=A[C==c])[0]/100).round(0))
