/* What only this website does: a design is chosen, the line moves, the address keeps it, and it fills the screen. */
export default async function ({browser, engine, address, say}) {
  const page = await browser.newPage({viewport: {width: 1280, height: 900}});
  page.on('pageerror', e => say(`${engine}: ${e.message}`));
  await page.goto(address, {waitUntil: 'load'});
  const first = await page.textContent('#title');
  // Another part after # alone would not load the page again, so an empty page comes between.
  const open = async part => { await page.goto('about:blank'); await page.goto(`${address}/#${part}`, {waitUntil: 'load'}); };
  const shows = id => page.waitForFunction(want => document.getElementById('glass').dataset.shows === want && document.getElementById('day').currentSrc.includes(`/${want}-light-`) && document.getElementById('night').currentSrc.includes(`/${want}-dark-`) && ['day', 'night'].every(i => document.getElementById(i).naturalWidth === 1920), id, {timeout: 8000}).catch(() => say(`${engine}: ${id} is not shown`));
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
  await page.locator('#strata .two a').nth(1).click();
  await page.waitForFunction(() => document.getElementById('show').open && document.getElementById('big').src.endsWith('/strata-dark.jpg') && document.getElementById('big').naturalWidth, null, {timeout: 8000}).catch(() => say(`${engine}: a picture of the list does not open where full screen is refused`));
  await page.keyboard.press('Escape');
  await ended('Escape does not close the picture');
  await open('try-strata');
  await shows('strata');
  await page.reload();
  await shows('strata');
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
  await page.close();
  // A phone: everything by touch, and the menu and the theme of the family header with it. Firefox has no phone to act as.
  const phone = await browser.newContext({viewport: {width: 390, height: 844}, hasTouch: true, isMobile: engine !== 'firefox', colorScheme: 'light'});
  const small = await phone.newPage();
  small.on('pageerror', e => say(`${engine}, touch: ${e.message}`));
  await small.goto(address, {waitUntil: 'load'});
  await small.tap('.pick label:has([value=vesper])');
  await small.waitForFunction(() => document.getElementById('glass').dataset.shows === 'vesper', null, {timeout: 8000}).catch(() => say(`${engine}: a touch does not choose a design`));
  await small.tap('#full');
  await small.waitForFunction(() => document.getElementById('show').open, null, {timeout: 5000}).catch(() => say(`${engine}: a touch does not open the picture`));
  await small.tap('#close');
  await small.waitForFunction(() => !document.getElementById('show').open, null, {timeout: 5000}).catch(() => say(`${engine}: a touch does not close the picture`));
  await phone.close();
  // Without scripts every picture and every download is a link, and nothing is offered that cannot work.
  const plain = await browser.newContext({javaScriptEnabled: false});
  const still = await plain.newPage();
  await still.goto(address, {waitUntil: 'load'});
  if (await still.locator('.sizes a[download]:visible').count() !== 40 || await still.locator('.two a[href$=".jpg"]:visible').count() !== 10) say(`${engine}: a download is missing without scripts`);
  const idle = await still.locator('main button:visible, main input:visible').count();
  if (idle) say(`${engine}: ${idle} controls do nothing without scripts`);
  await plain.close();
}
