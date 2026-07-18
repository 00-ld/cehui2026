/// <reference types="vite/client" />

declare module '*.vue' {
  import type { DefineComponent } from 'vue'
  const component: DefineComponent<Record<string, never>, Record<string, never>, unknown>
  export default component
}

// 环境变量类型声明。
interface ImportMetaEnv {
  readonly VITE_APP_BASE_API: string
  readonly VITE_ALGORITHM_BASE_API: string
  readonly VITE_IPORTAL_DASHBOARD_URL: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}
