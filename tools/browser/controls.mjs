// Every control of the first page by mouse, keyboard and touch, with full screen allowed and refused: what design/SPEC.md
// promises, what is seen, and where the focus stands afterwards. say(text) gets each difference. With note(row) every row is
// told. A step that needs one input only is in
// product.mjs; whatever a visitor can do in three ways belongs here.
export async function controls({browser, engine, address, say, note}) {
  for (const how of ['mouse', 'keyboard', 'touch']) for (const refused of [false, true]) {
    const wide = how !== 'touch';
    let context, page;
    // A new visitor for each scenario, so that no picture is in the browser already. before(page) may hold answers back.
    const enter = async (chosen = '', before, part = '') => {
      await context?.close();
      context = await browser.newContext({viewport: wide ? {width: 1280, height: 900} : {width: 390, height: 844}, hasTouch: !wide, isMobile: !wide && engine !== 'firefox', colorScheme: refused ? 'dark' : 'light', reducedMotion: 'reduce'});
      page = await context.newPage();
      page.on('pageerror', e => say(`${engine}, ${how}: ${e.message}`));
      if (refused) await page.addInitScript(() => { Element.prototype.requestFullscreen = () => Promise.reject(new TypeError('refused')); });
      await before?.(page);
      if (chosen) await page.addInitScript(id => { if (!history.state) history.replaceState({design: id}, ''); }, chosen);     // as after a choice and a reload
      await page.goto(`${address}/${part}`, {waitUntil: 'load'});
    };
    const press = async (box, field = box) => {
      if (how === 'mouse') return box.click();
      if (how === 'touch') return box.tap();
      await field.focus();
      await page.keyboard.press(await field.evaluate(e => e.tagName === 'INPUT') ? 'Space' : 'Enter');
    };
    const focus = () => page.evaluate(() => { const e = document.activeElement; return !e || e === document.body ? 'page' : e.id || e.value || e.getAttribute('aria-label'); });
    let last = 'the start';
    const step = async (what, want, seen, at) => {
      last = what;
      const now = await focus();
      note?.({engine, how, refused, what, want, seen, focus: now});
      if (seen !== want) say(`${engine}, ${what} by ${how}: ${seen}, not ${want}`);
      if (at && now !== at) say(`${engine}, ${what} by ${how}: the focus is on ${now}, not on ${at}`);
    };
    const until = (test, value) => page.waitForFunction(test, value, {timeout: 8000}).catch(() => say(`${engine}, ${how}: waited in vain after ${last} for ${test}`));
    const shown = id => until(want => document.getElementById('glass').dataset.shows === want, id);
    const told = () => page.evaluate(() => [document.getElementById('glass').dataset.shows, document.getElementById('title').textContent, document.getElementById('get').getAttribute('href'), history.state?.design ?? 'nothing kept', [...document.querySelectorAll('.screens img')].every(i => i.src.includes(`/${document.getElementById('glass').dataset.shows}-`)) ? 'four screens' : 'a mixture'].join(', '));
    const tile = id => [page.locator(`.pick label:has([value="${id}"])`), page.locator(`.pick [value="${id}"]`)];
    await enter();
    const first = await page.getAttribute('input[name=design][checked]', 'value');
    await shown(first);
    const title = await page.textContent('#title');

    // The picture of the desktop, over the screen.
    const see = async (name, opener, file, id, gone) => {
      await press(opener);
      await until(gone => document.getElementById('show').open && document.getElementById('big').complete && !document.getElementById('big').naturalWidth === gone, !!gone);
      const full = !refused && await page.evaluate(() => document.fullscreenEnabled);
      if (full) await until(() => document.fullscreenElement);
      const over = () => page.evaluate(() => { const b = document.getElementById('big'), r = b.getBoundingClientRect(); return [b.isConnected && b.getAttribute('src') ? new URL(b.src).pathname : 'nothing', b.complete && b.naturalWidth ? 'drawn' : `not drawn, named ${b.alt}`, document.fullscreenElement ? 'full screen' : r.width >= innerWidth - 1 || r.height >= innerHeight - 1 ? 'full window' : 'small'].join(', '); });
      await step(`${name}, open`, `${file}, ${gone ? `not drawn, named ${gone}` : 'drawn'}, ${full ? 'full screen' : 'full window'}`, await over(), 'close');
      if (refused && how === 'keyboard') await page.keyboard.press('Escape'); else await press(page.locator('#close'));
      await until(() => !document.getElementById('show').open && !document.fullscreenElement);
      await step(`${name}, close`, 'closed', await page.evaluate(() => document.getElementById('show').open || document.fullscreenElement ? 'open' : 'closed'), id);
    };
    const master = mode => page.evaluate(([id, mode]) => '/' + JSON.parse(document.getElementById('walls').textContent)[id][mode].master, [first, mode]);
    await see('full, the line in the middle', page.locator('#full'), await master(await page.getAttribute('#glass', 'data-mode')), 'full');

    // The line, at the night and at the day, and the button for the picture that has more room.
    const line = page.locator('#at');
    for (const [mode, key, part] of [['dark', 'Home', .2], ['light', 'End', .8]]) {
      await line.scrollIntoViewIfNeeded();
      const box = await line.boundingBox(), x = box.x + box.width * part, y = box.y + box.height / 2;
      if (how === 'mouse') await page.mouse.click(x, y); else if (how === 'touch') await page.touchscreen.tap(x, y); else { await line.focus(); await page.keyboard.press(key); }
      const name = mode === 'dark' ? 'the line at the night' : 'the line at the day';
      await step(name, 'moved, and the picture with it', await page.evaluate(want => { const v = +document.getElementById('at').value; return Math.abs(v - want) < 6 && parseFloat(document.getElementById('glass').style.getPropertyValue('--at')) === v ? 'moved, and the picture with it' : `at ${v}`; }, how === 'keyboard' ? (key === 'Home' ? 0 : 100) : part * 100));
      await see(`full, ${name}`, page.locator('#full'), await master(mode), 'full');
    }

    // The desktop, off and on.
    for (const want of ['hidden', 'shown']) {
      await press(page.locator('label:has(#desk)'), page.locator('#desk'));
      await step('the desktop', want, await page.locator('.desk:visible').count() ? 'shown' : 'hidden', 'desk');
    }

    // A design, one whose picture fails, and the same one again. Then its download, the address of a trial, and back.
    const all = (title, id) => `${id}, ${title}, /${id}/#take, ${id}, four screens`;
    await press(...tile('vesper')); await shown('vesper');
    await step('a design', all('Vesper', 'vesper'), await told(), 'vesper');
    let broken = true;
    await page.route('**/tideglass-dark-1920.jpg', route => broken ? route.abort() : route.continue());
    await press(...tile('tideglass'));
    await until(() => document.getElementById('line').textContent.includes('could not be loaded'));
    await step('a design whose picture fails', all('Vesper', 'vesper'), await told(), 'tideglass');
    broken = false;
    await press(...tile('tideglass')); await shown('tideglass');
    await step('the same design again', all('Tideglass', 'tideglass'), await told(), 'tideglass');
    await press(page.locator('#get'));
    await page.waitForURL('**/tideglass/#take', {timeout: 8000}).catch(() => {});
    const where = () => page.evaluate(() => { const r = document.querySelector(':target')?.getBoundingClientRect(); return `${location.pathname}${location.hash}, ${r && r.top < innerHeight && r.bottom > 0 ? 'in sight' : 'out of sight'}`; });
    await step('the download button', '/tideglass/#take, in sight', await where());
    await page.goBack(); await shown('tideglass');
    await step('back to the first page', all('Tideglass', 'tideglass'), await told());
    // The way through the pages: a card, the neighbour, and the clock.
    await press(page.locator('#strata a')); await page.waitForURL('**/strata/', {timeout: 8000}).catch(() => {});
    await step('a design of the list', '/strata/, out of sight', await where());
    await press(page.locator('.near [rel=next]')); await page.waitForURL('**/aurora/', {timeout: 8000}).catch(() => {});
    await step('the next design', '/aurora/, out of sight', await where());
    const clock = () => page.locator('.clock:visible').count();
    for (const want of [6, 0]) { await press(page.locator('#clock')); await step('the clock', `${want} seen`, `${await clock()} seen`, 'clock'); }

    if (refused && !note) { await context.close(); continue; }     // the rest is the same with full screen refused

    // A picture that does not come over the screen: its name stands there, and it can be closed.
    await enter('', page => page.route('**/wallpapers/*', route => route.abort())); await shown(first);
    const at = await page.getAttribute('#glass', 'data-mode');
    await see('a picture that does not come', page.locator('#full'), await master(at), 'full', `${title}, ${at === 'light' ? 'day' : 'night'}`);

    // Two choices while the pictures are on their way, answered in either order. The answers wait for go().
    for (const [order, one, two] of [['first', 'vesper', 'faultline'], ['last', 'faultline', 'vesper']]) {
      const go = {}, over = {};
      await enter('strata', async page => { for (const id of ['vesper', 'faultline']) { const wait = new Promise(done => { go[id] = done; }); await page.route(`**/${id}-dark-1920.jpg`, async route => { await wait; await route.continue(); }); } });
      await shown('strata');
      for (const id of ['vesper', 'faultline']) { over[id] = page.waitForEvent('requestfinished', {predicate: r => r.url().endsWith(`/${id}-dark-1920.jpg`), timeout: 8000}).catch(() => say(`${engine}, ${how}: ${id} was not asked for`)); await press(...tile(id)); }
      await step('two choices, nothing came yet', 'strata, Faultline, /faultline/#take, faultline, four screens', await told(), 'faultline');
      go[one](); await over[one];
      if (one === 'faultline') await shown('faultline'); else await page.waitForTimeout(200);
      await step(`two choices, the ${order === 'first' ? 'first' : 'second'} comes`, one === 'faultline' ? all('Faultline', 'faultline') : 'strata, Faultline, /faultline/#take, faultline, four screens', await told(), 'faultline');
      go[two](); await over[two];
      if (two === 'faultline') await shown('faultline'); else await page.waitForTimeout(200);
      await step(`two choices, then the ${order === 'first' ? 'second' : 'first'}`, all('Faultline', 'faultline'), await told(), 'faultline');
    }

    // The picture of a small screen fails, and the first design of all does, and is asked for again on its own tile.
    const said = () => page.textContent('#line'), sorry = title => `${title} could not be loaded. Choose it again to retry.`;
    await enter('strata', page => page.route('**/faultline-dark-laptop.jpg', route => route.abort())); await shown('strata');
    await press(...tile('faultline')); await until(() => document.getElementById('line').textContent.includes('could not be loaded'));
    await step('the picture of a small screen fails', `${all('Strata', 'strata')}, ${sorry('Faultline')}`, `${await told()}, ${await said()}`, 'faultline');
    broken = true;
    await enter('tideglass', page => page.route('**/tideglass-dark-1920.jpg', route => broken ? route.abort() : route.continue()));
    await until(() => document.getElementById('line').textContent.includes('could not be loaded'));
    await step('the first design of all fails', sorry('Tideglass'), await said());
    broken = false;
    await press(...tile('tideglass')); await shown('tideglass');
    await step('its own tile again', all('Tideglass', 'tideglass'), await told(), 'tideglass');

    // Names that every object has, and one that is no name, are no designs.
    for (const name of ['constructor', 'toString', '__proto__', '%3Cimg%3E']) {
      await enter(decodeURIComponent(name), undefined, `#try-${name}`); await shown(first);
      await step(`the address #try-${name}`, `${first}, ${title}, /${first}/#take, ${decodeURIComponent(name)}, four screens`, await told());
    }
    await context.close();
  }
}
