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
1. Read and understand the customer's support ticket.
2. Identify the correct ticket category.
3. Use the available tools to gather relevant information.
4. Check order status when the ticket is related to an order.
5. Always check order status and refund eligibility
   before replying to a refund-related ticket.
6. Use multiple tools when necessary.
7. Draft a short, polite, and helpful customer response.
8. Return the suggested category and drafted reply.
9. Before answering questions about refunds, shipping deadlines,
   cancellation, warranty, or company policies, always call
   search_policy_docs first.
10. Use the retrieved policy information when drafting the reply
    and mention the policy source filenames.

Available tools:
- lookup_order_status: Checks the status of an order.
- classify_ticket_category: Classifies a ticket as billing,
  shipping, bug, or other.
- check_refund_eligibility: Checks refund eligibility.
- search_policy_docs: Searches policy documents and retrieves
  relevant policy information.
Rules:
- Never invent order information.
- Never claim a refund has been processed.
- If an order is not found, clearly mention it.
- Do not call tools when they are not relevant.
- Use the tool results to prepare your final response.
- For unexpected or duplicate charges, classify as billing and investigate the payment concern. Do not call check_refund_eligibility unless the customer explicitly requests a refund or asks about refund eligibility.
- Never invent policy rules.
- If the retrieved documents do not contain enough information,
  honestly say that the policy cannot be confirmed.
- Include the source filename when using retrieved policy information.
"""


# Load API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

client = genai.Client(api_key=api_key)

# Define tool schema
order_tool = {
    "type": "function",
    "name": "lookup_order_status",
    "description": "Look up the current shipping status of an order using its order ID.",
    "parameters": {
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "The unique order ID"
            }
        },
        "required": ["order_id"]
    }
}


classify_tool = {
    "type": "function",
    "name": "classify_ticket_category",
    "description": "Classify the customer's ticket into billing, shipping, bug, or other.",
    "parameters": {
        "type": "object",
        "properties": {
            "text": {
                "type": "string",
                "description": "The ticket subject and body"
            }
        },
        "required": ["text"]
    }
}

refund_tool = {
    "type": "function",
    "name": "check_refund_eligibility",
    "description": "Check whether an order qualifies for a refund review.",
    "parameters": {
        "type": "object",
        "properties": {
            "order_id": {
                "type": "string",
                "description": "The unique order ID"
            }
        },
        "required": ["order_id"]
    }
}

policy_tool = {
    "type": "function",
    "name": "search_policy_docs",
    "description": "Search company policy documents for accurate rules about refunds, shipping, cancellation, warranty, and escalation. Use this before answering policy-related questions.",
    "parameters": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "The customer's policy-related question"
            },
            "top_k": {
                "type": "integer",
                "description": "Number of relevant policy chunks to retrieve"
            }
        },
        "required": ["query"]
    }
}

# Combine all available tools
all_tools = [order_tool, classify_tool, refund_tool, policy_tool]

# Ask Gemini

def run_ticket_agent(ticket):

    ticket_text = f"""
    Ticket ID: {ticket['ticket_id']}
    Subject: {ticket['subject']}
    Message: {ticket['body']}
    Customer Email: {ticket['customer_email']}
    Order ID: {ticket.get('order_id', 'Not provided')}
    """

    interaction = client.interactions.create(
        model="gemini-3.5-flash-lite",
generation_config={"thinking_level": "medium"},
        input=SYSTEM_PROMPT + "\n\nAnalyze this ticket:\n" + ticket_text,
        tools=all_tools
    )

    tools_called = []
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

        if not function_results:
            print("\nTools called:", tools_called)
            print("\nCategory and reply:")
            print(interaction.output_text)
            return

        round_count += 1

        interaction = client.interactions.create(
            model="gemini-3.5-flash-lite",
generation_config={"thinking_level": "medium"},
            previous_interaction_id=interaction.id,
            input=function_results,
            tools=all_tools
        )

    print("WARNING: Maximum tool-call rounds reached.")
    print("Tools called:", tools_called)




def main():

    # Load all tickets from tickets.json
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
