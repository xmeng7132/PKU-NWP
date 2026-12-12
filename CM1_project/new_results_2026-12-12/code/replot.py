from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[1];O=R/'figures';O.mkdir(exist_ok=True);rows=json.loads((R/'summary.json').read_text());C=['#2764A5','#8D6DB0','#00A0A0','#D07020','#B34583','#76543B'];cls=['tke','drm0','drm1','drm2','drm3','drm4'];plt.rcParams.update({'font.size':11,'figure.dpi':150})
def save(f,name,foot):
 f.text(.5,.01,foot,ha='center',fontsize=9);f.tight_layout(rect=(0,.065,1,.94))
 for ext in ['png','pdf']:f.savefig(O/(name+'.'+ext),bbox_inches='tight')
 plt.close(f)
def plot(ax,rr,title):
 for i,c in enumerate(cls):
  item=next((x for x in rr if x.get('closure')==c and x['status']=='verified_complete'),None)
  if not item:continue
  with np.load(R/'data'/item['group']/(item['case']+'.npz')) as a:ax.plot(a['xrel_km'],a['rain_mean_mm_h'],color=C[i],label=c.upper(),lw=2)
 ax.set(xlim=(-100,20),xlabel='X relative to mean front (km)',ylabel='Mean rain rate (mm/h)',title=title);ax.grid(alpha=.2);ax.legend(fontsize=9)
f,aa=plt.subplots(1,2,figsize=(12,4.5),sharey=True)
for ax,ad in zip(aa,['weno5','odd5']):plot(ax,[x for x in rows if x['group']=='advection_drm_4km_v2' and x['advection']==ad],ad.upper()+' | 4 km')
f.suptitle('New paired 4-km advection x DRM experiments | Fig. 10-style rain profiles',fontsize=14);save(f,'N1_advection_DRM','Only validated 6-h runs; Y and front-aligned 4-6 h mean. DRM3/4 CFL-stopped runs excluded; no accuracy ranking implied.')
betas=[0,.02,.04,.08,.24];f,aa=plt.subplots(2,3,figsize=(14,8),sharey=True)
for ax,b in zip(aa.flat,betas):plot(ax,[x for x in rows if x['group']=='dissipation_drm_4km_v2' and x['beta']==b],f'EVEN6 | beta={b:g}')
aa.flat[-1].set_axis_off();f.suptitle('4-km explicit dissipation x reconstruction level',fontsize=15);save(f,'N2_beta_DRM_profiles','Same initial perturbation across combinations. Missing curves indicate unvalidated/stopped runs, not zero precipitation.')
f,ax=plt.subplots(figsize=(10,5));v=np.full((5,6),np.nan);labels=np.full((5,6),'',dtype=object)
for i,b in enumerate(betas):
 for j,c in enumerate(cls):
  x=next(x for x in rows if x['group']=='dissipation_drm_4km_v2' and x['beta']==b and x['closure']==c)
  if x['status']=='verified_complete':v[i,j]=x['peak_rain_mm_h'];labels[i,j]=f'{v[i,j]:.1f}'
  else:labels[i,j]='CFL stop' if x['status']=='CFL_stopped' else 'Invalid output'
cmap=plt.get_cmap('YlOrRd').copy();cmap.set_bad('#E5E5E5');im=ax.imshow(v,cmap=cmap,vmin=0,vmax=55,aspect='auto');f.colorbar(im,ax=ax,label='Peak of mean rain profile (mm/h)');ax.set_xticks(range(6),[c.upper() for c in cls]);ax.set_yticks(range(5),[str(b) for b in betas]);ax.set(xlabel='Closure / reconstruction level',ylabel='Explicit dissipation beta',title='4-km response matrix (rain-profile peak, NOT an accuracy score)')
for i in range(5):
 for j in range(6):ax.text(j,i,labels[i,j],ha='center',va='center',fontsize=10,color='white' if np.isfinite(v[i,j]) and v[i,j]>38 else 'black')
save(f,'N3_beta_DRM_matrix','Fixed 2-s time step. Grey cells failed validation; do not infer optimality from larger rain peaks.')
f,aa=plt.subplots(2,4,figsize=(16,7.5),sharey=True)
for ax,dx in zip(aa.flat,[1000,1500,2000,2500,3000,3500,4000]):
 rr=[x for x in rows if x['group']=='resolution_sweep_v2' and x['dx_m']==dx]
 if any(x['status']=='verified_complete' for x in rr):plot(ax,rr,f'{dx/1000:g} km')
 else:ax.set_title(f'{dx/1000:g} km');ax.set_xlim(-100,20);ax.tick_params(bottom=False,left=False,labelbottom=False,labelleft=False);ax.text(.5,.5,'No completed result\nin this snapshot',ha='center',va='center',transform=ax.transAxes)
 pending=[x['case'].rsplit('_',1)[-1].upper() for x in rr if x['status']!='verified_complete']
 if pending:ax.text(.03,.95,'Pending: '+', '.join(pending),transform=ax.transAxes,va='top',fontsize=9)
aa.flat[-1].set_axis_off();f.suptitle('Corrected global-noise resolution sweep | all 14 runs completed',fontsize=15);save(f,'N4_resolution_sweep_partial','840 x 420 km domains. All 14 runs validated through 6 h; one perturbation member per configuration.')
print('Rendered N1-N4')
f,aa=plt.subplots(1,2,figsize=(12,4.5),sharey=True)
for ax,ad in zip(aa,['weno5','odd5']):
 for i,c in enumerate(cls):
  item=next((x for x in rows if x['group']=='advection_drm_4km_v2' and x['advection']==ad and x['closure']==c and x['status']=='verified_complete'),None)
  if item:
   with np.load(R/'data'/item['group']/(item['case']+'.npz')) as a:ax.loglog(1/a['frequency_per_km'][1:],a['spectrum_mean'][1:],label=c.upper(),color=C[i],lw=2)
 ax.invert_xaxis();ax.set(xlabel='Wavelength (km)',ylabel='w PSD (m$^2$ s$^{-2}$ km)',title=ad.upper()+' | near 5 km height');ax.legend(fontsize=9);ax.grid(alpha=.2)
f.suptitle('Fig. 14-style spectra | corrected paired 4-km experiments',fontsize=14);save(f,'N5_advection_spectra','Qualitative Y-FFT PSD; 4-6 h, 0-50 km behind front. Exact original spectral processing not established; no high-resolution curve.')
f,aa=plt.subplots(2,4,figsize=(16,8),sharex=True,sharey=True)
for rr,ad in enumerate(['weno5','odd5']):
 for cc,c in enumerate(cls[:4]):
  ax=aa[rr,cc];item=next(x for x in rows if x['group']=='advection_drm_4km_v2' and x['advection']==ad and x['closure']==c)
  if item['status']!='verified_complete':continue
  with np.load(R/'data'/item['group']/(item['case']+'.npz')) as a:
   im=ax.contourf(a['xrel_km'],a['z_km'],a['mean_w_ms'],np.linspace(-5,5,21),cmap='RdBu_r',extend='both');ax.contour(a['xrel_km'],a['z_km'],a['mean_cloud_kg_kg'],[1e-4],colors='k',linestyles='dotted',linewidths=.9)
  ax.set(xlim=(-100,20),ylim=(0,16),title=ad.upper()+' '+c.upper(),xlabel='X relative to front (km)',ylabel='Height (km)');f.colorbar(im,ax=ax,label='Y/time mean w (m/s)')
f.suptitle('Paired 4-km mean vertical structure',fontsize=15);save(f,'N6_advection_structure','Y mean and front-aligned 4-6 h mean. Cloud contour qc+qi=1e-4 kg/kg. Failed DRM3/4 runs excluded.')
# Complete paired-resolution response, without inferring a unique critical resolution.
rr=[x for x in rows if x['group']=='resolution_sweep_v2' and x['status']=='verified_complete'];xs=[];deltas=[];shifts=[]
for dx in [1000,1500,2000,2500,3000,3500,4000]:
 pair={x['closure']:x for x in rr if x['dx_m']==dx}
 if set(pair)>={'tke','drm2'}:
  xs.append(dx/1000);deltas.append(100*(pair['drm2']['peak_rain_mm_h']/pair['tke']['peak_rain_mm_h']-1));shifts.append(pair['drm2']['peak_x_km']-pair['tke']['peak_x_km'])
f,aa=plt.subplots(1,2,figsize=(11,4))
for ax,v,ylabel in zip(aa,[deltas,shifts],['DRM2 change in rain-profile peak (%)','DRM2 minus TKE peak location (km)']):
 ax.plot(xs,v,'o-',color='#2764A5',lw=2);ax.axhline(0,color='.4',lw=1);ax.set(xlabel='Horizontal grid spacing (km)',ylabel=ylabel,xticks=xs);ax.grid(alpha=.2)
f.suptitle('Complete seven-resolution paired response | WENO5',fontsize=14);save(f,'N7_resolution_response','Same 840 x 420 km domain and paired initialization within each resolution. One member; rain response is not an accuracy score.')
