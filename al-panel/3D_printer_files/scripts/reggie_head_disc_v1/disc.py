# Reggie head disc, four swing-out clamps and the servo link. z = 0 is the top of the printed neck piece.
import numpy as np,manifold3d as mf,pickle,zipfile
MA=mf.Manifold;CS=mf.CrossSection;J=mf.JoinType.Round
def cyl(r,a,b,r2=None,n=128): return MA.cylinder(b-a,r,r if r2 is None else r2,n).translate((0,0,a))
def box(x0,x1,y0,y1,z0,z1): return MA.cube((x1-x0,y1-y0,z1-z0)).translate((x0,y0,z0))
def hull2d(p,r,n=48): return CS.batch_hull([CS.circle(r,n).translate(tuple(q)) for q in p])
Z0,Z1=3.,9.8            # disc underside (on the lazy Susan) and top (against the head's step)
RP,RB=39.,5.4           # clamp pivot radius, clamp body radius
def key(c=0):           # square post, corners rounded, one corner cut so it goes in one way
    s=CS.square((11+2*c,11+2*c),True)^CS.circle(7.3+c,96)
    return s-CS.square((20,20)).translate((6.0+c,-10)).rotate(45)
# ---- disc
disc=cyl(50.2,Z0+.6,Z1-.6,n=240)+cyl(49.6,Z0,Z0+.6,50.2,240)+cyl(50.2,Z1-.6,Z1,49.6,240)+cyl(12.5,Z0,17)
blk=box(-14,-4.4,-13.2,-4.25,Z1-1,27)
blk+=MA.batch_hull([box(-16,-4.4,-15.2,-4.25,Z1-.2,Z1),box(-14,-4.4,-13.2,-4.25,Z1+2,Z1+2.1)])
ANG=(0,90,180,270)
place=lambda m,a:m.translate((RP,0,0)).rotate((0,0,a))
for a in ANG: disc+=place(blk,a)
cut=[MA.extrude(key(.2),40).translate((0,0,-5))]+[place(cyl(1.75,-5,40,n=48),a) for a in ANG]
D=29.5*2**.5
for a in(45,135,225,315):
    cut.append(MA.extrude(hull2d([(D-1.2,0),(D+1.0,0)],2.0),40).translate((0,0,-5)).rotate((0,0,a)))
    h=CS.circle(8.15/3**.5,6).rotate(30)       # flats face in and out
    cut.append(MA.extrude(CS.batch_hull([h.translate((D-1.2,0)),h.translate((D+1.0,0))]),10).translate((0,0,5.4)).rotate((0,0,a)))
cut.append(MA.extrude(hull2d([(16,-2.0),(16,2.0)],2.2),30).translate((0,0,0)).rotate((0,0,180)))   # wire way, inside the lazy Susan's middle hole
disc-=MA.batch_boolean(cut,mf.OpType.Add)
# ---- clamp: drawn swung out, bottom at 0
TB=9.
s=CS.circle(RB,96)+CS.square((15.5,4.)).translate((-7.,-2.)).offset(2.0,J)
s=s.rotate(-90)^CS.circle(44.2,240).translate((-RP,0));s=s.rotate(90)     # parked shape stays inside a 88.4 mm circle
tab=MA.extrude(s,TB)-cyl(1.7,-1,20,n=48)-MA.cylinder(20,5.7/3**.5,5.7/3**.5,6).translate((0,0,4))
# ---- link: servo horn to disc
H0,H1=-21.9,-14.4
link=cyl(21,H0,H1)+MA.extrude(key(),16-H1+1).translate((0,0,H1-1))
link-=cyl(3.1,H0-1,30,n=64)+cyl(4,H0-1,H0+2.5,n=64)+cyl(4,H0+2.499,H0+3.4,3.1,64)
for a in ANG:
    link-=MA.extrude(hull2d([(7.2,0),(16.8,0)],1.7),20).translate((0,0,H0-1)).rotate((0,0,a))^cyl(30,H0-1,H1)
    link-=MA.extrude(hull2d([(7.2,0),(25,0)],3.2),4).translate((0,0,H0+3.5)).rotate((0,0,a))
P=dict(disc=disc,clamp=tab,link=link)
def show(n,m): print(n,m.status(),'bodies',len(m.decompose()),'cm3 %.1f'%(m.volume()/1000),'size',np.ptp(np.array(m.bounding_box()).reshape(2,3),axis=0).round(1))
if __name__=='__main__':
    for k,m in P.items(): show(k,m)
    # thin walls: opening test, slice by slice. w = wall thickness looked for
    for k,m in P.items():
        b=m.bounding_box()
        for w in(1.2,1.8,2.35):
            r=[]
            for z in np.arange(b[2]+.3,b[5]-.05,.4):
                q=m.slice(float(z));t=q-q.offset(-w/2,J).offset(w/2+.03,J)
                for c in t.decompose():
                    if c.area()>1.0: B=c.bounds();r.append((round(float(z),1),round(c.area(),1),[round(v,1) for v in B]))
            print('  ',k,'thinner than',w,':',len(r),'spots',sorted(r,key=lambda q:-q[1])[:3])
    pickle.dump({k:(np.asarray(m.to_mesh().vert_properties)[:,:3],np.asarray(m.to_mesh().tri_verts)) for k,m in P.items()},open('parts.pkl','wb'))
