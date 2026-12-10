from pathlib import Path
import joblib
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
ARTIFACTS_PATH = BASE_DIR / "artifacts.joblib"
pipeline = joblib.load(ARTIFACTS_PATH)

def generate_rule_based_audit(tx_dict: dict) -> str:
    reasons = []

    amount = float(tx_dict.get("Transaction_Amount", 0.0) or 0.0)
    balance = float(tx_dict.get("Account_Balance", 0.0) or 0.0)
    avg_7d = float(tx_dict.get("Avg_Transaction_Amount_7d", 0.0) or 0.0)
    daily_tx = int(tx_dict.get("Daily_Transaction_Count", 0) or 0)
    failed_7d = int(tx_dict.get("Failed_Transaction_Count_7d", 0) or 0)
    distance = float(tx_dict.get("Transaction_Distance", 0.0) or 0.0)
    ip_flag = int(tx_dict.get("IP_Address_Flag", 0) or 0)
    prev_fraud = int(tx_dict.get("Previous_Fraudulent_Activity", 0) or 0)
    auth_method = str(tx_dict.get("Authentication_Method", "") or "")

    if ip_flag == 1:
        reasons.append("Flagged IP address detected")
    if prev_fraud == 1:
        reasons.append("Prior fraudulent activity on account")
    if daily_tx >= 5:
        reasons.append(f"Elevated daily velocity ({daily_tx} transactions today)")
    if failed_7d >= 3:
        reasons.append(f"Repeated failed attempts ({failed_7d} in last 7 days)")
    if avg_7d > 0 and amount > 3.0 * avg_7d:
        reasons.append(
            f"Amount spike vs. 7-day average (₹{amount:.2f} vs. ₹{avg_7d:.2f} avg)"
        )
    if balance > 0 and amount > 0.85 * balance:
        reasons.append(
            f"High balance utilization (₹{amount:.2f} out of ₹{balance:.2f} balance)"
        )
    if distance > 500.0 and auth_method.lower() in {"password", "pin"}:
        reasons.append(
            f"Long transaction distance ({distance:.1f} km) with {auth_method} authentication"
        )

    if not reasons:
        return "Multiple marginal baseline anomalies triggered an edge-case review."
    return "; ".join(reasons) + "."


def evaluate_transaction(tx_dict: dict) -> dict:
    # Pass input dictionary straight into DataFrame for pipeline prediction
    df_row = pd.DataFrame([tx_dict])
    ml_prob = float(pipeline.predict_proba(df_row)[0][1])

    if ml_prob < 0.30:
        return {
            "tier": "Tier-1 (Deterministic ML)",
            "fraud_probability": round(ml_prob, 4),
            "verdict": "APPROVE",
            "action": "Instant Settlement",
            "reasoning": "Transaction features align with normal consumer baseline.",
        }

    if ml_prob > 0.75:
        return {
            "tier": "Tier-1 (Deterministic ML)",
            "fraud_probability": round(ml_prob, 4),
            "verdict": "BLOCK",
            "action": "Immediate Block & Log Incident",
            "reasoning": "High-confidence anomaly detected across velocity, device trust, or location parameters.",
        }

    audit_explanation = generate_rule_based_audit(tx_dict)
    return {
        "tier": "Tier-2 (Rule-Based Risk Engine)",
        "fraud_probability": round(ml_prob, 4),
        "verdict": "STEP_UP_2FA",
        "action": "Dispatch SMS / Biometric 2FA Challenge",
        "reasoning": audit_explanation,
    }
