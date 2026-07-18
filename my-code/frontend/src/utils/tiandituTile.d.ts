// 天地图瓦片工具类型声明（tiandituTile.js 为 JS 实现，补充 TS 声明供 vue-tsc 校验）

export interface TileDrawOptions {
  scale: number
  mapRect: {
    x: number
    y: number
    w: number
    h: number
  }
}

/** 是否启用天地图底图（缺 tk 时返回 false，调用方回退 DOM 贴图） */
export function isTiandituEnabled(): boolean

/**
 * 注册瓦片就绪回调。上层在 render 初始化时调用，传入重绘函数。
 * 瓦片异步加载完成（首帧或新视口）后在 requestAnimationFrame 里调用回调触发重绘，
 * 避免首帧瓦片未加载完降级画 DOM 后不再恢复显示瓦片。
 */
export function setTileReadyCallback(cb: () => void): void

/** 绘制天地图瓦片底图到 Canvas（地图米坐标空间），返回是否已绘制 */
export function drawTiandituTiles(
  ctx: CanvasRenderingContext2D,
  options: TileDrawOptions,
): boolean

export const TIANDITU_CONFIG: {
  mode: string
  baseLayer: string
  noteLayer: string
  tileSize: number
}
