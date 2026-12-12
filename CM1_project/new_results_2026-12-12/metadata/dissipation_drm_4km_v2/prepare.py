from pathlib import Path
import json,re,hashlib
import numpy as np
r=Path(__file__).resolve().parent;baseline=r.parent/'resolution_sweep_v2';assert (baseline/'initialization_verified.json').exists()
assert json.loads((baseline/'initialization_verified.json').read_text())['alternate_decomposition_identical']==[1000,4000]
field=np.random.default_rng(np.random.SeedSequence([20261211,4000])).uniform(-.2,.2,(20,60,160)).astype('<f4');field.tofile(r/'initial_perturbation.bin')
base=(r/'template.namelist').read_text();cases=[]
def patch(s,kv):
 for k,v in kv.items():
  s,n=re.subn(r'(?im)^(\s*'+k+r'\s*=)\s*[^,\n]+',lambda m:m[1]+' '+str(v),s);assert n==1,(k,n)
 return s
for beta,tag in [(0,'0'),(.02,'002'),(.04,'004'),(.08,'008'),(.24,'024')]:
 for cl in ['tke','drm0','drm1','drm2','drm3','drm4']:
  name=f'4km_even6_b{tag}_{cl}';kv={'nx':160,'ny':60,'nodex':8,'nodey':4,'dx':4000,'dy':4000,'dtl':2.,'timax':21600.,'tapfrq':600.,'statfrq':60.,'sgsmodel':1 if cl=='tke' else 3,'reconstr':0 if cl=='tke' else int(cl[-1]),'kdiff6':beta,'idiff':int(beta>0),'mdiff':int(beta>0),'output_ubudget':1,'output_vbudget':1,'output_wbudget':1,'output_thbudget':1,'output_drm':1,'output_dissten':1}
  for k in ['hadvordrs','vadvordrs','hadvordrv','vadvordrv']:kv[k]=6
  for k in ['advwenos','advwenov']:kv[k]=0
  s=patch(base,kv);cases.append({'index':len(cases),'name':name,'beta':beta,'closure':cl,'reconstr':kv['reconstr']})
  for prefix in ['', 'smoke_']:
   d=r/(prefix+name);d.mkdir(exist_ok=True);text=s if not prefix else patch(s,{'timax':300.,'tapfrq':60.,'statfrq':30.})
   (d/'namelist.input').write_text(text)
   if not (d/'initial_perturbation.bin').exists():(d/'initial_perturbation.bin').symlink_to('../initial_perturbation.bin')
   for f in (r.parent/'sensitivity/2km_y240_weno5_tke').iterdir():
    if f.name in ['namelist.input','cm1.log','cm1.exe'] or f.suffix in ['.nc','.npz','.log','.json']:continue
    if (f.is_file() or f.is_symlink()) and not (d/f.name).exists():(d/f.name).symlink_to(f.resolve())
for name in ['4km_even6_b0_tke','4km_even6_b004_drm4']:
 d=r/('alt_'+name);d.mkdir(exist_ok=True);src=r/('smoke_'+name);(d/'namelist.input').write_text(patch((src/'namelist.input').read_text(),{'nodex':4,'nodey':4}))
 for f in src.iterdir():
  if f.is_symlink() and not (d/f.name).exists():(d/f.name).symlink_to(f.resolve())
(r/'cases.json').write_text(json.dumps(cases,indent=2));(r/'perturbation.sha256').write_text(hashlib.sha256((r/'initial_perturbation.bin').read_bytes()).hexdigest()+'  initial_perturbation.bin\n')
