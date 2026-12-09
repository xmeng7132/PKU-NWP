"""Reduce closed reference outputs; remove only successfully archived intermediate files."""
import sys,time,os
from pathlib import Path
import numpy as np,h5py
case=Path(sys.argv[1]);pid=int(sys.argv[2]);out=case/'diagnostics';out.mkdir(exist_ok=True)
def alive():
 try:os.kill(pid,0);return True
 except ProcessLookupError:return False
while True:
 running=alive();files=sorted(case.glob('cm1out_0*.nc'))
 ready=files[:-1] if running else files
 for f in ready:
  dst=out/(f.stem+'.npz')
  if dst.exists():continue
  with h5py.File(f,'r') as d:
   t=float(d['time'][0]);nz=d['winterp'].shape[1]
   wm=[];cm=[]
   for k in range(nz):
    wm.append(d['winterp'][0,k].mean(axis=0));cm.append((d['qc'][0,k]+d['qi'][0,k]).mean(axis=0))
   # Nominal vertical coordinate is independent of terrain (flat case).
   z=.5*(d['zf'][:-1]+d['zf'][1:]);k=int(np.argmin(abs(z-5)))
   data=dict(time=t,x=d['xh'][:],y=d['yh'][:],z=z,rain=d['prate'][0]*3600,theta_surface=d['th'][0,0],cpc=d['cpc'][0],cph=d['cph'][0],w_mean=np.array(wm),cloud_mean=np.array(cm),w_5km=d['winterp'][0,k])
   assert all(np.isfinite(v).all() for v in data.values())
  tmp=out/(f.stem+'.tmp.npz');np.savez_compressed(tmp,**data);tmp.rename(dst)
  with np.load(dst) as check:assert float(check['time'])==t
  if t<21600:f.unlink()
 if not running:break
 time.sleep(5)
assert 'Program terminated normally' in (case/'cm1.log').read_text(errors='replace')
times=sorted(float(np.load(f)['time']) for f in out.glob('*.npz'))
assert times[0]==0 and times[-1]==21600 and len(times)==37,times
