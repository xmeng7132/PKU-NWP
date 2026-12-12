# 初始化补丁来源

init3d_global.F 基于作者 CM1 r19.7-DRM 的 src/init3d.F 修改，仅将冷池随机扰动替换为全域文件读取，避免MPI分块重复；原版源码与版权声明仍保留在项目既有 source/author_cm1r19.7-DRM。

上游：https://github.com/JiananChenUST/DRMCM1

metadata/ 内各组 prepare.py 记录扰动文件的可复现生成方式；读取固定文件不意味着取消随机扰动。不得将不同分辨率的逐格噪声视为同一物理扰动场。
