/* The page of one design: the file that fits this screen, the clock on the phones, and the keys to the neighbours. desk.js has the desktop. */
const id = Object.keys(walls)[0], {title, files, heavy} = walls[id];
glass.dataset.shows = id;
/* Of the files that cover the screen the one of the nearest shape, and of those the smallest. Where none does, the one that is enlarged least. A screen that stands upright gets the tall picture. */
function fitting(wide, high, rough = 0) {
  const tall = high > wide ? files.filter(([, , cut]) => cut === 'phone') : [], all = (tall.length ? tall : files).map(([w, h, cut]) => ({w, h, cut, more: Math.max(1, (wide - rough) / w, (high - rough) / h), shape: Math.max(w * high, h * wide) / Math.min(w * high, h * wide)}));     // how far one shape is from the other, 1 for the same: whole numbers and one division, so two shapes are equal only when they are
  return all.sort((a, b) => a.more - b.more || a.shape - b.shape || a.w * a.h - b.w * b.h)[0];
}
let told;
function fit() {
  const wide = Math.round(screen.width * devicePixelRatio), high = Math.round(screen.height * devicePixelRatio);
  if (!(wide > 0 && high > 0)) return;     // a browser that does not tell: the original stays first
  if (told === (told = `${wide} x ${high}`)) return;     // nothing new: WebKit forgets a click when the text under the pointer is written again
  const {w, h, cut, more} = fitting(wide, high, devicePixelRatio % 1 && devicePixelRatio);     // at 150 % a screen is told a part of a pixel too large or too small
  $('fits').innerHTML = `<b>${w} x ${h}</b> For this screen, ${wide} x ${high}${more > 1 ? '. The picture is enlarged to fill it' : ''}`;
  for (const mode of ['light', 'dark']) {
    const a = $('get-' + mode);
    a.href = '/' + walls[id][mode][cut]; a.download = cut === 'phone' ? `${id}-${mode}-phone.jpg` : '';
    a.setAttribute('aria-label', `${title} for the ${mode === 'light' ? 'day' : 'night'}, ${w} x ${h}, ${heavy[mode][cut]} MB`);
    a.querySelector('small').textContent = `${heavy[mode][cut]} MB`;
  }
}
fit();
/* The window may go to another screen, and not every browser tells it. So the choice is made again before a hand or a key reaches the files. */
addEventListener('resize', fit); screen.addEventListener?.('change', fit);
for (const near of ['pointerover', 'focusin']) $('take').addEventListener(near, fit);
/* WORKAROUND: after a step back WebKit at times puts this page to the top again, about when it stands at the place an old address leads to. Until a second after it has loaded that is taken back. */
if (location.hash === '#take') {
  const top = () => { if (!scrollY) $('take').scrollIntoView(); };
  addEventListener('scroll', top);
  addEventListener('load', () => { top(); setTimeout(() => removeEventListener('scroll', top), 1000); });
}
/* A picture that did not come is said, also one that failed before this script ran. The others and all files stay. */
const pictures = [...document.querySelectorAll('.glass > img, .phones img')], gone = new Set();
function missing() {
  $('gone').hidden = !gone.size;
  if (gone.size) $('gone').firstElementChild.textContent = gone.size === 1 ? 'A picture could not be loaded.' : `${gone.size} pictures could not be loaded.`;
}
for (const i of pictures) {
  i.addEventListener('error', () => { gone.add(i); missing(); });
  i.addEventListener('load', () => { gone.delete(i); missing(); });
  if (i.complete && !i.naturalWidth) ask(i);     // it failed before this script listened, or waits for its turn: asked for again, it says which
}
$('again').addEventListener('click', () => [...gone].forEach(retry));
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
