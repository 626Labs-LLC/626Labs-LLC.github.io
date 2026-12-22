#!/usr/bin/env node
// Reports the month's theme rotation to the 626 dashboard as a ship, through
// the MCP REST API (`POST /api/manage_ships`, action report). The dashboard
// sends the signal: email, Discord #ships, and a phone push when it is stalled.
//
//   node scripts/report-ship.mjs --state shipped --month 2027-01 --title "Veil theme for January 2027" [--url https://...]
//   node scripts/report-ship.mjs --state stalled --month 2027-01 --title "..." --detail "Rotation failed" --url <run url>
//   ... --dry-run   prints the request body, sends nothing
//
// Never fails the job that calls it. A rotation that shipped must not turn red
// because a notification did not go out: every problem is a ::warning:: and
// exit 0. With no SHIP_REPORTER_KEY it skips. The key is a scoped agent key
// (manage_ships only, the "Ship reporter" preset); it is never printed.

const MCP_BASE = process.env.SHIP_REPORTER_BASE || 'https://us-central1-project-626labs.cloudfunctions.net/mcp';
// The 626 dashboard project for this repo. An id, not a secret.
const HUB_PROJECT_ID = 'qNCk86nujUfrHEbRU2jy';
const STATES = new Set(['shipping', 'shipped', 'stalled']);
const WAITING = new Set(['merge', 'certification', 'retry', 'date', 'person']);

function parseArgs(argv) {
  const out = {};
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (!a.startsWith('--')) continue;
    const key = a.slice(2);
    const next = argv[i + 1];
    if (next === undefined || next.startsWith('--')) out[key] = true;
    else { out[key] = next; i++; }
  }
  return out;
}

/** The manage_ships report body, or an error string. */
function buildReport(args, projectId = HUB_PROJECT_ID) {
  const state = String(args.state ?? '');
  const month = String(args.month ?? '');
  const title = String(args.title ?? '').trim();
  if (!STATES.has(state)) return `--state must be one of ${[...STATES].join(', ')}`;
  if (!/^\d{4}-\d{2}$/.test(month)) return '--month must be YYYY-MM';
  if (!title) return '--title is required';
  const body = {
    action: 'report',
    id: `rotation:626labs-hub@${month}`,
    projectId,
    kind: 'rotation',
    state,
    title: title.slice(0, 200),
  };
  if (state !== 'shipped') {
    const waitingOn = String(args['waiting-on'] ?? 'retry');
    if (!WAITING.has(waitingOn)) return `--waiting-on must be one of ${[...WAITING].join(', ')}`;
    body.waitingOn = waitingOn;
    if (args.detail) body.waitingDetail = String(args.detail).slice(0, 300);
  }
  if (typeof args.url === 'string' && args.url.startsWith('https://')) body.url = args.url;
  return body;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const body = buildReport(args);
  if (typeof body === 'string') {
    console.log(`::warning::report-ship: ${body}; nothing reported.`);
    return;
  }
  if (args['dry-run']) {
    console.log(JSON.stringify(body, null, 2));
    return;
  }
  const key = process.env.SHIP_REPORTER_KEY;
  if (!key) {
    console.log('report-ship: SHIP_REPORTER_KEY is not set; skipping the ship report.');
    return;
  }
  try {
    const res = await fetch(`${MCP_BASE}/api/manage_ships`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${key}` },
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(20_000),
    });
    if (!res.ok) {
      console.log(`::warning::report-ship: HTTP ${res.status} from manage_ships; the ${body.state} ship for ${body.id} was not reported.`);
      return;
    }
    console.log(`report-ship: reported ${body.id} as ${body.state}.`);
  } catch (err) {
    console.log(`::warning::report-ship: ${err instanceof Error ? err.message : String(err)}; nothing reported.`);
  }
}

await main();
