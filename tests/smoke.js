// Browser smoke test of guide-livraison-cast.html, and Markdown parity between the page and the CLI.
//   npm install --no-save playwright && npx playwright install chromium   (once)
//   node tests/smoke.js
const { chromium } = require('playwright');
const fs = require('fs'), os = require('os'), path = require('path'), { execFileSync } = require('child_process');

const ROOT = path.resolve(__dirname, '..');
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), 'castdg-'));
let failed = 0;
const check = (ok, what) => { console.log(`${ok ? 'ok  ' : 'FAIL'}  ${what}`); if (!ok) failed++; };

async function download(page, button, name) {
  const [d] = await Promise.all([page.waitForEvent('download', { timeout: 30000 }), page.click(button)]);
  const file = path.join(TMP, name);
  await d.saveAs(file);
  return { file, suggested: d.suggestedFilename() };
}

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ acceptDownloads: true, locale: 'fr-FR' });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => m.type() === 'error' && errors.push(m.text()));
  await page.goto('file://' + path.join(ROOT, 'guide-livraison-cast.html'));

  await page.click('#sample');
  await page.fill('#client', 'ACME');
  await page.fill('#notes', 'Livraison prévue fin janvier.');
  await page.fill('#n-jee', 'JDK 17, Nexus interne');
  check(!(await page.textContent('#out')).includes('Généré le') && (await page.textContent('.whoLine')).includes('ACME'), 'no product/date line in the page report, client kept');
  check(await page.isVisible('#card-jee'), 'JEE card shown');
  check(/Généré le \d{1,2} \S+ \d{4} · Guide de livraison CAST version \d/.test(await page.textContent('#t-foot')), 'generation date and version in the page footer');

  const before = await page.$$eval('#picker input[type=checkbox]', e => e.length);
  await page.check('#only');
  const after = await page.$$eval('#picker input[type=checkbox]', e => e.length);
  check(after > 0 && after < before / 4, `"selected only" view (${before} -> ${after} checkboxes)`);
  await page.uncheck('#only');

  check(!(await page.$('[data-product]')) && !(await page.textContent('body')).includes('CAST AIP (V2)'), 'no V2 choice, CAST Imaging (V3) only');
  check(await page.$$eval('#card-mainframe details.more', e => e.every(d => !d.textContent.includes('2022'))), 'no 2022 guidance when current guidance exists');
  await page.click('#gqBlock summary');
  await page.fill('#gq', 'Faut-il un accord de confidentialité ?\n\nAccès VPN nécessaire ?');
  check(await page.$eval('#gqBlock label.gq', e => e.textContent.startsWith('Réponse aux questions')), 'field labelled "Réponse aux questions"');
  check(await page.evaluate(() => document.activeElement.id === 'gq' && document.getElementById('gqBlock').open), 'answers field keeps focus, placed after the general questions');
  await page.click('[data-tech="web"]').catch(() => {});
  check(await page.$eval('#gqBlock', d => d.open && d.querySelector('ol + label textarea')?.value.includes('VPN')), 'block stays open after a selection change');

  // SAP UI5 technology and the SAPUI5 option of Web are ticked and unticked together.
  const ui5 = async () => [await page.isChecked('#t-sap-ui5'), await page.$eval('#o-web-sapui5', e => e.checked).catch(() => false)];
  await page.check('#t-sap-ui5');
  check(String(await ui5()) === 'true,true', 'ticking SAP UI5 ticks the SAPUI5 option of Web');
  await page.uncheck('#o-web-sapui5');
  check(String(await ui5()) === 'false,false', 'unticking the SAPUI5 option unticks SAP UI5');
  await page.check('#o-web-sapui5');
  check(String(await ui5()) === 'true,true', 'ticking the SAPUI5 option ticks SAP UI5');
  await page.uncheck('#t-sap-ui5');
  check(String(await ui5()) === 'false,false', 'unticking SAP UI5 unticks the SAPUI5 option');
  // Web ticked only through the link goes away with it; Web ticked by the user stays.
  await page.click('#none');
  await page.check('#t-sap-ui5'); await page.uncheck('#t-sap-ui5');
  check(!(await page.isChecked('#t-web')), 'Web added by the link is removed with it');
  await page.check('#t-web'); await page.check('#t-sap-ui5'); await page.uncheck('#t-sap-ui5');
  check(await page.isChecked('#t-web'), 'Web ticked by the user stays');
  await page.click('#sample');

  const md = await download(page, '#copymd', 'page.md');
  check(/^livraison-cast-acme-\d{4}-\d{2}-\d{2}\.md$/.test(md.suggested), 'Markdown file name ' + md.suggested);
  const sel = await download(page, '#saveSel', 'sel.json');
  const zip = await download(page, '#zip', 'page.zip');
  check(fs.readFileSync(zip.file).subarray(0, 2).toString() === 'PK', 'ZIP download');
  const pdf = await download(page, '#pdf', 'page.pdf');
  check(fs.readFileSync(pdf.file).subarray(0, 5).toString() === '%PDF-', 'PDF download');

  // The CLI must produce the same Markdown and the same ZIP from the saved selection.
  const cli = execFileSync('python3', [path.join(ROOT, 'tools', 'cast_delivery.py'), '--from', sel.file]);
  check(cli.equals(fs.readFileSync(md.file)), 'CLI --from gives the same Markdown as the page');
  const cliZip = path.join(TMP, 'cli.zip');
  execFileSync('python3', [path.join(ROOT, 'tools', 'cast_delivery.py'), '--from', sel.file, '-o', cliZip]);
  const same = execFileSync('python3', ['-c', `import sys, zipfile
a, b = (zipfile.ZipFile(f) for f in sys.argv[1:])
print(a.namelist() == b.namelist() and all(a.read(n) == b.read(n) for n in a.namelist()))`, cliZip, zip.file]).toString().trim();
  check(same === 'True', 'CLI --from gives the same ZIP content as the page');

  await page.click('#none');
  await page.fill('#client', ''); await page.fill('#gq', '');
  await page.setInputFiles('#openFile', sel.file);
  await page.waitForTimeout(300);
  check(await page.inputValue('#client') === 'ACME' && (await page.inputValue('#gq')).includes('Accès VPN') && await page.inputValue('#n-jee') === 'JDK 17, Nexus interne',
    'opening the saved selection restores it');

  await page.click('#lang-en').catch(() => {});
  await page.setViewportSize({ width: 400, height: 800 });
  check(await page.evaluate(() => document.documentElement.scrollWidth) <= 400, 'no horizontal scroll at 400 px');
  check(errors.length === 0, 'no console error' + (errors.length ? ': ' + errors.join(' | ') : ''));

  await browser.close();
  fs.rmSync(TMP, { recursive: true, force: true });
  console.log(failed ? `${failed} check(s) failed` : 'all checks passed');
  process.exit(failed ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
