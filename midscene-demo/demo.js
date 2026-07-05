const { chromium } = require('playwright');
// 改用顶层 midscene 入口，而非 playwright 子包，规避截图API冲突
const { Midscene } = require('@midscene/web');
require('dotenv').config();

(async () => {
  const browser = await chromium.launch({
    headless: false,
    channel: 'chrome'
  });
  const page = await browser.newPage();
  await page.goto('https://duckduckgo.com');

  // 全局Midscene实例，兼容新版Playwright
  const midscene = new Midscene({
    page,
    modelName: "deepseek-b1",
    llmProvider: "deepseek",
    llmKey: process.env.DEEPSEEK_API_KEY,
    baseUrl: "https://api.deepseek.com/v1"
  });

  // 执行指令
  await midscene.run('type "Hello World" in the search box and press Enter');

  await page.waitForTimeout(2000);
  await page.screenshot({ path: 'midscene_result.png' });
  console.log('✅ 截图已保存');

  await browser.close();
})();