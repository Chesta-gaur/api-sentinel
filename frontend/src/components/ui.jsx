import { useEffect, useState } from "react";
import { errorMessage } from "../api/client";
export function useLoad(loader,deps=[]){const[data,setData]=useState(null),[error,setError]=useState(""),[busy,setBusy]=useState(true);const refresh=async()=>{setBusy(true);setError("");try{setData(await loader())}catch(e){setError(errorMessage(e))}finally{setBusy(false)}};useEffect(()=>{refresh()},deps);return{data,error,busy,refresh,setData}}
export function Loading({error,onRetry}){return <div className="notice"><p>{error||"Loading API Sentinel data…"}</p>{error&&<button className="button secondary" onClick={onRetry}>Try again</button>}</div>}
export function Stat({label,value,note,accent="mint"}){return <article className={`stat-card ${accent}`}><div className="stat-top"><span>{label}</span><i>↗</i></div><strong>{value??"—"}</strong><small>{note}</small></article>}
export function Status({value}){const s=String(value||"unknown").toLowerCase();return <span className={`status ${s}`}>{s==="pass"?"PASS":s==="fail"?"FAIL":s}</span>}
export function Empty({title,text}){return <div className="empty"><div className="empty-icon">◇</div><b>{title}</b><p>{text}</p></div>}
export function Panel({title,subtitle,action,children}){return <section className="panel"><div className="panel-head"><div><h2>{title}</h2>{subtitle&&<p>{subtitle}</p>}</div>{action}</div>{children}</section>}
export function DataTable({columns,rows,empty="No records yet."}){if(!rows?.length)return <Empty title="Nothing here yet" text={empty}/>;return <div className="table-wrap"><table><thead><tr>{columns.map(c=><th key={c.key}>{c.label}</th>)}</tr></thead><tbody>{rows.map((row,i)=><tr key={row.id??i}>{columns.map(c=><td key={c.key}>{c.render?c.render(row[c.key],row):(row[c.key]??"—")}</td>)}</tr>)}</tbody></table></div>}
export function FormField({label,children}){return <label className="field"><span>{label}</span>{children}</label>}
export function FormModal({title,onClose,children}){return <div className="modal-backdrop" onMouseDown={onClose}><section className="modal" onMouseDown={e=>e.stopPropagation()}><div className="panel-head"><h2>{title}</h2><button className="icon-button" onClick={onClose}>×</button></div>{children}</section></div>}
export function Flash({message,error}){return message?<div className={error?"flash danger":"flash"}>{message}</div>:null}
export const fmtDate=v=>v?new Date(v).toLocaleString():"—";
