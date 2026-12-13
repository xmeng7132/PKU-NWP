from pathlib import Path
import json,csv
r=Path(__file__).resolve().parents[1];a=json.loads((r/'summary.json').read_text());assert len(a)==14 and all(x['status']=='verified_complete' for x in a)
for x in a:x['closure']=x['case'].rsplit('_',1)[-1];x['advection']='weno5'
(r/'summary.json').write_text(json.dumps(a,indent=2))
s='''# 固定640×240 km：14组严格配对分辨率扫描

全部14组已完成6 h积分并通过输出验证；本目录使用完整4–6 h诊断。对应服务器批次`resolution_sweep_640_v3`，正式作业51306412。原始输出不包含在此紧凑诊断快照中。

[下载诊断、图件、配置、验证与重绘脚本](https://github.com/xmeng7132/PKU-NWP/releases/tag/cm1-resolution640-complete14-2026-12-13)

## 实验设计

- Δx=Δy：1、1.25、1.6、2、2.5、3.2、4 km，每档TKE和DRM2。
- 固定640×240×25 km、WENO5、62层、2 s步长、6 h积分，历史每600 s、统计每60 s。
- 初始热力环境、切变、冷池、微物理和其他物理开关一致。同分辨率两种闭合共用全域PCG64扰动文件，初始场逐值一致；沿线MPI分块不重复，替代MPI分块验证通过。
- 采用SeedSequence([20261211, dx_m])，冷池内均匀±0.2 K扰动。不同分辨率只保持同分布，不声称是同一物理噪声场；每个配置只有一个成员。
- 1.6/3.2 km短测最初存在40进程与ppnode=32不匹配，积分前即退出；修正ppnode=40并重新通过短测后才开始正式积分。正式14组均成功，失败启动日志留作记录。

本批用于研究固定区域后DRM2相对TKE的响应如何随分辨率变化。上一次840×420 km扫描为独立批次，保留在`new_results_2026-12-12`；旧640×240 km四组有MPI扰动重复问题，保留历史，不纳入本批统计。另有640×96 km窄域六档扫描，未混入本目录。

## 图件

- [R1：七档分辨率完整配对降水剖面](figures/R1_paired_rain_profiles.png)（Fig.10式诊断，并非原文图号）
- [R2：DRM2相对TKE的降水峰值和峰值位置响应](figures/R2_resolution_response.png)

每张图同时提供PNG和PDF。峰值为4–6 h沿Y平均、前沿对齐后的平均剖面峰值，不是瞬时格点最大值。

## 配置与主要统计

| Δx=Δy km | nx×ny×nz | 闭合 | 剖面峰值 mm/h | 峰值位置 km | 平均C m/s |
|---:|---|---|---:|---:|---:|
'''
for x in a:s+=f"| {x['dx_m']/1000:g} | {x['nx']}×{x['ny']}×62 | {x['closure'].upper()} | {x['peak_rain_mm_h']:.3f} | {x['peak_x_km']:.0f} | {x['mean_C_ms']:.3f} |\n"
s+='\n## 同分辨率配对响应\n\n| Δx km | DRM2相对TKE峰值变化 % | 峰值位置变化 km |\n|---:|---:|---:|\n'
for dx in [1000,1250,1600,2000,2500,3200,4000]:
 pair={x['closure']:x for x in a if x['dx_m']==dx};t=pair['tke'];d=pair['drm2'];s+=f"| {dx/1000:g} | {100*(d['peak_rain_mm_h']/t['peak_rain_mm_h']-1):+.2f} | {d['peak_x_km']-t['peak_x_km']:+.0f} |\n"
s+='''
**更强降水不等于更准确。**单随机成员的差值或符号转变不能直接认定为普适临界分辨率，也不构成统计显著性结论；需要参考解、更多结构指标及集合检验。

## 后处理口径与文件

4–6 h每600 s共13时次等权平均；不自动认为统计稳态。冷池前沿取地面相对初始未扰动环境位温亏损超过1 K的最大四连通区域，每Y行最右边界再求均值。先沿Y平均，再按平均前沿平移，插值到−150…50 km、间距1 km的共同坐标。插值不提高原始分辨率。降水prate×3600得到mm/h；C在平均前沿后50 km区域沿线和X平均。云区qc+qi=10⁻⁴ kg/kg。

`data/resolution_sweep_640_v3/*.npz`：每case37时次C、13时次降水剖面及平均、平均w/云、定性谱和6 h原生网格的降水平面/剖面/前沿。`cases/`：namelist、输出验证和日志尾部。`metadata/`：实验生成、运行与初始化验证记录；`source/`：全域扰动读取补丁。

谱使用近5 km高度的去Y均值单边FFT，在前沿后50 km与4–6 h平均，尚未逐项核对原文归一化，仅作定性诊断。10分钟快照不足以证明严格预算闭合。

```bash
python -m pip install numpy matplotlib
python code/replot.py
```

导出脚本依赖服务器原始目录、h5py与SciPy；Slurm与初始化脚本是流程记录，不应解压后直接重复提交。全量三维NetCDF仍在服务器，本发布包不包含其全量备份。

论文：[Chen & Shi (2025)](https://doi.org/10.1175/MWR-D-24-0174.1)。
'''
(r/'README.md').write_text(s);(r/'requirements.txt').write_text('numpy\nmatplotlib\n')
with (r/'statistics.csv').open('w') as f:
 keys=['case','dx_m','nx','ny','closure','peak_rain_mm_h','peak_x_km','mean_C_ms','status'];w=csv.DictWriter(f,fieldnames=keys,extrasaction='ignore');w.writeheader();w.writerows(a)
print('README and14case statistics written')
