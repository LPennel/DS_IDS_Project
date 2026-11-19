// Sentinel IDS dashboard
// UI design: Anthony Taayang · real-backend integration (JWT, REST, Circuit Breaker): Saif
// Lead / owner: Lawson Pennel
//
// All data comes from the Backend (port 8000) - which reads through the
// DB Manager REST API (Circuit Breaker protected). Nothing here is mocked.

import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import {
  Activity, AlertTriangle, Bell, CheckCircle2, Cpu, Database, LayoutDashboard,
  LogOut, Menu, Network, Play, Radio, Search, Server, Shield, ShieldAlert, X, Clock3
} from "lucide-react";
import {
  Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis
} from "recharts";
import { api, clearToken, getToken, setToken } from "./services/api";

const REFRESH_MS = 5000; // polling interval (simple; no websockets needed)

const navItems = [
  { id: "overview", label: "Overview", icon: LayoutDashboard },
  { id: "detections", label: "Detections", icon: Activity },
  { id: "alerts", label: "Security alerts", icon: ShieldAlert },
  { id: "system", label: "System status", icon: Network }
];

// ---------- helpers ----------
function fmtTime(value) {
  return value ? String(value).replace("T", " ").slice(0, 19) : "—";
}
function fmtPct(value) {
  return value == null ? "—" : `${(Number(value) * 100).toFixed(1)}%`;
}
function newestFirst(rows, key) {
  return [...rows].sort((a, b) =>
    String(b[key] ?? "").localeCompare(String(a[key] ?? "")) ||
    String(a.event_id).localeCompare(String(b.event_id)));
}
function initials(name) {
  return (name || "?").slice(0, 2).toUpperCase();
}
// Detections per minute (real detection_timestamp values) for the chart
function activitySeries(detections) {
  const buckets = new Map();
  for (const d of detections) {
    const minute = String(d.detection_timestamp ?? "").replace("T", " ").slice(0, 16);
    if (!minute) continue;
    const b = buckets.get(minute) || { time: minute.slice(11), sort: minute, normal: 0, attacks: 0 };
    if (d.prediction === "ATTACK") b.attacks += 1; else b.normal += 1;
    buckets.set(minute, b);
  }
  return [...buckets.values()].sort((a, b) => a.sort.localeCompare(b.sort)).slice(-12);
}
const breakerTone = (s) => (s === "CLOSED" ? "green" : s === "OPEN" ? "red" : "amber");

function Badge({ children, tone = "neutral" }) {
  return <span className={`badge badge-${tone}`}><span className="badge-dot" />{children}</span>;
}
function StatCard({ label, value, detail, icon: Icon, tone = "blue" }) {
  return (
    <article className="stat-card">
      <div className={`stat-icon ${tone}`}><Icon size={19} /></div>
      <div className="stat-label">{label}</div>
      <div className="stat-value">{value}</div>
      <div className="stat-detail">{detail}</div>
    </article>
  );
}
function EmptyState({ message }) {
  return <div className="empty-state">{message}</div>;
}
function DataTable({ columns, rows, emptyMessage, rowKey }) {
  if (!rows?.length) return <EmptyState message={emptyMessage || "No records found."} />;
  return (
    <div className="table-wrap">
      <table>
        <thead><tr>{columns.map((c) => <th key={c.key}>{c.label}</th>)}</tr></thead>
        <tbody>{rows.map((row, i) => (
          <tr key={row[rowKey] || i}>{columns.map((c) =>
            <td key={c.key}>{c.render ? c.render(row[c.key], row) : row[c.key] ?? "—"}</td>)}</tr>
        ))}</tbody>
      </table>
    </div>
  );
}

const detectionColumns = [
  { key: "detection_id", label: "Detection" },
  { key: "event_id", label: "Event ID" },
  { key: "prediction", label: "Classification", render: (v) => <Badge tone={v === "ATTACK" ? "red" : "green"}>{v}</Badge> },
  { key: "confidence", label: "Confidence", render: fmtPct },
  { key: "detection_timestamp", label: "Detected", render: fmtTime },
  { key: "received_at", label: "Stored", render: fmtTime }
];
const alertColumns = [
  { key: "alert_id", label: "Alert ID" },
  { key: "event_id", label: "Event ID" },
  { key: "prediction", label: "Classification", render: (v) => <Badge tone="red">{v}</Badge> },
  { key: "confidence", label: "Confidence", render: fmtPct },
  { key: "alert_timestamp", label: "Alert raised", render: fmtTime },
  { key: "received_at", label: "Stored", render: fmtTime }
];

// ---------- login ----------
function LoginScreen({ onLogin, notice }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setBusy(true); setError("");
    try {
      const result = await api.login(username.trim(), password);
      onLogin(result.access_token);
    } catch (err) {
      setError(err.message);
    } finally {
      setPassword(""); setBusy(false);
    }
  }

  return (
    <div className="login-screen">
      <form className="login-card" onSubmit={submit}>
        <div className="login-brand"><Shield size={28} /> SENTINEL<span>IDS</span></div>
        <div className="eyebrow">DISTRIBUTED NETWORK INTRUSION DETECTION</div>
        <h1>Security analyst sign in</h1>
        <p>Access the network monitoring and alerting dashboard.</p>
        {notice && <div className="notice-banner">{notice}</div>}
        <label htmlFor="login-user">Username</label>
        <input id="login-user" autoComplete="username" value={username} onChange={(e) => setUsername(e.target.value)} required />
        <label htmlFor="login-pass">Password</label>
        <input id="login-pass" type="password" autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} required />
        {error && <div className="error-banner" role="alert">{error}</div>}
        <button className="primary-button login-submit" type="submit" disabled={busy}>
          {busy ? "Signing in..." : "Sign in"}
        </button>
        <small>Authenticated by the Backend (JWT, 60 min). Passwords are stored only as bcrypt hashes.</small>
      </form>
    </div>
  );
}

// ---------- app ----------
export default function App() {
  const [authenticated, setAuthenticated] = useState(Boolean(getToken()));
  const [loginNotice, setLoginNotice] = useState("");

  function handleLogin(token) { setToken(token); setLoginNotice(""); setAuthenticated(true); }
  function handleLogout(reason = "") { clearToken(); setLoginNotice(reason); setAuthenticated(false); }

  return authenticated
    ? <Dashboard onLogout={handleLogout} />
    : <LoginScreen onLogin={handleLogin} notice={loginNotice} />;
}

function Dashboard({ onLogout }) {
  const [active, setActive] = useState("overview");
  const [mobileOpen, setMobileOpen] = useState(false);
  const [user, setUser] = useState(null);
  const [events, setEvents] = useState([]);
  const [detections, setDetections] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [breaker, setBreaker] = useState(null);
  const [backendUp, setBackendUp] = useState(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [lastUpdated, setLastUpdated] = useState(null);
  const [loading, setLoading] = useState(true);
  const [simBusy, setSimBusy] = useState(false);
  const [query, setQuery] = useState("");
  const [classificationFilter, setClassificationFilter] = useState("All");
  const loggingOut = useRef(false);

  const authFailed = useCallback((err) => {
    if (err.status === 401 && !loggingOut.current) {
      loggingOut.current = true;
      onLogout("Your session has expired. Please sign in again.");
      return true;
    }
    return false;
  }, [onLogout]);

  const loadData = useCallback(async () => {
    api.breakerStatus().then((s) => { setBreaker(s); setBackendUp(true); })
      .catch(() => { setBreaker(null); setBackendUp(false); });
    try {
      const [ev, det, al] = await Promise.all([api.networkEvents(), api.detections(), api.alerts()]);
      setEvents(ev.events ?? []);
      setDetections(det.detections ?? []);
      setAlerts(al.alerts ?? []);
      setError("");
      setLastUpdated(new Date());
    } catch (err) {
      if (!authFailed(err)) setError(err.message); // e.g. 503 from Circuit Breaker: keep last data
    } finally {
      setLoading(false);
    }
  }, [authFailed]);

  useEffect(() => {
    api.me().then(setUser).catch(authFailed);
    loadData();
    const timer = window.setInterval(loadData, REFRESH_MS);
    return () => window.clearInterval(timer);
  }, [loadData, authFailed]);

  async function runSimulation() {
    setSimBusy(true); setNotice("");
    try {
      const r = await api.simulate();
      setNotice(`Published ${r.published_count} UNSW-NB15 demo events (${r.events.join(", ")}) to network.events. Results appear in a few seconds.`);
      setTimeout(loadData, 3000);
    } catch (err) {
      if (!authFailed(err)) setNotice(`Simulation failed: ${err.message}`);
    } finally {
      setSimBusy(false);
    }
  }

  const attacks = detections.filter((d) => d.prediction === "ATTACK").length;
  const normal = detections.filter((d) => d.prediction === "NORMAL").length;
  const activity = useMemo(() => activitySeries(detections), [detections]);
  const state = breaker?.state ?? "UNKNOWN";

  const q = query.toLowerCase();
  const filteredDetections = useMemo(() => newestFirst(detections, "detection_timestamp")
    .filter((d) => [d.detection_id, d.event_id, d.prediction].join(" ").toLowerCase().includes(q))
    .filter((d) => classificationFilter === "All" || d.prediction === classificationFilter),
    [detections, q, classificationFilter]);
  const filteredAlerts = useMemo(() => newestFirst(alerts, "alert_timestamp")
    .filter((a) => [a.alert_id, a.event_id].join(" ").toLowerCase().includes(q)),
    [alerts, q]);

  const pageTitle = navItems.find((n) => n.id === active)?.label || "Overview";
  const go = (id) => { setActive(id); setMobileOpen(false); setQuery(""); };

  return (
    <div className="app-shell">
      {mobileOpen && <button className="mobile-scrim" onClick={() => setMobileOpen(false)} aria-label="Close menu" />}
      <aside className={`sidebar ${mobileOpen ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-mark"><Shield size={21} /></div>
          <div><div className="brand-name">SENTINEL<span>IDS</span></div><div className="brand-caption">DISTRIBUTED SECURITY</div></div>
          <button className="icon-button mobile-close" onClick={() => setMobileOpen(false)} aria-label="Close menu"><X size={18} /></button>
        </div>
        <div className="workspace-label">WORKSPACE</div>
        <nav className="nav-list">
          {navItems.map(({ id, label, icon: Icon }) => (
            <button key={id} className={`nav-item ${active === id ? "active" : ""}`} onClick={() => go(id)}>
              <Icon size={18} /><span>{label}</span>
              {id === "alerts" && alerts.length > 0 && <span className="nav-count">{alerts.length}</span>}
            </button>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="node-health">
            <div className="node-health-top"><span>DB MANAGER LINK</span><Database size={15} /></div>
            <div className="node-health-value">Circuit breaker: <b>{state}</b></div>
            <div className="health-track"><span className={`track-${breakerTone(state)}`} style={{ width: state === "CLOSED" ? "100%" : state === "HALF_OPEN" ? "50%" : "8%" }} /></div>
          </div>
          <button className="nav-item" onClick={() => onLogout("You have signed out.")}><LogOut size={18} /><span>Sign out</span></button>
          <div className="profile">
            <div className="avatar">{initials(user?.username)}</div>
            <div className="profile-text"><strong>{user?.username ?? "…"}</strong><span>Security analyst · {user?.user_id ?? ""}</span></div>
          </div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="topbar-left">
            <button className="icon-button mobile-menu" onClick={() => setMobileOpen(true)} aria-label="Open menu"><Menu size={20} /></button>
            <div className="breadcrumb">Security operations <span>/</span> <strong>{pageTitle}</strong></div>
          </div>
          <div className="topbar-right">
            <div className="environment">
              <span className={`live-dot dot-${breakerTone(state)}`} /> DB LINK: {state}
            </div>
            <button className="icon-button notification-button" title="View alerts" onClick={() => go("alerts")}>
              <Bell size={18} />{alerts.length > 0 && <i />}
            </button>
            <div className="top-avatar">{initials(user?.username)}</div>
          </div>
        </header>

        <div className="content">
          <div className="page-heading">
            <div>
              <div className="eyebrow">INTRUSION DETECTION & RESPONSE</div>
              <h1>{active === "overview" ? "Security overview" : pageTitle}</h1>
              <p>{active === "overview" ? "Events classified by the Random Forest model and the alerts raised for attacks." :
                active === "detections" ? "Every network event classified by the ML detection service." :
                active === "alerts" ? "Security alerts raised by the Alert Service for ATTACK predictions." :
                "Live state of the Backend and its link to the DB Manager."}</p>
            </div>
            <button className="refresh-button" onClick={() => { setLoading(true); loadData(); }}><Activity size={16} /> Refresh data</button>
          </div>

          {error && <div className="error-banner" role="alert"><AlertTriangle size={16} />
            Data unavailable: {error}.{lastUpdated ? ` Showing last known data from ${lastUpdated.toLocaleTimeString()}.` : ""}</div>}
          {notice && <div className="notice-banner">{notice}</div>}

          {active === "overview" && <>
            <div className="stats-grid">
              <StatCard label="Network events" value={events.length} detail="Stored in NETWORK_EVENT" icon={Activity} tone="blue" />
              <StatCard label="Attacks detected" value={attacks} detail="Classified ATTACK by the model" icon={ShieldAlert} tone="red" />
              <StatCard label="Normal traffic" value={normal} detail="Classified NORMAL by the model" icon={CheckCircle2} tone="green" />
              <StatCard label="Security alerts" value={alerts.length} detail="Raised by the Alert Service" icon={Bell} tone="amber" />
            </div>

            <div className="overview-grid">
              <section className="panel chart-panel">
                <div className="panel-heading"><div><h2>Detection activity</h2><p>Detections per minute: normal traffic vs attacks</p></div><span className="panel-period"><Clock3 size={14} /> Last 12 minutes with data</span></div>
                <div className="chart-legend"><span><i className="legend-blue" /> Normal traffic</span><span><i className="legend-red" /> Attacks</span></div>
                <div className="chart-area">
                  {activity.length ? <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={activity} margin={{ top: 8, right: 8, left: -18, bottom: 0 }} barGap={4}>
                      <CartesianGrid stroke="#202c3d" strokeDasharray="3 4" vertical={false} />
                      <XAxis dataKey="time" tick={{ fill: "#8290a4", fontSize: 11 }} axisLine={false} tickLine={false} />
                      <YAxis allowDecimals={false} tick={{ fill: "#8290a4", fontSize: 11 }} axisLine={false} tickLine={false} />
                      <Tooltip cursor={{ fill: "#1a2738" }} contentStyle={{ background: "#111c2c", border: "1px solid #2b3a4f", borderRadius: 10, color: "#e8eef7" }} />
                      <Bar dataKey="normal" name="Normal" fill="#4299e1" radius={[4, 4, 0, 0]} maxBarSize={36} />
                      <Bar dataKey="attacks" name="Attacks" fill="#ef6262" radius={[4, 4, 0, 0]} maxBarSize={36} />
                    </BarChart>
                  </ResponsiveContainer> : <EmptyState message="No detections yet. Run a simulation." />}
                </div>
              </section>

              <section className="panel system-panel">
                <div className="panel-heading"><div><h2>System status</h2><p>Measured live by the dashboard</p></div><Badge tone={backendUp ? "green" : "red"}>{backendUp ? "Online" : "Unreachable"}</Badge></div>
                <div className="system-status-row"><div className="system-status-icon"><Server size={18} /></div><div><strong>Backend API</strong><span>FastAPI · JWT · port 8000</span></div><Badge tone={backendUp ? "green" : "red"}>{backendUp ? "Online" : "Down"}</Badge></div>
                <div className="system-status-row"><div className="system-status-icon"><Database size={18} /></div><div><strong>DB Manager link</strong><span>REST via Circuit Breaker</span></div><Badge tone={breakerTone(state)}>{state}</Badge></div>
                <div className="system-status-row"><div className="system-status-icon"><Cpu size={18} /></div><div><strong>ML detections stored</strong><span>Random Forest · 12 features</span></div><Badge tone="blue">{detections.length}</Badge></div>
                <div className="detection-rate"><div><span>Attack share of classified events</span><strong>{detections.length ? `${((attacks / detections.length) * 100).toFixed(0)}%` : "—"}</strong></div>
                  <div className="health-track"><span style={{ width: `${detections.length ? (attacks / detections.length) * 100 : 0}%` }} /></div>
                  <small>Share of ATTACK predictions, not a model accuracy figure</small></div>
              </section>
            </div>

            <div className="lower-grid">
              <section className="panel">
                <div className="panel-heading"><div><h2>Recent detections</h2><p>Latest classified network events</p></div><button className="text-button" onClick={() => go("detections")}>View all <span>→</span></button></div>
                <DataTable rowKey="detection_id" rows={newestFirst(detections, "detection_timestamp").slice(0, 5)} emptyMessage="No detections yet."
                  columns={[detectionColumns[1], detectionColumns[2], detectionColumns[3], detectionColumns[4]]} />
              </section>
              <section className="panel">
                <div className="panel-heading"><div><h2>Latest alerts</h2><p>ATTACK events requiring review</p></div><button className="text-button" onClick={() => go("alerts")}>View all <span>→</span></button></div>
                <div className="alert-list">
                  {alerts.length === 0 ? <EmptyState message="No alerts yet." /> :
                    newestFirst(alerts, "alert_timestamp").slice(0, 5).map((a) => (
                      <div className="alert-row" key={a.alert_id}>
                        <div className="alert-symbol critical"><AlertTriangle size={16} /></div>
                        <div className="alert-info"><strong>{a.alert_id} · Attack detected on {a.event_id}</strong><span>{fmtTime(a.alert_timestamp)} · confidence {fmtPct(a.confidence)}</span></div>
                        <Badge tone="red">{a.prediction}</Badge>
                      </div>))}
                </div>
              </section>
            </div>

            <section className="panel simulation-panel">
              <div className="simulation-copy"><div className="simulation-icon"><Radio size={20} /></div>
                <div><h2>Traffic simulation</h2><p>Replays 5 UNSW-NB15 demo records: Backend → Redis → ML → Alert Service → DB Manager.</p></div></div>
              <div className="simulation-actions">
                <Badge tone={simBusy ? "amber" : "neutral"}>{simBusy ? "Publishing" : "Ready"}</Badge>
                <button className="primary-button" onClick={runSimulation} disabled={simBusy}><Play size={15} fill="currentColor" /> Run simulation</button>
              </div>
            </section>
          </>}

          {active === "detections" && <section className="panel page-panel">
            <div className="panel-heading"><div><h2>Network detections</h2><p>{detections.length} classified events</p></div>
              <div className="table-controls">
                <select aria-label="Classification filter" value={classificationFilter} onChange={(e) => setClassificationFilter(e.target.value)}>
                  <option value="All">All</option><option value="ATTACK">Attack</option><option value="NORMAL">Normal</option>
                </select>
                <div className="search-box"><Search size={16} /><input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search event or detection ID..." /></div>
              </div></div>
            <DataTable rowKey="detection_id" rows={filteredDetections} emptyMessage="No detections match your search." columns={detectionColumns} />
          </section>}

          {active === "alerts" && <section className="panel page-panel">
            <div className="panel-heading"><div><h2>Security alerts</h2><p>{alerts.length} alert records</p></div>
              <div className="table-controls"><div className="search-box"><Search size={16} /><input value={query} onChange={(e) => setQuery(e.target.value)} placeholder="Search alert or event ID..." /></div></div></div>
            <DataTable rowKey="alert_id" rows={filteredAlerts} emptyMessage="No alerts match your search." columns={alertColumns} />
          </section>}

          {active === "system" && <section className="panel page-panel">
            <div className="panel-heading"><div><h2>System status</h2><p>Values read live from the Backend</p></div></div>
            <DataTable rowKey="item" columns={[{ key: "item", label: "Component" }, { key: "value", label: "State" }, { key: "detail", label: "Detail" }]} rows={[
              { item: "Backend API (8000)", value: <Badge tone={backendUp ? "green" : "red"}>{backendUp ? "Online" : "Unreachable"}</Badge>, detail: "FastAPI, JWT-protected routes" },
              { item: "Circuit breaker → DB Manager", value: <Badge tone={breakerTone(state)}>{state}</Badge>, detail: breaker ? `failures ${breaker.failure_count}/${breaker.failure_threshold} · recovery ${breaker.recovery_timeout_seconds} s${breaker.retry_in_seconds != null ? ` · retry in ${breaker.retry_in_seconds} s` : ""}` : "—" },
              { item: "Last state change", value: breaker?.last_state_change ? fmtTime(breaker.last_state_change) : "—", detail: "Logged by the Backend" },
              { item: "Last data refresh", value: lastUpdated ? lastUpdated.toLocaleTimeString() : "—", detail: `Auto-refresh every ${REFRESH_MS / 1000} s` },
              { item: "Signed in as", value: user?.username ?? "—", detail: `JWT user ${user?.user_id ?? ""}` },
            ]} />
          </section>}

          <footer className="footer">
            <span>Dashboard → Backend (JWT, Circuit Breaker) → DB Manager REST → MySQL</span>
            <span><span className={`live-dot dot-${breakerTone(state)}`} /> {loading ? "Updating..." : lastUpdated ? `Updated ${lastUpdated.toLocaleTimeString()}` : "Waiting for data"}</span>
          </footer>
        </div>
      </main>
    </div>
  );
}
