from pathlib import Path
import json,h5py,numpy as np
r=Path(__file__).resolve().parent;report=[]
for c in json.loads((r/'cases.json').read_text())[::2]:
 dx=c['dx_m'];pa=r/f'smoke_{dx}m_weno5_tke';pb=r/f'smoke_{dx}m_weno5_drm2'
 with h5py.File(pa/'cm1out_000001.nc') as a,h5py.File(pb/'cm1out_000001.nc') as b:
  for key in ['th','prs','qv','uinterp','vinterp','winterp']:
   for k in range(a[key].shape[1]):np.testing.assert_array_equal(a[key][0,k],b[key][0,k],err_msg=f'{dx} {key}')
  # A cold-pool row in neighboring MPI Y blocks must NOT repeat.
  n=c['ny']//c['nodey'];u=a['th'][0,0,:n,:max(2,80000//dx)];v=a['th'][0,0,n:2*n,:max(2,80000//dx)]
  assert not np.array_equal(u,v),f'{dx}: repeated MPI blocks'
  delta=float(np.max(np.abs(u-v)));report.append({'dx_m':dx,'pair_equal':True,'block_max_difference_K':delta})
for dx in [1000,4000]:
 with h5py.File(r/f'smoke_{dx}m_weno5_tke/cm1out_000001.nc') as a,h5py.File(r/f'smoke_alt_{dx}m/cm1out_000001.nc') as b:
  for key in ['th','prs','qv','uinterp','vinterp','winterp']:
   for k in range(a[key].shape[1]):np.testing.assert_array_equal(a[key][0,k],b[key][0,k],err_msg=f'decomposition {dx} {key}')
(r/'initialization_verified.json').write_text(json.dumps({'pairs':report,'alternate_decomposition_identical':[1000,4000]},indent=2));print('ALL INITIALIZATION CHECKS PASSED')
