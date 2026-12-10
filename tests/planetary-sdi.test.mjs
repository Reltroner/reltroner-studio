import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import matter from 'gray-matter';

const root = new URL('../', import.meta.url);
const read = (path) => readFileSync(new URL(path, root), 'utf8');
const ledger = JSON.parse(read('data/asthortera/planetary-sdi.json'));

test('planetary SDI is scoped to the four profiled Central worlds', () => {
  assert.deepEqual(ledger.worlds.map(({ id, sdi }) => [id, sdi]), [
    ['asthortera', '0.947'], ['theartenra', '0.922'], ['cosmeilia', '0.915'], ['cistheta', '0.908'],
  ]);
  const galaxy = read(ledger.source_path);
  const rows = [...galaxy.matchAll(/^\| ([^|]+) \| Central \|[^\n]+\| (0\.\d{3}) \|\s*$/gm)];
  assert.deepEqual(rows.map(([, name, sdi]) => [name, sdi]), ledger.worlds.map(({ name, sdi }) => [name, sdi]));
  assert.match(galaxy, /four profiled Central worlds range from \*\*0\.908 to 0\.947\*\*/);
  assert.doesNotMatch(galaxy, /\b(?:0\.907|0\.898|0\.889)\b/);
  for (const world of ledger.worlds.filter(({ id }) => ['cistheta', 'cosmeilia'].includes(id))) {
    const identity = read(`content/statistics/${world.id}_identity.md`);
    assert.equal(matter(identity).data.published, true, world.id);
    assert.ok(identity.includes(`**SDI (Sentient Development Index):** \`${world.sdi} / 1.000\``));
  }
  const nccm = JSON.parse(read('data/asthortera/nccm-v6-active-cross-domain.json'));
  assert.equal(nccm.planet.sdi, Number(ledger.worlds[0].sdi));
  assert.equal(nccm.countries_14.find(({ name }) => name === 'Reltronland').sdi, 0.984);
});
