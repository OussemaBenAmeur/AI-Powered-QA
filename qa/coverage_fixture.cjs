// Instrument only the browser-side application; generated tests remain ordinary Playwright tests.
const fs = require('fs');
const path = require('path');
const { test: base, expect } = require('@playwright/test');

const test = base.extend({
  page: async ({ page }, use, testInfo) => {
    const directory = process.env.QA_COVERAGE_DIR;
    if (directory) await page.coverage.startJSCoverage({ resetOnNavigation: false });
    try {
      await use(page);
    } finally {
      if (directory && !page.isClosed()) {
        const entries = await page.coverage.stopJSCoverage();
        fs.mkdirSync(directory, { recursive: true });
        const filename = `${testInfo.testId.replace(/[^a-zA-Z0-9_-]/g, '_')}-${testInfo.retry}.json`;
        fs.writeFileSync(path.join(directory, filename), JSON.stringify({
          test: testInfo.title,
          entries: entries.filter(entry => new URL(entry.url).pathname === '/app.js'),
        }));
      }
    }
  },
});

module.exports = { test, expect };
