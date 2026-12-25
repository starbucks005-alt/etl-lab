from look import *; import sys
CU=(196,108,66)
def arr_(m): g=m.to_mesh64(); return np.array(g.vert_properties)[:,:3],np.array(g.tri_verts).astype(int)
CC=np.vstack([COL[:3],CU])
def P(o,ex=0,flip=False,dx=0,only=None):
    Q=[]
    def add(w,g,c,v=(0,0,0)):
        w=w+np.array(v,float)
        if flip: w=w*[-1,1,1]+[270,0,0]; g=g[:,::-1]
        Q.append((w+[dx,0,0],g,c))
    for k,n in((0,'leg'),(1,'foot')):
        if only in(None,n): w,g,c=colors(o,k); add(w,g,CC[c],(0,0,-ex*k))
    from export import screws
    if only is None:
        if not ex: add(*arr_(screws(o)),(190,192,198))
        if 'bezel' in o: add(*arr_(o['bezel'].transform(o['fr'])),CU,(0,-ex*.6,-ex)); add(*arr_(o['reader_dummy'].transform(o['fr'])),(30,30,34),(0,-ex,-ex*.85))
    return Q
if __name__=='__main__':
    L=make('left',True)
    S=Image.new('RGB',(2400,900))
    for i,v in enumerate(((0,-1,.12),(.6,-.8,.15),(1,-.1,.15),(-.1,.75,.8))): S.paste(render(P(L,only=None if i<3 else 'leg'),v,W=600,H=900,ss=1),(600*i,0))
    S.save('in.png')
