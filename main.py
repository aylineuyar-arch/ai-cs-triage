"""
AI Customer Support Triage
---------------------------
Classifies and summarizes inbound support messages using Claude.

Returns structured output:
  - summary      : one-sentence description of the issue
  - category     : billing | bug | feature_request | other
  - priority     : high | medium | low
  - next_action  : concrete suggested step for the support team

Usage:
  python3 main.py

Or import process_ticket() directly for use in the API or a pipeline:
  from main import process_ticket
  result = process_ticket("I was charged twice this month")
"""

import os
import json
import anthropic


def process_ticket(message: str) -> dict:
    """
    Send a support message to Claude and return structured triage output.

    Returns a dict with keys: summary, category, priority, next_action
    """
    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env

    prompt = f"""You are a customer support triage assistant for a software product.

Analyze the following support message and respond with ONLY a JSON object
(no markdown, no explanation) in this exact format:
{{
  "summary": "<one-sentence summary of the issue>",
  "category": "<one of: billing, bug, feature_request, other>",
  "priority": "<one of: high, medium, low>",
  "next_action": "<one concrete suggested next step for the support team>"
}}

Priority guidelines:
- high   : data loss, outage, billing error, security issue
- medium : broken feature, unexpected behavior, integration failure
- low    : general question, feature request, cosmetic issue

Support message:
\"\"\"{message}\"\"\"
"""

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=512,
        messages=[{"role": "user", "content": prompt}],
    )

    raw_text = response.content[0].text.strip()
    return json.loads(raw_text)


def main():
    sample_tickets = [
        "I was charged twice for the same transfer — £150 left my account on the 3rd and again "
        "on the 4th for the exact same payment to my landlord. Please refund the duplicate immediately.",

        "My card was declined three times at the supermarket even though I have money in my account. "
        "It's embarrassing and I need this fixed today — I rely on this card for everything.",

        "I sent £800 to my family in Turkey four days ago and it still hasn't arrived. "
        "The app shows it as 'processing'. What's happening? Can you cancel it and refund me?",

        "My account has been frozen with no explanation. I have direct debits coming out this week "
        "and I can't access any of my money. I need this escalated urgently.",
    ]

    print("=" * 60)
    print("AI CUSTOMER SUPPORT TRIAGE")
    print("=" * 60)

    for i, ticket in enumerate(sample_tickets, start=1):
        print(f"\n--- Ticket #{i} ---")
        print(f"Message: {ticket[:100]}{'...' if len(ticket) > 100 else ''}\n")

        result = process_ticket(ticket)

        print(f"Summary     : {result['summary']}")
        print(f"Category    : {result['category']}")
        print(f"Priority    : {result['priority']}")
        print(f"Next Action : {result['next_action']}")
        print("-" * 60)


if __name__ == "__main__":
    main()
