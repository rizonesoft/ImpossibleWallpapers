/* Choose a design, move the line between day and night, and see it over the whole screen. The address keeps the design. */
const $ = id => document.getElementById(id), walls = JSON.parse($('walls').textContent), glass = $('glass'), at = $('at');
const tell = v => v < 1 ? 'Night' : v > 99 ? 'Day' : `${v} percent day`;
at.addEventListener('input', () => { glass.style.setProperty('--at', at.value + '%'); at.setAttribute('aria-valuetext', tell(+at.value)); });
let asked = 0;
async function choose(id, keep) {
  const w = walls[id], mine = ++asked;
  $('title').textContent = w.title; $('line').textContent = w.line; $('get').textContent = `Download ${w.title}`; $('get').href = '#' + id;
  document.querySelector(`input[name=design][value=${id}]`).checked = true;
  for (const img of document.querySelectorAll('.screens img')) { img.src = '/' + w[img.dataset.mode][img.dataset.cut]; img.style.objectPosition = w.focus; }
  if (!keep) history.replaceState(null, '', '#try-' + id);
  // Both pictures change at once: the old pair stays until the new one can be drawn.
  const next = ['light', 'dark'].map(mode => Object.assign(new Image(), {src: '/' + w[mode]['1920']}));
  await Promise.allSettled(next.map(i => i.decode()));
  if (mine === asked) { $('day').src = next[0].src; $('night').src = next[1].src; glass.dataset.shows = id; }
}
document.querySelector('.pick').addEventListener('change', e => choose(e.target.value));
$('desk').addEventListener('change', e => document.querySelectorAll('.desk').forEach(d => d.hidden = !e.target.checked));
const show = $('show'), big = Object.assign(new Image(), {id: 'big'});
async function over(src, alt) {
  big.src = src; big.alt = alt; show.prepend(big); show.showModal();
  try { await show.requestFullscreen?.(); } catch {}
}
show.addEventListener('close', () => document.fullscreenElement && document.exitFullscreen());
document.addEventListener('fullscreenchange', () => document.fullscreenElement || show.close());
$('close').addEventListener('click', () => show.close());
$('full').addEventListener('click', () => {
  const id = document.querySelector('input[name=design]:checked').value, mode = at.value >= 50 ? 'light' : 'dark';
  over('/' + walls[id][mode].master, `${walls[id].title}, ${mode}`);
});
document.querySelectorAll('.two button').forEach(b => b.addEventListener('click', () => over(b.dataset.src, b.getAttribute('aria-label'))));
const from = () => { const id = location.hash.replace(/^#try-/, ''); if (id !== location.hash && walls[id]) choose(id, true); };
addEventListener('hashchange', from); from();
