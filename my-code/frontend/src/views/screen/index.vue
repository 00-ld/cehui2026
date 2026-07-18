<script setup lang="ts">
/** 数字园区入口：默认接入 SuperMap iPortal 三维数字大屏。 */
import { ref } from 'vue'
import RealScene3D from './RealScene3D.vue'

defineOptions({ name: 'ScreenEntry' })

type ViewMode = 'self' | 'iportal'
const mode = ref<ViewMode>('iportal')
const iportalUrl = import.meta.env.VITE_IPORTAL_DASHBOARD_URL
  || 'http://8.130.175.232:18190/iportal/apps/mapdashboard/v2/index.html?id=1782865708&action=view&mode=pc'
</script>

<template>
  <section class="screen-entry">
    <div class="mode-switch">
      <button
        class="mode-btn"
        :class="{ active: mode === 'iportal' }"
        @click="mode = 'iportal'"
      >
        iPortal 三维大屏
      </button>
      <button
        class="mode-btn"
        :class="{ active: mode === 'self' }"
        @click="mode = 'self'"
      >
        三维专题扩展
      </button>
    </div>

    <RealScene3D v-if="mode === 'self'" />

    <div v-if="mode === 'iportal'" class="iportal-wrap">
      <iframe
        :src="iportalUrl"
        title="SuperMap iPortal 三维数字大屏"
        class="iportal-frame"
        frameborder="0"
        allowfullscreen
      ></iframe>
    </div>
  </section>
</template>

<style scoped lang="scss">
.screen-entry {
  position: relative;
  width: 100vw;
  height: 100vh;
  overflow: hidden;
  background: #071526;
}

.mode-switch {
  position: absolute;
  top: 20px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 10;
  display: flex;
  gap: 8px;
  padding: 6px;
  border: 1px solid rgba(64, 224, 208, 0.3);
  background: rgba(10, 25, 47, 0.82);
  border-radius: 8px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
  backdrop-filter: blur(10px);
}

.mode-btn {
  padding: 8px 16px;
  border: 1px solid transparent;
  border-radius: 6px;
  background: transparent;
  color: rgba(230, 247, 255, 0.7);
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
}

.mode-btn:hover {
  color: #fff;
  background: rgba(64, 224, 208, 0.1);
}

.mode-btn.active {
  border-color: #40e0d0;
  background: rgba(64, 224, 208, 0.18);
  color: #fff;
}

.iportal-wrap {
  position: relative;
  width: 100%;
  height: 100%;
}

.iportal-frame {
  width: 100%;
  height: 100%;
  border: 0;
  background: #071526;
}

@media (max-width: 640px) {
  .mode-switch {
    top: 12px;
    width: calc(100% - 24px);
    justify-content: center;
  }
  .mode-btn {
    padding: 6px 10px;
    font-size: 12px;
  }
}
</style>
