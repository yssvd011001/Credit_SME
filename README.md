# SME Credit Risk SaaS — Transaction-Based Credit Scoring Platform

A full-stack SME credit risk platform that scores small businesses using bank transaction data instead of audited financials. Three scoring engines (financial health, cash flow patterns, behavioural discipline) combine into a composite credit score, driving loan recommendations and a live early warning monitoring system. Built with Python and deployed as a multi-page Streamlit SaaS dashboard.

---

## How This Differs from Traditional Credit Scoring

Traditional credit models (CIBIL score, Altman Z-Score) rely on audited financial statements that are 12–18 months stale by the time a lender sees them. For SMEs this is a critical failure — most SMEs don't produce audited statements at all, and those that do update them annually. The result: 40%+ of creditworthy Indian SMEs are rejected by banks due to "lack of credit history."

This platform uses a fundamentally different approach:

| Dimension | Traditional Model | This Platform |
|-----------|------------------|---------------|
| Data source | Audited P&L, balance sheet | Bank transaction history |
| Data freshness | 12–18 months old | Real-time / last 30 days |
| History required | 3–5 years minimum | 6 months sufficient |
| SME coverage | Large, formal SMEs only | Works for informal SMEs too |
| Fraud signals | None | Salary delays, GST misses, stress days |
| Early warning | None | 90-day advance deterioration flag |
| Output | Single score | Three-engine score + loan recommendation |

The core insight: **an SME's bank account reveals more about credit risk than their balance sheet.** Daily cash flow patterns, salary payment consistency, GST compliance, and EMI payment discipline predict default 3–6 months before any financial ratio deteriorates.

---

## Architecture

```
SME Bank Transaction History (12 months)
              ↓
Feature Engineering (20+ variables across 6 families)
  ├── Volume & Scale
  ├── Cash Flow Patterns
  ├── Inflow Quality
  ├── Payment Discipline
  ├── Stability & Seasonality
  └── Stress Signals
              ↓
Three Scoring Engines (Gradient Boosting)
  ├── Financial Health Score    (weight: 30%)
  ├── Cash Flow Score           (weight: 45%)
  └── Behavioural Score         (weight: 25%)
              ↓
Composite Credit Score (0–100)
Risk Tier: GREEN / AMBER / RED
Loan Decision: APPROVE / CONDITIONAL / REFER / DECLINE
              ↓
Early Warning Monitor
(30-day rolling window — flags deterioration)
              ↓
Streamlit SaaS Dashboard
```

---

## Project Structure

```
sme_credit_saas/
├── data_generator.py      # Synthetic SME transaction generator
├── feature_engine.py      # 20+ feature computation from transactions
├── scoring_engine.py      # Three GBM scoring models + ensemble
├── risk_monitor.py        # Early warning system (30-day rolling)
├── main.py                # Full pipeline — generates all outputs
├── dashboard.py           # Multi-page Streamlit SaaS dashboard
├── data/
│   ├── scored_portfolio.csv  # All SMEs with scores and decisions
│   ├── early_warnings.csv    # Deterioration alerts
│   └── features.csv          # Engineered feature matrix
└── README.md
```

---

## Quickstart

### 1. Clone the repository

```bash
git clone https://github.com/your-username/sme-credit-saas.git
cd sme-credit-saas
```

### 2. Install dependencies

```bash
pip install pandas numpy scikit-learn xgboost shap imbalanced-learn \
            plotly streamlit scipy openpyxl
```

### 3. Run the full pipeline

```bash
python main.py
```

Generates 300 synthetic SMEs with 12 months of transaction history each, engineers features, trains three scoring engines, scores the portfolio, runs early warning, and saves all CSVs to `data/`.

### 4. Launch the dashboard

```bash
streamlit run dashboard.py
```

Opens at `http://localhost:8501`.

---

## Features Engineered

### Family 1 — Volume & Scale
| Feature | Description | Why It Matters |
|---------|-------------|---------------|
| `total_inflow_L` | Total credits over 12 months (₹L) | Business scale |
| `net_cash_flow_L` | Inflow minus outflow | Surplus / deficit |
| `avg_monthly_inflow` | Average monthly revenue proxy | Cash generation capacity |

### Family 2 — Cash Flow Patterns
| Feature | Description | Why It Matters |
|---------|-------------|---------------|
| `cash_flow_vol` | Standard deviation of daily net cash | Earnings stability |
| `negative_day_pct` | % of days with net negative cash | Liquidity stress frequency |
| `cash_flow_trend` | Slope of monthly net cash (normalised) | Improving or deteriorating |

### Family 3 — Inflow Quality
| Feature | Description | Why It Matters |
|---------|-------------|---------------|
| `avg_payment_size` | Average customer payment amount | Customer quality |
| `payment_regularity` | Inverse of payment CV | Revenue predictability |
| `avg_inflow_gap` | Average days between customer payments | Revenue velocity |

### Family 4 — Payment Discipline
| Feature | Description | Why It Matters |
|---------|-------------|---------------|
| `salary_pay_rate` | % of months salary was paid on time | Employee obligation fulfilment |
| `gst_compliance` | % of months GST payment made | Regulatory compliance |
| `emi_coverage` | Total inflow / (EMI × 12) | Debt service capacity |
| `rent_consistency` | % of months rent paid | Fixed obligation management |

### Family 5 — Stability & Seasonality
| Feature | Description | Why It Matters |
|---------|-------------|---------------|
| `revenue_cov` | Coefficient of variation of monthly revenue | Business model stability |
| `revenue_trend` | Recent 3-month avg vs first 3-month avg | Growth trajectory |
| `revenue_range` | Max monthly / min monthly inflow | Seasonality exposure |

### Family 6 — Stress Signals
| Feature | Description | Why It Matters |
|---------|-------------|---------------|
| `stress_days` | Days where outflow significantly exceeded inflow | Cash crunch events |
| `balance_dip` | Binary: did cumulative cash go negative? | Overdraft/bounce risk |
| `outflow_conc` | Top 3 outflow categories / total outflow | Fixed cost burden |

---

## Three Scoring Engines

### Engine 1 — Financial Health (weight: 30%)
Uses volume and scale features. Equivalent to a simplified traditional credit assessment. Captures overall business size and net cash generation. Lower weight because scale alone doesn't predict default — small businesses can be very creditworthy.

### Engine 2 — Cash Flow (weight: 45%)
Uses cash flow pattern features. Highest weight because cash flow dynamics are the strongest predictor of SME default. An SME running negative cash days >20% of the time is under structural stress regardless of their loan-to-income ratio.

### Engine 3 — Behavioural (weight: 25%)
Uses payment discipline features. Salary delays, GST misses, and EMI bounces are leading indicators that management is under pressure. A business that pays its obligations consistently is demonstrably different from one that delays them.

---

## Credit Score Interpretation

| Score Range | Risk Tier | Decision | Typical Terms |
|-------------|-----------|----------|--------------|
| 70–100 | GREEN | APPROVE | Full amount, 12–14%, 36 months |
| 55–69 | GREEN/AMBER | CONDITIONAL | 70% of ask, 15–18%, 24 months |
| 40–54 | AMBER | REFER | 40% of ask, 18–22%, 18 months |
| 0–39 | RED | DECLINE | Not sanctioned |

---

## Early Warning System

The early warning monitor runs on a 30-day rolling window and flags active borrowers for three deterioration signals:

| Flag | Trigger | Severity |
|------|---------|---------|
| Revenue drop >30% | Recent daily inflow < 70% of baseline | HIGH |
| Salary missed | No salary payment in last 30 days | HIGH |
| GST missed | No GST payment in the filing period | MEDIUM |
| Stress days elevated | >10 net-negative days in last 30 days | MEDIUM |

Alert levels:
- **HIGH:** 3+ flags — immediate relationship manager review
- **MEDIUM:** 1–2 flags — monitor closely, consider site visit
- **CLEAR:** No flags — no action required

The 90-day early warning window gives lenders time to restructure, reduce the credit limit, or take additional security before default occurs — converting potential losses into workout situations.

---

## SHAP Explainability

Every credit score is explainable at the individual SME level using SHAP (SHapley Additive exPlanations). The waterfall chart shows exactly which features pushed the score up or down.

This serves two purposes:
1. **Loan officer transparency:** Explains why a decision was made without revealing the full model
2. **SME feedback:** Tells the borrower what they need to improve to qualify — "your GST compliance is 58%; bring it to 80%+ and your score improves by ~8 points"

This is increasingly required under RBI's guidelines on algorithmic credit decisions and the Account Aggregator (AA) framework.

---

## Dashboard Pages

| Page | Description |
|------|-------------|
| Portfolio Overview | Risk tier distribution, sector heatmap, score distribution, component score comparison |
| SME Deep Dive | Individual SME score gauges (composite + 3 engines), key feature table, loan recommendation |
| Loan Decisioning | Decision funnel (approve/conditional/refer/decline), full queue with filters |
| Early Warning Monitor | HIGH/MEDIUM/CLEAR alert counts, flagged SME list with deterioration details |
| Score Analytics | Default rate by score band, feature correlation with credit score |

---

## Synthetic Data Details

Real SME bank transaction data is not publicly available (RBI data privacy regulations, PCI-DSS compliance). This project uses synthetically generated data that encodes realistic fraud and default patterns.

**Dataset characteristics:**

| Property | Value |
|----------|-------|
| SMEs generated | 300 |
| Transaction history | 12 months per SME |
| Total transactions | ~1.5M |
| Default rate | ~13% (realistic for SME lending) |
| Sectors | Retail, Manufacturing, Services, Construction, F&B, Healthcare |
| States | MH, DL, KA, TN, GJ, RJ, WB, AP |

**Encoded default patterns:**
- Distressed SMEs delay salary payments
- Distressed SMEs miss GST payments
- Distressed SMEs have declining monthly inflows
- High-risk SMEs show more stress days and negative balance dips

**To use real data:** Replace the data generation cell with a bank statement parser or Account Aggregator API integration. The feature engineering and scoring pipeline is data-source agnostic.

---

## Relevance to Indian Fintech Context

This project directly maps to several Indian regulatory and infrastructure developments:

**Account Aggregator (AA) Framework**
RBI launched the AA framework in 2021, allowing SMEs to share bank transaction data with lenders via consent-based APIs. This project's architecture mirrors exactly how AA-powered SME lending works at fintechs like Lendingkart, Capital Float, and FlexiLoans.

**GST Data as Credit Signal**
GST filing history is accessible via the GSTN (GST Network) and is increasingly used by lenders as a revenue verification and compliance signal. The `gst_compliance` feature in this model maps directly to that data source.

**OCEN (Open Credit Enablement Network)**
OCEN is building a credit protocol layer on top of India Stack. Transaction-based scoring is the primary underwriting method for OCEN-enabled lenders. This model's architecture is directly relevant.

---

## Limitations

- Synthetic data encodes simplified default patterns — real SME behaviour is more complex and harder to label
- Three separate models trained independently — a unified multi-task model might outperform
- No macroeconomic features (repo rate, sector GDP, credit cycle) — these affect default rates systemically
- No time-series model (LSTM/GRU) for sequential transaction modelling — GBM treats transactions as aggregate statistics
- Early warning system uses rule-based thresholds — a learned deterioration model would be more accurate

---

## Potential Extensions

- [ ] Account Aggregator API integration for real bank statement ingestion
- [ ] GST return data as additional compliance signal
- [ ] Graph features — beneficiary network analysis to detect shell company patterns
- [ ] LSTM model for sequential cash flow modelling
- [ ] Multi-bureau integration (CIBIL + Experian + CRIF) for hybrid scoring
- [ ] FastAPI scoring endpoint for real-time loan application processing
- [ ] Regulatory reporting module (RBI NPA classification, ECL under Ind AS 109)
- [ ] Deploy to Streamlit Cloud or AWS

---

## Tech Stack

| Category | Library |
|----------|---------|
| Data | pandas, numpy |
| ML | scikit-learn, xgboost |
| Imbalanced learning | imbalanced-learn (SMOTE) |
| Explainability | shap |
| Visualization | plotly |
| Dashboard | streamlit |
| Export | openpyxl |

---

## References

- RBI Account Aggregator Framework: https://www.rbi.org.in — Consent-based financial data sharing
- RBI Guidelines on Digital Lending (2022): https://www.rbi.org.in — Algorithmic credit decision requirements
- Altman, E.I. & Sabato, G. (2007). *Modelling Credit Risk for SMEs: Evidence from the US Market.* Abacus. — SME-specific credit model foundations
- IBBI Annual Report (2023): https://ibbi.gov.in — SME insolvency and default data
- SIDBI MSME Pulse Report: https://sidbi.in — Indian SME credit market data
- Chen, T. & Guestrin, C. (2016). *XGBoost: A Scalable Tree Boosting System.* KDD 2016.
- Lundberg, S.M. & Lee, S.I. (2017). *A Unified Approach to Interpreting Model Predictions.* NeurIPS 2017.

---

## Author

**Deeraj**
PGDM-BFS, IMT Ghaziabad (Batch 2025–27)
B.Tech Mechanical Engineering, NIT Calicut
[LinkedIn](https://linkedin.com/in/your-profile) · [GitHub](https://github.com/your-username)
