const {chromium} = require('playwright')
const assert = require('node:assert/strict')
const {pathToFileURL} = require('node:url')
const path = require('node:path')

async function run() {
  const browser = await chromium.launch({channel: process.env.BROWSER_CHANNEL})
  try {
    const page = await browser.newPage()
    page.setDefaultTimeout(5000)
    await page.goto(pathToFileURL(path.join(__dirname, 'index.html')).href)
    assert.match(await page.innerText('#view'), /4,42,196/)
    await page.click('#all')
    await page.fill('#search', 'Audio')
    assert.equal(await page.locator('tbody tr').count(), 1)
    await page.click('text=Forecast lab')
    assert.match(await page.innerText('#view'), /373.71/)
    assert.equal(await page.locator('tbody tr').count(), 16)
    await page.click('text=Scenarios')
    await page.locator('input[type=range]').first().press('End')
    assert.equal(await page.innerText('#scenario'), '₹1,72,679')
    await page.click('#clear')
    assert.equal(await page.innerText('#scenario'), '₹1,15,119')
    await page.setViewportSize({width:390,height:844})
    for (const tab of await page.locator('nav button').all()) {
      await tab.click()
      assert(await page.evaluate(() => document.documentElement.scrollWidth <= 390))
    }
    const download = async selector => {
      const [file] = await Promise.all([page.waitForEvent('download'), page.click(selector)])
      return file.path()
    }
    await page.setInputFiles('#file', await download('footer a'))
    await page.waitForSelector('#lab')
    const csv = require('node:fs').readFileSync(await download('#export'),'utf8')
    assert.equal(csv.trim().split('\n').length,8)
    await page.setInputFiles('#file',{name:'bad.csv',mimeType:'text/csv',buffer:Buffer.from('oops')})
    await page.waitForSelector('#status')
    await page.click('#reset')
    assert.match(await page.innerText('#source'), /Synthetic/)
    console.log('Offline checks passed')
  } finally {
    await browser.close()
  }
}

run().catch(error => { console.error(error); process.exitCode = 1 })
