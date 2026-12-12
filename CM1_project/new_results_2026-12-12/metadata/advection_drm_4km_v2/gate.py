from pathlib import Path
import json,subprocess,os
import numpy as np,h5py
r=Path(__file__).resolve().parent;cases=json.loads((r/'cases.json').read_text());report=[];good=[]
ref=r.parent/'dissipation_drm_4km_v2/smoke_4km_even6_b0_tke/cm1out_000001.nc'
with h5py.File(ref) as a:
 assert not np.array_equal(a['th'][0,0,:15,:20],a['th'][0,0,15:30,:20])
 for c in cases:
  d=r/('smoke_'+c['name']);entry={**c,'passed':False}
  try:
   assert (d/'verification.json').exists(),'short test did not pass'
   with h5py.File(d/'cm1out_000001.nc') as b:
    for key in ['th','prs','qv','uinterp','vinterp','winterp']:np.testing.assert_array_equal(a[key][0],b[key][0])
    if c['closure']!='tke':assert all(k in b for k in ['re_t11','re_t22','re_t33','re_t12','re_t13','re_t23'])
   entry['passed']=True;good.append(c['index'])
  except Exception as e:entry['reason']=str(e)
  report.append(entry)
(r/'short_test_report.json').write_text(json.dumps(report,indent=2))
assert len(good)==12,'Some tests failed; inspect report before formal submission'
env={k:v for k,v in os.environ.items() if not k.startswith(('SLURM_','SBATCH_'))}
job=subprocess.check_output(['sbatch','--parsable','--chdir='+str(r),'--array=0-11%4','run.slurm','formal'],text=True,env=env).strip();(r/'formal_submission.json').write_text(json.dumps({'job_id':job,'submitted_cases':good,'short_test_pass_count':12,'initial_fields_identical_to_EVEN6_suite':True},indent=2));print('FORMAL',job,'CASES',len(good),flush=True)
