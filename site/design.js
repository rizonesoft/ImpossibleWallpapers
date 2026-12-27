/* The page of one design: the file that fits this screen, the clock on the phones, and the keys to the neighbours. desk.js has the desktop. */
const id = Object.keys(walls)[0], {title, files, heavy} = walls[id];
glass.dataset.shows = id;
/* Of the files that cover the screen the one of the nearest shape, and of those the smallest. Where none does, the one that is enlarged least. A screen that stands upright gets the tall picture. */
function fitting(wide, high) {
  const tall = high > wide ? files.filter(([, , cut]) => cut === 'phone') : [], all = (tall.length ? tall : files).map(([w, h, cut]) => ({w, h, cut, more: Math.max(1, wide / w / 1.005, high / h / 1.005), shape: Math.abs(Math.log(w / h * high / wide))}));     // half a percent: a screen at 150 % does not count in whole pixels
  return all.sort((a, b) => a.more - b.more || Math.round((a.shape - b.shape) * 50) || a.w * a.h - b.w * b.h)[0];
}
function fit() {
  const wide = Math.round(screen.width * devicePixelRatio), high = Math.round(screen.height * devicePixelRatio);
  if (!(wide > 0 && high > 0)) return;     // a browser that does not tell: the original stays first
  const {w, h, cut, more} = fitting(wide, high);
  $('fits').innerHTML = `<b>${w} x ${h}</b> For this screen, ${wide} x ${high}${more > 1 ? '. It has more pixels than any file here' : ''}`;
  for (const mode of ['light', 'dark']) {
    const a = $('get-' + mode);
    a.href = '/' + walls[id][mode][cut]; a.download = cut === 'phone' ? `${id}-${mode}-phone.jpg` : '';
    a.setAttribute('aria-label', `${title} for the ${mode === 'light' ? 'day' : 'night'}, ${w} x ${h}, ${heavy[mode][cut]} MB`);
    a.querySelector('small').textContent = `${heavy[mode][cut]} MB`;
  }
}
fit(); addEventListener('resize', fit);     // also when the window goes to another screen
/* A picture that did not come is said, also one that failed before this script ran. The others and all files stay. */
const pictures = [...document.querySelectorAll('.glass > img, .phones img')], gone = new Set();
function missing() {
  $('gone').hidden = !gone.size;
  if (gone.size) $('gone').firstElementChild.textContent = gone.size === 1 ? 'A picture could not be loaded.' : `${gone.size} pictures could not be loaded.`;
}
function ask(i) { const from = i.src; i.removeAttribute('src'); i.src = from; }
for (const i of pictures) {
  i.addEventListener('error', () => { gone.add(i); missing(); });
  i.addEventListener('load', () => { gone.delete(i); missing(); });
  if (i.complete && !i.naturalWidth) ask(i);     // it failed before this script listened, or waits for its turn: asked for again, it says which
}
/* After a lost connection WebKit keeps the failure for the address, so the file itself is asked for first. */
$('again').addEventListener('click', () => [...gone].forEach(i => fetch(i.src, {cache: 'reload'}).catch(() => {}).then(() => ask(i))));
$('clock')?.addEventListener('click', e => {
  const all = document.querySelectorAll('.clock'), off = !all[0].hidden;
  all.forEach(c => c.hidden = off);
  e.target.textContent = off ? 'Show the clock' : 'Hide the clock';
});
addEventListener('keydown', e => {
  const rel = {ArrowLeft: 'prev', ArrowRight: 'next'}[e.key];
  if (!rel || e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey || show.open || e.target.closest('input:not([type=checkbox]),select,textarea')) return;
  document.querySelector(`.near [rel=${rel}]`).click();
});
