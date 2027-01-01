// Definitions, lesson previews and source pages, on hover, tap or keyboard focus.
// Everything shown already exists in the page. Nothing is fetched.
(() => {
  const box = document.createElement('div');
  box.id = 'definition';
  box.setAttribute('role', 'tooltip');
  box.hidden = true;
  document.body.append(box);
  let current, timer;

  // The private edition lists the reader's own copies. Drive opens every PDF at page 1,
  // so a page opened from disk links to the local copy and keeps Drive as a second choice.
  const list = document.getElementById('reading-copies');
  const copies = list ? JSON.parse(list.textContent) : {};
  const books = [...document.querySelectorAll('a[href^="https://drive.google.com/file/d/"]')].filter(a => {
    const [, id, page] = a.href.match(/\/d\/([\w-]+)\/view#page=(\d+)/) || [];
    if (!copies[id]) return false;
    a.classList.add('source-ref');
    a.dataset.page = page;
    a.dataset.drive = a.href;
    a.dataset.local = `${copies[id].file}#page=${page}`;
    a.dataset.title ||= copies[id].name;
    a.removeAttribute('title');
    return true;
  });
  const point = where => books.forEach(a => { a.href = a.dataset[where]; });
  // A phone also opens downloads from disk but has no C: drive, so it keeps the Drive links.
  const files = Object.values(copies).map(copy => copy.file);
  const here = location.protocol === 'file:'
    && (/Windows/.test(navigator.userAgent) || !files.some(file => /^file:\/\/\/[a-z]:/i.test(file)));
  if (here) {
    point('local');
    document.querySelectorAll('.source-hint').forEach(hint => { hint.hidden = true; });
    // A printed copy may travel, so it keeps the Drive addresses.
    addEventListener('beforeprint', () => point('drive'));
    addEventListener('afterprint', () => point('local'));
  }

  const make = (tag, text) => Object.assign(document.createElement(tag), {textContent: text});

  function definition(target) {
    const key = target.getAttribute('data-def');
    const text = target.closest('article').querySelector(`.symbols [data-key="${key}"] dd`);
    return text && [...text.cloneNode(true).childNodes];
  }
  function lesson(link) {
    const parts = [make('b', link.dataset.title)];
    const article = link.getAttribute('href').startsWith('#') && document.querySelector(link.getAttribute('href'));
    if (!article) return parts;
    const opening = [...article.children].filter(e => e.matches('p'));
    const formula = opening.find(e => e.querySelector('math[display="block"]'));
    for (const source of new Set([opening[0], formula])) {
      if (!source) continue;
      const copy = source.cloneNode(true);
      copy.querySelectorAll('[data-def]').forEach(e => {
        e.removeAttribute('data-def');
        e.removeAttribute('tabindex');
        e.classList.add('plain');
      });
      copy.querySelectorAll('[id]').forEach(e => e.removeAttribute('id'));
      copy.querySelectorAll('a').forEach(e => e.replaceWith(...e.childNodes));
      parts.push(copy);
    }
    return parts;
  }
  function source(link) {
    const parts = [make('b', link.dataset.title), make('span', ` PDF page ${link.dataset.page}`)];
    if (link.dataset.note) parts.push(make('p', link.dataset.note));
    if (link.dataset.drive) {
      const drive = make('a', `Open in Drive and copy “${link.dataset.page}”`);
      Object.assign(drive, {href: link.dataset.drive, target: '_blank', rel: 'noopener'});
      drive.addEventListener('click', () => navigator.clipboard?.writeText(link.dataset.page).catch(() => {}));
      const hint = make('p', '');
      hint.append(drive, ' Drive opens at page 1. Paste into its page box.');
      parts.push(hint);
    }
    return parts;
  }

  function hide() {
    clearTimeout(timer);
    if (current) {
      current.classList.remove('defined');
      current.removeAttribute('aria-describedby');
    }
    current = undefined;
    box.hidden = true;
  }
  function show(target) {
    clearTimeout(timer);
    if (target === current) return;
    hide();
    const parts = target.matches('.lesson-ref') ? lesson(target)
      : target.matches('.source-ref') ? source(target) : definition(target);
    if (!parts) return;
    current = target;
    target.classList.add('defined');
    target.setAttribute('aria-describedby', box.id);
    box.className = target.matches('.lesson-ref') ? 'preview' : '';
    box.replaceChildren(...parts);
    box.hidden = false;
    place();
  }
  function place() {
    const at = current.getBoundingClientRect(), size = box.getBoundingClientRect(), edge = 8;
    // Clear the whole displayed formula so that the box never hides a denominator.
    const line = (current.closest('math[display="block"]') || current).getBoundingClientRect();
    if (line.bottom < 0 || line.top > innerHeight) return hide();
    const left = at.left + at.width/2 - size.width/2;
    box.style.left = Math.max(edge, Math.min(left, innerWidth - size.width - edge)) + 'px';
    const below = line.bottom + edge;
    box.style.top = (below + size.height < innerHeight ? below
      : Math.max(edge, line.top - size.height - edge)) + 'px';
  }
  const marked = event => event.target.closest?.('[data-def],.lesson-ref,.source-ref');

  document.addEventListener('pointerover', event => {
    if (event.pointerType === 'touch') return;
    if (marked(event)) {
      const target = marked(event);
      clearTimeout(timer);
      if (target !== current) timer = setTimeout(show, target.matches('a') ? 220 : 90, target);
    } else if (event.target.closest?.('#definition')) clearTimeout(timer);
    else if (current && current !== document.activeElement) {
      clearTimeout(timer);
      timer = setTimeout(hide, 400);  // Time to reach the link inside the box.
    } else if (!current) clearTimeout(timer);
  });
  document.addEventListener('click', event => {
    const target = marked(event);
    if (target && !target.matches('a')) show(target);
    else if (!event.target.closest('#definition') || event.target.closest('a')) hide();
  });
  document.addEventListener('focusin', event => { if (marked(event)) show(marked(event)); });
  document.addEventListener('focusout', event => {
    if (marked(event) && !box.contains(event.relatedTarget)) hide();
  });
  document.addEventListener('keydown', event => { if (event.key === 'Escape') hide(); });
  document.addEventListener('scroll', () => { if (current) place(); }, {passive: true});
})();
