from pathlib import Path
import json,pickle,re,shutil,hashlib
import numpy as np,h5py
from scipy.ndimage import label
r=Path(__file__).resolve().parent;o=r/'analysis_export';o.mkdir(exist_ok=True)
for x in ['data','metadata','cases/paper','cases/sensitivity']:(o/x).mkdir(parents=True,exist_ok=True)
xi=np.arange(-150.,51.)
def edges(delta,x):
 labels,n=label(delta < -1)
 if not n:return np.full(delta.shape[0],np.nan)
 count=np.bincount(labels.ravel());count[0]=0;mask=labels==count.argmax()
 return np.array([x[np.where(v)[0][-1]] if v.any() else np.nan for v in mask])
with (r/'paper_figures_completed/reduced_connected.pkl').open('rb') as f:D,_=pickle.load(f)
def reduce_case(d):
 fs=sorted(d.glob('cm1out_0*.nc'))
 with h5py.File(fs[0]) as f:ref=float(f['th'][0,0,0,-1])
 a={'t':[],'C':[],'rain':[],'wmean':[],'cloud':[],'spec':[]}
 for file in fs:
  with h5py.File(file) as f:
   t=float(f['time'][0]);x=f['xh'][:];y=f['yh'][:];z=.5*(f['zf'][:-1]+f['zf'][1:]);edge=edges(f['th'][0,0]-ref,x);front=np.nanmean(edge);rain=f['prate'][0]*3600;reg=(x>=front-50)&(x<=front)
   a['t'].append(t/3600);a['C'].append(float(f['cpc'][0][:,reg].mean()))
   if t>=14400:
    a['rain'].append(np.interp(xi,x-front,rain.mean(0)))
    w=f['winterp'][0];q=f['qc'][0]+f['qi'][0]
    a['wmean'].append(np.array([np.interp(xi,x-front,v) for v in w.mean(1)]));a['cloud'].append(np.array([np.interp(xi,x-front,v) for v in q.mean(1)]))
    v=w[np.argmin(abs(z-5))][:,reg];v=v-v.mean(0,keepdims=True);ps=float(y[1]-y[0])/len(y)*abs(np.fft.rfft(v,axis=0))**2;ps[1:-1]*=2;a['spec'].append(ps.mean(1))
   if t==14400:a['plane4h']=(x-front,y,f['winterp'][0,np.argmin(abs(z-5))])
   if t==21600:a['last']=(x-front,y,z,rain,f['winterp'][0].mean(1),(f['qc'][0]+f['qi'][0]).mean(1),edge-front)
 for k,source in [('P','rain'),('W','wmean'),('Q','cloud'),('S','spec')]:a[k]=np.mean(a[source],0)
 a['freq']=np.fft.rfftfreq(len(y),float(y[1]-y[0]));a['z']=z
 return a
for d in sorted((r/'sensitivity').glob('[12]km_y240_*')):
 assert (d/'verification.json').exists(),d
 D[d.name]=reduce_case(d);print('Reduced sensitivity',d.name,flush=True)
rows=[]
for name,a in sorted(D.items()):
 is_sens='_y240_' in name;d=(r/'sensitivity'/name) if is_sens else r/name
 fs=sorted(d.glob('cm1out_0*.nc'))
 with h5py.File(fs[0]) as f:
  ref=float(f['th'][0,0,0,-1]);env_z=.5*(f['zf'][:-1]+f['zf'][1:]);env_th=f['th'][0,:,0,-1];env_u=f['uinterp'][0,:,0,-1] if 'uinterp' in f else np.interp(env_z,[0,2.5,25],[-10,0,0])
 with h5py.File(fs[24]) as f:
  ex=edges(f['th'][0,0]-ref,f['xh'][:]);edge4=ex-np.nanmean(ex)
 last=a['last'];plane=a['plane4h']
 data={'xrel_km':xi,'time_h':np.array(a['t']),'cold_pool_C_ms':np.array(a['C']),'rain_mean_mm_h':a['P'],'rain_profiles_mm_h':np.array(a['rain']),'mean_w_ms':a['W'],'mean_cloud_kg_kg':a['Q'],'z_km':a['z'],'spectrum_mean':a['S'],'frequency_per_km':a['freq'],'spectrum_profiles':np.array(a['spec']),'w_profiles':np.array(a['wmean']),'cloud_profiles':np.array(a['cloud']),'xrel_6h_km':last[0],'y_km':last[1],'rain_6h_mm_h':last[3],'w_ymean_6h_ms':last[4],'cloud_ymean_6h_kg_kg':last[5],'edge_6h_km':last[6],'xrel_4h_km':plane[0],'w5km_4h_ms':plane[2],'edge_4h_km':edge4,'environment_z_km':env_z,'environment_theta_K':env_th,'environment_u_ms':env_u}
 if name.startswith('4km_even6'):
  with h5py.File(fs[-1]) as f:data['w5km_6h_ms']=f['winterp'][0,np.argmin(abs(env_z-5))]
 assert all(np.isfinite(v).all() for k,v in data.items() if not k.startswith('edge_')),name
 np.savez_compressed(o/'data'/(name+'.npz'),**data)
 config=(d/'namelist.input').read_text()
 def val(key):return float(re.search(r'(?m)^\s*'+key+r'\s*=\s*([^,]+)',config)[1])
 mask=np.array(a['t'])>=4
 j=int(a['P'].argmax())
 rec={'case':name,'category':'sensitivity' if is_sens else 'paper','dx_m':val('dx'),'nx':int(val('nx')),'ny':int(val('ny')),'nz':int(val('nz')),'Lx_km':val('nx')*val('dx')/1000,'Ly_km':val('ny')*val('dy')/1000,'peak_rain_mm_h':float(a['P'][j]),'peak_x_km':float(xi[j]),'steady_mean_C_ms':float(np.mean(np.array(a['C'])[mask])),'final_C_ms':float(a['C'][-1]),'steady_max_ymean_w_ms':float(a['W'].max()),'normal_termination':'Program terminated normally' in (d/'cm1.log').read_text(errors='replace'),'verified':True,'n_history_files':len(fs),'remote_raw_path':str(d),'namelist_sha256':hashlib.sha256(config.encode()).hexdigest(),'seed':'fixed deterministic seed, paired within resolution' if is_sens else 'author truly random seed'}
 rows.append(rec)
 dest=o/'cases'/('sensitivity' if is_sens else 'paper')/name;dest.mkdir(exist_ok=True)
 for filename in ['namelist.input','LANDUSE.TBL','cm1.log','verification.json','verification.log']:
  if (d/filename).exists():shutil.copyfile(d/filename,dest/filename)
 print('Exported',name,flush=True)
(o/'metadata/case_summary.json').write_text(json.dumps(rows,indent=2)+'\n')
(o/'metadata/raw_data_locations.json').write_text(json.dumps({v['case']:v['remote_raw_path'] for v in rows},indent=2)+'\n')
(o/'metadata/data_schema.json').write_text(json.dumps({'array_format':'NumPy NPZ, allow_pickle=False','front':'largest 4-connected component with surface theta anomaly < -1 K; reference from initial far-right surface column; mean right edge across y used to align x','averaging':'Y mean then 13 equally weighted times at 4-6 h inclusive, 600-s cadence. x interpolation to -150..50 km at 1-km spacing (does not add resolution).','C':'CM1 cpc output averaged over all y and 50 km behind the mean front','PSD':'Y one-sided PSD of w at level nearest 5 km; remove Y mean; average columns 0-50 km behind front and 4-6 h. Exact Bryan (2005) implementation not established.','edge_NaN':'If a row does not intersect the main connected cold pool, its edge is NaN and excluded from front mean.','environment_u_note':'If uinterp was not saved, analytic initial -10 to 0 m/s shear profile reconstructed on z grid.'},indent=2)+'\n')
for file in ['provenance.json','additional_cases.json','SOURCE.sha256','environment.sh','run_1km.slurm','run_4km.slurm','run_additional.slurm','run_200m.slurm','reduce_200m.py']:
 if (r/file).exists():shutil.copy(r/file,o/'metadata'/file)
for file in ['design.json','jobs.json','paired_initialization_verified.json','seeded_executable.sha256','init3d_seeded.F','build_seeded.slurm','run_sensitivity.slurm','smoke_sensitivity.slurm','check_pairs.slurm','verify_pairs.py']:
 if (r/'sensitivity'/file).exists():shutil.copy(r/'sensitivity'/file,o/'metadata'/('sensitivity_'+file))
print('DONE',len(rows),flush=True)
