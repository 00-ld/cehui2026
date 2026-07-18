#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从 OpenStreetMap (Overpass API) 自动拉取南京江北新材料科技园区域的真实地理要素，
分类导出为 GeoJSON (EPSG:4490 / CGCS2000)，供 M3 园区布局数字化使用。

数据来源：OpenStreetMap，许可证 ODbL (https://www.openstreetmap.org/copyright)。
坐标系：OSM 坐标为 WGS84 (EPSG:4326)，与 CGCS2000 (EPSG:4490) 椭球差异厘米级，
        日常应用数值一致，本脚本输出的 GeoJSON 显式声明 CRS=EPSG:4490。

输出文件（到 datasets/processed/park_layout/）：
  - park_zone.geojson     园区工业用地边界（landuse=industrial）
  - enterprise.geojson    命名的化工/材料类企业地块
  - facility.geojson      储罐/装置/厂房等设施（man_made + building）
  - road.geojson          道路网
  - sensor.geojson        预生成的传感器布点（按 facility 中心 + GB/T 50493-2019 口径）

用法：
  python tools/fetch_park_layout_from_osm.py
"""
from __future__ import annotations

import json
import time
import urllib.request
import urllib.parse
from pathlib import Path
from datetime import date

# 南京江北新材料科技园核心区范围（OSM 实测工业用地簇中心）
# 约 32.20-32.30°N, 118.76-118.88°E，覆盖主要化工装置区
PARK_BBOX = (32.20, 118.76, 32.30, 118.88)  # (south, west, north, east)
OUTPUT_DIR = Path("datasets/processed/park_layout")
OVERPASS_URL = "https://overpass-api.de/api/interpreter"
USER_AGENT = "ChemicalParkProject/1.0 (academic competition; contact: dev@local)"
SOURCE_URL = "https://www.openstreetmap.org/copyright"
TODAY = date.today().isoformat()


def overpass_query(query: str, retries: int = 3) -> dict:
    """调用 Overpass API，返回解析后的 JSON。"""
    data = urllib.parse.urlencode({"data": query}).encode("utf-8")
    req = urllib.request.Request(
        OVERPASS_URL,
        data=data,
        headers={"User-Agent": USER_AGENT, "Content-Type": "application/x-www-form-urlencoded"},
    )
    last_err = None
    for attempt in range(retries):
        try:
            print(f"  Overpass 请求 (尝试 {attempt + 1}/{retries})...")
            with urllib.request.urlopen(req, timeout=120) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as exc:
            last_err = exc
            print(f"    失败: {exc}，{30}s 后重试...")
            time.sleep(30)
    raise RuntimeError(f"Overpass 请求失败: {last_err}")


def to_geojson_feature(elem: dict, extra_props: dict | None = None) -> dict | None:
    """OSM element -> GeoJSON Feature。仅处理 way/relation 的几何。"""
    etype = elem.get("type")
    props = dict(elem.get("tags", {}))
    if extra_props:
        props.update(extra_props)
    props.setdefault("osm_id", f"{etype}/{elem.get('id')}")
    props.setdefault("source", "OpenStreetMap")
    props.setdefault("source_url", SOURCE_URL)
    props.setdefault("digitized_at", TODAY)

    geom = elem.get("geometry")  # way 的节点坐标列表
    if etype == "node":
        coords = [elem["lon"], elem["lat"]]
        return {"type": "Feature", "properties": props,
                "geometry": {"type": "Point", "coordinates": coords}}
    if not geom or len(geom) < 2:
        return None
    coords = [[n["lon"], n["lat"]] for n in geom]
    # 闭合多边形（首尾相同）
    is_area = elem.get("tags", {}).get("area") == "yes" or "landuse" in elem.get("tags", {}) \
        or "building" in elem.get("tags", {}) or "man_made" in elem.get("tags", {})
    if is_area and coords[0] != coords[-1]:
        coords.append(coords[0])
    gtype = "Polygon" if is_area else "LineString"
    return {"type": "Feature", "properties": props,
            "geometry": {"type": gtype, "coordinates": coords if gtype == "LineString" else [coords]}}


def write_geojson(features: list, filename: str, crs_epsg: int = 4490) -> int:
    """写入 GeoJSON 文件，带 CRS 声明。"""
    if not features:
        print(f"  {filename}: 无要素，跳过")
        return 0
    fc = {
        "type": "FeatureCollection",
        "name": filename.replace(".geojson", ""),
        "crs": {"type": "name", "properties": {"name": f"urn:ogc:def:crs:EPSG::{crs_epsg}"}},
        "features": features,
    }
    out = OUTPUT_DIR / filename
    out.write_text(json.dumps(fc, ensure_ascii=False), encoding="utf-8")
    print(f"  {filename}: {len(features)} 要素 → {out}")
    return len(features)


def classify_facility_type(tags: dict) -> str:
    """OSM tags -> realMapAssets.js 的 facility.type。"""
    man_made = tags.get("man_made", "")
    building = tags.get("building", "")
    if "tank" in man_made or "storage" in man_made:
        return "tank"
    if "tower" in man_made:
        return "tower"
    if building in ("warehouse", "industrial", "factory"):
        return "warehouse" if building == "warehouse" else "production"
    if "utility" in man_made or "wastewater" in man_made or "plant" in man_made:
        return "utility"
    return "production"


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    s, w, n, e = PARK_BBOX
    print(f"=== 拉取南京江北新材料科技园 OSM 数据 ===")
    print(f"范围: {w},{s} ~ {e},{n} (EPSG:4490 近似)")

    # 1) 园区工业用地边界 + 企业命名地块
    print("\n[1/5] 拉取园区工业用地边界 (landuse=industrial)...")
    q_zone = f'''
[out:json][timeout:120];
(
  way["landuse"="industrial"]({s},{w},{n},{e});
  relation["landuse"="industrial"]({s},{w},{n},{e});
);
out geom;
'''
    data = overpass_query(q_zone)
    zone_feats = []
    for el in data.get("elements", []):
        if el.get("type") == "way":
            f = to_geojson_feature(el, {"layer": "park_zone"})
            if f:
                zone_feats.append(f)
    write_geojson(zone_feats, "park_zone.geojson")

    # 2) 企业命名地块（真实企业多边形，排除道路/管线等线状要素）
    # 修复 2026-07-04：原查询未排除 highway，导致"化工大道"等道路 LineString 被当成企业。
    # 新查询：必须有多边形语义（landuse=industrial 且有 name，或有 operator 的化工地块），
    # 并显式排除 highway/man_made=pipeline 等，确保只拉真实企业/厂区多边形。
    print("\n[2/5] 拉取化工/材料类企业命名地块（仅多边形，排除道路）...")
    q_ent = f'''
[out:json][timeout:180];
(
  way["landuse"="industrial"]["name"]({s},{w},{n},{e});
  relation["landuse"="industrial"]["name"]({s},{w},{n},{e});
  way["man_made"~"works|plant"]["name"]({s},{w},{n},{e});
  way["operator"]["name"~"化工|化学|材料|储运|石化|精细化工|新材料|科技|实业|公司"]({s},{w},{n},{e});
);
out geom tags;
'''
    data = overpass_query(q_ent)
    ent_feats = []
    seen_osm_ids = set()  # 去重（同一 osm_id 可能被多条查询分支命中）
    for el in data.get("elements", []):
        if el.get("type") != "way":
            continue
        tags = el.get("tags", {})
        # 硬排除：道路、管线、铁路、水路等线状要素不得作为企业
        if tags.get("highway") or tags.get("railway") or tags.get("waterway") or tags.get("pipeline"):
            continue
        name = tags.get("name", "")
        operator = tags.get("operator", "")
        # 企业名优先 name，其次 operator
        business = name or operator
        if not business:
            continue
        osm_id = f"way/{el.get('id')}"
        if osm_id in seen_osm_ids:
            continue
        seen_osm_ids.add(osm_id)
        f = to_geojson_feature(el, {
            "layer": "enterprise",
            "business": business,
            "lot_id": tags.get("ref", ""),
            "hazard_level": "高" if any(k in business for k in ["石化", "化工", "化学"]) else "中",
        })
        # 仅保留多边形（to_geojson_feature 对 landuse/man_made 标记 is_area=True 生成 Polygon）
        if f and f["geometry"]["type"] == "Polygon":
            ent_feats.append(f)
    write_geojson(ent_feats, "enterprise.geojson")

    # 3) 设施（储罐/装置/厂房）
    print("\n[3/5] 拉取储罐/装置/厂房等设施...")
    q_fac = f'''
[out:json][timeout:120];
(
  way["man_made"~"storage_tank|tank|tower|industrial|wastewater_plant|water_works"]({s},{w},{n},{e});
  way["building"~"industrial|warehouse|factory"]({s},{w},{n},{e});
);
out geom tags;
'''
    data = overpass_query(q_fac)
    fac_feats = []
    fac_centers = []
    for el in data.get("elements", []):
        if el.get("type") == "way":
            tags = el.get("tags", {})
            ftype = classify_facility_type(tags)
            f = to_geojson_feature(el, {
                "layer": "facility",
                "type": ftype,
                "enterprise_id": tags.get("operator", tags.get("name", "")),
                "hazard_level": 0.7 if ftype in ("tank", "tower") else 0.4,
            })
            if f:
                fac_feats.append(f)
                # 收集设施中心点用于传感器布点
                ring = f["geometry"]["coordinates"][0]
                cx = sum(p[0] for p in ring) / len(ring)
                cy = sum(p[1] for p in ring) / len(ring)
                fac_centers.append((cx, cy, ftype))
    write_geojson(fac_feats, "facility.geojson")

    # 4) 道路
    print("\n[4/5] 拉取园区道路网...")
    q_road = f'''
[out:json][timeout:120];
(
  way["highway"~"motorway|trunk|primary|secondary|tertiary|residential|service|unclassified"]({s},{w},{n},{e});
);
out geom tags;
'''
    data = overpass_query(q_road)
    road_feats = []
    for el in data.get("elements", []):
        if el.get("type") == "way":
            tags = el.get("tags", {})
            highway = tags.get("highway", "")
            is_main = 1 if highway in ("motorway", "trunk", "primary", "secondary") else 0
            f = to_geojson_feature(el, {
                "layer": "road",
                "id": f"road/{el.get('id')}",
                "main": is_main,
                "width_m": 12 if is_main else 6,
            })
            if f:
                road_feats.append(f)
    write_geojson(road_feats, "road.geojson")

    # 5) 传感器布点（按 facility 中心 + GB/T 50493-2019 口径自动生成）
    print("\n[5/5] 按 facility 中心生成传感器布点...")
    sensor_feats = []
    gas_types = ["CO", "NH3", "CH4", "O2"]
    for i, (cx, cy, ftype) in enumerate(fac_centers):
        # 储罐区配可燃+有毒，装置区配有毒，边界点配 O2
        if ftype == "tank":
            gases = ["CH4", "O2"]
            height = 0.5
            rng = 4.0
        elif ftype == "tower":
            gases = ["CO", "NH3"]
            height = 2.2
            rng = 4.0
        else:
            gases = ["CO", "O2"]
            height = 1.5
            rng = 8.0
        for gas in gases:
            sensor_feats.append({
                "type": "Feature",
                "properties": {
                    "id": f"sensor-{i+1:03d}-{gas}",
                    "type": gas,
                    "install_height": height,
                    "effective_range": rng,
                    "enterprise_id": f"facility-{i+1:03d}",
                    "install_remark": f"GB/T 50493-2019 布点；依据 OSM {ftype} 设施中心自动生成",
                    "source": "OpenStreetMap+GB/T50493",
                    "source_url": SOURCE_URL,
                    "digitized_at": TODAY,
                },
                "geometry": {"type": "Point", "coordinates": [cx, cy]},
            })
    write_geojson(sensor_feats, "sensor.geojson")

    # 汇总 + 溯源元数据
    summary = {
        "park": "南京江北新材料科技园 (OSM 数据自动拉取)",
        "bbox": list(PARK_BBOX),
        "crs": "EPSG:4490 (CGCS2000, 数值与 WGS84 一致)",
        "source": "OpenStreetMap",
        "source_url": SOURCE_URL,
        "license": "ODbL (https://opendatacommons.org/licenses/odbl/)",
        "fetched_at": TODAY,
        "tool": "tools/fetch_park_layout_from_osm.py",
        "counts": {
            "park_zone": len(zone_feats),
            "enterprise": len(ent_feats),
            "facility": len(fac_feats),
            "road": len(road_feats),
            "sensor": len(sensor_feats),
        },
        "note": "OSM 数据为公开众包数据，非现场实测；企业/设施命名来自 OSM 标签，"
                "不代表完整企业名录；传感器布点为按 GB/T 50493-2019 口径自动生成的占位点，待现场核实。",
    }
    (OUTPUT_DIR / "_source.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n=== 完成。溯源元数据: {OUTPUT_DIR / '_source.json'} ===")
    print(json.dumps(summary["counts"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
