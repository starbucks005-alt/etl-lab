import sys;sys.path.insert(0,"/tmp/claude-0/s/628702859433/scratchpad")
import pickle,numpy as np
exec(open('parts13.py').read().split('# ---- strap')[0].split("exec(")[0])
c=ld(pickle.load(open('set15.pkl','rb'))['chest']);o=ld(pickle.load(open('chest.pkl','rb'))['chest']).transform(bk)
for z in(.4,2,4,6,7.6):
    a,b=c.slice(z),o.slice(z);H_=lambda s:CS.batch_boolean([CS([q[::-1]]) for q in s.to_polygons() if ar(q)<-3000] or [CS()],mf.OpType.Add);print(z,'added mm2',round((a-b).area(),1),'taken',round((b-a).area(),1),'big openings before, after',round(H_(b).area()),round(H_(a).area()),'filled in',round((H_(b)^a).area(),2))
