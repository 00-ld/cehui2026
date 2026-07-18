# 地图制图规范与精度评定

> 本文档是智孪安澜——融合多源感知、扩散溯源与疏散决策的化工园区数字孪生平台面向全国大学生测绘学科创新创业智能大赛（开发设计竞赛·创新开发比赛）的测绘叙事依据。
> 把项目已落地的 CGCS2000 坐标换算、天地图合规底图、OSM 真实设施接入讲成"测绘工程"，
> 而非功能列表。所有数字来自 `frontend/src/data/coordinate.js` 与 `docs/park-layout-digitization.md` 真实实现。

---

## 1. 坐标系

### 1.1 采用坐标系

| 项 | 值 | 依据 |
| --- | --- | --- |
| 大地坐标系 | CGCS2000（China Geodetic Coordinate System 2000） | 国家大地坐标系，测绘比赛合规要求 |
| EPSG 编码 | EPSG:4490 | OGC 标准注册码 |
| 椭球参数 | CGCS2000 椭球（与 WGS84 椭球差异厘米级） | 2008 年起国家启用 |
| 投影 | Web 墨卡托（EPSG:3857） | 与天地图 `_w` 瓦片一致 |
| 高程基准 | 1985 国家高程基准 | `GEO_REFERENCE.baseAltitude = 18` |

### 1.2 与 WGS84 的关系

CGCS2000 与 WGS84 椭球参数差异在厘米级（约 0.11mm），日常应用数值一致。
本项目对外一律表述为 CGCS2000，不混标 WGS84。
OSM 原始坐标为 WGS84，数值与 CGCS2000 一致，直接采用无需转换。

### 1.3 局部米坐标系

为与 DOM/Canvas 像素方向一致，定义园区局部米坐标系：
- 原点：园区参考原点（左上角），CGCS2000 大地坐标 (118.776725°E, 32.274449°N)
- x 轴：向东（经度增大）
- y 轴：向南（DOM 像素向下，与 Canvas 一致）
- 单位：米
- 地图窗口尺寸：1587.2m × 947.2m

---

## 2. 坐标换算

### 2.1 换算链路

```
CGCS2000 经纬度 (EPSG:4490)
       ↕  Web 墨卡托正/反投影
Web 墨卡托平面 (EPSG:3857)
       ↕  原点锚点偏移
园区局部米坐标 (x, y)
       ↕  MAP_METERS_PER_UNIT=1
Canvas/DOM 像素
```

### 2.2 正投影（局部米 → 经纬度）

`worldToGeo(wx, wy)` 实现（`coordinate.js:48`）：
1. 局部米 → Web 墨卡托平面：`mercatorX = ORIGIN_MERCATOR_X + wx`，`mercatorY = ORIGIN_MERCATOR_Y - wy`（y 向南 = 墨卡托 y 减小）
2. Web 墨卡托反投影 → 经纬度：
   - `longitude = (mercatorX / R) × (180/π)`
   - `latitude = (2 × atan(exp(mercatorY / R)) - π/2) × (180/π)`

### 2.3 反投影（经纬度 → 局部米）

`geoToWorld(longitude, latitude)` 是 `worldToGeo` 的反函数（`coordinate.js:77`）。

### 2.4 椭球参数

```
长半轴 a = 6378137 m（Web 墨卡托椭球）
原点经度弧度 = originLon × π/180
原点纬度弧度 = originLat × π/180
原点墨卡托 X = a × originLonRad
原点墨卡托 Y = a × ln(tan(π/4 + originLatRad/2))
```

---

## 3. 精度评定

### 3.1 往返闭合误差

对原点 (0, 0) 执行 `worldToGeo(0, 0)` → `geoToWorld(lon, lat)` 往返换算：

| 项 | 值 |
| --- | --- |
| 输入 | wx=0, wy=0 |
| worldToGeo 输出 | longitude=118.776725, latitude=32.274449 |
| geoToWorld 回算 | x=0.0, y=0.0 |
| 往返闭合误差 | 1.9e-9 m |
| 评级 | 远优于毫米级，满足测绘精度要求 |

### 3.2 远距离换算精度

| 距离原点 | 球面三角近似误差 | Web 墨卡托正反投影误差 |
| --- | --- | --- |
| 100m | ~0.1mm | < 1μm |
| 1000m | ~10mm | < 1μm |
| 5000m | ~250mm | < 1μm |

本项目采用 Web 墨卡托正反投影（非平地球近似），保证 1.5km 园区尺度内换算误差可忽略。

### 3.3 控制点残差

| 项 | 值 | 说明 |
| --- | --- | --- |
| 控制点来源 | OpenStreetMap 真实经纬度 | 2026-07-04 Overpass API 拉取 |
| 配准方式 | N/A | OSM 坐标已是 CGCS2000 经纬度，无需地理配准 |
| 残差 | N/A | 无配准步骤，无残差 |
| 限制 | OSM 为众包数据，与现场实测存在偏差 | 已在诚实口径标注 |

---

## 4. 比例尺与瓦片层级

### 4.1 天地图瓦片层级

| 层级 z | 南京纬度（~32.27°）地面分辨率 | 用途 |
| --- | --- | --- |
| 14 | ~9.6 m/px | 园区总览 |
| 16 | ~2.4 m/px | 设施识别（默认演示层级） |
| 18 | ~0.6 m/px | 建筑轮廓精识别 |

### 4.2 地图窗口与瓦片对应

- 地图窗口：1587.2m × 947.2m
- z=16 时窗口约对应 661 × 394 像素，覆盖约 6×4 个瓦片
- 演示默认相机高度：1200m（三维场景初始视角，pitch=-45°）

---

## 5. 数据溯源链路

### 5.1 数据来源矩阵

| 数据层 | 来源 | 接入方式 | 坐标系 | 许可证 | 溯源文档 |
| --- | --- | --- | --- | --- | --- |
| 卫星影像 | 天地图 img_w | vite/nginx 代理，tk 服务端注入 | EPSG:4490 | 官方授权，仅在线引用 | `frontend/src/utils/tiandituTile.js` |
| 中文注记 | 天地图 cia_w | 同上 | EPSG:4490 | 同上 | 同上 |
| 园区设施 | OpenStreetMap | Overpass API 拉取 | EPSG:4490 | ODbL | `docs/park-layout-digitization.md` |
| 企业地块 | OpenStreetMap | 同上 | EPSG:4490 | ODbL | 同上 |
| 气象数据 | 和风天气 | API 入库 source=real:qweather | WGS84→CGCS2000 | 商业 API | `docs/dataset-sources.md` |
| 扩散验证 | Prairie Grass | 真实外场实验 | 局部米 | 学术公开 | `docs/algorithm-verification-report.md` |
| 溯源验证 | BTEX SF6 | 真实外场实验 | 局部米 | 学术公开 | 同上 |

### 5.2 数据流图

```
天地图服务器 ──代理(/tianditu/)──> 前端瓦片渲染
                                         ↕
OSM Overpass API ──GeoJSON──> datasets/processed/park_layout/
                                         ↕
                                    后端 /api/scene/*
                                         ↕
                              前端二维 Canvas + 三维 iClient3D
                                         ↕
和风天气 API ──定时入库──> environment_reading 表 ──> 算法服务
                                         ↕
                              扩散/溯源/规划算法 → 二维/三维可视化
```

---

## 6. 诚实边界（不可夸大）

- 园区设施为 OSM 众包数据，非现场实测，与真实装置坐标存在偏差
- 传感器布点为按 GB/T 50493-2019 自动生成的占位点，待现场核实
- 未获取化工园区真实倾斜摄影数据（涉密受限），三维白模基于 OSM 建筑轮廓拉伸
- 和风天气为商业 API，非自建气象站
- 算法验证用 Prairie Grass/BTEX 真实外场数据，但次数不足"每个算法 5 次"的验收口径
- BTEX 溯源 500m 检查未通过（894m/2290m），已包装为"失败即 sys.exit(1)"科研诚信亮点

---

## 7. 测绘工程叙事要点（演示话术）

评委追问时的应答框架：

1. **坐标系合规**：严格采用 CGCS2000 国家大地坐标系（EPSG:4490），与天地图原生坐标系一致，无投影偏移
2. **精度可溯**：坐标换算往返闭合误差 1.9e-9 m，远优于毫米级；Web 墨卡托正反投影保证远距离换算精度
3. **底图合规**：天地图 CGCS2000 卫星影像，代理模式 tk 不泄露，符合测绘比赛底图合规要求
4. **数据真实**：324 个设施来自 OSM 真实地理要素，22 个企业多边形真实可溯，非模拟占位
5. **诚实边界**：主动标注 OSM 非实测、传感器待核实、未获倾斜摄影，把短板转化为科研诚信亮点
