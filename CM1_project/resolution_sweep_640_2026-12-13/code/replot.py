from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
r=Path(__file__).resolve().parents[1];a=json.loads((r/'summary.json').read_text());o=r/'figures';o.mkdir(exist_ok=True);dxs=[1000,1250,1600,2000,2500,3200,4000];plt.rcParams.update({'font.size':11})
def save(f,name):
 f.tight_layout(rect=(0,.04,1,.94));f.text(.5,.008,'640 x 240 x 25 km; WENO5; 4-6 h, 13 snapshots. One paired member per resolution; rain response is not an accuracy score.',ha='center',fontsize=9)
 for ext in ['png','pdf']:f.savefig(o/(name+'.'+ext),dpi=160,bbox_inches='tight')
 plt.close(f)
f,aa=plt.subplots(2,4,figsize=(16,8),sharex=True,sharey=True)
for ax,dx in zip(aa.flat,dxs):
 for cl,color in [('tke','#2764A5'),('drm2','#D07020')]:
  x=next(x for x in a if x['dx_m']==dx and x['case'].endswith('_'+cl));assert x['status']=='verified_complete'
  with np.load(r/'data'/x['group']/(x['case']+'.npz')) as d:ax.plot(d['xrel_km'],d['rain_mean_mm_h'],label=cl.upper(),color=color,lw=2)
 ax.set(title=f'{dx/1000:g} km',xlim=(-100,20),xlabel='X relative to mean front (km)',ylabel='Y/time mean rain (mm/h)');ax.legend();ax.grid(alpha=.2)
aa.flat[-1].set_axis_off();f.suptitle('R1: Complete paired resolution sweep | fixed 640 x 240 km domain',fontsize=16);save(f,'R1_paired_rain_profiles')
f,aa=plt.subplots(1,2,figsize=(11,4));xx=[];change=[];shift=[]
for dx in dxs:
 pair={x['case'].rsplit('_',1)[-1]:x for x in a if x['dx_m']==dx};t=pair['tke'];d=pair['drm2'];xx.append(dx/1000);change.append(100*(d['peak_rain_mm_h']/t['peak_rain_mm_h']-1));shift.append(d['peak_x_km']-t['peak_x_km'])
for ax,v,ylabel in zip(aa,[change,shift],['Change in profile peak (%)','Change in peak location (km)']):
 ax.plot(xx,v,'o-',color='#2764A5',lw=2);ax.axhline(0,color='.4',lw=1);ax.set(xlabel='Horizontal grid spacing (km)',ylabel=ylabel,xticks=xx);ax.set_xticklabels([f'{v:g}' for v in xx],rotation=25,ha='right');ax.grid(alpha=.2)
f.suptitle('R2: DRM2 minus TKE response | same initial field within each resolution',fontsize=14);save(f,'R2_resolution_response')
print('RenderedR1,R2')
