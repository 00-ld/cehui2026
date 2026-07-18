// 美观性诊断截图脚本（CJS）：用 playwright-core + 本地 chromium 截页面
// 用法: node tools/shot.cjs <url> <输出文件> [token]
const path = require('path')
const pwPath = 'C:/Users/colorful/AppData/Local/npm-cache/_npx/31e32ef8478fbf80/node_modules/playwright-core'
const { chromium } = require(pwPath)

const CHROME = 'C:/Users/colorful/AppData/Local/ms-playwright/chromium-1208/chrome-win64/chrome.exe'

async function main() {
  const [url, outFile, token] = process.argv.slice(2)
  if (!url || !outFile) {
    console.error('用法: node tools/shot.cjs <url> <输出文件> [token]')
    process.exit(1)
  }
  const browser = await chromium.launch({
    executablePath: CHROME,
    headless: true,
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--force-color-profile=srgb'],
  })
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 })
  if (token) {
    await ctx.addInitScript((t) => {
      try { localStorage.setItem('TOKEN', t) } catch (e) {}
    }, token)
  }
  const page = await ctx.newPage()
  await page.goto(url, { waitUntil: 'networkidle', timeout: 30000 }).catch(e => console.error('goto warn:', e.message))
  await page.waitForTimeout(2500)
  await page.screenshot({ path: outFile, fullPage: false })
  console.log('截图保存:', outFile)
  await browser.close()
}
main().catch(e => { console.error(e); process.exit(1) })
