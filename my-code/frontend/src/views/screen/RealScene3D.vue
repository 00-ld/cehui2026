<script setup lang="ts">
/**
 * 三维专题扩展场景（SuperMap iClient3D for WebGL）。
 * 当前 /screen 默认展示 SuperMap iPortal 三维数字大屏，本组件保留给后续
 * 建筑轮廓拉伸、三维浓度专题图层和泄漏源不确定性表达等扩展工作。
 */
import { onMounted, onUnmounted, ref } from 'vue'
import { Refresh } from '@element-plus/icons-vue'
import request from '@/utils/request'
import { GEO_REFERENCE, MAP_WIDTH_METERS, MAP_HEIGHT_METERS } from '@/data/coordinate'
import { facilities as DEMO_FACILITIES, roads as DEMO_ROADS } from '@/data/realMapAssets'
import { runDiffusionSimulation, runAnalyticSourceInversion } from '@/api/algorithm'

defineOptions({ name: 'RealScene3D' })

const containerRef = ref<HTMLDivElement | null>(null)
const loading = ref(true)
const loadFailed = ref(false)
const statusText = ref('正在初始化三维专题场景…')
const fallbackToIframe = ref(false)
const stats = ref({ facilities: 0, sensors: 0, enterprises: 0 })
// 应急场景图层状态：浓度场柱体 + 泄漏源锥标。算法服务未就绪时不加载专题图层。
const scenarioLoading = ref(false)
const scenarioLoaded = ref(false)
const scenarioError = ref('')
const scenarioStats = ref({ concentrationCells: 0, dangerCells: 0, leakSource: '' })

// iClient3D 全局对象挂载点（避免 Vue 响应式劫持 viewer，遵循 SuperMap Vue 官方建议）
let viewer: any = null
let scene: any = null

// iClient3D 脚本地址：优先使用本地 public/iclient3d/ 资源。
const ICLIENT_SCRIPT = '/iclient3d/Cesium/Cesium.js'
const ICLIENT_WIDGETS_CSS = '/iclient3d/Cesium/Widgets/widgets.css'

onMounted(() => {
  void initScene()
})

onUnmounted(() => {
  destroyScene()
})

/** 动态加载 iClient3D 脚本与样式。 */
async function loadIClient3D(): Promise<boolean> {
  if (window.SuperMap3D || window.Cesium) return true
  // 注入 widgets.css
  if (!document.querySelector(`link[href="${ICLIENT_WIDGETS_CSS}"]`)) {
    const link = document.createElement('link')
    link.rel = 'stylesheet'
    link.href = ICLIENT_WIDGETS_CSS
    document.head.appendChild(link)
  }
  return new Promise((resolve) => {
    const script = document.createElement('script')
    script.src = ICLIENT_SCRIPT
    script.async = true
    script.onload = () => resolve(true)
    script.onerror = () => resolve(false)
    document.head.appendChild(script)
  })
}

/** 初始化三维场景：加载引擎 -> 创建 viewer -> 叠加底图、建筑轮廓和传感器。 */
async function initScene() {
  statusText.value = '正在加载 SuperMap iClient3D 引擎…'
  const ok = await loadIClient3D()
  if (!ok || !window.SuperMap3D) {
    console.warn('[RealScene3D] iClient3D 未就绪，显示 iPortal 三维数字大屏')
    fallbackToIframe.value = true
    loading.value = false
    statusText.value = '三维专题扩展资源未就绪'
    return
  }
  try {
    statusText.value = '正在构建三维场景…'
    const SuperMap3D = window.SuperMap3D
    viewer = new SuperMap3D.Viewer(containerRef.value!, {
      animation: false,
      timeline: false,
      baseLayerPicker: false,
      geocoder: false,
      homeButton: false,
      sceneModePicker: false,
      navigationHelpButton: false,
      fullscreenButton: false,
      infoBox: false,
      selectionIndicator: false,
    })
    scene = viewer.scene
    // 关闭大气与星空，降低 GPU 负担（演示场景不需要）
    scene.skyAtmosphere.show = false
    scene.fog.enabled = false
    scene.globe.baseColor = SuperMap3D.Color.fromCssColorString('#0a192f')

    // 锚定园区原点（CGCS2000 经纬度，与 coordinate.js GEO_REFERENCE 一致）
    const originLon = Number(GEO_REFERENCE.originLongitude)
    const originLat = Number(GEO_REFERENCE.originLatitude)
    viewer.camera.setView({
      destination: SuperMap3D.Cartesian3.fromDegrees(originLon, originLat, 1200),
      orientation: {
        heading: SuperMap3D.Math.toRadians(0),
        pitch: SuperMap3D.Math.toRadians(-45),
        roll: 0,
      },
    })

    statusText.value = '正在叠加天地图影像底图…'
    addTiandituImagery(SuperMap3D)

    statusText.value = '正在加载园区建筑轮廓…'
    await loadFacilitiesAsWhiteModel(SuperMap3D)

    statusText.value = '正在加载传感器点位…'
    await loadSensorsAsEntities(SuperMap3D)

    loading.value = false
    statusText.value = '三维场景就绪'
  } catch (e) {
    console.error('[RealScene3D] 初始化失败:', e)
    fallbackToIframe.value = true
    loading.value = false
    statusText.value = '三维专题扩展初始化失败'
  }
}

/** 加载天地图 CGCS2000 影像底图（复用 vite/nginx 代理，tk 不进 bundle）。 */
function addTiandituImagery(SuperMap3D: any) {
  // 园区范围（南京纬度约 32.27），用 Web 墨卡托瓦片（img_w）
  viewer.imageryLayers.addImageryProvider(
    new SuperMap3D.WebMapTileServiceImageryProvider({
      url: `${location.origin}/tianditu/img_w/{TileMatrix}/{TileCol}/{TileRow}`,
      layer: 'img',
      style: 'default',
      tileMatrixSetID: 'w',
      format: 'tiles',
      maximumLevel: 18,
      credit: new SuperMap3D.Credit('天地图 CGCS2000 影像 © 国家基础地理信息中心'),
    }),
  )
}

/** 加载园区设施 GeoJSON，按 hazard_level 与类型拉伸为建筑轮廓实体。 */
async function loadFacilitiesAsWhiteModel(SuperMap3D: any) {
  try {
    const res = await request.get<any>('/scene/facilities')
    const geojson = res?.data ?? res
    if (!geojson?.features?.length) {
      console.warn('[RealScene3D] 设施 GeoJSON 为空')
      return
    }
    const features = geojson.features as any[]
    for (const f of features) {
      const geom = f.geometry
      if (!geom || geom.type !== 'Polygon') continue
      const props = f.properties || {}
      const levels = estimateLevels(props)
      const height = Math.max(8, levels * 4) // 每层约 4m，最低 8m 保证可见
      const coords = geom.coordinates[0] as number[][]
      const positions = coords.map(([lon, lat]) =>
        SuperMap3D.Cartesian3.fromDegrees(lon, lat, 0),
      )
      const color = facilityColor(props, SuperMap3D)
      viewer.entities.add({
        name: props.name || props.osm_id || 'facility',
        polygon: {
          hierarchy: new SuperMap3D.PolygonHierarchy(positions.map((p: any) => p)),
          height: 0,
          extrudedHeight: height,
          material: color,
          outline: true,
          outlineColor: SuperMap3D.Color.WHITE.withAlpha(0.4),
        },
        properties: { ...props, estimatedLevels: levels, extrudedHeight: height },
      })
      stats.value.facilities++
    }
  } catch (e) {
    console.warn('[RealScene3D] 设施加载失败:', e)
  }
}

/** 加载传感器点位（圆柱体 + 标签），坐标来自后端 /api/scene/sensors。 */
async function loadSensorsAsEntities(SuperMap3D: any) {
  try {
    const res = await request.get<any>('/scene/sensors')
    const sensors = res?.data ?? res ?? []
    if (!Array.isArray(sensors)) return
    for (const s of sensors) {
      // 后端返回局部米坐标 x/y，需转 CGCS2000 经纬度
      const geo = localToWorld(s.x, s.y)
      if (!geo) continue
      viewer.entities.add({
        name: `传感器 ${s.id}`,
        position: SuperMap3D.Cartesian3.fromDegrees(geo.longitude, geo.latitude, (s.installationHeight ?? 6) + 2),
        point: {
          pixelSize: 10,
          color: SuperMap3D.Color.fromCssColorString('#40e0d0'),
          outlineColor: SuperMap3D.Color.WHITE,
          outlineWidth: 2,
          heightReference: SuperMap3D.HeightReference.RELATIVE_TO_GROUND,
        },
        label: {
          text: String(s.id ?? ''),
          font: '12px sans-serif',
          fillColor: SuperMap3D.Color.WHITE,
          outlineColor: SuperMap3D.Color.BLACK,
          outlineWidth: 2,
          style: SuperMap3D.LabelStyle.FILL_AND_OUTLINE,
          pixelOffset: new SuperMap3D.Cartesian2(0, -16),
          heightReference: SuperMap3D.HeightReference.RELATIVE_TO_GROUND,
        },
      })
      stats.value.sensors++
    }
  } catch (e) {
    console.warn('[RealScene3D] 传感器加载失败:', e)
  }
}

/** 局部米坐标 -> CGCS2000 经纬度（与 coordinate.js worldToGeo 一致，避免循环依赖直接内联）。 */
function localToWorld(x: number, y: number) {
  if (typeof x !== 'number' || typeof y !== 'number') return null
  const R = 6378137
  const originLon = (Number(GEO_REFERENCE.originLongitude) * Math.PI) / 180
  const originLat = (Number(GEO_REFERENCE.originLatitude) * Math.PI) / 180
  const originMx = R * originLon
  const originMy = R * Math.log(Math.tan(Math.PI / 4 + originLat / 2))
  const mx = originMx + x
  const my = originMy - y
  return {
    longitude: (mx / R) * (180 / Math.PI),
    latitude: (2 * Math.atan(Math.exp(my / R)) - Math.PI / 2) * (180 / Math.PI),
  }
}

/** 演示应急场景参数：CO 泄漏点定在园区中西部生产装置区，典型风速风向。
 *  复用二维 smart_map 同款 payload 结构（map/facilities/roads/sensors/sourceMapPoint），
 *  前端直调算法服务 /algorithm-api，不经后端。服务未起时专题图层不加载。 */
const DEMO_SCENARIO = {
  gasId: 'co',
  sourceMapPoint: { x: 400, y: 250 }, // 园区中西部生产装置区
  sourceRate: 60,
  releaseDuration: 600,
  windSpeed: 3,
  windDirection: 135,
  stabilityClass: 'D',
  frameCount: 36,
  frameStepSec: 5,
}

function buildScenarioPayload() {
  return {
    gasId: DEMO_SCENARIO.gasId,
    sourceFacilityId: 'osm-041',
    sourceMapPoint: DEMO_SCENARIO.sourceMapPoint,
    sourceRate: DEMO_SCENARIO.sourceRate,
    releaseDuration: DEMO_SCENARIO.releaseDuration,
    initialTemperature: 25,
    initialPressure: 101.325,
    releaseHeight: 5,
    windSpeed: DEMO_SCENARIO.windSpeed,
    windDirection: DEMO_SCENARIO.windDirection,
    ambientTemperature: 25,
    humidity: 0.6,
    stabilityClass: DEMO_SCENARIO.stabilityClass,
    terrainRoughness: 0.1,
    obstacleInfluenceEnabled: true,
    frameCount: DEMO_SCENARIO.frameCount,
    frameStepSec: DEMO_SCENARIO.frameStepSec,
    map: {
      width: MAP_WIDTH_METERS,
      height: MAP_HEIGHT_METERS,
      gridSize: 5,
      mapMetersPerUnit: 1,
    },
    facilities: DEMO_FACILITIES.map(f => ({
      id: f.id,
      name: f.name,
      type: f.type,
      x: f.x,
      y: f.y,
      w: f.w,
      h: f.h,
      hazardLevel: f.hazardLevel,
    })),
    roads: DEMO_ROADS.map(r => ({ x: r.x, y: r.y, w: r.w, h: r.h, main: r.main })),
    sensors: [],
  }
}

/** 浓度单元按 level 着色（与二维 smart_map 一致：danger 红 / warning 黄 / affected 气体色）。 */
function concentrationCellColor(level: string, intensity: number, SuperMap3D: any) {
  if (level === 'danger') return SuperMap3D.Color.fromCssColorString('#ff4e4e').withAlpha(0.5 + intensity * 0.4)
  if (level === 'warning') return SuperMap3D.Color.fromCssColorString('#ffb836').withAlpha(0.4 + intensity * 0.4)
  return SuperMap3D.Color.fromCssColorString('#66aebc').withAlpha(0.25 + intensity * 0.35)
}

/** 加载浓度场图层：调算法服务扩散仿真，取最后一帧 cells 渲染为三维柱体。 */
async function loadConcentrationField(SuperMap3D: any) {
  const payload = buildScenarioPayload()
  const response = await runDiffusionSimulation<any>(payload)
  if (response?.ok !== true && response?.code !== 200) {
    throw new Error(response?.message || '算法服务未返回浓度场')
  }
  const result = response.data as any
  const frames = Array.isArray(result?.frames) ? result.frames : []
  if (!frames.length) throw new Error('算法服务未返回有效帧数据')
  const lastFrame = frames[frames.length - 1]
  const cells: any[] = Array.isArray(lastFrame?.cells) ? lastFrame.cells : []
  const maxConc = Number(lastFrame?.maxConcentration) || 0
  let dangerCount = 0
  for (const cell of cells) {
    if (!viewer) return // 组件卸载后中止渲染
    const intensity = maxConc > 0 ? Math.min(1, Math.max(0, Number(cell.concentration) / maxConc)) : 0
    if (intensity <= 0.02) continue
    const geo = localToWorld(Number(cell.x), Number(cell.y))
    if (!geo) continue
    const height = Math.max(4, intensity * 60) // 浓度越高柱体越高，便于三维可读
    if (cell.level === 'danger') dangerCount++
    viewer.entities.add({
      position: SuperMap3D.Cartesian3.fromDegrees(geo.longitude, geo.latitude, height / 2),
      box: {
        dimensions: new SuperMap3D.Cartesian3(cell.size || 5, cell.size || 5, height),
        material: concentrationCellColor(String(cell.level || ''), intensity, SuperMap3D),
        outline: cell.level === 'danger',
        outlineColor: SuperMap3D.Color.WHITE.withAlpha(0.5),
      },
    })
    scenarioStats.value.concentrationCells++
  }
  scenarioStats.value.dangerCells = dangerCount
}

/** 加载泄漏源图层：调算法服务溯源反演，取 estimatedSource.mapPoint 渲染锥标+概率圆。 */
async function loadLeakSource(SuperMap3D: any) {
  const payload = buildScenarioPayload()
  const response = await runAnalyticSourceInversion(payload)
  if (response?.ok !== true && response?.code !== 200) {
    throw new Error(response?.message || '算法服务未返回泄漏源')
  }
  const result = response.data as any
  const estimated = result?.estimatedSource
  const mapPoint = estimated?.mapPoint
  if (!mapPoint || !Number.isFinite(Number(mapPoint.x))) {
    throw new Error('算法服务未返回估计源点')
  }
  const geo = localToWorld(Number(mapPoint.x), Number(mapPoint.y))
  if (!geo) throw new Error('泄漏源坐标越界')
  if (!viewer) return // 组件卸载后中止渲染
  // 泄漏源锥标（红色，高出地面 80m 便于远距离可见）
  viewer.entities.add({
    position: SuperMap3D.Cartesian3.fromDegrees(geo.longitude, geo.latitude, 80),
    point: {
      pixelSize: 16,
      color: SuperMap3D.Color.fromCssColorString('#ff0033'),
      outlineColor: SuperMap3D.Color.WHITE,
      outlineWidth: 3,
      heightReference: SuperMap3D.HeightReference.NONE,
    },
    label: {
      text: '泄漏源(反演)',
      font: '14px sans-serif',
      fillColor: SuperMap3D.Color.WHITE,
      outlineColor: SuperMap3D.Color.BLACK,
      outlineWidth: 2,
      style: SuperMap3D.LabelStyle.FILL_AND_OUTLINE,
      pixelOffset: new SuperMap3D.Cartesian2(0, -22),
    },
  })
  // 概率圆（不确定性量化，EKI 输出的 confidenceRadius）
  const radius = Number(estimated?.confidenceRadius || estimated?.credibleRadius95m || 120)
  if (radius > 0) {
    viewer.entities.add({
      position: SuperMap3D.Cartesian3.fromDegrees(geo.longitude, geo.latitude, 1),
      ellipse: {
        semiMajorAxis: radius,
        semiMinorAxis: radius,
        material: SuperMap3D.Color.fromCssColorString('#ff0033').withAlpha(0.15),
        outline: true,
        outlineColor: SuperMap3D.Color.fromCssColorString('#ff0033').withAlpha(0.6),
        height: 1,
      },
    })
  }
  scenarioStats.value.leakSource = `${geo.longitude.toFixed(5)}°E, ${geo.latitude.toFixed(5)}°N (概率半径 ${Math.round(radius)}m)`
}

/** 加载应急场景图层（浓度场 + 泄漏源）。算法服务未就绪时不加载专题图层。 */
async function loadScenarioLayers() {
  if (scenarioLoading.value || scenarioLoaded.value) return
  scenarioLoading.value = true
  scenarioError.value = ''
  try {
    statusText.value = '正在调用算法服务加载浓度场…'
    await loadConcentrationField(window.SuperMap3D)
    statusText.value = '正在反演泄漏源…'
    await loadLeakSource(window.SuperMap3D)
    scenarioLoaded.value = true
    statusText.value = '应急场景图层就绪'
  } catch (e: unknown) {
    const message = e instanceof Error ? e.message : String(e)
    scenarioError.value = message
    statusText.value = '算法服务未就绪，浓度场图层未加载'
    console.warn('[RealScene3D] 应急场景图层加载失败:', message)
  } finally {
    scenarioLoading.value = false
  }
}

/** 估算建筑层数：优先 building:levels，否则按 hazard_level 推断（高危装置更高）。 */
function estimateLevels(props: any): number {
  if (props['building:levels']) return Number(props['building:levels']) || 3
  if (props.man_made === 'storage_tank') return 1
  if (props.type === 'tank') return 1
  if (typeof props.hazard_level === 'number') {
    return Math.round(2 + props.hazard_level * 4) // 2~6 层
  }
  return 3
}

/** 设施颜色：按类型/危险等级区分，遵循二维 smart_map 配色。 */
function facilityColor(props: any, SuperMap3D: any) {
  if (props.man_made === 'storage_tank' || props.type === 'tank') {
    return SuperMap3D.Color.fromCssColorString('#d4a373').withAlpha(0.85)
  }
  if (typeof props.hazard_level === 'number' && props.hazard_level >= 0.7) {
    return SuperMap3D.Color.fromCssColorString('#e63946').withAlpha(0.8)
  }
  return SuperMap3D.Color.fromCssColorString('#8d99ae').withAlpha(0.75)
}

function destroyScene() {
  try {
    if (viewer) {
      viewer.entities?.removeAll()
      viewer.destroy?.()
    }
  } catch {
    // 忽略销毁异常
  }
  viewer = null
  scene = null
}

function reload() {
  destroyScene()
  loading.value = true
  loadFailed.value = false
  fallbackToIframe.value = false
  stats.value = { facilities: 0, sensors: 0, enterprises: 0 }
  scenarioLoading.value = false
  scenarioLoaded.value = false
  scenarioError.value = ''
  scenarioStats.value = { concentrationCells: 0, dangerCells: 0, leakSource: '' }
  void initScene()
}
</script>

<template>
  <section class="real-scene">
    <!-- 三维专题扩展容器 -->
    <div
      v-show="!fallbackToIframe"
      ref="containerRef"
      class="scene-container"
      :class="{ 'is-loading': loading }"
    ></div>

    <!-- iPortal 三维数字大屏（iClient3D 扩展资源不可用时显示） -->
    <iframe
      v-if="fallbackToIframe"
      :key="1"
      src="http://8.130.175.232:18190/iportal/apps/mapdashboard/v2/index.html?id=1782865708&action=view&mode=pc"
      title="SuperMap iPortal 三维数字大屏"
      class="fallback-frame"
      frameborder="0"
      allowfullscreen
    ></iframe>

    <!-- 状态条 -->
    <div v-if="loading && !fallbackToIframe" class="scene-state loading-state">
      <div class="state-ring"></div>
      <div>
        <p class="state-title">正在加载三维数字园区</p>
        <p class="state-desc">{{ statusText }}</p>
      </div>
    </div>

    <div v-if="fallbackToIframe" class="scene-state fallback-state">
      <p class="state-title">三维专题扩展资源未就绪</p>
      <p class="state-desc">
        当前展示 SuperMap iPortal 三维数字大屏。若需查看 iClient3D 专题扩展，请将 iClient3D for WebGL
        解压至 frontend/public/iclient3d/ 后重新加载页面。
      </p>
      <el-button class="retry-btn" :icon="Refresh" @click="reload">重新加载扩展场景</el-button>
    </div>

    <!-- 三维场景信息条 -->
    <div v-if="!loading && !fallbackToIframe" class="scene-info">
      <div class="info-row">
        <span class="info-label">引擎</span>
        <span class="info-value">SuperMap iClient3D for WebGL</span>
      </div>
      <div class="info-row">
        <span class="info-label">坐标系</span>
        <span class="info-value">CGCS2000 (EPSG:4490)</span>
      </div>
      <div class="info-row">
        <span class="info-label">设施数</span>
        <span class="info-value">{{ stats.facilities }}</span>
      </div>
      <div class="info-row">
        <span class="info-label">传感器</span>
        <span class="info-value">{{ stats.sensors }}</span>
      </div>
      <div class="info-row">
        <span class="info-label">底图</span>
        <span class="info-value">天地图影像 + OSM 建筑轮廓</span>
      </div>

      <!-- 应急场景图层（浓度场 + 泄漏源），前端直调算法服务 -->
      <div class="scenario-block">
        <button
          class="scenario-btn"
          :disabled="scenarioLoading || scenarioLoaded"
          @click="loadScenarioLayers"
        >
          {{ scenarioLoading ? '加载中…' : scenarioLoaded ? '场景图层已加载' : '加载应急场景图层' }}
        </button>
        <p v-if="scenarioLoaded" class="scenario-stat">
          浓度单元 {{ scenarioStats.concentrationCells }}（高危 {{ scenarioStats.dangerCells }}）<br />
          泄漏源：{{ scenarioStats.leakSource }}
        </p>
        <p v-else-if="scenarioError" class="scenario-error">
          算法服务未就绪：{{ scenarioError }}
        </p>
        <p v-else class="scenario-hint">
          点击按钮调用算法服务加载 CO 扩散浓度场与泄漏源反演图层（演示参数）
        </p>
      </div>

      <div class="info-hint">建筑轮廓拉伸来自 OSM 公开要素，不等同于实景三维或倾斜摄影成果</div>
    </div>
  </section>
</template>

<style scoped lang="scss">
.real-scene {
  position: relative;
  width: 100vw;
  height: 100vh;
  overflow: hidden;
  background: linear-gradient(135deg, #071526 0%, #0a192f 48%, #112240 100%);
}

.scene-container {
  width: 100%;
  height: 100%;
  background: #071526;
}

.scene-container.is-loading {
  opacity: 0.4;
}

.fallback-frame {
  width: 100%;
  height: 100%;
  border: 0;
  background: #071526;
}

.scene-state {
  position: absolute;
  left: 28px;
  bottom: 28px;
  z-index: 2;
  display: flex;
  align-items: flex-start;
  flex-direction: column;
  gap: 14px;
  max-width: min(520px, calc(100% - 56px));
  padding: 18px 20px;
  box-sizing: border-box;
  border: 1px solid rgba(64, 224, 208, 0.35);
  background: rgba(10, 25, 47, 0.82);
  color: #e6f7ff;
  box-shadow: 0 16px 48px rgba(0, 0, 0, 0.28);
  backdrop-filter: blur(10px);
}

.loading-state {
  flex-direction: row;
  align-items: center;
}

.state-ring {
  width: 26px;
  height: 26px;
  border: 3px solid rgba(64, 224, 208, 0.24);
  border-top-color: #40e0d0;
  border-radius: 50%;
  animation: spin 0.9s linear infinite;
  flex: 0 0 auto;
}

.state-title {
  margin: 0;
  font-size: 16px;
  font-weight: 700;
  color: #fff;
}

.state-desc {
  margin: 6px 0 0;
  font-size: 13px;
  line-height: 1.6;
  color: rgba(230, 247, 255, 0.78);
}

.retry-btn {
  height: 36px;
  border-color: #40e0d0;
  background: rgba(64, 224, 208, 0.1);
  color: #e6f7ff;
}

.retry-btn:hover,
.retry-btn:focus {
  border-color: #69fff0;
  background: rgba(64, 224, 208, 0.18);
  color: #fff;
}

.scene-info {
  position: absolute;
  right: 28px;
  top: 28px;
  z-index: 2;
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 16px 18px;
  border: 1px solid rgba(64, 224, 208, 0.3);
  background: rgba(10, 25, 47, 0.82);
  color: #e6f7ff;
  font-size: 12px;
  line-height: 1.6;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
  backdrop-filter: blur(10px);
  min-width: 240px;
}

.info-row {
  display: flex;
  justify-content: space-between;
  gap: 16px;
}

.info-label {
  color: rgba(230, 247, 255, 0.6);
}

.info-value {
  color: #fff;
  font-weight: 600;
}

.info-hint {
  margin-top: 6px;
  padding-top: 6px;
  border-top: 1px dashed rgba(64, 224, 208, 0.25);
  font-size: 11px;
  color: rgba(230, 247, 255, 0.55);
}

.scenario-block {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px dashed rgba(64, 224, 208, 0.25);
}

.scenario-btn {
  width: 100%;
  height: 32px;
  border: 1px solid rgba(64, 224, 208, 0.5);
  border-radius: 6px;
  background: rgba(64, 224, 208, 0.12);
  color: #e6f7ff;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
}

.scenario-btn:hover:not(:disabled) {
  border-color: #69fff0;
  background: rgba(64, 224, 208, 0.22);
  color: #fff;
}

.scenario-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.scenario-stat {
  margin: 6px 0 0;
  font-size: 11px;
  line-height: 1.6;
  color: rgba(120, 230, 180, 0.85);
}

.scenario-error {
  margin: 6px 0 0;
  font-size: 11px;
  line-height: 1.5;
  color: rgba(255, 160, 160, 0.85);
}

.scenario-hint {
  margin: 6px 0 0;
  font-size: 11px;
  line-height: 1.5;
  color: rgba(230, 247, 255, 0.5);
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

@media (max-width: 640px) {
  .scene-state,
  .scene-info {
    left: 16px;
    right: 16px;
    max-width: none;
    padding: 14px;
  }
  .scene-info {
    top: 16px;
  }
}
</style>
