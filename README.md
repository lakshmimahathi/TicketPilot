
# TicketPilot – AI-Powered Customer Support Triage Agent

TicketPilot is an AI-powered customer support automation system that classifies support tickets, retrieves relevant company policies, checks order information, and generates helpful customer responses.

## Features

- AI-based support ticket classification.
- Multi-tool function calling using Google Gemini.
- Order status lookup.
- Refund eligibility checking.
- Retrieval-Augmented Generation (RAG) for policy-grounded responses.
- Semantic search using Sentence Transformers.
- FastAPI REST API.
- Input validation and exception handling.
- Guardrails for low-confidence classification and missing policy retrieval.
- Human escalation for ambiguous or sensitive requests.
- Request logging with timestamps, ticket IDs, categories, and tools used.
- Evaluation framework with 10 test tickets.

## Technologies Used

- Python
- Google Gemini API
- Google GenAI SDK
- FastAPI
- Uvicorn
- Sentence Transformers
- all-MiniLM-L6-v2
- JSON
- Pydantic

## Project Structure

```text
TicketPilot/
│
├── main.py
├── api.py
├── tools.py
├── policy_search.py
├── evaluate.py
├── eval_tickets.json
├── tickets.json
├── policy_docs/
├── embedding_cache.json
├── requirements.txt
├── ticketpilot.log
├── .env
└── README.md
```

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/lakshmimahathi/TicketPilot.git
cd TicketPilot
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API key

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key_here
```

Never upload your API key to GitHub.

## Run the API

```bash
uvicorn api:app --reload
```

Open the interactive API documentation:

http://127.0.0.1:8000/docs

### API Endpoint

**POST /triage**

Example request:

```json
{
  "ticket_id": "T112",
  "subject": "I want to know the refund policy",
  "body": "Please explain the refund policy for my order.",
  "customer_email": "test@example.com",
  "order_id": "A123"
}
```

The API returns:
- Ticket ID
- Predicted category
- Drafted customer reply
- Tools used
- Escalation status
- Confidence estimate

## Run Evaluations

```bash
python evaluate.py
```

The evaluation framework tests 10 sample tickets and checks:
- Category prediction.
- Policy document retrieval.

Latest evaluation result:

**10/10 test cases passed (100% on the current evaluation checks).**

## Guardrails

TicketPilot includes:
- Low-confidence classification detection.
- Human escalation for explicit human-support requests.
- Escalation when required policy information is unavailable.
- A maximum tool-call round limit.

The confidence estimate is a keyword-based heuristic, not a calibrated probability.

## Request Logging

API requests are recorded in `ticketpilot.log`.

Logged information includes:
- Timestamp
- Ticket ID
- Category
- Tools called
- Escalation status

## Limitations

- Requires an internet connection and a valid Gemini API key for LLM processing.
- Policy retrieval uses the locally stored policy documents.
- Confidence estimation is rule-based.
- Human escalation currently adds an escalation marker; it does not send an actual notification to a support team.
- Evaluation results are based on the included sample test cases.

## Future Improvements

- Batch ticket processing.
- Dashboard for ticket analytics.
- Actual human-support notification integration.
- More comprehensive evaluation metrics.
- Improved confidence calibration.

## Author

Lakshmi Mahathi Bhimavarapu

AI Engineer Internship Project – SkillMe
