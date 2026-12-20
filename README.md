# 萃英山下 · 兰州大学榆中校区 V5

[下载离线漫游](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v5.1.0/V5/榆中漫游.html)　·　[下载 Blender 工程](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v5.1.0/V5/assets/萃英山下-四季.blend)　·　[同机位对照](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v5.1.0-assets/yuzhong-pairs.html)　·　[V5 资源下载](https://github.com/chenyu-08042/lzu-yuzhong-campus/releases/tag/v5.1.0)

![从东门、天山堂、秦岭堂、贺兰堂到山城远景，九处浏览器内实机画面](V5/previews/九处实机检查.jpg)

本次更新沿 32 个雪后实拍视角重建了菊园公寓门前、隆基大道西段、闻欣堂与两侧场地、天山堂和贺兰堂之间的庭院、秦岭堂入口及砖拱。按 **J** 选「出菊园，沿隆基大道到闻欣堂」，从宿舍走到门台。按 **C** 选 `FIELD-02` 看老教工宿舍，选 `FIELD-04` 看闻欣堂柱廊，选 `FIELD-28` 看砖拱。固定机位里的「对照」可以在浏览器中叠加本机照片。

![从菊园到秦岭堂，十二个雪后实景机位的模型画面](V5/previews/雪后走访.jpg)

[闻欣堂比例图](V5/previews/闻欣堂比例图.html)　·　[放样数据](V5/data/闻欣堂放样.json)　·　[地面机位](V5/data/雪后走访.json)　·　[建模依据](V5/SOURCES.md)

从东门进入校园，绕过校徽花坛，走到至公楼。沿安亭大道往西，可以从路缘走上秦岭堂的两段台阶，在门廊下看对街的天山堂。继续向山脚、山腰和山顶走，回头就能看到校园里一层层升高的台地。

## 打开项目

- **直接漫游**　下载 `V5/榆中漫游.html` 后在浏览器中打开。网页内嵌场景和地图，可断网使用。GitHub 文件页若显示文件过大，请点 **Download raw file**。克隆仓库后也可用[双击打开](榆中校区3D漫游/双击打开.html)。
- **修改模型**　用 Blender 4.3.2 打开 [萃英山下-四季.blend](V5/assets/萃英山下-四季.blend)。自定义属性中可切换四季、简化视口植被。贴图已打包，内含 114 个固定机位和连续穿越相机。
- **选中对象**　可选用 [Blender 榆中侧栏](V5/tools/cuiying_v5.py)。切换四季、搜索楼名和镜号，或按植被表序号直接选中一株树的布点。安装方法见[操作说明](V5/README.md#在-blender-里定位)。
- **修改源码**　先浅克隆主分支。主分支保留 V5 与共用建模输入。配套模型、正片和画册放在资源标签中。V4 可以从原有发布页单独取回。

```bash
git clone --depth 1 https://github.com/chenyu-08042/lzu-yuzhong-campus.git
cd lzu-yuzhong-campus/V5
python dev.py --check
python dev.py
```

在浏览器打开终端打印的本机地址。改动 `web/` 里的界面或操作脚本后刷新，确认满意再运行 `python dev.py --export` 输出新的单文件网页。这个流程只需要 Python 3.9 及以上版本。

| 想改什么 | 从哪里入手 |
| --- | --- |
| 鼠标、步速、摇杆、点击步行 | [输入](V5/web/input.js)、[移动和碰撞](V5/web/movement.js)、[漫游主程序](V5/web/app.js) |
| 步行路线与剖面 | [路线生成](V5/web/itineraries.cjs)、[沿线步行操作](V5/web/itinerary.js)、[剖面图](V5/gallery/terrain.js) |
| 楼门、花坛与地形 | [建模源码](V5/model)、[部件索引](V5/data/场景部件.csv)、[高程设计](V5/地形设计.md) |
| 闻欣堂和运动场 | [门廊](V5/model/wenxin_hall.py)、[两侧场地](V5/model/wenxin_sides.py)、[平面标注](V5/model/court_plan.py) |
| 隆基大道与教学区细节 | [教工宿舍](V5/model/faculty_lane.py)、[天山堂与贺兰堂](V5/model/lecture_detail.py)、[秦岭堂](V5/model/qin_detail.py) |
| 实拍对照 | [相机表](V5/data/机位.csv)、[模型参考视角](V5/film/walk_views.py)、[照片比较](V5/web/reference.js) |
| 树木和季相 | [植物生成](V5/model/flora.py)、[16 类植物名录](V5/data/植物名录.csv)、[布点](V5/data/植被布点.csv) |
| 飞行路线、速度与季节 | [镜头](V5/film/tour.py)、[变速](V5/film/rhythm.py)、[章节与提示](V5/film/story.json)、[逐帧相机表](V5/data/航线.csv) |
| 重新生成网页、GLB 与 Blender | [构建说明](V5/BUILD.md)和[验证步骤](V5/核验记录.md) |

Blender 里的手工修改请另存副本。要同时改变漫游、碰撞和导出模型，请修改对应的生成程序后重建。`Yuzhong-Campus-3D/model` 提供历版共用的基础数据，需与 `V5` 保持同级。

## 走一条有起伏的路线

![安亭大道，秋季漫游中的树种标记与萃英山](V5/previews/漫游界面.jpg)

按 M 打开地图，选择东门。切到「步行」，搜索西区坡道，先看路线的距离、净高差、累计爬升和下降。途中按 WASD 即可接管，拖动画面转头。V 切换飞行，E 升、Q 降。按 1 至 4 选择春、夏、秋、冬，I 查看附近的树种。按 T 体验 96 秒四季航线，C 打开实景机位，包含 32 个雪后地面视角和 25 个视频视角。

要细看台阶，在漫游里按 **J** 或点地图右上方的「沿线走」，选「秦岭堂 · 走台阶」。拖动高程曲线选起点，空格启停，B 原地转身。按 Esc 退出路线，或用摇杆、移动键直接接管。从剖面网页里的「从这里进入漫游」也可以跳到相同的三维位置。楼前和场地另有 15 张平面详图，右下角可导出选定站位的 PNG。

[秦岭堂平台与侧坡](V5/previews/入口剖面.jpg)　·　[沿线步行](V5/previews/沿线步行.jpg)　·　[手机界面](V5/previews/手机漫游.jpg)　·　[校园导览与爬升](V5/previews/校园导览.jpg)　·　[完整操作说明](V5/使用说明.txt)　·　[47 条步行与道路剖面](V5/previews/地形与步行剖面.html)　·　[数值表](V5/previews/步行剖面表.csv)

想现场找角度时可下载[九处实景补拍手册](V5/previews/实景补拍手册.html)。前三处在闻欣堂门前和两侧场地。选择手机照片后可在本机拖动对照、标记已拍、导出记录，页面不会发送照片。

## V5 更新了什么

[东门与花坛](V5/东门依据.md)　·　[闻欣堂附近的场地](V5/闻欣堂依据.md)　·　[教学楼门厅与台阶](V5/教学楼依据.md)　·　[山脚与校外](V5/校外依据.md)　·　[实景机位辨认](V5/视频辨位.md)

新版本为道路设置局部纵坡和横坡，建筑、运动场接入不同高度的台地。漫游中的步行高度、自动寻路和小地图使用同一份地表。校门、三座教学楼和周边场地可以在 36 组同机位画面中与 V4 比较。

![校徽花坛、校名墙与门内视角，左侧 V4，右侧 V5](V5/previews/东门版本对照.jpg)

这是校园外景的艺术重构。闻欣堂西侧一副露天羽网、东侧围网内的匹克球场已由拍摄者确认。东侧暂按四片布置，实际片数、线位和门厅尺寸仍有不确定性。影像拍摄日期以可核实的信息为准。个人参考照片、视频和截帧不随模型发布。实际通行与设施情况请以学校和现场信息为准。

## 按需下载

| 资源 | 内容 |
| --- | --- |
| 四季 GLB | [春](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v5.1.0-assets/yuzhong-spring.zip) · [夏](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v5.1.0-assets/yuzhong-summer.zip) · [秋](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v5.1.0-assets/yuzhong-autumn.zip) · [冬](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v5.1.0-assets/yuzhong-winter.zip)，任选一季解压导入 |
| 可拆分模型 | [模型图鉴](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v5.1.0-assets/yuzhong-catalog.html) · [57 份组件](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v5.1.0-assets/yuzhong-components.zip) · [装配和导出说明](V5/组件说明.txt) |
| 影片和接手飞行 | [1080p60 影片](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v5.1.0-assets/yuzhong-1080p60.mp4) · [影片漫游](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v5.1.0-assets/yuzhong-cinema.html)。两个文件均下载后，在页面里选择影片，按 W 接管，C 返回 |
| 画册 | [四季同机位](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v5.1.0/V5/previews/四季同机位-速览.jpg) · [40 幅校景浏览页](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v5.1.0-assets/yuzhong-album.html) |
| 部署和重建 | [静态网页](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v5.1.0-assets/yuzhong-static.zip) · [音源与对照输入](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v5.1.0-assets/yuzhong-rebuild.zip) |

[资源校验值](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v5.1.0-assets/SHA256SUMS.txt)　·　[V4 发布页](https://github.com/chenyu-08042/lzu-yuzhong-campus/releases/tag/v4.0.0)　·　[原始 V3](https://github.com/chenyu-08042/lzu-yuzhong-campus/tree/6acf7cdf446777574cc61fe4e0a225dabfb73c3f)

[参考资料](V5/SOURCES.md)　·　[署名与许可](V5/CREDITS.txt)　·　© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)　·　Copernicus DEM　·　Contains modified Copernicus Sentinel data 2026.
