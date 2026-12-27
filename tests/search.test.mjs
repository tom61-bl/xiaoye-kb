import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.resolve(__dirname, '..');

const searchEngine = require(path.join(REPO, 'assets', 'search-engine.js'));
const catalog = JSON.parse(fs.readFileSync(path.join(REPO, 'web_data', 'catalog.json'), 'utf8'));
const index = searchEngine.buildSearchIndex(catalog.articles, catalog.products);

function makeState(overrides = {}) {
  return {
    q: '',
    cat: '',
    scene: '',
    album: '',
    subType: '',
    onlyRep: false,
    sort: 'relevance',
    priceRange: '',
    ...overrides
  };
}

test('search relevance: pillow query expands synonyms and excludes false positives', () => {
  const res = searchEngine.runSearch(index, makeState({ q: '枕头' }));
  assert.ok(res.products.length >= 5, `expected >=5 pillow hits, got ${res.products.length}`);
  assert.ok(
    res.products.every(p => !p.name.includes('榴莲') && !p.name.includes('神枕丹')),
    'excluded terms leaked into pillow search results'
  );
  assert.ok(
    res.products.slice(0, 3).some(p => /枕/.test(p.name) || /枕/.test(p.sub_type || '')),
    'top results should directly match pillow items'
  );
});

test('semantic alias expansion: category and scene queries', () => {
  const bedding = searchEngine.runSearch(index, makeState({ q: '床上用品' }));
  assert.ok(bedding.parsed.matchedCats.includes('床品家纺'));
  assert.ok(bedding.products.length >= 20);

  const parents = searchEngine.runSearch(index, makeState({ q: '送家长' }));
  assert.ok(parents.parsed.matchedScenes.includes('送长辈/家长'));
  assert.ok(parents.products.length >= 20);
  assert.ok(parents.articles.length >= 5);
});

test('filters: priceRange, onlyRep, category, scene, and price sorting', () => {
  const cheap = searchEngine.runSearch(index, makeState({ priceRange: '0-50', sort: 'price_asc' }));
  assert.ok(cheap.products.length > 0);
  assert.ok(cheap.products.every(p => p.min_price != null && p.min_price <= 50));
  for (let i = 1; i < cheap.products.length; i++) {
    assert.ok(cheap.products[i].min_price >= cheap.products[i - 1].min_price);
  }

  const rep = searchEngine.runSearch(index, makeState({ onlyRep: true, sort: 'rep' }));
  assert.ok(rep.products.length >= 100);
  assert.ok(rep.products.every(p => (p.rec_count || 1) >= 2));
  assert.ok(rep.products[0].rec_count >= rep.products[rep.products.length - 1].rec_count);

  const scoped = searchEngine.runSearch(index, makeState({ cat: '食品饮料', scene: '百元性价比' }));
  assert.ok(scoped.products.length > 0);
  assert.ok(scoped.products.every(p => p.tags.includes('食品饮料') && p.scenes.includes('百元性价比')));
});

test('performance guardrail: 10-query benchmark averages under 5ms per query', () => {
  const queries = ['枕头', '床上用品', '送家长', '送闺蜜', '打工人', '睡眠', '出行', '百元礼物', '防晒 户外', '水杯 保温'];
  // Warmup
  for (const q of queries) searchEngine.runSearch(index, makeState({ q }));

  const iters = 50;
  const t0 = performance.now();
  let totalHits = 0;
  for (let i = 0; i < iters; i++) {
    for (const q of queries) {
      const r = searchEngine.runSearch(index, makeState({ q }));
      totalHits += r.products.length;
    }
  }
  const avgMs = (performance.now() - t0) / (iters * queries.length);
  console.log(`Optimized search benchmark: avg ${avgMs.toFixed(3)} ms/query across ${iters * queries.length} runs (totalHits=${totalHits})`);
  assert.ok(avgMs < 5.0, `Search latency regression: ${avgMs.toFixed(3)} ms/query (budget: < 5.0 ms)`);
});
