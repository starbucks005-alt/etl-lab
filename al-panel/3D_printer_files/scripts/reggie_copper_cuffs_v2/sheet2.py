exec(open('band/sheet.py').read().split("\nL=['14_")[0].replace("band/plates.pkl","band/plates2.pkl"))
Pp.update({k:v for k,v in pickle.load(open('band/plates.pkl','rb')).items() if k[:2] in('14','15')})
L=sorted(Pp);T=['14: inside, glue (front)','15: inside, glue (rear)','18: copper, front seam','19: copper, rear seam + front legs','20: copper, back legs']
N=[dict(J1='front to middle',FL='left leg\n1 nick',FR='right leg\n2 nicks'),dict(J2='middle to rear',RL='left leg\n1 nick',RR='right leg\n2 nicks'),dict(B1='front seam'),dict(B2='rear seam',FL='front\nleft',FR='front\nright'),dict(RL='back\nleft',RR='back\nright')]
W_=Image.new('RGB',(2850,1900),(244,244,244));d=ImageDraw.Draw(W_)
for i,n in enumerate(L):
    x,y=((i%3)*950,(i//3)*950);W_.paste(top(n,(120,140,165) if i<2 else (196,112,66)),(x+5,y+65));d.text((x+30,y+16),T[i],fill=(20,20,20),font=ft(34))
    for k,l in N[i].items():
        v=np.asarray(Pp[n][k][0]);c=(v.min(0)+v.max(0))/2;px=x+475+(c[0]-135)*3.4;py=y+505-(c[1]-135)*3.2
        if k in('J1','J2','B1','B2'): py=y+505-(v[:,1].min()-135)*3.2+40
        d.multiline_text((px,py),l,fill=(20,20,20),font=ft(25),anchor='mm',align='center')
W_.save('band/sheet2.png')
