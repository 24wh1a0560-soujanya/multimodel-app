import time
import pandas as pd
import streamlit as st
from llm import ask, MODELS, PRICES

st.set_page_config(page_title="Multi-Model Comparison Tool", layout="wide")

st.markdown("""
<style>
.block-container { padding-top: 2rem; }
div[data-testid="stMetric"] {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 10px;
    padding: 10px 16px;
    margin-top: 6px;
}
div[data-testid="stMetric"] label {
    color: #94a3b8 !important;
    font-size: 0.85rem !important;
}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #e2e8f0 !important;
    font-size: 1.5rem !important;
    font-weight: 600 !important;
}
</style>
""", unsafe_allow_html=True)

ICONS = {
    "deepseek/deepseek-r1":              "🧠",
    "meta-llama/llama-3.3-70b-instruct": "🦙",
    "perplexity/sonar":                  "🔍",
    "qwen/qwen3-235b-a22b":              "🐉",
}

st.title("🤖 Multi-Model Comparison Tool")
st.caption("Ask one question and compare answers from four LLMs side by side.")
st.divider()

question = st.text_area("Your question", height=120, placeholder="e.g. What is context engineering?")

selected_models = st.multiselect(
    "Models to compare",
    options=MODELS,
    default=MODELS,
    format_func=lambda m: f"{ICONS.get(m, '🤖')}  {m}",
)

running = st.session_state.get("running", False)
ready = st.button("⚡ Compare models", disabled=running, type="primary")

if ready:
    if not question.strip():
        st.warning("Please enter a question before comparing.")
    elif not selected_models:
        st.warning("Please select at least one model.")
    else:
        st.session_state.running = True
        results = {}

        with st.spinner("Querying models — this takes a few seconds..."):
            for model in selected_models:
                try:
                    t0 = time.perf_counter()
                    result = ask(question, model)
                    latency = time.perf_counter() - t0
                    prices = PRICES.get(model, {"in": 0, "out": 0})
                    cost = (
                        result["in_tokens"] * prices["in"]
                        + result["out_tokens"] * prices["out"]
                    ) / 1_000_000
                    results[model] = {
                        "text": result["text"],
                        "latency": latency,
                        "in_tokens": result["in_tokens"],
                        "out_tokens": result["out_tokens"],
                        "cost": cost,
                    }
                except Exception as e:
                    results[model] = {"error": str(e)}

        st.session_state.running = False

        # ── Answer cards ──────────────────────────────────────────────
        st.subheader("💬 Answers")
        cols = st.columns(len(selected_models))
        for col, model in zip(cols, selected_models):
            icon = ICONS.get(model, "🤖")
            short = model.split("/")[1]
            data = results[model]
            with col:
                st.markdown(f"#### {icon} {short}")
                if "error" in data:
                    st.error(data["error"])
                else:
                    with st.container(border=True):
                        st.write(data["text"])
                    st.metric("⏱ Latency", f"{data['latency']:.1f}s")
                    st.metric("💰 Est. cost", f"${data['cost']:.5f}")

        # ── Summary table + charts ────────────────────────────────────
        good = {m: r for m, r in results.items() if "error" not in r}
        if good:
            st.divider()
            st.subheader("📊 Comparison Summary")

            rows = []
            for model, data in good.items():
                rows.append({
                    "Model": f"{ICONS.get(model, '🤖')}  {model.split('/')[1]}",
                    "Latency (s)": round(data["latency"], 2),
                    "Tokens in": data["in_tokens"],
                    "Tokens out": data["out_tokens"],
                    "Est. cost ($)": round(data["cost"], 5),
                })
            df = pd.DataFrame(rows).set_index("Model")
            st.dataframe(df, use_container_width=True)

            chart_col1, chart_col2 = st.columns(2)
            labels = {m: f"{ICONS.get(m,'🤖')} {m.split('/')[1]}" for m in good}

            with chart_col1:
                st.markdown("**⏱ Latency (seconds)**")
                st.bar_chart(
                    pd.DataFrame({"Latency (s)": {labels[m]: r["latency"] for m, r in good.items()}})
                )
            with chart_col2:
                st.markdown("**💰 Estimated cost (USD)**")
                st.bar_chart(
                    pd.DataFrame({"Cost ($)": {labels[m]: r["cost"] for m, r in good.items()}})
                )

        st.caption("Prices are illustrative — verify current rates at openrouter.ai/models.")
