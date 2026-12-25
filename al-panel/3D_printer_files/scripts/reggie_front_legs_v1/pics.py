from look import *
L=make('left',True); R=make('right',False)
def P(o,ex=0,flip=False,dx=0):
    Q=[]
    def add(m,c,v=(0,0,0)):
        w,g,k=colors(o,m) if c is None else (*arr_(m),None); w=w+np.array(v,float)
        if flip: w=w*[-1,1,1]+[270,0,0]; g=g[:,::-1]
        Q.append((w+[dx,0,0],g,COL[k] if c is None else c))
    add(o['leg'],None); add(o['foot'],None,(0,0,-ex)); add(o['arm'].transform(o['fa']),BR,(ex*.6,0,0))
    from export import screws
    for n in('knee','ankle'): add(o[n].transform(o['f_'+n]),BR,(0,-ex*.6,0))
    if not ex: add(screws(o),(190,192,198))
    if 'bezel' in o: add(o['bezel'].transform(o['fr']),BR,(0,-ex*.6,-ex)); add(o['reader_dummy'].transform(o['fr']),(235,235,240),(0,-ex,-ex*.85))
    return Q
def arr_(m): g=m.to_mesh64(); return np.array(g.vert_properties)[:,:3],np.array(g.tri_verts).astype(int)
A_=P(L,dx=45)+P(R,flip=True,dx=-45); S=Image.new('RGB',(2200,900))
S.paste(render(A_,(.35,-1,.2),W=900,H=900,ss=2),(0,0)); S.paste(render(P(L,40),(.7,-.8,.25),W=700,H=900,ss=2),(900,0)); S.paste(render(P(L),(.95,-.35,.15),W=600,H=900,ss=2),(1600,0)); S.save('sheet.png')
