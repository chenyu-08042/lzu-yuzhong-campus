# 修改与重建榆中校区 V5

快速修改网页只需 Python 标准库。独立编辑已有的场景只需 Blender。要让改动同步进入四季模型、漫游和影片，请从模型生成程序重建。

## 先选一个入口

1. **只改步速、鼠标或界面**。在 `V5` 目录运行 `python dev.py`，打开终端打印的本机地址。修改 `web/input.js`、`web/movement.js`、`web/app.js` 或 `web/style.css` 后刷新。`python dev.py --export` 将修改写入 `榆中漫游.html`，`python dev.py --static` 另存静态网站，`python dev.py --check` 检查离线页与源码是否一致。可用 Python 3.9 及以上版本。这个入口直接从已有网页读取压缩好的模型、WebAssembly、地图和相机数据。
2. **手工修改场景**。在 Blender 4.3.2 打开 `assets/萃英山下-四季.blend` 后先另存副本。见[操作指南](使用说明.txt)。自动构建会重写同名产物。手工编辑过的 .blend 不会反向生成建模脚本。
3. **统一修改学校模型**。保留 `V5` 与 `Yuzhong-Campus-3D` 两个同级目录。后者提供道路和建筑轮廓、局部地形、字形、原有材质及编号等输入。V5 从已核对的 V4 发展而来，不需要先构建一遍 V4。与 V4 比较时另读其存档场景和地表。

## 本机构建环境

在 Linux x86-64 上验证，使用 Python 3.12、GCC 14.2、Embree 4、Node.js 24、Blender 4.3.2、FFmpeg 7 与 FFprobe。C++ 需要 C++17、OpenMP、[Embree 4](https://github.com/RenderKit/embree) 头文件和运行库。网页轻量绘制器由 Python 依赖中的 Zig 0.13 编译。影片还需 libx264、AAC、libsndfile 和中文字体。Windows 可使用 WSL 中的 Linux 工具。大型任务建议预留 16 GB 内存和至少 10 GB 空闲磁盘。只改网页无需安装这些工具。

```bash
cd V5
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python build.py --list
```

若 Embree 安装在自定义目录，可以指定头文件与链接参数。系统路径已可用时省略。

```bash
export EMBREE_INCLUDE=/opt/embree/include
export EMBREE_LINK="-L/opt/embree/lib -Wl,-rpath,/opt/embree/lib -lembree4"
```

`BLENDER` 和 `CXX` 分别覆盖 Blender 与 C++ 编译器的路径。渲染器针对当前 CPU 编译，换机器后请重新执行 `python build.py native`。脚本从当前文件所在的 V5 目录读取输入。下文的工作目录均为 V5。

## 常用目标

| 要做的事 | 命令 | 主要产物 |
| --- | --- | --- |
| 重新构建默认集合 | `python build.py` | 漫游、GLB、Blender、组件、数据表和字幕 |
| 网页与静态站点 | `python build.py web` | `榆中漫游.html` 和 `work/dist/` 的 8 个文件 |
| 步行线路与三维模型 | `python build.py clearance corridors` | 用原始三维场景独立检查 47 条导览和 2,695 组地点导航，覆盖脚下支撑、身体净空及眼前枝叶 |
| 树干与地面贴合 | `python build.py roots` | 以实际三角面检查乔木与花灌木的布点，排除散落叶片和草坪草 |
| 整校通用模型 | `python build.py glb` | `assets/榆中校区-季节.glb`，每季一个 |
| Blender 工程 | `python build.py blend` | 自带贴图、季节控制器和镜头的 .blend，保存后自动复开 |
| Blender 侧栏自检 | `python build.py sidebar` | 在内存中注册可选插件，验证机位、季相、部件和布点后卸载。不会保存工程或安装插件 |
| 地标与植物 | `python build.py parts` | `work/components/` 中 53 个地标文件、4 份季节样本和装配表 |
| 可拆分图鉴 | `python build.py catalog` | `模型图鉴.html`，内嵌 57 个组合，支持 353 项单独导出 |
| 资料表和字幕 | `python build.py register titles` | `data/` 的地标字幕、场景部件、名录、布点、道路、机位与航线表 |
| 兼容 GPU 实例化的引擎 | `python build.py glb-gpu` | 可选的 `work/gpu/`，需支持 EXT_mesh_gpu_instancing |
| 四季插图 | `python build.py stills trees` | 40 幅 3840 × 2160 画面、四季画册、同机位总图和八种乔木图鉴 |
| 版本比较 | `python build.py profiles compare` | 47 条步行与高程剖面，15 张局部平面图，36 组成对 1080p 画面，对比页和 11 张图版 |
| 补拍手册 | `python build.py field` | 九个行人视角、六张底图、指南针与离线记录 |
| 场地放样 | `python build.py court` | 由底图和场地参数生成 `data/闻欣堂放样.json` 与 `previews/闻欣堂比例图.html` |
| 实景机位和离线首页 | `python build.py reference walkshots launcher` | 25 个视频取景、32 个雪后地面机位以及相对路径不同的两份首页。完整链接需要下文的所有媒体 |

构建器会重新执行点名的目标，已生成的依赖默认复用。它不会根据源码时间自动判断过期。以下命令应在同一次调用里指定，才能让依赖变化传递到后续目标。

```bash
# 改建筑、地面、道路或植物后，同时刷新导航、网页和导出
python build.py scene web glb blend parts register catalog profiles court field
# 改 WebAssembly 绘制器后
python build.py wasm web
# 改航线和节奏后
python build.py route probe web glb blend register titles music score
# 新目录中从头构建，包括所有默认依赖和图鉴
python build.py --fresh web glb blend parts register catalog titles
```

网页加载图和实景机位小图已随源码保存。更新视频对位缩略图时，运行 `python build.py reference`，接着执行 `python film/observations.py --cards` 和 `python build.py web`。重做封面用 `RENDER_COVER=1 python build.py thumbs web`。修改模型后，已有的影片、截图与版本比较需要各自重做，不能只刷新网页。

### 修改哪一个文件

| 内容 | 源码 |
| --- | --- |
| 位置与高程 | `model/ridge.py`、`model/earthworks.py`、`model/sitebase/` |
| 校门和两处花坛 | `model/east_gate*.py`、`model/arrival_garden.py` |
| 建筑入口和路面连接 | `model/teaching*.py`、`model/wenxin.py`、`model/library_steps.py` |
| 菊园与教工宿舍 | `model/dorm_winter.py`、`model/faculty_lane.py`、`model/field_streets.py`、`model/winter_road.py` |
| 闻欣堂与球场 | `model/wenxin_hall.py`、`model/wenxin_sides.py`、`model/court_plan.py`、`gallery/court.js` |
| 教学区实拍细节 | `model/lecture_detail.py`、`model/qin_detail.py`、`model/parked_car.py` |
| 地面机位及照片对照 | `data/雪后走访.json`、`film/walk_views.py`、`web/reference.js`、`gallery/match.js` |
| 校外道路、街景与地貌 | `model/outskirts*.py` |
| 植物样本和分布 | `model/flora.py`、`model/lawns.py`、`model/gardens.py` |
| 碰撞、步行地面和路线 | `web/nav.cpp`、`web/motion.py`、`web/routing.py`、`web/guide.py`、`web/movement.js` |
| 画质与性能 | `web/package.py`、`web/engine.js`、`web/shaders.js`、`web/fast.cpp`、`web/software.js` |
| 影片 | `film/tour.py`、`film/rhythm.py`、`film/story.json`、`film/score.py`、`film/chapters.py` |
| Blender 榆中侧栏 | `tools/cuiying_v5.py`，按场景的控制器名称、固定机位前缀、物体「编号」和网格 PlantID 检索 |
| 图鉴和离线页面 | `web/inspect/`、`web/cinema/`、`gallery/` |

表格与 Blender 以米为单位，轴向是东、北、上。地理原点约在 104.1535302°E、35.9434881°N，高度基准约 1,739 米。glTF 为东、上、负北。`data/航线.csv` 与 Blender 从第 1 帧开始，秒数为 (帧号 − 1) / 60。旋转是相机局部到世界的四元数 x、y、z、w，局部 −Z 为前。标准 glTF 动画保留相机位姿，变焦取自航线表、Blender 或网页。

若改组数、树种或轨迹长度，请同时更新 `model/component_ids.json`、装配表映射和测试中相应的预期值。场景总三角面数与导出面数会因退化面清理略有不同。

## V4 比较输入与音源

- 完整重建包已带 `V5/baseline/v4.bin`、`V5/baseline/v4-walk.pack` 及 `V5/work/bank/` 的 142 个 CC0 音符。分项下载时，将配套输入解压到工程顶层，合并同名 V5 目录即可。
- Git 主分支只维护 V5 和共用建模输入。若要重新制作版本对照，下载 [对照数据和音源](https://raw.githubusercontent.com/chenyu-08042/lzu-yuzhong-campus/v5.1.0-assets/yuzhong-rebuild.zip)，合并同名 V5 目录。也可以从 [V4 标签](https://github.com/chenyu-08042/lzu-yuzhong-campus/tree/v4.0.0) 单独重建，设置 `V4_WORLD`、`V4_WALK` 指向 V4 的场景和步行层。两次对照渲染用同一套光照、天气和相机。
- Git 中不存放采样库缓存。可使用配套输入，或运行 `python film/bank.py --fetch` 获取指定提交的 VSCO-2-CE 选段。已有本地库可将 `--fetch` 换为其根目录。配乐以外的目标不依赖音源。
- 对位点和机位结果存于 `data/对位/`。自行处理拥有使用权的参考视频时，`tools/` 中的可选工具还需要 OpenCV 和 PyAV。构建和游玩均不需要提供视频。

## 渲染四季影片

```bash
python build.py music score
python build.py render
python build.py mux exhibit cinema timeline
```

1. `music` 合成 48 kHz 立体声、风声和分轨，`score` 生成独立的 24 位 FLAC 配乐。
2. `render` 先做相机扫掠与遮挡检查，再以 2560 × 1440、60 fps、每像素 6 个主样本生成 5,760 帧。每 120 帧保存一段，共 48 段。每次从相邻段重放必要的采样历史。中断后重复原命令即可继续。可用 `python film/produce.py check` 查看断点。
3. `mux` 将分段拼入 `work/` 下的内部母版，加入配乐、9 个章节和 19 条可关闭的地标字幕。`exhibit` 从同一批画面合成四季题签和片尾，输出唯一的正片 `assets/萃英山下-四季篇章-1080p60.mp4`。
4. `cinema` 生成离线影片漫游，按播放时间与每秒 60 个机位联动。`timeline` 导出穿越航线与逐段画面表。详见[操作指南](web/cinema/说明.txt)。

四核 CPU 上完整渲染可能需要十几小时以上。可按需设置 `EMBREE_THREADS`、`ENCODE_THREADS`、`GALLERY_THREADS`、`PAIR_THREADS` 和 `SPECIMEN_THREADS`。若 `work/master/signature.txt` 存在，构建器保护当前场景。改变几何、渲染代码或相机前，建议先完整归档当前工作目录或在新的解压目录中开始，避免混用两条航线的片段。

## 验证与打包

`film/plan.cpp` 从 `work/world.bin` 对场景做水平剖切，`film/plans.py` 根据各入口平台和路线的高度设置切面，叠加建筑轮廓、树冠与灌木符号。修改剖切器后用 `python build.py plan profiles`，只改图的界面可用 `python film/profiles.py quick` 复用缓存。

需要复核源码包时，先生成 `scene route ground guide`，再执行 `python tests/rebuild.py`。脚本将建模输入复制到空临时目录，重建地形、建筑、植被、飞行与导航，逐项比对场景文件、数值数组、地面机位和 47 条导览。它会单独使用临时磁盘，原项目的影片检查点不受影响。

调整沿线步行时，`web/itinerary.js` 负责进度、定位和转向，改完可用 `dev.py` 预览。更改 `web/itineraries.cjs` 里的路线或底层寻路数据后，请重新生成网页和剖面，再检查 47 条路线。跨区路线依次经过指定站位，主干道读取建模时生成的 `work/road_network.json`，`register` 会将副本保存到 `data/道路中心线.json`，局部路线使用站位表中的通路。`#trail=walk-25-1,5.25` 表示从秦岭堂主阶这条路线的第 5.25 米进入，距离按水平折线计算。

修改 `web/nav.cpp` 中的碰撞判断或 `web/routing.py` 中的道路权重后，把下面第一条命令改成 `python build.py ground guide web profiles field`。主干道沿建模中心线检查，不能通过降低净空阈值或改动剖面采样线来隐藏障碍。碰撞层更新后，若站位移到附近的空地，请同时执行 `python build.py finish glb blend register sidebar`，将地图站位同步到固定相机和机位表。只改界面时可跳过三维射线检查。

```bash
python build.py web profiles field court
node tests/graded.cjs --matrix
python build.py clearance corridors
node tests/itineraries.cjs
python tests/itineraries.py
python tests/profiles.py
python tests/field.py
python tests/court_plan.py
python tests/views.py
python tests/reference.py
```

实拍资料有两类站位。雪后走访机位放在 `data/雪后走访.json` 中。字段 `xy` 是平面位置，`target` 是空间目标，`hfov` 是水平视角。按 `FIELD-01` 至 `FIELD-32` 排列。执行 `python build.py guide web register glb blend walkshots launcher` 可用新机位更新三维模型与入口页。网页对照功能在本机读取指定照片，测试使用程序生成的棋盘格。构建包只收录模型视角和数值。

补拍站位放在 `gallery/field.json`，以米为单位记录相机平面位置和三维目标。`film/field.py` 通过 `web/guide.py` 读取漫游层的净空和眼高，按模型北向计算方位。缓存按几何、渲染器、视角和采样的摘要复用，改文本或界面时只需重新运行 `python build.py field`。

详细步骤见[核验记录](核验记录.md)。只检查从 Git 得到的可编辑工程时，执行 `python -S dev.py --check` 和 `python tests/checkout.py`。以下命令用于已生成所有目标的发布工作区，可按需单独选项。

```bash
python film/screens.py
python bundle.py site assets kits source
python tests/release.py base
python bundle.py comparison gallery collection inventory
python tests/release.py final
```

工程包和完整包的目录结构可直接用于重建。`bundle.py source` 需要前述 V4 场景、步行包和音符库。`collection` 还需要完整发布用的界面截图、图鉴、影片和预览。`film/screens.py` 读取浏览器测试输出、同机位对照与画册来制作仓库用图，需先跑核验记录里的桌面、触屏、图鉴、机位、沿线步行、轻量绘制和影片漫游测试。各包写入后逐文件解压并核对 SHA-256。除静态网站外，解压到各自顶层后还可运行 `sha256sum -c SHA256SUMS.txt`。静态网站只包含八个可直接部署的文件。

完整包解压后，`打开校园.html` 与 `V5` 同级。若只保留 V5 目录，请打开该目录内的同名首页。中间渲染文件只保存在工作缓存中。第三方资料与使用范围见 [SOURCES.md](SOURCES.md) 和 [CREDITS.txt](CREDITS.txt)。

## 分开交付与离线合并

`tools/compact.py` 只在本机整理分项下载，每个文件小于 100 MiB。输出位于 `work/publish/`。顶层有开始页、漫游和一支正片。脚本会校验每份输入和两个 ZIP 的拼合结果。完整构建并运行 `bundle.py` 后，使用以下命令。

```bash
python tools/compact.py core models comparison album extras assemble
python tests/restore.py all
python tests/shelf.py
```

打开 `00 从这里开始.html` 可直接选择作品或还原 ZIP。只想编辑 Blender 时，解压「01 模型与源码」下的 `榆中校区_三维模型与展示工程.zip`。若要还原可离线重建的源码包，另选「04 重建与校验」中的 `重建输入与音符库.zip` 和根目录 `榆中漫游.html`。
