# 从源码重建榆中校区 V4

直接游玩可用单文件网页。编辑场景可打开 Blender 工程。本页用于重建模型、导出引擎文件、改动漫游和重新渲染影片。

## 从 Git 开始

只改浏览器端时，在仓库根目录执行 `python V4/dev.py`，保存更改后刷新本机浏览器。执行 `python V4/dev.py --export` 更新离线网页，`python V4/dev.py --static` 生成部署目录，`python V4/tests/checkout.py` 验证发布页面与交互。这个流程只需 Python 3.9 或更新版本，移动自动测试另用 Node.js。

轻量预览会读取现成的 `V4/榆中漫游.html`。仅有单独的重建源码包时，先把同版本网页放到这个位置，或按下面的步骤完整生成一次。配乐所用的 CC0 单音不在 Git 主分支中，制作配乐和影片前需按「影片和配乐」准备它们。

改模型前请先把 Blender 里的手工编辑另存到单独文件。若使用有成片缓存的老工作区，推荐用 `git worktree add -b campus-edit ../campus-edit HEAD` 创建干净工作副本进行几何重建。

## 解压与环境

保留同级的 `V4` 和 `Yuzhong-Campus-3D` 两个目录。V4 读取原工程的道路、底面、局部地形、字形、归档编号与部分建模程序。重建所需的 V3 输入已经收进工程包。命令在 `V4` 内执行。

本次验证环境为 Linux x86-64、Python 3.12、GCC 14.2、Embree 4.3.3、Node.js 24、Blender 4.3.2、FFmpeg 7.1.5。影片同时用到 FFprobe、libx264 和 AAC。Python 环境包含 Zig 0.13.0，负责把轻量绘制程序编译成 WebAssembly。C++ 目标需要 C++17、OpenMP、[Embree 4](https://github.com/RenderKit/embree) 的头文件和动态库。音频读取使用 libsndfile。各目标按需调用工具，单独构建网页无需 Blender。

```bash
cd V4
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python build.py --list
```

如果 Embree 不在系统默认路径，设置头文件父目录和链接参数。例如安装在 `/opt/embree` 时，可使用下列环境变量。使用系统开发包时通常无需设置。

```bash
export EMBREE_INCLUDE=/opt/embree/include
export EMBREE_LINK="-L/opt/embree/lib -Wl,-rpath,/opt/embree/lib -lembree4"
```

可通过 `BLENDER` 和 `CXX` 指定可执行文件。渲染器按本机 CPU 指令集编译，换机器后应重新执行 `python build.py native`。渲染和编译脚本面向 Linux。Windows 可以使用装有 Linux 版工具的 WSL 环境。已经导出的 GLB 和 Blender 文件可以在其他系统直接打开。

## 常用构建

| 目标 | 命令 | 产物 |
| --- | --- | --- |
| 网页、四季 3D、组件、清单和字幕 | `python build.py` | 下面各项的合计，不自动启动长时间影片渲染 |
| 漫游 | `python build.py web` | `榆中漫游.html` 及 `work/dist/` |
| 四个标准模型 | `python build.py glb` | `assets/榆中校区-季节.glb` |
| Blender 工程 | `python build.py blend` | `assets/萃英山下-四季.blend`，保存后自动复开 |
| 地标与植物 | `python build.py parts` | `work/components/`，43 个场景组件和四份植物样本，另有装配表 |
| 可交互的模型图鉴 | `python build.py catalog` | `模型图鉴.html`，内嵌上述 47 个组件文件，可独立导出 332 个部件与植物样本 |
| 数据表和字幕 | `python build.py register titles` | `data/` 内的布点、部件、机位、航线、道路与 17 条地标提示 |
| GPU 实例变体 | `python build.py glb-gpu` | 可选 `work/gpu/`，需要引擎支持 EXT_mesh_gpu_instancing |
| 4K 画册 | `python build.py stills` | `previews/4K/`、可离线使用的四季画册和同机位总图 |

没有输入参数时不生成电影、配乐、模型图鉴和 4K 画册。构建所需的空间取决于目标。包含电影缓存时建议至少预留 10 GB，Blender 和完整植被高细节渲染建议使用 16 GB 以上内存。高质量光线追踪在四核 CPU 上可能需要十几小时以上。可随时只构建网页、GLB 或样片。

显式指定的目标会执行，已存在的依赖产物默认复用。修改几何后可用 `python build.py scene web glb blend parts register`，修改着色器后用 `python build.py native web glb blend`，只改网页脚本则用 `python build.py web`。全量重建可加 `--fresh`。加载屏使用随附的 `web/cover.webp`，希望从当前模型新渲染加载图时可用 `RENDER_COVER=1 python build.py thumbs web`。

若 `work/master/signature.txt` 已存在，程序默认保护用于影片的几何。将旧的 `work/master` 整个目录连同对应场景归档，或使用新的解压目录继续。不要把不同场景、镜头或采样设置的片段混在一起。更改模型物体数量后，也应相应更新部件表映射及用于交付验证的面数、编号断言。

## 影片和配乐

```bash
python build.py music score
python build.py screen
python build.py render
python build.py mux light
```

1. `music` 生成 48 kHz 立体声混音及分轨。`score` 保存纯器乐 FLAC。工程包的 `work/bank` 已带选取并校准好的 142 个独立 CC0 音符。如从不含缓存的源码检出，可以运行 `python film/bank.py /本地路径/VSCO-2-CE`。也可以用 `python film/bank.py --fetch` 按固定提交获取。出处见 `film/VSCO-CC0.txt` 和 `film/orchestra.txt`。
2. `screen` 是可选的 960 × 540、30 帧样片。它把同一条航线直接按低采样渲染，供检查节奏和镜头。制作最终两个版本时可以跳过。
3. `render` 先检查航线。然后以 2,560 × 1,440、60 帧每秒、每像素 6 个主样本渲染 7,022 帧。每 120 帧保存一段，末段 62 帧。各段先重算前 5 帧的历史样本，保留跨段的运动模糊与时间抗锯齿。中断后重新运行同一条命令即可。查看进度用 `python film/produce.py check`。帧段从 0 编号。
4. `mux` 核对帧数后，无损拼接已编码的图像流并加入立体声。`light` 从完整视频中取偶数帧，按 1080p30 两遍编码，音频取自原混音。两个文件都在 `assets/`。两个 MP4 含 8 个可跳转的章节和 17 条默认关闭的中文地标字幕。播放器不支持内嵌字幕时，可以手动加载 `data/地标字幕.srt`。
5. 影片路径使用 `film/tour.py`。主渲染线程数可设 `EMBREE_THREADS`，轻量版编码线程数用 `ENCODE_THREADS`，画册用 `GALLERY_THREADS`。画册的总览文字需要支持简体中文的字体，默认用 fontconfig 查找 Noto Serif CJK SC。也可把 `CAMPUS_FONT` 设为字体文件的完整路径。24 个镜头会按各自的参数校验和续算。

### 影片与漫游联动

完成 `web` 与 `light` 后运行 `python build.py cinema`，生成 `影片漫游.html`。保留旁边的 `assets/萃英山下-四季穿越-1080p30.mp4`。页面在普通漫游版的基础上加入了逐帧航线和本地播放器。章节缩略图从 1080p 影片截取。若已完成画册，则使用东草坪的秋景作封面，否则沿用网页封面。也可用 `python web/cinema/pack.py proof` 生成 `previews/试映漫游.html` 与同目录下的全程样片联动。

播放器优先用 `requestVideoFrameCallback` 的时间戳对齐画面。浏览器没有这项接口时，按播放时间取最近的已显示帧。1080p 影片每帧对应原航线的一个偶数索引，起点为 0。选择本片的 1440p 版本后使用每秒 60 个位置。接手时保持原有镜头，随后恢复用户视角。影片在进入漫游时暂停，回到影片时仍停留在原处。

### 配套插图

- 有试映版时，可在渲染中运行 `python tests/sequence.py`。脚本只读已完成的片段，检查帧数与时间戳，在 `previews/正片时间轴.jpg` 中用正片的彩色截帧替换试映占位。全部 59 段完成后再运行一次，生成完整时间轴。存在试映版时，对照同一时间点两次渲染的 RGB 平均绝对差和相关系数，结果保存在 `work/sequence/comparisons.json`。没有试映版时，等所有正片片段生成后即可制作彩色时间轴。
- 完成 `web` 和 `mux` 后运行 `python film/flightbook.py`，从正片提取 12 帧，与航线、局部高度和小地图合成 `previews/穿越航线.jpg`。在计算正片时，另有样片的情况下可以先用 `python film/flightbook.py proof` 检查版面。使用 `python film/proof.py excerpt` 可从前五段样片中截取 40 秒夏入秋预览。用 `python film/proof.py snow` 可截取第 64 至 80 秒的初雪段。
- 完成 `parts` 和 `register` 后，运行下面两条命令生成 `previews/乔木四季图鉴.jpg`。脚本在 Blender 内重新导入四季样本 GLB，以相同方向与光照呈现八个原型。棚拍时按表面颜色补光，树冠轮廓与透明遮罩保留。各列为方便比较树形分别缩放，同一列的缩放固定。

```bash
blender -b -t 1 --factory-startup --python-exit-code 7 --python model/specimens.py
python film/trees.py
```

## 资源和坐标

- `model/` 保留地形、楼宇、雕塑、运动场、庭院、植物和材质生成器。`film/prepare.py` 将它们写入共用几何缓存。固定网格原始汇总 1,262,946 个三角形，标准资产导出时再清理 9 个重复面。校园静态部件共 218 组。
- `web/` 含 WebGL 2 主绘制、WebAssembly 后备绘制、移动与视角控制、地图、季相和音效。`work/dist/` 的 8 个文件一同放在静态站点根目录。保留文件名，按二进制原样提供 `.pack`，不要给它们手工指定 `Content-Encoding: gzip`。程序在浏览器内解包。离线使用只需完整的单个 HTML 文件。
- `film/` 包含光线追踪、相机探针、连续轨迹、成片封装、原创音符事件、风声和空间混音。运行 `python film/gallery.py index` 可从已生成的 4K 图重新排版画册。运行 `python film/compare.py` 可从 V3、V4 的三维数据重新渲染 12 组同机位对照。没有原版几何缓存时，脚本会在 `work/comparison` 下复制 V3 源文件并重建缓存。
- `data/` 和 Blender 使用局部东、北、上坐标，单位米。参考原点约为东经 104.1535302 度、北纬 35.9434881 度，高程零点约为 1,739 米。原工程使用的近似换算为 X = (经度 − 104.1535302) × 90225，Y = (纬度 − 35.9434881) × 110960。局部道路、坡面和楼基已有视觉校正。这些近似值仅供模型定位，无法确定实地坐标。
- `data/航线.csv` 和 Blender 使用从 1 起算的帧。视频时间为 (帧号 − 1) / 60 秒。旋转列是相机局部坐标到场景坐标的四元数，顺序为 x、y、z、w，相机前向为局部 −Z。glTF 坐标为 (东、上、−北)。各个资产的 GLB 标准相机动画不包含视角变化，变焦数据保留在 CSV、Blender 和网页航线内。

## 校验

网页构建包含内嵌资源比对、压缩包解析、步行和飞行测试。手动补跑可使用下面的命令。Khronos glTF 校验器和 Playwright 只用于附加验证，不影响前述建模。

```bash
node tests/nav.cjs
node tests/motion.cjs
node tests/traverse.cjs
node tests/handover.cjs
python tests/static.py work/dist
npm install --no-save --no-package-lock gltf-validator@2.0.0-dev.3.10
node --max-old-space-size=3400 tests/glb.cjs assets/*.glb
node --max-old-space-size=3400 tests/kits.cjs
node --max-old-space-size=3400 tests/inspect.cjs
blender -b assets/萃英山下-四季.blend --python-exit-code 7 --python tests/blend.py
blender -b --factory-startup --python-exit-code 7 --python tests/import_glb.py -- assets/榆中校区-冬.glb
python -m pip install playwright
BROWSER=/usr/bin/chromium python tests/player.py full
BROWSER=/usr/bin/chromium python tests/player.py mobile
BROWSER=/usr/bin/chromium python tests/controls.py
BROWSER=/usr/bin/chromium python tests/album.py
BROWSER=/usr/bin/chromium python tests/catalog.py all
BROWSER=/usr/bin/chromium python tests/catalog.py lenses desktop
BROWSER=/usr/bin/chromium python tests/cinema.py
BROWSER=/usr/bin/chromium python tests/cinema.py master desk
python tests/movie.py assets/*mp4
python tests/alignment.py
```

`tests/player.py` 在无头 Chromium 中载入单文件 HTML，测试桌面和模拟触控输入。`tests/handover.cjs` 对比 7,022 个时间点切换前后的位姿与季节权重。`tests/controls.py` 测试接管、鼠标锁定与拒绝后的拖动、搜索别名和恢复季节同步。`tests/album.py` 需要先生成画册。`tests/movie.py` 解码全部帧并验证时间戳、帧数、分段边缘、亮度、音量与真峰值。Blender 与光线追踪器使用相同模型和镜头，光照与风雪表现有别。

`web/inspect/` 包含模型图鉴的独立浏览器和单部件 GLB 写出代码，只处理本工程中使用的 glTF 子集。先生成 `parts register catalog`，用 `tests/inspect.cjs` 校验全部 332 个导出，并把日志写入 `work/inspect/export-report.json`。然后运行 `tests/catalog.py all`，在 Chromium 中读取交付页本身，检查相机操作、触屏操作、点选部件与 GLB 下载。`web/inspect/frames.py` 计算分散场地和设施的局部取景，`lenses desktop` 进一步检查这些机位。图鉴预览使用 WebGL 2，浏览和解压需要支持 DecompressionStream 的现代浏览器。

`tests/cinema.py` 默认在内存中加载同一份 HTML，经过文件选择控件打开本地 MP4，测试桌面与触控的播放、章节、字幕、接手与切回。允许本地文件导航时可以追加 `file` 测试相对路径自动载入。追加 `proof` 可用试映版联调，追加 `master` 可测试切到每秒 60 帧的完整影片。

`tests/alignment.py` 对比两种画质每个相同时刻的画面。两者解码后缩为 160 × 90 灰度帧，计算亮度的平均绝对差和相关系数。该方法能筛查时间错位或内容不一致，不代表分辨率和纹理细节相同。

## 制作便携包

在各自目标完成后执行 `python bundle.py kits assets site source gallery cinema collection inventory`，也可只选其中一项。脚本会在压缩后逐文件解压校验。若已有乔木图鉴和版本对照图，画册包会将它们一并收录，组件包也会附上乔木图鉴。对工程包、组件包和整校资产包，在解压到的顶层目录内可用 `sha256sum -c SHA256SUMS.txt` 再次核验。地理资料、推断范围与署名见 `V4/SOURCES.md` 及 `V4/CREDITS.txt`。

`python bundle.py collection` 会生成离线作品包「萃英山下.zip」。首页由 `gallery/home.html` 和片名轮廓构成。压缩包根目录的「打开校园.html」用相对路径定位 V4 子目录。随包有 1080p 影片、漫游、整校模型、独立配乐、模型图鉴和 24 幅 4K 图。原生 1440p 影片单独提供。打包后可以用 `BROWSER=/usr/bin/chromium python tests/home.py bundle` 从压缩包中读取实际页面和资源，在离线模拟的静态站点上检查链接、切换封面、自动定位 MP4 和播放。

在包含发布产物的工作目录内，可用 `python tests/release.py base` 检查数据表、文档链接、模型图鉴和网页、整校、组件、源码四个下载包。生成影片、图鉴、版本对照、画册和航线图后，用 `python tests/release.py final` 连同媒体尺寸和解码记录一起复核。单独解压的源码包没有这些大型产物与记录，构建时无需运行发布检查。
