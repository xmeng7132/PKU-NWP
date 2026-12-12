from pathlib import Path
import json,collections,hashlib
r=Path(__file__).resolve().parents[1];a=json.loads((r/'summary.json').read_text());names={'resolution_sweep_v2':'七档分辨率扫描','dissipation_drm_4km_v2':'4 km：EVEN6耗散 × 重构层级','advection_drm_4km_v2':'4 km：WENO5/ODD5 × 重构层级'};state={'verified_complete':'完成并通过验证','running':'尚在积分（快照时）','not_started':'尚未启动（快照时）','CFL_stopped':'CFL超限退出','ended_unverified':'结束但输出无效'}

for x in a:
 x.setdefault('closure',x['case'].rsplit('_',1)[-1])
 x.setdefault('advection','weno5' if x['group']=='resolution_sweep_v2' else 'even6')
(r/'summary.json').write_text(json.dumps(a,indent=2))
snap=json.loads((r/'snapshot.json').read_text());s='# 修正全域扰动后的新敏感性实验结果\n\n快照导出完成时间（UTC）：'+snap['UTC']+'。全部56个配置的作业均已结束，其中49组通过验证、7组失稳或输出无效；逐case状态采集于导出期间。\n\n'
s+='[下载49组诊断数据、图件与配置压缩包](https://github.com/xmeng7132/PKU-NWP/releases/download/cm1-new-results-2026-12-12-complete49/CM1_new_results_2026-12-12_complete49.zip)\n\n'
s+='## 完成与失败概览\n\n| 实验组 | 计划 | 验证完成 | CFL退出 | 输出无效 | 其他未完成 |\n|---|---:|---:|---:|---:|---:|\n'
for g,n in names.items():
 rr=[x for x in a if x['group']==g];c=collections.Counter(x['status'] for x in rr);s+=f"| {n} | {len(rr)} | {c['verified_complete']} | {c['CFL_stopped']} | {c['ended_unverified']} | {c['running']+c['not_started']} |\n"
s+='''
## 实验设计与控制变量

- **七档扫描**：1/1.5/2/2.5/3/3.5/4 km × WENO5下TKE/DRM2，共14组；统一840×420×25 km，使所有间距精确整除区域。
- **耗散—重构矩阵**：4 km，EVEN6，β=0/0.02/0.04/0.08/0.24 × TKE/DRM0/1/2/3/4，共30组。
- **实际平流组合**：4 km，WENO5/ODD5 × TKE/DRM0/1/2/3/4，共12组；不另加显式人工耗散。
- 两套4km矩阵使用640×240×25 km、160×60×62网格；与七档扫描的4km不是同一个物理计算域，不混用对照。
- 所有实验62层、固定2 s步长、6 h积分、600 s历史输出；热力环境、切变、冷池和微物理保持一致。

**初始化修正**：全域NumPy PCG64、SeedSequence([20261211, dx_m])预生成逐格均匀±0.2 K扰动，只用于初始冷池。按全局坐标读取，不在各MPI rank重复初始化序列。同分辨率方案共用文件；两套4km矩阵共用同一份文件。已通过配对初始场逐值一致、沿线MPI分块不重复和替代MPI分块检查。不同分辨率保持同分布，不声称同一物理噪声场。

旧的1/2km宽域四组存在MPI沿线分块重复问题，保留历史结果，但不能据此确认临界分辨率；本目录的新扫描作为修正后的独立试验。

## 图件与可重绘数据

| 图 | 内容 |
|---|---|
| [N1](figures/N1_advection_DRM.png) | 新4km WENO5/ODD5配对降水剖面，Fig.10式 |
| [N2](figures/N2_beta_DRM_profiles.png) | 五档β下TKE及DRM0–4降水剖面 |
| [N3](figures/N3_beta_DRM_matrix.png) | 耗散—重构响应矩阵；颜色为雨强峰值，不是准确性分数 |
| [N4](figures/N4_resolution_sweep_partial.png) | 七档扫描全部14组的完整配对结果 |
| [N5](figures/N5_advection_spectra.png) | Fig.14式垂直速度谱，定性诊断 |
| [N6](figures/N6_advection_structure.png) | 新WENO5/ODD5的TKE/DRM0–2平均垂直结构 |
| [N7](figures/N7_resolution_response.png) | 七档分辨率的DRM2相对TKE雨强峰值与峰值位置响应 |

每张图有PNG/PDF。`data/<group>/<case>.npz`仅包含验证完成case的紧凑诊断：37时次冷池强度、13时次4–6h降水剖面及平均、平均w与qc+qi、谱，以及6h水平降水和剖面。`summary.json`列出全部计划case和状态；`cases/`提供配置、验证记录和日志尾部；`metadata/`保留实验生成/运行/检查脚本等历史记录；`source/`提供初始化补丁。

```bash
python -m pip install numpy matplotlib
python code/replot.py
```

`export_new_results.py`需要原始NetCDF和服务器原目录布局、h5py、SciPy，是原始导出流程记录，不是解压即可使用的入口。Slurm脚本同样是历史记录，勿直接重复提交。全量三维应力/预算与其他原始NetCDF不包含在这个紧凑分析快照中。

## 后处理口径与解释边界

- 地面位温相对初始未扰动环境低于−1 K；取最大四连通冷池区域，每个Y行最右边界的平均作为前沿。
- 先沿Y平均，再平移至平均前沿并插值到−150…50 km的1km坐标；插值不提高原始分辨率。
- 4–6 h每600 s共13个时次等权平均，不自动宣称统计稳态。降水率prate×3600得到mm/h。
- C取模式cpc，沿线及平均前沿后50km区域平均。云区qc+qi=1e−4 kg/kg。
- 谱：约5km高度，去除Y均值、沿Y做单边FFT，在前沿后50km和4–6h平均；尚未逐项匹配原文谱处理，因此仅作定性对照。
- 未完成或未通过检查的case不导出完整平均、不参与组合排名。CFL退出仅说明当前固定2s配置失稳，不证明某重构层级在所有时间步长均不可用；不偷偷调步长后混入矩阵。
- β=0、DRM3虽日志正常结束，最终位温有非有限值，列为输出无效。不能仅凭正常结束文字判定成功。
- 单随机扰动成员；没有统计显著性声明。更强降水不等于更接近高分辨率参考；本快照没有加入未完成的高分辨率参考。
- 保存的应力/预算可以支持后续机制诊断，但10分钟快照不足以声称严格预算闭合，也不能只凭雨强和谱证明回散机制或唯一最优组合。

## 已完成结果的直接数值

下表峰值是4–6h沿线平均、前沿对齐降水剖面的峰值，不是瞬时格点最大雨强。

'''
s+='\n完整七档的DRM2相对TKE响应（同一分辨率配对）：\n\n| Δx km | TKE峰值 mm/h | DRM2峰值 mm/h | 峰值变化 % |\n|---:|---:|---:|---:|\n'
for dx in [1000,1500,2000,2500,3000,3500,4000]:
 pair={x['closure']:x for x in a if x['group']=='resolution_sweep_v2' and x['dx_m']==dx and x['status']=='verified_complete'}
 if set(pair)>={'tke','drm2'}:
  t=pair['tke']['peak_rain_mm_h'];d=pair['drm2']['peak_rain_mm_h'];s+=f"| {dx/1000:g} | {t:.2f} | {d:.2f} | {100*(d/t-1):+.1f} |\n"
s+='\n该变化描述降水响应，不能单独用作准确性改善或普适临界分辨率的证据。\n\n全部有效case的数值如下：\n\n| 实验组 | case | 峰值 mm/h | 峰值位置 km | 平均C m/s |\n|---|---|---:|---:|---:|\n'
for x in a:
 if x['status']=='verified_complete':s+=f"| {names[x['group']]} | `{x['case']}` | {x['peak_rain_mm_h']:.2f} | {x['peak_x_km']:.0f} | {x['mean_C_ms']:.2f} |\n"
s+='\n## 全部case状态\n\n| 实验组 | case | 状态 | 最近模拟分钟 |\n|---|---|---|---:|\n'
for x in a:s+=f"| {names[x['group']]} | `{x['case']}` | {state[x['status']]} | {x['last_model_min'] if x['last_model_min'] is not None else '—'} |\n"
s+='\n原文：[Chen & Shi (2025)](https://doi.org/10.1175/MWR-D-24-0174.1)。本目录图号N1–N7为新增分析编号，不是原论文图号。\n';(r/'README.md').write_text(s)
(r/'requirements.txt').write_text('numpy\nmatplotlib\n')
print('README complete',collections.Counter(x['status'] for x in a))
