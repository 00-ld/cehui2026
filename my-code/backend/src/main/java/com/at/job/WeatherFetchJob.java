package com.at.job;

import com.at.mapper.EnvironmentReadingMapper;
import com.at.pojo.EnvironmentReading;
import com.at.service.QWeatherService;
import jakarta.annotation.Resource;
import lombok.extern.slf4j.Slf4j;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.util.Optional;

/**
 * 和风天气定时拉取任务：周期性调用 {@link QWeatherService} 获取实时气象并写入 environment_reading 表。
 *
 * <p>数据来源标记 source=real:qweather:{location}，符合 docs/dataset-sources.md 真实数据溯源规范。
 * 未配置 qweather.api-key 或 qweather.location 时静默跳过，不报错、不污染日志。</p>
 */
@Slf4j
@Component
public class WeatherFetchJob {

    @Resource
    private QWeatherService qWeatherService;

    @Resource
    private EnvironmentReadingMapper environmentReadingMapper;

    /**
     * 每 10 分钟拉取一次实时气象；initialDelay 30s 等应用与依赖就绪。
     * fixedDelay 保证上一次执行结束后再计时，天然不并发。
     */
    @Scheduled(fixedDelay = 600_000L, initialDelay = 30_000L)
    public void fetchWeather() {
        Optional<EnvironmentReading> optional = qWeatherService.fetchCurrentWeather();
        if (optional.isEmpty()) {
            log.debug("和风天气跳过本次拉取（未配置 key/location 或调用失败）");
            return;
        }
        EnvironmentReading reading = optional.get();
        int rows = environmentReadingMapper.insert(reading);
        if (rows > 0) {
            log.info("和风天气实时气象已入库: id={}, source={}, observedAt={}, windSpeed={} m/s, windDir={}",
                    reading.getId(), reading.getSource(), reading.getObservedAt(),
                    reading.getWindSpeed(), reading.getWindDirection());
        } else {
            log.warn("和风天气实时气象入库失败: observedAt={}", reading.getObservedAt());
        }
    }
}
