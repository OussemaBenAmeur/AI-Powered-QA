const { defineConfig } = require('@playwright/test');
const shared = require('../playwright.config');

module.exports = defineConfig({
  ...shared,
  testDir: process.env.TEST_DIR,
  outputDir: process.env.QA_TEST_OUTPUT,
  expect: { timeout: 2000 },
  use: { ...shared.use, actionTimeout: 4000 },
  timeout: process.env.HEADED === '1' ? 60000 : 12000,
  workers: process.env.HEADED === '1' ? 1 : 4,
  reporter: [['json']],
});
