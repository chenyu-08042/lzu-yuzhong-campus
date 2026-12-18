# 兰州大学榆中校区 · 建筑与道路

34 秒，十个独立观察机位。前九个机位接近行人眼高，最后一个俯看中轴。每段内是真实三维镜头运动，切镜之间不是一段连续的行走轨迹。本片不含学生故事、实拍剪辑或相片投影。

## 先看模型

打开相邻 `model` 交付的 Blender 工程，在大纲视图中查找“榆中校区 · 建筑与道路观察机位”。点选相机，用 Blender 的“视图 → 摄像机 → 将当前物体设为活动摄像机”切换。每个观察机位自定义属性里有短片的对应帧号。模型里保留的是静态机位；视口颜色取决于显示模式，不会自动再现成片着色、文字和音乐。

|起点|地点|可看之处|
|:--|:--|:--|
|00:00.0|正门|两侧岗亭与校名字墙|
|00:03.5|坚守·奋斗|群雕广场与背后的钟楼|
|00:06.4|至公楼东侧|钟塔、三拱入口与左右楼翼|
|00:09.6|至公楼西侧|草坪、圆厅与锥形屋顶|
|00:12.6|树帜大道|从路南侧望向西边，天山堂在右|
|00:16.4|天山堂|蓝色玻璃、雨棚与南侧入口|
|00:19.7|安亭大道|从秦岭堂一带向西，左侧教学楼、右侧林带和广场|
|00:23.5|昆仑堂|东侧广场、台阶和图书馆门廊|
|00:26.8|博物馆西侧|弯道树列、路缘与力行西路方向|
|00:30.6|校园中轴|正门一侧向西，草坪、至公楼、昆仑堂和萃英山|

**边界**：这是参考公开导览图、道路数据、地形和校园照片制作的风格化复原，不代表校方测绘或实时路况。道路宽度、路口曲率、坡度、路面标线、树木、局部楼面及雕塑细节含推定，不用作导航。参考来源及保留署名见 `../model/CREDITS.txt` 与模型目录的来源说明。拍摄位置均为模型内虚拟坐标。

## 重建影片

始终保留 `model` 和 `film` **同级**。只需 `../model/out/campus.npz` 与 `../model/CREDITS.txt` 即可重渲影片；不必重新下载地形、照片或训练模型。

测试环境为 Linux x86-64、Python 3.12、Bash、g++ 14（OpenMP）、FFmpeg/ffprobe 7.1（libx264、AAC、setts 与 h264_metadata）、Noto CJK 字体。配乐由 NumPy 与 SciPy 本地合成，图形由 C++ 光栅化器逐帧生成，Pillow 仅用于排字。其他兼容工具链或平台允许有微小像素和封装差异。

在 `film` 目录内运行。可以使用带中文和空格的父目录；以下命令保持相对路径。

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 src/render.py plan
python3 src/render.py pilot --threads 4
python3 src/render.py master --threads 4
python3 src/render.py check
```

- `plan` 导出 `out/poses.csv` 的逐帧机位表与 `out/index.tsv` 的镜头索引。前者从 1 编帧，后者第二列为帧数，第三列为从 0 编的起始帧号。
- `pilot` 生成 `work/reel_pilot/pilot.mp4`，每 3 帧取一帧，10 fps、原时长，仅检查剪辑。不要将它当作最终影片。
- `master` 用原生 1920 × 1080、30 fps、4 倍覆盖采样生成十段影像，输出 `out/yuzhong-campus_hd.mp4` 和 `out/yuzhong-campus_mobile.mp4`。后者 1280 × 720。分段有哈希缓存，可重复执行继续处理；`--reset` 强制重渲，`--only 5 7 9` 只重渲指定镜头而不合片。CPU 和可用内存会影响速度。
- `check` 检查当前 `out` 下两份 MP4 的帧数、完整解码、时间戳、色彩标记、声道和授权字段。若成片单独交付，可先放回以上文件名。重新编码后的哈希不要求跨机器一致。
- 默认字体路径：`/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc` 和 `NotoSansCJK-Regular.ttc`。非默认系统请分别设置 `CAMPUS_SERIF`、`CAMPUS_SANS`；简体中文在 TTC 中默认索引为 2，单字库时设置 `CAMPUS_FONT_INDEX=0`。
- 如果修改了 `src/score.py`，运行 `python3 src/score.py work/room.wav` 重新合成。渲染程序只会在 WAV 不存在时自动生成；定稿的音符时间位置按 34 秒编写，改片长时也需调整配乐。

## 修改相机及渲染

`src/views.json` 是镜头参数源文件，使用与校园模型一致的东、北、天局部米制坐标。眼点/目标 Z 均为绝对模型高度；`fov` 是水平视场角（度），`tilt` 控制真实俯仰和垂直移轴的比例，`bow` 为路径中点偏移，`still` 是该机位从 0 开始计算的预置帧。插值见 `src/trajectory.py`，每段独立。调整 `views.json` 后需重建镜头索引与静态机位文件；已有 .blend 不会自动变更。

```bash
python3 src/freeze_stills.py work/stills.py
blender -t 2 -b "已有模型.blend" --python-exit-code 1 --python src/to_blender.py -- "out/带时间线的模型.blend"
```

第一条导出可供 Blender 构建脚本调用的静态机位快照；当前快照已附在 `src/stills.py`。第二条为可选操作（用实际的 .blend 路径替换“已有模型.blend”），在另一个文件里添加逐帧相机关键帧和十个镜头切点，**不覆盖输入**。它提供可编辑的镜头轨迹，不在 Blender 内重造本片专用光照、字幕、声音。Blender 4.3.2 测试通过。

光线、材质和光栅化在 `src/{scene,raster,daylight}.hpp` 以及 `main.cpp`；`src/convert.py` 将独立三角网缓存至 `work/campus.vtx`；`src/plan.py` 输出机位指令和中文字幕；`src/render.py` 内含分镜渲染、混音封装、手机输出与自检。没有外部 API、付费素材或网络依赖，安装依赖后可离线使用。转发或再发布时请保留末镜与影片元数据中的数据署名，完整条款见模型目录。

