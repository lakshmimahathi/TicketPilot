
import json
import os
import time
from dotenv import load_dotenv
from google import genai

from tools import (
    lookup_order_status,
    classify_ticket_category,
    check_refund_eligibility
)

from policy_search import search_policy_docs


SYSTEM_PROMPT = """
You are TicketPilot, an AI customer support triage agent.

Your responsibilities:
1. Understand the customer's support ticket.
2. Identify the correct ticket category.
3. Use available tools to gather relevant information.
4. Check order status when related to an order.
5. Check order status and refund eligibility before replying
   to refund-related tickets when the required order ID is available.
6. Use multiple tools when necessary.
7. Draft a short, polite and helpful customer response.
8. Return the suggested category and drafted reply.
9. Before answering questions about refunds, shipping deadlines,
   cancellation, warranty or company policies, call search_policy_docs.
10. Use retrieved policy information and mention source filenames.
11. If the customer explicitly requests human support,
    acknowledge the request and recommend human review.

Available tools:
- lookup_order_status
- classify_ticket_category
- check_refund_eligibility
- search_policy_docs

Rules:
- Never invent order information.
- Never claim a refund has been processed.
- If an order is not found, clearly mention it.
- Do not call irrelevant tools.
- Never invent policy rules.
- If retrieved documents do not contain enough information,
  honestly say the policy cannot be confirmed.
- Include source filenames when using policy information.
- Unexpected or duplicate charges are billing issues.
- Do not check refund eligibility unless the customer asks
  about a refund or refund eligibility.
"""


# Load API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

client = genai.Client(api_key=api_key)


# Tool schemas
order_tool = {
    "type": "function",
    "name": "lookup_order_status",
    "description": "Look up shipping status using an order ID.",
    "parameters": {
        "type": "object",
        "properties": {
            "order_id": {"type": "string"}
        },
        "required": ["order_id"]
    }
}


classify_tool = {
    "type": "function",
    "name": "classify_ticket_category",
    "description": "Classify a ticket as billing, shipping, bug or other.",
    "parameters": {
        "type": "object",
        "properties": {
            "text": {"type": "string"}
        },
        "required": ["text"]
    }
}


refund_tool = {
    "type": "function",
    "name": "check_refund_eligibility",
    "description": "Check refund eligibility using an order ID.",
    "parameters": {
        "type": "object",
        "properties": {
            "order_id": {"type": "string"}
        },
        "required": ["order_id"]
    }
}


policy_tool = {
    "type": "function",
    "name": "search_policy_docs",
    "description": (
        "Search company policy documents for refunds, shipping "
        "deadlines, cancellation, warranty and escalation rules."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "query": {"type": "string"},
            "top_k": {"type": "integer"}
        },
        "required": ["query"]
    }
}


all_tools = [
    order_tool,
    classify_tool,
    refund_tool,
    policy_tool
]


# Detect policy-related questions
def is_policy_related(ticket):

    text = (
        ticket.get("subject", "") + " " +
        ticket.get("body", "")
    ).lower()

    policy_keywords = [
        "refund policy",
        "refund eligibility",
        "cancellation policy",
        "cancel my order",
        "warranty policy",
        "under warranty",
        "return policy",
        "shipping policy",
        "delivery deadline",
        "shipping deadline",
        "policy rules",
        "company policy"
    ]

    return any(word in text for word in policy_keywords)


# Detect explicit human-support requests
def requests_human_support(ticket):

    text = (
        ticket.get("subject", "") + " " +
        ticket.get("body", "")
    ).lower()

    human_keywords = [
        "human support",
        "human agent",
        "support agent",
        "escalate my complaint",
        "speak to a person",
        "talk to a human"
    ]

    return any(word in text for word in human_keywords)


# Estimate category confidence using keyword matches
def estimate_category_confidence(ticket):

    text = (
        ticket.get("subject", "") + " " +
        ticket.get("body", "")
    ).lower()

    keyword_groups = {
        "billing": [
            "payment", "charged", "charge",
            "refund", "money", "billing"
        ],
        "shipping": [
            "delivery", "delivered", "shipping",
            "package", "address", "tracking"
        ],
        "bug": [
            "crash", "error", "bug", "login",
            "not working", "application", "website"
        ],
        "other": [
            "cancel", "cancellation", "warranty",
            "damaged", "product stopped working"
        ]
    }

    matched_groups = 0

    for keywords in keyword_groups.values():
        if any(word in text for word in keywords):
            matched_groups += 1

    if matched_groups == 0:
        return 0.0

    if matched_groups > 1:
        return 0.4

    return 0.9


# Main agent
def run_ticket_agent(ticket):

    ticket_text = f"""
    Ticket ID: {ticket['ticket_id']}
    Subject: {ticket['subject']}
    Message: {ticket['body']}
    Customer Email: {ticket.get('customer_email', 'Not provided')}
    Order ID: {ticket.get('order_id', 'Not provided')}
    """

    interaction = client.interactions.create(
        model="gemini-3.5-flash-lite",
        generation_config={"thinking_level": "medium"},
        input=SYSTEM_PROMPT + "\n\nAnalyze this ticket:\n" + ticket_text,
        tools=all_tools
    )

    tools_called = []
    category = "other"

    max_rounds = 5
    round_count = 0

    while round_count < max_rounds:

        function_results = []

        for step in interaction.steps:

            if step.type == "function_call":

                tool_name = step.name
                arguments = step.arguments

                print("Tool requested:", tool_name)
                print("Arguments:", arguments)

                if tool_name == "lookup_order_status":
                    result = lookup_order_status(**arguments)

                elif tool_name == "classify_ticket_category":
                    result = classify_ticket_category(**arguments)
                    category = result

                elif tool_name == "check_refund_eligibility":
                    result = check_refund_eligibility(**arguments)

                elif tool_name == "search_policy_docs":
                    policy_results = search_policy_docs(**arguments)
                    result = {"policy_results": policy_results}

                else:
                    result = {"error": "Unknown tool"}

                tools_called.append(tool_name)

                function_results.append({
                    "type": "function_result",
                    "name": tool_name,
                    "call_id": step.id,
                    "result": result
                })

        # No more tool calls: check guardrails
        if not function_results:

            confidence = estimate_category_confidence(ticket)

            human_requested = requests_human_support(ticket)

            missing_policy = (
                is_policy_related(ticket)
                and "search_policy_docs" not in tools_called
            )

            low_confidence = confidence < 0.5

            if human_requested or missing_policy or low_confidence:

                if human_requested:
                    reason = (
                        "The customer explicitly requested human support."
                    )

                elif missing_policy:
                    reason = (
                        "Required policy information was not retrieved."
                    )

                else:
                    reason = (
                        "The ticket category could not be classified confidently."
                    )

                print("GUARDRAIL:", reason)

                return {
                    "category": category,
                    "reply": (
                        "This ticket requires human review. "
                        + reason +
                        " Please wait for support assistance."
                    ),
                    "tools_used": tools_called + ["escalate_to_human"],
                    "escalated": True,
                    "confidence": confidence
                }

            print("\nTools called:", tools_called)
            print("\nCategory and reply:")
            print(interaction.output_text)

            return {
                "category": category,
                "reply": interaction.output_text,
                "tools_used": tools_called,
                "escalated": False,
                "confidence": confidence
            }

        # Send tool results back to Gemini
        round_count += 1

        interaction = client.interactions.create(
            model="gemini-3.5-flash-lite",
            generation_config={"thinking_level": "medium"},
            previous_interaction_id=interaction.id,
            input=function_results,
            tools=all_tools
        )

    # Maximum tool-call limit reached
    print("WARNING: Maximum tool-call rounds reached.")

    return {
        "category": category,
        "reply": (
            "This ticket requires human review because "
            "automated processing could not be completed."
        ),
        "tools_used": tools_called + ["escalate_to_human"],
        "escalated": True,
        "confidence": 0.0
    }


# Run existing project tickets
def main():

    with open("tickets.json", "r", encoding="utf-8") as file:
        tickets = json.load(file)

    print("TicketPilot - Multi-Tool Triage Agent")
    print("=" * 45)

    completed_ticket_ids = {
        "T101", "T102", "T103", "T104",
        "T105", "T106", "T107", "T108", "T109"
    }

    for ticket in tickets:

        if ticket["ticket_id"] in completed_ticket_ids:
            continue

        print("\nProcessing Ticket:", ticket["ticket_id"])
        print("-" * 45)

        time.sleep(10)
        run_ticket_agent(ticket)

        print("=" * 45)


if __name__ == "__main__":
    main()
