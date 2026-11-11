import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";
export const USE_MOCK_DATA = import.meta.env.VITE_USE_MOCK_DATA !== "false";

export const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: { "Content-Type": "application/json" }
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("ids_access_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

const mock = {
  summary: {
    totalEvents: 12450, attacks: 284, normal: 12166, activeAlerts: 18,
    nodesOnline: 7, nodesTotal: 8, detectionRate: 97.8
  },
  detections: [
    { id: "EVT-10482", timestamp: "2026-11-10T15:48:12", sourceIp: "192.168.1.24", destinationIp: "10.0.0.12", type: "Port Scan", classification: "Attack", confidence: 0.98, node: "Sensor-01" },
    { id: "EVT-10481", timestamp: "2026-11-10T15:46:51", sourceIp: "10.0.0.8", destinationIp: "10.0.0.21", type: "Normal Flow", classification: "Normal", confidence: 0.99, node: "Sensor-02" },
    { id: "EVT-10480", timestamp: "2026-11-10T15:44:09", sourceIp: "172.16.0.44", destinationIp: "10.0.0.12", type: "Brute Force", classification: "Attack", confidence: 0.94, node: "Sensor-04" },
    { id: "EVT-10479", timestamp: "2026-11-10T15:41:33", sourceIp: "192.168.1.17", destinationIp: "10.0.0.9", type: "Normal Flow", classification: "Normal", confidence: 0.97, node: "Sensor-01" },
    { id: "EVT-10478", timestamp: "2026-11-10T15:39:02", sourceIp: "203.0.113.18", destinationIp: "10.0.0.12", type: "DoS", classification: "Attack", confidence: 0.96, node: "Sensor-03" }
  ],
  alerts: [
    { id: "ALT-2081", title: "Port scanning activity", severity: "Critical", sourceIp: "192.168.1.24", time: "2 min ago", status: "Open" },
    { id: "ALT-2080", title: "Repeated authentication failures", severity: "High", sourceIp: "172.16.0.44", time: "6 min ago", status: "Investigating" },
    { id: "ALT-2079", title: "Denial-of-service pattern", severity: "High", sourceIp: "203.0.113.18", time: "11 min ago", status: "Open" },
    { id: "ALT-2078", title: "Unusual outbound traffic", severity: "Medium", sourceIp: "10.0.0.51", time: "18 min ago", status: "Resolved" }
  ],
  nodes: [
    { id: "NODE-01", name: "Sensor-01", location: "Network segment A", status: "Online", events: 3481, lastSeen: "Just now" },
    { id: "NODE-02", name: "Sensor-02", location: "Network segment B", status: "Online", events: 2910, lastSeen: "Just now" },
    { id: "NODE-03", name: "Sensor-03", location: "DMZ", status: "Online", events: 1844, lastSeen: "1 min ago" },
    { id: "NODE-04", name: "Sensor-04", location: "Network segment C", status: "Online", events: 2265, lastSeen: "Just now" },
    { id: "NODE-05", name: "Sensor-05", location: "Remote site", status: "Offline", events: 0, lastSeen: "24 min ago" }
  ],
  activity: [
    { time: "09:00", normal: 180, attacks: 12 }, { time: "10:00", normal: 220, attacks: 18 },
    { time: "11:00", normal: 205, attacks: 25 }, { time: "12:00", normal: 260, attacks: 16 },
    { time: "13:00", normal: 245, attacks: 34 }, { time: "14:00", normal: 290, attacks: 29 },
    { time: "15:00", normal: 275, attacks: 41 }
  ]
};

const STORE_KEY = "ids_demo_state_v2";
function readMock() {
  try { const saved = JSON.parse(localStorage.getItem(STORE_KEY)); if (saved && Array.isArray(saved.detections)) return saved; } catch {}
  return structuredClone(mock);
}
function writeMock(state) { localStorage.setItem(STORE_KEY, JSON.stringify(state)); }
export function mockReplayTick() {
  if (!USE_MOCK_DATA) return;
  const state = readMock();
  const count = state.summary.totalEvents + 1;
  const attack = Math.random() < 0.28;
  const attackTypes = ["Exploits", "Reconnaissance", "DoS", "Fuzzers", "Generic", "Shellcode"];
  const type = attack ? attackTypes[Math.floor(Math.random() * attackTypes.length)] : "Normal Flow";
  const sourceIp = `192.168.${1 + Math.floor(Math.random()*3)}.${2 + Math.floor(Math.random()*230)}`;
  const record = { id:`EVT-${count}`, timestamp:new Date().toISOString(), sourceIp, destinationIp:`10.0.0.${5 + Math.floor(Math.random()*60)}`, type, classification:attack?"Attack":"Normal", confidence: Number((.82+Math.random()*.17).toFixed(2)), node:`Sensor-0${1+Math.floor(Math.random()*4)}` };
  state.detections.unshift(record);
  state.detections = state.detections.slice(0,250);
  state.summary.totalEvents += 1;
  if (attack) {
    state.summary.attacks += 1;
    const id = `ALT-${Date.now()}`;
    state.alerts.unshift({id,title:`${type} activity detected`,severity:Math.random() < .35 ? "Critical" : "High",sourceIp,time:new Date().toLocaleTimeString(),status:"Open"});
    state.alerts = state.alerts.slice(0,150);
  } else state.summary.normal += 1;
  state.summary.activeAlerts = state.alerts.filter(a=>a.status!=="Resolved").length;
  const hour = new Date().toLocaleTimeString([],{hour:"2-digit",minute:"2-digit"});
  const last = state.activity[state.activity.length-1];
  if (last?.time === hour) { last[attack?"attacks":"normal"] += 1; }
  else {state.activity.push({time:hour,normal:attack?0:1,attacks:attack?1:0});state.activity=state.activity.slice(-12);}
  writeMock(state);
}
export async function updateAlertStatus(id,status) {
  if (!USE_MOCK_DATA) return (await api.patch(`/api/alerts/${encodeURIComponent(id)}`,{status})).data;
  const state=readMock(); const alert=state.alerts.find(a=>a.id===id);
  if (!alert) throw new Error("Alert not found");
  alert.status=status;
  state.summary.activeAlerts=state.alerts.filter(a=>a.status!=="Resolved").length;
  writeMock(state); return alert;
}
async function getOrMock(path, mockKey) {
  if (USE_MOCK_DATA) return readMock()[mockKey];
  const { data } = await api.get(path);
  return data;
}

export const getSummary = () => getOrMock("/api/dashboard/summary", "summary");
export const getDetections = () => getOrMock("/api/detections", "detections");
export const getAlerts = () => getOrMock("/api/alerts", "alerts");
export const getNodes = () => getOrMock("/api/nodes", "nodes");
export const getActivity = () => getOrMock("/api/dashboard/activity", "activity");

export async function startSimulation() {
  if (USE_MOCK_DATA) return { message: "Demo simulation command accepted locally." };
  return (await api.post("/api/simulation/start")).data;
}
export async function stopSimulation() {
  if (USE_MOCK_DATA) return { message: "Demo simulation command accepted locally." };
  return (await api.post("/api/simulation/stop")).data;
}
