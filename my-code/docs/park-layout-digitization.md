# M3 园区布局数字化操作清单

> 目标：获取南京江北新材料科技园核心区真实地理要素，导出 GeoJSON（EPSG:4490 / CGCS2000），落库并替换 `realMapAssets.js` 的占位设施坐标。
>
> **实际执行方式：OpenStreetMap 自动拉取**（非 QGIS 手工数字化）。该区域 OSM 数据丰富（3353+ 要素），通过 Overpass API 批量拉取真实工业用地、企业地块、储罐/装置、道路，按 GB/T 50493-2019 口径自动生成传感器布点。QGIS 手工数字化方案作为补充手段保留在本文档下半部分，供数据稀疏区域或精修时使用。

## 实际执行结果（OSM 自动拉取，2026-07-04 完成；企业查询修复 2026-07-04）

| 项 | 值 |
| --- | --- |
| 采集方式 | OpenStreetMap Overpass API 自动拉取（`tools/fetch_park_layout_from_osm.py`） |
| 采集日期 | 2026-07-04 |
| 数据来源 | OpenStreetMap（https://www.openstreetmap.org/copyright ） |
| 许可证 | ODbL（https://opendatacommons.org/licenses/odbl/ ） |
| 坐标系 | EPSG:4490（CGCS2000，OSM 原始 WGS84 数值与 CGCS2000 椭球差异厘米级，数值一致） |
| 园区核心区范围 | 118.76°E ~ 118.88°E，32.20°N ~ 32.30°N（南京江北新材料科技园主工业簇） |
| 地图窗口原点 | 118.776725°E, 32.274449°N（设施最密集簇左上角，由滑动窗口聚类计算得到） |
| 地图窗口尺寸 | 1587.2m × 947.2m（与扩散网格一致，不改网格） |
| 拉取要素数 | park_zone 40 + enterprise 22 + facility 324 + road 895 + sensor 648 |
| 接入前端设施 | 93 个真实设施（53 生产装置 + 40 储罐），完全落入地图窗口 |
| 真实企业样本 | 中石化炼油销售有限责任公司扬子石化分公司自备电厂、中石化-巴斯夫、南京化学工业园博瑞德水务、南京化学公司等（22 个企业多边形） |
| 配准控制点 | N/A（OSM 坐标已是真实 CGCS2000 经纬度，无需地理配准） |
| 残差 | N/A |
| GeoJSON 文件 | `datasets/processed/park_layout/{park_zone,enterprise,facility,road,sensor}.geojson` |
| 溯源元数据 | `datasets/processed/park_layout/_source.json` |
| 适用边界 | OSM 为公开众包数据，非现场实测；企业/设施命名来自 OSM 标签，不代表完整企业名录；传感器布点为按 GB/T 50493-2019 口径自动生成的占位点，待现场核实；facility 密集簇与企业多边形在地理上错开，设施企业名通过最近企业多边形质心匹配标注 |
| 不得扩大解释 | 不据此宣称已获取园区内部保密装置坐标或实时储量数据 |
| 2026-07-04 修复 | 企业查询原未排除 highway，导致 14 条道路 LineString 被当成企业；已改为仅 landuse=industrial 命名地块 + man_made=works/plant + 有 operator 的化工地块，并显式排除 highway/railway/waterway/pipeline，重拉后 22 条企业全部为 Polygon 多边形 |

---

## 以下为 QGIS 手工数字化方案（备选/精修用）

> 当 OSM 数据不足或需要精修某区域时，按以下步骤用 QGIS 手工数字化。日常情况下已无需执行。



## 0. 前置准备

- 安装 QGIS（推荐 ≥ 3.34 LTR，免费）：https://qgis.org/download/
- 注册天地图并申请 `tk`（Key）：https://www.tianditu.gov.cn/ → 开发资源 → 申请 Key。把 `tk` 记下来。
- 准备好参考材料：南京江北新材料科技园管委会环评公示 PDF（含地块编号、四至、面积），用于校核数字化边界。

## 1. QGIS 接入天地图卫星底图

1. 打开 QGIS → 新建工程。
2. 浏览器面板（左侧）右键 **XYZ Tiles** → **新建连接**：
   - 名称：`天地图影像 img_w`
   - URL：`https://t{s}.tianditu.gov.cn/img_w/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=img&STYLE=default&TILEMATRIXSET=w&FORMAT=tiles&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}&tk=你的TK`
   - （`{s}` 子域替换：QGIS 的 XYZ 连接不支持 `{s}`，可固定用 `t0`，即把 `t{s}` 改成 `t0`）
3. 再建一个注记层连接（中文地名标注叠加在影像上）：
   - 名称：`天地图注记 cia_w`
   - URL：`https://t0.tianditu.gov.cn/cia_w/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=cia&STYLE=default&TILEMATRIXSET=w&FORMAT=tiles&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}&tk=你的TK`
4. 双击两个连接加载到底图。在图层面板把注记层拖到影像层之上。
5. 工程坐标系设为 **EPSG:4490（CGCS2000）**：右下角点击当前 CRS → 搜索 `4490` → 选中 CGCS2000。
   - 天地图 `img_w`/`cia_w` 是 EPSG:3857，QGIS 会自动 on-the-fly 投影到 4490 显示，不影响数字化。

## 2. 定位到南京江北新材料科技园

1. 在 QGIS 顶部坐标框输入南京江北新区大致中心：`118.74, 32.10`（EPSG:4490），回车定位。
2. 放大到能清晰看到园区装置、罐组、道路（约 1:2000 ~ 1:5000 比例尺）。
3. 用管委会 PDF 核对四至边界，确认你框选的是真实园区核心区（约 1~2 km² 即可作演示区，无需整个园区）。

## 3. 数字化要素（创建矢量图层）

对每一类要素新建一个 **临时 Scratch 图层**（后续导出为 GeoJSON）：

### 3.1 园区边界 `park_zone`（面状）
1. 图层 → 新建临时图层 → 类型选 **多边形**，CRS 选 **EPSG:4490**，名称 `park_zone`。
2. 添加字段：`name`(文本)、`source_url`(文本)、`digitized_at`(日期)。
3. 开启编辑 → 沿园区围墙/规划边界画多边形 → 保存。
4. 属性填：name=南京江北新材料科技园核心区，source_url=管委会PDF链接，digitized_at=当天。

### 3.2 企业/装置区 `enterprise`（面状）
1. 新建多边形图层 `enterprise`，CRS=4490。
2. 字段：`name`(文本)、`lot_id`(文本,地块编号)、`business`(文本,主营)、`hazard_level`(文本,高中低)、`source_url`(文本)。
3. 沿每个企业的围墙/装置区边界画多边形。属性填企业名、地块编号（从管委会PDF）、主营、危化品等级、来源URL。

### 3.3 罐组/塔器/装置 `facility`（面状，enterprise 内部细分）
1. 新建多边形图层 `facility`，CRS=4490。
2. 字段：`id`(文本)、`name`(文本)、`type`(文本: production/tank/tower/utility/warehouse)、`enterprise_id`(文本)、`hazard_level`(小数0-1)、`source_url`(文本)。
3. 沿可见罐组/塔器/厂房边界画多边形。type 分类与 `realMapAssets.js` 的 facility.type 对齐。

### 3.4 道路 `road`（线状或面状）
1. 新建线图层 `road`，CRS=4490。
2. 字段：`id`(文本)、`main`(整数 0/1)、`width_m`(小数)。
3. 沿园区主干道、支路画线，main=1 标主干道。

### 3.5 传感器布点 `sensor`（点状）
1. 新建点图层 `sensor`，CRS=4490。
2. 字段：`id`(文本)、`type`(文本: CO/NH3/CH4/O2)、`install_height`(小数)、`effective_range`(小数)、`enterprise_id`(文本)。
3. 按 GB/T 50493-2019 布点原则在装置区、罐区、边界放点（可参考现有 `tools/validate_real_sensor_layout.py` 的校验口径）。

## 4. 导出 GeoJSON

对每个图层：
1. 右键图层 → 导出 → 要素另存为…
2. 格式选 **GeoJSON**，CRS 选 **EPSG:4490**，文件名对应图层名。
3. 保存到 `datasets/processed/park_layout/` 目录（需新建）：
   - `park_zone.geojson`
   - `enterprise.geojson`
   - `facility.geojson`
   - `road.geojson`
   - `sensor.geojson`

## 5. 交付给开发流程

把 `datasets/processed/park_layout/*.geojson` 交给代码侧，由开发侧：
1. 写 `tools/import_park_layout_to_db.py` 把 GeoJSON 导入新建的 `enterprise`/`facility`/`park_zone` 表（见 M3 计划）。
2. 生成新的 `realMapAssets.js`（从 GeoJSON 读取，CGCS2000 经纬度 → 局部米坐标）。
3. 用 QGIS 配准所得的精确原点更新 `frontend/src/data/coordinate.js` 的 `GEO_REFERENCE`（替换占位 118.78/32.04）。
4. 在本文件下方"数字化结果"章节填入来源 URL、采集日期、控制点残差。

## 6. 质量校验

- [ ] 所有图层 CRS 为 EPSG:4490
- [ ] 每个面要素有 source_url 属性可溯源
- [ ] 设施层不与园区边界重叠越界
- [ ] 传感器点位落入对应企业/装置区内
- [ ] 导出的 GeoJSON 在 https://geojson.io 上预览，形状与天地图卫星吻合

## 7. 数字化结果（完成后填）

- 采集人：____
- 采集日期：____
- 天地图 tk 申请日期：____
- 配准控制点数：____，残差：____ m
- 园区核心区经纬度范围：____°E ~ ____°E，____°N ~ ____°N
- 参考来源 URL：
  - ____
- GeoJSON 文件：`datasets/processed/park_layout/*.geojson`
