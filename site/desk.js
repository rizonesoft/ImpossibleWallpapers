/* The desktop of the first page and of the page of a design: the line between day and night, the icons, and the picture over the whole screen. */
const $ = id => document.getElementById(id), walls = JSON.parse($('walls').textContent), glass = $('glass'), at = $('at');
const tell = v => v < 1 ? 'Night' : v > 99 ? 'Day' : `${v} percent day`;
at.addEventListener('input', () => { glass.style.setProperty('--at', at.value + '%'); at.setAttribute('aria-valuetext', tell(+at.value)); });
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
  const id = document.querySelector('input[name=design]:checked')?.value ?? Object.keys(walls)[0], mode = +at.value === 50 ? glass.dataset.mode : at.value > 50 ? 'light' : 'dark';
  over('/' + walls[id][mode].master, `${walls[id].title}, ${mode === 'light' ? 'day' : 'night'}`);
});
