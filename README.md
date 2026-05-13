# AI Customer Support Triage

An AI-powered support ticket classifier built with Claude. Paste in any inbound customer message and get back a structured triage object — category, priority, summary, and a concrete next action — in under a second.

---

## What It Does

Routes raw support messages through Claude to produce:

| Field | Values |
|---|---|
| `summary` | One-sentence description of the issue |
| `category` | `billing` / `bug` / `feature_request` / `other` |
| `priority` | `high` / `medium` / `low` |
| `next_action` | Concrete suggested step for the support team |

**Priority logic is prompt-driven:**
- **High** — data loss, outage, billing errors, security issues
- **Medium** — broken features, unexpected behavior, integration failures
- **Low** — general questions, feature requests, cosmetic issues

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

**3a. Run the CLI demo**

```bash
python3 main.py
```

**3b. Run the REST API**

```bash
python3 api.py
```

Then send a ticket:

```bash
curl -X POST http://localhost:8080/triage \
  -H "Content-Type: application/json" \
  -d '{"message": "I was charged twice this month — two charges of $29.99 on the 3rd"}'
```

Response:

```json
{
  "summary": "Customer reports a duplicate billing charge of $29.99.",
  "category": "billing",
  "priority": "high",
  "next_action": "Pull transaction history and initiate a refund for the duplicate charge."
}
```

---

## Architecture

```
Inbound message (CLI or HTTP POST)
         |
         v
  Claude (claude-haiku-4-5)
  [structured JSON prompt]
         |
         v
  { summary, category, priority, next_action }
         |
         v
  Caller (CLI print / HTTP response)
```

Single prompt → structured JSON. No parsing heuristics, no regex, no decision trees.

---

## Project Structure

```
ai-cs-triage/
├── main.py          # Core triage logic — process_ticket(message) -> dict
├── api.py           # HTTP server — POST /triage, GET /health
├── requirements.txt # anthropic
└── Procfile         # Railway / Heroku deployment
```

---

## Tech Stack

- **Claude API** (Anthropic) — `claude-haiku-4-5` for fast, cost-efficient structured output
- **Python standard library** — no Flask, no FastAPI, no web framework overhead
- **Railway-ready** — deploy with a Procfile and `PORT` env var

---

## Extending This

- **Webhook integration**: Drop `process_ticket()` into a Zendesk / Intercom webhook handler to auto-tag and route tickets on arrival
- **Batch processing**: Loop over a CSV of historical tickets to backfill categories and priorities
- **Escalation rules**: Add a routing layer — `if priority == "high" and category == "billing": escalate_to_tier2()`
- **Confidence scoring**: Extend the prompt to return a `confidence` field and flag uncertain classifications for human review
