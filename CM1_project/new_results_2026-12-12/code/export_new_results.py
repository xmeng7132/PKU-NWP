from pathlib import Path
import json,re,shutil,hashlib,datetime
import numpy as np,h5py
from scipy.ndimage import label
r=Path(__file__).resolve().parent;out=r/'new_results_20261212';out.mkdir(exist_ok=True);groups=['resolution_sweep_v2','dissipation_drm_4km_v2','advection_drm_4km_v2'];xi=np.arange(-150.,51.);rows=[]
cache={(x['group'],x['case']):x for x in json.loads((out/'summary.json').read_text())} if (out/'summary.json').exists() else {}
def public(s):return re.sub(r'/work/home/[^/\s]+', '${SERVER_HOME}', s.replace(str(r),'${PROJECT_ROOT}'))
def cp(src,dst):
 if src.exists():dst.parent.mkdir(parents=True,exist_ok=True);dst.write_text(public(src.read_text(errors='replace')))
def edge(delta,x):
 labs,n=label(delta < -1)
 if not n:raise ValueError('No connected cold pool')
 count=np.bincount(labs.ravel());count[0]=0;mask=labs==count.argmax();a=np.array([x[np.where(v)[0][-1]] if v.any() else np.nan for v in mask]);return a,float(np.nanmean(a))
for group in groups:
 root=r/group
 for meta in json.loads((root/'cases.json').read_text()):
  d=root/meta['name'];dest=out/'cases'/group/d.name;v=d/'verification.json';log=(d/'cm1.log').read_text(errors='replace') if (d/'cm1.log').exists() else '';tail=log[-20000:];mm=re.findall(r'([0-9]+\.[0-9]+)\s+min',tail)
  row={**meta,'group':group,'case':d.name,'last_model_min':float(mm[-1]) if mm else None,'status':'running' if log else 'not_started'}
  if 'Courant number has exceeded' in tail:row['status']='CFL_stopped'
  elif 'Program terminated normally' in tail:row['status']='ended_unverified'
  if v.exists() and json.loads(v.read_text()).get('final_time')==21600:row['status']='verified_complete'
  for name in ['namelist.input','verification.json','verification.log']:cp(d/name,dest/name)
  (dest/'log_tail.txt').write_text(public(tail))
  config=(d/'namelist.input').read_text();val=lambda k:float(re.search(r'(?m)^\s*'+k+r'\s*=\s*([^,]+)',config)[1]);row.update({'dx_m':val('dx'),'Lx_km':val('nx')*val('dx')/1000,'Ly_km':val('ny')*val('dy')/1000})
  cached=cache.get((group,d.name))
  if row['status']=='verified_complete' and cached and cached['status']=='verified_complete' and (out/'data'/group/(d.name+'.npz')).exists():
   for key in ['peak_rain_mm_h','peak_x_km','mean_C_ms','max_mean_w_ms','n_mean_times']:row[key]=cached[key]
   rows.append(row);print(group,d.name,'cached_complete',flush=True);continue
  if row['status']=='verified_complete':
   fs=sorted(d.glob('cm1out_0*.nc'));assert len(fs)==37
   with h5py.File(fs[0]) as f:ref=float(f['th'][0,0,0,-1])
   times=[];Cs=[];rainp=[];wm=[];qm=[];spectra=[]
   for file in fs:
    with h5py.File(file) as f:
     time=float(f['time'][0]);x=f['xh'][:];y=f['yh'][:];z=.5*(f['zf'][:-1]+f['zf'][1:]);edges,front=edge(f['th'][0,0]-ref,x);reg=(x>=front-50)&(x<=front);assert reg.any();times.append(time/3600);Cs.append(float(f['cpc'][0][:,reg].mean()))
     if 14400<=time<=21600:
      rain=f['prate'][0]*3600;w=f['winterp'][0];cloud=f['qc'][0]+f['qi'][0];rainp.append(np.interp(xi,x-front,rain.mean(0)));wm.append(np.array([np.interp(xi,x-front,v) for v in w.mean(1)]));qm.append(np.array([np.interp(xi,x-front,v) for v in cloud.mean(1)]));vel=w[np.argmin(abs(z-5))][:,reg];vel=vel-vel.mean(0,keepdims=True);ps=(float(y[1]-y[0])/len(y))*abs(np.fft.rfft(vel,axis=0))**2;ps[1:-(1 if len(y)%2==0 else 0) or None]*=2;spectra.append(ps.mean(1))
     if time==21600:last={'xrel_6h_km':x-front,'y_km':y,'rain_6h_mm_h':rain,'w_ymean_6h_ms':w.mean(1),'cloud_ymean_6h_kg_kg':cloud.mean(1),'edge_6h_km':edges-front}
   assert len(rainp)==13 and np.allclose(times,np.arange(37)/6)
   data={'xrel_km':xi,'time_h':np.array(times),'cold_pool_C_ms':np.array(Cs),'rain_mean_mm_h':np.mean(rainp,0),'rain_profiles_mm_h':np.array(rainp),'mean_w_ms':np.mean(wm,0),'mean_cloud_kg_kg':np.mean(qm,0),'z_km':z,'frequency_per_km':np.fft.rfftfreq(len(y),float(y[1]-y[0])),'spectrum_mean':np.mean(spectra,0),**last}
   for k,a in data.items():
    if k!='edge_6h_km':assert np.isfinite(a).all(),(group,d.name,k)
   destdata=out/'data'/group;destdata.mkdir(parents=True,exist_ok=True);np.savez_compressed(destdata/(d.name+'.npz'),**data);p=data['rain_mean_mm_h'];j=p.argmax();row.update({'peak_rain_mm_h':float(p[j]),'peak_x_km':float(xi[j]),'mean_C_ms':float(np.mean(np.array(Cs)[np.array(times)>=4])),'max_mean_w_ms':float(data['mean_w_ms'].max()),'n_mean_times':13})
  rows.append(row);print(group,d.name,row['status'],flush=True)
 for name in ['README.md','cases.json','initialization_verified.json','short_test_report.json','formal_submission.json','submissions.txt','retry_remaining.txt','run.slurm','run_retry.slurm','prepare.py','gate.py','verify_initial.py','init3d_global.F']:
  cp(root/name,out/'metadata'/group/name)
cp(r/'resolution_sweep_v2/init3d_global.F',out/'source/init3d_global.F')
(out/'summary.json').write_text(json.dumps(rows,indent=2));(out/'snapshot.json').write_text(json.dumps({'UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),'method':'4-connected largest surface theta deficit<-1K component; mean per-Y rightmost edge; Y mean then shift/interpolate X to 1km common coordinates then equal mean of 13 times 4-6h; cold pool C within 50km behind mean front; rain prate*3600. PSD: one-sided Y FFT near5km, remove Y mean, 50km behind front; qualitative only.','partial_outputs_excluded':True},indent=2));print('DONE',len(rows),flush=True)
