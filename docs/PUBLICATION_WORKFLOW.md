# Contratto di pubblicazione — alessandro-gentili.it

**Versione:** 1.0 · **Data:** 2026-10-24 · **Stato:** proposta in PR, non in produzione prima del merge

## Scopo e responsabilità

Un contenuto non è pubblicato correttamente soltanto perché esistono la sua pagina, la cover e un URL in sitemap. Devono essere coerenti anche i percorsi che lo rendono raggiungibile e le relazioni con contenuti già pubblici.

Queste regole valgono **allo stesso modo** per ChatGPT, Codex Desktop e collaboratori che operano sul repository canonico. Prima di pubblicare leggere **AGENTS.md**, questo documento e, per Cerchi, **.agents/skills/cerchi-publisher/SKILL.md**.

**Prima di modificare:** verificare branch main, commit remoto, PR concorrenti, contenuti realmente pubblici, embargo e perimetro autorizzato. DRAFT, PUBLICATION e deploy sono fasi distinte. Una PR o un deploy riusciti non dimostrano né indicizzazione né traffico né valore prodotto.

Non modificare mai in automatico un corpo editoriale approvato, slug, URL, canonical, hreflang, schema, asset esistenti o visual identity per far passare una checklist. Se serve una variazione del perimetro, proporla e ottenere autorizzazione.

## Matrice delle dipendenze

**O = obbligatorio quando applicabile; V = verificare e aggiornare se pertinente; N = nessuna modifica automatica.** Le verifiche riguardano sia nuove pubblicazioni sia gli aggiornamenti che incidono su titolo, data, collegamenti, copertina o stato di pubblicazione.

| Pubblicazione | File/superfici O | Superfici V | Regola di tutela |
| --- | --- | --- | --- |
| **Saggio IT numerato** | Nuova pagina sotto `saggi/`, `saggi.html`, `archivio.html`, `sitemap.xml`, navigazione precedente/successivo sulle pagine coinvolte; le tre card più recenti della `index.html` devono corrispondere ai primi tre saggi pubblicati di `saggi.html` | `temi/`, pagine correlate, `llms.txt`, note EN esistenti, Medium | La Home presenta **sempre le tre uscite più recenti per data**, compresi micro-saggi. Nessun automatismo client-side |
| **Micro-saggio o testo non numerato** | Pagina, `saggi.html`/indice pertinente, `archivio.html`, `sitemap.xml`, Home se tra le tre pubblicazioni più recenti | Temi, link in altri saggi | Un micro-saggio compete alla pari per data di pubblicazione; nessuna distinzione micro/macro per la Home |
| **Guida autore IT** | `cerchi/guide/<slug>/index.html`, cover, `cerchi/index.html`, `sitemap.xml`, inventario `tools/check-i18n-consistency.mjs` con coppia EN effettiva **oppure** dichiarazione IT-only | `cerchi/triadi/index.html` se esiste/si completa la triade, Costellazioni e guide pertinenti, Home, `llms.txt` | La Home NON si aggiorna automaticamente; massimo 9 guide visibili. Hreflang EN solo per equivalenze reali |
| **Guida autore EN** | `en/cerchi/guides/<slug>/index.html`, `en/cerchi/index.html`, `sitemap.xml`, inventario IT/EN e reciprocità `hreflang` **se esiste una coppia equivalente** | Triadi EN, Themes EN, Home EN per conteggi e percorsi, link Medium EN | Non presumere 1:1 tra intero catalogo IT e inglese |
| **Triade completata IT** | `cerchi/triadi/index.html`, link alle tre guide, `cerchi/index.html` per numeri e accesso | `en/cerchi/triads/index.html`, `en/cerchi/index.html`, `en/index.html`, `llms.txt`, Home IT | Il percorso EN può essere un percorso di lettura che rimanda a guide IT, senza fingere l'esistenza delle edizioni EN |
| **Nuova triade/percorso EN** | `en/cerchi/triads/index.html`, indice e sezione del percorso, `en/index.html` per conteggi | Positioning per il collegamento alla triade scelta, `en/cerchi/index.html`, Themes EN, guide realmente equivalenti e `hreflang` soltanto se pertinente | La quantità delle triadi EN non deve coincidere forzatamente con quella IT; entrambe devono dichiarare la propria situazione effettiva |
| **Pagina portfolio/progetto civile** | Pagina, `archivio.html`, `sitemap.xml`, hub portfolio pertinente | Home e collegamenti editoriali correlati | Non convertire automaticamente materiale culturale in un case study professionale |
| **Aggiornamento senza nuova URL** | Pagina originaria, verifica link entranti/uscente e metadati soltanto se effettivamente cambiati | Indici, Home, archivi, EN, Medium e social **se** citano informazioni divenute errate | Nessun nuovo lastmod, canonical o richiesta d'indicizzazione per semplice correzione senza evidenza |

### Quali controlli eseguono già i sistemi

- `tools/check-public-site.py`: esistenza di asset/link locali, H1, main, JSON-LD sintattico, sitemap, componenti, frammenti.
- `tools/check-archive-consistency.mjs`: copertura di saggi e portfolio nell'archivio e nella sitemap; sequenza dei saggi numerati in archivio.
- `tools/check-i18n-consistency.mjs`: inventari, canonical, coppie IT/EN, dichiarazioni IT-only, navigazione linguistica.
- `tools/validate-cerchi-guide.py`: gate **DRAFT** e **PUBLICATION** della singola guida, fonte editoriale e struttura.
- **Nuovo:** `tools/check-publication-connections.mjs`: i **tre saggi più recenti** della Home, ordinamento per data senza distinzione micro/macro, link fra l'ultimo saggio numerato e il predecessore, card delle guide negli hub IT/EN, coerenza dei numeri pubblici IT/EN di guide e triadi. Include test di regressione con mutazioni in memoria.

La verifica **non è** un CMS, non misura l'efficacia SEO/GEO o la corrispondenza con Medium. La selezione editoriale negli altri blocchi della Home, la validità semantica dei link in Costellazioni e la qualità dei percorsi richiedono revisione umana.

## Sequenza applicabile a ogni pubblicazione

1. **INPUT.** Tipo (saggio numerato, micro-saggio, guida IT, guida EN, triade IT/EN, portfolio o revisione); contenuto definitivo, asset, URL canonica e data di pubblicazione approvati; embargo verificato.
2. **PRE-FLIGHT.** Leggere main e `AGENTS.md`; identificare ultima pagina pubblicata e le destinazioni della matrice; individuare PR in corso; distinguere pagine mancanti da eccezioni editoriali autorizzate.
3. **DRAFT.** Preparare il singolo contenuto e le sue dipendenze in un branch separato. Ogni cambiamento alla Home, a indici, a contenuti EN o a file protetti va dichiarato nello scope PR prima del merge. Non toccare contenuti non coinvolti.
4. **RELATION REVIEW.** Verificare manualmente link correlati, ordine dei percorsi, precedente/successivo, dati visibili, numeri nelle descrizioni e reale equivalenza IT/EN. Medium EN porta al sito EN pertinente; Medium IT al sito IT pertinente.
5. **GATE.** Eseguire i controlli pertinenti; per nuove guide usare anche il validatore in modalità PUBLICATION soltanto nel perimetro di pubblicazione autorizzato.
6. **PR.** Descrivere contenuto aggiunto, file di relazione modificati, revisioni umane necessarie, output dei test e rollback. Un test fallito blocca la chiusura della PR, non autorizza ad allargare lo scope.
7. **POST-MERGE.** Solo dopo autorizzazione: deploy, URL live raggiungibili e navigabili, riscontro con lo stato di main. GSC/GA4 sono monitoraggi successivi, non prove immediate di indicizzazione o valore.

### Gate minimo ripetibile

```sh
node tools/check-publication-connections.mjs --self-test
node tools/check-archive-consistency.mjs
node tools/check-i18n-consistency.mjs
python3 tools/check-public-site.py
git diff --check
```

Per una guida, aggiungere `python3 tools/validate-cerchi-guide.py ... --mode PUBLICATION` e relativi argomenti documentati nella skill. I test devono girare anche nella CI; non basta una dichiarazione nel rapporto.

## Politica specifica della homepage

La sezione **"Ultimi saggi" mostra sempre le ultime tre pubblicazioni per data, senza distinzione fra micro-saggi e macro-saggi**. L'ordine è dal più recente al meno recente e coincide con le prime tre card di `saggi.html`. Ciascuna deve riportare la data completa (giorno, mese, anno) per rendere verificabile il criterio. Non scegliere manualmente le seconde/terze card e non basarsi sulla numerazione dei saggi. Nel perimetro della PR #278: **Saggio 19 (14 ottobre 2026), Saggio 18 (30 settembre 2026), micro-saggio «Il giorno in cui un paese torna» (4 settembre 2026)**. L'indice Saggi e l'Archivio conservano la copertura dei precedenti. Modifiche a questa politica richiedono una decisione esplicita e l'adeguamento coerente del test.

Per le guide, la Home resta una selezione autonoma: nessun caricamento obbliga a sostituire le nove card visibili. Nuove triadi possono invece rendere necessario aggiornare spiegazioni e riferimenti nei rispettivi hub.

## Accettazione, STOP e rollback

**Accettazione tecnica:** controlli pertinenti verdi, inclusa prova che l'assenza o l'ordine errato di qualunque dei tre ultimi saggi (anche micro) e conteggi Cerchi obsoleti vengono rilevati; PR con diff limitato; nessun errore pubblico verificato dopo un eventuale deploy.

**STOP:** contenuti non definitivi; link a pagine non pubblicate; equivalenze linguistiche non dimostrate; errore nel gate che richiede modifiche al di fuori dello scope; verifiche non riproducibili; PR in conflitto. Non modificare automaticamente sitemap/canonical/metadata editoriali per “sbloccare” una verifica.

**Rollback:** prima del merge chiudere o correggere la PR; dopo un merge autorizzato, revert mirato dei commit coinvolti e nuova verifica dei link e dei cataloghi.

**Costi:** nessun nuovo servizio e nessuna dipendenza software; tempo di manutenzione limitato al controllo delle superfici realmente connesse. Impatto sul traffico o conversioni da verificare successivamente con dati, senza assumerlo.

## Verifica di autonomia editoriale · 27 dicembre 2026

1. **Prima della bozza**, registrare per ogni contributo l’opera, l’edizione, la lingua, la fonte approvata con revisione e attribuzione, l’URL e gli anchor esistenti, l’URL permanente proposta, la priorità e lo stato. Verificare che un lettore possa comprenderlo e citarlo autonomamente. Documentare la ragione di ogni esclusione. In assenza di testo definitivo, diritti, identità o valore autonomo, sospendere la pagina. Indici, estratti, varianti di stampa, strumenti e traduzioni parziali richiedono una valutazione distinta.
2. **Per ciascuna edizione autonoma**, usare il modello approvato, una sola sede HTML dell’integrale e almeno un link statico contestuale in entrata. Mantenere incipit, anchor e accesso dal contenitore, il ritorno alla fonte e le relazioni della matrice. Verificare l’integrità del testo e delle immagini rispetto alla fonte. Nessuna riscrittura per colmare lacune. Per varianti equivalenti usare hreflang reciproci. Tra nota e saggio, usare un normale collegamento editoriale. Per i PDF verificare titolarità, testo, lingua, accessibilità, equivalenza e intestazioni HTTP prima di consolidare eventuali copie.
3. **Prima della revisione indipendente**, verificare HTTP locale, HTML e link senza JavaScript, ancore storiche, lingua, un H1, title e description distinti, canonical proprio, robots, JSON-LD coerente con opera e autore, anteprima Open Graph e Twitter, immagini, tastiera, contrasto e responsive. Includere soltanto le URL canoniche pubblicabili nella sitemap del candidato. Confrontare con la baseline ed eseguire i gate minimi. Fermarsi in caso di regressioni o duplicazioni.
4. **Rilascio** solo dopo revisione indipendente del diff, verifica editoriale e autorizzazioni distinte. Dopo il deploy autorizzato controllare HTTP, intestazioni, navigazione e resa live. Tenere separati accessibilità pubblica, indicizzazione e risultati di ricerca.

### Collaudo di ogni lotto e verifica dopo il rilascio

- Per ogni lotto conservare separatamente baseline, diff completo, fonti, perimetro, esiti, rilievi della revisione indipendente e decisione dell’autore. Un’approvazione non si estende agli altri lotti. Se cambia main, ricomporre il candidato sulla nuova baseline e ripetere i controlli, inclusi sitemap e collegamenti fra lotti.
- Prima del rilascio eseguire il gate minimo e controllare tutte le pagine coinvolte su server locale, da desktop e telefono. Provare pulsanti, menu, tastiera, touch, lingua, ancore storiche, banner con e senza preferenze, link, immagini e download. Verificare identità autoriale e istituzionale, contenuto, title, H1, description, canonical, hreflang, dati strutturati, Open Graph, indicizzabilità e regressioni.
- Dopo ogni pubblicazione autorizzata ripetere sul dominio reale le prove di navigazione e responsive, i controlli HTTP 200, MIME, X-Robots-Tag, sitemap, metadati, immagini e download con confronto dei file. Registrare data, revisione, URL, risultati e difetti. Sospendere la chiusura del lotto se il sito reale diverge dal candidato.
- Riportare separatamente predisposizione tecnica SEO/GEO, indicizzazione osservata e risultati misurati con fonte e intervallo temporale. Se manca una misurazione, dichiararla assente.

## Gate differenziale · 30 dicembre 2026

- Registrare SHA di partenza, contenuto approvato, pagine e dipendenze variate. Riutilizzare le prove del rilascio precedente per i file identici. Ripetere i controlli manuali solo sui percorsi interessati e sui componenti condivisi coinvolti.
- Il gate minimo resta obbligatorio. `tools/check-public-site.py` verifica anche percorsi statici dalla Home, sitemap nei due sensi, gerarchia, canonical, immagini social, destinazioni di llms.txt e autore e immagine delle guide. Le varianti documentali noindex restano fuori sitemap. Controllare le corrispondenze editoriali e le dimensioni effettive delle immagini nelle pagine modificate.
- Per una nota EN collegare indice e scheda all’unica sede integrale e preservare il frammento di partenza. Accertare che una nota non sia presentata come traduzione integrale del saggio. Per i PDF confrontare lingua, Info e XMP, provenienza, testo, annotazioni e resa pagina per pagina. Conservare ogni URL storico e verificare separatamente il comportamento HTTP.
- Prima della PR eseguire anche `node tools/check-consent-revocation.mjs`, `node --check assets/script.js` e i job di internazionalizzazione pertinenti. Verificare che ogni mutazione negativa sia realmente esercitata. Un aggiornamento delle impronte richiede il confronto con la versione precedente e revisione indipendente.
- Dopo il rilascio confrontare con il commit integrato le risposte HTTP, i file modificati e gli indici. Registrare eventuali limitazioni di terzi e il prossimo controllo necessario. Un rifiuto automatico del servizio esterno non prova che una fonte sia scomparsa.
