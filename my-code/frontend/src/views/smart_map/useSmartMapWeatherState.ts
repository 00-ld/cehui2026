import { ref } from 'vue'
import { reqEnvironmentReadingLatest, type EnvironmentReadingRecord } from '@/api/environmentReading'

export interface SmartMapWeatherState {
  windSpeed: number
  windDir: number
  temp: number
  rain: number
  humidity: number
  pressure: number
  windSpeedKmh: number
  obsTime: string
}

export type SmartMapWeatherSource = 'simulated' | 'real'

export interface SmartMapWeatherSyncResult {
  ok: boolean
  source: SmartMapWeatherSource
  record?: EnvironmentReadingRecord
  message: string
}

export interface SmartMapWeatherSyncTargets {
  // 把真实气象同步进扩散表单字段，使扩散模型真正跑在真实风场上。
  applyToDiffusionForm: (patch: {
    windSpeed: number
    windDirection: number
    ambientTemperature: number
    humidity: number
  }) => void
}

export function useSmartMapWeatherState() {
  const weatherState = ref<SmartMapWeatherState>({
    windSpeed: 2,
    windDir: 135,
    temp: 28,
    rain: 0,
    humidity: 60,
    pressure: 1013,
    windSpeedKmh: 0,
    obsTime: '',
  })
  const weatherSource = ref<SmartMapWeatherSource>('simulated')

  function initializeWeatherData() {
    weatherSource.value = 'simulated'
    weatherState.value = {
      ...weatherState.value,
      windSpeedKmh: 0,
      obsTime: '',
    }
  }

  /**
   * 从后端 /api/environment-reading/latest 拉取最新真实气象并回填面板状态。
   * 记录 source 以 real:qweather: 为前缀时视为真实气象；其余视为模拟。
   * 同时通过 targets.applyToDiffusionForm 把风场写进扩散表单，使下一次扩散仿真使用真实气象。
   */
  async function syncRealWeather(
    targets?: SmartMapWeatherSyncTargets,
  ): Promise<SmartMapWeatherSyncResult> {
    try {
      const res = await reqEnvironmentReadingLatest()
      const record = res?.data
      if (!record || !res?.ok) {
        return {
          ok: false,
          source: 'simulated',
          message: res?.message || '暂无真实气象记录（后端未配置和风天气 key）',
        }
      }

      const isReal = String(record.source || '').startsWith('real:')
      weatherSource.value = isReal ? 'real' : 'simulated'
      const windSpeed = Number(record.windSpeed ?? 0) || 0
      const windDir = Number(record.windDirection ?? 0) || 0
      const temp = Number(record.temperature ?? 0) || 0
      const humidity = Number(record.humidity ?? 0) || 0
      const pressure = Number(record.pressure ?? 0) || 0
      weatherState.value = {
        windSpeed,
        windDir,
        temp,
        rain: weatherState.value.rain,
        humidity,
        pressure,
        windSpeedKmh: Math.round(windSpeed * 36) / 10,
        obsTime: record.observedAt || '',
      }

      if (targets?.applyToDiffusionForm) {
        targets.applyToDiffusionForm({
          windSpeed,
          windDirection: windDir,
          ambientTemperature: temp,
          humidity,
        })
      }

      return {
        ok: true,
        source: weatherSource.value,
        record,
        message: isReal ? '已同步实时气象' : '已拉取气象记录（来源非 real，按模拟展示）',
      }
    } catch {
      return {
        ok: false,
        source: 'simulated',
        message: '拉取实时气象失败，请检查后端服务',
      }
    }
  }

  return {
    initializeWeatherData,
    syncRealWeather,
    weatherSource,
    weatherState,
  }
}
