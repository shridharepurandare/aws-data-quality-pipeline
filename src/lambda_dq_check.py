"""AWS Lambda handler for automated data quality & anomaly checks."""
import json
import os
from typing import Dict, List

SNS_TOPIC_ARN = os.environ.get("DQ_ALERT_TOPIC_ARN", "")
NULL_THRESHOLD = float(os.environ.get("NULL_THRESHOLD", "0.05"))
MIN_ROW_RATIO = float(os.environ.get("MIN_ROW_RATIO", "0.80"))


def validate_table(
    table_name: str,
    rows: List[Dict],
    required_cols: List[str],
    pk_col: str,
    baseline_rows: int,
) -> Dict:
    """Validate schema, nulls, duplicates, and row volume for a table snapshot."""
    issues = []
    if not rows:
        return {"table": table_name, "status": "FAIL", "issues": ["Empty table snapshot"]}

    actual_cols = set(rows[0].keys())
    missing = [c for c in required_cols if c not in actual_cols]
    if missing:
        issues.append(f"Schema drift - missing columns: {missing}")

    seen_pks = set()
    dup_count = 0
    for r in rows:
        pk = r.get(pk_col)
        if pk in seen_pks:
            dup_count += 1
        seen_pks.add(pk)
    if dup_count > 0:
        issues.append(f"Duplicate keys detected: {dup_count}")

    total = len(rows)
    for col in required_cols:
        nulls = sum(1 for r in rows if r.get(col) in (None, ""))
        rate = nulls / total
        if rate > NULL_THRESHOLD:
            issues.append(f"Null spike in '{col}': {rate:.1%} (limit {NULL_THRESHOLD:.0%})")

    if baseline_rows > 0 and total < baseline_rows * MIN_ROW_RATIO:
        issues.append(f"Volume drop: {total} rows vs baseline {baseline_rows}")

    return {
        "table": table_name,
        "status": "FAIL" if issues else "PASS",
        "row_count": total,
        "issues": issues,
    }


def lambda_handler(event, context):
    result = validate_table(
        table_name=event.get("table_name", "crm_tickets"),
        rows=event.get("rows", []),
        required_cols=event.get("required_cols", ["ticket_id", "region", "status"]),
        pk_col=event.get("pk_col", "ticket_id"),
        baseline_rows=int(event.get("baseline_rows", 1000)),
    )
    if result["status"] == "FAIL" and SNS_TOPIC_ARN:
        import boto3

        boto3.client("sns").publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject=f"[DQ ALERT] {result['table']} failed validation",
            Message=json.dumps(result, indent=2),
        )
    return {"statusCode": 200, "body": json.dumps(result)}
