import pickle,subprocess,re,sys,os; from orient import *; from concurrent.futures import ThreadPoolExecutor
P=pickle.load(open('pieces.pkl','rb')); K=[k for k in P if not k.startswith('_') and k!='name tag']
def go(k):
    W,_=place(k,P[k][0]); F=P[k][1]; t=k.replace(' ','_'); a=np.zeros(len(F),np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')])); a['v']=W[F]; open(f'sl/{t}.stl','wb').write(b'\0'*80+np.uint32(len(F)).tobytes()+a.tobytes())
    g=f'sl/{t}.gcode'; 
    if os.path.exists(g): os.remove(g)
    leg='leg' in k or 'foot' in k
    r=subprocess.run(['timeout','560','prusa-slicer','--export-gcode','--nozzle-diameter','0.4','--bed-shape','0x0,270x0,270x270,0x270','--max-print-height','270','--layer-height','0.2','--perimeters','4','--fill-density','25%' if leg else '15%','--fill-pattern','gyroid','--support-material','--support-material-auto','--support-material-buildplate-only','--support-material-threshold','40','--support-material-style','organic','--brim-width','5','--center','135,135','--filament-density','1.24','--gcode-comments','-o',g,f'sl/{t}.stl'],capture_output=True,text=True)
    s=open(g).read()[-40000:] if os.path.exists(g) else ''; w=re.search(r'filament used \[g\] = ([\d.]+)',s); h=re.search(r'printing time \(normal mode\) = (.*)',s)
    print(k,'|',w and w.group(1),'g |',h and h.group(1),'|','' if s else (r.stdout+r.stderr)[-200:],flush=True)
if __name__=='__main__':
    with ThreadPoolExecutor(4) as e: list(e.map(go,sys.argv[1:] or K))
