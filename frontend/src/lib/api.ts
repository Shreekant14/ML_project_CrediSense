const API_BASE = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000/api/v1'
export async function apiRequest<T>(path:string, options:RequestInit = {}):Promise<T> {
  const headers = new Headers(options.headers)
  if (options.body && !(options.body instanceof FormData) && !headers.has('Content-Type')) headers.set('Content-Type','application/json')
  const response = await fetch(`${API_BASE}${path}`,{...options,headers})
  const data = await response.json().catch(()=>({detail:`Request failed (${response.status})`}))
  if (!response.ok) throw new Error(data.detail ?? `API returned ${response.status}`)
  return data as T
}
export async function getHealth() {
  const response = await fetch(`${API_BASE}/health`)
  if (!response.ok) throw new Error(`API returned ${response.status}`)
  return response.json() as Promise<{status:string;service:string;database:string}>
}
export async function getDemoSummary() {
  return apiRequest<{total_applications:number;pending_review:number;high_risk_predictions:number;average_distress_probability:number|null;risk_distribution:{low:number;medium:number;high:number};notice:string}>('/analytics/dashboard')
}
