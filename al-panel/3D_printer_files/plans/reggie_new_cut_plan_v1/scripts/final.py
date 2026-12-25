from pic import *
import sys; o=pickle.load(open('colored.pkl','rb')); OFF['name tag']=(0,-150,70); OFF['shield and heart']=(0,-175,-15); OFF['front_right leg']=(-150,-70,-45); OFF['front_right foot']=(-150,-70,-105)
F=lambda s,b=True: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),s)
v=(.78,-.6,.2)
e=mf.CrossSection.circle(1,64).scale((12,17)).translate((4,310)); tg=tube(e,-243.5,-240)+tube(mf.CrossSection.circle(6,40).translate((4,331))-mf.CrossSection.circle(3.4,40).translate((4,331)),-243,-240.5); V_,F_=arr(tg); o['name tag']=(V_,F_,np.tile(RG[3],(len(F_),1)))     # the tag drawn clean: too thin in the model to print
im,_=draw(list(o.values()),v,1900,1800,2,.86); d=ImageDraw.Draw(im); d.text((40,30),'New Reggie, assembled',font=F(46),fill=(30,30,30)); d.text((40,88),'640 mm tall. Planning model: colors and cuts are right to about 2 mm, the fur detail is softer here than in the real model.',font=F(24,0),fill=(70,70,70)); im.save('reggie_new_cut_plan_v1_assembled.png')
q=[(p[0]+np.array(OFF[n],float),p[1],p[2]) for n,p in o.items()]
im,pj=draw(q,v,2100,1700,2,.84); d=ImageDraw.Draw(im); d.text((40,30),'New Reggie, pulled apart: 14 body pieces, the shield hatch and the name tag',font=F(42),fill=(30,30,30))
L={'head':('1 Head',-60,-30),'collar ring':('2 Collar ring',150,-30),'front body':('3 Front body',-60,-190),'shield and heart':('4 Shield hatch, heart',-250,30),'name tag':('5 Name tag',-190,10),'middle body':('6 Middle body',0,-190),'rear body':('7 Rear body',60,-170),'tail':('8 Tail',130,0),'front_left leg':('9 Left front leg',120,60),'front_left foot':('10 Left front foot, reader',60,150),'front_right leg':('11 Right front leg',-240,150),'front_right foot':('12 Right front foot',-200,120),'rear_left leg':('13 Left back leg',90,-190),'rear_left foot':('14 Left back foot',-20,115),'rear_right leg':('15 Right back leg',-60,150),'rear_right foot':('16 Right back foot',-20,100)}
f=F(26)
for n,(t,dx,dy) in L.items():
    V=o[n][0]+np.array(OFF[n],float); x,y=pj((V.min(0)+V.max(0))/2); X,Y=x+dx,y+dy; w=d.textlength(t,font=f); X=min(max(X,w/2+20),2080-w/2); d.line((x,y,X,Y),fill=(20,90,160),width=3); d.ellipse((x-6,y-6,x+6,y+6),fill=(20,90,160)); d.rounded_rectangle((X-w/2-10,Y-20,X+w/2+10,Y+20),8,fill=(255,255,255),outline=(20,90,160),width=2); d.text((X-w/2,Y-16),t,font=f,fill=(20,20,20))
im.save('reggie_new_cut_plan_v1_pulled_apart.png')
