// Standalone HTML: no network, and storage is optional for local file URLs.
(() => {
  const picker = document.getElementById('reader-theme');
  const themes = new Set(Array.from(picker.options, option => option.value));
  const key = 'dls-reader-theme';
  function apply(value, remember = false) {
    const theme = themes.has(value) ? value : 'light';
    document.documentElement.dataset.theme = theme;
    picker.value = theme;
    if (remember) {
      try { localStorage.setItem(key, theme); } catch (_) {}
    }
  }
  let saved;
  try { saved = localStorage.getItem(key); } catch (_) {}
  apply(saved);
  picker.addEventListener('change', () => apply(picker.value, true));
  picker.closest('.theme-picker').hidden = false;
})();
