// Find a topic in the text, mark the lesson being read, and turn lessons with the arrow keys.
(() => {
  const nav = document.getElementById('contents'), menu = nav.querySelector('details');
  const input = document.getElementById('find-page'), found = document.getElementById('found');
  const articles = [...document.querySelectorAll('main>article')];
  const chapters = [...nav.querySelectorAll('.chapter')];
  const items = articles.map(article => nav.querySelector(`li>a[href="#${article.id}"]`).parentNode);
  let texts, before;

  // Lesson titles are questions, so search the prose, definitions and figure descriptions too.
  const plain = text => text.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').replace(/[\u2010-\u2015]/g, '-')
    .replace(/\s+/g, ' ');
  function read(article) {
    const walk = document.createTreeWalker(article, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT, node =>
      node.nodeType === Node.TEXT_NODE ? NodeFilter.FILTER_ACCEPT
        : node.matches('annotation,script,style,output,footer,.notes') ? NodeFilter.FILTER_REJECT
        : node.matches('img') ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_SKIP);
    const words = [];
    while (walk.nextNode()) {
      const node = walk.currentNode;
      if (node.nodeType !== Node.TEXT_NODE) words.push(` ${node.alt} `);
      else words.push(node.parentNode.closest('p,li,dd,blockquote') ? node.data : ` ${node.data} `);
    }
    return plain(words.join(''));
  }
  function excerpt(text, word) {
    const at = text.toLowerCase().indexOf(word);
    if (at < 0) return '';
    const from = at < 30 ? 0 : text.indexOf(' ', at - 30) + 1;
    const piece = document.createElement('small');
    const mark = document.createElement('mark');
    mark.textContent = text.slice(at, at + word.length);
    piece.append((from ? '… ' : '') + text.slice(Math.min(from, at), at), mark,
      text.slice(at + word.length, at + word.length + 45).replace(/\s\S*$/, '') + ' …');
    return piece;
  }
  function search() {
    const words = plain(input.value).toLowerCase().trim().split(' ').filter(Boolean);
    nav.querySelectorAll('li small').forEach(e => e.remove());
    if (!words.length) {
      items.forEach(item => { item.hidden = false; });
      chapters.forEach((chapter, i) => { chapter.hidden = false; if (before) chapter.open = before[i]; });
      before = undefined;
      found.textContent = '';
      return;
    }
    texts ||= articles.map(read);
    before ||= chapters.map(chapter => chapter.open);
    const has = (text, word) => text.toLowerCase().includes(word);
    let hits = texts.map(text => words.every(word => has(text, word)));
    const exact = hits.includes(true);
    if (!exact) hits = texts.map(text => words.some(word => has(text, word)));
    items.forEach((item, i) => {
      item.hidden = !hits[i];
      const word = words.find(w => has(texts[i], w));
      if (hits[i] && !has(plain(item.textContent), word)) item.append(excerpt(texts[i], word));
    });
    chapters.forEach(chapter => {
      chapter.hidden = !chapter.querySelector('li:not([hidden])');
      chapter.open = !chapter.hidden;
    });
    const count = hits.filter(Boolean).length, pages = `${count} ${count === 1 ? 'page' : 'pages'}`;
    found.textContent = exact ? pages : count ? `No page has every word. ${pages} with some of them.` : 'Nothing found.';
  }
  input.addEventListener('input', search);
  input.addEventListener('keydown', event => {
    if (event.key === 'Escape') { input.value = ''; search(); }
    if (event.key === 'Enter') nav.querySelector('li:not([hidden]) a')?.click();
  });
  input.parentNode.hidden = false;

  // The lesson that crosses a line near the top of the window is the one being read.
  let active = -1, opened;
  function mark(i) {
    if (i === active) return;
    items[active]?.firstElementChild.removeAttribute('aria-current');
    active = i;
    const link = items[i].firstElementChild, chapter = items[i].closest('.chapter');
    link.setAttribute('aria-current', 'location');
    if (before) return;  // A search decides which chapters are open.
    if (chapter !== opened) {
      if (opened) opened.open = false;
      opened = chapter && !chapter.open ? chapter : undefined;
      if (opened) opened.open = true;
    }
    // Only the fixed sidebar scrolls on its own.
    if (getComputedStyle(nav).position !== 'fixed' || nav.matches(':hover,:focus-within')) return;
    const at = link.getBoundingClientRect(), frame = nav.getBoundingClientRect();
    if (at.top < frame.top || at.bottom > frame.bottom) nav.scrollTop += at.top - frame.top - frame.height/3;
  }
  const reading = new IntersectionObserver(entries => {
    const entry = entries.find(e => e.isIntersecting);
    if (entry) mark(articles.indexOf(entry.target));
  }, {rootMargin: '-15% 0px -84% 0px'});
  articles.forEach(article => reading.observe(article));

  document.addEventListener('keydown', event => {
    if (event.defaultPrevented || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey
        || event.target.closest('input,select,textarea,[role="separator"],math')) return;
    if (event.key === '/') {
      event.preventDefault();
      menu.open = true;
      input.focus();
      input.select();
    }
    const step = {ArrowLeft: -1, ArrowRight: 1}[event.key];
    const next = step && articles[Math.max(active, 0) + step];
    if (next) { event.preventDefault(); next.scrollIntoView(); }
  });
})();
