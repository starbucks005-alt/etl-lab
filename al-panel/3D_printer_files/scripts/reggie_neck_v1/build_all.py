# Builds the four neck and chest print files from the v11 front. Use: py build_all.py <v11 .3mf> <work folder>
import sys,os,subprocess,zipfile,hashlib,time
here=os.path.dirname(os.path.abspath(__file__));src=os.path.abspath(sys.argv[1]).replace('\\','/');w=os.path.abspath(sys.argv[2]);os.makedirs(os.path.join(w,'out'),exist_ok=True);os.makedirs(os.path.join(w,'send'),exist_ok=True)
rd=lambda n:open(os.path.join(here,n),encoding='utf8').read()
def wr(n,t): open(os.path.join(w,n),'w',encoding='utf8').write(t)
G1="glob.glob('/root/.claude/uploads/9e4bb2d2*/acf1427c*.3mf')[0]";G2="__import__('glob').glob('/root/.claude/uploads/9e4bb2d2*/acf1427c*.3mf')[0]"
b=rd('base3.py');assert G1 in b;wr('base3.py',b.replace(G1,repr(src)))
n=rd('neck3.py');assert G2 in n;wr('neck3.py',n.replace(G2,repr(src)))
c=rd('chest4.py');i=c.index('os.system(');wr('chest4.py',c[:i]+'\n');wr('nopocket.py',rd('nopocket.py'));wr('joined.py',rd('joined.py'))
def run(*a):
    r=subprocess.run([sys.executable,*a],cwd=w,capture_output=True,text=True);print(r.stdout[-300:])
    if r.returncode: print(r.stderr[-1500:]);sys.exit('STOPPED: '+a[0]+' did not finish, nothing was copied')
t=time.time();run('neck3.py');run('chest4.py')
N='2_Reggie_neck_piece_v1.3mf';run('nopocket.py','out/'+N,'send/'+N);run('nopocket.py','out/3a.3mf','send/3_Reggie_chest_v12.3mf')
one='1_START_FIRST_Reggie_neck_test_and_servo_plates_v1.3mf';os.replace(os.path.join(w,'out',one),os.path.join(w,'send',one))
for f in sorted(os.listdir(os.path.join(w,'send'))): print(f,hashlib.sha256(zipfile.ZipFile(os.path.join(w,'send',f)).read('3D/3dmodel.model')).hexdigest()[:16])
print('seconds',round(time.time()-t))
