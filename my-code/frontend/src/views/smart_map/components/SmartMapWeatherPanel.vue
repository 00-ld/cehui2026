<template>
  <section>
    <div class="panel-title">
      <i class="fas fa-cloud-sun"></i>
      气象环境
      <span :class="source === 'real' ? 'tag tag-green' : 'tag tag-gray'" class="weather-source-tag">
        {{ source === 'real' ? '实时天气' : '模拟天气' }}
      </span>
    </div>
    <div class="weather-stat-grid">
      <div class="weather-stat-mini">
        <div class="weather-value">
          {{ state.windSpeed.toFixed(1) }}
          <span>m/s</span>
        </div>
        <div v-if="source === 'real' && state.windSpeedKmh" class="weather-label">
          风速（{{ state.windSpeedKmh.toFixed(1) }} km/h）
        </div>
        <div v-else class="weather-label">风速（模型值）</div>
      </div>
      <div class="weather-stat-mini">
        <div class="weather-value">{{ state.windDir }}°</div>
        <div class="weather-label">风向</div>
      </div>
      <div class="weather-stat-mini">
        <div class="weather-value">{{ state.temp.toFixed(1) }}°C</div>
        <div class="weather-label">温度</div>
      </div>
    </div>
    <div v-if="source === 'real' && state.obsTime" class="weather-observed-time">
      观测时间：{{ state.obsTime }}
    </div>
    <button
      type="button"
      class="weather-sync-btn"
      :disabled="syncing"
      @click="onSync"
    >
      <i :class="syncing ? 'fas fa-spinner fa-spin' : 'fas fa-rotate'"></i>
      {{ syncing ? '同步中…' : '同步实时气象' }}
    </button>
    <div v-if="syncMessage" :class="syncOk ? 'weather-sync-msg ok' : 'weather-sync-msg err'">
      {{ syncMessage }}
    </div>
  </section>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import type { SmartMapWeatherSource, SmartMapWeatherState } from '../useSmartMapWeatherState'

defineOptions({
  name: 'SmartMapWeatherPanel',
})

const props = defineProps<{
  source: SmartMapWeatherSource
  state: SmartMapWeatherState
}>()

const emit = defineEmits<{
  sync: []
}>()

const syncing = ref(false)
const syncMessage = ref('')
const syncOk = ref(false)

async function onSync() {
  if (syncing.value) return
  syncing.value = true
  syncMessage.value = ''
  try {
    emit('sync')
  } finally {
    // 同步结果由父组件通过 sync-result 事件回填；这里仅复位加载态兜底。
    setTimeout(() => {
      syncing.value = false
    }, 1200)
  }
}

defineExpose({
  setSyncResult(ok: boolean, message: string) {
    syncing.value = false
    syncOk.value = ok
    syncMessage.value = message
    if (message) {
      setTimeout(() => {
        syncMessage.value = ''
      }, 4000)
    }
  },
})
</script>

<style scoped>
.panel-title {
  font-size: 11px;
  font-weight: 700;
  color: var(--fg-muted);
  letter-spacing: 2px;
  text-transform: uppercase;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  gap: 8px;
}
.panel-title i {
  color: var(--accent);
  font-size: 12px;
}
.weather-source-tag {
  font-size: 10px;
  margin-left: 6px;
}
.weather-stat-grid {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 10px;
}
.weather-stat-mini {
  background: #1e293b;
  border-radius: 6px;
  text-align: center;
  padding: 10px 4px;
}
.weather-value {
  font-size: 14px;
  font-weight: bold;
  color: var(--accent);
  font-family: 'Orbitron', sans-serif;
}
.weather-value span {
  font-size: 10px;
  opacity: 0.7;
}
.weather-label {
  font-size: 10px;
  color: var(--fg-muted);
  margin-top: 4px;
}
.weather-observed-time {
  margin-top: 6px;
  font-size: 11px;
  color: var(--fg-muted);
  text-align: center;
}
.weather-sync-btn {
  margin-top: 10px;
  width: 100%;
  padding: 6px 10px;
  font-size: 11px;
  color: var(--fg);
  background: rgba(56, 189, 248, 0.12);
  border: 1px solid rgba(56, 189, 248, 0.4);
  border-radius: 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  transition: background 0.15s ease;
}
.weather-sync-btn:hover:not(:disabled) {
  background: rgba(56, 189, 248, 0.22);
}
.weather-sync-btn:disabled {
  opacity: 0.55;
  cursor: not-allowed;
}
.weather-sync-msg {
  margin-top: 6px;
  font-size: 10px;
  text-align: center;
}
.weather-sync-msg.ok {
  color: #34d399;
}
.weather-sync-msg.err {
  color: #f87171;
}
</style>
