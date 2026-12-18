# 榆中校区 · 从东门到萃英山

兰州大学榆中校区的独立三维外景和建筑漫游工程。为便于检查道路、建筑和校园中轴，这版只拍校园，不设置角色或剧情。

## 第一次打开

1. **先看全貌**：打开 [校园全景](model/out/overview.jpg) 和 [道路与机位](model/out/roadbook.jpg)。图均由三维模型渲染或绘制，不是实景照片。
2. **要自己旋转、检查建筑**：先完整解压，然后用 Blender 4.3.2 或兼容版本打开 [yuzhong.blend](model/out/yuzhong.blend)。不必运行脚本或安装插件。除 12 个公共视角，还有 10 个与动画构图相同的静态机位。
3. **要导入其他三维软件**：用 [yuzhong.glb](model/out/yuzhong.glb)。它有相同的几何和颜色、12 个通用机位。请用支持顶点色的查看器。
4. **要重新渲染动画**：工程分为并列的 `model` 和 `film` 两个文件夹，勿改变这层关系。相机轨迹和渲染、声音源码在 [film](film/README.md)，网格和校准数据在 [model](model/README.md)。动画并非 Blender 时间线，渲染器另行处理镜头、光影和声音。成片另附，不重复放在工程压缩包。

## 可以怎么检查道路

打开 Blender 中的「02 · 迪生大道博物馆弯道」，再切换「03 · 安亭大道」和「11 · 学校主路与南侧组团」。这三处可以分别核对南拐弯道、教学区中轴南缘以及至公楼东南的接线。用「07 · 东部中轴」「08 · 西部中轴」检查两片广场和钟楼的相对位置。实际使用的路段和坐标在 [road_network.json](model/out/road_network.json)，网格对应的依据与局限在 [asset_register.json](model/out/asset_register.json)。

这是一份**风格化复原**，不是官方地图。公开导览、路网、航拍、旧街景、地形和卫星资料的年代、视角与精度不同。主路的连接关系有多项参考，路面宽度、起伏、门窗、绿化、局部支路及新楼轮廓含推定。自检可以发现模型中的断路和穿插，不能保证所有细节与实地一致。若要校正某处，提供路名、朝向和现场照片最有帮助。

[地理与影像来源](model/SOURCES.md) · [署名与使用说明](model/CREDITS.txt) · [字形许可](model/OFL.txt) · [文件校验值](SHA256SUMS.txt)

建筑和道路底图 © OpenStreetMap contributors · ODbL 1.0 · https://www.openstreetmap.org/copyright  
Terrain: produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. Contains modified Copernicus Sentinel data 2026.
