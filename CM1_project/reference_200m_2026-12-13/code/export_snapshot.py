from pathlib import Path
import numpy as np,json,shutil,datetime
from scipy.ndimage import label
import sys
r=Path(sys.argv[1]);o=r.parent/'reference_200m_snapshot';o.mkdir(exist_ok=True)
files=sorted((r/'diagnostics').glob('*.npz'));initial=np.load(files[0]);ref=float(initial['theta_surface'][0,-1]);records=[];rain=[];cold=[];times=[];fronts=[]
for p in files:
 with np.load(p) as a:
  x=a['x'];y=a['y'];mask=a['theta_surface']<ref-1;labs,n=label(mask);counts=np.bincount(labs.ravel());counts[0]=0;main=labs==counts.argmax() if n else mask;edges=np.array([x[np.where(row)[0][-1]] if row.any() else np.nan for row in main]);front=float(np.nanmean(edges)) if np.isfinite(edges).any() else float(x[0]);region=(x>=front-50)&(x<=front);C=float(a['cpc'][:,region].mean());t=float(a['time']);rain.append(a['rain'].mean(0));cold.append(C);times.append(t);fronts.append(front);records.append({'file':p.name,'time_s':t,'front_x_km':front,'C_ms':C,'peak_Ymean_rain_mm_h':float(rain[-1].max())})
np.savez_compressed(o/'all_times_diagnostics.npz',time_s=np.array(times),x_km=x,rain_ymean_mm_h=np.array(rain),cold_pool_C_ms=np.array(cold),mean_front_x_km=np.array(fronts))
shutil.copy2(files[-1],o/'latest_full_diagnostic.npz');shutil.copy2(r/'namelist.input',o/'namelist.input')
(o/'snapshot.json').write_text(json.dumps({'snapshot_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'running_partial','latest_archived_time_s':times[-1],'target_time_s':21600,'archived_count':len(files),'records':records,'diagnostics':list(np.load(files[-1]).files),'limitations':['Not a complete 4–6 h mean.','Original intermediate NetCDF files were reduced and removed online; this snapshot is diagnostic data, not full 3D raw output.','No added random-seed pairing claim.']},indent=2))
print('EXPORTED',len(files),times[-1])
