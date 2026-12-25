from build import *; from ren import *; import sys,time
t=time.time(); BR=(176,120,60)
def pic(o,views,fn,explode=0,W=520,H=900):
    S=Image.new('RGB',(W*len(views),H))
    P=[]
    for n in('leg','foot'):
        m=o[n].translate((0,0,-explode)) if n=='foot' else o[n]
        w,g,k=colors(o,o[n]); P.append((w+[0,0,-explode if n=='foot' else 0],g,COL[k]))
    P.append(mm(o['arm'].transform(o['fa']).translate((explode*.5,0,0)),BR))
    for n in('knee','ankle'): P.append(mm(o[n].transform(o['f_'+n]).translate((0,-explode*.5,0)),BR))
    if 'bezel' in o:
        P.append(mm(o['bezel'].transform(o['fr']).translate((0,-explode*.6,-explode)),BR)); P.append(mm(o['reader_dummy'].transform(o['fr']).translate((0,-explode,-explode*.9)),(200,200,205)))
    for i,v in enumerate(views): S.paste(render(P,v,W=W,H=H,ss=1),(W*i,0))
    S.save(fn)
if __name__=='__main__':
    L=make('left',True); print(L['info'],time.time()-t)
    pic(L,((0,-1,.1),(.75,-.75,.15),(1,0,.1),(-1,.6,.1)),'l1.png'); pic(L,((.8,-.7,.5),(-.6,-.6,-.35),(.3,.8,.7)),'l2.png',explode=45,W=640)
    import pickle; print(time.time()-t)
