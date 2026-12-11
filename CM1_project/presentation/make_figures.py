from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parent
plt.rcParams.update({'font.size':13,'axes.spines.top':False,'axes.spines.right':False,'font.family':'DejaVu Sans','figure.dpi':160})
p={k:np.array(v) for k,v in json.loads((R/'initial_profile.json').read_text()).items()}
z=p['zh']/1000; print('z range',z.min(),z.max())
# CM1 coordinates in km; thermodynamic fields in SI.
T=p['th']*p['pi']; P=p['prs'];q=p['qv'];eps=287.04/461.5
e=q*P/(eps+q); L=np.log(e/611.2);Td=(17.67*273.15-29.65*L)/(17.67-L)
es=611.2*np.exp(17.67*(T-273.15)/(T-29.65));rh=100*q/(eps*es/(P-es))
def save(f,name):
 f.savefig(R/'figures'/f'{name}.pdf',bbox_inches='tight');f.savefig(R/'figures'/f'{name}.png',bbox_inches='tight');plt.close(f)
f,a=plt.subplots(1,3,figsize=(12,4.5),layout='constrained')
for ax,x,label,col in zip(a,[p['th'],q*1000,rh],['Potential temperature (K)','Water vapor (g/kg)','RH over water (%)'],['#153e69','#008d8d','#a66212']):
 ax.plot(x,z,color=col,lw=2);ax.set(xlabel=label,ylim=(0,16),ylabel='Height (km)');ax.grid(alpha=.2);ax.axhline(12,color='.6',ls=':',lw=1)
save(f,'sounding')
f,a=plt.subplots(1,2,figsize=(10,4.5),layout='constrained')
a[0].plot(T-273.15,P/100,label='Temperature',lw=2,color='#b54436');a[0].plot(Td-273.15,P/100,label='Dew point (water)',lw=2,color='#008d8d');a[0].set(yscale='log',ylim=(1000,100),xlabel='Temperature (deg C)',ylabel='Pressure (hPa)',xlim=(-85,35));a[0].set_yticks([1000,850,700,500,300,200,100],labels=['1000','850','700','500','300','200','100']);a[0].yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter());a[0].grid(alpha=.25);a[0].legend(fontsize=11)
a[1].plot(p['uinterp'],z,lw=2,color='#153e69',label='U');a[1].plot(np.zeros_like(z),z,ls='--',color='.6',label='V = 0');a[1].set(xlim=(-12,3),ylim=(0,8),xlabel='Wind (m/s)',ylabel='Height (km)');a[1].axhline(2.5,color='.6',ls=':');a[1].grid(alpha=.2);a[1].legend()
save(f,'temperature_wind')
f,a=plt.subplots(1,2,figsize=(10,4),layout='constrained');zf=p['zf'];zc=(zf[1:]+zf[:-1])/2
for h in zf:a[0].axhline(h,color='#153e69',lw=.6)
a[0].axhspan(20,25,color='#e4ad54',alpha=.35);a[0].set(xlim=(0,1),ylim=(0,25),ylabel='Height (km)',xticks=[],title='62 vertical levels');a[0].text(.1,22,'Rayleigh damping',fontsize=12,bbox=dict(facecolor='white',edgecolor='none',alpha=.9))
a[1].plot(np.diff(zf)*1000,zc,color='#153e69',lw=2);a[1].set(xlabel='Vertical spacing (m)',ylabel='Height (km)',ylim=(0,25),xlim=(0,550));a[1].grid(alpha=.2)
save(f,'vertical_grid')
x=np.linspace(0,120,481);zz=np.linspace(0,3,121);X,Z=np.meshgrid(x,zz);cold=np.where((X<=80)&(Z<2),-8*(1-Z/2),0)
f,a=plt.subplots(figsize=(10,3.5),layout='constrained');im=a.pcolormesh(X,Z,cold,cmap='Blues_r',vmin=-8,vmax=0,shading='auto');f.colorbar(im,ax=a,label='Potential temperature perturbation (K)');a.axvline(80,color='.25',ls='--');a.set(xlabel='X (km)',ylabel='Height (km)',title='Prescribed cold pool (without random perturbations)');save(f,'cold_pool')
d=np.load(R/'example_fields.npz');x=d['xrel_6h_km'];y=d['y_km'];z=d['z_km']
f,a=plt.subplots(figsize=(10,3.4),layout='constrained');im=a.pcolormesh(x,y,d['rain_6h_mm_h'],cmap='turbo',vmin=0,vmax=100,shading='auto');a.plot(d['edge_6h_km'],y,'k',lw=1,label='Cold-pool front');a.set(xlim=(-150,50),xlabel='X relative to mean front (km)',ylabel='Y (km)');a.legend(loc='upper right',fontsize=10);f.colorbar(im,ax=a,label='Surface rain (mm/h)');save(f,'example_rain')
f,a=plt.subplots(figsize=(10,3.4),layout='constrained');im=a.contourf(x,z,d['w_ymean_6h_ms'],np.linspace(-5,5,21),cmap='RdBu_r',extend='both');a.contour(x,z,d['cloud_ymean_6h_kg_kg'],[1e-4],colors='k',linestyles='dotted',linewidths=1.2);a.set(xlim=(-150,50),ylim=(0,16),xlabel='X relative to mean front (km)',ylabel='Height (km)');f.colorbar(im,ax=a,label='Y-mean vertical velocity (m/s)');save(f,'example_section')
