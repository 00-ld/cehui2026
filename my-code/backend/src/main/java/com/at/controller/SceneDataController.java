package com.at.controller;

import com.at.pojo.Result;
import com.at.pojo.Sensor;
import com.at.pojo.dto.SensorResponseDTO;
import com.at.service.SensorService;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.annotation.Resource;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.GetMapping;

import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.io.InputStream;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * 数字园区三维场景标准化 JSON 接口（测绘学科大赛测绘叙事核心）。
 *
 * <p>对应 docs/项目总体要求.md 第 41 行"后端为 iPortal 提供标准化 JSON 数据接口"。
 * 本接口为自研三维（SuperMap iClient3D for WebGL）提供 CGCS2000(EPSG:4490) 标准化场景数据，
 * 与二维 Canvas 视图共用同一套真实数据源（OSM 设施 + sensor 表 + 园区参考原点）。
 *
 * <p>诚实口径：设施来源于 OpenStreetMap（ODbL），非现场实测；传感器布点为按 GB/T 50493-2019
 * 自动生成的占位点，待现场核实。浓度场与泄漏源反演结果由前端三维组件直接调用算法服务，
 * 本接口不重算、不缓存算法结果，避免与二维视图产生数据歧义。
 */
@Slf4j
@RestController
@RequestMapping("/api/scene")
public class SceneDataController {

    /** 园区设施 GeoJSON 源数据（EPSG:4490），来自 OSM Overpass 拉取，溯源见 docs/park-layout-digitization.md。 */
    @Value("file:datasets/processed/park_layout/facility.geojson")
    private org.springframework.core.io.Resource facilityGeoJsonResource;

    /** 园区企业多边形 GeoJSON 源数据，用于三维场景企业地块标注。 */
    @Value("file:datasets/processed/park_layout/enterprise.geojson")
    private org.springframework.core.io.Resource enterpriseGeoJsonResource;

    @Resource
    private SensorService sensorService;

    private final ObjectMapper objectMapper = new ObjectMapper();

    /**
     * 园区设施 GeoJSON（CGCS2000 EPSG:4490），供三维场景按 building:levels 拉伸白模。
     * 每个 Feature 的 properties 含 name/type/hazard_level/man_made 等字段，geometry 为 Polygon。
     */
    @GetMapping("/facilities")
    public Result<JsonNode> getFacilities() {
        JsonNode geoJson = readGeoJson(facilityGeoJsonResource, "facility");
        if (geoJson == null) {
            return Result.of(500, "设施 GeoJSON 数据未就绪", null);
        }
        int featureCount = geoJson.has("features") ? geoJson.get("features").size() : 0;
        log.info("查询园区设施 GeoJSON, 要素数: {}", featureCount);
        return Result.success(geoJson);
    }

    /**
     * 园区企业地块 GeoJSON（CGCS2000 EPSG:4490），供三维场景绘制企业多边形边界。
     */
    @GetMapping("/enterprises")
    public Result<JsonNode> getEnterprises() {
        JsonNode geoJson = readGeoJson(enterpriseGeoJsonResource, "enterprise");
        if (geoJson == null) {
            return Result.of(500, "企业 GeoJSON 数据未就绪", null);
        }
        int featureCount = geoJson.has("features") ? geoJson.get("features").size() : 0;
        log.info("查询园区企业 GeoJSON, 要素数: {}", featureCount);
        return Result.success(geoJson);
    }

    /**
     * 传感器列表（含局部米坐标 x/y 与安装高度），三维场景按坐标落点。
     * 与二维 smart_map 视图共用 sensor 表，确保数据源一致。
     */
    @GetMapping("/sensors")
    public Result<List<SensorResponseDTO>> getSensors() {
        List<Sensor> list = sensorService.getAllSensors();
        log.info("查询园区传感器(场景接口), 数量: {}", list.size());
        return Result.success(list.stream().map(SensorResponseDTO::fromEntity).toList());
    }

    /**
     * 园区场景元信息：参考原点、坐标系、地图尺寸、数据溯源。
     * 供三维场景初始化相机视角与坐标锚点，与 frontend/src/data/coordinate.js 的 GEO_REFERENCE 一致。
     */
    @GetMapping("/meta")
    public Result<Map<String, Object>> getSceneMeta() {
        Map<String, Object> meta = new LinkedHashMap<>();
        Map<String, Object> origin = new LinkedHashMap<>();
        origin.put("longitude", 118.776725);
        origin.put("latitude", 32.274449);
        origin.put("baseAltitude", 18);
        meta.put("origin", origin);
        meta.put("crs", "EPSG:4490");
        meta.put("crsName", "CGCS2000 国家大地坐标系");
        meta.put("mapWidthMeters", 1587.2);
        meta.put("mapHeightMeters", 947.2);
        meta.put("dataSources", Map.of(
                "facilities", "OpenStreetMap ODbL, 拉取于 2026-07-04, Overpass API",
                "sensors", "sensor 表, 按 GB/T 50493-2019 自动布点",
                "imagery", "天地图 CGCS2000 卫星瓦片, 在线引用"
        ));
        meta.put("honestBoundary", "设施为 OSM 众包数据非现场实测；传感器为占位点待现场核实；未获取真实倾斜摄影数据");
        meta.put("verificationDoc", "docs/park-layout-digitization.md");
        return Result.success(meta);
    }

    /** 读取 GeoJSON 资源为 Jackson JsonNode，文件缺失时返回 null 并记录警告。 */
    private JsonNode readGeoJson(org.springframework.core.io.Resource resource, String label) {
        if (resource == null || !resource.exists()) {
            log.warn("{} GeoJSON 资源不存在: {}", label, resource);
            return null;
        }
        try (InputStream in = resource.getInputStream()) {
            return objectMapper.readTree(in);
        } catch (Exception e) {
            log.error("读取 {} GeoJSON 失败: {}", label, e.getMessage());
            return null;
        }
    }
}
