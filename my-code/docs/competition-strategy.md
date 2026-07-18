# 测绘学科大赛改造作战路线

> 本文档是智孪安澜——融合多源感知、扩散溯源与疏散决策的化工园区数字孪生平台面向**全国大学生测绘学科创新创业智能大赛（开发设计竞赛·创新开发比赛）**的改造作战依据。
> 基于 2026-07-05 真实家底盘点、2026-07-06 赛事切换制定，所有判断有代码/文档/记忆溯源。
>
> 核心约束（用户 2026-07-06 确认）：
> - 比赛级别 = 全国大学生测绘学科创新创业智能大赛（中国测绘学会教育工作委员会主办），报**开发设计竞赛→创新开发比赛**子赛项
> - 软件要求 = **不限软件**（与超图杯不同，本赛事不强制指定 GIS 厂商）；主动选用 SuperMap iClient3D for WebGL 作为国产 GIS 三维引擎，体现国产化与工程完整性
> - 三维深度 = 能演示即可（不当核心卖点，省精力补测绘叙事）
> - iPortal 8.130.175.232:18190 = 别人受限服务，不能改发布，**必须自建不依赖它的三维**
>
> **赛事规则查证（2026-07-06 csgpc.org 一号通知）**：
> 开发设计竞赛"围绕测绘地理信息技术应用自主创新开发"，提交"软件(系统)或软硬件结合作品开发技术报告电子版(A4)"，
> 正式比赛时需准备自主开发软件源代码备查并回答评委提问。**不限软件**。
> **结论：三维技术栈保留 SuperMap iClient3D for WebGL**（`@supermap/iclient3d-webgl` v11.1.4，npm 可装），作为"主动选用国产GIS软件"的工程亮点，而非硬性合规要求。

---

## 1. 全局诊断：家底与短板

### 1.1 真实家底（已经很强，不用再"做更多"）

| 维度 | 现状 | 评级 |
| --- | --- | --- |
| 算法 | 扩散(PINN+物理锚点)/溯源(EKI+粒子滤波12000粒子)/规划(D* Lite)/YOLO11m，10 个 API 端点 | ⭐⭐⭐⭐ |
| 真实数据验证 | Prairie Grass 8172 条 + BTEX 65 条真实外场数据，诚实标注 BTEX 溯源 500m 未通过 | ⭐⭐⭐ |
| 气象 | 和风天气实时入库 source=real:qweather，10 分钟刷新 | ⭐⭐⭐ |
| 坐标系 | CGCS2000(EPSG:4490) + Web 墨卡托正反投影，往返误差 1.9e-9 m | ⭐⭐⭐⭐ |
| 底图 | 天地图 CGCS2000 卫星瓦片，代理模式 tk 不泄露 | ⭐⭐⭐⭐ |
| 园区布局 | OSM 324 个真实设施（facility.geojson），前端二维精选 122 个 | ⭐⭐⭐ |
| 二维地图 | Canvas 自绘 + 设施/传感器/浓度场/路径 | ⭐⭐⭐ |
| 后端工程 | 20+ 接口，14 张表，分层清晰，统一响应封装 | ⭐⭐⭐ |

### 1.2 三个短板（按致命程度排序）

#### 短板 1（致命）：三维 iframe 嵌别人页面，不可控不可溯

- 现状：`frontend/src/views/screen/index.vue` iframe 引用 `http://8.130.175.232:18190/iportal/apps/mapdashboard/v2/index.html?id=1782865708`
- 探测结果（2026-07-05）：该 iPortal `services.json` 返回空 `[]`，无公开服务接口；是别人配好的大屏页面
- 评委视角：问"三维模型数据来源/精度/坐标系/控制点残差"→ 答不上来 → 穿帮
- 文档缺口：`docs/项目总体要求.md` 第 41 行要求"后端为 iPortal 提供标准化 JSON 数据接口"，现状未实现
- **iPortal 是别人受限服务**：不能在其上发布自己的三维场景，必须自建

#### 短板 2（中）：测绘含金量叙事没立起来

- 做了 CGCS2000 投影、天地图合规底图、OSM 真实设施——都是测绘硬功夫
- 但在申报书/演示里讲成"功能列表"而非"测绘工程"
- 缺：地图制图规范说明、空间分析流程图、坐标溯源链路图、精度评定表

#### 短板 3（中）：真实数据验证的"失败结果"没包装成亮点

- BTEX 溯源 500m 未通过、Prairie Grass 浓度形状 FAC2=0.30 未达标
- 这是诚实资产，现在看着像"没做完"
- 应包装成"科研诚信：主动标注边界 + 失败即 sys.exit(1)"亮点（记忆已确认策略，未落地到演示叙事）

---

## 2. 改造路线（三阶段，按致命程度排序）

### 第一阶段：补三维测绘含金量（解决短板 1，最致命）

**目标**：把"iframe 嵌别人页面"换成"自研可控的测绘合规三维"，能演示即可。

#### 1.1 三维数据来源（合规公开数据自研，不用真实倾斜摄影）

| 数据层 | 来源 | 坐标系 | 许可证 |
| --- | --- | --- | --- |
| 三维底图 | 天地图三维白模/地形 `ter_w` + 影像 `img_w` | CGCS2000 | 官方授权，仅在线引用 |
| 建筑白模 | OSM building 轮廓（facility.geojson 已有 324 个）按 building:levels 拉伸 | EPSG:4490 | ODbL |
| 设施标注 | 现有 realMapAssets.js 122 个真实设施（二维精选） | 局部米→CGCS2000 | ODbL |

诚实表述口径（写入申报书）：
> "本项目未获取化工园区真实倾斜摄影数据（涉密受限）。基于天地图 CGCS2000 三维底图与 OpenStreetMap 建筑轮廓，自研构建园区三维白模，坐标系严格采用 CGCS2000(EPSG:4490)，与二维视图共用统一坐标映射。"

#### 1.2 技术栈：SuperMap iClient3D for WebGL

- 用户已选定（与 SuperMap 生态一致，iServer 8090 / iPortal 8190 已有部署记忆）
- 加载天地图三维服务 + OSM 建筑 3D Tiles
- **不部署到 8.130 那个别人的 iPortal**，部署到自己的 iServer 或前端自承载

#### 1.3 后端补 iPortal JSON 数据接口（项目总体要求第 41 行要求）

- 新增 `backend/src/main/java/com/at/controller/SceneDataController.java`
- 端点：`GET /api/scene/facilities`、`GET /api/scene/sensors`、`GET /api/scene/concentration`、`GET /api/scene/leak-source`
- 返回标准化 JSON，供三维场景消费，与二维视图共用同一套真实数据源
- 这样三维数据可溯、可控、可演示数据流

#### 1.4 替换 iframe 为自研三维路由

- 新增 `frontend/src/views/screen/RealScene3D.vue`（iClient3D 自研三维）
- `frontend/src/views/screen/index.vue` 改为路由分发：默认指向自研三维，iPortal iframe 降级为"备用大屏"
- 诚实标注：自研三维为 CGCS2000 白模，iPortal 为第三方场景仅作可视化备份

**第一阶段产出**：可演示、数据可溯、坐标系合规、不依赖别人 iPortal 的三维场景。

---

### 第二阶段：测绘叙事打磨（解决短板 2，性价比最高）

**目标**：把已有 GIS 硬功夫讲成"测绘工程"而非"功能列表"。

#### 2.1 地图制图规范说明文档

新增 `docs/cartography-spec.md`：
- 坐标系：CGCS2000(EPSG:4490)，椭球参数，与 WGS84 差异厘米级
- 投影：Web 墨卡托(EPSG:3857)正反投影
- 精度评定表：原点 worldToGeo(0,0) 精确返回 (118.776725, 32.274449)，往返闭合误差 1.9e-9 m
- 控制点：OSM 真实经纬度，无地理配准残差（N/A 已记录）
- 比例尺与瓦片层级：z=16 在南京纬度分辨率约 2.4 m/px

#### 2.2 空间分析流程图

新增 `docs/spatial-analysis-flow.md`：
- 扩散场插值 → 浓度等值线 → 溯源搜索网格 → 路径规划阻断
- 每步标注用到的空间分析方法（IDW 插值、等值线追踪、网格搜索、D* Lite 栅格阻断）

#### 2.3 数据溯源链路图

从 `docs/dataset-sources.md` 提炼成一页可视图：
- 天地图 / OSM / 和风天气 / BTEX / Prairie Grass 各自 来源→接入→坐标系→许可证

**第二阶段产出**：申报书和演示能讲出"测绘工程"叙事，评委看到 GIS 深度。

---

### 第三阶段：诚实资产转化亮点（解决短板 3，演示加分）

**目标**：把"失败结果"包装成"科研诚信 + 工程严谨"。

#### 3.1 验证证据矩阵

从 `docs/algorithm-verification-report.md` 提炼成演示对照表：
| 算法 | 真实数据 | 结果 | 诚实标注 |
| --- | --- | --- | --- |
| 扩散 | Prairie Grass Sy 验证 | 通过（横风向宽度） | 仅横风向，非绝对浓度 |
| 溯源 | BTEX SF6 | 500m 未通过（894m/2290m） | 失败即 sys.exit(1) |
| 溯源 | Prairie Grass 弧线 | 位置 80m 内 95.6%，FAC2=0.30 未达标 | limited_pass_location_only |

#### 3.2 失败即退出机制

- BTEX 溯源 `sourceLocalizationPassed500m=false` 时退出码 1
- 演示话术："我们宁可报告失败也不伪造通过——这是科研诚信，也是工程严谨"

**第三阶段产出**：诚实短板转化为科研诚信亮点，全国赛评委认可。

---

## 3. 不做的事（防止过度投入）

- ❌ 不自采无人机倾斜摄影（成本高、化工园区禁飞、不现实）
- ❌ 不申请南京涉密倾斜摄影数据（审批不可控，拿不到）
- ❌ 不把三维做成核心卖点（用户确认"能演示即可"）
- ❌ 不引入 Cesium/Three.js 切换技术栈（已选 iClient3D）
- ❌ 不继续依赖 8.130 别人的 iPortal（受限、不可控）

---

## 4. 风险与诚实红线

- **三维白模精度**：OSM 建筑轮廓是众包数据，与现场实测存在偏差，申报书必须标注"非保密装置精确坐标"
- **iClient3D 授权**：SuperMap iClient3D for WebGL 需确认授权方式，若需商业授权则评估替代方案
- **天地图三维服务覆盖**：南京江北园区是否被天地图三维白模覆盖需实测，未覆盖则退化为地形+影像+OSM 拉伸
- **诚实红线**：禁止把合成/模拟数据表述为"真实实测"；禁止把 OSM 白模表述为"倾斜摄影实景三维"；所有真实数据必须有可点击来源链路

---

## 5. 推进顺序建议

1. **第一阶段 1.3 后端 JSON 接口**（最低风险，纯后端增补，立即可做）
2. **第一阶段 1.1-1.2 三维数据 + iClient3D MVP**（验证可行性，先跑通一个能转能看的场景）
3. **第二阶段 2.1 制图规范文档**（不依赖代码，可并行）
4. **第一阶段 1.4 替换 iframe**（MVP 验证后）
5. **第二阶段 2.2-2.3 + 第三阶段**（叙事打磨，演示前完成）

每一步完成后更新本文档对应章节为"已完成"，并记录验证记录。

---

## 6. 推进进度（2026-07-05 更新）

### 第一阶段：补三维测绘含金量 — ✅ 已完成

| 子项 | 状态 | 产出 |
| --- | --- | --- |
| 1.1 三维数据来源 | ✅ | 复用天地图 CGCS2000 影像 + OSM 设施 GeoJSON（EPSG:4490） |
| 1.2 iClient3D 接入 | ✅ | `@supermap/iclient3d-webgl` v11.1.4 npm 包，本地脚本动态加载 |
| 1.3 后端 JSON 接口 | ✅ | `backend/src/main/java/com/at/controller/SceneDataController.java`，4 端点（facilities/enterprises/sensors/meta） |
| 1.4 前端自研三维 | ✅ | `frontend/src/views/screen/RealScene3D.vue` + `screen/index.vue` 路由分发（自研默认，iPortal 备用） |
| 1.5 iClient3D 部署文档 | ✅ | `docs/iclient3d-setup.md` |
| 1.6 类型声明 | ✅ | `frontend/src/types/iclient3d.d.ts` |

**验证**：`vue-tsc --noEmit` 通过，无类型错误。

**待用户操作**：将 SuperMap iClient3D for WebGL 压缩包的 `Cesium/` 目录解压到 `frontend/public/iclient3d/Cesium/`（见 `docs/iclient3d-setup.md`）。未部署时三维组件自动降级到 iPortal 备用大屏。

### 第二阶段：测绘叙事打磨 — ✅ 已完成

| 子项 | 状态 | 产出 |
| --- | --- | --- |
| 2.1 制图规范文档 | ✅ | `docs/cartography-spec.md`（坐标系/投影/精度评定/控制点/数据溯源） |
| 2.2 空间分析流程图 | ✅ | `docs/spatial-analysis-flow.md`（扩散→等值线→溯源→路径阻断链路） |
| 2.3 数据溯源链路图 | ✅ | 已含于 `cartography-spec.md` 第 5 节 |

### 第三阶段：诚实资产转化亮点 — ✅ 已完成

| 子项 | 状态 | 产出 |
| --- | --- | --- |
| 3.1 验证证据矩阵 | ✅ | `docs/honest-verification-matrix.md`（一页纸对照表 + 演示话术） |
| 3.2 失败即退出机制 | ✅ | 已提炼 BTEX 500m sys.exit(1) 亮点包装 |

---

## 7. 下一轮可做（演示前补强）

- [ ] 实际部署 iClient3D 资源到 `frontend/public/iclient3d/Cesium/` 并跑通三维场景
- [x] 三维场景接浓度场/泄漏源图层（2026-07-07 完成，见下方"三维浓度场/泄漏源图层"小节）
- [x] 申报书按测绘学科大赛开发设计竞赛要求撰写（`docs/申报书-开发技术报告.md` 已按测绘工程流程重组）
- [ ] PPT 演示稿（项目书优先，PPT 随后）
- [ ] 三维场景截图/录屏用于申报书

### 三维浓度场/泄漏源图层（2026-07-07 完成）

`frontend/src/views/screen/RealScene3D.vue` 在原底图+白模+传感器三层基础上，新增第四、五层：

| 图层 | 数据来源 | 渲染方式 |
| --- | --- | --- |
| 浓度场 | 前端直调 `/algorithm-api/api/diffusion/simulate`（演示 CO 场景） | 取最后一帧 cells，按 concentration/level 渲染为三维 box 柱体，danger 红/warning 黄/affected 气体色 |
| 泄漏源 | 前端直调 `/algorithm-api/api/inversion/solve` | `estimatedSource.mapPoint` 红色锥标 + 概率圆（confidenceRadius 不确定性量化） |

**关键设计**：
- 复用 `frontend/src/api/algorithm.ts` 的 `runDiffusionSimulation` / `runAnalyticSourceInversion` 封装，vite 代理自动注入 `X-API-Key`，不经后端
- 演示参数用固定 CO 场景 + `realMapAssets` 真实设施/道路 + `coordinate.js` 地图常量构造 payload
- 诚实降级：算法服务未起/未配置时只显示底图+白模+传感器，状态条提示"算法服务未就绪"，不报错不阻塞三维
- 用户主动点击"加载应急场景图层"按钮触发，避免页面进入即长时间等待算法计算
- 局部米→CGCS2000 经纬度复用 `localToWorld`（与传感器落点同款 Web 墨卡托反投影）

**验证**：`vue-tsc --noEmit` 通过，无类型错误。待 iClient3D 资源部署 + 算法服务启动后可端到端演示。

## 8. 预存环境问题（非本轮范围）

- `backend/pom.xml` 的 `maven-compiler-plugin` 的 `annotationProcessorPaths` 中 lombok 未指定 version，导致命令行 `mvn compile` 时 Lombok 注解处理器不生效（`@Slf4j` 的 `log`、`@Data` 的 getter 找不到）。IDE 内编译正常。这是项目预存问题，与本轮改动无关，未修复以避免影响其他工作。
