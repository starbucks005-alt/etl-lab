exec(open('band/asm2.py').read().split("\nif __name__")[0])
import trimesh
D=pickle.load(open('hatch/set.pkl','rb'));mid=trimesh.load('hatch/mid.ply',process=False).bounds
print('middle in the cover drawing',mid.round(1).tolist(),'here',np.round(W['middle'].bounding_box(),1))
for k in('cover','trayP','tray'):
    v,f=D[k];v=np.asarray(v,float)[:,[0,2,1]];
    print(k,v.min(0).round(1),v.max(0).round(1))
    for b in('B1','B2'):
        bb=np.array(W[b].bounding_box());print('  ',b,'z',bb[[2,5]].round(1))
c=mf.Manifold(mf.Mesh(np.asarray(D['cover'][0],np.float32)[:,[0,2,1]],np.asarray(D['cover'][1],np.uint32)[:,::-1]));print(c.status(),c.volume())
sh_=np.array(W['middle'].bounding_box()[:3])-mid[0];c=c.translate(sh_.tolist())
for b in('B1','B2'): v=(c^W[b]);print(b,'overlap',round(v.volume(),1),np.round(v.bounding_box(),1) if v.volume()>0 else c.min_gap(W[b],10.))
