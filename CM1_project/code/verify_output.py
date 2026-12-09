"""Check completion, finite physical fields, geometry and paper initialization."""
import json, sys, re
from pathlib import Path
import numpy as np
from h5py import File as Dataset
case = Path(sys.argv[1])
expected_time = float(sys.argv[2])
assert 'Program terminated normally' in (case/'cm1.log').read_text(errors='replace')
files = sorted(case.glob('cm1out*.nc'))
files = [f for f in files if 'stats' not in f.name]
assert files, 'No field NetCDF output'
report = {'case': case.name, 'files': [f.name for f in files]}
with Dataset(files[-1]) as ds:
    report['shapes'] = {k:list(v.shape) for k,v in ds.items()}
    report['variables'] = list(ds)
    time = np.asarray(ds['time'][:]).reshape(-1)
    report['time_units'] = str(ds['time'].attrs.get('units', ''))
    report['final_time'] = float(time[-1])
    assert abs(time[-1]-expected_time)<0.1, report
    for name in ['th','prs','qv','uinterp','vinterp','winterp']:
        if name not in ds:
            continue
        a=np.ma.asarray(ds[name][-1])
        assert not np.ma.getmaskarray(a).any(), name+' has missing values'
        assert np.isfinite(a).all(), name+' has nonfinite values'
        report[name]={'min':float(a.min()),'max':float(a.max())}
        if name == 'prs': assert a.min()>0
        if name == 'qv': assert a.min()>-1e-8
    assert all(n in ds for n in ['th','prs','qv','winterp'])
settings = (case/'namelist.input').read_text()
def value(key):
    return float(re.search(r'(?m)^\s*'+key+r'\s*=\s*([^,]+)',settings)[1])
with Dataset(files[0]) as ds:
    nx,ny,nz = [int(value(k)) for k in ['nx','ny','nz']]
    assert ds['th'].shape[-3:] == (nz,ny,nx)
    assert abs(float(ds['xh'][-1])-(nx-0.5)*value('dx')/1000)<1e-3
    assert abs(float(ds['yh'][-1])-(ny-0.5)*value('dy')/1000)<1e-3
    if 'uinterp' in ds: report['initial_u_surface']=[float(ds['uinterp'][0,0].min()),float(ds['uinterp'][0,0].max())]
    if 'th0' in ds:
        delta=np.asarray(ds['th'][0,0])-np.asarray(ds['th0'][0,0])
        report['initial_surface_theta_perturbation']=[float(delta.min()),float(delta.max())]
        assert -8.3<delta.min()<-7.0
print(json.dumps(report,indent=2))
(case/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
