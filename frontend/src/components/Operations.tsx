import { useEffect, useState, type FormEvent, type CSSProperties } from 'react'
import { apiRequest } from '../lib/api'

type Applicant = {id:number;full_name:string|null;email:string|null;phone:string|null;employment_type:string|null;employment_years:number|null;created_at:string}
type Application = {id:number;applicant_id:number;applicant_name?:string;loan_amount:number;annual_income:number;loan_term_months:number;purpose:string;monthly_debt:number;credit_score:number|null;status:string;created_at:string}
const panel:CSSProperties={background:'#fff',border:'1px solid #e9edf2',borderRadius:9,padding:18,marginTop:16}
const field:CSSProperties={padding:'10px 11px',border:'1px solid #dbe2ea',borderRadius:7,fontSize:12,width:'100%',boxSizing:'border-box'}
const button:CSSProperties={background:'#2563eb',color:'#fff',border:0,borderRadius:7,padding:'10px 14px',fontSize:11,fontWeight:700,cursor:'pointer'}

export function ApplicantsPage(){
 const [rows,setRows]=useState<Applicant[]>([]),[name,setName]=useState(''),[email,setEmail]=useState(''),[phone,setPhone]=useState(''),[employment,setEmployment]=useState(''),[years,setYears]=useState(''),[error,setError]=useState(''),[busy,setBusy]=useState(false)
 async function load(){setRows(await apiRequest<Applicant[]>('/applicants'))}
 useEffect(()=>{load().catch(e=>setError(e.message))},[])
 async function submit(e:FormEvent){e.preventDefault();setBusy(true);setError('');try{await apiRequest('/applicants',{method:'POST',body:JSON.stringify({full_name:name,email:email||null,phone:phone||null,employment_type:employment||null,employment_years:years===''?null:Number(years)})});setName('');setEmail('');setPhone('');setEmployment('');setYears('');await load()}catch(e){setError(e instanceof Error?e.message:'Could not create applicant')}finally{setBusy(false)}}
 async function archive(id:number){if(!confirm('Archive this applicant?'))return;try{await apiRequest(`/applicants/${id}/archive`,{method:'POST'});await load()}catch(e){setError(e instanceof Error?e.message:'Archive failed')}}
 return <><section style={panel}><h2 style={{margin:'0 0 6px',fontSize:14}}>Add applicant</h2><p style={{color:'#8994a3',fontSize:11,margin:'0 0 15px'}}>Create an applicant profile. Email can link to an existing registered account.</p><form onSubmit={submit} style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(170px,1fr))',gap:10}}><input style={field} required minLength={2} placeholder="Full name" value={name} onChange={e=>setName(e.target.value)}/><input style={field} type="email" placeholder="Registered email (optional)" value={email} onChange={e=>setEmail(e.target.value)}/><input style={field} placeholder="Phone" value={phone} onChange={e=>setPhone(e.target.value)}/><input style={field} placeholder="Employment type" value={employment} onChange={e=>setEmployment(e.target.value)}/><input style={field} type="number" min="0" max="80" placeholder="Employment years" value={years} onChange={e=>setYears(e.target.value)}/><button style={button} disabled={busy}>{busy?'Saving…':'Create applicant'}</button></form>{error&&<p style={{color:'#a44',fontSize:11}}>{error}</p>}</section><section style={panel}><h2 style={{fontSize:14,margin:'0 0 12px'}}>Applicants ({rows.length})</h2><div style={{overflowX:'auto'}}><table><thead><tr><th>ID</th><th>NAME</th><th>EMAIL</th><th>EMPLOYMENT</th><th>YEARS</th><th/></tr></thead><tbody>{rows.map(r=><tr key={r.id}><td>#{r.id}</td><td>{r.full_name||'—'}</td><td>{r.email||'—'}</td><td>{r.employment_type||'—'}</td><td>{r.employment_years??'—'}</td><td><button className="text-btn" onClick={()=>archive(r.id)}>Archive</button></td></tr>)}{!rows.length&&<tr><td colSpan={6} className="empty-row">No applicants yet.</td></tr>}</tbody></table></div></section></>
}

export function ApplicationsPage(){
 const [rows,setRows]=useState<Application[]>([]),[applicants,setApplicants]=useState<Applicant[]>([]),[applicantId,setApplicantId]=useState(''),[amount,setAmount]=useState(''),[income,setIncome]=useState(''),[term,setTerm]=useState('36'),[purpose,setPurpose]=useState('Personal'),[debt,setDebt]=useState('0'),[score,setScore]=useState(''),[error,setError]=useState(''),[busy,setBusy]=useState(false)
 async function load(){const [a,b]=await Promise.all([apiRequest<Application[]>('/applications'),apiRequest<Applicant[]>('/applicants')]);setRows(a);setApplicants(b)}
 useEffect(()=>{load().catch(e=>setError(e.message))},[])
 async function submit(e:FormEvent){e.preventDefault();setBusy(true);setError('');try{await apiRequest('/applications',{method:'POST',body:JSON.stringify({applicant_id:Number(applicantId),loan_amount:Number(amount),annual_income:Number(income),loan_term_months:Number(term),purpose,monthly_debt:Number(debt),credit_score:score===''?null:Number(score)})});setAmount('');setIncome('');await load()}catch(e){setError(e instanceof Error?e.message:'Could not create application')}finally{setBusy(false)}}
 async function setStatus(id:number,status:string){try{await apiRequest(`/applications/${id}/status`,{method:'PATCH',body:JSON.stringify({status})});await load()}catch(e){setError(e instanceof Error?e.message:'Status update failed')}}
 return <><section style={panel}><h2 style={{fontSize:14,margin:'0 0 6px'}}>New loan application</h2><p style={{fontSize:11,color:'#8994a3',margin:'0 0 15px'}}>Create an application for an existing applicant.</p>{!applicants.length&&<div className="warning">Create an applicant first before submitting a loan application.</div>}<form onSubmit={submit} style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(165px,1fr))',gap:10}}><select required style={field} value={applicantId} onChange={e=>setApplicantId(e.target.value)}><option value="">Select applicant</option>{applicants.map(a=><option key={a.id} value={a.id}>#{a.id} · {a.full_name||a.email||'Applicant'}</option>)}</select><input required style={field} type="number" min="1" placeholder="Loan amount" value={amount} onChange={e=>setAmount(e.target.value)}/><input required style={field} type="number" min="1" placeholder="Annual income" value={income} onChange={e=>setIncome(e.target.value)}/><input required style={field} type="number" min="1" max="600" placeholder="Term (months)" value={term} onChange={e=>setTerm(e.target.value)}/><input required style={field} placeholder="Purpose" value={purpose} onChange={e=>setPurpose(e.target.value)}/><input style={field} type="number" min="0" placeholder="Monthly debt" value={debt} onChange={e=>setDebt(e.target.value)}/><input style={field} type="number" min="300" max="850" placeholder="Credit score (optional)" value={score} onChange={e=>setScore(e.target.value)}/><button style={button} disabled={busy||!applicants.length}>{busy?'Saving…':'Submit application'}</button></form>{error&&<p style={{color:'#a44',fontSize:11}}>{error}</p>}</section><section style={panel}><h2 style={{fontSize:14,margin:'0 0 12px'}}>Loan applications ({rows.length})</h2><div style={{overflowX:'auto'}}><table><thead><tr><th>ID</th><th>APPLICANT</th><th>AMOUNT</th><th>PURPOSE</th><th>STATUS</th><th>UPDATE STATUS</th></tr></thead><tbody>{rows.map(r=><tr key={r.id}><td>#{r.id}</td><td>Applicant #{r.applicant_id}</td><td>{Number(r.loan_amount).toLocaleString(undefined,{style:'currency',currency:'USD',maximumFractionDigits:0})}</td><td>{r.purpose}</td><td>{r.status}</td><td><select style={{...field,minWidth:145}} value={r.status} onChange={e=>setStatus(r.id,e.target.value)}><option>SUBMITTED</option><option>UNDER_REVIEW</option><option>REQUIRES_INFORMATION</option><option>COMPLETED</option><option>WITHDRAWN</option></select></td></tr>)}{!rows.length&&<tr><td colSpan={6} className="empty-row">No applications yet.</td></tr>}</tbody></table></div></section></>
}

export function AnalyticsPage(){
 const [data,setData]=useState<any>(null),[error,setError]=useState('')
 useEffect(()=>{apiRequest('/analytics/dashboard').then(setData).catch(e=>setError(e.message))},[])
 const items=[['Low',data?.risk_distribution?.low??0,'#2e9b79'],['Medium',data?.risk_distribution?.medium??0,'#e5a642'],['High',data?.risk_distribution?.high??0,'#df6868']]
 return <section style={panel}><div className="panel-head"><div><h2>Portfolio analytics</h2><p>Live aggregates from saved application and prediction records.</p></div><button className="select" onClick={()=>apiRequest('/analytics/dashboard').then(setData).catch(e=>setError(e.message))}>Refresh</button></div>{error&&<div className="warning">{error}</div>}<div className="metrics" style={{marginTop:18}}>{[['Applications',data?.total_applications??'—'],['Pending review',data?.pending_review??'—'],['Predictions',data?.total_predictions??'—'],['Average distress estimate',data?.average_distress_probability==null?'—':`${(data.average_distress_probability*100).toFixed(1)}%`]].map(([k,v])=><article className="metric" key={String(k)}><div className="metric-top">{k}</div><strong>{v}</strong></article>)}</div><h2 style={{fontSize:13,margin:'20px 0 12px'}}>Prediction risk bands</h2>{items.map(([label,value,color])=><div key={String(label)} style={{margin:'13px 0'}}><div style={{display:'flex',justifyContent:'space-between',fontSize:11,marginBottom:5}}><b>{label}</b><span>{value}</span></div><div style={{height:9,background:'#edf1f5',borderRadius:20,overflow:'hidden'}}><div style={{height:'100%',width:`${data?.total_predictions?Number(value)/data.total_predictions*100:0}%`,background:String(color),borderRadius:20}}/></div></div>)}<p style={{fontSize:10,color:'#8491a2',marginTop:16}}>{data?.notice}</p></section>
}

export function ReportsPage(){
 const [error,setError]=useState('')
 async function download(path:string,name:string){setError('');try{const token=localStorage.getItem('credisense_access_token');const base=import.meta.env.VITE_API_BASE_URL??'http://localhost:8000/api/v1';const response=await fetch(`${base}${path}`,{headers:token?{Authorization:`Bearer ${token}`}:{}});if(!response.ok){const body=await response.json().catch(()=>({}));throw new Error(body.detail||`Download failed (${response.status})`)}const blob=await response.blob();const url=URL.createObjectURL(blob);const link=document.createElement('a');link.href=url;link.download=name;link.click();URL.revokeObjectURL(url)}catch(e){setError(e instanceof Error?e.message:'Download failed')}}
 return <section style={panel}><h2 style={{fontSize:14,margin:'0 0 6px'}}>Export reports</h2><p style={{fontSize:11,color:'#8994a3'}}>Download current records from PostgreSQL as CSV files. Open them in Excel or another spreadsheet application.</p><div style={{display:'flex',gap:10,flexWrap:'wrap',marginTop:18}}><button style={button} onClick={()=>download('/reports/applications.csv','credisense_applications.csv')}>Download applications CSV</button><button style={button} onClick={()=>download('/reports/predictions.csv','credisense_predictions.csv')}>Download predictions CSV</button></div>{error&&<div className="warning" style={{marginTop:15}}>{error}</div>}<div className="disclaimer">Exports may contain sensitive personal and financial information. Store and share them only with authorized people.</div></section>
}


type AdminUser = {id:number;full_name:string;email:string;role:string;is_active:boolean;created_at:string}
type AuditEntry = {id:number;user_id:number|null;action:string;entity_type:string;entity_id:string|null;detail:string|null;created_at:string}

export function AdminPage({currentUserId}:{currentUserId:number}){
 const [users,setUsers]=useState<AdminUser[]>([])
 const [logs,setLogs]=useState<AuditEntry[]>([])
 const [name,setName]=useState(''),[email,setEmail]=useState(''),[password,setPassword]=useState(''),[role,setRole]=useState('loan_officer')
 const [error,setError]=useState(''),[notice,setNotice]=useState(''),[busy,setBusy]=useState(false)
 async function loadUsers(){
   const rows=await apiRequest<AdminUser[]>('/users')
   setUsers(rows)
 }
 async function loadLogs(){
   const rows=await apiRequest<AuditEntry[]>('/admin/audit-logs?limit=100')
   setLogs(rows)
 }
 async function load(){
   // Load each panel independently: an audit-log failure must not hide the user directory.
   const results=await Promise.allSettled([loadUsers(),loadLogs()])
   const failures=results.filter((r):r is PromiseRejectedResult=>r.status==='rejected')
   if(failures.length) setError(failures.map(f=>f.reason instanceof Error?f.reason.message:'A management panel failed to load').join(' | '))
   else setError('')
 }
 useEffect(()=>{load().catch(e=>setError(e instanceof Error?e.message:'Could not load administration data'))},[])
 async function create(e:FormEvent){
   e.preventDefault();setBusy(true);setError('');setNotice('')
   try{
     await apiRequest('/users',{method:'POST',body:JSON.stringify({full_name:name,email,password,role})})
     setName('');setEmail('');setPassword('');setNotice('User account created.');await load()
   }catch(e){setError(e instanceof Error?e.message:'Could not create user')}
   finally{setBusy(false)}
 }
 async function toggle(user:AdminUser){
   setError('');setNotice('')
   try{await apiRequest(`/users/${user.id}/status`,{method:'PATCH',body:JSON.stringify({is_active:!user.is_active})});setNotice(`${user.email} ${user.is_active?'deactivated':'activated'}.`);await load()}
   catch(e){setError(e instanceof Error?e.message:'Could not update account')}
 }
 return <>
  <section style={panel}>
   <h2 style={{fontSize:14,margin:'0 0 6px'}}>Create staff or applicant account</h2>
   <p style={{fontSize:11,color:'#8994a3',margin:'0 0 15px'}}>Only administrators can create privileged accounts. Use a unique email and a password of at least 10 characters.</p>
   <form onSubmit={create} style={{display:'grid',gridTemplateColumns:'repeat(auto-fit,minmax(170px,1fr))',gap:10}}>
    <input style={field} required minLength={2} maxLength={120} placeholder="Full name" value={name} onChange={e=>setName(e.target.value)}/>
    <input style={field} required type="email" placeholder="Email address" value={email} onChange={e=>setEmail(e.target.value)}/>
    <input style={field} required type="password" minLength={10} maxLength={128} placeholder="Temporary password" value={password} onChange={e=>setPassword(e.target.value)}/>
    <select style={field} value={role} onChange={e=>setRole(e.target.value)}><option value="loan_officer">Loan officer</option><option value="applicant">Applicant</option><option value="admin">Administrator</option></select>
    <button style={button} disabled={busy}>{busy?'Creating…':'Create account'}</button>
   </form>
   {error&&<p role="alert" style={{color:'#a44',fontSize:11}}>{error}</p>}
   {notice&&<p role="status" style={{color:'#18794e',fontSize:11}}>{notice}</p>}
  </section>
  <section style={panel}>
   <div className="panel-head"><div><h2>Account directory ({users.length})</h2><p>Deactivate access without deleting account history.</p></div><button className="select" onClick={()=>loadUsers().then(()=>setError('')).catch(e=>setError(e instanceof Error?e.message:'Could not refresh user directory'))}>Refresh</button></div>
   <div style={{overflowX:'auto'}}><table><thead><tr><th>USER</th><th>EMAIL</th><th>ROLE</th><th>STATUS</th><th>CREATED</th><th/></tr></thead><tbody>
    {users.map(u=><tr key={u.id}><td>{u.full_name}</td><td>{u.email}</td><td>{u.role.replace('_',' ')}</td><td>{u.is_active?'Active':'Inactive'}</td><td>{new Date(u.created_at).toLocaleDateString()}</td><td><button className="text-btn" disabled={u.id===currentUserId&&u.is_active} onClick={()=>toggle(u)}>{u.id===currentUserId&&u.is_active?'Current account':u.is_active?'Deactivate':'Activate'}</button></td></tr>)}
    {!users.length&&<tr><td colSpan={6} className="empty-row">No user accounts found.</td></tr>}
   </tbody></table></div>
  </section>
  <section style={panel}>
   <div className="panel-head"><div><h2>Audit trail</h2><p>Latest 100 recorded administrative and operational events.</p></div><button className="select" onClick={()=>loadLogs().then(()=>setError('')).catch(e=>setError(e instanceof Error?e.message:'Could not refresh audit trail'))}>Refresh</button></div>
   <div style={{overflowX:'auto'}}><table><thead><tr><th>TIME</th><th>USER ID</th><th>ACTION</th><th>ENTITY</th><th>DETAIL</th></tr></thead><tbody>
    {logs.map(log=><tr key={log.id}><td>{new Date(log.created_at).toLocaleString()}</td><td>{log.user_id??'—'}</td><td>{log.action}</td><td>{log.entity_type}{log.entity_id?` #${log.entity_id}`:''}</td><td>{log.detail||'—'}</td></tr>)}
    {!logs.length&&<tr><td colSpan={5} className="empty-row">No audit events recorded yet.</td></tr>}
   </tbody></table></div>
  </section>
 </>
}
