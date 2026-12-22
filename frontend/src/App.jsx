import { useEffect, useState } from "react";
import api, { errorMessage } from "./api/client";
import { NavLink, Route, Routes, useLocation } from "react-router";
import Dashboard from "./pages/Dashboard";
import Environments from "./pages/Environments";
import Endpoints from "./pages/Endpoints";
import TestCases from "./pages/TestCases";
import Suites from "./pages/Suites";
import History from "./pages/History";
import Reports from "./pages/Reports";

export function useLoad(loader, deps = []) {
  const [data, setData] = useState(null); const [error, setError] = useState(""); const [busy, setBusy] = useState(true);
  const refresh = async () => { setBusy(true); setError(""); try { setData(await loader()); } catch (e) { setError(errorMessage(e)); } finally { setBusy(false); } };
  useEffect(() => { refresh(); }, deps);
  return { data, error, busy, refresh, setData };
}
export function Loading({ error, onRetry }) { return <div className="notice"><p>{error || "Loading API Sentinel data…"}</p>{error && <button className="button secondary" onClick={onRetry}>Try again</button>}</div>; }
export function Stat({ label, value, note, accent = "mint" }) { return <article className={`stat-card ${accent}`}><div className="stat-top"><span>{label}</span><i>↗</i></div><strong>{value ?? "—"}</strong><small>{note}</small></article>; }
export function Status({ value }) { const status = String(value || "unknown").toLowerCase(); return <span className={`status ${status}`}>{status === "pass" ? "PASS" : status === "fail" ? "FAIL" : status}</span>; }
export function Empty({ title, text }) { return <div className="empty"><div className="empty-icon">◇</div><b>{title}</b><p>{text}</p></div>; }
export function Panel({ title, subtitle, action, children }) { return <section className="panel"><div className="panel-head"><div><h2>{title}</h2>{subtitle && <p>{subtitle}</p>}</div>{action}</div>{children}</section>; }
export function DataTable({ columns, rows, empty = "No records yet." }) { if (!rows?.length) return <Empty title="Nothing here yet" text={empty} />; return <div className="table-wrap"><table><thead><tr>{columns.map(c => <th key={c.key}>{c.label}</th>)}</tr></thead><tbody>{rows.map((row, i) => <tr key={row.id ?? i}>{columns.map(c => <td key={c.key}>{c.render ? c.render(row[c.key], row) : (row[c.key] ?? "—")}</td>)}</tr>)}</tbody></table></div>; }
export function FormField({ label, children }) { return <label className="field"><span>{label}</span>{children}</label>; }
export function FormModal({ title, onClose, children }) { return <div className="modal-backdrop" onMouseDown={onClose}><section className="modal" onMouseDown={e => e.stopPropagation()}><div className="panel-head"><h2>{title}</h2><button className="icon-button" onClick={onClose}>×</button></div>{children}</section></div>; }
export function Flash({ message, error }) { return message ? <div className={error ? "flash danger" : "flash"}>{message}</div> : null; }
export const fmtDate = value => value ? new Date(value).toLocaleString() : "—";

const links = [["/", "Overview", "⌂"], ["/environments", "Environments", "◉"], ["/apis", "API endpoints", "⇄"], ["/tests", "Test cases", "✓"], ["/suites", "Test suites", "▤"], ["/history", "Run history", "◷"], ["/reports", "Reports", "▥"]];
export default function App() {
  const location = useLocation(); const title = links.find(x => x[0] === location.pathname)?.[1] || "API Sentinel";
  return <div className="shell"><aside className="sidebar"><div className="brand"><span className="brand-mark">A</span><span>API <b>Sentinel</b><small>MONITORING WORKSPACE</small></span></div><div className="nav-caption">WORKSPACE</div><nav>{links.map(([path, label, icon]) => <NavLink end={path === "/"} key={path} to={path} className={({ isActive }) => isActive ? "nav-item active" : "nav-item"}><span>{icon}</span>{label}</NavLink>)}</nav><div className="sidebar-footer"><span className="pulse"/> API service <b>Connected</b><small>Local development</small></div></aside>
  <main className="main"><header className="topbar"><div><div className="eyebrow">API SENTINEL / WORKSPACE</div><h1>{title}</h1></div><div className="top-meta"><span className="live-dot"/> API online <span className="avatar">CG</span></div></header><div className="page"><Routes><Route path="/" element={<Dashboard/>}/><Route path="/environments" element={<Environments/>}/><Route path="/apis" element={<Endpoints/>}/><Route path="/tests" element={<TestCases/>}/><Route path="/suites" element={<Suites/>}/><Route path="/history" element={<History/>}/><Route path="/reports" element={<Reports/>}/></Routes></div></main></div>;
}
