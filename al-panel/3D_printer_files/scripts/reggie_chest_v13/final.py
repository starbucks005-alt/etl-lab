import sys;sys.path.insert(0,"/tmp/claude-0/s/628702859433/scratchpad")
import pickle,numpy as np
exec(open('parts13.py').read().split('# ---- strap')[0].split("exec(")[0])
D=pickle.load(open('set16.pkl','rb'));c=ld(D['chest']);st,aL,aR,sh=[ld(D[k]) for k in('strap','armL','armR','shield')];o=ld(pickle.load(open('chest.pkl','rb'))['chest']).transform(bk)
for a,b in((n1,n2) for i,n1 in enumerate(('c','st','aL','aR','sh')) for n2 in ('c','st','aL','aR','sh')[i+1:]):
    v=(globals()[a]^globals()[b]).volume()
    if v>.05: print('overlap',a,b,round(v,2))
print('neck, lock ring, switch into chest',[round((k.transform(bk)^c).volume(),2) for k in(N,RG,SW)],'into strap',[round((k.transform(bk)^st).volume(),2) for k in(N,RG,SW)])
u=np.array(F[:,2]);print('strap lifting off toward the neck, mm3 touching',[(k,round((st.translate(tuple(u*k))^c).volume(),1)) for k in(.5,1,2,4,7,11)])
for nm,a,s in(('left',aL,1),('right',aR,-1)): print(nm,'arm pulling straight off',[round((a.translate((s*k,0,0))^c).volume(),1) for k in(.5,1,3,6)])
B=MA.cube((59,57,77)).translate((104.6,89,60));print('board room v12/new',round((B^o).volume()),round((B^c).volume()));E=MA.cube((400,400,8)).translate((-60,-60,0));print('joining edge, new against v12: added',round(((c^E)-o).volume(),1),'taken',round(((o^E)-c).volume(),1))
