from tpack import *
allp=MA.batch_boolean(list(L.values()),mf.OpType.Add);k=list(L);print('pieces',len(allp.decompose()),'of',len(k),'box',np.round(allp.bounding_box(),1))
print('overlaps',[(a,b) for i,a in enumerate(k) for b in k[i+1:] if L[a].min_gap(L[b],3)<2.5])
v,f=gm(allp);F='send/14_Reggie_copper_tail_joint_v1.3mf'
x='<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources><basematerials id="1"><base name="Copper" displaycolor="#C47042FF"/></basematerials><object id="2" type="model" pid="1" pindex="0"><mesh><vertices>'+''.join('<vertex x="%.4f" y="%.4f" z="%.4f"/>'%tuple(p) for p in v)+'</vertices><triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(t) for t in f)+'</triangles></mesh></object></resources><build><item objectid="2"/></build></model>'
s=zipfile.ZipFile('out/2_Reggie_neck_piece_v1.3mf')
with zipfile.ZipFile(F,'w',zipfile.ZIP_DEFLATED) as z:
    for n in('[Content_Types].xml','_rels/.rels'): z.writestr(n,s.read(n))
    z.writestr('3D/3dmodel.model',x)
V=np.array(re.findall(r'<vertex x="([-\d.]+)" y="([-\d.]+)" z="([-\d.]+)"',x),float);m_=mk(V,f);print(F,m_.status(),'cm3',round(m_.volume()/1000,1))
