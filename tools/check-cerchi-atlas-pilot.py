#!/usr/bin/env python3
"""Preserve the approved Mattei pilot and validate its IT publication proposal."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import tempfile
import subprocess

import cerchi_ei07 as ei07

ROOT = Path(__file__).resolve().parents[1]
PILOT = ROOT / '.agents/skills/cerchi-publisher/pilots/mattei'
MASTER_SHA = '631f47c16143f1716f44a74cfbdea429ac82d9e1a78452593e9bbdd0e2078b66'
EDITORIAL_HTML_SHA = 'dc748b264ed147a0253b477999e2f24d81d5ecb8f2f60c35b647ad962b5b71e2'
METADATA_SHA = 'c64b5fa666c5047d75296bd710686090d12ba5a0d6f24907ee7a5a1183377244'
COVER_SHA = '3465bb1c205175ded358c540fa377f733dbce1e4d098bc9684a0dc2448f9ea05'
spec = importlib.util.spec_from_file_location('publisher', ROOT / 'tools/validate-cerchi-guide.py')
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
BLOCKS = r'<article class="item guide-section"[^>]*>.*?</article>'


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def emphasis(source):
    return [(('strong' if a else 'em'), v.markdown_plain(a or b))
            for a, b in re.findall(r'\*\*(.+?)\*\*|_(.+?)_', source)]



def verify_enrichment(html, manifest=None):
    # Supplemental figures cannot conceal edits to the original HTML articles.
    clean = re.sub(r'\n<figure class="atlas-figure mattei-figure".*?</figure>', '', html, flags=re.S)
    digest = hashlib.sha256(''.join(re.findall(BLOCKS, clean, re.S)).encode()).hexdigest()
    require(digest == EDITORIAL_HTML_SHA, 'Original editorial HTML changed outside the two approved figures')
    metadata_pattern = r'<title\b.*?</title>|<meta\b[^>]*>|<link\b[^>]*rel="(?:canonical|alternate)"[^>]*>|<script type="application/ld\+json">.*?</script>|<h1\b.*?</h1>'
    digest = hashlib.sha256(''.join(re.findall(metadata_pattern, html, re.S)).encode()).hexdigest()
    require(digest == METADATA_SHA, 'Approved title, H1 or metadata changed')
    if manifest is not None:
        require(manifest.get('editorial_html_sha256') == EDITORIAL_HTML_SHA and manifest.get('approved_metadata_sha256') == METADATA_SHA, 'Enrichment preservation manifest changed')
    tree = v.Tree(html)
    figures = [n for n in tree.root.find('figure') if n.attrs.get('data-editorial-figure')]
    require([f.attrs.get('id') for f in figures] == ['mattei-gas-rete', 'mattei-iran-quote'], 'Exactly the two approved figures are required')
    data = [
        [('1946', 'circa 20'), ('1950', '305')],
        [('1949', 'circa 354'), ('1951', '1.266')],
        [('Parte iraniana · NIOC', '50%'), ('Parte italiana · AGIP Mineraria', '50%')],
        [('Iran · entrate fiscali e dividendi NIOC', '75%'), ('Parte italiana', '25%')],
    ]
    tables = [t for f in figures for t in f.find('table')]
    require(len(tables) == 4, 'Figures need four readable data tables')
    for table, expected in zip(tables, data):
        require(len(list(table.find('caption'))) == 1, 'Each table needs a visible caption/unit')
        body = next(table.find('tbody'))
        actual = [tuple(v.normalized(v.content(c)) for c in row.children if isinstance(c, v.Node) and c.tag in {'th','td'}) for row in body.find('tr')]
        require(actual == expected, 'Figure data, approximation or beneficiary changed')
        require(all(h.attrs.get('scope') in {'col','row'} for h in table.find('th')), 'Table headers need row/column scope')
    captions = [v.normalized(v.content(next(t.find('caption')))) for t in tables]
    require('Milioni di metri cubi' in captions[0] and 'Chilometri' in captions[1], 'Gas/network units missing')
    require('prevista' in captions[3] and 'Utili netti' in captions[3], 'Iranian economic split must be explicitly projected net profits')
    require('non garantisce automaticamente il conseguimento dei profitti previsti' in v.content(figures[1]), 'Forecast/result qualification missing')
    require(not list(tree.root.find('p','lead')), 'Repeated hero subtitle restored')
    links = list(next(tree.root.find('nav','guide-toc')).find('a'))
    require(links[0].attrs.get('href') == '#apertura-editoriale' and 'data-atlas-opening' in links[0].attrs, 'TOC must orient the reader during the introduction')
    print('PASS enrichment: original article HTML and approved metadata byte-preserved; 2 static figures with exact source data/units; introduction in TOC; no duplicate lead')


def verify_public_copy(actual, approved):
    if actual == approved:
        return
    # EN34 release authorizes only these exact reciprocal language additions.
    # The archived IT pilot, its editorial bytes and metadata facts stay pinned.
    it = v.BASE + 'cerchi/guide/enrico-mattei-energia-impresa-pubblica-autonomia/'
    en_path = '/en/cerchi/guides/enrico-mattei-energy-public-enterprise-autonomy/'
    canonical = '<link rel="canonical" href="' + it + '">'
    alternates = '\n'.join('<link rel="alternate" hreflang="' + lang + '" href="' + url + '" />'
                           for lang, url in [('it', it), ('en', v.BASE.rstrip('/') + en_path), ('x-default', it)])
    navigation = '<nav class="wrap atlas-breadcrumb" aria-label="Edizioni linguistiche"><a href="' + en_path + '" lang="en" hreflang="en">English edition</a></nav>\n'
    expected = approved.replace(canonical, canonical + '\n' + alternates, 1)
    expected = expected.replace('<div class="wrap atlas-reader">', navigation + '<div class="wrap atlas-reader">', 1)
    require((ROOT / en_path.lstrip('/') / 'index.html').is_file(), 'Reciprocal English edition is missing')
    require(actual == expected, 'Public proposal differs from approved DRAFT outside exact EN34 language additions')


def verify():
    manifest = json.loads((PILOT / 'manifest.json').read_text())
    page, source, cover = (PILOT / manifest['page'], PILOT / manifest['master']['path'], PILOT / manifest['cover']['path'])
    require(hashlib.sha256(source.read_bytes()).hexdigest() == manifest['master']['sha256'] == MASTER_SHA, 'Approved v3 master hash changed')
    require(hashlib.sha256(cover.read_bytes()).hexdigest() == manifest['cover']['sha256'] == COVER_SHA, 'Approved cover bytes changed')
    require(manifest['mode'] == 'DRAFT' and manifest['language'] == 'it', 'Pilot must remain an Italian draft')
    report = []
    release = manifest.get('release')
    if release:
        released_page = ROOT / release['page']
        released_html = ei07.historical_bytes(ROOT, release['page']).decode()
        verify_public_copy(released_html, page.read_text())
        require((ROOT / release['cover']).read_bytes() == cover.read_bytes(), 'Public cover differs from approved DRAFT')
        require((ROOT / release['css']).read_bytes() == (PILOT / 'site/assets/cerchi-mattei.css').read_bytes(), 'Public figure CSS differs from approved DRAFT')
        errors = v.validate(released_page, ROOT / release['cover'], source, ROOT,
                            mode='PUBLICATION', report=report, historical_html=released_html)
        report.append('PUBLICATION proposal verified; archived DRAFT retained unchanged; merge/deploy require human approval')
    else:
        errors = v.validate(page, cover, source, ROOT, report=report)
    require(not errors, '\n'.join(errors))
    html, manuscript = page.read_text(), source.read_text()
    verify_enrichment(html, manifest)

    tree = v.Tree(html)
    articles = list(tree.root.find('article', 'guide-section'))
    require(len(articles) == 41, 'Expected introduction plus 40 sections')
    require(len(list(next(tree.root.find('nav', 'guide-toc')).find('a'))) == 41, 'Expected introduction plus 40 numbered TOC anchors')
    source_sections = re.split(r'^## ', manuscript, flags=re.M)[1:]
    # The index is navigation, not a duplicated body section. Subtitle moves to
    # the opening; every original inline emphasis span remains in source order.
    for i, (article, raw) in enumerate(zip(articles, [source_sections[0], *source_sections[2:]])):
        expected = emphasis(raw)
        if i == 0:
            expected = [('em', v.markdown_plain(manuscript.splitlines()[2])), *expected]
        actual = [(n.tag, v.normalized(v.content(n))) for n in v.walk(article) if n.tag in {'strong', 'em'}]
        require(actual == expected, f'Emphasis changed in editorial section {i}')
        expected_items = len(re.findall(r'^\s*(?:[-*+] |\d+\. )', raw.partition('\n')[2], re.M))
        require(len(list(article.find('li'))) == expected_items, f'List item count changed in section {i}')
    for tag in ('header', 'footer'):
        reference = (ROOT / 'cerchi/guide/carl-von-clausewitz-guerra-politica-limiti-della-forza/index.html').read_text()
        pattern = rf'<{tag} class="{ "site-header" if tag == "header" else "footer"}".*?</{tag}>'
        require(re.search(pattern, html, re.S)[0] == re.search(pattern, reference, re.S)[0], f'Shared IT {tag} changed')
    require(not list(tree.root.find('style')), 'Pilot must not add local CSS')
    require(not any(n.tag == 'script' and n.attrs.get('type') != 'application/ld+json' and not n.attrs.get('src') for n in v.walk(tree.root)), 'Pilot must not add inline JS')
    sitemap = (ROOT / 'sitemap.xml').read_text()
    for n in tree.root.find('a'):
        href = n.attrs.get('href', '')
        if href.startswith('/cerchi/guide/'):
            require(v.BASE.rstrip('/') + href in sitemap, f'Pilot links to an unpublished guide: {href}')
    for line in report:
        print(line)
    print('PASS Mattei: immutable master/cover; 41 sections, introduction + 40 numbered TOC anchors, 16 FAQ; emphasis/list integrity; published relations; shared IT shell')
    return page, cover, source


def self_test(page, cover, source):
    original = page.read_text()
    released = json.loads((PILOT / 'manifest.json').read_text()).get('release')
    if released:
        public = ei07.historical_bytes(ROOT, released['page']).decode()
        verify_public_copy(public, original)
        for label, changed in [
            ('IT editorial change', public.replace('<p>Mattei ne diventa presidente.</p>', '<p>Testo alterato.</p>', 1)),
            ('IT canonical change', public.replace('rel="canonical" href="' + v.BASE, 'rel="canonical" href="https://example.com/', 1)),
            ('extra IT language navigation', public.replace('</main>', '<a href="/en/">Extra</a></main>', 1)),
        ]:
            require(changed != public, 'Inactive IT preservation mutation')
            try:
                verify_public_copy(changed, original)
            except AssertionError:
                print('PASS rejected:', label)
            else:
                raise AssertionError('IT preservation regression escaped: ' + label)
    with tempfile.TemporaryDirectory(prefix='cerchi-atlas-') as temporary:
        temp = Path(temporary)
        candidate = temp / 'cerchi/guide' / page.parent.name / 'index.html'
        candidate.parent.mkdir(parents=True)
        local_css = temp / 'assets/cerchi-mattei.css'
        local_css.parent.mkdir()
        local_css.write_bytes((PILOT / 'site/assets/cerchi-mattei.css').read_bytes())

        # Model the pre-publication tree explicitly, so DRAFT and negative
        # publication tests keep their original meaning after this guide ships.
        fixture_root = temp / 'draft-root'
        fixture_root.mkdir()
        for child in ROOT.iterdir():
            if not child.name.startswith('.') and child.name not in {'cerchi', 'sitemap.xml'}:
                (fixture_root / child.name).symlink_to(child, target_is_directory=child.is_dir())
        (fixture_root / 'cerchi/guide').mkdir(parents=True)
        (fixture_root / 'cerchi/triadi').mkdir()
        for guide in (ROOT / 'cerchi/guide').iterdir():
            if guide.name != page.parent.name:
                (fixture_root / 'cerchi/guide' / guide.name).symlink_to(guide, target_is_directory=True)
        for rel in ['sitemap.xml', 'cerchi/index.html', 'cerchi/triadi/index.html']:
            (fixture_root / rel).write_bytes(subprocess.check_output(['git','show','785525b33b38b6aabe5244f0e0ac8c30e8b620d8:'+rel],cwd=ROOT))

        def run(html=original, *, mode='DRAFT', root=fixture_root):
            candidate.write_text(html)
            return v.validate(candidate, cover, source, root, mode)

        require(not run(), 'Temporary IT draft should pass')
        mutations = [
            ('wrong supplementary opening', original.replace('data-atlas-opening href="#apertura-editoriale"', 'data-atlas-opening href="#vita-essenziale"', 1), 'supplementary TOC opening'),
            ('missing title-only declaration', original.replace(' data-atlas-hero="title-only"', '', 1), 'hero needs one short lead'),
            ('altered introduction heading', original.replace('<h2>Introduzione — Il paese che doveva trovare la propria energia</h2>', '<h2>Un titolo diverso</h2>'), 'introduction heading differs'),
            ('missing paragraph', original.replace('<p>Mattei ne diventa presidente.</p>', '', 1), 'source block'),
            ('altered paragraph', original.replace('Mattei ne diventa presidente.', 'Il testo è stato cambiato.', 1), 'source block'),
            ('added paragraph', original.replace('<p>Mattei ne diventa presidente.</p>', '<p>Mattei ne diventa presidente.</p><p>Aggiunta non autorizzata.</p>', 1), 'added or altered'),
            ('wrong working TOC label', original.replace('>2. Perché Mattei è importante</a>', '>2. Le Sette Sorelle</a>'), 'TOC label/section mismatch'),
            ('unknown anchor', original.replace('href="#vita-essenziale"', 'href="#assente"', 1), 'TOC label/section mismatch'),
            ('duplicate ID', original.replace('id="vita-essenziale"', 'id="costellazione"', 1), 'duplicate HTML IDs'),
            ('closed no-JS TOC', original.replace('<details open>', '<details>'), 'open without JS'),
            ('missing Atlas CSS', original.replace('<link rel="stylesheet" href="/assets/international-atlas.css">', ''), 'Atlas CSS'),
            ('missing defer', original.replace('src="/assets/international-atlas.js" defer', 'src="/assets/international-atlas.js"'), 'Atlas JS'),
            ('wrong canonical', original.replace('rel="canonical" href="https://alessandro-gentili.it/', 'rel="canonical" href="https://example.com/', 1), 'canonical must self-reference'),
            ('wrong schema author', original.replace('"name": "Alessandro Gentili"', '"name": "Enrico Mattei"', 1), 'author must be Alessandro'),
            ('wrong language', original.replace('<html lang="it">', '<html lang="en">'), 'document language must match'),
            ('fake hreflang', original.replace('</head>', '<link rel="alternate" hreflang="it" href="'+v.BASE+'cerchi/guide/'+page.parent.name+'/"><link rel="alternate" hreflang="en" href="'+v.BASE+'en/cerchi/guides/missing/">\n</head>'), 'hreflang target does not exist'),
            ('missing relation', original.replace('/cerchi/guide/adam-smith-scambio-simpatia-ricchezza/', '/cerchi/guide/inesistente/'), 'missing local target'),
            ('FAQ answer under wrong question', original.replace('"text": "Nacque ad Acqualagna, nelle Marche, il 29 aprile 1906. Trascorse una parte significativa della giovinezza a Matelica."', '"text": "Mattei ne diventa presidente."'), 'FAQ answer does not match'),
        ]
        for name, html, expected in mutations:
            require(html != original, f'Inactive mutation: {name}')
            errors = run(html)
            require(any(expected in e for e in errors), f'Mutation escaped its gate: {name}: {errors}')
            print('PASS rejected:', name)
        for name, changed in [
            ('gas approximation removed', original.replace('circa 20<span', '20<span', 1)),
            ('wrong gas value', original.replace('>305<span', '>306<span', 1)),
            ('forecast caption removed', original.replace('Ripartizione economica prevista <span>', 'Ripartizione economica <span>', 1)),
            ('projected share changed', original.replace('<td>75%</td>', '<td>70%</td>', 1)),
            ('original text moved into figure', original.replace('<p>Mattei ne diventa presidente.</p>', '', 1).replace('<p class="atlas-label">Sezione 13', '<p>Mattei ne diventa presidente.</p><p class="atlas-label">Sezione 13', 1)),
            ('extra figure', original.replace('</main>', '<figure data-editorial-figure="extra"></figure></main>', 1)),
        ]:
            require(changed != original, 'Inactive enrichment mutation: '+name)
            try:
                verify_enrichment(changed)
            except AssertionError:
                print('PASS rejected enrichment:', name)
            else:
                raise AssertionError('Enrichment mutation escaped: '+name)
        require(any('internal accessible title' in e for e in run(original.replace('aria-labelledby="mattei-gas-rete-title"', 'aria-labelledby="missing"', 1))), 'Figure accessible-title gate lost')
        print('PASS rejected figure with missing accessible title')
        errors = run(mode='PUBLICATION')
        for expected in ('included in sitemap', 'linked from cerchi/index.html', 'linked from cerchi/triadi/index.html'):
            require(any(expected in e for e in errors), f'PUBLICATION gate lost: {expected}')
        print('PASS PUBLICATION refuses unlisted/unconnected IT draft')

        mirror = temp / 'public-root'
        mirror.mkdir()
        for child in ROOT.iterdir():
            if not child.name.startswith('.') and child.name != 'sitemap.xml':
                (mirror / child.name).symlink_to(child, target_is_directory=child.is_dir())
        canonical = v.BASE + 'cerchi/guide/' + page.parent.name + '/'
        (mirror / 'sitemap.xml').write_text((ROOT / 'sitemap.xml').read_text().replace('</urlset>', '<url><loc>'+canonical+'</loc></url></urlset>'))
        require(any('DRAFT candidate must remain absent' in e for e in run(root=mirror)), 'DRAFT allowed a public sitemap entry')
        print('PASS DRAFT refuses sitemap inclusion')
        legacy = original.replace('guide-page international-atlas atlas-guide', 'guide-page')
        legacy = legacy.replace(' data-atlas-hero="title-only"', '')
        legacy = legacy.replace('</h1>', '</h1><p class="lead">Energia, impresa pubblica e autonomia</p>', 1)
        legacy = re.sub(r'<a data-atlas-opening[^>]*>.*?</a>', '', legacy)
        legacy = re.sub(r'<figure class="atlas-figure mattei-figure".*?</figure>', '', legacy, flags=re.S)
        legacy = legacy.replace('<aside class="atlas-contents">', '<article class="item guide-index">').replace('</aside>', '</article>')
        legacy = legacy.replace('<nav class="guide-toc" aria-label="Indice della guida Enrico Mattei">', '<nav class="guide-toc" aria-label="Indice della guida Enrico Mattei"><h2>Indice della guida</h2>')
        require(not run(legacy), 'Legacy guide-index contract regressed')
        require(any('exactly one .guide-index' in e for e in run(legacy.replace('item guide-index', 'item'))), 'Legacy wrapper check weakened')
        print('PASS legacy structure remains valid and missing index remains blocked')

        # A small synthetic EN manuscript tests the same new-guide flow without
        # pretending to translate Mattei or changing any published English page.
        en_page = temp / 'en/cerchi/guides/atlas-fixture/index.html'
        en_page.parent.mkdir(parents=True)
        en_source = temp / 'english.md'
        en_source.write_text('# Atlas fixture\n\n_A complete subtitle._\n\n## Introduction\n\nAn original opening.\n\n## Contents\n\n1. Body\n2. Sources\n3. Continue reading\n4. Editorial closing\n\n## 1. Body\n\nAn original paragraph.\n\n## 2. Sources\n\nA source note.\n\n## 3. Continue reading\n\nA reading direction.\n\n## 4. Editorial closing\n\nAn original conclusion.\n')
        old_url = v.BASE + 'cerchi/guide/' + page.parent.name + '/'
        new_url = v.BASE + 'en/cerchi/guides/atlas-fixture/'
        en_html = original.replace('<link rel="stylesheet" href="/assets/cerchi-mattei.css">', '')
        en_html = en_html.replace(old_url, new_url).replace('<html lang="it">', '<html lang="en">').replace('"inLanguage": "it-IT"', '"inLanguage": "en"')
        en_html = en_html.replace('Guida 34 · Cerchi d’inchiostro', 'Guide 34 · Circles of Ink').replace('Hub Cerchi d’inchiostro', 'Circles of Ink hub').replace('Indice della guida Enrico Mattei', 'Atlas fixture guide contents').replace('Indice della guida', 'In this guide')
        en_html = en_html.replace('href="/cerchi/"', 'href="/en/cerchi/"').replace('href="/cerchi/triadi/"', 'href="/en/cerchi/triads/"')
        en_html = en_html.replace('"item": "'+v.BASE+'"', '"item": "'+v.BASE+'en/"').replace('"item": "'+v.BASE+'cerchi/"', '"item": "'+v.BASE+'en/cerchi/"')
        en_html = re.sub(r'<h1>.*?</h1>', '<h1>Atlas fixture</h1>', en_html, count=1)
        en_html = re.sub(r'<script type="application/ld\+json">\s*{\s*"@context": "https://schema.org",\s*"@type": "FAQPage".*?</script>', '', en_html, flags=re.S)
        en_html = re.sub(r'<nav class="guide-toc".*?</nav>', '<nav class="guide-toc" aria-label="Atlas fixture guide contents">'+''.join(f'<a href="#{sid}">{i}. {name}</a>' for i,(sid,name) in enumerate([('body','Body'),('sources','Sources'),('continue-reading','Continue reading'),('closing','Editorial closing')],1))+'</nav>', en_html, count=1, flags=re.S)
        en_articles = '<article class="item guide-section" id="opening"><h2>Introduction</h2><p><em>A complete subtitle.</em></p><p>An original opening.</p></article>'
        for sid, name, text in [('body','Body','An original paragraph.'),('sources','Sources','A source note.'),('continue-reading','Continue reading','A reading direction.'),('closing','Editorial closing','An original conclusion.')]:
            actions = '<div class="actions"><a href="/en/cerchi/">Circles of Ink hub</a></div>' if sid == 'continue-reading' else ''
            en_articles += f'<article class="item guide-section" id="{sid}"><h2>{name}</h2><p>{text}</p>{actions}</article>'
        en_html = re.sub(BLOCKS, '', en_html, flags=re.S).replace('<div class="guide-body atlas-reading">', '<div class="guide-body atlas-reading">'+en_articles)
        en_html = en_html.replace('href="#fonti-metodo-e-copyright"', 'href="#sources"')
        shell = (ROOT / 'en/cerchi/guides/carl-von-clausewitz-war-politics-limits-of-force/index.html').read_text()
        for tag, css in [('header', 'site-header'), ('footer', 'footer')]:
            pattern = rf'<{tag} class="{css}".*?</{tag}>'
            en_html = re.sub(pattern, lambda _: re.search(pattern, shell, re.S)[0], en_html, count=1, flags=re.S)
        en_page.write_text(en_html)
        # The synthetic Guide 34 must not collide with the real EN34 release.
        # Keep publication indexes/sitemap intact, but isolate its guide catalog.
        en_fixture_root = temp / 'en-root'
        en_fixture_root.mkdir()
        for child in ROOT.iterdir():
            if not child.name.startswith('.') and child.name != 'en':
                (en_fixture_root / child.name).symlink_to(child, target_is_directory=child.is_dir())
        (en_fixture_root / 'en/cerchi/guides').mkdir(parents=True)
        for child in (ROOT / 'en').iterdir():
            if child.name != 'cerchi':
                (en_fixture_root / 'en' / child.name).symlink_to(child, target_is_directory=child.is_dir())
        for child in (ROOT / 'en/cerchi').iterdir():
            if child.name != 'guides':
                (en_fixture_root / 'en/cerchi' / child.name).symlink_to(child, target_is_directory=child.is_dir())
        errors = v.validate(en_page, cover, en_source, en_fixture_root)
        require(not errors, 'EN fixture failed: '+ '\n'.join(errors))
        errors = v.validate(en_page, cover, en_source, en_fixture_root, 'PUBLICATION')
        for expected in ('included in sitemap', 'linked from en/cerchi/index.html', 'linked from en/cerchi/triads/index.html'):
            require(any(expected in e for e in errors), f'EN PUBLICATION gate lost: {expected}')
        print('PASS synthetic EN DRAFT and localized PUBLICATION barriers')
        # Legacy TOC aliases remain selective, not an arbitrary href exemption.
        require(v.toc_label_matches('FAQ', 'Domande frequenti'), 'Legacy FAQ alias regressed')
        require(not v.toc_label_matches('Curiosità', 'Vita essenziale'), 'Editorial alias accepts wrong H2')
        require(not v.final_headings_valid(['Fonti', 'Chiusura editoriale', 'Prosegui la lettura']), 'Final order gate regressed')
        print('PASS legacy alias and final-order regression checks')


def check_triad15_profiles():
    from unittest.mock import patch

    profiles = v.TRIAD15_APPROVED
    require(len(profiles) == 6 and {(p["number"], p["language"]) for p in profiles.values()}
            == {(number, language) for number in (43, 44, 45) for language in ("it", "en")},
            "Expected one pinned master for each Triad XV guide and language")
    require(not (profiles.keys() & v.TRIAD14_APPROVED.keys()), "A new pin shadows Triad XIV")
    for profile in profiles.values():
        tail = profile["final_headings"]
        language = profile["language"]
        require(v.final_headings_valid(tail, language, profile), "Exact pinned sequence rejected")
        require(not v.final_headings_valid(tail[:-1], language, profile), "Missing closing accepted")
        require(not v.final_headings_valid([tail[0], *tail], language, profile), "Duplicate sources accepted")
        require(not v.final_headings_valid([tail[1], tail[0], *tail[2:]], language, profile),
                "Reordered pinned sections accepted")
        require(not v.final_headings_valid([*tail[:-1], tail[-1] + " altered"], language, profile),
                "Changed pinned closing accepted")
        for label, heading in profile["toc_aliases"].items():
            require(not v.toc_label_matches(label, heading), "Pinned alias escaped into general matching")
            require(v.toc_label_matches(label, heading, profile), "Pinned alias rejected")
            require(not v.toc_label_matches(label, heading + " altered", profile), "Altered alias target accepted")

    with tempfile.TemporaryDirectory(prefix="cerchi-pinned-comments-") as directory:
        source = Path(directory) / "guide.md"
        public = "# John Berger\n\nPublic paragraph.\n"
        frozen = "<!-- editorial status -->\n\n" + public + "\n<!-- internal interaction specification -->\n"
        source.write_text(frozen)
        require(v.source_text(source) == frozen, "Unpinned source comments were stripped")
        profile = next(p for p in profiles.values() if p["number"] == 44)
        with patch.object(v, "approved_source_profile", return_value=profile):
            require(v.source_text(source).strip() == public.strip(), "Pinned comments leaked into the public text")
            source.write_text(frozen + "<!-- extra comment -->\n")
            try:
                v.source_text(source)
            except ValueError:
                pass
            else:
                raise AssertionError("Unexpected internal comment count accepted")
    matrix = ["| Dimension | Evidence |", "| --- | --- |", "| 1. Visible content | A and B |"]
    require(v.manuscript_blocks(matrix) == ["Dimension Evidence Visible content A and B"],
            "Legacy table normalization changed")
    require(v.manuscript_blocks(matrix, preserve_table_ordinals=True)
            == ["Dimension Evidence 1. Visible content A and B"], "Pinned table ordinal was lost")
    for profile in profiles.values():
        if profile["number"] == 45:
            require(profile["final_headings"][profile["progress_offset"]].casefold()
                    in {"further reading", "prosegui la lettura"}, "Hub link check targets the wrong section")
    print("PASS Triad XV pinned comments, index, numbered table rows and final-order checks")


def check_triad16_profiles():
    profiles = v.TRIAD16_APPROVED
    expected = {(number, language) for number in (46, 47, 48) for language in ("it", "en")}
    require(len(profiles) == 6 and {(p["number"], p["language"]) for p in profiles.values()} == expected,
            "Expected six unique Triad XVI editions")
    require(not (profiles.keys() & (v.TRIAD14_APPROVED.keys() | v.TRIAD15_APPROVED.keys())),
            "Triad XVI shadows a previous source hash")
    for profile in profiles.values():
        tail = profile["final_headings"]
        language = profile["language"]
        require(v.final_headings_valid(tail, language, profile), "Pinned closing rejected")
        for changed in (tail[:-1], [tail[1], tail[0], tail[2]], [tail[0], *tail],
                        [*tail[:-1], tail[-1] + " altered"],
                        ["Fonti", "Prosegui la lettura", "Chiusura editoriale"] if language == "it"
                        else ["Sources", "Continue reading", "Editorial closing"]):
            require(not v.final_headings_valid(changed, language, profile), "Unapproved XVI tail accepted")
    print("PASS Triad XVI: six unique profiles and 30 final-sequence rejection cases")


def check_campanella_workflow_line(source, original, profile, altered):
    from unittest.mock import patch

    text = original.decode("utf-8")
    lines = text.splitlines(keepends=True)
    workflow = lines[3]
    require(workflow == profile["internal_workflow_line"] + "\n", "Approved workflow line mismatch")
    editorial = "".join(lines[:3] + lines[4:])
    require(v.source_text(source) == editorial, "Editorial input differs beyond the fourth line")

    for unpinned in (text + "\n", text + workflow):
        altered.write_text(unpinned, encoding="utf-8")
        require(v.approved_source_profile(altered) is None and v.source_text(altered) == unpinned,
                "Unpinned input lost a workflow line")

    with patch.object(v, "approved_source_profile", return_value=profile):
        for changed in (
            editorial,
            "".join(lines[:3] + ["*Different historical status*\n"] + lines[4:]),
            "".join(lines[:3] + ["\n"] + lines[3:]),
        ):
            altered.write_text(changed, encoding="utf-8")
            try:
                v.source_text(altered)
            except ValueError as error:
                require("workflow line does not match" in str(error), "Unexpected workflow-line error")
            else:
                raise AssertionError("Missing, changed or displaced workflow line accepted")
        # The exact line at another position lies outside the exclusion.
        altered.write_text(text + workflow, encoding="utf-8")
        require(v.source_text(altered) == editorial + workflow, "More than the fourth line was excluded")


def check_triad16_bundle(bundle):
    from unittest.mock import patch

    manifest = json.loads((bundle / "manifest.json").read_text(encoding="utf-8"))
    packages = manifest["pacchetti"]
    require(set(packages) == {f"{number}-{lang}" for number in (46, 47, 48) for lang in ("IT", "EN")},
            "A2 manifest needs all six guides")
    mutation_count = 0
    layout_rejections = 0
    with tempfile.TemporaryDirectory(prefix="cerchi-xvi-source-mutations-") as directory:
        for edition, package in sorted(packages.items()):
            record = package["master"]
            source = bundle / record["copia"]
            cover = bundle / package["cover"]
            original = source.read_bytes()
            digest = hashlib.sha256(original).hexdigest()
            require(digest == record["sha256"] and digest.startswith(record["prefisso_atteso"]),
                    f"{edition}: master hash mismatch")
            number, language = int(edition[:2]), edition[-2:].lower()
            profile = v.approved_source_profile(source)
            require(profile and (profile["number"], profile["language"]) == (number, language),
                    f"{edition}: source profile mismatch")
            other_language = "en" if language == "it" else "it"
            require(v.approved_cover_matches(profile, cover, number, language),
                    f"{edition}: original WebP mismatch")
            require(not v.approved_cover_matches(profile, cover, number, other_language)
                    and not v.approved_cover_matches(profile, cover, number + 1, language),
                    f"{edition}: cover pin accepted on a different edition")

            title, subtitle, intro, index, sections = v.manuscript_structure(source)
            lines = original.decode("utf-8").splitlines()
            evidence = package["preflight"]
            index_at = evidence["riga_indice"] - 1
            require(lines[0] == "# " + title and lines[index_at] == evidence["titolo_indice"],
                    f"{edition}: title or index boundary changed")
            starts = [i for i in range(index_at + 1, len(lines)) if lines[i].startswith("## ")]
            require(len(starts) == len(index) == len(sections) == evidence["sezioni_h2_dopo_indice"],
                    f"{edition}: source sections missing")
            require(index == [v.markdown_plain(line.partition(". ")[2])
                              for line in lines[index_at + 1:starts[0]] if line.strip()],
                    f"{edition}: numbered index text changed")
            subtitle_at = next(i for i, line in enumerate(lines[1:], 1) if line.strip())
            require(v.markdown_plain(lines[subtitle_at].removeprefix("## ")) == subtitle,
                    f"{edition}: subtitle changed")
            opening = lines[subtitle_at + 1:index_at]
            if number == 46:
                altered = Path(directory) / source.name
                check_campanella_workflow_line(source, original, profile, altered)
                opening = lines[subtitle_at + 1:3] + lines[4:index_at]
            else:
                require(v.source_text(source) == original.decode("utf-8"),
                        f"{edition}: non-Campanella source text changed")
            if "opening_heading" in profile:
                heading = "## " + profile["opening_heading"]
                require(opening.count(heading) == 1, f"{edition}: named opening missing")
                opening = [line for line in opening if line != heading]
            require(intro == v.manuscript_blocks(opening), f"{edition}: opening or edition lines lost")

            for label, (heading, _, blocks), start, end in zip(index, sections, starts, starts[1:] + [len(lines)]):
                require(v.toc_label_matches(label, heading, profile)
                        and not v.toc_label_matches("Altered index label", heading, profile),
                        f"{edition}: index-to-heading correspondence lost")
                require(heading == v.markdown_plain(re.sub(r"^## (?:\d+\. )?", "", lines[start])),
                        f"{edition}: body H2 changed")
                require(blocks == v.manuscript_blocks(lines[start + 1:end]),
                        f"{edition}: content missing, changed or reordered")
            headings = [heading for heading, _, _ in sections]
            require(v.final_headings_valid(headings, language, profile), f"{edition}: final headings rejected")

            faq_at = next(i for i, heading in enumerate(headings) if v.is_faq_heading(heading, profile))
            faq_lines = lines[starts[faq_at] + 1:starts[faq_at + 1]]
            questions = sections[faq_at][1]
            if number == 46:
                faq_rows = [line for line in faq_lines if line.strip()]
                expected_questions = [v.markdown_plain(line.split("**")[1]) for line in faq_rows]
                require([v.markdown_plain(line) for line in faq_rows] == sections[faq_at][2],
                        f"{edition}: inline FAQ answers lost")
                expected_h4 = "#### " + profile["h4_heading"]
                require([label for _, labels, _ in sections for label in labels if label.startswith("#### ")]
                        == [expected_h4] and lines.count(expected_h4) == 1,
                        f"{edition}: H4 lost or flattened")
            else:
                faq_rows = [line for line in faq_lines if line.startswith("### ")]
                expected_questions = [v.markdown_plain(line[4:]) for line in faq_rows]
            require(questions == expected_questions and len(questions) == evidence["faq"],
                    f"{edition}: FAQ questions missing or reordered")

            first_entry = next(line for line in lines[index_at + 1:starts[0]] if line.strip())
            wrong_ordinal = original.replace(first_entry.encode(), ("2. " + first_entry[3:]).encode(), 1)
            mutations = [
                original + b"\n",
                wrong_ordinal,
                original.replace(faq_rows[0].encode(), b"Altered FAQ question", 1),
                original.replace(lines[starts[-1]].encode(), b"## Altered closing", 1),
                original.replace(lines[index_at].encode(), b"## Altered contents", 1),
            ]
            if number == 46:
                mutations.append(original.replace(expected_h4.encode(), expected_h4[1:].encode(), 1))
            else:
                opening_heading = "## " + profile["opening_heading"]
                mutations.append(original.replace(opening_heading.encode(), b"## Generic opening", 1))
            for changed in mutations:
                require(changed != original, f"{edition}: ineffective mutation fixture")
                altered = Path(directory) / source.name
                altered.write_bytes(changed)
                require(v.approved_source_profile(altered) is None, f"{edition}: altered master kept profile")
                try:
                    v.manuscript_structure(altered)
                except ValueError:
                    mutation_count += 1
                else:
                    raise AssertionError(f"{edition}: mutated source acquired compatibility")
            # Exercise the structure guards independently of the hash rejection.
            invalid_layouts = [(wrong_ordinal, "consecutive numbered list")]
            if number == 46:
                invalid_layouts.append((mutations[2], "bold question followed by its inline answer"))
                wrong_h4 = original.replace(expected_h4.encode(), b"#### Altered H4", 1)
                invalid_layouts.append((wrong_h4, "unsupported Markdown structure"))
            else:
                invalid_layouts.append((mutations[-1], "emphasized subtitle needs"))
            with patch.object(v, "approved_source_profile", return_value=profile):
                for changed, expected_error in invalid_layouts:
                    altered.write_bytes(changed)
                    try:
                        v.manuscript_structure(altered)
                    except ValueError as error:
                        require(expected_error in str(error), f"{edition}: unexpected structure error: {error}")
                        layout_rejections += 1
                    else:
                        raise AssertionError(f"{edition}: malformed layout accepted")
            require(source.read_bytes() == original, f"{edition}: master bytes changed during the tests")
            print(f"PASS {edition}: {len(sections)} sections, {len(index)} index entries, {len(questions)} FAQs, SHA-256 {digest}")
    print(f"PASS Triad XVI: {mutation_count} altered-master and {layout_rejections} independent structure rejection cases")
    print("PASS Campanella: two exact line exclusions, 12 selectivity cases, other four sources unchanged")


def check_triad17_profiles():
    profiles = v.TRIAD17_APPROVED
    expected = {(number, lang) for number in (49, 50, 51) for lang in ("it", "en")}
    historical = v.TRIAD14_APPROVED.keys() | v.TRIAD15_APPROVED.keys() | v.TRIAD16_APPROVED.keys()
    require(len(profiles) == 6 and {(p["number"], p["language"]) for p in profiles.values()} == expected,
            "Expected six unique Triad XVII editions")
    require(not (profiles.keys() & historical), "Triad XVII shadows a previous source hash")
    require(len({p["slug"] for p in profiles.values()}) == 6, "Triad XVII paths must be unique")
    for profile in profiles.values():
        tail, lang = profile["final_headings"], profile["language"]
        require(v.final_headings_valid(tail, lang, profile), "Pinned XVII closing rejected")
        for changed in (tail[:-1], [tail[1], tail[0], *tail[2:]], [tail[0], *tail],
                        [*tail[:-1], tail[-1] + " altered"]):
            require(not v.final_headings_valid(changed, lang, profile), "Unapproved XVII tail accepted")
    print("PASS Triad XVII: six named profiles and 24 final-sequence rejection cases")


def check_triad17_bundle(bundle):
    """Run the canonical Publisher and International gates on the private B delivery."""
    import runpy
    from shutil import copyfile

    bundle = bundle.resolve()
    candidate = bundle / "site"
    editions = {e["edizione"]: e for e in json.loads((bundle / "MANIFEST.json").read_text())["edizioni"]}
    require(set(editions) == {f"{p['number']}_{p['language'].upper()}" for p in v.TRIAD17_APPROVED.values()},
            "Private B delivery needs all six named editions")
    verify_new = runpy.run_path(str(ROOT / "tools/check-international-guide.py"))["verify_new"]

    def overlay(baseline, draft, destination):
        destination.mkdir()
        entries = {p.name for p in baseline.iterdir() if not p.name.startswith(".")}
        for name in sorted(entries | {p.name for p in draft.iterdir()}):
            old, new, target = baseline / name, draft / name, destination / name
            if old.is_dir() and new.is_dir():
                overlay(old, new, target)
            else:
                target.symlink_to(new if new.exists() else old)

    with tempfile.TemporaryDirectory(prefix="cerchi-xvii-draft-") as directory:
        temp = Path(directory).resolve()
        mirror = temp / "mirror"
        overlay(ROOT, candidate, mirror)
        international_root = temp / "international"
        verify_new.__globals__["ROOT"] = international_root
        rejected = 0
        projection_rejections = 0
        for key, entry in sorted(editions.items()):
            page, cover, source = candidate / entry["html"], candidate / entry["cover"], bundle / entry["master"]
            for name, file in (("html", page), ("cover", cover), ("master", source)):
                require(hashlib.sha256(file.read_bytes()).hexdigest() == entry[f"sha256_{name}"],
                        f"{key}: private {name} differs from its manifest")
            number, lang = int(key[:2]), key[-2:].lower()
            profile = v.approved_source_profile(source)
            require(bool(profile and profile["number"] == number and profile["language"] == lang),
                    f"{key}: approved master pin mismatch")
            html = page.read_text(encoding="utf-8")
            errors = v.validate(page, cover, source, mirror)
            require(not errors, f"{key}: Publisher DRAFT rejected {errors}")
            raw = source.read_bytes()
            if "workflow_sha256" in profile:
                lines = raw.splitlines(keepends=True)
                preimage = lines[6]
                offset = sum(map(len, lines[:6]))
                editorial = v.source_text(source).encode("utf-8")
                require(editorial[:offset] + preimage + editorial[offset:] == raw,
                        f"{key}: workflow exclusion is not exactly invertible")
            else:
                require(v.source_text(source).encode("utf-8") == raw, f"{key}: master text changed")

            wrong_master = temp / source.name
            wrong_master.write_bytes(raw + b"\n")
            wrong_cover = temp / cover.name
            cover_bytes = cover.read_bytes()
            wrong_cover.write_bytes(cover_bytes[:-1] + bytes([cover_bytes[-1] ^ 1]))
            other = editions[f"{number}_{'IT' if lang == 'en' else 'EN'}"]
            for bad_cover, bad_source, error in (
                (cover, wrong_master, "Triad XVII requires"),
                (wrong_cover, source, "Triad XVII cover"),
                (cover, bundle / other["master"], "Triad XVII requires"),
            ):
                require(any(error in e for e in v.validate(page, bad_cover, bad_source, mirror)),
                        f"{key}: Publisher accepted wrong source or cover")
                rejected += 1
            cases = (
                (html.replace("<h1>", "<h1>Altered ", 1), "manuscript H1"),
                (re.sub(r"(<td\b[^>]*>)", r"\1Altered ", html, count=1), "Atlas section"),
                (re.sub(r'(<article class="item guide-section xvii-sources".*?</article>)(\s*)'
                        r'(<article class="item guide-section".*?</article>)',
                        r"\3\2\1", html, count=1, flags=re.S), "final sections"),
                (html.replace('"text": "', '"text": "Altered ', 1), "FAQPage"),
                (re.sub(r'(<nav class="guide-toc".*?<a[^>]*href=")#[^"]+',
                        r"\1#unavailable", html, count=1, flags=re.S), "TOC"),
            )
            for changed, error in cases:
                require(changed != html and any(error in e for e in
                        v.validate(page, cover, source, mirror, historical_html=changed)),
                        f"{key}: Publisher did not reject the intended mutation: {error}")
                rejected += 1
            changes = [html.replace(f' id="{anchor}"', "", 1) for anchor in profile.get("anchor_aliases", {})]
            if "opening_ordinal" in profile:
                opening = next(line for line in html.splitlines() if "data-atlas-opening " in line)
                changes.append(html.replace(opening, opening.replace('">1. ', '">2. ', 1), 1))
            for changed in changes:
                require(changed != html and any("editorial fragment changed" in e for e in
                        v.validate(page, cover, source, mirror, historical_html=changed)),
                        f"{key}: Publisher accepted an altered editorial alias or ordinal")
                projection_rejections += 1
            print(f"PASS {key}: Publisher DRAFT, exact source and cover, eight targeted rejections")
            if lang != "en":
                continue
            trial = international_root / entry["html"]
            trial_cover = international_root / entry["cover"]
            trial.parent.mkdir(parents=True, exist_ok=True)
            trial_cover.parent.mkdir(parents=True, exist_ok=True)
            copyfile(page, trial)
            copyfile(cover, trial_cover)
            verify_new(trial)
            for anchor in ("introduction", "sources"):
                changed = html.replace(f'id="{anchor}"', f'id="altered-{anchor}"', 1)
                require(changed != html, f"{key}: ineffective International fixture")
                trial.write_text(changed, encoding="utf-8")
                try:
                    verify_new(trial)
                except (AssertionError, SystemExit) as exc:
                    require("opening and sources as static articles" in str(exc),
                            f"{key}: unexpected International rejection: {exc}")
                    rejected += 1
                else:
                    raise AssertionError(f"{key}: International accepted missing {anchor}")
    require(rejected == 54, "Expected the 54 private B rejections")
    print(f"PASS Triad XVII: {rejected} targeted negative cases, {projection_rejections} additional projection rejections")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('--triad16-bundle', type=Path, help='Extracted private Triad XVI A2 bundle')
    parser.add_argument('--triad17-bundle', type=Path, help='Extracted private Triad XVII B delivery')
    args = parser.parse_args()
    paths = verify()
    if args.self_test:
        self_test(*paths)
        check_triad15_profiles()
        check_triad16_profiles()
        check_triad17_profiles()
    if args.triad16_bundle:
        check_triad16_bundle(args.triad16_bundle)
    if args.triad17_bundle:
        check_triad17_bundle(args.triad17_bundle)
