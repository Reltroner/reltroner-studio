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
  assert.equal((await render(`# ${title}`)).data.articleHeadings[0].id, 'reltronland-a-rebellious-sovereign-state');
  const unaffected = await getCollectionEntry('factions', 'depcutland');
  assert.ok(unaffected);
  assert.equal(unaffected.headings.some((heading) => heading.id === 'depcutland-archival-sovereignty-of-asthortera'), true);
});
