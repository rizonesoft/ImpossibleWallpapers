/* What only this website does: a design is chosen, the line moves, the address keeps it, and it fills the screen. */
export default async function ({browser, engine, address, say}) {
  const page = await browser.newPage({viewport: {width: 1280, height: 900}});
  page.on('pageerror', e => say(`${engine}: ${e.message}`));
  await page.goto(address, {waitUntil: 'load'});
  const shows = id => page.waitForFunction(want => document.getElementById('glass').dataset.shows === want && document.getElementById('day').currentSrc.includes(`/${want}-light-`) && document.getElementById('night').currentSrc.includes(`/${want}-dark-`), id, {timeout: 8000}).catch(() => say(`${engine}: ${id} is not shown`));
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
  await page.click('label:has(#desk)');
  if (await page.locator('.desk:visible').count()) say(`${engine}: the desktop stays`);
  await page.click('#full');
  await page.waitForFunction(() => document.getElementById('show').open && document.getElementById('big').naturalWidth === 2560, null, {timeout: 8000}).catch(() => say(`${engine}: the original does not fill the screen`));
  await page.click('#close');
  if (await page.evaluate(() => document.getElementById('show').open)) say(`${engine}: the picture does not close`);
  await page.goto(address + '/#try-strata', {waitUntil: 'load'}); await page.reload();
  await shows('strata');
  await page.goto(address + '/#try-%3Cimg%3E'); await page.reload();
  if (await page.textContent('#title') !== 'Silk') say(`${engine}: an unknown design is not ignored`);
  await page.close();
}
