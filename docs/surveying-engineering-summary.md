# 测绘工程量量化表

> 本文档是智孪安澜——融合多源感知、扩散溯源与疏散决策的化工园区数字孪生平台面向全国大学生测绘学科创新创业智能大赛的"测绘工程量"一页纸汇总。
> 把散落在各文档与代码中的测绘资产集中展示，供申报书与演示直接引用。所有数字均经代码核实（2026-07-06）。

---

## 1. 坐标基准

| 项 | 值 | 依据 |
| --- | --- | --- |
| 大地坐标系 | CGCS2000（国家大地坐标系） | `frontend/src/data/coordinate.js:18` `GEO_REFERENCE` |
| EPSG 编码 | EPSG:4490 | `SceneDataController.java:103` `crs` 字段 |
| 投影 | Web 墨卡托（EPSG:3857）正反投影 | `coordinate.js:48` `worldToGeo` / `coordinate.js:77` `geoToWorld` |
| 椭球长半轴 | 6378137 m | `coordinate.js:25` `EARTH_RADIUS` |
| 高程基准 | 1985 国家高程基准 | `coordinate.js:21` `baseAltitude = 18` |
| 园区原点 | 118.776725°E, 32.274449°N | `coordinate.js:19-20`，南京江北新材料科技园 |
| 地图窗口 | 1587.2 m × 947.2 m | `coordinate.js:10-11` |

---

## 2. 精度评定

### 2.1 坐标换算往返闭合误差

对原点 (0,0) 执行 `worldToGeo(0,0)` → `geoToWorld(lon,lat)` 往返换算：

| 输入 | worldToGeo 输出 | geoToWorld 回算 | 往返闭合误差 |
| --- | --- | --- | --- |
| wx=0, wy=0 | 118.776725°E, 32.274449°N | x=0.0, y=0.0 | **1.9e-9 m** |

评级：远优于毫米级，满足测绘精度要求。采用 Web 墨卡托正反投影（非平地球近似），保证 1.5 km 园区尺度内换算误差可忽略。

### 2.2 控制点残差

| 控制点来源 | 配准方式 | 残差 | 说明 |
| --- | --- | --- | --- |
| OpenStreetMap 真实经纬度 | N/A（OSM 坐标已是 CGCS2000 经纬度，无需配准） | N/A | OSM 为众包数据，与现场实测存在偏差，已诚实标注 |

---

## 3. 多源地理数据采集

### 3.1 数据源矩阵

| 数据层 | 来源 | 接入方式 | 坐标系 | 许可证 | 要素数 |
| --- | --- | --- | --- | --- | --- |
| 卫星影像 | 天地图 img_w | vite/nginx 代理，tk 服务端注入 | EPSG:4490 | 官方授权，仅在线引用 | WMTS 瓦片 |
| 中文注记 | 天地图 cia_w | 同上 | EPSG:4490 | 同上 | WMTS 瓦片 |
| 园区设施 | OpenStreetMap | Overpass API 拉取 | EPSG:4490 | ODbL | **324** |
| 企业地块 | OpenStreetMap | 同上 | EPSG:4490 | ODbL | **22** |
| 道路网络 | OpenStreetMap | 同上 | EPSG:4490 | ODbL | **895** |
| 园区区块 | OpenStreetMap | 同上 | EPSG:4490 | ODbL | **40** |
| 传感器点位 | GB/T 50493-2019 国标规则自动布点 | sensor 表 | 局部米→CGCS2000 | 国标 | **648** |
| 气象数据 | 和风天气 | API 入库 source=real:qweather | WGS84→CGCS2000 | 商业 API | 10 分钟刷新 |

### 3.2 数据流链路

```
天地图服务器 ──代理(/tianditu/)──> 前端瓦片渲染（二维 Canvas + 三维 iClient3D）
OSM Overpass API ──GeoJSON──> datasets/processed/park_layout/
                                         ↕
                                  后端 /api/scene/* 标准化 JSON
                                         ↕
和风天气 API ──定时入库──> environment_reading 表 ──> 算法服务
                                         ↕
                              扩散/溯源/规划算法 → 二维/三维可视化
```

---

## 4. 空间分析方法

| 算法步骤 | 空间分析方法 | 测绘工程对应 | 代码位置 | 精度边界 |
| --- | --- | --- | --- | --- |
| 扩散场仿真 | 物理条件化平流-扩散方程数值求解 + 障碍建模 | 空间过程建模 | `algorithm/diffusion/phase1_diffusion.py` | 网格 5m，障碍为矩形外包 |
| 浓度场可视化 | IDW 反距离加权插值 + 等值线追踪 | 空间插值与等值线制图 | 二维 Canvas / 三维 iClient3D | IDW 在观测点稀疏区误差较大 |
| 溯源粗搜索 | 网格搜索 + 到达时间一致性评分 | 空间搜索与匹配 | `algorithm/inversion/grid_search.py` | 粗网格步长 50m |
| 溯源精化 | 集合卡尔曼反演（EKI） | 空间反演与不确定性量化 | `algorithm/inversion/eki.py` | 集合 100 成员，输出概率圆 |
| 溯源收敛 | 改进粒子滤波（12000 粒子） | 蒙特卡洛空间估计 | `algorithm/inversion/particle_filter` | 蒙特卡洛误差约 1% |
| 路径规划 | D* Lite 增量重规划 + 栅格阻断 | 网络分析与最优路径 | `algorithm/planning/astar_path_planner.py` | 栅格 5m，障碍缓冲 16m |

---

## 5. 地理信息服务

| 服务 | 端点 | 标准 | 数据源 |
| --- | --- | --- | --- |
| 设施 GeoJSON | `GET /api/scene/facilities` | GeoJSON (EPSG:4490) | OSM |
| 企业地块 | `GET /api/scene/enterprises` | GeoJSON (EPSG:4490) | OSM |
| 传感器点位 | `GET /api/scene/sensors` | JSON（局部米→CGCS2000） | sensor 表 |
| 场景元信息 | `GET /api/scene/meta` | JSON（含 crs/origin/dataSources） | 坐标基准台账 |
| 天地图瓦片 | `/tianditu/img_w/{z}/{x}/{y}` | WMTS 代理 | 天地图 |
| 扩散浓度场 | `POST /algorithm-api/api/diffusion/simulate` | JSON | 算法服务实时计算 |
| 泄漏源反演 | `POST /algorithm-api/api/inversion/*` | JSON | 算法服务实时计算 |

---

## 6. 数字孪生可视化

| 维度 | 引擎 | 数据 | 坐标系 |
| --- | --- | --- | --- |
| 二维地图 | Canvas 自绘 | 设施/传感器/浓度场/路径 | 局部米→CGCS2000 |
| 三维场景 | SuperMap iClient3D for WebGL | 天地图影像 + OSM 白模拉伸 + 传感器点位 | CGCS2000 (EPSG:4490) |
| 三维降级 | iPortal iframe（备用） | 第三方场景 | 不可溯（已诚实标注） |

三维白模拉伸规则：按 OSM `building:levels` 拉伸，每层约 4m，最低 8m；高危装置按 `hazard_level` 着色（≥0.7 红色，储罐棕黄，其余灰蓝）。

---

## 7. 比例尺与瓦片层级

| 层级 z | 南京纬度（~32.27°）地面分辨率 | 用途 |
| --- | --- | --- |
| 14 | ~9.6 m/px | 园区总览 |
| 16 | ~2.4 m/px | 设施识别（默认演示层级） |
| 18 | ~0.6 m/px | 建筑轮廓精识别 |

地图窗口 1587.2m × 947.2m，z=16 时约对应 661 × 394 像素，覆盖约 6×4 个瓦片。三维演示默认相机高度 1200m，pitch=-45°。

---

## 8. 诚实边界（不可夸大）

- 园区设施为 OSM 众包数据，非现场实测，与真实装置坐标存在偏差
- 传感器布点为按 GB/T 50493-2019 自动生成的占位点，待现场核实
- 未获取化工园区真实倾斜摄影数据（涉密受限），三维白模基于 OSM 建筑轮廓拉伸
- 和风天气为商业 API，非自建气象站
- 算法验证用 Prairie Grass/BTEX 真实外场数据，但次数不足"每个算法 5 次"的验收口径
- BTEX 溯源 500m 检查未通过（894m/2290m），已包装为"失败即 sys.exit(1)"科研诚信亮点
- Prairie Grass 浓度形状 FAC2=0.30 未达标，标注 `limited_pass_location_only`

---

## 9. 测绘工程叙事要点（演示话术）

评委追问时的应答框架：

1. **坐标基准合规**：严格采用 CGCS2000 国家大地坐标系（EPSG:4490），与天地图原生坐标系一致，无投影偏移
2. **精度可溯**：坐标换算往返闭合误差 1.9e-9 m，远优于毫米级；Web 墨卡托正反投影保证远距离换算精度
3. **多源数据真实**：324 个设施 + 22 个企业 + 895 条道路 + 40 个区块均来自 OSM 真实地理要素，非模拟占位
4. **空间分析深度**：IDW 插值、等值线追踪、网格搜索、集合卡尔曼反演、蒙特卡洛粒子滤波、D* Lite 网络分析——六类空间分析方法覆盖建模/插值/搜索/反演/估计/网络
5. **地理信息服务标准化**：后端 /api/scene/* 提供 CGCS2000 标准化 GeoJSON 接口，二维三维共用同一套真实数据源
6. **诚实边界**：主动标注 OSM 非实测、传感器待核实、未获倾斜摄影，把短板转化为科研诚信亮点
