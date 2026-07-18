// 南京江北新材料科技园 真实地理要素（来源 OpenStreetMap ODbL）
// 由 tools/generate_real_map_assets_from_osm.py 自动生成（2026-07-04）
// 设施坐标由 OSM 多边形外包矩形转局部米坐标得到，原点 (118.776725°E, 32.274449°N) 见 coordinate.js
// 溯源见 docs/park-layout-digitization.md 与 datasets/processed/park_layout/_source.json

export const REAL_MAP = {
  image: '/maps/real-park-dom.jpg',
  sourceWidthPx: 31744,
  sourceHeightPx: 18944,
  assetWidthPx: 3968,
  assetHeightPx: 2368,
  metersPerSourcePixel: 0.05,
  metersPerAssetPixel: 0.4,
  width: 1587.2,
  height: 947.2,
  source: 'external-real-dom-source/ResultDOM_2.tiff',
  standardBasis: 'GB/T 50493-2019',
}

export const dataBoundary = {
  x: 0,
  y: 0,
  w: REAL_MAP.width,
  h: REAL_MAP.height,
}

export const facilities = [
  { id: 'osm-041', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 245.5, y: 0, w: 98.2, h: 68.0, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-059', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 772.5, y: 0, w: 106.7, h: 89.5, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-042', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 288.3, y: 11.2, w: 106.7, h: 103.4, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-057', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 746.5, y: 21.9, w: 59.0, h: 60.6, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-056', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 712.5, y: 61.0, w: 41.7, h: 39.0, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-044', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 398.5, y: 62.9, w: 42.1, h: 42.1, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-035', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 230.9, y: 65.8, w: 98.5, h: 94.9, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-058', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 802.7, y: 70.7, w: 49.4, h: 49.1, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-060', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'production', x: 845.5, y: 73.3, w: 142.6, h: 147.6, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-043', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 345.1, y: 88.9, w: 113.7, h: 120.3, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-045', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 428.5, y: 92.1, w: 39.9, h: 39.6, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-034', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 202.9, y: 96.8, w: 82.4, h: 80.0, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-053', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 661.6, y: 107.8, w: 43.3, h: 44.0, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-055', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 723.0, y: 110.0, w: 171.8, h: 165.5, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-033', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 153.3, y: 129.9, w: 131.1, h: 126.7, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-046', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 471.5, y: 135.9, w: 45.1, h: 46.3, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-036', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 270.9, y: 164.7, w: 45.7, h: 39.2, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-050', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 624.6, y: 176.4, w: 126.7, h: 120.1, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-051', name: "利德东方橡塑科技股份有限公司", type: 'tank', x: 707.4, y: 179.3, w: 16.3, h: 16.3, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-088', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 330.3, y: 187.9, w: 24.5, h: 23.8, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-090', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 439.2, y: 189.7, w: 44.7, h: 44.5, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-069', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'production', x: 966.8, y: 190.7, w: 121.6, h: 118.8, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-031', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 578.8, y: 191.8, w: 62.3, h: 61.3, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-037', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 336.7, y: 195.8, w: 95.2, h: 91.2, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-052', name: "利德东方橡塑科技股份有限公司", type: 'tank', x: 727.7, y: 196.0, w: 16.3, h: 16.3, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-032', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 75.8, y: 197.6, w: 178.1, h: 185.0, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-089', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 431.2, y: 212.6, w: 46.3, h: 47.8, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-054', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 739.7, y: 212.8, w: 45.7, h: 44.1, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-030', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 534.1, y: 218.1, w: 65.6, h: 66.9, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-038', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 243.4, y: 218.6, w: 133.0, h: 136.0, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-048', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 612.5, y: 240.0, w: 112.2, h: 110.0, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-025', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 927.4, y: 264.4, w: 36.3, h: 36.4, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-014', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 488.3, y: 274.3, w: 113.7, h: 110.6, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-047', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 577.5, y: 282.0, w: 114.6, h: 113.7, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-049', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'production', x: 712.9, y: 290.8, w: 96.7, h: 110.4, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-039', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 222.1, y: 305.5, w: 92.6, h: 98.2, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-024', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 885.0, y: 306.8, w: 36.3, h: 36.4, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-029', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 977.4, y: 307.9, w: 27.5, h: 27.5, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-068', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 1062.8, y: 319.7, w: 31.7, h: 31.9, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-013', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 410.3, y: 330.4, w: 227.7, h: 216.2, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-028', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 954.9, y: 340.5, w: 17.6, h: 17.6, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-067', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 1032.0, y: 349.3, w: 31.7, h: 31.9, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-080', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'production', x: 1116.4, y: 349.9, w: 89.0, h: 92.8, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-011', name: "利德东方橡塑科技股份有限公司", type: 'tank', x: 0, y: 357.0, w: 29.4, h: 54.4, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-027', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 933.9, y: 362.0, w: 17.6, h: 17.6, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-015', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 584.4, y: 364.3, w: 70.7, h: 69.8, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-066', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 1004.3, y: 378.3, w: 31.7, h: 31.9, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-040', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 231.0, y: 380.1, w: 34.6, h: 41.8, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-017', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 810.9, y: 381.7, w: 36.3, h: 36.4, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-091', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'production', x: 906.5, y: 383.0, w: 40.2, h: 49.5, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-026', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'production', x: 649.0, y: 392.0, w: 73.7, h: 75.0, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-065', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 974.0, y: 408.7, w: 31.7, h: 31.9, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-010', name: "利德东方橡塑科技股份有限公司", type: 'tank', x: 33.8, y: 413.3, w: 54.4, h: 54.4, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-016', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 775.6, y: 413.8, w: 36.3, h: 36.4, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-020', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 859.2, y: 428.0, w: 27.5, h: 27.5, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-078', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 1081.5, y: 430.7, w: 38.1, h: 38.0, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-092', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'production', x: 942.9, y: 431.4, w: 47.3, h: 46.3, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-012', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 747.8, y: 454.4, w: 27.5, h: 27.5, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-019', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 825.4, y: 460.0, w: 27.5, h: 27.5, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-064', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'production', x: 896.5, y: 473.1, w: 44.1, h: 43.2, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-009', name: "利德东方橡塑科技股份有限公司", type: 'tank', x: 0, y: 474.5, w: 35.8, h: 43.9, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-077', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 1037.0, y: 474.6, w: 38.1, h: 37.9, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-007', name: "利德东方橡塑科技股份有限公司", type: 'tank', x: 103.7, y: 493.7, w: 46.8, h: 46.8, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-018', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 793.6, y: 494.4, w: 27.5, h: 27.5, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-001', name: "利德东方橡塑科技股份有限公司", type: 'production', x: 455.9, y: 498.2, w: 76.6, h: 78.0, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-023', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 891.7, y: 500.7, w: 20.6, h: 20.6, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-081', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 1148.4, y: 500.9, w: 24.1, h: 24.2, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-079', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'production', x: 984.7, y: 511.4, w: 54.5, h: 53.5, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-061', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'production', x: 630.8, y: 517.7, w: 50.9, h: 52.8, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-022', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 871.9, y: 521.1, w: 20.6, h: 20.6, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-074', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'production', x: 957.6, y: 525.4, w: 36.3, h: 36.5, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-082', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 1118.9, y: 535.0, w: 19.9, h: 19.9, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-062', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'production', x: 733.8, y: 540.2, w: 54.7, h: 51.1, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-006', name: "利德东方橡塑科技股份有限公司", type: 'tank', x: 151.7, y: 541.7, w: 46.8, h: 46.8, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-021', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 850.1, y: 543.1, w: 20.6, h: 20.6, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-008', name: "利德东方橡塑科技股份有限公司", type: 'tank', x: 52.8, y: 545.9, w: 46.8, h: 46.8, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-083', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 1092.3, y: 561.2, w: 19.9, h: 19.9, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-084', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 1154.7, y: 570.3, w: 16.7, h: 16.7, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-002', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 651.1, y: 579.0, w: 54.1, h: 54.1, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-086', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'production', x: 1056.6, y: 586.0, w: 24.1, h: 23.2, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-075', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'production', x: 956.1, y: 589.2, w: 65.6, h: 76.3, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-063', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'production', x: 646.0, y: 589.9, w: 175.3, h: 174.9, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-005', name: "利德东方橡塑科技股份有限公司", type: 'tank', x: 100.2, y: 593.4, w: 46.8, h: 46.8, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-070', name: "利德东方橡塑科技股份有限公司", type: 'tank', x: 3.4, y: 593.6, w: 23.4, h: 23.5, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-085', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 1126.9, y: 596.8, w: 16.7, h: 16.7, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-073', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'production', x: 881.7, y: 597.7, w: 110.6, h: 105.0, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-093', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'production', x: 1071.6, y: 601.6, w: 11.9, h: 11.2, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-076', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'production', x: 1048.9, y: 613.8, w: 54.5, h: 54.1, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-071', name: "利德东方橡塑科技股份有限公司", type: 'tank', x: 26.6, y: 616.0, w: 23.4, h: 23.5, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-087', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'production', x: 1089.4, y: 618.5, w: 36.5, h: 36.5, zone: 'prod_a', status: '运行中', personnel: 0, hazardLevel: 0.7, desc: "OSM 真实地理要素（production），来源 OpenStreetMap ODbL" },
  { id: 'osm-003', name: "中国石化集团资产经营管理有限公司扬子石化分公司自备电厂", type: 'tank', x: 600.9, y: 626.9, w: 54.1, h: 54.1, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-004', name: "利德东方橡塑科技股份有限公司", type: 'tank', x: 247.8, y: 639.5, w: 46.8, h: 46.8, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
  { id: 'osm-072', name: "利德东方橡塑科技股份有限公司", type: 'tank', x: 51.5, y: 641.6, w: 23.4, h: 23.5, zone: 'tank_farm', status: '运行中', personnel: 0, hazardLevel: 0.85, desc: "OSM 真实地理要素（tank），来源 OpenStreetMap ODbL" },
]

export const facilityById = new Map(facilities.map(facility => [facility.id, facility]))

export const keyAreas = facilities
  .filter(item => item.hazardLevel >= 0.7)
  .map(item => ({
    id: `key-${item.id}`,
    name: item.name,
    x: item.x,
    y: item.y,
    w: item.w,
    h: item.h,
  }))

export const roads = [
  { id: 'road-north-main', x: 0, y: 226, w: 1587.2, h: 20, main: true },
  { id: 'road-south-main', x: 0, y: 678, w: 1587.2, h: 22, main: true },
  { id: 'road-west-main', x: 229, y: 0, w: 18, h: 947.2, main: true },
  { id: 'road-east-main', x: 1216, y: 0, w: 22, h: 947.2, main: true },
  { id: 'road-center-west', x: 760, y: 226, w: 16, h: 452, main: false },
  { id: 'road-center-east', x: 940, y: 226, w: 16, h: 452, main: false },
  { id: 'road-west-service', x: 392, y: 226, w: 14, h: 452, main: false },
  { id: 'road-mid-service', x: 668, y: 226, w: 14, h: 452, main: false },
  { id: 'road-east-yard-service', x: 1068, y: 226, w: 14, h: 452, main: false },
  { id: 'road-row-north', x: 229, y: 336, w: 1009, h: 14, main: false },
  { id: 'road-row-middle', x: 229, y: 448, w: 1009, h: 16, main: false },
  { id: 'road-row-south', x: 229, y: 556, w: 1009, h: 14, main: false },
  { id: 'road-west-loop', x: 247, y: 246, w: 16, h: 432, main: false },
  { id: 'road-tank-loop', x: 582, y: 246, w: 14, h: 432, main: false },
  { id: 'road-logistics-loop', x: 984, y: 246, w: 14, h: 432, main: false },
]

export const pipes = []

export const zones = [
  { id: 'prod_a', name: '西中生产区', color: '#4d7c67', tag: '生产', status: '运行中', key: true },
  { id: 'prod_b', name: '东北罐组区', color: '#667085', tag: '罐组', status: '运行中', key: true },
  { id: 'prod_b2', name: '东中生产区', color: '#4d7c67', tag: '生产', status: '运行中' },
  { id: 'tank_farm', name: '西南储罐泵区', color: '#6b7fa3', tag: '储运', status: '运行中', key: true },
  { id: 'tower_area', name: '塔器罐组区', color: '#8a6a8a', tag: '塔器', status: '运行中', key: true },
  { id: 'utility', name: '公用工程区', color: '#5a6a7a', tag: '辅助', status: '运行中' },
  { id: 'warehouse', name: '仓储物流区', color: '#6a6a5a', tag: '仓储', status: '正常' },
  { id: 'fire_safety', name: '应急装卸边界', color: '#a05a4a', tag: '应急', status: '正常' },
]

export const stats = [
  { filter: 'all', value: facilities.length, label: '识别区域', color: 'var(--accent)' },
  { filter: 'building', value: facilities.filter(item => item.type === 'production').length, label: '生产装置', color: '' },
  { filter: 'tank', value: facilities.filter(item => item.type === 'tank').length, label: '罐组', color: '' },
  { filter: 'tower', value: facilities.filter(item => item.type === 'tower').length, label: '塔器', color: '' },
  { filter: 'key', value: keyAreas.length, label: '重点区域', color: 'var(--info)' },
]

export const legends = [
  { type: 'real-map', label: '真实二维DOM', shape: '', style: 'background:#8ea7b8;' },
  { type: 'production', label: '识别生产装置区', shape: '', style: 'background:rgba(77,124,103,0.28);border:1px solid #4d7c67;' },
  { type: 'tank', label: '识别罐组区', shape: '', style: 'background:rgba(107,127,163,0.28);border:1px solid #6b7fa3;' },
  { type: 'tower', label: '识别塔器区', shape: '', style: 'background:rgba(138,106,138,0.28);border:1px solid #8a6a8a;' },
  { type: 'warehouse', label: '仓储物流区', shape: '', style: 'background:rgba(106,106,90,0.28);border:1px solid #6a6a5a;' },
  { type: 'key-area', label: '重点设备边界', shape: '', style: 'background:rgba(56,189,248,0.18);border:1px dashed #38bdf8;' },
]

export const alerts = [
  { type: 'info', icon: 'fas fa-map-location-dot', text: '二维底图已切换为真实DOM，坐标单位为米', time: '当前' },
]

export const parkEntrances = [
  { id: 'park-west', kind: 'park', edge: 'left', x: 238, y: 235, label: '西侧道路入口', tooltipSide: 'right' },
  { id: 'park-east', kind: 'park', edge: 'right', x: 1228, y: 684, label: '东侧道路入口', tooltipSide: 'left' },
  { id: 'park-north', kind: 'park', edge: 'top', x: 1218, y: 230, label: '北侧道路入口', tooltipSide: 'bottom' },
  { id: 'park-south', kind: 'park', edge: 'bottom', x: 1218, y: 682, label: '南侧道路入口', tooltipSide: 'top' },
]

export const buildingEntrances = facilities.map((facility) => ({
  id: `building-${facility.id}`,
  kind: 'building',
  edge: 'left',
  parentId: facility.id,
  x: facility.x,
  y: facility.y + facility.h / 2,
  label: `${facility.name} 边界点`,
  tooltipSide: 'right',
}))

export const groundSpeckles = []

export function getFacilityAnchorPoint(facility) {
  if (!facility) return null
  return {
    x: facility.x + (facility.w || 0) / 2,
    y: facility.y + (facility.h || 0) / 2,
  }
}
