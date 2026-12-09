from pathlib import Path
import json,pickle
import numpy as np,h5py
from scipy.ndimage import label
def main_edge(delta,x):
 mask=delta < -1
 labels,n=label(mask)
 if n:
  counts=np.bincount(labels.ravel());counts[0]=0;mask=labels==counts.argmax()
 return np.array([x[np.where(a)[0][-1]] if a.any() else np.nan for a in mask])
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
r=Path(__file__).resolve().parent;o=r/'paper_figures_completed';o.mkdir(exist_ok=True)
plt.rcParams.update({'font.size':9,'figure.dpi':115})
xi=np.arange(-150,51,1.);D={};metrics={}
cache=o/'reduced_connected.pkl'
if cache.exists():
 with cache.open('rb') as f:D,metrics=pickle.load(f)
else:
 for d in sorted(r.glob('[14]km_*')):
  if not (d/'verification.json').exists():continue
  fs=sorted(d.glob('cm1out_0*.nc'))
  with h5py.File(fs[0]) as f:ref=float(f['th'][0,0,0,-1])
  A={'t':[],'C':[],'rain':[],'wmean':[],'cloud':[],'spec':[]}
  for file in fs:
   with h5py.File(file) as f:
    t=float(f['time'][0]);x=f['xh'][:];y=f['yh'][:];z=.5*(f['zf'][:-1]+f['zf'][1:]);delta=f['th'][0,0]-ref
    edge=main_edge(delta,x);front=np.nanmean(edge);rr=f['prate'][0]*3600
    region=(x>=front-50)&(x<=front)
    A['t'].append(t/3600);A['C'].append(float(f['cpc'][0][:,region].mean()))
    if t>=14400:
     A['rain'].append(np.interp(xi,x-front,rr.mean(0)))
     w=f['winterp'][0];cl=f['qc'][0]+f['qi'][0]
     A['wmean'].append(np.array([np.interp(xi,x-front,a) for a in w.mean(1)]));A['cloud'].append(np.array([np.interp(xi,x-front,a) for a in cl.mean(1)]))
     w5=w[np.argmin(abs(z-5))][:,region];w5=w5-w5.mean(0,keepdims=True);spec=(float(y[1]-y[0])/len(y))*abs(np.fft.rfft(w5,axis=0))**2;spec[1:-1]*=2;A['spec'].append(spec.mean(1))
    if t==14400:A['plane4h']=(x-front,y,f['winterp'][0,np.argmin(abs(z-5))])
    if t==21600:A['last']=(x-front,y,z,rr,f['winterp'][0].mean(1),(f['qc'][0]+f['qi'][0]).mean(1),edge-front)
  A['P']=np.mean(A['rain'],0);A['W']=np.mean(A['wmean'],0);A['Q']=np.mean(A['cloud'],0);A['S']=np.mean(A['spec'],0);A['freq']=np.fft.rfftfreq(len(y),float(y[1]-y[0]));A['z']=z
  D[d.name]=A;metrics[d.name]={'peak_mm_h':float(A['P'].max()),'peak_x_km':float(xi[A['P'].argmax()])}
  print('Reduced',d.name,flush=True)
 with cache.open('wb') as f:pickle.dump((D,metrics),f)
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
 with h5py.File(sorted((r/name).glob('cm1out_0*.nc'))[-1]) as ds:plane=ds['winterp'][0,np.argmin(abs(z-5))]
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
 with h5py.File(sorted((r/name).glob('cm1out_0*.nc'))[24]) as ds:
  surf=ds['th'][0,0]
  with h5py.File(sorted((r/name).glob('cm1out_0*.nc'))[0]) as initial:ref=float(initial['th'][0,0,0,-1])
  edge=main_edge(surf-ref,ds['xh'][:]);a.plot(edge-np.nanmean(edge),y,'k',lw=.8)
save(f,16,'1-km vertical velocity at 4 h','Horizontal slice nearest 5 km; X aligned to mean front at each time.')
(o/'metrics.json').write_text(json.dumps(metrics,indent=2))
(o/'methods.json').write_text(json.dumps({'front':'Largest connected surface theta-deficit >1 K region; rightmost point per y row, mean front used for shifting; reference theta from initial unperturbed far-right surface.','means':'13 equally weighted outputs, 4-6 h, every 600 s.','spectrum':'One-sided Y PSD, remove Y mean, average x within 50 km behind front, then times; units m2/s2 km. Region/normalization not verified against Bryan (2005), so qualitative spectral reproduction.','limitations':'200-m curves pending. Fig3c, Fig6c, Fig7c and Fig8 require 200m; Fig11/12/15 require unavailable full stress/strain/budget outputs. Fig14 includes EVEN6(0); 200m curves remain pending.'},indent=2))
print('DONE',flush=True)

with h5py.File(sorted((r/"1km_weno5_tke").glob("cm1out_0*.nc"))[0]) as ds:
 z=.5*(ds["zf"][:-1]+ds["zf"][1:]);u=ds["uinterp"][0,:,0,-1];theta=ds["th"][0,:,0,-1]
f,aa=plt.subplots(1,2,figsize=(8,5))
aa[0].plot(u,z,"k");aa[0].set(xlabel="U (m/s)",ylabel="Z (km)",ylim=(0,25))
aa[1].plot(theta,z,"k");aa[1].set(xlabel="Potential temperature (K)",ylabel="Z (km)",ylim=(0,25))
save(f,1,"Initial environmental profiles","Initial unperturbed far-right column; profiles sampled on the 62-level grid.")
