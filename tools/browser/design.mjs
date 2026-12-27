/* The page of each design, as design/SPEC.md draws it: its name and picture for a shared link, every file, the one that fits the screen,
   the clock on the phones, the keys to the neighbours, and the old addresses that lead here. */
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';

const digest = bytes => createHash('sha256').update(bytes).digest('hex');
const SYSTEMS = {windows: 'Windows', mac: 'Mac', gnome: 'GNOME'};
const PHONES = [[1170, 2532], [1080, 2400], [1080, 1920]], CLOCK = [.10, .08, .90, .28];     // as docs/quality.md says

/* In the page: which colour is read better behind the clock of each picture, and the lowest contrast of white and of the dark one. A pixel that
   the canvas has not painted is no black one, so nothing is measured before all are there, and best is null when they never come. */
export const ground = async ([sources, phones, [left, top, right, bottom]]) => {
  const light = c => (c /= 255) <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4, seen = {};
  for (const [mode, src] of Object.entries(sources)) {
    const image = Object.assign(new Image(), {src}), worst = [99, 99]; await image.decode();
    let whole = true;
    for (const [w, h] of phones) {
      const on = Object.assign(document.createElement('canvas'), {width: w / 2, height: h / 2}).getContext('2d'), by = Math.max(w / image.naturalWidth, h / image.naturalHeight), pw = image.naturalWidth * by, ph = image.naturalHeight * by, end = performance.now() + 5000;
      let data;
      for (;;) {
        on.drawImage(image, (w - pw) / 4, (h - ph) / 4, pw / 2, ph / 2);
        ({data} = on.getImageData(w / 2 * left, h / 2 * top, w / 2 * (right - left), h / 2 * (bottom - top)));
        whole = data.every((value, i) => i % 4 !== 3 || value === 255);
        if (whole || performance.now() > end) break;
        await new Promise(done => setTimeout(done, 50));
      }
      if (!whole) break;
      for (let i = 0; i < data.length; i += 4) { const under = .2126 * light(data[i]) + .7152 * light(data[i + 1]) + .0722 * light(data[i + 2]); worst[0] = Math.min(worst[0], 1.05 / (under + .05)); worst[1] = Math.min(worst[1], (Math.max(under, light(27)) + .05) / (Math.min(under, light(27)) + .05)); }
    }
    seen[mode] = whole ? {best: worst[0] > worst[1] ? 'rgb(255, 255, 255)' : 'rgb(27, 27, 27)', contrast: worst.map(c => +c.toFixed(2))} : {best: null};
  }
  return seen;
};

/* What is wrong with the clocks. A ground that could not be measured is said once, and is no fault of a colour. */
export const clocks = (seen, grounds) => [
  ...Object.entries(grounds).filter(([, {best}]) => !best).map(([mode]) => `the ${mode} picture could not be measured: the canvas stayed empty for five seconds, which says nothing about the page`),
  ...seen.filter(s => s.wrong || s.ground.best && !s.right || !s.shape || !s.shown).map(s => `the clock of phone ${s.n + 1} is ${JSON.stringify(s)}`)];
// The file a person would choose by hand for a screen: [width, height, pixels for one, the file, the file where a design has a tall picture]. An original of that very size takes its place. A phone without a tall picture gets the one
// that keeps the best part, as the first page says.
const FITS = [[1920, 1080, 1, '1920'], [2560, 1440, 1, '2560'], [3840, 2160, 1, 'master'], [1920, 1080, 2, 'master'], [1536, 864, 1.25, '1920'], [1920, 1200, 1, 'laptop'], [1024, 768, 1, 'tablet'], [1024, 1366, 2, 'tablet', 'phone'], [5120, 2880, 1, 'master'], [1920, 1085, 1, '2560'], [1707, 960, 1.5, '2560'], [1700, 1000, 1, '1920'], [1680, 1000, 1, 'laptop'], [1470, 1000, 1, 'laptop'], [1450, 1000, 1, 'tablet'], [3440, 1440, 1, 'master'], [390, 844, 3, 'tablet', 'phone'], [360, 800, 3, 'tablet', 'phone']];

export async function design({browser, engine, address, say, walls, given}) {
  const ids = Object.keys(walls), tall = ids.filter(i => walls[i].light.phone), wide = ids.filter(i => !walls[i].light.phone);
  const has = (page, path) => page.evaluate(async path => { const got = await fetch(path); return got.ok ? [...new Uint8Array(await got.arrayBuffer())] : null; }, path).then(b => b && digest(Buffer.from(b)));
  const rows = Object.fromEntries((await (await fetch(`${address}/manifest.json`)).json()).pairs.map(p => [p.id, p]));     // tests/test_site.py compares it with the one of the repository
  const taken = async (page, link) => { const [file] = await Promise.all([page.waitForEvent('download', {timeout: 30000}), link.click()]); return [file.suggestedFilename(), readFileSync(await file.path())]; };

  // Without scripts, at both widths and in both lights: every file is a link, and those that change with the day are the next stops of the keyboard.
  const names = new Set(), words = new Set(), shared = new Set(), open = [[390, 'light'], [390, 'dark'], [1280, 'light'], [1280, 'dark']];
  // Each card of the first page: what it shows, and that it opens its design, by keyboard and by touch, with and without scripts.
  for (const javaScriptEnabled of [false, true]) for (const [m, [width, colorScheme]] of open.entries()) {
    const context = await browser.newContext({javaScriptEnabled, hasTouch: true, viewport: {width, height: 900}, deviceScaleFactor: 1 + m % 2, colorScheme, reducedMotion: 'reduce'}), page = await context.newPage();
    for (const id of ids) for (const how of ['keyboard', 'touch']) {
      const where = `${engine}: the card of ${id} at ${width}, ${colorScheme}, ${javaScriptEnabled ? 'with' : 'without'} scripts, by ${how}`;
      await page.goto(address, {waitUntil: 'load'});
      const card = page.locator(`#${id}`), link = card.getByRole('link', {name: walls[id].title, exact: true});
      if (await link.count() !== 1) { say(`${where}, has no link with its name`); continue; }
      await link.scrollIntoViewIfNeeded();
      const seen = await card.evaluate(c => ({line: c.querySelector('p').textContent, both: [...c.querySelectorAll('img')].map(i => i.getAttribute('src')).sort().join(), high: c.getClientRects()[0].height}));
      let drawn;      // asked from here: without scripts a page of Firefox has no timers to wait with
      for (let n = 0; n < 100; n++) { drawn = await card.evaluate(c => [...c.querySelectorAll('img')].map(i => i.complete && i.naturalWidth ? new URL(i.currentSrc).pathname : 'nothing')); if (!drawn.includes('nothing')) break; await page.waitForTimeout(100); }
      for (const [n, mode] of ['dark', 'light'].entries()) if (![640, 1920].some(cut => drawn[n] === '/' + rows[id][mode][cut].path)) say(`${where}, draws ${drawn[n]} for ${mode}`);
      if (seen.line !== walls[id].line || seen.both !== ['dark', 'light'].map(m => '/' + rows[id][m]['640'].path).sort().join() || seen.high < 100) say(`${where}, shows ${JSON.stringify(seen)}`);
      if (how === 'touch') await link.tap();
      else { await link.focus(); if (!await link.evaluate(a => getComputedStyle(a).outlineStyle !== 'none' || getComputedStyle(a.firstElementChild).outlineStyle !== 'none')) say(`${where}, does not show that it is chosen`); await page.keyboard.press('Enter'); }
      await page.waitForURL(`${address}/${id}/`, {timeout: 8000}).catch(() => say(`${where}, leads to ${page.url()}`));
    }
    await context.close();
  }
  for (const [width, colorScheme] of open) {
    const context = await browser.newContext({javaScriptEnabled: false, viewport: {width, height: 900}, colorScheme}), page = await context.newPage();
    for (const [n, id] of ids.entries()) {
      const where = `${engine}: /${id}/ at ${width}, ${colorScheme}`, w = walls[id];
      const answer = await page.goto(`${address}/${id}/`, {waitUntil: 'load'});
      if (!answer.ok()) throw new Error(`the design ${id} has lost its page: /${id}/ answers ${answer.status()}`);     // the rest needs all of them
      const got = await page.evaluate(() => {
        const seen = e => e.getClientRects().length > 0, all = (what, of) => [...document.querySelectorAll(what)].filter(seen).map(of), meta = what => document.querySelector(what)?.getAttribute('content');
        return {title: document.title, h1: document.querySelector('h1').textContent, words: meta('meta[name=description]'), canonical: document.querySelector('link[rel=canonical]').href, picture: meta('meta[property="og:image"]'), size: [meta('meta[property="og:image:width"]'), meta('meta[property="og:image:height"]')].join(),
          files: all('.sizes a[download]', a => a.getAttribute('href')), take: all('.take .btn', a => a.getAttribute('href')), near: all('.near a', a => a.getAttribute('href')), idle: all('main button, main input', b => b.id), over: document.documentElement.scrollWidth > innerWidth, dots: all('.dots li', d => getComputedStyle(d).backgroundColor).join('|')};
      });
      const want = ['light', 'dark'].flatMap(m => Object.entries(w[m]).filter(([cut]) => cut !== '640').map(([, path]) => '/' + path));
      if (got.files.toSorted().join() !== want.toSorted().join()) say(`${where}, the files are ${got.files}`);
      if (got.take.join() !== `/${w.light.master},/${w.dark.master}`) say(`${where}, the originals do not stand first: ${got.take}`);
      if (got.near.join() !== `/${ids.at(n - 1)}/,/${ids[(n + 1) % ids.length]}/`) say(`${where}, the neighbours are ${got.near}`);
      if (got.h1 !== w.title || got.title !== `${w.title}: a free wallpaper for the day and for the night` || got.words !== `${w.line} A pair of free desktop wallpapers in light and dark, up to ${rows[id].light.master.size.join(' x ')}, for Windows, Mac, Linux and phones.` || !got.canonical.endsWith(`/${id}/`) || !got.picture.includes(`/web/${id}-`) || got.size !== '1920,1080' || got.dots !== rows[id].colours.map(c => `rgb(${[1, 3, 5].map(at => parseInt(c.slice(at, at + 2), 16)).join(', ')})`).join('|')) say(`${where}, a shared link says ${JSON.stringify(got)}`);
      if (got.idle.length || got.over) say(`${where}, ${got.idle.length ? `${got.idle} do nothing without scripts` : 'the page is wider than the screen'}`);
      names.add(got.title); words.add(got.words); shared.add(got.picture);
      const links = page.locator('.packs > a'), count = await links.count();
      if (Object.keys(given).length && !!given[id] !== count > 0 || count && count !== 3) say(`${where}, ${count} systems have a file that changes with the day`);
      for (let n = 0; n < count; n++) {
        const link = links.nth(n), kind = Object.keys(SYSTEMS)[n];
        await (n ? links.nth(n - 1) : page.locator('.packs span a')).focus();
        await page.keyboard.press('Tab');
        const has = await link.evaluate(a => { const b = a.getBoundingClientRect(), on = document.elementFromPoint((b.left + b.right) / 2, (b.top + b.bottom) / 2); return {href: a.href, name: a.getAttribute('aria-label'), text: a.innerText.replace(/\s+/g, ' ').trim(), high: b.height, inside: b.left >= 0 && b.right <= innerWidth, seen: a.contains(on), line: getComputedStyle(a).outlineStyle !== 'none' && document.activeElement === a}; });
        const size = has.text.match(/^(\S+) (\d+ MB)$/), real = given[id] && `${(given[id][kind].size / 1e6).toFixed(0)} MB`;
        if (size?.[1] !== SYSTEMS[kind] || real && size[2] !== real || has.name !== `${w.title} for ${SYSTEMS[kind]}, day and night in one file, ${size[2]}`) say(`${where}, the file for ${kind} is called "${has.text}" and "${has.name}", and it has ${real}`);
        if (!has.href.includes(`/impossible-wallpapers-${id}-${kind}-`) || given[id] && has.href !== given[id][kind].address) say(`${where}, the file for ${kind} leads to ${has.href}`);
        if (has.high < 32 || !has.inside || !has.seen || !has.line) say(`${where}, the file for ${kind} is not the next stop of the keyboard, or not in sight: ${JSON.stringify(has)}`);
      }
    }
    await context.close();
  }
  if ([names, words, shared].some(all => all.size !== ids.length)) say(`${engine}: two designs share a title, a description or a picture`);

  // Used by keyboard and by touch: the file that is asked for is the one of the link, and the help is there.
  for (const how of ['key', 'touch']) {
    const hand = await browser.newContext({javaScriptEnabled: false, hasTouch: true, viewport: {width: 390, height: 900}}), page = await hand.newPage(), asked = [];
    await page.route('https://github.com/**', route => { asked.push(route.request().url()); return route.fulfill({status: 200, headers: {'content-type': 'application/octet-stream', 'content-disposition': 'attachment; filename="a.zip"'}, body: 'a'}); });
    const press = async link => { if (how === 'touch') await link.tap(); else { await link.focus(); await page.keyboard.press('Enter'); } };
    let offered = 0;
    for (const id of ids) {
      await page.goto(`${address}/${id}/`, {waitUntil: 'load'});
      const stays = page.url(), links = page.locator('.packs > a');
      for (let n = 0; n < await links.count(); n++) {
        const link = links.nth(n), href = await link.getAttribute('href'), got = (engine === 'webkit' ? (async () => { for (let i = 0; i < 100 && asked.at(-1) !== href; i++) await page.waitForTimeout(50); return true; })() : page.waitForEvent('download', {timeout: 5000})).catch(() => null);     // WebKit makes no download of an answer that a test gives
        await press(link); offered++;
        if (!await got || asked.at(-1) !== href || page.url() !== stays) say(`${engine}: by ${how}, ${href} is not what is loaded (${asked.at(-1)}, on ${page.url()})`);
      }
    }
    if (offered) {
      const help = page.locator('.packs span a');
      await Promise.all([page.waitForURL('**/docs/use/#*', {timeout: 5000}).catch(() => {}), press(help)]);
      const at = await page.evaluate(() => document.querySelector(':target')?.textContent.trim() ?? '');
      if (!at.startsWith('How do I change it with the time of day?')) say(`${engine}: by ${how}, the help leads to ${page.url()} "${at.slice(0, 60)}"`);
    }
    await hand.close();
  }

  // The file that fits the screen stands first, and it is the one that comes.
  for (const [width, height, deviceScaleFactor, cut, upright] of FITS) for (const id of [wide[0], tall[0]].filter(Boolean)) {
    const context = await browser.newContext({viewport: {width: Math.min(width, 1280), height: Math.min(height, 900)}, screen: {width, height}, deviceScaleFactor}), page = await context.newPage();
    page.on('pageerror', e => say(`${engine}: ${e.message}`));
    await page.goto(`${address}/${id}/`, {waitUntil: 'load'});
    const asked = walls[id].light.phone && upright || cut, want = walls[id].light[asked] ? asked : 'master', where = `${engine}: /${id}/ on ${width} x ${height} at ${deviceScaleFactor}`;
    const got = await page.evaluate(() => [...document.querySelectorAll('.gets a')].map(a => a.getAttribute('href')).join());
    if (got !== `/${walls[id].light[want]},/${walls[id].dark[want]}`) say(`${where}, ${got} stands first, not ${want}`);
    for (const mode of ['light', 'dark']) {      // what it says of the file is so
      const said = await page.evaluate(async mode => { const a = document.getElementById('get-' + mode), i = Object.assign(new Image(), {src: a.href}); await i.decode(); return {size: `${i.naturalWidth} x ${i.naturalHeight}`, mb: ((await (await fetch(a.href)).arrayBuffer()).byteLength / 1e6).toFixed(1) + ' MB', fits: document.getElementById('fits').textContent, small: a.querySelector('small').textContent, name: a.getAttribute('aria-label')}; }, mode);
      if (!said.fits.startsWith(said.size + ' For this screen') || said.small !== said.mb || said.name !== `${walls[id].title} for the ${mode === 'light' ? 'day' : 'night'}, ${said.size}, ${said.mb}`) say(`${where}, it says ${JSON.stringify(said)}`);
    }
    if (await page.locator('.sizes a[download]:visible').count() !== 2 * Object.keys(walls[id].light).filter(c => c !== '640').length) say(`${where}, not every file can be reached`);
    for (const mode of ['light', 'dark']) {
      const [name, bytes] = await taken(page, page.locator('#get-' + mode));
      if (digest(bytes) !== rows[id][mode][want].sha256 || !name.startsWith(`${id}-${mode}`)) say(`${where}, another file comes: ${name}`);
    }
    const size = rows[id].light[want].size, part = deviceScaleFactor % 1 && deviceScaleFactor, small = width * deviceScaleFactor - part > size[0] || height * deviceScaleFactor - part > size[1];     // 1707 at 150 % is a screen of 2560
    if (small !== (await page.textContent('#fits')).includes('The picture is enlarged to fill it')) say(`${where}, it says "${await page.textContent('#fits')}"`);
    // The screen is turned, or it is another one.
    await page.evaluate(([w, h]) => { Object.defineProperty(screen, 'width', {value: h, configurable: true}); Object.defineProperty(screen, 'height', {value: w, configurable: true}); }, [width, height]);     // no event: not every browser tells that its window went to another screen
    await page.mouse.move(1, 1); await page.locator('#get-light').scrollIntoViewIfNeeded(); await page.locator('#get-light').hover();
    if (!(await page.textContent('#fits')).includes(`${Math.round(height * deviceScaleFactor)} x ${Math.round(width * deviceScaleFactor)}`)) say(`${where}, turned, it says "${await page.textContent('#fits')}"`);
    if (upright && walls[id].light.phone && await page.getAttribute('#get-light', 'href') === `/${walls[id].light.phone}`) say(`${where}, turned, the tall picture is still first`);
    await context.close();
  }
  // The same choice in whole numbers, for thousands of screens: no rounding, no logarithm, nothing of the page.
  for (const id of [wide[0], tall[0]].filter(Boolean)) {
    const cuts = Object.entries(rows[id].light).filter(([cut]) => cut !== '640').map(([cut, {size: [w, h]}]) => ({cut, w: BigInt(w), h: BigInt(h)})), screens = [[1427, 977], [1680, 1000]];
    for (let n = 0; n < 6000; n++) screens.push([640 + (n * 7919) % 5000, 480 + (n * 6101) % 3400]);
    const best = ([wide, high]) => {
      const W = BigInt(wide), H = BigInt(high), order = (a, b) => a < b ? -1 : a > b ? 1 : 0, all = high > wide && cuts.some(c => c.cut === 'phone') ? cuts.filter(c => c.cut === 'phone') : cuts;
      const more = c => { const x = [W, c.w], y = [H, c.h], top = x[0] * y[1] > y[0] * x[1] ? x : y; return top[0] > top[1] ? top : [1n, 1n]; }, shape = c => { const x = c.w * H, y = c.h * W; return x > y ? [x, y] : [y, x]; }, less = ([a, b], [c, d]) => order(a * d, c * b);
      return [...all].sort((a, b) => less(more(a), more(b)) || less(shape(a), shape(b)) || order(a.w * a.h, b.w * b.h))[0].cut;
    };
    const page = await browser.newPage(); await page.goto(`${address}/${id}/`, {waitUntil: 'load'});
    const said = await page.evaluate(screens => screens.map(([w, h]) => fitting(w, h).cut), screens), wrong = screens.map((s, n) => [s.join(' x '), said[n], best(s)]).filter(([, a, b]) => a !== b);
    if (wrong.length) say(`${engine}: /${id}/ chooses otherwise than whole numbers do for ${wrong.length} of ${screens.length} screens, such as ${wrong[0][0]}: ${wrong[0][1]}, not ${wrong[0][2]}`);
    await page.close();
  }
  {      // a browser that does not tell its screen: the original
    const context = await browser.newContext(), page = await context.newPage();
    await page.addInitScript(() => { for (const side of ['width', 'height']) Object.defineProperty(screen, side, {value: 0}); });
    page.on('pageerror', e => say(`${engine}: ${e.message}`));
    await page.goto(`${address}/${ids[0]}/`, {waitUntil: 'load'});
    if (await page.getAttribute('#get-light', 'href') !== '/' + walls[ids[0]].light.master || (await page.textContent('#fits')).includes('For this screen')) say(`${engine}: without a known screen it says "${await page.textContent('#fits')}"`);
    await context.close();
  }

  const context = await browser.newContext({viewport: {width: 1280, height: 900}, reducedMotion: 'reduce'}), page = await context.newPage();
  page.on('pageerror', e => say(`${engine}: ${e.message}`));
  // Both originals and the licence come with one press, and no other design.
  for (const id of [ids[0], ids.at(-1)]) {
    await page.goto(`${address}/${id}/`, {waitUntil: 'load'});
    const [name, bytes] = await taken(page, page.locator('.take p a[href$=".zip"]')), held = {};
    for (let at = bytes.indexOf('PK\x01\x02', 0, 'latin1'); at >= 0; at = bytes.indexOf('PK\x01\x02', at + 46, 'latin1')) {
      const size = bytes.readUInt32LE(at + 20), long = bytes.readUInt16LE(at + 28), from = bytes.readUInt32LE(at + 42), begin = from + 30 + bytes.readUInt16LE(from + 26) + bytes.readUInt16LE(from + 28);
      held[bytes.toString('utf8', at + 46, at + 46 + long)] = digest(bytes.subarray(begin, begin + size));
    }
    const want = {[`${id}-dark.jpg`]: await has(page, '/' + walls[id].dark.master), [`${id}-light.jpg`]: await has(page, '/' + walls[id].light.master)}, {'LICENSE.txt': licence, ...pictures} = held;
    if (name !== `impossible-wallpapers-${id}.zip` || !licence || JSON.stringify(Object.entries(pictures).toSorted()) !== JSON.stringify(Object.entries(want))) say(`${engine}: ${name} of ${id} holds ${Object.keys(held)}`);
  }

  // The keys go round once, and Back goes the same way step by step. On the line they move the line.
  const at = () => new URL(page.url()).pathname, arrives = async (id, what) => { await page.waitForURL(`${address}/${id}/`, {timeout: 8000, waitUntil: 'load'}).catch(() => say(`${engine}: ${what} leads to ${at()}, not to ${id}`)); };
  await page.goto(`${address}/${ids[0]}/`, {waitUntil: 'load'});
  for (const id of [...ids.slice(1), ids[0]]) { await page.keyboard.press('ArrowRight'); await arrives(id, 'the key to the right'); }
  for (const id of ids.toReversed()) { await page.goBack(); await arrives(id, 'Back'); }
  await page.keyboard.press('ArrowLeft'); await arrives(ids.at(-1), 'the key to the left');
  await page.focus('#at'); await page.keyboard.press('ArrowLeft'); await page.keyboard.press('ArrowRight'); await page.keyboard.press('ArrowRight');
  for (const key of ['Alt', 'Control', 'Shift']) if (key !== 'Alt') { await page.focus('#desk'); await page.keyboard.press(`${key}+ArrowRight`); }
  await page.focus('#full'); await page.keyboard.press('Enter');
  await page.waitForFunction(() => document.getElementById('show').open); await page.keyboard.press('ArrowRight');
  await page.waitForTimeout(300);
  if (at() !== `/${ids.at(-1)}/` || await page.inputValue('#at') !== '51') say(`${engine}: a key that is meant for something else leads to ${at()}, and the line stands at ${await page.inputValue('#at')}`);
  // The line and the button for the whole screen are of this design.
  if (!await page.evaluate(end => document.getElementById('big').src.endsWith(end), `/${ids.at(-1)}-light.jpg`)) say(`${engine}: another picture fills the screen`);
  await page.click('#close');

  // The icons, and the picture over the screen, also where the browser refuses it: Escape and the button end it, and the focus comes back.
  await page.goto(`${address}/${ids[0]}/`, {waitUntil: 'load'});
  const icons = () => page.locator('.desk:visible').count();
  if (await icons() !== 2) say(`${engine}: the page of a design begins without icons`);
  await page.click('#desk'); if (await icons()) say(`${engine}: the icons stay on the page of a design`);
  await page.click('#desk'); if (await icons() !== 2) say(`${engine}: the icons do not come back`);
  for (const refused of [false, true]) for (const end of ['#close', 'Escape']) {
    if (refused) await page.evaluate(() => { Element.prototype.requestFullscreen = () => Promise.reject(new TypeError('refused')); });
    await page.focus('#full'); await page.keyboard.press('Enter');
    const there = await page.waitForFunction(() => document.getElementById('show').open && document.getElementById('big').naturalWidth, null, {timeout: 8000}).then(() => true, () => false);
    if (!there) { say(`${engine}: ${refused ? 'refused, ' : ''}no picture over the screen`); break; }
    if (!refused && await page.evaluate(() => document.fullscreenEnabled)) await page.waitForFunction(() => document.fullscreenElement, null, {timeout: 5000}).catch(() => {});
    if (end === 'Escape') { if (!refused) await page.evaluate(() => document.fullscreenElement && document.exitFullscreen()); else await page.keyboard.press('Escape'); }     // the browser itself takes Escape in full screen, and a test cannot press it there
    else await page.click(end);
    await page.waitForFunction(() => !document.getElementById('show').open && !document.fullscreenElement, null, {timeout: 5000}).catch(() => say(`${engine}: ${refused ? 'refused, ' : ''}${end} does not end it`));
    if (await page.evaluate(() => document.activeElement.id) !== 'full') say(`${engine}: ${refused ? 'refused, ' : ''}after ${end} the focus is lost`);
  }

  // A picture that does not come is said, the files stay, and it can be asked for again.
  for (const [id, path] of [[ids[0], walls[ids[0]].dark['1920']], [tall[0], tall[0] && walls[tall[0]].light.phone]]) if (id) {
    let broken = true;
    await page.route(`**/${path}`, route => broken ? route.abort() : route.continue());
    await page.goto(`${address}/${id}/`, {waitUntil: 'load'});
    if (path.includes('phone')) await page.locator('#clock').scrollIntoViewIfNeeded();
    const note = page.locator('#gone');
    if (!await note.waitFor({state: 'visible', timeout: 8000}).then(() => true, () => false)) say(`${engine}: /${id}/ does not say that ${path} is gone`);
    else {
      if (await note.getAttribute('role') !== 'status' || !/could not be loaded/.test(await note.textContent())) say(`${engine}: /${id}/ says "${await note.textContent()}"`);
      if (await page.locator('.sizes a[download]:visible').count() !== 2 * Object.keys(walls[id].light).filter(c => c !== '640').length) say(`${engine}: /${id}/ loses its files with a picture`);
      await page.click('#again'); await page.waitForTimeout(300);
      if (!await note.isVisible()) say(`${engine}: /${id}/ takes the word back though the picture is still gone`);
      broken = false; await page.click('#again');
      await note.waitFor({state: 'hidden', timeout: 8000}).catch(() => say(`${engine}: /${id}/ does not bring ${path} back`));
    }
    await page.unroute(`**/${path}`);
  }

  // The large picture does not come: it is said over the screen, and it can be asked for again there.
  {
    const context = await browser.newContext({viewport: {width: 1280, height: 900}}), page = await context.newPage();     // its own: a browser may still have the picture of an earlier step
    let broken = true; const path = walls[ids[0]].dark.master;
    await page.goto(`${address}/${ids[0]}/`, {waitUntil: 'load'});
    await page.route(`**/${path}`, route => broken ? route.abort() : route.continue());
    await page.evaluate(() => { const at = document.getElementById('at'); at.value = 0; at.dispatchEvent(new Event('input')); });
    await page.click('#full');
    if (!await page.locator('#lost').waitFor({state: 'visible', timeout: 8000}).then(() => true, () => false)) say(`${engine}: over the screen nothing says that the picture is gone`);
    else {
      broken = false; await page.click('#more');
      await page.waitForFunction(() => document.getElementById('big').naturalWidth && document.getElementById('lost').hidden, null, {timeout: 9000}).catch(() => say(`${engine}: over the screen the picture does not come back`));
    }
    await page.click('#close'); await context.close();
  }

  // The narrowest screens: nothing is wider than the window.
  await page.setViewportSize({width: 320, height: 640});
  for (const id of ids) {
    await page.goto(`${address}/${id}/`, {waitUntil: 'load'});
    const wide = await page.evaluate(() => [...document.querySelectorAll('main *, .take *')].filter(e => e.getClientRects().length && e.getBoundingClientRect().right > innerWidth + .5 && !e.closest('.glass,.s')).map(e => e.id || e.className || e.tagName).join());
    if (wide || await page.evaluate(() => document.documentElement.scrollWidth > innerWidth)) say(`${engine}: /${id}/ at 320 is wider than the screen: ${wide}`);
  }
  await page.setViewportSize({width: 1280, height: 900});

  // The old addresses, also one that is typed into the page that is open. Back does not come to them again.
  for (const id of ids) for (const part of [`#${id}`, `#try-${id}`]) for (const typed of [false, true]) {
    await page.goto(`${address}/docs/`, {waitUntil: 'load'});
    if (typed) { await page.goto(address, {waitUntil: 'load'}); await page.evaluate(part => { location.hash = part; }, part); }
    else await page.goto(`${address}/${part}`, {waitUntil: 'load'}).catch(() => {});     // it is left while it loads
    await page.waitForURL(`${address}/${id}/${part.startsWith('#try-') ? '' : '#take'}`, {timeout: 8000, waitUntil: 'load'}).catch(() => say(`${engine}: /${part}${typed ? ', typed into the open page,' : ''} leads to ${page.url()}`));
    if (!part.startsWith('#try-')) await page.waitForFunction(() => { const y = document.getElementById('take').getBoundingClientRect().top; return y >= 0 && y <= innerHeight / 2; }, null, {timeout: 5000}).catch(() => {});     // it scrolls after it has loaded
    const seen = await page.evaluate(() => { const y = id => document.getElementById(id).getBoundingClientRect().top; return {take: y('take'), glass: y('glass'), high: innerHeight}; });
    if (part.startsWith('#try-') ? seen.glass < 0 || seen.glass > seen.high / 2 : seen.take < 0 || seen.take > seen.high / 2) say(`${engine}: /${part} does not show its place: ${JSON.stringify(seen)}`);
    await page.goBack(); await page.waitForURL(typed ? `${address}/` : `${address}/docs/`, {timeout: 8000}).catch(() => say(`${engine}: Back from /${part} leads to ${page.url()}`));
  }
  await page.goto(`${address}/docs/`, {waitUntil: 'load'}); await page.goto(`${address}/#nothing`, {waitUntil: 'load'}); await page.waitForTimeout(300);
  if (at() !== '/') say(`${engine}: a name that is no design leads to ${at()}`);
  await page.goBack(); await page.waitForURL(`${address}/docs/`, {timeout: 8000}).catch(() => say(`${engine}: Back from an old address leads to ${page.url()}`));

  // The clock, on each phone and by day and by night: inside its place, and in the colour that is read better there. Both are measured here again.
  for (const id of tall) for (const width of [390, 1280]) {
    await page.setViewportSize({width, height: 900});
    await page.goto(`${address}/${id}/`, {waitUntil: 'load'});
    if (await page.locator('.clock:visible').count()) say(`${engine}: /${id}/ shows a clock before anybody asks`);
    await page.click('#clock');
    const grounds = await page.evaluate(ground, [{light: '/' + walls[id].light.phone, dark: '/' + walls[id].dark.phone}, PHONES, CLOCK]);
    const seen = await page.evaluate(([grounds, phones, [left, top, right, bottom]]) => {
      return [...document.querySelectorAll('.phones .s')].flatMap((s, n) => [...s.querySelectorAll('.clock')].map((c, m) => {
        const glass = s.getBoundingClientRect(), edge = s.clientLeft, x = glass.left + edge, y = glass.top + edge, w = s.clientWidth, h = s.clientHeight, text = document.createRange(); text.selectNodeContents(c);
        const wrong = [...text.getClientRects()].filter(r => r.left < x + w * left - 1 || r.right > x + w * right + 1 || r.top < y + h * top - 1 || r.bottom > y + h * bottom + 1).length;
        const colour = getComputedStyle(c).color, mode = m ? 'dark' : 'light', half = getComputedStyle(c).clipPath;
        return {n, mode, wrong, right: colour === grounds[mode].best, colour, ground: grounds[mode], shape: Math.abs(w / h - phones[n][0] / phones[n][1]) < .01, shown: c.getClientRects().length > 0, half};
      }));
    }, [grounds, PHONES, CLOCK]);
    await page.click('#clock');
    if (await page.locator('.clock:visible').count() || await page.textContent('#clock') !== 'Show the clock') say(`${engine}: /${id}/ does not take the clock away again`);
    if (seen.length !== 6 || new Set(seen.map(s => s.half)).size !== 2) say(`${engine}: /${id}/ has ${seen.length} clocks`);
    for (const fault of clocks(seen, grounds)) say(`${engine}: /${id}/ at ${width}, ${fault}`);
  }
  for (const id of wide) { await page.goto(`${address}/${id}/`, {waitUntil: 'load'}); if (await page.locator('.phones, #clock').count()) say(`${engine}: /${id}/ shows phones, and has no tall picture`); }
  const map = await page.evaluate(async () => (await fetch('/sitemap.xml')).text());
  for (const id of ids) if (!map.includes(`/${id}/</loc>`)) say(`${engine}: /${id}/ is not in the sitemap`);
  await context.close();
}
