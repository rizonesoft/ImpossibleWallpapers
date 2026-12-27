/* The shared browser check on the website of this repository, with something wrong in it: python3 tools/website.py --out build/site, then
   ENGINES=chromium,firefox,webkit node --test tests/browser.test.mjs. SITE names another folder. */
import assert from 'node:assert/strict';
import {execFileSync, spawn} from 'node:child_process';
import {copyFileSync, cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {dirname, join, resolve} from 'node:path';
import {after, test} from 'node:test';
import {clocks} from '../tools/browser/design.mjs';
import {fileURLToPath, pathToFileURL} from 'node:url';

const kit = resolve(dirname(fileURLToPath(import.meta.url)), '../tools/common/browser'), built = resolve(process.env.SITE || join(kit, '../../../build/site'));
const names = (process.env.ENGINES || 'chromium').split(','), root = mkdtempSync(join(tmpdir(), 'site-')), site = join(root, 'build/site'), at = join(root, 'tools/common/browser');
after(() => rmSync(root, {recursive: true, force: true}));
for (const folder of [at, join(root, 'tools/browser')]) mkdirSync(folder, {recursive: true});
for (const file of ['check.mjs', 'serve.mjs', 'package.json']) copyFileSync(join(kit, file), join(at, file));
symlinkSync(join(kit, 'node_modules'), join(at, 'node_modules'));
cpSync(built, site, {recursive: true});
// The first page, the page of a design and the one for a lost address are enough: the check of the website looks at every kind.
const list = JSON.parse(readFileSync(join(site, 'site.json'))), page = Object.keys(list.files).find(p => /^[a-z]+[/]index[.]html$/.test(p) && p !== 'docs/index.html' && readFileSync(join(site, p), 'utf8').includes('loading="lazy"'));
writeFileSync(join(site, 'site.json'), JSON.stringify({...list, files: Object.fromEntries(['index.html', page, '404.html'].map(p => [p, list.files[p]]))}));

// A check ends with everything it started, at the limit and when this test ends early. Each browser is a group of its own, so the tree is walked, as in the test of the kit.
const running = new Set(), stop = top => {
  const pairs = execFileSync('ps', ['-Ao', 'pid=,ppid='], {encoding: 'utf8'}).trim().split('\n').map(line => line.trim().split(/ +/).map(Number)), tree = [top];
  for (const one of tree) tree.push(...pairs.filter(([, parent]) => parent === one).map(([pid]) => pid));
  for (const pid of tree) try { process.kill(pid, 'SIGKILL'); } catch { /* it has ended */ }
};
process.on('exit', () => running.forEach(stop));
for (const [signal, code] of [['SIGINT', 130], ['SIGTERM', 143]]) process.on(signal, () => process.exit(code));
const check = product => new Promise(done => {
  writeFileSync(join(root, 'tools/browser/product.mjs'), product);
  const run = spawn(process.execPath, [join(at, 'check.mjs'), site], {env: {...process.env, ENGINES: names.join(','), TRACES: traces}, stdio: ['ignore', 'pipe', 'pipe']}), said = {out: '', err: ''}, clock = setTimeout(() => stop(run.pid), 900000);
  running.add(run.pid);
  for (const [name, stream] of [['out', run.stdout], ['err', run.stderr]]) stream.setEncoding('utf8').on('data', text => { said[name] += text; });
  run.on('close', status => { clearTimeout(clock); running.delete(run.pid); done({status, ...said}); });
});
// As many traces as the workflow keeps in the step that checks what will be published.
const traces = /^ +TRACES: (\d+)(?: +#.*)?\n +run: node tools[/]common[/]browser[/]check[.]mjs build[/]site --all$/m.exec(readFileSync(join(kit, '../../../.github/workflows/pages.yml'), 'utf8'))[1];
const trace = (name, n = 1) => join(root, `build/trace-${name}-${n}.zip`);
const holds = (name, step, n) => execFileSync('python3', ['-I', '-c', 'import sys, zipfile; z = zipfile.ZipFile(sys.argv[1]); assert z.testzip() is None; sys.stdout.buffer.write(b"".join(z.read(n) for n in z.namelist() if n.endswith((".trace", ".network"))))', trace(name, n)], {maxBuffer: 1 << 28}).includes(step);

test('the website as it is passes, with two pages at a time, and leaves no trace', async () => {
  const {status, err} = await check('export default async ({most, say, browser}) => { const page = await browser.newPage(); if (most !== 2) say(`${most} at once`); await page.close(); };');
  assert.equal(err, ''); assert.equal(status, 0);
  for (const name of names) assert.ok(!existsSync(trace(name)));
});

test('seven faults in seven windows are each named with their place, and each has its own trace', async () => {
  const planted = [390, 820, 1280, 1440, 1600, 1920, 2560].map((width, n) => [width, n % 2 ? 'light' : 'dark', `step number ${n + 1}`]);
  const {status, out, err} = await check(`export default async ({browser, engine, address, say}) => {
    for (const [width, colorScheme, step] of ${JSON.stringify(planted)}) {
      const context = await browser.newContext({viewport: {width, height: 800}, colorScheme}), page = await context.newPage();
      await page.goto(address + '/${dirname(page)}/'); await page.evaluate(step => step, step); say(engine + ': planted in ' + step, context);
      if (width === 390) { await page.goto(address + '/'); await page.evaluate(step => step, 'on a second page'); say(engine + ': planted on a second page', context); }     // two pages of one window share a trace
      await context.close();
    }
  };`);
  assert.equal(status, 1); assert.equal(out.trim(), `${(planted.length + 1) * names.length} faults`);
  for (const name of names) {
    for (const [n, [width, light, step]] of planted.entries()) { assert.ok(err.includes(`FAIL ${name}: planted in ${step} on /${dirname(page)}/ at ${width} ${light}`), err); assert.ok(holds(name, step, n + 1)); }
    assert.ok(err.includes(`FAIL ${name}: planted on a second page on / at 390 dark`), err); assert.ok(holds(name, 'on a second page', 1));
    assert.ok(!holds(name, 'step number 2', 1)); assert.ok(!existsSync(trace(name, planted.length + 1)));
  }
});

test('a canvas that has not painted yet is no black ground for the clock', async () => {
  // Nothing of the light picture is painted at the first two tries, and then nothing at all: that is said, and is neither white nor dark.
  const {status, err} = await check(`import {ground} from '${pathToFileURL(resolve(kit, '../../browser/design.mjs'))}';
  export default async ({browser, engine, address, say}) => {
    const page = await browser.newPage(); await page.goto(address + '/lumen/');
    const ask = empty => page.evaluate(empty => { const own = window.own ??= CanvasRenderingContext2D.prototype.drawImage; let n = 0; CanvasRenderingContext2D.prototype.drawImage = function (...all) { if (n++ >= empty) own.apply(this, all); }; }, empty)
      .then(() => page.evaluate(ground, [{light: '/wallpapers/phone/lumen-light.jpg', dark: '/wallpapers/phone/lumen-dark.jpg'}, [[1170, 2532]], [.10, .08, .90, .28]]));
    const right = await ask(0), late = await ask(2), never = await ask(1e9);
    if (right.light.best !== 'rgb(27, 27, 27)' || right.dark.best !== 'rgb(255, 255, 255)') say(engine + ' as it is: ' + JSON.stringify(right));
    if (JSON.stringify(late) !== JSON.stringify(right)) say(engine + ' late: ' + JSON.stringify(late));
    if (never.light.best !== null || never.dark.best !== null) say(engine + ' never: ' + JSON.stringify(never));
    await page.close();
  };`);
  assert.equal(err, ''); assert.equal(status, 0);
});

test('a ground that was not measured is said once, and only a measured one makes a colour wrong', () => {
  const right = {n: 0, mode: 'light', wrong: 0, right: true, shape: true, shown: true, ground: {best: 'rgb(27, 27, 27)'}}, blind = {best: null};
  assert.deepEqual(clocks([right], {light: right.ground}), []);
  assert.match(clocks([{...right, right: false}], {light: right.ground}).join(), /^the clock of phone 1 is /);
  assert.match(clocks([{...right, right: false, ground: blind}, {...right, n: 1, right: false, ground: blind}], {light: blind}).join('|'), /^the light picture could not be measured[^|]*$/);
  for (const other of [{wrong: 1}, {shape: false}, {shown: false}]) assert.equal(clocks([{...right, ...other, right: false, ground: blind}], {light: blind}).length, 2);
});

test('a lost picture below the fold is named with its page in each browser', async () => {
  // One that no other place on its page loads, and far down: a browser loads by itself what is near, and then any check finds it.
  const home = join(site, page), text = readFileSync(home, 'utf8'), shown = [...text.matchAll(/<img [^>]*>/g)].map(([tag]) => tag), eager = shown.filter(tag => !tag.includes('loading="lazy"'));
  const lost = shown.filter(tag => !eager.includes(tag)).map(tag => /src="[/]([^"]+)"/.exec(tag)[1]).findLast(file => !eager.some(tag => tag.includes(file)));
  assert.ok(lost, `${page} has no lazy picture of its own`);
  rmSync(join(site, lost));
  writeFileSync(home, text.replace(/<main[^>]*>/, '$&<div style="height:90000px"></div>'));
  const {status, err} = await check('export default async () => {};');
  assert.equal(status, 1);
  for (const name of names) { assert.match(err, new RegExp(`FAIL ${name} /${dirname(page)}/ at 390 light: no picture http[^ ]+/${lost.replaceAll('.', '[.]')}`)); assert.ok(holds(name, lost)); }
});
