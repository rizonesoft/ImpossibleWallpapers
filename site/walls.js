/* The first page: choose a design. A reload keeps it. desk.js has the rest of the desktop. */
let asked = 0, shown;     // shown: the design whose pictures are there
function name(id, keep) {
  const w = walls[id];
  $('title').textContent = w.title; $('line').textContent = w.line; $('get').textContent = `Download ${w.title}`; $('get').href = `/${id}/#take`;
  document.querySelector(`input[name=design][value="${id}"]`).checked = true;
  if (!keep) history.replaceState({design: id}, '');     // for a reload, and for the way back from a design
}
async function choose(id, keep) {
  const mine = ++asked;
  name(id, keep);
  // All pictures of a design change at once: the old ones stay until the new ones can be drawn, and for good when one cannot.
  const small = [...document.querySelectorAll('.screens img')], w = walls[id], of = i => '/' + (w[i.dataset.mode][i.dataset.cut] ?? w[i.dataset.mode].tablet);
  const need = new Set(['light', 'dark'].map(mode => '/' + walls[id][mode]['1920']).concat(small.map(of)));
  const next = [...need].map(src => Object.assign(new Image(), {src}));
  const slow = setTimeout(() => { if (mine === asked) $('line').textContent = `${w.title} is on its way.`; }, 250);     // read out as well: it stands in a status
  const came = await Promise.all(next.map(i => i.decode())).then(() => true, () => false);
  clearTimeout(slow);
  if (mine !== asked) return;
  if (came) {
    $('day').src = next[0].src; $('night').src = next[1].src; glass.dataset.shows = shown = id; $('line').textContent = w.line;
    for (const img of small) { img.src = of(img); img.style.objectPosition = img.dataset.cut === 'phone' ? '50% 50%' : w.focus; }
    $('tall').hidden = !($('wide').hidden = !!w.light.phone);
    for (const a of $('tall').querySelectorAll('a')) { a.href = '/' + (w[a.dataset.mode].phone ?? w[a.dataset.mode].tablet); a.download = `${id}-${a.dataset.mode}-phone.jpg`; a.setAttribute('aria-label', `${w.title} for phones, ${a.textContent.toLowerCase()}`); }
  }
  else { if (shown) name(shown); $('line').textContent = `${walls[id].title} could not be loaded. Choose it again to retry.`; }
}
document.querySelector('.pick').addEventListener('change', e => choose(e.target.value));
// The first design has nothing to go back to, so its tile stays pressed: a press on it asks again. Not every browser makes a click of the space bar there.
const again = e => { if (!shown && e.target.checked) { choose(e.target.value, true); return true; } };
document.querySelector('.pick').addEventListener('click', again);
document.querySelector('.pick').addEventListener('keydown', e => { if (e.key === ' ' && again(e)) e.preventDefault(); });
// A design had no page of its own once: its old addresses lead there, the one to its downloads and the one to its desktop.
const old = () => { const [, tried, id] = location.hash.match(/^#(try-)?(.*)$/) ?? []; if (id && Object.hasOwn(walls, id)) { location.replace(`/${id}/${tried ? '' : '#take'}`); return true; } };
addEventListener('hashchange', old);
if (!old()) { const id = history.state?.design; choose(Object.hasOwn(walls, id) ? id : document.querySelector('input[name=design][checked]').value, true); }
