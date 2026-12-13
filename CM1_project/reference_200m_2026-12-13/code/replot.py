from pathlib import Path
import json,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
r=Path(__file__).resolve().parents[1];o=r/'figures';o.mkdir(exist_ok=True);a=np.load(r/'all_times_diagnostics.npz');s=json.loads((r/'snapshot.json').read_text());b=np.load(r/'latest_full_diagnostic.npz');t=float(b['time'])/3600;x=b['x'];y=b['y'];z=b['z'];front=s['records'][-1]['front_x_km'];xr=x-front
f,aa=plt.subplots(1,2,figsize=(12,4));aa[0].plot(a['time_s']/3600,a['cold_pool_C_ms']);aa[0].set(xlabel='Simulation time (h)',ylabel='Cold-pool C (m/s)');aa[1].plot(a['time_s']/3600,a['rain_ymean_mm_h'].max(1));aa[1].set(xlabel='Simulation time (h)',ylabel='Peak of Y-mean rain (mm/h)')
for ax in aa:ax.set_xlim(0,6);ax.axvspan(t,6,color='.92',label='Not yet archived');ax.legend();ax.grid(alpha=.2)
f.suptitle('200-m WENO5 + TKE | PARTIAL snapshot');f.tight_layout();f.savefig(o/'P1_time_series.png',dpi=160);plt.close(f)
f,aa=plt.subplots(1,2,figsize=(12,4));im=aa[0].pcolormesh(xr,y,b['rain'],cmap='turbo',vmin=0,vmax=100,shading='auto');aa[0].set(xlim=(-150,50),xlabel='X relative to mean front (km)',ylabel='Y (km)',title='Surface rain');f.colorbar(im,ax=aa[0],label='mm/h');im=aa[1].contourf(xr,z,b['w_mean'],np.linspace(-5,5,21),cmap='RdBu_r',extend='both');aa[1].contour(xr,z,b['cloud_mean'],[1e-4],colors='k',linestyles='dotted');aa[1].set(xlim=(-150,50),ylim=(0,18),xlabel='X relative to mean front (km)',ylabel='Z (km)',title='Y-mean w and cloud');f.colorbar(im,ax=aa[1],label='m/s');f.suptitle(f'200-m reference | t={t:.3f} h snapshot, not 6 h');f.tight_layout();f.savefig(o/'P2_latest_structure.png',dpi=160);plt.close(f)
f,ax=plt.subplots(figsize=(8,4))
for i in np.where(a['time_s']>=14400)[0]:ax.plot(a['x_km']-a['mean_front_x_km'][i],a['rain_ymean_mm_h'][i],label=f"{a['time_s'][i]/3600:.2f} h")
ax.set(xlim=(-150,50),xlabel='X relative to mean front (km)',ylabel='Y-mean rain (mm/h)',title='Available instantaneous profiles | not a 4–6 h mean');ax.legend(ncol=3,fontsize=8);ax.grid(alpha=.2);f.tight_layout();f.savefig(o/'P3_available_rain_profiles.png',dpi=160);plt.close(f)
print('Rendered3 partial figures')
