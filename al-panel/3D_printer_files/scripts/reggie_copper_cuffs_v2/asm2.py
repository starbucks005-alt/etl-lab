exec(open('band/asm.py').read().split("if __name__=='__main__':")[0])
N={k:ld(pickle.load(open('band/w_%s.pkl'%k,'rb'))[0]) for k in('B1','B2','RL','RR','FL','FR')}
for k in('B1','B2','B_RL','B_RR'): W.pop(k)
W['B1']=N['B1'].translate((0,0,166.8));W['B2']=N['B2']
for k in('RL','RR','FL','FR'): W['cuff_'+k]=N[k].transform(inv)
T=pickle.load(open('tj.pkl','rb'));
for k in('sock','mv'): W['tail_'+k]=ld(T[k]).rotate((180,0,0)).translate((.13,259.86,0))
NEW=['B1','B2']+['cuff_'+k for k in('RL','RR','FL','FR')]
if __name__=='__main__':
    chk=ld(T['rear']).rotate((180,0,0)).translate((.13,259.86,0));print('tail frame vs rear box',np.round(chk.bounding_box(),1),np.round(W['rear'].bounding_box(),1))
    print('touching (mm3):')
    for i,a in enumerate(NEW):
        ba=np.array(W[a].bounding_box())
        for b in W:
            if b==a or(b in NEW and NEW.index(b)<i): continue
            bb=np.array(W[b].bounding_box())
            if (ba[:3]>bb[3:]+3).any() or (bb[:3]>ba[3:]+3).any(): continue
            v=(W[a]^W[b]).volume();print('  ',a,b,round(v,2),'gap',round(W[a].min_gap(W[b],6.),2) if v<.01 and b not in('front','middle','rear') and b[:3]!='leg' else '')
