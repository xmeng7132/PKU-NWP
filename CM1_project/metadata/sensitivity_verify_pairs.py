from pathlib import Path
import json
import h5py,numpy as np
root=Path(__file__).resolve().parent
for res in ['1km','2km']:
 paths=[root/('smoke_'+res+'_y240_weno5_'+s)/'cm1out_000001.nc' for s in ['tke','drm2']]
 with h5py.File(paths[0]) as a,h5py.File(paths[1]) as b:
  for key in ['th','prs','qv','uinterp','vinterp','winterp']:
   for k in range(a[key].shape[1]):
    np.testing.assert_array_equal(a[key][0,k],b[key][0,k],err_msg=res+' '+key)
(root/'paired_initialization_verified.json').write_text(json.dumps({'initial_fields_identical_within_each_resolution':True},indent=2)+'\n')
