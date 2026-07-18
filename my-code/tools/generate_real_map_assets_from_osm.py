#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从 OSM 拉取的 GeoJSON 生成新的 frontend/src/data/realMapAssets.js。

策略（核心区子块方案）：
- 以 OSM facility 几何中心 (118.803320°E, 32.256155°N) 为新原点（已写入 coordinate.js 的 GEO_REFERENCE）。
- 选取原点周围 2km × 1.2km 的核心装置区设施（与前端地图 1587.2m × 947.2m 尺寸接近）。
- 把每个 OSM 设施多边形转成外包矩形 (x, y, w, h)，clamp 到地图边界内。
- 保留 realMapAssets.js 原有结构（REAL_MAP/dataBoundary/facilities/facilityById/keyAreas/roads/zones/stats/legends），
  仅替换 facilities 为真实 OSM 数据；roads/zones/stats/legends 等保留占位（M3 范围仅设施层）。

数据来源：OpenStreetMap (ODbL)，溯源见 docs/park-layout-digitization.md。
"""
from __future__ import annotations

import json
import math
from pathlib import Path

# 与 coordinate.js 的 GEO_REFERENCE 保持一致（真实原点，设施最密集簇左上角）
# 2026-07-04 重新计算：该窗口覆盖 160 个 facility 中心点（完全在内 123 个），
# 对比旧原点 (118.785315, 32.270652) 仅 42 个，密度提升 3 倍。
ORIGIN_LON = 118.776725
ORIGIN_LAT = 32.274449
EARTH_RADIUS = 6378137.0

# 地图尺寸（与现有 realMapAssets.js 一致，不改扩散网格）
MAP_WIDTH = 1587.2
MAP_HEIGHT = 947.2

# 核心区选取范围：原点周围约 2km × 1.2km（经纬度窗口）
# 经度 1° ≈ 111320 * cos(lat) m，纬度 1° ≈ 111320 m
HALF_WIDTH_DEG = 1000 / (111320 * math.cos(ORIGIN_LAT * math.pi / 180))   # ±1km 经度
HALF_HEIGHT_DEG = 600 / 111320                                            # ±0.6km 纬度

PARK_LAYOUT_DIR = Path("datasets/processed/park_layout")
OUTPUT = Path("frontend/src/data/realMapAssets.js")


def lonlat_to_local(lon: float, lat: float) -> tuple[float, float]:
    """CGCS2000 经纬度 -> 地图局部米坐标（与 coordinate.js geoToWorld 一致，不 clamp）。"""
    lon_rad = lon * math.pi / 180
    lat_rad = lat * math.pi / 180
    origin_lon_rad = ORIGIN_LON * math.pi / 180
    origin_lat_rad = ORIGIN_LAT * math.pi / 180
    origin_merc_x = EARTH_RADIUS * origin_lon_rad
    origin_merc_y = EARTH_RADIUS * math.log(math.tan(math.pi / 4 + origin_lat_rad / 2))
    merc_x = EARTH_RADIUS * lon_rad
    merc_y = EARTH_RADIUS * math.log(math.tan(math.pi / 4 + lat_rad / 2))
    return (merc_x - origin_merc_x, origin_merc_y - merc_y)


def clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def polygon_bbox_local(coords: list) -> tuple[float, float, float, float] | None:
    """OSM 多边形坐标 [[lon,lat],...] -> 局部米坐标外包矩形 (x, y, w, h)。"""
    if not coords or len(coords) < 2:
        return None
    xs, ys = [], []
    for lon, lat in coords:
        lx, ly = lonlat_to_local(lon, lat)
        xs.append(lx)
        ys.append(ly)
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    # clamp 到地图边界
    x = clamp(x0, 0, MAP_WIDTH)
    y = clamp(y0, 0, MAP_HEIGHT)
    w = clamp(x1, 0, MAP_WIDTH) - x
    h = clamp(y1, 0, MAP_HEIGHT) - y
    if w < 4 or h < 4:  # 太小的设施舍去（< 4m，Canvas 不可见）
        return None
    return (x, y, w, h)


def in_core_zone(lon: float, lat: float) -> bool:
    """是否在原点周围 2km × 1.2km 核心区内。"""
    return (ORIGIN_LON - HALF_WIDTH_DEG <= lon <= ORIGIN_LON + HALF_WIDTH_DEG
            and ORIGIN_LAT - HALF_HEIGHT_DEG <= lat <= ORIGIN_LAT + HALF_HEIGHT_DEG)


def facility_center_local(coords: list) -> tuple[float, float]:
    """多边形中心（局部米坐标）。"""
    xs, ys = [], []
    for lon, lat in coords:
        lx, ly = lonlat_to_local(lon, lat)
        xs.append(lx)
        ys.append(ly)
    return (sum(xs) / len(xs), sum(ys) / len(ys))


def type_label(ftype: str) -> dict:
    """facility.type -> 中文名 + hazardLevel + zone。"""
    mapping = {
        "tank": {"name": "储罐区", "hazard": 0.85, "zone": "tank_farm"},
        "tower": {"name": "塔器区", "hazard": 0.80, "zone": "tower_area"},
        "production": {"name": "生产装置区", "hazard": 0.70, "zone": "prod_a"},
        "warehouse": {"name": "仓储区", "hazard": 0.45, "zone": "warehouse"},
        "utility": {"name": "公用工程区", "hazard": 0.45, "zone": "utility"},
    }
    return mapping.get(ftype, {"name": "装置区", "hazard": 0.60, "zone": "prod_a"})


def main() -> None:
    import subprocess

    fac_geojson = json.loads((PARK_LAYOUT_DIR / "facility.geojson").read_text(encoding="utf-8"))
    ent_geojson = json.loads((PARK_LAYOUT_DIR / "enterprise.geojson").read_text(encoding="utf-8"))

    # 企业名按位置匹配（用 facility 中心找最近的企业多边形质心）
    # 仅取 Polygon 企业（fetch 脚本已排除 highway，但这里再防御性过滤一次）
    ent_centers = []
    for f in ent_geojson["features"]:
        g = f["geometry"]
        if g["type"] != "Polygon":
            continue
        ring = g["coordinates"][0]
        if not ring:
            continue
        lons = [p[0] for p in ring]
        lats = [p[1] for p in ring]
        ent_centers.append({
            "name": f["properties"].get("business", ""),
            "lon": sum(lons) / len(lons),
            "lat": sum(lats) / len(lats),
        })

    def nearest_enterprise_name(lon: float, lat: float) -> str:
        if not ent_centers:
            return ""
        best, best_d = "", 1e9
        for e in ent_centers:
            d = (e["lon"] - lon) ** 2 + (e["lat"] - lat) ** 2
            if d < best_d:
                best_d, best = d, e["name"]
        return best

    facilities = []
    idx = 0
    for f in fac_geojson["features"]:
        coords = f["geometry"]["coordinates"]
        pts = coords[0] if isinstance(coords[0][0], list) else coords
        if not pts or len(pts) < 3:
            continue
        lons = [p[0] for p in pts]
        lats = [p[1] for p in pts]
        clon = sum(lons) / len(lons)
        clat = sum(lats) / len(lats)
        if not in_core_zone(clon, clat):
            continue
        bbox = polygon_bbox_local(pts)
        if not bbox:
            continue
        x, y, w, h = bbox
        ftype = f["properties"].get("type", "production")
        label = type_label(ftype)
        ent_name = nearest_enterprise_name(clon, clat)
        idx += 1
        facilities.append({
            "id": f"osm-{idx:03d}",
            "name": ent_name or f"{label['name']}-{idx:03d}",
            "type": ftype,
            "x": round(x, 1),
            "y": round(y, 1),
            "w": round(w, 1),
            "h": round(h, 1),
            "zone": label["zone"],
            "status": "运行中",
            "personnel": 0,
            "hazardLevel": label["hazard"],
            "desc": f"OSM 真实地理要素（{ftype}），来源 OpenStreetMap ODbL",
        })

    # 按位置排序（左上到右下），便于阅读
    facilities.sort(key=lambda f: (f["y"], f["x"]))

    print(f"=== 选取核心区设施: {len(facilities)} 个 ===")
    type_counts = {}
    for f in facilities:
        type_counts[f["type"]] = type_counts.get(f["type"], 0) + 1
    print(f"分类: {type_counts}")

    # 生成 realMapAssets.js（保留原结构，替换 facilities；roads/zones 等保持占位）
    js = generate_js(facilities)
    OUTPUT.write_text(js, encoding="utf-8")
    print(f"\n=== 已生成 {OUTPUT} ===")
    print(f"设施数: {len(facilities)}")


def generate_js(facilities: list) -> str:
    """从 git HEAD 读原版 realMapAssets.js，只替换 facilities 数组内容，保留所有其它导出。"""
    import subprocess
    original = subprocess.check_output(
        ["git", "show", "HEAD:frontend/src/data/realMapAssets.js"],
        cwd=".", text=True, encoding="utf-8", errors="replace",
    )

    fac_lines = []
    for f in facilities:
        fac_lines.append(
            f"  {{ id: '{f['id']}', name: {json.dumps(f['name'], ensure_ascii=False)}, "
            f"type: '{f['type']}', x: {f['x']}, y: {f['y']}, w: {f['w']}, h: {f['h']}, "
            f"zone: '{f['zone']}', status: '{f['status']}', personnel: {f['personnel']}, "
            f"hazardLevel: {f['hazardLevel']}, desc: {json.dumps(f['desc'], ensure_ascii=False)} }},"
        )
    fac_block = "\n".join(fac_lines)

    # 在原版 facilities 数组里替换内容：找到 "export const facilities = [" 到对应 "]" 的范围
    import re
    # 替换 facilities 数组内容（从 "export const facilities = [" 后到第一个独立的 "]")
    pattern = re.compile(r"(export const facilities = \[)(.*?)(\n\])", re.DOTALL)
    header = (
        "// 南京江北新材料科技园 真实地理要素（来源 OpenStreetMap ODbL）\n"
        "// 由 tools/generate_real_map_assets_from_osm.py 自动生成（2026-07-04）\n"
        f"// 设施坐标由 OSM 多边形外包矩形转局部米坐标得到，原点 ({ORIGIN_LON}°E, {ORIGIN_LAT}°N) 见 coordinate.js\n"
        "// 溯源见 docs/park-layout-digitization.md 与 datasets/processed/park_layout/_source.json\n\n"
    )
    # 去掉原版头部注释（第一段到第一个 export 之前）
    first_export = original.find("export const REAL_MAP")
    body = original[first_export:] if first_export >= 0 else original
    new_body = pattern.sub(rf"\1\n{fac_block}\3", body, count=1)
    return header + new_body



if __name__ == "__main__":
    main()
