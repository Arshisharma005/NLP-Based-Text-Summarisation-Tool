"""Custom CSS for a modern, professional Streamlit UI."""

CUSTOM_CSS = """
<style>
    /* Layout width */
    .block-container {
        padding-top: 2.5rem;
        padding-bottom: 3rem;
        max-width: 1150px;
    }

    /* Hero header */
    .app-hero {
        text-align: center;
        padding: 1.5rem 1rem 0.5rem;
    }
    .app-hero h1 {
        font-size: 2.4rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        margin-bottom: 0.35rem;
        background: linear-gradient(90deg, #6366f1, #a855f7);
        -webkit-background-clip: text;
        background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .app-hero p {
        color: #64748b;
        font-size: 1.05rem;
        margin: 0 auto;
        max-width: 640px;
    }

    /* Metric cards */
    div[data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 14px 18px;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
    }

    /* Summary output card */
    .summary-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-left: 4px solid #6366f1;
        border-radius: 12px;
        padding: 20px 22px;
        font-size: 1.02rem;
        line-height: 1.7;
        color: #1e293b;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
    }

    /* Primary buttons */
    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
    }

    /* Footer */
    .app-footer {
        text-align: center;
        color: #94a3b8;
        font-size: 0.85rem;
        margin-top: 2.5rem;
    }
</style>
"""
