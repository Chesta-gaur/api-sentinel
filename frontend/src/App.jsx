import { NavLink, Route, Routes, useLocation } from "react-router";
import Dashboard from "./pages/Dashboard";
import Environments from "./pages/Environments";
import Endpoints from "./pages/Endpoints";
import TestCases from "./pages/TestCases";
import Suites from "./pages/Suites";
import History from "./pages/History";
import Reports from "./pages/Reports";

const links = [["/", "Overview", "⌂"], ["/environments", "Environments", "◉"], ["/apis", "API endpoints", "⇄"], ["/tests", "Test cases", "✓"], ["/suites", "Test suites", "▤"], ["/history", "Run history", "◷"], ["/reports", "Reports", "▥"]];
export default function App() {
  const location = useLocation();
  const title = links.find(x => x[0] === location.pathname)?.[1] || "API Sentinel";
  return <div className="shell"><aside className="sidebar"><div className="brand"><span className="brand-mark">A</span><span>API <b>Sentinel</b><small>MONITORING WORKSPACE</small></span></div><div className="nav-caption">WORKSPACE</div><nav>{links.map(([path, label, icon]) => <NavLink end={path === "/"} key={path} to={path} className={({ isActive }) => isActive ? "nav-item active" : "nav-item"}><span>{icon}</span>{label}</NavLink>)}</nav><div className="sidebar-footer"><span className="pulse"/> API service <b>Connected</b><small>Local development</small></div></aside>
  <main className="main"><header className="topbar"><div><div className="eyebrow">API SENTINEL / WORKSPACE</div><h1>{title}</h1></div><div className="top-meta"><span className="live-dot"/> API online <span className="avatar">CG</span></div></header><div className="page"><Routes><Route path="/" element={<Dashboard/>}/><Route path="/environments" element={<Environments/>}/><Route path="/apis" element={<Endpoints/>}/><Route path="/tests" element={<TestCases/>}/><Route path="/suites" element={<Suites/>}/><Route path="/history" element={<History/>}/><Route path="/reports" element={<Reports/>}/></Routes></div></main></div>;
}
