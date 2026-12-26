/* What only this website does: a design is chosen, the line moves, the address keeps it, and it fills the screen. */
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {controls} from './controls.mjs';

const newest = JSON.parse(readFileSync(new URL('../../release.json', import.meta.url)));     // {} before the first release

export default async function ({browser, engine, address, say, note}) {
  await controls({browser, engine, address, say, note});
  const page = await browser.newPage({viewport: {width: 1280, height: 900}});
  page.on('pageerror', e => say(`${engine}: ${e.message}`));
  await page.goto(address, {waitUntil: 'load'});
  const first = await page.textContent('#title');
  const walls = JSON.parse(await page.textContent('#walls')), ids = Object.keys(walls);
  // Another part after # alone would not load the page again, so an empty page comes between.
  const open = async part => { await page.goto('about:blank'); await page.goto(`${address}/#${part}`, {waitUntil: 'load'}); };
  const shows = id => page.waitForFunction(want => document.getElementById('glass').dataset.shows === want && document.getElementById('day').currentSrc.includes(`/${want}-light-`) && document.getElementById('night').currentSrc.includes(`/${want}-dark-`) && ['day', 'night'].every(i => document.getElementById(i).naturalWidth === 1920), id, {timeout: 8000}).catch(() => say(`${engine}: ${id} is not shown`));
  // The line stands in the middle, so full screen shows the light that the manifest names.
  const id = await page.getAttribute('input[name=design][checked]', 'value'), light = await page.getAttribute('#glass', 'data-mode');
  await page.click('#full');
  if (!await page.evaluate(end => document.getElementById('big').src.endsWith(end), `/${id}-${light}.jpg`)) say(`${engine}: full screen does not begin with the default`);
  await page.click('#close');
  await page.waitForFunction(() => !document.getElementById('show').open && !document.fullscreenElement);
  await page.click('.pick label:has([value=vesper])');
  await shows('vesper');
  if (!page.url().endsWith('#try-vesper')) say(`${engine}: the address does not keep the design`);
  if (await page.textContent('#get') !== 'Download Vesper' || await page.getAttribute('#get', 'href') !== '#vesper') say(`${engine}: the download is of another design`);
  if (!await page.evaluate(() => [...document.querySelectorAll('.screens img')].every(i => i.src.includes('/vesper-')))) say(`${engine}: a screen shows another design`);
  // The left end of the line is all night, the right end all day, by keyboard.
  await page.focus('#at');
  await page.keyboard.press('Home');
  if (await page.evaluate(() => [document.getElementById('glass').style.getPropertyValue('--at'), document.getElementById('at').getAttribute('aria-valuetext')].join()) !== '0%,Night') say(`${engine}: the line does not reach the night`);
  await page.keyboard.press('End');
  if (await page.getAttribute('#at', 'aria-valuetext') !== 'Day') say(`${engine}: the line does not reach the day`);
  await page.focus('#at'); await page.keyboard.press('ArrowLeft');
  if (await page.inputValue('#at') !== '99') say(`${engine}: an arrow key does not move the line`);
  await page.locator('#at').scrollIntoViewIfNeeded();     // a mouse reaches only what is on the screen
  const line = await page.locator('#at').boundingBox();
  await page.mouse.move(line.x + line.width * .99, line.y + line.height / 2); await page.mouse.down();
  await page.mouse.move(line.x + line.width * .3, line.y + line.height / 2, {steps: 5}); await page.mouse.up();
  const drawn = await page.evaluate(() => [parseFloat(document.getElementById('glass').style.getPropertyValue('--at')), +document.getElementById('at').value]);
  if (drawn[0] !== drawn[1] || Math.abs(drawn[0] - 30) > 4) say(`${engine}: the line is dragged to 30 and stands at ${drawn}`);
  await page.click('label:has(#desk)');
  if (await page.locator('.desk:visible').count()) say(`${engine}: the desktop stays`);
  // Full screen means the screen: a dialog itself is refused it. A browser without it fills the window instead.
  const can = await page.evaluate(() => document.fullscreenEnabled);
  await page.click('#full');
  await page.waitForFunction(() => document.getElementById('show').open && document.getElementById('big').naturalWidth === 2560, null, {timeout: 8000}).catch(() => say(`${engine}: the original does not fill the screen`));
  if (can) await page.waitForFunction(() => document.fullscreenElement?.contains(document.getElementById('big')) && document.fullscreenElement.contains(document.getElementById('close')), null, {timeout: 5000}).catch(() => say(`${engine}: the browser is not in full screen`));
  await page.click('#close');
  const ended = why => page.waitForFunction(() => !document.getElementById('show').open && !document.fullscreenElement, null, {timeout: 5000}).catch(() => say(`${engine}: ${why}`));
  await ended('the picture does not close');
  if (await page.evaluate(() => document.activeElement.id) !== 'full') say(`${engine}: the focus does not come back`);
  await page.evaluate(() => { Element.prototype.requestFullscreen = () => Promise.reject(new TypeError('refused')); });
  if (await page.locator('.two a').count() !== 2 * ids.length) return say(`${engine}: a picture of the list is no link`);
  await page.locator('#strata .two a').nth(1).click();
  await page.waitForFunction(() => document.getElementById('show').open && document.getElementById('big').src.endsWith('/strata-dark.jpg') && document.getElementById('big').naturalWidth, null, {timeout: 8000}).catch(() => say(`${engine}: a picture of the list does not open where full screen is refused`));
  await page.keyboard.press('Escape');
  await ended('Escape does not close the picture');
  // The browser tells of a close a moment later. A picture opened in that moment stays.
  const next = await page.evaluate(async () => {
    const show = document.getElementById('show'), links = document.querySelectorAll('.two a');
    links[0].click();
    const told = new Promise(done => show.addEventListener('close', () => setTimeout(done, 50), {once: true}));
    show.close(); links[1].click();
    await told;
    const kept = `${show.open}, ${document.getElementById('big').getAttribute('src') === links[1].href}`;
    show.close();
    return kept;
  });
  if (next !== 'true, true') say(`${engine}: a picture opened right after another is lost: ${next}`);
  await open('try-strata');
  await shows('strata');
  await page.reload();
  await shows('strata');
  // Without a design in the address a reload shows the default again: the pressed tile and the line with it.
  await page.focus('#at'); await page.keyboard.press('Home');
  await page.evaluate(() => history.replaceState(null, '', '/'));
  await page.reload();
  await shows(id);
  const again = await page.evaluate(() => [document.querySelector('input[name=design]:checked').value, document.getElementById('at').value].join());
  if (again !== `${id},50`) say(`${engine}: a reload keeps ${again}`);
  // A design may be named with a number first.
  await page.route(address + '/', async route => { const got = await route.fetch(); await route.fulfill({response: got, body: (await got.text()).replace('value="vesper"', 'value="3d"').replace('"vesper":', '"3d":')}); });
  await open(''); await page.click('.pick label:has([value="3d"])');
  await page.waitForFunction(() => document.getElementById('glass').dataset.shows === '3d', null, {timeout: 8000}).catch(() => say(`${engine}: a design named 3d is not shown`));
  await page.unroute(address + '/');
  await open('try-%3Cimg%3E');
  if (await page.textContent('#title') !== first) say(`${engine}: an unknown design is not ignored`);
  for (const name of ['constructor', 'toString', '__proto__']) {
    await open(`try-${name}`);
    if (await page.textContent('#title') !== first) say(`${engine}: ${name} is taken for a design`);
  }
  // A picture that does not come leaves the old pair with its name, its download and its address, and can be asked again.
  let broken = true;
  await page.route('**/tideglass-dark-1920.jpg', route => broken ? route.abort() : route.continue());
  await open('try-vesper'); await shows('vesper');
  await page.click('.pick label:has([value=tideglass])');
  await page.waitForFunction(() => document.getElementById('line').textContent.startsWith('Tideglass could not be loaded'), null, {timeout: 8000}).catch(() => say(`${engine}: nothing says that a picture did not come`));
  const now = await page.evaluate(() => [document.getElementById('title').textContent, document.getElementById('get').getAttribute('href'), location.hash, document.querySelector('input[name=design]:checked').value, /vesper-light/.test(document.getElementById('day').src), /vesper-dark/.test(document.getElementById('night').src)].join());
  if (now !== 'Vesper,#vesper,#try-vesper,vesper,true,true') say(`${engine}: a picture that did not come leaves ${now}`);
  broken = false;
  await page.click('.pick label:has([value=tideglass])');
  await shows('tideglass');
  // A small screen counts as well.
  await page.route('**/faultline-dark-laptop.jpg', route => route.abort());
  await page.click('.pick label:has([value=faultline])');
  await page.waitForFunction(() => document.getElementById('line').textContent.startsWith('Faultline could not be loaded'), null, {timeout: 8000}).catch(() => say(`${engine}: nothing says that a small picture did not come`));
  if (!await page.evaluate(() => [...document.querySelectorAll('.screens img')].every(i => i.src.includes('/tideglass-')))) say(`${engine}: the screens show two designs`);
  await page.unroute('**/faultline-dark-laptop.jpg');
  // The phone: the tall picture of a design that has one, whole and offered under it, and else the middle of the tablet picture.
  const wide = ids.find(i => !walls[i].light.phone), tall = ids.find(i => walls[i].light.phone);
  const pick = async id => { await page.click(`.pick label:has([value=${id}])`); await shows(id); };
  const phoneShows = async (id, on = page) => {
    const want = ['light', 'dark'].map(m => '/' + (walls[id][m].phone ?? walls[id][m].tablet)), has = !!walls[id].light.phone;
    await on.locator('.pho').first().scrollIntoViewIfNeeded();     // its pictures are lazy: they come when a visitor comes near
    await on.waitForFunction(() => [...document.querySelectorAll('.pho img')].every(i => i.complete && i.naturalWidth), null, {timeout: 8000}).catch(() => say(`${engine}: the phone stays empty for ${id}`));
    const got = await on.evaluate(async () => {
      const images = [...document.querySelectorAll('.pho img')], at = images[0].getBoundingClientRect(), seen = i => i.getClientRects().length > 0;
      return {src: images.map(i => i.getAttribute('src')), size: images.map(i => `${i.naturalWidth} x ${i.naturalHeight}`), cut: Math.max(...images.map(i => Math.abs(i.naturalWidth / i.naturalHeight - at.width / at.height))),
        middle: images.every(i => getComputedStyle(i).objectPosition === '50% 50%'), wide: seen(document.getElementById('wide')), links: [...document.querySelectorAll('#tall a')].filter(seen).map(a => [a.getAttribute('href'), a.download, a.getAttribute('aria-label')]), text: document.getElementById('tall').textContent};
    });
    if (got.src.join() !== want.join()) say(`${engine}: the phone shows ${got.src} for ${id}, not ${want}`);
    if (!got.middle) say(`${engine}: the phone does not show the middle of the picture of ${id}`);
    if (got.wide === has) say(`${engine}: the phone does not say which picture of ${id} it shows`);
    if (!has && got.links.length) say(`${engine}: the phone offers a tall picture of ${id}, which has none`);
    if (!has) return;
    if (got.cut > .003 || got.size.some(s => !got.text.includes(s))) say(`${engine}: the phone does not show the whole picture of ${id}: ${got.size}, ${got.cut}`);
    if (JSON.stringify(got.links) !== JSON.stringify([['light', 'day'], ['dark', 'night']].map(([m, day], n) => [want[n], `${id}-${m}-phone.jpg`, `${walls[id].title} for phones, ${day}`]))) say(`${engine}: the phone offers ${JSON.stringify(got.links)}`);
  };
  for (const id of ids) { await pick(id); await phoneShows(id); }
  // The tiles: in one row up to six, else in two, and on a phone in two. A picture and its name stand whole inside their
  // tile, the window and everything around them that cuts off, and what is seen at their corners has to be that tile.
  const was = page.viewportSize(), tiles = () => page.evaluate(() => {
    const all = document.querySelector('.pick').getBoundingClientRect(), rows = new Map(), cut = [];
    scrollTo({top: scrollY + all.top + all.height / 2 - innerHeight / 2, behavior: 'instant'});
    for (const tile of document.querySelectorAll('.pick label')) {
      const text = document.createRange(), r = tile.getBoundingClientRect(), picture = tile.querySelector('span').getBoundingClientRect();
      text.selectNodeContents(tile.lastChild);
      const name = text.getBoundingClientRect(), points = [picture, name].flatMap(p => [.1, .5, .9].flatMap(x => [.1, .9].map(y => [p.left + p.width * x, p.top + p.height * y])));
      const within = o => [picture, name].every(p => p.left >= o.left - 1 && p.right <= o.right + 1 && p.top >= o.top - 1 && p.bottom <= o.bottom + 1);
      let whole = within(r) && r.left >= 0 && r.right <= innerWidth && tile.scrollWidth <= tile.clientWidth;
      for (let box = tile.parentElement; box !== document.body; box = box.parentElement) whole &&= getComputedStyle(box).overflow === 'visible' || within(box.getBoundingClientRect());
      if (!whole || name.height < 10 || name.top < picture.bottom || r.width < 60 || points.some(p => !tile.contains(document.elementFromPoint(...p)))) cut.push(tile.textContent.trim());
      rows.set(Math.round(r.top), (rows.get(Math.round(r.top)) || 0) + 1);
    }
    return {rows: [...rows.values()], cut};
  });
  for (const width of [390, 1280]) {
    await page.setViewportSize({width, height: 844});
    const {rows, cut} = await tiles(), few = Math.ceil(ids.length / 2), want = width > 800 && ids.length <= 6 ? [ids.length] : [few, ids.length - few];
    if (rows.join() !== want.join() || cut.length) say(`${engine}: at ${width} the tiles stand in rows of ${rows}, not ${want}${cut.length ? ', and these are cut off: ' + cut : ''}`);
    // The measure itself: it has to name the tiles of a page that is spoilt, also where only a narrow edge is lost.
    for (const [what, css, least] of [['the names', '.pick label{height:40px;overflow:hidden}', ids.length], ['the last row', '.pick{height:70px;overflow:hidden}', want.at(-1)],
      ['the left edge', '.pick{overflow:hidden}.pick label{position:relative;left:-3px}', want.length], ['the ends of the names', '.pick label{white-space:nowrap;letter-spacing:20em}', ids.length]]) {
      const spoilt = await page.addStyleTag({content: css});
      if ((await tiles()).cut.length < least) say(`${engine}: at ${width} nobody sees that ${what} of the tiles cannot be seen`);
      await spoilt.evaluate(style => style.remove());
    }
  }
  await page.setViewportSize(was);
  if (tall && wide) {     // in a context of its own, because a browser keeps a picture that it has had
    const own = await browser.newContext({viewport: page.viewportSize(), colorScheme: 'light'}), on = await own.newPage(), at = '**/' + walls[tall].dark.phone;
    const change = async (id, done) => { await on.click(`.pick label:has([value=${id}])`); await on.waitForFunction(done, [id, walls[id].title], {timeout: 8000}); };
    await on.route(at, route => route.abort());
    await on.goto(`${address}/#try-${wide}`, {waitUntil: 'load'});
    await on.waitForFunction(id => document.getElementById('glass').dataset.shows === id, wide, {timeout: 8000});
    await change(tall, ([, title]) => document.getElementById('line').textContent.startsWith(`${title} could not be loaded`)).catch(() => say(`${engine}: nothing says that a tall picture did not come`));
    await phoneShows(wide, on);
    await on.unroute(at);
    await change(tall, ([id]) => document.getElementById('glass').dataset.shows === id).catch(() => say(`${engine}: a tall picture does not come at the second try`));
    await phoneShows(tall, on);
    await own.close();
  }
  if (tall) {
    await pick(tall); await phoneShows(tall);
    const [file] = await Promise.all([page.waitForEvent('download', {timeout: 8000}), page.click('#tall a[data-mode=dark]')]);
    const same = await page.evaluate(async src => [...new Uint8Array(await crypto.subtle.digest('SHA-256', await (await fetch(src)).arrayBuffer()))].map(b => b.toString(16).padStart(2, '0')).join(''), '/' + walls[tall].dark.phone);
    if (file.suggestedFilename() !== `${tall}-dark-phone.jpg` || createHash('sha256').update(readFileSync(await file.path())).digest('hex') !== same) say(`${engine}: the phone gives another file, ${file.suggestedFilename()}`);
    if (wide) { await pick(wide); await phoneShows(wide); }
    await open(`try-${tall}`); await shows(tall); await phoneShows(tall);
  }
  // The first design has no older one behind it, and its own tile asks again.
  broken = true;
  await open('try-tideglass');
  await page.waitForFunction(() => document.getElementById('line').textContent.startsWith('Tideglass could not be loaded'), null, {timeout: 8000}).catch(() => say(`${engine}: nothing says that the first picture did not come`));
  broken = false;
  await page.click('.pick label:has([value=tideglass])');
  await shows('tideglass');
  // An answer that comes late does not take the place of a later choice.
  await open('try-strata'); await shows('strata');
  await page.route('**/vesper-*-1920.jpg', async route => { await new Promise(done => setTimeout(done, 700)); await route.continue(); });
  const late = Promise.all(['light', 'dark'].map(m => page.waitForEvent('requestfinished', {predicate: r => r.url().endsWith(`/vesper-${m}-1920.jpg`), timeout: 9000})));
  await page.click('.pick label:has([value=vesper])'); await page.click('.pick label:has([value=faultline])');
  await shows('faultline'); await late;
  await page.evaluate(() => Promise.all(['light', 'dark'].map(m => Object.assign(new Image(), {src: `/web/vesper-${m}-1920.jpg`}).decode())));
  await page.waitForTimeout(100); await shows('faultline');
  // A design that takes long says so, and its own words come with its pictures. In a context of its own, which has no picture yet.
  const slow = await browser.newContext({viewport: page.viewportSize()}), wait = await slow.newPage(), words = want => wait.waitForFunction(want => document.getElementById('line').textContent === want, want, {timeout: 8000});
  let free; const kept = new Promise(done => { free = done; });
  await wait.route('**/tideglass-*-1920.jpg', async route => { await kept; await route.continue(); });
  await wait.goto(`${address}/#try-strata`, {waitUntil: 'load'});
  await wait.waitForFunction(() => document.getElementById('glass').dataset.shows === 'strata', null, {timeout: 8000});
  await wait.click('.pick label:has([value=tideglass])');
  await words('Tideglass is on its way.').catch(() => say(`${engine}: nothing says that a picture is on its way`));
  free();
  await words(walls.tideglass.line).catch(() => say(`${engine}: a design that took long has not its own words`));
  await slow.close();
  // The newest release, when release.json has one: on a phone each link of it is reached by the Tab key from the link before it, and in sight.
  const links = newest.version ? [newest.archive, newest.sums, `${address}/docs/use/#how-do-i-check-a-download`, newest.address] : [];
  const there = await page.locator('#release a').evaluateAll(all => all.map(a => a.href));
  if (there.join() !== links.join() || await page.locator('#release').count() !== (links.length ? 1 : 0)) say(`${engine}: the page offers the release as ${there.join(', ') || 'nothing'}, and release.json has ${links.join(', ') || 'none'}`);
  else if (links.length) {
    await page.setViewportSize({width: 390, height: 844});
    await page.locator('.whole a').last().focus();
    for (const want of links) {
      await page.keyboard.press('Tab');
      const at = await page.evaluate(() => { const a = document.activeElement, r = a.getBoundingClientRect(); return {href: a.href, seen: r.width > 0 && r.left >= 0 && r.right <= innerWidth && r.top >= 0 && r.bottom <= innerHeight}; });
      if (at.href !== want || !at.seen) say(`${engine}: a link of the release, ${want}: the Tab key came to ${at.href}, ${at.seen ? 'in sight' : 'not in sight'}`);
    }
    if (await page.evaluate(() => document.documentElement.scrollWidth > innerWidth)) say(`${engine}: the release makes the page wider than a phone`);
  }
  await page.close();
  // A phone: everything by touch, and the menu and the theme of the family header with it. Firefox has no phone to act as.
  const phone = await browser.newContext({viewport: {width: 390, height: 844}, hasTouch: true, isMobile: engine !== 'firefox', colorScheme: 'light'});
  const small = await phone.newPage();
  small.on('pageerror', e => say(`${engine}, touch: ${e.message}`));
  await small.goto(address, {waitUntil: 'load'});
  await small.tap('.pick label:has([value=vesper])');
  await small.waitForFunction(() => document.getElementById('glass').dataset.shows === 'vesper', null, {timeout: 8000}).catch(() => say(`${engine}: a touch does not choose a design`));
  const held = await small.locator('#at').boundingBox();
  await small.touchscreen.tap(held.x + held.width * .2, held.y + held.height / 2);
  if (Math.abs(await small.inputValue('#at') - 20) > 5) say(`${engine}: a touch does not move the line`);
  await small.tap('label:has(#desk)');
  if (await small.locator('.desk:visible').count()) say(`${engine}: a touch does not take the desktop away`);
  await small.tap('#full');
  await small.waitForFunction(() => document.getElementById('show').open, null, {timeout: 5000}).catch(() => say(`${engine}: a touch does not open the picture`));
  await small.tap('#close');
  await small.waitForFunction(() => !document.getElementById('show').open, null, {timeout: 5000}).catch(() => say(`${engine}: a touch does not close the picture`));
  // The family header by keyboard: what each control is called, what it says, and where the focus stays.
  const says = () => small.evaluate(() => { const e = document.activeElement; return [e.id, e.getAttribute('aria-label') || e.textContent.trim(), e.getAttribute('aria-expanded')].join(); });
  await small.focus('#menu'); await small.keyboard.press('Enter');
  const opened = await says();
  if (!/^menu,.+,true$/.test(opened) || !await small.locator('#tools a').first().isVisible()) say(`${engine}: the menu opens as ${opened}`);
  await small.focus('#theme'); await small.keyboard.press('Enter');
  const turned = await says();
  if (!/^theme,.+,$/.test(turned) || await small.evaluate(() => document.documentElement.dataset.theme) !== 'dark') say(`${engine}: light and dark turn as ${turned}`);
  await small.focus('#menu'); await small.keyboard.press('Enter');
  if (!/^menu,.+,false$/.test(await says())) say(`${engine}: the menu does not close`);
  await small.goto(address + '/docs/use/', {waitUntil: 'load'});
  if (await small.evaluate(() => document.documentElement.dataset.theme) !== 'dark') say(`${engine}: a guide forgets the dark`);
  await phone.close();
  // Without scripts every picture and every download is a link, and nothing is offered that cannot work.
  const plain = await browser.newContext({javaScriptEnabled: false});
  const still = await plain.newPage();
  await still.goto(address, {waitUntil: 'load'});
  if (await still.locator('.sizes a[download]:visible').count() !== ids.flatMap(i => [walls[i].light, walls[i].dark]).flatMap(Object.keys).filter(size => size !== '640').length || await still.locator('.two a[href$=".jpg"]:visible').count() !== 2 * ids.length) say(`${engine}: a download is missing without scripts`);
  // The files that change with the day: each is a link of its own design, named with its system and size, at both widths and in both lights, by keyboard.
  const given = newest.packs ?? {}, systems = {windows: 'Windows', mac: 'Mac', gnome: 'GNOME'};
  for (const [width, colorScheme] of [[390, 'light'], [390, 'dark'], [1280, 'light'], [1280, 'dark']]) {
    const small = await browser.newContext({javaScriptEnabled: false, viewport: {width, height: 900}, colorScheme}), page = await small.newPage();
    await page.goto(address, {waitUntil: 'load'});
    const rows = await page.locator('.packs').count(), where = `${engine}: at ${width}, ${colorScheme}`;
    if (Object.keys(given).length && rows !== ids.filter(i => given[i]).length) say(`${where}, ${rows} designs offer a file that changes with the day`);
    for (const id of ids) {
      const links = page.locator(`#${id} .packs > a`), count = await links.count(), help = count ? await page.locator(`#${id} .packs span a`).getAttribute('aria-label') : null;
      if (count && help !== `How it works, ${walls[id].title}`) say(`${where}, the help of ${id} is called "${help}"`);
      if (count && count !== 3) say(`${where}, ${id} offers ${count} systems`);
      for (let n = 0; n < count; n++) {
        const link = links.nth(n), kind = Object.keys(systems)[n];
        await link.focus();
        const has = await link.evaluate(a => { const b = a.getBoundingClientRect(), on = document.elementFromPoint((b.left + b.right) / 2, (b.top + b.bottom) / 2); return {href: a.href, name: a.getAttribute('aria-label'), text: a.innerText.replace(/\s+/g, ' ').trim(), high: b.height, inside: b.left >= 0 && b.right <= innerWidth, seen: a.contains(on), line: getComputedStyle(a).outlineStyle !== 'none' && document.activeElement === a}; });
        const size = has.text.match(/^(\S+) (\d+ MB)$/), real = given[id] && `${(given[id][kind].size / 1e6).toFixed(0)} MB`;
        if (real && size?.[2] !== real) say(`${where}, ${id} for ${kind} says "${has.text}", and the file has ${real}`);
        await (n ? links.nth(n - 1) : page.locator(`#${id} .packs span a`)).focus();
        await page.keyboard.press('Tab');
        if (!await link.evaluate(a => a === document.activeElement)) say(`${where}, ${id} for ${kind} is not the next stop of the keyboard`);
        if (size?.[1] !== systems[kind] || has.name !== `${walls[id].title} for ${systems[kind]}, day and night in one file, ${size[2]}`) say(`${where}, ${id} for ${kind} is called "${has.text}" and "${has.name}"`);
        if (!has.href.includes(`/impossible-wallpapers-${id}-${kind}-`) || given[id] && has.href !== given[id][kind].address) say(`${where}, ${id} for ${kind} leads to ${has.href}`);
        if (has.high < 32 || !has.inside || !has.seen || !has.line) say(`${where}, ${id} for ${kind} cannot be reached: ${JSON.stringify(has)}`);
      }
    }
    await small.close();
  }
  // Used by keyboard and by touch: the file that is asked for is the one of the link, and the help is there.
  if (Object.keys(given).length || await still.locator('.packs').count()) {
    for (const how of ['key', 'touch']) {
      const hand = await browser.newContext({javaScriptEnabled: false, hasTouch: true, viewport: {width: 390, height: 900}}), page = await hand.newPage();
      const asked = [];
      await page.route('https://github.com/**', route => { asked.push(route.request().url()); return route.fulfill({status: 200, headers: {'content-type': 'application/octet-stream', 'content-disposition': 'attachment; filename="a.zip"'}, body: 'a'}); });
      await page.goto(address, {waitUntil: 'load'});
      const stays = page.url(), own = await page.evaluate(() => [...document.querySelectorAll('.packs')].map(p => p.closest('.design').id));
      const press = async link => { if (how === 'touch') await link.tap(); else { await link.focus(); await page.keyboard.press('Enter'); } };
      for (const id of own) for (let n = 0; n < 3; n++) {
        const link = page.locator(`#${id} .packs > a`).nth(n), href = await link.getAttribute('href'), got = (engine === 'webkit' ? (async () => { for (let i = 0; i < 100 && asked.at(-1) !== href; i++) await page.waitForTimeout(50); return true; })() : page.waitForEvent('download', {timeout: 5000})).catch(() => null);     // WebKit makes no download of an answer that a test gives
        await press(link);
        if (!await got || asked.at(-1) !== href || page.url() !== stays) say(`${engine}: by ${how}, ${href} is not what is loaded (${asked.at(-1)}, on ${page.url()})`);
      }
      const help = page.locator('.packs span a').first();
      if (await help.textContent() !== 'how it works') say(`${engine}: the help is called ${await help.textContent()}`);
      await Promise.all([page.waitForURL('**/docs/use/#*', {timeout: 5000}).catch(() => {}), press(help)]);
      const at = await page.evaluate(() => document.querySelector(':target')?.textContent.trim() ?? '');
      if (!at.startsWith('How do I change it with the time of day?')) say(`${engine}: by ${how}, the help leads to ${page.url()} "${at.slice(0, 60)}"`);
      await hand.close();
    }
  }
  const idle = await still.locator('main button:visible, main input:visible').count();
  if (idle) say(`${engine}: ${idle} controls do nothing without scripts`);
  for (const path of ['/', '/docs/', '/docs/use/', '/docs/designs/', '/docs/sizes/', '/docs/quality/', '/404.html']) {
    await still.goto(address + path, {waitUntil: 'load'});
    const there = await still.evaluate(() => [!!document.querySelector('h1')?.offsetHeight, [...document.querySelectorAll('header a')].filter(a => a.offsetHeight).length > 2, [...document.querySelectorAll('header button')].filter(b => b.offsetHeight).length].join());
    if (there !== 'true,true,0') say(`${engine}: ${path} without scripts has ${there}`);
  }
  await plain.close();
}
