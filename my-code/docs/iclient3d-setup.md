# SuperMap iClient3D for WebGL 本地部署说明

> 本项目三维数字园区使用 SuperMap iClient3D for WebGL 自研构建，资源本地部署以保证离线可控与评审可复现。
> 测绘学科大赛不限软件，主动选用国产 GIS 三维引擎作为工程亮点。

## 1. 获取 iClient3D for WebGL

### 方式一：官网下载（推荐，国产 GIS 评审认可）

1. 访问 SuperMap 官网下载中心：https://www.supermap.com/zh/download/iClient3D
2. 选择 `SuperMap iClient3D for WebGL` 最新版（如 11i(2024) SP1 / V11.2.1）
3. 下载压缩包 `SuperMap_iClient3D_for_WebGL_*.zip`

### 方式二：npm 包提取（开发便捷）

```bash
# 临时安装提取资源，不进生产依赖
npm pack @supermap/iclient3d-webgl@11.1.4
tar -xzf supermap-iclient3d-webgl-11.1.4.tgz
# 提取 package/Cesium/ 目录
```

## 2. 放置资源

将下载包中的 `Cesium/` 目录（含 `Cesium.js`、`Widgets/`、`Workers/`、`Assets/` 等）
完整解压到：

```
frontend/public/iclient3d/Cesium/
├── Cesium.js              # UMD 主脚本
├── Widgets/
│   └── widgets.css        # 控件样式
├── Workers/               # Web Worker 资源
├── Assets/                # 内置资源
└── ThirdParty/            # 第三方依赖
```

> 路径必须为 `frontend/public/iclient3d/Cesium/`，与 `RealScene3D.vue` 中的
> `ICLIENT_SCRIPT = '/iclient3d/Cesium/Cesium.js'` 一致。

## 3. 验证

启动前端后访问 `/screen` 页面：

- 成功：左下角状态条显示"三维场景就绪"，看到天地图影像底图 + OSM 建筑白模 + 传感器点位
- 失败：自动降级到 iPortal 备用大屏，左下角提示"三维引擎未就绪"

## 4. 授权说明

- SuperMap iClient3D for WebGL 面向教育与竞赛可免费使用
- 商业部署需确认 SuperMap 商业授权
- 测绘学科大赛参赛作品使用合规，无授权风险

## 5. 技术要点

### 5.1 为何用脚本加载而非 ES import

iClient3D 的 Cesium.js 是 UMD bundle（约 30MB），Vite 直接 import 会触发构建性能问题
与静态分析错误。采用动态 `script` 标签加载符合 SuperMap Vue 官方文档建议
（参考 https://iclient.supermap.io/iserver/iClient/for3D/webgl/en/examples/TopicDOC/Vue&WebGLDevelopment.html），
且 `viewer` 对象挂载到 `window` 避免 Vue 响应式劫持。

### 5.2 与二维视图共用坐标系

三维场景的园区原点（118.776725°E, 32.274449°N）与 `frontend/src/data/coordinate.js`
的 `GEO_REFERENCE` 完全一致，确保二维 Canvas 与三维场景的设施/传感器位置一一对应。
传感器局部米坐标通过 `worldToGeo` 同款换算转为 CGCS2000 经纬度后落点。

### 5.3 数据来源（诚实口径）

| 数据层 | 来源 | 坐标系 | 拉伸方式 |
| --- | --- | --- | --- |
| 影像底图 | 天地图 img_w（CGCS2000） | EPSG:4490 | WMTS 瓦片 |
| 建筑白模 | OSM 设施 GeoJSON | EPSG:4490 | 按 building:levels 拉伸 |
| 设施属性 | 后端 `/api/scene/facilities` | EPSG:4490 | GeoJSON Polygon |
| 传感器 | 后端 `/api/scene/sensors` | 局部米→CGCS2000 | 点实体 |

诚实边界：未获取化工园区真实倾斜摄影数据（涉密受限），白模基于 OSM 建筑轮廓拉伸，
非保密装置精确坐标。此口径已写入申报书与演示话术。
