import sys;sys.argv=['x']
exec(open('band/build.py').read().split("if __name__")[0])
O={k:ld(p) for k,p in pickle.load(open('band/out.pkl','rb')).items()};JT={k:(ld(a),ld(b)) for k,(a,b) in pickle.load(open('band/joint.pkl','rb')).items()}
Fs=F.translate((0,0,-166.8));As=A.translate((0,0,-166.8))
P={'J1':(As,Fs),'J2':(R,A)};P.update({'ring_'+k:v for k,v in JT.items()})
print('INSIDE RINGS: plastic that overlaps the body, seated and while sliding in (mm3)')
for k,(lo,hi) in P.items():
    m=O[k];print(k,'seated',round((m^lo).volume(),2),round((m^hi).volume(),2),'sliding',[ (d,round((m.translate((0,0,d))^lo).volume(),1),round((m.translate((0,0,-d))^hi).volume(),1)) for d in(2,4,6)],'sideways .3',[round((m.translate((x,y,0))^(lo+hi)).volume(),1) for x,y in((.3,0),(-.3,0),(0,.3),(0,-.3))])
    w=[]
    for z in np.arange(-6,6.1,1.5):
        s=m.slice(z);t=1.
        for t in np.arange(1,4,.1):
            if s.offset(-t/2,J).area()<1 or len(s.offset(-t/2,J).decompose())>1 : break
        w.append(round(t,1))
    print('   thinnest at heights',w)
print('COPPER BANDS')
P2={'B1':(As,Fs),'B2':(R,A),'B_RL':JT['RL'],'B_RR':JT['RR']}
for k,(lo,hi) in P2.items():
    m=O[k];print(k,'overlap',round((m^lo).volume(),2),round((m^hi).volume(),2),'nearest',round(m.min_gap(lo,5),2),round(m.min_gap(hi,5),2))
S=pickle.load(open('set16.pkl','rb'))
cb=np.array(ld(S['chest']).bounding_box());fb=np.array(Fs.bounding_box())
# how the set's chest lies against the printed file: same x, y differs by a shift
sh=fb[[3,4,5]]-cb[[3,4,5]];print('chest shift',sh.round(3),'check overlap',round((ld(S['chest']).translate(sh)-Fs).volume(),1))
for n in('strap','armL','armR','shield'):
    q=ld(S[n]).translate(sh);b=q.bounding_box();print(n,'lowest above the seam',round(b[2],1),'overlap with band',round((q^O['B1']).volume(),1),'gap',round(q.min_gap(O['B1'],10),2),'| inside ring',round((q^O['J1']).volume(),1))
