import { useEffect, useMemo, useState } from "react";
import React from 'react';
import {
  Activity, AlertTriangle, Bell, CheckCircle2, ChevronDown, CircleHelp,
  Command, Cpu, LayoutDashboard, LogOut, Menu, Network, Play, Radio,
  Search, Settings, Shield, ShieldAlert, Square, Wifi, X, Clock3
} from "lucide-react";
import {
  Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis
} from "recharts";
import {
  USE_MOCK_DATA, getActivity, getAlerts, getDetections, getNodes, mockReplayTick, updateAlertStatus,
  getSummary, startSimulation, stopSimulation
} from "./services/api";

const navItems = [
  { id: "overview", label: "Overview", icon: LayoutDashboard },
  { id: "detections", label: "Detections", icon: Activity },
  { id: "alerts", label: "Security alerts", icon: ShieldAlert },
  { id: "nodes", label: "Distributed nodes", icon: Network }
];

function formatNumber(value) {
  return new Intl.NumberFormat().format(value ?? 0);
}
function timeLabel(value) {
  return new Date(value).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}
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
function DataTable({ columns, rows, emptyMessage }) {
  if (!rows?.length) return <EmptyState message={emptyMessage || "No records found."} />;
  return (
    <div className="table-wrap">
      <table>
        <thead><tr>{columns.map((c) => <th key={c.key}>{c.label}</th>)}</tr></thead>
        <tbody>{rows.map((row, i) => (
          <tr key={row.id || i}>{columns.map((c) => <td key={c.key}>{c.render ? c.render(row[c.key], row) : row[c.key] ?? "—"}</td>)}</tr>
        ))}</tbody>
      </table>
    </div>
  );
}

export default function App() {
  const [authenticated, setAuthenticated] = useState(() => USE_MOCK_DATA ? sessionStorage.getItem("ids_demo_session") === "true" : !!localStorage.getItem("ids_access_token"));
  const [loginName, setLoginName] = useState("analyst");
  const [loginPassword, setLoginPassword] = useState("");
  const [loginError, setLoginError] = useState("");
  const [classificationFilter, setClassificationFilter] = useState("All");
  const [severityFilter, setSeverityFilter] = useState("All");
  const [active, setActive] = useState("overview");
  const [mobileOpen, setMobileOpen] = useState(false);
  const [summary, setSummary] = useState(null);
  const [detections, setDetections] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [nodes, setNodes] = useState([]);
  const [activity, setActivity] = useState([]);
  const [query, setQuery] = useState("");
  const [simulation, setSimulation] = useState("idle");
  const [notice, setNotice] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadData() {
    try {
      const [s, d, a, n, chart] = await Promise.all([
        getSummary(), getDetections(), getAlerts(), getNodes(), getActivity()
      ]);
      setSummary(s); setDetections(Array.isArray(d) ? d : d.items || []);
      setAlerts(Array.isArray(a) ? a : a.items || []);
      setNodes(Array.isArray(n) ? n : n.items || []);
      setActivity(Array.isArray(chart) ? chart : chart.items || []);
      setError("");
    } catch (e) {
      setError("Could not load IDS data. Check the API URL and backend availability.");
    } finally { setLoading(false); }
  }

  useEffect(() => { if (authenticated) loadData(); }, [authenticated]);
  useEffect(() => {
    if (!authenticated || simulation !== "running" || !USE_MOCK_DATA) return;
    const timer = window.setInterval(() => { mockReplayTick(); loadData(); }, 1400);
    return () => window.clearInterval(timer);
  }, [authenticated, simulation]);
  async function changeAlert(id, status) {
    try { await updateAlertStatus(id, status); await loadData(); setNotice(`Alert ${id} marked ${status}.`); }
    catch { setNotice("Unable to update alert. Check the API configuration."); }
  }
  function logout() { sessionStorage.removeItem("ids_demo_session"); localStorage.removeItem("ids_access_token"); setAuthenticated(false); setSimulation("idle"); }
  function login(e) {
    e.preventDefault();
    if (!USE_MOCK_DATA) { setLoginError("API authentication requires the backend. Use demo mode until it is available."); return; }
    if (!loginName.trim() || !loginPassword.trim()) { setLoginError("Enter a username and password to open the demo."); return; }
    sessionStorage.setItem("ids_demo_session", "true"); setAuthenticated(true); setLoginError("");
  }

  const filteredDetections = useMemo(() => detections.filter((d) =>
    [d.id, d.sourceIp, d.destinationIp, d.type, d.classification, d.node]
      .join(" ").toLowerCase().includes(query.toLowerCase())
  ).filter(d => classificationFilter === "All" || d.classification === classificationFilter), [detections, query, classificationFilter]);
  const filteredAlerts = useMemo(() => alerts.filter((a) =>
    [a.id, a.title, a.sourceIp, a.severity, a.status]
      .join(" ").toLowerCase().includes(query.toLowerCase())
  ).filter(a => severityFilter === "All" || a.severity === severityFilter), [alerts, query, severityFilter]);

  async function handleSimulation(action) {
    setNotice("");
    try {
      if (action === "start") { await startSimulation(); setSimulation("running"); }
      else { await stopSimulation(); setSimulation("idle"); }
      setNotice(USE_MOCK_DATA
        ? `Demo replay ${action === "start" ? "started" : "stopped"}. Generated events are simulated, not real traffic.`
        : `Simulation ${action === "start" ? "start" : "stop"} request sent.`);
    } catch {
      setNotice("The simulation request failed. Check the backend endpoint.");
    }
  }

  const pageTitle = navItems.find((n) => n.id === active)?.label || "Overview";
  const attackCount = summary?.attacks ?? 0;
  const normalCount = summary?.normal ?? 0;

  if (!authenticated) return <div className="login-screen"><form className="login-card" onSubmit={login}>
    <div className="login-brand"><Shield size={28}/> SENTINEL<span>IDS</span></div>
    <div className="eyebrow">DISTRIBUTED NETWORK INTRUSION DETECTION</div>
    <h1>Security analyst sign in</h1><p>Access the network monitoring and alerting dashboard.</p>
    <label htmlFor="login-user">Username</label><input id="login-user" autoComplete="username" value={loginName} onChange={e=>setLoginName(e.target.value)}/>
    <label htmlFor="login-pass">Password</label><input id="login-pass" type="password" autoComplete="current-password" value={loginPassword} onChange={e=>setLoginPassword(e.target.value)}/>
    {loginError && <div className="error-banner">{loginError}</div>}
    <button className="primary-button login-submit" type="submit">Enter demo dashboard</button>
    <small>DEMO AUTHENTICATION ONLY · Any nonempty username/password works. No real JWT is issued.</small>
  </form></div>;
  return (
    <div className="app-shell">
      {mobileOpen && <button className="mobile-scrim" onClick={() => setMobileOpen(false)} aria-label="Close menu" />}
      <aside className={`sidebar ${mobileOpen ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-mark"><Shield size={21} /></div>
          <div><div className="brand-name">SENTINEL<span>IDS</span></div><div className="brand-caption">DISTRIBUTED SECURITY</div></div>
          <button className="icon-button mobile-close" onClick={() => setMobileOpen(false)} aria-label="Close menu"><X size={18}/></button>
        </div>
        <div className="workspace-label">WORKSPACE</div>
        <nav className="nav-list">
          {navItems.map(({ id, label, icon: Icon }) => (
            <button key={id} className={`nav-item ${active === id ? "active" : ""}`} onClick={() => { setActive(id); setMobileOpen(false); }}>
              <Icon size={18}/><span>{label}</span>
              {id === "alerts" && alerts.filter(a => a.status !== "Resolved").length > 0 &&
                <span className="nav-count">{alerts.filter(a => a.status !== "Resolved").length}</span>}
            </button>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="node-health">
            <div className="node-health-top"><span>NETWORK HEALTH</span><Wifi size={15}/></div>
            <div className="node-health-value">{summary ? `${summary.nodesOnline}/${summary.nodesTotal} nodes online` : "Checking nodes..."}</div>
            <div className="health-track"><span style={{width: `${summary?.nodesTotal ? (summary.nodesOnline / summary.nodesTotal) * 100 : 0}%`}}/></div>
          </div>
          <button className="nav-item" onClick={logout}><LogOut size={18}/><span>Sign out</span></button>
          <div className="profile">
            <div className="avatar">AD</div><div className="profile-text"><strong>IDS Administrator</strong><span>Security analyst</span></div><ChevronDown size={15}/>
          </div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="topbar-left">
            <button className="icon-button mobile-menu" onClick={() => setMobileOpen(true)} aria-label="Open menu"><Menu size={20}/></button>
            <div className="breadcrumb">Security operations <span>/</span> <strong>{pageTitle}</strong></div>
          </div>
          <div className="topbar-right">
            <div className="environment"><span className="live-dot"/> {USE_MOCK_DATA ? "DEMO ENVIRONMENT" : "CONNECTED ENVIRONMENT"}</div>
            <button className="icon-button" title="Demo help" onClick={()=>setNotice("Demo: start replay to generate sample events; review detections and update alerts. No live traffic is monitored.")}><CircleHelp size={18}/></button>
            <button className="icon-button notification-button" title="View alerts" onClick={()=>setActive("alerts")}><Bell size={18}/><i/></button>
            <div className="top-avatar">AD</div>
          </div>
        </header>

        <div className="content">
          <div className="page-heading">
            <div><div className="eyebrow">INTRUSION DETECTION & RESPONSE</div><h1>{active === "overview" ? "Security overview" : pageTitle}</h1>
              <p>{active === "overview" ? "Monitor network activity and identify threats across your distributed sensors." :
                active === "detections" ? "Inspect traffic events classified by the detection engine." :
                active === "alerts" ? "Review and investigate suspicious activity detected across the network." :
                "Monitor the health and activity of distributed IDS sensors."}</p></div>
            <button className="refresh-button" onClick={() => { setLoading(true); loadData(); }}><Activity size={16}/> Refresh data</button>
          </div>

          {USE_MOCK_DATA && <div className="demo-banner"><span className="demo-indicator"/> DEMO DATA <span>—</span> Displayed records are sample data and are not live security telemetry.</div>}
          {error && <div className="error-banner"><AlertTriangle size={16}/>{error}</div>}
          {notice && <div className="notice-banner">{notice}</div>}

          {active === "overview" && <>
            <div className="stats-grid">
              <StatCard label="Total network events" value={formatNumber(summary?.totalEvents)} detail="Events processed" icon={Activity} tone="blue"/>
              <StatCard label="Attacks detected" value={formatNumber(attackCount)} detail="Classified as malicious" icon={ShieldAlert} tone="red"/>
              <StatCard label="Normal traffic" value={formatNumber(normalCount)} detail="Classified as benign" icon={CheckCircle2} tone="green"/>
              <StatCard label="Active alerts" value={formatNumber(summary?.activeAlerts)} detail="Require attention" icon={Bell} tone="amber"/>
            </div>
            <div className="overview-grid">
              <section className="panel chart-panel">
                <div className="panel-heading"><div><h2>Detection activity</h2><p>Normal traffic compared with detected attacks</p></div><span className="panel-period"><Clock3 size={14}/> Last 7 hours</span></div>
                <div className="chart-legend"><span><i className="legend-blue"/> Normal traffic</span><span><i className="legend-red"/> Attacks</span></div>
                <div className="chart-area">
                  {activity.length ? <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={activity} margin={{top: 8, right: 8, left: -18, bottom: 0}}>
                      <defs>
                        <linearGradient id="normalFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#4299e1" stopOpacity={0.22}/><stop offset="100%" stopColor="#4299e1" stopOpacity={0}/></linearGradient>
                        <linearGradient id="attackFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#ef6262" stopOpacity={0.18}/><stop offset="100%" stopColor="#ef6262" stopOpacity={0}/></linearGradient>
                      </defs>
                      <CartesianGrid stroke="#202c3d" strokeDasharray="3 4" vertical={false}/>
                      <XAxis dataKey="time" tick={{fill:"#8290a4",fontSize:11}} axisLine={false} tickLine={false}/>
                      <YAxis tick={{fill:"#8290a4",fontSize:11}} axisLine={false} tickLine={false}/>
                      <Tooltip contentStyle={{background:"#111c2c",border:"1px solid #2b3a4f",borderRadius:10,color:"#e8eef7"}}/>
                      <Area type="monotone" dataKey="normal" name="Normal" stroke="#4299e1" strokeWidth={2} fill="url(#normalFill)"/>
                      <Area type="monotone" dataKey="attacks" name="Attacks" stroke="#ef6262" strokeWidth={2} fill="url(#attackFill)"/>
                    </AreaChart>
                  </ResponsiveContainer> : <EmptyState message="No activity data available."/>}
                </div>
              </section>
              <section className="panel system-panel">
                <div className="panel-heading"><div><h2>System status</h2><p>Distributed detection infrastructure</p></div><Badge tone="blue">Demo services</Badge></div>
                <div className="system-status-row"><div className="system-status-icon"><Network size={18}/></div><div><strong>Detection network</strong><span>Distributed sensors</span></div><Badge tone="blue">Simulated</Badge></div>
                <div className="system-status-row"><div className="system-status-icon"><Cpu size={18}/></div><div><strong>ML detection engine</strong><span>Classification service</span></div><Badge tone="blue">Simulated</Badge></div>
                <div className="system-status-row"><div className="system-status-icon"><DatabaseIcon/></div><div><strong>Data service</strong><span>Event persistence</span></div><Badge tone="blue">Mock store</Badge></div>
                <div className="detection-rate"><div><span>Detection confidence</span><strong>{summary?.detectionRate ?? "—"}%</strong></div><div className="health-track"><span style={{width:`${summary?.detectionRate ?? 0}%`}}/></div><small>Value supplied by dashboard summary</small></div>
              </section>
            </div>
            <div className="lower-grid">
              <section className="panel">
                <div className="panel-heading"><div><h2>Recent detections</h2><p>Latest classified network events</p></div><button className="text-button" onClick={() => setActive("detections")}>View all <span>→</span></button></div>
                <DataTable rows={detections.slice(0,4)} columns={[
                  {key:"id",label:"Event ID"},{key:"type",label:"Event type"},
                  {key:"sourceIp",label:"Source IP"},
                  {key:"classification",label:"Result",render:v=><Badge tone={v === "Attack" ? "red" : "green"}>{v}</Badge>}
                ]}/>
              </section>
              <section className="panel">
                <div className="panel-heading"><div><h2>Latest alerts</h2><p>Events requiring review</p></div><button className="text-button" onClick={() => setActive("alerts")}>View all <span>→</span></button></div>
                <div className="alert-list">{alerts.slice(0,4).map(a=><div className="alert-row" key={a.id}><div className={`alert-symbol ${a.severity?.toLowerCase()}`}><AlertTriangle size={16}/></div><div className="alert-info"><strong>{a.title}</strong><span>{a.sourceIp} · {a.time}</span></div><Badge tone={a.severity === "Critical" ? "red" : a.severity === "High" ? "amber" : "neutral"}>{a.severity}</Badge></div>)}</div>
              </section>
            </div>
            <section className="panel simulation-panel">
              <div className="simulation-copy"><div className="simulation-icon"><Radio size={20}/></div><div><h2>Dataset simulation</h2><p>Generate simulated UNSW-NB15-style binary classification events. Not actual dataset replay.</p></div></div>
              <div className="simulation-actions"><Badge tone={simulation === "running" ? "green" : "neutral"}>{simulation === "running" ? "Running" : "Idle"}</Badge><button className="primary-button" onClick={()=>handleSimulation("start")} disabled={simulation === "running"}><Play size={15} fill="currentColor"/> Start replay</button><button className="secondary-button" onClick={()=>handleSimulation("stop")} disabled={simulation !== "running"}><Square size={14} fill="currentColor"/> Stop</button></div>
            </section>
          </>}

          {active === "detections" && <section className="panel page-panel">
            <div className="panel-heading"><div><h2>Network detections</h2><p>{detections.length} recorded events</p></div><div className="table-controls"><select aria-label="Classification filter" value={classificationFilter} onChange={e=>setClassificationFilter(e.target.value)}><option>All</option><option>Normal</option><option>Attack</option></select><div className="search-box"><Search size={16}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search events, IPs, types..."/></div></div></div>
            <DataTable rows={filteredDetections} emptyMessage="No detections match your search." columns={[
              {key:"id",label:"Event ID"},{key:"timestamp",label:"Timestamp",render:v=>v ? timeLabel(v) : "—"},
              {key:"sourceIp",label:"Source IP"},{key:"destinationIp",label:"Destination IP"},
              {key:"type",label:"Event type"},{key:"node",label:"Sensor"},
              {key:"confidence",label:"Confidence",render:v=>v == null ? "—" : `${(Number(v)*100).toFixed(0)}%`},
              {key:"classification",label:"Classification",render:v=><Badge tone={v === "Attack" ? "red" : "green"}>{v}</Badge>}
            ]}/>
          </section>}

          {active === "alerts" && <section className="panel page-panel">
            <div className="panel-heading"><div><h2>Security alerts</h2><p>{alerts.length} alert records</p></div><div className="table-controls"><select aria-label="Severity filter" value={severityFilter} onChange={e=>setSeverityFilter(e.target.value)}><option>All</option><option>Critical</option><option>High</option><option>Medium</option></select><div className="search-box"><Search size={16}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search alerts, IPs, severity..."/></div></div></div>
            <DataTable rows={filteredAlerts} emptyMessage="No alerts match your search." columns={[
              {key:"id",label:"Alert ID"},{key:"title",label:"Description"},
              {key:"severity",label:"Severity",render:v=><Badge tone={v === "Critical" ? "red" : v === "High" ? "amber" : "neutral"}>{v}</Badge>},
              {key:"sourceIp",label:"Source IP"},{key:"time",label:"Detected"},
              {key:"status",label:"Status",render:v=><Badge tone={v === "Resolved" ? "green" : v === "Investigating" ? "blue" : "amber"}>{v}</Badge>},
              {key:"actions",label:"Actions",render:(_,row)=><select aria-label={`Update ${row.id} status`} value={row.status} onChange={e=>changeAlert(row.id,e.target.value)}><option>Open</option><option>Investigating</option><option>Resolved</option></select>}
            ]}/>
          </section>}

          {active === "nodes" && <section className="panel page-panel">
            <div className="panel-heading"><div><h2>Distributed nodes</h2><p>{nodes.length} registered sensors</p></div><div className="node-summary"><span className="live-dot"/> {summary?.nodesOnline ?? 0} online</div></div>
            <DataTable rows={nodes} columns={[
              {key:"name",label:"Node"},{key:"id",label:"Node ID"},{key:"location",label:"Network segment"},
              {key:"events",label:"Events processed",render:v=>formatNumber(v)},
              {key:"lastSeen",label:"Last seen"},
              {key:"status",label:"Status",render:v=><Badge tone={v === "Online" ? "green" : "red"}>{v}</Badge>}
            ]}/>
          </section>}

          <footer className="footer"><span>© 2026 SENTINEL IDS</span><span><span className="live-dot"/> {loading ? "Updating..." : "Dashboard ready"} <span className="footer-divider">·</span> {USE_MOCK_DATA ? "Sample data" : "API mode"}</span></footer>
        </div>
      </main>
    </div>
  );
}

function DatabaseIcon() {
  return <Command size={18}/>;
}
