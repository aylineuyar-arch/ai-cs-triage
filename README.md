# AI Customer Support Triage

**Part of [AylinOS](https://github.com/aylineuyar-arch/aylinos)** — six live agents, one router.
**Live demos & case studies:** [aylin-uyar-portfolio.lovable.app](https://aylin-uyar-portfolio.lovable.app)

An AI-powered support ticket classifier built with Claude. Inbound customer messages are routed through a structured prompt and return a triage object — category, priority, summary, and a concrete next action — in under a second.

Built to demonstrate how LLMs can replace brittle rule-based routing in high-volume customer operations environments.

---

## What It Does

Classifies and summarizes raw support messages into structured output:

| Field | Values |
|---|---|
| `summary` | One-sentence description of the issue |
| `category` | `billing` / `bug` / `feature_request` / `other` |
| `priority` | `high` / `medium` / `low` |
| `next_action` | Concrete suggested step for the support team |

**Priority logic is prompt-driven — no hardcoded rules:**
- **High** — billing errors, payment failures, account lockouts, data loss, security issues
- **Medium** — broken features, unexpected behavior, integration failures
- **Low** — general questions, feature requests, cosmetic issues

---

## Example

Input:

```bash
curl -X POST http://localhost:8080/triage \
  -H "Content-Type: application/json" \
  -d '{"message": "I was charged twice this month — two charges of £29.99 on the 3rd. This is urgent, I need this resolved today."}'
```

Output:

```json
{
  "summary": "Customer reports a duplicate billing charge of £29.99 and is requesting same-day resolution.",
  "category": "billing",
  "priority": "high",
  "next_action": "Pull transaction history, confirm duplicate charge, and initiate refund. Flag for same-day SLA."
}
```

---

## How to Run

**1. Install dependencies**

```bash
pip install -r requirements.txt
```

**2. Set your API key**

```bash
export ANTHROPIC_API_KEY="your-key"   # console.anthropic.com
```

**3a. Web UI** — Streamlit interface with example tickets and color-coded results

```bash
streamlit run app.py
```

**3b. CLI demo** — runs four sample tickets end-to-end

```bash
python3 main.py
```

**3c. REST API** — production-style HTTP server

```bash
python3 api.py
# POST /triage  — classify a ticket
# GET  /health  — health check
```

---

## Architecture

```
Inbound message (CLI or HTTP POST)
         |
         v
  Claude (claude-haiku-4-5)
  [structured JSON prompt — no parsing heuristics]
         |
         v
  { summary, category, priority, next_action }
         |
         v
  Caller (CLI output / JSON HTTP response)
```

Single prompt → structured JSON. Deterministic output format enforced in the prompt, not in post-processing.

---

## Project Structure

```
ai-cs-triage/
├── main.py          # Core logic — process_ticket(message) -> dict
├── app.py           # Streamlit UI — example tickets, color-coded priority results
├── api.py           # HTTP server — POST /triage, GET /health
├── requirements.txt # anthropic, streamlit
└── Procfile         # Railway / Heroku deployment
```

---

## Tech Stack

- **Claude API** (Anthropic) — `claude-haiku-4-5` for low-latency, cost-efficient structured output
- **Streamlit** — interactive UI with clickable example tickets and color-coded priority badges
- **Python standard library** — REST API with no Flask, no FastAPI overhead
- **Railway-ready** — `Procfile` + `PORT` env var, deploy in one command

---

## Extending This

This is a minimal implementation meant to be dropped into a larger pipeline. Likely extensions:

- **Webhook handler** — connect `process_ticket()` to a Zendesk, Intercom, or Salesforce Service Cloud webhook to auto-tag and route tickets on arrival
- **Batch backfill** — loop over a CSV of historical tickets to retroactively apply categories and priorities at scale
- **Escalation routing** — add a rules layer on top: `if priority == "high" and category == "billing": escalate_to_tier2(ticket_id)`
- **Confidence threshold** — extend the prompt to return a `confidence` field; route low-confidence classifications to a human review queue
- **Audit trail** — log raw message + structured output + model version for compliance and quality review
- **Multi-language support** — prompt Claude to detect language and classify in the original, or normalize to English before routing

---

## Use Cases

This pattern applies anywhere high-volume, unstructured text needs to be classified and routed consistently:

- **Fintech / banking** — payment disputes, failed transactions, card queries, fraud reports
- **Enterprise SaaS** — bug reports, feature requests, onboarding blockers
- **Insurance / claims** — first-notice-of-loss intake, policy questions, status requests
- **Internal helpdesk** — IT tickets, HR queries, access requests
