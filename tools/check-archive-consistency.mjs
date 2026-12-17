import { access, readFile, readdir } from 'node:fs/promises';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../', import.meta.url));
const baseUrl = 'https://alessandro-gentili.it/';

const assert = (condition, message) => {
  if (!condition) {
    throw new Error(message);
  }
};

const readText = (path) => readFile(join(root, path), 'utf8');

const publicUrlForFile = (path) => {
  if (path.endsWith('/index.html')) {
    return baseUrl + path.slice(0, -'index.html'.length);
  }
  return baseUrl + path;
};

const collectHtml = async (dir) => {
  const output = [];
  const walk = async (relative) => {
    const entries = await readdir(join(root, relative), { withFileTypes: true });
    for (const entry of entries) {
      const path = `${relative}/${entry.name}`;
      if (entry.isDirectory()) {
        await walk(path);
      } else if (entry.isFile() && entry.name.endsWith('.html')) {
        output.push(path);
      }
    }
  };
  await walk(dir);
  return output.sort();
};

const archive = await readText('archivio.html');
const sitemap = await readText('sitemap.xml');
const script = await readText('assets/script.js');

const sitemapUrls = new Set(
  [...sitemap.matchAll(/<loc>(https:\/\/alessandro-gentili\.it\/[^<]*)<\/loc>/g)]
    .map((match) => match[1])
);

const archiveHrefs = [...archive.matchAll(/href="([^"]+)"/g)].map((match) => match[1]);
const archiveLocalHrefs = archiveHrefs
  .filter((href) => !/^(?:https?:|mailto:|tel:|#)/.test(href))
  .map((href) => href.split('#')[0].split('?')[0]);

// The general archive exposes the editorial hubs and professional gateways;
// the Cerchi hub indexes the individual English guides (checked by i18n).
const internationalEntries = [...archive.matchAll(/<article\b[^>]*data-category="international"[^>]*>([\s\S]*?)<\/article>/g)]
  .map(match => match[1]).join('\n');
for (const path of ['en/', 'en/cerchi/', 'en/cerchi/triads/', 'en/themes/', 'en/positioning/', 'en/method/', 'en/system/']) {
  assert(internationalEntries.includes(`href="${path}"`), `International archive missing static entry: ${path}`);
  assert(sitemapUrls.has(baseUrl + path), `International archive target missing from sitemap: ${path}`);
}

const numbersByRoute = JSON.parse(await readText('tools/essay-numbers-by-route.json'));
const saggiPages = (await collectHtml('saggi'))
  .filter((path) => /saggio-\d+/.test(path) || Object.hasOwn(numbersByRoute, publicUrlForFile(path).slice(baseUrl.length)));
const portfolioProjects = (await collectHtml('portfolio'))
  .filter((path) => /portfolio\/[^/]+\/index\.html$/.test(path));

for (const page of [...saggiPages, ...portfolioProjects]) {
  const url = publicUrlForFile(page);
  const relativeUrl = url.slice(baseUrl.length);
  assert(sitemapUrls.has(url), `Public content missing from sitemap: ${url}`);
  assert(
    archiveHrefs.some((href) => href === relativeUrl),
    `Public content missing from archive: ${relativeUrl}`
  );
}

const expectedEssays = saggiPages.map((path) => {
  const route = publicUrlForFile(path).slice(baseUrl.length);
  const number = numbersByRoute[route] ?? Number(path.match(/saggio-(\d+)/)?.[1]);
  return { number, route };
}).sort((first, second) => second.number - first.number);
for (const route of Object.keys(numbersByRoute)) {
  assert(expectedEssays.some((essay) => essay.route === route), `Numbered essay page missing: ${route}`);
}
assert(new Set(expectedEssays.map(({ number }) => number)).size === expectedEssays.length, 'Duplicate published essay number');
const numberedEntries = [...archive.matchAll(/<article\b[^>]*data-essay-number="(\d+)"[^>]*>[\s\S]*?<\/article>/g)];
assert([...archive.matchAll(/data-essay-number="(\d+)"/g)].length === numberedEntries.length,
  'Every archive essay number must belong to one numbered article');
assert(numberedEntries.length === expectedEssays.length, 'Wrong number of numbered essay entries in archive');
numberedEntries.forEach(([entry, number], index) => {
  const expected = expectedEssays[index];
  const heading = entry.match(/<h3><span class="entry-number" aria-label="Saggio (\d+)">(\d+)<\/span> <a href="([^"]+)"/);
  assert(Number(number) === expected.number && heading?.[1] === number
    && heading[2] === number && heading[3] === expected.route,
  `Wrong archive essay at position ${index + 1}: expected Saggio ${expected.number} → ${expected.route}`);
});
assert(
  archive.includes('href="portfolio/le-figure-di-pinocchio/"'),
  'Pinocchio portfolio is missing from archive'
);
assert(
  archive.includes('href="portfolio/un-paese-dentro-la-storia/"'),
  'Un paese dentro la storia is missing from archive'
);
assert(
  !archive.includes('g-69264b3869ac81918a0d3ff4a1754d98'),
  'Archive still contains the obsolete Scaffale Strategico GPT URL'
);

assert(
  !script.includes('saggio-15-il-mondo-senza-apprendisti') &&
  !script.includes('saggio-16-la-pace-senza-forma'),
  'script.js still contains obsolete dynamic publication injections for Saggio 15/16'
);

const filters = new Set(
  [...archive.matchAll(/data-filter="([^"]+)"/g)].map((match) => match[1])
);
const categories = new Set(
  [...archive.matchAll(/data-archive-item[^>]*data-category="([^"]+)"/g)]
    .map((match) => match[1])
);
for (const category of categories) {
  assert(filters.has(category), `Archive category has no filter button: ${category}`);
}
for (const filter of filters) {
  if (filter !== 'all') {
    assert(categories.has(filter), `Archive filter has no items: ${filter}`);
  }
}

for (const href of new Set(archiveLocalHrefs)) {
  if (!href) continue;
  const filesystemPath = href.endsWith('/') ? `${href}index.html` : href;
  try {
    await access(join(root, filesystemPath));
  } catch {
    throw new Error(`Broken local archive link: ${href}`);
  }
}

console.log(
  `Archive consistency checks passed: ${saggiPages.length} essay pages, ${portfolioProjects.length} portfolio projects, ${categories.size} categories.`
);
