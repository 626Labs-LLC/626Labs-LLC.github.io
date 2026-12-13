// TMDB proxy for the Birthday Bacon Trail widget: the pure part.
//
// The widget used to call TMDB from the browser with the API key baked into
// its bundle, which published the key. The key now lives in Secret Manager
// and only this proxy uses it. It answers exactly the two lookups the widget
// makes and returns only the fields the widget reads, so it is no use as a
// general TMDB relay. index.js wires this to an HTTPS function; everything
// here is plain JS so `node --test` covers it with no emulator.

const TMDB_BASE = 'https://api.themoviedb.org/3';
const MAX_ID = 2_147_483_647;

// One day. TMDB's terms allow caching for up to six months; credits change
// rarely, and a day keeps the widget current while sparing TMDB repeat calls.
export const CACHE_SECONDS = 86_400;

const CORS_HEADERS = {
  // Read-only, no credentials: any origin may read it, as with logPlay.
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type',
  'Access-Control-Max-Age': '86400',
};

// `?kind=person&id=N` → an actor's film credits; `?kind=movie&id=N` → a
// film's cast. Anything else is null.
export function parseRequest(query) {
  const kind = query?.kind;
  const id = query?.id;
  if (kind !== 'person' && kind !== 'movie') return null;
  if (typeof id !== 'string' || !/^[1-9][0-9]{0,9}$/.test(id)) return null;
  const n = Number(id);
  if (n > MAX_ID) return null;
  return { kind, id: n };
}

export function upstreamUrl({ kind, id }, apiKey) {
  const path = kind === 'person' ? `/person/${id}/movie_credits` : `/movie/${id}/credits`;
  return `${TMDB_BASE}${path}?api_key=${encodeURIComponent(apiKey)}`;
}

function pick(obj, keys) {
  const out = {};
  for (const k of keys) if (obj[k] !== undefined) out[k] = obj[k];
  return out;
}

const PERSON_FIELDS = ['id', 'title', 'poster_path', 'release_date', 'popularity', 'vote_count'];
const MOVIE_FIELDS = ['id', 'name', 'profile_path', 'popularity', 'order'];

// The widget ranks and slices on its side, so every cast entry is kept;
// only the fields shrink.
export function shapeBody(kind, body) {
  const cast = Array.isArray(body?.cast) ? body.cast : [];
  const fields = kind === 'person' ? PERSON_FIELDS : MOVIE_FIELDS;
  return { cast: cast.map((c) => pick(c ?? {}, fields)) };
}

// Small per-instance LRU with a time limit. A Map keeps insertion order, so
// re-inserting on read moves an entry to the newest end.
export function createCache({ max, ttlMs, now = Date.now }) {
  const map = new Map();
  return {
    get(key) {
      const hit = map.get(key);
      if (!hit) return undefined;
      if (now() - hit.at > ttlMs) {
        map.delete(key);
        return undefined;
      }
      map.delete(key);
      map.set(key, hit);
      return hit.value;
    },
    set(key, value) {
      map.delete(key);
      map.set(key, { value, at: now() });
      while (map.size > max) map.delete(map.keys().next().value);
    },
  };
}

// Fixed-window counter per key. Per instance only, so it is a brake on one
// caller hammering the proxy, not a hard global cap; maxInstances in
// index.js bounds the total.
export function createLimiter({ limit, windowMs, now = Date.now }) {
  const windows = new Map();
  return {
    allow(key) {
      const t = now();
      const w = windows.get(key);
      if (!w || t - w.start >= windowMs) {
        windows.set(key, { start: t, count: 1 });
        if (windows.size > 10_000) windows.clear();
        return true;
      }
      if (w.count >= limit) return false;
      w.count += 1;
      return true;
    },
  };
}

function reply(status, body, extra = {}) {
  return { status, body, headers: { ...CORS_HEADERS, ...extra } };
}

// req: {method, query, ip}. deps: {apiKey, fetchImpl, cache, limiter}.
// Returns {status, body, headers}; never includes the key.
export async function handleProxy(req, { apiKey, fetchImpl, cache, limiter }) {
  if (req.method === 'OPTIONS') return reply(204, null);
  if (req.method !== 'GET') return reply(405, { error: 'method_not_allowed' });

  const lookup = parseRequest(req.query);
  if (!lookup) return reply(400, { error: 'bad_request' });

  if (!limiter.allow(req.ip || 'unknown')) {
    return reply(429, { error: 'rate_limited' }, { 'Retry-After': '60' });
  }

  const key = `${lookup.kind}:${lookup.id}`;
  const cacheHeader = { 'Cache-Control': `public, max-age=${CACHE_SECONDS}` };
  const cached = cache.get(key);
  if (cached) return reply(200, cached, cacheHeader);

  if (!apiKey) return reply(500, { error: 'not_configured' });

  let res;
  try {
    res = await fetchImpl(upstreamUrl(lookup, apiKey), {
      headers: { Accept: 'application/json' },
    });
  } catch {
    return reply(502, { error: 'upstream_failed' });
  }
  if (res.status === 404) return reply(404, { error: 'not_found' });
  if (!res.ok) return reply(502, { error: 'upstream_failed' });

  let body;
  try {
    body = shapeBody(lookup.kind, await res.json());
  } catch {
    return reply(502, { error: 'upstream_failed' });
  }
  cache.set(key, body);
  return reply(200, body, cacheHeader);
}
