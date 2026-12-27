/* The desktop of the first page and of the page of a design: the line between day and night, the icons, and the picture over the whole screen. */
const $ = id => document.getElementById(id), walls = JSON.parse($('walls').textContent), glass = $('glass'), at = $('at');
const tell = v => v < 1 ? 'Night' : v > 99 ? 'Day' : `${v} percent day`;
at.addEventListener('input', () => { glass.style.setProperty('--at', at.value + '%'); at.setAttribute('aria-valuetext', tell(+at.value)); });
$('desk').addEventListener('change', e => document.querySelectorAll('.desk').forEach(d => d.hidden = !e.target.checked));
// The part inside the dialog fills the screen: browsers refuse it to a dialog itself. Where it is refused, the window is filled.
/* A picture is asked for again. After a lost connection WebKit keeps the failure for its address, so the file itself is asked for first. */
function ask(i) { const from = i.src; i.removeAttribute('src'); i.src = from; }
const retry = i => fetch(i.src, {cache: 'reload'}).catch(() => {}).then(() => i.getAttribute('src') && ask(i));
const show = $('show'), whole = $('whole'), big = Object.assign(new Image(), {id: 'big'});
const lost = is => { $('lost').hidden = !is; big.style.visibility = is ? 'hidden' : ''; };
big.addEventListener('error', () => lost(true)); big.addEventListener('load', () => lost(false));
$('more').addEventListener('click', () => retry(big));
async function over(src, alt) {
  lost(false); big.src = src; big.alt = alt; whole.prepend(big); show.showModal();
  try { await whole.requestFullscreen?.(); } catch {}
  if (!show.open && document.fullscreenElement) document.exitFullscreen();
}
show.addEventListener('close', () => { if (show.open) return;     /* told late: the next picture is there already */ big.removeAttribute('src'); lost(false); if (document.fullscreenElement) document.exitFullscreen(); });
document.addEventListener('fullscreenchange', () => document.fullscreenElement || show.close());
$('close').addEventListener('click', () => document.fullscreenElement ? document.exitFullscreen() : show.close());
$('full').addEventListener('click', () => {
  const id = document.querySelector('input[name=design]:checked')?.value ?? Object.keys(walls)[0], mode = +at.value === 50 ? glass.dataset.mode : at.value > 50 ? 'light' : 'dark';
  over('/' + walls[id][mode].master, `${walls[id].title}, ${mode === 'light' ? 'day' : 'night'}`);
});
