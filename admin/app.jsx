// 626labs.dev status page: workflow runs, Store, site and repo numbers.
// Read-only since 2026-12-31. It holds no key and writes nothing: content is
// edited through scripts/site.py or a pull request. Anyone can open it, so it
// shows only what the public repo already publishes, and never a reviewer's
// name or words.
const REPO = "626Labs-LLC/626Labs-LLC.github.io";
const dataUrl = file => `data/${file}?t=${Date.now()}`;

// The old admin kept a GitHub key with write access here.
try { localStorage.removeItem("626labs.admin.token"); } catch {}

const A = {
  bg: "#07090d", panel: "#0c1016", panel2: "#10151d", panel3: "#151b25",
  line: "rgba(255,255,255,.06)", line2: "rgba(255,255,255,.10)", line3: "rgba(255,255,255,.16)",
  text: "#e7edf5", dim: "#8a99ae", dim2: "#5b6b82",
  cyan: "#17d4fa", magenta: "#ff5aa3", green: "#2bd99a", amber: "#ffb454", danger: "#ff6b6b",
};

const TONE_COLORS = {
  cyan: { fg: "#17d4fa", bg: "rgba(23,212,250,.08)", br: "rgba(23,212,250,.32)" },
  magenta: { fg: "#ff5aa3", bg: "rgba(242,47,137,.08)", br: "rgba(242,47,137,.32)" },
  live: { fg: "#2bd99a", bg: "rgba(43,217,154,.08)", br: "rgba(43,217,154,.32)" },
  wip: { fg: "#ffb454", bg: "rgba(255,180,84,.08)", br: "rgba(255,180,84,.32)" },
  success: { fg: "#2bd99a", bg: "rgba(43,217,154,.08)", br: "rgba(43,217,154,.32)" },
};

const Ic = {
  download: <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M7 10l5 5 5-5M12 15V3"/></svg>,
  star: <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round"><path d="M12 2l3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8l-6.2 3.2L7 14.2 2 9.3l6.9-1z"/></svg>,
  activity: <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>,
  refresh: <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round"><polyline points="23 4 23 10 17 10"/><polyline points="1 20 1 14 7 14"/><path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/></svg>,
};

function Btn({ children, primary, ghost, danger, size = "md", onClick, disabled, style = {} }) {
  const bg = disabled ? A.panel2 : primary ? A.cyan : danger ? "rgba(255,107,107,.1)" : ghost ? "transparent" : A.panel2;
  const color = disabled ? A.dim2 : primary ? A.bg : danger ? A.danger : A.text;
  const border = primary ? "none" : `1px solid ${A.line2}`;
  const pad = size === "sm" ? "6px 10px" : "8px 14px";
  return (
    <button onClick={onClick} disabled={disabled} style={{
      padding: pad, background: bg, color, border, borderRadius: 6,
      fontSize: 11.5, fontWeight: primary ? 600 : 500, cursor: disabled ? "default" : "pointer",
      fontFamily: "inherit", letterSpacing: ".02em", ...style,
    }}>{children}</button>
  );
}

function SectionLabel({ children }) {
  return <div style={{ fontSize: 11, color: A.dim2, textTransform: "uppercase", letterSpacing: ".12em", fontFamily: "JetBrains Mono, monospace", margin: "18px 0 10px" }}>{children}</div>;
}

function StatTile({ label, value, sub, c }) {
  return (
    <div style={{ padding: 14, background: A.panel, border: `1px solid ${A.line}`, borderRadius: 6 }}>
      <div style={{ fontSize: 10.5, color: A.dim2, textTransform: "uppercase", letterSpacing: ".12em", fontFamily: "JetBrains Mono, monospace" }}>{label}</div>
      <div style={{ fontSize: 24, fontWeight: 600, color: c, marginTop: 6, fontFamily: "JetBrains Mono, monospace" }}>{value}</div>
      <div style={{ fontSize: 11, color: A.dim, marginTop: 2 }}>{sub}</div>
    </div>
  );
}

function DataTile({ ic, label, value, tone }) {
  const c = TONE_COLORS[tone] || TONE_COLORS.cyan;
  return (
    <div style={{ padding: 10, background: A.panel2, borderRadius: 5, border: `1px solid ${A.line}` }}>
      <div style={{ display: "flex", alignItems: "center", gap: 6, color: c.fg, fontSize: 10 }}>{ic}<span style={{ color: A.dim2, fontFamily: "JetBrains Mono, monospace", letterSpacing: ".08em", textTransform: "uppercase" }}>{label}</span></div>
      <div style={{ fontSize: 18, fontWeight: 600, color: A.text, marginTop: 4, fontFamily: "JetBrains Mono, monospace" }}>{value}</div>
    </div>
  );
}

function TabBar({ value, onChange, options }) {
  return (
    <div style={{ display: "inline-flex", padding: 3, background: A.panel2, border: `1px solid ${A.line}`, borderRadius: 8, gap: 2 }}>
      {options.map(opt => {
        const active = value === opt.value;
        return (
          <button key={opt.value} onClick={() => onChange(opt.value)} style={{
            padding: "6px 14px", border: "none", borderRadius: 5,
            background: active ? A.cyan : "transparent",
            color: active ? A.bg : A.dim,
            fontFamily: "inherit", fontSize: 11.5, fontWeight: active ? 600 : 500,
            letterSpacing: ".02em", cursor: "pointer",
          }}>{opt.label}</button>
        );
      })}
    </div>
  );
}

function fmtRelative(iso) {
  if (!iso) return "—";
  const ms = Date.now() - new Date(iso).getTime();
  if (ms < 0) return "just now";
  const min = Math.floor(ms / 60000);
  if (min < 1) return "just now";
  if (min < 60) return `${min}m ago`;
  const hr = Math.floor(min / 60);
  if (hr < 24) return `${hr}h ago`;
  const day = Math.floor(hr / 24);
  return `${day}d ago`;
}

function parseTrafficCSV(text) {
  const lines = text.trim().split(/\r?\n/);
  if (lines.length < 2) return [];
  const cols = lines[0].split(",");
  return lines.slice(1).map(line => {
    const vals = line.split(",");
    const row = {};
    cols.forEach((c, i) => { row[c] = vals[i]; });
    return row;
  });
}

function MiniSparkline({ values, w, h, color }) {
  if (!values || values.length === 0) return null;
  const ww = w || 120, hh = h || 28;
  const max = Math.max(...values, 1);
  const stepX = values.length > 1 ? ww / (values.length - 1) : ww;
  const pts = values.map((v, i) => {
    const x = i * stepX;
    const y = hh - (v / max) * (hh - 2) - 1;
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  }).join(" ");
  const area = `0,${hh} ${pts} ${ww},${hh}`;
  const c = color || A.cyan;
  return (
    <svg width={ww} height={hh} viewBox={`0 0 ${ww} ${hh}`} style={{ display: "block" }}>
      <polygon points={area} fill={c} fillOpacity="0.12"/>
      <polyline points={pts} fill="none" stroke={c} strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
  );
}

function DailyChart({ days, color }) {
  if (!days || days.length === 0) {
    return <div style={{ padding: 24, color: A.dim2, fontSize: 12, textAlign: "center" }}>No data in this window yet.</div>;
  }
  const w = 760, h = 200;
  const padL = 38, padR = 12, padT = 12, padB = 28;
  const innerW = w - padL - padR, innerH = h - padT - padB;
  const counts = days.map(d => d.count || 0);
  const max = Math.max(...counts, 1);
  const stepX = days.length > 1 ? innerW / (days.length - 1) : innerW;
  const pts = days.map((d, i) => ({
    x: padL + i * stepX,
    y: padT + innerH - ((d.count || 0) / max) * innerH,
    day: d.day, count: d.count || 0,
  }));
  const linePath = pts.map((p, i) => `${i === 0 ? "M" : "L"} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(" ");
  const lastPt = pts[pts.length - 1];
  const firstPt = pts[0];
  const areaPath = `${linePath} L ${lastPt.x.toFixed(1)} ${(padT + innerH).toFixed(1)} L ${firstPt.x.toFixed(1)} ${(padT + innerH).toFixed(1)} Z`;
  const c = color || A.cyan;
  const gridYs = [0, 0.25, 0.5, 0.75, 1].map(t => padT + innerH - t * innerH);
  const labelIdx = [0, Math.floor(pts.length / 2), pts.length - 1];
  return (
    <svg width={w} height={h} viewBox={`0 0 ${w} ${h}`} style={{ display: "block", maxWidth: "100%", height: "auto" }} preserveAspectRatio="xMidYMid meet">
      <defs>
        <linearGradient id="dailyChartGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={c} stopOpacity="0.35"/>
          <stop offset="100%" stopColor={c} stopOpacity="0"/>
        </linearGradient>
      </defs>
      {gridYs.map((y, i) => (
        <line key={i} x1={padL} y1={y} x2={padL + innerW} y2={y} stroke={A.line} strokeWidth="1" strokeDasharray={i === gridYs.length - 1 ? "0" : "2 4"}/>
      ))}
      <text x={padL - 6} y={padT + 4} textAnchor="end" fontSize="10" fill={A.dim2} fontFamily="JetBrains Mono, monospace">{max}</text>
      <text x={padL - 6} y={padT + innerH + 4} textAnchor="end" fontSize="10" fill={A.dim2} fontFamily="JetBrains Mono, monospace">0</text>
      <path d={areaPath} fill="url(#dailyChartGrad)"/>
      <path d={linePath} fill="none" stroke={c} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
      {pts.map((p, i) => (
        <circle key={i} cx={p.x} cy={p.y} r={i === pts.length - 1 ? 3 : 1.6} fill={c}/>
      ))}
      {labelIdx.map(i => pts[i] && (
        <text key={`lbl${i}`} x={pts[i].x} y={h - 8} textAnchor="middle" fontSize="10" fill={A.dim2} fontFamily="JetBrains Mono, monospace">{(pts[i].day || "").slice(5)}</text>
      ))}
    </svg>
  );
}

function LeaderboardList({ items, accent, emptyLabel }) {
  if (!items || items.length === 0) {
    return <div style={{ padding: "10px 0", fontSize: 12, color: A.dim2 }}>{emptyLabel || "No data yet."}</div>;
  }
  const max = Math.max(...items.map(it => it.count || 0), 1);
  const c = accent || A.cyan;
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 0 }}>
      {items.map((it, i) => (
        <div key={i} style={{
          display: "grid", gridTemplateColumns: "1fr auto", gap: 14, alignItems: "center",
          padding: "9px 0", borderBottom: i < items.length - 1 ? `1px solid ${A.line}` : "none",
        }}>
          <div style={{ minWidth: 0 }}>
            <div title={it.label} style={{ fontSize: 12, color: A.text, fontFamily: "JetBrains Mono, monospace", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{it.label || "(empty)"}</div>
            <div style={{ height: 3, background: "rgba(255,255,255,.04)", borderRadius: 2, marginTop: 5, overflow: "hidden" }}>
              <div style={{ width: `${(it.count / max) * 100}%`, height: "100%", background: c, borderRadius: 2 }}/>
            </div>
          </div>
          <div style={{ fontSize: 12, fontFamily: "JetBrains Mono, monospace", color: c, textAlign: "right", minWidth: 56 }}>
            <div>{(it.count || 0).toLocaleString()}</div>
            {it.unique != null && <div style={{ fontSize: 10, color: A.dim2, marginTop: 1 }}>{(it.unique || 0).toLocaleString()} uniq</div>}
          </div>
        </div>
      ))}
    </div>
  );
}

// Store
const REVIEW_SURFACE_URL = "https://claude.ai/code/artifact/5c7b4df9-a5b6-47c6-a6c5-d0ad88a900dd";
const STAR = "★", EMPTY_STAR = "☆", MID = "·", RARR = "→";
function storeSpark(values, w, h) {
  if (!values || !values.length) return null;
  const pad = 4, n = values.length;
  const lo = Math.min(...values), hi = Math.max(...values), rng = (hi - lo) || 1;
  const X = i => pad + (w - 2 * pad) * (i / (n > 1 ? n - 1 : 1));
  const Y = v => pad + (h - 2 * pad) * (1 - (v - lo) / rng);
  const pts = values.map((v, i) => `${X(i).toFixed(1)},${Y(v).toFixed(1)}`).join(" ");
  const area = `${pad},${h - pad} ${pts} ${X(n - 1).toFixed(1)},${h - pad}`;
  return (
    <svg viewBox={`0 0 ${w} ${h}`} width={w} height={h} preserveAspectRatio="none" style={{ display: "block", width: "100%" }}>
      <polyline points={area} fill="rgba(23,212,250,.13)" stroke="none"/>
      <polyline points={pts} fill="none" stroke={A.cyan} strokeWidth="1.6" strokeLinejoin="round" strokeLinecap="round"/>
      <circle cx={X(n - 1).toFixed(1)} cy={Y(values[values.length - 1]).toFixed(1)} r="2.6" fill={A.cyan}/>
    </svg>
  );
}

function wowPct(dates, byDate, key) {
  if (dates.length < 14) return null;
  const vals = dates.map(d => (byDate[d] || {})[key] || 0);
  const last7 = vals.slice(-7).reduce((a, b) => a + b, 0) / 7;
  const prev7 = vals.slice(-14, -7).reduce((a, b) => a + b, 0) / 7;
  if (!prev7) return null;
  return (last7 - prev7) / prev7 * 100;
}

function WoW({ pct }) {
  if (pct === null || pct === undefined)
    return <span style={{ color: A.dim2, fontFamily: "JetBrains Mono, monospace", fontSize: 10 }}>{"—"} WoW</span>;
  const up = pct >= 0;
  return <span style={{ color: up ? A.green : A.danger, fontFamily: "JetBrains Mono, monospace", fontSize: 10 }}>{up ? "▲" : "▼"} {Math.abs(pct).toFixed(0)}% WoW</span>;
}

function StoreStats() {
  const [data, setData] = React.useState(null);
  const [error, setError] = React.useState(null);
  const [missing, setMissing] = React.useState(false);
  const [loading, setLoading] = React.useState(true);
  const [reloadKey, setReloadKey] = React.useState(0);

  React.useEffect(() => {
    let cancelled = false;
    setLoading(true); setError(null); setMissing(false);
    fetch(dataUrl("store-analytics.json"), { cache: "no-store" })
      .then(r => {
        if (r.status === 404) { setMissing(true); return null; }
        if (!r.ok) throw new Error(`store-analytics.json: ${r.status}`);
        return r.json();
      })
      .then(json => { if (cancelled) return; if (json) setData(json); setLoading(false); })
      .catch(e => { if (cancelled) return; setError(typeof e === "string" ? e : (e && e.message) || "Failed to load"); setLoading(false); });
    return () => { cancelled = true; };
  }, [reloadKey]);

  if (loading) return <div style={{ padding: 56, color: A.dim, textAlign: "center", fontSize: 13 }}>Loading Store analytics{"…"}</div>;
  if (missing) return <div style={{ padding: 56, color: A.dim, textAlign: "center", fontSize: 13 }}>No data/store-analytics.json yet {MID} the daily bot writes it at 06:53 UTC.</div>;
  if (error) return <div style={{ padding: 56, color: A.danger, textAlign: "center", fontSize: 13 }}>Failed to load: {error}</div>;

  const apps = Object.entries(data.apps).map(([sid, app]) => {
    const u = app.usageDaily || {}, dates = Object.keys(u).sort();
    const dau = dates.map(d => u[d].dailyActiveUsers || 0);
    const idict = app.installsDaily || {}, idates = Object.keys(idict).sort();
    const rl = app.ratingsLifetime || {}, fails = app.failuresWindow;
    return {
      sid, name: app.name, dau,
      dauAvg: dau.length ? dau.reduce((a, b) => a + b, 0) / dau.length : 0,
      dauPeak: dau.length ? Math.max(...dau) : 0,
      installs: Object.values(idict).reduce((s, r) => s + (r.successfulInstallCount || 0), 0),
      sessions: Object.values(u).reduce((s, r) => s + (r.dailySessionCount || 0), 0),
      dauWow: wowPct(dates, u, "dailyActiveUsers"),
      instWow: wowPct(idates, idict, "successfulInstallCount"),
      rating: rl.average, oneStar: rl.oneStar || 0,
      failKnown: fails !== null && fails !== undefined,
      failEvents: (fails || []).reduce((s, f) => s + (f.eventCount || 0), 0),
      failN: (fails || []).length,
      reviews: app.reviews || [],
    };
  }).sort((a, b) => b.installs - a.installs);

  const fmt = n => (n || 0).toLocaleString();
  const fleetInstalls = apps.reduce((s, a) => s + a.installs, 0);
  const fleetSessions = apps.reduce((s, a) => s + a.sessions, 0);
  const allReviews = apps.flatMap(a => a.reviews.map(r => ({ ...r, appName: a.name })));
  const fleetRating = allReviews.length ? allReviews.reduce((s, r) => s + r.rating, 0) / allReviews.length : null;
  const peak = apps.reduce((m, a) => a.dauPeak > m.dauPeak ? a : m, apps[0]);

  return (
    <div>
      <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 16, flexWrap: "wrap" }}>
        <div style={{ fontSize: 11, color: A.dim2, fontFamily: "JetBrains Mono, monospace" }}>snapshot {new Date(data.fetchedAt).toISOString().slice(0, 16).replace("T", " ")} UTC {MID} 30-day usage, lifetime ratings</div>
        <div style={{ flex: 1 }}/>
        <a href={REVIEW_SURFACE_URL} target="_blank" rel="noopener" style={{ fontSize: 12, color: A.cyan, fontFamily: "JetBrains Mono, monospace", textDecoration: "none" }}>All reviews &amp; replies {RARR}</a>
        <Btn size="sm" ghost onClick={() => setReloadKey(k => k + 1)}>Reload</Btn>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(150px,1fr))", gap: 10, marginBottom: 22 }}>
        <DataTile ic={Ic.download} label="Installs · 30d" value={fmt(fleetInstalls)} tone="cyan"/>
        <DataTile ic={Ic.activity} label="Sessions · 30d" value={fmt(fleetSessions)} tone="cyan"/>
        <DataTile ic={Ic.star} label={`Rating · ${allReviews.length}`} value={fleetRating ? fleetRating.toFixed(1) + STAR : "—"} tone="wip"/>
        <DataTile ic={Ic.activity} label={`Peak DAU · ${peak.name}`} value={fmt(peak.dauPeak)} tone="magenta"/>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill,minmax(300px,1fr))", gap: 12 }}>
        {apps.map(a => (
          <div key={a.sid} style={{ background: A.panel2, border: `1px solid ${A.line}`, borderRadius: 10, padding: "14px 16px" }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", gap: 8 }}>
              <strong style={{ fontSize: 15 }}>{a.name}</strong>
              {a.oneStar > 0 && <span style={{ fontSize: 10, color: A.danger, fontFamily: "JetBrains Mono, monospace" }}>{a.oneStar}{"×"} 1{STAR}</span>}
            </div>
            <div style={{ height: 40, margin: "10px 0" }}>{storeSpark(a.dau, 268, 40)}</div>
            <div style={{ display: "flex", alignItems: "baseline", gap: 8, marginBottom: 10 }}>
              <span style={{ fontSize: 24, fontWeight: 700, fontFamily: "Space Grotesk, sans-serif" }}>{Math.round(a.dauAvg).toLocaleString()}</span>
              <span style={{ fontSize: 10, color: A.dim2, textTransform: "uppercase", letterSpacing: ".08em" }}>avg DAU</span>
              <WoW pct={a.dauWow}/>
              <span style={{ marginLeft: "auto", fontSize: 11, color: A.dim, fontFamily: "JetBrains Mono, monospace" }}>peak {a.dauPeak}</span>
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 8, fontFamily: "JetBrains Mono, monospace" }}>
              <div><div style={{ fontSize: 9.5, color: A.dim2, textTransform: "uppercase" }}>Installs</div><div style={{ fontSize: 14, fontWeight: 600 }}>{fmt(a.installs)}</div><div style={{ marginTop: 2 }}><WoW pct={a.instWow}/></div></div>
              <div><div style={{ fontSize: 9.5, color: A.dim2, textTransform: "uppercase" }}>Sessions</div><div style={{ fontSize: 14, fontWeight: 600 }}>{fmt(a.sessions)}</div></div>
              <div><div style={{ fontSize: 9.5, color: A.dim2, textTransform: "uppercase" }}>Rating</div><div style={{ fontSize: 14, fontWeight: 600, color: A.amber }}>{a.rating ? a.rating.toFixed(1) + STAR : "—"}</div></div>
            </div>
            <div style={{ marginTop: 10, fontSize: 10.5, color: A.dim, fontFamily: "JetBrains Mono, monospace" }}>{a.failKnown ? (a.failN ? `${fmt(a.failEvents)} crash ev` : "no crashes") : "crashes: unknown"}</div>
          </div>
        ))}
      </div>

      <div style={{ marginTop: 22, fontSize: 11, color: A.dim2, fontFamily: "JetBrains Mono, monospace", lineHeight: 1.7 }}>Source: data/store-analytics.json {MID} Dev Center analytics {MID} usage lags ~2{"–"}3 days {MID} crashes are identified failures only {MID} WoW = last 7 days vs prior 7.</div>
    </div>
  );
}

// Site and repos
function SiteStatsDashboard({ data, onRefresh }) {
  const totalCount = data.total?.total || 0;
  const totalEvents = data.total?.total_events || 0;
  const stats = data.total?.stats || [];
  const days = stats.map(s => ({ day: s.day, count: s.daily || 0 }));
  const dailyAvg = days.length ? Math.round(days.reduce((a, d) => a + d.count, 0) / days.length) : 0;
  const peakDay = days.reduce((a, b) => (b.count > a.count ? b : a), { day: "", count: 0 });

  const topPages = (data.hits?.hits || []).slice(0, 8).map(h => ({
    label: h.path || "/",
    count: h.count || 0,
    unique: h.count_unique,
  }));
  const topRefs = (data.refs?.stats || []).slice(0, 8).map(r => ({
    label: r.name || "(direct)",
    count: r.count || 0,
    unique: r.count_unique,
  }));
  const topLocs = (data.locations?.stats || []).slice(0, 6).map(l => ({
    label: l.name || l.id || "—",
    count: l.count || 0,
    unique: l.count_unique,
  }));
  const topBrowsers = (data.browsers?.stats || []).slice(0, 6).map(b => ({
    label: b.name || "—",
    count: b.count || 0,
    unique: b.count_unique,
  }));

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 14, flexWrap: "wrap", gap: 12 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10, fontFamily: "JetBrains Mono, monospace", fontSize: 11, color: A.dim, letterSpacing: ".06em", flexWrap: "wrap" }}>
          <span style={{ width: 8, height: 8, borderRadius: 99, background: A.cyan, boxShadow: `0 0 8px ${A.cyan}` }}/>
          <span>{data.range?.start || "—"}</span>
          <span style={{ color: A.dim2 }}>→</span>
          <span>{data.range?.end || "—"}</span>
          <span style={{ color: A.dim2 }}>·</span>
          <span style={{ color: A.cyan }}>626labs.dev</span>
          <span style={{ color: A.dim2 }}>·</span>
          <span title={data.generatedAt}>fetched {fmtRelative(data.generatedAt)}</span>
        </div>
        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <a href="https://626labs.goatcounter.com" target="_blank" rel="noopener" style={{ fontSize: 11, color: A.cyan, fontFamily: "JetBrains Mono, monospace", textDecoration: "none", padding: "6px 10px", border: `1px solid ${A.line2}`, borderRadius: 6 }}>open in GoatCounter ↗</a>
          <Btn ghost size="sm" onClick={onRefresh}><span style={{display:"inline-flex",alignItems:"center",gap:6}}>{Ic.refresh} Reload</span></Btn>
        </div>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(150px,1fr))", gap: 12, marginBottom: 18 }}>
        <StatTile label="Total views" value={totalCount.toLocaleString()} sub={`last ${data.range?.days || 30} days`} c={A.cyan}/>
        <StatTile label="Tracked clicks" value={totalEvents.toLocaleString()} sub="downloads and links" c={A.magenta}/>
        <StatTile label="Daily average" value={dailyAvg.toLocaleString()} sub="views per day" c={A.green}/>
        <StatTile label="Peak day" value={peakDay.count ? peakDay.count.toLocaleString() : "—"} sub={peakDay.day || "no traffic yet"} c={A.amber}/>
      </div>

      <div style={{ background: A.panel, border: `1px solid ${A.line}`, borderRadius: 8, padding: 18, marginBottom: 14 }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", marginBottom: 12 }}>
          <SectionLabel>Daily views — 30-day trend</SectionLabel>
          <div style={{ fontSize: 10.5, color: A.dim2, fontFamily: "JetBrains Mono, monospace", letterSpacing: ".08em" }}>views per day</div>
        </div>
        <DailyChart days={days} color={A.cyan}/>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(min(100%,300px),1fr))", gap: 14, marginBottom: 14 }}>
        <div style={{ background: A.panel, border: `1px solid ${A.line}`, borderRadius: 8, padding: 18 }}>
          <SectionLabel>Top pages</SectionLabel>
          <LeaderboardList items={topPages} accent={A.cyan} emptyLabel="No page views yet — give it a few hours."/>
        </div>
        <div style={{ background: A.panel, border: `1px solid ${A.line}`, borderRadius: 8, padding: 18 }}>
          <SectionLabel>Top referrers</SectionLabel>
          <LeaderboardList items={topRefs} accent={A.magenta} emptyLabel="No referrers logged yet."/>
        </div>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(min(100%,300px),1fr))", gap: 14 }}>
        <div style={{ background: A.panel, border: `1px solid ${A.line}`, borderRadius: 8, padding: 18 }}>
          <SectionLabel>Top locations</SectionLabel>
          <LeaderboardList items={topLocs} accent={A.green} emptyLabel="No country data yet."/>
        </div>
        <div style={{ background: A.panel, border: `1px solid ${A.line}`, borderRadius: 8, padding: 18 }}>
          <SectionLabel>Browsers</SectionLabel>
          <LeaderboardList items={topBrowsers} accent={A.amber} emptyLabel="No browser data yet."/>
        </div>
      </div>
    </div>
  );
}

function RepoStats() {
  const [rows, setRows] = React.useState(null);
  const [repoIndex, setRepoIndex] = React.useState(null); // discovered-repos sidecar
  const [error, setError] = React.useState(null);
  const [loading, setLoading] = React.useState(true);
  const [reloadKey, setReloadKey] = React.useState(0);
  const [sortBy, setSortBy] = React.useState("unique_cloners");
  const [sortDir, setSortDir] = React.useState("desc");
  const [hideZero, setHideZero] = React.useState(true);
  const [search, setSearch] = React.useState("");

  React.useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    Promise.all([
      fetch(dataUrl("traffic.csv"), { cache: "no-store" })
        .then(r => { if (!r.ok) throw new Error(`traffic.csv: ${r.status}`); return r.text(); }),
      fetch(dataUrl("repos.json"), { cache: "no-store" })
        .then(r => r.ok ? r.json() : null)
        .catch(() => null),
    ]).then(([csvText, reposJson]) => {
      if (cancelled) return;
      setRows(parseTrafficCSV(csvText));
      setRepoIndex(reposJson?.repos || null);
      setLoading(false);
    }).catch(e => {
      if (cancelled) return;
      setError(typeof e === "string" ? e : (e && e.message) || "Failed");
      setLoading(false);
    });
    return () => { cancelled = true; };
  }, [reloadKey]);

  if (loading) return <div style={{ padding: 56, color: A.dim, textAlign: "center", fontSize: 13 }}>Loading repo traffic…</div>;
  if (error) return (
    <div style={{ background: "rgba(255,107,107,.06)", border: `1px solid rgba(255,107,107,.2)`, borderRadius: 8, padding: 18, maxWidth: 620 }}>
      <div style={{ color: A.danger, fontSize: 13, marginBottom: 8 }}>Couldn't load data/traffic.csv — {error}</div>
      <Btn ghost size="sm" onClick={() => setReloadKey(k => k + 1)}><span style={{display:"inline-flex",alignItems:"center",gap:6}}>{Ic.refresh} Retry</span></Btn>
    </div>
  );

  // Group CSV rows by repo
  const byRepo = {};
  (rows || []).forEach(r => {
    if (!byRepo[r.repo]) byRepo[r.repo] = [];
    byRepo[r.repo].push({
      date: r.date,
      views: +r.views || 0,
      unique_visitors: +r.unique_visitors || 0,
      clones: +r.clones || 0,
      unique_cloners: +r.unique_cloners || 0,
    });
  });
  Object.values(byRepo).forEach(arr => arr.sort((a, b) => a.date.localeCompare(b.date)));

  function aggregateRepo(name, csvRows, meta) {
    const last30 = (csvRows || []).slice(-30);
    const totals = last30.reduce((a, r) => ({
      views: a.views + r.views,
      unique_visitors: a.unique_visitors + r.unique_visitors,
      clones: a.clones + r.clones,
      unique_cloners: a.unique_cloners + r.unique_cloners,
    }), { views: 0, unique_visitors: 0, clones: 0, unique_cloners: 0 });
    const lastActiveRow = [...(csvRows || [])].reverse().find(r => r.views > 0 || r.clones > 0);
    return {
      name,
      ...totals,
      lastActivity: lastActiveRow?.date || null,
      pushedAt: meta?.pushed_at || null,
      archived: !!meta?.archived,
      stars: meta?.stargazers_count || 0,
      sparkViews: last30.map(r => r.views),
      sparkClones: last30.map(r => r.clones),
    };
  }

  // Master list: union of repo-index (discovered) and CSV (anything with traffic).
  // If repo-index is available we trust it; otherwise fall back to CSV-only.
  let repos;
  if (repoIndex && repoIndex.length) {
    const indexed = new Set();
    repos = repoIndex.map(meta => {
      indexed.add(meta.full_name);
      return aggregateRepo(meta.full_name, byRepo[meta.full_name], meta);
    });
    // Edge case: CSV has rows for a repo no longer in the discovered list
    // (renamed, made private, etc). Surface them anyway, with no metadata.
    Object.keys(byRepo).forEach(name => {
      if (!indexed.has(name)) repos.push(aggregateRepo(name, byRepo[name], null));
    });
  } else {
    repos = Object.entries(byRepo).map(([name, rs]) => aggregateRepo(name, rs, null));
  }

  const totalRepos = repos.length;

  // Filter
  if (hideZero) repos = repos.filter(r => r.views > 0 || r.clones > 0);
  if (search.trim()) {
    const q = search.trim().toLowerCase();
    repos = repos.filter(r => r.name.toLowerCase().includes(q));
  }

  // Sort
  repos.sort((a, b) => {
    let cmp;
    if (sortBy === "name") cmp = a.name.localeCompare(b.name);
    else if (sortBy === "lastActivity") cmp = (a.lastActivity || "").localeCompare(b.lastActivity || "");
    else cmp = (a[sortBy] || 0) - (b[sortBy] || 0);
    return sortDir === "asc" ? cmp : -cmp;
  });

  function toggleSort(col) {
    if (sortBy === col) {
      setSortDir(sortDir === "asc" ? "desc" : "asc");
    } else {
      setSortBy(col);
      setSortDir(col === "name" ? "asc" : "desc");
    }
  }

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 14, flexWrap: "wrap", gap: 12 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10, fontFamily: "JetBrains Mono, monospace", fontSize: 11, color: A.dim, letterSpacing: ".06em", flexWrap: "wrap" }}>
          <span style={{ width: 8, height: 8, borderRadius: 99, background: A.magenta, boxShadow: `0 0 8px ${A.magenta}` }}/>
          <span>{repos.length}</span>
          <span style={{ color: A.dim2 }}>of</span>
          <span>{totalRepos}</span>
          <span>{totalRepos === 1 ? "repo" : "repos"}</span>
          <span style={{ color: A.dim2 }}>·</span>
          <span>github.com page views + clones</span>
          <span style={{ color: A.dim2 }}>·</span>
          <span>last 30 days</span>
        </div>
        <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
          <input
            type="text"
            placeholder="Filter by name…"
            value={search}
            onChange={e => setSearch(e.target.value)}
            style={{ padding: "6px 10px", background: A.bg, border: `1px solid ${A.line2}`, borderRadius: 6, color: A.text, fontSize: 12, fontFamily: "JetBrains Mono, monospace", width: 180 }}
          />
          <label style={{ display: "inline-flex", alignItems: "center", gap: 6, fontSize: 11, color: A.dim, fontFamily: "JetBrains Mono, monospace", cursor: "pointer" }}>
            <input type="checkbox" checked={hideZero} onChange={e => setHideZero(e.target.checked)} style={{ accentColor: A.cyan }}/>
            hide zero-traffic
          </label>
          <Btn ghost size="sm" onClick={() => setReloadKey(k => k + 1)}><span style={{display:"inline-flex",alignItems:"center",gap:6}}>{Ic.refresh} Reload</span></Btn>
        </div>
      </div>

      <div style={{ background: A.panel, border: `1px solid ${A.line}`, borderRadius: 8, overflowX: "auto" }}>
        <div style={{ minWidth: 760 }}>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 90px 90px 90px 110px 200px", alignItems: "center", borderBottom: `1px solid ${A.line}`, background: A.panel2 }}>
          <RepoSortHeader id="name" label="Repo" sortBy={sortBy} sortDir={sortDir} onClick={toggleSort} align="left"/>
          <RepoSortHeader id="views" label="Views" sortBy={sortBy} sortDir={sortDir} onClick={toggleSort} align="right"/>
          <RepoSortHeader id="unique_visitors" label="Unique" sortBy={sortBy} sortDir={sortDir} onClick={toggleSort} align="right"/>
          <RepoSortHeader id="clones" label="Clones" sortBy={sortBy} sortDir={sortDir} onClick={toggleSort} align="right"/>
          <RepoSortHeader id="unique_cloners" label="Uniq cloners" sortBy={sortBy} sortDir={sortDir} onClick={toggleSort} align="right"/>
          <div style={{ padding: "10px 12px", fontFamily: "JetBrains Mono, monospace", fontSize: 10.5, color: A.dim2, letterSpacing: ".12em", textTransform: "uppercase" }}>30-day trend</div>
        </div>

        {repos.length === 0 ? (
          <div style={{ padding: 36, textAlign: "center", color: A.dim2, fontSize: 12 }}>
            {search ? `No repos match "${search}".` : (hideZero ? "No repos with traffic in the last 30 days. Toggle ‘hide zero-traffic’ to see all." : "No data yet.")}
          </div>
        ) : (
          repos.map((r, i) => <RepoStatsRow key={r.name} repo={r} last={i === repos.length - 1}/>)
        )}
        </div>
      </div>

      <div style={{ marginTop: 18, fontSize: 11.5, color: A.dim2, lineHeight: 1.6 }}>
        Note: this is GitHub.com page views of source repos (people viewing the README, code, etc.) — not visits to 626labs.dev. Site-visit analytics live on the <b style={{ color: A.dim }}>Site</b> tab. Repos auto-discovered daily under <code style={{ background: A.panel2, padding: "1px 5px", borderRadius: 3, fontFamily: "JetBrains Mono, monospace", fontSize: 11 }}>estevanhernandez-stack-ed</code> and <code style={{ background: A.panel2, padding: "1px 5px", borderRadius: 3, fontFamily: "JetBrains Mono, monospace", fontSize: 11 }}>626Labs-LLC</code>{repoIndex ? "" : " (discovery sidecar pending — toggle ‘hide zero-traffic’ off after the next workflow run to see every repo)"}.
      </div>
    </div>
  );
}

function RepoSortHeader({ id, label, sortBy, sortDir, onClick, align }) {
  const active = sortBy === id;
  const arrow = active ? (sortDir === "asc" ? "↑" : "↓") : "·";
  return (
    <button
      onClick={() => onClick(id)}
      style={{
        background: "transparent", border: "none", cursor: "pointer",
        padding: "10px 12px",
        color: active ? A.cyan : A.dim2,
        fontFamily: "JetBrains Mono, monospace", fontSize: 10.5,
        letterSpacing: ".12em", textTransform: "uppercase",
        textAlign: align || "left",
        display: "flex", alignItems: "center", gap: 6,
        justifyContent: align === "right" ? "flex-end" : "flex-start",
      }}
    >
      <span>{label}</span>
      <span style={{ color: active ? A.cyan : A.dim2, opacity: active ? 1 : 0.5 }}>{arrow}</span>
    </button>
  );
}

function RepoStatsRow({ repo, last }) {
  // Split "owner/name" into prominent name + dim owner subscript.
  const slashIdx = repo.name.indexOf("/");
  const ownerPart = slashIdx > 0 ? repo.name.slice(0, slashIdx) : null;
  const namePart = slashIdx > 0 ? repo.name.slice(slashIdx + 1) : repo.name;

  const inactive = !repo.views && !repo.clones && !repo.unique_visitors && !repo.unique_cloners;

  const cell = (color, value) => (
    <div style={{
      padding: "0 12px", textAlign: "right", fontFamily: "JetBrains Mono, monospace",
      fontSize: 13, color: value ? color : A.dim2, fontWeight: value ? 500 : 400,
    }}>{value.toLocaleString()}</div>
  );

  const subtitle = [
    ownerPart,
    repo.lastActivity ? `last active ${repo.lastActivity}` : (inactive ? "no traffic in last 30d" : null),
    repo.archived ? "archived" : null,
  ].filter(Boolean).join(" · ");

  return (
    <div style={{
      display: "grid", gridTemplateColumns: "1fr 90px 90px 90px 110px 200px",
      alignItems: "center", padding: "12px 0",
      borderBottom: last ? "none" : `1px solid ${A.line}`,
      opacity: inactive ? 0.6 : 1,
      transition: "background 120ms, opacity 120ms",
    }}>
      <div style={{ padding: "0 12px", minWidth: 0, overflow: "hidden" }}>
        <a href={`https://github.com/${repo.name}`} target="_blank" rel="noopener" style={{
          color: A.text, textDecoration: "none", fontFamily: "JetBrains Mono, monospace",
          fontSize: 13.5, fontWeight: 500,
          display: "inline-flex", alignItems: "center", gap: 6, maxWidth: "100%",
        }} title={repo.name}>
          <span style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{namePart}</span>
          <span style={{ color: A.dim2, fontSize: 10, flexShrink: 0 }}>↗</span>
        </a>
        {subtitle && (
          <div style={{ fontSize: 10.5, color: A.dim2, marginTop: 2, fontFamily: "JetBrains Mono, monospace", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }} title={subtitle}>{subtitle}</div>
        )}
      </div>
      {cell(A.cyan, repo.views)}
      {cell(A.magenta, repo.unique_visitors)}
      {cell(A.green, repo.clones)}
      {cell(A.amber, repo.unique_cloners)}
      <div style={{ padding: "0 12px", display: "flex", flexDirection: "column", gap: 2 }}>
        {inactive ? (
          <div style={{ fontSize: 10, color: A.dim2, fontFamily: "JetBrains Mono, monospace", letterSpacing: ".04em" }}>—</div>
        ) : (
          <>
            <MiniSparkline values={repo.sparkViews} w={180} h={20} color={A.cyan}/>
            <MiniSparkline values={repo.sparkClones} w={180} h={14} color={A.green}/>
          </>
        )}
      </div>
    </div>
  );
}

// ─────────────────────────────────────────────────────────────
// Workflows: every one in the repo, read from GitHub without a key.
// GitHub allows 60 of these reads an hour per network, and one load
// costs about a dozen, so a load is kept for 10 minutes.
// ─────────────────────────────────────────────────────────────
const RUNS_KEY = "626labs.status.runs";
const RUNS_TTL = 10 * 60 * 1000;

async function gh(path) {
  const res = await fetch(`https://api.github.com/repos/${REPO}/${path}`, { headers: { Accept: "application/vnd.github+json" } });
  if (res.status === 403 || res.status === 429) {
    const reset = Number(res.headers.get("x-ratelimit-reset"));
    throw new Error(`GitHub's hourly limit for this network is used up.${reset ? ` It resets at ${new Date(reset * 1000).toLocaleTimeString([], { hour: "numeric", minute: "2-digit" })}.` : ""}`);
  }
  if (!res.ok) throw new Error(`GitHub answered ${res.status}.`);
  return res.json();
}

const slimRun = r => ({
  id: r.id, workflow: r.workflow_id, url: r.html_url, at: r.created_at, event: r.event,
  state: r.status === "completed" ? r.conclusion : r.status, title: r.display_title || "",
});

async function loadWorkflows(force) {
  if (!force) {
    try {
      const saved = JSON.parse(sessionStorage.getItem(RUNS_KEY));
      if (saved && Date.now() - saved.at < RUNS_TTL) return saved;
    } catch {}
  }
  const [list, recent] = await Promise.all([gh("actions/workflows?per_page=100"), gh("actions/runs?per_page=100")]);
  const runs = recent.workflow_runs.map(slimRun);
  const flows = list.workflows
    .filter(w => w.path.startsWith(".github/workflows/"))
    .map(w => ({ id: w.id, name: w.name, file: w.path.split("/").pop(), off: w.state !== "active", runs: runs.filter(r => r.workflow === w.id).slice(0, 10) }));
  // The monthly and weekly ones are older than the last 100 runs.
  await Promise.all(flows.filter(f => !f.runs.length).map(async f => {
    try { f.runs = (await gh(`actions/workflows/${f.id}/runs?per_page=5`)).workflow_runs.map(slimRun); }
    catch { f.unread = true; }
  }));
  const out = { at: Date.now(), flows };
  try { sessionStorage.setItem(RUNS_KEY, JSON.stringify(out)); } catch {}
  return out;
}

const FAILED = ["failure", "timed_out", "startup_failure", "action_required"];
const RUNNING = ["queued", "in_progress", "waiting", "pending", "requested"];
const runTone = state => state === "success" ? A.green : FAILED.includes(state) ? A.danger : RUNNING.includes(state) ? A.amber : A.dim2;
const lastFinished = f => f.runs.find(r => !RUNNING.includes(r.state) && r.state !== "skipped" && r.state !== "cancelled");
const isFailing = f => FAILED.includes(lastFinished(f)?.state);

function WorkflowsView() {
  const [data, setData] = React.useState(null);
  const [error, setError] = React.useState(null);
  const [loading, setLoading] = React.useState(true);
  const load = force => {
    setLoading(true); setError(null);
    loadWorkflows(force).then(setData).catch(e => setError(e.message)).finally(() => setLoading(false));
  };
  React.useEffect(() => load(false), []);

  const flows = data ? [...data.flows].sort((a, b) => isFailing(b) - isFailing(a) || (b.runs[0]?.at || "").localeCompare(a.runs[0]?.at || "")) : [];
  const failing = flows.filter(isFailing).length;
  const unread = flows.filter(f => f.unread).length;
  return (
    <div>
      <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 14, flexWrap: "wrap" }}>
        <div role="status" style={{ fontSize: 13, color: failing ? A.danger : A.text }}>
          {data ? `${failing ? `${failing} failing` : unread ? "None failing that could be read" : "None failing"}, ${flows.length} workflows${unread ? `, ${unread} could not be read` : ""}. Read ${fmtRelative(new Date(data.at).toISOString())}.` : loading ? "Reading GitHub…" : ""}
        </div>
        <div style={{ flex: 1 }}/>
        <Btn ghost size="sm" onClick={() => load(true)} disabled={loading}>{loading ? "Loading…" : "Refresh"}</Btn>
      </div>
      {error && <div role="alert" style={{ padding: "10px 12px", marginBottom: 12, border: `1px solid ${A.danger}`, borderRadius: 6, color: A.danger, fontSize: 12.5 }}>{error}</div>}
      <div style={{ background: A.panel, border: flows.length ? `1px solid ${A.line}` : "none", borderRadius: 8 }}>
        {flows.map((f, i) => {
          const latest = f.runs[0];
          return (
            <div key={f.id} data-workflow={f.file} className="flow" style={{ borderTop: i ? `1px solid ${A.line}` : "none" }}>
              <div style={{ minWidth: 0 }}>
                <a href={`https://github.com/${REPO}/actions/workflows/${f.file}`} target="_blank" rel="noopener" style={{ color: A.text, fontSize: 13, fontWeight: 600, textDecoration: "none" }}>{f.name}</a>
                <div style={{ fontSize: 10.5, color: A.dim, fontFamily: "JetBrains Mono, monospace", marginTop: 2 }}>{f.file}{f.off ? " · turned off" : ""}</div>
              </div>
              <div style={{ display: "flex", gap: 3 }}>
                {f.runs.map(r => (
                  <a key={r.id} href={r.url} target="_blank" rel="noopener"
                     aria-label={`${r.state}, ${new Date(r.at).toLocaleString()}`} title={`${r.state} · ${new Date(r.at).toLocaleString()} · ${r.title}`}
                     style={{ width: 14, height: 18, borderRadius: 2, background: runTone(r.state) }}/>
                ))}
              </div>
              <div style={{ fontSize: 11, color: isFailing(f) ? A.danger : A.dim, fontFamily: "JetBrains Mono, monospace" }}>
                {latest ? `${latest.state.replace(/_/g, " ")} · ${fmtRelative(latest.at)}` : f.unread ? "could not read" : "never run"}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

function SiteStats() {
  const [data, setData] = React.useState(null);
  const [error, setError] = React.useState(null);
  const [reloadKey, setReloadKey] = React.useState(0);
  React.useEffect(() => {
    let cancelled = false;
    setError(null);
    fetch(dataUrl("site-stats.json"), { cache: "no-store" })
      .then(r => { if (!r.ok) throw new Error(`site-stats.json: ${r.status}`); return r.json(); })
      .then(json => { if (!cancelled) setData(json); })
      .catch(e => { if (!cancelled) setError(e.message); });
    return () => { cancelled = true; };
  }, [reloadKey]);
  if (error) return <div role="alert" style={{ padding: 56, color: A.danger, textAlign: "center", fontSize: 13 }}>Failed to load: {error}</div>;
  if (!data) return <div style={{ padding: 56, color: A.dim, textAlign: "center", fontSize: 13 }}>Loading site analytics…</div>;
  return <SiteStatsDashboard data={data} onRefresh={() => setReloadKey(k => k + 1)}/>;
}

const LINKS = [
  ["Site feedback", "https://dash.626labs.dev/site-feedback"],
  ["Open issues", `https://github.com/${REPO}/issues`],
  ["Pull requests", `https://github.com/${REPO}/pulls`],
  ["626 dashboard", "https://dash.626labs.dev/"],
  ["Live site", "/"],
];

function StatusApp() {
  const [tab, setTab] = React.useState("workflows");
  return (
    <div style={{ maxWidth: 1180, margin: "0 auto", padding: "20px 16px 60px", color: A.text, fontFamily: "Inter, system-ui, sans-serif" }}>
      <header style={{ display: "flex", alignItems: "center", gap: 12, flexWrap: "wrap", marginBottom: 18 }}>
        <img src="assets/favicon-admin.png" width="28" height="28" alt=""/>
        <h1 style={{ fontSize: 17, margin: 0, fontWeight: 600 }}>626labs.dev status</h1>
        <div style={{ flex: 1 }}/>
        <nav aria-label="Elsewhere" style={{ display: "flex", gap: 14, flexWrap: "wrap", fontSize: 12.5 }}>
          {LINKS.map(([label, href]) => <a key={href} href={href} style={{ color: A.cyan, textDecoration: "none" }}>{label}</a>)}
        </nav>
      </header>
      <div style={{ marginBottom: 18, overflowX: "auto" }}>
        <TabBar value={tab} onChange={setTab} options={[
          { value: "workflows", label: "Workflows" },
          { value: "store", label: "Store" },
          { value: "site", label: "Site" },
          { value: "repos", label: "Repos" },
        ]}/>
      </div>
      {tab === "workflows" && <WorkflowsView/>}
      {tab === "store" && <StoreStats/>}
      {tab === "site" && <SiteStats/>}
      {tab === "repos" && <RepoStats/>}
    </div>
  );
}
