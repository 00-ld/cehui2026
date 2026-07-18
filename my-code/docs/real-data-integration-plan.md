# 真实地理数据与气象接入实施方案

> 本方案为化工园区危险气体扩散溯源系统接入"真实地理底图 + 真实园区布局 + 真实气象数据"的落地依据，面向测绘类开发比赛合规要求（CGCS2000 国家坐标系、官方授权底图、完整数据溯源链路）。实施前已对现有代码做全量备份（`localhost-backup-20260702-223401.tar.gz`）。

## 1. 背景与目标

当前系统的地图与数据存在以下合规缺口：

| 层面 | 现状 | 缺口 |
| --- | --- | --- |
| 2D 底图 | `frontend/public/maps/real-park-dom.jpg`（真实 DOM 影像） | 未做正式地理配准，原点 `118.78°E,32.04°N` 为手工指派的平地球近似 |
| 坐标系 | `frontend/src/data/coordinate.js` 平地球近似 | 非 CGCS2000，无投影，测绘合规不达标 |
| 园区身份 | 匿名 DOM 园区 | 无真实园区名称、企业名录、装置档案 |
| 园区布局 | `realMapAssets.js` 人工解译硬编码 | 无真实企业名/危化品名录，不可溯源 |
| 气象 | `QWeatherService.java` 已有桩，无 key | 默认返回空，扩散模型跑在仿真风场上 |
| 浓度/预警 | 全部 `source=simulation` | 公网无法获取真实化工园区浓度数据（涉密） |

目标：以**南京江北新材料科技园**为原型，接入天地图 CGCS2000 底图、公开名录数字化布局、和风天气实时气象，使扩散/溯源模型运行在真实风场与真实地理底图之上，并建立完整数据溯源链路。

## 2. 数据源核实结论

### 2.1 天地图（Tianditu）
- 注册入口：`https://www.tianditu.gov.cn/`（开发资源 → 申请 Key，得到 32 位 `tk`）。
- 坐标系：原生 **CGCS2000（EPSG:4490）**，非 GCJ02。瓦片两套后缀：`_c` = 经纬度（4490），`_w` = Web 墨卡托（3857）。
- 关键图层：`img_w`（卫星影像）、`cia_w`（影像注记）、`vec_w`（矢量）、`cva_w`（矢量注记）。
- 瓦片 URL 模板：`https://t{s}.tianditu.gov.cn/img_w/wmts?...&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}&tk=KEY`（`s` 取 0–7）。
- 合规：国家地理信息公共服务平台官方授权底图，测绘比赛视角合规性最高；瓦片仅在线引用，不得二次分发。

### 2.2 公开真实园区：南京江北新材料科技园
- 园区有生产、经营企业 130 余家，含中石化、巴斯夫等 20 多家世界 500 强，连续三年全国化工园区 30 强。
- 管委会环评公示 PDF 披露精确地块编号、四至邻企、占地面积（如 "Y07-2-2 地块 113910.39 m²"），数字化重建所需信息可得性强。
- 经纬度范围（主体核心区，最终以官方规划图四至为准）：约 118.68°E–118.85°E，32.06°N–32.16°N。
- 来源：`https://njna.nanjing.gov.cn/tzxq/cyzt/201711/t20171106_618332.html` 及环评公示 PDF。
- 备选：上海化学工业区（`https://www.scip.com.cn/yuanqu/ruzhu.html`）。

### 2.3 和风天气（QWeather）
- 入口：`https://dev.qweather.com/`，认证支持 JWT 与 API KEY。
- 实时接口 `/v7/weather/now` 返回 `windSpeed`/`windDir`/`wind360`/`temp`/`humidity`/`pressure`/`obsTime`，覆盖扩散模型所需全部气象字段。
- 新版 host：`https://{projectId}.qweatherapi.com`（旧 `devapi.qweather.com` 已过时）。
- 项目现状：`QWeatherService.java` 已实现 key/bearer 双模式、kmh→m/s、hpa→kpa 换算，仅缺 key 与 location 配置。

### 2.4 坐标系合规要点
- CGCS2000（4490）与 WGS84（4326）椭球差异厘米级，日常近似相等，但 UI/文档必须显式声明 CGCS2000，不得混标 WGS84。
- 前端自绘方案：用 Web 墨卡托把 CGCS2000 经纬度投影到 Canvas，瓦片层用 `img_w`（3857）直接拼接对齐，无需第三方 GIS 库。

## 3. 地图技术栈取舍

**推荐：保留 Canvas 自绘，新增天地图瓦片拉取层，不引入 Leaflet/Mapbox。**

| 维度 | 自绘+天地图瓦片（推荐） | Leaflet | Mapbox |
| --- | --- | --- | --- |
| 合规叙事 | 自研地理配准 + 显式 CGCS2000 投影，"测绘"含金量高 | 第三方库代理加载，叙事弱 | 国外商业库，CGCS2000 叙事弱 |
| 与现有代码 | 复用 Canvas 渲染管线与 `realMapAssets.js` | 需重写 2D 视图 | 需重写 + token |
| 工作量 | 中 | 中 | 大 |

Leaflet 仅作"自绘瓦片性能不达标"的兜底备选。

## 4. 分阶段里程碑

### M1 气象启用（风险最低，先行）
- 配置 `application.yml`：`qweather.api-key`/`location`/`api-host`/`auth-mode`。
- 新增 `WeatherFetchJob`（`@Scheduled` 每 10–15 分钟）调用 `QWeatherService.fetchCurrentWeather()` 写入 `environment_reading`，`source=real:qweather`。
- `ChemicalApplication` 加 `@EnableScheduling`。
- `QWeatherService` source 标记改为 `real:qweather`，默认 host 注释更新。
- 算法侧改为从 DB 取最新 real 气象记录填充 `windSpeed`/`windDirection`/`ambientTemperature`/`humidity`。
- 验证：`GET /api/environment-reading/latest` 返回近 10 分钟内、`source=real:qweather` 的记录；算法用真实风场跑一次扩散，风羽方向与 `wind360` 一致。

### M2 坐标系合规改造
- 重写 `frontend/src/data/coordinate.js` 为 CGCS2000→Web 墨卡托正反投影，原点改 QGIS 配准值。
- 验证：点击地物经纬度与天地图在线地图误差 < 1e-5 度；`worldToGeo`/`geoToWorld` 往返闭合误差 < 0.1m。

### M3 园区布局数字化
- QGIS 在天地图卫星上数字化南京江北新材料科技园核心区，导出 GeoJSON（EPSG:4490）。
- 新增 `enterprise`/`hazardous_material`/`park_zone`/`facility` 表；`sensor`/`monitor_point` 坐标改 CGCS2000 经纬度。
- 改 `realMapAssets.js` 为真实园区坐标；写 `docs/park-layout-digitization.md` 记录来源 URL。
- 验证：园区边界 GeoJSON 叠在卫星影像上与可见围墙/道路吻合；企业属性可溯源到管委会 PDF。

### M4 底图替换为天地图瓦片（已完成）
- 新建 `frontend/src/utils/tiandituTile.js`：地图米坐标→CGCS2000 经纬度→Web 墨卡托→瓦片 XYZ，img_w 影像 + cia_w 注记双层叠加，瓦片缓存 + 视口可见瓦片计算 + z 级自适应缩放。
- `useSmartMapBaseCanvas.ts` 的 `drawSmartMapGround` 接入瓦片层：tk 启用时画瓦片作底图，瓦片未加载完/未配置时回退 DOM 贴图（优雅降级）。
- **接入方式：dev server / nginx 代理**（非前端直连）。前端请求 `/tianditu/{layer}/{z}/{x}/{y}`，由 `vite.config.ts` 代理转发到 `https://t0.tianditu.gov.cn` 并注入服务端 tk。
- **密钥安全**：服务端 tk 仅存 `frontend/.env.local` 的 `TIANDITU_SERVER_TK`（gitignored，非 VITE_ 前缀不进 bundle），生产由 nginx 同样配置反代注入。
- 验证（2026-07-03 实测通过）：`curl http://localhost:5173/tianditu/img_w/14/13595/6648` → HTTP 200，13457 bytes，`image/jpg`，有效南京卫星瓦片；`vue-tsc` 0 错误。

#### 生产部署：nginx 天地图代理
nginx 需加同样配置，把前端 `/tianditu/` 请求反代到天地图并注入服务端 tk：
```nginx
location ~ ^/tianditu/([^/]+)/(\d+)/(\d+)/(\d+)$ {
    # /tianditu/img_w/14/13595/6648 -> /img_w/wmts?...&tk=$TIANDITU_SERVER_TK
    proxy_pass https://t0.tianditu.gov.cn/$1/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=$1&STYLE=default&TILEMATRIXSET=w&FORMAT=tiles&TILEMATRIX=$2&TILEROW=$4&TILECOL=$3&tk=$TIANDITU_SERVER_TK;
    proxy_set_header Host t0.tianditu.gov.cn;
    proxy_ssl_server_name on;
}
```
服务端 tk 通过 nginx 环境变量 `$TIANDITU_SERVER_TK` 注入，不写进 nginx 配置文件明文。

### M5 文档与溯源收口
- `docs/dataset-sources.md` 新增"天地图底图""园区布局""和风气象"三章节。
- 废弃 `docs/real-dom-map-sensor-layout.md` 指向新文档；全链路 `source` 字段 audit 确认无 simulation 误标。

## 5. 关键文件清单（按层）

**地图层**：`frontend/src/views/smart_map/index.vue`、新增 `frontend/src/utils/tiandituTile.js`、`.env`（`VITE_TIANDITU_*`）。
**坐标层**：`frontend/src/data/coordinate.js`（重写）、`frontend/src/data/realMapAssets.js`（真实园区坐标）。
**数据层**：`deploy/mysql/init.sql`、新增 `deploy/mysql/migrations/V2__real_park_layout.sql`、新增 `docs/park-layout-digitization.md`。
**气象层**：`backend/src/main/resources/application.yml`、新增 `backend/src/main/java/com/at/job/WeatherFetchJob.java`、`backend/src/main/java/com/at/service/QWeatherService.java`、`backend/src/main/java/com/at/ChemicalApplication.java`（`@EnableScheduling`）、`algorithm/diffusion/phase1_diffusion.py`。
**文档层**：`docs/dataset-sources.md`、`docs/real-dom-map-sensor-layout.md`。

## 6. 数据溯源规范

每类真实数据接入时必须在 `docs/dataset-sources.md` 记录：

| 数据类 | 必记字段 |
| --- | --- |
| 天地图底图 | 来源 URL、申请账号、tk 创建日期、坐标系 CGCS2000(4490)/瓦片 3857、许可证、适用边界（仅展示/不可二次分发）、日调用配额 |
| 园区布局 | 来源 URL（管委会 PDF/企业官网）、采集时间、坐标系、数字化工具与版本、控制点数量与残差、适用边界（公开名录数字化，非保密装置坐标） |
| 和风气象 | 来源、账号、API 版本 v7、点位 CGCS2000 经纬度、许可证、适用边界（实时观测/非预报，10 分钟刷新） |

## 7. 合规红线与风险

- **数据敏感性**：仅数字化公开名录与可见围墙，不收录未公开的装置内部精确坐标/实时储量；企业内部细节标 `public-reference` 或 `simulation`。
- **天地图额度**：瓦片客户端缓存 + 视口按需加载，避免演示被限流；key 仅放 `.env` 不入库。
- **坐标系展示**：UI/文档一律标 CGCS2000，禁止混标 WGS84 或"经纬度"含糊表述。
- **和风 host**：必须用新 `*.qweatherapi.com`，旧 `devapi.qweather.com` 将 404。
- **真实性表述**：禁止把合成/模拟数据表述为"真实实测"；所有真实数据必须有可点击来源链路。
