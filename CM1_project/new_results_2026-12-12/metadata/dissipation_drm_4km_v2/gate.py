from pathlib import Path
import json,subprocess
import numpy as np,h5py
r=Path(__file__).resolve().parent;cases=json.loads((r/'cases.json').read_text());report=[];good=[]
ref=r/'smoke_4km_even6_b0_tke/cm1out_000001.nc'
with h5py.File(ref) as a:
 n=15;assert not np.array_equal(a['th'][0,0,:n,:20],a['th'][0,0,n:2*n,:20])
 for c in cases:
  d=r/('smoke_'+c['name']);entry={**c,'passed':False}
  try:
   assert (d/'verification.json').exists(),'short test did not pass'
   with h5py.File(d/'cm1out_000001.nc') as b:
    for key in ['th','prs','qv','uinterp','vinterp','winterp']:
     np.testing.assert_array_equal(a[key][0],b[key][0])
    if c['closure']!='tke':assert all(k in b for k in ['re_t11','re_t22','re_t33','re_t12','re_t13','re_t23'])
   entry['passed']=True;good.append(c['index'])
  except Exception as e:entry['reason']=str(e)
  report.append(entry)
for name in ['4km_even6_b0_tke','4km_even6_b004_drm4']:
 assert (r/('alt_'+name)/'verification.json').exists(),'alternate decomposition short test failed'
 with h5py.File(r/('alt_'+name)/'cm1out_000001.nc') as a,h5py.File(r/('smoke_'+name)/'cm1out_000001.nc') as b:
  for key in ['th','prs','qv','uinterp','vinterp','winterp']:
   np.testing.assert_array_equal(a[key][0],b[key][0])
(r/'short_test_report.json').write_text(json.dumps(report,indent=2))
if not good:raise RuntimeError('No eligible cases')
array=','.join(map(str,good))+'%4';result=subprocess.check_output(['sbatch','--parsable','--array='+array,'run.slurm','formal'],text=True).strip();(r/'formal_submission.json').write_text(json.dumps({'job_id':result,'submitted_cases':good,'short_test_pass_count':len(good),'total_planned':30},indent=2));print('FORMAL',result,'CASES',len(good))
