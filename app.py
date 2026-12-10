from pathlib import Path
import sys
import joblib
import pandas as pd
import streamlit
from risk_engine import evaluate_transaction

streamlit.set_page_config(
    page_title="RiskOps Console | Transaction Fraud Intelligence",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded",
)

streamlit.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background: radial-gradient(circle at 12% 10%, #162038 0%, #0b1120 48%, #070b14 100%) !important;
        color: #f8fafc !important;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #090d16 100%) !important;
        border-right: 1px solid rgba(56, 189, 248, 0.2) !important;
    }
    section[data-testid="stSidebar"] * {
        color: #e2e8f0 !important;
    }

    label, [data-testid="stWidgetLabel"] p, .stMarkdown p, .stCaption, [data-testid="stCaptionContainer"] p {
        color: #cbd5e1 !important;
        font-weight: 500 !important;
    }
    h1, h2, h3, h4 {
        color: #f8fafc !important;
    }

    button[data-baseweb="tab"] {
        color: #94a3b8 !important;
        font-weight: 600 !important;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #38bdf8 !important;
    }

    .stButton > button {
        background: linear-gradient(145deg, #1e293b, #0f172a) !important;
        color: #f8fafc !important;
        border: 1px solid rgba(56, 189, 248, 0.35) !important;
        border-radius: 10px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button:hover {
        border-color: #38bdf8 !important;
        background: linear-gradient(145deg, #26354d, #162238) !important;
        transform: translateY(-1px);
    }

    div[data-baseweb="input"] > div,
    div[data-baseweb="select"] > div {
        background-color: #131c31 !important;
        border: 1px solid rgba(100, 116, 139, 0.65) !important;
        border-radius: 10px !important;
        color: #f8fafc !important;
    }
    div[data-baseweb="input"] input,
    div[data-baseweb="select"] span,
    div[data-baseweb="select"] div {
        color: #f8fafc !important;
    }
    div[data-baseweb="input"] button {
        background-color: #1e293b !important;
        color: #f8fafc !important;
        border-left: 1px solid rgba(100, 116, 139, 0.4) !important;
    }
    div[data-baseweb="input"] > div:focus-within,
    div[data-baseweb="select"] > div:focus-within {
        border-color: #38bdf8 !important;
        box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.25) !important;
    }

    [data-testid="stExpander"] {
        background-color: rgba(15, 23, 42, 0.85) !important;
        border: 1px solid rgba(148, 163, 184, 0.22) !important;
        border-radius: 12px !important;
    }
    [data-testid="stExpander"] summary, [data-testid="stExpander"] summary * {
        color: #f8fafc !important;
    }

    @keyframes fadeSlideUp {
        0% { opacity: 0; transform: translateY(10px); }
        100% { opacity: 1; transform: translateY(0); }
    }

    .risk-card {
        background: linear-gradient(145deg, rgba(30, 41, 59, 0.85), rgba(15, 23, 42, 0.96));
        border: 1px solid rgba(148, 163, 184, 0.22);
        border-radius: 14px;
        padding: 16px 18px;
        margin-bottom: 14px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
        transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
        animation: fadeSlideUp 0.35s ease-out;
    }
    .risk-card:hover {
        transform: translateY(-3px);
        border-color: rgba(56, 189, 248, 0.6);
        box-shadow: 0 12px 28px rgba(14, 165, 233, 0.18);
    }

    .card-label {
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        color: #94a3b8;
        margin-bottom: 6px;
        font-weight: 600;
    }
    .card-value {
        font-size: 1.55rem;
        font-weight: 700;
        color: #f8fafc;
        line-height: 1.2;
    }
    .card-sub {
        font-size: 0.8rem;
        color: #38bdf8;
        margin-top: 6px;
    }

    .verdict-box {
        border-radius: 14px;
        padding: 18px 22px;
        margin: 10px 0 18px 0;
        animation: fadeSlideUp 0.35s ease-out;
    }
    .verdict-approve {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.22), rgba(6, 78, 59, 0.45));
        border: 1px solid rgba(16, 185, 129, 0.55);
    }
    .verdict-stepup {
        background: linear-gradient(135deg, rgba(245, 158, 11, 0.24), rgba(120, 53, 15, 0.45));
        border: 1px solid rgba(245, 158, 11, 0.6);
    }
    .verdict-block {
        background: linear-gradient(135deg, rgba(239, 68, 68, 0.25), rgba(127, 29, 29, 0.45));
        border: 1px solid rgba(239, 68, 68, 0.65);
    }

    .meter-track {
        width: 100%;
        height: 12px;
        background: rgba(30, 41, 59, 0.95);
        border-radius: 999px;
        overflow: hidden;
        border: 1px solid rgba(148, 163, 184, 0.25);
        margin: 10px 0 6px 0;
    }
    .meter-fill {
        height: 100%;
        border-radius: 999px;
        transition: width 0.45s cubic-bezier(0.22, 1, 0.36, 1);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "synthetic_fraud_dataset.csv"
ARTIFACT_PATH = BASE_DIR / "artifacts.joblib"

PRESETS = {
    "Low-Risk Retail": {
        "Transaction_Amount": 450.0,
        "Account_Balance": 25000.0,
        "IP_Address_Flag": 0,
        "Previous_Fraudulent_Activity": 0,
        "Daily_Transaction_Count": 2,
        "Avg_Transaction_Amount_7d": 500.0,
        "Failed_Transaction_Count_7d": 0,
        "Card_Age": 730,
        "Transaction_Distance": 12.0,
        "Risk_Score": 0.12,
        "Is_Weekend": 0,
        "Transaction_Type": "Online",
        "Device_Type": "Mobile",
        "Location": "Mumbai",
        "Merchant_Category": "Groceries",
        "Card_Type": "Visa",
        "Authentication_Method": "OTP",
    },
    "Borderline 2FA": {
        "Transaction_Amount": 18500.0,
        "Account_Balance": 24000.0,
        "IP_Address_Flag": 1,
        "Previous_Fraudulent_Activity": 0,
        "Daily_Transaction_Count": 5,
        "Avg_Transaction_Amount_7d": 2200.0,
        "Failed_Transaction_Count_7d": 2,
        "Card_Age": 120,
        "Transaction_Distance": 650.0,
        "Risk_Score": 0.55,
        "Is_Weekend": 1,
        "Transaction_Type": "Online",
        "Device_Type": "Laptop",
        "Location": "London",
        "Merchant_Category": "Electronics",
        "Card_Type": "Mastercard",
        "Authentication_Method": "Password",
    },
    "High-Risk Attack": {
        "Transaction_Amount": 85000.0,
        "Account_Balance": 90000.0,
        "IP_Address_Flag": 1,
        "Previous_Fraudulent_Activity": 1,
        "Daily_Transaction_Count": 9,
        "Avg_Transaction_Amount_7d": 1500.0,
        "Failed_Transaction_Count_7d": 4,
        "Card_Age": 15,
        "Transaction_Distance": 2400.0,
        "Risk_Score": 0.92,
        "Is_Weekend": 1,
        "Transaction_Type": "Bank Transfer",
        "Device_Type": "Tablet",
        "Location": "Tokyo",
        "Merchant_Category": "Travel",
        "Card_Type": "Amex",
        "Authentication_Method": "PIN",
    },
}

for k, v in PRESETS["Low-Risk Retail"].items():
    streamlit.session_state.setdefault(k, v)


@streamlit.cache_data
def load_dataset():
    if DATA_PATH.exists():
        return pd.read_csv(DATA_PATH)
    return None


@streamlit.cache_resource
def load_pipeline():
    if ARTIFACT_PATH.exists():
        return joblib.load(ARTIFACT_PATH)
    return None


def render_app():
    with streamlit.sidebar:
        streamlit.markdown("## 💳 RiskOps Console")
        streamlit.caption("Real-Time Fraud & Credit Scoring Engine")
        streamlit.divider()

        page = streamlit.radio(
            "Workspace Navigation",
            [
                "⚡ Live Risk Scorer",
                "📂 Batch CSV Audit",
                "📊 Model & Data Analytics",
            ],
        )

        streamlit.divider()
        live_mode = streamlit.toggle("Live Auto-Scoring", value=True)
        streamlit.markdown(
            """
            <div class="risk-card" style="padding:12px 14px; margin-top:10px;">
                <div class="card-label">Engine Architecture</div>
                <div style="font-size:0.84rem; color:#e2e8f0; line-height:1.5;">
                    • <b>Tier-1:</b> RandomForest Pipeline<br>
                    • <b>Tier-2:</b> Deterministic Rule Audit<br>
                    • <b>Cutoffs:</b> &lt;30% Approve · &gt;75% Block
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if page == "⚡ Live Risk Scorer":
        streamlit.markdown("## ⚡ Real-Time Transaction Risk Scoring")
        streamlit.caption("Interactive transaction simulator — adjust any input below to watch live ratios, probability, and routing update dynamically.")

        p_cols = streamlit.columns([1, 1, 1, 2])
        for idx, (label, data) in enumerate(PRESETS.items()):
            if p_cols[idx].button(f"Load: {label}", use_container_width=True):
                for k, v in data.items():
                    streamlit.session_state[k] = v

        left_col, right_col = streamlit.columns([1.35, 1], gap="large")

        with left_col:
            tab1, tab2, tab3 = streamlit.tabs(
                ["💰 Financial & Velocity", "🌐 Channel & Device", "🚩 Security Flags"]
            )

            with tab1:
                c1, c2 = streamlit.columns(2)
                with c1:
                    streamlit.number_input("Transaction Amount (₹)", min_value=0.0, step=100.0, key="Transaction_Amount")
                    streamlit.number_input("7-Day Avg Amount (₹)", min_value=0.0, step=50.0, key="Avg_Transaction_Amount_7d")
                    streamlit.slider("Daily Transaction Count", min_value=0, max_value=30, step=1, key="Daily_Transaction_Count")
                with c2:
                    streamlit.number_input("Account Balance (₹)", min_value=0.0, step=250.0, key="Account_Balance")
                    streamlit.slider("Failed Tx (Last 7 Days)", min_value=0, max_value=15, step=1, key="Failed_Transaction_Count_7d")
                    streamlit.number_input("Card Age (Days)", min_value=0, step=30, key="Card_Age")

            with tab2:
                c1, c2 = streamlit.columns(2)
                with c1:
                    streamlit.selectbox(
                        "Transaction Type",
                        ["Online", "POS", "Bank Transfer", "ATM Withdrawal"],
                        key="Transaction_Type",
                    )
                    streamlit.selectbox(
                        "Location",
                        ["Mumbai", "New York", "London", "Sydney", "Tokyo"],
                        key="Location",
                    )
                    streamlit.selectbox(
                        "Card Type",
                        ["Visa", "Mastercard", "Amex", "Discover"],
                        key="Card_Type",
                    )
                with c2:
                    streamlit.selectbox(
                        "Device Type",
                        ["Mobile", "Laptop", "Tablet"],
                        key="Device_Type",
                    )
                    streamlit.selectbox(
                        "Merchant Category",
                        ["Clothing", "Electronics", "Groceries", "Restaurants", "Travel"],
                        key="Merchant_Category",
                    )
                    streamlit.selectbox(
                        "Authentication Method",
                        ["OTP", "PIN", "Password", "Biometric"],
                        key="Authentication_Method",
                    )

            with tab3:
                c1, c2 = streamlit.columns(2)
                with c1:
                    streamlit.slider("Transaction Distance (km)", min_value=0.0, max_value=5000.0, step=10.0, key="Transaction_Distance")
                    streamlit.slider("Auxiliary Risk Score", min_value=0.0, max_value=1.0, step=0.01, key="Risk_Score")
                with c2:
                    ip_toggle = streamlit.toggle("Suspicious IP Flag Active", value=bool(streamlit.session_state["IP_Address_Flag"]))
                    streamlit.session_state["IP_Address_Flag"] = int(ip_toggle)

                    fraud_toggle = streamlit.toggle("Previous Fraud History", value=bool(streamlit.session_state["Previous_Fraudulent_Activity"]))
                    streamlit.session_state["Previous_Fraudulent_Activity"] = int(fraud_toggle)

                    wknd_toggle = streamlit.toggle("Weekend Transaction", value=bool(streamlit.session_state["Is_Weekend"]))
                    streamlit.session_state["Is_Weekend"] = int(wknd_toggle)

            amt = float(streamlit.session_state["Transaction_Amount"])
            bal = float(streamlit.session_state["Account_Balance"])
            avg7 = float(streamlit.session_state["Avg_Transaction_Amount_7d"])

            spike_ratio = (amt / avg7) if avg7 > 0 else 0.0
            util_pct = (amt / bal * 100.0) if bal > 0 else 0.0

            t1, t2, t3 = streamlit.columns(3)
            with t1:
                streamlit.markdown(
                    f"""
                    <div class="risk-card">
                        <div class="card-label">Spend vs 7d Avg</div>
                        <div class="card-value">{spike_ratio:.2f}x</div>
                        <div class="card-sub">{'Spike Alert (>3.0x)' if spike_ratio > 3.0 else 'Within Normal Range'}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with t2:
                streamlit.markdown(
                    f"""
                    <div class="risk-card">
                        <div class="card-label">Balance Used</div>
                        <div class="card-value">{util_pct:.1f}%</div>
                        <div class="card-sub">{'High Drain (>85%)' if util_pct > 85 else 'Healthy Liquidity'}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            with t3:
                streamlit.markdown(
                    f"""
                    <div class="risk-card">
                        <div class="card-label">Auth Strength</div>
                        <div class="card-value">{streamlit.session_state['Authentication_Method']}</div>
                        <div class="card-sub">{streamlit.session_state['Device_Type']} · {streamlit.session_state['Location']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        with right_col:
            run_now = True if live_mode else streamlit.button("Run Risk Evaluation", type="primary", use_container_width=True)

            if run_now:
                tx_dict = {
                    "Transaction_Amount": float(streamlit.session_state["Transaction_Amount"]),
                    "Account_Balance": float(streamlit.session_state["Account_Balance"]),
                    "IP_Address_Flag": int(streamlit.session_state["IP_Address_Flag"]),
                    "Previous_Fraudulent_Activity": int(streamlit.session_state["Previous_Fraudulent_Activity"]),
                    "Daily_Transaction_Count": int(streamlit.session_state["Daily_Transaction_Count"]),
                    "Avg_Transaction_Amount_7d": float(streamlit.session_state["Avg_Transaction_Amount_7d"]),
                    "Failed_Transaction_Count_7d": int(streamlit.session_state["Failed_Transaction_Count_7d"]),
                    "Card_Age": int(streamlit.session_state["Card_Age"]),
                    "Transaction_Distance": float(streamlit.session_state["Transaction_Distance"]),
                    "Risk_Score": float(streamlit.session_state["Risk_Score"]),
                    "Is_Weekend": int(streamlit.session_state["Is_Weekend"]),
                    "Transaction_Type": streamlit.session_state["Transaction_Type"],
                    "Device_Type": streamlit.session_state["Device_Type"],
                    "Location": streamlit.session_state["Location"],
                    "Merchant_Category": streamlit.session_state["Merchant_Category"],
                    "Card_Type": streamlit.session_state["Card_Type"],
                    "Authentication_Method": streamlit.session_state["Authentication_Method"],
                }

                result = evaluate_transaction(tx_dict)
                fraud_pct = round(float(result["fraud_probability"]) * 100.0, 2)
                verdict = result["verdict"]

                if verdict == "APPROVE":
                    bar_color = "#10b981"
                    v_class = "verdict-approve"
                    badge = "✅ APPROVE"
                elif verdict == "STEP_UP_2FA":
                    bar_color = "#f59e0b"
                    v_class = "verdict-stepup"
                    badge = "⚠️ STEP-UP 2FA"
                else:
                    bar_color = "#ef4444"
                    v_class = "verdict-block"
                    badge = "🚫 BLOCK"

                streamlit.markdown(
                    f"""
                    <div class="risk-card">
                        <div class="card-label">Live Fraud Probability</div>
                        <div class="card-value" style="color:{bar_color}; font-size:2.4rem;">{fraud_pct:.2f}%</div>
                        <div class="meter-track">
                            <div class="meter-fill" style="width:{min(max(fraud_pct, 2.0), 100.0)}%; background:{bar_color};"></div>
                        </div>
                        <div class="card-sub" style="color:#94a3b8;">Routing Tier: <b style="color:#f8fafc;">{result['tier']}</b></div>
                    </div>

                    <div class="verdict-box {v_class}">
                        <div style="font-size:1.15rem; font-weight:700; color:#f8fafc; margin-bottom:4px;">{badge} — {result['action']}</div>
                        <div style="font-size:0.9rem; color:#e2e8f0; line-height:1.45;">{result['reasoning']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                with streamlit.expander("Inspect JSON Payload & Decision Output"):
                    streamlit.json(
                        {
                            "fraud_probability_pct": f"{fraud_pct:.2f}%",
                            "verdict": verdict,
                            "tier": result["tier"],
                            "action": result["action"],
                            "reasoning": result["reasoning"],
                            "features": tx_dict,
                        }
                    )

    elif page == "📂 Batch CSV Audit":
        streamlit.markdown("## 📂 Batch Transaction Risk Audit")
        streamlit.caption("Upload a CSV of transactions to score every row through your ML + Rule Risk Engine.")

        uploaded = streamlit.file_uploader("Upload Transaction CSV", type=["csv"])
        df_sample = load_dataset()

        if uploaded is not None:
            batch_df = pd.read_csv(uploaded)
        elif df_sample is not None:
            streamlit.info("No file uploaded yet — previewing 25 sample rows from `synthetic_fraud_dataset.csv`.")
            batch_df = df_sample.head(25).copy()
        else:
            batch_df = None

        if batch_df is not None:
            records = batch_df.to_dict(orient="records")
            outcomes = [evaluate_transaction(r) for r in records]

            out_df = batch_df.copy()
            out_df["Fraud_Probability_%"] = [round(o["fraud_probability"] * 100.0, 2) for o in outcomes]
            out_df["Verdict"] = [o["verdict"] for o in outcomes]
            out_df["Tier"] = [o["tier"] for o in outcomes]
            out_df["Action"] = [o["action"] for o in outcomes]
            out_df["Reasoning"] = [o["reasoning"] for o in outcomes]

            c1, c2, c3, c4 = streamlit.columns(4)
            c1.metric("Total Scored", len(out_df))
            c2.metric("Approved", int((out_df["Verdict"] == "APPROVE").sum()))
            c3.metric("Step-Up 2FA", int((out_df["Verdict"] == "STEP_UP_2FA").sum()))
            c4.metric("Blocked", int((out_df["Verdict"] == "BLOCK").sum()))

            verdict_filter = streamlit.multiselect(
                "Filter by Verdict",
                ["APPROVE", "STEP_UP_2FA", "BLOCK"],
                default=["APPROVE", "STEP_UP_2FA", "BLOCK"],
            )
            filtered_df = out_df[out_df["Verdict"].isin(verdict_filter)]
            streamlit.dataframe(filtered_df, use_container_width=True, height=400)

            streamlit.download_button(
                "Download Audited CSV",
                data=filtered_df.to_csv(index=False).encode("utf-8"),
                file_name="audited_transactions.csv",
                mime="text/csv",
            )

    elif page == "📊 Model & Data Analytics":
        streamlit.markdown("## 📊 Dataset & Model Telemetry")
        streamlit.caption("Live diagnostics computed directly from `synthetic_fraud_dataset.csv` and `artifacts.joblib`.")

        df_data = load_dataset()
        pipe = load_pipeline()

        if df_data is not None:
            total_tx = len(df_data)
            fraud_rate = df_data["Fraud_Label"].mean() * 100.0
            avg_amt = df_data["Transaction_Amount"].mean()

            k1, k2, k3 = streamlit.columns(3)
            with k1:
                streamlit.markdown(
                    f'<div class="risk-card"><div class="card-label">Dataset Records</div><div class="card-value">{total_tx:,}</div><div class="card-sub">Labeled Transactions</div></div>',
                    unsafe_allow_html=True,
                )
            with k2:
                streamlit.markdown(
                    f'<div class="risk-card"><div class="card-label">Base Fraud Rate</div><div class="card-value">{fraud_rate:.2f}%</div><div class="card-sub">Positive Class Prevalence</div></div>',
                    unsafe_allow_html=True,
                )
            with k3:
                streamlit.markdown(
                    f'<div class="risk-card"><div class="card-label">Mean Ticket Size</div><div class="card-value">₹{avg_amt:,.2f}</div><div class="card-sub">Across All Channels</div></div>',
                    unsafe_allow_html=True,
                )

            ch1, ch2 = streamlit.columns(2)
            with ch1:
                streamlit.subheader("Fraud Rate (%) by Transaction Type")
                by_type = (df_data.groupby("Transaction_Type")["Fraud_Label"].mean() * 100.0).round(2)
                streamlit.bar_chart(by_type)
            with ch2:
                streamlit.subheader("Fraud Rate (%) by Authentication Method")
                by_auth = (df_data.groupby("Authentication_Method")["Fraud_Label"].mean() * 100.0).round(2)
                streamlit.bar_chart(by_auth)

        if pipe is not None:
            streamlit.subheader("Top Random Forest Feature Importances")
            pre = pipe.named_steps["preprocessor"]
            clf = pipe.named_steps["classifier"]
            feat_names = pre.get_feature_names_out()
            imp_df = (
                pd.DataFrame({"Feature": feat_names, "Importance": clf.feature_importances_})
                .sort_values("Importance", ascending=False)
                .head(12)
                .set_index("Feature")
            )
            streamlit.bar_chart(imp_df)


render_app()

if __name__ == "__main__" and not streamlit.runtime.exists():
    from streamlit.web import cli as stcli

    sys.argv = ["streamlit", "run", __file__, "--theme.base", "dark"]
    sys.exit(stcli.main())