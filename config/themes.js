// Standalone HTML: no network, and storage is optional for local file URLs.
// This runs in the head, so a saved dark theme applies before the first paint.
(() => {
  const themes = ['light', 'dark', 'nord', 'neon', 'system'];
  const key = 'dls-reader-theme';
  const night = matchMedia('(prefers-color-scheme: dark)');
  let choice = 'light';
  function apply(value) {
    choice = themes.includes(value) ? value : 'light';
    document.documentElement.dataset.theme =
      choice === 'system' ? (night.matches ? 'dark' : 'light') : choice;
  }
  let saved;
  try { saved = localStorage.getItem(key); } catch (_) {}
  apply(saved);
  night.addEventListener('change', () => apply(choice));
  document.addEventListener('DOMContentLoaded', () => {
    const picker = document.getElementById('reader-theme');
    picker.value = choice;
    picker.addEventListener('change', () => {
      apply(picker.value);
      try { localStorage.setItem(key, choice); } catch (_) {}
    });
    picker.closest('.theme-picker').hidden = false;
  });
})();
