# 200 m参考实验：未完成快照（2026-12-13）

本页仅发布已安全归档的结果。检查时模式积分至330.12 min（目标360 min，约91.7%），可用归档为0–320 min、每10 min一份，共33时次；作业仍在运行。这些是不同的进度口径。

**尚未得到6 h最终场，也没有完整4–6 h平均；不能把本快照作为完整高分辨率基准。**

[下载可重绘诊断、最新场及配置](https://github.com/xmeng7132/PKU-NWP/releases/tag/cm1-200m-partial-2026-12-13)

## 模式配置

WENO5 + TKE；640×96×25 km；3200×480×270网格。Δx=Δy=200 m，Δt=0.5 s，目标6 h。垂向270层，与公里级62层不同，不能把两者差异全部归于水平分辨率。历史每600 s、统计每60 s；512个MPI进程。初始化沿用作者原随机方式，未声称与新配对敏感性组共用初始扰动。

## 当前图件

- [P1：已有时次的冷池强度与降水峰值](figures/P1_time_series.png)
- [P2：最新归档5 h 20 min的降水和垂直结构](figures/P2_latest_structure.png)
- [P3：已归档4 h以后各瞬时降水剖面](figures/P3_available_rain_profiles.png)

所有图均标注部分结果，未计算不完整时段的所谓完整4–6 h平均。P2云区为qc+qi=10⁻⁴ kg/kg；不是论文6 h瞬时场的同一时刻对照。

## 文件与方法

`all_times_diagnostics.npz`：33时次原生X坐标的沿Y平均降水剖面、冷池强度C、平均前沿位置。`snapshot.json`记录每时次统计与快照信息。`latest_full_diagnostic.npz`在下载包中，保留最新时次的200 m水平场，包括rain、theta_surface、cpc、cph、5 km垂直速度，以及原生垂向网格的沿Y平均w与qc+qi，不含全量三维场。

前沿识别：地面位温相对初始未扰动环境亏损超过1 K，取最大四连通区域，每Y行取最右边界并求平均。C在平均前沿后50 km沿线及X平均。prate换算为mm/h后沿Y平均；剖面峰值不是瞬时格点极值。

在线归档程序已将早期三维NetCDF缩减为NPZ诊断并删除相应中间NetCDF。**本发布包不是原始三维NetCDF全量备份**，也不能用来重算未保留的三维预算或应力。统计输出和运行日志仍在服务器，未将正在写入的文件当成完整结果发布。

## 重绘

解压完整下载包后：

```bash
python -m pip install numpy matplotlib
python code/replot.py
```

`export_snapshot.py`是服务器端导出流程，依赖SciPy和在线归档目录；需显式传入case路径，不是直接重新提交模式的脚本。
