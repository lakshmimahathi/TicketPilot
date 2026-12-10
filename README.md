# TicketPilot – Support Ticket Triage Agent

TicketPilot is a Python-based AI application that demonstrates **LLM tool calling (function calling)** using Google's Gemini API.

The application allows users to ask questions about their order status in natural language. Gemini identifies the required order ID and requests the Python function `lookup_order_status()` to retrieve the corresponding information from a predefined order dataset. The function result is then sent back to Gemini, which generates a clear, user-friendly response.

## Features

- Integrates Google's Gemini API using the `google-genai` Python SDK.
- Implements function calling using a custom tool schema.
- Retrieves order information through a Python function.
- Handles both existing and unknown order IDs.
- Generates natural-language responses using Gemini.
- Stores the API key securely using environment variables.

## Technologies Used

- **Programming Language:** Python
- **LLM:** Google Gemini API
- **SDK:** Google Gen AI SDK (`google-genai`)
- **Libraries:** `python-dotenv`
- **Development Environment:** Visual Studio Code

## Project Structure

```text
TicketPilot/
│
├── main.py
├── tools.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

**Note:** The `.env` file contains the API key and must not be uploaded to GitHub.

## How It Works

1. The user asks Gemini a question about an order.
2. Gemini identifies the required order ID and requests the `lookup_order_status` function.
3. The Python application executes the function using the supplied order ID.
4. The function returns the order status or a "not found" result.
5. The application sends the function result back to Gemini.
6. Gemini generates a natural-language response for the user.

## Sample Test Cases

| Order ID | Function Result | Expected Response |
|---|---|---|
| A123 | Shipped | Order A123 has been shipped. |
| Z999 | Not found | The order could not be found. |

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd TicketPilot
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the Gemini API key

Create a `.env` file in the project root directory and add:

```text
GEMINI_API_KEY=your_api_key_here
```

Replace `your_api_key_here` with your own Gemini API key.

### 6. Run the application

```bash
python main.py
```

## Learning Outcomes

- Understanding LLM tool calling and function schemas.
- Connecting a Python application with the Gemini API.
- Executing Python functions based on LLM-generated tool calls.
- Passing function results back to an LLM.
- Handling valid and invalid user inputs.
- Managing API credentials using environment variables.

## Project Status

Week 1 implementation completed: Gemini integration, Python function execution, and testing with both existing and unknown order IDs.