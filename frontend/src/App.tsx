import { useEffect, useState } from 'react'
import { Database, Gauge, History, LayoutDashboard, ShieldCheck } from 'lucide-react'
import { apiRequest, getHealth, getDemoSummary } from './lib/api'
import ModelLab from './components/ModelLab'
import PredictionLab from './components/PredictionLab'

type Health={status:string;database:string}
type Summary={total_applications:number;total_predictions?:number;high_risk_predictions:number;average_distress_probability:number|null}
type Page='Overview'|'Dataset'|'Prediction'|'History'
export default function App(){
 const [page,setPage]=useState<Page>('Overview')
 const [health,setHealth]=useState<Health|null>(null)
 const [summary,setSummary]=useState<Summary|null>(null)
 const [history,setHistory]=useState<any[]>([])
 const [error,setError]=useState('')
 async function refresh(){try{const [h,s,p]=await Promise.all([getHealth(),getDemoSummary(),apiRequest<any[]>('/predictions?limit=100')]);setHealth(h);setSummary(s);setHistory(p);setError('')}catch(e){setError(e instanceof Error?e.message:'Could not connect to API')}}
 useEffect(()=>{refresh()},[])
 const items:[Page,typeof LayoutDashboard][]=[['Overview',LayoutDashboard],['Dataset',Database],['Prediction',Gauge],['History',History]]
 return <div className="simple-app"><header className="simple-header"><div className="simple-brand"><span className="simple-mark"><ShieldCheck size={19}/></span><b>CrediSense</b></div><span className="simple-subtitle">Loan risk prediction</span></header>
 <nav className="simple-nav">{items.map(([name,Icon])=><button key={name} className={page===name?'active':''} onClick={()=>setPage(name)}><Icon size={16}/>{name}</button>)}</nav>
 <main className="simple-main"><div className="simple-title"><div><h1>{page}</h1>{page==='Overview'&&<p>Random Forest financial distress prediction</p>}</div><button className="simple-refresh" onClick={refresh}>Refresh</button></div>
 {error&&<div className="warning">{error}</div>}
 <div className="simple-status"><i className={health?.status==='ok'?'ok':''}/>{health?`API ${health.status} · Database ${health.database}`:'Connecting…'}</div>
 {page==='Overview'&&<><section className="simple-stats"><article><span>Predictions</span><strong>{history.length}</strong></article><article><span>High estimates</span><strong>{summary?.high_risk_predictions??0}</strong></article><article><span>Average estimate</span><strong>{summary?.average_distress_probability==null?'—':`${(summary.average_distress_probability*100).toFixed(1)}%`}</strong></article></section><section className="simple-panel"><h2>Get started</h2><p>Upload a labelled CSV dataset, train the Random Forest model, then enter financial details to generate a prediction.</p><div className="simple-actions"><button onClick={()=>setPage('Dataset')}>Upload dataset</button><button onClick={()=>setPage('Prediction')}>Make prediction</button></div></section></>}
 {page==='Dataset'&&<ModelLab/>}
 {page==='Prediction'&&<PredictionLab onCreated={refresh}/>}
 {page==='History'&&<section className="simple-panel"><h2>Prediction history</h2><div className="table-wrap"><table><thead><tr><th>ID</th><th>Estimated probability</th><th>Class</th><th>Date</th></tr></thead><tbody>{history.length?history.map(row=><tr key={row.id}><td>#{row.id}</td><td>{(row.distress_probability*100).toFixed(2)}%</td><td>{row.predicted_class}</td><td>{row.created_at?new Date(row.created_at).toLocaleString():'—'}</td></tr>):<tr><td colSpan={4} className="empty-row">No predictions yet.</td></tr>}</tbody></table></div></section>}
 <footer className="simple-footer">CrediSense · College project</footer></main></div>
}
