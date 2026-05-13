"""
app.py — Streamlit UI for AI Customer Support Triage

Run with:
    streamlit run app.py
"""

import streamlit as st
from main import process_ticket

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CS Triage — AI Support Router",
    page_icon="🎯",
    layout="wide",
)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("🎯 CS Triage")
    st.caption("AI-powered support ticket router")
    st.divider()
    st.markdown("""
**What it does:**
Classifies any inbound support message into:
- Category (billing, bug, feature request, other)
- Priority (high, medium, low)
- One-sentence summary
- Suggested next action for the support team

**Powered by:** Claude (claude-haiku-4-5)

**[View on GitHub](https://github.com/aylineuyar-arch/ai-cs-triage)**
    """)
    st.divider()
    if st.button("Clear history"):
        st.session_state.history = []
        st.rerun()
    st.caption("Built with Anthropic Claude API · Python stdlib")

# ── Example tickets ───────────────────────────────────────────────────────────
EXAMPLES = [
    "I was charged twice for the same transfer — £150 left my account on the 3rd and again on the 4th for the exact same payment to my landlord. Please refund the duplicate immediately.",
    "My card was declined three times at the supermarket even though I have money in my account. It's embarrassing and I need this fixed today.",
    "I sent £800 to my family in Turkey four days ago and it still hasn't arrived. The app shows it as 'processing'. Can you cancel it and refund me?",
    "My account has been frozen with no explanation. I have direct debits coming out this week and I can't access any of my money. I need this escalated urgently.",
]

PRIORITY_COLOR = {
    "high":   "#DC2626",  # red
    "medium": "#D97706",  # amber
    "low":    "#16A34A",  # green
}

CATEGORY_ICON = {
    "billing":         "💳",
    "bug":             "🐛",
    "feature_request": "💡",
    "other":           "📋",
}

# ── Session state ─────────────────────────────────────────────────────────────
if "history" not in st.session_state:
    st.session_state.history = []

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("## Support Ticket Triage")
st.caption("Paste any inbound support message. Claude classifies it instantly.")

# ── Example buttons ───────────────────────────────────────────────────────────
st.markdown("**Try an example:**")
cols = st.columns(2)
for i, example in enumerate(EXAMPLES):
    label = example[:72] + "..." if len(example) > 72 else example
    if cols[i % 2].button(label, use_container_width=True, key=f"ex_{i}"):
        st.session_state.pending = example
        st.rerun()

st.divider()

# ── Input area ────────────────────────────────────────────────────────────────
prefill = st.session_state.pop("pending", "")
message = st.text_area(
    "Support message",
    value=prefill,
    height=120,
    placeholder="Paste a customer message here...",
    label_visibility="collapsed",
)

run = st.button("Triage ticket →", type="primary", disabled=not message.strip())

# ── Process ───────────────────────────────────────────────────────────────────
if run and message.strip():
    with st.spinner("Classifying..."):
        try:
            result = process_ticket(message.strip())
            st.session_state.history.insert(0, {"message": message.strip(), **result})
        except Exception as e:
            st.error(f"Error: {e}")
            st.stop()

# ── Results ───────────────────────────────────────────────────────────────────
if st.session_state.history:
    for i, entry in enumerate(st.session_state.history):
        priority = entry.get("priority", "low")
        category = entry.get("category", "other")
        color = PRIORITY_COLOR.get(priority, "#6B7280")
        icon = CATEGORY_ICON.get(category, "📋")

        with st.container(border=True):
            col1, col2 = st.columns([3, 1])

            with col1:
                st.markdown(f"**{entry['summary']}**")
                st.caption(f"_{entry['message'][:140]}{'...' if len(entry['message']) > 140 else ''}_")

            with col2:
                st.markdown(
                    f"<div style='text-align:right'>"
                    f"<span style='background:{color};color:white;padding:3px 10px;"
                    f"border-radius:12px;font-size:12px;font-weight:600'>"
                    f"{priority.upper()}</span>"
                    f"</div>",
                    unsafe_allow_html=True,
                )
                st.markdown(
                    f"<div style='text-align:right;margin-top:6px;font-size:13px'>"
                    f"{icon} {category.replace('_', ' ')}</div>",
                    unsafe_allow_html=True,
                )

            st.markdown(f"**Next action:** {entry['next_action']}")
