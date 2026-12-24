// Every control of the first page by mouse, keyboard and touch, with full screen allowed and refused: what design/SPEC.md
// promises, what is seen, and where the focus stands afterwards. say(text) gets each difference. With note(row) every row is
// told, and every picture of the list is opened instead of the first and the last.
export async function controls({browser, engine, address, say, note}) {
  for (const how of ['mouse', 'keyboard', 'touch']) for (const refused of [false, true]) {
    const wide = how !== 'touch';
    const context = await browser.newContext({viewport: wide ? {width: 1280, height: 900} : {width: 390, height: 844}, hasTouch: !wide, isMobile: !wide && engine !== 'firefox', colorScheme: refused ? 'dark' : 'light', reducedMotion: 'reduce'});
    const page = await context.newPage();
    page.on('pageerror', e => say(`${engine}, ${how}: ${e.message}`));
    if (refused) await page.addInitScript(() => { Element.prototype.requestFullscreen = () => Promise.reject(new TypeError('refused')); });
    const press = async (box, field = box) => {
      if (how === 'mouse') return box.click();
      if (how === 'touch') return box.tap();
      await field.focus();
      await page.keyboard.press(await field.evaluate(e => e.tagName === 'INPUT') ? 'Space' : 'Enter');
    };
    const focus = () => page.evaluate(() => { const e = document.activeElement; return !e || e === document.body ? 'page' : e.id || e.value || e.getAttribute('aria-label'); });
    const step = async (what, want, seen, at) => {
      const now = await focus();
      note?.({engine, how, refused, what, want, seen, focus: now});
      if (seen !== want) say(`${engine}, ${what} by ${how}: ${seen}, not ${want}`);
      if (at && now !== at) say(`${engine}, ${what} by ${how}: the focus is on ${now}, not on ${at}`);
    };
    const until = (test, value) => page.waitForFunction(test, value, {timeout: 8000}).catch(() => {});
    const shown = id => until(want => document.getElementById('glass').dataset.shows === want, id);
    const told = () => page.evaluate(() => [document.getElementById('glass').dataset.shows, document.getElementById('title').textContent, document.getElementById('get').getAttribute('href'), location.hash || 'no part', [...document.querySelectorAll('.screens img')].every(i => i.src.includes(`/${document.getElementById('glass').dataset.shows}-`)) ? 'four screens' : 'a mixture'].join(', '));
    const tile = id => [page.locator(`.pick label:has([value="${id}"])`), page.locator(`.pick [value="${id}"]`)];
    await page.goto(address, {waitUntil: 'load'});
    const first = await page.getAttribute('input[name=design][checked]', 'value');
    await shown(first);

    // Every picture that opens over the screen: the one on the desktop, and both of each design.
    const pictures = await page.locator('.two a').all();
    const openers = [page.locator('#full'), ...note ? pictures : [pictures[0], pictures.at(-1)]];
    for (const opener of openers) {
      const [name, end] = await opener.evaluate(e => [e.id || e.getAttribute('aria-label'), e.id ? '' : new URL(e.href).pathname]);
      const file = end || await page.evaluate(id => '/' + JSON.parse(document.getElementById('walls').textContent)[id][document.getElementById('glass').dataset.mode].master, first);
      await press(opener);
      await until(() => document.getElementById('show').open && document.getElementById('big').naturalWidth);
      const full = !refused && await page.evaluate(() => document.fullscreenEnabled);
      if (full) await until(() => document.fullscreenElement);
      const over = () => page.evaluate(() => { const b = document.getElementById('big'), r = b.getBoundingClientRect(); return [b.isConnected && b.getAttribute('src') ? new URL(b.src).pathname : 'nothing', document.fullscreenElement ? 'full screen' : r.width >= innerWidth - 1 || r.height >= innerHeight - 1 ? 'full window' : 'small'].join(', '); });
      await step(`${name}, open`, `${file}, ${full ? 'full screen' : 'full window'}`, await over(), 'close');
      if (refused && how === 'keyboard') await page.keyboard.press('Escape'); else await press(page.locator('#close'));
      await until(() => !document.getElementById('show').open && !document.fullscreenElement);
      await step(`${name}, close`, 'closed', await page.evaluate(() => document.getElementById('show').open || document.fullscreenElement ? 'open' : 'closed'), name);
    }

    // The line.
    const line = page.locator('#at');
    await line.scrollIntoViewIfNeeded();
    const box = await line.boundingBox(), x = box.x + box.width * .2, y = box.y + box.height / 2;
    if (how === 'mouse') await page.mouse.click(x, y); else if (how === 'touch') await page.touchscreen.tap(x, y); else { await line.focus(); await page.keyboard.press('Home'); }
    await step('the line', 'moved, and the picture with it', await page.evaluate(want => { const v = +document.getElementById('at').value; return Math.abs(v - want) < 6 && parseFloat(document.getElementById('glass').style.getPropertyValue('--at')) === v ? 'moved, and the picture with it' : `at ${v}`; }, how === 'keyboard' ? 0 : 20));

    // The desktop, off and on.
    for (const want of ['hidden', 'shown']) {
      await press(page.locator('label:has(#desk)'), page.locator('#desk'));
      await step('the desktop', want, await page.locator('.desk:visible').count() ? 'shown' : 'hidden', 'desk');
    }

    // A design, one whose picture fails, and the same one again. Then its download, the address of a trial, and back.
    const all = (title, id) => `${id}, ${title}, #${id}, #try-${id}, four screens`;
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
    await until(() => location.hash === '#tideglass');
    const card = () => page.evaluate(() => { const r = document.getElementById(location.hash.slice(1))?.getBoundingClientRect(); return `${location.hash}, ${r && r.top < innerHeight && r.bottom > 0 ? 'in sight' : 'out of sight'}, ${document.getElementById('glass').dataset.shows} on the desktop`; });
    await step('the download button', '#tideglass, in sight, tideglass on the desktop', await card());
    await page.evaluate(() => { location.hash = '#try-strata'; }); await shown('strata');
    await step('the address of a trial', all('Strata', 'strata'), await told());
    await page.goBack(); await until(() => location.hash === '#tideglass');
    await step('back to a download', '#tideglass, in sight, strata on the desktop', await card());
    await page.goto('about:blank'); await page.goto(`${address}/#faultline`, {waitUntil: 'load'}); await shown(first);
    await step('the address of a download', `#faultline, in sight, ${first} on the desktop`, await card());
    await context.close();
  }
}
