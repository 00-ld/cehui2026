// https://vitejs.dev/config/
import { defineConfig, loadEnv } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'
//引入svg需要用到插件
import { createSvgIconsPlugin } from 'vite-plugin-svg-icons'
export default defineConfig(({ mode }) => {
  //获取各种环境下的对应的变量
  const env = loadEnv(mode, process.cwd(), '')
  const appBaseApi = env.VITE_APP_BASE_API || '/api'
  const appServer = env.VITE_SERVE || 'http://localhost:8081'
  const algorithmBaseApi = env.VITE_ALGORITHM_BASE_API || '/algorithm-api'
  const algorithmServer = env.VITE_ALGORITHM_SERVE || 'http://localhost:8000'
  const algorithmApiKey = env.ALGORITHM_API_KEY || process.env.ALGORITHM_API_KEY || ''
  // 天地图服务端 tk（仅 dev 代理用，不进前端 bundle，生产由 nginx 注入）
  const tiandituServerTk = env.TIANDITU_SERVER_TK || process.env.TIANDITU_SERVER_TK || ''

  return {
    plugins: [
      vue(),
      createSvgIconsPlugin({
        iconDirs: [path.resolve(process.cwd(), 'src/assets/icons')],
        symbolId: 'icon-[dir]-[name]',
      }),
    ],
    resolve: {
      alias: {
        "@": path.resolve("./src") // 相对路径别名配置，使用 @ 代替 src
      }
    },
    //scss全局变量一个配置
    css: {
      preprocessorOptions: {
        scss: {
          api: 'modern',
          javascriptEnabled: true,
          additionalData: '@use "@/styles/variable.scss" as *;\n',
        },
      },
    },
    build: {
      // Keep deploy builds stable on Windows; bundle-size work is tracked separately.
      minify: false,
    },
    //代理跨域
    server: {
      proxy: {
        [appBaseApi]: {
          //Java后端服务器地址
          target: appServer,
          changeOrigin: true,
        },
        [algorithmBaseApi]: {
          //Python算法服务器地址
          target: algorithmServer,
          changeOrigin: true,
          headers: algorithmApiKey ? { 'X-API-Key': algorithmApiKey } : undefined,
          rewrite: (path: string) => path.replace(algorithmBaseApi, ''),
        },
        // 天地图 CGCS2000 瓦片代理：前端请求 /tianditu/{layer}/{z}/{x}/{y}，
        // dev server 用服务端 tk 转发到天地图，避免浏览器端 tk 域名限制与服务端 tk 泄露到前端。
        // 生产环境由 nginx 同样配置 /tianditu/ 反向代理并注入 tk。
        // 关键：服务端 tk 要求"服务器端访问"，必须剥除浏览器 Origin/Referer 头，
        // 否则天地图返回 403（code=301013 "权限类型错误，请使用服务器端访问"）。
        '/tianditu': {
          target: 'https://t0.tianditu.gov.cn',
          changeOrigin: true,
          // 在 proxyReq 阶段剥除浏览器 Origin/Referer/User-Agent，
          // 伪装为服务器端直接访问，避免服务端 tk 被识别为浏览器请求而 403
          configure: (proxy) => {
            proxy.on('proxyReq', (proxyReq) => {
              proxyReq.removeHeader('origin')
              proxyReq.removeHeader('referer')
              proxyReq.setHeader('User-Agent', 'ChemicalParkProject/1.0 server')
            })
          },
          rewrite: (path: string) => {
            // /tianditu/img_w/14/13595/6648 -> /img_w/wmts?...&TILEMATRIX=14&TILECOL=13595&TILEROW=6648&tk=...
            const match = path.match(/^\/tianditu\/([^/]+)\/(\d+)\/(\d+)\/(\d+)$/)
            if (!match) return path
            const [, layer, z, x, y] = match
            const layerName = layer.split('_')[0]
            return `/${layer}/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=${layerName}&STYLE=default&TILEMATRIXSET=w&FORMAT=tiles&TILEMATRIX=${z}&TILEROW=${y}&TILECOL=${x}&tk=${tiandituServerTk}`
          },
        },
      }
    }
  }
})
