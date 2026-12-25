import pickle,itertools; from base import *; from dog import make,HEADUP,FN,HUB_Z,servo,horn,WR
O=pickle.load(open('base.pkl','rb')); G={k:M_(*v) for k,v in O.items()}; d=make(); print('dog',{k:(d[k].status().name,round(d[k].volume()/1000,1),np.round(d[k].bounding_box(),1).tolist()) for k in('body','head')}); G['body']=d['body']; G['head']=d['head'].translate(tuple(HEADUP)); G['servo']=servo().transform(FN); G['hub']=d['hub'].transform(FN)
G['din']=G['dinner'].translate((*BOWL,2.05)); 
use=['box','nose','tail','door','lock','cam','lscrew','shelf','lid','bowl','window','holder','reader','board','usb','din','body','head','servo','hub']
# food boxes on the shelf
B3=[boxed(-79.3+1.4+22+j*44.6,ROWX-18.4*i,q) for i in range(5) for j in range(3) for q in('tray','cover')]; G['boxes']=U(B3); use.append('boxes')
print('food boxes: rows back to',ROWX-18.4*4-18,'cabinet back at',DUCT[1])
for a,b in itertools.combinations(use,2):
    v=(G[a]^G[b]).volume(); g=G[a].min_gap(G[b],1.0)
    if v>1e-3 or g<.25: print(a,b,'overlap',round(v,3),'gap',round(g,3))
dr=G['door']+G['lock']+G['lscrew']; rest=G['box']+G['nose']+G['tail']+G['lid']+G['shelf']+G['boxes']
def turncam(a): y,z=LK; return G['cam'].translate((0,-y,-z)).rotate((a,0,0)).translate((0,y,z))
for a in range(0,91,15): c=turncam(a); print('lock turned',a,'hits',round((c^(rest+G['door'])).volume(),3),end=' | ')
print(); full=dr+turncam(90)
for a in(0,2,5,10,20,40,60,80,88,90,92): m=full.translate((-PIV[0],-PIV[1],0)).rotate((0,0,-a)).translate((*PIV,0)); print('door open',a,'hits',round((m^rest).volume(),3),'gap',round(m.min_gap(rest,2),2),end=' | ')
print(); m=(dr+G['cam']).translate((-PIV[0],-PIV[1],0)).rotate((0,0,-2)).translate((*PIV,0)); print('locked and pulled 2 degrees hits',round((m^rest).volume(),2))
a,b=foodbox(); m=b.mirror((0,0,1)).translate((0,0,FT)); print('food box halves overlap',(a^m).volume(),'dinner in box',(G['dinner'].translate((0,0,1.7))^(a+m)).volume(), 'dinner in bowl gap',G['din'].min_gap(G['bowl'],2))
# paws on the lid
for x,y,h in FEET: print('paw',x,y,'body top over the hole:',[round(cyl(3.0,h,h+t).translate((x,y,0)).volume()-(cyl(3.0,h,h+t).translate((x,y,0))^G['body']).volume(),1) for t in(1,2)], 'side',round((cyl(3.2,0,h).translate((x,y,0))-cyl(1.71,-1,99).translate((x,y,0))-G['body']).volume(),2))
print('wire way open at the lid',(cyl(3.9,-6,2).translate((*WIRE,0))^(G['lid']+G['box']+G['body'])).volume())
# weights
PLA=1.24
def g(m,wall,inf): # shell plus sparse inside, rough
    A=m.surface_area(); V=m.volume(); s=min(V,A*wall*.85); return PLA*(s+(V-s)*inf)/1000
W=dict(body=247,head=40,box=302,nose=27,tail=26,door=37,lid=139,bowl=11,shelf=33,holder=9,board=110,servo=14,reader=25,lock=3)   # g, from the design tool's print estimate
print({k:round(v) for k,v in W.items()}); 
cen=lambda m:np.array(m.refine_to_length(30).to_mesh64().vert_properties)[:,:3].mean(0)
def com(m):
    V,F=arr(m); T=V[F]; v=np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2]))/6; return (v[:,None]*T.sum(1)/4).sum(0)/v.sum()
def tip(extra):
    P=[(w,com(G[k])) for k,w in W.items() if k in G]+extra; t=sum(p[0] for p in P); c=sum(p[0]*p[1] for p in P)/t; F=t*9.81/1000; h=c[2]-ZB
    arm={'to the door side':(X-c[0]),'to the back':(X+c[0]),'nose first':(c[1]-Y0),'tail first':(Y1-c[1])}
    print('weight',round(t),'g, middle of weight',c.round(1)); 
    for k,a in arm.items(): H=(160 if 'side' in k or 'back' in k else 160)-ZB; print('  ',k,': tips at a push of',round(F*a/H,1),'N at the head (',round(H),'mm up), leans',round(np.degrees(np.arctan(a/h))),'degrees before it goes')
tip([])
L=54.0*0+(-29+50.5-4+0)*0
vL=18.0e0; left=box(-48.5,-29,-120,P1[0],ZF,ZT-5).volume()-box(-48.5,-40,-90,P1[0],ZF,ZT-5).volume(); right=box(29,XI,-129,P1[0],ZF,ZT-5).volume()-box(52.5,XI,-90,P1[0],ZF,ZT-5).volume(); print('weight pockets cm3',left/1000,right/1000)
tip([(left/1000*2.2,np.array([-38.7,-103,-41])),(right/1000*2.2,np.array([44,-106,-41]))])
