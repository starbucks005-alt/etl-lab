from disc import *
d=pickle.load(open('../neckset.pkl','rb'));G={k:MA(mf.Mesh(vert_properties=v.astype(np.float32),tri_verts=t.astype(np.uint32))) for k,(v,t) in d.items()}
print({k:G[k].status().name for k in G})
v=lambda a,b:round((a^b).volume(),2)
rot=lambda m,a:m.rotate((0,0,a))
HB=Z1-6.5
def head(lip,ch,ecc=0): return (cyl(64,HB,60)-cyl(50.75,HB-1,Z1)-cyl(45,Z1-1,Z1+lip+.001)-cyl(ch,Z1+lip,61)).translate((ecc,0,0))
sus_lo=box(-35.5,35.5,-35.5,35.5,-6,-4.5)+cyl(28,-6,-1)-cyl(20,-7,4);sus_hi=box(-35.5,35.5,-35.5,35.5,1.5,3)+cyl(28,-.9,3)-cyl(20,-7,4)
sp=29.5
def fast(L,hr,hh,seat,up=1): # screw with head
    return cyl(L[0],seat,seat+up*L[1],n=32) if up>0 else cyl(L[0],seat-L[1],seat,n=32)
s6=lambda x,y,seat: (cyl(1.75,seat,seat+12.7,n=32)+cyl(3.5,seat-2.5,seat,n=32)).translate((x,y,0))
s6d=lambda x,y,seat:(cyl(1.75,seat-12.7,seat,n=32)+cyl(3.5,seat,seat+2.5,n=32)).translate((x,y,0))
C4=[(a*sp,b*sp) for a in(1,-1) for b in(1,-1)]
lowscr=MA.batch_boolean([s6d(x,y,-4.5) for x,y in C4],mf.OpType.Add)
nut=lambda af,z,h,x,y,r=0:MA.cylinder(h,af/3**.5,af/3**.5,6).rotate((0,0,r)).translate((x,y,z))
upscr=MA.batch_boolean([s6(x,y,1.5) for x,y in C4]+[nut(7.94,5.4,4.37,x,y,45+30) for x,y in C4],mf.OpType.Add)
def tabs(zb,ang): return MA.batch_boolean([place(tab.rotate((0,0,ang)).translate((0,0,zb)),a) for a in ANG],mf.OpType.Add)
cs=MA.batch_boolean([place(cyl(1.5,3,33,n=32)+cyl(3.,.0,3,n=32),a) for a in ANG],mf.OpType.Add)
fixed=dict(neck=G['neck'],deck=G['deck'],plate=G['plate'],servo=G['servo'],sus_lo=sus_lo,lowscr=lowscr,ring=G['testring'])
for lip,ch in((7.5,64-3),(13.5,52)):
    zb=Z1+lip;T=tabs(zb,0)
    print('lip',lip,'head/disc',v(head(lip,ch),disc),'clamps/head',v(T.translate((0,0,.01)),head(lip,ch)),'off centre .5:',v(T.translate((0,0,.01)),head(lip,ch,.5)),'clamp/disc',v(T,disc),'grip area each mm2',round((tab.slice(1)^(CS.circle(70,180)-CS.circle(45,240)).translate((-RP,0))).area()),'screw past nut',round(33-(zb+8),1),'nuts/head',v(upscr,head(lip,ch,.5)))
    print('  parked, head slides over (off centre .5):',v(tabs(zb+1,-90),head(lip,ch,.5)),v(tabs(zb+1,-90),MA.cylinder(50,45,45,240).translate((.5,0,0))) and 'inside opening' , 'outside opening',round((tabs(zb+1,-90)-cyl(45,0,80).translate((.5,0,0))).volume(),2),'parked/disc',v(tabs(zb+1,-90),disc))
    print('  swing/block overlap by angle',[(a,v(tabs(zb,a),disc)) for a in(4,2,1,0,-20,-45,-70,-90,-93,-96)])
turn=dict(disc=disc,sus_hi=sus_hi,upscr=upscr,clampscr=cs,link=link,head=head(7.5,61))
bad=[]
for a in range(-25,26,5):
    for k,m in turn.items():
        for f,g in fixed.items():
            if k=='link' and f=='servo': continue
            q=v(rot(m,a),g)
            if q>.05: bad.append((a,k,f,q))
print('turning -25..25 overlaps',bad)
print('link/servo horn stand-in touch only',v(link.translate((0,0,.01)),G['servo']),'link/disc',v(link,disc),'link/sus',v(link,sus_lo+sus_hi),'disc/sus',v(disc.translate((0,0,.01)),sus_hi),'clampscr/sus',v(cs,sus_hi),'upscr/disc',v(upscr,disc),'cs/disc',v(cs.translate((0,0,-.01)),disc))
print('min gaps: head-neck',round(turn['head'].min_gap(G['neck'],10),2),'disc-neck',round(disc.min_gap(G['neck'],10),2),'link-deck',round(link.min_gap(G['deck'],10),2),'link-disc side',round(link.min_gap(disc,3),2),'link-plate',round(link.min_gap(G['plate'],30),2),'upper vs lower screws at 25',round(rot(upscr,25).min_gap(lowscr,20),2),'clampscr vs lower susan',round(min(rot(cs,a).min_gap(sus_lo+lowscr,20) for a in range(-25,26,5)),2),'post top below head inside',16)
# how far link can slide up/down and still hold
print('link post inside disc over mm:',16-Z0,' link up slack before base meets deck',round(min(u for u in np.arange(0,6,.1) if v(link.translate((0,0,float(u))),G['deck'])>.01),1))
# tool ways, from below, through the window at 180 deg; servo unit out; neck in place; chest off
up=G['neck']+G['deck']+sus_lo+lowscr
w=lambda R,r,top:cyl(r,-90,top,n=48).translate((-R,0,0))
for name,R,sh in(('clamp screw M3',RP,sus_hi),('lazy Susan top screw',D,rot(sus_hi,45))):
    top=0. if 'M3' in name else -1.
    print(name,'widest straight driver from below, mm dia:',max([2*r for r in np.arange(1,6,.25) if v(w(R,r,top),up)+(v(w(R,r,top),sh))<.01],default=0),' screw+head can go in:',v(w(R,3.0 if 'M3' in name else 3.5,top),up)<.01,' with servo unit in:',v(w(R,1.5,top),G['plate']+G['servo']+link)<.01)
low=rot(sus_hi,45);print('lower lazy Susan screws from above with top turned 45, driver dia free',max([2*r for r in np.arange(1,6,.25) if v(cyl(r,-2,40).translate((sp,sp,0)),low)<.01],default=0))
m3=[(48.5*np.cos(np.radians(a)),48.5*np.sin(np.radians(a))) for a in(25,155,215,335)]
print('plate to neck screws from above, lazy Susan on, disc off, driver dia',[max([2*r for r in np.arange(1,6,.25) if v(cyl(r,-2,40).translate((*p,0)),sus_lo+sus_hi+G['neck']+lowscr)<.01],default=0) for p in m3])
print('servo unit out downward (link+servo+plate) through deck/neck:',max(v((link+G['servo']).translate((0,0,-float(u))),G['deck']+G['neck']) for u in range(0,60,5)),'link through deck: post corner radius 7.3 in hole 8')
