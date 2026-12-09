from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
r=Path(__file__).resolve().parents[1];o=r/'figures/paper';o.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.size':9,'figure.dpi':115})
xi=np.arange(-150.,51.);D={};metrics={}
for path in sorted((r/'data').glob('*.npz')):
 if '_y240_' in path.stem:continue
 with np.load(path,allow_pickle=False) as f:
  d={k:f[k].copy() for k in f.files}
 a={'t':d['time_h'],'C':d['cold_pool_C_ms'],'P':d['rain_mean_mm_h'],'W':d['mean_w_ms'],'Q':d['mean_cloud_kg_kg'],'S':d['spectrum_mean'],'freq':d['frequency_per_km'],'z':d['z_km'],'last':(d['xrel_6h_km'],d['y_km'],d['z_km'],d['rain_6h_mm_h'],d['w_ymean_6h_ms'],d['cloud_ymean_6h_kg_kg'],d['edge_6h_km']),'plane4h':(d['xrel_4h_km'],d['y_km'],d['w5km_4h_ms']),'edge4h':d['edge_4h_km'],'raw':d}
 D[path.stem]=a;j=int(a['P'].argmax());metrics[path.stem]={'peak_mm_h':float(a['P'][j]),'peak_x_km':float(xi[j])}
def save(fig,n,title,foot='200-m reference pending; front: surface theta deficit 1 K; original panel subset.'):
 fig.suptitle('Reproduction of Fig. '+str(n)+' | '+title,fontsize=12)
 fig.text(.5,.008,foot,ha='center',fontsize=7)
 fig.tight_layout(rect=(0,.04,1,.96));fig.savefig(o/('Fig'+str(n)+'.png'),bbox_inches='tight');fig.savefig(o/('Fig'+str(n)+'.pdf'),bbox_inches='tight');plt.close(fig)
def curve(ax,names,kind='P'):
 for name in names:
  a=D[name];label=name.replace('_',' ')
  if kind=='P':ax.plot(xi,a[kind],label=label);ax.set(xlim=(-100,20),xlabel='X relative to front (km)',ylabel='Rain (mm/h)')
  elif kind=='C':ax.plot(a['t'],a['C'],label=label);ax.set(xlabel='Time (h)',ylabel='C (m/s)')
  else:
   k=a['freq'][1:];ax.loglog(1/k,a['S'][1:],label=label);ax.set(xlabel='Wavelength (km)',ylabel='w PSD (m2/s2 km)')
 if kind=='S':ax.invert_xaxis()
 ax.legend(fontsize=6);ax.grid(alpha=.2)
even=lambda res:[res+'_even6_b'+v+'_tke' for v in ['0','002','004','008','024']]
f,ax=plt.subplots(1,3,figsize=(15,4));curve(ax[0],[res+'_'+ad+'_tke' for res in ['1km','4km'] for ad in ['weno5','odd5']]);curve(ax[1],even('4km')[:-1]);curve(ax[2],even('1km'));save(f,3,'Precipitation, Y mean and 4-6 h mean; panels a,b,d')
def structure(names,n,title):
 f,aa=plt.subplots(len(names),2,figsize=(11,3*len(names)),squeeze=False)
 for row,name in enumerate(names):
  x,y,z,rain,w,q,edge=D[name]['last'];a=aa[row,0];im=a.pcolormesh(x,y,rain,cmap='turbo',vmin=0,vmax=100,shading='auto');a.plot(edge,y,'k',lw=.8);a.set(xlim=(-150,50),ylabel='Y (km)',title=name);f.colorbar(im,ax=a,label='Rain (mm/h)')
  a=aa[row,1];im=a.contourf(x,z,w,levels=np.linspace(-5,5,21),cmap='RdBu_r',extend='both');a.contour(x,z,q,[1e-4],colors='k',linestyles='dotted');a.set(xlim=(-150,50),ylim=(0,16),ylabel='Z (km)',title='Y-mean w, cloud boundary, rain');b=a.twinx();b.plot(x,rain.mean(0),'k');b.set(ylim=(0,60),ylabel='mm/h');f.colorbar(im,ax=a,label='w (m/s)')
 for a in aa[-1]:a.set_xlabel('X relative to front (km)')
 save(f,n,title,'6 h; surface rain shown at left (Fig. 5 original left panels show w at 5 km); cloud: qc+qi=1e-4 kg/kg.')
structure([res+'_'+ad+'_tke' for ad in ['weno5','odd5'] for res in ['1km','4km']],4,'TKE squall-line structure')
# Figure 5 uses the published 5-km velocity slice, not rain, on the left.
f,aa=plt.subplots(5,2,figsize=(11,14))
for row,name in enumerate(even('4km')):
 x,y,z,rain,w,q,edge=D[name]['last'];a=aa[row,0]
 plane=D[name]['raw']['w5km_6h_ms']
 im=a.pcolormesh(x,y,plane,cmap='RdBu_r',vmin=-10,vmax=10,shading='auto');a.plot(edge,y,'k');a.set(xlim=(-150,50),title=name,ylabel='Y (km)');f.colorbar(im,ax=a,label='w at 5 km (m/s)')
 a=aa[row,1];im=a.contourf(x,z,w,np.linspace(-5,5,21),cmap='RdBu_r',extend='both');a.contour(x,z,q,[1e-4],colors='k',linestyles='dotted');a.set(xlim=(-150,50),ylim=(0,16),ylabel='Z (km)');b=a.twinx();b.plot(x,rain.mean(0),'k');b.set(ylim=(0,60),ylabel='mm/h');f.colorbar(im,ax=a,label='Y-mean w (m/s)')
save(f,5,'4-km explicit dissipation, 6 h','Front: surface theta deficit 1 K; qc+qi=1e-4 kg/kg cloud contour; beta=0, .02, .04, .08, .24.')
for n,kind,title in [(6,'C','Cold-pool intensity, panels a,b'),(7,'S','5-km vertical velocity spectra, panels a,b')]:
 f,aa=plt.subplots(1,2,figsize=(12,4))
 for a,res in zip(aa,['4km','1km']):curve(a,even(res),kind);a.set_title(res)
 save(f,n,title,'Spectra: Y FFT, 0-50 km behind mean front, 4-6 h mean; C: same spatial window. 200 m pending.')
f,aa=plt.subplots(3,1,figsize=(8,10))
for a,cl in zip(aa,['tke','drm0','drm2']):
 name='4km_weno5_'+cl;d=D[name];im=a.contourf(xi,d['z'],d['W'],np.linspace(-5,5,21),cmap='RdBu_r',extend='both');a.contour(xi,d['z'],d['Q'],[1e-4],colors='k',linestyles='dotted');a.set(xlim=(-100,20),ylim=(0,16),ylabel='Z (km)',title=name);f.colorbar(im,ax=a,label='w (m/s)')
save(f,9,'4-km WENO5 turbulence closures, 4-6 h mean')
for n,kind,title in [(10,'P','Precipitation with DRM'),(14,'S','Vertical velocity spectra with DRM')]:
 f,aa=plt.subplots(2,2,figsize=(13,9))
 for row,ad in enumerate(['weno5','odd5']):
  for col,res in enumerate(['4km','1km']):curve(aa[row,col],[res+'_'+ad+'_'+cl for cl in ['tke','drm0','drm2']]+([res+'_even6_b0_tke'] if kind=='S' else []),kind);aa[row,col].set_title(res+' '+ad)
 save(f,n,title,'200-m benchmark pending. '+('Y FFT at 5 km, 0-50 km behind front, 4-6 h mean.' if kind=='S' else 'Y-mean rain, front aligned, 4-6 h mean.'))
f,aa=plt.subplots(1,2,figsize=(12,4))
for a,res in zip(aa,['4km','1km']):curve(a,[res+'_weno5_'+cl for cl in ['tke','drm0','drm2']],'C');a.set_title(res)
save(f,13,'Cold-pool intensity with WENO5/DRM')
f,aa=plt.subplots(3,1,figsize=(10,10))
for a,cl in zip(aa,['tke','drm0','drm2']):
 name='1km_weno5_'+cl;x,y,w=D[name]['plane4h'];im=a.pcolormesh(x,y,w,cmap='RdBu_r',vmin=-10,vmax=10,shading='auto');a.set(xlim=(-150,50),ylabel='Y (km)',title=name);f.colorbar(im,ax=a,label='w at 5 km (m/s)')
 a.plot(D[name]['edge4h'],y,'k',lw=.8)
save(f,16,'1-km vertical velocity at 4 h','Horizontal slice nearest 5 km; X aligned to mean front at each time.')
(o/'redraw_metrics.json').write_text(json.dumps(metrics,indent=2))
(o/'redraw_methods.json').write_text(json.dumps({'front':'Largest connected surface theta-deficit >1 K region; rightmost point per y row, mean front used for shifting; reference theta from initial unperturbed far-right surface.','means':'13 equally weighted outputs, 4-6 h, every 600 s.','spectrum':'One-sided Y PSD, remove Y mean, average x within 50 km behind front, then times; units m2/s2 km. Region/normalization not verified against Bryan (2005), so qualitative spectral reproduction.','limitations':'200-m curves pending. Fig3c, Fig6c, Fig7c and Fig8 require 200m; Fig11/12/15 require unavailable full stress/strain/budget outputs. Fig14 includes EVEN6(0); 200m curves remain pending.'},indent=2))
print('DONE',flush=True)

env=D['1km_weno5_tke']['raw'];z=env['environment_z_km'];u=env['environment_u_ms'];theta=env['environment_theta_K']
f,aa=plt.subplots(1,2,figsize=(8,5))
aa[0].plot(u,z,"k");aa[0].set(xlabel="U (m/s)",ylabel="Z (km)",ylim=(0,25))
aa[1].plot(theta,z,"k");aa[1].set(xlabel="Potential temperature (K)",ylabel="Z (km)",ylim=(0,25))
save(f,1,"Initial environmental profiles","Initial unperturbed far-right column; profiles sampled on the 62-level grid.")
