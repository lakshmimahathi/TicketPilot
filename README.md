# TicketPilot – Multi-Tool Triage Agent

TicketPilot is an AI-powered customer support ticket triage agent built using Python and Google's Gemini API. It automatically classifies support tickets, checks order status, and evaluates refund eligibility using multiple tools.

## Features

- Automatically classifies tickets into Billing, Shipping, Bug, and Other.
- Looks up order status using order IDs.
- Checks refund eligibility based on predefined demo rules.
- Uses multiple tools when required.
- Generates customer-friendly support replies.
- Includes a maximum 5-round tool-call safety limit.
- Avoids unnecessary tool calls through improved system instructions.

## Technologies Used

- Python
- Google Gemini API
- Google GenAI SDK
- JSON
- Python dotenv

## Project Structure

```text
TicketPilot/
├── main.py
├── tools.py
├── tickets.json
├── requirements.txt
├── README.md
└── .gitignore
```

## How to Run

1. Clone the repository.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create a `.env` file and add your Gemini API key:

```text
GEMINI_API_KEY=your_api_key
```

4. Run the project:

```bash
python main.py
```

## Tools Implemented

- `classify_ticket_category`: Identifies the ticket category.
- `lookup_order_status`: Retrieves the order status.
- `check_refund_eligibility`: Checks demo refund eligibility.

## Testing

Tested with 10 sample customer support tickets covering billing, shipping, technical issues, and general queries.

Verified:
- Multiple tool calls for relevant tickets.
- Customer-friendly responses.
- Maximum tool-call round safety limit.
- Improved tool selection through prompt refinement.

## Note

This is an educational demonstration using fictional tickets and predefined order data. Refund eligibility does not represent a real company's refund policy.