# AGENTS.md — alessandro-gentili-site

## Repository identity

This repository powers `alessandro-gentili.it`, the proprietary and canonical website of Alessandro Gentili’s editorial, cultural and professional work.

The website is the canonical source. Medium is a secondary distribution channel.

Every change must preserve:

* editorial elegance;
* site stability;
* SEO/GEO clarity;
* maintainability;
* internal linking coherence;
* public/private separation;
* consistency across similar pages.

Prefer reusable standards over isolated fixes. If a discrepancy appears across similar pages, first identify the intended standard, then apply it consistently.

## Operating method

Before structural changes:

1. perform a read-only audit;
2. diagnose the issue;
3. propose the patch;
4. wait for approval when the change is risky or broad;
5. apply a conservative modification;
6. run relevant tests;
7. provide a final report.

Do not edit files unless the task has a clear:

* objective;
* scope;
* list of files to modify;
* list of files not to modify;
* SEO/editorial constraints;
* testing plan.

## Protected files and protected elements

Do not modify unless explicitly requested:

* slugs;
* filenames;
* canonical URLs;
* `sitemap.xml`;
* `robots.txt`;
* meta title;
* meta description;
* H1;
* JSON-LD;
* global CSS;
* Home page;
* main editorial text.

Do not create links to:

* future pages;
* nonexistent URLs;
* private pages;
* test pages;
* unpublished prototypes;
* `delos-reference.html`.

Do not publicly promote `IN|SUPERFICIE` as a brand or project name.

Do not use `Delos` as a public operating name.

## Standard di navigazione IT/EN — decisione autoriale del 21 dicembre 2026

La navigazione approvata con la PR #460 (commit di merge `626bcab`) costituisce lo standard vincolante per entrambe le edizioni del sito.

Menu Cerchi IT, in ordine:

1. Cerchi d’inchiostro — Autori, idee e sistemi (`/cerchi/`)
2. Triadi — Relazioni che generano senso (`/cerchi/triadi/`)
3. Nodi — Trame del pensiero (`/cerchi/nodi/`)
4. SISTEMA — L’architettura della ricerca (`/leggere-il-sistema/`)
5. Archivio — Memoria trasversale (`/archivio.html`)

Menu Cerchi EN, in ordine:

1. Circles of Ink — Authors, ideas and systems (`/en/cerchi/`)
2. Triads — Relationships that generate meaning (`/en/cerchi/triads/`)
3. Knots — Threads of thought (`/en/cerchi/knots/`)
4. SISTEMA — The architecture of an inquiry (`/en/sistema/`)

Menu Autore IT, in ordine:

1. Chi sono — Identità e percorso (`/autore.html`)
2. Verso una nuova opera — Il percorso editoriale (`/progetto-editoriale/`)
3. Scrittura civile — Presenza pubblica (`/portfolio.html`)
4. Contatti — Relazioni e collaborazioni (`/contatti.html`)

* Nei footer IT/EN, mantenere Nodi/Knots nella colonna Cerchi d’inchiostro, seguiti da SISTEMA. Nel footer IT, Verso una nuova opera segue Chi sono nella colonna Autore. Nel footer EN, Towards a new work (`/en/editorial-project/`) compare nella colonna English, dopo Themes.
* SISTEMA conserva il nome in maiuscolo anche in EN, la propria autonomia editoriale e la funzione trasversale di architettura della ricerca. La collocazione nel menu Cerchi è una scelta esclusivamente navigazionale. È vietato introdurre SISTEMA come voce autonoma del menu principale.
* Mantenere la distinzione vincolante tra SISTEMA culturale e System professionale (`/en/system/`), che resta nella navigazione International.
* Conservare gli URL esistenti, le altre voci dei menu e dei footer e il comportamento responsive approvato su desktop e mobile. Riutilizzare i componenti condivisi.
* Qualsiasi modifica a questa architettura navigazionale richiede l’esplicita autorizzazione dell’autore.

## Estensione conservativa del menu Themes EN — decisione autoriale del 23 dicembre 2026

Il menu principale **Themes** dell'edizione inglese conserva il collegamento `/en/themes/` e adotta la tendina del menu Cerchi. Le voci, nell'ordine approvato, sono:

1. Themes — Recurring questions and connections (`/en/themes/`)
2. Towards a new work — The author's creative journey (`/en/editorial-project/`)

Applicare l'estensione mediante il componente condiviso alle superfici EN che utilizzano la navigazione principale. Conservare il collegamento Towards a new work nel footer; la pagina Themes, il suo ruolo editoriale, le altre voci e la navigazione italiana restano invariati. La futura voce **Essays** sarà aggiunta soltanto alla pubblicazione dei primi saggi integrali EN, senza placeholder o destinazioni anticipate.

## Freeze editoriale — decisione autoriale del 23 dicembre 2026

* SISTEMA (`/leggere-il-sistema/`, `/en/sistema/`) orienta nel patrimonio culturale e ne ricompone le relazioni attraverso tre funzioni interne: l’architettura della ricerca (accesso alle forme esistenti, grafo generale, indice dei nessi e accesso testuale), Contrappunto e direzione artistica. Rimane distinto dal System professionale di International. Conservare la navigazione della PR #460.
* Contrappunto conserva l’autonomia di *Al secondo sguardo / At Second Glance*, comprese le pagine, i testi, i PDF, gli asset e i collegamenti da Archivio e Portfolio. La direzione artistica raccoglie le edizioni IT/EN di *La grazia dei gesti* e *La dignità del silenzio*, con testi integrali e accessi storici funzionanti.
* Raggi/Rays è una modalità definita, ancora priva di pubblicazioni. Le superfici pubbliche ne esplicitano lo stato; conservare i dati di ricerca, i grafi e le relazioni.
* Le precedenti ipotesi relative al semestrale rimangono nella documentazione storica e nei nessi che le attestano, senza blocchi promozionali o annunci di periodicità. L’invito alla ricerca è un servizio in chiusura. Verso una nuova opera mantiene la propria pagina autonoma e un raccordo alle Note ricollocate.

## Home page rules

The Home page must remain sober, proprietary and site-oriented.

Rules:

* do not add Medium CTAs to the Home page;
* do not turn the Home page into a full archive;
* keep a maximum of 9 visible Cerchi d’inchiostro guide cards;
* preserve the Home page as a curated architectural experience, not a full archive; **its specific 'Ultimi saggi' block is strictly chronological**: the last three published essays in descending publication date, including micro-saggi and macro-saggi;
* link primarily to proprietary content: essays, Cerchi d’inchiostro, author page, archive and mature tools only.

## Essay index pages

In `saggi.html`:

* primary CTA: `Leggi il saggio`;
* secondary CTA: `Medium ↗`, only when a Medium version exists;
* Medium CTA must remain secondary and visually coherent;
* do not use mixed labels such as `Leggi su Medium` on some cards and `Medium ↗` on others;
* do not introduce inconsistent dark/light button variants;
* do not modify the Home page when standardizing essay CTAs.

In `archivio.html`:

* for essays also published on Medium, use the same standard:

  * `Leggi il saggio`;
  * `Medium ↗`.
* do not add Medium CTAs or canonicals to Medium-only content or non-duplicate content.
* public essay pages and public nested portfolio projects must be represented statically in the archive;
* do not inject archive entries from `assets/script.js`;
* when a new public essay or portfolio project is published, keep the archive and sitemap aligned;
* run `node tools/check-archive-consistency.mjs` after relevant changes.

## Contratto delle pubblicazioni — obbligatorio per ChatGPT, Codex e collaboratori

Prima di **creare o aggiornare** saggi, guide IT/EN, triadi e portfolio, leggere `docs/PUBLICATION_WORKFLOW.md`: è la matrice canonica delle superfici connesse da aggiornare o verificare. Non basta che la nuova pagina esista in sitemap: prima della PR eseguire `node tools/check-publication-connections.mjs --self-test` insieme ai gate già previsti. La homepage conserva esattamente tre card nella sezione **Ultimi saggi**: sono sempre i tre testi pubblicati più recenti in ordine cronologico, senza distinzione micro/macro e senza selezione discrezionale. Le card Cerchi restano una selezione separata, con massimo nove elementi. Le verifiche devono leggere anche la data di pubblicazione. Interventi a Home e pagine protette devono essere dichiarati nello scope autorizzato. Nessun merge/deploy implicito.


## Saggi page card taxonomy

For `saggi.html`, preserve the editorial card taxonomy.

Top meta row:

* Left side: `SAGGIO X`.
* Right side: one separated kind pill only: `MICRO`, `MACRO`, or `SOGLIA`.
* Never inline the kind as `SAGGIO X · MICRO`.
* Never concatenate the kind as `SAGGIO XMICRO`.

Kind mapping:

* Saggio 13: `MICRO`
* Saggio 12: `MICRO`
* Saggio 11: `MACRO`
* Saggio 10: `MACRO`
* Saggio 9: `MICRO`
* Saggio 8: `MICRO`
* Saggio 7: `MICRO`
* Saggio 6: `MACRO`
* Saggio 5: `MACRO`
* Saggio 4: `MACRO`
* Saggio 3: `MACRO`
* Saggio 2: `MACRO`
* Saggio 1: `MACRO`
* Saggio 0: `SOGLIA`

Date/theme line:

* Use only date and theme.
* Preferred pattern: `date · Tema: short theme`.
* Do not add publication state labels in this line.

Bottom pills:

* Allowed values only:

  * `Testo integrale`
  * `English note`
  * `Saggio-cerniera`
* Do not use bottom pills such as:

  * `Pubblicato`
  * `saggio pubblicato`
  * `Medium`
  * `Archivio locale`
  * `Collegato al Saggio 0`
  * `Saggio integrale`
* Replace `Saggio integrale` with `Testo integrale`.

Actions:

* Use buttons for actions:

  * `Leggi il saggio`
  * `Medium ↗` only when a real Medium URL exists.
* Do not duplicate Medium as a pill.

Editorial meaning:

* `MICRO` identifies essays focused on territory, community, civic thresholds, care, return, and concrete forms of common life.
* `MACRO` identifies essays focused on power, apparatuses, technology, crisis, governance, systems, and broad historical forms.
* `SOGLIA` identifies the introductory/editorial threshold essay.

Before editing `saggi.html`, inspect existing card patterns and apply the taxonomy consistently.
After editing `saggi.html`, verify there are no occurrences of:

* `SAGGIO 13MICRO`
* `SAGGIO 13 · MICRO`
* `Pubblicato` as a bottom pill
* `Medium` as a bottom pill
* `Archivio locale` as a bottom pill

Final report must confirm:

* files modified;
* whether only `AGENTS.md` was changed;
* no protected SEO files were touched.

## Decisione approvata — lettura letteraria e apparati (11 novembre 2026)

Il **Saggio 21**, `saggi/saggio-21-da-che-parte-sta-chi-guarda.html`, è la prima applicazione approvata del formato letterario di lettura. Costituisce un'**eccezione esplicita** alle regole storiche sottostanti che impongono `hero side panel`, `Coordinate editoriali`, `Pubblicazione` e sidebar informativa a tutti i saggi: non ripristinarli nel Saggio 21 per uniformità.

Per questo formato, nel Saggio 21:

* mantenere **le sei sezioni originali**, senza numerazioni o riscritture, e un indice discreto desktop più `<details>` accessibile su mobile;
* distinguere nell'indice il gruppo delle sei sezioni dagli **«Apparati»**, con intestazione separata e i collegamenti, nell'ordine attuale: **Studi** (`#studi`), **Riferimenti** (`#riferimenti`), **English note** (`#english-note`), **Nota editoriale** (`#nota-editoriale`);
* preservare titolo, contenuto integrale, ordine, Studi/Riferimenti approvati, English note, nota editoriale, copertina, canonical, metadata e JSON-LD; non introdurre nuove fonti non documentate né sezioni enciclopediche o FAQ;
* limitare gli stili specifici a `assets/essay-reading.css`, senza importare il template Cerchi né modificare gli stili globali;
* verificare l'esistenza delle ancore, l'uso da tastiera dell'indice desktop/mobile, la leggibilità e l'assenza di regressioni.

Questa decisione **non** autorizza la migrazione automatica degli altri saggi al formato letterario: ogni estensione richiede una scelta editoriale e uno scope approvati. La registrazione in `AGENTS.md` è vincolante per le future sessioni Codex che lavorano sul repository aggiornato. Nessun merge o deploy implicito.

## Standard prospettico per i saggi successivi (decisione 11 novembre 2026)

L'autore ha approvato il **nuovo formato di lettura del Saggio 21 come riferimento editoriale e tecnico per i saggi futuri**, non come invito a modificare retroattivamente i saggi già pubblicati. In caso di conflitto con le regole storiche per le pagine singole riportate più avanti, per i **nuovi saggi approvati** prevale questa decisione.

* Apertura sobria con numero del saggio, titolo, sottotitolo, autore, data reale di pubblicazione e cover approvata; nessun pannello commerciale, ripetizione promozionale o duplicazione del manoscritto.
* Corpo letterario in serif, colonna di lettura calibrata su circa 60–65 caratteri, gerarchia e spaziatura del Saggio 21; navigazione discreta desktop e indice accessibile richiudibile mobile. Il **numero e i titoli delle sezioni** sono quelli del master del nuovo saggio, non necessariamente sei.
* Nell'indice, dopo le sezioni del testo, raggruppare sotto **«Apparati»** le sezioni effettivamente approvate, secondo l'ordine editoriale consolidato: **Studi → Riferimenti → English note → Nota editoriale**. Ancore stabili e destinazioni esistenti; non creare collegamenti inattivi.
* Il master definitivo e l'identità dell'autore prevalgono su template e SEO. **Studi e Riferimenti sono apparati critici, non liste SEO**: usare esclusivamente fonti verificabili e pertinenti, esplicitando se si tratta di letture suggerite per confronto anziché di opere effettivamente consultate. Non attribuire all'autore letture non documentate. Eventuali assenze o variazioni richiedono decisione editoriale esplicita.
* Separare rigorosamente contenuto del saggio e apparati; niente FAQ, glossari, schede concettuali o altri moduli presi dalle guide Cerchi senza approvazione.
* Riutilizzare/estendere in modo circoscritto il CSS `assets/essay-reading.css` evitando modifiche globali. Verificare desktop/mobile, contrasto, focus, overflow, ancore, integrità dei paragrafi, metadati e collegamenti alla serie.
* Quando un saggio viene ripubblicato su Medium, il sito proprietario è l'originale; verificare il **canonical di Medium verso l'esatto URL del saggio** e non soltanto verso la homepage. La data originaria va conservata; pubblicazione, indicizzazione e risultati di traffico sono distinti.
* Per ogni nuovo saggio restano obbligatori preflight, scope autorizzato, QA, PR e approvazioni distinte di merge/deploy secondo `docs/PUBLICATION_WORKFLOW.md`.

**Limite della decisione:** questo standard vale **prospetticamente**. Nessuna migrazione automatica dei saggi precedenti, nessuna nuova fonte o modifica editoriale autonoma per uniformità.

## Single essay page structure

Each single essay page must preserve:

* editorial hero;
* hero side panel;
* `Coordinate editoriali`;
* `Pubblicazione` block;
* cover;
* main essay body;
* standard sidebar;
* final previous/next navigation.

Do not rewrite the main essay text unless explicitly requested.

## `Coordinate editoriali` standard

In essay pages, the `Coordinate editoriali` block must be uniform.

Use this standard wording:

Title/label:

`Saggio in archivio proprietario`

Description:

`Questa pagina raccoglie la versione integrale del saggio, con metadati editoriali, collegamenti interni e accesso alla versione Medium.`

Do not create text variants across essays unless explicitly requested.

Purpose:
`Coordinate editoriali` identifies the page as the proprietary archive version. It is not a creative teaser, not a CTA area and not a substitute for the sidebar.

## `Pubblicazione` block standard

In the hero side panel:

* label: `Pubblicazione`;
* badge: `SAGGIO X · PUBBLICATO`;
* text: `Pubblicato anche su Medium.`;
* CTA text: `Leggi su Medium ↗`;
* CTA class: `btn-secondary`;
* external attributes: `target="_blank" rel="noopener noreferrer"`.

Medium should appear only once on a single essay page, unless an explicit exception is approved.

## Standard essay sidebar

The essay sidebar has a fixed order:

1. `Continua il percorso`
2. `Aggiornamenti`
3. `Archivio`

### `Continua il percorso`

Rules:

* use maximum 2–3 genuinely relevant links;
* links may point to essays, Cerchi d’inchiostro guides or Metodo/AI only if semantically useful;
* do not use long lists;
* do not use identical serial links on every page;
* do not turn the sidebar into a catalogue.

### `Aggiornamenti`

Use this standard text:

`Per ricevere nuovi saggi e aggiornamenti editoriali, puoi seguire la lettera periodica.`

CTA:

* href: `../contatti.html#lettera-periodica`
* text: `Lettera periodica`
* class: `btn-secondary`

### `Archivio`

Use these CTAs:

* `Tutti i saggi` → `../saggi.html`
* `Archivio generale` → `../archivio.html`

## Final essay navigation

Use only one final navigation card:

* previous essay, if it exists;
* next essay, if it exists.

Avoid duplication with sidebar links or body links.
Do not invent incoherent previous/next relations.
Keep the essay chain readable.

## Medium and canonical rules

Fundamental rule:

* site pages must use self-referencing canonical URLs;
* Medium articles should canonicalize to the site URL only when the Medium text is duplicate or near-duplicate of the proprietary site page.

Never set the website canonical URL toward Medium.

Never set a custom canonical on Medium-only articles, autonomous international articles, lateral notes, poems, events, book material, tools or content not equivalent to a proprietary site page.

## Cerchi d’inchiostro guide rules

Cerchi d’inchiostro guides must remain coherent across:

* hero;
* cover;
* index/table of contents;
* editorial opening;
* proprietary sections;
* CTAs toward the Cerchi hub;
* navigation toward already published guides;
* JSON-LD where present;
* BreadcrumbList where present.

Do not create links to future unpublished guides.
Do not increase visible Home guide cards beyond 9.
Do not use `Delos` as the public operating name.

## SEO/GEO rules

Goal:
Improve clarity, indexability, internal linking and semantic comprehension without forcing.

Rules:

* do not change slugs to force indexing;
* do not modify canonicals without evidence;
* do not resubmit sitemap unnecessarily;
* do not add artificial links;
* do not duplicate CTAs or functional blocks;
* prefer editorially relevant internal links;
* keep sitemap limited to public canonical URLs;
* verify public pages do not have `noindex`;
* do not make private/test/reference pages public.

## Google Search Console workflow

When work affects public SEO/indexing, follow this sequence:

1. real patch;
2. deploy;
3. live check;
4. URL inspection;
5. live URL test;
6. request indexing only for a few strategic URLs;
7. avoid massive requests;
8. wait 24–48 hours before broad revalidation;
9. monitor without compulsive resubmission.

Typical priority URLs:

* Home;
* `saggi.html`;
* `archivio.html`;
* `cerchi/`;
* new essays;
* new guides;
* key non-indexed pages.

## Required final report for every task

Every final Codex response must include:

1. files modified;
2. protected files not modified;
3. summary by file/group;
4. confirmation that SEO constraints were respected;
5. confirmation that main editorial texts were not rewritten;
6. local links checked;
7. JSON-LD validated if present;
8. tests/checks executed;
9. commit created;
10. PR created, or confirmation that no PR was opened.

## Minimum testing

Run when relevant:

* HTML parsing;
* local link checks;
* JSON-LD validation;
* Medium link verification when involved;
* verification that `sitemap.xml` and `robots.txt` were not modified;
* verification that canonical/meta/H1 stayed unchanged when protected;
* `git diff --check`;
* `git status --short` after commit.

## Operating style

Be conservative.
Be concise.
Do not “improve” what was not requested.
Do not expand the scope.
Do not perform unnecessary aesthetic refactoring.
Do not create new variants.
When a structure has been standardized, preserve it.

## Cerchi d’inchiostro guide standard

Ogni guida autore di Cerchi d’inchiostro deve seguire un modello unico.

### Struttura obbligatoria della guida

Ogni guida deve contenere:

1. meta title;
2. meta description;
3. canonical self-referencing;
4. Open Graph title, description, image;
5. Twitter card/title/description/image;
6. Article JSON-LD;
7. BreadcrumbList JSON-LD;
8. FAQPage JSON-LD quando sono presenti FAQ visibili;
9. hero compatto;
10. cover 1600x900;
11. indice `.guide-toc`;
12. sezioni corpo;
13. Fonti;
14. Prosegui la lettura;
15. Chiusura editoriale.

### Hero standard

Il hero deve essere compatto e uniforme.

Deve contenere solo:

* eyebrow: `Guida NN · Cerchi d’inchiostro`;
* H1;
* sottotitolo/lead breve, massimo circa 90 caratteri;
* CTA primarie:

  * `Hub Cerchi d’inchiostro`;
  * `Triadi` oppure guida precedente/successiva della stessa triade, secondo il modello già approvato.

Non inserire lunghi paragrafi nel hero.
Non inserire apertura editoriale lunga nel hero.
Non inserire newsletter nel hero delle guide autore.
Non creare più varianti di hero.

### Apertura editoriale

L’apertura editoriale lunga va nel corpo guida, non nel hero.

Deve comparire dopo cover/indice secondo il modello reale della guida più recente, senza creare un nuovo design.

### Indice standard

Ogni guida deve avere:

`<nav class="guide-toc" aria-label="Indice della guida NOME AUTORE">`

Il blocco deve avere titolo visivo:

`Indice della guida`

Regole:

* nessuna riga duplicata “Indice” prima del titolo;
* voci indice coerenti con gli H2;
* ogni href deve avere id corrispondente;
* titoli corpo non numerati;
* voci indice numerate solo come testo della pillola, se il modello corrente le usa.

### Corpo guida

Ogni sezione deve usare wrapper coerente con:

`<article class="item guide-section" id="...">`

oppure con il wrapper equivalente già consolidato.

Regole:

* non accorpare sezioni;
* non cambiare ordine senza richiesta;
* non riscrivere contenuto in patch tecniche;
* mantenere H2 puliti;
* usare H3 per sottosezioni;
* mantenere paragrafi leggibili e non martellati.

### Ordine finale standard

Ogni guida deve chiudere in questo ordine:

1. Fonti;
2. Prosegui la lettura;
3. Chiusura editoriale.

La Chiusura editoriale deve essere l’ultimo blocco narrativo della guida.

### Prosegui la lettura standard

Il blocco “Prosegui la lettura” serve alla navigazione editoriale, non alla newsletter.

Deve contenere:

* link all’hub Cerchi;
* link alla pagina Triadi, quando pertinente;
* link agli altri autori della stessa triade;
* pochi link trasversali ad autori già pubblicati, solo se semanticamente utili.

Regole:

* ogni autore citato nel blocco deve essere linkato se la guida è pubblicata;
* non citare guide future non pubblicate;
* non trasformare il blocco in un archivio completo;
* non inserire CTA newsletter nel blocco Prosegui;
* non duplicare lo stesso link nello stesso blocco;
* non lasciare titoli autore come testo non cliccabile se la pagina esiste.

### Newsletter e lettera periodica

La CTA newsletter non deve apparire dentro il blocco Prosegui delle guide autore, salvo richiesta esplicita.

La newsletter può essere richiamata:

* nel footer;
* in pagine indice;
* in pagine contatti;
* in blocchi dedicati se approvati.

### Chiusura editoriale

La chiusura editoriale deve essere fluida, umana, alta e non schematica.

Evitare:

* frasi troppo brevi e martellate;
* serie di frasi “La X non… La Y non…”;
* chiusure da elenco;
* retorica da AI;
* simmetrie meccaniche.

Preferire:

* periodi distesi;
* ritmo variato;
* conclusione saggistica;
* tono alto, chiaro, civile.

### Asset guide

Per le nuove guide, usare naming standard:

`cerchi-guida-NN-nome-autore-temi-principali-1600x900.webp`

Regole:

* non rinominare asset già pubblicati per ragioni cosmetiche;
* non modificare immagini già referenziate da pagine live, og:image, Twitter image, JSON-LD o sitemap senza patch dedicata;
* per asset legacy, creare prima inventario;
* usare WebP 1600x900 per nuove cover;
* non introdurre JPG per nuove cover, salvo eccezione approvata.

### Pagina triadi

Quando una triade viene completata, aggiornare sempre:

* `cerchi/triadi/index.html`;
* meta description della pagina triadi;
* JSON-LD CollectionPage;
* card visibile della nuova triade;
* link alle tre guide;
* eventuale testo “Da dove iniziare”.

Non lasciare una triade pubblicata assente dalla pagina Triadi.

### Hub Cerchi

Quando una nuova guida viene pubblicata, aggiornare sempre:

* `cerchi/index.html`;
* card guida;
* numero guida;
* titolo;
* descrizione;
* immagine;
* alt;
* CTA.

Non modificare homepage automaticamente.
La homepage resta soggetta alla regola delle 9 guide visibili.

### Controlli obbligatori per ogni guida

Ogni patch su guide Cerchi deve verificare:

* H1 presente;
* canonical self-referencing;
* meta title;
* meta description;
* cover esistente;
* og:image;
* twitter:image;
* Article JSON-LD valido;
* BreadcrumbList valido;
* FAQPage valido se presente;
* indice presente;
* href indice/id coerenti;
* assenza placeholder;
* assenza link PDF non richiesti;
* Prosegui la lettura coerente;
* Chiusura editoriale ultima;
* sitemap aggiornata solo quando viene pubblicata nuova pagina;
* homepage non modificata salvo richiesta esplicita.

### Regola anti-variante

Non creare una nuova variante strutturale se esiste già uno standard approvato.

Se una guida precedente usa una struttura diversa, non copiarla automaticamente. Prima identificare il modello guida più recente e più coerente, poi applicare quello.

## Autonomia editoriale fin dalla progettazione · 27 dicembre 2026

Prima di preparare una pubblicazione, applicare la verifica di autonomia di `docs/PUBLICATION_WORKFLOW.md` anche ai testi inseriti in indici, schede, apparati e dossier. Ogni contributo sostanziale approvato e leggibile da sé deve avere un indirizzo permanente per ciascuna edizione approvata. Conservare il contesto, le ancore storiche e i rimandi. Per La presenza / Presence e le due Note d’arte di SISTEMA, l’integrale resta nel percorso attraverso la pagina dedicata, con incipit e accesso dalla posizione storica.

Il principio vale per le nuove pubblicazioni. Per il recupero del pregresso servono fonti verificate e perimetro autorizzato. Restano valide le tutele dei singoli saggi, delle esclusioni dall’indice e delle versioni private. L’autonomia di una nota inglese non equivale alla traduzione del saggio.

## Consolidamento tecnico · 30 dicembre 2026

Per ogni pubblicazione applicare il gate differenziale di `docs/PUBLICATION_WORKFLOW.md`. Ogni pagina canonica deve avere un percorso statico dalla Home e metadati coerenti con l’edizione. Nelle guide distinguere l’autore della guida dal soggetto trattato e dall’editore. Il footer condiviso è presente anche nelle dieci guide storiche. Non reintrodurre eccezioni. Conservare i controlli sulle versioni precedenti con verifiche esatte delle sole variazioni autorizzate.

Escludere modifiche a documenti con credenziali di provenienza senza il master e una procedura che ne preservi la validità. Merge e deploy richiedono decisioni distinte anche quando la pubblicazione è automatica da main.

### Manifesto del Circolo · eccezione tecnica permanente del 30 dicembre 2026

Per preservare i download da vecchi collegamenti esterni, sono ammesse due risposte HTTP 200 per il solo Manifesto. La configurazione attuale di GitHub Pages non consente di impostare l’intestazione canonical sul singolo PDF. L’eccezione mantiene entrambi gli indirizzi e non implica che i motori di ricerca li abbiano consolidati.

- Usare esclusivamente `/assets/docs/manifesto-il-circolo-aps.pdf` nei riferimenti pubblici.
- Conservare `/assets/docs/manifesto-il-circolo-ap.pdf` come alias storico senza nuovi rimandi. Tenere entrambi i PDF fuori da `sitemap.xml`.
- Aggiornare insieme le due copie in caso di revisione approvata. Il controllo `python3 tools/check-public-site.py` verifica presenza, identità binaria, riferimenti statici nelle pagine e assenza dalla sitemap. Verificare separatamente i collegamenti incorporati nei documenti e, dopo ogni rilascio pertinente, entrambe le risposte HTTP 200 con MIME `application/pdf` e contenuto identico.
