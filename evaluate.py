
import json
from main import run_ticket_agent
from policy_search import search_policy_docs

with open("eval_tickets.json", "r", encoding="utf-8") as file:
    tickets = json.load(file)

passed = 0
total = len(tickets)

print("\nTicketPilot Evaluation")
print("=" * 45)

for ticket in tickets:
    ticket_id = ticket["ticket_id"]

    print(f"\nTesting {ticket_id}: {ticket['subject']}")

    try:
        # Run the triage agent
        ticket.setdefault("customer_email", "eval@example.com")
        ticket.setdefault("order_id", "")

        result = run_ticket_agent(ticket)

        actual_category = result["category"]
        expected_category = ticket["expected_category"]

        category_ok = actual_category == expected_category

        # Retrieve the relevant policy document
        expected_topic = ticket["expected_policy_topic"]

        if expected_topic:
            policy_results = search_policy_docs(
                ticket["subject"] + " " + ticket["body"],
                top_k=3
            )

            policy_ok = any(
                expected_topic in item["source"].lower()
                for item in policy_results
            )
        else:
            policy_ok = True

        if category_ok and policy_ok:
            passed += 1
            print("PASS")
        else:
            print("FAIL")

        print("Expected category:", expected_category)
        print("Actual category:", actual_category)
        print("Category check:", category_ok)
        print("Policy check:", policy_ok)

    except Exception as error:
        print("ERROR:", error)

print("\n" + "=" * 45)
print("Evaluation Summary")
print("Passed:", passed, "/", total)
print("Failed:", total - passed, "/", total)

accuracy = (passed / total) * 100 if total else 0
print(f"Accuracy: {accuracy:.2f}%")
