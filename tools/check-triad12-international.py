"""Preserve Triads I–XIV and verify the exact approved bilingual Triad XV release."""
import argparse
from datetime import date
from functools import lru_cache
from itertools import combinations
import hashlib
import html
import importlib.util
import json
from pathlib import Path
import re
from runpy import run_path
import subprocess
from urllib.parse import urljoin, urlparse
import xml.etree.ElementTree as ET

import cerchi_ei06b as ei06b
import cerchi_ei07 as ei07
import cerchi_ei08 as ei08
import cerchi_ei09 as ei09

ROOT = Path(__file__).resolve().parents[1]
BASE = 'b28cb6845ea48c83ff3f51bd3b97f18ac2364631'
SHA = '022349195e2cfbfee0e0e7af7d98ca101112c3f364d7efabc07fbfd8a00fcdb0'
PAGE = 'en/cerchi/triads/index.html'
IT_PAGE = 'cerchi/triadi/index.html'
GATEWAY_POSITIONING = b'<a href="/en/positioning/">International gateway</a>'
GATEWAY_HOME = b'<a href="/en/">International gateway</a>'
FROZEN_RELEASE = '36e45bc8b1af40593e25df7092311475e03062f5'
SOURCE13 = 'd5a16500948e533e11a121c3fc5e6226517d80ce'
SOURCES13 = {
    'it': ('01_TRIADE13_TESTO_IT_APPROVATO.md', '7f5f8f106fd3869d8248f369d361fba2a5ae07cb906685c1d809a24d03a6c9b0'),
    'en': ('02_TRIAD13_TEXT_EN_APPROVED.md', 'd71d098f187ef4a1427b3e400c7d0376da2b68aafd66e5930c00d4a775341873'),
}
PAIRS13 = [
    ('edgar-morin-knowledge-and-its-blind-spots', 'edgar-morin-la-conoscenza-e-i-suoi-punti-ciechi'),
    ('rachel-carson-life-after-the-intervention', 'rachel-carson-la-vita-dopo-l-intervento'),
    ('john-maynard-keynes-economy-of-an-uncertain-future', 'john-maynard-keynes-economia-futuro-incerto'),
]
# Author-authorized Italian-only release, 18 November 2026. The private master
# stays outside the public repository. Its complete ordered HTML block/inline
# signature was independently derived with markdown-it from these exact bytes;
# the digest covers every word, heading, emphasis boundary and link destination.
TRIAD14_BASE = '54f6b560f3c8cdce472c95469af4009e09647d38'
TRIAD14_SOURCE_SHA = '9be74bb40dd08229157a91e0867a6880fe250b256a4f1885e5a7e6e90d853600'
TRIAD14_EDITORIAL_SHA = '9664a45e24f5ea216931258ea23798c5b5fac5349dcf059b62285101930112e5'
TRIAD14_PAGE = 'cerchi/triadi/legge-colpa-punizione/index.html'
TRIAD14_URL = 'https://alessandro-gentili.it/cerchi/triadi/legge-colpa-punizione/'
BILINGUAL14_BASE = 'e47640c7289c60b4aecd3be79ba8f4e0a6934d47'
TRIAD14_EN_SOURCE_SHA = '30190402c1ac5129b52bda55d53e58b18a6c366cbbf352031b90a399d5d20e25'
TRIAD14_EN_EDITORIAL_SHA = '8f6a33f3f9bbd4e188de29112ed20783f03986477a75137375f329348bf4b5c6'
TRIAD14_EN_PAGE = 'en/cerchi/triads/law-guilt-punishment/index.html'
TRIAD14_EN_URL = 'https://alessandro-gentili.it/en/cerchi/triads/law-guilt-punishment/'
GUIDES14_EN = ['sophocles-law-guilt-limits-city', 'michel-foucault-life-under-examination', 'cesare-beccaria-limits-right-to-punish']
GUIDES14 = [
    'sofocle-legge-colpa-limite-citta',
    'michel-foucault-la-vita-sotto-esame',
    'cesare-beccaria-limite-diritto-punire',
]

# Approved Italian v0.5 reading under card XII; private master remains outside the site.
TRIAD12_IT_SOURCE_SHA = 'be0062cae051cf81d1a3e3e96bcf085d315c875bb2dc2b8aab15e2bb1bb51d8f'
TRIAD12_IT_EDITORIAL_SHA = '01463ebb8585a20da4f102b60dda7d08a8bdf67032a02178e0b1999f880caea8'

SLUGS = [
 ('enrico-mattei-energy-public-enterprise-autonomy', 'enrico-mattei-energia-impresa-pubblica-autonomia'),
 ('aristide-merloni-enterprise-fate-of-places', 'aristide-merloni-impresa-lavoro-destino-luoghi'),
 ('adriano-olivetti-community-power', 'adriano-olivetti-la-comunita-e-il-potere'),
]
spec = importlib.util.spec_from_file_location('publisher', ROOT / 'tools/validate-cerchi-guide.py')
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def original(path):
    return subprocess.check_output(['git', 'show', f'{BASE}:{path}'], cwd=ROOT)


@lru_cache(maxsize=None)
def frozen(path, ref=FROZEN_RELEASE):
    return subprocess.check_output(['git', 'show', f'{ref}:{path}'], cwd=ROOT)


@lru_cache(maxsize=None)
def source13(language):
    filename, digest = SOURCES13[language]
    data = frozen(filename, SOURCE13)
    require(hashlib.sha256(data).hexdigest() == digest, 'Triad 13 source SHA mismatch: ' + language)
    blocks = data.decode().strip().split('\n\n')
    require(len(blocks) == 4 and blocks[0].startswith('# '), 'Triad 13 source structure changed')
    return [blocks[0][2:], *blocks[1:]]


def cards(markup):
    return re.findall(r'<article class="essay-card"[^>]*>.*?</article>', markup, re.S)


def preserve_carson_markup(data):
    """Permit only the authorized stylesheet and accurate responsive cell labels."""
    path = 'cerchi/guide/rachel-carson-la-vita-dopo-l-intervento/index.html'
    expected = frozen(path).decode()
    if data == expected:
        return
    stylesheet = '<link rel="stylesheet" href="/assets/cerchi-guide-38-carson-it.css" />\n'
    require(data.count(stylesheet) == 1, 'Carson table stylesheet missing or duplicated')
    tables = re.findall(r'<table\b.*?</table>', data, re.S)
    require(len(tables) == 3, 'Carson must retain three complete tables')
    for table in tables:
        headers = [v.content(n) for n in v.Tree(table).root.find('th') if n.attrs.get('scope') == 'col']
        rows = list(v.Tree(table).root.find('tr'))[1:]
        for row in rows:
            cells = [n for n in row.children if isinstance(n, v.Node)]
            require([n.attrs.get('data-label') for n in cells] == headers, 'Carson responsive labels differ from headers')
    restored = data.replace(stylesheet, '', 1)
    for table in tables:
        restored = restored.replace(table, re.sub(r' data-label="[^"]*"', '', table), 1)
    require(restored == expected, 'Carson editorial content or other markup changed')


def restore_triad12_layout(block):
    """Invert only the approved cover-first, 3+4 paragraph column composition."""
    layout = re.search(r'<div class="triad12-prose"><div class="triad12-column">(.*?)</div><div class="triad12-column">(.*?)</div></div>', block, re.S)
    if not layout:
        return block
    require(block.index('<div class="triad-featured-covers">') < layout.start(), 'Triad 12 covers must precede the reading columns')
    columns = [re.findall(r'<p>.*?</p>', x, re.S) for x in layout.groups()]
    require([len(c) for c in columns] == [3, 4], 'Triad 12 columns must preserve all seven paragraphs')
    require(all(''.join(c) == raw for c, raw in zip(columns, layout.groups())), 'Unexpected Triad 12 column markup')
    prose = '<div class="triad12-prose">\n' + '\n'.join(columns[0] + columns[1]) + '\n</div>\n'
    return block.replace(layout[0], '', 1).replace('<div class="triad-featured-covers">', prose + '<div class="triad-featured-covers">', 1)


def verify_triad13(node, language):
    approved = source13(language)
    require(v.content(next(node.find('h2'))) == approved[0], 'Triad 13 title changed: ' + language)
    question = next(node.find('p', 'triad-question'))
    require(v.content(question) == approved[1].replace('**', ''), 'Triad 13 question changed: ' + language)
    prose = next(node.find('div', 'triad-lens'))
    require([v.content(n) for n in prose.find('p')] == [x.replace('**', '') for x in approved[2:]], 'Triad 13 text changed: ' + language)
    require([v.content(n) for n in node.find('strong')] == re.findall(r'\*\*(.+?)\*\*', '\n'.join(approved)), 'Triad 13 emphasis changed: ' + language)
    children = [n for n in node.children if isinstance(n, v.Node)]
    require([n.attrs.get('class') for n in children[:3]] == ['triad-block-head', 'triad-featured-covers', 'triad-lens'], 'Triad 13 must place the question before covers and prose below them')
    require(len(list(node.find('p'))) == (5 if language == 'it' else 6), 'Unapproved Triad 13 prose added')
    require([n.tag for n in node.find('h2')] == ['h2'] and not list(node.find('h3')), 'Unapproved Triad 13 headings')
    expected = [f'/cerchi/guide/{it}/' for _, it in PAIRS13]
    if language == 'en':
        expected = [f'/en/cerchi/guides/{en}/' for en, _ in PAIRS13] + expected
    links = list(node.find('a'))
    require([n.attrs.get('href') for n in links] == expected, 'Triad 13 guide links wrong or out of order: ' + language)
    if language == 'en':
        require(all(n.attrs.get('lang') == n.attrs.get('hreflang') == 'it' for n in links[3:]), 'Triad 13 original-language annotations missing')
    images = list(node.find('img'))
    require(len(images) == 3, 'Triad 13 requires three covers')
    for image, (en, it) in zip(images, PAIRS13):
        guide_path = f'en/cerchi/guides/{en}/index.html' if language == 'en' else f'cerchi/guide/{it}/index.html'
        guide = v.Tree(frozen(guide_path).decode())
        cover = next(n for n in guide.root.find('img') if 'cerchi-guida-' in n.attrs.get('src', ''))
        require(image.attrs.get('src') == cover.attrs['src'] and image.attrs.get('alt') == cover.attrs['alt'], 'Triad 13 approved cover/alt changed')
        require(image.attrs.get('width') == '1600' and image.attrs.get('height') == '900', 'Triad 13 cover dimensions missing')
        asset = image.attrs['src'].lstrip('/')
        require((ROOT / asset).read_bytes() == frozen(asset), 'Triad 13 cover bytes changed')
        if guide_path == 'cerchi/guide/rachel-carson-la-vita-dopo-l-intervento/index.html':
            preserve_carson_markup((ROOT / guide_path).read_text())
        else:
            require(ei07.historical_bytes(ROOT, guide_path) == frozen(guide_path), 'A published Triad 13 guide changed')


# The English index retains the reviewed XIV presentation.
INDEX14_ALIGNMENT_BASE = 'f5aa5f2525f5bae45ed39f907fa419d7f005a597'
INDEX14_EN_SHA = 'bc57bb309ddb2d68c8d34ddc7ecdb221de1b62969e3b0b7893da183b5327c3d3'


def restore_index14_alignment(markup):
    blocks = sections(markup)
    require(len(blocks) == 14, 'Exactly fourteen English index entries required')
    current = blocks[13]
    require(hashlib.sha256(current.encode()).hexdigest() == INDEX14_EN_SHA, 'English Triad XIV presentation changed')
    previous = sections(frozen(PAGE, INDEX14_ALIGNMENT_BASE).decode())[13]
    return markup.replace(current, previous, 1)


def verify_it(markup):
    verify_triad12_it_reading(markup)
    require(markup.count(GATEWAY_HOME.decode()) == 1, "International gateway destination changed")
    tree = v.Tree(markup)
    require(not tree.malformed, str(tree.malformed))
    baseline = frozen(IT_PAGE, '621de5d08ff65eaabda4ff3cd7956eedb9cfb1e7').decode()
    historical = cards(baseline)
    entries = list(tree.root.find('details', 'triad-entry'))
    require(len(entries) == len(historical) == 14, 'Exactly fourteen Italian entries required')
    for number, (old, entry) in enumerate(zip(historical, reversed(entries)), 1):
        original_card = next(v.Tree(old).root.find('article'))
        require(entry.attrs.get('id') == original_card.attrs.get('id', f'triade-{number}'), 'Triad order or anchor changed')
        summary = next(entry.find('summary'))
        title = next(summary.find('strong'))
        require(v.content(title) == v.content(next(original_card.find('h2'))), 'Triad title changed')
        authors = next(summary.find('span', 'triad-heading'))
        links = list(next(entry.find('div', 'triad-guides')).find('a'))
        expected = [urljoin('/cerchi/triadi/', a.attrs['href']) for a in original_card.find('a') if '/guide/' in a.attrs['href']]
        require(len(expected) == 3 and [a.attrs['href'] for a in links] == expected, 'Guide order or destination changed')
        old_meta = next(original_card.find('p', 'meta'), None)
        if number <= 12:
            names = [v.content(n) for n in old_meta.find('strong')]
        else:
            names = v.content(old_meta or next(original_card.find('p', 'triad-authors'))).split(' · ')
        require(v.content(list(authors.find('span'))[-1]) == ' · '.join(names), 'Authors changed')
        question = v.content(next(summary.find('span', 'triad-question')))
        require(question.endswith('?') and (number < 11 or question in html.unescape(baseline)), 'Reading question changed')
        paragraphs = re.findall(r'<p>(.*?)</p>', old, re.S)
        if number in {11, 14}:
            paragraphs.pop(0)  # The published question now appears in the summary.
        body = next(entry.find('div', 'triad-body'))
        actual = [node for node in body.children if isinstance(node, v.Node) and node.tag == 'p']
        expected_prose = v.Tree(''.join('<p>' + paragraph + '</p>' for paragraph in paragraphs))
        require(editorial_signature(actual) == editorial_signature(expected_prose.root.children), 'Editorial comparison changed')
        for name, link in zip(names, links):
            require(v.content(next(link.find('strong'))) == name, 'Guide attribution changed')
            guide = v.Tree((ROOT / link.attrs['href'].strip('/') / 'index.html').read_text())
            cover = next(n for n in guide.root.find('meta') if n.attrs.get('property') == 'og:image')
            image = next(link.find('img'))
            src = urlparse(cover.attrs['content']).path
            require(image.attrs.get('src') == src, 'Guide cover changed')
            matching = next(n for n in guide.root.find('img') if n.attrs.get('src', '').endswith(src.split('/')[-1]))
            require(image.attrs.get('alt') == matching.attrs.get('alt'), 'Cover description changed')
    require([a.attrs['href'] for a in entries[0].find('a', 'reading-link')] == ['/cerchi/triadi/legge-colpa-punizione/'], 'Triad XIV integral link changed')
    before = v.Tree(frozen(IT_PAGE).decode())
    require([n.attrs for n in tree.root.find('link') if n.attrs.get('rel') in {'canonical', 'alternate'}] == [n.attrs for n in before.root.find('link') if n.attrs.get('rel') in {'canonical', 'alternate'}], 'Italian canonical/hreflang changed')
    metas = {n.attrs.get('name', n.attrs.get('property')): n.attrs.get('content') for n in tree.root.find('meta')}
    require(metas['description'] == metas['og:description'] == metas['twitter:description'] and metas['description'].startswith('Le quattordici triadi'), 'Italian triad metadata stale')
    schema = next(json.loads(v.content(n)) for n in tree.root.find('script') if n.attrs.get('type') == 'application/ld+json')
    require(schema['@type'] == 'CollectionPage' and schema['description'] == metas['description'] and schema['url'] == 'https://alessandro-gentili.it/cerchi/triadi/', 'Italian CollectionPage inconsistent')
    require(len(schema['hasPart']) == 42, 'Italian CollectionPage must connect exactly 42 guides')
    previous_schema = next(json.loads(v.content(n)) for n in before.root.find('script') if n.attrs.get('type') == 'application/ld+json')
    additions = []
    for _, it in PAIRS13:
        guide = v.Tree(frozen(f'cerchi/guide/{it}/index.html').decode())
        additions.append({'@type': 'CreativeWork', 'name': v.content(next(guide.root.find('h1'))), 'url': f'https://alessandro-gentili.it/cerchi/guide/{it}/'})
    for slug in GUIDES14:
        guide = v.Tree(frozen(f'cerchi/guide/{slug}/index.html', TRIAD14_BASE).decode())
        additions.append({'@type': 'CreativeWork', 'name': v.content(next(guide.root.find('h1'))), 'url': f'https://alessandro-gentili.it/cerchi/guide/{slug}/'})
    require(schema['hasPart'] == previous_schema['hasPart'] + additions, 'Italian CollectionPage historical entries or new guide links changed')


def editorial_signature(nodes):
    """Canonical editorial structure; transparent spans may support typography."""
    def inline(children):
        result = []
        for child in children:
            if isinstance(child, str):
                parts = [child]
            elif child.tag == 'span':
                parts = inline(child.children)
            else:
                require(child.tag in {'em', 'strong', 'a'}, 'Unapproved Triad 14 inline element')
                parts = [[child.tag, child.attrs.get('href') if child.tag == 'a' else None, inline(child.children)]]
            for part in parts:
                if isinstance(part, str) and result and isinstance(result[-1], str):
                    result[-1] += part
                else:
                    result.append(part)
        return [re.sub(r'\s+', ' ', part) if isinstance(part, str) else part for part in result]
    result = []
    for node in nodes:
        if isinstance(node, str):
            require(not node.strip(), 'Text outside approved Triad 14 blocks')
            continue
        require(node.tag in {'h1', 'h2', 'p'}, 'Unapproved Triad 14 editorial block')
        result.append([node.tag, inline(node.children)])
    return result


def verify_triad14(markup, language="it"):
    require(language in {"it", "en"}, "Unapproved Triad 14 language")
    is_it = language == "it"
    page_url = TRIAD14_URL if is_it else TRIAD14_EN_URL
    guide_slugs = GUIDES14 if is_it else GUIDES14_EN
    tree = v.Tree(markup)
    require(not tree.malformed, str(tree.malformed))
    require(next(tree.root.find('html')).attrs.get('lang') == language, 'Triad 14 language changed')
    articles = list(tree.root.find('article'))
    require(len(articles) == 1 and articles[0].attrs.get('id') == ('lettura-triade-14' if is_it else 'triad14-reading'), 'Triad 14 reading missing/duplicated')
    if is_it:
        article_pattern = r'<article id="lettura-triade-14">.*?</article>'
        require(re.search(article_pattern, markup, re.S)[0] == re.search(article_pattern, frozen(TRIAD14_PAGE, BILINGUAL14_BASE).decode(), re.S)[0], 'Published Italian Triad 14 article changed')
    article = articles[0]
    children = [n for n in article.children if isinstance(n, v.Node)]
    require([n.tag for n in children] == ['header', 'nav', 'div'], 'Unapproved content outside Triad 14 source')
    opening, covers, grid = children
    require('data-source-opening' in opening.attrs and covers.attrs.get('class') == 'reading-covers', 'Triad 14 source/cover structure changed')
    grid_children = [n for n in grid.children if isinstance(n, v.Node)]
    require([n.tag for n in grid_children] == ['nav', 'div'] and grid_children[0].attrs.get('class') == 'reading-contents' and 'data-source-body' in grid_children[1].attrs, 'Triad 14 contents/body structure changed')
    body = grid_children[1]
    require(not any(isinstance(n, str) and n.strip() for n in article.children + grid.children), 'Unapproved text outside Triad 14 source')
    signature = editorial_signature(opening.children + body.children)
    digest = hashlib.sha256(json.dumps(signature, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()
    require(digest == (TRIAD14_EDITORIAL_SHA if is_it else TRIAD14_EN_EDITORIAL_SHA), 'Triad 14 differs from approved Markdown ' + (TRIAD14_SOURCE_SHA if is_it else TRIAD14_EN_SOURCE_SHA))
    require(len(list(tree.root.find('h1'))) == 1, 'Triad 14 needs one H1')
    question = v.content(list(opening.find('p'))[1]).removeprefix('Domanda di lettura: ' if is_it else 'A question to carry through the three guides: ')
    metas = {n.attrs.get('name', n.attrs.get('property')): n.attrs.get('content') for n in tree.root.find('meta')}
    require(metas['description'] == metas['og:description'] == metas['twitter:description'] == question, 'Triad 14 metadata question changed')
    toc = grid_children[0]
    targets = [n.attrs.get('id') for n in body.find('h2')] + ['le-tre-guide' if is_it else 'read-three-guides']
    require([n.attrs.get('href') for n in toc.find('a')] == ['#' + target for target in targets] and all(len([n for n in tree.root.find() if n.attrs.get('id') == target]) == 1 for target in targets), 'Triad 14 contents targets changed')
    require([(n.attrs.get('hreflang'), n.attrs.get('href')) for n in tree.root.find('link') if n.attrs.get('rel') == 'alternate'] == [('it', TRIAD14_URL), ('en', TRIAD14_EN_URL), ('x-default', TRIAD14_URL)], 'Triad 14 reciprocal hreflang changed')
    edition_navs = list(tree.root.find('nav', 'reading-editions'))
    require(len(edition_navs) == 1 and [(n.attrs.get('href'), n.attrs.get('lang'), n.attrs.get('hreflang')) for n in edition_navs[0].find('a')] == [('/cerchi/triadi/legge-colpa-punizione/', 'it', 'it'), ('/en/cerchi/triads/law-guilt-punishment/', 'en', 'en')], 'Triad 14 static edition links changed')
    if not is_it:
        switches = list(tree.root.find('li', 'language-switcher'))
        require(len(switches) == 1 and [(n.attrs.get('href'), n.attrs.get('lang'), n.attrs.get('hreflang')) for n in switches[0].find('a')] == [('/cerchi/triadi/legge-colpa-punizione/', 'it', 'it'), ('/en/cerchi/triads/law-guilt-punishment/', 'en', 'en')], 'Triad 14 header language links changed')
    require([n.attrs.get('href') for n in tree.root.find('link') if n.attrs.get('rel') == 'canonical'] == [page_url], 'Triad 14 canonical changed')
    schemas = [json.loads(v.content(n)) for n in tree.root.find('script') if n.attrs.get('type') == 'application/ld+json']
    require([s['@type'] for s in schemas] == ['Article', 'BreadcrumbList'] and schemas[0]['inLanguage'] == language and schemas[0]['url'] == page_url, 'Triad 14 Article/Breadcrumb schema changed')
    guide_prefix = 'cerchi/guide' if is_it else 'en/cerchi/guides'
    require([n.attrs.get('href') for n in covers.find('a')] == [f'/{guide_prefix}/{slug}/' for slug in guide_slugs], 'Triad 14 cover links changed')
    images = list(covers.find('img'))
    require(len(images) == 3, 'Triad 14 needs exactly three approved covers')
    for image, slug in zip(images, guide_slugs):
        guide_path = f'{guide_prefix}/{slug}/index.html'
        guide = v.Tree(frozen(guide_path, TRIAD14_BASE).decode())
        cover = next(n for n in guide.root.find('img') if '1600x900' in n.attrs.get('src', ''))
        require(all(image.attrs.get(k) == cover.attrs.get(k) for k in ['src', 'alt', 'width', 'height']), 'Triad 14 approved cover/alt changed')
        asset = image.attrs['src'].lstrip('/')
        require((ROOT / asset).read_bytes() == frozen(asset, TRIAD14_BASE), 'Triad 14 approved cover bytes changed')
        require(ei07.historical_bytes(ROOT, guide_path) == frozen(guide_path, TRIAD14_BASE), 'A published Triad 14 guide changed')


def canonical_international_links(markup):
    """Apply the approved static navigation migration to a frozen Italian guide."""
    routes = {
        b'en.html': b'/en/positioning/',
        b'metodo-ai.html': b'/en/method/',
        b'strumenti.html': b'/en/system/',
    }
    migrated = re.sub(
        rb'(<a\b[^<>]*?\shref=")\.\./\.\./\.\./(en\.html|metodo-ai\.html|strumenti\.html)"',
        lambda match: match[1] + routes[match[2]] + b'"',
        markup,
    )
    return migrated.replace(GATEWAY_POSITIONING, GATEWAY_HOME)


# P1 hero exception, approved for PR #379: one named summary link after the
# exact lead in each of these three Italian guides. All other hero rules stand.
P1_SUMMARIES = {
    'cerchi/guide/aristotele-forma-fine-realta/index.html': (
        '    <p class="lead"><strong>Il filosofo che vide nella forma il compimento possibile delle cose</strong></p>\n'.encode('utf-8'),
        b'    <p><a href="#aristotele-in-5-minuti" style="display:inline-block;">Aristotele in 5 minuti</a></p>\n',
    ),
    'cerchi/guide/epicuro-desiderio-paura-liberta-prima-della-scelta/index.html': (
        '    <p class="lead"><strong>Desiderio, paura e libertà prima della scelta</strong></p>\n'.encode('utf-8'),
        b'    <p><a href="#epicuro-in-breve" style="display:inline-block;">Epicuro in breve</a></p>\n',
    ),
    'cerchi/guide/lucrezio-atomi-immagini-poesia-della-natura/index.html': (
        '    <p class="lead"><strong>Materia, percezione e poesia in un mondo che non ha più bisogno della provvidenza per essere spiegato</strong></p>\n'.encode('utf-8'),
        b'    <p><a href="#lucrezio-in-breve" style="display:inline-block;">Lucrezio in breve</a></p>\n',
    ),
}


def p1_document(path, historical):
    lead, link = P1_SUMMARIES[path]
    lines = canonical_international_links(historical).splitlines(keepends=True)
    require(lines.count(lead) == 1, 'Expected one frozen P1 lead: ' + path)
    require(link not in lines, 'Summary already in frozen P1 guide: ' + path)
    lines.insert(lines.index(lead) + 1, link)
    return b''.join(lines)


# EI01: exact author-approved Gramsci IT revision. No bypass of historical protection.
EI01_GRAMSCI = 'cerchi/guide/gramsci-egemonia-cultura-senso-comune/index.html'
EI01_GRAMSCI_BASE_SHA = '29e03bd4f2f2ce910b16ba4abe633fd59ca600bc3c3579f332e2c5354d2aa68d'
EI01_GRAMSCI_APPROVED_SHA = 'ef8e27450f20348623e818efaa29eab0bc8816ddc344fa61d30eed16c410b9cf'
EI01_GRAMSCI_MASTER_SHA = '0c2ce8e85f53f2488e37be29f6eaa7395b71279d4d754c9722efd35587351467'
EI01_GRAMSCI_CHANGES = [(306, 307, ['  <p>Machiavelli interroga la fondazione e la conservazione del potere nella realtà effettuale. Gramsci porta questa domanda nella politica di massa: attraverso il consenso e la cultura, una forza storica può esercitare una funzione dirigente. Hobbes muove invece dall’insicurezza del conflitto e dalla necessità di autorizzare un potere comune.</p>', '  <p>Il confronto con Hobbes appartiene al percorso della quarta triade di Cerchi d’inchiostro, insieme a Freud. È un accostamento interpretativo fra problemi distinti, non una genealogia.</p>']), (378, 378, ['  <p>Dopo Gramsci si aprono molti sviluppi: studi culturali, teoria dei media, studi subalterni, pedagogia critica, riflessioni su potere e linguaggio. Nella Costellazione di Cerchi d’inchiostro, il dialogo con <a href="/cerchi/guide/michel-foucault-la-vita-sotto-esame/">Michel Foucault</a> mette a confronto la formazione del consenso con le pratiche disciplinari che modellano i comportamenti; quello con <a href="/cerchi/guide/pier-paolo-pasolini-mutazione-antropologica-omologazione/">Pier Paolo Pasolini</a> interroga il ruolo del consumo e dei media nella trasformazione della cultura e dei desideri. Sono confronti fra prospettive distinte, non affermazioni di una discendenza teorica diretta.</p>']), (497, 497, ['  <p>L’edizione critica dei Quaderni del carcere curata da Valentino Gerratana per Einaudi nel 1975 resta un riferimento centrale per l’ordinamento dei testi e la consultazione dell’apparato critico.</p>']), (499, 500, ['  <h3>Letture critiche e strumenti di consultazione</h3>', '  <p>La letteratura critica su Gramsci offre percorsi di approfondimento intorno a questi nuclei:</p>']), (513, 513, ['  </ul>', '  <p>Per orientarsi nella storia dei testi e nel lessico politico e filosofico gramsciano, si segnalano:</p>', '  <ul>', '    <li>Gianni Francioni, <em>L’officina gramsciana. Ipotesi sulla struttura dei «Quaderni del carcere»</em>, Bibliopolis, 1984.</li>', '    <li>Guido Liguori e Pasquale Voza (a cura di), <em>Dizionario gramsciano 1926-1937</em>, Carocci, 2009.</li>', '    <li>Giuseppe Vacca, <em>Vita e pensieri di Antonio Gramsci (1926-1937)</em>, Einaudi, 2012.</li>', '    <li>Peter D. Thomas, <em>The Gramscian Moment: Philosophy, Hegemony and Marxism</em>, Brill, 2009.</li>', '    <li>Stanford Encyclopedia of Philosophy, voce <em>Antonio Gramsci</em>.</li>', '    <li>Edizione nazionale degli scritti di Antonio Gramsci; Digital Library Antonio Gramsci (DiLAG) e risorse archivistiche e bibliografiche della Fondazione Gramsci.</li>', '  </ul>', '  <p>Queste indicazioni costituiscono una bibliografia di orientamento e non attestano la lettura integrale delle opere elencate.</p>']), (515, 515, ['  <p>Le citazioni online dei Quaderni possono riferirsi a edizioni, ordinamenti o raccolte differenti. Per ricondurre un passo al suo contesto occorre risalire al quaderno e all’edizione di riferimento, distinguendo le parole di Gramsci dalle scelte dei curatori e dalle interpretazioni successive.</p>']), (520, 520, ['  <p>Questa guida usa parafrasi proprietaria, definizioni originali, sintesi interpretative e citazioni brevi solo se necessarie. Le eventuali citazioni devono essere verificate su edizioni affidabili e attribuite con precisione.</p>'])]


def ei01_gramsci_document(historical):
    base = canonical_international_links(historical)
    require(hashlib.sha256(base).hexdigest() == EI01_GRAMSCI_BASE_SHA,
            'EI01 historical baseline mismatch')
    lines = base.decode('utf-8').split('\n')
    for start, end, new in reversed(EI01_GRAMSCI_CHANGES):
        lines[start-1:end] = new
    result = '\n'.join(lines).encode('utf-8')
    require(hashlib.sha256(result).hexdigest() == EI01_GRAMSCI_APPROVED_SHA,
            'EI01 approved revision mismatch')
    require(canonical_international_links(result) == result, 'EI01 navigation not canonical')
    return result


def test_ei01_gramsci(protected, read_bytes):
    path = EI01_GRAMSCI
    approved = protected[path]
    verify_protected({path: approved}, read_bytes)
    historical = original(path)
    require(ei01_gramsci_document(historical) == approved, 'EI01 reconstruction differs')
    try:
        ei01_gramsci_document(historical + b'!')
    except AssertionError as exc:
        require(str(exc) == 'EI01 historical baseline mismatch', 'Unexpected EI01 baseline failure')
    else:
        raise AssertionError('EI01 changed historical baseline accepted')
    tests = 1
    mutations = [('unrevised page', canonical_international_links(historical)),
                 ('extra byte', approved + b'!')]
    for token in [b'<title>', b'<h1>', b'application/ld+json', b'id="fonti"',
                  b'id="ferita-contemporanea"', b'Pasolini</a>', b'Bibliopolis, 1984',
                  b'<img', b'hreflang="en"']:
        require(token in approved, 'EI01 missing mutation token: ' + repr(token))
        mutations.append((repr(token), approved.replace(token, token+b'!', 1)))
    for label, changed in mutations:
        require(changed != approved, 'Ineffective EI01 fixture: ' + label)
        try:
            verify_protected({path: approved}, lambda _: changed)
        except AssertionError as exc:
            require(str(exc) == 'Protected file changed: ' + path, 'Unexpected EI01 protection failure')
        else:
            raise AssertionError('EI01 mutation accepted: ' + label)
        tests += 1
    print('PASS EI01 exact revision and rejection regressions')
    return tests


def test_ei01b_gramsci(path, historical, approved, reconstruct):
    try:
        reconstruct(historical + b'\n')
    except AssertionError as exc:
        require(str(exc) == 'EI01-B historical Gramsci EN baseline mismatch',
                'Unexpected EI01-B historical baseline failure')
    else:
        raise AssertionError('EI01-B accepted a changed historical baseline')

    old_entries = historical.split(b'\n')[438:443]
    new_entries = approved.split(b'\n')[438:443]
    mutations = [
        (f'residual asterisks in entry {index}', approved.replace(new, old, 1))
        for index, (old, new) in enumerate(zip(old_entries, new_entries), 1)
    ]
    mutations += [
        ('unrevised page', historical),
        ('incorrect emphasis', approved.replace(b"<strong><em>L'Ordine Nuovo</em>",
                                                b"<strong><i>L'Ordine Nuovo</i>", 1)),
        ('incorrect strong markup', approved.replace(
            b'<strong><em>The Revolution against Capital</em> (1917).</strong>',
            b'<b><em>The Revolution against Capital</em> (1917).</b>', 1)),
        ('lexical change', approved.replace(b'A journal founded with collaborators',
                                            b'A journal founded with colleagues', 1)),
        ('out-of-scope byte', approved + b'\n'),
        ('FAQ changed', approved.replace(b'<section class="gramsci-faq"><h3>',
                                         b'<section class="gramsci-faq"><h3>Edited: ', 1)),
        ('metadata changed', approved.replace(b'<title>', b'<title>Edited: ', 1)),
    ]
    for label, candidate in mutations:
        require(candidate != approved, 'Ineffective EI01-B fixture: ' + label)
        try:
            verify_protected({path: approved}, lambda _: candidate)
        except AssertionError as exc:
            require(str(exc) == 'Protected file changed: ' + path, 'Unexpected EI01-B protection failure')
        else:
            raise AssertionError('EI01-B mutation accepted: ' + label)
    tests = len(mutations) + 1
    print(f'PASS EI01-B exact revision and {tests} rejection regressions')
    return tests


# EI06-A pins the two published Italian guides after the approved navigation migration.
EI06A_BASE = '89868bd83d7dc1c993ff8354640f254018bc6959'
EI06A_MOSCA = 'cerchi/guide/gaetano-mosca-classe-politica-organizzazione-governo-reale/index.html'
EI06A_TOCQUEVILLE = 'cerchi/guide/alexis-de-tocqueville-democrazia-opinione-liberta/index.html'
EI06A_PINS = {
    EI06A_MOSCA: (
        '9b9292c495a9e6b98819875cfd3132a029176478f174d1739c7a40b7cbad1fc6',
        '170edb6450e5055bc522384a5d60a6ea5fc3ab0f8c5796346674214ebd1d0e0d',
    ),
    EI06A_TOCQUEVILLE: (
        '0dc091fb5e336bf2b99147f6a6ddd95e13b08a35f9c4d676e29eb0e5796b034e',
        '971b6cc85ffb5033945fea35e5186dccd9699b727f6ab60856a0d0b791a852e3',
    ),
}
EI06A_MOSCA_TABLE = b'    <div class="table-wrap"><table>'
EI06A_MOSCA_REGION = (
    b'    <p class="table-scroll-hint">Scorri orizzontalmente per leggere tutte le colonne.</p>\n'
    b'    <div class="table-wrap" role="region" aria-label="Concetti chiave" tabindex="0"><table>'
)
EI06A_MOSCA_STYLE = b"""  <style>
    #concetti-chiave > .table-scroll-hint { display: none; }
    @media screen {
      #concetti-chiave { container: mosca-key-table / inline-size; }
      #concetti-chiave > .table-wrap { overflow-x: auto; }
      #concetti-chiave > .table-wrap:focus-visible {
        outline: 2px solid var(--gold);
        outline-offset: 2px;
      }
      @container mosca-key-table (width < 26rem) {
        #concetti-chiave > .table-scroll-hint {
          display: block;
          font-size: .875rem;
          line-height: 1.4;
        }
        #concetti-chiave > .table-wrap > table { min-inline-size: 26rem; }
      }
    }
  </style>
"""
EI06A_LISTS = (
    (b'percorsi-di-studio-e-lettura', (5, 7)),
    (b'domande-per-orientarsi', (16,)),
)


def ei06a_lists(markup, *, restore=False):
    for section, counts in EI06A_LISTS:
        articles = re.findall(rb'<article class="item guide-section" id="' + section +
                              rb'">.*?</article>', markup, re.S)
        require(len(articles) == 1, 'EI06-A Tocqueville section is ambiguous')
        article = articles[0]
        lists = list(re.finditer(rb'<ol>\n(.*?)\n    </ol>', article, re.S))
        require(len(lists) == len(counts), 'EI06-A Tocqueville ordered list count changed')
        revised = article
        for ordered, count in reversed(list(zip(lists, counts))):
            items = list(re.finditer(rb'^(      <li>)(.*)(</li>)$', ordered[1], re.M))
            require(len(items) == count, 'EI06-A Tocqueville list length changed')
            body = ordered[1]
            for number, item in reversed(list(enumerate(items, 1))):
                prefix = f'{number}. '.encode()
                text = item[2]
                if restore:
                    require(not re.match(rb'\d+\. ', text), 'EI06-A Tocqueville retains a manual prefix')
                    text = prefix + text
                else:
                    require(text.startswith(prefix), 'EI06-A Tocqueville prefix differs from native order')
                    text = text[len(prefix):]
                body = body[:item.start(2)] + text + body[item.end(2):]
            revised = revised[:ordered.start(1)] + body + revised[ordered.end(1):]
        markup = markup.replace(article, revised, 1)
    return markup


def ei06a_document(path, historical):
    baseline = canonical_international_links(historical)
    source_sha, approved_sha = EI06A_PINS[path]
    require(hashlib.sha256(baseline).hexdigest() == source_sha
            and baseline == frozen(path, EI06A_BASE),
            'EI06-A historical baseline mismatch: ' + path)
    if path == EI06A_MOSCA:
        heading = b'    <h2>Concetti chiave</h2>\n'
        end_head = b'</head>\n'
        require(baseline.count(end_head) == 1 and baseline.count(heading + EI06A_MOSCA_TABLE) == 1,
                'EI06-A Mosca insertion point changed')
        revised = baseline.replace(end_head, EI06A_MOSCA_STYLE + end_head, 1)
        revised = revised.replace(heading + EI06A_MOSCA_TABLE, heading + EI06A_MOSCA_REGION, 1)
    else:
        revised = ei06a_lists(baseline)
    require(hashlib.sha256(revised).hexdigest() == approved_sha
            and revised == canonical_international_links(revised),
            'EI06-A approved revision mismatch: ' + path)
    return revised


def test_ei06a(protected):
    mosca = protected[EI06A_MOSCA]
    tocqueville = protected[EI06A_TOCQUEVILLE]
    require(mosca.replace(EI06A_MOSCA_STYLE, b'', 1)
            .replace(EI06A_MOSCA_REGION, EI06A_MOSCA_TABLE, 1) == frozen(EI06A_MOSCA, EI06A_BASE),
            'EI06-A Mosca changes extend beyond the approved style and wrapper')
    require(ei06a_lists(tocqueville, restore=True) == frozen(EI06A_TOCQUEVILLE, EI06A_BASE),
            'EI06-A Tocqueville list correction is not reversible')

    mutations = [
        (path, frozen(path, EI06A_BASE)) for path in EI06A_PINS
    ]
    for token, replacement in (
        (b'overflow-x: auto', b'overflow-x: hidden'),
        (b'tabindex="0"><table>', b'><table>'),
        (b'aria-label="Concetti chiave"', b'aria-label=""'),
        (b'role="region"', b'role="presentation"'),
        (b'outline: 2px solid', b'outline: 0 solid'),
        (b'display: block;\n          font-size', b'display: none;\n          font-size'),
        (b'<th>Da non confondere con</th>', b''),
        (b'<tr><td><strong>Classe politica</strong></td>', b'<tr><td>Classe politica</td>'),
        (b'La totalit\xc3\xa0 dei gruppi ricchi, colti o prestigiosi.', b'Testo alterato.'),
    ):
        mutations.append((EI06A_MOSCA, mosca.replace(token, replacement, 1)))
    table_rows = re.findall(rb'^      <tr>.*</tr>\n', mosca, re.M)
    require(len(table_rows) == 14, 'EI06-A Mosca must preserve 14 data rows')
    mutations.extend((
        (EI06A_MOSCA, mosca.replace(table_rows[-1], b'', 1)),
        (EI06A_MOSCA, mosca.replace(b''.join(table_rows[:2]), b''.join(reversed(table_rows[:2])), 1)),
    ))

    for section, counts in EI06A_LISTS:
        article = re.search(rb'<article class="item guide-section" id="' + section +
                            rb'">.*?</article>', tocqueville, re.S)
        lists = list(re.finditer(rb'<ol>.*?</ol>', article[0], re.S))
        for ordered, count in zip(lists, counts):
            start = article.start() + ordered.start()
            mutations.append((EI06A_TOCQUEVILLE, tocqueville[:start] + b'<ol start="2">' +
                              tocqueville[start + len(b'<ol>'):]))
            items = list(re.finditer(rb'<li>', ordered[0]))
            require(len(items) == count, 'Ineffective EI06-A Tocqueville fixture')
            for number, item in enumerate(items, 1):
                pos = start + item.end()
                mutations.append((EI06A_TOCQUEVILLE, tocqueville[:pos] + f'{number}. '.encode() +
                                  tocqueville[pos:]))
    mutations.extend((
        (EI06A_TOCQUEVILLE, tocqueville.replace(b'Individualismo', b'Individualismo!', 1)),
        (EI06A_TOCQUEVILLE, tocqueville.replace(b'<em>De la d\xc3\xa9mocratie en Am\xc3\xa9rique</em>',
                                               b'De la d\xc3\xa9mocratie en Am\xc3\xa9rique', 1)),
        (EI06A_TOCQUEVILLE, tocqueville.replace(b'<li>Municipi e libert\xc3\xa0 locale.</li>', b'', 1)),
    ))
    for path, candidate in mutations + [(path, protected[path] + b'!') for path in EI06A_PINS]:
        require(candidate != protected[path], 'Ineffective EI06-A mutation: ' + path)
        try:
            verify_protected({path: protected[path]}, lambda _: candidate)
        except AssertionError as error:
            require(str(error) == 'Protected file changed: ' + path, 'Unexpected EI06-A rejection')
        else:
            raise AssertionError('EI06-A accepted an unapproved document: ' + path)

    for path in EI06A_PINS:
        try:
            ei06a_document(path, original(path) + b'!')
        except AssertionError as error:
            require(str(error) == 'EI06-A historical baseline mismatch: ' + path,
                    'Unexpected EI06-A baseline rejection')
        else:
            raise AssertionError('EI06-A accepted an unapproved baseline: ' + path)
    tests = len(mutations) + 2 * len(EI06A_PINS)
    print(f'PASS EI06-A: exact Mosca and Tocqueville revisions, {tests} rejected mutations')
    return tests


def verify_protected(protected, read_bytes):
    for path, expected in protected.items():
        # Release indexes evolve; frozen guides, triads and assets do not.
        if path in {'cerchi/index.html', 'sitemap.xml'}:
            continue
        actual = read_bytes(path)
        if path in P1_SUMMARIES:
            require(actual == p1_document(path, expected), 'Protected file changed: ' + path)
            continue
        if path == IT_PAGE and actual != expected:
            verify_it(actual.decode())
            continue
        canonical_guide = path.startswith('cerchi/guide/') and path.endswith('/index.html')
        require(actual == expected or (canonical_guide and actual == canonical_international_links(expected)),
                'Protected file changed: ' + path)


def test_p1(protected, release, read_bytes):
    # Independent digests of the approved HTML blobs at 36aa7cb.
    digests = {
        'cerchi/guide/aristotele-forma-fine-realta/index.html': 'c92eb88d62a8317ee84f3a5cca7a6c69f39208d7ab72e2c8c971200528b71ced',
        'cerchi/guide/epicuro-desiderio-paura-liberta-prima-della-scelta/index.html': 'ecfad876d02d6b31195a091dcc1b398cb98643440fea6094676e7ca8c5cbf578',
        'cerchi/guide/lucrezio-atomi-immagini-poesia-della-natura/index.html': '0786444fa34181a730ea09a7f114e16851ea9aa579a35e174a9778264fbc0621',
    }
    require(digests.keys() == P1_SUMMARIES.keys(), 'Unexpected P1 inventory')
    expected = {path: protected[path] for path in digests}
    approved = {path: release[path] for path in digests}
    verify_protected(expected, approved.__getitem__)
    tests = 0

    def reject(label, check, error):
        try:
            check()
        except AssertionError as exc:
            require(str(exc) == error, 'Unexpected P1 failure: ' + label)
        else:
            raise AssertionError('Invalid P1 fixture accepted: ' + label)
        print('PASS rejected: P1 ' + label)
        return 1

    for path, digest in digests.items():
        page = approved[path]
        require(hashlib.sha256(page).hexdigest() == digest, 'P1 reference mismatch: ' + path)
        lead, link = P1_SUMMARIES[path]
        for label, source in [('missing lead', expected[path].replace(lead, b'', 1)),
                              ('duplicate lead', expected[path].replace(lead, lead * 2, 1))]:
            tests += reject(label, lambda: p1_document(path, source), 'Expected one frozen P1 lead: ' + path)
        tests += reject('pre-existing link', lambda: p1_document(path, expected[path] + link),
                        'Summary already in frozen P1 guide: ' + path)
        without = page.replace(link, b'', 1)
        next_line = without.partition(lead)[2].splitlines(keepends=True)[0]
        other_link = next(row for _, row in P1_SUMMARIES.values() if row != link)
        candidates = [
            ('index link only', without),
            ('duplicate link', page.replace(link, link * 2, 1)),
            ('before lead', without.replace(lead, link + lead, 1)),
            ('after following line', without.replace(lead + next_line, lead + next_line + link, 1)),
            ('swapped guide', page.replace(link, other_link, 1)),
            ('wrong existing target', page.replace(link, re.sub(rb'href="[^"]+"', b'href="#chiusura-editoriale"', link), 1)),
            ('label', page.replace(link, link.replace(b'</a>', b'!</a>'), 1)),
            ('attribute', page.replace(link, link.replace(b'inline-block', b'block'), 1)),
            ('whitespace', page.replace(link, b' ' + link, 1)),
            ('old navigation with P1', expected[path].replace(lead, lead + link, 1)),
        ]
        for token in [b'<h1>', b'<title>', b'name="description"', b'rel="canonical"', b'hreflang="en"',
                      b'application/ld+json', b'La presente guida', b'>Fonti', b'class="actions"',
                      b'href="/en/method/"', b'href="/cerchi/"']:
            candidates.append((token.decode(), page.replace(token, token + b'!', 1)))
        for label, candidate in candidates:
            require(candidate != page, 'Ineffective P1 fixture: ' + label)
            changed = approved | {path: candidate}
            tests += reject(label + ' in ' + path, lambda: verify_protected(expected, changed.__getitem__),
                            'Protected file changed: ' + path)

    # Exercise all seven incomplete combinations, including the old main.
    for count in range(1, len(approved) + 1):
        for missing in combinations(approved, count):
            partial = approved.copy()
            for path in missing:
                partial[path] = canonical_international_links(expected[path])
            tests += reject('missing ' + ', '.join(missing), lambda: verify_protected(expected, partial.__getitem__),
                            'Protected file changed: ' + missing[0])
    for path in ['cerchi/guide/seneca-dominio-tempo-morte/index.html',
                 'en/cerchi/guides/aristotle-form-purpose-actuality/index.html']:
        historical = protected[path]
        _, link = next(iter(P1_SUMMARIES.values()))
        current = read_bytes(path)
        verify_protected({path: historical}, lambda _: current)
        end_lead = current.index(b'</p>', current.index(b'class="lead"')) + len(b'</p>')
        misplaced = current[:end_lead] + b'\n' + link + current[end_lead:]
        tests += reject('out-of-scope ' + path, lambda: verify_protected({path: historical}, lambda _: misplaced),
                        'Protected file changed: ' + path)
    return tests


def sections(markup):
    return re.findall(r'<section class="wrap triad-block" id="triad-\d+">.*?</section>', markup, re.S)


def index(markup):
    raw = re.search(r'<nav class="triad-index"[^>]*>(.*?)</nav>', markup, re.S)
    require(raw, 'Triad index missing')
    return re.findall(r'<a\b.*?</a>', raw[1], re.S)


def english_guide_parts():
    historic = sections(frozen(PAGE, BILINGUAL14_BASE).decode())
    slugs = list(dict.fromkeys(re.findall(r'href="/en/cerchi/guides/([^/]+)/"', ''.join(historic)))) + GUIDES14_EN
    require(len(slugs) == len(set(slugs)) == 42, 'Frozen English guide inventory changed')
    result = []
    for slug in slugs:
        path = f'en/cerchi/guides/{slug}/index.html'
        guide = v.Tree(frozen(path, BILINGUAL14_BASE).decode())
        result.append({'@type': 'CreativeWork', 'name': v.content(next(guide.root.find('h1'))), 'url': f'https://alessandro-gentili.it/en/cerchi/guides/{slug}/'})
    return result


def verify_en14_section(node):
    require(v.content(next(node.find('h2'))) == 'Law, Guilt, Punishment', 'English Triad 14 title changed')
    require(v.content(next(node.find('p', 'triad-authors'))) == 'Sophocles · Michel Foucault · Cesare Beccaria', 'English Triad 14 authors changed')
    require(v.content(next(node.find('p', 'triad-question'))) == 'A question to carry through the three guides: Who gets to decide when an act amounts to guilt, and how far may the right to punish extend?', 'English Triad 14 question changed')
    require(len(list(node.find('p'))) == 3 and not list(node.find('h3')), 'Unapproved English Triad 14 index prose')
    require([n.attrs.get('href') for n in node.find('a')] == ['/en/cerchi/triads/law-guilt-punishment/', *[f'/en/cerchi/guides/{slug}/' for slug in GUIDES14_EN]], 'English Triad 14 reading/guide links changed or reordered')
    images = list(node.find('img'))
    require(len(images) == 3, 'English Triad 14 needs three original covers')
    for image, slug in zip(images, GUIDES14_EN):
        guide = v.Tree(frozen(f'en/cerchi/guides/{slug}/index.html', BILINGUAL14_BASE).decode())
        cover = next(n for n in guide.root.find('img') if '1600x900' in n.attrs.get('src', ''))
        require(all(image.attrs.get(k) == cover.attrs.get(k) for k in ['src', 'alt', 'width', 'height']), 'English Triad 14 cover/alt changed')


def verify(markup, before, blocks):
    markup = restore_index14_alignment(markup)
    tree = v.Tree(markup)
    require(not tree.malformed, str(tree.malformed))
    old_sections, new_sections = sections(before), sections(markup)
    require(len(old_sections) == 11 and len(new_sections) == 14, 'Exactly fourteen English triad sections required')
    require(new_sections[:11] == old_sections, 'Existing eleven triads changed or reordered')
    require(new_sections[:11] + [restore_triad12_layout(new_sections[11])] == sections(frozen(PAGE).decode()), 'The twelve frozen English triads changed or reordered')
    require([re.search(r'id="([^"]+)"', x)[1] for x in new_sections] == [f'triad-{i:02}' for i in range(1, 15)], 'Triad section order changed')
    old_index, new_index = index(before), index(markup)
    require(len(new_index) == 14 and new_index[:11] == old_index, 'Existing index entries changed or twelfth missing')
    require(new_index[:12] == index(frozen(PAGE).decode()), 'The twelve historical index entries changed')
    require([re.search(r'href="([^"]+)"', x)[1] for x in new_index] == [f'#triad-{i:02}' for i in range(1, 15)], 'Native triad anchors incomplete')
    require('State, enterprise and community.' in html.unescape(re.sub('<[^>]+>', '', new_index[11])), 'Twelfth index title changed')
    verify_triad13(next(n for n in tree.root.find('section') if n.attrs.get('id') == 'triad-13'), 'en')
    require(new_sections[:13] == sections(frozen(PAGE, BILINGUAL14_BASE).decode()), 'The thirteen published English triads changed or reordered')
    require(new_index[:13] == index(frozen(PAGE, BILINGUAL14_BASE).decode()), 'The thirteen published English index entries changed or reordered')
    verify_en14_section(next(n for n in tree.root.find('section') if n.attrs.get('id') == 'triad-14'))
    require([n.attrs for n in tree.root.find('link') if n.attrs.get('rel') in {'canonical', 'alternate'}] == [n.attrs for n in v.Tree(frozen(PAGE).decode()).root.find('link') if n.attrs.get('rel') in {'canonical', 'alternate'}], 'English canonical/hreflang changed')
    require('italian-path-in-progress' not in markup, 'Provisional anchor remains')
    triad = next(n for n in tree.root.find('section') if n.attrs.get('id') == 'triad-12')
    require(v.content(next(triad.find('h2'))) == blocks[0][3:], 'Approved title changed')
    require(v.content(next(triad.find('h3'))) == blocks[1][4:], 'Approved question changed')
    prose = next(triad.find('div', 'triad12-prose'))
    paragraphs = list(prose.find('p'))
    require([v.content(p) for p in paragraphs] == blocks[2:], 'Approved paragraphs changed, omitted, added or reordered')
    require([n.tag for n in prose.children if isinstance(n, v.Node)] in (['p'] * 7, ['div', 'div']), 'Essay must remain seven complete paragraphs in its approved reading layout')
    require(len(list(triad.find('p'))) == 10, 'Additional editorial paragraphs not permitted')
    links = list(triad.find('a'))
    expected = [f'/en/cerchi/guides/{en}/' for en, _ in SLUGS] + [f'/cerchi/guide/{it}/' for _, it in SLUGS]
    require([x.attrs.get('href') for x in links] == expected, 'Three English and three Italian guide links required in order')
    require(all(x.attrs.get('lang') == x.attrs.get('hreflang') == 'it' for x in links[3:]), 'Italian language annotations missing')
    images = list(triad.find('img'))
    require(len(images) == 3 and all(x.attrs.get('alt') and x.attrs.get('width') == '1600' and x.attrs.get('height') == '900' for x in images), 'Three accessible original covers required')
    for image, (en, _) in zip(images, SLUGS):
        guide = v.Tree(original(f'en/cerchi/guides/{en}/index.html').decode())
        expected_cover = next(guide.root.find('img')).attrs['src']
        require(image.attrs['src'] == expected_cover and expected_cover.endswith('.webp'), 'Original cover selection changed')
    require([x.attrs for x in tree.root.find('script') if x.attrs.get('src')] == [x.attrs for x in v.Tree(before).root.find('script') if x.attrs.get('src')], 'New JavaScript not permitted')
    metas = {x.attrs.get('name', x.attrs.get('property')): x.attrs.get('content') for x in tree.root.find('meta')}
    require(metas['description'] == metas['og:description'] == metas['twitter:description'] and metas['description'].startswith('Fourteen triads'), 'Metadata counts inconsistent')
    schema = next(json.loads(v.content(x)) for x in tree.root.find('script') if x.attrs.get('type') == 'application/ld+json')
    require(schema['@type'] == 'CollectionPage' and schema['description'].startswith('Fourteen triads') and schema['url'] == 'https://alessandro-gentili.it/en/cerchi/triads/', 'CollectionPage inconsistent')
    require(schema.get('hasPart') == english_guide_parts(), 'English CollectionPage must link exactly the 42 approved guides in order')


def verify_triad12_it_reading(markup):
    matches = re.findall(r'\n<section class="triad12-it-reading" id="lettura-triade-12"[^>]*>.*?</section>', markup, re.S)
    require(len(matches) == 1, 'Exactly one approved Italian Triad 12 reading required')
    added = matches[0]
    entry = next(node for node in v.Tree(markup).root.find('details', 'triad-entry') if node.attrs.get('id') == 'stato-impresa-comunita')
    full = next(entry.find('details', 'full-reading'))
    require(any(n.attrs.get('id') == 'lettura-triade-12' for n in full.find('section')), 'Reading must open from XII')
    tree = v.Tree(added)
    require(not tree.malformed, str(tree.malformed))
    section = next(tree.root.find('section'))
    children = [n for n in section.children if isinstance(n, v.Node)]
    require(len(children) == 1 and children[0].tag == 'div' and children[0].attrs.get('class') == 'triad12-it-prose', 'Italian Triad 12 source container changed')
    require(not any(isinstance(n, str) and n.strip() for n in section.children), 'Unapproved Italian Triad 12 text outside source')
    normalized = []
    for node in children[0].children:
        if isinstance(node, str):
            normalized.append(node)
            continue
        require(node.tag in {'h2', 'h3', 'p'}, 'Unapproved Italian Triad 12 editorial block')
        # Contextual nesting inside the existing index: H1 -> H2, H2 -> H3.
        source_node = v.Node({'h2': 'h1', 'h3': 'h2', 'p': 'p'}[node.tag])
        source_node.children = node.children
        normalized.append(source_node)
    signature = editorial_signature(normalized)
    digest = hashlib.sha256(json.dumps(signature, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()
    require(digest == TRIAD12_IT_EDITORIAL_SHA, 'Italian Triad 12 differs from approved Markdown ' + TRIAD12_IT_SOURCE_SHA)
    require(section.attrs.get('aria-labelledby') == 'lettura-triade-12-titolo' and len([n for n in section.find('h2') if n.attrs.get('id') == 'lettura-triade-12-titolo']) == 1, 'Italian Triad 12 accessible heading changed')


# The cover-only merge is the exact pre-XV release for both indexes and the six guides.
TRIAD15_BASE = '3d670f00ecaa223ffd335a04f6f994e1a3223160'
TRIAD15_SITE = 'https://alessandro-gentili.it'
TRIAD15_AUTHORS = ('Walter Benjamin', 'John Berger', 'Susan Sontag')
TRIAD15 = {
    'it': {
        'index': IT_PAGE,
        'anchor': 'quindicesima-triade',
        'page': '/cerchi/triadi/immagine-sguardo-e-responsabilita/',
        'title': 'Immagine, sguardo e responsabilità',
        'site_name': 'Cerchi d’inchiostro',
        'article': 'lettura-triade-15',
        'toc': ('le-ferite-che-arrivano-fino-a-noi', 'dove-la-domanda-ritorna-nei-saggi',
                'fuori-dalla-cornice', 'le-tre-guide'),
        'source_sha': 'efceae0deb63d1656cdd3859e1dd8eb4c8bc2bcf0d24d37d731eb699ecd471dc',
        'editorial_sha': '6394bb1a84fed12a71a412ad6bfdb2445db4eaacc8766e3ff50092692d3002fc',
        'index_sha': 'a35a6f94cec148552155e4e52cab57f85e4af9287ee6b39616903bc1923508b4',
        'method_sha': 'a4c06f0f65e7d013db57dd6dc03096163faf2910c362c2962b83d90df95b52bb',
        'description': 'Le quindici triadi di Cerchi d’inchiostro: 45 guide e letture autonome, tra cui Immagine, sguardo e responsabilità con Walter Benjamin, John Berger e Susan Sontag.',
        'cover': 'triade-xv-immagine-sguardo-e-responsabilita-it.webp',
        'cover_sha': 'ade2c3eeea6a9be02cce1f31c2207c873795ce4c538c48fa5035464f71b9a7ab',
        'cover_alt': 'Ritratti di Walter Benjamin, John Berger e Susan Sontag sopra tre arcate con una galleria, un paesaggio e un palcoscenico.',
        'guide_root': '/cerchi/guide/',
        'guides': (
            ('walter-benjamin-percezione-tecnica-memoria', 'La percezione, la tecnica e la memoria'),
            ('john-berger-sguardo-proprieta-mondo-visibile', 'Lo sguardo, la proprietà e il mondo visibile'),
            ('susan-sontag-immagini-responsabilita-sguardo', 'L’esperienza, le immagini e la responsabilità dello sguardo'),
        ),
    },
    'en': {
        'index': PAGE,
        'anchor': 'triad-15',
        'page': '/en/cerchi/triads/images-looking-and-responsibility/',
        'title': 'Images, Looking and Responsibility',
        'site_name': 'Circles of Ink',
        'article': 'triad15-reading',
        'toc': ('wounds-that-reach-us', 'where-the-question-returns-in-the-essays',
                'beyond-the-frame', 'the-three-guides'),
        'source_sha': '93895fc09cbdb61c35e44de2800ce750ef9ab37d8a42cee3ac7c2a8b5ea1dc72',
        'editorial_sha': '5ef4e8e0c1751c61d138a373701212e493775bb435872e54fed904ec1b5c74aa',
        'index_sha': 'eda2555730f619acf52a41145734b231ec0a38fb4f477a4e6004401f18a108e4',
        'anchor_sha': '2558fed1333b8aae157955b28b9d58c1999a98552c3b8c54bcb2ca9814d6d529',
        'description': 'Fifteen triads from Cerchi d’inchiostro: three authors placed around one shared question to generate a new reading path through the present, from truth and power to images, looking and responsibility.',
        'schema_description': 'Fifteen triads: three authors placed in relation around one shared question, from truth and power to images, looking and responsibility.',
        'cover': 'triad-xv-images-looking-and-responsibility-en.webp',
        'cover_sha': 'b39cb9079fcd665787c7d64332bb50213f9391b2a9e9d11415cc8b4e063654f8',
        'cover_alt': 'Portraits of Walter Benjamin, John Berger and Susan Sontag above three arches framing an arcade, a landscape and a stage.',
        'guide_root': '/en/cerchi/guides/',
        'guides': (
            ('walter-benjamin-perception-technology-memory', 'Perception, Technology and Memory'),
            ('john-berger-gaze-property-visible-world', 'The Gaze, Property and the Visible World'),
            ('susan-sontag-images-responsibility-of-looking', 'Experience, Images and the Responsibility of Looking'),
        ),
    },
}


def triad15_cover(data):
    return '/assets/img/cerchi/' + data['cover']


def triad15_guide_urls(data):
    return [data['guide_root'] + slug + '/' for slug, _ in data['guides']]


def triad15_nodes(node):
    return [child for child in node.children if isinstance(child, v.Node)]


def triad15_restore(markup, new, old='', count=1):
    require(markup.count(new) == count, 'Triad XV inversion fragment absent or duplicated: ' + new.splitlines()[0][:100])
    return markup.replace(new, old)


def triad15_fragment(fragment, digest, label):
    require(hashlib.sha256(fragment.encode()).hexdigest() == digest, 'Triad XV ' + label + ' changed')


def triad15_collection(markup):
    match = re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', markup, re.S)
    require(match, 'Triad XV index CollectionPage missing')
    return json.loads(match[1])


def italian_triad_cards(markup):
    return re.findall(r'^      <details class="triad-entry".*?^      </details>\n', markup, re.S | re.M)


def restore_triad15_index(markup, language):
    """Check the real 15/45 index, then invert only the named XV publication fragments."""
    data = TRIAD15[language]
    before = frozen(data['index'], TRIAD15_BASE).decode()
    historical = triad15_collection(before)
    actual = triad15_collection(markup)
    before_parts = historical['hasPart']
    new_parts = [
        {'@type': 'CreativeWork', 'name': author + ' — ' + entry[1], 'url': TRIAD15_SITE + url}
        for author, entry, url in zip(TRIAD15_AUTHORS, data['guides'], triad15_guide_urls(data))
    ]
    expected_parts = before_parts + new_parts
    require(len(before_parts) == 42 and len({part['url'] for part in expected_parts}) == 45,
            'Triad XV pinned guide inventory is inconsistent')
    require(actual.get('hasPart') == expected_parts, 'Triad XV CollectionPage must contain the 45 exact ordered guides')
    page_url = TRIAD15_SITE + data['page']
    description = data.get('schema_description', data['description'])
    require(actual == dict(historical, hasPart=expected_parts, description=description, relatedLink=page_url),
            'Triad XV CollectionPage metadata changed')

    historical_doc = v.Tree(before).root
    old_description = next(n.attrs['content'] for n in historical_doc.find('meta') if n.attrs.get('name') == 'description')
    margin = '1rem 0 0' if language == 'it' else '1rem 0'
    style = ('  <style>.triad-reading-cover{max-width:36rem;margin:' + margin
             + '}.triad-reading-cover img{display:block;width:100%;height:auto}</style>\n')
    markup = triad15_restore(markup, style)
    if language == 'it':
        parts = ['    ' + json.dumps(part, ensure_ascii=False, separators=(',', ':')) for part in new_parts]
        markup = triad15_restore(markup, data['description'], old_description, 4)
        cards = italian_triad_cards(markup)
        require(len(cards) == 15 and re.match(r'\s*<details[^>]+id="quindicesima-triade"', cards[0]),
                'Triad XV must open the descending Italian index')
        triad15_fragment(cards[0], data['index_sha'], 'Italian card')
        markup = triad15_restore(markup, cards[0] + cards[1], cards[1])
        method = re.search(r'^        <h4>Immagine, sguardo e responsabilità</h4>\n        <p>.*?</p>\n', markup, re.M)
        require(method, 'Triad XV Italian sequence excerpt missing')
        triad15_fragment(method[0], data['method_sha'], 'Italian sequence excerpt')
        markup = triad15_restore(markup, method[0] + '        <p class="meta">15 triadi italiane · 15 percorsi International.</p>',
                                 '        <p class="meta">14 triadi italiane · 14 percorsi International.</p>')
        markup = triad15_restore(markup, 'Le quindici triadi</h2>', 'Le quattordici triadi</h2>')
        markup = triad15_restore(markup, 'Disegna quindici soglie di lettura:', 'Disegna quattordici soglie di lettura:')
        markup = triad15_restore(markup, '; legge, colpa, punizione; immagine, sguardo e responsabilità. In questo',
                                 '; legge, colpa, punizione. In questo')
    else:
        parts = ['    ' + json.dumps(part, ensure_ascii=False, indent=2).replace('\n', '\n    ') for part in new_parts]
        markup = triad15_restore(markup, data['description'], old_description, 3)
        markup = triad15_restore(markup, description, historical['description'])
        cards, anchors = sections(markup), index(markup)
        require(len(cards) == len(anchors) == 15 and cards[-1].startswith('<section class="wrap triad-block" id="triad-15">')
                and anchors[-1].startswith('<a href="#triad-15">'), 'Triad XV must close the English index and its anchor navigation')
        triad15_fragment(cards[-1], data['index_sha'], 'English card')
        triad15_fragment(anchors[-1], data['anchor_sha'], 'English index anchor')
        markup = triad15_restore(markup, '\n' + cards[-1] + '\n</main>', '\n</main>')
        markup = triad15_restore(markup, '  ' + anchors[-1] + '\n</nav>', '</nav>')
        markup = triad15_restore(markup, '<h3>Fifteen triads</h3>', '<h3>Fourteen triads</h3>')
        markup = triad15_restore(markup, '<p class="kicker">Fifteen tensions</p>', '<p class="kicker">Fourteen tensions</p>')
        markup = triad15_restore(markup, 'From truth, language and power to images, looking and responsibility.</p>',
                                 'From truth, language and power to war, decision and limits, and knowledge, consequences and decision.</p>')
    suffix = ',\n' + ',\n'.join(parts) + '\n  ],\n  "relatedLink": "' + page_url + '"'
    markup = triad15_restore(markup, suffix, '\n  ]')
    require(markup == before, 'Triad XV inversion did not restore the ' + language + ' preimage byte for byte')
    return markup


def verify_triad15_reading(markup, language):
    data = TRIAD15[language]
    tree = v.Tree(markup)
    require(not tree.malformed, str(tree.malformed))
    root = tree.root
    require(next(root.find('html')).attrs.get('lang') == language, 'Triad XV document language changed')
    articles = list(root.find('article'))
    require([article.attrs.get('id') for article in articles] == [data['article']], 'Triad XV article missing or duplicated')
    article = articles[0]
    children = triad15_nodes(article)
    require([child.tag for child in children] == ['header', 'figure', 'nav', 'div'], 'Triad XV source and cover structure changed')
    opening, cover, covers, grid = children
    grid_children = triad15_nodes(grid)
    require([child.tag for child in grid_children] == ['nav', 'div'], 'Triad XV contents or source body missing')
    toc, body = grid_children
    require('data-source-opening' in opening.attrs and 'data-source-body' in body.attrs
            and covers.attrs.get('class') == 'reading-covers' and toc.attrs.get('class') == 'reading-contents',
            'Triad XV source, guide covers or contents missing')
    require(not any(isinstance(n, str) and n.strip() for n in article.children + grid.children)
            and not any(cover.find('p')) and not any(covers.find('p')), 'Additional Triad XV prose outside the approved source')
    # Source signatures derived using RDoc::Markdown from the approved private files.
    # Preserve the Markdown blocks, inline emphasis and the five mapped local links.
    signature = editorial_signature(opening.children + body.children)
    digest = hashlib.sha256(json.dumps(signature, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()
    require(digest == data['editorial_sha'], 'Triad XV differs from approved Markdown ' + data['source_sha'])
    require([v.content(h) for h in root.find('h1')] == [data['title']], 'Triad XV H1 missing or duplicated')
    headings = list(body.find('h2'))
    targets = data['toc']
    require(tuple(h.attrs.get('id') for h in headings) == targets
            and [(a.attrs.get('href'), v.content(a)) for a in toc.find('a')]
            == [('#' + target, v.content(h)) for target, h in zip(targets, headings)]
            and all(sum(n.attrs.get('id') == target for n in root.find()) == 1 for target in targets),
            'Triad XV contents anchors changed')

    page_url = TRIAD15_SITE + data['page']
    alternate = [(lang, TRIAD15_SITE + TRIAD15[lang]['page']) for lang in ('it', 'en')]
    alternate.append(('x-default', alternate[0][1]))
    require([n.attrs.get('href') for n in root.find('link') if n.attrs.get('rel') == 'canonical'] == [page_url],
            'Triad XV canonical changed')
    require([(n.attrs.get('hreflang'), n.attrs.get('href')) for n in root.find('link') if n.attrs.get('rel') == 'alternate'] == alternate,
            'Triad XV reciprocal hreflang changed')
    static_links = [(TRIAD15[lang]['page'], lang, lang) for lang in ('it', 'en')]
    edition_navs = list(root.find('nav', 'reading-editions'))
    require(len(edition_navs) == 1 and [(n.attrs.get('href'), n.attrs.get('lang'), n.attrs.get('hreflang'))
            for n in edition_navs[0].find('a')] == static_links, 'Triad XV static edition links changed')
    if language == 'en':
        switches = list(root.find('li', 'language-switcher'))
        require(len(switches) == 1 and [(n.attrs.get('href'), n.attrs.get('lang'), n.attrs.get('hreflang'))
                for n in switches[0].find('a')] == static_links, 'Triad XV header edition links changed')
    index_path = '/' + data['index'].removesuffix('index.html')
    require([a.attrs.get('href') for n in root.find('div', 'reading-return') for a in n.find('a')]
            == [index_path + '#' + data['anchor']], 'Triad XV return anchor changed')

    cover_path = triad15_cover(data)
    image_url = TRIAD15_SITE + cover_path
    images = list(cover.find('img'))
    require(len(images) == 1 and all(images[0].attrs.get(key) == value for key, value in
            {'src': cover_path, 'alt': data['cover_alt'], 'width': '1600', 'height': '900'}.items()),
            'Triad XV standalone cover markup changed')
    guide_urls = triad15_guide_urls(data)
    guide_links = list(covers.find('a'))
    require([a.attrs.get('href') for a in guide_links] == guide_urls, 'Triad XV reading guide links changed')
    for href, link in zip(guide_urls, guide_links):
        guide = v.Tree(frozen(href.lstrip('/') + 'index.html', TRIAD15_BASE).decode()).root
        expected_image = next(n for n in guide.find('img') if '1600x900' in n.attrs.get('src', ''))
        displayed_images = list(link.find('img'))
        require(len(displayed_images) == 1 and all(displayed_images[0].attrs.get(key) == expected_image.attrs.get(key)
                for key in ('src', 'alt', 'width', 'height')), 'Triad XV guide cover changed: ' + href)

    question = next(opening.find('p', 'reading-question'))
    description = v.content(question).removeprefix(v.content(next(question.find('strong'))) + ' ')
    headline = ('Triade XV — ' if language == 'it' else 'Triad XV — ') + data['title']
    require([v.content(title) for title in root.find('title')] == [headline + ' | ' + data['site_name']],
            'Triad XV document title changed')
    meta = {n.attrs.get('name', n.attrs.get('property')): n.attrs.get('content') for n in root.find('meta')}
    require(meta.get('description') == description and all(meta.get(prefix + ':' + key) == value
            for prefix in ('og', 'twitter')
            for key, value in {'description': description, 'title': headline, 'image': image_url, 'url': page_url,
                               'image:alt': data['cover_alt']}.items()), 'Triad XV social metadata changed')
    schemas = [json.loads(v.content(n)) for n in root.find('script') if n.attrs.get('type') == 'application/ld+json']
    require([schema.get('@type') for schema in schemas] == ['Article', 'BreadcrumbList'], 'Triad XV reading schema changed')
    require(all(schemas[0].get(key) == value for key, value in {
        'headline': headline, 'description': description, 'inLanguage': language, 'url': page_url,
        'mainEntityOfPage': page_url, 'image': [image_url],
    }.items()) and [item.get('item') for item in schemas[1]['itemListElement']] == [
        TRIAD15_SITE + ('/en/' if language == 'en' else '/'),
        TRIAD15_SITE + ('/en/cerchi/' if language == 'en' else '/cerchi/'),
        TRIAD15_SITE + index_path, page_url,
    ], 'Triad XV reading structured data changed')


def verify_triad15_assets(data, read_bytes):
    cover = triad15_cover(data).lstrip('/')
    require(hashlib.sha256(read_bytes(cover)).hexdigest() == data['cover_sha'], 'Triad XV approved cover bytes changed: ' + cover)
    for url in triad15_guide_urls(data):
        path = url.lstrip('/') + 'index.html'
        require(read_bytes(path) == frozen(path, TRIAD15_BASE), 'Triad XV published guide changed: ' + path)


def verify_triad15_count(markup, path):
    counts = r'data-corpus-count="en-triads">(\d+)'
    require(set(re.findall(counts, markup)) == {'15'}, 'Triad XV count stale: ' + path)
    restored = triad15_restore(markup, 'data-corpus-count="en-triads">15', 'data-corpus-count="en-triads">14',
                              frozen(path, TRIAD15_BASE).decode().count('data-corpus-count="en-triads">14'))
    require(re.findall(counts, restored) and set(re.findall(counts, restored)) == {'14'}, 'Triad count stale: ' + path)


def verify_triad15_release(indices):
    for language, data in TRIAD15.items():
        verify_triad15_assets(data, lambda path: (ROOT / path).read_bytes())
        verify_triad15_reading((ROOT / data['page'].lstrip('/') / 'index.html').read_text(), language)
    return (
        restore_triad15_index(indices['en'], 'en'),
        restore_triad15_index(indices['it'], 'it'),
    )


def test_triad15(indices, triad17_catalogs):
    tests = 0

    def reject(check, original, changed, reason):
        nonlocal tests
        require(changed != original, 'Ineffective Triad XV mutation: ' + reason)
        try:
            check(changed)
        except AssertionError as error:
            require(str(error).startswith(reason), 'Unexpected Triad XV mutation failure: ' + str(error))
            tests += 1
        else:
            raise AssertionError('Triad XV accepted mutation: ' + reason)

    def swap(markup, first, second):
        require(markup.count(first) == markup.count(second) == 1, 'Ambiguous Triad XV order fixture')
        leading, rest = markup.split(first, 1)
        middle, trailing = rest.split(second, 1)
        return leading + second + middle + first + trailing

    for language, data in TRIAD15.items():
        markup = indices[language]
        cards = italian_triad_cards(markup) if language == 'it' else sections(markup)
        reason = ('Triad XV must open the descending Italian index' if language == 'it'
                  else 'Triad XV must close the English index and its anchor navigation')
        check_index = lambda candidate: restore_triad15_index(candidate, language)
        xv, adjacent = (cards[0], cards[1]) if language == 'it' else (cards[-1], cards[-2])
        for candidate in (markup.replace(xv, '', 1), markup.replace(xv, xv * 2, 1),
                          swap(markup, xv, adjacent) if language == 'it' else swap(markup, adjacent, xv)):
            reject(check_index, markup, candidate, reason)
        for previous in (cards[1:] if language == 'it' else cards[:-1]):
            marker = '<strong>' if language == 'it' else '<h2>'
            altered = previous.replace(marker, marker + 'Changed ', 1)
            reject(check_index, markup, markup.replace(previous, altered, 1), 'Triad XV inversion did not restore')
        reject(check_index, markup, markup.replace(triad15_cover(data), '/assets/img/cerchi/other.webp', 1),
               'Triad XV ' + ('Italian' if language == 'it' else 'English') + ' card changed')
        if language == 'en':
            reject(check_index, markup, markup.replace('href="#triad-15"', 'href="#triad-99"', 1), reason)

        schema_match = re.search(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', markup, re.S)
        schema = triad15_collection(markup)
        parts = schema['hasPart']
        inventories = (
            parts[:-1],
            parts[:-1] + [parts[-2]],
            parts[:-2] + [parts[-1], parts[-2]],
            parts[:-1] + [dict(parts[-1], url=TRIAD15_SITE + '/cerchi/')],
        )
        for inventory in inventories:
            changed = json.dumps(dict(schema, hasPart=inventory), ensure_ascii=False)
            reject(check_index, markup, markup[:schema_match.start(1)] + changed + markup[schema_match.end(1):],
                   'Triad XV CollectionPage must contain the 45 exact ordered guides')

        for relation in ('canonical', 'alternate'):
            altered = re.sub(r'(rel="' + relation + r'"[^>]*?href=")[^"]+', r'\g<1>https://alessandro-gentili.it/changed/',
                             markup, count=1)
            reject(check_index, markup, altered, 'Triad XV inversion did not restore')

        page = (ROOT / data['page'].lstrip('/') / 'index.html').read_text()
        reading = re.search(r'<div class="reading-prose" data-source-body>(.*?)</div>', page, re.S)[1]
        first, second = re.findall(r'<p>.*?</p>', reading, re.S)[:2]
        signature_reason = 'Triad XV differs from approved Markdown'
        mutations = [
            (page.replace(reading, reading.replace(first, first.replace('<p>', '<p>Changed ', 1), 1), 1), signature_reason),
            (page.replace(reading, reading.replace(first, '', 1), 1), signature_reason),
            (page.replace(reading, reading + '<p>Additional paragraph.</p>', 1), signature_reason),
            (page.replace(reading, swap(reading, first, second), 1), signature_reason),
            (page.replace('<h1>' + data['title'], '<h1>Changed ' + data['title'], 1), signature_reason),
            (page.replace('<title>', '<title>Changed ', 1), 'Triad XV document title changed'),
            (page.replace('<em>Walter Benjamin · John Berger · Susan Sontag</em>', 'Walter Benjamin · John Berger · Susan Sontag', 1),
             signature_reason),
            (page.replace('href="/saggi/saggio-5-il-reale-in-modalita-scorrimento.html"', 'href="/saggi.html"', 1), signature_reason),
            (page.replace('src="' + triad15_cover(data) + '"', 'src="/assets/img/cerchi/other.webp"', 1),
             'Triad XV standalone cover markup changed'),
            (re.sub(r'(rel="canonical" href=")[^"]+', r'\g<1>https://alessandro-gentili.it/cerchi/', page, count=1),
             'Triad XV canonical changed'),
            (re.sub(r'(hreflang="en" href=")[^"]+', r'\g<1>https://alessandro-gentili.it/en/', page, count=1),
             'Triad XV reciprocal hreflang changed'),
            (page.replace('href="#' + data['toc'][0] + '"', 'href="#missing"', 1), 'Triad XV contents anchors changed'),
            (page.replace('href="/' + data['index'].removesuffix('index.html') + '#' + data['anchor'] + '"',
                          'href="/cerchi/"', 1), 'Triad XV return anchor changed'),
        ]
        for changed, expected in mutations:
            reject(lambda candidate: verify_triad15_reading(candidate, language), page, changed, expected)

        cover = triad15_cover(data).lstrip('/')
        def read_bytes(path):
            return (ROOT / path).read_bytes()

        assets = [(cover, 'Triad XV approved cover bytes changed: ')]
        assets += [(url.lstrip('/') + 'index.html', 'Triad XV published guide changed: ') for url in triad15_guide_urls(data)]
        for asset, reason in assets:
            original = read_bytes(asset)
            reject(lambda changed: verify_triad15_assets(data, lambda path: changed if path == asset else read_bytes(path)),
                   original, original + b'\n', reason + asset)

    for path in ('en/cerchi/index.html', 'en/index.html', 'archivio.html'):
        text = triad15_count_view(path, triad17_catalogs)
        reject(lambda candidate: verify_triad15_count(candidate, path), text,
               text.replace('data-corpus-count="en-triads">15', 'data-corpus-count="en-triads">14', 1), 'Triad XV count stale')
    return tests


TRIAD16_BASE = 'ea55e6efb0913f1194a33622d5ca9100e71d561f'
TRIAD16 = {'it': {'source_sha': '271e0bd27d6b9c12a77a0dc71b1d1b9d6f2522b354bb50a8495327276ff5d10b',
        'cover': 'assets/img/cerchi/triade-xvi-orizzonte-e-fine-del-mondo-it.webp',
        'cover_sha': '1cd2e4a1f667a8bb2ff492441ccf09d333845299cc21d6175644ba7dc9cf7999',
        'page': 'cerchi/triadi/orizzonte-e-fine-del-mondo/index.html',
        'guides': ['cerchi/guide/tommaso-campanella-natura-sapere-costruzione-del-mondo/index.html',
                   'cerchi/guide/filippo-tommaso-marinetti-rivoluzione-sensibilita-futuro/index.html',
                   'cerchi/guide/ernesto-de-martino-presenza-abitare-il-mondo/index.html'],
        'toc': ['cio-che-il-futuro-puo-distruggere',
                'una-citta-affidata-agli-uomini',
                'dopo-che-le-case-sono-cadute',
                'dove-la-domanda-ritorna-nei-saggi',
                'un-orizzonte-piu-vasto',
                'le-tre-guide'],
        'question': 'chi può progettare un mondo nuovo, e che cosa accade agli uomini quando quello in cui hanno '
                    'imparato a vivere scompare?',
        'index': 'cerchi/triadi/index.html',
        'html_sha': '0e69e4119f804515efe5555476cb5675502904a6d0b6678ef471cef6b3f7a254',
        'index_sha': 'ec2fd14187640d1e9ac7f802c401ddef2b99bfa3505554eb7454f94ff471ab97',
        'preimage_sha': '1e6394b31a60875b2f7d2ccd6996e561c5208302005823274a75355b1f970b7e',
        'anchor': 'sedicesima-triade'},
 'en': {'source_sha': '1c1fc15caf99c28ba63357e18f9e9469921df0dd6e1f3c3c352c7d8ce2bbd289',
        'cover': 'assets/img/cerchi/triad-xvi-horizon-and-the-end-of-the-world-en.webp',
        'cover_sha': '0b9a038e1c48b1f0e89e0743cfb5c9d79f6a9033d4cb01f77591d14ed4172fbc',
        'page': 'en/cerchi/triads/horizon-and-the-end-of-the-world/index.html',
        'guides': ['en/cerchi/guides/tommaso-campanella-nature-knowledge-making-of-the-world/index.html',
                   'en/cerchi/guides/filippo-tommaso-marinetti-revolution-of-sensibility-future/index.html',
                   'en/cerchi/guides/ernesto-de-martino-presence-inhabiting-the-world/index.html'],
        'toc': ['what-the-future-can-destroy',
                'a-city-entrusted-to-human-hands',
                'after-the-houses-fell',
                'where-the-question-returns-in-the-essays',
                'a-wider-horizon',
                'the-three-guides'],
        'question': 'Who gets to design a new world, and what happens to people when the one they have learnt to '
                    'live in disappears?',
        'index': 'en/cerchi/triads/index.html',
        'html_sha': 'd417ede976f82b8f0d2cebb13e689b5a3d365f39c34c448449eef9486b8f80be',
        'index_sha': 'c5ac9059b215d582be46f4f24a88afe1c9aac80041911491b2bdee353518ddc6',
        'preimage_sha': 'e73dadff51f94414e2aec78b8f875017121e0af22019fff595110777a1cb39b2',
        'anchor': 'triad-16'}}


def verify_triad16_reading(markup, language):
    data = TRIAD16[language]
    tree = v.Tree(markup)
    require(not tree.malformed, 'Malformed Triad XVI reading: ' + language)
    root = tree.root
    require(next(root.find('html')).attrs.get('lang') == language, 'Triad XVI language changed')
    opening = [node for node in root.find('header') if 'data-source-opening' in node.attrs]
    body = [node for node in root.find('div') if 'data-source-body' in node.attrs]
    require(len(opening) == len(body) == 1, 'Triad XVI editorial regions missing or duplicated')
    signature = editorial_signature(opening[0].children + body[0].children)

    def inline(parts):
        text = []
        for part in parts:
            if isinstance(part, str):
                text.append(part)
            else:
                tag, _, children = part
                content = inline(children)
                marks = {'em': '*', 'strong': '**', 'a': ''}
                text.append(marks[tag] + content + marks[tag])
        return ''.join(text)

    prefixes = {'h1': '# ', 'h2': '## ', 'p': ''}
    source = '\n\n'.join(prefixes[tag] + inline(parts) for tag, parts in signature) + '\n'
    require(hashlib.sha256(source.encode()).hexdigest() == data['source_sha'],
            'Triad XVI differs from approved Markdown: ' + language)
    toc = list(root.find('nav', 'reading-contents'))
    headings = list(body[0].find('h2'))
    require(len(toc) == 1 and
            [node.attrs.get('id') for node in headings] == data['toc'] and
            [(link.attrs.get('href'), v.content(link)) for link in toc[0].find('a')] ==
            [('#' + ident, v.content(heading)) for ident, heading in zip(data['toc'], headings)],
            'Triad XVI contents changed: ' + language)
    require(hashlib.sha256(markup.encode()).hexdigest() == data['html_sha'],
            'Triad XVI reading envelope changed: ' + language)
    return source.encode()


def restore_triad16_index(markup, language):
    data = TRIAD16[language]
    before = frozen(data['index'], TRIAD16_BASE).decode()
    require(hashlib.sha256(before.encode()).hexdigest() == data['preimage_sha'],
            'Triad XVI index baseline changed: ' + language)
    require(hashlib.sha256(markup.encode()).hexdigest() == data['index_sha'],
            'Triad XVI index candidate changed: ' + language)

    previous = triad15_collection(before)
    actual = triad15_collection(markup)
    urls = [TRIAD15_SITE + '/' + p.removesuffix('index.html') for p in data['guides']]
    additions = actual['hasPart'][-3:]
    require(len(actual['hasPart']) == 48 and actual['hasPart'][:-3] == previous['hasPart']
            and [part['url'] for part in additions] == urls,
            'Triad XVI ordered CollectionPage guides changed: ' + language)
    url = TRIAD15_SITE + '/' + data['page'].removesuffix('index.html')
    require(actual == dict(previous, hasPart=previous['hasPart'] + additions,
                           description=actual['description'], relatedLink=url),
            'Triad XVI CollectionPage metadata changed: ' + language)
    prefix = '    '
    serialized = [
        prefix + (json.dumps(part, ensure_ascii=False, separators=(',', ':')) if language == 'it'
                  else json.dumps(part, ensure_ascii=False, indent=2).replace('\n', '\n' + prefix))
        for part in additions
    ]
    new_suffix = ',\n' + ',\n'.join(serialized) + '\n  ],\n  "relatedLink": "' + url + '"'
    old_suffix = '\n  ],\n  "relatedLink": "' + previous['relatedLink'] + '"'
    markup = triad15_restore(markup, new_suffix, old_suffix)

    def description(page):
        return next(node.attrs['content'] for node in v.Tree(page).root.find('meta')
                    if node.attrs.get('name') == 'description')

    markup = triad15_restore(markup, description(markup), description(before), 4 if language == 'it' else 3)
    if language == 'it':
        cards = italian_triad_cards(markup)
        require(len(cards) == 16 and f'id="{data["anchor"]}"' in cards[0],
                'Triad XVI must open the Italian index')
        markup = triad15_restore(markup, cards[0])
        sequence = re.search(r'^        <h4>L’orizzonte e la fine del mondo</h4>\n        <p>[^<]+</p>\n',
                             markup, re.M)
        require(sequence, 'Triad XVI Italian sequence entry missing')
        markup = triad15_restore(markup, sequence[0])
        for new, old in (
            ('16 triadi italiane · 16 percorsi International.', '15 triadi italiane · 15 percorsi International.'),
            ('Le sedici triadi</h2>', 'Le quindici triadi</h2>'),
            ('Disegna sedici soglie di lettura:', 'Disegna quindici soglie di lettura:'),
            ('; l’orizzonte e la fine del mondo. In questo', '. In questo'),
        ):
            markup = triad15_restore(markup, new, old)
    else:
        cards, anchors = sections(markup), index(markup)
        require(len(cards) == len(anchors) == 16 and cards[0].startswith(f'<section class="wrap triad-block" id="{data["anchor"]}">')
                and anchors[0].startswith(f'<a href="#{data["anchor"]}">'), 'Triad XVI must open the English index')
        markup = triad15_restore(markup, cards[0] + '\n')
        markup = triad15_restore(markup, '  ' + anchors[0] + '\n')
        markup = triad15_restore(markup, actual['description'], previous['description'])
        for new, old in (
            ('<h3>Sixteen triads</h3>', '<h3>Fifteen triads</h3>'),
            ('<p class="kicker">Sixteen tensions</p>', '<p class="kicker">Fifteen tensions</p>'),
            ('From truth, language and power to the horizon and the end of the world.</p>',
             'From truth, language and power to images, looking and responsibility.</p>'),
        ):
            markup = triad15_restore(markup, new, old)
    require(markup == before, 'Triad XVI inversion did not restore the ' + language + ' index')
    return markup


def triad15_count_view(path, triad17_catalogs):
    candidate = triad17_catalogs[path].decode() if path in triad17_catalogs else (ROOT / path).read_text()
    markup = triad17_historical_view(path, candidate)
    before = frozen(path, TRIAD16_BASE).decode()
    return triad15_restore(markup, 'data-corpus-count="en-triads">16', 'data-corpus-count="en-triads">15',
                          before.count('data-corpus-count="en-triads">15'))


def verify_triad16_assets(data, read_bytes):
    require(hashlib.sha256(read_bytes(data['cover'])).hexdigest() == data['cover_sha'],
            'Triad XVI cover changed: ' + data['cover'])
    for guide in data['guides']:
        require(read_bytes(guide) == frozen(guide, TRIAD16_BASE), 'Triad XVI guide changed: ' + guide)



TRIAD17_BASE = '7a6a859bc046b9041cfea5d9efbcabf58680bc3a'
# For each nominated file: D6 hash, XVII hash and exact old/new line spans.
TRIAD17 = {'archivio.html': ('d55a180c0240f27ffd09c7aa2c94ee49ba867581f99f253b4548710fbcc97f0d',
                   '81f03d440c37961c5ebecb8069f79bf1c3a6a41676c7bc296b24eb05c58682bd',
                   [(171, 172, 171, 172), (200, 201, 200, 201)]),
 'assets/script.js': ('cd84ef65cd186b5e5bdd5441bfee0f1406f146be5709738efab965f84753d2bf',
                      '9c20901f006a8c3aa46d5a3aec12f743aae00eda0b1bd90dd799c71503e9c8cc',
                      [(267, 267, 267, 268), (268, 268, 269, 270)]),
 'cerchi/index.html': ('f005b0cce7cd1738394b02ab661cac8cf5a103b12e85a7291e643f43edd48666',
                       'b1609bbdac1b254c68167d80a5d198847e0deb3b37cef7954fa0a7786d40dff4',
                       [(66, 67, 66, 67), (69, 70, 69, 70), (71, 72, 71, 72)]),
 'cerchi/triadi/index.html': ('ec2fd14187640d1e9ac7f802c401ddef2b99bfa3505554eb7454f94ff471ab97',
                              'e439abea327e4e22d64388f5a6fbe53d6528ef0acd28dee8ae3bfcc40299647b',
                              [(5, 7, 5, 7),
                               (11, 13, 11, 13),
                               (17, 19, 17, 19),
                               (26, 27, 26, 27),
                               (76, 77, 76, 80),
                               (78, 79, 81, 82),
                               (109, 110, 112, 132),
                               (416, 417, 438, 439),
                               (436, 437, 458, 461)]),
 'cerchi/triadi/uomo-e-destino-degli-strumenti/index.html': (None,
                                                             'fd1aa81c6106494a64e7f55afde6c5e8205f9dd6324610ecf00755bd19b67805',
                                                             []),
 'en/cerchi/index.html': ('d9ca04d2abf3e5b7249e34c2f485ce513422ad99f879bd14de2415689ccb1d35',
                          '35576fa31d3d51193ce55b60dbc1221777b2719abec33e5f59cd5fdc3cf9fc2c',
                          [(61, 62, 61, 62), (151, 153, 151, 153)]),
 'en/cerchi/triads/humanity-and-the-fate-of-tools/index.html': (None,
                                                                'c1db2da8cf2b222e5c600270b2a4093ffee75dfc040df8cc743d3b9ce2c929df',
                                                                []),
 'en/cerchi/triads/index.html': ('c5ac9059b215d582be46f4f24a88afe1c9aac80041911491b2bdee353518ddc6',
                                 '61004f69c6d05ff340817b96481adb517a18d7a347f0e6b6a099f24231ac54ce',
                                 [(5, 7, 5, 7),
                                  (11, 13, 11, 13),
                                  (18, 20, 18, 20),
                                  (25, 26, 25, 26),
                                  (273, 273, 273, 288),
                                  (275, 276, 290, 291),
                                  (291, 292, 306, 307),
                                  (295, 296, 310, 311),
                                  (297, 297, 312, 313),
                                  (316, 316, 332, 344)]),
 'en/index.html': ('4ea30511cd175e4903f1f89a1c150de552b7e11e7d59d0082c621c5015bc8c0a',
                   'ca8e168f66abce77057597773269f9114ec383608fbd7c7505d7074e507a9b5b',
                   [(65, 66, 65, 66), (149, 150, 149, 150), (212, 213, 212, 213)]),
 'llms.txt': ('bb53fff9459656865c78e6dc6d1007a27c9eaa7689957eb5167596c178668955',
              '0d72ccd58cc2615f9591908aacbf33f2a01d267b6c470145300ff1d82cd4b7c6',
              [(125, 127, 125, 127), (128, 129, 128, 129), (134, 135, 134, 135), (149, 149, 149, 151)]),
 'sitemap.xml': ('ef198e2ed439ee2a1d9cf066754f50ce44e03f0dc228c13e56d5c7f812a1df40',
                 '9bf398bcacdf8c5d227424ac3158c3712fa4dfbdc53cc729f821d0b20d4a17f4',
                 [(543, 543, 543, 545)]),
 'tools/check-i18n-consistency.mjs': ('6ef99b2835b15d6aace68a118d27c68c0781bf5dfdfef467568c69d79eaaf468',
                                      '1db205ab54d826e40deb051f548e91871f3b51f2b194baa2e3e34ce113c7d17b',
                                      [(21, 21, 21, 22), (93, 93, 94, 95)])}


TRIAD17_RELEASE = 'fc09d9316e924c22878d9d16de56f559cf774026'
ESSAY_ROUTE = rb'saggi/[a-z0-9]+(?:-[a-z0-9]+)*(?:\.html|/)'
ESSAY_ARCHIVE_ENTRY = re.compile(
    rb'^        <article class="archive-entry" data-archive-item data-category="saggi"'
    rb'(?: data-essay-number="(?P<number>[1-9][0-9]*)")?>\n'
    rb'          <div><h3>(?(number)<span class="entry-number" aria-label="Saggio (?P=number)">'
    rb'(?P=number)</span> )<a href="(?P<route>' + ESSAY_ROUTE + rb')">(?P<title>[^<>\n]+)</a></h3>'
    rb'<p class="meta">[^<>\n]+</p></div>\n'
    rb'          (?:<a class="entry-link" href="(?P=route)">Leggi il saggio</a>|'
    rb'<div class="actions"><a class="entry-link" href="(?P=route)">Leggi il saggio</a>'
    rb'<a class="entry-link" href="https://medium\.com/[^"<>\s]+" target="_blank" rel="noopener noreferrer">'
    rb'Medium \xe2\x86\x97</a></div>)\n'
    rb'        </article>\n',
    re.M,
)
SITE_ORIGIN = 'https://alessandro-gentili.it/'
ESSAY_SITEMAP_ENTRY = re.compile(
    rb'^  <url>[ \t\n]*<loc>https://alessandro-gentili\.it/(?P<route>' + ESSAY_ROUTE +
    rb')</loc>[ \t\n]*<lastmod>(?P<date>[0-9]{4}-[0-9]{2}-[0-9]{2})</lastmod>[ \t\n]*</url>\n',
    re.M,
)
SITEMAP_NS = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
PAESE_ARCHIVE_HISTORIC = (
    b'        <article class="archive-entry" data-archive-item data-category="saggi">\n'
    b'          <div><h3><a href="saggi/il-giorno-in-cui-un-paese-torna/">Micro-saggio \xe2\x80\x94 Il giorno in cui un paese torna</a></h3><p class="meta">4 settembre 2026 \xc2\xb7 Testo integrale \xc2\xb7 Territorio e comunit\xc3\xa0</p></div>\n'
)
PAESE_ARCHIVE_NUMBERED = (
    b'        <article class="archive-entry" data-archive-item data-category="saggi" data-essay-number="17">\n'
    b'          <div><h3><span class="entry-number" aria-label="Saggio 17">17</span> <a href="saggi/il-giorno-in-cui-un-paese-torna/">Il giorno in cui un paese torna</a></h3><p class="meta">4 settembre 2026 \xc2\xb7 Testo integrale \xc2\xb7 Territorio e comunit\xc3\xa0</p></div>\n'
)


def restore_pinned_archive_entry(archive):
    """Recognize only the approved Saggio 17 entry before comparing historical catalogs."""
    return archive.replace(PAESE_ARCHIVE_NUMBERED, PAESE_ARCHIVE_HISTORIC, 1)


def project_triad17_catalogs(archive, sitemap, read_essay):
    """Strip only checked essay additions and recover both exact XVII catalogs."""
    historic_archive = frozen('archivio.html', TRIAD17_RELEASE)
    historic_sitemap = frozen('sitemap.xml', TRIAD17_RELEASE)
    historic_routes = set(re.findall(rb'href="(' + ESSAY_ROUTE + rb')"', historic_archive))
    historic_routes.update(re.findall(rb'<loc>https://alessandro-gentili\.it/(' + ESSAY_ROUTE + rb')</loc>',
                                      historic_sitemap))

    def project(path, data, historic, pattern):
        additions = {}

        def remove_addition(match):
            route = match['route']
            if route in historic_routes:
                return match[0]
            require(route not in additions, 'Duplicate new essay entry in ' + path + ': ' + route.decode())
            additions[route] = match
            return b''

        require(pattern.sub(remove_addition, data) == historic, 'Triad XVII catalog changed outside essay additions: ' + path)
        return additions

    entries = project('archivio.html', archive, historic_archive, ESSAY_ARCHIVE_ENTRY)
    urls = project('sitemap.xml', sitemap, historic_sitemap, ESSAY_SITEMAP_ENTRY)
    require(entries.keys() == urls.keys(), 'New essays must have matching archive and sitemap entries')
    projected = {'archivio.html': historic_archive, 'sitemap.xml': historic_sitemap}
    if not entries:
        return projected

    archive_tree = v.Tree(archive.decode())
    sections = [node for node in archive_tree.root.find('section') if node.attrs.get('aria-labelledby') == 'saggi']
    require(len(sections) == 1, 'Expected one Saggi archive section')
    direct_archive_routes = [
        link.attrs.get('href') for entry in sections[0].children
        if isinstance(entry, v.Node) and entry.tag == 'article' and entry.attrs.get('data-category') == 'saggi'
        for heading in entry.find('h3') for link in heading.find('a')
    ]
    sitemap_tree = ET.fromstring(sitemap)
    require(sitemap_tree.tag == '{' + SITEMAP_NS['s'] + '}urlset', 'Invalid sitemap root')
    sitemap_urls = [node.findtext('s:loc', namespaces=SITEMAP_NS)
                    for node in sitemap_tree.findall('s:url', SITEMAP_NS)]
    numbers = re.findall(rb'data-essay-number="([0-9]+)"', archive)
    require(numbers == sorted(set(numbers), key=int, reverse=True), 'Invalid or duplicate archive essay numbers')

    numbers_by_route = json.loads((ROOT / 'tools/essay-numbers-by-route.json').read_text(encoding='utf-8'))
    for route, entry in entries.items():
        relative = route.decode()
        canonical = SITE_ORIGIN + relative
        require(direct_archive_routes.count(relative) == 1, 'New essay must be a direct Saggi archive entry: ' + relative)
        require(sitemap_urls.count(canonical) == 1, 'New essay must have a unique top-level sitemap URL: ' + relative)
        numbered_route = re.fullmatch(rb'saggi/saggio-([1-9][0-9]*)-.+', route)
        expected_number = numbered_route[1] if numbered_route else None
        if relative in numbers_by_route:
            expected_number = str(numbers_by_route[relative]).encode('ascii')
        require(entry['number'] == expected_number, 'Archive essay number does not match route: ' + relative)
        try:
            date.fromisoformat(urls[route]['date'].decode())
        except ValueError as error:
            raise AssertionError('Invalid sitemap lastmod: ' + relative) from error

        file = relative + 'index.html' if relative.endswith('/') else relative
        try:
            page = v.Tree(read_essay(file))
        except FileNotFoundError as error:
            raise AssertionError('New essay page missing: ' + relative) from error
        head = list(page.root.find('head'))
        require(len(head) == 1, 'New essay must have one head: ' + relative)
        links = [node.attrs.get('href') for node in head[0].find('link')
                 if 'canonical' in node.attrs.get('rel', '').lower().split()]
        require(links == [canonical], 'New essay canonical mismatch: ' + relative)
        require(not any(
            re.search(r'\b(?:noindex|none)\b', node.attrs.get('content', ''), re.I)
            for node in head[0].find('meta') if node.attrs.get('name', '').lower() in {'robots', 'googlebot', 'bingbot'}
        ), 'New essay is not indexable: ' + relative)
        main = list(page.root.find('main'))
        headings = list(main[0].find('h1')) if len(main) == 1 else []
        title = html.unescape(entry['title'].decode()).removeprefix('Micro-saggio — ')
        require(len(headings) == 1 and title.strip() and v.normalized(title) == v.normalized(v.content(headings[0])),
                'New essay archive title does not match its H1: ' + relative)

    return projected


def restore_triad17(path, candidate):
    old_sha, new_sha, spans = TRIAD17[path]
    require(hashlib.sha256(candidate).hexdigest() == new_sha, 'Triad XVII candidate changed: ' + path)
    if old_sha is None:
        return None

    before = frozen(path, TRIAD17_BASE)
    require(hashlib.sha256(before).hexdigest() == old_sha, 'Triad XVII D6 preimage changed: ' + path)
    previous = before.splitlines(keepends=True)
    restored = candidate.splitlines(keepends=True)
    for old_start, old_end, new_start, new_end in reversed(spans):
        restored[new_start:new_end] = previous[old_start:old_end]
    data = b''.join(restored)
    require(data == before, 'Triad XVII inversion did not restore D6: ' + path)
    return data


def triad17_historical_view(path, markup):
    return restore_triad17(path, markup.encode()).decode()



def test_triad17_essay_catalogs():
    archive = frozen('archivio.html', TRIAD17_RELEASE)
    sitemap = frozen('sitemap.xml', TRIAD17_RELEASE)
    archive_slot = b'        <h2 id="saggi">Saggi</h2>\n'
    archive_entry = (
        b'        <article class="archive-entry" data-archive-item data-category="saggi" data-essay-number="999">\n'
        b'          <div><h3><span class="entry-number" aria-label="Saggio 999">999</span> '
        b'<a href="saggi/saggio-999-prova-catalogo.html">Prova di catalogo</a></h3>'
        b'<p class="meta">1 gennaio 2030 \xc2\xb7 Testo integrale</p></div>\n'
        b'          <a class="entry-link" href="saggi/saggio-999-prova-catalogo.html">Leggi il saggio</a>\n'
        b'        </article>\n'
    )
    sitemap_entry = (
        b'  <url>\n    <loc>https://alessandro-gentili.it/saggi/saggio-999-prova-catalogo.html</loc>\n'
        b'    <lastmod>2030-01-01</lastmod>\n  </url>\n'
    )
    file = 'saggi/saggio-999-prova-catalogo.html'
    page = f'<html lang="it"><head><link rel="canonical" href="{SITE_ORIGIN}{file}"></head>' \
           '<body><main><h1>Prova di catalogo</h1></main></body></html>'
    archive_added = archive.replace(archive_slot, archive_slot + archive_entry, 1)
    sitemap_added = sitemap.replace(b'</urlset>', sitemap_entry + b'</urlset>', 1)

    def verify_projection(candidate_archive, candidate_sitemap, pages):
        def read(file):
            if file not in pages:
                raise FileNotFoundError(file)
            return pages[file]

        projected = project_triad17_catalogs(restore_pinned_archive_entry(candidate_archive), candidate_sitemap, read)
        require(projected == {'archivio.html': archive, 'sitemap.xml': sitemap}, 'Wrong Triad XVII catalog projection')
        for path, catalog in projected.items():
            require(restore_triad17(path, catalog) == frozen(path, TRIAD17_BASE), 'Wrong D6 output: ' + path)

    pages = {file: page}
    verify_projection(archive, sitemap, {})
    verify_projection(archive_added, sitemap_added, pages)
    require(archive_added.count(PAESE_ARCHIVE_HISTORIC) == 1, 'Expected one historical Saggio 17 entry')
    numbered_archive = archive_added.replace(PAESE_ARCHIVE_HISTORIC, PAESE_ARCHIVE_NUMBERED, 1)
    verify_projection(numbered_archive, sitemap_added, pages)
    micro_route = 'saggi/prova-micro-saggio/'
    micro_archive = re.sub(rb' data-essay-number="999"|<span class="entry-number" aria-label="Saggio 999">999</span> ',
                           b'', archive_entry).replace(file.encode(), micro_route.encode())
    micro_sitemap = sitemap_entry.replace(file.encode(), micro_route.encode())
    verify_projection(archive_added.replace(archive_entry, archive_entry + micro_archive, 1),
                      sitemap_added.replace(sitemap_entry, sitemap_entry + micro_sitemap, 1),
                      {**pages, micro_route + 'index.html': page.replace(file, micro_route)})

    old_entry = next(ESSAY_ARCHIVE_ENTRY.finditer(archive))[0]
    old_url = next(ESSAY_SITEMAP_ENTRY.finditer(sitemap))[0]
    triad_route = b'cerchi/triadi/uomo-e-destino-degli-strumenti/'
    archive_error = 'Triad XVII catalog changed outside essay additions: archivio.html'
    cases = [
        ('wrong Saggio 17 number', numbered_archive.replace(PAESE_ARCHIVE_NUMBERED,
             PAESE_ARCHIVE_NUMBERED.replace(b'17', b'18'), 1), sitemap_added, pages, archive_error),
        ('Saggio 17 date edit', numbered_archive.replace(PAESE_ARCHIVE_NUMBERED,
             PAESE_ARCHIVE_NUMBERED.replace(b'4 settembre', b'5 settembre'), 1), sitemap_added, pages, archive_error),
        ('Saggio 17 link edit', numbered_archive.replace(PAESE_ARCHIVE_NUMBERED,
             PAESE_ARCHIVE_NUMBERED.replace(b'paese-torna/', b'paese-torna.html'), 1),
         sitemap_added, pages, archive_error),
        ('duplicate Saggio 17 entry',
         numbered_archive.replace(PAESE_ARCHIVE_NUMBERED, PAESE_ARCHIVE_NUMBERED * 2, 1),
         sitemap_added, pages, archive_error),
        ('editorial change alongside approved numbering',
         numbered_archive.replace(old_entry, old_entry.replace(b'Leggi il saggio', b'Leggi'), 1),
         sitemap_added, pages, archive_error),
        ('historical archive edit', archive_added.replace(old_entry, old_entry.replace(b'Leggi il saggio', b'Leggi'), 1),
         sitemap_added, pages, 'Triad XVII catalog changed outside essay additions: archivio.html'),
        ('historical archive deletion', archive_added.replace(old_entry, b'', 1), sitemap_added,
         pages, 'Triad XVII catalog changed outside essay additions: archivio.html'),
        ('historical sitemap edit', archive_added, sitemap_added.replace(old_url, old_url.replace(b'<lastmod>', b'<lastmod> '), 1),
         pages, 'Triad XVII catalog changed outside essay additions: sitemap.xml'),
        ('historical sitemap deletion', archive_added, sitemap_added.replace(old_url, b'', 1),
         pages, 'Triad XVII catalog changed outside essay additions: sitemap.xml'),
        ('Triad XVII entry edit', archive_added, sitemap_added.replace(triad_route, triad_route + b'alterata/', 1),
         pages, 'Triad XVII catalog changed outside essay additions: sitemap.xml'),
        ('duplicate new sitemap URL', archive_added, sitemap_added.replace(sitemap_entry, sitemap_entry * 2, 1),
         pages, 'Duplicate new essay entry in sitemap.xml'),
        ('duplicate existing sitemap URL', archive_added, sitemap_added.replace(sitemap_entry, sitemap_entry + old_url, 1),
         pages, 'Triad XVII catalog changed outside essay additions: sitemap.xml'),
        ('missing essay page', archive_added, sitemap_added, {}, 'New essay page missing'),
        ('unpaired catalog addition', archive_added, sitemap, pages, 'New essays must have matching archive and sitemap entries'),
        ('wrong canonical', archive_added, sitemap_added, {file: page.replace(file, 'saggi.html')},
         'New essay canonical mismatch'),
        ('noindex', archive_added, sitemap_added, {file: page.replace('</head>', '<meta name="robots" content="noindex"></head>')},
         'New essay is not indexable'),
        ('wrong lastmod', archive_added, sitemap_added.replace(b'2030-01-01', b'2030-02-31'),
         pages, 'Invalid sitemap lastmod'),
        ('essay entry under Cerchi',
         archive.replace(b'        <h2 id="cerchi">Cerchi d\xe2\x80\x99inchiostro</h2>\n',
                         b'        <h2 id="cerchi">Cerchi d\xe2\x80\x99inchiostro</h2>\n' + micro_archive, 1),
         sitemap.replace(b'</urlset>', micro_sitemap + b'</urlset>', 1), {},
         'New essay must be a direct Saggi archive entry'),
        ('non-essay sitemap addition', archive, sitemap_added.replace(file.encode(), b'cerchi/guida-non-autorizzata/'),
         pages, 'Triad XVII catalog changed outside essay additions: sitemap.xml'),
        ('arbitrary archive markup', archive_added + b'<!-- edit -->\n', sitemap_added,
         pages, 'Triad XVII catalog changed outside essay additions: archivio.html'),
    ]
    for label, candidate_archive, candidate_sitemap, candidate_pages, reason in cases:
        require((candidate_archive, candidate_sitemap, candidate_pages) != (archive_added, sitemap_added, pages),
                'Ineffective Triad XVII catalog fixture: ' + label)
        try:
            verify_projection(candidate_archive, candidate_sitemap, candidate_pages)
        except AssertionError as error:
            require(str(error).startswith(reason), f'Unexpected Triad XVII catalog rejection ({label}): {error}')
        else:
            raise AssertionError('Triad XVII catalog accepted mutation: ' + label)
    print(f'PASS Triad XVII essay catalogs: original, numbered and micro-essay additions; {len(cases)} rejected mutations.')


TRIAD18_BASE = 'de1fd7d764223ed602f5132a1b9e18adf8299631'
# Publication order is IT then EN for each author, as in D1–D6 of Triad XVII.
TRIAD18_GUIDES = (
    (52, 'it', '/cerchi/guide/benedetto-da-norcia-ricerca-di-dio-vita-comune/', 'Benedetto da Norcia'),
    (52, 'en', '/en/cerchi/guides/benedict-of-nursia-search-for-god-life-in-common/', 'Benedict of Nursia'),
    (53, 'it', '/cerchi/guide/francesco-d-assisi-la-ricerca-che-si-spoglia/', 'Francesco d’Assisi'),
    (53, 'en', '/en/cerchi/guides/francis-of-assisi-search-that-strips-itself-bare/', 'Francis of Assisi'),
    (54, 'it', '/cerchi/guide/san-silvestro-guzzolini/', 'San Silvestro Guzzolini'),
    (54, 'en', '/en/cerchi/guides/saint-sylvester-guzzolini/', 'Saint Sylvester Guzzolini'),
)


def triad18_guides(read_bytes):
    guides = []
    for order, (number, language, route, name) in enumerate(TRIAD18_GUIDES):
        path = route.lstrip('/') + 'index.html'
        try:
            page = v.Tree(read_bytes(path).decode())
        except FileNotFoundError:
            continue
        require(len(guides) == order, 'Triad XVIII guide sequence is incomplete: ' + path)
        require(not page.malformed, 'Malformed Triad XVIII guide: ' + path)
        nodes = page.root
        canonical = SITE_ORIGIN.rstrip('/') + route
        links = [node.attrs.get('href') for node in nodes.find('link')
                 if 'canonical' in node.attrs.get('rel', '').lower().split()]
        require(links == [canonical], 'Triad XVIII guide canonical mismatch: ' + path)
        require([node.attrs.get('lang') for node in nodes.find('html')] == [language],
                'Triad XVIII guide language mismatch: ' + path)
        require(not any(
            re.search(r'\b(?:noindex|none)\b', node.attrs.get('content', ''), re.I)
            for node in nodes.find('meta') if node.attrs.get('name', '').lower() in {'robots', 'googlebot', 'bingbot'}
        ), 'Triad XVIII guide is not indexable: ' + path)
        hero = list(nodes.find('section', 'guide-hero'))
        require(len(hero) == 1, 'Expected one Triad XVIII guide hero: ' + path)
        require([v.normalized(v.content(node)) for node in nodes.find('h1')] == [name],
                'Triad XVIII guide identity mismatch: ' + path)
        eyebrow = f'Guide {number} · Circles of Ink' if language == 'en' else f'Guida {number} · Cerchi d’inchiostro'
        require([v.normalized(v.content(node)) for node in hero[0].find('p', 'eyebrow')] == [eyebrow],
                'Triad XVIII guide number mismatch: ' + path)
        leads = [v.normalized(v.content(node)) for node in hero[0].find('p', 'lead')]
        descriptions = [node.attrs.get('content') for node in nodes.find('meta')
                        if node.attrs.get('name') == 'description']
        covers = [image.attrs for figure in nodes.find('figure', 'guide-cover') for image in figure.find('img')]
        require(len(leads) == len(descriptions) == len(covers) == 1 and leads[0] and descriptions[0],
                'Triad XVIII guide card metadata missing: ' + path)
        cover = covers[0]
        src, alt = cover.get('src', ''), cover.get('alt', '')
        require(re.fullmatch(rf'/assets/img/cerchi/cerchi-guida-{number}-[a-z0-9-]+-1600x900\.webp', src)
                and alt and cover.get('width') == '1600' and cover.get('height') == '900',
                'Triad XVIII guide cover metadata mismatch: ' + path)
        guides.append((number, language, route, name, leads[0], descriptions[0], src, alt))
    return guides


def triad18_catalog_edits(guides):
    """Use the XVII publication shapes and exact slots for this named sequence."""
    it_guides = guides[::2]
    en_guides = guides[1::2]
    it_count, en_count = 51 + len(it_guides), 51 + len(en_guides)
    it_marker = '      <div class="actions"><a class="btn-secondary" href="guide/ivan-illich-strumenti-autonomia-monopolio-radicale/">Guida su Ivan Illich</a></div>\n    </article>\n'
    en_marker = '</div><p class="atlas-no-results" hidden>No matching author. Try a broader idea, or clear the search to explore every triad.</p></section>'
    it_cards = []
    en_cards = []
    for number, language, route, name, lead, description, cover, alt in guides:
        title, subtitle, note, alt = [html.escape(value, quote=False) for value in (name, lead, description, alt)]
        alt = alt.replace('"', '&quot;')
        if language == 'it':
            it_cards.append(
                '    <article class="essay-card">\n'
                f'      <figure class="essay-cover"><img src="{cover}" alt="{alt}" loading="lazy" decoding="async" width="1600" height="900" /></figure>\n'
                f'      <p class="essay-number">Guida {number}</p>\n'
                f'      <h3>{title}</h3>\n'
                f'      <p class="essay-subtitle">{subtitle}</p>\n'
                f'      <p class="meta">{note}</p>\n'
                f'      <div class="actions"><a class="btn-secondary" href="{route.removeprefix("/cerchi/")}">Guida su {title}</a></div>\n'
                '    </article>\n'
            )
        else:
            search = html.escape(f'{name} {lead}').replace('&#x27;', "'")
            en_cards.append(
                f'<article class="atlas-author" data-atlas-search="{search}" data-guide-status="published">\n'
                f'  <img src="{cover}" alt="{alt}" width="1600" height="900" loading="lazy" decoding="async" />\n'
                f'  <div><span class="atlas-label">Guide {number}</span><h4><a href="{route}">{title}</a></h4><p>{subtitle}</p></div><span aria-hidden="true">↗</span>\n'
                '</article>\n'
            )
    en_section = ('<section class="atlas-group" id="individual-guide-benedict">\n'
                  '<div class="atlas-group-heading"><div><h3>Individual guides</h3></div></div>\n'
                  '<div class="atlas-author-list">\n' + ''.join(en_cards) + '</div></section>\n') if en_cards else ''
    switches, pairs, pages = [], [], []
    for it, en in reversed(list(zip(it_guides, en_guides))):
        it_route, en_route = it[2], en[2]
        switches.extend(f'  "{route}": {{ it: "{it_route}", en: "{en_route}" }},\n' for route in (it_route, en_route))
        relation = f'it: `${{base}}{it_route}`, en: `${{base}}{en_route}`'
        pairs.append(f"  {{ path: '{it_route.lstrip('/')}index.html', {relation} }},\n")
        pages.append(f"  {{ path: '{en_route.lstrip('/')}index.html', url: `${{base}}{en_route}`, "
                     f"it: `${{base}}{it_route}`, type: 'Article', breadcrumb: true }},\n")
    it_only = f"  '{it_guides[-1][2].lstrip('/')}index.html',\n" if len(it_guides) > len(en_guides) else ''
    # These two masters already link to their Triads index. Publisher requires
    # a return link, and i18n also requires the IT-only route on the EN index.
    en_by_number = {guide[0]: guide for guide in en_guides}
    it_links = [guide for guide in it_guides if guide[0] in {53, 54}]
    en_links = [en_by_number.get(guide[0], guide) for guide in it_links]

    def triads_links(guides, label):
        if not guides:
            return ''
        links = ''.join(f'  <li><a href="{route}" lang="{language}">{html.escape(name)}</a></li>\n'
                        for _, language, route, name, *_ in guides)
        return f'<nav class="wrap" aria-label="{label}"><ul>\n{links}</ul></nav>\n'

    en_count_field = 'data-corpus-count="en-guides">51<'
    en_new_field = f'data-corpus-count="en-guides">{en_count}<'
    return {
        'archivio.html': [('data-corpus-count="it-guides">51<', f'data-corpus-count="it-guides">{it_count}<', 1),
                          (en_count_field, en_new_field, 1)],
        'assets/script.js': [('const bilingualPairs = {\n', 'const bilingualPairs = {\n' + ''.join(switches), 1)],
        'cerchi/index.html': [('Le 51 guide restano', f'Le {it_count} guide restano', 1),
                              (it_marker, it_marker + ''.join(it_cards), 1)],
        'en/cerchi/index.html': [(en_count_field, en_new_field, 1), (en_marker, en_section + en_marker, 1)],
        'en/index.html': [(en_count_field, en_new_field, 2), ('with 51 author guides', f'with {en_count} author guides', 1)],
        IT_PAGE: [('</main>\n', triads_links(it_links, 'Guide individuali') + '</main>\n', 1)],
        PAGE: [('</main>\n', triads_links(en_links, 'Individual guides') + '</main>\n', 1)],
        'llms.txt': [('- Italian author guides: 51\n', f'- Italian author guides: {it_count}\n', 1),
                     ('- English author guides: 51\n', f'- English author guides: {en_count}\n', 1),
                     ('The Italian archive has 51 author guides', f'The Italian archive has {it_count} author guides', 1),
                     ('The English edition has 51 author guides', f'The English edition has {en_count} author guides', 1),
                     ('The English edition offers 51 autonomous author guides', f'The English edition offers {en_count} autonomous author guides', 1)],
        'tools/check-i18n-consistency.mjs': [
            ('const pages = [\n', 'const pages = [\n' + ''.join(pages), 1),
            ('const italianPairs = [\n', 'const italianPairs = [\n' + ''.join(pairs), 1),
            ('const italianOnlyGuides = [\n', 'const italianOnlyGuides = [\n' + it_only, 1),
        ],
    }


def triad18_sitemap_entry(route):
    return f'  <url>\n    <loc>{SITE_ORIGIN.rstrip("/")}{route}</loc>\n  </url>\n'.encode()


def project_triad18_catalogs(read_bytes):
    """Restore the C1.2 baseline, leaving future essays for the XVII contract."""
    guides = triad18_guides(read_bytes)
    projected = {}
    essay_patterns = {'archivio.html': ESSAY_ARCHIVE_ENTRY, 'sitemap.xml': ESSAY_SITEMAP_ENTRY}
    sitemap_rows = [triad18_sitemap_entry(guide[2]) for guide in guides]
    edits = triad18_catalog_edits(guides)
    edits['sitemap.xml'] = [('</urlset>\n', b''.join(sitemap_rows).decode() + '</urlset>\n', 1)]
    for path, replacements in edits.items():
        before = frozen(path, TRIAD18_BASE)
        actual = read_bytes(path)
        expected = before
        for old, new, count in replacements:
            require(expected.count(old.encode()) == count, 'Ambiguous Triad XVIII baseline slot: ' + path)
            expected = expected.replace(old.encode(), new.encode())
        observed = actual
        if path in essay_patterns:
            # Existing essay rows, including Saggio 22, remain byte-exact and in
            # position. Future essay rows can appear anywhere allowed by #437.
            pattern = essay_patterns[path]
            historic_routes = {match['route'] for match in pattern.finditer(before)}
            observed = pattern.sub(lambda match: match[0] if match['route'] in historic_routes else b'', actual)
        require(observed == expected, 'Triad XVIII catalog differs from the exact publication state: ' + path)
        inversions = [(new.encode(), old.encode(), count) for old, new, count in reversed(replacements)]
        if path == 'sitemap.xml':
            inversions = [(row, b'', 1) for row in sitemap_rows]
        for old, new, count in inversions:
            require(actual.count(old) == count, 'Ambiguous Triad XVIII inversion: ' + path)
            actual = actual.replace(old, new)
        projected[path] = actual
    return projected, len(guides)



TRIAD18_E_BASE = "4e2890b4d01f37bd8b6712160acac845f429d6d7"
TRIAD18_E_READINGS = {'cerchi/triadi/lasciare-il-mondo-la-ricerca-di-dio/index.html': '719bcfe13f53886ad9d5b49fe0f6438fdcd16785d1e6e86271d253ff363dd932',
 'en/cerchi/triads/leaving-the-world-the-search-for-god/index.html': '5ce259c9cfbd478ee68a9ee66525271ed616df95ec1b6a8dbe83459b0fee8d8b'}
TRIAD18_E_COVERS = {'assets/img/cerchi/triade-xviii-lasciare-il-mondo-la-ricerca-di-dio-it-1600x900.webp': '90efb9d4875ba2ffa43b06095a83a6aaed3005c2296e69f542940ea4db312f86',
 'assets/img/cerchi/triad-xviii-leaving-the-world-the-search-for-god-en-1600x900.webp': '76079df6bd0f8ffc2d34f6d7a4fef80f4d5056ec4f987aeb2c1d8151cc31f882'}
TRIAD18_E_CATALOGS = {'archivio.html': ('4d3626489b4c3485d39b7e3c8cccd3908ecf6d8c84bf3d47241f60dc7455cd48',
                   '95464335eff4c77d126b76d2e6b5e97b6f6730596487cf761cd526fe46affa57',
                   [(175, 176, 175, 176), (204, 205, 204, 205)]),
 'assets/script.js': ('99d34c0ac30150e93b2f6f623998d68c1f2d4be021068cadb23b034a36201fd0',
                      '18446ffd1f6c65a099ded0d152a1b807fdfe63ffb1892b2ce6d93801e766d13f',
                      [(274, 274, 274, 275), (276, 276, 277, 278)]),
 'cerchi/index.html': ('46ee483e7e235b65a35fbf4fe25cfa11b116015c6e278ef508f1365a4b53c4d5',
                       'f26ffa1cc12c2730cf2947744767b10d25c1372acc27b9e7aa617725706ca93f',
                       [(66, 67, 66, 67), (69, 70, 69, 70), (71, 72, 71, 72)]),
 'cerchi/triadi/index.html': ('1c9f8d0dd772451590d2be2033785a8e18930d3b1e7b29cfc4bb881e68fb096d',
                              '3dd2f0722d4beea3df5a4cd35e3083865981f69efb89e335c3984e1464c77cec',
                              [(5, 7, 5, 7),
                               (11, 13, 11, 13),
                               (17, 19, 17, 19),
                               (26, 27, 26, 27),
                               (79, 80, 79, 83),
                               (81, 82, 84, 85),
                               (112, 113, 115, 135),
                               (438, 439, 460, 461),
                               (460, 461, 482, 485),
                               (465, 469, 489, 489)]),
 'en/cerchi/index.html': ('3fc3c6d8270a718d7d8e24cd25b88a511cbf3586095d58fb7451c51edaf15269',
                          '7ae46a610b04da032f14e76d4cd9f93ccbec86a84bd8afec9458b5395c902fed',
                          [(61, 62, 61, 62), (167, 169, 167, 169)]),
 'en/cerchi/triads/index.html': ('5dc7f7843a30a9430fd3eb2f01cbe4beda9f0ea68c0adc64b87b7d9dad7de371',
                                 'bf5d51f91ccf8e65f9b14138d24b236583f8b721ed9b3f52c2160de7271bde60',
                                 [(5, 7, 5, 7),
                                  (11, 13, 11, 13),
                                  (18, 20, 18, 20),
                                  (25, 26, 25, 26),
                                  (288, 288, 288, 303),
                                  (290, 291, 305, 306),
                                  (306, 307, 321, 322),
                                  (310, 311, 325, 326),
                                  (312, 312, 327, 328),
                                  (332, 332, 348, 359),
                                  (394, 398, 421, 421)]),
 'en/index.html': ('b830c4bb71ed52825664e9a97b2158e4a441608ac5f422e97bd41085ada3283e',
                   '27b0fe6033aeccae4e4063f0710b8476a8c95d4777553b4ad16a414b55de2d72',
                   [(65, 66, 65, 66), (149, 150, 149, 150), (212, 213, 212, 213)]),
 'llms.txt': ('ce9bbecfbf4320eb1956de86b7ad9085d57be046d25f8097d168935f81f5e5cc',
              '215fe36fd0c68417481d41f746803c5773d8e56591d61de567bdcec20127ced8',
              [(125, 127, 125, 129),
               (128, 129, 130, 131),
               (134, 135, 136, 137),
               (151, 151, 153, 156)]),
 'sitemap.xml': ('3a7f1a10668e93653161cf641bdafb3231486683bcd48ef6b4f740ffae5af7e8',
                 '5765e6df78189e3908e8b31c77cfc6a1ee753648ec200181c3a2c473ee25569b',
                 [(585, 585, 585, 587)]),
 'tools/check-i18n-consistency.mjs': ('51fdc9f86cb98a1ad1372b5192860262aa7ff43fdf001ee3d9073f6b7a24ba3a',
                                      '5cc14530df433d34172a6e86ed2f78b1d06637755e98d5c0c75ce2bcb32140b6',
                                      [(25, 25, 25, 26), (101, 101, 102, 103)])}

# Private E2 pins contain the exact undated readings. A dated publication
# candidate must be reviewed and pinned again on its exact release bytes.
def project_triad18_closure(read_bytes):
    """Check the named E state and return the D6 view to the historical gates."""
    def present(path):
        try:
            return read_bytes(path)
        except FileNotFoundError:
            return None

    # Check every present asset before deciding which state the catalog is in.
    cover_count = 0
    for path, digest in TRIAD18_E_COVERS.items():
        data = present(path)
        if data is not None:
            require(hashlib.sha256(data).hexdigest() == digest, 'Triad XVIII closure cover changed: ' + path)
            cover_count += 1
    require(cover_count in (0, len(TRIAD18_E_COVERS)), 'Triad XVIII closure requires both covers')

    reading_count = 0
    for path, digest in TRIAD18_E_READINGS.items():
        data = present(path)
        if data is not None:
            require(hashlib.sha256(data).hexdigest() == digest, 'Triad XVIII closure reading changed: ' + path)
            reading_count += 1
    if not reading_count:
        # The unchanged C1.2 check still rejects any premature catalog edits.
        return read_bytes, 'covers only' if cover_count else 'guides only'
    require(reading_count == len(TRIAD18_E_READINGS) and cover_count == len(TRIAD18_E_COVERS),
            'Triad XVIII closure requires both readings and both covers')

    essay_patterns = {'archivio.html': ESSAY_ARCHIVE_ENTRY, 'sitemap.xml': ESSAY_SITEMAP_ENTRY}
    restored = {}
    for path, (baseline_hash, release_hash, spans) in TRIAD18_E_CATALOGS.items():
        baseline = frozen(path, TRIAD18_E_BASE)
        require(hashlib.sha256(baseline).hexdigest() == baseline_hash, 'Triad XVIII closure baseline changed: ' + path)
        actual = read_bytes(path)
        observed = actual
        if path in essay_patterns:
            # Leave every future essay in the returned D6 view. The existing
            # #437 projection validates both registrations and the real page.
            pattern = essay_patterns[path]
            historic = {match['route'] for match in pattern.finditer(baseline)}
            observed = pattern.sub(lambda m: m[0] if m['route'] in historic else b'', actual)
        require(hashlib.sha256(observed).hexdigest() == release_hash, 'Triad XVIII closure catalog changed: ' + path)
        old_lines = baseline.splitlines(keepends=True)
        new_lines = observed.splitlines(keepends=True)
        if path in essay_patterns:
            for i, j, k, l in reversed(spans):
                # Apply each one-line replacement independently so a valid new
                # essay between two entries cannot affect the inverse anchors.
                if i == j:
                    edits = [(line, b'') for line in new_lines[k:l]]
                else:
                    require(j-i == l-k, 'Triad XVIII closure catalogue span shape changed: ' + path)
                    edits = list(zip(new_lines[k:l], old_lines[i:j]))
                for new, old in reversed(edits):
                    require(actual.count(new) == 1, 'Triad XVIII closure ambiguous inverse: ' + path)
                    actual = actual.replace(new, old, 1)
            restored[path] = actual
        else:
            for i, j, k, l in reversed(spans):
                new_lines[k:l] = old_lines[i:j]
            restored[path] = b''.join(new_lines)
            require(restored[path] == baseline, 'Triad XVIII closure inverse failed: ' + path)
    return lambda path: restored[path] if path in restored else read_bytes(path), 'complete bilingual reading'

# Invert only the approved Contrappunto registrations before checking
# the frozen Triad XVIII catalogs. Keep both historical digests unchanged.
CONTRAPPUNTO_ROWS = {
    'archivio.html': """        <article class="archive-entry single-destination" data-archive-item data-category="eventi">
          <div><h3><a href="/leggere-il-sistema/al-secondo-sguardo/">Al secondo sguardo</a></h3><p class="meta">SISTEMA · Contrappunto · Parola e immagine</p></div>
          <span class="entry-hint">Leggi l’opera</span>
        </article>
""".encode(),
    'sitemap.xml': """  <url>
    <loc>https://alessandro-gentili.it/leggere-il-sistema/al-secondo-sguardo/</loc>
  </url>
  <url>
    <loc>https://alessandro-gentili.it/en/sistema/at-second-glance/</loc>
  </url>
""".encode(),
}


# Verify the Italian triptych immediately after Contrappunto before comparing
# the unmodified historical catalogues. The two editions share a single archive entry.
TRIPTYCH_ROWS = {
    'archivio.html': """        <article class="archive-entry single-destination" data-archive-item data-category="eventi">
          <div><h3><a href="/leggere-il-sistema/il-posto-libero/">Il posto libero</a></h3><p class="meta">SISTEMA · Trittico audiovisivo · 2026</p></div>
          <span class="entry-hint">Guarda il trittico</span>
        </article>
""".encode(),
    'sitemap.xml': """  <url>
    <loc>https://alessandro-gentili.it/leggere-il-sistema/il-posto-libero/</loc>
  </url>
  <url>
    <loc>https://alessandro-gentili.it/en/sistema/the-empty-seat/</loc>
  </url>
""".encode(),
}


def restore_triptych_catalog(path, data):
    row = TRIPTYCH_ROWS[path]
    if path == 'sitemap.xml':
        require(data.count(b'/en/sistema/the-empty-seat/') == 1, 'Expected one English triptych URL')
    require(data.count(CONTRAPPUNTO_ROWS[path] + row) == 1
            and data.count(b'/leggere-il-sistema/il-posto-libero/') == 1,
            'Missing, changed, misplaced or duplicate triptych entry: ' + path)
    return data.replace(row, b'', 1)


def restore_contrappunto_catalog(path, data):
    row = CONTRAPPUNTO_ROWS[path]
    if path == 'sitemap.xml':
        require(data.count(b'/en/sistema/at-second-glance/') == 1, 'Expected one English Contrappunto URL')
    require(data.count(row) == 1 and data.count(b'/leggere-il-sistema/al-secondo-sguardo/') == 1,
            'Missing, changed or duplicate Contrappunto entry: ' + path)
    return data.replace(row, b'', 1)


# Verify the exact Circolo portfolio registration and restore the former
# Manifesto link only for the historical Triad XVIII comparison.
CIRCOLO_ROWS = {
    'archivio.html': (
        """        <article class="archive-entry single-destination" data-archive-item data-category="eventi">
          <div><h3><a href="portfolio/il-circolo-aps/">Il Circolo APS</a></h3><p class="meta">Castelletta · Manifesto, incontri e memoria dei luoghi</p></div>
          <span class="entry-hint">Apri la pagina</span>
        </article>
""".encode(),
        """        <article class="archive-entry single-destination" data-archive-item data-category="eventi">
          <div><h3><a href="assets/docs/manifesto-il-circolo-aps.pdf" target="_blank" rel="noopener noreferrer">Il Circolo APS</a></h3><p class="meta">Carta fondativa e manifesto</p></div>
          <span class="entry-hint">Documento PDF</span>
        </article>
""".encode(),
    ),
    'sitemap.xml': (
        """  <url>
    <loc>https://alessandro-gentili.it/portfolio/il-circolo-aps/</loc>
  </url>
""".encode(),
        b'',
    ),
}


def restore_circolo_catalog(path, data):
    row, previous = CIRCOLO_ROWS[path]
    require(data.count(row) == 1 and data.count(b'portfolio/il-circolo-aps/') == 1,
            'Missing, changed or duplicate Circolo entry: ' + path)
    return data.replace(row, previous, 1)


# Exact language pairs added after the frozen catalog.
CONTRAPPUNTO_I18N = (
    b"  { path: 'en/sistema/at-second-glance/index.html', url: `${base}/en/sistema/at-second-glance/`, it: `${base}/leggere-il-sistema/al-secondo-sguardo/`, type: 'Article' },\n",
    b"  { path: 'leggere-il-sistema/al-secondo-sguardo/index.html', it: `${base}/leggere-il-sistema/al-secondo-sguardo/`, en: `${base}/en/sistema/at-second-glance/` },\n",
)
TRIPTYCH_I18N = (
    b"  { path: 'en/sistema/the-empty-seat/index.html', url: `${base}/en/sistema/the-empty-seat/`, it: `${base}/leggere-il-sistema/il-posto-libero/`, type: 'CreativeWork' },\n",
    b"  { path: 'leggere-il-sistema/il-posto-libero/index.html', it: `${base}/leggere-il-sistema/il-posto-libero/`, en: `${base}/en/sistema/the-empty-seat/` },\n",
)

# Invert only the approved editorial registrations for the historical
# comparison. All existing catalog hashes remain authoritative.
EDITORIAL_RECORDS = {
    'sitemap.xml': [
        (b"""  <url>
    <loc>https://alessandro-gentili.it/en/notes/essay-23/</loc>
  </url>
""",
         b"""  <url>
    <loc>https://alessandro-gentili.it/en/themes/</loc>
    <lastmod>2026-09-25</lastmod>
  </url>
"""),
        ("""  <url>
    <loc>https://alessandro-gentili.it/progetto-editoriale/la-presenza/</loc>
  </url>
  <url>
    <loc>https://alessandro-gentili.it/en/editorial-project/presence/</loc>
  </url>
  <url>
    <loc>https://alessandro-gentili.it/leggere-il-sistema/la-grazia-dei-gesti/</loc>
  </url>
  <url>
    <loc>https://alessandro-gentili.it/en/sistema/the-grace-of-gestures/</loc>
  </url>
  <url>
    <loc>https://alessandro-gentili.it/leggere-il-sistema/la-dignita-del-silenzio/</loc>
  </url>
  <url>
    <loc>https://alessandro-gentili.it/en/sistema/the-dignity-of-silence/</loc>
  </url>
""".encode(),
         TRIPTYCH_ROWS['sitemap.xml']),
    ],
    'tools/check-i18n-consistency.mjs': [
        (b"""  { path: 'en/notes/essay-23/index.html', url: `${base}/en/notes/essay-23/`, type: 'Article', breadcrumb: true },
""",
         b"""  { path: 'en/themes/index.html', url: `${base}/en/themes/`, it: `${base}/temi/`, type: 'CollectionPage' },
"""),
        ("""  { path: 'en/sistema/the-grace-of-gestures/index.html', url: `${base}/en/sistema/the-grace-of-gestures/`, it: `${base}/leggere-il-sistema/la-grazia-dei-gesti/`, type: 'Article', breadcrumb: true },
  { path: 'en/sistema/the-dignity-of-silence/index.html', url: `${base}/en/sistema/the-dignity-of-silence/`, it: `${base}/leggere-il-sistema/la-dignita-del-silenzio/`, type: 'Article', breadcrumb: true },
""".encode(),
         """  { path: 'en/sistema/index.html', url: `${base}/en/sistema/`, it: `${base}/leggere-il-sistema/`, type: 'WebPage' },
""".encode()),
        ("""  { path: 'en/editorial-project/presence/index.html', url: `${base}/en/editorial-project/presence/`, it: `${base}/progetto-editoriale/la-presenza/`, type: 'Article', breadcrumb: true },
""".encode(),
         """  { path: 'en/editorial-project/index.html', url: `${base}/en/editorial-project/`, it: `${base}/progetto-editoriale/`, type: 'WebPage' },
""".encode()),
        ("""  { path: 'leggere-il-sistema/la-grazia-dei-gesti/index.html', it: `${base}/leggere-il-sistema/la-grazia-dei-gesti/`, en: `${base}/en/sistema/the-grace-of-gestures/` },
  { path: 'leggere-il-sistema/la-dignita-del-silenzio/index.html', it: `${base}/leggere-il-sistema/la-dignita-del-silenzio/`, en: `${base}/en/sistema/the-dignity-of-silence/` },
""".encode(),
         """  { path: 'leggere-il-sistema/index.html', it: `${base}/leggere-il-sistema/`, en: `${base}/en/sistema/` },
""".encode()),
        ("""  { path: 'progetto-editoriale/la-presenza/index.html', it: `${base}/progetto-editoriale/la-presenza/`, en: `${base}/en/editorial-project/presence/` },
""".encode(),
         """  { path: 'progetto-editoriale/index.html', it: `${base}/progetto-editoriale/`, en: `${base}/en/editorial-project/` },
""".encode()),
    ],
}


CASTELLETTA_RECORDS = {
    'archivio.html': [
        ("""        <article class="archive-entry single-destination" data-archive-item data-category="eventi">
          <div><h3><a href="portfolio/la-memoria-dei-luoghi-castelletta-2027/">La memoria dei luoghi — Castelletta 2027</a></h3><p class="meta">Il Circolo APS · Proposta del Direttivo agli Associati · 4 dicembre 2026</p></div>
          <span class="entry-hint">Leggi la proposta</span>
        </article>
""".encode(),
         CIRCOLO_ROWS['archivio.html'][0]),
    ],
    'sitemap.xml': [
        (b'  <url>\n    <loc>https://alessandro-gentili.it/portfolio/la-memoria-dei-luoghi-castelletta-2027/</loc>\n  </url>\n',
         CIRCOLO_ROWS['sitemap.xml'][0]),
    ],
}


# Im|perfetto: reverse just the two additions and the exact book entry.
BOOK_RECORDS = {
    'sitemap.xml': [(b'  <url>\n    <loc>https://alessandro-gentili.it/poesia/im-perfetto/</loc>\n  </url>\n',
                     b'  <url>\n    <loc>https://alessandro-gentili.it/poesia.html</loc>\n  </url>\n')],
    'llms.txt': [('- Im|perfetto (IT) — Alessandro Gentili, 2020, tre poesie e materiali d’autore: https://alessandro-gentili.it/poesia/im-perfetto/\n'.encode(),
                  b'- Essays archive: https://alessandro-gentili.it/saggi.html\n')],
}
BOOK_OLD = """        <article class="archive-entry single-destination" data-archive-item data-category="poesia">
          <div><h3><a href="https://www.lafeltrinelli.it/imperfetto-libro-alessandro-gentili/e/9788892368439" target="_blank" rel="noopener noreferrer">Im|perfetto</a></h3><p class="meta">Libro · 2020 · ISBN 9788892368439</p></div>
          <span class="entry-hint">Scheda del libro ↗</span>
        </article>""".encode()
BOOK_NEW = """        <article class="archive-entry" data-archive-item data-category="poesia">
          <div><h3><a href="poesia/im-perfetto/">Im|perfetto</a></h3><p class="meta">Libro · 2020 · ISBN 9788892368439</p></div>
          <div class="actions"><a class="entry-link" href="poesia/im-perfetto/">Scopri il libro</a><a class="entry-link" href="https://www.lafeltrinelli.it/imperfetto-libro-alessandro-gentili/e/9788892368439" target="_blank" rel="noopener noreferrer">Feltrinelli ↗</a></div>
        </article>""".encode()


def restore_book_entry(data):
    require(data.count(BOOK_NEW) == 1 and BOOK_OLD not in data,
            'Missing, changed or duplicate Im|perfetto entry')
    return data.replace(BOOK_NEW, BOOK_OLD, 1)


def restore_registrations(data, records, *, before):
    for entry, anchor in records:
        pair = entry + anchor if before else anchor + entry
        require(data.count(entry) == 1 and data.count(pair) == 1,
                'Missing, changed, misplaced or duplicate editorial registration')
        data = data.replace(entry, b'', 1)
    return data


def test_registrations(catalogs):
    for path, records in catalogs.items():
        before = path == 'tools/check-i18n-consistency.mjs'
        for entry, anchor in records:
            pair = entry + anchor if before else anchor + entry
            single = [(entry, anchor)]
            require(restore_registrations(pair, single, before=before) == anchor,
                    'Editorial registration inverse failed')
            for invalid in (anchor, pair + entry, pair.replace(entry, entry[1:]),
                            anchor + entry if before else entry + anchor):
                try:
                    restore_registrations(invalid, single, before=before)
                except AssertionError:
                    continue
                raise AssertionError('Invalid editorial registration accepted')
    print('PASS editorial registrations: missing, duplicate, edited and misplaced rows rejected.')


# The navigation hotfix adds one shared block before the existing dropdown
# controller. Pin its exact bytes and remove it only for the historical view.
EDITORIAL_NAVIGATION_START = b'// Keep the editorial navigation consistent across the existing IT/EN page shells.\n'
EDITORIAL_NAVIGATION_END = b"const mobileNavQuery = window.matchMedia('(max-width: 760px)');"
EDITORIAL_NAVIGATION_HASH = 'feb184a090a2a1bf159543b82cbbf469f034e73a417e0e1866b26ab83dbe7d86'
THEMES_NAVIGATION_START = b'// EN Themes uses the same disclosure controller as Cerchi (2026-12-23).\n'
THEMES_NAVIGATION_HASH = '00bcf0fbfe51f3e3696cb50534eceb955c198ccaaae88563328c73096c265d68'
CONSOLIDATED_NAVIGATION_END = b"const mainContent = document.querySelector('main');"
CONSOLIDATED_NAVIGATION_BASE = 'd9c1f8f85ed7812c095df0d044de211fb82cf184'
CONSOLIDATED_NAVIGATION_HASH = 'c2c4a17cceaea6e02fa52d903448fedf70078ba327760004701dcc9f63d6a0a5'



def restore_consolidated_navigation(data):
    require(data.count(EDITORIAL_NAVIGATION_START) == 1 and data.count(CONSOLIDATED_NAVIGATION_END) == 1,
            'Expected one consolidated navigation region')
    start = data.index(EDITORIAL_NAVIGATION_START)
    end = data.index(CONSOLIDATED_NAVIGATION_END)
    require(start < end and hashlib.sha256(data[start:end]).hexdigest() == CONSOLIDATED_NAVIGATION_HASH,
            'Consolidated navigation region changed')
    # Restore the exact approved #464 region before applying its older pins.
    approved = frozen('assets/script.js', CONSOLIDATED_NAVIGATION_BASE)
    approved_start = approved.index(EDITORIAL_NAVIGATION_START)
    approved_end = approved.index(CONSOLIDATED_NAVIGATION_END)
    return data[:start] + approved[approved_start:approved_end] + data[end:]

def restore_editorial_navigation(data):
    require(data.count(EDITORIAL_NAVIGATION_START) == 1 and data.count(EDITORIAL_NAVIGATION_END) == 1,
            'Expected one exact editorial navigation block')
    start = data.index(EDITORIAL_NAVIGATION_START)
    end = data.index(EDITORIAL_NAVIGATION_END)
    block = data[start:end]
    require(block.count(THEMES_NAVIGATION_START) == 1, 'Expected one EN Themes navigation extension')
    extension_start = block.index(THEMES_NAVIGATION_START)
    require(hashlib.sha256(block[:extension_start]).hexdigest() == EDITORIAL_NAVIGATION_HASH,
            'Editorial navigation block changed')
    require(hashlib.sha256(block[extension_start:]).hexdigest() == THEMES_NAVIGATION_HASH,
            'EN Themes navigation extension changed')
    return data[:start] + data[end:]


# Triad XII now has two related readings with different editorial questions.
# Verify the new pages themselves before projecting the former index views.
XII_BASE = 'c35ff92c695dccfd17e3d1f0ede788b6cdde3753'
XII_ROUTES = {
    'it': '/cerchi/triadi/stato-impresa-e-comunita/',
    'en': '/en/cerchi/triads/state-enterprise-and-community/',
}
XII_CATALOGS = {
    IT_PAGE: 'd9f2dc78d364c5626a66ec12f8c52ac962a3c3809ca56c60d726e15f2238f9e6',
    PAGE: 'b219cacc8a2f4713f5500b5884d7fd2d67d0214c2f379aa62e036678d9ccb669',
    'llms.txt': '65215ab1f1728543713388e103571347378c7f82159fa3d6bdbab77c6d387b7b',
}
XII_ADDITIONS = {
    'sitemap.xml': (
        b'    <loc>https://alessandro-gentili.it/en/sistema/the-dignity-of-silence/</loc>\n  </url>\n',
        b''.join(f'  <url>\n    <loc>https://alessandro-gentili.it{route}</loc>\n  </url>\n'.encode()
                 for route in XII_ROUTES.values())),
    'tools/check-i18n-consistency.mjs': (
        b'const pages = [\n',
        b"  { path: 'en/cerchi/triads/state-enterprise-and-community/index.html', url: `${base}/en/cerchi/triads/state-enterprise-and-community/`, type: 'Article', breadcrumb: true },\n"),
}


def restore_xii_catalog(path, data):
    if path in XII_CATALOGS:
        # Only the exact reviewed indices and machine-readable inventory qualify.
        require(hashlib.sha256(data).hexdigest() == XII_CATALOGS[path],
                'Unexpected Triad XII catalog change: ' + path)
        return frozen(path, XII_BASE)
    if path in XII_ADDITIONS:
        anchor, row = XII_ADDITIONS[path]
        require(data.count(row) == 1 and data.count(anchor + row) == 1,
                'Missing, duplicate, altered or displaced Triad XII registration: ' + path)
        return data.replace(row, b'', 1)
    return data


def verify_xii_page(markup, lang, blocks):
    tree = v.Tree(markup)
    require(not tree.malformed, 'Malformed Triad XII page')
    root = tree.root
    route = XII_ROUTES[lang]
    url = 'https://alessandro-gentili.it' + route
    other = XII_ROUTES['it' if lang == 'en' else 'en']
    require([n.attrs.get('lang') for n in root.find('html')] == [lang], 'Triad XII language changed')
    links = list(root.find('link'))
    require([n.attrs.get('href') for n in links if n.attrs.get('rel') == 'canonical'] == [url]
            and not any('hreflang' in n.attrs for n in links), 'Triad XII canonical or language relation changed')
    require([n.attrs.get('href') for n in root.find('a')].count(other) == 2,
            'Triad XII needs the language control and the related reading')
    articles = list(root.find('article'))
    require(len(articles) == 1 and len(list(root.find('h1'))) == 1, 'Expected one Triad XII reading')
    article = articles[0]
    opening = next(article.find('header', 'reading-opening'))
    prose = next(article.find('div', 'reading-prose'))
    if lang == 'it':
        signature = editorial_signature(opening.children + prose.children)
        digest = hashlib.sha256(json.dumps(signature, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()
        require(digest == TRIAD12_IT_EDITORIAL_SHA, 'Autonomous Italian Triad XII source changed')
    else:
        expected = [blocks[0][3:], blocks[1][4:]] + blocks[2:]
        body = [n for n in prose.children if isinstance(n, v.Node)]
        require([n.tag for n in body] == ['p'] * 7 + ['h2', 'p']
                and all(isinstance(n, v.Node) or not n.strip() for n in prose.children),
                'Unexpected English Triad XII reading structure')
        actual = [v.content(next(opening.find('h1'))).removeprefix('Triad 12 — '),
                  v.content(next(opening.find('p', 'reading-question'))).removeprefix(
                      'A question to carry through the three guides: ')]
        require(actual + [v.content(n) for n in body[:7]] == expected, 'Autonomous English Triad XII source changed')
    # Also guard the guide links, cover attributes, byline, metadata and shell.
    require(hashlib.sha256(markup.encode()).hexdigest() == XII_PAGES[lang], 'Triad XII page changed: ' + lang)


XII_PAGES = {
    'it': '36265b94878462c7efa5c95774ace9c6718577c30fea42b54547cf91a664e1ce',
    'en': '33144b5ff088f61b581af27206190e4495fd87652f708520c4dc67fefecbf061',
}


def verify_xii_release(blocks, self_test):
    for lang, route in XII_ROUTES.items():
        markup = (ROOT / route.lstrip('/') / 'index.html').read_text(encoding='utf-8')
        verify_xii_page(markup, lang, blocks)
        if self_test:
            for changed in (markup.replace('1953', '1954', 1), markup.replace('rel="canonical"', 'rel="other"', 1),
                            markup.replace('</head>', '<link rel="alternate" hreflang="it"></head>'),
                            markup.replace('Enrico Mattei', 'Mattei', 1)):
                try:
                    verify_xii_page(changed, lang, blocks)
                except AssertionError:
                    continue
                raise AssertionError('Triad XII accepted a modified reading')
    if self_test:
        for path in (*XII_CATALOGS, *XII_ADDITIONS):
            data = (ROOT / path).read_bytes()
            row = XII_ADDITIONS[path][1] if path in XII_ADDITIONS else data
            for changed in (data.replace(row, b'', 1), data + row, data.replace(row, row.upper(), 1)):
                try:
                    restore_xii_catalog(path, changed)
                except AssertionError:
                    continue
                raise AssertionError('Triad XII accepted a modified record: ' + path)
    print('PASS Triad XII: Italian editorial signature, English master, independent canonicals and catalog records.')


def verify_triad17_release(self_test):
    if self_test:
        candidate = (ROOT / 'assets/script.js').read_bytes()
        marker = b'if (submenu) submenu.inert = !open;'
        require(candidate.count(marker) == 1, 'Expected one consolidated focus state')
        for mutation in (candidate.replace(marker, b'if (submenu) submenu.inert = open;', 1),
                         candidate.replace(CONSOLIDATED_NAVIGATION_END, b'', 1)):
            try:
                restore_consolidated_navigation(mutation)
            except AssertionError:
                continue
            raise AssertionError('Consolidated navigation mutation was not rejected')
        print('PASS consolidated navigation: altered focus state and missing region boundary rejected.')

    if self_test:
        for path, row in TRIPTYCH_ROWS.items():
            original = CONTRAPPUNTO_ROWS[path]
            require(restore_triptych_catalog(path, original + row) == original,
                    'Triptych registration must preserve Contrappunto')
            for invalid in (original, original + row * 2, row + original,
                            original + row.replace(b'il-posto-libero', b'other')):
                try:
                    restore_triptych_catalog(path, invalid)
                except AssertionError:
                    continue
                raise AssertionError('Invalid triptych registration accepted: ' + path)
        print('PASS triptych: missing, duplicate, misplaced and edited rows rejected.')

    if self_test:
        test_registrations(EDITORIAL_RECORDS)
        test_registrations(CASTELLETTA_RECORDS)
        test_registrations(BOOK_RECORDS)
        require(restore_book_entry(BOOK_NEW) == BOOK_OLD, 'Book archive inversion failed')
        for invalid in (BOOK_OLD, BOOK_NEW * 2, BOOK_NEW + BOOK_OLD,
                        BOOK_NEW.replace(b'im-perfetto/', b'wrong/', 1)):
            try:
                restore_book_entry(invalid)
            except AssertionError:
                continue
            raise AssertionError('Invalid Im|perfetto entry accepted')

    def read_catalog_source(path):
        data = (ROOT / path).read_bytes()
        if path in BOOK_RECORDS:
            data = restore_registrations(data, BOOK_RECORDS[path], before=False)
        if path == 'archivio.html':
            data = restore_book_entry(data)
            # Invert the schema block and cover dimensions from the earlier release.
            start = data.index(b'  <script type="application/ld+json">')
            end = data.index(b'</head>', start)
            require(hashlib.sha256(data[start:end]).hexdigest() == '291bbabde977eeed193eaaf2c986e21d72f3f143b7576c7513d80f5b5103c059',
                    'Archive CollectionPage changed')
            data = data[:start] + data[end:]
        if path == 'cerchi/index.html':
            for image in (b'cerchi-platone-idee-verita-potere-1600x900.jpg',
                          b'carlo-collodi-formazione-prova-mondo-cerchi-inchiostro.webp'):
                tags = [tag for tag in re.findall(rb'<img\b[^>]+>', data) if image in tag]
                require(len(tags) == 1 and b'width="1672" height="941"' in tags[0],
                        'Unexpected Cerchi cover geometry')
                data = data.replace(tags[0], tags[0].replace(b'width="1672" height="941"',
                                                             b'width="1600" height="900"'), 1)
        data = restore_xii_catalog(path, data)
        if path in CASTELLETTA_RECORDS:
            data = restore_registrations(data, CASTELLETTA_RECORDS[path], before=False)
        if path in EDITORIAL_RECORDS:
            data = restore_registrations(data, EDITORIAL_RECORDS[path], before=path != 'sitemap.xml')
        if path == 'assets/script.js':
            data = restore_editorial_navigation(restore_consolidated_navigation(data))
        if path == 'tools/check-i18n-consistency.mjs':
            for entry in CONTRAPPUNTO_I18N + TRIPTYCH_I18N:
                require(data.count(entry) == 1, 'Expected one exact language record for each work')
                data = data.replace(entry, b'', 1)
        if path in CIRCOLO_ROWS:
            data = restore_circolo_catalog(path, data)
        if path in TRIPTYCH_ROWS:
            data = restore_triptych_catalog(path, data)
        if path in CONTRAPPUNTO_ROWS:
            data = restore_contrappunto_catalog(path, data)
        return restore_pinned_archive_entry(data) if path == 'archivio.html' else data

    read_bytes, closure = project_triad18_closure(read_catalog_source)
    projected, editions = project_triad18_catalogs(read_bytes)
    print(f'PASS Triad XVIII closure: {closure}.')
    projected.update(project_triad17_catalogs(projected['archivio.html'], projected['sitemap.xml'],
                                             lambda file: (ROOT / file).read_text(encoding='utf-8')))
    print(f'PASS Triad XVIII: {editions} registered guide editions; exact catalog inversion.')
    for path in TRIAD17:
        candidate = projected[path] if path in projected else (ROOT / path).read_bytes()
        restore_triad17(path, candidate)
        if self_test:
            try:
                restore_triad17(path, candidate + b'\n')
            except AssertionError as error:
                require(str(error) == 'Triad XVII candidate changed: ' + path,
                        'Unexpected Triad XVII rejection: ' + str(error))
            else:
                raise AssertionError('Triad XVII accepted mutation: ' + path)
    tests = len(TRIAD17) if self_test else 0
    print(f'PASS Triad XVII: two pinned readings and exact D6 catalog preimages; {tests} rejected mutations.')
    if self_test:
        test_triad17_essay_catalogs()
    return projected


def verify_triad16_release(self_test, triad17_catalogs):
    results = {}
    tests = 0

    def reject(check, original, changed, reason):
        nonlocal tests
        require(changed != original, 'Ineffective Triad XVI fixture: ' + reason)
        try:
            check(changed)
        except AssertionError as error:
            require(str(error).startswith(reason), 'Unexpected Triad XVI rejection: ' + str(error))
            tests += 1
        else:
            raise AssertionError('Triad XVI accepted mutation: ' + reason)

    for language, data in TRIAD16.items():
        def read_bytes(path):
            return (ROOT / path).read_bytes()

        markup = triad17_historical_view(data['index'], triad17_catalogs[data['index']].decode())
        reading = (ROOT / data['page']).read_text()
        results[language] = restore_triad16_index(markup, language)
        verify_triad16_reading(reading, language)
        verify_triad16_assets(data, read_bytes)
        if not self_test:
            continue
        cards = italian_triad_cards(markup) if language == 'it' else sections(markup)
        href = '/' + data['page'].removesuffix('index.html')
        leading, rest = markup.split(cards[0], 1)
        gap, trailing = rest.split(cards[1], 1)
        for changed in (
            markup.replace(cards[0], '', 1),
            markup.replace(cards[0], cards[0] * 2, 1),
            leading + cards[1] + gap + cards[0] + trailing,
            markup.replace(cards[1], cards[1].replace('guide', 'guides-incorrect', 1), 1),
            markup.replace(href, '/cerchi/', 1),
            markup.replace(data['question'], 'Changed question?', 1),
        ):
            reject(lambda value: restore_triad16_index(value, language), markup, changed,
                   'Triad XVI index candidate changed')
        prose = re.search(r'data-source-body>\n(.*?)</div></div></article>', reading, re.S)[1]
        first, second = re.findall(r'<p>.*?</p>', prose, re.S)[:2]
        for changed in (
            reading.replace(first, '', 1),
            reading.replace(first, first * 2, 1),
            reading.replace(first + '\n' + second, second + '\n' + first, 1),
            reading.replace(first, first.replace('<em>', '', 1).replace('</em>', '', 1), 1),
            reading.replace(data['question'] + '</p>', 'Changed question?</p>', 1),
        ):
            reject(lambda value: verify_triad16_reading(value, language), reading, changed,
                   'Triad XVI differs from approved Markdown')
        reject(lambda value: verify_triad16_reading(value, language), reading,
               reading.replace('href="#' + data['toc'][0] + '"', 'href="#unavailable"', 1),
               'Triad XVI contents changed')
        for changed in (
            re.sub(r'(rel="canonical" href=")[^"]+', r'\g<1>https://alessandro-gentili.it/', reading, count=1),
            re.sub(r'(rel="alternate" hreflang="en" href=")[^"]+', r'\g<1>https://alessandro-gentili.it/en/', reading, count=1),
            reading.replace('/saggi/saggio-12-le-periferie-del-potere.html', '/saggi.html', 1),
        ):
            reject(lambda value: verify_triad16_reading(value, language), reading, changed,
                   'Triad XVI reading envelope changed')
        for path in (data['cover'], *data['guides']):
            before = read_bytes(path)
            reject(lambda changed: verify_triad16_assets(data, lambda asset: changed if asset == path else read_bytes(asset)),
                   before, before + b'\n', 'Triad XVI ' + ('cover' if path == data['cover'] else 'guide') + ' changed')
    print(f'PASS Triad XVI: two exact index inversions, 16/48 per language, both approved masters and covers, '
          f'six intact guides; {tests} rejected mutations.')
    return results


def check(source, self_test):
    ei09.verify_release(ROOT, self_test)
    ei07.verify_release(ROOT, self_test)
    ei08.verify_release(ROOT, self_test)
    require(hashlib.sha256(source.read_bytes()).hexdigest() == SHA, 'Approved source SHA-256 mismatch')
    raw = source.read_text().strip().split('\n\n')
    blocks = raw[0].splitlines() + raw[1:]
    require(len(blocks) == 9 and blocks[0].startswith('## ') and blocks[1].startswith('### '), 'Frozen source structure changed')
    verify_xii_release(blocks, self_test)
    triad17_catalogs = verify_triad17_release(self_test)
    xv_indices = verify_triad16_release(self_test, triad17_catalogs)
    markup, italian = verify_triad15_release(xv_indices)
    before = original(PAGE).decode()
    verify(markup, before, blocks)
    require(sections(markup)[:13] == sections(frozen(PAGE, TRIAD14_BASE).decode()), 'The thirteen published English triads changed')
    verify_it(italian)
    verify_triad14((ROOT / TRIAD14_PAGE).read_text())
    verify_triad14((ROOT / TRIAD14_EN_PAGE).read_text(), 'en')
    # Keep the baseline inventory; only the hub and sitemap may evolve.
    paths = subprocess.check_output(['git', 'ls-tree', '-r', '--name-only', BASE, 'en/cerchi/guides', 'cerchi', 'sitemap.xml', 'assets/img'], cwd=ROOT, text=True).splitlines()
    protected = {path: original(path) for path in paths}
    # The Tarde FAQ answer must match the visible paragraph, without a Markdown separator.
    tarde = 'cerchi/guide/gabriel-tarde-imitazione-credenza-desiderio/index.html'
    approved_suffix = b'anticipatore diretto. ---"'
    require(protected[tarde].count(approved_suffix) == 1, 'Unexpected frozen Tarde FAQ answer')
    protected[tarde] = protected[tarde].replace(approved_suffix, b'anticipatore diretto."', 1)
    shannon = 'en/cerchi/guides/claude-shannon-information-noise-limits-of-transmission/index.html'
    old_title = b'<title>Claude Shannon: information, noise and the limits of transmission | Circles of Ink</title>'
    approved_title = b'<title>Claude Shannon: information theory, noise and transmission | Circles of Ink</title>'
    require(protected[shannon].count(old_title) == 1, 'Unexpected frozen Shannon EN title')
    protected[shannon] = protected[shannon].replace(old_title, approved_title, 1)
    require(EI01_GRAMSCI in protected, 'Missing EI01 historical guide')
    protected[EI01_GRAMSCI] = ei01_gramsci_document(protected[EI01_GRAMSCI])
    gramsci = run_path(str(ROOT / 'tools/check-gramsci-revision.py'))
    gramsci_en = gramsci['PAGE']
    require(gramsci_en in protected, 'Missing EI01-B historical guide')
    gramsci_en_historical = protected[gramsci_en]
    protected[gramsci_en] = gramsci['ei01b_document'](gramsci_en_historical)
    require(EI06A_PINS.keys() <= protected.keys(), 'Missing EI06-A historical guide')
    for path in EI06A_PINS:
        protected[path] = ei06a_document(path, protected[path])
    require(P1_SUMMARIES.keys() <= protected.keys(), 'Missing historical P1 guide')
    from atlas_it_migration import verified_sources
    sources, _ = verified_sources(protected=protected, self_test=self_test)
    require(not ei06b.HISTORICAL_BASES.keys() & sources.keys(), 'EI06-B historical guides cannot be Atlas entries')
    require(ei06b.HISTORICAL_BASES.keys() <= protected.keys(), 'Missing EI06-B historical guide')
    for path in ei06b.HISTORICAL_BASES:
        previous = protected[path]
        protected[path] = ei06b.transform(path, previous)
        if self_test:
            ei06b.test_revision(path, previous, ei09.historical_bytes(ROOT, path))
    require(not EI06A_PINS.keys() & sources.keys(), 'EI06-A guides must stay outside Atlas migrations')

    require(not ei07.PINS.keys() & sources.keys(), 'EI07 guides must stay outside Atlas migrations')

    require(ei08.PINS.keys() <= protected.keys(), 'Missing EI08 historical guide')

    def read_protected(path):
        if path == IT_PAGE:
            return italian.encode()
        if path in sources:
            return sources[path]
        if path in ei08.PINS:
            return ei08.historical_bytes(ROOT, path)
        return ei07.historical_bytes(ROOT, path)

    verify_protected(protected, read_protected)
    for path in ['en/cerchi/index.html', 'en/index.html', 'archivio.html']:
        text = triad15_count_view(path, triad17_catalogs)
        verify_triad15_count(text, path)
        require('italian-path-in-progress' not in text, 'Provisional reference remains: ' + path)
    themes = (ROOT / 'en/themes/index.html').read_text()
    require(len(re.findall(r'<article class="theme-(?:foundation|bridge)\b', themes)) == 11, 'Thematic path count must remain eleven')
    llms = triad17_historical_view('llms.txt', triad17_catalogs['llms.txt'].decode())
    for label in ('Italian triads', 'English triad reading paths'):
        llms = triad15_restore(llms, label + ': 16', label + ': 15')
    require(re.findall(r'^- (?:Italian triads|English triad reading paths): (\d+)$', llms, re.M) == ['15', '15'],
            'Triad XV machine-readable inventory stale')
    require('English triad reading paths: 14' in triad15_restore(llms, 'English triad reading paths: 15',
                                                               'English triad reading paths: 14'), 'Machine-readable inventory stale')
    tests = 0
    if self_test:
        release = protected.copy()
        for path in P1_SUMMARIES:
            release[path] = p1_document(path, protected[path])
        tests += test_p1(protected, release, read_protected)
        tests += test_ei01_gramsci(protected, read_protected)
        tests += test_ei01b_gramsci(gramsci_en, gramsci_en_historical,
                                    protected[gramsci_en], gramsci['ei01b_document'])
        tests += test_ei06a(protected)
        current_alignment = markup
        alignment_baseline = frozen(PAGE, INDEX14_ALIGNMENT_BASE).decode()
        require(restore_index14_alignment(current_alignment) == alignment_baseline, 'Alignment changed a pre-existing index byte outside XIV')
        alignment_card = sections(current_alignment)[13]
        alignment_images = re.findall(r'<img\b[^>]*>', alignment_card)
        alignment_teaser = re.search(r'<div class="triad-lens"><p>(.*?)</p></div>', alignment_card, re.S)[1]
        alignment_cases = [
            ('missing cover', alignment_card.replace(alignment_images[0], '', 1)),
            ('cover source', alignment_card.replace('src="', 'src="/unapproved', 1)),
            ('cover alt', alignment_card.replace('alt="', 'alt="altered ', 1)),
            ('cover order', alignment_card.replace(alignment_images[0], '__FIRST__', 1).replace(alignment_images[1], alignment_images[0], 1).replace('__FIRST__', alignment_images[1], 1)),
            ('teaser changed', alignment_card.replace(alignment_teaser, alignment_teaser + ' Altered.', 1)),
            ('teaser missing', alignment_card.replace('<div class="triad-lens"><p>' + alignment_teaser + '</p></div>', '', 1)),
            ('question changed', alignment_card.replace('Who gets to decide', 'Changed question', 1)),
            ('reading link', alignment_card.replace('/en/cerchi/triads/law-guilt-punishment/', '/missing/', 1)),
            ('guide link', alignment_card.replace('/en/cerchi/guides/', '/missing/', 1)),
            ('extra paragraph', alignment_card.replace('</section>', '<p>Additional interpretation.</p>' + ('</section>'), 1)),
        ]
        alignment_cases += [('Italian original link', alignment_card.replace('/cerchi/guide/sofocle-legge-colpa-limite-citta/', '/missing/', 1)), ('Italian reading link', alignment_card.replace('/cerchi/triadi/legge-colpa-punizione/', '/missing/', 1))]
        for label, candidate_card in alignment_cases:
            require(candidate_card != alignment_card, 'Ineffective index alignment mutation: ' + label)
            try:
                restore_index14_alignment(current_alignment.replace(alignment_card, candidate_card, 1))
            except AssertionError:
                tests += 1
            else:
                raise AssertionError('Invalid index alignment mutation accepted: ' + label)
        print('PASS accepted: exact XIV cover/lens/reading/originals layout, all earlier index bytes restored; all historical assertions retained')
        italian12 = italian
        reading12 = re.search(r'\n<section class="triad12-it-reading" id="lettura-triade-12"[^>]*>.*?</section>', italian12, re.S)[0]
        source12 = re.search(r'<div class="triad12-it-prose">(.*?)</div>', reading12, re.S)[1]
        paragraphs12 = re.findall(r'<p\b.*?</p>', source12, re.S)
        mutations12 = [
            ('missing', italian12.replace(reading12, '', 1)),
            ('duplicated', italian12.replace(reading12, reading12 + reading12, 1)),
            ('position', italian12.replace(reading12, '', 1).replace('</main>', reading12 + '</main>', 1)),
            ('title', italian12.replace(reading12, reading12.replace('Triade 12 — Stato, impresa e comunità', 'Triade 12 — Impresa e comunità', 1), 1)),
            ('section heading', italian12.replace(reading12, reading12.replace('La prova del presente</h3>', 'La prova odierna</h3>', 1), 1)),
            ('question', italian12.replace(reading12, reading12.replace('Quando cambia chi guida', 'Quando cambia chi dirige', 1), 1)),
            ('authorial first person', italian12.replace(reading12, reading12.replace('Ho voluto riunire', 'Abbiamo voluto riunire', 1), 1)),
            ('temporal note', italian12.replace(reading12, reading12.replace('18 novembre 2026', '19 novembre 2026', 1), 1)),
            ('emphasis', italian12.replace(reading12, reading12.replace('<em>Riferimenti contemporanei', 'Riferimenti contemporanei', 1).replace('</em>', '', 1), 1)),
        ]
        for i, paragraph in enumerate(paragraphs12, 1):
            mutations12.append((f'paragraph {i} removed', italian12.replace(reading12, reading12.replace(paragraph, '', 1), 1)))
        mutations12.append(('paragraph order', italian12.replace(reading12, reading12.replace(paragraphs12[2], '__FIRST__', 1).replace(paragraphs12[3], paragraphs12[2], 1).replace('__FIRST__', paragraphs12[3], 1), 1)))
        mutations12.append(('paragraph added', italian12.replace(reading12, reading12.replace('</div>', '<p>New interpretation.</p></div>', 1), 1)))
        for _, slug in SLUGS:
            mutations12.append(('guide link ' + slug, italian12.replace(reading12, reading12.replace('/cerchi/guide/' + slug + '/', '/cerchi/guide/missing/', 1), 1)))
        for label, candidate in mutations12:
            require(candidate != italian12, 'Ineffective Italian Triad 12 regression: ' + label)
            try:
                verify_triad12_it_reading(candidate)
            except (AssertionError, StopIteration):
                tests += 1
            else:
                raise AssertionError('Invalid Italian Triad 12 mutation accepted: ' + label)
        verify_triad12_it_reading(italian12)
        print('PASS accepted: complete approved Italian Triad 12 v0.5 below XII; source text and links intact')
        for path in ['cerchi/index.html', 'sitemap.xml']:
            require(path in protected, 'Release surface absent from baseline: ' + path)
            verify_protected(protected, lambda candidate: protected[candidate] + b'\n<!-- Release update -->'
                             if candidate == path else release[candidate])
        print('PASS accepted: evolving Italian hub and sitemap; baseline protection unchanged elsewhere')
        shannon_html = protected[shannon]
        other_english_guide = next(path for path in paths if path.startswith('en/cerchi/guides/') and path != shannon)
        italian_guide = next(path for path in paths if path.startswith('cerchi/guide/'))
        cover = next(path for path in paths if path.startswith('assets/img/cerchi/'))
        for label, path, changed in [
            ('Shannon title reverted', shannon, shannon_html.replace(approved_title, old_title, 1)),
            ('Shannon unapproved title', shannon, shannon_html.replace(approved_title, b'<title>Other</title>', 1)),
            ('Shannon duplicate title', shannon, shannon_html.replace(approved_title, approved_title * 2, 1)),
            ('Shannon description', shannon, shannon_html.replace(b'name="description"', b'name="other"', 1)),
            ('Shannon editorial text', shannon, shannon_html.replace(b'>Claude Shannon</h1>', b'>Other</h1>', 1)),
            ('Shannon extra byte', shannon, shannon_html + b'\n'),
            ('other English guide', other_english_guide, protected[other_english_guide] + b'altered'),
            ('historical guide', italian_guide, protected[italian_guide] + b'altered'),
            ('historical cover', cover, protected[cover] + b'altered'),
        ]:
            require(changed != protected[path], 'Invalid protected mutation fixture: ' + label)
            try:
                verify_protected(protected, lambda candidate: changed
                                 if candidate == path else release[candidate])
            except AssertionError as error:
                require(str(error) == 'Protected file changed: ' + path, 'Unexpected protection failure')
                tests += 1
                print('PASS rejected: ' + label + ' mutation')
            else:
                raise AssertionError('Invalid protected mutation accepted: ' + label)
        mutations = [
            ('paragraph altered', markup.replace('Their interests met', 'Their interests converged', 1)),
            ('paragraph missing', markup.replace('<p>' + html.escape(blocks[7]) + '</p>', '', 1)),
            ('paragraph added', markup.replace('<div class="triad12-column">', '<div class="triad12-column"><p>Additional interpretation.</p>', 1)),
            ('paragraph reordered', markup.replace(html.escape(blocks[2]), '__FIRST__').replace(html.escape(blocks[3]), html.escape(blocks[2])).replace('__FIRST__', html.escape(blocks[3]))),
            ('question altered', markup.replace('Who builds the future — and who decides what it becomes?', 'Who builds the future?', 1)),
            ('old triad altered', markup.replace(sections(markup)[0], sections(markup)[0].replace('Truth', 'Certainty', 1), 1)),
            ('old index altered', markup.replace(index(markup)[0], index(markup)[0].replace('Truth', 'Certainty', 1), 1)),
            ('index target broken', markup.replace('href="#triad-12"', 'href="#missing"', 1)),
            ('English link broken', markup.replace('/en/cerchi/guides/aristide-merloni-enterprise-fate-of-places/', '/en/cerchi/guides/missing/', 1)),
            ('Italian link missing', markup.replace('href="/cerchi/guide/adriano-olivetti-la-comunita-e-il-potere/"', 'href="#missing"', 1)),
            ('cover changed', markup.replace('src="/assets/img/cerchi/cerchi-guida-34-enrico-mattei', 'src="/assets/img/cerchi/missing-enrico-mattei', 1)),
            ('metadata count stale', markup.replace('Fourteen triads', 'Thirteen triads', 1)),
        ]
        thirteenth = sections(markup)[12]
        thirteenth_index = index(markup)[12]
        mutations += [
            ('Triad 13 missing', markup.replace(thirteenth, '', 1)),
            ('Triad 13 duplicated', markup.replace(thirteenth, thirteenth + thirteenth, 1)),
            ('Triad 13 premature', markup.replace(sections(markup)[11] + '\n' + thirteenth, thirteenth + '\n' + sections(markup)[11], 1)),
            ('Triad 13 index missing', markup.replace(thirteenth_index, '', 1)),
            ('Triad 13 anchor missing', markup.replace('id="triad-13"', 'id="triad-missing"', 1)),
            ('Triad 13 wrong guide', markup.replace('/en/cerchi/guides/' + PAIRS13[0][0] + '/', '/en/cerchi/guides/missing/', 1)),
            ('Triad 13 question altered', markup.replace('Who can afford to wait', 'Who can wait', 1)),
            ('Triad 13 prose altered', markup.replace('Morin examines the limits', 'Morin studies the limits', 1)),
            ('Triad 13 emphasis missing', markup.replace('<strong>who has the freedom to wait, and who must live with the consequences while others decide?</strong>', 'who has the freedom to wait, and who must live with the consequences while others decide?', 1)),
        ]
        current12 = sections(markup)[11]
        column_layout = re.search(r'<div class="triad12-prose"><div class="triad12-column">(.*?)</div><div class="triad12-column">(.*?)</div></div>', current12, re.S)
        swapped = '<div class="triad12-prose"><div class="triad12-column">' + column_layout[2] + '</div><div class="triad12-column">' + column_layout[1] + '</div></div>'
        mutations += [
            ('reading columns inverted', markup.replace(column_layout[0], swapped, 1)),
            ('reading column missing', markup.replace('<div class="triad12-column">' + column_layout[1] + '</div>', '', 1)),
            ('covers after reading columns', markup.replace(column_layout[0], '', 1).replace('<div class="triad-featured-covers"><a href="/en/cerchi/guides/enrico-mattei', column_layout[0] + '<div class="triad-featured-covers"><a href="/en/cerchi/guides/enrico-mattei', 1)),
        ]
        for label, candidate in mutations:
            require(candidate != markup, 'Ineffective regression: ' + label)
            try:
                verify(candidate, before, blocks)
            except (AssertionError, StopIteration):
                tests += 1
            else:
                raise AssertionError('Invalid mutation accepted: ' + label)
        entries = list(reversed(re.findall(r'      <details class="triad-entry".*?^      </details>', italian, re.S | re.M)))
        last_it = entries[12]
        italian_mutations = [
            ('gateway destination', italian.replace(GATEWAY_HOME.decode(), GATEWAY_POSITIONING.decode(), 1)),
            ('missing', italian.replace(last_it, '', 1)),
            ('duplicated', italian.replace(last_it, last_it + last_it, 1)),
            ('premature', italian.replace(last_it, '', 1).replace(entries[11], entries[11] + last_it, 1)),
            ('wrong guide', italian.replace(last_it, last_it.replace('/cerchi/guide/' + PAIRS13[0][1] + '/', '/cerchi/guide/missing/', 1), 1)),
            ('schema link altered', italian.replace('/cerchi/guide/' + PAIRS13[0][1] + '/', '/cerchi/guide/missing/', 1)),
            ('anchor missing', italian.replace('id="tredicesima-triade"', 'id="missing"', 1)),
            ('text altered', italian.replace('Morin interroga i limiti', 'Morin studia i limiti', 1)),
            ('historic card altered', italian.replace('Stato, impresa e comunità</strong>', 'Stato e comunità</strong>', 1)),
        ]
        for label, candidate in italian_mutations:
            require(candidate != italian, 'Ineffective Italian regression: ' + label)
            try:
                verify_it(candidate)
            except (AssertionError, StopIteration):
                tests += 1
            else:
                raise AssertionError('Invalid Italian mutation accepted: ' + label)
        verify_it(italian)
        # Extend the existing positive/negative suite; no historical mutation
        # or source/guide protection above is removed or made conditional.
        fourteenth = entries[13]
        italian14_mutations = [
            ('missing', italian.replace(fourteenth, '', 1)),
            ('duplicated', italian.replace(fourteenth, fourteenth + fourteenth, 1)),
            ('premature', italian.replace(fourteenth, '', 1).replace(last_it, last_it + fourteenth, 1)),
            ('anchor', italian.replace('id="quattordicesima-triade"', 'id="missing"', 1)),
            ('title', italian.replace(fourteenth, fourteenth.replace('Legge, colpa, punizione', 'Legge e punizione', 1), 1)),
            ('question', italian.replace(fourteenth, fourteenth.replace('Chi può trasformare', 'Chi deve trasformare', 1), 1)),
            ('authors', italian.replace(fourteenth, fourteenth.replace('Cesare Beccaria', 'Beccaria', 1), 1)),
            ('reading link', italian.replace(fourteenth, fourteenth.replace('/cerchi/triadi/legge-colpa-punizione/', '/cerchi/triadi/missing/', 1), 1)),
            ('guide link', italian.replace(fourteenth, fourteenth.replace('/cerchi/guide/' + GUIDES14[0] + '/', '/cerchi/guide/missing/', 1), 1)),
            ('metadata count', italian.replace('Le quattordici triadi', 'Le tredici triadi', 1)),
            ('historical order', italian.replace(entries[0], '__FIRST__', 1).replace(entries[1], entries[0], 1).replace('__FIRST__', entries[1], 1)),
        ]
        schema_node = next(n for n in v.Tree(italian).root.find('script') if n.attrs.get('type') == 'application/ld+json')
        schema_text = v.content(schema_node)
        for label, mutate in [
            ('schema guide missing', lambda parts: parts[:-1]),
            ('schema guide duplicate', lambda parts: parts[:-1] + [parts[-2]]),
            ('schema guides reordered', lambda parts: parts[:-3] + list(reversed(parts[-3:]))),
            ('schema reading instead of guide', lambda parts: parts[:-1] + [{'@type': 'Article', 'name': 'Triade 14', 'url': TRIAD14_URL}]),
            ('schema extra reading', lambda parts: parts + [{'@type': 'Article', 'name': 'Triade 14', 'url': TRIAD14_URL}]),
        ]:
            schema = json.loads(schema_text)
            schema['hasPart'] = mutate(schema['hasPart'])
            italian14_mutations.append((label, italian.replace(schema_text, json.dumps(schema, ensure_ascii=False), 1)))
        for i, historical in enumerate(entries[:13], 1):
            italian14_mutations += [
                (f'historical {i} text', italian.replace(historical, historical.replace('</strong>', ' altered</strong>', 1), 1)),
                (f'historical {i} link', italian.replace(historical, historical.replace('href="', 'href="/missing', 1), 1)),
            ]
        for label, candidate in italian14_mutations:
            require(candidate != italian, 'Ineffective Triad 14 index regression: ' + label)
            try:
                verify_it(candidate)
            except (AssertionError, StopIteration):
                tests += 1
                print('PASS rejected: Triad 14 index ' + label)
            else:
                raise AssertionError('Invalid Triad 14 index mutation accepted: ' + label)
        reading = (ROOT / TRIAD14_PAGE).read_text()
        body = re.search(r'(<div class="reading-prose" data-source-body>)(.*?)(</div>)', reading, re.S)
        paragraphs = re.findall(r'<p\b.*?</p>', body[2], re.S)
        reading_mutations = [
            ('title', reading.replace(' Legge, colpa, punizione</h1>', ' Legge e punizione</h1>', 1)),
            ('question', reading.replace('Chi può trasformare un atto', 'Chi deve trasformare un atto', 1)),
            ('body question', reading.replace('<strong>Domanda di lettura:</strong> Chi può trasformare', '<strong>Domanda di lettura:</strong> Chi deve trasformare', 1)),
            ('heading', reading.replace('Le ferite che arrivano fino a noi</h2>', 'Le ferite di oggi</h2>', 1)),
            ('paragraph removed', reading.replace(paragraphs[0], '', 1)),
            ('paragraph added', reading.replace(paragraphs[0], paragraphs[0] + '<p>Additional interpretation.</p>', 1)),
            ('paragraph order', reading.replace(paragraphs[0], '__FIRST__', 1).replace(paragraphs[1], paragraphs[0], 1).replace('__FIRST__', paragraphs[1], 1)),
            ('closing', reading.replace('Il confine del potere si misura anche qui:', 'Il confine si misura qui:', 1)),
            ('literal text', reading.replace('Sul corpo di Polinice', 'Sul corpo di un uomo', 1)),
            ('emphasis removed', reading.replace('<strong>Sofocle · Michel Foucault · Cesare Beccaria</strong>', 'Sofocle · Michel Foucault · Cesare Beccaria', 1)),
            ('essay link', reading.replace('/saggi/saggio-3-governi-senza-firma.html', '/saggi/missing.html', 1)),
            ('guide link', reading.replace('https://alessandro-gentili.it/cerchi/guide/' + GUIDES14[0] + '/', 'https://alessandro-gentili.it/cerchi/guide/missing/', 1)),
            ('cover', reading.replace('src="/assets/img/cerchi/cerchi-guida-40', 'src="/assets/img/cerchi/missing-40', 1)),
            ('alt', reading.replace('alt="', 'alt="altered ', 1)),
            ('unapproved extra source', reading.replace(paragraphs[-1], paragraphs[-1] + '<p><a href="https://example.org/">New source</a></p>', 1)),
            ('unmarked extra text', reading.replace('</article>', '<p>Additional interpretation.</p></article>', 1)),
            ('English alternate', reading.replace('</head>', '<link rel="alternate" hreflang="en" href="https://alessandro-gentili.it/en/cerchi/triads/law/">\n</head>', 1)),
            ('canonical', reading.replace('rel="canonical" href="' + TRIAD14_URL, 'rel="canonical" href="https://example.org/', 1)),
            ('contents target', reading.replace('href="#le-ferite-che-arrivano-fino-a-noi"', 'href="#missing"', 1)),
        ]
        for label, candidate in reading_mutations:
            require(candidate != reading, 'Ineffective Triad 14 reading regression: ' + label)
            try:
                verify_triad14(candidate)
            except (AssertionError, StopIteration):
                tests += 1
                print('PASS rejected: Triad 14 reading ' + label)
            else:
                raise AssertionError('Invalid Triad 14 reading mutation accepted: ' + label)
        verify_triad14(reading)
        verify_it(italian)
        print('PASS accepted: approved complete Italian Triad 14, exact 42-guide schema, fourteen original editorial comparisons; English now fourteen')

        en14 = sections(markup)[13]
        en14_entry = index(markup)[13]
        en_mutations = [
            ('missing XIV', markup.replace(en14, '', 1)),
            ('duplicate XIV', markup.replace(en14, en14 + en14, 1)),
            ('XIV anchor', markup.replace('id="triad-14"', 'id="missing"', 1)),
            ('XIV question', markup.replace(en14, en14.replace('Who gets to decide', 'Who may decide', 1), 1)),
            ('XIV guide', markup.replace(en14, en14.replace('/en/cerchi/guides/' + GUIDES14_EN[0] + '/', '/en/cerchi/guides/missing/', 1), 1)),
            ('XIV cover', markup.replace(en14, en14.replace('src="', 'src="/missing', 1), 1)),
            ('XIV index missing', markup.replace(en14_entry, '', 1)),
            ('XIV index target', markup.replace('href="#triad-14"', 'href="#missing"', 1)),
            ('historical order', markup.replace(sections(markup)[0], '__FIRST__', 1).replace(sections(markup)[1], sections(markup)[0], 1).replace('__FIRST__', sections(markup)[1], 1)),
        ]
        for i, historical in enumerate(sections(markup)[:13], 1):
            en_mutations += [
                (f'historical {i} text', markup.replace(historical, historical.replace('</h2>', ' altered</h2>', 1), 1)),
                (f'historical {i} link', markup.replace(historical, historical.replace('href="', 'href="/missing', 1), 1)),
                (f'historical {i} index', markup.replace(index(markup)[i-1], index(markup)[i-1].replace('href="', 'href="/missing', 1), 1)),
            ]
        raw_schema = v.content(next(n for n in v.Tree(markup).root.find('script') if n.attrs.get('type') == 'application/ld+json'))
        for label, transform in [
            ('schema missing', lambda p: p[:-1]),
            ('schema duplicate', lambda p: p[:-1] + [p[-2]]),
            ('schema reordered', lambda p: p[:-3] + list(reversed(p[-3:]))),
            ('schema extra reading', lambda p: p + [{'@type': 'Article', 'url': TRIAD14_EN_URL}]),
        ]:
            schema = json.loads(raw_schema)
            schema['hasPart'] = transform(schema['hasPart'])
            en_mutations.append((label, markup.replace(raw_schema, json.dumps(schema, ensure_ascii=False), 1)))
        for label, candidate in en_mutations:
            require(candidate != markup, 'Ineffective bilingual index regression: ' + label)
            try:
                verify(candidate, before, blocks)
            except (AssertionError, StopIteration):
                tests += 1
            else:
                raise AssertionError('Invalid bilingual index mutation accepted: ' + label)
        en_reading = (ROOT / TRIAD14_EN_PAGE).read_text()
        prose = re.search(r'<div class="reading-prose" data-source-body>(.*?)</div>', en_reading, re.S)[1]
        paras = re.findall(r'<p\b.*?</p>', prose, re.S)
        en_reading_mutations = [
            ('literal text', en_reading.replace('A handful of earth', 'A handful of dust', 1)),
            ('paragraph removed', en_reading.replace(paras[0], '', 1)),
            ('paragraph added', en_reading.replace(paras[0], paras[0] + '<p>New interpretation.</p>', 1)),
            ('paragraph order', en_reading.replace(paras[0], '__FIRST__', 1).replace(paras[1], paras[0], 1).replace('__FIRST__', paras[1], 1)),
            ('heading', en_reading.replace('Wounds in the Present</h2>', 'Wounds Today</h2>', 1)),
            ('body question', en_reading.replace('</strong> Who gets to decide', '</strong> Who may decide', 1)),
            ('emphasis', en_reading.replace('<em>Oedipus the King</em>', 'Oedipus the King', 1)),
            ('Italian original label', en_reading.replace('Italian original)', 'English original)', 1)),
            ('Foucault distinction', en_reading.replace('Foucault was already an explicit interlocutor', 'Foucault was not an explicit interlocutor', 1)),
            ('essay destination', en_reading.replace('/saggi/saggio-3-governi-senza-firma.html', '/en/essays/missing/', 1)),
            ('closing', en_reading.replace('have that reason heard.', 'have that reason recorded.', 1)),
            ('reciprocal hreflang', en_reading.replace('hreflang="it" href="' + TRIAD14_URL, 'hreflang="it" href="https://example.org/', 1)),
            ('static edition link', en_reading.replace('href="/cerchi/triadi/legge-colpa-punizione/" lang="it"', 'href="/missing/" lang="it"', 1)),
        ]
        for label, candidate in en_reading_mutations:
            require(candidate != en_reading, 'Ineffective English reading regression: ' + label)
            try:
                verify_triad14(candidate, 'en')
            except (AssertionError, StopIteration):
                tests += 1
            else:
                raise AssertionError('Invalid English reading mutation accepted: ' + label)
        verify_triad14(en_reading, 'en')
        print('PASS accepted: exact approved EN master, intact Italian article, fourteen native EN sections/entries, exact 42-guide schema per language and reciprocal static editions')
        carson = (ROOT / 'cerchi/guide/rachel-carson-la-vita-dopo-l-intervento/index.html').read_text()
        preserve_carson_markup(carson)
        for label, candidate in [
            ('table text changed', carson.replace('Racconta l&#x27;ambiente', 'Riscrive l&#x27;ambiente', 1)),
            ('responsive label changed', carson.replace('data-label="Opera"', 'data-label="Wrong label"', 1)),
            ('stylesheet missing', carson.replace('/assets/cerchi-guide-38-carson-it.css', '/assets/missing.css', 1)),
        ]:
            require(candidate != carson, 'Ineffective Carson mutation: ' + label)
            try:
                preserve_carson_markup(candidate)
            except AssertionError:
                tests += 1
            else:
                raise AssertionError('Invalid Carson mutation accepted: ' + label)
        verify(markup, before, blocks)
    xv_tests = test_triad15(xv_indices, triad17_catalogs) if self_test else 0
    print(f'PASS Triad XV: both exact preimages, 15/45 per language, approved readings and covers, six intact guides; {xv_tests} rejected mutations.')
    print(f'PASS: frozen SHA, title/question/seven paragraphs, fourteen English native anchors, frozen twelve IT/EN triads, approved bilingual Triad 13, approved bilingual Triad 14, original covers and exact 42 guide links per language; {tests} rejection regressions and intact positive fixtures.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    check(args.source, args.self_test)
