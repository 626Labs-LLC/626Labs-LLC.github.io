import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';

const PROXY = 'https://proxy.example/tmdbProxy';

// tmdbService reads the proxy URL at module load, so each test stubs the
// env and imports a fresh copy.
async function load(proxyUrl: string | undefined) {
  vi.resetModules();
  if (proxyUrl === undefined) vi.stubEnv('VITE_TMDB_PROXY_URL', '');
  else vi.stubEnv('VITE_TMDB_PROXY_URL', proxyUrl);
  return import('../services/tmdbService');
}

function okJson(body: unknown) {
  return { ok: true, status: 200, statusText: 'OK', json: async () => body } as Response;
}

describe('tmdbService through the proxy', () => {
  beforeEach(() => {
    vi.stubGlobal('fetch', vi.fn());
  });
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.unstubAllEnvs();
  });

  it('asks the proxy for an actor\'s films and never sends a key', async () => {
    (fetch as ReturnType<typeof vi.fn>).mockResolvedValue(okJson({ cast: [] }));
    const { fetchMovieCreditsForActor } = await load(PROXY);
    await fetchMovieCreditsForActor(4724);
    const url = String((fetch as ReturnType<typeof vi.fn>).mock.calls[0]![0]);
    expect(url).toBe(`${PROXY}?kind=person&id=4724`);
    expect(url).not.toMatch(/api_key|themoviedb\.org/);
  });

  it('asks the proxy for a film\'s cast and never sends a key', async () => {
    (fetch as ReturnType<typeof vi.fn>).mockResolvedValue(okJson({ cast: [] }));
    const { fetchCastForMovie } = await load(PROXY);
    await fetchCastForMovie(550);
    const url = String((fetch as ReturnType<typeof vi.fn>).mock.calls[0]![0]);
    expect(url).toBe(`${PROXY}?kind=movie&id=550`);
    expect(url).not.toMatch(/api_key|themoviedb\.org/);
  });

  it('keeps the ranking: popularity times log of votes, zero-vote films last', async () => {
    (fetch as ReturnType<typeof vi.fn>).mockResolvedValue(
      okJson({
        cast: [
          { id: 1, title: 'Rerelease', poster_path: null, release_date: '2020-01-01', popularity: 99, vote_count: 0 },
          { id: 2, title: 'Classic', poster_path: '/c.jpg', release_date: '1984-02-17', popularity: 10, vote_count: 5000 },
          { id: 3, title: 'Minor', poster_path: null, release_date: '', popularity: 10, vote_count: 3 },
        ],
      })
    );
    const { fetchMovieCreditsForActor } = await load(PROXY);
    const movies = await fetchMovieCreditsForActor(4724, 2);
    expect(movies.map((m) => m.id)).toEqual([2, 3]);
    expect(movies[0]!).toMatchObject({ title: 'Classic', posterPath: '/c.jpg', releaseYear: 1984 });
    expect(movies[1]!.releaseYear).toBeNull();
  });

  it('keeps cast in billing order and caps it', async () => {
    (fetch as ReturnType<typeof vi.fn>).mockResolvedValue(
      okJson({
        cast: [
          { id: 3, name: 'C', profile_path: null, order: 2 },
          { id: 1, name: 'A', profile_path: '/a.jpg', order: 0 },
          { id: 2, name: 'B', profile_path: null, order: 1 },
        ],
      })
    );
    const { fetchCastForMovie } = await load(PROXY);
    const cast = await fetchCastForMovie(550, 2);
    expect(cast).toEqual([
      { id: 1, name: 'A', profilePath: '/a.jpg', popularity: undefined },
      { id: 2, name: 'B', profilePath: null, popularity: undefined },
    ]);
  });

  it('fails loudly when the proxy URL is not configured', async () => {
    const { fetchCastForMovie } = await load(undefined);
    await expect(fetchCastForMovie(550)).rejects.toThrow(/VITE_TMDB_PROXY_URL/);
    expect(fetch).not.toHaveBeenCalled();
  });
});
