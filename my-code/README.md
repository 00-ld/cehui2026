# 智孪安澜——融合多源感知、扩散溯源与疏散决策的化工园区数字孪生平台

本项目围绕化工园区危险气体扩散模拟、泄漏源溯源、传感器监控点位、小车巡检、逃生路径规划和 SuperMap iPortal 数字大屏展示构建。

当前仓库已按规范目录组织：前端在 `frontend/`，Java 后端在 `backend/`，Python 算法服务在 `algorithm/`，三维数字孪生接入在 `twin/` 与前端三维页面中维护，数据库台账在 `db/`，部署配置在 `deploy/`。

## 当前线上入口

- 生产域名：[https://www.chemgas.lab6119.xyz](https://www.chemgas.lab6119.xyz)
- HTTP 入口：[http://www.chemgas.lab6119.xyz](http://www.chemgas.lab6119.xyz)
- ICP 备案：`赣 ICP 备 2026014561 号`
- 公安网备案：前端已预留规范展示位，待备案号下发后补充。

线上站点当前由宝塔 Nginx 承载前端静态文件，并反向代理后端与算法服务：

| 路径 | 上游服务 | 说明 |
| --- | --- | --- |
| `/` | `/www/wwwroot/www.chemgas.lab6119.xyz` | Vue/Vite 前端构建产物 |
| `/api/` | `127.0.0.1:18081` | Spring Boot 后端 |
| `/algorithm-api/` | `127.0.0.1:18080` | FastAPI 扩散、溯源、路径规划算法服务 |

前端静态资源在生产环境使用 `no-cache, must-revalidate`，避免浏览器继续运行旧 JS 导致登录、CORS 或算法调用状态与服务器不一致。

## 核心能力

- 气体扩散模拟：物理信息深度学习代理模型、风速风向、稳定度、障碍物、气体物性参数。
- 泄漏源溯源：基于深度学习响应模型与粒子滤波进行候选泄漏点估计。
- 逃生路径规划：结合危险浓度区域和道路拓扑进行动态路径规划。
- 传感器点位：维护固定气体传感器点位和巡检小车监控点位；当前仓库没有真实硬件采集链路，读数来自仿真采样、手工观测或巡检图片识别结果。
- 视觉识别：YOLO11m 用于识别小车摄像头上传图像中的人员位置。
- 三维展示：优先接入 SuperMap iPortal 已建设数字大屏，后续可扩展 Three.js 或 SuperMap 三维能力。

## 技术栈

| 模块 | 目录 | 技术 |
| --- | --- | --- |
| 前端 | `frontend/` | Vue 3、TypeScript、Vite、Element Plus、Pinia、ECharts、Canvas |
| 后端 | `backend/` | Spring Boot 3.4、JDK 21、MyBatis、MySQL、JWT |
| 算法服务 | `algorithm/` | FastAPI、NumPy、SciPy、PyTorch、Ultralytics YOLO11 |
| 三维/数字孪生 | `twin/`、`frontend/src/views/screen/` | SuperMap iPortal 数字大屏优先，Three.js/SuperMap 原生能力预留 |
| 数据库 | `db/`、`deploy/mysql/` | MySQL 8、utf8mb4 |
| 部署 | `deploy/` | Docker Compose、Nginx、MySQL、前后端服务 |

## 技术路线

系统目标技术路线按“数据采集 -> 扩散模拟 -> 异常识别 -> 泄漏源溯源 -> 逃生路径规划 -> 二维/三维展示 -> 安全联动”组织；当前仓库尚未接入真实硬件采集链路，因此采集环节由 `sensor_reading` 仿真采样、手工观测和巡检图片素材承接：

1. 目标能力是由固定气体传感器和阿克曼巡检小车采集 CO、O2、NH3、CH4 浓度数据；当前实现不得写成现场实测，只能标注为仿真采样、手工观测或巡检图片识别链路。
2. Python 算法服务基于扩散模型生成浓度场，并通过测试集和校准流程验证模型行为。
3. Java 后端统一接收传感器、小车、算法任务和用户管理数据，按统一 JSON 响应协议对外提供接口。
4. 前端用 ECharts 展示统计趋势，用 Canvas 展示二维浓度分布、监控点位和 D* Lite 逃生路线。
5. 三维展示阶段优先嵌入已有 SuperMap iPortal 数字大屏，后续再扩展 Three.js/SuperMap 原生三维场景。
6. 事故处置建议、逃生规范建议等大模型能力只作为辅助参考，不替代扩散模型、溯源模型和现场负责人决策。

## 目录说明

```text
.
  frontend/          Vue 3 前端管理系统
  backend/           Java Spring Boot 后端
  algorithm/         Python 算法服务与扩散/溯源/路径规划算法
  twin/              SuperMap iPortal、Three.js 和三维坐标映射资料
  db/                数据库目录台账、脚本索引和维护规则
  datasets/          权威数据集来源、清单和小型可复现实验样本
  models/            模型清单、版本说明和轻量配置，不提交大模型权重
  docs/              项目总体要求、接口文档、数据集来源、架构说明
  tests/             气体模型可复现测试数据与验证脚本
  tools/             审计、校验、数据整理等辅助工具脚本
  scripts/           开发、构建、数据处理和发布辅助脚本
  docker/            共享容器构建资料
  deploy/            Docker Compose、Nginx、MySQL 初始化和服务器部署配置
  config/            配置模板，不存放真实密钥
  uploads/           本地上传占位目录，真实上传文件不提交
  logs/              本地日志占位目录，真实运行日志不提交
  assets/            项目图片、图标、地图和轻量三维静态资源
  .github/           CI、检查规则和 GitHub 仓库配置
```

## 统一接口协议

Java 后端和 Python 算法服务应返回统一 JSON 外壳：

```json
{
  "code": 200,
  "message": "成功",
  "data": {},
  "ok": true,
  "timestamp": 1789000000000,
  "requestId": "uuid"
}
```

Python 算法服务外层响应不再复制 `success` 和 `error` 兼容字段；业务状态、错误细节、算法版本、耗时、灰度与回滚信息放在 `data` 内的领域结果和 trace 元数据中。详细说明见 [docs/api-reference.md](docs/api-reference.md)。

## 环境变量与安全

真实密钥不得提交到 GitHub。以下内容必须通过环境变量、部署平台密钥或本地未提交 `.env` 注入：

- `MYSQL_ROOT_PASSWORD`
- `SPRING_DATASOURCE_PASSWORD`
- `JWT_SECRET`
- `ALGORITHM_API_KEY`
- `ALGORITHM_REQUIRE_AUTH`
- 第三方 API Key

部署变量模板见 [deploy/.env.example](deploy/.env.example)。模板中的占位值不能用于生产环境。

## 本地开发

### 1. 数据库

开发和部署 SQL 入口见：

- [db/manifest.json](db/manifest.json)
- [deploy/mysql/init.sql](deploy/mysql/init.sql)

数据库使用 MySQL 8，字符集统一为 `utf8mb4`。不要在 SQL 或文档中写入真实数据库密码。

### 2. Java 后端

```bash
cd backend
mvn clean package -DskipTests
mvn -Dspring-boot.run.profiles=local spring-boot:run
```

后端默认 `application.yml` 使用 `prod` profile，会连接 Docker/Compose 内部的 `mysql:3306`。本地手动启动必须显式使用 `local` profile，并通过环境变量配置本地数据库连接和 `JWT_SECRET`。

Windows 本地一键启动可使用 `startup.bat`，`start.bat` 作为兼容入口会转发到同一套启动脚本。脚本会启动并校验 Docker MySQL，默认映射到 `127.0.0.1:3307`，确保 `chemical` 数据库存在，并导入 `deploy/mysql/init.sql`；随后通过 `uv run --python "%PYTHON_CMD%" uvicorn ...` 启动 Python 算法服务和 YOLO 人员识别服务，再启动 Java 后端、前端开发服务，并启动本地 iPortal 桥接服务，把 `/iportal/apps/mapdashboard/v2/index.html` 导向项目三维测绘页面。默认 iPortal 本地端口为 `8190`，默认不打开 SuperMap iDesktopX 桌面端；如确需打开桌面端，可在 `.env.local` 设置 `SUPERMAP_START_DESKTOP=true`。脚本不提供数据库默认密码，不自动写入默认管理员账号；请预先设置 `DB_PASSWORD`、`SPRING_DATASOURCE_PASSWORD` 或 `MYSQL_ROOT_PASSWORD`，未设置时脚本会交互式提示输入且不会写入文件。算法服务默认要求 `ALGORITHM_REQUIRE_AUTH=true` 和 `ALGORITHM_API_KEY`；本地确需临时关闭鉴权时，只能在绑定 `127.0.0.1` 的开发会话中显式覆盖。

### 3. Python 算法服务

项目使用 [uv](https://docs.astral.sh/uv/) 管理 Python 依赖（仓库根目录的 `pyproject.toml` + `uv.lock` 为唯一依赖来源）。

```bash
# 在仓库根目录执行，uv 会按 uv.lock 创建并同步 .venv
uv sync

# 从仓库根目录按 Python 包启动算法服务
uv run uvicorn algorithm.api_server:app --host 127.0.0.1 --port 8000 --reload

# 如需本地启动 YOLO 人员识别服务，必须显式安装 yolo extra
uv sync --extra yolo
uv run uvicorn algorithm.polo:app --host 127.0.0.1 --port 8001 --reload
```

生产环境应配置 `ALGORITHM_API_KEY` 和 `ALGORITHM_REQUIRE_AUTH=true`。

### 4. 前端

```bash
cd frontend
npm install
npm run dev
```

SuperMap iPortal 数字大屏地址通过 `VITE_IPORTAL_DASHBOARD_URL` 配置。

## 服务器部署

生产部署目标域名为 `www.chemgas.lab6119.xyz`，部署入口在 `deploy/`。仓库保留标准 Docker Compose 部署方案；当前线上服务器使用宝塔 Nginx 承载域名和证书，Docker Compose 只运行 Java 后端、Python 算法服务、YOLO 服务和 MySQL。

### 1. 服务器准备

推荐环境：

| 项 | 建议 |
| --- | --- |
| 操作系统 | Ubuntu 22.04 / Debian 12 |
| 配置 | 2 核 4 GB 起步，40 GB 磁盘起步 |
| 运行环境 | Docker、Docker Compose |
| 开放端口 | `80`、`443`、`22` |
| 域名 | `www.chemgas.lab6119.xyz` 解析到服务器公网 IP |

安装 Docker：

```bash
curl -fsSL https://get.docker.com | sh
systemctl enable docker
systemctl start docker
docker --version
docker compose version
```

MySQL、Java 后端和 Python 算法服务不应直接暴露公网，应由 Nginx 统一代理。

当前宝塔部署约定：

| 服务 | 容器/进程 | 监听 |
| --- | --- | --- |
| 前端静态站点 | 宝塔 Nginx | `80` / `443` |
| Java 后端 | `chemical-backend` | `127.0.0.1:18081 -> 8081` |
| Python 算法服务 | `chemical-algorithm` | `127.0.0.1:18080 -> 8000` |
| YOLO 识别服务 | `chemical-yolo` | Docker 内网 `8001` |
| MySQL | `chemical-mysql` | Docker 内网或本机回环端口 |

如果使用标准 `deploy/docker-compose.yml` 中的 Nginx 容器方案，应避免与宝塔 Nginx 同时占用 `80/443`。

### 2. 获取代码

在服务器上拉取代码：

```bash
cd /opt
git clone https://github.com/119tab/chemical.git chemical-park
cd /opt/chemical-park
```

如果服务器上已经存在项目：

```bash
cd /opt/chemical-park
git pull origin main
```

### 3. 配置生产环境变量

真实密钥只允许保存在服务器本地 `.env` 文件中，不得提交到 GitHub：

```bash
cd /opt/chemical-park/deploy
cp .env.example .env
nano .env
```

至少需要替换以下变量：

```env
MYSQL_ROOT_PASSWORD=replace_with_strong_mysql_root_password
MYSQL_APP_PASSWORD=replace_with_strong_app_password
JWT_SECRET=replace_with_random_32_char_min_secret
ALGORITHM_API_KEY=replace_with_random_algorithm_key
ALGORITHM_REQUIRE_AUTH=true
CORS_ALLOWED_ORIGINS=http://www.chemgas.lab6119.xyz,https://www.chemgas.lab6119.xyz
ALGORITHM_CORS_ORIGINS=http://www.chemgas.lab6119.xyz,https://www.chemgas.lab6119.xyz
ANALYSIS_SERVICE_URL=http://yolo:8001/api/analysis/person
YOLO_MODEL_PATH=/app/models/yolo11m.pt
YOLO_DEVICE=cpu
YOLO_IMAGE_SIZE=1024
YOLO_CONFIDENCE=0.35
```

标准 Docker Compose 会启动带 `yolo` extra 的人员识别服务，Java 后端默认通过
`http://yolo:8001/api/analysis/person` 内网调用。YOLO 权重不提交到仓库，
部署时把受控权重放到 `models/`，并用 `YOLO_MODEL_PATH` 指向容器内路径。
仓库当前没有 8100 独立模型推理容器；若未来拆分统一推理服务，需要同步更新
compose、后端 `ANALYSIS_SERVICE_URL` 和模型 manifest。

### 4. 构建前端

Nginx 容器挂载 `frontend/dist`，需要先构建前端静态产物。Java 后端由
`deploy/backend/Dockerfile` 在 Docker 镜像构建阶段从 `backend/` 源码打包，
不需要手工复制 jar 到 `deploy/backend/`。

```bash
cd /opt/chemical-park/frontend
npm install
npm run build:pro
```

构建完成后应存在：

```text
frontend/dist/
```

前端构建产物用于服务器运行，但不要提交到 GitHub。

### 5. 启动 Docker 服务

```bash
cd /opt/chemical-park/deploy
docker compose --env-file .env config
docker compose --env-file .env up -d --build
docker compose ps
```

查看日志：

```bash
docker compose logs -f nginx
docker compose logs -f backend
docker compose logs -f algorithm
docker compose logs -f mysql
```

### 6. 验证访问

服务器本机验证：

```bash
curl http://127.0.0.1/
curl http://127.0.0.1/algorithm-api/api/health
```

域名验证：

```bash
curl http://www.chemgas.lab6119.xyz/
curl http://www.chemgas.lab6119.xyz/algorithm-api/api/health
curl -X POST http://www.chemgas.lab6119.xyz/algorithm-api/api/diffusion/simulate \
  -H 'Content-Type: application/json' \
  -d '{"gasId":"nh3","sourceMapPoint":{"x":420,"y":320},"sourceRate":68,"releaseDuration":160,"windSpeed":3.8,"windDirection":35,"stabilityClass":"D","frameCount":12,"frameStepSec":3,"map":{"width":1000,"height":720,"gridSize":20,"mapMetersPerUnit":0.5},"facilities":[],"roads":[],"sensors":[]}'
```

浏览器访问：

```text
http://www.chemgas.lab6119.xyz
https://www.chemgas.lab6119.xyz
```

如果 SuperMap iPortal 数字大屏无法加载，检查 `frontend/.env.production` 中的 `VITE_IPORTAL_DASHBOARD_URL`，并确认 iPortal 服务、Nginx 代理和浏览器 iframe 策略允许访问。

### 7. HTTPS 建议

生产环境建议启用 HTTPS。当前线上域名已配置 HTTPS，同时保留 HTTP 入口：

1. 确认 `www.chemgas.lab6119.xyz` 已解析到服务器公网 IP。
2. 使用 Certbot、云厂商证书或反向代理平台申请 TLS 证书。
3. 标准 Compose 方案可在 `deploy/nginx/default.conf` 中增加 443 配置；宝塔方案应在宝塔站点配置中维护证书和反向代理扩展。
4. 如果需要 HTTP 和 HTTPS 同时可访问，不要启用强制跳转和长周期 HSTS；若只保留 HTTPS，再启用 HSTS。

### 8. 更新与回滚

更新到最新版：

```bash
cd /opt/chemical-park
git pull origin main

cd frontend
npm install
npm run build:pro

cd ../deploy
docker compose --env-file .env up -d --build
```

回滚到指定提交：

```bash
cd /opt/chemical-park
git log --oneline
git checkout <commit>
```

回滚后重新构建并启动 Docker 服务即可。

### 9. 部署禁止事项

- 不要把真实 `.env`、数据库密码、JWT 密钥、算法 API Key、证书私钥提交到 GitHub。
- 不要提交 `frontend/dist/`、`backend/target/`、`.venv/`、`node_modules/`、`__pycache__/`、`.npy`、模型权重或生产数据库备份。
- 不要在前端代码中写死生产密钥、数据库连接、服务器绝对路径或第三方 API Key。
- 不要让 MySQL、算法服务、模型推理服务直接暴露到公网。

详细部署路线见 [docs/technical-route-to-deployment.md](docs/technical-route-to-deployment.md) 和 [deploy/README.md](deploy/README.md)。

## 测试与验证

常用验证命令：

```bash
cd backend
mvn -q -DskipTests compile

cd ../frontend
npm run typecheck:strict
npm run build:pro

cd ..
uv run --no-sync python -m algorithm.diffusion.test_physical_invariants
uv run --no-sync python -m algorithm.diffusion.test_real_prairie_grass
uv run --no-sync python -m algorithm.inversion.validate_particle_filter
uv run --no-sync python -m algorithm.planning.test_dstar_lite

python tools/audit_repository.py
python tools/code_quality_audit.py
python tests/test_forward_model.py
```

`tests/` 当前数据是合成解析数据，用于回归验证，不得写成现场实测数据。真实/权威数据来源台账见 [docs/dataset-sources.md](docs/dataset-sources.md)。

## 代码硬性规则

### 设计与实现原则

- 前端设计必须始终站在用户角度思考：优先考虑真实使用场景、信息层级、交互效率、可读性、反馈状态和视觉一致性，避免只为了炫技、堆组件或堆视觉效果而设计页面。
- 后端实现必须始终站在程序员和维护者角度思考：代码要有清晰边界、合理命名、可测试、可排查、可扩展，避免无逻辑的屎山代码、重复堆砌、硬编码散落和难以维护的实现。

死规则：严禁为了图方便写入无效、重复、无意义或无法验证的代码、变量、函数、接口、文档和数据文件。任何新增内容都必须能说明用途、调用路径、输入输出、验证方式和失败边界；经不起代码审查、搜索去重、测试运行或业务流程验证的内容不得提交。

具体要求：

- 不得复制粘贴已有函数后改名凑功能；应复用现有函数，或说明新函数不可复用的原因。
- 不得新增同义重复变量、重复状态、重复 API 封装、重复模型入口或重复页面入口。
- 不得保留未调用、无业务意义、无数据来源、无验证命令的代码和文件。
- 不得为了“看起来完整”提交占位实现、假接口、假数据、无效注释或不可维护的大段生成内容。
- 新增核心逻辑必须能被类型检查、单元测试、接口测试、算法验证或人工复现步骤中的至少一种方式验证。
- 如果某段代码暂时不能验证，必须在文档或 TODO 中明确原因、风险、后续验证方法和负责人，且不得伪装成已完成能力。

## GitHub 提交约束

禁止提交：

- 真实 `.env` 文件、数据库密码、用户密码、API Key、token 密钥、私钥或证书。
- `node_modules/`、`.venv/`、`__pycache__/`、`.pytest_cache/`、`dist/`、`target/` 等依赖、缓存和构建产物。
- 大体积模型权重、`.npy` 体数据、生产数据库备份、未脱敏真实数据。
- 重复文档、乱码文档、临时文件、个人笔记、旧目录和无维护价值文件。

每次按子目录改动时应单独提交，便于回滚和审查。提交前建议运行 `python tools/audit_repository.py`，确认禁止提交内容没有进入 Git 跟踪。

## 关键文档

- [docs/项目总体要求.md](docs/项目总体要求.md)
- [docs/technical-route-to-deployment.md](docs/technical-route-to-deployment.md)
- [docs/api-reference.md](docs/api-reference.md)
- [docs/dataset-sources.md](docs/dataset-sources.md)
- [docs/sensor-placement-guide.md](docs/sensor-placement-guide.md)
- [db/README.md](db/README.md)
- [tests/README.md](tests/README.md)

## License

MIT
