// Keep the complete text available without scripting and in print.
const wide = matchMedia('screen and (min-width:64rem)');
const menu = document.querySelector('nav details');
menu.open = wide.matches;
wide.addEventListener('change', e => { menu.open = e.matches; });
document.querySelectorAll('nav a').forEach(a => a.addEventListener('click', () => {
  if (!wide.matches) menu.open = false;
}));
// The sidebar and its independent scroll position remain available while reading.
const contentsNav = document.getElementById('contents');
const divider = document.createElement('div');
divider.className = 'contents-resizer';
divider.setAttribute('role', 'separator');
divider.setAttribute('aria-orientation', 'vertical');
divider.setAttribute('aria-controls', 'contents');
divider.setAttribute('aria-label', 'Resize contents panel');
divider.title = 'Drag to resize. Arrow keys adjust; double-click resets.';
divider.tabIndex = 0;
contentsNav.after(divider);
const panelKey = 'dls-contents-width';
const minPanel = 184;
let preferredWidth;
try { preferredWidth = Number(localStorage.getItem(panelKey)) || undefined; } catch (_) {}
const maxPanel = () => Math.max(minPanel, Math.min(innerWidth * .60, innerWidth - 400));
const defaultPanel = () => Math.min(384, Math.max(minPanel, innerWidth * .25));
function applyPanel(width, remember = false) {
  const pixels = Math.round(Math.max(minPanel, Math.min(maxPanel(), width)));
  document.documentElement.style.setProperty('--contents-width', `${pixels}px`);
  divider.setAttribute('aria-valuemin', minPanel);
  divider.setAttribute('aria-valuemax', Math.round(maxPanel()));
  divider.setAttribute('aria-valuenow', pixels);
  if (remember) {
    preferredWidth = pixels;
    try { localStorage.setItem(panelKey, String(pixels)); } catch (_) {}
  }
}
function fitPanel() {
  if (wide.matches) applyPanel(preferredWidth || defaultPanel());
  else document.documentElement.style.removeProperty('--contents-width');
}
divider.addEventListener('pointerdown', e => {
  if (!wide.matches || e.button !== 0) return;
  e.preventDefault();
  divider.setPointerCapture(e.pointerId);
  document.body.classList.add('resizing-contents');
});
divider.addEventListener('pointermove', e => {
  if (divider.hasPointerCapture(e.pointerId)) applyPanel(e.clientX, true);
});
divider.addEventListener('lostpointercapture', () => document.body.classList.remove('resizing-contents'));
divider.addEventListener('dblclick', () => {
  preferredWidth = undefined;
  try { localStorage.removeItem(panelKey); } catch (_) {}
  fitPanel();
});
divider.addEventListener('keydown', e => {
  const width = contentsNav.getBoundingClientRect().width;
  const step = e.shiftKey ? 48 : 16;
  const next = {ArrowLeft: width - step, ArrowRight: width + step, Home: minPanel, End: maxPanel()}[e.key];
  if (next === undefined || !wide.matches) return;
  e.preventDefault();
  applyPanel(next, true);
});
wide.addEventListener('change', fitPanel);
addEventListener('resize', fitPanel);
fitPanel();
document.querySelectorAll('article h2 a[href^="#p"]').forEach(link => {
  const heading = link.parentNode;
  const answer = document.createElement('details');
  answer.className = 'answer';
  const summary = document.createElement('summary');
  heading.before(answer);
  answer.append(summary);
  summary.append(heading);
  while (answer.nextElementSibling && !answer.nextElementSibling.matches('h2,.credit,footer')) {
    answer.append(answer.nextElementSibling);
  }
  heading.prepend(link.textContent);
  link.textContent = 'Lesson ↗';
});
addEventListener('beforeprint', () => {
  document.querySelectorAll('.answer').forEach(d => { d.dataset.wasOpen = d.open; d.open = true; });
});
addEventListener('afterprint', () => {
  document.querySelectorAll('.answer').forEach(d => { d.open = d.dataset.wasOpen === 'true'; });
});
