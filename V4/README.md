# 榆中校区 V4 · 修改指南

[回到首页](../README.md) · [构建和测试](BUILD.md) · [资料与取舍](SOURCES.md) · [分项下载](https://github.com/chenyu-08042/lzu-yuzhong-campus/releases/tag/v4.0.0)

## 用十分钟改一次漫游

以下命令在仓库根目录运行。已内置漫游所需的场景、植被、碰撞、天空、地图、相机和轻量渲染程序，编辑前端只需 Python 3.9 或更新版本。

1. 运行 `python V4/dev.py`，在本机浏览器打开 <http://127.0.0.1:4173/>。如有端口冲突可加 `--port 4174`。
2. 编辑 [web/app.js](web/app.js) 开头的 `DEFAULTS`。例如把 `speed:1` 调为 `speed:0.85`，把 `sense:1` 调为 `sense:0.8`。保存后刷新。浏览器会记住个人偏好，若没看见变化，点设置面板中的「恢复默认」。
3. 在安亭大道测试前进、转向、停步，按 **V** 检查飞行。回终端按 **Ctrl+C** 停止预览。
4. 运行 `python V4/dev.py --export`，将新代码写回 [榆中漫游.html](榆中漫游.html)。直接双击这个文件复查。提交 Git 时同时提交改过的源码和更新后的 HTML。

| 命令 | 用途 |
| --- | --- |
| `python V4/dev.py --check` | 检查已提交的离线网页和源码是否一致 |
| `python V4/dev.py --static` | 将当前源码和内置资源输出到 `V4/work/dist/`，8 个文件可直接放入同一网站目录 |
| `python V4/tests/checkout.py` | 测试本地预览、刷新与离线打包。安装 Node.js 后还会检查碰撞、行走、飞行、自动寻路和镜头接手 |

预览只监听本机回环地址，按路径提供首页和 7 个资源。`dev.py` 从离线页读取已生成的三维数据，几何、植被、寻路网格和航线变化仍需走完整构建流程。

## 按目标查源码

| 目标 | 源文件 | 改完怎么验证 |
| --- | --- | --- |
| 行走和飞行 | [movement.js](web/movement.js) 的 `Pilot.step` 调整速度、加减速和位移，[input.js](web/input.js) 处理鼠标与触屏 | 预览并测试步行与飞行，检查碰墙后还能沿墙滑动 |
| 工具栏、地图界面 | [index.html](web/index.html)、[style.css](web/style.css)、[cartography.js](web/cartography.js) | 保存并刷新，测试键盘及竖屏 |
| 光照与四季 | [shaders.js](web/shaders.js)、[engine.js](web/engine.js)、[fast.cpp](web/fast.cpp) | 编辑着色器可用预览，修改轻量渲染器后在本目录执行 `python build.py wasm web` |
| 建筑、雨棚、食堂与连廊 | [architecture.py](model/architecture.py)、[courtyard.py](model/courtyard.py)、[基础建筑](../Yuzhong-Campus-3D/model/src/landmarks.py) | 在本目录执行 `python build.py scene web glb` |
| 群雕与山体 | [bronze.py](model/bronze.py)、[cast.py](model/cast.py)、[ridge.py](model/ridge.py) | 重建几何后检查东门与萃英山两个视点 |
| 树种、草坪、花坛 | [flora.py](model/flora.py)、[gardens.py](model/gardens.py) | 重建几何并依次切换四季 |
| 地图机位和镜头 | [guide.py](web/guide.py) 的 `SITES`、[tour.py](film/tour.py) | 改机位后执行 `python build.py guide web`。改航线后执行 `python build.py route probe web register` |
| 乐谱、混音和剪辑 | [notation.py](film/notation.py)、[score.py](film/score.py)、[produce.py](film/produce.py) | [准备音符、输出样片及检查成片](BUILD.md) |

`data/` 里的 CSV 是导出的检索表。复用它能找到模型编号与坐标，直接编辑表格不会改变下一次生成的校园。

## 在 Blender 中编辑

用 Blender 4.3.2 或兼容版本打开 [萃英山下-四季.blend](assets/萃英山下-四季.blend)。文件包含 218 组固定部件、实例化植被、已经打包的贴图、25 个固定相机和穿越机相机。用 [部件表](data/场景部件.csv) 查编号。例如 184 是群雕基座，185 至 192 是八个人物。

选中 **00 · 时间与植被 | Seasons**，在物体属性中展开自定义属性。第 1、2300、5040、6900 帧分别是夏、秋、冬、春。关闭「航线自动换季」，拖动「手动季节」可独立调整。切到材质预览观察季节和积雪，关闭「视口简化植物」可查看细枝叶。

先另存自己的副本。重新运行 `python build.py blend` 会生成同名文件。Blender 手工编辑不会同步到程序化模型，需要网页同步更新时应改源模型并重新构建。

## 分件与影片

- [三维模型图鉴](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v4.0.0-assets/yuzhong-catalog.html) 可旋转查看并按需导出模型。可选 43 组地标、场地和 16 类植物。另有 [47 个组件文件](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v4.0.0-assets/yuzhong-components.zip) 和 [组装说明](组件说明.txt)。
- [1080p30 正片](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v4.0.0-assets/yuzhong-1080p30.mp4) 时长约 1 分 57 秒，包含 8 个章节和 17 条地标字幕。下载 [影片漫游页](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v4.0.0-assets/yuzhong-cinema.html) 后，在浏览器打开它，点「选择影片」载入本地 MP4。按 **W** 接手飞行，按 **C** 回到影片。
- [附件校验值](downloads.sha256) 对应发布页的 9 个独立文件。完整渲染流程的测试数据见 [核验记录](核验记录.md)。

## 从至公楼走到萃英山

下载 `榆中漫游.html`，用启用图形加速的浏览器直接打开。电脑上双击单个文件就能用，无需启动本地服务器。手机如在文件预览器里遇到空白页，可以改用浏览器访问已部署的版本。自行部署时将 [静态网页包](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v4.0.0-assets/yuzhong-static.zip) 中的 8 个文件放在同一目录。

![从春花到初雪，同一机位下的安亭大道、东草坪、中心花径和中轴](previews/四季同机位-速览.jpg)

初次进入可以按 **M** 选「安亭大道」，按 **3** 进入秋天，再按 **I** 看身边树木的种类。沿路走到昆仑堂前，按 **4** 看枝干和积雪。地图中输入「后山」或「翠英山」可以找到资料中写作「萃英山」的山坡。按 **Home** 随时回到至公楼。

| 想做什么 | 操作 |
| --- | --- |
| 自由转头 | 拖动画面，或右键 / **L** 锁定鼠标，**Esc** 松开。滚轮变焦，**R** 回正俯仰 |
| 行走和绕障 | **W A S D** 移动，**Shift** 加速。点击附近地面自动寻路，移动键可接管 |
| 飞到树冠上方 | 按 **V** 切换飞行。**E** 上升，**Q** 下降。再按 **V** 就近落地 |
| 一键穿越 | **T** 从东门出发，空格暂停，左右键前后跳 5 秒，**W** 接手飞行 |
| 拍照和切季节 | **1 / 2 / 3 / 4** 对应春、夏、秋、冬，**P** 保存无界面照片，**H** 隐藏界面 |
| 触屏控制 | 左摇杆移动，右手滑动转头，双指捏合调整视角。点小地图找地标 |

右上角可调灵敏度、反转上下、步速、视角和画质。浏览器不支持硬件加速时会尝试轻量绘制，运动中暂降分辨率。建筑按外景建模，室内和部分围合场地不开放。

[桌面界面](previews/漫游界面.jpg)　·　[手机界面](previews/手机漫游.jpg)　·　[24 处地标](previews/校园导览.jpg)　·　[全部按键与编辑说明](使用说明.txt)

## 外景与依据

- **建筑与雕塑**　至公楼钟盘、拱窗和玻璃中庭，昆仑堂柱廊和台阶，博物馆转角，天山堂入门雨棚，食堂与连桥，田径场看台和体育馆校车均有独立几何。「坚守·奋斗」群雕的台座和八个人物可分别选中编辑。
- **四季植被**　[植物名录](data/植物名录.csv) 和 [植被布点](data/植被布点.csv) 记录 24,904 个模型布点，含草丛、花带、绿篱与落叶。秋天区分银杏的金黄、槭树的橙红和国槐的黄绿。剔除山坡与字林分区后，4,093 株乔木中有 3,572 株会落叶。云杉、圆柏等保留冠形并覆雪。
- **萃英山**　沿西侧地形绘制冲沟、坡面林带、“兰大”植被字与登高步道。冬季保留林带轮廓。地势以原工程约 30 米采样的高程资料为基础。
- **资料局限**　沿用 V3 的 OpenStreetMap 底图、Copernicus DEM 和 Sentinel-2 判读，新增公开照片与 9,600 × 6,000 像素的学生导览示意图。此次没有取得新的高分辨率卫星正射图。建筑背面、楼高、人物、树位、花坛和部分道路均有推定。场景只供观赏与创作，不适合实地导航、测绘、施工或现实飞行。

查找每组建筑和地形的依据可用 [场景部件表](data/场景部件.csv)。[机位表](data/机位.csv) 和 [道路中心线](data/道路中心线.json) 使用模型局部坐标，单位为米。完整引用见 [资料与取舍](SOURCES.md) 和 [署名](CREDITS.txt)。网页与交付文件的复查结果见 [核验记录](核验记录.md)。

地图底图 © OpenStreetMap contributors，依据 [ODbL 1.0](https://www.openstreetmap.org/copyright) 使用。Contains modified Copernicus Sentinel data 2026.
