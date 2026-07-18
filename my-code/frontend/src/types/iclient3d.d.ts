/**
 * SuperMap iClient3D for WebGL 全局类型声明。
 *
 * iClient3D 通过本地脚本（frontend/public/iclient3d/Cesium/Cesium.js）动态加载，
 * 挂载 window.SuperMap3D 与 window.Cesium 全局对象（UMD bundle，不走 ES import）。
 * 此处仅声明最小可用类型，避免 any 报错同时保持调用灵活（三维 API 庞大，按需补全）。
 *
 * 纯全局声明文件，不含 import/export，否则会变成模块而丢失全局性。
 */
declare interface Window {
  SuperMap3D?: any
  Cesium?: any
}
