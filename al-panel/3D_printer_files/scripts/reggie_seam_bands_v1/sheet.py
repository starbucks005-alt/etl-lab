exec(open('band/plate.py').read().split("\nif __name__")[0])
s_=open('rend.py').read();exec(s_.split("z=zipfile.ZipFile(")[0].replace("P=pickle.load(open('neckset.pkl','rb'));",""));exec(s_[s_.index("def view("):s_.index("up=dict(")])
import glob
fb=sorted(glob.glob('/usr/share/fonts/**/DejaVuSans-Bold.ttf',recursive=True)+glob.glob('/usr/share/fonts/**/LiberationSans-Bold.ttf',recursive=True))[0];ft=lambda n:ImageFont.truetype(fb,n)
Pp=pickle.load(open('band/plates.pkl','rb'))
def top(n,col,S=3.4):
    I=[]
    for k,q in Pp[n].items():
        v,t=q;p,m_,c=pts(np.asarray(v,float),np.asarray(t,int),np.tile(np.array(col,float),(len(t),1)),1500000);I.append((p,m_,c))
    return view(I,(.001,-.35,1),S,(940,880),np.array([135,135,5.]))
L=['14_Reggie_front_inside_rings_ANY_v7','15_Reggie_rear_inside_rings_ANY_v7','18_Reggie_front_and_back_leg_bands_Co_v1','19_Reggie_rear_seam_band_Co_v1']
T=['14: inside, front','15: inside, rear','18: copper, front seam + back legs','19: copper, rear seam']
N=[dict(J1='front to middle',FL='left leg\n1 nick',FR='right leg\n2 nicks'),dict(J2='middle to rear',RL='left leg\n1 nick',RR='right leg\n2 nicks'),dict(B1='front seam',BRL='left\nleg',BRR='right\nleg'),dict(B2='rear seam')]
W_=Image.new('RGB',(1900,1900),(244,244,244));d=ImageDraw.Draw(W_)
for i,n in enumerate(L):
    x,y=(i%2)*950,(i//2)*950;W_.paste(top(n,(120,140,165) if i<2 else (196,112,66)),(x+5,y+65));d.text((x+30,y+16),T[i],fill=(20,20,20),font=ft(34))
    for k,l in N[i].items():
        v=Pp[n][k][0];c=(np.asarray(v).min(0)+np.asarray(v).max(0))/2;px=x+475+(c[0]-135)*3.4;py=y+505-(c[1]-135)*3.2
        if k in('J1','J2','B1','B2'): py=y+505+(-(np.asarray(v)[:,1].min()-135)*3.2)+34 
        d.multiline_text((px,py),l,fill=(20,20,20),font=ft(25),anchor='mm',align='center')
W_.save('band/sheet.png')
