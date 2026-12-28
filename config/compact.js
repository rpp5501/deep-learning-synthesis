// Keep the complete text available without scripting and in print.
const wide = matchMedia('(min-width:76rem)');
const menu = document.querySelector('nav details');
menu.open = wide.matches;
wide.addEventListener('change', e => { menu.open = e.matches; });
document.querySelectorAll('nav a').forEach(a => a.addEventListener('click', () => {
  if (!wide.matches) menu.open = false;
}));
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
