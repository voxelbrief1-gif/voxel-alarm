# Sends up/kit.tar as a private Kaggle dataset, runs $S from it in a private GPU kernel, waits, brings /kaggle/working back to res/.
import os,json,subprocess,time
U=os.environ['KAGGLE_USERNAME'].strip().lower(); G=os.environ['G']; DS=U+'/'+G+'-input'; KN=U+'/'+G+'-run'
def k(*a):
    r=subprocess.run(['kaggle',*a],capture_output=True,text=True); o=(r.stdout+r.stderr).replace(U,'***'); print(a[0],a[1],'->',o.strip().splitlines()[-1][:160] if o.strip() else r.returncode,flush=True); return o
if os.environ['S']=='peek':
    for g in ('vb-human','vb-motion'): print(g,k('kernels','status',U+'/'+g+'-run')[-400:]); print(k('kernels','logs',U+'/'+g+'-run')[-2500:])
    raise SystemExit
json.dump({'title':G+'-input','id':DS,'licenses':[{'name':'other'}]},open('up/dataset-metadata.json','w'))
s=k('datasets','status',DS)
if 'ready' in s.lower(): k('datasets','version','-p','up','-m',time.strftime('%d %H:%M'),'-q')
else: k('datasets','create','-p','up','-q')
time.sleep(25)
for i in range(40):
    if 'ready' in k('datasets','status',DS).lower(): break
    time.sleep(15)
open('kk/run.py','w').write('''import glob,os,subprocess,sys
os.makedirs('/kaggle/tmp/k',exist_ok=True); os.makedirs('/kaggle/working/out',exist_ok=True)
t=glob.glob('/kaggle/input/**/kit.tar',recursive=True)
if t: subprocess.run(['tar','xf',t[0],'-C','/kaggle/tmp/k'],check=True)
else:
    m=glob.glob('/kaggle/input/**/%s',recursive=True)[0]; subprocess.run(['cp','-r',os.path.dirname(m)+'/.','/kaggle/tmp/k'],check=True)
r=subprocess.run([sys.executable,'-u',%r],cwd='/kaggle/tmp/k',env=dict(os.environ,OUT='/kaggle/working/out'))
print('exit',r.returncode)
'''%(os.environ['S'],os.environ['S']))
json.dump({'id':KN,'title':G+'-run','code_file':'run.py','language':'python','kernel_type':'script','is_private':True,'enable_gpu':True,'enable_internet':True,'dataset_sources':[DS],'competition_sources':[],'kernel_sources':[],'model_sources':[]},open('kk/kernel-metadata.json','w'))
o=k('kernels','push','-p','kk','--accelerator',os.environ['ACC'])
if 'error' in o.lower() or 'quota' in o.lower(): print(o[-500:]); raise SystemExit(1)
t0=time.time(); time.sleep(20)
while time.time()-t0<5.4*3600:
    s=k('kernels','status',KN).upper()
    if any(x in s for x in ('COMPLETE','ERROR','CANCEL')): break
    time.sleep(45)
k('kernels','output',KN,'-p','res')
