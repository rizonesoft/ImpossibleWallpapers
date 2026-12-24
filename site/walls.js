/* Choose a design, move the line between day and night, and see it over the whole screen. The address keeps the design. */
const $ = id => document.getElementById(id), walls = JSON.parse($('walls').textContent), glass = $('glass'), at = $('at');
const tell = v => v < 1 ? 'Night' : v > 99 ? 'Day' : `${v} percent day`;
at.addEventListener('input', () => { glass.style.setProperty('--at', at.value + '%'); at.setAttribute('aria-valuetext', tell(+at.value)); });
let asked = 0, shown = document.querySelector('input[name=design]:checked').value;
function name(id, keep) {
  const w = walls[id];
  $('title').textContent = w.title; $('line').textContent = w.line; $('get').textContent = `Download ${w.title}`; $('get').href = '#' + id;
  document.querySelector(`input[name=design][value="${id}"]`).checked = true;
  if (!keep) history.replaceState(null, '', '#try-' + id);
}
async function choose(id, keep) {
  const mine = ++asked;
  name(id, keep);
  // Both pictures change at once: the old pair stays until the new one can be drawn, and for good when it cannot.
  const next = ['light', 'dark'].map(mode => Object.assign(new Image(), {src: '/' + walls[id][mode]['1920']}));
  const came = await Promise.all(next.map(i => i.decode())).then(() => true, () => false);
  if (mine !== asked) return;
  if (came) {
    $('day').src = next[0].src; $('night').src = next[1].src; glass.dataset.shows = shown = id;
    for (const img of document.querySelectorAll('.screens img')) { img.src = '/' + walls[id][img.dataset.mode][img.dataset.cut]; img.style.objectPosition = walls[id].focus; }
  }
  else if (id !== shown) { name(shown); $('line').textContent = `${walls[id].title} could not be loaded. Choose it again to retry.`; }
}
document.querySelector('.pick').addEventListener('change', e => choose(e.target.value));
$('desk').addEventListener('change', e => document.querySelectorAll('.desk').forEach(d => d.hidden = !e.target.checked));
// The part inside the dialog fills the screen: browsers refuse it to a dialog itself. Where it is refused, the window is filled.
const show = $('show'), whole = $('whole'), big = Object.assign(new Image(), {id: 'big'});
async function over(src, alt) {
  big.src = src; big.alt = alt; whole.prepend(big); show.showModal();
  try { await whole.requestFullscreen?.(); } catch {}
  if (!show.open && document.fullscreenElement) document.exitFullscreen();
}
show.addEventListener('close', () => { big.removeAttribute('src'); if (document.fullscreenElement) document.exitFullscreen(); });
document.addEventListener('fullscreenchange', () => document.fullscreenElement || show.close());
$('close').addEventListener('click', () => document.fullscreenElement ? document.exitFullscreen() : show.close());
$('full').addEventListener('click', () => {
  const id = document.querySelector('input[name=design]:checked').value, mode = +at.value === 50 ? glass.dataset.mode : at.value > 50 ? 'light' : 'dark';
  over('/' + walls[id][mode].master, `${walls[id].title}, ${mode === 'light' ? 'day' : 'night'}`);
});
document.querySelectorAll('.two a').forEach(a => a.addEventListener('click', e => { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); over(a.href, a.getAttribute('aria-label')); }));
const from = () => { const id = location.hash.replace(/^#try-/, ''); if (id !== location.hash && Object.hasOwn(walls, id)) choose(id, true); };
addEventListener('hashchange', from); from();
