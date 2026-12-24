# Automated Data Quality & Anomaly Alerting Pipeline

Serverless **AWS Lambda + EventBridge + SNS + CloudWatch** validation pipeline that detects null spikes, duplicate keys, row-volume drops, and schema drift before executive **Power BI** dashboards refresh.

## Business Outcomes (Portfolio Benchmark)
| Metric | Outcome |
| :--- | :--- |
| Data Discrepancies | **-75%** across 12+ upstream tables |
| Incident Detection Time | **4 hours → 5 minutes** via SNS alerts |
| Dashboard Protection | **15+ leadership dashboards** safeguarded (`~EUR 200K+ / USD 215K+` decisions) |
| Job Reliability | **99.5% successful run rate** across 10+ Lambda jobs |
| Validation Scorecard | **50K+ quality checks** tracked in Power BI |

## Architecture
```text
EventBridge (Daily Schedule)
        │
        ▼
AWS Lambda (src/lambda_dq_check.py)
  ├─ Schema drift check
  ├─ Null-rate threshold check
  ├─ Duplicate primary-key check
  └─ Row-volume anomaly check
        │
        ├──► Pass  ──► CloudWatch Metric + Power BI Scorecard Log
        └──► Fail  ──► Amazon SNS Alert (Slack / Email within 5 min)
```

## Files
- `src/lambda_dq_check.py` — Serverless AWS Lambda handler implementing all 4 data quality checks + SNS notification payload.

## Tech Stack
`Python` · `AWS Lambda` · `Amazon EventBridge` · `Amazon SNS` · `CloudWatch` · `Power BI`

## Connect
- **Portfolio:** [shridharepurandare.github.io](https://shridharepurandare.github.io)
- **LinkedIn:** [linkedin.com/in/shridharpurandare](https://www.linkedin.com/in/shridharpurandare)
