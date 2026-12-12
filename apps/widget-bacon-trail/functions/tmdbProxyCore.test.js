// Run: node --test (from apps/widget-bacon-trail/functions)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  parseRequest,
  upstreamUrl,
  shapeBody,
  createCache,
  createLimiter,
  handleProxy,
} from './tmdbProxyCore.js';

test('parseRequest accepts the two lookups the widget makes, with integer ids', () => {
  assert.deepEqual(parseRequest({ kind: 'person', id: '4724' }), { kind: 'person', id: 4724 });
  assert.deepEqual(parseRequest({ kind: 'movie', id: '550' }), { kind: 'movie', id: 550 });
});

test('parseRequest refuses anything else', () => {
  const bad = [
    {},
    { kind: 'person' },
    { kind: 'tv', id: '1' },
    { kind: 'search', id: '1' },
    { kind: 'person', id: '0' },
    { kind: 'person', id: '-3' },
    { kind: 'person', id: '1.5' },
    { kind: 'person', id: '12abc' },
    { kind: 'person', id: '4724/../../search' },
    { kind: 'person', id: '99999999999' },
    { kind: ['person'], id: '1' },
    { kind: 'person', id: ['1'] },
  ];
  for (const q of bad) assert.equal(parseRequest(q), null, JSON.stringify(q));
});

test('upstreamUrl builds the TMDB path with the key server-side', () => {
  const p = upstreamUrl({ kind: 'person', id: 4724 }, 'KEY');
  assert.equal(p, 'https://api.themoviedb.org/3/person/4724/movie_credits?api_key=KEY');
  const m = upstreamUrl({ kind: 'movie', id: 550 }, 'KEY');
  assert.equal(m, 'https://api.themoviedb.org/3/movie/550/credits?api_key=KEY');
});

test('shapeBody keeps only the fields the widget reads', () => {
  const person = shapeBody('person', {
    id: 4724,
    cast: [
      {
        id: 1, title: 'Footloose', poster_path: '/a.jpg', release_date: '1984-02-17',
        popularity: 9.1, vote_count: 900, overview: 'long text', character: 'Ren',
        adult: false, credit_id: 'x',
      },
    ],
    crew: [{ id: 9 }],
  });
  assert.deepEqual(person, {
    cast: [{
      id: 1, title: 'Footloose', poster_path: '/a.jpg', release_date: '1984-02-17',
      popularity: 9.1, vote_count: 900,
    }],
  });

  const movie = shapeBody('movie', {
    id: 550,
    cast: [{
      id: 4724, name: 'Kevin Bacon', character: 'Ren', profile_path: null,
      popularity: 20, order: 0, known_for_department: 'Acting', gender: 2,
    }],
    crew: [{ id: 9 }],
  });
  assert.deepEqual(movie, {
    cast: [{ id: 4724, name: 'Kevin Bacon', profile_path: null, popularity: 20, order: 0 }],
  });
});

test('shapeBody tolerates a body with no cast array', () => {
  assert.deepEqual(shapeBody('person', {}), { cast: [] });
  assert.deepEqual(shapeBody('movie', { cast: 'nope' }), { cast: [] });
});

test('cache returns a stored value, expires it, and evicts the oldest past its size', () => {
  let now = 0;
  const cache = createCache({ max: 2, ttlMs: 100, now: () => now });
  cache.set('a', 1);
  cache.set('b', 2);
  assert.equal(cache.get('a'), 1);
  cache.set('c', 3); // evicts the least recently used: b
  assert.equal(cache.get('b'), undefined);
  assert.equal(cache.get('c'), 3);
  now = 101;
  assert.equal(cache.get('a'), undefined);
});

test('limiter allows a set number per window per key', () => {
  let now = 0;
  const limiter = createLimiter({ limit: 2, windowMs: 1000, now: () => now });
  assert.equal(limiter.allow('ip1'), true);
  assert.equal(limiter.allow('ip1'), true);
  assert.equal(limiter.allow('ip1'), false);
  assert.equal(limiter.allow('ip2'), true);
  now = 1001;
  assert.equal(limiter.allow('ip1'), true);
});

// ─── handleProxy ─────────────────────────────────────────────────────

function deps(overrides = {}) {
  const calls = [];
  const fetchImpl = async (url) => {
    calls.push(url);
    return {
      ok: true,
      status: 200,
      json: async () => ({ cast: [{ id: 1, name: 'A', profile_path: null, order: 0, extra: 1 }] }),
    };
  };
  return {
    calls,
    d: {
      apiKey: 'KEY',
      fetchImpl,
      cache: createCache({ max: 10, ttlMs: 1000 }),
      limiter: createLimiter({ limit: 100, windowMs: 1000 }),
      ...overrides,
    },
  };
}

test('handleProxy answers a good lookup with the shaped body and a cache header', async () => {
  const { d, calls } = deps();
  const r = await handleProxy({ method: 'GET', query: { kind: 'movie', id: '550' }, ip: '1.1.1.1' }, d);
  assert.equal(r.status, 200);
  assert.deepEqual(r.body, { cast: [{ id: 1, name: 'A', profile_path: null, order: 0 }] });
  assert.match(r.headers['Cache-Control'], /max-age=86400/);
  assert.equal(calls.length, 1);
  assert.match(calls[0], /\/movie\/550\/credits\?api_key=KEY$/);
});

test('handleProxy never puts the key in its answer', async () => {
  const { d } = deps();
  const r = await handleProxy({ method: 'GET', query: { kind: 'movie', id: '550' }, ip: 'x' }, d);
  assert.equal(JSON.stringify(r).includes('KEY'), false);
});

test('handleProxy serves a repeat lookup from the cache', async () => {
  const { d, calls } = deps();
  const req = { method: 'GET', query: { kind: 'person', id: '4724' }, ip: 'x' };
  await handleProxy(req, d);
  await handleProxy(req, d);
  assert.equal(calls.length, 1);
});

test('handleProxy answers preflight and refuses other methods', async () => {
  const { d, calls } = deps();
  const pre = await handleProxy({ method: 'OPTIONS', query: {}, ip: 'x' }, d);
  assert.equal(pre.status, 204);
  assert.equal(pre.headers['Access-Control-Allow-Origin'], '*');
  const post = await handleProxy({ method: 'POST', query: { kind: 'movie', id: '1' }, ip: 'x' }, d);
  assert.equal(post.status, 405);
  assert.equal(calls.length, 0);
});

test('handleProxy refuses a bad lookup without calling TMDB', async () => {
  const { d, calls } = deps();
  const r = await handleProxy({ method: 'GET', query: { kind: 'search', id: '1' }, ip: 'x' }, d);
  assert.equal(r.status, 400);
  assert.equal(calls.length, 0);
});

test('handleProxy refuses past the rate limit without calling TMDB', async () => {
  const { d, calls } = deps({ limiter: createLimiter({ limit: 1, windowMs: 60_000 }) });
  await handleProxy({ method: 'GET', query: { kind: 'movie', id: '1' }, ip: 'x' }, d);
  const r = await handleProxy({ method: 'GET', query: { kind: 'movie', id: '2' }, ip: 'x' }, d);
  assert.equal(r.status, 429);
  assert.equal(calls.length, 1);
});

test('handleProxy passes a TMDB 404 through and maps other failures to 502', async () => {
  const notFound = deps({ fetchImpl: async () => ({ ok: false, status: 404, json: async () => ({}) }) });
  const r1 = await handleProxy({ method: 'GET', query: { kind: 'movie', id: '1' }, ip: 'x' }, notFound.d);
  assert.equal(r1.status, 404);

  const down = deps({ fetchImpl: async () => ({ ok: false, status: 503, json: async () => ({}) }) });
  const r2 = await handleProxy({ method: 'GET', query: { kind: 'movie', id: '1' }, ip: 'x' }, down.d);
  assert.equal(r2.status, 502);

  const threw = deps({ fetchImpl: async () => { throw new Error('offline'); } });
  const r3 = await handleProxy({ method: 'GET', query: { kind: 'movie', id: '1' }, ip: 'x' }, threw.d);
  assert.equal(r3.status, 502);
});

test('handleProxy answers 500 when the key is missing, without calling TMDB', async () => {
  const { d, calls } = deps({ apiKey: '' });
  const r = await handleProxy({ method: 'GET', query: { kind: 'movie', id: '1' }, ip: 'x' }, d);
  assert.equal(r.status, 500);
  assert.equal(calls.length, 0);
});
