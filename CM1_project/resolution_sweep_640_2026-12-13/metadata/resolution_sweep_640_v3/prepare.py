from pathlib import Path
import re,json
import numpy as np
r=Path(__file__).resolve().parent; old=r.parent/'sensitivity';cases=[]
for dx in [1000,1250,1600,2000,2500,3200,4000]:
 nx=640000//dx;ny=240000//dx;px,py=(8,5) if dx in [1600,3200] else (8,4)
 field=np.random.default_rng(np.random.SeedSequence([20261211,dx])).uniform(-.2,.2,(20,ny,nx)).astype('<f4');binpath=r/f'perturbation_{dx}m.bin';field.tofile(binpath)
 for cl in ['tke','drm2']:
  name=f'{dx}m_weno5_{cl}';cases.append({'name':name,'dx_m':dx,'nx':nx,'ny':ny,'ranks':px*py,'nodex':px,'nodey':py})
  base=(old/f'2km_y240_weno5_{cl}'/'namelist.input').read_text()
  vals={'nx':nx,'ny':ny,'nodex':px,'nodey':py,'ppnode':px*py,'dx':dx,'dy':dx,'dtl':2.,'timax':21600.,'tapfrq':600.,'statfrq':60.}
  for k,v in vals.items():base=re.sub(r'(?im)^(\s*'+k+r'\s*=)\s*[^,\n]+',lambda m:m[1]+' '+str(v),base)
  for prefix in ['', 'smoke_']:
   d=r/(prefix+name);d.mkdir(exist_ok=True);s=base
   if prefix:
    for k,v in [('timax',60.),('tapfrq',60.),('statfrq',10.)]:s=re.sub(r'(?im)^(\s*'+k+r'\s*=)\s*[^,\n]+',lambda m:m[1]+' '+str(v),s)
   (d/'namelist.input').write_text(s)
   link=d/'initial_perturbation.bin'
   if not link.exists():link.symlink_to('../'+binpath.name)
   # Static CM1 input tables: preserve author files by symlink.
   for f in (old/'2km_y240_weno5_tke').iterdir():
    if f.name in ['namelist.input','cm1.log'] or f.suffix in ['.nc','.npz','.log','.json'] or f.name=='cm1.exe':continue
    if f.is_file() or f.is_symlink():
     t=d/f.name
     if not t.exists():t.symlink_to(f.resolve())
for dx,px,py in [(1000,4,4),(4000,4,3)]:
 src=r/f'smoke_{dx}m_weno5_tke';dst=r/f'smoke_alt_{dx}m';dst.mkdir(exist_ok=True)
 s=(src/'namelist.input').read_text()
 for k,v in [('nodex',px),('nodey',py)]:s=re.sub(r'(?im)^(\s*'+k+r'\s*=)\s*[^,\n]+',lambda m:m[1]+' '+str(v),s)
 (dst/'namelist.input').write_text(s)
 for f in src.iterdir():
  if f.is_symlink() and not (dst/f.name).exists():(dst/f.name).symlink_to(f.resolve())
(r/'cases.json').write_text(json.dumps(cases,indent=2))
