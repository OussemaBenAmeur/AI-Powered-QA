// Captures d'écran réelles de l'application (pour le rapport et la présentation).
// Usage : node scripts/screenshots.js   (sert app/ sur le port 8099)
const { chromium } = require('@playwright/test');
const { spawn } = require('child_process');

(async () => {
  const server = spawn('python3', ['-m', 'http.server', '8099', '--bind', '127.0.0.1', '--directory', 'app'], { stdio: 'ignore' });
  await new Promise((r) => setTimeout(r, 800));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1000, height: 720 }, deviceScaleFactor: 2 });
  const shot = (name) => page.screenshot({ path: `docs/screenshots/${name}.png` });
  try {
    await page.goto('http://127.0.0.1:8099/');
    await page.fill('#username', 'admin');
    await page.fill('#password', 'faux');
    await page.click('#login-btn');
    await shot('01-connexion-invalide');
    await page.fill('#password', 'admin123');
    await page.click('#login-btn');
    await page.fill('#product-name', 'Casque audio');
    await page.fill('#product-price', '45.5');
    await page.click('#save-btn');
    await shot('02-liste-produits');
    await page.fill('#product-name', 'Webcam');
    await page.fill('#product-price', '-5');
    await page.click('#save-btn');
    await shot('03-validation-prix');
    await page.fill('#product-name', '');
    await page.fill('#product-price', '');
    await page.fill('#search', 'zzz');
    await shot('04-recherche-vide');
  } finally {
    await browser.close();
    server.kill();
  }
})();
