# 萃英山下 · 兰州大学榆中校区 V4

[四季 Blender 工程](V4/assets/萃英山下-四季.blend) · [单文件漫游](V4/榆中漫游.html) · [修改指南](V4/README.md) · [模型和影片下载](https://github.com/chenyu-08042/lzu-yuzhong-campus/releases/tag/v4.0.0)

![同一机位下的安亭大道、东草坪、中心花径与中轴四季景色](V4/previews/四季同机位-速览.jpg)

从东门经过「坚守·奋斗」群雕，穿过至公楼与中心草坪，再沿安亭大道飞向萃英山。校园外景包含 218 组固定部件、16 类植物、24 个漫游地点和一条约 2.73 公里的连续航线。树种各有变色、落叶与覆雪节奏。

## 从这里开始修改

```bash
git clone --depth 1 https://github.com/chenyu-08042/lzu-yuzhong-campus.git
cd lzu-yuzhong-campus
python V4/dev.py
```

打开 <http://127.0.0.1:4173/>，保存 [V4/web](V4/web) 里的改动后刷新。只需 Python 3.9 或更新版本。macOS 或 Linux 上也可用 `python3`，Windows 可用 `py -3`。完成后执行 `python V4/dev.py --export` 更新离线网页。

| 想改什么 | 从哪里开始 |
| --- | --- |
| 直接移动物体、调材质和镜头 | 用 Blender 4.3.2 或兼容版本打开 [萃英山下-四季.blend](V4/assets/萃英山下-四季.blend)，先另存副本。第 1、2300、5040、6900 帧分别是夏、秋、冬、春 |
| 走路快慢、飞行速度和转向 | [app.js](V4/web/app.js) 的 `DEFAULTS`、[movement.js](V4/web/movement.js) 的 `step` 与 [input.js](V4/web/input.js) |
| 页面布局和按键提示 | [index.html](V4/web/index.html)、[style.css](V4/web/style.css) |
| 修改能同步输出到网页和模型的建筑、雕塑、树木及山体 | [模型源码](V4/model) 与 [部件索引](V4/data/场景部件.csv)，按 [构建指南](V4/BUILD.md) 重新生成 |
| 改穿越镜头或配乐 | [相机路径](V4/film/tour.py)、[航线逐帧数据](V4/data/航线.csv)、[乐谱](V4/film/notation.py) |

Blender 内的手工编辑保存在工程文件里。网页和 GLB 从建模代码分别生成，手工编辑不会自动回写到代码中。`python V4/build.py blend` 会重新生成同名工程，运行前请保存好自己的版本。

## 直接游玩

双击 `V4/榆中漫游.html` 就能离线游玩，原来的 [双击打开.html](榆中校区3D漫游/双击打开.html) 也会进入 V4。在 GitHub 文件页选 **Download raw file**，把网页保存到本机后再打开。

- **WASD** 行走，**Shift** 加速。拖动鼠标转头，按 **L** 锁定，**Esc** 释放。
- **V** 切换飞行，**E / Q** 升降。**T** 体验自动穿越，**W** 随时接手。
- **M** 查找地标，**1 / 2 / 3 / 4** 切换春夏秋冬，**I** 查看树种。

[桌面界面](V4/previews/漫游界面.jpg) · [手机界面](V4/previews/手机漫游.jpg) · [地图](V4/previews/校园导览.jpg) · [操作说明](V4/使用说明.txt)

## 按需下载

[春](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v4.0.0-assets/yuzhong-spring.zip) · [夏](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v4.0.0-assets/yuzhong-summer.zip) · [秋](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v4.0.0-assets/yuzhong-autumn.zip) · [冬](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v4.0.0-assets/yuzhong-winter.zip) 各含一份标准 GLB。还可下载 [独立组件](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v4.0.0-assets/yuzhong-components.zip)、[三维模型图鉴](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v4.0.0-assets/yuzhong-catalog.html)、[静态网站](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v4.0.0-assets/yuzhong-static.zip)、[1080p30 影片](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v4.0.0-assets/yuzhong-1080p30.mp4) 和 [影片漫游页](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v4.0.0-assets/yuzhong-cinema.html)。

可选附件单独保存在 [v4.0.0-assets 标签](https://github.com/chenyu-08042/lzu-yuzhong-campus/tree/v4.0.0-assets)，[SHA-256 校验值](V4/downloads.sha256)随源码提供。主分支保留开发文件和可直接使用的工程。上方浅克隆命令会跳过旧历史和独立附件。V3 可在 [原提交](https://github.com/chenyu-08042/lzu-yuzhong-campus/tree/6acf7cdf446777574cc61fe4e0a225dabfb73c3f) 中查看。

## 资料边界

这是基于公开导览图、校景照片、OpenStreetMap、Copernicus DEM 和 Sentinel-2 的艺术重构。没有取得新的高分辨率卫星正射影像。建筑背面、群雕人物、部分道路和树位含推定，不适用于实地导航、测绘或现实飞行。

[资料与取舍](V4/SOURCES.md) · [署名和许可](V4/CREDITS.txt) · [核验记录](V4/核验记录.md)

地图底图 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)。Contains modified Copernicus Sentinel data 2026.
