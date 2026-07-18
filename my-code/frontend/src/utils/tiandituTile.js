// 天地图瓦片加载与渲染工具
//
// 测绘比赛合规底图：天地图 CGCS2000 卫星影像（img_w）+ 中文注记（cia_w），EPSG:3857 Web 墨卡托瓦片。
// 瓦片以"地图米坐标矩形"形式绘制到 Canvas，与现有设施/传感器层共享同一套视口变换，避免漂移。
//
// 接入方式（代理模式，2026-07-05 修正）：前端请求 /tianditu/{layer}/{z}/{x}/{y}，
// 由 vite.config.ts（dev）或 nginx（生产）反向代理转发到 https://t0.tianditu.gov.cn 并注入服务端 tk。
// 服务端 tk 仅存 frontend/.env.local 的 TIANDITU_SERVER_TK（gitignored，非 VITE_ 前缀不进 bundle），
// 前端 bundle 不含 tk，符合 docs/dataset-sources.md 合规红线。
// 之前版本曾用 VITE_TIANDITU_TK 前端直连，tk 会编译进 bundle 公开泄露，已废弃。
//
// 启用控制：VITE_TIANDITU_ENABLED 未设或为 'true' 时启用代理底图；
// 代理 tk 未配置或瓦片加载失败时自动降级到 DOM 贴图（real-park-dom.jpg）。
//
// 坐标系说明：天地图原生 CGCS2000（EPSG:4490），_w 后缀瓦片为 Web 墨卡托（EPSG:3857）。
// 本模块把地图米坐标矩形 -> CGCS2000 经纬度 -> Web 墨卡托平面 -> 瓦片 XYZ。

import {
  worldToGeo,
  GEO_REFERENCE,
  MAP_WIDTH_METERS,
  MAP_HEIGHT_METERS,
} from '@/data/coordinate'

const TIANDITU_ENABLED = import.meta.env.VITE_TIANDITU_ENABLED !== 'false'
const TIANDITU_BASE_LAYER = 'img_w'
const TIANDITU_NOTE_LAYER = 'cia_w'

const TILE_SIZE = 256 // 天地图瓦片像素尺寸
const EARTH_RADIUS = 6378137 // Web 墨卡托椭球长半轴

// 是否启用天地图底图（默认启用；显式 VITE_TIANDITU_ENABLED=false 时关闭，回退 DOM 贴图）
export function isTiandituEnabled() {
  return TIANDITU_ENABLED
}

// CGCS2000 经纬度 -> Web 墨卡托平面坐标（米）
function lonLatToMercator(lon, lat) {
  const lonRad = (lon * Math.PI) / 180
  const latRad = (lat * Math.PI) / 180
  return {
    x: EARTH_RADIUS * lonRad,
    y: EARTH_RADIUS * Math.log(Math.tan(Math.PI / 4 + latRad / 2)),
  }
}

// 地图米坐标矩形 -> 对应的经纬度范围（用 coordinate.js 的 worldToGeo，保持坐标系一致）
function mapRectToLonLat(rect) {
  const tl = worldToGeo(rect.x, rect.y) // 左上
  const br = worldToGeo(rect.x + rect.w, rect.y + rect.h) // 右下
  return {
    minLon: Math.min(tl.longitude, br.longitude),
    maxLon: Math.max(tl.longitude, br.longitude),
    minLat: Math.min(tl.latitude, br.latitude),
    maxLat: Math.max(tl.latitude, br.latitude),
  }
}

// 根据当前缩放比例计算合适的瓦片层级 z。
// scale = 地图米 -> 屏幕像素；天地图 z 级在南京纬度（~32°）每像素约对应：
//   resolution(z) = 2*PI*R*cos(lat) / (256*2^z)
// 取使瓦片分辨率与屏幕分辨率最接近的 z。
function computeZoomLevel(scale) {
  const lat = GEO_REFERENCE.originLatitude
  const groundResolution =
    (2 * Math.PI * EARTH_RADIUS * Math.cos((lat * Math.PI) / 180)) /
    (TILE_SIZE * Math.pow(2, 16))
  // scale 是 米->像素，瓦片在 z=16 时每像素米数 = groundResolution
  // 目标：让瓦片像素分辨率 ≈ 1/scale (像素/米)，即 groundResolution(z) ≈ 1/scale
  // z = 16 + log2(scale * groundResolution)
  let z = 16 + Math.log2(scale * groundResolution)
  // 上限 16：z=17/18 瓦片数过多（单视图 600+），触发天地图服务端 tk 并发限流批量 403
  z = Math.max(1, Math.min(16, Math.round(z)))
  return z
}

// 经纬度范围 + z -> 需要加载的瓦片 XYZ 列表
function lonLatBoundsToTiles(minLon, maxLon, minLat, maxLat, z) {
  const tiles = []
  const originShift = Math.PI * EARTH_RADIUS // 墨卡托范围 [-originShift, originShift]
  const fullRes = (2 * originShift) / Math.pow(2, z) // 该 z 级每瓦片对应的墨卡托跨度

  const minMerc = lonLatToMercator(minLon, Math.max(minLat, -85.05)) // Web 墨卡托纬度限 ±85.05
  const maxMerc = lonLatToMercator(maxLon, Math.min(maxLat, 85.05))

  const minX = Math.floor((minMerc.x + originShift) / fullRes)
  const maxX = Math.floor((maxMerc.x + originShift) / fullRes)
  // 瓦片 TMS 与 Google/天地图差异：天地图用 TMS，TILEROW 从下往上递增
  // 但 img_w 的 wmts 用 Google 方案（row 从上往下）。这里按 Google 方案：
  const minY = Math.floor((originShift - maxMerc.y) / fullRes)
  const maxY = Math.floor((originShift - minMerc.y) / fullRes)

  for (let x = minX; x <= maxX; x++) {
    for (let y = minY; y <= maxY; y++) {
      const wrapX = ((x % Math.pow(2, z)) + Math.pow(2, z)) % Math.pow(2, z)
      tiles.push({ x: wrapX, y, z })
    }
  }
  return tiles
}

// 瓦片 XYZ -> 在地图米坐标系中的矩形位置（左上角米坐标 + 宽高米）
function tileToMapRect(tile, mapRect) {
  const originShift = Math.PI * EARTH_RADIUS
  const fullRes = (2 * originShift) / Math.pow(2, tile.z)

  // 瓦片左上角的墨卡托坐标
  const mercX = tile.x * fullRes - originShift
  const mercY = originShift - tile.y * fullRes
  // 瓦片右下角的墨卡托坐标
  const mercX2 = mercX + fullRes
  const mercY2 = mercY - fullRes

  // 墨卡托 -> 经纬度（反投影）
  const lon1 = (mercX / EARTH_RADIUS) * (180 / Math.PI)
  const lat1 =
    (2 * Math.atan(Math.exp(mercY / EARTH_RADIUS)) - Math.PI / 2) *
    (180 / Math.PI)
  const lon2 = (mercX2 / EARTH_RADIUS) * (180 / Math.PI)
  const lat2 =
    (2 * Math.atan(Math.exp(mercY2 / EARTH_RADIUS)) - Math.PI / 2) *
    (180 / Math.PI)

  // 经纬度 -> 地图米坐标（用 coordinate.js 的 geoToWorld 保持一致）
  // 注意 geoToWorld 会 clamp 到 [0, MAP_WIDTH/HEIGHT]，瓦片在地图外的部分会被钳到边界，绘制时通过裁剪处理
  const p1 = mercatorLonLatToMap(lon1, lat1)
  const p2 = mercatorLonLatToMap(lon2, lat2)

  return {
    x: Math.min(p1.x, p2.x),
    y: Math.min(p1.y, p2.y),
    w: Math.abs(p2.x - p1.x),
    h: Math.abs(p2.y - p1.y),
  }
}

// 经纬度 -> 地图米坐标（不 clamp，用于瓦片定位；瓦片可能超出地图边界，绘制时由 Canvas 裁剪）
function mercatorLonLatToMap(lon, lat) {
  // 复用 coordinate.js 的 geoToWorld 逻辑但去掉 clamp，保证瓦片在地图外也能正确定位
  const lonRad = (lon * Math.PI) / 180
  const latRad = (lat * Math.PI) / 180
  const ORIGIN_LON_RAD = (GEO_REFERENCE.originLongitude * Math.PI) / 180
  const ORIGIN_LAT_RAD = (GEO_REFERENCE.originLatitude * Math.PI) / 180
  const ORIGIN_MERCATOR_X = EARTH_RADIUS * ORIGIN_LON_RAD
  const ORIGIN_MERCATOR_Y =
    EARTH_RADIUS * Math.log(Math.tan(Math.PI / 4 + ORIGIN_LAT_RAD / 2))
  const mercatorX = EARTH_RADIUS * lonRad
  const mercatorY = EARTH_RADIUS * Math.log(Math.tan(Math.PI / 4 + latRad / 2))
  return {
    x: mercatorX - ORIGIN_MERCATOR_X,
    y: ORIGIN_MERCATOR_Y - mercatorY,
  }
}

// 瓦片图片缓存（按 url 缓存 Image 对象，避免重复加载）
const tileImageCache = new Map()
const pendingTiles = new Set()
// 严格串行队列：一个瓦片发完（成功/失败）再发下一个，彻底避免天地图服务端 tk 并发限流（批量 403）
const tileSerialQueue = []
let tileLoading = false

// 瓦片就绪回调：当新瓦片加载完成时通知上层重绘。
// 解决"首帧瓦片未加载完返回 null → 降级画 DOM → 加载完后无重绘 → 永远显示 DOM"的 bug。
let tileReadyCallback = null

/**
 * 注册瓦片就绪回调。上层在渲染初始化时调用一次，传入重绘函数。
 * 瓦片异步加载完成（首次或新视口）后会调用回调触发重绘。
 */
export function setTileReadyCallback(cb) {
  tileReadyCallback = cb
}

function notifyTileReady() {
  if (tileReadyCallback) {
    // 用 requestAnimationFrame 合并同帧多次完成，避免一帧内多次重绘
    // eslint-disable-next-line no-console
    console.log('[tianditu] tile ready, triggering redraw')
    requestAnimationFrame(tileReadyCallback)
  } else {
    // eslint-disable-next-line no-console
    console.warn('[tianditu] tile ready but no callback registered')
  }
}

async function processTileQueue() {
  if (tileLoading) return
  tileLoading = true
  while (tileSerialQueue.length > 0) {
    const { url, img, resolve } = tileSerialQueue.shift()
    if (tileImageCache.has(url)) {
      resolve(tileImageCache.get(url))
      continue
    }
    // 用 fetch 加载（可严格控制 + 重试），再转 Image 给 Canvas drawImage 用
    try {
      // eslint-disable-next-line no-console
      console.log('[tianditu] fetching tile:', url)
      const res = await fetch(url)
      if (res.ok) {
        const blob = await res.blob()
        const objectUrl = URL.createObjectURL(blob)
        await new Promise((r) => {
          img.onload = r
          img.onerror = r
          img.src = objectUrl
        })
        if (img.naturalWidth > 0) {
          tileImageCache.set(url, img)
          // 新瓦片就绪，通知上层重绘（这是修复降级不恢复的关键）
          notifyTileReady()
        }
      }
    } catch {
      // 单个瓦片失败不影响整体，下次渲染会重试
    }
    pendingTiles.delete(url)
    resolve(tileImageCache.get(url) || null)
    // 请求间微小间隔，给天地图服务端喘息，避免连续请求触发限流
    await new Promise((r) => setTimeout(r, 30))
  }
  tileLoading = false
}

function loadTileImage(url) {
  if (tileImageCache.has(url)) {
    return tileImageCache.get(url)
  }
  if (pendingTiles.has(url)) {
    return null // 正在加载或排队
  }
  const img = new Image()
  img.crossOrigin = 'anonymous'
  pendingTiles.add(url)
  tileSerialQueue.push({ url, img, resolve: () => {} })
  processTileQueue()
  return null // 本次返回 null，加载完成后 notifyTileReady 触发重绘
}

// 走 vite/nginx 代理：/tianditu/{layer}/{z}/{x}/{y} -> 天地图 wmts，tk 由代理层注入。
// 代理层见 vite.config.ts 的 '/tianditu' proxy 配置与 deploy nginx 同名 location。
function buildTileUrl(layer, tile) {
  return `/tianditu/${layer}/${tile.z}/${tile.x}/${tile.y}`
}

/**
 * 绘制天地图瓦片底图到 Canvas（地图米坐标空间）。
 * 在 drawSmartMapGround 之前调用，让瓦片作为最底层底图。
 * 未配置 tk 时自动跳过（返回 false，调用方回退 DOM 贴图）。
 *
 * @param {CanvasRenderingContext2D} ctx
 * @param {{ scale: number, mapRect: { x: number, y: number, w: number, h: number } }} options
 *   mapRect 为当前可见的地图米坐标矩形（通常就是 dataBoundary 或视口对应区域）
 * @returns {boolean} 是否已绘制（false 表示未启用/无 tk）
 */
export function drawTiandituTiles(ctx, options) {
  if (!isTiandituEnabled()) return false
  const { scale, mapRect } = options
  const lonLat = mapRectToLonLat(mapRect)
  const z = computeZoomLevel(scale)
  const tiles = lonLatBoundsToTiles(
    lonLat.minLon,
    lonLat.maxLon,
    lonLat.minLat,
    lonLat.maxLat,
    z,
  )

  // 限制单帧瓦片数，防止极端缩放拉爆请求
  const MAX_TILES_PER_FRAME = 64
  const tilesToDraw = tiles.slice(0, MAX_TILES_PER_FRAME)

  let drewAny = false
  for (const tile of tilesToDraw) {
    const rect = tileToMapRect(tile, mapRect)
    // 影像层
    const imgUrl = buildTileUrl(TIANDITU_BASE_LAYER, tile)
    const img = loadTileImage(imgUrl)
    if (img && img.complete && img.naturalWidth > 0) {
      ctx.drawImage(img, rect.x, rect.y, rect.w, rect.h)
      drewAny = true
    }
    // 注记层（叠加在影像之上）
    const noteUrl = buildTileUrl(TIANDITU_NOTE_LAYER, tile)
    const note = loadTileImage(noteUrl)
    if (note && note.complete && note.naturalWidth > 0) {
      ctx.drawImage(note, rect.x, rect.y, rect.w, rect.h)
    }
  }
  return drewAny
}

export const TIANDITU_CONFIG = {
  // 代理模式：tk 不在前端，由 vite.config.ts/nginx 代理层注入服务端 TIANDITU_SERVER_TK
  mode: 'proxy',
  baseLayer: TIANDITU_BASE_LAYER,
  noteLayer: TIANDITU_NOTE_LAYER,
  tileSize: TILE_SIZE,
}
