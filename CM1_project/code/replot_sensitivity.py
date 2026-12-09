from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
r=Path(__file__).resolve().parents[1];o=r/'figures/sensitivity';o.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.size':10,'figure.dpi':140})
D={}
for p in (r/'data').glob('*.npz'):
 with np.load(p,allow_pickle=False) as f:D[p.stem]={k:f[k].copy() for k in f.files}
def save(f,n,title,foot):
 f.suptitle(n+' | '+title);f.text(.5,.005,foot,ha='center',fontsize=8);f.tight_layout(rect=(0,.04,1,.95))
 for ext in ['png','pdf']:f.savefig(o/(n+'.'+ext),bbox_inches='tight')
 plt.close(f)
colors={'tke':'tab:blue','drm2':'tab:orange'}
f,aa=plt.subplots(1,3,figsize=(14,4))
for a,res in zip(aa,['1km','2km','4km']):
 for cl in ['tke','drm2']:
  name=(res+'_y240_weno5_'+cl) if res!='4km' else '4km_weno5_'+cl;d=D[name]
  a.plot(d['xrel_km'],d['rain_mean_mm_h'],label=cl.upper(),color=colors[cl]);a.set(xlim=(-100,20),xlabel='X relative to front (km)',ylabel='Rain (mm/h)',title=res+(' (reference)' if res=='4km' else ' (paired)'))
 a.legend();a.grid(alpha=.2)
save(f,'S1','Matched 640 x 240 km domains: rain profiles','4-6 h mean; 1/2 km paired initialization; 4 km reference has a different random initialization.')
f,aa=plt.subplots(1,2,figsize=(11,4))
for a,cl in zip(aa,['tke','drm2']):
 for name,label,style in [('1km_weno5_'+cl,'Y=96 km; author random seed','--'),('1km_y240_weno5_'+cl,'Y=240 km; fixed seed','-')]:
  d=D[name];a.plot(d['xrel_km'],d['rain_mean_mm_h'],style,label=label)
 a.set(xlim=(-100,20),xlabel='X relative to front (km)',ylabel='Rain (mm/h)',title=cl.upper());a.legend(fontsize=8);a.grid(alpha=.2)
save(f,'S2','1-km domain-width comparison','Width AND random initialization differ: this comparison does not isolate a pure domain-width effect.')
f,aa=plt.subplots(2,2,figsize=(12,8))
for row,res in enumerate(['1km','2km']):
 for col,cl in enumerate(['tke','drm2']):
  a=aa[row,col];d=D[res+'_y240_weno5_'+cl];im=a.contourf(d['xrel_km'],d['z_km'],d['mean_w_ms'],np.linspace(-5,5,21),cmap='RdBu_r',extend='both');a.contour(d['xrel_km'],d['z_km'],d['mean_cloud_kg_kg'],[1e-4],colors='k',linestyles='dotted');a.set(xlim=(-100,20),ylim=(0,16),xlabel='X relative to front (km)',ylabel='Z (km)',title=res+' '+cl.upper());f.colorbar(im,ax=a,label='Y/time-mean w (m/s)')
save(f,'S3','Steady-state vertical structure','Y and 4-6 h mean; dotted cloud boundary qc+qi=1e-4 kg/kg; identical domains.')
f,a=plt.subplots(figsize=(9,5))
for res,style in [('1km','-'),('2km','--')]:
 for cl in ['tke','drm2']:
  d=D[res+'_y240_weno5_'+cl];a.plot(d['time_h'],d['cold_pool_C_ms'],style,color=colors[cl],label=res+' '+cl.upper())
a.set(xlabel='Time (h)',ylabel='C (m/s)');a.legend();a.grid(alpha=.2)
save(f,'S4','Cold-pool strength in the four sensitivity cases','C averaged across Y and within 50 km behind the mean main-cold-pool front.')
comparisons=[]
for res in ['1km','2km','4km']:
 names=[res+'_y240_weno5_'+cl if res!='4km' else res+'_weno5_'+cl for cl in ['tke','drm2']]
 values=[float(D[n]['rain_mean_mm_h'].max()) for n in names]
 comparisons.append({'resolution':res,'TKE_peak_mm_h':values[0],'DRM2_peak_mm_h':values[1],'DRM2_minus_TKE_percent':100*(values[1]/values[0]-1),'paired_initialization':res!='4km'})
(o/'comparisons.json').write_text(json.dumps(comparisons,indent=2)+'\n')
f,a=plt.subplots(figsize=(7,4));v=[x['DRM2_minus_TKE_percent'] for x in comparisons];a.bar(['1 km (paired)','2 km (paired)','4 km (reference)'],v,color=['tab:blue','tab:blue','gray']);a.axhline(0,color='k',lw=.8);a.set(ylabel='Change in rain-profile peak (%)')
for i,y in enumerate(v):a.text(i,y,f'{y:+.1f}%',ha='center',va='bottom' if y>=0 else 'top')
save(f,'S5','DRM2 effect relative to TKE','Single realization; 4 km uses different random seeds; no significance or transition threshold is established.')
print(json.dumps(comparisons,indent=2))
