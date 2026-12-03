import test from 'node:test';import assert from 'node:assert/strict';
import {remark} from 'remark';import gfm from 'remark-gfm';import html from 'remark-html';
import {articleMarkdownHtml, HeadingIdOverrideError} from '../lib/content/markdown-renderer.ts';
import {enforcePublicUrls,markdownHtmlOptions} from '../lib/security/markdown-rendering.ts';
const slugify=text=>text.normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-+|-+$/g,'')||'section';
async function render(source, options){return remark().use(gfm).use(enforcePublicUrls).use(articleMarkdownHtml,{slugify, ...options}).process(source);}

test('Markdown heading depth, inline formatting and outline levels stay in agreement',async()=>{
const file=await render('# ✏️ **One**\n\n## Two *italic*\n\n### Three `code`\n\n#### Four\n\nNormal paragraph.');
assert.deepEqual(file.data.articleHeadings.map(h=>h.level),[1,2,3,4]);
for(const [depth,id] of [[1,'one'],[2,'two-italic'],[3,'three-code'],[4,'four']])assert.match(String(file),new RegExp(`<h${depth} id="${id}" class="archive-heading">`));
assert.match(String(file),/<strong>One<\/strong>/);assert.match(String(file),/<em>italic<\/em>/);assert.match(String(file),/<code>code<\/code>/);assert.match(String(file),/<p>Normal paragraph\.<\/p>/);
});

test('repeated, accented and naturally suffixed titles get stable unique IDs',async()=>{
const source='# Réi & Co.\n\n## Réi & Co.\n\n### Réi & Co.-2\n\n#### Réi & Co.\n\n# ✨';
const a=await render(source),b=await render(source);
assert.deepEqual(a.data.articleHeadings,b.data.articleHeadings);
assert.deepEqual(a.data.articleHeadings.map(h=>h.id),['rei-co','rei-co-2','rei-co-2-2','rei-co-3','section']);
assert.equal(new Set(a.data.articleHeadings.map(h=>h.id)).size,5);
});

test('heading-like fenced/inline code stays literal and never enters the outline',async()=>{
const file=await render('# Actual\n\n`## Inline literal`\n\n```md\n# Fenced one\n## Fenced two\n### Fenced three\n#### Fenced four\n```');
assert.deepEqual(file.data.articleHeadings.map(h=>h.text),['Actual']);
assert.equal((String(file).match(/<h[1-4] /g)||[]).length,1);assert.match(String(file),/<code>## Inline literal<\/code>/);assert.match(String(file),/<pre><code/);
});

test('the existing public sanitizer and non-heading Markdown output are preserved',async()=>{
const source='<script>alert(1)</script>\n\n<img src="/images/graphicorespec.webp" onerror="alert(2)">\n\n[unsafe](javascript:alert%281%29)\n\n[safe](/items)\n\n> Quote\n\n- **Bold**\n- *Italic*\n\n| A | B |\n| - | - |\n| 1 | 2 |';
const file=await render(source);
assert.doesNotMatch(String(file),/<script|onerror=|javascript:/i);assert.match(String(file),/href="\/items"/);assert.match(String(file),/<blockquote>/);assert.match(String(file),/<table>/);
const previous=await remark().use(gfm).use(enforcePublicUrls).use(html,markdownHtmlOptions).process(source);
assert.equal(String(file),String(previous));
});

test('a stable heading ID preserves inline formatting and leaves other generated IDs intact', async () => {
  const source = '# Corrected **title**\n\n<div id="legacy-title">Authored content</div>\n\n## Corrected title\n\n## Another section';
  const baseline = await render(source);
  const file = await render(source, {
    title: 'Corrected title',
    headingIdOverride: { level: 1, text: 'Corrected title', id: 'legacy-title' },
  });
  assert.deepEqual(file.data.articleHeadings, [
    { id: 'legacy-title', text: 'Corrected title', level: 1 },
    ...baseline.data.articleHeadings.slice(1),
  ]);
  assert.match(String(file), /<h1 id="legacy-title" class="archive-heading">Corrected <strong>title<\/strong><\/h1>/);
  assert.equal((String(file).match(/id="legacy-title"/g) ?? []).length, 1);
  assert.equal(file.data.articleIntroduction.titleId, 'legacy-title');
  assert.doesNotMatch(file.data.articleIntroduction.bodyHtml, /id="legacy-title"/);
  assert.deepEqual(baseline.data.articleHeadings.map(({ id }) => id), ['corrected-title', 'corrected-title-2', 'another-section']);
});

test('invalid heading ID overrides fail for missing, ambiguous and conflicting targets', async () => {
  const options = { headingIdOverride: { level: 1, text: 'Corrected title', id: 'legacy-title' } };
  for (const [source, reason] of [
    ['## Corrected title', /found 0/],
    ['# Corrected title\n\n# Corrected title', /found 2/],
    ['# Corrected title\n\n## Legacy title', /conflicting heading ID override/],
  ]) {
    await assert.rejects(render(source, options), (error) => (
      error instanceof HeadingIdOverrideError && reason.test(error.message)
    ));
  }
  await assert.rejects(
    render('# Corrected title', { headingIdOverride: { ...options.headingIdOverride, id: 'bad id' } }),
    HeadingIdOverrideError,
  );
});

test('multiple overrides preserve heading formatting, levels and ordinary ID suffixes', async () => {
  const source = '# Corrected **title**\n\n## Corrected title\n\n### Independent section\n\n#### Independent section';
  const options = {
    headingIdOverride: [
      { level: 1, text: 'Corrected title', id: 'legacy-title' },
      { level: 2, text: 'Corrected title', id: 'legacy-subtitle' },
    ],
  };
  const file = await render(source, options);
  assert.deepEqual(file.data.articleHeadings, [
    { id: 'legacy-title', text: 'Corrected title', level: 1 },
    { id: 'legacy-subtitle', text: 'Corrected title', level: 2 },
    { id: 'independent-section', text: 'Independent section', level: 3 },
    { id: 'independent-section-2', text: 'Independent section', level: 4 },
  ]);
  assert.match(String(file), /<h1 id="legacy-title" class="archive-heading">Corrected <strong>title<\/strong><\/h1>/);
  assert.match(String(file), /<h2 id="legacy-subtitle" class="archive-heading">Corrected title<\/h2>/);
});

test('multiple overrides reject conflicting claims and invalid matches', async () => {
  const source = '# First section\n\n## Second section\n\n## Third section\n\n## Third section';
  const first = { level: 1, text: 'First section', id: 'legacy-first' };
  const second = { level: 2, text: 'Second section', id: 'legacy-second' };
  for (const [invalid, reason] of [
    [{ ...first, id: 'other-first' }, /Duplicate heading ID override target/],
    [{ ...second, id: first.id }, /Duplicate historical heading ID/],
    [{ ...second, id: 'third-section' }, /conflicting heading ID override/],
    [{ ...second, id: 'bad id' }, /Invalid or conflicting heading ID override/],
    [{ ...second, text: 'Missing section' }, /found 0/],
    [{ ...second, text: 'Third section' }, /found 2/],
  ]) {
    await assert.rejects(render(source, { headingIdOverride: [first, invalid] }), (error) => (
      error instanceof HeadingIdOverrideError && reason.test(error.message)
    ));
  }
});

test('the Colossus article retains both historical IDs from the former duplicate H1s', async () => {
  const { getCollectionEntry } = await import('../lib/utils/content.js');
  const article = await getCollectionEntry('technologies', 'astralis-colossus-stations');
  assert.ok(article);
  assert.equal(article.redirectTo, null);
  for (const [id, text] of [
    ['astralis-colossus-stations', '🏰 COLOSSUS STATIONS — OVERVIEW'],
    ['astralis-colossus-stations-2', '🏰 COLOSSUS STATIONS — FORTRESS ENGINEERING'],
  ]) {
    assert.deepEqual(article.headings.filter((heading) => heading.id === id), [{ id, text, level: 1 }]);
    assert.equal(article.introduction.bodyHtml.split('id="' + id + '"').length - 1, 1);
  }
  assert.doesNotMatch(article.contentHtml, />🏰 ASTRALIS COLOSSUS STATIONS<\/h1>/);
});

test('the published Reltronland article keeps its legacy fragment for the corrected title', async () => {
  const { getCollectionEntry } = await import('../lib/utils/content.js');
  const article = await getCollectionEntry('factions', 'reltronland');
  assert.ok(article);
  assert.equal(article.entry.slug, 'reltronland');
  assert.equal(article.entry.published, true);
  assert.equal(article.redirectTo, null);
  const id = 'reltronland-the-manifestation-of-astralis-pinnacle';
  const title = 'Reltronland — A Rebellious Sovereign State';
  assert.deepEqual(article.headings.filter((heading) => heading.id === id), [{ id, text: title, level: 1 }]);
  assert.equal((article.contentHtml.match(new RegExp(`id="${id}"`, 'g')) ?? []).length, 1);
  assert.equal(article.introduction.titleId, undefined);
  assert.equal((article.introduction.bodyHtml.match(new RegExp(`id="${id}"`, 'g')) ?? []).length, 1);
  assert.match(article.contentHtml, new RegExp(`<h1 id="${id}"[^>]*>${title}</h1>`));
  assert.doesNotMatch(article.contentHtml, />Reltronland — The Manifestation of Astralis Pinnacle<\/h[1-4]>/);
  const spendingId = 'illustrative-spending-tier-table-shares-not-yet-ratified-under-v6-5';
  const spendingTitle = 'Illustrative Spending-Tier Table — NCCM Ratified Under V6.5';
  assert.deepEqual(article.headings.filter((heading) => heading.id === spendingId), [{ id: spendingId, text: spendingTitle, level: 2 }]);
  assert.equal(article.introduction.bodyHtml.split(`id="${spendingId}"`).length - 1, 1);
  assert.match(article.introduction.bodyHtml, new RegExp(`<h2 id="${spendingId}"[^>]*>${spendingTitle}</h2>`));
  assert.doesNotMatch(article.contentHtml, />Illustrative Spending-Tier Table — Shares Not Yet Ratified Under V6\.5<\/h2>/);
  assert.equal((await render(`# ${title}`)).data.articleHeadings[0].id, 'reltronland-a-rebellious-sovereign-state');
  const unaffected = await getCollectionEntry('factions', 'depcutland');
  assert.ok(unaffected);
  assert.equal(unaffected.headings.some((heading) => heading.id === 'depcutland-archival-sovereignty-of-asthortera'), true);
});
