#!/usr/bin/env node
// Remake the README's recording from the example pages.
//
// usage: PARE_PLAYWRIGHT_MODULE=<path to playwright-core> node scripts/recording.cjs [--out FILE] [--no-preview]
//
// Builds examples/decisions.json and examples/preview.json as a person in a
// terminal gets them (a file in the browser), then drives them: the page
// opens on Today and holds there, two picks are changed, a note is typed, "Send my answers" is pressed and the answer
// text appears; then the preview page scrolls to its go-ahead. Writes
// docs/images/decision-page.gif.
//
// One screenshot is taken each time the page changes, with how long it
// stays on screen, and ffmpeg turns the list into a GIF. If the GIF comes
// out over 4 MB it is made again without the preview part.
//
// Needs playwright-core (docs/codex-validation.md has the install commands),
// Chrome or Chromium, and ffmpeg on the PATH. Set PARE_BROWSER_EXECUTABLE to
// choose the browser; otherwise an installed Chrome is used, and failing
// that the one Playwright downloaded.
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {execFileSync} = require('node:child_process');

const root = path.resolve(__dirname, '..');
const WIDTH = 760, HEIGHT = 600;     // the page, in CSS pixels
const SCALE = 1.5;                   // the GIF is 1140 wide and the README shows it at 700, so it stays sharp; at 2 it passes 4 MB
const FRAME = 80;                    // ms; the GIF runs at 12.5 frames a second
const LIMIT = 4 * 1024 * 1024;
const NOTE = 'Keep the reading goal. People ask for it.';
const BROWSERS = [
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Chromium.app/Contents/MacOS/Chromium',
  '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
];
// A pointer drawn into the page: a headless browser shows none of its own.
const POINTER = `
  var p=document.createElement('div');p.id='rec-pointer';
  p.style.cssText='position:fixed;left:0;top:0;z-index:99999;pointer-events:none;width:22px;height:22px';
  p.innerHTML='<svg width="22" height="22" viewBox="0 0 22 22"><path d="M3 2l0 15 4.2-3.6 2.7 6 2.4-1.1-2.7-5.9 5.6-.4z" fill="#111" stroke="#fff" stroke-width="1.3" stroke-linejoin="round"/></svg>';
  var r=document.createElement('div');r.id='rec-ring';
  r.style.cssText='position:fixed;left:0;top:0;z-index:99998;pointer-events:none;width:30px;height:30px;margin:-15px 0 0 -15px;border-radius:50%;background:rgba(31,95,191,.28);display:none';
  document.body.appendChild(r);document.body.appendChild(p);
`;

function arg(name) { const i = process.argv.indexOf(name); return i < 0 ? null : process.argv[i + 1]; }
function ease(t) { return t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; }

function loadPlaywright() {
  try { return require(process.env.PARE_PLAYWRIGHT_MODULE || 'playwright-core'); }
  catch (e) {
    console.error('playwright-core was not found. Install it into a temporary folder and point PARE_PLAYWRIGHT_MODULE at it; docs/codex-validation.md has the commands.');
    process.exit(1);
  }
}

function build(name, dir) {
  const dest = path.join(dir, name + '.html');
  execFileSync('python3', [path.join(root, 'scripts/build_page.py'), path.join(root, `examples/${name}.json`), dest], {stdio: 'ignore'});
  return 'file://' + dest;
}

(async () => {
  const {chromium} = loadPlaywright();
  const out = path.resolve(arg('--out') || path.join(root, 'docs/images/decision-page.gif'));
  const scratch = fs.mkdtempSync(path.join(os.tmpdir(), 'pare-recording-'));
  process.on('exit', () => fs.rmSync(scratch, {recursive: true, force: true}));
  const executablePath = process.env.PARE_BROWSER_EXECUTABLE || BROWSERS.find(b => fs.existsSync(b));
  const browser = await chromium.launch({headless: true, ...(executablePath ? {executablePath} : {})});
  const frames = [];                 // {file, ms, part}
  let part = 'decisions', at = {x: WIDTH - 90, y: HEIGHT - 110};
  try {
    const context = await browser.newContext({viewport: {width: WIDTH, height: HEIGHT}, deviceScaleFactor: SCALE, colorScheme: 'light', reducedMotion: 'reduce'});
    // The page copies the answer for you. Say yes without touching the clipboard of whoever runs this.
    await context.addInitScript(() => {
      try { Object.defineProperty(navigator, 'clipboard', {configurable: true, value: {writeText: async () => {}}}); } catch (e) {}
    });
    const page = await context.newPage();

    async function shot(ms = FRAME) {
      const file = path.join(scratch, String(frames.length).padStart(4, '0') + '.png');
      await page.screenshot({path: file});
      frames.push({file, ms, part});
    }
    async function open(url) {
      await page.goto(url);
      await page.evaluate(POINTER);
      await place(at.x, at.y);
    }
    async function place(x, y) {
      at = {x, y};
      await page.mouse.move(x, y);
      await page.evaluate(({x, y}) => { document.getElementById('rec-pointer').style.transform = `translate(${x - 3}px,${y - 2}px)`; }, at);
    }
    async function glide(x, y, steps = 6) {
      const from = at;
      for (let i = 1; i <= steps; i++) {
        const t = ease(i / steps);
        await place(from.x + (x - from.x) * t, from.y + (y - from.y) * t);
        await shot();
      }
    }
    async function scrollTo(y, steps = 7) {
      const from = await page.evaluate(() => scrollY);
      const to = Math.max(0, Math.min(y, await page.evaluate(() => document.documentElement.scrollHeight - innerHeight)));
      if (Math.abs(to - from) < 2) return;
      for (let i = 1; i <= steps; i++) {
        await page.evaluate(top => scrollTo(0, top), from + (to - from) * ease(i / steps));
        await shot();
      }
    }
    // Bring a part of the page to `offset` pixels below the top of the window.
    async function bring(locator, offset = 24) {
      const top = await locator.evaluate(el => el.getBoundingClientRect().top + scrollY);
      await scrollTo(top - offset);
    }
    async function click(locator, hold = 800, where = {x: 0.5, y: 0.7}) {
      const box = await locator.boundingBox();
      const x = box.x + box.width * where.x, y = box.y + box.height * where.y;
      await glide(x, y);
      await page.evaluate(({x, y}) => { const r = document.getElementById('rec-ring'); r.style.display = 'block'; r.style.transform = `translate(${x}px,${y}px)`; }, {x, y});
      await shot(FRAME * 2);
      await page.mouse.click(x, y);
      await page.evaluate(() => { document.getElementById('rec-ring').style.display = 'none'; });
      await shot(hold);
    }

    // The decision page opens with Today, the picture of how it works now: hold on it.
    // Then two picks changed, a note typed, every answer sent with one button.
    await open(build('decisions', scratch));
    await shot(2600);
    await bring(page.locator('#pare-today .p-prob').nth(1), 120);
    await shot(2400);
    const cards = page.locator('fieldset');
    await bring(cards.nth(0));
    await shot(500);
    const option = (card, id) => card.locator(`label.p-opt:has(input[value="${id}"])`);
    const clear = {x: 0.82, y: 0.8};   // a spot on an option where the pointer covers no words
    await click(option(cards.nth(0), 'b'), 900, clear);
    await bring(cards.nth(1));
    await click(option(cards.nth(1), 'b'), 900, clear);
    await click(cards.nth(1).locator('textarea'), 300, {x: 0.9, y: 0.5});
    for (let i = 0; i < NOTE.length; i += 2) { await page.keyboard.type(NOTE.slice(i, i + 2)); await shot(); }
    await shot(700);
    await bring(cards.nth(2));
    await click(option(cards.nth(2), 'a'), 700, clear);
    const send = page.getByRole('button', {name: 'Send my answers'});
    await bring(send, HEIGHT - 120);
    await shot(900);
    const before = await page.evaluate(() => scrollY);
    await click(send, FRAME);
    const answers = page.getByRole('textbox', {name: 'Your answers', exact: true});
    await answers.waitFor();
    await page.getByText('Copied. Paste it into the chat.').waitFor();
    await page.evaluate(top => scrollTo(0, top), before);   // the page jumped to the answer; go there smoothly
    await scrollTo(1e6);
    await shot(3600);

    // The preview page: today beside after, the phases, then the go-ahead.
    part = 'preview';
    await open(build('preview', scratch));
    await shot(2200);
    await bring(page.getByRole('heading', {name: /^The build, in/}), 16);
    await shot(1500);
    const go = page.getByRole('button', {name: 'Go ahead and build', exact: true});
    await bring(go, HEIGHT - 230);
    const box = await go.boundingBox();
    await glide(box.x + box.width / 2, box.y + box.height * 0.7);
    await shot(2600);
  } finally { await browser.close(); }

  function encode(keep) {
    const list = path.join(scratch, 'frames.txt'), lines = [];
    for (const f of keep) lines.push(`file '${f.file}'`, `duration ${(f.ms / 1000).toFixed(3)}`);
    lines.push(`file '${keep[keep.length - 1].file}'`);   // ffmpeg reads the last duration only if the file is named again
    fs.writeFileSync(list, lines.join('\n') + '\n');
    const seconds = keep.reduce((sum, f) => sum + f.ms, 0) / 1000;
    const filter = `fps=${1000 / FRAME},split[a][b];[a]palettegen=max_colors=48:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle`;
    try { execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-vf', filter, '-t', seconds.toFixed(3), '-loop', '0', out]); }
    catch (e) { console.error(e.code === 'ENOENT' ? 'ffmpeg was not found on the PATH.' : 'ffmpeg failed: ' + e.message); process.exit(1); }
    return {size: fs.statSync(out).size, seconds};
  }
  fs.mkdirSync(path.dirname(out), {recursive: true});
  let made = encode(process.argv.includes('--no-preview') ? frames.filter(f => f.part === 'decisions') : frames), cut = process.argv.includes('--no-preview');
  if (made.size > LIMIT && !cut) { made = encode(frames.filter(f => f.part === 'decisions')); cut = true; }
  console.log(`wrote ${path.relative(root, out)} (${made.seconds.toFixed(1)} seconds, ${(made.size / 1024 / 1024).toFixed(2)} MB${cut ? ', without the preview part' : ''})`);
  if (made.size > LIMIT) { console.error('Still over 4 MB.'); process.exitCode = 1; }
})().catch(error => { console.error(error); process.exitCode = 1; });
