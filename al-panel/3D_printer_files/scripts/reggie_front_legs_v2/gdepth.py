import re,sys; from build import *; from ov_dens import dens; from thick import area; from matplotlib.path import Path
s=sys.argv[1]; o=make(s,s=='left'); W=o['mesh'][0][0]; lo,hi=W.min(0),W.max(0)
x=y=z=e=0.;T=0;ty='';tot={};pts=[]; vol={}
for l in open(f'sl/{s}.gcode'):
    if l.startswith(';TYPE:'): ty=l[6:].strip(); continue
    m=re.match(r'T(\d)',l)
    if m: T=int(m[1]); continue
    if l.startswith('G92'): e=0.; continue
    if not l.startswith('G1'): continue
    d=dict((k,float(v)) for k,v in re.findall(r'([XYZE])([-\d.]+)',l)); nx,ny=d.get('X',x),d.get('Y',y); z=d.get('Z',z)
    if 'E' in d:
        de=d['E']-e; e=d['E']
        if de>0 and ('X' in d or 'Y' in d):
            k='support' if 'Support' in ty else 'brim' if 'Skirt' in ty else 'leg'; vol[k,T]=vol.get((k,T),0)+de*2.405
            if T==3 and k=='leg':
                n=max(1,int(np.hypot(nx-x,ny-y)/.5)); pts+= [(x+(nx-x)*(i+.5)/n,y+(ny-y)*(i+.5)/n,z,de/n) for i in range(n)]
    x,y=nx,ny
print(s,'cm3',{f'{k[0]} T{k[1]}':round(v/1000,2) for k,v in sorted(vol.items())}, 'absolute E ok')
P=np.array(pts); X=P[:,0]-135+(lo[0]+hi[0])/2
if s=='right': X=270-(P[:,0]-135+270-(lo[0]+hi[0])/2)
Y=-(P[:,1]-135)+(lo[1]+hi[1])/2; Z=hi[2]-P[:,2]+.1
out=[]
for h in np.unique(Z.round(2)):
    q=np.abs(Z-h)<.02; a=max([np.array(p) for p in o['M'].slice(float(h)).to_polygons()],key=area)
    if area(a)<2300: continue
    pp=np.stack([X[q],Y[q]],1); d=cKDTree(dens(a,.1)).query(pp)[0]*np.where(Path(a).contains_points(pp),1,-1); side=pp[:,1]>140
    for nm,k in(('disc',side),('barrel',~side)):
        if k.sum()>5: out.append((nm,h,d[k].max(),-d[k].min()))
for nm in('disc','barrel'):
    v=np.array([r[1:] for r in out if r[0]==nm]); print(s,nm,'layers',len(v),'z %.1f to %.1f'%(v[:,0].min(),v[:,0].max()),'| metal strands reach under the old fur line by: least %.1f middle %.1f most %.1f mm'%(v[:,1].min(),np.median(v[:,1]),v[:,1].max()),'| stands out up to %.1f mm'%v[:,2].max())
    print('    layers with under 1.5 mm:',[(round(a,1),round(b,1)) for a,b,_ in v if b<1.5][:14],'count',sum(b<1.5 for a,b,_ in v))
