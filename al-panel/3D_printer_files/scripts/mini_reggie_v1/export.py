"""Writes every part as an STL plus its design file, then the assembly.  python3 export.py DESIGN_FOLDER"""
import sys,os,json; from base import *; from dog import make,split,HEADUP,FN,HUB_Z,servo,lockscrew,TURN
R=sys.argv[1]; P=os.path.join(R,'project'); S=os.path.join(R,'stl'); os.makedirs(P,exist_ok=True); os.makedirs(S,exist_ok=True)
def stl(p,V,T):
    a=np.zeros(len(T),np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')])); a['v']=V[T]; open(p,'wb').write(b'\0'*80+np.uint32(len(T)).tobytes()+a.tobytes())
from dog import big as big_; big=lambda m,v=.02:big_(m,v)
dd=make(); X1=dict(NoFloor=0)
bx_,bw=make_box(); n_,nw=panel(0); t_,tw=panel(1); dr_,dl,_=door(); al,dt,dred=dinner(); tr,cv=foodbox(); up=tuple(HEADUP)
hd=split(dd,'head'); bd=split(make(.15),'body',.5); print({k:len(arr(v)[1]) for k,v in hd.items()},{k:len(arr(v)[1]) for k,v in bd.items()})
scr=lambda L:cyl(1.25,-L,0,16)
pan=lambda L:scr(L)+cyl(2.8,0,2.0,24)-cyl(1.1,.7,3,6)
flat=lambda L:cyl(1.25,1.6,L,16)+cyl(2.9,.25,.4,24)+cyl(2.9,.4,2.05,24,1.25)-cyl(1.1,-1,1.2,6)
def nose_screw(x,z,tail): return flat(12).transform(np.array([[1.,0,0,x],[0,0,-1. if tail else 1.,Y1 if tail else Y0],[0,-1.,0,z]]))
screws=dict(screws_lid=U([pan(12).translate((x,y,-2.35)) for x,y in LIDS]),screws_ends=U([nose_screw(x,z,t) for t in(0,1) for x in(-56.5,56.5) for z in PANZ]),
 screws_paws=U([flat(14 if y<0 else 12).translate((x,y,ZT)) for x,y,_ in FEET]),screws_bowl=U([flat(12).translate((x,y,ZT)) for x,y in BSCR]))
hs=(lockscrew(False)).translate((0,0,-0.0)).transform(FN)
g1='made by print(walls: 4, infill: 20'; din=lambda m:m.translate((*BOWL,2.05)); fx=68.0
# name: (shape, title, color, material, made, print side, note)
BKC,CUC,GRC='#232327','#C4744A','#4A963A'; A={}
def add(k,m,title,color,made,mat='PLA',extra=''): A[k]=(big(big(m).simplify(.13 if k[:4]=='body' else .05 if k[:4]=='head' else .02 if k=='turf_lid' else .001)),title,color,made,mat,extra)
for n,c in(('black',BKC),('tan','#B07E4C'),('brown','#603C28'),('copper',CUC)):
    if n in bd: add('body_'+n,bd[n],'Reggie body, '+n,c,'print(walls: 4, infill: 20, multicolor: true, piece: "body")')
    if n in hd: add('head_'+n,hd[n].translate(up),'Reggie head, '+n,c,'print(walls: 3, infill: 10, multicolor: true, piece: "head")')
add('hub',dd['hub'].translate((0,0,HUB_Z)).transform(FN),'Neck hub',BKC,'print(walls: 4, infill: 100)')
pc=lambda p,w=4,i=20:f'print(walls: {w}, infill: {i}, multicolor: true, piece: "{p}")'
add('box',bx_-bw,'Box','#232327',pc('box')); add('box_waves',bw,'Box waves',CUC,pc('box')); add('nose_end',n_-nw,'Nose end panel',BKC,pc('nose')); add('nose_waves',nw,'Nose end waves',CUC,pc('nose')); add('tail_end',t_-tw,'Speaker end panel',BKC,pc('tail')); add('tail_waves',tw,'Speaker end waves',CUC,pc('tail'))
add('door',dr_-dl,'Cabinet door',BKC,pc('door')); add('door_letters',dl,'Door letters and waves',CUC,pc('door')); add('lock',lock(),'Coin lock knob',CUC,'print(walls: 4, infill: 100)'); add('lock_tongue',cam(),'Coin lock tongue',BKC,'print(walls: 4, infill: 100)')
add('shelf',shelf(),'Cabinet shelf',BKC,'print(walls: 4, infill: 20)'); add('turf_lid',lid(),'Turf lid',GRC,'print(walls: 4, infill: 25)'); add('bowl',bowl(),'Dog bowl',CUC,'print(walls: 4, infill: 30)'); add('reader_holder',holder(),'Reader holder, waits for the reader',BKC,'print(walls: 4, infill: 40)')
dn=al-dt-dred
add('dinner_bed',din(dn),'Pizza dinner, crispy bed','#6E4529',pc('dinner',3,15)); add('dinner_crust',din(dt),'Pizza dinner, crust and cheese','#DCAE62',pc('dinner',3,15)); add('dinner_pepperoni',din(dred),'Pizza dinner, pepperoni','#B02C24',pc('dinner',3,15))
bxs=[boxed(-79.3+1.4+22+j*44.6,ROWX,'tray') for j in(1,)]; cvs=[boxed(-79.3+1.4+22+j*44.6,ROWX,'cover') for j in(1,)]
add('food_box',bxs[0],'Food box, label half','#C43E2C','print(walls: 3, infill: 100)'); add('food_box_back',cvs[0],'Food box, code half','#C43E2C','print(walls: 3, infill: 100)')
bt=lambda k,m,t,c,mat,d,mass=None: A.__setitem__(k,(m,t,c,None,mat,f'  bought\n  designation "{d}"\n'+(f'  mass {mass} g\n' if mass else '')))
bt('window',window(),'Clear window','#BFE3F2','Acrylic','Clear acrylic disc, 1 1/2 in (38 mm) across, 1/8 in (3 mm) thick'); bt('reader',reader(),'QR reader GM861, stand-in','#8A8F96','ABS','GM861 QR reader, already ordered',25)
bt('round_board',board(),'Round board, stand-in','#4A4D54','ABS','Waveshare ESP32-S3-AUDIO-Board in its round case',110); bt('servo',servo().transform(FN),'Head servo MG90S, stand-in','#2B66B0','ABS','MG90S mini servo, metal gears, with its horn and screws',14)
bt('usb_socket',socket_body(),'USB-C panel socket, stand-in','#303034','ABS','USB-C panel socket with a 300 mm cable, as in the orb',12)
for k,m in screws.items(): bt(k,m,{'screws_lid':'Lid screws','screws_ends':'End panel screws','screws_paws':'Paw screws','screws_bowl':'Bowl screws'}[k],'#B9BCC2','304 stainless',{'screws_lid':'M3 x 12 pan head screw, 8','screws_ends':'M3 x 12 flat head screw, 8','screws_paws':'M3 flat head screw, 2 of 14 mm for the front paws and 2 of 12 mm for the back','screws_bowl':'M3 x 12 flat head screw, 3'}[k])
bt('screw_neck',hs,'Neck lock screw','#B9BCC2','304 stainless','M3 x 16 pan head screw, 1'); bt('screw_lock',lock_screw(),'Coin lock screw and washer','#B9BCC2','304 stainless','M3 x 8 pan head screw and M3 washer, 1')
UPS=dict(body=(0,0,1),box=(0,0,1),nose_end=(0,1,0),tail_end=(0,-1,0),door=(1,0,0),shelf=(0,0,-1),lock=(-1,0,0),lock_tongue=(-1,0,0),reader_holder=(0,0,-1),food_box=(-1,0,0),food_box_back=(1,0,0)); UPS['head']=tuple(FN[:,2]); UPS['hub']=UPS['head']
log={}
for k,(m,title,color,made,mat,extra) in A.items():
    V,T=arr(m); assert m.status()==mf.Error.NoError,(k,m.status()); stl(f'{S}/{k}.stl',V,T); base=k.split('_')[0] if k.split('_')[0] in('body','head','dinner') else {'box_waves':'box','nose_waves':'nose_end','tail_waves':'tail_end','door_letters':'door'}.get(k,k); u=UPS.get(base,(0,0,1))
    s=f'partdown 3\npart "{title}" {{\n  // Drawn as a mesh by base.py and dog.py in the repository.\n  material "{mat}"\n  color "{color}"\n'+(f'  made by {made}\n' if made else '')+extra+f'  shape = import("{k}.stl")\n  frame own = place(origin: [0, 0, 0], z: [0, 0, 1])\n'
    if made: 
        # up in print: the frame's z points down into the bed
        uu=np.array(u,float); uu=-uu if base in('nose_end','tail_end','door','shelf','lock','lock_tongue','reader_holder','food_box','food_box_back') and False else uu
        lo=(V@uu); q=V.mean(0); q=q-uu*(q@uu-lo.min()); 
        whole={'body':dd['body'],'head':dd['head'].translate(up)}.get(base); 
        if whole is not None: q=arr(whole)[0].mean(0); q=q-uu*(q@uu-(arr(whole)[0]@uu).min())
        s+=f'  frame print_bed = place(origin: [{q[0]:.3f} mm, {q[1]:.3f} mm, {q[2]:.3f} mm], z: [{-uu[0]:.6f}, {-uu[1]:.6f}, {-uu[2]:.6f}])\n'
    if k=='body_black': o=FN[:,3]; s+=f'  frame neck = place(origin: [{o[0]:.4f} mm, {o[1]:.4f} mm, {o[2]:.4f} mm], z: [{FN[0,2]:.6f}, {FN[1,2]:.6f}, {FN[2,2]:.6f}])\n'
    if k=='head_black': o=FN[:,3]; s+=f'  frame neck = place(origin: [{o[0]:.4f} mm, {o[1]:.4f} mm, {o[2]:.4f} mm], z: [{FN[0,2]:.6f}, {FN[1,2]:.6f}, {FN[2,2]:.6f}])\n'
    if k in('door','box'): s+=f'  frame hinge = place(origin: [{PIV[0]} mm, {PIV[1]} mm, 0], z: [0, 0, -1])\n'
    if k in('door','lock'): s+=f'  frame knob = place(origin: [{X} mm, {LK[0]} mm, {LK[1]} mm], z: [1, 0, 0])\n'
    open(f'{P}/{k}.part.txt','w').write(s+'}\n'); log[k]=(round(m.volume()/1000,1),len(T))
doors=['door_letters']; locks=['lock_tongue','screw_lock']; heads=[k for k in A if k.startswith('head_') and k!='head_black']+['hub','screw_neck']
a='partdown 3\nassembly "Mini Reggie on his talking base" {\n'+''.join(f'  use {k} = part("{k}.part")\n' for k in A)
a+='  // The box stands still. Reggie, the lid and the ends are screwed to it.\n'
for k in A:
    if k in('box','door','lock','head_black'): continue
    h='door' if k in doors else 'lock' if k in locks else 'head_black' if k in heads else 'box'; a+=f'  joint {k}_at = fixed({h}.own, {k}.own, same_way: true)\n'
a+=f'  // His head turns this far each way. A peg on the body stops it there.\n  joint head_turn = revolute(body_black.neck, head_black.neck, limit: -{TURN}..{TURN} deg, at: 0 deg, same_way: true)\n  joint door_open = revolute(box.hinge, door.hinge, limit: 0..90 deg, at: 0 deg, same_way: true)\n  joint coin_turn = revolute(door.knob, lock.knob, limit: 0..90 deg, at: 0 deg, same_way: true)\n}}\n'
open(P+'/main.asm.txt','w').write(a)
json.dump({"name":"Snapmaker U1","bed":["270 mm","270 mm","270 mm"]},open(P+'/printer.txt','w'))
print(log)
