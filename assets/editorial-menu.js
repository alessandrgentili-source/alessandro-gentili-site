// The Italian editorial masthead uses native disclosures, also usable without JS.
(() => {
  const nav = document.querySelector('.masthead .primary-nav');
  if (!nav) return;

  function closeOutside(event) {
    for (const menu of nav.querySelectorAll('details[open]')) {
      if (!menu.contains(event.target)) menu.open = false;
    }
  }

  document.addEventListener('focusin', closeOutside);
  document.addEventListener('click', closeOutside);
  nav.addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    const menu = event.target.closest('details[open]');
    if (!menu) return;
    menu.open = false;
    menu.querySelector('summary').focus();
  });
})();
