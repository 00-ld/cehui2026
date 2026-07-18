<template>
  <div class="app-shell" data-deploy-revision="http-login-cache-20260701">
    <router-view></router-view>
    <footer class="site-records" aria-label="网站备案信息">
      <a
        class="record-link"
        href="https://beian.miit.gov.cn/"
        target="_blank"
        rel="noopener noreferrer"
      >
        赣 ICP 备 2026014561 号
      </a>
      <span class="record-separator" aria-hidden="true">|</span>
      <span class="police-record" title="公安网备案号预留位">
        <img class="police-record-icon" src="/gongan-beian.svg" alt="" aria-hidden="true" />
        <span>公安网备案号待备案</span>
      </span>
    </footer>
  </div>
</template>

<script setup lang="ts">

</script>

<style scoped>
.app-shell {
  min-height: 100vh;
}

.site-records {
  position: fixed;
  left: 50%;
  bottom: 10px;
  transform: translateX(-50%);
  z-index: 3000;
  display: flex;
  gap: 8px;
  align-items: center;
  justify-content: center;
  color: rgba(230, 240, 246, 0.78);
  font-size: 12px;
  line-height: 1.5;
  white-space: nowrap;
  text-shadow: 0 1px 3px rgba(0, 0, 0, 0.45);
}

.record-link {
  color: inherit;
  text-decoration: none;
}

.record-link:hover {
  color: #ffffff;
  text-decoration: underline;
}

.record-separator {
  color: rgba(230, 240, 246, 0.62);
}

.police-record {
  display: inline-flex;
  gap: 4px;
  align-items: center;
  color: rgba(230, 240, 246, 0.62);
}

.police-record-icon {
  width: 14px;
  height: 14px;
  flex: 0 0 14px;
}

@media (max-width: 640px) {
  .site-records {
    right: 12px;
    bottom: 8px;
    left: 12px;
    transform: none;
    flex-wrap: wrap;
    gap: 4px 8px;
    font-size: 11px;
    white-space: normal;
  }
}
</style>
