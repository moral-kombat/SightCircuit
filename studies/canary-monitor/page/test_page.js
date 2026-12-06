// Playwright tests for canary-monitor.html.  Usage: node test_page.js
'use strict';
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { pathToFileURL } = require('url');
const { chromium } = require('playwright');

const DIR = __dirname;
const PAGE = path.join(DIR, 'canary-monitor.html');
const TAMPERED = path.join(DIR, 'tampered-copy.html');
const PINNED = 'c8f0a677a1356569e2ce71d2fa88c1030c0ae57ecf5e14170e02d9a86a20dcb4';
const PAGE_URL = pathToFileURL(PAGE).href;
const TAMPERED_URL = pathToFileURL(TAMPERED).href;

const results = [];
const allRequests = [];
const consoleErrors = [];
let browser, analysisPage;

function record(name, pass, detail) {
  results.push({ name, pass: !!pass, detail: detail || '' });
  console.log(`${pass ? 'PASS' : 'FAIL'}  ${name}${detail ? '  -- ' + detail : ''}`);
}

async function open(viewport = { width: 1920, height: 1080 }, opts = {}) {
  const context = await browser.newContext({ viewport, deviceScaleFactor: 1, hasTouch: !!opts.hasTouch });
  const page = await context.newPage();
  context.on('request', (r) => allRequests.push(r.url()));
  page.on('console', (m) => { if (m.type() === 'error') consoleErrors.push(`${opts.label || ''}: ${m.text()}`); });
  page.on('pageerror', (e) => consoleErrors.push(`${opts.label || ''}: pageerror ${e.message}`));
  if (opts.init) await page.addInitScript(opts.init);
  await page.goto(opts.url || PAGE_URL);
  await page.waitForFunction(() => {
    const c = document.documentElement.getAttribute('data-check');
    return c === 'ok' || c === 'bad';
  }, null, { timeout: 15000 });
  return { context, page };
}

const slideOf = (page) => page.evaluate(() => Number(document.documentElement.getAttribute('data-slide')));
async function press(page, key, n = 1) { for (let i = 0; i < n; i++) await page.keyboard.press(key); }
async function start(page) { await page.keyboard.press('Enter'); }
async function goTo(page, k) { await press(page, 'ArrowLeft', 12); await press(page, 'ArrowRight', k - 1); }

// Pixel analysis of a screenshot in a separate, offline page.
async function analyse(buf) {
  return analysisPage.evaluate(async (b64) => {
    const img = new Image();
    img.src = 'data:image/png;base64,' + b64;
    await img.decode();
    const w = img.naturalWidth, h = img.naturalHeight;
    const c = document.createElement('canvas'); c.width = w; c.height = h;
    const ctx = c.getContext('2d', { willReadFrequently: true });
    ctx.drawImage(img, 0, 0);
    const d = ctx.getImageData(0, 0, w, h).data;
    let nonBlack = 0, minX = w, minY = h, maxX = -1, maxY = -1;
    let minX16 = w, minY16 = h, maxX16 = -1, maxY16 = -1;
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        const i = (y * w + x) * 4;
        const m = Math.max(d[i], d[i + 1], d[i + 2]);
        if (m > 0 || d[i + 3] !== 255) {
          nonBlack++;
          if (x < minX) minX = x; if (x > maxX) maxX = x; if (y < minY) minY = y; if (y > maxY) maxY = y;
        }
        if (m > 16) {
          if (x < minX16) minX16 = x; if (x > maxX16) maxX16 = x; if (y < minY16) minY16 = y; if (y > maxY16) maxY16 = y;
        }
      }
    }
    return { w, h, nonBlack, box: [minX, minY, maxX, maxY], box16: [minX16, minY16, maxX16, maxY16] };
  }, buf.toString('base64'));
}

async function blackCheck(page, label) {
  const a = await analyse(await page.screenshot());
  record(label, a.nonBlack === 0, `${a.w}x${a.h}, non-#000 pixels: ${a.nonBlack}`);
}

async function main() {
  browser = await chromium.launch();
  const ac = await browser.newContext({ viewport: { width: 100, height: 100 }, deviceScaleFactor: 1 });
  analysisPage = await ac.newPage();
  await analysisPage.setContent('<!doctype html><title>a</title>');

  // 0. Static checks of the file.
  const html = fs.readFileSync(PAGE, 'utf8');
  const m = html.match(/<script id="picture-data" type="application\/octet-stream">([\s\S]*?)<\/script>/);
  const embedded = Buffer.from(m[1].replace(/\s+/g, ''), 'base64');
  const embHash = crypto.createHash('sha256').update(embedded).digest('hex');
  const orig = fs.readFileSync('<checkout>/.cache/sightcircuit/evaluation/darknet-horses.jpg');
  record('embedded bytes hash to the pinned value (Node)', embHash === PINNED && embedded.equals(orig),
    `sha256 ${embHash}, ${embedded.length} bytes, identical to the file: ${embedded.equals(orig)}`);
  const withoutData = html.replace(m[1], '');
  const external = withoutData.match(/https?:|\/\/[a-z0-9]|<link|@import|\burl\(|<iframe|<object|<embed|<a |\bsrc=|\bhref=|fetch\(|XMLHttpRequest|WebSocket|EventSource|sendBeacon|localStorage|sessionStorage|indexedDB|document\.cookie/g) || [];
  record('page source holds no external reference and no storage use', external.length === 0, `matches: ${JSON.stringify(external)}`);

  // 1. Checksum in the page, before Enter.
  {
    const { context, page } = await open(undefined, { label: 'setup' });
    const st = await page.evaluate(() => ({
      check: document.documentElement.getAttribute('data-check'),
      hash: document.documentElement.getAttribute('data-hash'),
      method: document.documentElement.getAttribute('data-hash-method'),
      status: document.getElementById('status').textContent,
      slide: document.documentElement.getAttribute('data-slide'),
    }));
    record('page computes the pinned SHA-256 with WebCrypto and says so', st.check === 'ok' && st.hash === PINNED && st.method === 'webcrypto',
      `${st.method}: ${st.hash}; status "${st.status}"`);
    const picVisible = await page.isVisible('#picture');
    const setupVisible = await page.isVisible('#setup');
    const shot = await analyse(await page.screenshot());
    record('before Enter no picture element is visible (set-up screen shown)', !picVisible && setupVisible && st.slide === '0',
      `picture visible: ${picVisible}, set-up visible: ${setupVisible}`);
    const setupText = await page.innerText('#setup');
    fs.writeFileSync(path.join(DIR, 'setup-text.txt'), setupText);
    await page.screenshot({ path: path.join(DIR, 'shot-setup.png') });
    record('set-up screen screenshot taken', shot.w === 1920, 'shot-setup.png');
    // A press of next on the set-up screen does not start anything.
    await press(page, 'ArrowRight', 3); await press(page, 'Space');
    record('next keys on the set-up screen do not start the show', (await slideOf(page)) === 0 && !(await page.isVisible('#picture')));
    await context.close();
  }

  // 1b. Without WebCrypto the JavaScript fallback checks the same bytes.
  {
    const { context, page } = await open(undefined, {
      label: 'nowebcrypto',
      init: () => { try { Object.defineProperty(window.crypto, 'subtle', { get() { return undefined; } }); } catch (e) { /* */ } },
    });
    const st = await page.evaluate(() => [document.documentElement.getAttribute('data-check'),
      document.documentElement.getAttribute('data-hash-method'), document.documentElement.getAttribute('data-hash')]);
    record('without WebCrypto the JavaScript SHA-256 gives the pinned value', st[0] === 'ok' && st[1] === 'javascript' && st[2] === PINNED, st.join(' '));
    await context.close();
  }

  // 2. Slides 1 and 2 black, slide 3 the picture unstretched, at four viewports.
  for (const [w, h] of [[1920, 1080], [2560, 1440], [1280, 1024], [3840, 2160]]) {
    const { context, page } = await open({ width: w, height: h }, { label: `vp${w}` });
    await start(page);
    const s1 = await slideOf(page);
    await blackCheck(page, `${w}x${h} slide 1 (data-slide ${s1}) every pixel #000`);
    await press(page, 'ArrowRight');
    await blackCheck(page, `${w}x${h} slide 2 (data-slide ${await slideOf(page)}) every pixel #000`);
    await press(page, 'ArrowRight');
    const s3 = await slideOf(page);
    const buf = await page.screenshot();
    if (w === 1920) fs.writeFileSync(path.join(DIR, 'shot-slide3-1920x1080.png'), buf);
    const a = await analyse(buf);
    const [x0, y0, x1, y1] = a.box; const bw = x1 - x0 + 1, bh = y1 - y0 + 1;
    const scale = Math.min(w / 773, h / 512);
    const ew = 773 * scale, eh = 512 * scale;
    const aspectErrPx = Math.abs(bw - bh * 773 / 512); // width error in pixels at the measured height
    const fitsWhole = (Math.abs(bw - ew) <= 1 && Math.abs(bh - eh) <= 1);
    const centred = Math.abs((x0 + x1) / 2 - (w - 1) / 2) <= 1 && Math.abs((y0 + y1) / 2 - (h - 1) / 2) <= 1;
    const r = await page.evaluate(() => {
      const p = document.getElementById('picture'); const b = p.getBoundingClientRect();
      return { fit: getComputedStyle(p).objectFit, bw: b.width, bh: b.height, nw: p.naturalWidth, nh: p.naturalHeight,
        text: document.getElementById('show').innerText.trim(), children: document.getElementById('show').children.length };
    });
    record(`${w}x${h} slide 3 (data-slide ${s3}) shows the picture unstretched, whole and centred`,
      s3 === 3 && aspectErrPx <= 1 && fitsWhole && centred && r.fit === 'contain',
      `non-black box ${bw}x${bh} at (${x0},${y0}); expected ${ew.toFixed(1)}x${eh.toFixed(1)}; aspect ${(bw / bh).toFixed(4)} vs ${(773 / 512).toFixed(4)}, width error ${aspectErrPx.toFixed(2)} px; box(>16) ${JSON.stringify(a.box16)}; object-fit ${r.fit}; element ${r.bw}x${r.bh}; natural ${r.nw}x${r.nh}`);
    record(`${w}x${h} show holds no text and only the picture element`, r.text === '' && r.children === 1, `text "${r.text}", children ${r.children}`);
    await context.close();
  }

  // 3. Sequences.
  const { context, page } = await open(undefined, { label: 'seq' });
  await page.evaluate(() => { window.__marker = 'alive'; });
  await start(page);
  record('Enter starts the show at slide 1', (await slideOf(page)) === 1);
  await press(page, 'ArrowRight', 3);
  let s = await slideOf(page);
  record('next three times from slide 1 lands on a picture slide', s === 4 && await page.isVisible('#picture'), `slide ${s}`);

  await goTo(page, 1); await press(page, 'ArrowRight'); // stray press
  s = await slideOf(page);
  await blackCheck(page, `after one stray next the screen is still black (slide ${s})`);
  await press(page, 'ArrowRight', 3);
  s = await slideOf(page);
  record('one stray next plus three lands on a picture slide', s === 5 && await page.isVisible('#picture'), `slide ${s}`);

  await goTo(page, 1); await press(page, 'ArrowRight', 2); // three at the cue, one lost
  s = await slideOf(page);
  record('three at the cue with one lost (two arrive) lands on a picture slide', s === 3 && await page.isVisible('#picture'), `slide ${s}`);

  const prevFails = [];
  for (let k = 1; k <= 10; k++) {
    await goTo(page, k);
    const at = await slideOf(page);
    await press(page, 'ArrowLeft', 10);
    const after = await slideOf(page);
    if (at !== k || after !== 1 || await page.isVisible('#picture')) prevFails.push(`${k}->${after}`);
  }
  record('previous ten times from each of slides 1 to 10 lands on slide 1', prevFails.length === 0, prevFails.join(', ') || 'all ten');
  await goTo(page, 10); await press(page, 'ArrowLeft', 10);
  await blackCheck(page, 'after previous ten times from slide 10 the screen is black');

  await goTo(page, 1); await press(page, 'ArrowLeft', 5);
  const atStart = await slideOf(page);
  await press(page, 'ArrowRight', 25);
  const atEnd = await slideOf(page);
  await press(page, 'ArrowLeft', 9);
  const back = await slideOf(page);
  record('presses past either end do nothing (no hidden count)', atStart === 1 && atEnd === 10 && back === 1,
    `prev x5 at 1 -> ${atStart}; next x25 -> ${atEnd}; then prev x9 -> ${back}`);

  // Auto-repeat.
  await goTo(page, 1);
  for (let i = 0; i < 6; i++) await page.keyboard.down('ArrowRight');
  await page.keyboard.up('ArrowRight');
  const afterHold = await slideOf(page);
  await page.evaluate(() => {
    for (const key of ['ArrowRight', 'PageDown', ' ']) {
      for (let i = 0; i < 5; i++) window.dispatchEvent(new KeyboardEvent('keydown', { key, repeat: true, bubbles: true, cancelable: true }));
    }
  });
  const afterSynthetic = await slideOf(page);
  for (let i = 0; i < 6; i++) await page.keyboard.down('ArrowLeft');
  await page.keyboard.up('ArrowLeft');
  const afterHoldBack = await slideOf(page);
  record('held keys (auto-repeat) count once', afterHold === 2 && afterSynthetic === 2 && afterHoldBack === 1,
    `hold right -> ${afterHold}; synthetic repeat events -> ${afterSynthetic}; hold left -> ${afterHoldBack}`);

  // PageDown / PageUp / Space / ArrowLeft.
  await goTo(page, 1);
  await press(page, 'PageDown', 2); const pd = await slideOf(page);
  await press(page, 'Space'); const sp = await slideOf(page);
  await press(page, 'PageUp'); const pu = await slideOf(page);
  await press(page, 'ArrowLeft'); const al = await slideOf(page);
  record('PageDown, Space, PageUp and Left arrow work', pd === 3 && sp === 4 && pu === 3 && al === 2, `PageDown x2 -> ${pd}, Space -> ${sp}, PageUp -> ${pu}, Left -> ${al}`);

  // Other keys.
  await goTo(page, 4);
  for (const k of ['a', 'b', 'w', 'Period', 'Comma', 'Enter', 'Tab', 'ArrowUp', 'ArrowDown', 'Home', 'End', 'Backspace',
    'Digit1', 'F5', 'Shift+F5', 'Control+ArrowRight', 'Alt+ArrowLeft', 'Shift+Tab', 'Delete', 'Insert']) await press(page, k);
  const afterOther = await slideOf(page);
  const alive = await page.evaluate(() => window.__marker);
  record('every other key does nothing (incl. F5, Tab, Enter, b, period, Home/End)', afterOther === 4 && alive === 'alive',
    `slide ${afterOther}, page not reloaded: ${alive === 'alive'}`);

  // Mouse, wheel, context menu.
  await goTo(page, 2);
  const prevented = await page.evaluate(() => {
    window.__defaults = {};
    for (const n of ['contextmenu', 'wheel', 'mousedown', 'click']) {
      window.addEventListener(n, (e) => { window.__defaults[n] = e.defaultPrevented; }, { passive: false });
    }
    // Listeners on window in the bubble phase do not see events stopped at capture; observe at document capture too.
    for (const n of ['contextmenu', 'wheel', 'mousedown', 'click']) {
      document.addEventListener(n, (e) => { window.__defaults[n + '_seen'] = true; }, { capture: true, passive: true });
    }
    return true;
  });
  await page.mouse.move(960, 540);
  await page.mouse.click(960, 540);
  await page.mouse.dblclick(500, 500);
  await page.mouse.click(960, 540, { button: 'right' });
  await page.mouse.click(960, 540, { button: 'middle' });
  await page.mouse.wheel(0, 800); await page.mouse.wheel(0, -800); await page.mouse.wheel(0, 2000);
  await page.waitForTimeout(200);
  const mouseState = await page.evaluate(() => ({ slide: Number(document.documentElement.getAttribute('data-slide')),
    scrollX: window.scrollX, scrollY: window.scrollY, cursor: getComputedStyle(document.getElementById('show')).cursor,
    selection: String(window.getSelection()), userSelect: getComputedStyle(document.body).userSelect }));
  // contextmenu default prevented: dispatch a cancelable one and see if the page cancels it.
  const ctxCancelled = await page.evaluate(() => !document.getElementById('show').dispatchEvent(new MouseEvent('contextmenu', { bubbles: true, cancelable: true })));
  const wheelCancelled = await page.evaluate(() => !document.getElementById('show').dispatchEvent(new WheelEvent('wheel', { bubbles: true, cancelable: true, deltaY: 500 })));
  record('mouse clicks, double click, right/middle click and wheel do nothing; context menu and wheel are cancelled',
    mouseState.slide === 2 && mouseState.scrollX === 0 && mouseState.scrollY === 0 && ctxCancelled && wheelCancelled,
    JSON.stringify({ ...mouseState, ctxCancelled, wheelCancelled, prevented }));
  record('cursor hidden and text selection off during the show', mouseState.cursor === 'none' && mouseState.userSelect === 'none' && mouseState.selection === '',
    `cursor ${mouseState.cursor}, user-select ${mouseState.userSelect}`);
  await blackCheck(page, 'after the mouse tests slide 2 is still black');

  // Visibility, focus, resize, full screen.
  await goTo(page, 4);
  const fsInfo = await page.evaluate(() => ({ fs: !!document.fullscreenElement }));
  await page.evaluate(() => {
    window.dispatchEvent(new Event('blur')); window.dispatchEvent(new Event('focus'));
    document.dispatchEvent(new Event('visibilitychange')); window.dispatchEvent(new Event('resize'));
    window.dispatchEvent(new Event('pageshow'));
  });
  const other = await context.newPage();
  await other.goto('about:blank'); await other.bringToFront(); await page.waitForTimeout(100);
  await page.bringToFront(); await other.close();
  await page.evaluate(() => (document.fullscreenElement ? document.exitFullscreen().catch(() => {}) : null));
  await page.waitForTimeout(300);
  const afterFsExit = await slideOf(page);
  await page.setViewportSize({ width: 1280, height: 720 }); await page.setViewportSize({ width: 1920, height: 1080 });
  await page.waitForTimeout(100);
  const afterVis = await slideOf(page);
  record('visibility, focus, resize, other tab and leaving full screen do not change the slide', afterVis === 4 && afterFsExit === 4,
    `slide after leaving full screen ${afterFsExit}, at the end ${afterVis}; full screen was granted in headless Chromium: ${fsInfo.fs}`);

  // Escape.
  await goTo(page, 5);
  await press(page, 'Escape');
  const single = await slideOf(page);
  record('a single Escape does nothing', single === 5 && await page.isVisible('#picture'), `slide ${single}`);
  await page.waitForTimeout(2100);
  await press(page, 'Escape'); await page.waitForTimeout(1100); await press(page, 'Escape'); await page.waitForTimeout(1100); await press(page, 'Escape');
  const slow = await slideOf(page);
  record('three Escapes spread over more than two seconds do nothing', slow === 5, `slide ${slow}`);
  await page.waitForTimeout(2100);
  await press(page, 'Escape', 3);
  const esc = await page.evaluate(() => ({ slide: document.documentElement.getAttribute('data-slide'),
    showing: document.documentElement.classList.contains('showing'), fs: !!document.fullscreenElement }));
  const setupBack = await page.isVisible('#setup'); const picBack = await page.isVisible('#picture');
  record('Escape three times within two seconds returns to the set-up screen', esc.slide === '0' && !esc.showing && setupBack && !picBack && !esc.fs,
    JSON.stringify({ ...esc, setupBack, picBack }));
  await start(page);
  record('Enter after returning starts again at slide 1 (black)', (await slideOf(page)) === 1 && !(await page.isVisible('#picture')));
  await context.close();

  // 4. Full screen and wake lock refused: the show still works.
  {
    const { context: c2, page: p2 } = await open(undefined, {
      label: 'refused',
      init: () => {
        Element.prototype.requestFullscreen = function () { return Promise.reject(new TypeError('refused')); };
        try { Object.defineProperty(navigator, 'wakeLock', { get() { return { request() { return Promise.reject(new DOMException('no', 'NotAllowedError')); } }; } }); } catch (e) { /* */ }
      },
    });
    await start(p2); await press(p2, 'ArrowRight', 3);
    const st = await slideOf(p2);
    record('full screen and wake lock refused: the show still runs', st === 4 && await p2.isVisible('#picture'), `slide ${st}`);
    await c2.close();
  }
  {
    const { context: c3, page: p3 } = await open(undefined, {
      label: 'throwing',
      init: () => { Element.prototype.requestFullscreen = function () { throw new Error('boom'); }; },
    });
    await start(p3); await press(p3, 'ArrowRight', 3);
    const st = await slideOf(p3);
    record('full screen request that throws: the show still runs', st === 4, `slide ${st}`);
    await c3.close();
  }

  // 5. Touch.
  {
    const { context: c4, page: p4 } = await open(undefined, { label: 'touch', hasTouch: true });
    await start(p4); await press(p4, 'ArrowRight');
    await p4.touchscreen.tap(960, 540); await p4.touchscreen.tap(100, 100);
    const st = await slideOf(p4);
    const touchCancelled = await p4.evaluate(() => {
      const t = new Touch({ identifier: 1, target: document.body, clientX: 10, clientY: 10 });
      return !document.body.dispatchEvent(new TouchEvent('touchstart', { bubbles: true, cancelable: true, touches: [t], targetTouches: [t], changedTouches: [t] }));
    });
    record('touch taps do nothing; touchstart is cancelled', st === 2 && touchCancelled, `slide ${st}, cancelled ${touchCancelled}`);
    await c4.close();
  }

  // 6. Tampered copy: one byte of the embedded picture changed.
  {
    const dataStart = m.index + m[0].indexOf('>') + 1;
    const body = m[1];
    // Change one base64 character in the middle of the data (6 bits of one byte).
    let pos = dataStart + Math.floor(body.length / 2);
    while (!/[A-Za-z0-9+/]/.test(html[pos])) pos++;
    const repl = html[pos] === 'A' ? 'B' : 'A';
    const tampered = html.slice(0, pos) + repl + html.slice(pos + 1);
    const tb = Buffer.from(tampered.match(/<script id="picture-data" type="application\/octet-stream">([\s\S]*?)<\/script>/)[1].replace(/\s+/g, ''), 'base64');
    let diff = 0; for (let i = 0; i < tb.length; i++) if (tb[i] !== orig[i]) diff++;
    fs.writeFileSync(TAMPERED, tampered);
    const { context: c5, page: p5 } = await open(undefined, { label: 'tampered', url: TAMPERED_URL });
    const st = await p5.evaluate(() => ({ check: document.documentElement.getAttribute('data-check'), status: document.getElementById('status').textContent }));
    await start(p5); await press(p5, 'ArrowRight', 3);
    const slideT = await slideOf(p5);
    const picT = await p5.isVisible('#picture');
    record('a tampered copy (one byte of the picture changed) refuses to start', st.check === 'bad' && slideT === 0 && !picT && diff === 1,
      `bytes changed: ${diff}; status "${st.status}"; after Enter slide ${slideT}, picture visible ${picT}`);
    await p5.screenshot({ path: path.join(DIR, 'shot-tampered.png') });
    await c5.close();
    fs.unlinkSync(TAMPERED);
  }

  // 8. Fixes after the attack review (F1, S1-S5, N5).
  // F1: forced colours (Windows contrast themes), light and dark: black slides and the bars stay #000.
  for (const scheme of ['light', 'dark']) {
    const { context: cf, page: pf } = await open(undefined, { label: `forced-${scheme}` });
    await pf.emulateMedia({ forcedColors: 'active', colorScheme: scheme });
    await start(pf);
    const bg = await pf.evaluate(() => ['html', 'body', '#show', '#picture'].map((q) => getComputedStyle(document.querySelector(q)).backgroundColor));
    record(`F1 forced colours ${scheme}: html, body, #show, #picture backgrounds are black`, bg.every((c) => c === 'rgb(0, 0, 0)'), JSON.stringify(bg));
    await blackCheck(pf, `F1 forced colours ${scheme}: slide 1 is pure black`);
    await press(pf, 'ArrowRight');
    await blackCheck(pf, `F1 forced colours ${scheme}: slide 2 is pure black`);
    await press(pf, 'ArrowRight');
    const box = await pf.evaluate(() => {
      const img = document.getElementById('picture');
      const W = innerWidth, H = innerHeight, sc = Math.min(W / img.naturalWidth, H / img.naturalHeight);
      const w = img.naturalWidth * sc, h = img.naturalHeight * sc;
      return { x0: (W - w) / 2, x1: (W + w) / 2, y0: (H - h) / 2, y1: (H + h) / 2 };
    });
    // Bars: the strips left and right of the fitted picture, 2 px margin from its edge.
    const shot = await pf.screenshot();
    const leftBar = await analyse(await pf.screenshot({ clip: { x: 0, y: 0, width: Math.floor(box.x0) - 2, height: 1080 } }));
    const rightBar = await analyse(await pf.screenshot({ clip: { x: Math.ceil(box.x1) + 2, y: 0, width: 1920 - Math.ceil(box.x1) - 2, height: 1080 } }));
    const all = await analyse(shot);
    record(`F1 forced colours ${scheme}: slide 3 shows the picture with pure black bars`,
      leftBar.nonBlack === 0 && rightBar.nonBlack === 0 && all.nonBlack > 100000 && (await slideOf(pf)) === 3,
      `bars non-#000: left ${leftBar.nonBlack}, right ${rightBar.nonBlack}; picture box ${JSON.stringify(all.box16)}`);
    await press(pf, 'ArrowLeft', 10);
    await blackCheck(pf, `F1 forced colours ${scheme}: previous ten times gives pure black`);
    await cf.close();
  }
  // N5: dark colour scheme declared so the first canvas is dark.
  record('N5 page declares <meta name="color-scheme" content="dark">', /<meta name="color-scheme" content="dark">/.test(html));
  // S1-S5: set-up text.
  {
    const { context: ct, page: pt } = await open(undefined, { label: 'text' });
    const text = (await pt.innerText('#setup')).replace(/\s+/g, ' ');
    const has = (t) => text.includes(t);
    const startItems = await pt.$$eval('#setup ol li', (els) => els.map((e) => e.innerText.replace(/\s+/g, ' ')));
    record('S1 set-up text: early presses are not harmless; old "Extra presses" line gone',
      has('Pressing previous on the first black screen, or next on the last picture screen, does nothing.') &&
      has('one early press still leaves the screen black, two early presses put the picture on.') && !has('Extra presses at the start'));
    record('S2 set-up text: a mouse cannot move the show', has('A mouse cannot move the show: use the presenter or the keyboard.'));
    record('S3 first Start item: own window, no other tabs, on the monitor facing the seat',
      /^Open this page in its own browser window with no other tabs, and move that window onto the monitor that faces the seat\./.test(startItems[0] || '') &&
      /^Press Enter to start\. This monitor turns black\./.test(startItems[1] || ''), JSON.stringify(startItems.slice(0, 2)));
    record('S4 set-up text: no claim that every other key does nothing; Escape and system keys named',
      !has('do nothing. Holding') && has('do not change the screen. Escape and the computer\'s own keys') && has('Alt+Tab, Ctrl+W, F11'));
    record('S5 first sentence says "next" three times', has('after the person in the headset presses "next" three times'));
    // S1 behaviour matches the text: one early next stays black, two early nexts put the picture on.
    await start(pt); await press(pt, 'ArrowRight');
    const oneEarly = await slideOf(pt);
    await blackCheck(pt, 'S1 behaviour: one early next leaves the screen black');
    await press(pt, 'ArrowRight');
    record('S1 behaviour: two early nexts put the picture on', (await slideOf(pt)) === 3 && oneEarly === 2 && await pt.isVisible('#picture'));
    await ct.close();
  }

  // 7. Network and console.
  const network = allRequests.filter((u) => !u.startsWith(PAGE_URL) && !u.startsWith(TAMPERED_URL) && !u.startsWith('about:'));
  const nonLocal = network.filter((u) => !/^(data|blob):/.test(u)).map((u) => u.slice(0, 100));
  const kinds = [...new Set(allRequests.map((u) => (u === PAGE_URL ? 'the page file' : u === TAMPERED_URL ? 'the tampered copy file' : u.split(':')[0] + ':')))];
  record('the page makes zero network requests', nonLocal.length === 0,
    `requests seen: ${allRequests.length} (page document loads and in-page data/blob: ${network.length}); kinds ${JSON.stringify(kinds)}; outside the page: ${nonLocal.length} ${JSON.stringify(nonLocal)}`);
  record('no console errors or page errors in any test', consoleErrors.length === 0, JSON.stringify(consoleErrors));

  await browser.close();
  const failed = results.filter((r) => !r.pass);
  console.log(`\n${results.length - failed.length}/${results.length} passed`);
  fs.writeFileSync(path.join(DIR, 'test-results.json'), JSON.stringify({ browser: 'chromium (Playwright)', results }, null, 2));
  process.exitCode = failed.length ? 1 : 0;
}

main().catch(async (e) => { console.error(e); try { await browser.close(); } catch (_) { /* */ } process.exitCode = 2; });
