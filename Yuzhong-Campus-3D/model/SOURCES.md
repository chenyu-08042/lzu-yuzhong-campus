# 榆中校园外景｜来源、使用方式与边界

本作品是以建筑和道路为主的校园外景模型，不是兰州大学官方产品，也不是导航、工程或测绘资料。以下网页与照片用于辨认建筑、朝向、形态和相对位置；**没有把照片、卫星图或校方导览图贴到模型上**。每个网格组的参考源编号与具体限制见 `out/asset_register.json`。

## 校园位置与实景依据

* **PLAN** · [兰州大学榆中校区导览](https://yuzhong.lzu.edu.cn/xiaoquzonglan/xiaoqudaoshi/2018/1227/213888.html)，参考的是[页面所挂 2022 版图](https://yuzhong.lzu.edu.cn/xqb/upload/files/N20220606161835.jpg)，并非逐楼更新至 2026 的测绘平面。
* **LANE** · [兰大基建部门 2025 年道路绕行通告](https://jjc.lzu.edu.cn/tongzhigonggao/2025/0723/314691.html)，核对南区学 24 一带与安亭大道。通告当时的临时管制不视为永久路况。
* **WEST** · [兰大物理学院明远楼相关通知](https://phy.lzu.edu.cn/info/1065/16597.htm)，与 2025 年数理核学组团照片交叉核对。山坡汉字单独沿坡地拟合，笔画和位置均作了便于远景辨认的处理。
* **NORTH** · [兰大校园新媒体报道](https://xyh.univs.cn/a/xyh_xyh_lzdxcyzx/250212/1990076.shtml)。结合导览和影像推估致远楼位置，**未核实其门牌坐标**。
* **FLOORS** · [兰大本科招生网校园介绍](https://zsb.lzu.edu.cn/landashenghuo/2022/1127/207068.html)，辅助确定天山堂六层外观。南侧台阶级数、门厅、玻璃和门内所见均为示意。
* **GATE** · [2020 年校门全景](https://static.vrqjcs.com/web/work/2020/20201210094503627308.jpg)，参考红砂岩块面与金色校名。当前门区形态可能有变化。
* [校区综合办公室概况](https://yuzhong.lzu.edu.cn/xiaoquzonglan/xiaoqugaikuang/2018/1227/213887.html)用于校验大范围覆盖，不将公寓栋数、面积等官方统计直接当作模型精度保证。公开资料年代不同，部分连体楼按组表示，扩建区不强行给出未证实的楼号。

### 修订版采用的视角与限制

* **WINTER** · [兰州大学萃英在线 2026 年 3 月图集](https://xyh.univs.cn/a/xyh_xyh_lzdxcyzx/260325/2036143.shtml)及其中[俯瞰中轴的照片](https://univs-news-1256833609.file.myqcloud.com/zmt/fae1768a026b4ef0b4e82daba4810282.jpg)。用 17 个地面控制点对照广场草地分叉、至公楼周边道路及东侧中轴。与 AERIAL 合看，钟楼面向东门一侧取浅色，西面取赭红色，可能含光照和拍摄年代差异，不能据此认定真实墙面色号。
* **STREET** · [青春兰大 2019 年园路实景组照](https://www.sohu.com/a/349969216_720650)。用于识别安亭大道、迪生大道等路牌形态、灯具、步道色彩和树干底部。牌面是简化设计，放置位置、方向与路灯排列非实测。旧照不能确认现有状态。
* **ROUTE** · [兰大工会公开线路说明](https://ldgh.lzu.edu.cn/tongzhigonggao/2023/0404/213032.html)。东门、群雕广场、第二教学楼北侧安亭大道及三电渠西侧等相对关系的旁证，仅作路段拓扑参考。
* **AERIAL** · [兰大本科招生网校园风光](https://zsb.lzu.edu.cn/xiaoyuanfengguang/2020/0512/123194.html)中的[朝西秋景航拍](https://zsb.lzu.edu.cn/zsbnew/upload/images/20250902/2e751598248c4dc48b0016373b14105a.jpg)：比对西南成对宿舍的坡顶、博物馆角楼、中轴台地与草坪、林带、至公楼钟塔和南侧教学楼。航拍能辨楼群，但不能给出学 24 每个门窗的样子或当前进门位置。
* **PATH** · [招生网园路](https://zsb.lzu.edu.cn/zsbnew/upload/images/20210916/b0854164ffd14b92aa17ba2e72b8a45d.JPG)：用于参考树冠、草坪和步行空间的比例。步道曲线和路灯为重绘。
* **LIBRARY** · [昆仑堂](https://zsb.lzu.edu.cn/landashenghuo/2023/0220/208539.html)的[东面正视](https://zsb.lzu.edu.cn/zsbnew/upload/images/20230220/a5ff1307a7b445aeb4ad4cd111bb7556.jpeg)和[斜侧](https://zsb.lzu.edu.cn/zsbnew/upload/images/20230220/d2da4a81c8744c6b9a340351dc103423.jpeg)：按实景调整三段台阶、柱廊、立面带窗与中庭。导览名称作「昆仑堂」；门额依照片字形重排为「崐崘堂」，不是原书法复制。西立面及背窗仅为推定。
* **TIAN** · [天山堂入口正面](https://zsb.lzu.edu.cn/zsbnew/upload/images/20221127/4923ec1107144cfc961f42666099231f.jpg)：与 P233829 一起辨认蓝色雨棚、玻璃立面与横向台阶。台阶数量、窗格尺寸、室内灯和季节性门帘作了简化。
* **ATRIUM** · [至公楼西面](https://zsb.lzu.edu.cn/zsbnew/upload/images/20230221/e28803e4d7e8428987130d622162868d.jpg)：重建圆形中庭与钟塔的上下关系；未取得施工图。
* **STATUE** · [2019 年纪念群雕报道](https://gansu.gscn.com.cn/system/2019/09/17/012226633.shtml)：基座参考报道所列 13 米见方、高 0.9 米。参照[基座与轮廓](https://www.gscn.com.cn/pic/003/004/527/00300452797_bd978954.jpg)进行抽象分组和场地示意，不复刻人物肖像。
* **MOTTO** · [校方资料中的校训](https://xxgk.lzu.edu.cn/xxgknew/upload/files/20220830/ccc1d32209064eddabe84efeae15c5f6.pdf#page=1)：模型中显示的校训只作场景陈设，不代表当天的实际屏幕内容。
* 萃英山和明远楼另用 **P319292** 的山体、坡字和立面照片与 **DEM** 的地表基线比对。细沟、坡面植被行列、字形尺度和方向为估计，不是逐棵树木的测绘。

### 校方「图说校区」建筑参考
* **P319292** · [数理核学组团](https://yuzhong.lzu.edu.cn/xiaoquzonglan/tushuoxiaoqu/2025/0925/319292.html)
* **P233829** · [天山堂](https://yuzhong.lzu.edu.cn/xiaoquzonglan/tushuoxiaoqu/2023/1106/233829.html)
* **P233828** · [芝兰苑](https://yuzhong.lzu.edu.cn/xiaoquzonglan/tushuoxiaoqu/2023/1106/233828.html)
* **P233826** · [玉树苑](https://yuzhong.lzu.edu.cn/xiaoquzonglan/tushuoxiaoqu/2023/1106/233826.html)
* **P233825** · [贺兰堂](https://yuzhong.lzu.edu.cn/xiaoquzonglan/tushuoxiaoqu/2023/1106/233825.html)
* **P233823** · [昆仑堂](https://yuzhong.lzu.edu.cn/xiaoquzonglan/tushuoxiaoqu/2023/1106/233823.html)
* **P233822** · [闻韶楼](https://yuzhong.lzu.edu.cn/xiaoquzonglan/tushuoxiaoqu/2023/1106/233822.html)
* **P233821** · [游泳馆](https://yuzhong.lzu.edu.cn/xiaoquzonglan/tushuoxiaoqu/2023/1106/233821.html)
* **P233820** · [博物馆](https://yuzhong.lzu.edu.cn/xiaoquzonglan/tushuoxiaoqu/2023/1106/233820.html)
* **P233819** · [将军院](https://yuzhong.lzu.edu.cn/xiaoquzonglan/tushuoxiaoqu/2023/1106/233819.html)
* **P233818** · [体育馆](https://yuzhong.lzu.edu.cn/xiaoquzonglan/tushuoxiaoqu/2023/1106/233818.html)
* **P233817** · [闻欣堂](https://yuzhong.lzu.edu.cn/xiaoquzonglan/tushuoxiaoqu/2023/1106/233817.html)
* **P233816** · [学术交流中心](https://yuzhong.lzu.edu.cn/xiaoquzonglan/tushuoxiaoqu/2023/1106/233816.html)
* **P233814** · [穹顶](https://yuzhong.lzu.edu.cn/xiaoquzonglan/tushuoxiaoqu/2023/1106/233814.html)
* **P233813** · [秦岭堂](https://yuzhong.lzu.edu.cn/xiaoquzonglan/tushuoxiaoqu/2023/1106/233813.html)
* **P233812** · [陇山堂](https://yuzhong.lzu.edu.cn/xiaoquzonglan/tushuoxiaoqu/2023/1106/233812.html)
* **P233811** · [至公楼](https://yuzhong.lzu.edu.cn/xiaoquzonglan/tushuoxiaoqu/2023/1106/233811.html)
* **P233810** · [致远楼](https://yuzhong.lzu.edu.cn/xiaoquzonglan/tushuoxiaoqu/2023/1106/233810.html)
* **P233808** · [宏远楼](https://yuzhong.lzu.edu.cn/xiaoquzonglan/tushuoxiaoqu/2023/1106/233808.html)

## 地理数据

**OSM** · © OpenStreetMap contributors. [版权说明](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [源范围](https://api.openstreetmap.org/api/0.6/map?bbox=104.133,35.93,104.17,35.956)。

公开路网与部分建筑底面为地理骨架。`src/layout.json` 和校正后的路段表 `out/road_network.json` 均以 ODbL 1.0 提供。路段表内 GUIDE 即 PLAN；其中路幅、连接与坡度含估算。原始子集 `src/layout.json` 的行结构：[way 编号、名称、类别、类别值、平面点列]。局部近似坐标为 X=(经度−104.1535302)×90225，Y=(纬度−35.9434881)×110960，单位米。保留部分旧地物用于对照，场景构建时按校方图和实景作取舍；并非数据里的每条道路或每栋楼都按原样使用。地图和影像彼此可能有偏差，数据不用于测距导航。

**DEM** · [Copernicus DEM GLO-30 说明及许可](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM) · [N35 E104 数据瓦片](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N35_00_E104_00_DEM/Copernicus_DSM_COG_10_N35_00_E104_00_DEM.tif)。

`src/relief.npz` 只含所用局部裁切与近似坐标换算。周边山形为网格采样后平滑、简化并局部加细；建筑区与路网连续坡面融合，非测量标高。

Terrain: produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

**S2** · Contains modified Copernicus Sentinel data 2026. 使用 Sentinel-2 L2A 48SVE 区块多时相可见光影像核对扩建方向和大体量，约 10 米像素不能支撑门窗、楼名、层高或精细建筑轮廓的判断。未嵌入原图。

* [2026-05-05 · S2A](https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/48/S/VE/2026/5/S2A_48SVE_20260505_1_L2A/TCI.tif)
* [2026-09-05 · S2B](https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/48/S/VE/2026/9/S2B_48SVE_20260905_0_L2A/TCI.tif)
* [2026-10-30 · S2C](https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/48/S/VE/2026/10/S2C_48SVE_20261030_0_L2A/TCI.tif)
* [2026-11-29 · S2C](https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/48/S/VE/2026/11/S2C_48SVE_20261129_0_L2A/TCI.tif)

## 字形

`src/glyphs.json` 保存牌匾和路牌所用静态三角面字形轮廓。参考 [Noto Serif CJK SC Bold](https://github.com/notofonts/noto-cjk)；SIL Open Font License 1.1 文本随附于 `OFL.txt`。编辑已有牌匾或直接打开三维文件无需安装字体。
