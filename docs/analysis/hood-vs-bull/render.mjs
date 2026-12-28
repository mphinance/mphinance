// Screenshots each infographic HTML at 2x with mph-figure's Playwright install.
import { createRequire } from 'node:module';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { homedir } from 'node:os';

const require = createRequire(join(homedir(), '.claude/skills/mph-figure/scripts/render.mjs'));
const { chromium } = require('playwright');
const here = dirname(fileURLToPath(import.meta.url));
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 2 });
for (const name of ['infographic-1-scoreboard', 'infographic-2-tape']) {
  await page.goto(`file://${join(here, name)}.html`);
  await page.screenshot({ path: join(here, `${name}.png`), fullPage: true });
}
await browser.close();
