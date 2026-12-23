// Pages without an explicit icon can still pick up the new URL after a cached ICO.
if (!document.head.querySelector('link[rel~="icon"]')) {
  const favicon = document.createElement('link');
  favicon.rel = 'icon';
  favicon.type = 'image/png';
  favicon.sizes.add('48x48');
  favicon.href = '/favicon-avorio-48.png';
  document.head.appendChild(favicon);
}

// Keep the editorial navigation consistent across the existing IT/EN page shells.
const editorialNavigationEnglish = document.documentElement.lang.startsWith('en');
const editorialCerchiLinks = editorialNavigationEnglish
  ? [['/en/cerchi/knots/', 'Knots'], ['/en/sistema/', 'SISTEMA']]
  : [['/cerchi/nodi/', 'Nodi'], ['/leggere-il-sistema/', 'SISTEMA']];

const syncEditorialLinks = (list, afterPath, entries, dropdown = false) => {
  if (!list) return;
  const findLink = (path) => Array.from(list.querySelectorAll('a')).find(link =>
    new URL(link.href).pathname === path);
  let previous = findLink(afterPath)?.closest('li');
  if (!previous) return;
  for (const [path, label] of entries) {
    let item = findLink(path)?.closest('li');
    if (!item) {
      item = document.createElement('li');
      const link = document.createElement('a');
      link.href = path;
      link.textContent = label;
      if (dropdown) link.className = 'primary-nav-dropdown-link';
      item.appendChild(link);
    }
    previous.after(item);
    previous = item;
  }
};

const editorialTriadsPath = editorialNavigationEnglish ? '/en/cerchi/triads/' : '/cerchi/triadi/';
syncEditorialLinks(document.querySelector('.primary-nav-dropdown[aria-label="Cerchi"]'),
  editorialTriadsPath, editorialCerchiLinks, true);

const editorialFooterGroups = Array.from(document.querySelectorAll('.footer-nav .footer-group'));
const footerGroupWithLink = (path) => editorialFooterGroups.find(group =>
  Array.from(group.querySelectorAll('a')).some(link => new URL(link.href).pathname === path))?.querySelector('ul');
syncEditorialLinks(footerGroupWithLink(editorialTriadsPath), editorialTriadsPath, editorialCerchiLinks);

if (editorialNavigationEnglish) {
  syncEditorialLinks(footerGroupWithLink('/en/themes/'), '/en/themes/',
    [['/en/editorial-project/', 'Towards a new work']]);
} else {
  const projectLink = [['/progetto-editoriale/', 'Verso una nuova opera']];
  syncEditorialLinks(document.querySelector('.primary-nav-dropdown[aria-label="Autore"]'), '/autore.html', projectLink, true);
  syncEditorialLinks(footerGroupWithLink('/autore.html'), '/autore.html', projectLink);
}

// EN Themes uses the same disclosure controller as Cerchi (2026-12-23).
if (editorialNavigationEnglish) {
  const themes = document.querySelector('.primary-nav-list > .primary-nav-item > .primary-nav-link[href$="/en/themes/"]');
  const item = themes?.closest('.primary-nav-item');
  if (item && !item.classList.contains('primary-nav-item--dropdown')) {
    item.classList.add('primary-nav-item--dropdown');
    const indicator = document.createElement('span');
    indicator.setAttribute('aria-hidden', 'true');
    indicator.textContent = '▾';
    themes.append(' ', indicator);

    const submenu = document.createElement('ul');
    submenu.className = 'primary-nav-dropdown';
    submenu.setAttribute('aria-label', 'Themes');
    for (const [href, label] of [
      [themes.getAttribute('href'), 'Themes'],
      ['/en/editorial-project/', 'Towards a new work']
    ]) {
      const entry = document.createElement('li');
      const link = document.createElement('a');
      link.className = 'primary-nav-dropdown-link';
      link.href = href;
      link.textContent = label;
      entry.appendChild(link);
      submenu.appendChild(entry);
    }
    item.appendChild(submenu);
  }
}

const mobileNavQuery = window.matchMedia('(max-width: 760px)');
const dropdownNavItems = document.querySelectorAll('.primary-nav-item--dropdown');
// Preserve the mobile target until the click is dispatched: closing the old
// disclosure on pointer-induced focusout would otherwise move the new trigger.
const mobileDropdownList = document.querySelector('.primary-nav-list');
if (mobileDropdownList) {
  let transferTrigger = null;
  mobileDropdownList.addEventListener('pointerdown', (event) => {
    transferTrigger = null;
    if (!mobileNavQuery.matches || !event.isPrimary || event.button !== 0) return;
    const target = event.target.closest('.primary-nav-item--dropdown > .primary-nav-link');
    const opened = mobileDropdownList.querySelector('.primary-nav-item--dropdown.is-open');
    if (!target || !opened || opened.contains(target)) return;
    transferTrigger = target;
    event.preventDefault();
  });
  mobileDropdownList.addEventListener('click', (event) => {
    if (transferTrigger?.contains(event.target)) transferTrigger.focus({ preventScroll: true });
    transferTrigger = null;
  });
  mobileDropdownList.addEventListener('pointercancel', () => { transferTrigger = null; });
}
document.documentElement.classList.add('nav-enhanced');

const setPrimaryNavState = (item, open) => {
  item.classList.toggle('is-open', open);
  item.querySelector('.primary-nav-link')?.setAttribute('aria-expanded', String(open));
  const submenu = item.querySelector('.primary-nav-dropdown');
  if (submenu) submenu.inert = !open;
};
const closePrimaryNavDropdowns = (exceptItem) => {
  dropdownNavItems.forEach(item => { if (item !== exceptItem) setPrimaryNavState(item, false); });
};
dropdownNavItems.forEach((item, index) => {
  const trigger = item.querySelector('.primary-nav-link');
  const submenu = item.querySelector('.primary-nav-dropdown');
  if (!trigger || !submenu) return;
  submenu.id ||= `primary-submenu-${index}`;
  trigger.setAttribute('aria-controls', submenu.id);
  // This is a disclosure containing ordinary navigation links, not an ARIA menu widget.
  trigger.removeAttribute('aria-haspopup');
  setPrimaryNavState(item, false);
  const open = () => { closePrimaryNavDropdowns(item); setPrimaryNavState(item, true); };
  item.addEventListener('mouseenter', () => { if (!mobileNavQuery.matches) open(); });
  item.addEventListener('mouseleave', () => {
    if (!mobileNavQuery.matches && !item.contains(document.activeElement)) setPrimaryNavState(item, false);
  });
  item.addEventListener('focusin', () => { if (!mobileNavQuery.matches) open(); });
  item.addEventListener('focusout', (event) => {
    if (!item.contains(event.relatedTarget)) setPrimaryNavState(item, false);
  });
  trigger.addEventListener('click', (event) => {
    if (!mobileNavQuery.matches) return;
    event.preventDefault();
    const wasOpen = item.classList.contains('is-open');
    closePrimaryNavDropdowns();
    setPrimaryNavState(item, !wasOpen);
  });
  trigger.addEventListener('keydown', (event) => {
    if (event.key !== 'ArrowDown' && event.key !== ' ') return;
    event.preventDefault();
    open();
    submenu.querySelector('a')?.focus();
  });
});
document.addEventListener('click', (event) => {
  if (!event.target.closest('.primary-nav')) closePrimaryNavDropdowns();
});
document.addEventListener('keydown', (event) => {
  if (event.key !== 'Escape') return;
  const item = document.activeElement?.closest('.primary-nav-item--dropdown');
  // Focus first: focusin may open the dropdown, which is then closed below.
  if (item?.classList.contains('is-open')) item.querySelector('.primary-nav-link')?.focus();
  closePrimaryNavDropdowns();
});
mobileNavQuery.addEventListener('change', () => {
  const item = document.activeElement?.closest('.primary-nav-item--dropdown');
  if (item?.classList.contains('is-open')) item.querySelector('.primary-nav-link')?.focus({ preventScroll: true });
  closePrimaryNavDropdowns();
});

const mainContent = document.querySelector('main');
if (mainContent) {
  mainContent.id ||= 'main-content';
  mainContent.setAttribute('tabindex', '-1');
  let skip = document.querySelector('[data-static-skip]');
  if (!skip) {
    skip = document.createElement('a');
    skip.className = 'skip-link';
    skip.href = `#${mainContent.id}`;
    skip.textContent = document.documentElement.lang.startsWith('en') ? 'Skip to content' : 'Salta al contenuto';
    document.body.prepend(skip);
  }
  skip.addEventListener('click', () => mainContent.focus({ preventScroll: true }));
}
const siteHeader = document.querySelector('.site-header');
if (siteHeader) {
  const measureHeader = () => document.documentElement.style.setProperty('--site-header-height', `${Math.ceil(siteHeader.getBoundingClientRect().height)}px`);
  measureHeader();
  if ('ResizeObserver' in window) new ResizeObserver(measureHeader).observe(siteHeader);
  else window.addEventListener('resize', measureHeader);
}
document.querySelectorAll('[data-newsletter-form]').forEach((form) => {
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const name = form.querySelector('[name="name"]')?.value.trim() || '';
    const email = form.querySelector('[name="email"]')?.value.trim() || '';
    const feedback = form.querySelector('.feedback');
    const validEmail = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    if (!name || !validEmail) {
      if (feedback) {
        feedback.textContent = 'Inserisci nome e indirizzo email valido.';
        feedback.dataset.state = 'error';
      }
      return;
    }
    const subject = encodeURIComponent('Iscrizione alla Lettera periodica');
    const body = encodeURIComponent(`Ciao Alessandro,\n\nvorrei iscrivermi alla Lettera periodica.\n\nNome: ${name}\nEmail: ${email}\n`);
    window.location.href = `mailto:lettera@alessandro-gentili.it?subject=${subject}&body=${body}`;
    if (feedback) {
      feedback.textContent = 'Si aprirà il tuo client email per confermare l’iscrizione.';
      feedback.dataset.state = 'ok';
    }
  });
});

const cookieConsentKey = 'ag_cookie_statistics';
const statisticsEnabled = !document.querySelector('body[data-no-statistics]');
const googleAnalyticsId = 'G-NCN48MN7VJ';
let googleAnalyticsLoaded = false;
// Disable collection until this page has an explicit statistics opt-in.
window[`ga-disable-${googleAnalyticsId}`] = true;

const getCookieStatisticsPreference = () => {
  try {
    return window.localStorage.getItem(cookieConsentKey);
  } catch (error) {
    return null;
  }
};

const setCookieStatisticsPreference = (value) => {
  try {
    window.localStorage.setItem(cookieConsentKey, value);
  } catch (error) {
    // If storage is unavailable, keep the choice for the current page only.
  }
};

const loadGoogleAnalytics = () => {
  window[`ga-disable-${googleAnalyticsId}`] = false;
  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function gtag(){window.dataLayer.push(arguments);};
  window.gtag('consent', 'update', { analytics_storage: 'granted' });
  if (googleAnalyticsLoaded) return;

  window.gtag('js', new Date());
  window.gtag('config', googleAnalyticsId);
  const analyticsScript = document.createElement('script');
  analyticsScript.async = true;
  analyticsScript.src = `https://www.googletagmanager.com/gtag/js?id=${googleAnalyticsId}`;
  document.head.appendChild(analyticsScript);
  googleAnalyticsLoaded = true;
};

const disableGoogleAnalytics = () => {
  // The opt-out flag also blocks a tag that finishes loading after revocation.
  // Already transmitted requests cannot be recalled; removing the script is not an opt-out.
  window[`ga-disable-${googleAnalyticsId}`] = true;
  window.gtag?.('consent', 'update', { analytics_storage: 'denied' });
  const domains = ['', window.location.hostname, 'alessandro-gentili.it'];
  for (const name of ['_ga', `_ga_${googleAnalyticsId.slice(2)}`]) {
    for (const domain of new Set(domains)) {
      document.cookie = `${name}=; Max-Age=0; path=/; SameSite=Lax${domain ? `; domain=${domain}` : ''}`;
    }
  }
};

// Apply revocation in other open pages without waiting for navigation.
window.addEventListener('storage', (event) => {
  if (statisticsEnabled && ((event.key === cookieConsentKey && event.newValue !== 'accepted') || event.key === null)) {
    disableGoogleAnalytics();
  }
});

const closeCookieBanner = () => {
  document.querySelector('[data-cookie-banner]')?.remove();
};

const showCookieBanner = () => {
  closeCookieBanner();

  const isEnglishPage = document.documentElement.lang.toLowerCase().startsWith('en');
  const copy = isEnglishPage
    ? {
        ariaLabel: 'Cookie preferences',
        message: 'We use necessary technical cookies and, only with your consent, statistical tools to understand how the site is read and improve its content.',
        reject: 'Reject',
        accept: 'Accept statistics',
      }
    : {
        ariaLabel: 'Preferenze cookie',
        message: 'Usiamo cookie tecnici necessari e, solo con il tuo consenso, strumenti statistici per capire come viene letto il sito e migliorare i contenuti.',
        reject: 'Rifiuta',
        accept: 'Accetta statistiche',
      };

  const banner = document.createElement('section');
  banner.className = 'cookie-banner';
  banner.dataset.cookieBanner = '';
  banner.setAttribute('aria-label', copy.ariaLabel);
  banner.innerHTML = `
    <div class="cookie-banner-copy">
      <p>${copy.message}</p>
      <a href="/privacy.html">Privacy</a>
    </div>
    <div class="cookie-banner-actions">
      <button type="button" class="btn-secondary" data-cookie-reject>${copy.reject}</button>
      <button type="button" class="btn" data-cookie-accept>${copy.accept}</button>
    </div>
  `;

  banner.querySelector('[data-cookie-accept]')?.addEventListener('click', () => {
    setCookieStatisticsPreference('accepted');
    loadGoogleAnalytics();
    closeCookieBanner();
  });

  banner.querySelector('[data-cookie-reject]')?.addEventListener('click', () => {
    setCookieStatisticsPreference('rejected');
    disableGoogleAnalytics();
    closeCookieBanner();
  });

  document.body.appendChild(banner);
};

if (statisticsEnabled) {
  window.openCookiePreferences = showCookieBanner;
  const cookieStatisticsPreference = getCookieStatisticsPreference();
  if (cookieStatisticsPreference === 'accepted') {
    loadGoogleAnalytics();
  } else if (cookieStatisticsPreference !== 'rejected') {
    showCookieBanner();
  }
}

const contactPage = window.location.pathname === '/en/contact/index.html'
  ? '/en/contact/'
  : window.location.pathname;

if (['/contatti.html', '/en/contact/'].includes(contactPage)) {
  document.addEventListener('click', (event) => {
    if (event.defaultPrevented || window[`ga-disable-${googleAnalyticsId}`] || !window.gtag) return;

    const href = event.target?.closest?.('a[href]')?.getAttribute('href') ?? '';
    let eventName;
    if (/^mailto:contatti@alessandro-gentili\.it(?:\?|$)/i.test(href)) {
      eventName = 'contact_email_click';
    } else if (href.startsWith('https://12110d84.sibforms.com/serve/')) {
      eventName = 'newsletter_brevo_click';
    } else {
      return;
    }

    // Measure activation without sending the destination, subject or URL query.
    window.gtag('event', eventName, {
      send_to: googleAnalyticsId,
      page_location: window.location.origin + contactPage,
      page_referrer: '',
    });
  });
}


const bilingualPairs = {
  "/cerchi/guide/san-silvestro-guzzolini/": { it: "/cerchi/guide/san-silvestro-guzzolini/", en: "/en/cerchi/guides/saint-sylvester-guzzolini/" },
  "/en/cerchi/guides/saint-sylvester-guzzolini/": { it: "/cerchi/guide/san-silvestro-guzzolini/", en: "/en/cerchi/guides/saint-sylvester-guzzolini/" },
  "/cerchi/guide/francesco-d-assisi-la-ricerca-che-si-spoglia/": { it: "/cerchi/guide/francesco-d-assisi-la-ricerca-che-si-spoglia/", en: "/en/cerchi/guides/francis-of-assisi-search-that-strips-itself-bare/" },
  "/en/cerchi/guides/francis-of-assisi-search-that-strips-itself-bare/": { it: "/cerchi/guide/francesco-d-assisi-la-ricerca-che-si-spoglia/", en: "/en/cerchi/guides/francis-of-assisi-search-that-strips-itself-bare/" },
  "/cerchi/guide/benedetto-da-norcia-ricerca-di-dio-vita-comune/": { it: "/cerchi/guide/benedetto-da-norcia-ricerca-di-dio-vita-comune/", en: "/en/cerchi/guides/benedict-of-nursia-search-for-god-life-in-common/" },
  "/en/cerchi/guides/benedict-of-nursia-search-for-god-life-in-common/": { it: "/cerchi/guide/benedetto-da-norcia-ricerca-di-dio-vita-comune/", en: "/en/cerchi/guides/benedict-of-nursia-search-for-god-life-in-common/" },
  "/cerchi/guide/ivan-illich-strumenti-autonomia-monopolio-radicale/": { it: "/cerchi/guide/ivan-illich-strumenti-autonomia-monopolio-radicale/", en: "/en/cerchi/guides/ivan-illich-tools-autonomy-radical-monopoly/" },
  "/en/cerchi/guides/ivan-illich-tools-autonomy-radical-monopoly/": { it: "/cerchi/guide/ivan-illich-strumenti-autonomia-monopolio-radicale/", en: "/en/cerchi/guides/ivan-illich-tools-autonomy-radical-monopoly/" },
  "/cerchi/guide/gilbert-simondon-genesi-oggetti-cultura-tecnica/": { it: "/cerchi/guide/gilbert-simondon-genesi-oggetti-cultura-tecnica/", en: "/en/cerchi/guides/gilbert-simondon-genesis-technical-objects-technical-culture/" },
  "/en/cerchi/guides/gilbert-simondon-genesis-technical-objects-technical-culture/": { it: "/cerchi/guide/gilbert-simondon-genesi-oggetti-cultura-tecnica/", en: "/en/cerchi/guides/gilbert-simondon-genesis-technical-objects-technical-culture/" },
  "/cerchi/guide/alessandro-volta-elettricita-strumenti-costruzione-prova/": { it: "/cerchi/guide/alessandro-volta-elettricita-strumenti-costruzione-prova/", en: "/en/cerchi/guides/alessandro-volta-electricity-instruments-experimental-evidence/" },
  "/en/cerchi/guides/alessandro-volta-electricity-instruments-experimental-evidence/": { it: "/cerchi/guide/alessandro-volta-elettricita-strumenti-costruzione-prova/", en: "/en/cerchi/guides/alessandro-volta-electricity-instruments-experimental-evidence/" },
  "/cerchi/triadi/orizzonte-e-fine-del-mondo/": { it: "/cerchi/triadi/orizzonte-e-fine-del-mondo/", en: "/en/cerchi/triads/horizon-and-the-end-of-the-world/" },
  "/cerchi/triadi/uomo-e-destino-degli-strumenti/": { it: "/cerchi/triadi/uomo-e-destino-degli-strumenti/", en: "/en/cerchi/triads/humanity-and-the-fate-of-tools/" },
  "/cerchi/triadi/lasciare-il-mondo-la-ricerca-di-dio/": { it: "/cerchi/triadi/lasciare-il-mondo-la-ricerca-di-dio/", en: "/en/cerchi/triads/leaving-the-world-the-search-for-god/" },
  "/en/cerchi/triads/horizon-and-the-end-of-the-world/": { it: "/cerchi/triadi/orizzonte-e-fine-del-mondo/", en: "/en/cerchi/triads/horizon-and-the-end-of-the-world/" },
  "/en/cerchi/triads/humanity-and-the-fate-of-tools/": { it: "/cerchi/triadi/uomo-e-destino-degli-strumenti/", en: "/en/cerchi/triads/humanity-and-the-fate-of-tools/" },
  "/en/cerchi/triads/leaving-the-world-the-search-for-god/": { it: "/cerchi/triadi/lasciare-il-mondo-la-ricerca-di-dio/", en: "/en/cerchi/triads/leaving-the-world-the-search-for-god/" },
  "/cerchi/guide/ernesto-de-martino-presenza-abitare-il-mondo/": { it: "/cerchi/guide/ernesto-de-martino-presenza-abitare-il-mondo/", en: "/en/cerchi/guides/ernesto-de-martino-presence-inhabiting-the-world/" },
  "/en/cerchi/guides/ernesto-de-martino-presence-inhabiting-the-world/": { it: "/cerchi/guide/ernesto-de-martino-presenza-abitare-il-mondo/", en: "/en/cerchi/guides/ernesto-de-martino-presence-inhabiting-the-world/" },
  "/cerchi/guide/filippo-tommaso-marinetti-rivoluzione-sensibilita-futuro/": { it: "/cerchi/guide/filippo-tommaso-marinetti-rivoluzione-sensibilita-futuro/", en: "/en/cerchi/guides/filippo-tommaso-marinetti-revolution-of-sensibility-future/" },
  "/en/cerchi/guides/filippo-tommaso-marinetti-revolution-of-sensibility-future/": { it: "/cerchi/guide/filippo-tommaso-marinetti-rivoluzione-sensibilita-futuro/", en: "/en/cerchi/guides/filippo-tommaso-marinetti-revolution-of-sensibility-future/" },
  "/cerchi/guide/tommaso-campanella-natura-sapere-costruzione-del-mondo/": { it: "/cerchi/guide/tommaso-campanella-natura-sapere-costruzione-del-mondo/", en: "/en/cerchi/guides/tommaso-campanella-nature-knowledge-making-of-the-world/" },
  "/en/cerchi/guides/tommaso-campanella-nature-knowledge-making-of-the-world/": { it: "/cerchi/guide/tommaso-campanella-natura-sapere-costruzione-del-mondo/", en: "/en/cerchi/guides/tommaso-campanella-nature-knowledge-making-of-the-world/" },
  "/cerchi/guide/susan-sontag-immagini-responsabilita-sguardo/": { it: "/cerchi/guide/susan-sontag-immagini-responsabilita-sguardo/", en: "/en/cerchi/guides/susan-sontag-images-responsibility-of-looking/" },
  "/en/cerchi/guides/susan-sontag-images-responsibility-of-looking/": { it: "/cerchi/guide/susan-sontag-immagini-responsabilita-sguardo/", en: "/en/cerchi/guides/susan-sontag-images-responsibility-of-looking/" },
  "/cerchi/guide/john-berger-sguardo-proprieta-mondo-visibile/": { it: "/cerchi/guide/john-berger-sguardo-proprieta-mondo-visibile/", en: "/en/cerchi/guides/john-berger-gaze-property-visible-world/" },
  "/en/cerchi/guides/john-berger-gaze-property-visible-world/": { it: "/cerchi/guide/john-berger-sguardo-proprieta-mondo-visibile/", en: "/en/cerchi/guides/john-berger-gaze-property-visible-world/" },
  "/cerchi/guide/walter-benjamin-percezione-tecnica-memoria/": { it: "/cerchi/guide/walter-benjamin-percezione-tecnica-memoria/", en: "/en/cerchi/guides/walter-benjamin-perception-technology-memory/" },
  "/en/cerchi/guides/walter-benjamin-perception-technology-memory/": { it: "/cerchi/guide/walter-benjamin-percezione-tecnica-memoria/", en: "/en/cerchi/guides/walter-benjamin-perception-technology-memory/" },
  "/cerchi/triadi/legge-colpa-punizione/": { it: "/cerchi/triadi/legge-colpa-punizione/", en: "/en/cerchi/triads/law-guilt-punishment/" },
  "/en/cerchi/triads/law-guilt-punishment/": { it: "/cerchi/triadi/legge-colpa-punizione/", en: "/en/cerchi/triads/law-guilt-punishment/" },
  "/cerchi/triadi/immagine-sguardo-e-responsabilita/": { it: "/cerchi/triadi/immagine-sguardo-e-responsabilita/", en: "/en/cerchi/triads/images-looking-and-responsibility/" },
  "/en/cerchi/triads/images-looking-and-responsibility/": { it: "/cerchi/triadi/immagine-sguardo-e-responsabilita/", en: "/en/cerchi/triads/images-looking-and-responsibility/" },
  "/cerchi/guide/cesare-beccaria-limite-diritto-punire/": { it: "/cerchi/guide/cesare-beccaria-limite-diritto-punire/", en: "/en/cerchi/guides/cesare-beccaria-limits-right-to-punish/" },
  "/en/cerchi/guides/cesare-beccaria-limits-right-to-punish/": { it: "/cerchi/guide/cesare-beccaria-limite-diritto-punire/", en: "/en/cerchi/guides/cesare-beccaria-limits-right-to-punish/" },
  "/cerchi/guide/michel-foucault-la-vita-sotto-esame/": { it: "/cerchi/guide/michel-foucault-la-vita-sotto-esame/", en: "/en/cerchi/guides/michel-foucault-life-under-examination/" },
  "/en/cerchi/guides/michel-foucault-life-under-examination/": { it: "/cerchi/guide/michel-foucault-la-vita-sotto-esame/", en: "/en/cerchi/guides/michel-foucault-life-under-examination/" },
  "/cerchi/guide/sofocle-legge-colpa-limite-citta/": { it: "/cerchi/guide/sofocle-legge-colpa-limite-citta/", en: "/en/cerchi/guides/sophocles-law-guilt-limits-city/" },
  "/en/cerchi/guides/sophocles-law-guilt-limits-city/": { it: "/cerchi/guide/sofocle-legge-colpa-limite-citta/", en: "/en/cerchi/guides/sophocles-law-guilt-limits-city/" },
  "/cerchi/guide/john-maynard-keynes-economia-futuro-incerto/": { it: "/cerchi/guide/john-maynard-keynes-economia-futuro-incerto/", en: "/en/cerchi/guides/john-maynard-keynes-economy-of-an-uncertain-future/" },
  "/en/cerchi/guides/john-maynard-keynes-economy-of-an-uncertain-future/": { it: "/cerchi/guide/john-maynard-keynes-economia-futuro-incerto/", en: "/en/cerchi/guides/john-maynard-keynes-economy-of-an-uncertain-future/" },
  "/cerchi/guide/rachel-carson-la-vita-dopo-l-intervento/": { it: "/cerchi/guide/rachel-carson-la-vita-dopo-l-intervento/", en: "/en/cerchi/guides/rachel-carson-life-after-the-intervention/" },
  "/en/cerchi/guides/rachel-carson-life-after-the-intervention/": { it: "/cerchi/guide/rachel-carson-la-vita-dopo-l-intervento/", en: "/en/cerchi/guides/rachel-carson-life-after-the-intervention/" },
  "/cerchi/guide/edgar-morin-la-conoscenza-e-i-suoi-punti-ciechi/": { it: "/cerchi/guide/edgar-morin-la-conoscenza-e-i-suoi-punti-ciechi/", en: "/en/cerchi/guides/edgar-morin-knowledge-and-its-blind-spots/" },
  "/en/cerchi/guides/edgar-morin-knowledge-and-its-blind-spots/": { it: "/cerchi/guide/edgar-morin-la-conoscenza-e-i-suoi-punti-ciechi/", en: "/en/cerchi/guides/edgar-morin-knowledge-and-its-blind-spots/" },
  "/cerchi/guide/adriano-olivetti-la-comunita-e-il-potere/": { it: "/cerchi/guide/adriano-olivetti-la-comunita-e-il-potere/", en: "/en/cerchi/guides/adriano-olivetti-community-power/" },
  "/en/cerchi/guides/adriano-olivetti-community-power/": { it: "/cerchi/guide/adriano-olivetti-la-comunita-e-il-potere/", en: "/en/cerchi/guides/adriano-olivetti-community-power/" },
  "/cerchi/guide/aristide-merloni-impresa-lavoro-destino-luoghi/": { it: "/cerchi/guide/aristide-merloni-impresa-lavoro-destino-luoghi/", en: "/en/cerchi/guides/aristide-merloni-enterprise-fate-of-places/" },
  "/en/cerchi/guides/aristide-merloni-enterprise-fate-of-places/": { it: "/cerchi/guide/aristide-merloni-impresa-lavoro-destino-luoghi/", en: "/en/cerchi/guides/aristide-merloni-enterprise-fate-of-places/" },
  "/cerchi/guide/enrico-mattei-energia-impresa-pubblica-autonomia/": { it: "/cerchi/guide/enrico-mattei-energia-impresa-pubblica-autonomia/", en: "/en/cerchi/guides/enrico-mattei-energy-public-enterprise-autonomy/" },
  "/en/cerchi/guides/enrico-mattei-energy-public-enterprise-autonomy/": { it: "/cerchi/guide/enrico-mattei-energia-impresa-pubblica-autonomia/", en: "/en/cerchi/guides/enrico-mattei-energy-public-enterprise-autonomy/" },
  "/": { it: "/", en: "/en/" },
  "/cerchi/": { it: "/cerchi/", en: "/en/cerchi/" },
  "/cerchi/triadi/": { it: "/cerchi/triadi/", en: "/en/cerchi/triads/" },
  "/temi/": { it: "/temi/", en: "/en/themes/" },
  "/cerchi/guide/alessandro-manzoni-lingua-storia-responsabilita/": { it: "/cerchi/guide/alessandro-manzoni-lingua-storia-responsabilita/", en: "/en/cerchi/guides/alessandro-manzoni-language-history-responsibility/" },
  "/cerchi/guide/carlo-collodi-formazione-prova-mondo/": { it: "/cerchi/guide/carlo-collodi-formazione-prova-mondo/", en: "/en/cerchi/guides/carlo-collodi-pinocchio-education-desire-judgment/" },
  "/cerchi/guide/pier-paolo-pasolini-mutazione-antropologica-omologazione/": { it: "/cerchi/guide/pier-paolo-pasolini-mutazione-antropologica-omologazione/", en: "/en/cerchi/guides/pier-paolo-pasolini-anthropological-mutation-consumer-culture/" },
  "/cerchi/guide/tucidide-guerra-potenza-crisi-della-parola/": { it: "/cerchi/guide/tucidide-guerra-potenza-crisi-della-parola/", en: "/en/cerchi/guides/thucydides-war-power-crisis-of-language/" },
  "/cerchi/guide/carl-schmitt-decisione-eccezione-ordine-politico/": { it: "/cerchi/guide/carl-schmitt-decisione-eccezione-ordine-politico/", en: "/en/cerchi/guides/carl-schmitt-decision-exception-political-order/" },
  "/cerchi/guide/carl-von-clausewitz-guerra-politica-limiti-della-forza/": { it: "/cerchi/guide/carl-von-clausewitz-guerra-politica-limiti-della-forza/", en: "/en/cerchi/guides/carl-von-clausewitz-war-politics-limits-of-force/" },
  "/cerchi/guide/epicuro-desiderio-paura-liberta-prima-della-scelta/": { it: "/cerchi/guide/epicuro-desiderio-paura-liberta-prima-della-scelta/", en: "/en/cerchi/guides/epicurus-desire-fear-freedom-before-choice/" },
  "/cerchi/guide/gabriel-tarde-imitazione-credenza-desiderio/": { it: "/cerchi/guide/gabriel-tarde-imitazione-credenza-desiderio/", en: "/en/cerchi/guides/gabriel-tarde-imitation-belief-desire/" },
  "/cerchi/guide/daniel-kahneman-giudizio-bias-decisione-sotto-incertezza/": { it: "/cerchi/guide/daniel-kahneman-giudizio-bias-decisione-sotto-incertezza/", en: "/en/cerchi/guides/daniel-kahneman-judgment-bias-decision-under-uncertainty/" },
  "/cerchi/guide/lucrezio-atomi-immagini-poesia-della-natura/": { it: "/cerchi/guide/lucrezio-atomi-immagini-poesia-della-natura/", en: "/en/cerchi/guides/lucretius-atoms-images-poetry-of-nature/" },
  "/cerchi/guide/marshall-mcluhan-media-percezione-ambienti-invisibili/": { it: "/cerchi/guide/marshall-mcluhan-media-percezione-ambienti-invisibili/", en: "/en/cerchi/guides/marshall-mcluhan-media-perception-invisible-environments/" },
  "/cerchi/guide/claude-shannon-informazione-rumore-limiti-della-trasmissione/": { it: "/cerchi/guide/claude-shannon-informazione-rumore-limiti-della-trasmissione/", en: "/en/cerchi/guides/claude-shannon-information-noise-limits-of-transmission/" },
  "/cerchi/guide/platone-vita-opere-pensiero/": { it: "/cerchi/guide/platone-vita-opere-pensiero/", en: "/en/cerchi/guides/plato-ideas-truth-power/" },
  "/cerchi/guide/dante-vita-opere-commedia-esilio/": { it: "/cerchi/guide/dante-vita-opere-commedia-esilio/", en: "/en/cerchi/guides/dante-exile-language-divine-comedy/" },
  "/cerchi/guide/machiavelli-vita-opere-pensiero-politico/": { it: "/cerchi/guide/machiavelli-vita-opere-pensiero-politico/", en: "/en/cerchi/guides/machiavelli-power-state-effectual-truth/" },
  "/cerchi/guide/marx-vita-opere-pensiero/": { it: "/cerchi/guide/marx-vita-opere-pensiero/", en: "/en/cerchi/guides/karl-marx-capital-labor-alienation/" },
  "/cerchi/guide/nietzsche-vita-opere-pensiero/": { it: "/cerchi/guide/nietzsche-vita-opere-pensiero/", en: "/en/cerchi/guides/friedrich-nietzsche-nihilism-values-death-of-god/" },
  "/cerchi/guide/leopardi-desiderio-infinito-modernita/": { it: "/cerchi/guide/leopardi-desiderio-infinito-modernita/", en: "/en/cerchi/guides/giacomo-leopardi-desire-infinity-modernity/" },
  "/cerchi/guide/seneca-dominio-tempo-morte/": { it: "/cerchi/guide/seneca-dominio-tempo-morte/", en: "/en/cerchi/guides/seneca-time-self-mastery-death/" },
  "/cerchi/guide/aristotele-forma-fine-realta/": { it: "/cerchi/guide/aristotele-forma-fine-realta/", en: "/en/cerchi/guides/aristotle-form-purpose-actuality/" },
  "/cerchi/guide/weber-razionalizzazione-potere-disincanto/": { it: "/cerchi/guide/weber-razionalizzazione-potere-disincanto/", en: "/en/cerchi/guides/max-weber-rationalization-power-disenchantment/" },
  "/cerchi/guide/freud-inconscio-desiderio-civilta/": { it: "/cerchi/guide/freud-inconscio-desiderio-civilta/", en: "/en/cerchi/guides/sigmund-freud-unconscious-desire-civilization/" },
  "/cerchi/guide/gramsci-egemonia-cultura-senso-comune/": { it: "/cerchi/guide/gramsci-egemonia-cultura-senso-comune/", en: "/en/cerchi/guides/antonio-gramsci-hegemony-culture-common-sense/" },
  "/cerchi/guide/hobbes-paura-sovranita-ordine-politico/": { it: "/cerchi/guide/hobbes-paura-sovranita-ordine-politico/", en: "/en/cerchi/guides/thomas-hobbes-fear-sovereignty-political-order/" },
  "/cerchi/guide/averroe-ragione-interpretazione-legge/": { it: "/cerchi/guide/averroe-ragione-interpretazione-legge/", en: "/en/cerchi/guides/averroes-reason-interpretation-law/" },
  "/cerchi/guide/simmel-denaro-metropoli-individualita/": { it: "/cerchi/guide/simmel-denaro-metropoli-individualita/", en: "/en/cerchi/guides/georg-simmel-money-metropolis-individuality/" },
  "/cerchi/guide/adam-smith-scambio-simpatia-ricchezza/": { it: "/cerchi/guide/adam-smith-scambio-simpatia-ricchezza/", en: "/en/cerchi/guides/adam-smith-exchange-sympathy-wealth/" },
  "/cerchi/guide/cicerone-repubblica-legge-parola-civile/": { it: "/cerchi/guide/cicerone-repubblica-legge-parola-civile/", en: "/en/cerchi/guides/cicero-republic-law-civic-speech/" },
  "/cerchi/guide/alexis-de-tocqueville-democrazia-opinione-liberta/": { it: "/cerchi/guide/alexis-de-tocqueville-democrazia-opinione-liberta/", en: "/en/cerchi/guides/alexis-de-tocqueville-democracy-opinion-liberty/" },
  "/cerchi/guide/nicolas-de-condorcet-istruzione-progresso-decisione/": { it: "/cerchi/guide/nicolas-de-condorcet-istruzione-progresso-decisione/", en: "/en/cerchi/guides/nicolas-de-condorcet-education-progress-decision/" },
  "/cerchi/guide/polibio-costituzione-potenza-decadenza/": { it: "/cerchi/guide/polibio-costituzione-potenza-decadenza/", en: "/en/cerchi/guides/polybius-constitution-power-decline/" },
  "/cerchi/guide/gaetano-mosca-classe-politica-organizzazione-governo-reale/": { it: "/cerchi/guide/gaetano-mosca-classe-politica-organizzazione-governo-reale/", en: "/en/cerchi/guides/gaetano-mosca-political-class-organization-real-government/" },
  "/cerchi/guide/vilfredo-pareto-elite-residui-circolazione/": { it: "/cerchi/guide/vilfredo-pareto-elite-residui-circolazione/", en: "/en/cerchi/guides/vilfredo-pareto-elites-residues-circulation/" },
  "/en/": { it: "/", en: "/en/" },
  "/en/cerchi/": { it: "/cerchi/", en: "/en/cerchi/" },
  "/en/cerchi/triads/": { it: "/cerchi/triadi/", en: "/en/cerchi/triads/" },
  "/en/themes/": { it: "/temi/", en: "/en/themes/" },
  "/en/cerchi/guides/alessandro-manzoni-language-history-responsibility/": { it: "/cerchi/guide/alessandro-manzoni-lingua-storia-responsabilita/", en: "/en/cerchi/guides/alessandro-manzoni-language-history-responsibility/" },
  "/en/cerchi/guides/carlo-collodi-pinocchio-education-desire-judgment/": { it: "/cerchi/guide/carlo-collodi-formazione-prova-mondo/", en: "/en/cerchi/guides/carlo-collodi-pinocchio-education-desire-judgment/" },
  "/en/cerchi/guides/pier-paolo-pasolini-anthropological-mutation-consumer-culture/": { it: "/cerchi/guide/pier-paolo-pasolini-mutazione-antropologica-omologazione/", en: "/en/cerchi/guides/pier-paolo-pasolini-anthropological-mutation-consumer-culture/" },
  "/en/cerchi/guides/thucydides-war-power-crisis-of-language/": { it: "/cerchi/guide/tucidide-guerra-potenza-crisi-della-parola/", en: "/en/cerchi/guides/thucydides-war-power-crisis-of-language/" },
  "/en/cerchi/guides/carl-schmitt-decision-exception-political-order/": { it: "/cerchi/guide/carl-schmitt-decisione-eccezione-ordine-politico/", en: "/en/cerchi/guides/carl-schmitt-decision-exception-political-order/" },
  "/en/cerchi/guides/carl-von-clausewitz-war-politics-limits-of-force/": { it: "/cerchi/guide/carl-von-clausewitz-guerra-politica-limiti-della-forza/", en: "/en/cerchi/guides/carl-von-clausewitz-war-politics-limits-of-force/" },
  "/en/cerchi/guides/epicurus-desire-fear-freedom-before-choice/": { it: "/cerchi/guide/epicuro-desiderio-paura-liberta-prima-della-scelta/", en: "/en/cerchi/guides/epicurus-desire-fear-freedom-before-choice/" },
  "/en/cerchi/guides/gabriel-tarde-imitation-belief-desire/": { it: "/cerchi/guide/gabriel-tarde-imitazione-credenza-desiderio/", en: "/en/cerchi/guides/gabriel-tarde-imitation-belief-desire/" },
  "/en/cerchi/guides/daniel-kahneman-judgment-bias-decision-under-uncertainty/": { it: "/cerchi/guide/daniel-kahneman-giudizio-bias-decisione-sotto-incertezza/", en: "/en/cerchi/guides/daniel-kahneman-judgment-bias-decision-under-uncertainty/" },
  "/en/cerchi/guides/lucretius-atoms-images-poetry-of-nature/": { it: "/cerchi/guide/lucrezio-atomi-immagini-poesia-della-natura/", en: "/en/cerchi/guides/lucretius-atoms-images-poetry-of-nature/" },
  "/en/cerchi/guides/marshall-mcluhan-media-perception-invisible-environments/": { it: "/cerchi/guide/marshall-mcluhan-media-percezione-ambienti-invisibili/", en: "/en/cerchi/guides/marshall-mcluhan-media-perception-invisible-environments/" },
  "/en/cerchi/guides/claude-shannon-information-noise-limits-of-transmission/": { it: "/cerchi/guide/claude-shannon-informazione-rumore-limiti-della-trasmissione/", en: "/en/cerchi/guides/claude-shannon-information-noise-limits-of-transmission/" },
  "/en/cerchi/guides/plato-ideas-truth-power/": { it: "/cerchi/guide/platone-vita-opere-pensiero/", en: "/en/cerchi/guides/plato-ideas-truth-power/" },
  "/en/cerchi/guides/dante-exile-language-divine-comedy/": { it: "/cerchi/guide/dante-vita-opere-commedia-esilio/", en: "/en/cerchi/guides/dante-exile-language-divine-comedy/" },
  "/en/cerchi/guides/machiavelli-power-state-effectual-truth/": { it: "/cerchi/guide/machiavelli-vita-opere-pensiero-politico/", en: "/en/cerchi/guides/machiavelli-power-state-effectual-truth/" },
  "/en/cerchi/guides/karl-marx-capital-labor-alienation/": { it: "/cerchi/guide/marx-vita-opere-pensiero/", en: "/en/cerchi/guides/karl-marx-capital-labor-alienation/" },
  "/en/cerchi/guides/friedrich-nietzsche-nihilism-values-death-of-god/": { it: "/cerchi/guide/nietzsche-vita-opere-pensiero/", en: "/en/cerchi/guides/friedrich-nietzsche-nihilism-values-death-of-god/" },
  "/en/cerchi/guides/giacomo-leopardi-desire-infinity-modernity/": { it: "/cerchi/guide/leopardi-desiderio-infinito-modernita/", en: "/en/cerchi/guides/giacomo-leopardi-desire-infinity-modernity/" },
  "/en/cerchi/guides/seneca-time-self-mastery-death/": { it: "/cerchi/guide/seneca-dominio-tempo-morte/", en: "/en/cerchi/guides/seneca-time-self-mastery-death/" },
  "/en/cerchi/guides/aristotle-form-purpose-actuality/": { it: "/cerchi/guide/aristotele-forma-fine-realta/", en: "/en/cerchi/guides/aristotle-form-purpose-actuality/" },
  "/en/cerchi/guides/max-weber-rationalization-power-disenchantment/": { it: "/cerchi/guide/weber-razionalizzazione-potere-disincanto/", en: "/en/cerchi/guides/max-weber-rationalization-power-disenchantment/" },
  "/en/cerchi/guides/sigmund-freud-unconscious-desire-civilization/": { it: "/cerchi/guide/freud-inconscio-desiderio-civilta/", en: "/en/cerchi/guides/sigmund-freud-unconscious-desire-civilization/" },
  "/en/cerchi/guides/antonio-gramsci-hegemony-culture-common-sense/": { it: "/cerchi/guide/gramsci-egemonia-cultura-senso-comune/", en: "/en/cerchi/guides/antonio-gramsci-hegemony-culture-common-sense/" },
  "/en/cerchi/guides/thomas-hobbes-fear-sovereignty-political-order/": { it: "/cerchi/guide/hobbes-paura-sovranita-ordine-politico/", en: "/en/cerchi/guides/thomas-hobbes-fear-sovereignty-political-order/" },
  "/en/cerchi/guides/averroes-reason-interpretation-law/": { it: "/cerchi/guide/averroe-ragione-interpretazione-legge/", en: "/en/cerchi/guides/averroes-reason-interpretation-law/" },
  "/en/cerchi/guides/georg-simmel-money-metropolis-individuality/": { it: "/cerchi/guide/simmel-denaro-metropoli-individualita/", en: "/en/cerchi/guides/georg-simmel-money-metropolis-individuality/" },
  "/en/cerchi/guides/adam-smith-exchange-sympathy-wealth/": { it: "/cerchi/guide/adam-smith-scambio-simpatia-ricchezza/", en: "/en/cerchi/guides/adam-smith-exchange-sympathy-wealth/" },
  "/en/cerchi/guides/cicero-republic-law-civic-speech/": { it: "/cerchi/guide/cicerone-repubblica-legge-parola-civile/", en: "/en/cerchi/guides/cicero-republic-law-civic-speech/" },
  "/en/cerchi/guides/alexis-de-tocqueville-democracy-opinion-liberty/": { it: "/cerchi/guide/alexis-de-tocqueville-democrazia-opinione-liberta/", en: "/en/cerchi/guides/alexis-de-tocqueville-democracy-opinion-liberty/" },
  "/en/cerchi/guides/nicolas-de-condorcet-education-progress-decision/": { it: "/cerchi/guide/nicolas-de-condorcet-istruzione-progresso-decisione/", en: "/en/cerchi/guides/nicolas-de-condorcet-education-progress-decision/" },
  "/en/cerchi/guides/polybius-constitution-power-decline/": { it: "/cerchi/guide/polibio-costituzione-potenza-decadenza/", en: "/en/cerchi/guides/polybius-constitution-power-decline/" },
  "/en/cerchi/guides/gaetano-mosca-political-class-organization-real-government/": { it: "/cerchi/guide/gaetano-mosca-classe-politica-organizzazione-governo-reale/", en: "/en/cerchi/guides/gaetano-mosca-political-class-organization-real-government/" },
  "/en/cerchi/guides/vilfredo-pareto-elites-residues-circulation/": { it: "/cerchi/guide/vilfredo-pareto-elite-residui-circolazione/", en: "/en/cerchi/guides/vilfredo-pareto-elites-residues-circulation/" },
  "/en.html": { it: "/", en: "/en/positioning/" },
  "/metodo-ai.html": { it: "/", en: "/en/method/" },
  "/strumenti.html": { it: "/", en: "/en/system/" }
};

const normalizeLanguagePath = (pathname) => pathname.replace(/\/index\.html$/, "/") || "/";
const currentLanguagePath = normalizeLanguagePath(window.location.pathname);
const isEnglishPath = currentLanguagePath.startsWith("/en/");
const explicitLanguagePair = bilingualPairs[currentLanguagePath];
const languageTargets = explicitLanguagePair || (isEnglishPath
  ? { it: "/", en: currentLanguagePath }
  : { it: currentLanguagePath, en: "/en/" });

document.querySelectorAll('.primary-nav a, .footer-nav a').forEach((link) => {
  const raw = link.getAttribute('href');
  if (!raw || /^(?:https?:|mailto:|tel:|#)/.test(raw)) return;
  const path = normalizeLanguagePath(new URL(raw, window.location.href).pathname);
  const migration = {
    "/en.html": "/en/positioning/",
    "/metodo-ai.html": "/en/method/",
    "/strumenti.html": "/en/system/"
  }[path];
  if (migration) link.setAttribute('href', migration);
});

const primaryNavList = document.querySelector('.primary-nav-list');
if (primaryNavList && !primaryNavList.querySelector('[data-language-switcher]')) {
  const item = document.createElement('li');
  item.className = 'primary-nav-item language-switcher';
  item.dataset.languageSwitcher = '';
  item.setAttribute('aria-label', 'Language');
  item.innerHTML = `<a class="language-switcher-link${document.documentElement.lang.startsWith('it') ? ' active' : ''}" href="${languageTargets.it}" lang="it" hreflang="it">IT</a><span aria-hidden="true">|</span><a class="language-switcher-link${document.documentElement.lang.startsWith('en') ? ' active' : ''}" href="${languageTargets.en}" lang="en" hreflang="en">EN</a>`;
  if (!explicitLanguagePair && !isEnglishPath) {
    item.querySelector('a[lang="en"]')?.setAttribute('title', 'English home — this page does not have an English edition yet');
  }
  primaryNavList.appendChild(item);
}
