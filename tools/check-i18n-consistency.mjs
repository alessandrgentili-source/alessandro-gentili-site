import { readFile, access, readdir } from 'node:fs/promises';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../', import.meta.url));
const base = 'https://alessandro-gentili.it';
const presentation = 'en/system/the-separation-of-cognitive-powers/';
const experiment = 'en/system/reidentification/';
const experimentUrl = `${base}/${experiment}`;
const presentationUrl = `${base}/${presentation}`;

const assert = (condition, message) => {
  if (!condition) throw new Error(message);
};
const read = (path) => readFile(join(root, path), 'utf8');

const pages = [
  { path: 'en/cerchi/triads/state-enterprise-and-community/index.html', url: `${base}/en/cerchi/triads/state-enterprise-and-community/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/saint-sylvester-guzzolini/index.html', url: `${base}/en/cerchi/guides/saint-sylvester-guzzolini/`, it: `${base}/cerchi/guide/san-silvestro-guzzolini/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/francis-of-assisi-search-that-strips-itself-bare/index.html', url: `${base}/en/cerchi/guides/francis-of-assisi-search-that-strips-itself-bare/`, it: `${base}/cerchi/guide/francesco-d-assisi-la-ricerca-che-si-spoglia/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/benedict-of-nursia-search-for-god-life-in-common/index.html', url: `${base}/en/cerchi/guides/benedict-of-nursia-search-for-god-life-in-common/`, it: `${base}/cerchi/guide/benedetto-da-norcia-ricerca-di-dio-vita-comune/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/ivan-illich-tools-autonomy-radical-monopoly/index.html', url: `${base}/en/cerchi/guides/ivan-illich-tools-autonomy-radical-monopoly/`, it: `${base}/cerchi/guide/ivan-illich-strumenti-autonomia-monopolio-radicale/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/gilbert-simondon-genesis-technical-objects-technical-culture/index.html', url: `${base}/en/cerchi/guides/gilbert-simondon-genesis-technical-objects-technical-culture/`, it: `${base}/cerchi/guide/gilbert-simondon-genesi-oggetti-cultura-tecnica/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/alessandro-volta-electricity-instruments-experimental-evidence/index.html', url: `${base}/en/cerchi/guides/alessandro-volta-electricity-instruments-experimental-evidence/`, it: `${base}/cerchi/guide/alessandro-volta-elettricita-strumenti-costruzione-prova/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/triads/horizon-and-the-end-of-the-world/index.html', url: `${base}/en/cerchi/triads/horizon-and-the-end-of-the-world/`, it: `${base}/cerchi/triadi/orizzonte-e-fine-del-mondo/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/triads/humanity-and-the-fate-of-tools/index.html', url: `${base}/en/cerchi/triads/humanity-and-the-fate-of-tools/`, it: `${base}/cerchi/triadi/uomo-e-destino-degli-strumenti/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/triads/leaving-the-world-the-search-for-god/index.html', url: `${base}/en/cerchi/triads/leaving-the-world-the-search-for-god/`, it: `${base}/cerchi/triadi/lasciare-il-mondo-la-ricerca-di-dio/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/ernesto-de-martino-presence-inhabiting-the-world/index.html', url: `${base}/en/cerchi/guides/ernesto-de-martino-presence-inhabiting-the-world/`, it: `${base}/cerchi/guide/ernesto-de-martino-presenza-abitare-il-mondo/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/filippo-tommaso-marinetti-revolution-of-sensibility-future/index.html', url: `${base}/en/cerchi/guides/filippo-tommaso-marinetti-revolution-of-sensibility-future/`, it: `${base}/cerchi/guide/filippo-tommaso-marinetti-rivoluzione-sensibilita-futuro/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/tommaso-campanella-nature-knowledge-making-of-the-world/index.html', url: `${base}/en/cerchi/guides/tommaso-campanella-nature-knowledge-making-of-the-world/`, it: `${base}/cerchi/guide/tommaso-campanella-natura-sapere-costruzione-del-mondo/`, type: 'Article', breadcrumb: true },
  { path: 'en/sistema/the-grace-of-gestures/index.html', url: `${base}/en/sistema/the-grace-of-gestures/`, it: `${base}/leggere-il-sistema/la-grazia-dei-gesti/`, type: 'Article', breadcrumb: true },
  { path: 'en/sistema/the-dignity-of-silence/index.html', url: `${base}/en/sistema/the-dignity-of-silence/`, it: `${base}/leggere-il-sistema/la-dignita-del-silenzio/`, type: 'Article', breadcrumb: true },
  { path: 'en/sistema/index.html', url: `${base}/en/sistema/`, it: `${base}/leggere-il-sistema/`, type: 'WebPage' },
  { path: 'en/sistema/at-second-glance/index.html', url: `${base}/en/sistema/at-second-glance/`, it: `${base}/leggere-il-sistema/al-secondo-sguardo/`, type: 'Article' },
  { path: 'en/sistema/the-empty-seat/index.html', url: `${base}/en/sistema/the-empty-seat/`, it: `${base}/leggere-il-sistema/il-posto-libero/`, type: 'CreativeWork' },
  { path: 'en/editorial-project/presence/index.html', url: `${base}/en/editorial-project/presence/`, it: `${base}/progetto-editoriale/la-presenza/`, type: 'Article', breadcrumb: true },
  { path: 'en/editorial-project/index.html', url: `${base}/en/editorial-project/`, it: `${base}/progetto-editoriale/`, type: 'WebPage' },
  { path: 'en/cerchi/knots/index.html', url: `${base}/en/cerchi/knots/`, it: `${base}/cerchi/nodi/`, type: 'CollectionPage', breadcrumb: true },
  { path: 'en/cerchi/knots/knot-01/index.html', url: `${base}/en/cerchi/knots/knot-01/`, it: `${base}/cerchi/nodi/nodo-01/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/triads/law-guilt-punishment/index.html', url: `${base}/en/cerchi/triads/law-guilt-punishment/`, it: `${base}/cerchi/triadi/legge-colpa-punizione/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/triads/images-looking-and-responsibility/index.html', url: `${base}/en/cerchi/triads/images-looking-and-responsibility/`, it: `${base}/cerchi/triadi/immagine-sguardo-e-responsabilita/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/cesare-beccaria-limits-right-to-punish/index.html', url: `${base}/en/cerchi/guides/cesare-beccaria-limits-right-to-punish/`, it: `${base}/cerchi/guide/cesare-beccaria-limite-diritto-punire/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/michel-foucault-life-under-examination/index.html', url: `${base}/en/cerchi/guides/michel-foucault-life-under-examination/`, it: `${base}/cerchi/guide/michel-foucault-la-vita-sotto-esame/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/sophocles-law-guilt-limits-city/index.html', url: `${base}/en/cerchi/guides/sophocles-law-guilt-limits-city/`, it: `${base}/cerchi/guide/sofocle-legge-colpa-limite-citta/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/john-maynard-keynes-economy-of-an-uncertain-future/index.html', url: `${base}/en/cerchi/guides/john-maynard-keynes-economy-of-an-uncertain-future/`, it: `${base}/cerchi/guide/john-maynard-keynes-economia-futuro-incerto/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/rachel-carson-life-after-the-intervention/index.html', url: `${base}/en/cerchi/guides/rachel-carson-life-after-the-intervention/`, it: `${base}/cerchi/guide/rachel-carson-la-vita-dopo-l-intervento/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/edgar-morin-knowledge-and-its-blind-spots/index.html', url: `${base}/en/cerchi/guides/edgar-morin-knowledge-and-its-blind-spots/`, it: `${base}/cerchi/guide/edgar-morin-la-conoscenza-e-i-suoi-punti-ciechi/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/adriano-olivetti-community-power/index.html', url: `${base}/en/cerchi/guides/adriano-olivetti-community-power/`, it: `${base}/cerchi/guide/adriano-olivetti-la-comunita-e-il-potere/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/aristide-merloni-enterprise-fate-of-places/index.html', url: `${base}/en/cerchi/guides/aristide-merloni-enterprise-fate-of-places/`, it: `${base}/cerchi/guide/aristide-merloni-impresa-lavoro-destino-luoghi/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/enrico-mattei-energy-public-enterprise-autonomy/index.html', url: `${base}/en/cerchi/guides/enrico-mattei-energy-public-enterprise-autonomy/`, it: `${base}/cerchi/guide/enrico-mattei-energia-impresa-pubblica-autonomia/`, type: 'Article', breadcrumb: true },
  { path: 'en/contact/index.html', url: `${base}/en/contact/` },
  { path: 'en/index.html', url: `${base}/en/`, it: `${base}/`, type: 'WebSite' },
  { path: 'en/cerchi/index.html', url: `${base}/en/cerchi/`, it: `${base}/cerchi/`, type: 'CollectionPage' },
  { path: 'en/cerchi/triads/index.html', url: `${base}/en/cerchi/triads/`, it: `${base}/cerchi/triadi/`, type: 'CollectionPage' },
  { path: 'en/notes/essay-23/index.html', url: `${base}/en/notes/essay-23/`, type: 'Article', breadcrumb: true },
  { path: 'en/themes/index.html', url: `${base}/en/themes/`, it: `${base}/temi/`, type: 'CollectionPage' },
  { path: 'en/positioning/index.html', url: `${base}/en/positioning/`, type: 'ProfilePage' },
  { path: 'en/method/index.html', url: `${base}/en/method/`, type: 'WebPage' },
  { path: 'en/method/the-separation-of-cognitive-powers/index.html', url: `${base}/en/method/the-separation-of-cognitive-powers/`, type: 'Article' },
  { path: 'en/system/index.html', url: `${base}/en/system/`, type: 'WebPage' },
  { path: `${experiment}index.html`, url: experimentUrl, it: `${experimentUrl}it.html`, defaultUrl: experimentUrl, type: 'CreativeWork' },
  { path: `${presentation}index.html`, url: presentationUrl, it: `${presentationUrl}it.html`, defaultUrl: presentationUrl, type: 'CreativeWork' },
  { path: 'en/cerchi/guides/alessandro-manzoni-language-history-responsibility/index.html', url: `${base}/en/cerchi/guides/alessandro-manzoni-language-history-responsibility/`, it: `${base}/cerchi/guide/alessandro-manzoni-lingua-storia-responsabilita/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/carlo-collodi-pinocchio-education-desire-judgment/index.html', url: `${base}/en/cerchi/guides/carlo-collodi-pinocchio-education-desire-judgment/`, it: `${base}/cerchi/guide/carlo-collodi-formazione-prova-mondo/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/pier-paolo-pasolini-anthropological-mutation-consumer-culture/index.html', url: `${base}/en/cerchi/guides/pier-paolo-pasolini-anthropological-mutation-consumer-culture/`, it: `${base}/cerchi/guide/pier-paolo-pasolini-mutazione-antropologica-omologazione/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/thucydides-war-power-crisis-of-language/index.html', url: `${base}/en/cerchi/guides/thucydides-war-power-crisis-of-language/`, it: `${base}/cerchi/guide/tucidide-guerra-potenza-crisi-della-parola/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/carl-schmitt-decision-exception-political-order/index.html', url: `${base}/en/cerchi/guides/carl-schmitt-decision-exception-political-order/`, it: `${base}/cerchi/guide/carl-schmitt-decisione-eccezione-ordine-politico/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/carl-von-clausewitz-war-politics-limits-of-force/index.html', url: `${base}/en/cerchi/guides/carl-von-clausewitz-war-politics-limits-of-force/`, it: `${base}/cerchi/guide/carl-von-clausewitz-guerra-politica-limiti-della-forza/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/epicurus-desire-fear-freedom-before-choice/index.html', url: `${base}/en/cerchi/guides/epicurus-desire-fear-freedom-before-choice/`, it: `${base}/cerchi/guide/epicuro-desiderio-paura-liberta-prima-della-scelta/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/gabriel-tarde-imitation-belief-desire/index.html', url: `${base}/en/cerchi/guides/gabriel-tarde-imitation-belief-desire/`, it: `${base}/cerchi/guide/gabriel-tarde-imitazione-credenza-desiderio/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/daniel-kahneman-judgment-bias-decision-under-uncertainty/index.html', url: `${base}/en/cerchi/guides/daniel-kahneman-judgment-bias-decision-under-uncertainty/`, it: `${base}/cerchi/guide/daniel-kahneman-giudizio-bias-decisione-sotto-incertezza/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/lucretius-atoms-images-poetry-of-nature/index.html', url: `${base}/en/cerchi/guides/lucretius-atoms-images-poetry-of-nature/`, it: `${base}/cerchi/guide/lucrezio-atomi-immagini-poesia-della-natura/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/marshall-mcluhan-media-perception-invisible-environments/index.html', url: `${base}/en/cerchi/guides/marshall-mcluhan-media-perception-invisible-environments/`, it: `${base}/cerchi/guide/marshall-mcluhan-media-percezione-ambienti-invisibili/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/claude-shannon-information-noise-limits-of-transmission/index.html', url: `${base}/en/cerchi/guides/claude-shannon-information-noise-limits-of-transmission/`, it: `${base}/cerchi/guide/claude-shannon-informazione-rumore-limiti-della-trasmissione/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/plato-ideas-truth-power/index.html', url: `${base}/en/cerchi/guides/plato-ideas-truth-power/`, it: `${base}/cerchi/guide/platone-vita-opere-pensiero/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/dante-exile-language-divine-comedy/index.html', url: `${base}/en/cerchi/guides/dante-exile-language-divine-comedy/`, it: `${base}/cerchi/guide/dante-vita-opere-commedia-esilio/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/machiavelli-power-state-effectual-truth/index.html', url: `${base}/en/cerchi/guides/machiavelli-power-state-effectual-truth/`, it: `${base}/cerchi/guide/machiavelli-vita-opere-pensiero-politico/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/karl-marx-capital-labor-alienation/index.html', url: `${base}/en/cerchi/guides/karl-marx-capital-labor-alienation/`, it: `${base}/cerchi/guide/marx-vita-opere-pensiero/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/friedrich-nietzsche-nihilism-values-death-of-god/index.html', url: `${base}/en/cerchi/guides/friedrich-nietzsche-nihilism-values-death-of-god/`, it: `${base}/cerchi/guide/nietzsche-vita-opere-pensiero/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/giacomo-leopardi-desire-infinity-modernity/index.html', url: `${base}/en/cerchi/guides/giacomo-leopardi-desire-infinity-modernity/`, it: `${base}/cerchi/guide/leopardi-desiderio-infinito-modernita/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/seneca-time-self-mastery-death/index.html', url: `${base}/en/cerchi/guides/seneca-time-self-mastery-death/`, it: `${base}/cerchi/guide/seneca-dominio-tempo-morte/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/aristotle-form-purpose-actuality/index.html', url: `${base}/en/cerchi/guides/aristotle-form-purpose-actuality/`, it: `${base}/cerchi/guide/aristotele-forma-fine-realta/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/max-weber-rationalization-power-disenchantment/index.html', url: `${base}/en/cerchi/guides/max-weber-rationalization-power-disenchantment/`, it: `${base}/cerchi/guide/weber-razionalizzazione-potere-disincanto/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/sigmund-freud-unconscious-desire-civilization/index.html', url: `${base}/en/cerchi/guides/sigmund-freud-unconscious-desire-civilization/`, it: `${base}/cerchi/guide/freud-inconscio-desiderio-civilta/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/antonio-gramsci-hegemony-culture-common-sense/index.html', url: `${base}/en/cerchi/guides/antonio-gramsci-hegemony-culture-common-sense/`, it: `${base}/cerchi/guide/gramsci-egemonia-cultura-senso-comune/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/thomas-hobbes-fear-sovereignty-political-order/index.html', url: `${base}/en/cerchi/guides/thomas-hobbes-fear-sovereignty-political-order/`, it: `${base}/cerchi/guide/hobbes-paura-sovranita-ordine-politico/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/averroes-reason-interpretation-law/index.html', url: `${base}/en/cerchi/guides/averroes-reason-interpretation-law/`, it: `${base}/cerchi/guide/averroe-ragione-interpretazione-legge/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/georg-simmel-money-metropolis-individuality/index.html', url: `${base}/en/cerchi/guides/georg-simmel-money-metropolis-individuality/`, it: `${base}/cerchi/guide/simmel-denaro-metropoli-individualita/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/adam-smith-exchange-sympathy-wealth/index.html', url: `${base}/en/cerchi/guides/adam-smith-exchange-sympathy-wealth/`, it: `${base}/cerchi/guide/adam-smith-scambio-simpatia-ricchezza/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/cicero-republic-law-civic-speech/index.html', url: `${base}/en/cerchi/guides/cicero-republic-law-civic-speech/`, it: `${base}/cerchi/guide/cicerone-repubblica-legge-parola-civile/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/alexis-de-tocqueville-democracy-opinion-liberty/index.html', url: `${base}/en/cerchi/guides/alexis-de-tocqueville-democracy-opinion-liberty/`, it: `${base}/cerchi/guide/alexis-de-tocqueville-democrazia-opinione-liberta/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/nicolas-de-condorcet-education-progress-decision/index.html', url: `${base}/en/cerchi/guides/nicolas-de-condorcet-education-progress-decision/`, it: `${base}/cerchi/guide/nicolas-de-condorcet-istruzione-progresso-decisione/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/polybius-constitution-power-decline/index.html', url: `${base}/en/cerchi/guides/polybius-constitution-power-decline/`, it: `${base}/cerchi/guide/polibio-costituzione-potenza-decadenza/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/gaetano-mosca-political-class-organization-real-government/index.html', url: `${base}/en/cerchi/guides/gaetano-mosca-political-class-organization-real-government/`, it: `${base}/cerchi/guide/gaetano-mosca-classe-politica-organizzazione-governo-reale/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/vilfredo-pareto-elites-residues-circulation/index.html', url: `${base}/en/cerchi/guides/vilfredo-pareto-elites-residues-circulation/`, it: `${base}/cerchi/guide/vilfredo-pareto-elite-residui-circolazione/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/walter-benjamin-perception-technology-memory/index.html', url: `${base}/en/cerchi/guides/walter-benjamin-perception-technology-memory/`, it: `${base}/cerchi/guide/walter-benjamin-percezione-tecnica-memoria/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/john-berger-gaze-property-visible-world/index.html', url: `${base}/en/cerchi/guides/john-berger-gaze-property-visible-world/`, it: `${base}/cerchi/guide/john-berger-sguardo-proprieta-mondo-visibile/`, type: 'Article', breadcrumb: true },
  { path: 'en/cerchi/guides/susan-sontag-images-responsibility-of-looking/index.html', url: `${base}/en/cerchi/guides/susan-sontag-images-responsibility-of-looking/`, it: `${base}/cerchi/guide/susan-sontag-immagini-responsabilita-sguardo/`, type: 'Article', breadcrumb: true }
];

const italianPairs = [
  { path: 'cerchi/guide/san-silvestro-guzzolini/index.html', it: `${base}/cerchi/guide/san-silvestro-guzzolini/`, en: `${base}/en/cerchi/guides/saint-sylvester-guzzolini/` },
  { path: 'cerchi/guide/francesco-d-assisi-la-ricerca-che-si-spoglia/index.html', it: `${base}/cerchi/guide/francesco-d-assisi-la-ricerca-che-si-spoglia/`, en: `${base}/en/cerchi/guides/francis-of-assisi-search-that-strips-itself-bare/` },
  { path: 'cerchi/guide/benedetto-da-norcia-ricerca-di-dio-vita-comune/index.html', it: `${base}/cerchi/guide/benedetto-da-norcia-ricerca-di-dio-vita-comune/`, en: `${base}/en/cerchi/guides/benedict-of-nursia-search-for-god-life-in-common/` },
  { path: 'cerchi/guide/ivan-illich-strumenti-autonomia-monopolio-radicale/index.html', it: `${base}/cerchi/guide/ivan-illich-strumenti-autonomia-monopolio-radicale/`, en: `${base}/en/cerchi/guides/ivan-illich-tools-autonomy-radical-monopoly/` },
  { path: 'cerchi/guide/gilbert-simondon-genesi-oggetti-cultura-tecnica/index.html', it: `${base}/cerchi/guide/gilbert-simondon-genesi-oggetti-cultura-tecnica/`, en: `${base}/en/cerchi/guides/gilbert-simondon-genesis-technical-objects-technical-culture/` },
  { path: 'cerchi/guide/alessandro-volta-elettricita-strumenti-costruzione-prova/index.html', it: `${base}/cerchi/guide/alessandro-volta-elettricita-strumenti-costruzione-prova/`, en: `${base}/en/cerchi/guides/alessandro-volta-electricity-instruments-experimental-evidence/` },
  { path: 'cerchi/triadi/orizzonte-e-fine-del-mondo/index.html', it: `${base}/cerchi/triadi/orizzonte-e-fine-del-mondo/`, en: `${base}/en/cerchi/triads/horizon-and-the-end-of-the-world/` },
  { path: 'cerchi/triadi/uomo-e-destino-degli-strumenti/index.html', it: `${base}/cerchi/triadi/uomo-e-destino-degli-strumenti/`, en: `${base}/en/cerchi/triads/humanity-and-the-fate-of-tools/` },
  { path: 'cerchi/triadi/lasciare-il-mondo-la-ricerca-di-dio/index.html', it: `${base}/cerchi/triadi/lasciare-il-mondo-la-ricerca-di-dio/`, en: `${base}/en/cerchi/triads/leaving-the-world-the-search-for-god/` },
  { path: 'cerchi/guide/ernesto-de-martino-presenza-abitare-il-mondo/index.html', it: `${base}/cerchi/guide/ernesto-de-martino-presenza-abitare-il-mondo/`, en: `${base}/en/cerchi/guides/ernesto-de-martino-presence-inhabiting-the-world/` },
  { path: 'cerchi/guide/filippo-tommaso-marinetti-rivoluzione-sensibilita-futuro/index.html', it: `${base}/cerchi/guide/filippo-tommaso-marinetti-rivoluzione-sensibilita-futuro/`, en: `${base}/en/cerchi/guides/filippo-tommaso-marinetti-revolution-of-sensibility-future/` },
  { path: 'cerchi/guide/tommaso-campanella-natura-sapere-costruzione-del-mondo/index.html', it: `${base}/cerchi/guide/tommaso-campanella-natura-sapere-costruzione-del-mondo/`, en: `${base}/en/cerchi/guides/tommaso-campanella-nature-knowledge-making-of-the-world/` },
  { path: 'cerchi/guide/susan-sontag-immagini-responsabilita-sguardo/index.html', it: `${base}/cerchi/guide/susan-sontag-immagini-responsabilita-sguardo/`, en: `${base}/en/cerchi/guides/susan-sontag-images-responsibility-of-looking/` },
  { path: 'cerchi/guide/john-berger-sguardo-proprieta-mondo-visibile/index.html', it: `${base}/cerchi/guide/john-berger-sguardo-proprieta-mondo-visibile/`, en: `${base}/en/cerchi/guides/john-berger-gaze-property-visible-world/` },
  { path: 'cerchi/guide/walter-benjamin-percezione-tecnica-memoria/index.html', it: `${base}/cerchi/guide/walter-benjamin-percezione-tecnica-memoria/`, en: `${base}/en/cerchi/guides/walter-benjamin-perception-technology-memory/` },
  { path: 'leggere-il-sistema/la-grazia-dei-gesti/index.html', it: `${base}/leggere-il-sistema/la-grazia-dei-gesti/`, en: `${base}/en/sistema/the-grace-of-gestures/` },
  { path: 'leggere-il-sistema/la-dignita-del-silenzio/index.html', it: `${base}/leggere-il-sistema/la-dignita-del-silenzio/`, en: `${base}/en/sistema/the-dignity-of-silence/` },
  { path: 'leggere-il-sistema/index.html', it: `${base}/leggere-il-sistema/`, en: `${base}/en/sistema/` },
  { path: 'leggere-il-sistema/al-secondo-sguardo/index.html', it: `${base}/leggere-il-sistema/al-secondo-sguardo/`, en: `${base}/en/sistema/at-second-glance/` },
  { path: 'leggere-il-sistema/il-posto-libero/index.html', it: `${base}/leggere-il-sistema/il-posto-libero/`, en: `${base}/en/sistema/the-empty-seat/` },
  { path: 'progetto-editoriale/la-presenza/index.html', it: `${base}/progetto-editoriale/la-presenza/`, en: `${base}/en/editorial-project/presence/` },
  { path: 'progetto-editoriale/index.html', it: `${base}/progetto-editoriale/`, en: `${base}/en/editorial-project/` },
  { path: 'cerchi/nodi/index.html', it: `${base}/cerchi/nodi/`, en: `${base}/en/cerchi/knots/` },
  { path: 'cerchi/nodi/nodo-01/index.html', it: `${base}/cerchi/nodi/nodo-01/`, en: `${base}/en/cerchi/knots/knot-01/` },
  { path: `${experiment}it.html`, it: `${experimentUrl}it.html`, en: experimentUrl, defaultUrl: experimentUrl },
  { path: `${presentation}it.html`, it: `${presentationUrl}it.html`, en: presentationUrl, defaultUrl: presentationUrl },
  { path: 'cerchi/triadi/legge-colpa-punizione/index.html', it: `${base}/cerchi/triadi/legge-colpa-punizione/`, en: `${base}/en/cerchi/triads/law-guilt-punishment/` },
  { path: 'cerchi/triadi/immagine-sguardo-e-responsabilita/index.html', it: `${base}/cerchi/triadi/immagine-sguardo-e-responsabilita/`, en: `${base}/en/cerchi/triads/images-looking-and-responsibility/` },
  { path: 'cerchi/guide/cesare-beccaria-limite-diritto-punire/index.html', it: `${base}/cerchi/guide/cesare-beccaria-limite-diritto-punire/`, en: `${base}/en/cerchi/guides/cesare-beccaria-limits-right-to-punish/` },
  { path: 'cerchi/guide/michel-foucault-la-vita-sotto-esame/index.html', it: `${base}/cerchi/guide/michel-foucault-la-vita-sotto-esame/`, en: `${base}/en/cerchi/guides/michel-foucault-life-under-examination/` },
  { path: 'cerchi/guide/sofocle-legge-colpa-limite-citta/index.html', it: `${base}/cerchi/guide/sofocle-legge-colpa-limite-citta/`, en: `${base}/en/cerchi/guides/sophocles-law-guilt-limits-city/` },
  { path: 'cerchi/guide/john-maynard-keynes-economia-futuro-incerto/index.html', it: `${base}/cerchi/guide/john-maynard-keynes-economia-futuro-incerto/`, en: `${base}/en/cerchi/guides/john-maynard-keynes-economy-of-an-uncertain-future/` },
  { path: 'cerchi/guide/rachel-carson-la-vita-dopo-l-intervento/index.html', it: `${base}/cerchi/guide/rachel-carson-la-vita-dopo-l-intervento/`, en: `${base}/en/cerchi/guides/rachel-carson-life-after-the-intervention/` },
  { path: 'cerchi/guide/edgar-morin-la-conoscenza-e-i-suoi-punti-ciechi/index.html', it: `${base}/cerchi/guide/edgar-morin-la-conoscenza-e-i-suoi-punti-ciechi/`, en: `${base}/en/cerchi/guides/edgar-morin-knowledge-and-its-blind-spots/` },
  { path: 'cerchi/guide/adriano-olivetti-la-comunita-e-il-potere/index.html', it: `${base}/cerchi/guide/adriano-olivetti-la-comunita-e-il-potere/`, en: `${base}/en/cerchi/guides/adriano-olivetti-community-power/` },
  { path: 'cerchi/guide/aristide-merloni-impresa-lavoro-destino-luoghi/index.html', it: `${base}/cerchi/guide/aristide-merloni-impresa-lavoro-destino-luoghi/`, en: `${base}/en/cerchi/guides/aristide-merloni-enterprise-fate-of-places/` },
  { path: 'cerchi/guide/enrico-mattei-energia-impresa-pubblica-autonomia/index.html', it: `${base}/cerchi/guide/enrico-mattei-energia-impresa-pubblica-autonomia/`, en: `${base}/en/cerchi/guides/enrico-mattei-energy-public-enterprise-autonomy/` },
  { path: 'index.html', it: `${base}/`, en: `${base}/en/` },
  { path: 'cerchi/index.html', it: `${base}/cerchi/`, en: `${base}/en/cerchi/` },
  { path: 'cerchi/triadi/index.html', it: `${base}/cerchi/triadi/`, en: `${base}/en/cerchi/triads/` },
  { path: 'temi/index.html', it: `${base}/temi/`, en: `${base}/en/themes/` },
  { path: 'cerchi/guide/alessandro-manzoni-lingua-storia-responsabilita/index.html', it: `${base}/cerchi/guide/alessandro-manzoni-lingua-storia-responsabilita/`, en: `${base}/en/cerchi/guides/alessandro-manzoni-language-history-responsibility/` },
  { path: 'cerchi/guide/carlo-collodi-formazione-prova-mondo/index.html', it: `${base}/cerchi/guide/carlo-collodi-formazione-prova-mondo/`, en: `${base}/en/cerchi/guides/carlo-collodi-pinocchio-education-desire-judgment/` },
  { path: 'cerchi/guide/pier-paolo-pasolini-mutazione-antropologica-omologazione/index.html', it: `${base}/cerchi/guide/pier-paolo-pasolini-mutazione-antropologica-omologazione/`, en: `${base}/en/cerchi/guides/pier-paolo-pasolini-anthropological-mutation-consumer-culture/` },
  { path: 'cerchi/guide/tucidide-guerra-potenza-crisi-della-parola/index.html', it: `${base}/cerchi/guide/tucidide-guerra-potenza-crisi-della-parola/`, en: `${base}/en/cerchi/guides/thucydides-war-power-crisis-of-language/` },
  { path: 'cerchi/guide/carl-schmitt-decisione-eccezione-ordine-politico/index.html', it: `${base}/cerchi/guide/carl-schmitt-decisione-eccezione-ordine-politico/`, en: `${base}/en/cerchi/guides/carl-schmitt-decision-exception-political-order/` },
  { path: 'cerchi/guide/carl-von-clausewitz-guerra-politica-limiti-della-forza/index.html', it: `${base}/cerchi/guide/carl-von-clausewitz-guerra-politica-limiti-della-forza/`, en: `${base}/en/cerchi/guides/carl-von-clausewitz-war-politics-limits-of-force/` },
  { path: 'cerchi/guide/epicuro-desiderio-paura-liberta-prima-della-scelta/index.html', it: `${base}/cerchi/guide/epicuro-desiderio-paura-liberta-prima-della-scelta/`, en: `${base}/en/cerchi/guides/epicurus-desire-fear-freedom-before-choice/` },
  { path: 'cerchi/guide/gabriel-tarde-imitazione-credenza-desiderio/index.html', it: `${base}/cerchi/guide/gabriel-tarde-imitazione-credenza-desiderio/`, en: `${base}/en/cerchi/guides/gabriel-tarde-imitation-belief-desire/` },
  { path: 'cerchi/guide/daniel-kahneman-giudizio-bias-decisione-sotto-incertezza/index.html', it: `${base}/cerchi/guide/daniel-kahneman-giudizio-bias-decisione-sotto-incertezza/`, en: `${base}/en/cerchi/guides/daniel-kahneman-judgment-bias-decision-under-uncertainty/` },
  { path: 'cerchi/guide/lucrezio-atomi-immagini-poesia-della-natura/index.html', it: `${base}/cerchi/guide/lucrezio-atomi-immagini-poesia-della-natura/`, en: `${base}/en/cerchi/guides/lucretius-atoms-images-poetry-of-nature/` },
  { path: 'cerchi/guide/marshall-mcluhan-media-percezione-ambienti-invisibili/index.html', it: `${base}/cerchi/guide/marshall-mcluhan-media-percezione-ambienti-invisibili/`, en: `${base}/en/cerchi/guides/marshall-mcluhan-media-perception-invisible-environments/` },
  { path: 'cerchi/guide/claude-shannon-informazione-rumore-limiti-della-trasmissione/index.html', it: `${base}/cerchi/guide/claude-shannon-informazione-rumore-limiti-della-trasmissione/`, en: `${base}/en/cerchi/guides/claude-shannon-information-noise-limits-of-transmission/` },
  { path: 'cerchi/guide/platone-vita-opere-pensiero/index.html', it: `${base}/cerchi/guide/platone-vita-opere-pensiero/`, en: `${base}/en/cerchi/guides/plato-ideas-truth-power/` },
  { path: 'cerchi/guide/dante-vita-opere-commedia-esilio/index.html', it: `${base}/cerchi/guide/dante-vita-opere-commedia-esilio/`, en: `${base}/en/cerchi/guides/dante-exile-language-divine-comedy/` },
  { path: 'cerchi/guide/machiavelli-vita-opere-pensiero-politico/index.html', it: `${base}/cerchi/guide/machiavelli-vita-opere-pensiero-politico/`, en: `${base}/en/cerchi/guides/machiavelli-power-state-effectual-truth/` },
  { path: 'cerchi/guide/marx-vita-opere-pensiero/index.html', it: `${base}/cerchi/guide/marx-vita-opere-pensiero/`, en: `${base}/en/cerchi/guides/karl-marx-capital-labor-alienation/` },
  { path: 'cerchi/guide/nietzsche-vita-opere-pensiero/index.html', it: `${base}/cerchi/guide/nietzsche-vita-opere-pensiero/`, en: `${base}/en/cerchi/guides/friedrich-nietzsche-nihilism-values-death-of-god/` },
  { path: 'cerchi/guide/leopardi-desiderio-infinito-modernita/index.html', it: `${base}/cerchi/guide/leopardi-desiderio-infinito-modernita/`, en: `${base}/en/cerchi/guides/giacomo-leopardi-desire-infinity-modernity/` },
  { path: 'cerchi/guide/seneca-dominio-tempo-morte/index.html', it: `${base}/cerchi/guide/seneca-dominio-tempo-morte/`, en: `${base}/en/cerchi/guides/seneca-time-self-mastery-death/` },
  { path: 'cerchi/guide/aristotele-forma-fine-realta/index.html', it: `${base}/cerchi/guide/aristotele-forma-fine-realta/`, en: `${base}/en/cerchi/guides/aristotle-form-purpose-actuality/` },
  { path: 'cerchi/guide/weber-razionalizzazione-potere-disincanto/index.html', it: `${base}/cerchi/guide/weber-razionalizzazione-potere-disincanto/`, en: `${base}/en/cerchi/guides/max-weber-rationalization-power-disenchantment/` },
  { path: 'cerchi/guide/freud-inconscio-desiderio-civilta/index.html', it: `${base}/cerchi/guide/freud-inconscio-desiderio-civilta/`, en: `${base}/en/cerchi/guides/sigmund-freud-unconscious-desire-civilization/` },
  { path: 'cerchi/guide/gramsci-egemonia-cultura-senso-comune/index.html', it: `${base}/cerchi/guide/gramsci-egemonia-cultura-senso-comune/`, en: `${base}/en/cerchi/guides/antonio-gramsci-hegemony-culture-common-sense/` },
  { path: 'cerchi/guide/hobbes-paura-sovranita-ordine-politico/index.html', it: `${base}/cerchi/guide/hobbes-paura-sovranita-ordine-politico/`, en: `${base}/en/cerchi/guides/thomas-hobbes-fear-sovereignty-political-order/` },
  { path: 'cerchi/guide/averroe-ragione-interpretazione-legge/index.html', it: `${base}/cerchi/guide/averroe-ragione-interpretazione-legge/`, en: `${base}/en/cerchi/guides/averroes-reason-interpretation-law/` },
  { path: 'cerchi/guide/simmel-denaro-metropoli-individualita/index.html', it: `${base}/cerchi/guide/simmel-denaro-metropoli-individualita/`, en: `${base}/en/cerchi/guides/georg-simmel-money-metropolis-individuality/` },
  { path: 'cerchi/guide/adam-smith-scambio-simpatia-ricchezza/index.html', it: `${base}/cerchi/guide/adam-smith-scambio-simpatia-ricchezza/`, en: `${base}/en/cerchi/guides/adam-smith-exchange-sympathy-wealth/` },
  { path: 'cerchi/guide/cicerone-repubblica-legge-parola-civile/index.html', it: `${base}/cerchi/guide/cicerone-repubblica-legge-parola-civile/`, en: `${base}/en/cerchi/guides/cicero-republic-law-civic-speech/` },
  { path: 'cerchi/guide/alexis-de-tocqueville-democrazia-opinione-liberta/index.html', it: `${base}/cerchi/guide/alexis-de-tocqueville-democrazia-opinione-liberta/`, en: `${base}/en/cerchi/guides/alexis-de-tocqueville-democracy-opinion-liberty/` },
  { path: 'cerchi/guide/nicolas-de-condorcet-istruzione-progresso-decisione/index.html', it: `${base}/cerchi/guide/nicolas-de-condorcet-istruzione-progresso-decisione/`, en: `${base}/en/cerchi/guides/nicolas-de-condorcet-education-progress-decision/` },
  { path: 'cerchi/guide/polibio-costituzione-potenza-decadenza/index.html', it: `${base}/cerchi/guide/polibio-costituzione-potenza-decadenza/`, en: `${base}/en/cerchi/guides/polybius-constitution-power-decline/` },
  { path: 'cerchi/guide/gaetano-mosca-classe-politica-organizzazione-governo-reale/index.html', it: `${base}/cerchi/guide/gaetano-mosca-classe-politica-organizzazione-governo-reale/`, en: `${base}/en/cerchi/guides/gaetano-mosca-political-class-organization-real-government/` },
  { path: 'cerchi/guide/vilfredo-pareto-elite-residui-circolazione/index.html', it: `${base}/cerchi/guide/vilfredo-pareto-elite-residui-circolazione/`, en: `${base}/en/cerchi/guides/vilfredo-pareto-elites-residues-circulation/` }
];

// Every published page must have an explicit language decision; new guides cannot
// silently fall outside this inventory. IT-only is valid and does not imply a future URL.
const italianOnlyGuides = [
];
const collectHtml = async (directory) => {
  const result = [];
  for (const entry of await readdir(join(root, directory), { withFileTypes: true })) {
    const path = `${directory}/${entry.name}`;
    if (entry.isDirectory()) result.push(...await collectHtml(path));
    else if (entry.name.endsWith('.html')) result.push(path);
  }
  return result.sort();
};
const sameInventory = (actual, expected, label) => {
  assert(new Set(expected).size === expected.length, `${label}: duplicate inventory entries`);
  assert(actual.join('\n') === [...expected].sort().join('\n'), `${label}: publication inventory changed; declare an IT/EN pair or an explicit Italian-only guide. Found: ${actual.join(', ')}`);
};
const presentationMaterials = ['reading', 'preview', 'worksheet', 'lettura', 'anteprima', 'scheda']
  .map(name => `${presentation}${name}.html`);
sameInventory(await collectHtml('en'), [
  ...pages.map(page => page.path),
  ...italianPairs.filter(pair => pair.path.startsWith('en/')).map(pair => pair.path),
  ...presentationMaterials,
], 'International pages');
sameInventory(await collectHtml('cerchi/guide'), [
  ...italianPairs.filter(page => page.path.startsWith('cerchi/guide/')).map(page => page.path),
  ...italianOnlyGuides
], 'Italian guides');

const extractJsonLd = (html, path) => {
  const blocks = [...html.matchAll(/<script\s+type="application\/ld\+json">([\s\S]*?)<\/script>/g)]
    .map((match) => match[1].trim());
  assert(blocks.length > 0, `${path}: missing JSON-LD`);
  return blocks.map((block, index) => {
    try {
      return JSON.parse(block);
    } catch (error) {
      throw new Error(`${path}: invalid JSON-LD block ${index + 1}: ${error.message}`);
    }
  });
};
const extractCanonicals = html => [...html.matchAll(/<link\b[^>]*\brel="canonical"[^>]*\bhref="([^"]+)"[^>]*>/g)]
  .map(match => match[1]);

for (const page of pages) {
  await access(join(root, page.path));
  const html = await read(page.path);
  assert(/<html\s+lang="en"/.test(html), `${page.path}: html lang must be en`);
  const canonicals = extractCanonicals(html);
  assert(canonicals.length === 1 && canonicals[0] === page.url, `${page.path}: wrong or missing self canonical`);
  assert(!/<meta\s+name="robots"\s+content="[^"]*noindex/i.test(html), `${page.path}: canonical English page must be indexable`);
  assert(html.includes('<meta name="description"'), `${page.path}: missing meta description`);
  assert(html.includes('<meta property="og:title"'), `${page.path}: missing Open Graph title`);
  assert(html.includes('<meta property="og:url"'), `${page.path}: missing Open Graph URL`);
  assert(html.includes('<meta name="twitter:card"'), `${page.path}: missing Twitter card`);

  if (page.it) {
    assert(html.includes(`hreflang="it" href="${page.it}"`), `${page.path}: missing Italian hreflang`);
    assert(html.includes(`hreflang="en" href="${page.url}"`), `${page.path}: missing English hreflang`);
    assert(html.includes(`hreflang="x-default" href="${page.defaultUrl ?? page.it}"`), `${page.path}: incorrect x-default`);
  }

  if (page.type) {
  const jsonLd = extractJsonLd(html, page.path);
  assert(jsonLd.some((node) => node['@type'] === page.type), `${page.path}: expected JSON-LD type ${page.type}`);
  assert(jsonLd.some((node) => node.inLanguage === 'en'), `${page.path}: at least one JSON-LD node must declare inLanguage=en`);
  if (page.breadcrumb) {
    assert(jsonLd.some((node) => node['@type'] === 'BreadcrumbList'), `${page.path}: missing BreadcrumbList`);
  }
  }
}

for (const pair of italianPairs) {
  const html = await read(pair.path);
  assert(/<html\s+lang="it"/.test(html), `${pair.path}: Italian pair must keep lang=it`);
  const canonicals = extractCanonicals(html);
  assert(canonicals.length === 1 && canonicals[0] === pair.it, `${pair.path}: Italian canonical changed unexpectedly`);
  assert(html.includes(`hreflang="it" href="${pair.it}"`), `${pair.path}: missing self Italian hreflang`);
  assert(html.includes(`hreflang="en" href="${pair.en}"`), `${pair.path}: missing reciprocal English hreflang`);
  assert(html.includes(`hreflang="x-default" href="${pair.defaultUrl ?? pair.it}"`), `${pair.path}: incorrect x-default`);
}

const legacy = [
  { path: 'en.html', canonical: `${base}/en/positioning/` },
  { path: 'metodo-ai.html', canonical: `${base}/en/method/` },
  { path: 'strumenti.html', canonical: `${base}/en/system/` }
];
for (const page of legacy) {
  const html = await read(page.path);
  assert(html.includes(`<link rel="canonical" href="${page.canonical}" />`), `${page.path}: legacy canonical is wrong`);
  assert(/<meta\s+name="robots"\s+content="noindex, follow"\s*\/>/i.test(html), `${page.path}: legacy page must be noindex, follow`);
}

const sitemap = await read('sitemap.xml');
const locs = [...sitemap.matchAll(/<loc>([^<]+)<\/loc>/g)].map((match) => match[1]);
assert(new Set(locs).size === locs.length, 'sitemap.xml: duplicate URLs found');
for (const page of pages) {
  assert(locs.includes(page.url), `sitemap.xml: missing canonical English URL ${page.url}`);
}
for (const oldUrl of [`${base}/en.html`, `${base}/metodo-ai.html`, `${base}/strumenti.html`]) {
  assert(!locs.includes(oldUrl), `sitemap.xml: legacy non-canonical URL must be removed: ${oldUrl}`);
}

const script = await read('assets/script.js');
assert(script.includes('const bilingualPairs ='), 'assets/script.js: bilingual pair map missing');

for (const pair of italianPairs.filter(page => page.path.startsWith('cerchi/guide/'))) {
  const itPath = new URL(pair.it).pathname;
  const enPath = new URL(pair.en).pathname;
  const target = `{ it: "${itPath}", en: "${enPath}" }`;
  assert(script.includes(`"${itPath}": ${target}`), `Language switcher: missing Italian route to ${enPath}`);
  assert(script.includes(`"${enPath}": ${target}`), `Language switcher: missing English route to ${itPath}`);
}

assert(script.includes('data-language-switcher'), 'assets/script.js: language switcher missing');
assert(!script.includes('navigator.language'), 'assets/script.js: browser-language detection is forbidden');
assert(!script.includes('navigator.languages'), 'assets/script.js: browser-language detection is forbidden');

const style = await read('assets/style.css');
assert(style.includes('.language-switcher{'), 'assets/style.css: language switcher styles missing');

const robots = await read('robots.txt');
assert(/User-agent:\s*\*/.test(robots) && /Allow:\s*\//.test(robots), 'robots.txt: crawlability changed unexpectedly');
assert(robots.includes('Sitemap: https://alessandro-gentili.it/sitemap.xml'), 'robots.txt: sitemap declaration missing');

await access(join(root, 'tools/check-archive-consistency.mjs'));
await access(join(root, 'tools/check-saggio-16-publication.mjs'));

// Validate the selective corpus against files and visible reading paths, not
// against a remembered promise of numerical parity between languages.
const itGuides = await collectHtml('cerchi/guide');
const enGuides = await collectHtml('en/cerchi/guides');
const itTriads = await read('cerchi/triadi/index.html');
const enTriads = await read('en/cerchi/triads/index.html');
const counts = {
  'it-guides': itGuides.length,
  'en-guides': enGuides.length,
  'it-triads': [...itTriads.matchAll(/<details class="triad-entry"/g)].length,
  'en-triads': [...enTriads.matchAll(/<section\b[^>]*id="triad-\d+"/g)].length
};
assert(Object.values(counts).every(value => value > 0), 'Corpus inventory must not be empty');
for (const path of ['en/index.html', 'en/cerchi/index.html', 'archivio.html']) {
  const html = await read(path);
  const claims = [...html.matchAll(/data-corpus-count="([^"]+)">(\d+)</g)];
  assert(claims.length > 0, `${path}: missing corpus count declarations`);
  for (const [, key, value] of claims) {
    assert(Number(value) === counts[key], `${path}: stale ${key} count ${value}; repository has ${counts[key]}`);
  }
}
const llms = await read('llms.txt');
for (const [label, key] of Object.entries({
  'Italian author guides': 'it-guides', 'English author guides': 'en-guides',
  'Italian triads': 'it-triads', 'English triad reading paths': 'en-triads'
})) {
  const claim = llms.match(new RegExp(`^- ${label}: (\\d+)$`, 'm'));
  assert(claim && Number(claim[1]) === counts[key], `llms.txt: stale or missing ${label}`);
}
assert(!llms.includes('24 of 24'), 'llms.txt: English must not claim to mirror the entire Italian corpus');

const anchorPaths = (html, url) => new Set([...html.matchAll(/<a\b[^>]*\bhref="([^"]+)"/g)]
  .map((match) => new URL(match[1], url).pathname.replace(/\/index\.html$/, '/')));
for (const pair of italianPairs.filter(page => page.path !== 'index.html')) {
  const itLinks = anchorPaths(await read(pair.path), pair.it);
  assert(itLinks.has(new URL(pair.en).pathname), `${pair.path}: English counterpart needs a static HTML link`);
  const englishPage = pages.find(page => page.url === pair.en);
  const enLinks = anchorPaths(await read(englishPage.path), pair.en);
  assert(enLinks.has(new URL(pair.it).pathname), `${englishPage.path}: Italian counterpart needs a static HTML link`);
}
for (const [hub, guides] of [['cerchi/index.html', itGuides], ['en/cerchi/index.html', enGuides]]) {
  const links = anchorPaths(await read(hub), `${base}/${hub}`);
  for (const guide of guides) {
    assert(links.has(`/${guide.replace(/index\.html$/, '')}`), `${hub}: missing published guide ${guide}`);
  }
}
const italianTriadLinks = anchorPaths(itTriads, `${base}/cerchi/triadi/`);
const englishTriadLinks = anchorPaths(enTriads, `${base}/en/cerchi/triads/`);
for (const guide of italianOnlyGuides) {
  const guidePath = `/${guide.replace(/index\.html$/, '')}`;
  if (!italianTriadLinks.has(guidePath)) continue;
  assert(englishTriadLinks.has(guidePath), `English triads: missing Italian-only guide ${guide}`);
}
console.log(`Internationalization checks passed: ${pages.length} canonical English pages, ${italianPairs.length} reciprocal IT/EN pairs; ${counts['it-guides']} IT / ${counts['en-guides']} EN guides, ${counts['it-triads']} IT / ${counts['en-triads']} EN triads. Static language links, hub coverage and corpus claims verified.`);
