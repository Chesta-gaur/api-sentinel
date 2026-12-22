import { useState } from "react";
import api from "../api/client";
import { useLoad, Loading, Panel, DataTable, FormField, FormModal, Flash, Status } from "../components/ui";

export default function Environments() {
 const s=useLoad(async()=>(await api.get("/environments/")).data,[]); const [open,setOpen]=useState(false),[flash,setFlash]=useState(""),[bad,setBad]=useState(false);
 async function submit(e){e.preventDefault();const f=new FormData(e.currentTarget);try{await api.post("/environments/",{name:f.get("name"),base_url:f.get("base_url"),description:f.get("description")||null,enabled:true});setOpen(false);setFlash("Environment created.");setBad(false);s.refresh()}catch(x){setFlash(x.response?.data?.detail||x.message);setBad(true)}}
 if(s.busy)return <Loading/>;
 return <><div className="page-intro"><p>Define approved base URLs and hostnames for test targets.</p><button className="button primary" onClick={()=>setOpen(true)}>＋ Add environment</button></div><Flash message={flash} error={bad}/><Panel title="Configured environments" subtitle="Only enabled, allowlisted targets can be executed"><DataTable rows={s.data||[]} empty={s.error||"Create an environment to begin."} columns={[{key:"name",label:"Environment"},{key:"base_url",label:"Base URL"},{key:"allowed_hosts",label:"Allowed hosts",render:v=>(v||[]).join(", ")},{key:"enabled",label:"Status",render:v=><Status value={v?"enabled":"disabled"}/>},{key:"description",label:"Description"}]}/></Panel>{open&&<FormModal title="New environment" onClose={()=>setOpen(false)}><form className="form" onSubmit={submit}><FormField label="Name"><input name="name" required placeholder="Development"/></FormField><FormField label="Base URL"><input name="base_url" required placeholder="https://api.example.com"/></FormField><FormField label="Description"><input name="description" placeholder="Authorized staging target"/></FormField><p className="hint">The base hostname is added to its allowlist automatically. HTTP is limited to localhost.</p><button className="button primary">Create environment</button></form></FormModal>}</>;
}

