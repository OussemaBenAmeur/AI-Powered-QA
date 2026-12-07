// Build the one-page guide from a completed QA run.
const fs = require('fs');
const path = require('path');
const { chromium } = require('@playwright/test');
const root = path.resolve(__dirname, '..');
const runs = fs.readdirSync(path.join(root, 'results/qa')).sort().map(name => path.join(root, 'results/qa', name, 'run.json'))
  .filter(file => fs.existsSync(file)).map(file => JSON.parse(fs.readFileSync(file, 'utf8')))
  .filter(run => run.status === 'complete');
if (!runs.length) throw new Error('A completed QA experiment is required.');
const report = runs[runs.length - 1];
const html = `<!doctype html><html lang="en"><meta charset="utf-8"><title>AI-assisted QA — Quick guide</title>
<style>@page{size:A4;margin:22mm}body{font:11pt/1.45 Arial,sans-serif;color:#202d38;margin:0}
.label{font-size:9pt;color:#526572;letter-spacing:1px;margin-bottom:8px}h1{font-size:25pt;line-height:1.15;margin:0 0 16px}
h2{font-size:13pt;margin:23px 0 9px}p{margin:0 0 12px}ol{padding-left:22px}li{padding-left:5px;margin-bottom:12px}
code{font:10pt monospace}.result{border-top:1px solid #b9c7ce;padding-top:14px;margin-top:20px}.small{font-size:9.5pt;color:#526572}</style>
<div class="label">ENISo · SOFTWARE TESTING AND VALIDATION</div><h1>AI-assisted QA<br>Quick demo guide</h1>
<h2>What the project does</h2><p>The assistant improves an existing test suite. It finds missing checks,
proposes extra tests, validates them and measures whether the enlarged suite detects more defects.</p>
<p><b>Start:</b> <code>./demo.sh</code>. Press Enter to advance. Use <code>--auto</code> without pauses,
or <code>--replay</code> to rerun recorded AI tests without generating new ones. Ctrl+C stops the demo.</p>
<h2>The workflow</h2><p>The browser first gives an automatic tour of GestStock. Then:</p><ol>
<li><b>Audit:</b> run the 10 existing tests and record real JavaScript coverage in Chromium.</li>
<li><b>Propose:</b> the AI identifies missing scenarios, requirements and expected results.</li>
<li><b>Validate:</b> each new test must pass three runs on the correct app. It gets at most one repair;
failing candidates are rejected.</li>
<li><b>Extend:</b> freeze the retained tests and add them to the existing suite, keeping the original tests.</li>
<li><b>Evaluate:</b> test both suites against 13 seeded defects. Their code and outcomes were withheld from the AI.
Independent witness tests check that each defect is observable.</li>
<li><b>Compare:</b> read the before/after report: additional defects caught, coverage, accepted/rejected tests and model cost.</li></ol>
<p class="result"><b>Recorded example:</b> ${report.baseline.tests} → ${report.enhanced.tests} valid tests;
${report.baseline.killed}/${report.valid_mutations} → ${report.enhanced.killed}/${report.valid_mutations} defects detected.</p>
<p class="small">Retained tests still need human review of their expected results. New generations may provide no gain.
This is a small, synthetic evaluation of a QA workflow, not a human-versus-AI ranking.</p></html>`;
(async () => {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    await page.setContent(html);
    await page.pdf({ path:path.join(root, 'docs/DEMO_QUICK_GUIDE.pdf'), format:'A4', printBackground:true, preferCSSPageSize:true });
  } finally { await browser.close(); }
})();
