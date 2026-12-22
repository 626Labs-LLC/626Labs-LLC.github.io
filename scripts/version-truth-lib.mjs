/**
 * Which shipped release a dashboard project's version follows.
 *
 * A repo can feed several dashboard projects. Each project's
 * `releaseTagSuffix` (the same field the bulletin routes releases by) names
 * its tag family: Sanduhr (macOS) is "-mac", so it follows v2.49.0-mac and
 * never v5.0.0. A project with no suffix owns the plain vX.Y.Z tags, but only
 * when every sibling on the repo has a suffix; two unsuffixed projects on one
 * repo (QuizShow x4) cannot be told apart, so that stays a judgment call.
 *
 * pickRelease(releases, { suffix, siblingSuffixes })
 *   releases         GitHub /releases objects (tag_name, published_at, draft, prerelease)
 *   suffix           this project's releaseTagSuffix, "" for none
 *   siblingSuffixes  the other projects' suffixes on the same repo; null or
 *                    undefined when this project is the repo's only one
 * returns { tag } or { skip: reason }
 */

const PLAIN = /^v?\d+(\.\d+){1,3}$/;

export function pickRelease(releases, { suffix = '', siblingSuffixes = null } = {}) {
  let pool = (releases ?? []).filter((r) => !r.draft && !r.prerelease);
  const shared = Array.isArray(siblingSuffixes) && siblingSuffixes.length > 0;

  if (shared && siblingSuffixes.includes(suffix)) {
    return {
      skip: `repo shared by ${siblingSuffixes.length + 1} projects and another has the same releaseTagSuffix (${suffix || 'none'}) — judgment lane`,
    };
  }
  if (suffix) {
    pool = pool.filter((r) => r.tag_name.endsWith(suffix));
    if (pool.length === 0) return { skip: `no shipped release tagged *${suffix}` };
  } else if (shared) {
    pool = pool.filter((r) => PLAIN.test(r.tag_name));
    if (pool.length === 0) return { skip: 'no shipped plain vX.Y.Z release beside the suffixed siblings' };
  }

  const shipped = pool.sort((a, b) => new Date(b.published_at) - new Date(a.published_at))[0];
  if (!shipped) return { skip: 'no shipped (non-prerelease) releases — left alone' };
  // Product-prefixed tags (vibe-test-v0.2.3) in multi-product repos are a
  // plugin's version, not the project's.
  if (!/^v?\d/.test(shipped.tag_name)) {
    return { skip: `latest release tag is product-prefixed (${shipped.tag_name}) — judgment lane` };
  }
  return { tag: shipped.tag_name };
}
