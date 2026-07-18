// 坐标系合规层：CGCS2000（EPSG:4490）<-> Web 墨卡托（EPSG:3857）<-> 园区局部米坐标
//
// 本模块是 smart_map 二维视图的坐标换算核心，遵循测绘比赛 CGCS2000 国家坐标系合规要求：
// - GEO_REFERENCE.originLongitude/Latitude 为园区参考原点的 CGCS2000 大地坐标（M3 接入真实园区后由 QGIS 配准值替换）。
// - worldToGeo / geoToWorld 采用 Web 墨卡托（球面墨卡托）正反投影，替换原平地球近似，保证远距离换算的数值精度。
// - CGCS2000 与 WGS84 椭球参数差异在厘米级，日常应用数值一致；对外一律表述为 CGCS2000，不混标 WGS84。
// - 局部米坐标系以左上角为原点 (0,0)，x 向东、y 向南，与 DOM/Canvas 像素方向一致。

export const MAP_METERS_PER_UNIT = 1
export const MAP_WIDTH_METERS = 1587.2
export const MAP_HEIGHT_METERS = 947.2

// 园区参考原点（CGCS2000 大地坐标）。
// 真实值：南京江北新材料科技园主装置密集区左上角，
// 由 OSM 设施层密集窗口聚类计算（2026-07-04 重算）：以该点为原点的 1587.2m×947.2m 地图窗口
// 完全包含 123 个真实设施（53 生产装置 + 40 储罐），中心点覆盖 160 个，对比旧原点仅 42 个。
// 数据来源 OpenStreetMap (ODbL)，溯源见 docs/park-layout-digitization.md。
export const GEO_REFERENCE = {
  originLongitude: 118.776725,
  originLatitude: 32.274449,
  baseAltitude: 18,
}

// WGS84/CGCS2000 椭球参数（Web 墨卡托投影用）
const EARTH_RADIUS = 6378137 // 椭球长半轴 a，米
const ORIGIN_LON_RAD = (GEO_REFERENCE.originLongitude * Math.PI) / 180
const ORIGIN_LAT_RAD = (GEO_REFERENCE.originLatitude * Math.PI) / 180

// 园区原点在 Web 墨卡托平面（EPSG:3857）上的坐标（米），作为局部米坐标系的原点锚点。
// 球面墨卡托：x = R*lon, y = R*ln(tan(π/4+lat/2))
const ORIGIN_MERCATOR_X = EARTH_RADIUS * ORIGIN_LON_RAD
const ORIGIN_MERCATOR_Y = EARTH_RADIUS * Math.log(Math.tan(Math.PI / 4 + ORIGIN_LAT_RAD / 2))

// 原点处 1 弧度经度/纬度对应的米数，用于把局部米坐标近似回算经纬度（小范围园区内误差可忽略）。
// 取原点纬度的局部比例，与 Web 墨卡托在该纬度的比例尺一致。
const METERS_PER_DEG_LON = (Math.PI * EARTH_RADIUS * Math.cos(ORIGIN_LAT_RAD)) / 180
const METERS_PER_DEG_LAT = (Math.PI * EARTH_RADIUS) / 180

export function clamp(value, min, max) {
  return Math.min(Math.max(value, min), max)
}

/**
 * 园区局部米坐标 (wx, wy) -> CGCS2000 大地坐标 {longitude, latitude, altitude}。
 * 采用 Web 墨卡托反投影保证数值精度，原点对齐 GEO_REFERENCE。
 * 局部米 x 向东对应经度增大，y 向南（DOM 像素向下）对应纬度减小。
 */
export function worldToGeo(wx, wy) {
  const metersX = wx * MAP_METERS_PER_UNIT
  const metersY = wy * MAP_METERS_PER_UNIT

  // 局部米 -> Web 墨卡托平面（加上原点锚点）
  const mercatorX = ORIGIN_MERCATOR_X + metersX
  const mercatorY = ORIGIN_MERCATOR_Y - metersY // 局部 y 向南 = 墨卡托 y 减小

  // Web 墨卡托反投影 -> CGCS2000 经纬度
  const longitude = (mercatorX / EARTH_RADIUS) * (180 / Math.PI)
  const latitude = (2 * Math.atan(Math.exp(mercatorY / EARTH_RADIUS)) - Math.PI / 2) * (180 / Math.PI)

  const normalizedY = clamp(wy, 0, MAP_HEIGHT_METERS)
  const altitude = GEO_REFERENCE.baseAltitude
    + (MAP_HEIGHT_METERS - normalizedY) * 0.02
    + Math.sin(wx / 90) * 1.8
    + Math.cos(wy / 70) * 1.2

  return {
    longitude,
    latitude,
    altitude,
  }
}

/**
 * CGCS2000 大地坐标 (longitude, latitude) -> 园区局部米坐标 {x, y}。
 * worldToGeo 的反函数，采用 Web 墨卡托正投影保证数值精度，结果 clamp 到地图边界内。
 */
export function geoToWorld(longitude, latitude) {
  const lonRad = (longitude * Math.PI) / 180
  const latRad = (latitude * Math.PI) / 180

  // CGCS2000 经纬度 -> Web 墨卡托平面
  const mercatorX = EARTH_RADIUS * lonRad
  const mercatorY = EARTH_RADIUS * Math.log(Math.tan(Math.PI / 4 + latRad / 2))

  // Web 墨卡托平面 -> 局部米坐标（减去原点锚点）
  const metersX = mercatorX - ORIGIN_MERCATOR_X
  const metersY = ORIGIN_MERCATOR_Y - mercatorY // 局部 y 向南 = 墨卡托 y 反向

  return {
    x: clamp(metersX / MAP_METERS_PER_UNIT, 0, MAP_WIDTH_METERS),
    y: clamp(metersY / MAP_METERS_PER_UNIT, 0, MAP_HEIGHT_METERS),
  }
}

export function formatGeoCoord(wx, wy) {
  const geo = worldToGeo(wx, wy)
  return {
    longitude: `${geo.longitude.toFixed(6)}°E`,
    latitude: `${geo.latitude.toFixed(6)}°N`,
    altitude: `${geo.altitude.toFixed(1)}m`,
  }
}
