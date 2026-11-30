// Configuration Playwright commune aux tests manuels et générés par IA.
// APP_DIR choisit la version de l'application testée (app, app-buggy, ...).
// Mode démonstration : HEADED=1 ouvre un vrai navigateur visible, un test à la fois,
// et ralentit chaque action (SLOWMO en ms, 600 par défaut) pour que le public suive.
const { defineConfig } = require('@playwright/test');

const APP_DIR = process.env.APP_DIR || 'app';
const PORT = Number(process.env.PORT || 8080);
const HEADED = Boolean(process.env.HEADED);
const SLOWMO = Number(process.env.SLOWMO || (HEADED ? 600 : 0));

module.exports = defineConfig({
  testDir: process.env.TEST_DIR || 'tests',
  timeout: HEADED ? 60000 : 15000,
  expect: { timeout: 3000 },
  retries: 0,
  workers: HEADED ? 1 : 4,
  reporter: [['list']],
  use: {
    baseURL: `http://127.0.0.1:${PORT}`,
    headless: !HEADED,
    launchOptions: { slowMo: SLOWMO },
  },
  projects: [{ name: 'chromium', use: { browserName: 'chromium' } }],
  webServer: {
    command: `python3 -m http.server ${PORT} --bind 127.0.0.1 --directory "${APP_DIR}"`,
    url: `http://127.0.0.1:${PORT}/index.html`,
    reuseExistingServer: false,
    timeout: 10000,
    stdout: 'ignore',
    stderr: 'ignore',
  },
});
