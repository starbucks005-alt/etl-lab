"""Plain front LEFT foot, no reader: the same ankle joint as the reader foot, so it goes on left leg v4 with the same screws and nuts. Dr. O's gift Reggie, 2026-12-25."""
from build import *; import pickle
def pair():                       # leg v4 as it is drawn (made with room for the reader), foot made without it
    a=make('left',True); b=make('left',False); 
    # leg v4 was cut a little at the front of the ankle for the reader's ring: a low lip on the foot fills that slit, 0.2 mm clear of the leg
    L=up(b['leg']-a['leg'])^MM.cube([200,60,30]).translate((0,46,H0-.02)); L=L^L.translate((0,0,-.2)); L=max(L.decompose(),key=lambda q:q.volume()); a['lip']=L
    f=b['foot']+dn(L+(L^MM.cube([200,200,.02]).translate((0,0,H0-.02))).translate((0,0,-.05)))
    f=max(f.decompose(),key=lambda q:q.volume()); g=f.to_mesh64(); W=np.array(g.vert_properties)[:,:3]; T=np.array(g.tri_verts).astype(int); a['foot']=f; a['mesh'][1]=(W,T,np.zeros(len(T),bool))
    for k in('bezel','reader_dummy','test_ring','tie_foot'): a.pop(k,None)
    return a,b
if __name__=='__main__':
    a,b=pair(); g=(b['leg']-a['leg']); print('lip',a['lip'].volume(),a['lip'].bounding_box()); print('leg v4 has less than a plain leg would by mm3',round(g.volume(),1),[ (round(q.volume(),1),[round(x) for x in q.bounding_box()]) for q in sorted(g.decompose(),key=lambda q:-q.volume())[:6]])
    print('foot cm3',a['foot'].volume()/1000,'pieces',len(a['foot'].decompose()),a['info']['bits'],b['info']['bits'],'box',a['foot'].bounding_box())
    from pics import *
    S=Image.new('RGB',(2400,900))
    for i,v in enumerate(((0,-1,.12),(.6,-.8,.15),(1,-.1,.15),(0,-.5,.9))): S.paste(render(P(a,only=None if i<3 else 'foot'),v,W=600,H=900,ss=1),(600*i,0))
    S.save('plain.png')
