import { useState, type FormEvent } from 'react'
import { apiRequest } from '../lib/api'

// The training dataset records income in a US-dollar scale. This fixed
// conversion is only a rough input normalization, not India-specific model calibration.
const INR_PER_USD = 85
const initial: Record<string, string> = {
  incomeInr: '50000', debtPaymentsInr: '10000', age: '35', late30: '0',
  utilizationUsedInr: '25000', utilizationLimitInr: '100000',
  accounts: '8', late90: '0', propertyLoans: '1', late60: '0', dependents: '1'
}
type Props = { onCreated: () => void }

export default function PredictionLab({ onCreated }: Props) {
  const [values, setValues] = useState(initial)
  const [result, setResult] = useState<any>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  function update(key: string, value: string) { setValues(old => ({ ...old, [key]: value })) }

  const income = Number(values.incomeInr)
  const debtPayments = Number(values.debtPaymentsInr)
  const creditUsed = Number(values.utilizationUsedInr)
  const creditLimit = Number(values.utilizationLimitInr)
  const debtRatioPercent = income > 0 ? debtPayments / income * 100 : 0
  const utilizationPercent = creditLimit > 0 ? creditUsed / creditLimit * 100 : 0

  async function submit(e: FormEvent) {
    e.preventDefault(); setBusy(true); setError(''); setResult(null)
    if (income <= 0 || debtPayments < 0 || creditLimit <= 0 || creditUsed < 0 || debtPayments > 1e10 || income > 1e10 || creditUsed > creditLimit) {
      setError('Enter a monthly income above ₹0, debt payments of ₹0 or more, and credit used no greater than the total credit limit.')
      setBusy(false); return
    }
    try {
      const payload = {
        RevolvingUtilizationOfUnsecuredLines: utilizationPercent / 100,
        age: Number(values.age),
        'NumberOfTime30-59DaysPastDueNotWorse': Number(values.late30),
        DebtRatio: debtRatioPercent / 100,
        // Give Me Some Credit stores income in a US-dollar scale.
        MonthlyIncome: (income / INR_PER_USD),
        NumberOfOpenCreditLinesAndLoans: Number(values.accounts),
        NumberOfTimes90DaysLate: Number(values.late90),
        NumberRealEstateLoansOrLines: Number(values.propertyLoans),
        'NumberOfTime60-89DaysPastDueNotWorse': Number(values.late60),
        NumberOfDependents: Number(values.dependents)
      }
      const r = await apiRequest<any>('/predictions', { method: 'POST', body: JSON.stringify(payload) })
      setResult(r); onCreated()
    } catch (e) { setError(e instanceof Error ? e.message : 'Prediction failed') }
    finally { setBusy(false) }
  }

  const numberField = (key: string, label: string, help: string, suffix: string, min = 0, step = '1') => (
    <label className="friendly-field" key={key}>
      <span>{label}</span>
      <div className="friendly-input-wrap"><input type="number" min={min} step={step} required value={values[key]} onChange={e => update(key, e.target.value)} /><small>{suffix}</small></div>
      <small className="friendly-help">{help}</small>
    </label>
  )

  return <section className="simple-panel prediction-friendly">
    <h2>Applicant information</h2>
    <p>Enter amounts in Indian rupees (₹). The form calculates the ratios automatically.</p>
    {error && <p className="simple-error">{error}</p>}
    <form onSubmit={submit}>
      <div className="friendly-section">
        <h3>1. Monthly income and debt</h3>
        <div className="simple-fields">
          {numberField('incomeInr', 'Monthly income', 'Total income received in one month, before deductions.', '₹', 0, 'any')}
          {numberField('debtPaymentsInr', 'Total monthly loan / EMI payments', 'Add all monthly EMIs and other regular debt payments. You do not need to calculate a percentage.', '₹', 0, 'any')}
          <div className="friendly-field"><span>Debt compared with income</span><div className="friendly-input-wrap"><input value={income > 0 ? `${debtRatioPercent.toFixed(1)}%` : 'Enter income'} readOnly /><small>Auto</small></div><small className="friendly-help">Calculated automatically from monthly debt payments ÷ monthly income.</small></div>
          {numberField('dependents', 'People financially dependent on the applicant', 'Children or other people mainly supported by the applicant.', 'people', 0)}
        </div>
      </div>
      <div className="friendly-section">
        <h3>2. Credit cards and loans</h3>
        <div className="simple-fields">
          {numberField('utilizationUsedInr', 'Total outstanding on credit cards / unsecured credit', 'Approximate amount currently used across credit cards and similar credit lines.', '₹', 0, 'any')}
          {numberField('utilizationLimitInr', 'Total available limit on those credit lines', 'Add the total credit limit across those cards and credit lines. Enter a value above ₹0.', '₹', 0.01, 'any')}
          <div className="friendly-field"><span>Credit limit currently used</span><div className="friendly-input-wrap"><input value={creditLimit > 0 ? `${utilizationPercent.toFixed(1)}%` : 'Enter total limit'} readOnly /><small>Auto</small></div><small className="friendly-help">Calculated automatically from outstanding amount ÷ total limit.</small></div>
          {numberField('accounts', 'Number of open credit accounts and loans', 'Count currently open credit cards, personal loans, vehicle loans and other credit accounts.', 'accounts', 0)}
          {numberField('propertyLoans', 'Number of home loans or property credit lines', 'Count home loans or credit lines secured against property. Enter 0 if none.', 'accounts', 0)}
          {numberField('age', 'Applicant age', 'Age in completed years.', 'years', 18)}
        </div>
      </div>
      <div className="friendly-section">
        <h3>3. Previous late payments</h3>
        <p>Use the applicant’s credit report. Enter 0 if there were no late payments.</p>
        <div className="simple-fields">
          {numberField('late30', 'Payments 30–59 days late', 'Number of past occasions when a payment was 30 to 59 days overdue.', 'times', 0)}
          {numberField('late60', 'Payments 60–89 days late', 'Number of past occasions when a payment was 60 to 89 days overdue.', 'times', 0)}
          {numberField('late90', 'Payments 90 days or more late', 'Number of past occasions when a payment was at least 90 days overdue.', 'times', 0)}
        </div>
      </div>
      <div className="friendly-note"><b>Model limitation:</b> The model was trained on the US Give Me Some Credit dataset. Rupee amounts are converted using an approximate fixed rate of ₹85 per US dollar so the model can accept Indian currency inputs. This changes the input format; it does not make the model validated for Indian borrowers or CIBIL-based lending.</div>
      <div className="simple-form-row"><button disabled={busy}>{busy ? 'Calculating…' : 'Get prediction'}</button><button type="button" className="secondary" onClick={() => { setValues(initial); setResult(null); setError('') }}>Reset form</button></div>
    </form>
    {result && <div className="simple-prediction"><span>Estimated probability of serious delinquency</span><strong>{(result.distress_probability * 100).toFixed(2)}%</strong><p>Model class: {result.predicted_class === 1 ? 'Positive (1)' : 'Negative (0)'}</p><small>Estimates serious delinquency within the dataset's two-year observation period. Educational estimate only; not an Indian credit score, CIBIL assessment or loan approval decision.</small></div>}
  </section>
}
