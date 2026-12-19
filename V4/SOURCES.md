# 资料与取舍

模型表现兰州大学榆中校区的室外空间。照片用于辨认外观，地图与路网用于相对定位。楼宇背面、部分组团、花木、群雕人物和山间小径都有创作成分。不同年代的照片会有差异，画面不代表某个日期的校园现状，也不能作为校方资料或实地导航依据。

## 如何追溯一个部件

打开 [场景部件.csv](data/场景部件.csv)，按「部件」或「编号」查找。例如 184 是群雕基座，185 到 192 是八个可单独编辑的人物。表内的编号对应 Blender 建筑物体的编号和 GLB 节点的 `extras.component`。同一组可以参考多项资料，表中标注了判断依据和推定范围。

| 依据 | 组数 | 可从资料中辨认的内容 |
| --- | ---: | --- |
| 地表模型 | 1 | 盆地与山地的大势。近处沟壑含补绘 |
| 平面参考 | 118 | 底面、道路或相对位置。高度、立面及细部含估计 |
| 外观参考 | 48 | 至少一个角度的轮廓、材质或立面可供比对 |
| 位置或体块推定 | 14 | 公开角度有限，位置、轮廓或楼名仍有不确定性 |
| 艺术设计 | 37 | 为表现空间和季节制作的结构、植物、人物或设施 |

## V4 新核对的资料

| 编号 | 原始页面或文件 | 本次使用的细节 |
| --- | --- | --- |
| V4-G | [《兰大生存指南》学校简介与设施介绍](https://github.com/ljpkljpklpjk/LZU_Survival_Guide/blob/35c30dc79e095ff6769e500ffd10b391ea918d5f/兰大生存指南/正文/1：学校简介与设施介绍.pdf) | 图 2 为 9,600 × 6,000 像素的学生导览图。用它核对生活区、运动场、教学组团的相对位置。用正文照片辨认体育馆前蓝色校车、五座食堂、两苑连桥、西场看台、昆仑堂、秦岭堂和天山堂。图 1 的旧三维示意存在年代差异 |
| V4-A | [迎新资料中的榆中校区照片](https://github.com/zhangxiyuan-star/lzu-freshman-guide/blob/5488c82b6c294cccfec5378e63bf16244b726287/assets/yuzhong-campus.jpg) | 至公楼西侧弧形中庭与绿地关系、修剪灌木、道路边缘 |
| V4-P | [榆中校景图集所在目录](https://github.com/rttaa123/UI-Frontend-Design/tree/7e2cfa94fd1b7d4f3426370f5c9a4a1999c88d61/作业4-手机屏幕网页/images) | 从混合校区图集中选取《封面1》《博物馆》《昆仑堂》，交叉核对钟塔、玻璃转角和图书馆入口 |
| V4-W | [校园秋景与雪景照片](https://github.com/fanyj1994/first-personal-website/tree/4760c0476291bc27ad5e75981233b127769b3c3f/pic/university/school) | 雪 1 至 4 用于天山堂、图书馆、广场、山脊及雪色。景 2、3 用于博物馆。秋 2、3、5、6 用于林荫配色 |
| V4-R | [《重返兰大》](https://github.com/youngquan/youngquan.github.io/blob/033752e75dadf94371c4191085a15336ced1d790/posts/2026/05/zhong-fan-lan-da/index.md) | 白杨、槐花、萃英山的文字记述，文中照片辅助辨认闻欣堂附近的色彩和常绿树 |

仅保留重绘的几何、材质、字牌和植被。原照片、指南页面与卫星底图没有随工程分发，也没有用作建筑贴图。山名依校区资料写作「萃英山」，网页也接受「翠英山」和「后山」作为搜索词。

## 地图、遥感和原工程

本次未能取得新的高分辨率卫星正射图。上表的高像素平面图属于示意图。门窗、草坪与树位的细节主要由实景照片和建模补足。原工程的地理基准、导览、公开报道和建筑照片清单见 [V3 来源表](../Yuzhong-Campus-3D/model/SOURCES.md)。其中 PLAN、LANE、STREET、LIBRARY、STATUE、P319292 等编号均沿用原表。

- 建筑与道路底图 © OpenStreetMap contributors，采用 [ODbL 1.0](https://www.openstreetmap.org/copyright)。本项目使用的 [局部数据](../Yuzhong-Campus-3D/model/src/layout.json) 和校正后的 [道路中心线](data/道路中心线.json) 也按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。道路宽度、坡度和局部连接含推定。
- [Copernicus DEM GLO-30](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM) 的局部裁切来自原工程，约 30 米采样。沿西侧坡面增加网格密度、冲沟、林带、植被字与小径。增加网格密度只改善外观，不提高地理数据本身的精度。
- 原工程用 2026 年多时相 Sentinel-2 L2A 48SVE 可见光资料交叉判断扩建方向。约 10 米像素只适合判断大尺度变化。Contains modified Copernicus Sentinel data 2026.
- 字形轮廓参考 [Noto Serif CJK SC Bold](https://github.com/notofonts/noto-cjk)，保留 [SIL OFL 1.1](../Yuzhong-Campus-3D/model/OFL.txt) 许可。门额、牌匾和坡字经过字距或笔画调整。

## 树木、花坛与群雕

[植被布点.csv](data/植被布点.csv) 和 [植物名录.csv](data/植物名录.csv) 记录模型对象。去掉「萃英山」「字林」两个山坡分区，八类树木共 4,093 株，其中 3,572 株为冬季落叶类型，约占 87.3%。另有 3,759 株山坡圆柏和云杉，用于保留冬季山脊和坡字轮廓。计数不含草丛、灌木、花带和地面落叶。上述数字只描述模型的布置，实际树种与株数未经普查。观花小乔木是表现春花的造型类别。

群雕以报道中的台座尺度、公开远景中的群体轮廓为参考。八个角色的身体、衣褶和道具分别塑造，面容和姿态是意象化处理。博物馆设备、门窗细分、山路、几个新增组团、车位与自行车等亦有推定。

## 音乐与声音

《榆中回声》为本片编写，共 48 小节。配乐用 [VS Chamber Orchestra 2 Community Edition](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e) 的 CC0 单音录音演奏。录音由 Sam Gossner 和 Simon Dalzell 完成，单音剪辑由 Elan Hickler / Soundemote 完成。许可文本见 [VSCO-CC0.txt](film/VSCO-CC0.txt)。工程包另含选用音色的 FLAC 库和取样列表。风声、鸟鸣、远钟等环境细节以程序合成。

原始地理数据的完整署名保留在 [CREDITS.txt](CREDITS.txt)，对外使用时请保留相应来源与许可。
