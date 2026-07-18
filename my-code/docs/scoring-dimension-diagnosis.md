# 评分维度诊断报告

> 参赛赛事：全国大学生测绘学科创新创业智能大赛·开发设计竞赛·创新开发比赛
> 评分维度来源：赛事官方通知（中国测绘学会教育工作委员会），西南交大转发原文
> 诊断依据：代码实证（file:line 标注），非文档转述
> 诊断时间：2026-07-07

---

## 官方评分维度原文

> 评委根据作品的**创新性、先进性、工作量、功能设计合理性、操作友好程度、美观性、实用性、可行性**等指标评阅报告、设计方案和设计模型等，结合听取汇报（观看演示）和质疑等环节综合评定成绩。

八个维度：创新性 / 先进性 / 工作量 / 功能设计合理性 / 操作友好程度 / 美观性 / 实用性 / 可行性。

---

## 维度诊断

### 1 创新性

**评级：强**

| 创新点 | 证据 |
| --- | --- |
| 测绘工程主线化 | 把 GIS 从辅助工具提升为贯穿全流程主线，coordinate.js CGCS2000 换算 + RealScene3D.vue iClient3D + SceneDataController 标准化 GeoJSON |
| 物理-PINN 混合扩散 | 以高斯烟羽-烟团为物理基准 + PINN 代理 + 条件化平流-扩散，`algorithm/diffusion/phase1_diffusion.py` |
| EKI + 12000 粒子两阶段溯源 | 集合卡尔曼反演量化不确定性 + 蒙特卡洛收敛，`algorithm/inversion/eki.py`、`particle_filter` |
| 失败即退出诚信机制 | BTEX 500m 未通过 sys.exit(1)，`algorithm/inversion/validate_prairie_grass_source_inversion.py:70` |
| 国产 GIS 引擎自研三维 | SuperMap iClient3D for WebGL 自研构建，`frontend/src/views/screen/RealScene3D.vue` |

**可补强**：申报书第 7 章已列 6 个创新点，但"测绘主线化"这个最大创新点在演示开场要前置讲清，否则评委第一眼看不出。

---

### 2 先进性

**评级：强**

| 技术点 | 先进性体现 | 证据 |
| --- | --- | --- |
| PINN 物理信息神经网络 | 2019 年 RAISSI 提出的前沿方法，用于扩散代理 | `algorithm/deep_learning/` |
| 集合卡尔曼反演 EKI | 不确定性量化领域主流方法 | `algorithm/inversion/eki.py` |
| D* Lite 增量重规划 | 动态环境路径规划经典算法（KOENIG 2002） | `algorithm/planning/astar_path_planner.py` + `evacuation_runner.py` |
| CGCS2000 + Web 墨卡托正反投影 | 国家法定坐标系 + 球面投影，非平地球近似 | `frontend/src/data/coordinate.js:48` |
| Prairie Grass / BTEX 真实数据验证 | 国际公认外场实验数据集 | `docs/algorithm-verification-report.md` |

**可补强**：先进性已够，但申报书要把每个算法的"为什么选这个而不是经典替代"讲透（如为什么 EKI 而不是单纯最小二乘）。

---

### 3 工作量

**评级：强**

| 维度 | 数量 | 证据 |
| --- | --- | --- |
| 前端代码 | 34619 行 | `find frontend/src -name "*.vue" -o -name "*.ts" \| xargs wc -l` |
| 后端代码 | 4922 行 | `find backend/src/main/java -name "*.java"` |
| 算法代码 | 13220 行 | `find algorithm -name "*.py"`（排除 .venv/__pycache__） |
| **合计** | **约 5.28 万行** | — |
| 前端页面 | 11 个 | home/smart-map/screen/thing/car/person/acl/yolo/monitor/login/register/404 |
| 后端 Controller | 16 个 | `find backend -name "*Controller.java"` |
| 算法 API 端点 | 11 个 | `api_server.py` 10 个 + `polo.py` 1 个，含 API key 鉴权 |
| 数据库表 | 14 张 | user/gas/patrol_car/emergency_plan/sensor/sensor_layout/sensor_layout_detail/simulation_scenario/sensor_reading/warning_history/environment_reading/inspect_record/monitor_point/employee |
| smart_map composable | 70+ 个 | `frontend/src/views/smart_map/useSmartMap*.ts`，16968 行 |
| 真实数据验证 | Prairie Grass 8172 条 + BTEX 65 条 | `docs/algorithm-verification-report.md` |

**可补强**：工作量绝对够，但要在申报书/PPT 里把这个量级可视化（一页纸的工程量统计图），让评委一眼看到。

---

### 4 功能设计合理性

**评级：强**

| 合理性体现 | 证据 |
| --- | --- |
| smart_map 拆 70+ composable，单页耦合度低 | `frontend/src/views/smart_map/` 每个文件 500-25000 字节，职责单一 |
| 统一 JSON 响应协议 | code/message/data/ok/timestamp/requestId，`docs/项目总体要求.md:362` |
| 后端分层清晰 | Controller → Service → Mapper，16 个 Controller 职责单一 |
| 二维三维共用 CGCS2000 数据源 | `SceneDataController.java` 4 端点统一 EPSG:4490 |
| 算法服务 API key 鉴权 | `api_server.py` 所有业务端点 `Depends(require_api_key)` |
| 诚实数据隔离 | source=simulation 强制标注，真实/仿真不混标 |

**可补强**：合理性已够，申报书第 5 章已覆盖。

---

### 5 操作友好程度

**评级：中**

**现状**：
- smart_map 主业务页 index.vue 53747 字节（约 1600 行），交互复杂度高
- 有 useSmartMapToast 提示机制，但覆盖范围未验证
- 有 useSmartMapWorkflowSteps 工作流步骤，但首次进入引导未确认
- 三维场景有状态条与降级提示（RealScene3D.vue）

**可补强**（已立 Task 11）：
- 首次进入 smart_map 的操作引导（评委不知道从哪开始）
- 演示路径设计：泄漏点选取 → 扩散模拟 → 溯源 → 疏散，每步有明确反馈
- 操作反馈覆盖检查：关键操作（启动扩散/触发溯源）是否都有 toast/状态

---

### 6 美观性

**评级：待评（唯一靠读代码判断不了的维度）**

**现状**：无法只读代码评判。需跑起前端实际截图诊断：
- 配色统一性（各页面是否一套色系）
- 对齐与间距（是否有错位、拥挤）
- 空状态（数据为空时是否难看）
- 信息层级（主次是否分明）
- 视觉一致性（组件风格是否统一）

**可补强**（已立 Task 10）：跑起前端，逐页截图，输出美化清单。

---

### 7 实用性

**评级：强**

| 实用性体现 | 证据 |
| --- | --- |
| 真实场景 | 化工园区危险气体泄漏应急，南京江北新材料科技园真实地理 |
| 国标合规布点 | GB/T 50493-2019，648 个传感器占位点 |
| 实时气象入库 | 和风天气 API，source=real:qweather，10 分钟刷新，`QWeatherService.java` |
| 生产已上线 | www.chemgas.lab6119.xyz，ICP 备案 赣 ICP 备 2026014561 号 |
| 四类气体 | CO/O2/NH3/CH4，覆盖有毒/缺氧/易燃 |
| 应急全流程 | 泄漏→扩散→溯源→疏散→告警，`docs/项目总体要求.md:736` |

**可补强**：实用性已够强，申报书第 1 章与策划书第 2 章已覆盖。

---

### 8 可行性

**评级：中**

**现状**：
- Docker Compose 编排 5 服务（nginx/backend/algorithm/yolo/mysql），生产已部署 ✅
- 前端 node_modules 已装，有 typecheck:strict + build:pro 脚本 ✅
- **硬伤 1**：iClient3D 资源未本地部署（`frontend/public/iclient3d/Cesium/` 不存在），三维演示时降级到 iframe
- **硬伤 2**：yolo11m.pt 权重不提交，演示智巡检测时若权重没准备好会报错
- **硬伤 3**：backend/pom.xml 的 lombok annotationProcessorPaths 未指定 version（README 第 222 行已记），命令行 mvn compile 注解处理器不生效

**可补强**（已立 Task，待排期）：
- 部署 iClient3D 资源（按 `docs/iclient3d-setup.md`）
- 准备 yolo 权重路径说明
- 修复 pom.xml lombok 版本

---

## 综合判断

| 维度 | 评级 | 是否需补强 |
| --- | --- | --- |
| 创新性 | 强 | 演示开场前置讲清 |
| 先进性 | 强 | 申报书讲透选型理由 |
| 工作量 | 强 | 申报书可视化工程量 |
| 功能设计合理性 | 强 | 已够 |
| 操作友好程度 | 中 | **需补**（Task 11） |
| 美观性 | 待评 | **需诊断**（Task 10） |
| 实用性 | 强 | 已够 |
| 可行性 | 中 | **需补**（iclient3d/yolo/pom 三硬伤） |

**结论**：8 维度中 5 个已强（创新/先进/工作量/合理性/实用性），3 个需补（操作友好/美观/可行性）。补强优先级：可行性硬伤 > 美观性诊断 > 操作友好度。

---

## 提交物对照

赛事要求提交物（用户确认）：开发技术报告 + 源代码 + PPT/视频。

| 提交物 | 现状 | 对应维度 |
| --- | --- | --- |
| 开发技术报告（A4） | `docs/申报书-开发技术报告.md` 草稿已写 | 创新性/先进性/工作量/合理性 |
| 源代码 | 源项目 5.28 万行，已导出干净包到 my-code | 工作量/可行性 |
| PPT/视频 | 待制作 | 美观性/操作友好（演示载体） |

PPT/视频是"美观性"和"操作友好程度"两个维度的演示载体——这两个维度恰好是当前的短板，PPT/视频制作时要重点打磨。

---

## 下一步执行顺序

1. **Task 10 美观性诊断**：跑起前端，逐页截图，输出美化清单
2. **Task 11 操作友好度**：补引导与演示路径
3. **可行性硬伤修复**：iclient3d 部署 / yolo 权重 / pom.xml lombok
4. **PPT/视频制作**：演示载体打磨
