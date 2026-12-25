from dog import *; import pickle,time
d=make(); W,T,c=paint(d['body'])
# web behind the tag is copper

Wh,Th,ch=paint(d['head']); np.savez('dogout.npz',W=W,T=T,c=c,Wh=Wh,Th=Th,ch=ch)
body=d['body']; inv=lambda m,a:m.translate(tuple(HEADUP-FN[:,3])).transform(np.c_[FN[:,:3].T,np.zeros(3)]).rotate((0,0,a)).transform(FN)
for a in(-30,-20,-10,0,10,20,30): h=inv(d['head'],a); x=h^body; print(a,'head hits body',round(x.volume(),2),'gap',round(h.min_gap(body,2),2),np.round(x.bounding_box(),0) if x.volume()>.01 else '')
for a in(-32,32): print(a,(inv(d['head'],a)^body).volume())
G=dict(servo=servo().transform(FN),hub=hub().translate((0,0,HUB_Z)).transform(FN))
print('servo in body',(G['servo']^body).volume(),'hub/head',(G['hub']^inv(d['head'],0)).volume())
S=arr(body.refine_to_length(1.5))[0]
# eyes: how wide and how much solid between the eye and the neck
from scipy.spatial import cKDTree
V=d['src'][0]; k=cKDTree(arr(M_(V,d['src'][1]).refine_to_length(1.5))[0]); e=V[(V[:,1]<-60)&(V[:,1]>-95)&(V[:,2]>155)&(V[:,2]<168)]
print('eye zone',e.min(0).round(1),e.max(0).round(1))
