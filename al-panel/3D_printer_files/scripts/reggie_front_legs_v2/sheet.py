from pics import *
L=make('left',True); R=make('right',False)
A_=P(L,dx=45)+P(R,flip=True,dx=-45); S=Image.new('RGB',(2200,900))
S.paste(render(A_,(.45,-1,.2),W=900,H=900,ss=2),(0,0)); S.paste(render(P(L,45),(.7,-.8,.25),W=700,H=900,ss=2),(900,0)); S.paste(render(P(L),(.95,-.35,.15),W=600,H=900,ss=2),(1600,0)); S.save('sheet.png')
