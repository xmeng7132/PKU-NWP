# PKU NWP：CM1 飑线复现与敏感性实验

<!-- RESOLUTION640-COMPLETE14 -->
[固定640×240 km：新14组分辨率扫描已全部完成](CM1_project/resolution_sweep_640_2026-12-13/README.md)，配置、诊断、配对曲线与下载包已更新。与旧840×420 km扫描分开保存。

<!-- REFERENCE200M-PARTIAL -->
[200 m参考：截至5 h 20 min的部分结果与下载](CM1_project/reference_200m_2026-12-13/README.md)。尚未完成6 h及完整4–6 h平均。

<!-- COMPLETE49 -->
**[最新49组结果与完整分辨率扫描](CM1_project/new_results_2026-12-12/README.md)** · [下载49组诊断包](https://github.com/xmeng7132/PKU-NWP/releases/tag/cm1-new-results-2026-12-12-complete49)

56组作业均已结束：49组通过验证，7组失稳或无效；七档分辨率14组已配对齐全。

公开的课程研究项目：复现 Chen & Shi (2025) 的 CM1 灰区飑线实验，并扩展统一计算区域的 1 km / 2 km 湍流闭合敏感性实验。

**[下载完整公开分析包](https://github.com/xmeng7132/PKU-NWP/releases/download/cm1-analysis-2026-12-09/CM1_NWP_analysis_2026-12-09.zip)** · **[详细 README 与实验说明](CM1_project/README.md)** · **[Release 页面](https://github.com/xmeng7132/PKU-NWP/releases)**

## 可以查看什么

- **23 组已完成论文相关实验 + 4 组扩展敏感性实验**的诊断数据、统计、配置与检查记录。
- **11 张论文对应图**，图内标注 Fig. 编号，并说明缺少的面板或曲线；另有 **5 张敏感性实验图 S1–S5**。
- PNG/PDF 图、27 个可重绘 NPZ 数据文件、重绘脚本及作者模型源码。
- 200 m 基准在本次数据快照时仍运行，尚未计入完成结果；本仓库不是全文全部实验已完成的声明。

![统一计算区域的敏感性结果](CM1_project/figures/sensitivity/S1.png)

## 在线浏览

| 内容 | 入口 |
|---|---|
| 实验设计、结果与局限 | [完整项目 README](CM1_project/README.md) |
| 论文对应复现图 | [figures/paper](CM1_project/figures/paper) |
| 敏感性实验图 | [figures/sensitivity](CM1_project/figures/sensitivity) |
| 全部 case 统计 | [case_summary.json](CM1_project/metadata/case_summary.json) |
| 可重绘诊断数据 | [data](CM1_project/data) |
| 配置、日志与验证 | [cases](CM1_project/cases) |
| 一键重绘脚本 | [code](CM1_project/code) |

敏感性实验的同分辨率 TKE/DRM2 初始场已配对；4 km 参考未配对。每种配置目前只有单次试验，结果不构成显著性检验或唯一临界分辨率的判定。

## 下载与重绘

推荐下载上方 Release 中的 ZIP；无需 GitHub 账号即可浏览本公开仓库及下载公开附件。解压后：

```bash
cd CM1_NWP_analysis_2026-12-09/CM1_project
python -m pip install -r requirements.txt
python code/replot_paper.py
python code/replot_sensitivity.py
```

建议使用 Python 3.11。也可以通过仓库的 **Code → Download ZIP** 下载当前版本；Release 提供经过校验的固定快照。原始NetCDF正通过独立Release逐组补传，不放入Git历史；以公开raw清单中的verified状态为准。

## 来源与引用

[原文 DOI](https://doi.org/10.1175/MWR-D-24-0174.1) · [作者 CM1-DRM 源码](https://github.com/JiananChenUST/DRMCM1)。源码保留上游版权和许可信息；结果和实现细节见项目 README。请勿把本项目部分复现结果等同于作者原始数据或完整定量复现。

## 原始输出与新增汇报源文件

[原始 NetCDF 发布清单](CM1_project/raw/manifest.json) · [下载与分卷解压说明](CM1_project/raw/README.md) · [原始数据 Release](https://github.com/xmeng7132/PKU-NWP/releases/tag/cm1-raw-2026-12-11) · [汇报源文件](CM1_project/presentation)

原始数据正在逐组补充上传；仅清单中 verified 的 case 表示上传并校验完成。下载旧分析包请使用固定 tag cm1-analysis-2026-12-09。

## 2026-12-12：修正初始化的新实验结果

[新结果、实验说明与运行状态](CM1_project/new_results_2026-12-12/README.md) · [完成与失败清单](CM1_project/new_results_2026-12-12/summary.json)

新实验全部作业已结束：49组验证完成、7组失稳或无效，七档分辨率14组配对已齐。旧四组扩展实验的同种子MPI初始化存在沿线分块重复，保留作历史记录，不再用于判断转变分辨率。
