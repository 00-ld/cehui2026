// 美观性诊断截图脚本：用 playwright-core + 本地 chromium 截各页面
// 用法: node tools/shot.mjs <url> <输出文件> [token]
import { chromium } from 'playwright-core'
import { writeFileSync, existsSync, mkdirSync } from 'fs'

const [url, outFile, token] = process.argv.slice(2)
if (!url || !outFile) {
  console.error('用法: node tools/shot.mjs <url> <输出文件> [token]')
  process.exit(1)
}

const CHROME = 'C:/Users/colorful/AppData/Local/ms-playwright/chromium-1208/chrome-win64/chrome.exe'

const browser = await chromium.launch({
  executablePath: CHROME,
  headless: true,
  args: ['--no-sandbox', '--disable-dev-shm-usage', '--force-color-profile=srgb'],
})
const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 })
if (token) {
  // 注入 token 到 localStorage（登录态保持）
  await ctx.addInitScript((t) => {
    try { localStorage.setItem('TOKEN', t); localStorage.setItem('token', t) } catch (e) {}
  }, token)
}
const page = await ctx.newPage()
await page.goto(url, { waitUntil: 'networkidle', timeout: 30000 }).catch(e => console.error('goto warn:', e.message))
await page.waitForTimeout(2500) // 等渲染
await page.screenshot({ path: outFile, fullPage: false })
console.log('截图保存:', outFile)
await browser.close()
