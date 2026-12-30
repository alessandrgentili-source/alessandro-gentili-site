"""Dependency-free public HTML contract/link checks. Never modifies the site."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
import json
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
BASE = 'https://alessandro-gentili.it/'
MANIFESTO = 'assets/docs/manifesto-il-circolo-aps.pdf'
MANIFESTO_ALIAS = 'assets/docs/manifesto-il-circolo-ap.pdf'
MANIFESTO_ALIAS_NAME = Path(MANIFESTO_ALIAS).name
PRESENTATION = 'en/system/the-separation-of-cognitive-powers/'
VIEWERS = {PRESENTATION + 'index.html': 'en', PRESENTATION + 'it.html': 'it'}
MATERIALS = {PRESENTATION + file for file in (
    'reading.html', 'preview.html', 'worksheet.html',
    'lettura.html', 'anteprima.html', 'scheda.html',
)}
EXPERIMENT = 'en/system/reidentification/'
EXPERIMENT_PAGES = {EXPERIMENT + 'index.html': 'en', EXPERIMENT + 'it.html': 'it'}
SCENES = tuple(str(number) for number in range(1, 9))


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.tags, self.ids, self.blocks = [], [], []
        self.json_open = False
        self.buffer = ''
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs, self.getpos()[0]))
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag == 'script' and attrs.get('type') == 'application/ld+json':
            self.json_open, self.buffer = True, ''

    def handle_data(self, data):
        if self.json_open:
            self.buffer += data

    def handle_endtag(self, tag):
        if tag == 'script' and self.json_open:
            self.blocks.append(self.buffer)
            self.json_open = False


def public_url(path):
    return BASE + ('' if path == 'index.html' else path.removesuffix('index.html') if path.endswith('/index.html') else path)


def is_noindex(page):
    return any(t == 'meta' and a.get('name') == 'robots' and 'noindex' in a.get('content', '') for t, a, _ in page.tags)


def check_viewer(path, page, require):
    language = VIEWERS[path]
    en_url, it_url = map(public_url, VIEWERS)
    expected_alternates = {'en': en_url, 'it': it_url, 'x-default': en_url}
    tags = page.tags

    def attrs(tag):
        return [a for t, a, _ in tags if t == tag]

    require(any(a.get('lang') == language for a in attrs('html')), 'incorrect viewer language')
    require(any(a.get('id') == 'stage' and a.get('aria-label') for a in attrs('main')), 'missing labelled stage')
    scenes = [a for a in attrs('section') if 'scene' in a.get('class', '').split()]
    require([a.get('id') for a in scenes] == [f'scena-{n}' for n in SCENES], 'expected eight ordered scenes')
    require(all(a.get('aria-labelledby') in page.ids for a in scenes), 'scene heading missing')
    require(any(a.get('id') == 'controls' and a.get('aria-label') for a in attrs('nav')), 'missing labelled scene navigation')
    buttons = {a.get('id') for a in attrs('button')}
    require({'prev', 'next', 'scene-menu', 'evidence', 'static', 'fullscreen', 'help', 'close-dialog'} <= buttons,
            'missing viewer controls')
    require(any(a.get('id') == 'detail' and a.get('aria-labelledby') in page.ids for a in attrs('dialog')),
            'missing labelled viewer dialog')
    scripts = [a for a in attrs('script') if 'src' in a]
    require([a['src'] for a in scripts] == ['triads.js', f'content-{language}.js', 'viewer.js']
            and all('defer' in a for a in scripts), 'missing or misordered deferred viewer scripts')

    other_file = 'it.html' if language == 'en' else 'index.html'
    other_language = 'it' if language == 'en' else 'en'
    require(any(a.get('id') == 'alternate-language' and a.get('href') == other_file
                and a.get('hreflang') == other_language for a in attrs('a')), 'missing relative language switch')
    reading_file = 'reading.html' if language == 'en' else 'lettura.html'
    require(attrs('noscript') and any(a.get('href') == reading_file for a in attrs('a')),
            'missing accessible reading fallback')

    url = public_url(path)
    links = attrs('link')
    require([a.get('href') for a in links if a.get('rel') == 'canonical'] == [url], 'incorrect viewer canonical')
    require([a.get('href') for a in links if a.get('rel') == 'stylesheet'] == ['style.css', 'web.css'],
            'missing or misordered viewer stylesheets')
    alternates = [(a.get('hreflang'), a.get('href')) for a in links if a.get('rel') == 'alternate']
    require(len(alternates) == len(expected_alternates) and dict(alternates) == expected_alternates,
            'expected reciprocal hreflang with English default')
    meta = {a.get('name') or a.get('property'): a.get('content') for a in attrs('meta')}
    require(all(meta.get(key) for key in (
        'description', 'og:type', 'og:title', 'og:description', 'og:image:alt', 'og:locale',
        'og:locale:alternate', 'twitter:card', 'twitter:title', 'twitter:description', 'twitter:image:alt',
    )), 'missing viewer metadata')
    image = meta.get('og:image') or ''
    require(meta.get('og:url') == url and image == meta.get('twitter:image')
            and image.startswith(BASE + PRESENTATION + 'assets/')
            and (ROOT / urlsplit(image).path.lstrip('/')).is_file(), 'incorrect social URL or image')
    try:
        work, = map(json.loads, page.blocks)
    except ValueError:
        work = None
    relation = 'translationOfWork' if language == 'en' else 'workTranslation'
    require(isinstance(work, dict) and work.get('@context') == 'https://schema.org'
            and work.get('@type') == 'CreativeWork'
            and work.get('url') == url and work.get('@id') == url + '#presentation'
            and work.get('inLanguage') == language and work.get('image') == image
            and work.get(relation) == {'@id': expected_alternates[other_language] + '#presentation'}
            and work.get('author') == {'@type': 'Person', 'name': 'Alessandro Gentili'},
            'incorrect viewer CreativeWork')


def schema_nodes(value):
    if isinstance(value, list):
        for item in value:
            yield from schema_nodes(item)
    elif isinstance(value, dict):
        yield value
        if '@graph' in value:
            yield from schema_nodes(value['@graph'])


def check_discovery(path, page, require):
    """Check the public edition only. Print variants and previews are separate."""
    url = public_url(path)
    meta = {a.get('name') or a.get('property'): a.get('content', '').strip()
            for t, a, _ in page.tags if t == 'meta'}
    canonical = [a.get('href') for t, a, _ in page.tags if t == 'link' and a.get('rel') == 'canonical']
    require(canonical == [url], 'expected one self canonical')
    require(sum(t == 'title' for t, _, _ in page.tags) == 1, 'expected one title')
    for key in ('description', 'og:title', 'og:description', 'og:type',
                'twitter:card', 'twitter:title', 'twitter:description'):
        require(meta.get(key), 'missing ' + key)
    require(meta.get('og:url') == url, 'incorrect og:url')
    for key in ('og:image', 'twitter:image'):
        image = meta.get(key, '')
        require(image.startswith(BASE) and (ROOT / unquote(urlsplit(image).path.lstrip('/'))).is_file(),
                'missing local ' + key)
    levels = [int(t[1]) for t, _, _ in page.tags if t in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6')]
    require(not any(b > a + 1 for a, b in zip(levels, levels[1:])), 'skipped heading level')
    require(page.blocks, 'missing JSON-LD')
    if '/guide/' in path or '/guides/' in path:
        try:
            nodes = list(schema_nodes([json.loads(block) for block in page.blocks]))
        except ValueError:
            return  # Syntax errors are reported by check().
        articles = [n for n in nodes if n.get('@type') == 'Article']
        require(len(articles) == 1, 'expected one Article')
        require(any(n.get('@type') == 'BreadcrumbList' for n in nodes), 'missing BreadcrumbList')
        for article in articles:
            author = article.get('author')
            require(isinstance(author, dict) and author.get('@type') == 'Person'
                    and author.get('name') == 'Alessandro Gentili', 'incorrect guide author')
            image = article.get('image')
            if isinstance(image, dict):
                image = image.get('url')
            require(image == meta.get('og:image'), 'incorrect guide Article.image')


def check_manifesto_files(official, alias):
    # Compare the two current files, so an approved update can replace both together.
    errors = []
    for path, data in ((MANIFESTO, official), (MANIFESTO_ALIAS, alias)):
        if data is None:
            errors.append(f'Missing Manifesto PDF: {path}')
        elif not data.startswith(b'%PDF-'):
            errors.append(f'Invalid Manifesto PDF header: {path}')
    if not errors and official != alias:
        errors.append(f'Manifesto PDFs differ: {MANIFESTO_ALIAS} must match {MANIFESTO}')
    return errors


def has_manifesto_alias(base, value):
    # JSON-LD can embed URLs inside a graph or a nested MediaObject.
    if isinstance(value, dict):
        return any(has_manifesto_alias(base, item) for item in value.values())
    if isinstance(value, list):
        return any(has_manifesto_alias(base, item) for item in value)
    if not isinstance(value, str) or MANIFESTO_ALIAS_NAME not in unquote(value):
        return False
    url = urlsplit(urljoin(base, value.strip()))
    return (url.scheme in ('http', 'https')
            and url.hostname in ('alessandro-gentili.it', 'www.alessandro-gentili.it')
            and unquote(url.path).lstrip('/') == MANIFESTO_ALIAS)


def check_manifesto_links(path, page):
    errors = []
    base = public_url(path)
    for _, attrs, line in page.tags:
        for key in ('href', 'src', 'data', 'content'):
            if has_manifesto_alias(base, attrs.get(key)):
                errors.append(f'{path}:{line}: historical Manifesto alias in {key}, use /{MANIFESTO}')
    return errors


def check_inventory(pages, locations):
    public = {public_url(path): page for path, page in pages.items() if not is_noindex(page)}
    errors = []
    if len(locations) != len(set(locations)):
        errors.append('Duplicate sitemap location')
    for url in set(locations) - public.keys():
        if has_manifesto_alias(BASE, url):
            errors.append('Historical Manifesto alias in sitemap: ' + url)
        else:
            errors.append('Noncanonical or excluded sitemap entry: ' + url)
    seen, pending = set(), [BASE]
    while pending:
        url = pending.pop()
        if url in seen or url not in public:
            continue
        seen.add(url)
        for tag, attrs, _ in public[url].tags:
            if tag == 'a' and attrs.get('href'):
                target = urlsplit(urljoin(url, attrs['href']))
                pending.append(target._replace(query='', fragment='').geturl())
    for url in public.keys() - seen:
        errors.append('No static path from Home: ' + url)
    for link in re.findall(r'https://alessandro-gentili[.]it/[^\s]*', (ROOT / 'llms.txt').read_text()):
        url, _, anchor = link.rstrip('.,)').partition('#')
        if url not in public or (anchor and unquote(anchor) not in public[url].ids):
            errors.append('Unknown llms.txt destination: ' + link)
    return errors


def check(pages, exceptions):
    errors = []
    references = 0
    for path, page in pages.items():
        errors.extend(check_manifesto_links(path, page))
        tags = page.tags
        def require(ok, reason):
            if not ok:
                errors.append(f'{path}: {reason}')
        noindex = is_noindex(page)
        if path in MATERIALS:
            require(noindex, 'presentation material must be noindex')
        elif path in VIEWERS or path in EXPERIMENT_PAGES:
            require(not noindex, 'viewer must be indexable')
        elif noindex:
            continue
        if not noindex:
            check_discovery(path, page, require)
        require(sum(t == 'h1' for t, _, _ in tags) == 1, 'expected one H1')
        require(sum(t == 'main' for t, _, _ in tags) == 1, 'expected one main landmark')
        require(len(page.ids) == len(set(page.ids)), 'duplicate IDs')
        if path in VIEWERS:
            check_viewer(path, page, require)
        elif path in EXPERIMENT_PAGES:
            language = EXPERIMENT_PAGES[path]
            require(any(t == 'html' and a.get('lang') == language for t, a, _ in tags), 'incorrect experiment language')
            require([a.get('id') for t, a, _ in tags if t == 'section'] == ['s1', 's2', 's3', 's4'],
                    'expected four experiment sections')
            links = [a for t, a, _ in tags if t == 'a']
            require(any(a.get('href') == '/en/system/' for a in links), 'missing return to System')
            alternate = 'it.html' if language == 'en' else './'
            require(any(a.get('href') == alternate for a in links), 'missing experiment language switch')
            require(any(a.get('id') == 'answer' and 'hidden' in a for _, a, _ in tags), 'quiz answer must start hidden')
            require(any(t == 'footer' for t, _, _ in tags), 'missing author credit footer')
        elif path not in MATERIALS:
            require(any(t == 'nav' and 'primary-nav' in a.get('class', '').split() for t, a, _ in tags), 'missing primary navigation')
            missing = []
            if not any(t == 'footer' for t, _, _ in tags):
                missing.append('footer')
            scripts = [a.get('src', '') for t, a, _ in tags if t == 'script' and a.get('src')]
            if not any(urljoin(public_url(path), src) == BASE + 'assets/script.js' for src in scripts):
                missing.append('script')
            require(set(missing) == set(exceptions.get(path, [])), f'common components {missing}; admitted historical omissions {exceptions.get(path, [])}')
        if '/guide/' in path or '/guides/' in path:
            require(any(t == 'nav' and 'guide-toc' in a.get('class', '').split() for t, a, _ in tags), 'missing guide TOC')
        for block in page.blocks:
            try:
                require(not has_manifesto_alias(public_url(path), json.loads(block)),
                        f'historical Manifesto alias in JSON-LD, use /{MANIFESTO}')
            except ValueError as error:
                errors.append(f'{path}: invalid JSON-LD: {error}')
        for tag, attrs, line in tags:
            attribute = 'href' if tag in ('a', 'link') else 'src' if tag in ('img', 'script', 'source') else None
            value = attrs.get(attribute, '')
            if not value or value.startswith(('mailto:', 'tel:', 'data:', 'javascript:')):
                continue
            url = urlsplit(urljoin(public_url(path), value))
            if url.netloc != 'alessandro-gentili.it':
                continue
            references += 1
            target = unquote(url.path).lstrip('/') or 'index.html'
            if (ROOT / target).is_dir():
                target = target.rstrip('/') + '/index.html'
            require((ROOT / target).is_file(), f'line {line}: missing local target {value}')
            if url.fragment and target in pages:
                fragment = unquote(url.fragment)
                # The standalone viewer interprets numeric scene fragments in viewer.js.
                viewer_scene = path in MATERIALS and target in VIEWERS and fragment in SCENES
                if viewer_scene:
                    fragment = f'scena-{fragment}'
                require(fragment in pages[target].ids, f'line {line}: missing fragment {value}')
    for path in exceptions:
        if exceptions[path] != ['footer']:
            errors.append(f'{path}: only documented historical footer omissions are admitted')
        if path not in pages:
            errors.append(f'Stale legacy exception: {path}')
    return errors, references


def main():
    pages = {}
    # Public inventory comes from the sitemap; also discover omitted public HTML.
    for p in ROOT.rglob('*.html'):
        path = p.relative_to(ROOT).as_posix()
        if any(part.startswith('.') for part in p.relative_to(ROOT).parts) or path.startswith(('prototipi/', 'node_modules/')) or path == 'pinterest-566e0.html':
            continue
        pages[path] = Page(p.read_text())
    exceptions = json.loads((ROOT / 'tools/site-hardening-legacy.json').read_text())
    errors, references = check(pages, exceptions)
    official, alias = ROOT / MANIFESTO, ROOT / MANIFESTO_ALIAS
    errors.extend(check_manifesto_files(official.read_bytes() if official.is_file() else None,
                                        alias.read_bytes() if alias.is_file() else None))
    locations = [node.text for node in ET.parse(ROOT / 'sitemap.xml').iter() if node.tag.endswith('}loc')]
    sitemap = set(locations)
    errors.extend(check_inventory(pages, locations))
    if exceptions:
        errors.append('Historical footer exceptions must remain empty')
    assert check_inventory(pages, locations + [BASE]), 'Duplicate URL escaped checks'
    assert check_inventory(pages, locations + [BASE + 'en.html']), 'Excluded URL escaped checks'
    for path, page in pages.items():
        if not is_noindex(page) and public_url(path) not in sitemap:
            errors.append(f'{path}: missing from public sitemap')
    for path in sorted(set(VIEWERS) | MATERIALS):
        if path not in pages:
            errors.append(f'{path}: missing presentation document')
        if path in MATERIALS and public_url(path) in sitemap:
            errors.append(f'{path}: noindex presentation material in sitemap')
    template = (ROOT / '.github/templates/cerchi-guide-template.html').read_text()
    for component in ['site-header', 'primary-nav', '<footer', 'assets/script.js', 'assets/style.css', 'guide-toc']:
        if component not in template:
            errors.append(f'Guide template missing {component}')
    if errors:
        raise SystemExit('\n'.join(errors))
    # Exercise the historical alias without altering either live document.
    pdf = b'%PDF-1.7'
    assert not check_manifesto_files(pdf, pdf)
    for pair in ((None, pdf), (pdf, None), (pdf, b'%PDF-1.6'), (b'', b'')):
        assert check_manifesto_files(*pair), 'Manifesto file regression escaped checks'
    path = 'portfolio/il-circolo-aps/index.html'
    for ref in ('../../' + MANIFESTO_ALIAS, '/' + MANIFESTO_ALIAS + '#page=2',
                BASE + MANIFESTO_ALIAS + '?download=1', '/' + MANIFESTO_ALIAS.replace('.pdf', '%2Epdf')):
        assert check_manifesto_links(path, Page(f'<a href="{ref}">PDF</a>')), ref
    assert not check_manifesto_links(path, Page(f'<a href="/{MANIFESTO}">PDF</a>'))
    assert not check_manifesto_links(path, Page(f'<a href="https://example.org/{MANIFESTO_ALIAS}">PDF</a>'))
    assert check_manifesto_links(path, Page(f'<object data="/{MANIFESTO_ALIAS}"></object>'))
    assert has_manifesto_alias(BASE, {'@graph': [{'contentUrl': BASE + MANIFESTO_ALIAS}]})
    assert any('Manifesto alias in sitemap' in error
               for error in check_inventory(pages, locations + [BASE + MANIFESTO_ALIAS]))
    # Mutations are in memory: prove missing components and broken fragments fail.
    original = (ROOT / 'en/cerchi/guides/plato-ideas-truth-power/index.html').read_text()
    path = 'en/cerchi/guides/plato-ideas-truth-power/index.html'
    for mutated in [original.replace('<footer', '<div').replace('</footer>', '</div>'), original.replace('assets/script.js', 'assets/absent.js'), original.replace('href="#orientation"', 'href="#missing-section"')]:
        assert check({**pages, path: Page(mutated)}, exceptions)[0], 'Mutation escaped checks'
    # Keep explicit navigation and discovery mutations after retiring the legacy exceptions.
    path = 'cerchi/guide/marx-vita-opere-pensiero/index.html'
    original = (ROOT / path).read_text()
    for before, after in [('assets/script.js', 'assets/missing.js'), ('"author":', '"missingAuthor":'),
                          ('"image":', '"missingImage":'), ('og:image"', 'missing:image"'),
                          ('rel="canonical"', 'rel="missing"'), ('<h2>', '<h4>')]:
        assert before in original, 'Ineffective discovery mutation: ' + before
        mutated = Page(original.replace(before, after, 1))
        assert check({**pages, path: mutated}, exceptions)[0], 'Mutation escaped checks: ' + before
    path = PRESENTATION + 'index.html'
    original = (ROOT / path).read_text()
    for before, after in [
        ('id="controls"', 'id="missing-controls"'),
        ('id="scena-8"', 'id="missing-scene"'),
        ('src="viewer.js"', 'src="triads.js"'),
        ('hreflang="x-default"', 'hreflang="fr"'),
    ]:
        assert check({**pages, path: Page(original.replace(before, after))}, exceptions)[0], 'Viewer regression escaped checks'
    path = PRESENTATION + 'preview.html'
    original = (ROOT / path).read_text()
    for before, after in [('content="noindex"', 'content="index"'), ('index.html#8', 'index.html#9')]:
        assert check({**pages, path: Page(original.replace(before, after))}, exceptions)[0], 'Material regression escaped checks'
    print(f'Public-site checks passed: {len(pages)} HTML documents, {references} local references, JSON-LD and mutation checks. Admitted historical footer omissions: {len(exceptions)}.')


if __name__ == '__main__':
    main()
