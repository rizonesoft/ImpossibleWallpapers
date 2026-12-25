/* Choose a design, move the line between day and night, and see it over the whole screen. The address keeps the design. */
const $ = id => document.getElementById(id), walls = JSON.parse($('walls').textContent), glass = $('glass'), at = $('at');
const tell = v => v < 1 ? 'Night' : v > 99 ? 'Day' : `${v} percent day`;
at.addEventListener('input', () => { glass.style.setProperty('--at', at.value + '%'); at.setAttribute('aria-valuetext', tell(+at.value)); });
let asked = 0, shown;     // shown: the design whose pictures are there
function name(id, keep) {
  const w = walls[id];
  $('title').textContent = w.title; $('line').textContent = w.line; $('get').textContent = `Download ${w.title}`; $('get').href = '#' + id;
  document.querySelector(`input[name=design][value="${id}"]`).checked = true;
  if (!keep) history.replaceState(null, '', '#try-' + id);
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
$('desk').addEventListener('change', e => document.querySelectorAll('.desk').forEach(d => d.hidden = !e.target.checked));
// The part inside the dialog fills the screen: browsers refuse it to a dialog itself. Where it is refused, the window is filled.
const show = $('show'), whole = $('whole'), big = Object.assign(new Image(), {id: 'big'});
async function over(src, alt) {
  big.src = src; big.alt = alt; whole.prepend(big); show.showModal();
  try { await whole.requestFullscreen?.(); } catch {}
  if (!show.open && document.fullscreenElement) document.exitFullscreen();
}
show.addEventListener('close', () => { if (show.open) return;     /* told late: the next picture is there already */ big.removeAttribute('src'); if (document.fullscreenElement) document.exitFullscreen(); });
document.addEventListener('fullscreenchange', () => document.fullscreenElement || show.close());
$('close').addEventListener('click', () => document.fullscreenElement ? document.exitFullscreen() : show.close());
$('full').addEventListener('click', () => {
  const id = document.querySelector('input[name=design]:checked').value, mode = +at.value === 50 ? glass.dataset.mode : at.value > 50 ? 'light' : 'dark';
  over('/' + walls[id][mode].master, `${walls[id].title}, ${mode === 'light' ? 'day' : 'night'}`);
});
document.querySelectorAll('.two a').forEach(a => a.addEventListener('click', e => { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); over(a.href, a.getAttribute('aria-label')); }));
const from = () => { const id = location.hash.replace(/^#try-/, ''); return id !== location.hash && Object.hasOwn(walls, id) && choose(id, true); };
addEventListener('hashchange', from);
if (!from()) choose(document.querySelector('input[name=design][checked]').value, true);
